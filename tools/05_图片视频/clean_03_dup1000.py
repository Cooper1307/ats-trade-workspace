# -*- coding: utf-8 -*-
r"""03 图位去冗余：把 12 个 `_1000.png` 派生件挪进 `_1000派生_归档_20261109/`（只挪不删）。
保留 2000² 最终成品（图位对照说明 #1/#3 为最终输出，#2/#4 为其确定性缩放派生）。
"""
import os
import glob
import shutil

D = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位'
ARC = os.path.join(D, '_1000派生_归档_20261109')
os.makedirs(ARC, exist_ok=True)

moved, kept = [], 0
for p in sorted(glob.glob(os.path.join(D, '*_1000.png'))):
    base = os.path.basename(p)
    origin = base[:-9] + '.png'  # 去掉 _1000 再补 .png
    if not os.path.exists(os.path.join(D, origin)):
        print('SKIP(无2000原件)', base)
        continue
    shutil.move(p, os.path.join(ARC, base))
    moved.append(base)

print('MOVED', len(moved))
for m in moved:
    print('  ', m)
remaining = [os.path.basename(x) for x in sorted(glob.glob(os.path.join(D, '*.png')))]
print('图位顶层剩余', len(remaining))
for r in remaining:
    print('  ', r)
