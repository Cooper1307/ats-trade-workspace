# -*- coding: utf-8 -*-
"""只读：把 21 条按「旧路径 → 新路径」与「引用方」汇总，供手写工具逐条改。"""

import csv
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "04_审核记录", "03_报告与方案",
                   "清单_P7断链三栏_20261112.csv")
rows = [r for r in csv.DictReader(open(SRC, encoding="utf-8-sig"))
        if r["备注"] == "路径写旧了，有新位置"]

by_pair = defaultdict(list)
for r in rows:
    by_pair[(r["失效路径"].strip(), r["建议新路径"].strip())].append(r["引用方"])

print("唯一映射 %d 组，共 %d 处\n" % (len(by_pair), len(rows)))
for i, ((old, new), srcs) in enumerate(sorted(by_pair.items()), 1):
    print("%d) 旧: %s" % (i, old))
    print("   新: %s" % new)
    print("   %d 个文件：" % len(srcs))
    for s in srcs:
        print("      " + s)
