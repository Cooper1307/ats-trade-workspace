# -*- coding: utf-8 -*-
"""复扫某批搬移件的引用残留。只读。

用法：python -X utf8 tools/_verify_move_20261109.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from who_mentions import scan
from _group_move_20261109 import GROUPS

plan = {k: v for k, v in GROUPS.items() if v}
res = scan(list(plan))
tot = 0
for f, r in res.items():
    act = [l for l in r["groups"]["active"]]
    if act:
        tot += len(act)
        print(f"  [{len(act)}] {f}")
        for l in act[:2]:
            print("       " + l[:150])
print(f"搬移件={len(plan)} 现役残留={tot}")
