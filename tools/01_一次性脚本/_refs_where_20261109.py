# -*- coding: utf-8 -*-
"""看某个目录根层文件的引用集中在哪些文件里（决定替换脚本怎么写）。只读。"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from who_mentions import scan
from scope_common import project_root

ROOT = project_root()
d = sys.argv[1] if len(sys.argv) > 1 else "04_审核记录"
fs = sorted(f for f in os.listdir(os.path.join(ROOT, d))
            if os.path.isfile(os.path.join(ROOT, d, f)) and f != "00_索引.md")
res = scan(fs)

by_src = Counter()
bare = 0
full = 0
for f, r in res.items():
    for line in r["groups"]["ok"] + r["groups"]["active"]:
        src = line.split(":", 1)[0].replace("\\", "/")
        by_src[src] += 1
        if f"{d}/{f}" in line:
            full += 1
        else:
            bare += 1

print(f"{d}：{len(fs)} 件，引用行合计 {full + bare}（完整路径 {full} / 裸名 {bare}）")
print("\n引用最集中的 12 个引用方：")
for s, n in by_src.most_common(12):
    print(f"  {n:3d}  {s}")
