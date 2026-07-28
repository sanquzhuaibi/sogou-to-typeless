#!/usr/bin/env python3
"""Parse Sogou Pinyin backup .bin (SGPU / new format) to TSV.

Derived from studyzy/imewlconverter SougouBinParser.NewParser (GPL-3.0).
"""
from __future__ import annotations

import argparse
import struct
from pathlib import Path

# Pinyin index table used by Sogou backup format (same ordering as imewlconverter).
PINYIN = [
    "a", "ai", "an", "ang", "ao", "ba", "bai", "ban", "bang", "bao",
    "bei", "ben", "beng", "bi", "bian", "biao", "bie", "bin", "bing", "bo",
    "bu", "ca", "cai", "can", "cang", "cao", "ce", "cen", "ceng", "cha",
    "chai", "chan", "chang", "chao", "che", "chen", "cheng", "chi", "chong", "chou",
    "chu", "chua", "chuai", "chuan", "chuang", "chui", "chun", "chuo", "ci", "cong",
    "cou", "cu", "cuan", "cui", "cun", "cuo", "da", "dai", "dan", "dang",
    "dao", "de", "dei", "den", "deng", "di", "dia", "dian", "diao", "die",
    "ding", "diu", "dong", "dou", "du", "duan", "dui", "dun", "duo", "e",
    "ei", "en", "eng", "er", "fa", "fan", "fang", "fei", "fen", "feng",
    "fiao", "fo", "fou", "fu", "ga", "gai", "gan", "gang", "gao", "ge",
    "gei", "gen", "geng", "gong", "gou", "gu", "gua", "guai", "guan", "guang",
    "gui", "gun", "guo", "ha", "hai", "han", "hang", "hao", "he", "hei",
    "hen", "heng", "hong", "hou", "hu", "hua", "huai", "huan", "huang", "hui",
    "hun", "huo", "ji", "jia", "jian", "jiang", "jiao", "jie", "jin", "jing",
    "jiong", "jiu", "ju", "juan", "jue", "jun", "ka", "kai", "kan", "kang",
    "kao", "ke", "kei", "ken", "keng", "kong", "kou", "ku", "kua", "kuai",
    "kuan", "kuang", "kui", "kun", "kuo", "la", "lai", "lan", "lang", "lao",
    "le", "lei", "leng", "li", "lia", "lian", "liang", "liao", "lie", "lin",
    "ling", "liu", "lo", "long", "lou", "lu", "luan", "lve", "lun", "luo",
    "lv", "ma", "mai", "man", "mang", "mao", "me", "mei", "men", "meng",
    "mi", "mian", "miao", "mie", "min", "ming", "miu", "mo", "mou", "mu",
    "na", "nai", "nan", "nang", "nao", "ne", "nei", "nen", "neng", "ni",
    "nian", "niang", "niao", "nie", "nin", "ning", "niu", "nong", "nou", "nu",
    "nuan", "nve", "nun", "nuo", "nv", "o", "ou", "pa", "pai", "pan",
    "pang", "pao", "pei", "pen", "peng", "pi", "pian", "piao", "pie", "pin",
    "ping", "po", "pou", "pu", "qi", "qia", "qian", "qiang", "qiao", "qie",
    "qin", "qing", "qiong", "qiu", "qu", "quan", "que", "qun", "ran", "rang",
    "rao", "re", "ren", "reng", "ri", "rong", "rou", "ru", "rua", "ruan",
    "rui", "run", "ruo", "sa", "sai", "san", "sang", "sao", "se", "sen",
    "seng", "sha", "shai", "shan", "shang", "shao", "she", "shei", "shen", "sheng",
    "shi", "shou", "shu", "shua", "shuai", "shuan", "shuang", "shui", "shun", "shuo",
    "si", "song", "sou", "su", "suan", "sui", "sun", "suo", "ta", "tai",
    "tan", "tang", "tao", "te", "tei", "teng", "ti", "tian", "tiao", "tie",
    "ting", "tong", "tou", "tu", "tuan", "tui", "tun", "tuo", "wa", "wai",
    "wan", "wang", "wei", "wen", "weng", "wo", "wu", "xi", "xia", "xian",
    "xiang", "xiao", "xie", "xin", "xing", "xiong", "xiu", "xu", "xuan", "xue",
    "xun", "ya", "yan", "yang", "yao", "ye", "yi", "yin", "ying", "yo",
    "yong", "you", "yu", "yuan", "yue", "yun", "za", "zai", "zan", "zang",
    "zao", "ze", "zei", "zen", "zeng", "zha", "zhai", "zhan", "zhang", "zhao",
    "zhe", "zhei", "zhen", "zheng", "zhi", "zhong", "zhou", "zhu", "zhua", "zhuai",
    "zhuan", "zhuang", "zhui", "zhun", "zhuo", "zi", "zong", "zou", "zu", "zuan",
    "zui", "zun", "zuo",
    "a", "b", "c", "d", "e", "f", "g", "h", "i", "j",
    "k", "l", "m", "n", "o", "p", "q", "r", "s", "t",
    "u", "v", "w", "x", "y", "z",
    "0", "1", "2", "3", "4", "5", "6", "7", "8", "9",
    "#",
]


