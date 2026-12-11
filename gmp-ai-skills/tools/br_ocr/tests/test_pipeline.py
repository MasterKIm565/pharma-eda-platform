import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_no_missed_human_review(tmp_path):
    s, o = tmp_path / "s", tmp_path / "o"
    for mod, args in [("generate_samples", f"main('{s}')"), ("extract", f"run('{s}','{o}')"), ("evaluate", f"evaluate('{s}','{o}')")]:
        subprocess.run([sys.executable, "-c", f"from br_ocr.{mod} import *; {args}"], cwd=ROOT, check=True)
    rep = json.loads((o / "evaluation.json").read_text())
    assert rep["confusion_matrix"]["FN"] == 0
