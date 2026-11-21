# -*- coding: utf-8 -*-
"""把 09 根目录图位里属于「品B」的成图归入品B 子目录（只移动白名单文件）。"""
import os
import shutil

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\09_pepsen供应商商品_1040084399376\03_产出'
SRC = os.path.join(BASE, '图位')
DST = os.path.join(BASE, '品B_深灰PU包胶轮_20261107', '图位')

FILES = [
    'ATS-DCW-PU_主图01_白底主视觉_v1_1000.png',
    'ATS-DCW-PU_主图02_正面全视_v1_1000.png',
    'ATS-DCW-PU_详情D1_参数表_v1_750.png',
    'ATS-DCW-PU_详情D2_尺寸图_v1_750.png',
    '品B_PU包胶轮_详情D4_去标场景_v1_750.png',
    '_对比_品B_去标前后.png',
]

os.makedirs(DST, exist_ok=True)
for name in FILES:
    s = os.path.join(SRC, name)
    d = os.path.join(DST, name)
    if not os.path.exists(s):
        print('SKIP(missing)', name)
        continue
    if os.path.exists(d):
        print('SKIP(exists)', name)
        continue
    shutil.move(s, d)
    print('MOVED', name)
print('--- 图位根目录剩余 ---')
for n in sorted(os.listdir(SRC)):
    print('  ', n)
print('--- 品B 图位 ---')
for n in sorted(os.listdir(DST)):
    print('  ', n)
