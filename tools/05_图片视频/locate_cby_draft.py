# -*- coding: utf-8 -*-
"""只读：定位搬运车草稿所属目录 + 查官方 ATS logo。"""
import os
import re
import glob
import html as html_mod

ROOT = r'd:\MyData\projects\01-活跃项目\07_外贸业务'
BATCH = os.path.join(ROOT, '00_Inbox', '2026年10月28日商品优化', '202611061106')

print('=== 批次 1-8 草稿里找搬运车线索 ===')
for n in ['1', '2', '3', '4', '5', '6', '7', '8']:
    hs = glob.glob(os.path.join(BATCH, n, '*.html'))
    if not hs:
        continue
    t = open(hs[0], encoding='utf-8', errors='ignore').read()
    m = re.search(r'(?:id|name)="productTitle"[^>]*?value="([^"]*)"', t)
    title = html_mod.unescape(m.group(1)) if m else '(none)'
    kws = {k: t.count(k) for k in ['81', '5 Ton', '5T', '2 Ton', '64', 'CBY',
                                   'Pallet Jack', 'Hand Forklift', 'Transpalet']}
    hit = {k: v for k, v in kws.items() if v}
    print('  dir %s | %s' % (n, title[:90]))
    print('     hits:', hit)

print('\n=== 全批次找 $81 / 5 Ton 草稿 ===')
for p in glob.glob(os.path.join(ROOT, '00_Inbox', '2026年10月28日商品优化', '**', '*.html'),
                   recursive=True):
    t = open(p, encoding='utf-8', errors='ignore').read()
    if re.search(r'value="81"|>81\s*<|\$81', t) or '5 Ton Pallet' in t or 'Hand Forklift' in t:
        print('  HIT', os.path.relpath(p, ROOT))

print('\n=== 官方 ATS logo 文件 ===')
for pat in ['**/ATS_logo.png', '**/ats_logo*', '**/*logo*.png']:
    fs = glob.glob(os.path.join(ROOT, pat), recursive=True)
    for f in fs[:10]:
        print('  ', os.path.relpath(f, ROOT), os.path.getsize(f) // 1024, 'KB')
print('DONE')
