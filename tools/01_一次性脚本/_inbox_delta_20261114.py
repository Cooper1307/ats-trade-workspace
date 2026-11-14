# -*- coding: utf-8 -*-
"""只读：把 00_Inbox 根层现状与上次快照逐格对出来，看多出来的 34 件在哪。"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from scope_common import project_root
import folder_budget

assert os.path.normcase(ROOT) == os.path.normcase(project_root())

cur = folder_budget.measure()
snap = folder_budget.load_snapshot() or {}
old = snap.get("rooms", {}).get("00_Inbox")
print("快照里 00_Inbox =", old, "  现在 =", cur["rooms"].get("00_Inbox"))

base = os.path.join(ROOT, "00_Inbox")
files = sorted(f for f in os.listdir(base) if os.path.isfile(os.path.join(base, f)))
dirs = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)))
print("\n根层文件 %d 件：" % len(files))
for f in files:
    st = os.stat(os.path.join(base, f))
    import datetime
    t = datetime.datetime.fromtimestamp(st.st_mtime).strftime("%m-%d %H:%M")
    print("  %s  %7.1f KB  %s" % (t, st.st_size / 1024, f))

print("\n根层子格 %d 个（按最后修改时间倒序，前 18）：" % len(dirs))
items = []
for d in dirs:
    p = os.path.join(base, d)
    n = sum(len(fs) for _, _, fs in os.walk(p))
    mt = max([os.stat(p).st_mtime] +
             [os.stat(os.path.join(c, f)).st_mtime
              for c, _, fs in os.walk(p) for f in fs] or [0])
    items.append((mt, d, n))
import datetime
for mt, d, n in sorted(items, reverse=True)[:18]:
    t = datetime.datetime.fromtimestamp(mt).strftime("%m-%d %H:%M")
    print("  %s  %4d 件  %s" % (t, n, d))
print("\n合计：%d 文件 + %d 格 = %d" % (len(files), len(dirs), len(files) + len(dirs)))
