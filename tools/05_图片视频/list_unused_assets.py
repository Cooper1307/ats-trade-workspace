# -*- coding: utf-8 -*-
"""只读：列出各目录 02_素材 下尚未进入图位的图片素材。"""
import os
import glob

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
DIRS = ['05_叉车轮辋_10寸OTR_13247139', '07_6204RS轴承_1602005862006',
        '08_pepsen供应商商品_1040636532392', '09_pepsen供应商商品_1040084399376',
        '10_pepsen供应商商品_1092282096319']

for d in DIRS:
    root = os.path.join(BASE, d)
    print('====', d)
    for p in sorted(glob.glob(os.path.join(root, '02_素材', '**', '*'), recursive=True)):
        if os.path.isfile(p) and p.lower().endswith(('.png', '.jpg', '.jpeg')):
            print('   ', os.path.relpath(p, root)[:100])
    used = sorted(glob.glob(os.path.join(root, '03_产出', '图位', '*.png'))) + \
        sorted(glob.glob(os.path.join(root, '03_产出', '图位', '*.jpg')))
    print('    图位现成:', len(used))