def u16(data: bytes, off: int) -> int:
    return struct.unpack_from("<H", data, off)[0]


def u32(data: bytes, off: int) -> int:
    return struct.unpack_from("<I", data, off)[0]


def parse_sgpu(path: Path) -> tuple[list[dict], dict]:
    data = path.read_bytes()
    if u32(data, 0) != 0x55504753:  # "SGPU"
        raise ValueError(
            "Not a new-format Sogou backup (expected magic SGPU). "
            "Re-export from a recent Sogou build, or convert with imewlconverter first."
        )

    idx_begin = u32(data, 0x38)
    word_count = u32(data, 0x40)
    dict_begin = u32(data, 0x44)
    meta = {
        "idx_begin": idx_begin,
        "word_count": word_count,
        "dict_begin": dict_begin,
        "file_size": len(data),
    }

    words: list[dict] = []
    errors = 0
    for i in range(word_count):
        try:
            idx = u32(data, idx_begin + 4 * i)
            pos = idx + dict_begin
            freq = u16(data, pos)
            pos += 2 + 2 + 5
            n = u16(data, pos) // 2
            pos += 2
            pys: list[str] = []
            for _ in range(n):
                p = u16(data, pos)
                pos += 2
                if p < len(PINYIN):
                    pys.append(PINYIN[p])
            pos += 2
            word_size = u16(data, pos)
            pos += 2
            word = data[pos : pos + word_size].decode("utf-16le")
            if any("\u4e00" <= ch <= "\u9fff" for ch in word):
                words.append({"word": word, "freq": freq, "pinyin": "'".join(pys)})
        except Exception:
            errors += 1
    meta["parsed"] = len(words)
    meta["errors"] = errors
    return words, meta


def write_tsv(words: list[dict], path: Path) -> None:
    # keep highest freq per word
    best: dict[str, dict] = {}
    for w in words:
        prev = best.get(w["word"])
        if prev is None or w["freq"] > prev["freq"]:
            best[w["word"]] = w
    rows = sorted(best.values(), key=lambda x: (-x["freq"], x["word"]))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "word\tfreq\tpinyin\n"
        + "\n".join(f"{r['word']}\t{r['freq']}\t{r['pinyin']}" for r in rows)
        + "\n",
        encoding="utf-8",
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Parse Sogou SGPU backup .bin to TSV")
    ap.add_argument("-i", "--input", required=True, type=Path, help="搜狗词库备份_*.bin")
    ap.add_argument("-o", "--output", required=True, type=Path, help="output TSV path")
    args = ap.parse_args()
    words, meta = parse_sgpu(args.input)
    write_tsv(words, args.output)
    print(f"OK meta={meta} -> {args.output}")


if __name__ == "__main__":
    main()
