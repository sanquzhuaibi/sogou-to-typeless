#!/usr/bin/env python3
"""Filter parsed Sogou TSV to industry / place / name terms (or broader zipf filter)."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from wordfreq import zipf_frequency

SURNAMES = set(
    "赵钱孙李周吴郑王冯陈卫蒋沈韩杨朱秦许何吕张孔曹严华金魏陶姜谢邹苏潘范彭鲁马苗方俞任袁柳鲍史唐费薛雷贺罗郝安常乐于傅齐康伍余顾孟黄穆萧尹姚邵汪毛戴宋茅庞熊纪项董梁杜蓝季贾江郭梅林钟徐邱高夏蔡田樊胡凌霍万柯卢丁邓洪包左石崔程陆荣翁段焦车侯彭曾"
)
COMPOUND_SURNAMES = {"欧阳", "司马", "上官", "诸葛", "东方", "夏侯", "皇甫", "尉迟", "公孙", "慕容"}
PARTICLE_SUFFIX = tuple("的了吗呢吧啊嘛么呀噢喔咯啦哇嘿欸呃唉")
NOISE_RE = re.compile(r"(哈哈|呵呵|我操|卧槽|牛皮|他妈|傻逼|偷偷|我们|你们|他们|有没有|是不是)")

HARD_DENY = {
    "的", "了", "是", "我", "你", "他", "她", "它", "这", "那", "有", "在", "不", "也",
    "都", "就", "还", "很", "会", "能", "要", "说", "看", "去", "来", "和", "与", "或",
    "这个", "那个", "什么", "怎么", "问题", "可能", "一个", "我们", "你们", "自己",
}


def zipf(w: str) -> float:
    try:
        return float(zipf_frequency(w, "zh"))
    except Exception:
        return 0.0


def load_config(path: Path | None) -> dict:
    if path is None:
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def is_noise(w: str) -> bool:
    if not w or w in HARD_DENY or NOISE_RE.search(w):
        return True
    if w.endswith(PARTICLE_SUFFIX):
        return True
    return False


def is_industry(w: str, cfg: dict) -> bool:
    markers = cfg.get("industry_markers", [])
    exact = set(cfg.get("industry_exact", []))
    drop_exact = set(cfg.get("industry_drop_exact", []))
    games = cfg.get("game_markers", [])
    if w in drop_exact:
        return False
    if w in exact:
        return True
    if any(g == w or (g in w and not w.endswith(("群", "局", "吗", "么"))) for g in games):
        if w in {"王者", "荣耀"}:
            return False
        return True
    if any(m.lower() in w.lower() for m in markers):
        if w.endswith(("群", "吗", "么", "吧", "前")):
            return False
        return len(w) >= 2
    return False


def is_place(w: str, cfg: dict) -> bool:
    places = set(cfg.get("places", []))
    suffixes = tuple(cfg.get("place_suffixes", ["大学", "学院", "医院", "邮电"]))
    tails = set(cfg.get("place_tails", ["人", "市", "城", "站", "路", "街", "区"]))
    if w in places:
        return True
    if any(w.endswith(suf) for suf in suffixes):
        if w.startswith(("一", "上", "这", "那", "个", "其他", "其它", "分", "各", "某", "信息", "公立", "农业")):
            return False
        if w in {"学院", "大学", "医院", "邮电"}:
            return False
        return 4 <= len(w) <= 12 and zipf(w) < 4.8
    for p in places:
        if w.startswith(p) and len(p) < len(w) <= len(p) + 2:
            if w[len(p) :] in tails:
                return True
    return False


def is_person_name(w: str, cfg: dict) -> bool:
    if is_noise(w) or is_industry(w, cfg) or is_place(w, cfg):
        return False
    if re.fullmatch(r".{1,3}[哥姐叔伯姨]", w) and zipf(w) < 3.2:
        if w[0] in "一二三四五六七八九十两几多老":
            return False
        return True
    if len(w) == 2 and w[0] in SURNAMES and zipf(w) < 2.2:
        return True
    if len(w) == 3 and w[0] in SURNAMES and zipf(w) < 2.5:
        return True
    if len(w) == 4 and w[:2] in COMPOUND_SURNAMES and zipf(w) < 2.5:
        return True
    if re.fullmatch(r"[大小][^哥姐]{1,2}哥", w) and zipf(w) < 3.0:
        return True
    if re.fullmatch(r"小[\u4e00-\u9fff]", w) and zipf(w) < 3.1:
        return True
    return False


def keep_strict(w: str, cfg: dict) -> str | None:
    if is_noise(w):
        return None
    if is_industry(w, cfg):
        return "industry"
    if is_place(w, cfg):
        return "place"
    if is_person_name(w, cfg):
        return "name"
    return None


def keep_broad(w: str, cfg: dict) -> str | None:
    """Larger set: drop only ultra-common lexicon; still useful before Typeless limits."""
    if is_noise(w) or not any("\u4e00" <= ch <= "\u9fff" for ch in w):
        return None
    # prefer explicit categories when matched
    cat = keep_strict(w, cfg)
    if cat:
        return cat
    z = zipf(w)
    if len(w) == 1:
        return "other" if z < 2.5 else None
    if len(w) == 2:
        return "other" if z < 3.15 else None
    if len(w) == 3:
        return "other" if z < 3.45 else None
    if len(w) == 4:
        return "other" if z < 3.8 else None
    return "other" if z < 4.1 else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-i", "--input", required=True, type=Path)
    ap.add_argument("-o", "--output", required=True, type=Path)
    ap.add_argument("--mode", choices=("strict", "broad"), default="strict")
    ap.add_argument("--config", type=Path, default=None)
    args = ap.parse_args()
    cfg = load_config(args.config)
    keep_fn = keep_strict if args.mode == "strict" else keep_broad

    rows = []
    for line in args.input.read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        word, freq, pinyin = parts[0], int(parts[1]), parts[2]
        cat = keep_fn(word, cfg)
        if cat:
            rows.append((word, freq, pinyin, cat))

    best: dict[str, tuple] = {}
    for row in rows:
        w = row[0]
        if w not in best or row[1] > best[w][1]:
            best[w] = row
    out_rows = sorted(best.values(), key=lambda x: (-x[1], x[0]))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        "word\tfreq\tpinyin\tcategory\n"
        + "\n".join(f"{w}\t{f}\t{p}\t{c}" for w, f, p, c in out_rows)
        + "\n",
        encoding="utf-8",
    )
    from collections import Counter

    c = Counter(r[3] for r in out_rows)
    print(f"OK kept={len(out_rows)} by_cat={dict(c)} -> {args.output}")


if __name__ == "__main__":
    main()
