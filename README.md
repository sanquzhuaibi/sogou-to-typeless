# Sogou → Typeless dictionary

Convert a **Sogou Pinyin backup `.bin`** (new `SGPU` format) into a **Typeless-ready word list**: one Chinese term per line, no frequency, no pinyin.

This repo is a reusable toolkit + Cursor Agent Skill. It does **not** ship anyone’s real personal vocabulary.

## Pipeline

```text
搜狗词库备份_YYYY_M_D.bin
        │
        ▼  scripts/parse_sogou_bin.py
   words.tsv  (word / freq / pinyin)
        │
        ▼  scripts/filter_terms.py  (--mode strict)
   filtered.tsv  (industry + places + names)
        │
        ▼  scripts/export_typeless.py
   typeless_words.csv  (one word per line)
```

## Requirements

- Python 3.10+
- `pip install -r requirements.txt`  
  Recommended mirror: `pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`

## Quick start

1. In Sogou IME on Windows: **属性设置 → 词库 → 用户词库管理 → 导出**  
   Prefer the encrypted/backup `.bin` named like `搜狗词库备份_*.bin` (header magic `SGPU`).
2. Run:

```powershell
python scripts/parse_sogou_bin.py -i path\to\搜狗词库备份_xxxx.bin -o out\words.tsv
python scripts/filter_terms.py -i out\words.tsv -o out\filtered.tsv --mode strict --config config.example.json
python scripts/export_typeless.py -i out\filtered.tsv -o out\typeless_words.csv
```

Or one shot:

```powershell
python scripts/run_pipeline.py -i path\to\backup.bin -o out --config config.example.json
```

3. In Typeless desktop: import `typeless_words.csv` (one term per line).

## Filter modes

| Mode | Keeps |
| --- | --- |
| `strict` (default for Typeless size limits) | Industry markers + place allow-list + person-name heuristics |
| `broad` | Drops ultra-common function words via `wordfreq` zipf thresholds (larger) |

Edit `config.example.json` (copy to `config.json`) to add your own industry keywords and cities. Do not commit real personal name lists if you fork publicly.

## Agent Skill

Cursor skill path in this repo:

`.cursor/skills/sogou-to-typeless/SKILL.md`

Agents should follow that checklist when helping a user convert Sogou → Typeless.

## Credits / license

- Sogou `SGPU` backup parser logic is adapted from [studyzy/imewlconverter](https://github.com/studyzy/imewlconverter) `SougouBinParser.NewParser` (nopdan / community), **GPL-3.0**.
- Remaining glue code in this repo: MIT (see `LICENSE`).

If you distribute the parser scripts, comply with GPL-3.0 for those derived files (`scripts/parse_sogou_bin.py`).

## Privacy

- No real user dictionaries are included.
- `examples/` contains **synthetic** rows only.
- Do not paste production exports into public issues or PRs.
