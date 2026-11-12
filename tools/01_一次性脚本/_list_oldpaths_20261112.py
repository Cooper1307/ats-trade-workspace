# -*- coding: utf-8 -*-
"""只读：摊开 P7 清单里「路径写旧了」的 21 条，逐条核实新位置真实存在。"""

import csv
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "04_审核记录", "03_报告与方案",
                   "清单_P7断链三栏_20261112.csv")

rows = [r for r in csv.DictReader(open(SRC, encoding="utf-8-sig"))
        if r["备注"] == "路径写旧了，有新位置"]

print("共 %d 条\n" % len(rows))
ok = 0
for i, r in enumerate(rows, 1):
    new = r["建议新路径"].strip()
    exists = os.path.isfile(os.path.join(ROOT, new.replace("/", os.sep)))
    src_exists = os.path.isfile(os.path.join(ROOT, r["引用方"].replace("/", os.sep)))
    if exists and src_exists:
        ok += 1
    print("%2d %s 新位置%s 引用方%s" % (
        i, "OK " if (exists and src_exists) else "跳过",
        "在" if exists else "缺", "在" if src_exists else "缺"))
    print("   源: " + r["引用方"])
    print("   旧: " + r["失效路径"][:110])
    print("   新: " + new[:110])
print("\n两边都在、可以直接改的：%d / %d" % (ok, len(rows)))
