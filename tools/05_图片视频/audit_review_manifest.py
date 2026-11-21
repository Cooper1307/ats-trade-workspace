# -*- coding: utf-8 -*-
"""只读：生成全批次图位成图清单（路径/尺寸/体积），供审查逐张识图。"""
import os
import glob
from PIL import Image

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
DIRS = ['01_控制板_ATS-EC500', '02_滑板车胎_9.5-250', '03_PU承载轮_80x75-6204',
        '04_塞尔多瓦客户询盘', '05_叉车轮辋_10寸OTR_13247139',
        '06_pepsen供应商商品_1062634423847', '07_6204RS轴承_1602005862006',
        '08_pepsen供应商商品_1040636532392', '09_pepsen供应商商品_1040084399376',
        '10_pepsen供应商商品_1092282096319']

SKIP_DIR = ('_work', '版式模板', '03_成图', '_1000派生_归档_20261109')
SKIP_PREFIX = ('_对比', '_tpl', '_dim_footer', 'T-', 'T_', 'SRC-', 'dbg_', 'grid_', 'V1_', 'V2_')


def is_slot(p):
    b = os.path.basename(p)
    rel = os.path.relpath(p, BASE).replace('\\', '/')
    if b.startswith(SKIP_PREFIX):
        return False
    for s in SKIP_DIR:
        if s in rel:
            return False
    return True


rows = []
for d in DIRS:
    root = os.path.join(BASE, d, '03_产出')
    for ext in ('*.png', '*.jpg', '*.jpeg'):
        for p in glob.glob(os.path.join(root, '**', ext), recursive=True):
            if not is_slot(p):
                continue
            if os.sep + '图位' + os.sep not in p:
                continue
            try:
                with Image.open(p) as im:
                    w, h = im.size
            except Exception:
                w = h = 0
            rows.append((os.path.relpath(p, BASE), w, h, os.path.getsize(p) // 1024))

for r in sorted(rows):
    print('%-88s %-11s %5dKB' % (r[0][:88], '%dx%d' % (r[1], r[2]), r[3]))
print('TOTAL', len(rows))
