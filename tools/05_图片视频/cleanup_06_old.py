# -*- coding: utf-8 -*-
"""清理 06 图位目录里编号错位（W01-W11）与不可用（PAIR_TEXT 含英文字样）的成图。
只删本脚本显式列出的文件，不做通配全删。
"""
import os

D = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\06_pepsen供应商商品_1062634423847\03_产出\图位'

targets = []
for i in range(1, 12):
    targets.append(f'ASTRA-PU_W{i:02d}_主图_白底_v1_1000.png')
    targets.append(f'ASTRA-PU_W{i:02d}_详情_白底_v1_750.png')
targets.append('ASTRA-PU_PAIR_TEXT_主图_白底_v1_1000.png')
targets.append('ASTRA-PU_PAIR_TEXT_详情_白底_v1_750.png')

removed = []
for name in targets:
    p = os.path.join(D, name)
    if os.path.exists(p):
        os.remove(p)
        removed.append(name)

print('removed', len(removed))
for n in removed:
    print(' -', n)
print('remaining:')
for n in sorted(os.listdir(D)):
    print('  ', n)
