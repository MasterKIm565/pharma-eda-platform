"""After human review: build the verified dataset and analyse it with gmp_stats.

In this demo the "reviewer" is simulated with the ground truth for every REVIEW row
(in real use a person fills reviewer_value / initials / date in review_queue.csv).
AUTO_OK rows keep the OCR value. The verified CSV records which source each value came from.
"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "gmp_stats"))
from gmp_stats import core  # noqa: E402

plt.rcParams["font.family"] = "Liberation Serif"  # Times New Roman metric-compatible


def build_verified(samples="samples", out="output"):
    gt = {f"page_{g['page']:02d}.png": g["truth"] for g in json.loads(Path(samples, "ground_truth.json").read_text())}
    rows = json.loads(Path(out, "extraction.json").read_text())
    recs = collections.defaultdict(dict)
    for r in rows:
        if r["route"] == "REVIEW":
            v, src = gt[r["page"]][r["field"]], "reviewer (simulated)"
        else:
            v, src = (r["value"] if r["value"] is not None else r["ocr_text"]), "OCR auto"
        recs[r["page"]][r["field"]] = v
        recs[r["page"]][r["field"] + "_src"] = src
    df = pd.DataFrame.from_dict(recs, orient="index").sort_index()
    for c in ["temp_start", "temp_end", "mix_time", "input_kg", "output_kg", "yield_pct"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df.index.name = "page"
    df.to_csv(Path(out, "verified_data.csv"))
    return df, rows


def chart(y, res, title, path):
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot(range(1, len(y) + 1), y, marker="o", color="#1F3864")
    for v, ls in ((res.center, "-"), (res.ucl, "--"), (res.lcl, "--")):
        ax.axhline(v, ls=ls, color="#888")
    for s in res.signals:
        ax.plot(s["index"] + 1, y[s["index"]], "o", color="#C00000", ms=10, mfc="none")
    ax.set_title(title); ax.set_xlabel("Batch (page)"); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)


def main(samples="samples", out="output"):
    df, rows = build_verified(samples, out)
    o = Path(out)
    findings = collections.Counter()
    for r in rows:
        for f in r["findings"]:
            findings[f.split(":")[0].split("(")[0].strip()] += 1
    calc_yield = (df["output_kg"] / df["input_kg"] * 100).round(1)
    mismatch = df.index[(calc_yield - df["yield_pct"]).abs() > 0.2].tolist()
    missing_sign = df.index[df["checked_by"].fillna("").astype(str).str.strip() == ""].tolist()

    y = calc_yield.to_numpy()
    imr = core.imr_chart(y)
    chart(y, imr, "Recalculated yield (%) - I-MR individuals", o / "yield_imr.png")
    cap_mix = core.capability(df["mix_time"].to_numpy(), lsl=28, usl=32)
    cap_temp = core.capability(df["temp_start"].to_numpy(), lsl=18, usl=25)
    ev = json.loads(Path(o, "evaluation.json").read_text())

    md = [
        "# Handwritten batch record digitisation - demo analysis",
        "",
        "Synthetic data only (20 generated pages). Values come from OCR when the agent was confident and "
        "found nothing, otherwise from a (simulated) human reviewer. Source per value is kept in `verified_data.csv`.",
        "",
        "## 1. OCR agent performance (vs. ground truth)",
        f"- Numeric fields read exactly by OCR: {ev['numeric_field_exact_match']}",
        f"- Routing confusion matrix (positive = needs a human): {ev['confusion_matrix']}",
        f"- Sensitivity {ev['sensitivity_need_human_flagged']} / specificity {ev['specificity']}",
        "- v1 (single read) let one misread value (48.9 read as 43.9, confidence above threshold) pass as AUTO_OK. "
        "v2 adds a second independent read and widens the yield cross-check; on this set no field that needed a human was missed. "
        "OCR confidence alone was not a safe gate.",
        "",
        "## 2. Record findings (GDP / data integrity)",
        *[f"- {k}: {v}" for k, v in findings.most_common()],
        f"- Recorded yield inconsistent with output/input: {', '.join(mismatch) or 'none'}",
        f"- Missing second-person check signature: {', '.join(missing_sign) or 'none'}",
        "",
        "## 3. Process data (verified values)",
        f"- Recalculated yield I-MR: CL {imr.center:.2f} %, UCL {imr.ucl:.2f}, LCL {imr.lcl:.2f}; "
        f"signals: {[(s['rule'], s['index'] + 1) for s in imr.signals] or 'none'}",
        f"- Mixing time 28-32 min: Ppk {cap_mix.ppk:.2f} (95% CI {cap_mix.ppk_ci95[0]:.2f}-{cap_mix.ppk_ci95[1]:.2f}); "
        f"warnings: {cap_mix.warnings or 'none'}",
        f"- Mixing start temperature 18-25 °C: Ppk {cap_temp.ppk:.2f} (95% CI {cap_temp.ppk_ci95[0]:.2f}-{cap_temp.ppk_ci95[1]:.2f}); "
        f"warnings: {cap_temp.warnings or 'none'}",
        "",
        "![yield](yield_imr.png)",
        "",
        "Statistical output supports a decision; disposition is made by QA under site SOPs.",
    ]
    Path(o, "analysis_report.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
