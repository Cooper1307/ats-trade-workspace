# -*- coding: utf-8 -*-
"""把 P7 断链按引用方性质分三栏。只读，只落一份 CSV 清单。

分类口径全部取自 scope_common 的三份共用清单，不在本脚本另抄一份。
输出：04_审核记录/03_报告与方案/清单_P7断链三栏_20261112.csv

用法：python -X utf8 tools/01_一次性脚本/_p7_classify_20261112.py
"""

import csv
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import scope_common as sc

OUT = os.path.join(ROOT, "04_审核记录", "03_报告与方案",
                   "清单_P7断链三栏_20261112.csv")

# 别的会话正在写的目录。按硬约束不碰，也不算作「现在真要改」。
CONCURRENT = (
    "00_Inbox/2026年10月28日商品优化/",
    "00_Inbox/客户档案/",
    "00_Inbox/产品册/森佩理特扶手带/",
    "00_Inbox/whatsapp聊天记录/",
    "00_Inbox/20261105_UK_StoneArt",
    "00_Inbox/20261109_SWE120",
    "设计文件/", "06_Prompt/", ".codebuddy/plans/", ".codebuddy/automations/",
)


def get_p7():
    p = subprocess.run([sys.executable, "-X", "utf8",
                        os.path.join(ROOT, "tools", "pollution_scan.py"), "--json"],
                       cwd=ROOT, capture_output=True, text=True)
    d = json.loads(p.stdout.lstrip("\ufeff"))
    return d.get("P7", [])


def classify(item):
    src = item.split(" -> ", 1)[0].replace("\\", "/")
    if sc.is_redline(src) or "照录" in src or "whatsapp聊天记录/" in src:
        return "B_照录件锁死"
    # 排除标记统一从 scope_common 取（2026-11-12 收进 REFERENCE_SKIP_MARKS）
    if sc.is_reference_skip(src) or src.startswith("05_归档/"):
        return "A_当时的记录"
    return "C_真要改"


def build_name_index():
    """一次全仓遍历，建「文件名 → 所有相对路径」。只读。"""
    idx = {}
    skip_dirs = {".git", "node_modules", "__pycache__", ".git_old_20260921"}
    for cur, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for f in files:
            rel = os.path.relpath(os.path.join(cur, f), ROOT).replace("\\", "/")
            idx.setdefault(f, []).append(rel)
    return idx


def suggest(target, idx):
    """同名文件能不能唯一找到。找得到就是「路径写旧了」，不是真丢。"""
    name = os.path.basename(target.strip().replace("\\", "/"))
    hits = idx.get(name, [])
    if len(hits) == 1:
        return hits[0]
    if len(hits) > 1:
        # 多个同名：优先挑和原路径结尾最像的
        tail = target.strip().replace("\\", "/")[-40:]
        close = [h for h in hits if h.endswith(tail) or tail.endswith(os.path.basename(h))]
        return close[0] if len(close) == 1 else ""
    return ""


def main():
    items = get_p7()
    idx = build_name_index()
    rows = []
    for it in items:
        src, _, target = it.partition(" -> ")
        cat = classify(it)
        # C 类里若自己声明「历史留痕/保留不改」，单独标出来让人判，不自动改
        note = ""
        if cat == "C_真要改" and any(src.replace("\\", "/").startswith(c) for c in CONCURRENT):
            note = "并发在写，等收工"
        elif cat == "C_真要改" and ("历史留痕" in it or "保留不改" in it):
            note = "行内自称留痕，需人判"
        new_path = suggest(target, idx) if cat == "C_真要改" and not note else ""
        if new_path and new_path != target.strip().replace("\\", "/"):
            note = "路径写旧了，有新位置"
        rows.append({"分类": cat, "引用方": src.replace("\\", "/"),
                     "失效路径": target.strip(), "建议新路径": new_path, "备注": note})

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["分类", "引用方", "失效路径",
                                           "建议新路径", "备注"])
        w.writeheader()
        w.writerows(rows)

    from collections import Counter
    c = Counter(r["分类"] for r in rows)
    concurrent = sum(1 for r in rows if r["备注"] == "并发在写，等收工")
    old_path = sum(1 for r in rows if r["备注"] == "路径写旧了，有新位置")
    no_target = sum(1 for r in rows
                    if r["分类"] == "C_真要改" and not r["备注"])
    print(f"P7 共 {len(items)} 条，三栏清单已写 {os.path.relpath(OUT, ROOT)}")
    for k in ("A_当时的记录", "B_照录件锁死", "C_真要改"):
        print(f"  {k}: {c.get(k, 0)} 条")
    print(f"  C 类里并发在写、先别碰：{concurrent} 条")
    print(f"  C 类里路径写旧了、清单给了新位置：{old_path} 条")
    print(f"  C 类里找不到目标、需要人判：{no_target} 条（目标 ≤30）")
    print("\n找不到目标的前 12 条（只列，不改）：")
    for r in [x for x in rows
              if x["分类"] == "C_真要改" and not x["备注"]][:12]:
        print(f"  {r['引用方'][:58]}")
        print(f"      -> {r['失效路径'][:95]} {r['备注']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
