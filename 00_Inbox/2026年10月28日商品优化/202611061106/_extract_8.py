# -*- coding: utf-8 -*-
"""只读：提取目录 8 草稿保存页的全部可序列化字段与图片清单。"""
import os
import re
import glob
import html as html_mod
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, '8')
hs = glob.glob(os.path.join(D, '*.html'))
print('html:', len(hs))
t = open(hs[0], encoding='utf-8', errors='ignore').read()
print('bytes:', len(t))

# 标题
for pat in [r'id="productTitle"[^>]*?value="([^"]*)"',
            r'name="productTitle"[^>]*?value="([^"]*)"']:
    m = re.search(pat, t)
    if m:
        print('TITLE:', html_mod.unescape(m.group(1)))
        print('TITLE len:', len(html_mod.unescape(m.group(1))))
        break
else:
    print('TITLE: (none)')

iid = sorted(set(re.findall(r'itemId=(\d+)', t)))
print('itemId:', iid)

# 所有带 value 的 input（过滤掉明显噪声）
print('--- inputs with value ---')
rows = []
for m in re.finditer(r'<input\b(?:"[^"]*"|[^>])*?>', t):
    tag = m.group(0)
    name = re.search(r'name="([^"]*)"', tag)
    idd = re.search(r'id="([^"]*)"', tag)
    val = re.search(r'value="([^"]*)"', tag)
    key = (name.group(1) if name else (idd.group(1) if idd else None))
    v = html_mod.unescape(val.group(1)) if val else ''
    if not key or not v.strip():
        continue
    if re.fullmatch(r'-?\d+', v) and abs(int(v)) < 1000:
        continue
    if key in ('fsb', 'IndexArea'):
        continue
    rows.append((key, v))
for k, v in rows[:80]:
    print('  %-40s = %s' % (k[:40], v[:110]))

# 页面文本里出现的关键数值/报错
print('--- 关键文本线索 ---')
for kw in ['55', '3500', '200', 'Wheelbase', 'Gradeability', '运费', '模版', '模板',
           '协商物流', '智能运费', '征品', '不符合要求', '质保', 'HS', '证书',
           '1000', '5.4', '5400', '2000', '1200', 'scissor', 'Scissor']:
    n = t.count(kw)
    if n:
        print('  %-16s x%d' % (kw, n))

# 图片
print('--- 图片 ---')
fd = os.path.join(D, 'Alibaba Manufacturer Directory - Suppliers, Manufacturers, Exporters & Importers_files')
for p in sorted(glob.glob(os.path.join(fd, '*'))):
    b = os.path.basename(p)
    if not b.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
        continue
    try:
        with Image.open(p) as im:
            sz = im.size
    except Exception:
        sz = ('?', '?')
    print('  %-64s %s %dKB' % (b[:64], sz, os.path.getsize(p) // 1024))
print('DONE')
