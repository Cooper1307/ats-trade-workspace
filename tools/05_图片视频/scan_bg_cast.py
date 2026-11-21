# -*- coding: utf-8 -*-
"""只读：扫描全批图位成图，量化「近白非纯白」像素占比（底色偏灰 / inpaint 伪影）。"""
import os
import glob
import numpy as np
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
rows = []
for p in glob.glob(os.path.join(BASE, '**', '图位', '*.png'), recursive=True) + \
         glob.glob(os.path.join(BASE, '**', '图位', '*.jpg'), recursive=True):
    b = os.path.basename(p)
    if b.startswith(('_对比', '_tpl', '_dim_footer', 'T-', 'D1_spec_2000')):
        continue
    if any(x in p for x in ('_work', '_历史', '_1000派生', '版式模板', '_AIStudio审校包')):
        continue
    try:
        a = np.array(Image.open(p).convert('RGB')).astype(np.int16)
    except Exception:
        continue
    mn, mx = a.min(2), a.max(2)
    near = (mn >= 232) & (mx - mn <= 24) & (mx < 255)
    frac = 100.0 * near.mean()
    rows.append((frac, os.path.relpath(p, BASE), a.shape[:2]))
rows.sort(reverse=True)
print('图位成图总数:', len(rows))
print('\n近白非纯白占比 TOP 20（>0.5% 才需关注）:')
n = 0
for frac, rel, sz in rows:
    if frac > 0.5:
        print('  %5.2f%%  %-72s %s' % (frac, rel[:72], sz))
        n += 1
if n == 0:
    print('  (无超过 0.5% 的图)')
print('\n合计需关注:', n, '/', len(rows))
print('DONE')
