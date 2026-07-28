---
name: sogou-to-typeless
description: >-
  Convert Sogou Pinyin backup dictionaries (.bin, SGPU format) into a Typeless
  personal-dictionary CSV (one Chinese term per line). Use when the user wants
  to export Sogou user words, filter to industry/place/name terms, or import
  into Typeless without pinyin/frequency columns.
---

# Sogou → Typeless Dictionary

Convert Sogou backup `.bin` → Typeless import file (**one word per line**).

## Canonical source

This repository root (`sogou-to-typeless`). Scripts live under `scripts/`.

## Agent checklist

```
Progress:
- [ ] 1. Locate Sogou backup .bin (SGPU magic)
- [ ] 2. Install deps (wordfreq, jieba) via domestic pip mirror when in CN
- [ ] 3. parse_sogou_bin.py → words.tsv
- [ ] 4. Copy config.example.json → config.json; customize industry/places
- [ ] 5. filter_terms.py --mode strict → filtered.tsv
- [ ] 6. export_typeless.py → typeless_words.csv
- [ ] 7. Verify: no header, no commas needed, UTF-8; spot-check categories
- [ ] 8. Never commit the user's real .bin / exports to git
```

## Step 1 — Export from Sogou (Windows)

User action in Sogou IME:

1. Tray icon → 属性设置 → 词库 → 用户词库管理 → 导出
2. Use backup `.bin` (name often `搜狗词库备份_YYYY_M_D.bin`)

Runtime empty `sgim_gd_usr.bin` under `%LocalLow%\SogouPY` is **not** sufficient; use the exported backup.

Confirm magic:

```powershell
python -c "print(open(r'PATH.bin','rb').read(4))"
```

Expect `b'SGPU'`.

## Step 2 — Parse

```powershell
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
python scripts/parse_sogou_bin.py -i PATH\to\backup.bin -o out\words.tsv
```

Parser is adapted from [imewlconverter](https://github.com/studyzy/imewlconverter) `SougouBinParser.NewParser` (GPL-3.0). Prefer that project’s GUI/CLI when `.NET` runs on the machine; this Python port exists for environments where the prebuilt host fails (e.g. CET).

## Step 3 — Filter

Typeless has size limits. Default recommendation: **`--mode strict`**.

```powershell
copy config.example.json config.json
python scripts/filter_terms.py -i out\words.tsv -o out\filtered.tsv --mode strict --config config.json
```

`strict` keeps only:

- Industry terms matching configurable markers
- Places from allow-list / `*大学|学院|医院|邮电`
- Person-name heuristics (surname + uncommon zipf, or `X哥/X姐` nicknames)

`broad` also keeps uncommon general words via `wordfreq` zipf — larger, often too big for Typeless.

## Step 4 — Export for Typeless

Typeless expects **CSV/TXT with one term per line**, **no frequency, no pinyin, no header**.

```powershell
python scripts/export_typeless.py -i out\filtered.tsv -o out\typeless_words.csv
```

One-shot:

```powershell
python scripts/run_pipeline.py -i PATH\to\backup.bin -o out --config config.json --mode strict
```

## Privacy rules for agents

1. Do **not** paste the user’s real vocabulary into chat logs, commits, PRs, or examples.
2. Do **not** commit `*.bin`, `out/`, or `config.json` if it contains private place/name lists the user considers sensitive.
3. Use only synthetic samples under `examples/` in documentation.
4. If demonstrating output shape, invent placeholder terms (e.g. `示例领域方案`). Do not reuse a user's real industry jargon in docs/examples.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Not SGPU magic | Re-export backup; or try imewlconverter `sgpybin` |
| Typeless import too large | Stay on `strict`; shrink `industry_markers` / places |
| Missing domain terms | Add markers to `config.json` and re-filter |
| Missing person names | Uncommon names need low zipf; nicknames `X哥` helped |

## More

See [reference.md](reference.md).
