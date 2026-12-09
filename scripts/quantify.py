#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""中文文本文风量化工具。零第三方依赖。

用法：
    python quantify.py profile draft.md
    python quantify.py profile draft.md --json
    python quantify.py compare draft.md final.md

profile  输出单篇文本的量化画像（句长、段落、连接词、判断词、标点习惯）。
compare  对比两篇文本，输出差异表，用于改稿闭环（初稿 vs 终稿）。
"""

import argparse
import json
import re
import statistics
import sys

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
SENT_SPLIT_RE = re.compile(r"[。！？!?]+")
PARA_SPLIT_RE = re.compile(r"\n\s*")

# Markdown 结构与占位标记不计入文风统计：小标题、列表符号、[待补：...] 占位、反引号
MD_HEADING_RE = re.compile(r"(?m)^#{1,6}\s.*$")
MD_LIST_RE = re.compile(r"(?m)^\s*(?:[-*+]|\d+\.)\s+")
PLACEHOLDER_RE = re.compile(r"\[待补[^\]]*\]")
BACKTICK_RE = re.compile(r"`")

CONNECTORS = [
    "因此", "所以", "因而", "故而", "从而", "由此", "基于此",
    "然而", "但是", "可是", "反之", "相反", "与之相对",
    "此外", "另外", "同时", "与此同时", "进而",
    "首先", "其次", "再次", "最后",
    "总之", "综上", "可见", "换言之", "也就是说", "不仅如此",
]

JUDGE_LOW = ["可能", "或许", "也许", "恐怕", "大概", "大致", "似乎",
             "有待", "尚需", "未必", "不一定", "倾向于", "至少"]
JUDGE_MID = ["应当", "应该", "一般而言", "通常", "往往", "大体上", "有助于", "表明"]
JUDGE_HIGH = ["显然", "必然", "无疑", "毫无疑问", "不言而喻", "必定",
              "证明", "充分说明", "恰恰说明", "正是在于"]

FIRST_PERSON = ["本文", "笔者", "我们", "我"]

PUNCT = {"冒号": "：", "分号": "；", "问号": "？", "顿号": "、",
         "破折号": "——", "左括号": "（", "左引号": "“"}


def read_text(path):
    if path == "-":
        data = sys.stdin.buffer.read()
    else:
        with open(path, "rb") as f:
            data = f.read()
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def split_sentences(text):
    out = []
    for chunk in SENT_SPLIT_RE.split(text):
        for line in chunk.split("\n"):
            line = line.strip()
            if line:
                out.append(line)
    return out


def split_paragraphs(text):
    return [p.strip() for p in PARA_SPLIT_RE.split(text) if p.strip()]


def count_terms(text, terms):
    hits = {}
    for t in terms:
        n = text.count(t)
        if n:
            hits[t] = n
    return hits


def strip_markdown(text):
    text = MD_HEADING_RE.sub("", text)
    text = MD_LIST_RE.sub("", text)
    text = PLACEHOLDER_RE.sub("", text)
    text = BACKTICK_RE.sub("", text)
    return text


def profile(text):
    text = strip_markdown(text)
    chinese_chars = len(CJK_RE.findall(text))
    visible_chars = len(re.sub(r"\s", "", text))
    sentences = split_sentences(text)
    paragraphs = split_paragraphs(text)
    sent_lens = [len(re.sub(r"\s", "", s)) for s in sentences] or [0]
    para_lens = [len(re.sub(r"\s", "", p)) for p in paragraphs] or [0]

    low = count_terms(text, JUDGE_LOW)
    mid = count_terms(text, JUDGE_MID)
    high = count_terms(text, JUDGE_HIGH)
    fp = count_terms(text, ["本文", "笔者", "我们"])
    wo = len(re.findall(r"我(?!们)", text))
    if wo:
        fp["我（单数）"] = wo

    per_k = (lambda n: round(n / chinese_chars * 1000, 2)) if chinese_chars else (lambda n: 0.0)

    long_attr = sum(1 for s in sentences if s.count("的") >= 3)
    de_total = text.count("的")

    n_sent = len(sentences)
    short_ratio = round(sum(1 for x in sent_lens if x <= 15) / n_sent, 3) if n_sent else 0.0
    long_ratio = round(sum(1 for x in sent_lens if x >= 45) / n_sent, 3) if n_sent else 0.0

    return {
        "字数": {
            "中文字数": chinese_chars,
            "可见字符数": visible_chars,
            "句数": len(sentences),
            "段数": len(paragraphs),
        },
        "句长": {
            "均值": round(statistics.mean(sent_lens), 1),
            "标准差": round(statistics.pstdev(sent_lens), 1) if len(sent_lens) > 1 else 0.0,
            "最短": min(sent_lens),
            "最长": max(sent_lens),
            "短句占比（≤15字）": short_ratio,
            "长句占比（≥45字）": long_ratio,
        },
        "段长": {
            "均值": round(statistics.mean(para_lens), 1),
            "最短": min(para_lens),
            "最长": max(para_lens),
        },
        "连接词": {
            "总数": sum(text.count(t) for t in CONNECTORS),
            "每千字": per_k(sum(text.count(t) for t in CONNECTORS)),
            "明细": count_terms(text, CONNECTORS),
        },
        "判断词": {
            "弱（可能/或许）": sum(low.values()),
            "中（应当/通常）": sum(mid.values()),
            "强（显然/无疑）": sum(high.values()),
            "弱每千字": per_k(sum(low.values())),
            "强每千字": per_k(sum(high.values())),
            "明细": {"弱": low, "中": mid, "强": high},
        },
        "人称": {"第一人称": fp, "第一人称每千字": per_k(sum(fp.values()))},
        "标点": {name: text.count(ch) for name, ch in PUNCT.items()},
        "的": {
            "总数": de_total,
            "每句": round(de_total / max(len(sentences), 1), 2),
            "长定语句数（≥3个「的」）": long_attr,
            "长定语句占比": round(long_attr / max(len(sentences), 1), 3),
        },
    }


def fmt_value(v):
    if isinstance(v, float):
        return f"{v:g}"
    return str(v)


def _print_mapping(d, indent):
    pad = "  " * indent
    for k, v in d.items():
        if isinstance(v, dict):
            if not v:
                print(f"{pad}{k}: -")
            elif all(not isinstance(iv, (dict, list)) for iv in v.values()):
                inner = "  ".join(f"{ik}×{iv}" for ik, iv in sorted(v.items(), key=lambda x: -x[1]))
                print(f"{pad}{k}: {inner}")
            else:
                print(f"{pad}{k}:")
                _print_mapping(v, indent + 1)
        else:
            print(f"{pad}{k}: {fmt_value(v)}")


def print_profile(name, p):
    print(f"\n===== {name} =====")
    for section, values in p.items():
        print(f"\n[{section}]")
        _print_mapping(values, 1)


def compare(pa, pb, name_a="A", name_b="B"):
    rows = []

    def walk(a, b, prefix=""):
        for k in a:
            key = f"{prefix}.{k}" if prefix else k
            va, vb = a[k], (b or {}).get(k)
            if isinstance(va, dict):
                walk(va, vb or {}, key)
                continue
            if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
                delta = vb - va
                pct = (delta / va * 100) if va else None
                rows.append((key, va, vb, delta, pct))

    def short(s):
        s = str(s).replace("\\", "/").split("/")[-1]
        return s if len(s) <= 10 else s[:9] + "…"

    walk(pa, pb)
    na, nb = short(name_a), short(name_b)
    print(f"\n===== 对比：{name_a} → {name_b} =====")
    print(f"{'指标':<26}{na:>11}{nb:>11}{'变化':>10}{'幅度':>9}")
    print("-" * 67)
    for key, va, vb, delta, pct in rows:
        sign = "+" if delta > 0 else ""
        pct_s = "—" if pct is None else f"{sign}{pct:.0f}%"
        print(f"{key:<26}{fmt_value(va):>11}{fmt_value(vb):>11}"
              f"{sign + fmt_value(round(delta, 2)):>10}{pct_s:>9}")
    print("\n提示：句长均值、段长均值、连接词每千字、弱/强判断词每千字，"
              "这四项最值得关注——它们是文风漂移的主要信号。")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    ap = argparse.ArgumentParser(description="中文文本文风量化")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("profile", help="输出单篇文本的量化画像")
    p1.add_argument("path", help="文本文件路径，- 表示从 stdin 读取")
    p1.add_argument("--json", action="store_true", help="以 JSON 输出")

    p2 = sub.add_parser("compare", help="对比两篇文本")
    p2.add_argument("a", help="基准文本（通常是初稿）")
    p2.add_argument("b", help="对照文本（通常是使用者改定的终稿）")
    p2.add_argument("--json", action="store_true", help="以 JSON 输出")

    args = ap.parse_args()

    if args.cmd == "profile":
        p = profile(read_text(args.path))
        if args.json:
            print(json.dumps(p, ensure_ascii=False, indent=2))
        else:
            print_profile(args.path, p)
    else:
        pa, pb = profile(read_text(args.a)), profile(read_text(args.b))
        if args.json:
            print(json.dumps({"a": pa, "b": pb}, ensure_ascii=False, indent=2))
        else:
            compare(pa, pb, args.a, args.b)


if __name__ == "__main__":
    main()
