# -*- coding: utf-8 -*-
"""查两个大屋里，哪些根层文件被「照录件 / 红线区」提到（提到了就不能搬）。

只读。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from who_mentions import scan
from scope_common import project_root

ROOT = project_root()
LOCK = ("01_照录归档/", "02_主题照录/", "_网页AI交付包", "whatsapp聊天记录/",
        "焊象", "20261002_ATS_翻板运输车电动_", "01_原始素材/")


def refs_of(r):
    return [l.split(":", 1)[0].replace("\\", "/")
            for l in r["groups"]["ok"] + r["groups"]["active"]]


for d in ["04_审核记录", "03_distilled", "09_阿里后台AI知识库", "tools"]:
    fs = sorted(f for f in os.listdir(os.path.join(ROOT, d))
                if os.path.isfile(os.path.join(ROOT, d, f)) and f != "00_索引.md")
    res = scan(fs)
    locked, free = [], []
    for f, r in res.items():
        lk = [x for x in refs_of(r) if any(k in x for k in LOCK)]
        (locked if lk else free).append((f, len(lk), lk[0][-58:] if lk else ""))
    print("=== %s：共 %d 件 | 被照录件或红线区提到 %d（不能搬） | 其余 %d" %
          (d, len(fs), len(locked), len(free)))
    for f, n, x in locked[:5]:
        print("    %-52s %d 处 <- …%s" % (f[:52], n, x))
