#!/usr/bin/env python3
"""Export filtered TSV to Typeless import file: one word per line, no header."""
from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-i", "--input", required=True, type=Path, help="filtered TSV")
    ap.add_argument("-o", "--output", required=True, type=Path, help="typeless_words.csv")
    args = ap.parse_args()

    words: list[str] = []
    seen: set[str] = set()
    for line in args.input.read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        w = line.split("\t", 1)[0].strip()
        if not w or w in seen:
            continue
        seen.add(w)
        words.append(w)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    body = "\n".join(words) + ("\n" if words else "")
    args.output.write_text(body, encoding="utf-8-sig")
    print(f"OK count={len(words)} -> {args.output}")


if __name__ == "__main__":
    main()
