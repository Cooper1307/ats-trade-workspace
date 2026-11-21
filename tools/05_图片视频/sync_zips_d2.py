# -*- coding: utf-8 -*-
"""把修复后的 4 张 D2 同步进 13 个 AI Studio 包（包内为修前版），并重打 zip。"""
import os
import glob
import shutil
import re

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
OUT = os.path.join(BASE, '_AIStudio审校包_20261110')
FIXED = {
    'ATS-FBC12V_详情D2_尺寸示意_v1_750.png': '1',
    'ATS-SLP15_详情D2_尺寸示意_v1_750.png': '2',
    'ATS-MLT200_详情D2_尺寸示意_v1_750.png': '3',
    'ATS-ICJ_详情D2_尺寸示意_v1_750.png': '6',
}
n = 0
for pkg in glob.glob(os.path.join(OUT, '*_AIStudio审校包_20261110')):
    if not os.path.isdir(pkg):
        continue
    for f in os.listdir(pkg):
        for key, d in FIXED.items():
            # 包内名带前缀 成图_detail-NN_，按尾部原名匹配
            if not f.endswith(key):
                continue
            src = os.path.join(BASE, '202611061106', d, '03_产出', '图位', key)
            if not os.path.isfile(src):
                continue
            shutil.copy2(src, os.path.join(pkg, f))
            n += 1
print('synced files:', n)
for pkg in glob.glob(os.path.join(OUT, '*_AIStudio审校包_20261110')):
    shutil.make_archive(pkg, 'zip', root_dir=pkg)
print('repacked all')
