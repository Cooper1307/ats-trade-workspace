# -*- coding: utf-8 -*-
"""查主数据 ats_master.json 里指向不存在文件的路径。只读。"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scope_common import project_root

ROOT = project_root()
p = os.path.join(ROOT, "03_distilled", "data", "ats_master.json")
s = open(p, encoding="utf-8").read()
pat = re.compile(r'"([^"]*?(?:00_Inbox|04_审核记录|03_distilled|05_归档)/[^"]*?)"')
bad = []
for m in pat.finditer(s):
    v = m.group(1)
    if not os.path.exists(os.path.join(ROOT, v.replace("/", os.sep))):
        bad.append(v)
print(f"主数据里指向不存在文件的路径：{len(bad)} 处")
for b in bad:
    print("  " + b)
