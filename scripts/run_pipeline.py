#!/usr/bin/env python3
"""Run parse → filter → Typeless export."""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.check_call(cmd)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-i", "--input", required=True, type=Path, help="Sogou backup .bin")
    ap.add_argument("-o", "--outdir", required=True, type=Path, help="output directory")
    ap.add_argument("--config", type=Path, default=ROOT / "config.example.json")
    ap.add_argument("--mode", choices=("strict", "broad"), default="strict")
    args = ap.parse_args()

    out = args.outdir
    out.mkdir(parents=True, exist_ok=True)
    tsv = out / "words.tsv"
    filtered = out / "filtered.tsv"
    final = out / "typeless_words.csv"
    py = sys.executable

    run([py, str(ROOT / "scripts" / "parse_sogou_bin.py"), "-i", str(args.input), "-o", str(tsv)])
    cmd = [
        py,
        str(ROOT / "scripts" / "filter_terms.py"),
        "-i",
        str(tsv),
        "-o",
        str(filtered),
        "--mode",
        args.mode,
    ]
    if args.config:
        cmd += ["--config", str(args.config)]
    run(cmd)
    run([py, str(ROOT / "scripts" / "export_typeless.py"), "-i", str(filtered), "-o", str(final)])
    print(f"Done: {final}")


if __name__ == "__main__":
    main()
