# -*- coding: utf-8 -*-
"""从 Gemini 导出 JSON 的 chunks 里提取 base64 内嵌图片并落盘。"""
import os
import json
import base64
import re

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106\8\02_素材\实拍_20261110'
OUT = os.path.join(BASE, '_from_gemini_json')
os.makedirs(OUT, exist_ok=True)

found = []


def walk(o):
    if isinstance(o, dict):
        # Gemini 导出结构：inlineData / inline_data {mimeType, data}
        for k, v in o.items():
            if k in ('inlineData', 'inline_data') and isinstance(v, dict):
                data = v.get('data') or v.get('Data') or ''
                mime = v.get('mimeType') or v.get('mime_type') or 'image/png'
                if data and len(data) > 5000:
                    found.append((mime, data))
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
    elif isinstance(o, str):
        # 兜底：裸 base64 大串（PNG/JPEG 头特征）
        if len(o) > 20000 and re.fullmatch(r'[A-Za-z0-9+/=\s]+', o[:4000] or ''):
            found.append(('detect', o))


for name in ['实拍_20261110_文件01', '国际站商品深度优化规范']:
    p = os.path.join(BASE, name)
    d = json.load(open(p, encoding='utf-8-sig'))
    walk(d)

print('extracted images:', len(found))
ext_map = {'image/png': '.png', 'image/jpeg': '.jpg', 'image/webp': '.webp',
           'detect': '.bin'}
for i, (mime, data) in enumerate(found, 1):
    ext = ext_map.get(mime, '.bin')
    if ext == '.bin':
        # 探测头
        head = base64.b64decode(data[:64] + '==', validate=False)[:8]
        ext = '.png' if head[:4] == b'\x89PNG' else ('.jpg' if head[:2] == b'\xff\xd8' else '.bin')
    p = os.path.join(OUT, 'gem_img_%02d%s' % (i, ext))
    raw = base64.b64decode(data)
    with open(p, 'wb') as f:
        f.write(raw)
    print('  saved %s %7dKB' % (os.path.basename(p), len(raw) // 1024))
print('DONE ->', OUT)
