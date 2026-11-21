# -*- coding: utf-8 -*-
"""只读盘点各目录已有主图/详情的编号，输出缺口。"""
import os
import re
import glob

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
DIRS = ['01_控制板_ATS-EC500', '02_滑板车胎_9.5-250', '03_PU承载轮_80x75-6204',
        '04_塞尔多瓦客户询盘', '05_叉车轮辋_10寸OTR_13247139', '06_pepsen供应商商品_1062634423847',
        '07_6204RS轴承_1602005862006', '08_pepsen供应商商品_1040636532392',
        '09_pepsen供应商商品_1040084399376', '10_pepsen供应商商品_1092282096319']

for d in DIRS:
    p = os.path.join(BASE, d, '03_产出')
    files = []
    for ext in ('*.png', '*.jpg'):
        files += glob.glob(os.path.join(p, '图位', ext))
        files += glob.glob(os.path.join(p, '图位', '*', ext))
        files += glob.glob(os.path.join(p, '图位', '*', '*', ext))
        # 拆品子目录：03_产出/品A_xxx/图位/*.png
        files += glob.glob(os.path.join(p, '*', '图位', ext))
    files = [f for f in files if not os.path.basename(f).startswith(('_对比', '_tpl', '_dim', 'T-'))]
    mains, dets, unnumbered = set(), set(), []
    for f in files:
        b = os.path.basename(f)
        for m in re.finditer(r'主图\s*0?(\d)', b):
            mains.add(int(m.group(1)))
        for m in re.finditer(r'详情D(\d)', b):
            dets.add(int(m.group(1)))
        # 无编号主图（如 ASTRA-PU_RED_BOLT_主图_白底_*.png）按文件名顺序补位 M1..M6
        if '主图' in b and not re.search(r'主图\s*0?\d', b):
            unnumbered.append(b)
    unnumbered.sort()
    for i, b in enumerate(unnumbered[:6], 1):
        if i not in mains:
            mains.add(i)
    miss_m = [i for i in range(1, 7) if i not in mains]
    miss_d = [i for i in range(1, 6) if i not in dets]
    print('%-34s 主图%s 缺M%s | 详情%s 缺D%s' % (
        d[:34], sorted(mains), miss_m, sorted(dets), miss_d),
        ('| 无编号主图 %d 张已按序补位' % len(unnumbered)) if unnumbered else '')
