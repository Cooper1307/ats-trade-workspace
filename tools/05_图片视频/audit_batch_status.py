# -*- coding: utf-8 -*-
"""只读盘点：批次目录下每个商品目录的 方案/核验/图位数 与主图/详情图明细。不改任何文件。"""
import os
import glob

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'

print('%-34s %-8s %-8s %-10s %-10s %s' % ('目录', '方案md', '核验md', '主图', '详情图', '图位子目录'))
for d in sorted(os.listdir(BASE)):
    p = os.path.join(BASE, d)
    if not os.path.isdir(p) or d in ('90_参考快照', '99_共用', '产品册', '202611061106'):
        continue
    plan = glob.glob(os.path.join(p, '**', '方案_*.md'), recursive=True)
    ver = glob.glob(os.path.join(p, '**', '核验_*.md'), recursive=True)
    mains = glob.glob(os.path.join(p, '**', '图位', '**', '*主图*.png'), recursive=True)
    mains = [m for m in mains if not os.path.basename(m).startswith('_')]
    details = glob.glob(os.path.join(p, '**', '图位', '**', '*详情*.png'), recursive=True)
    details = [m for m in details if not os.path.basename(m).startswith('_')]
    sub = [x for x in glob.glob(os.path.join(p, '**', '图位'), recursive=True)]
    print('%-34s %-8d %-8d %-10d %-10d %d' % (d[:34], len(plan), len(ver), len(mains), len(details), len(sub)))
    for m in sorted(mains):
        print('       MAIN  ', os.path.basename(m))
    for m in sorted(details):
        print('       DTL   ', os.path.basename(m))
print('\n--- 批次根散件 ---')
for f in sorted(os.listdir(BASE)):
    fp = os.path.join(BASE, f)
    if os.path.isfile(fp):
        print('  ', f)
