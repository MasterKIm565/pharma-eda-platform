"""Measure the OCR agent against ground truth, the way the Annex 22 draft asks for
classification models: a confusion matrix of the routing decision, plus field accuracy.

Positive class = "page/field truly needs a human" (seeded finding or wrong OCR value).
A miss (truly needs a human but routed AUTO_OK) is the failure that matters for GMP.
"""
from __future__ import annotations

import json
from pathlib import Path

from .template import FIELDS


def _norm(s):
    return (s or "").replace(" ", "").replace(",", ".")


def evaluate(samples="samples", out="output"):
    gt = {f"page_{g['page']:02d}.png": g for g in json.loads(Path(samples, "ground_truth.json").read_text())}
    rows = json.loads(Path(out, "extraction.json").read_text())
    tp = fp = tn = fn = 0
    exact = total_num = 0
    misses = []
    for r in rows:
        g = gt[r["page"]]
        truth = g["truth"][r["field"]]
        typ = FIELDS[r["field"]][5]
        ocr_ok = True
        if typ == "num":
            total_num += 1
            ocr_ok = r["value"] is not None and abs(r["value"] - float(truth)) < 1e-6
            exact += ocr_ok
        seeded = any(r["field"] in e for e in g["events"]) or (
            r["field"] == "yield_pct" and any("yield" in e for e in g["events"]))
        need_human = seeded or not ocr_ok
        flagged = r["route"] == "REVIEW"
        if need_human and flagged:
            tp += 1
        elif need_human and not flagged:
            fn += 1
            misses.append({"page": r["page"], "field": r["field"], "ocr": r["ocr_text"], "truth": truth})
        elif flagged:
            fp += 1
        else:
            tn += 1
    sens = tp / (tp + fn) if tp + fn else float("nan")
    spec = tn / (tn + fp) if tn + fp else float("nan")
    rep = {"fields": len(rows), "numeric_field_exact_match": f"{exact}/{total_num}",
           "confusion_matrix": {"TP": tp, "FN": fn, "FP": fp, "TN": tn},
           "sensitivity_need_human_flagged": round(sens, 3), "specificity": round(spec, 3),
           "misses": misses}
    Path(out, "evaluation.json").write_text(json.dumps(rep, indent=2), encoding="utf-8")
    print(json.dumps(rep, indent=2))
    return rep


if __name__ == "__main__":
    evaluate()
