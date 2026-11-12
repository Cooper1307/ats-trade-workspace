# -*- coding: utf-8 -*-
"""纯内存模拟「接手超预算」，验证两处检查会同时报。不改任何文件。"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import token_budget
import ux_verify

real = token_budget.measure()


def fake_measure():
    d = dict(real)
    d["handover_kb"] = 99.0   # 假装接手爆了
    return d


# 1) token_budget 自己的 --check 口径
token_budget.measure = fake_measure
over_tb = fake_measure()["handover_kb"] > token_budget.LIMIT_HANDOVER_KB

# 2) ux_verify gate4 会 import 到被替换后的 measure
results = []
orig_rec = ux_verify.rec
ux_verify.rec = lambda n, name, ok, detail: results.append((n, ok, detail))
try:
    ux_verify.gate4()
finally:
    ux_verify.rec = orig_rec
    token_budget.measure = real

g4 = [r for r in results if r[0] == 4]
print("token_budget 判超预算：", over_tb)
print("ux_verify 第 4 项：", "不通过" if g4 and not g4[0][1] else "通过（有问题）")
if g4:
    print("  读数：", g4[0][2][-90:])
print("结论：", "两个都报 ✅" if over_tb and g4 and not g4[0][1] else "口径仍不一致 ❌")
print("原读数未改动：", round(real["handover_kb"], 2), "KB")
