# -*- coding: utf-8 -*-
"""只读盘点 03 图位目录：同名不同后缀文件的尺寸/大小/哈希，判断哪份是冗余副本。"""
import os
import glob
import hashlib
from PIL import Image

D = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204'
print('=== 图位相关目录 ===')
for root in sorted(set(os.path.dirname(p) for p in glob.glob(os.path.join(D, '**', '*.png'), recursive=True))):
    print(' ', os.path.relpath(root, D))

print('\n=== 全部 png 明细 ===')
rows = []
for p in sorted(glob.glob(os.path.join(D, '**', '*.png'), recursive=True)):
    try:
        with Image.open(p) as im:
            size = im.size
    except Exception:
        size = '?'
    h = hashlib.md5(open(p, 'rb').read()).hexdigest()[:10]
    rows.append((os.path.relpath(p, D), size, os.path.getsize(p) // 1024, h))
for r in rows:
    print('%-72s %-12s %5dKB %s' % (r[0], str(r[1]), r[2], r[3]))

print('\n=== 同 md5 重复组 ===')
from collections import defaultdict
g = defaultdict(list)
for r in rows:
    g[r[3]].append(r[0])
for h, fs in g.items():
    if len(fs) > 1:
        print(' DUP', h, fs)
