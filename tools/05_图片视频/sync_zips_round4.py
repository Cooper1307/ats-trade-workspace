# -*- coding: utf-8 -*-
"""同步本轮（2026-11-11）修复的图进 13 个 AI Studio 包并重打包。

改动清单：
- 05 两张主图（BFS 钳白）
- 9 张白底图批量钳白（其中 09 品B D4 已回滚，不纳入同步）
- 04 D2 / 01-FSZ D2 矩形线框（上轮已同步，本轮再保底）
"""
import os
import glob
import shutil

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
OUT = os.path.join(BASE, '_AIStudio审校包_20261110')
NAMES = [
    'ATS-ORW10_主图01_白底侧视_v1_1000.png',
    'ATS-ORW10_主图02_白底正面_v1_1000.png',
    'ASTRA-PU_ORANGE_BORE_详情_白底_v1_750.png',
    'ASTRA-PU_ORANGE_BORE_主图_白底_v1_1000.png',
    'ATS-PUW8075-6204_详情D5_结构分解_EN_v1_750.png',
    'ASTRA-PU_详情D5_橙轮卖点_去标_v1_750.jpg',
    'ATS-S6204RS_主图04_红封正面_v1_1000.png',
    'ATS-S6204RS_主图03_白底45度_6204RS红封变体_v1_1000.png',
    'ATS-S6204RS_主图03_三只混装_v1_1000.png',
    'ASTRA-PU_GREEN_BACK_主图_白底_v1_1000.png',
    'ATS-SLT500_详情D2_尺寸图_v1_750.png',
    'ATS-FSZ_详情D2_尺寸示意_v1_750.png',
]
# 建立「basename -> 真实路径」索引（只取 03_产出/图位 下的）
index = {}
for p in glob.glob(os.path.join(BASE, '**', '03_产出', '**', '图位', '*'), recursive=True):
    if os.path.isfile(p) and os.path.basename(p) in NAMES:
        index.setdefault(os.path.basename(p), p)
print('源图索引:', len(index), '/', len(NAMES))

n = 0
for pkg in glob.glob(os.path.join(OUT, '*_AIStudio审校包_20261110')):
    if not os.path.isdir(pkg):
        continue
    for f in os.listdir(pkg):
        for name in NAMES:
            if f.endswith(name) and name in index:
                shutil.copy2(index[name], os.path.join(pkg, f))
                n += 1
print('synced:', n)
for pkg in glob.glob(os.path.join(OUT, '*_AIStudio审校包_20261110')):
    shutil.make_archive(pkg, 'zip', root_dir=pkg)
print('repacked')
