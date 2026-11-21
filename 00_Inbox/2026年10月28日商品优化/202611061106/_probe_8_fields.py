# -*- coding: utf-8 -*-
"""只读：精确提取目录 8 的价格档、包装尺寸、属性全表、物流与质保控件。"""
import os
import re
import glob
import html as html_mod

BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, '8')
t = open(glob.glob(os.path.join(D, '*.html'))[0], encoding='utf-8', errors='ignore').read()


def strip(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html_mod.unescape(s)).strip()


print('=== 所有 input 的 name/value（含小数值，只过滤纯噪声） ===')
seen = set()
for m in re.finditer(r'<input\b(?:"[^"]*"|[^>])*?>', t):
    tag = m.group(0)
    nm = re.search(r'name="([^"]*)"', tag)
    idd = re.search(r'id="([^"]*)"', tag)
    vl = re.search(r'value="([^"]*)"', tag)
    k = nm.group(1) if nm else (idd.group(1) if idd else '(no name)')
    v = html_mod.unescape(vl.group(1)) if vl else ''
    if not v.strip() or v in ('[object Object]', ''):
        continue
    if re.fullmatch(r'-?\d+', v) and abs(int(v)) < 100 and k in ('', '(no name)'):
        continue
    sig = (k, v)
    if sig in seen:
        continue
    seen.add(sig)
    if len(v) > 90:
        continue
    print('  %-34s = %s' % (k[:34], v[:90]))

print('\n=== 属性表（td 成对） ===')
for m in re.finditer(r'<td[^>]*>([^<]{2,60})</td>\s*<td[^>]*>([^<]{1,80})</td>', t):
    a, b = strip(m.group(1)), strip(m.group(2))
    if a and b:
        print('  %-38s | %s' % (a[:38], b[:80]))

print('\n=== 价格 / 起订量 / 发货期线索 ===')
for kw in ['1件等于', 'minOrderQuantity', 'scprice', 'leadTime', '发货期', 'gmtDelivery', 'price']:
    n = t.count(kw)
    print('  %-24s x%d' % (kw, n))

print('\n=== 包装尺寸相关 name ===')
for m in re.finditer(r'name="([^"]*(?:ength|idth|eight|easure|Weight|pkg)[^"]*)"[^>]*?value="([^"]*)"', t, re.I):
    print('  %-34s = %s' % (m.group(1)[:34], m.group(2)[:60]))
print('DONE')
