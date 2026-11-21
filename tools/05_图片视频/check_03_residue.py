# -*- coding: utf-8 -*-
"""只读：确认 03 目录是否仍有 .png / _1000.png 成对冗余，以及 _work 调试件规模。"""
import os
import glob
import hashlib

D = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位'

top = sorted(glob.glob(os.path.join(D, '*.png')))
print('顶层 png:', len(top))
pairs = []
for p in top:
    if p.endswith('_1000.png'):
        pairs.append(p)
print('顶层残留 _1000 派生件:', len(pairs))

arc = os.path.join(D, '_1000派生_归档_20261109')
print('归档目录存在:', os.path.isdir(arc), '| 归档件数:',
      len(glob.glob(os.path.join(arc, '*.png'))) if os.path.isdir(arc) else 0)

work = os.path.join(D, '_work')
if os.path.isdir(work):
    fs = glob.glob(os.path.join(work, '**', '*.png'), recursive=True)
    print('_work 调试件:', len(fs))
    dup1000 = [p for p in fs if p.endswith('_1000.png')]
    print('  其中 _1000 派生:', len(dup1000))
    # 检测同内容不同名（真冗余）
    hh = {}
    for p in fs:
        k = hashlib.md5(open(p, 'rb').read()).hexdigest()[:10]
        hh.setdefault(k, []).append(os.path.relpath(p, D))
    dups = [v for v in hh.values() if len(v) > 1]
    print('  同哈希重复组:', len(dups))
    for g in dups[:8]:
        print('   ', ' | '.join(g[:3]))
print('DONE')
