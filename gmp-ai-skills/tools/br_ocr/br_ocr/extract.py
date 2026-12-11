"""Zonal OCR + GMP checks + human review queue.

Pipeline per page
  1. crop each template field box, keep the crop (traceability: value -> page -> box -> image)
  2. OCR the crop with Tesseract (deterministic, fixed engine/version)
  3. detect strike-through lines (possible GDP correction) with a morphological filter
  4. run checks: required entry, numeric parse, range, yield recalculation, signature present
  5. route: AUTO_OK only if confident and no finding; everything else -> REVIEW (human decides)

The tool never writes a value into a GMP record. Output is a review sheet; a person confirms
each value against the page image, and only the confirmed CSV goes on to analysis.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import cv2
import numpy as np
import pytesseract
from PIL import Image

from .template import FIELDS, REQUIRED

CONF_MIN = 80          # below this mean word confidence -> human review (Annex 22 draft: low confidence -> undecided)
NUM_RE = re.compile(r"-?\d+(?:[.,]\d+)?")


def _ocr(crop: Image.Image, numeric: bool, variant: int = 0):
    g = cv2.cvtColor(np.array(crop), cv2.COLOR_RGB2GRAY)[6:-6, 6:-6]
    if variant == 0:
        g = cv2.resize(g, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    else:  # second, independent read: different scale and adaptive threshold
        g = cv2.resize(g, None, fx=3, fy=3, interpolation=cv2.INTER_LINEAR)
        b = cv2.adaptiveThreshold(g, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 15)
    cfg = "--psm 7"
    d = pytesseract.image_to_data(b, config=cfg, output_type=pytesseract.Output.DICT)
    words = [(w, float(c)) for w, c in zip(d["text"], d["conf"]) if w.strip() and float(c) >= 0]
    text = " ".join(w for w, _ in words).strip()
    conf = float(np.mean([c for _, c in words])) if words else 0.0
    return text, conf


def _has_strike(crop: Image.Image) -> bool:
    """A long thin horizontal ink line through the text band = possible single-line correction."""
    g = cv2.cvtColor(np.array(crop), cv2.COLOR_RGB2GRAY)
    _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    b = b[6:-6, 6:-6]  # drop the printed box border
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (max(40, b.shape[1] // 5), 1))
    lines = cv2.morphologyEx(b, cv2.MORPH_OPEN, k)
    return int(lines.sum() / 255) > 60


def _ink(crop: Image.Image) -> float:
    g = np.array(crop.convert("L"))[8:-8, 8:-8]
    return float((g < 160).mean())


def process_page(path: Path, crops_dir: Path):
    img = Image.open(path).convert("RGB")
    rows, values = [], {}
    for name, (label, x, y, w, h, typ, unit, lo, hi) in FIELDS.items():
        box = (x, y, x + w, y + h)
        crop = img.crop(box)
        crop_path = crops_dir / f"{path.stem}_{name}.png"
        crop.save(crop_path)
        empty = _ink(crop) < 0.004
        text, conf = ("", 0.0) if empty else _ocr(crop, typ == "num")
        text2 = "" if empty else _ocr(crop, typ == "num", variant=1)[0]
        strike = (not empty) and typ != "sign" and _has_strike(crop)
        findings = []
        value = None
        if empty and name in REQUIRED:
            findings.append("missing entry")
        if typ == "num" and not empty:
            m = NUM_RE.findall(text.replace(",", "."))
            if strike:
                findings.append("possible correction: confirm single line, initials, date, reason (GDP)")
                value = float(m[-1]) if m else None  # last written value is the candidate
            elif len(m) == 1:
                value = float(m[0])
            else:
                findings.append("cannot read a single number")
            if value is not None and lo is not None and not (lo <= value <= hi):
                findings.append(f"outside {lo}-{hi} {unit}")
        if not empty and typ == "num" and NUM_RE.findall(text) != NUM_RE.findall(text2):
            findings.append(f"two independent reads disagree ({text!r} vs {text2!r})")
        if not empty and conf < CONF_MIN:
            findings.append(f"low OCR confidence ({conf:.0f})")
        values[name] = value
        rows.append({"page": path.name, "field": name, "label": label, "ocr_text": text,
                     "value": value, "unit": unit, "confidence": round(conf, 1),
                     "box": list(box), "crop": str(crop_path.name), "findings": findings})

    # cross-field check: recorded yield vs recalculated yield
    i, o, yv = values.get("input_kg"), values.get("output_kg"), values.get("yield_pct")
    if None not in (i, o, yv) and i:
        calc = round(o / i * 100, 1)
        if abs(calc - yv) > 0.2:
            for r in rows:
                if r["field"] in ("input_kg", "output_kg", "yield_pct"):
                    r["findings"].append(f"yield check failed: recorded {yv} vs recalculated {calc}; verify input, output and yield")
    for r in rows:
        r["route"] = "AUTO_OK" if not r["findings"] else "REVIEW"
    return rows


def run(samples="samples", out="output"):
    s, o = Path(samples), Path(out)
    crops = o / "crops"
    crops.mkdir(parents=True, exist_ok=True)
    allrows = []
    for p in sorted(s.glob("page_*.png")):
        allrows += process_page(p, crops)
    (o / "extraction.json").write_text(json.dumps(allrows, indent=2, ensure_ascii=False), encoding="utf-8")
    with open(o / "review_queue.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["page", "field", "ocr_text", "value", "confidence", "route", "findings",
                    "reviewer_value", "reviewer_initials", "review_date"])
        for r in allrows:
            w.writerow([r["page"], r["field"], r["ocr_text"], r["value"], r["confidence"], r["route"],
                        "; ".join(r["findings"]), "", "", ""])
    _review_html(allrows, o)
    print(f"{len(allrows)} fields; {sum(r['route'] == 'REVIEW' for r in allrows)} routed to human review")
    return allrows


def _review_html(rows, o: Path):
    """Side-by-side sheet: page crop | OCR value | findings. The reviewer checks the image, not the text."""
    tr = []
    for r in rows:
        if r["route"] != "REVIEW":
            continue
        tr.append(f"<tr><td>{r['page']}</td><td>{r['label']}</td><td><img src='crops/{r['crop']}' height='48'></td>"
                  f"<td>{r['ocr_text']}</td><td>{r['confidence']}</td><td>{'<br>'.join(r['findings'])}</td></tr>")
    html = ("<!doctype html><meta charset='utf-8'><title>Review queue</title>"
            "<style>body{font-family:'Times New Roman',serif}td,th{border:1px solid #999;padding:4px}</style>"
            "<h2>Human review queue (values are proposals until a reviewer confirms them)</h2>"
            "<table><tr><th>Page</th><th>Field</th><th>Image</th><th>OCR</th><th>Conf.</th><th>Findings</th></tr>"
            + "".join(tr) + "</table>")
    (o / "review_queue.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    run()
