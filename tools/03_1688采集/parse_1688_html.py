# -*- coding: utf-8 -*-
r"""离线解析 10 号商品页 HTML（_offer_page.html），找产品主图与身份真值。
不联网、不改源 HTML，只打印。
"""
import os
import re
import json
import html as htmlmod

HTML = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\10_pepsen供应商商品_1092282096319\02_素材\外采_20261109\_offer_page.html'
with open(HTML, 'r', encoding='utf-8') as f:
    body = f.read()

print('bytes', len(body))

# 标题
m = re.search(r'<title[^>]*>(.*?)</title>', body, re.S | re.I)
print('TITLE:', re.sub(r'\s+', ' ', htmlmod.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip() if m else None)

# meta
for key in ('keywords', 'description'):
    m = re.search(r'<meta[^>]+name=["\']%s["\'][^>]+content=["\'](.*?)["\']' % key, body, re.S | re.I)
    if not m:
        m = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]+name=["\']%s["\']' % key, body, re.S | re.I)
    print('META %s:' % key, htmlmod.unescape(m.group(1))[:300] if m else None)

# 常见商品字段
print('\n=== 商品字段 ===')
for key in ['subject', 'offerId', 'companyName', 'memberId', 'loginId', 'price', 'unit',
            'imagePathList', 'summImage', 'mainImage', 'productName', 'categoryName',
            'title', 'sellerName']:
    ms = re.findall(r'"%s"\s*:\s*("(?:[^"\\]|\\.)*"|\[[^\]]{0,400}\]|\d+)' % key, body)
    vals = list(dict.fromkeys(ms))[:3]
    print('  %-16s %s' % (key, [v[:160] if isinstance(v, str) else v for v in vals]))

# 所有 alicdn / 1688 图片直链，按 host 分类
print('\n=== 图片直链（按域名） ===')
urls = re.findall(r'(?:https?:)?//[^\s"\'<>\\)]+?\.(?:jpg|jpeg|png|webp)(?:\?[^"\'\s<>]*)?', body, re.I)
byhost = {}
for u in urls:
    full = htmlmod.unescape(('https:' + u) if u.startswith('//') else u)
    host = re.match(r'https?://([^/]+)', full)
    host = host.group(1) if host else '?'
    byhost.setdefault(host, [])
    if full not in byhost[host]:
        byhost[host].append(full)
for host, us in byhost.items():
    print('  [%s] %d 张' % (host, len(us)))
    for u in us[:12]:
        print('     ', u[:150])

# 找 __INIT_DATA / globalData 里的产品图（常见 seller 主图域名 cbu01/sc04）
print('\n=== cbu01 / sc04 / img.alicdn 产品图候选（排除 24-64px 图标） ===')
prod = []
for u in sum(byhost.values(), []):
    if any(h in u for h in ('cbu01.alicdn', 'sc04.alicdn', 'img.alicdn')):
        if not re.search(r'_\d+x\d+', u) and not any(x in u for x in ('24x24', '32x32', '48x48', '64x64')):
            prod.append(u)
for u in prod[:30]:
    print('  ', u[:160])
print('  候选数', len(prod))
