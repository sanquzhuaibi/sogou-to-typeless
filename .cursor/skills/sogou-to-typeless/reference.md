# Sogou → Typeless — Reference

## Why Typeless needs filtering

Sogou user backups often contain tens of thousands of entries (function words, typing fragments, chat glue). Typeless personal dictionary is for **speech recognition hints** and usually has a much smaller capacity. Importing the raw dump fails or pollutes recognition.

Recommended target for `strict` mode: roughly **1k–3k** terms after industry + place + name filtering (varies by user).

## Format notes

### Sogou backup (`SGPU`)

- Header magic little-endian `SGPU` (`0x55504753`)
- Word strings stored as UTF-16LE with pinyin index sequences
- Distinct from older XOR-obfuscated `usrDictV3` export that older converters expected

### Typeless import

- One term per line
- No header row
- No frequency column
- No pinyin column
- UTF-8 (BOM OK on Windows)

## Tooling alternatives

- [studyzy/imewlconverter](https://github.com/studyzy/imewlconverter): `sgpybin` → text formats. Good when .NET runs.
- This repo: Python pipeline optimized for Typeless one-column output + category filters.

## Config customization

`config.example.json` fields:

- `industry_markers`: substring markers for domain compounds
- `industry_exact`: allow exact short domain tokens
- `industry_drop_exact`: block overly generic tokens even if markers match
- `game_markers`: optional entertainment titles to keep
- `places` / `place_suffixes` / `place_tails`: geography rules

Copy to `config.json` locally. Keep personal place/name allow-lists out of public forks if sensitive.

## Synthetic examples only

`examples/filtered_synthetic.tsv` and `examples/typeless_words_synthetic.csv` are fake. They illustrate shape only.
