"""Command line entry: every run writes a JSON record with input hash and tool version.

Examples
  python -m gmp_stats [--out rec.json] spc data.csv --col yield
  python -m gmp_stats capability data.csv --col assay --lsl 95 --usl 105
  python -m gmp_stats tost ref.csv test.csv --col value --low -2 --high 2
  python -m gmp_stats anova data.csv --col value --group site
  python -m gmp_stats stability data.csv --time month --value assay --batch batch
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys

import pandas as pd

from . import __version__
from . import core


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _record(analysis, inputs, params, result):
    return {
        "tool": "gmp_stats", "version": __version__, "analysis": analysis,
        "run_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "inputs": [{"file": p, "sha256": _sha256(p)} for p in inputs],
        "parameters": params, "result": result,
        "note": "Statistical output supports a decision; disposition is made by QA under site SOPs.",
    }


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gmp_stats")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("spc"); s.add_argument("csv"); s.add_argument("--col", required=True)
    c = sub.add_parser("capability"); c.add_argument("csv"); c.add_argument("--col", required=True)
    c.add_argument("--lsl", type=float); c.add_argument("--usl", type=float)
    t = sub.add_parser("tost"); t.add_argument("ref"); t.add_argument("test"); t.add_argument("--col", required=True)
    t.add_argument("--low", type=float, required=True); t.add_argument("--high", type=float, required=True)
    a = sub.add_parser("anova"); a.add_argument("csv"); a.add_argument("--col", required=True); a.add_argument("--group", required=True)
    st = sub.add_parser("stability"); st.add_argument("csv")
    for k in ("--time", "--value", "--batch"):
        st.add_argument(k, required=True)
    ap.add_argument("--out", help="write the JSON record to this file")
    args = ap.parse_args(argv)

    if args.cmd == "spc":
        df = pd.read_csv(args.csv)
        rec = _record("I-MR chart", [args.csv], {"col": args.col}, core.imr_chart(df[args.col]).to_dict())
    elif args.cmd == "capability":
        df = pd.read_csv(args.csv)
        rec = _record("capability", [args.csv], {"col": args.col, "lsl": args.lsl, "usl": args.usl},
                      core.capability(df[args.col], args.lsl, args.usl).to_dict())
    elif args.cmd == "tost":
        r, x = pd.read_csv(args.ref)[args.col], pd.read_csv(args.test)[args.col]
        rec = _record("TOST", [args.ref, args.test], {"col": args.col, "low": args.low, "high": args.high},
                      core.tost(r, x, args.low, args.high).to_dict())
    elif args.cmd == "anova":
        df = pd.read_csv(args.csv)
        groups = {str(k): v[args.col].to_numpy() for k, v in df.groupby(args.group, sort=False)}
        rec = _record("one-way ANOVA", [args.csv], {"col": args.col, "group": args.group}, core.anova_oneway(groups))
    else:
        df = pd.read_csv(args.csv)
        rec = _record("stability poolability", [args.csv], {"time": args.time, "value": args.value, "batch": args.batch},
                      core.stability_poolability(df[args.time], df[args.value], df[args.batch]))

    text = json.dumps(rec, ensure_ascii=False, indent=2, default=float)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)


if __name__ == "__main__":
    sys.exit(main())
