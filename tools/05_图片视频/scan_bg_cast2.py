# -*- coding: utf-8 -*-
"""只读（v2）：区分「真背景偏灰」与「T3 斑马纹底色误报」。
口径：只算与图像四边连通的近白像素（BFS）——真背景是连通的；
T3 矢量表的 LIGHT 斑马纹被深蓝页眉/边框隔开，不连通 → 不计。
输出：真背景偏灰的图位（可安全 BFS 钳白）。"""
import os
import glob
import numpy as np
from PIL import Image
from collections import deque

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
THR = 232


def bg_frac(im):
    a = np.array(im.convert('RGB')).astype(np.int16)
    h, w = a.shape[:2]
    mn, mx = a.min(2), a.max(2)
    near = (mn >= THR) & (mx - mn <= 24) & (mx < 255)
    q = deque()
    seen = np.zeros((h, w), bool)
    for x in range(w):
        for y in (0, h - 1):
            if near[y, x] and not seen[y, x]:
                seen[y, x] = True; q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if near[y, x] and not seen[y, x]:
                seen[y, x] = True; q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny, nx] and near[ny, nx]:
                seen[ny, nx] = True; q.append((nx, ny))
    return 100.0 * seen.mean(), a


rows = []
for p in glob.glob(os.path.join(BASE, '**', '图位', '*.png'), recursive=True) + \
         glob.glob(os.path.join(BASE, '**', '图位', '*.jpg'), recursive=True):
    b = os.path.basename(p)
    if b.startswith(('_对比', '_tpl', '_dim_footer', 'T-', 'D1_spec_2000')):
        continue
    if any(x in p for x in ('_work', '_历史', '_1000派生', '版式模板', '_AIStudio审校包')):
        continue
    try:
        im = Image.open(p)
    except Exception:
        continue
    f, _ = bg_frac(im)
    rows.append((f, os.path.relpath(p, BASE), im.size))
rows.sort(reverse=True)
print('图位成图:', len(rows), '｜ 真背景偏灰（连通近白 >2%）:')
n = 0
for f, rel, sz in rows:
    if f > 2.0:
        print('  %5.2f%%  %-74s %s' % (f, rel[:74], sz))
        n += 1
print('需修复:', n)
print('DONE')
