# -*- coding: utf-8 -*-
"""只读：列出 21 处旧路径在每个文件里的原文行，供手写替换时精确匹配。"""

import csv
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "04_审核记录", "03_报告与方案",
                   "清单_P7断链三栏_20261112.csv")
rows = [r for r in csv.DictReader(open(SRC, encoding="utf-8-sig"))
        if r["备注"] == "路径写旧了，有新位置"]

by_file = defaultdict(set)
for r in rows:
    by_file[r["引用方"]].add(r["失效路径"].strip())

for f in sorted(by_file):
    p = os.path.join(ROOT, f.replace("/", os.sep))
    if not os.path.isfile(p):
        continue
    lines = open(p, encoding="utf-8").read().splitlines()
    print("--- " + f)
    for old in sorted(by_file[f]):
        hits = [(i + 1, l) for i, l in enumerate(lines) if old in l]
        for ln, line in hits[:2]:
            print("   L%-5d %s" % (ln, line.strip()[:185]))
        if len(hits) > 2:
            print("   … 共 %d 行" % len(hits))
