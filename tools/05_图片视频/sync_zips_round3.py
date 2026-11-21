# -*- coding: utf-8 -*-
"""同步本轮修好的 4 张图进 13 个 AI Studio 包并重打包。"""
import os
import glob
import shutil

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
OUT = os.path.join(BASE, '_AIStudio审校包_20261110')
FIXED = [
    ('04_塞尔多瓦客户询盘', 'ATS-SLT500_详情D2_尺寸图_v1_750.png'),
    ('01_控制板_ATS-EC500', 'ATS-FSZ_详情D2_尺寸示意_v1_750.png'),
    ('05_叉车轮辋_10寸OTR_13247139', 'ATS-ORW10_主图01_白底侧视_v1_1000.png'),
    ('05_叉车轮辋_10寸OTR_13247139', 'ATS-ORW10_主图02_白底正面_v1_1000.png'),
]
sources = []
for d, name in FIXED:
    p = os.path.join(BASE, d, '03_产出', '图位', name)
    if os.path.isfile(p):
        sources.append((name, p))
n = 0
for pkg in glob.glob(os.path.join(OUT, '*_AIStudio审校包_20261110')):
    if not os.path.isdir(pkg):
        continue
    for f in os.listdir(pkg):
        for name, src in sources:
            if f.endswith(name):
                shutil.copy2(src, os.path.join(pkg, f))
                n += 1
print('synced:', n)
for pkg in glob.glob(os.path.join(OUT, '*_AIStudio审校包_20261110')):
    shutil.make_archive(pkg, 'zip', root_dir=pkg)
print('repacked')
