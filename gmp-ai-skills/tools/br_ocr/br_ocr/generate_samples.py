"""Generate synthetic executed batch record pages with handwriting-like entries.

No real company data. Each page gets a ground-truth JSON so OCR accuracy and flagging
can be measured (confusion matrix, as Annex 22 draft expects for classification models).

Seeded scenarios (on purpose):
  - GDP correction: value struck through with a single line, new value, initials and date
  - missing second-person check signature
  - out-of-range mixing time
  - recorded yield that does not match output/input
  - messy writing (low OCR confidence) that must go to a human
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

from .template import FIELDS, PAGE_H, PAGE_W

FONT_FORM = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_FORM_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
HAND_FONTS = ["/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"]


def _hand(draw_img, xy, text, rng, size=40, messy=False):
    """Draw text like a person: random font, size, baseline wobble, slight rotation."""
    font = ImageFont.truetype(rng.choice(HAND_FONTS), size + rng.randint(-4, 4))
    layer = Image.new("L", (40 + len(text) * size, size * 2), 0)
    d = ImageDraw.Draw(layer)
    x = 6
    for ch in text:
        dy = rng.randint(-3, 3) * (3 if messy else 1)
        d.text((x, size // 3 + dy), ch, font=font, fill=255)
        x += int(font.getlength(ch)) + rng.randint(-1, 3)
    layer = layer.rotate(rng.uniform(-3, 3) * (2.5 if messy else 1), expand=True, fillcolor=0)
    if messy:
        layer = layer.filter(ImageFilter.GaussianBlur(1.3))
    ink = Image.new("RGB", layer.size, (20, 40, 140))
    draw_img.paste(ink, xy, layer)
    return x


def make_page(i: int, rng: random.Random, scenario: str):
    img = Image.new("RGB", (PAGE_W, PAGE_H), "white")
    d = ImageDraw.Draw(img)
    f, fb = ImageFont.truetype(FONT_FORM, 26), ImageFont.truetype(FONT_FORM_B, 34)
    d.text((80, 90), "EXECUTED BATCH RECORD  -  Step 4: Blending (synthetic training form)", font=fb, fill="black")
    d.text((80, 150), "Form BR-DEMO-004 v1.0   |   Page 1 of 1   |   Use blue ink. Correct with single line, initial, date.", font=f, fill="black")

    inp = round(rng.uniform(48.0, 52.0), 1)
    out = round(inp * rng.uniform(0.965, 0.995), 1)
    yld = round(out / inp * 100, 1)
    truth = {
        "batch_no": f"DEMO-{2026}{i:03d}",
        "exec_date": f"2026-0{rng.randint(1, 9)}-{rng.randint(10, 28)}",
        "temp_start": f"{rng.uniform(19.5, 23.5):.1f}",
        "temp_end": f"{rng.uniform(19.5, 23.5):.1f}",
        "mix_time": f"{rng.choice([29, 30, 30, 31])}",
        "input_kg": f"{inp:.1f}",
        "output_kg": f"{out:.1f}",
        "yield_pct": f"{yld:.1f}",
        "performed_by": "JK 2026",
        "checked_by": "SL 2026",
    }
    events = []
    if scenario == "out_of_range":
        truth["mix_time"] = "36"
        events.append("mix_time out of range")
    if scenario == "yield_mismatch":
        truth["yield_pct"] = f"{yld + 2.0:.1f}"
        events.append("recorded yield != output/input")
    if scenario == "missing_check":
        truth["checked_by"] = ""
        events.append("checked_by missing")

    for name, (label, x, y, w, h, *_rest) in FIELDS.items():
        d.text((80, y + 18), label, font=f, fill="black")
        d.rectangle([x, y, x + w, y + h], outline=(120, 120, 120), width=2)
        val = truth[name]
        if not val:
            continue
        messy = scenario == "messy" and name in ("temp_end", "output_kg")
        if scenario == "correction" and name == "temp_start":
            wrong = f"{float(val) + 3.0:.1f}"
            end = _hand(img, (x + 8, y + 2), wrong, rng)
            d.line([x + 10, y + 36, x + 10 + end, y + 34], fill=(20, 40, 140), width=3)  # single strike
            _hand(img, (x + 20 + end, y + 2), val, rng, size=30)
            _hand(img, (x + w + 10, y + 10), "JK 03-12", rng, size=22)  # initials + date beside box
            events.append("GDP correction on temp_start")
            continue
        _hand(img, (x + 8, y + 2), val, rng, messy=messy)
    if scenario == "messy":
        events.append("messy writing on temp_end/output_kg")
    return img, {"page": i, "scenario": scenario, "events": events, "truth": truth}


def main(out_dir="samples", n=20, seed=11):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    plan = ["normal"] * n
    for k, sc in zip([3, 7, 11, 14, 17], ["correction", "missing_check", "out_of_range", "yield_mismatch", "messy"]):
        plan[k] = sc
    truth_all = []
    for i, sc in enumerate(plan, start=1):
        img, gt = make_page(i, rng, sc)
        img.save(out / f"page_{i:02d}.png")
        truth_all.append(gt)
    (out / "ground_truth.json").write_text(json.dumps(truth_all, indent=2), encoding="utf-8")
    print(f"wrote {n} pages to {out}")


if __name__ == "__main__":
    main()
