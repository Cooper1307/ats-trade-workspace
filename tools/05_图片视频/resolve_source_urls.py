# -*- coding: utf-8 -*-
"""解析外采素材的逐图来源直链（按 MD5 反查本地文件）。

对 06 的 AstraRoll 素材：抓来源页源码 → 抽取 /d/file/p/*.jpg 候选直链 →
逐个下载取 MD5 → 与本地 10 张图 MD5 比对 → 输出一一对应的直链映射。
不匹配的文件如实标记 UNRESOLVED，不臆造。

用法：
  python -X utf8 resolve_source_urls.py
"""
import os
import re
import hashlib
import json
import requests

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
TARGETS = [
    {
        'dir': r'06_pepsen供应商商品_1062634423847\02_素材\外采_20261107',
        'page': 'https://www.astraroll.com/Roller-Wheel/PU-Roller-Wheel/PU-on-Aluminum-Core-Wheel-Supplier.html',
        'pattern': r'/d/file/p/[A-Za-z0-9_\-]+\.(?:jpg|jpeg|png|webp)',
        'out': r'06_pepsen供应商商品_1062634423847\02_素材\外采_20261107\_来源映射.json',
    },
    {
        'dir': r'04_塞尔多瓦客户询盘\02_素材\外采_20261107',
        'page': 'https://saxlift.com/lift-tables/single-scissor-lift-tables/il500x',
        'pattern': r'/Files/Images/Products/[A-Za-z0-9_\-]+\.(?:jpg|jpeg|png|JPG)',
        'out': r'04_塞尔多瓦客户询盘\02_素材\外采_20261107\_来源映射.json',
    },
]

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/124.0 Safari/537.36',
}


def md5_bytes(b):
    return hashlib.md5(b).hexdigest()


def md5_file(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def resolve(t):
    src_dir = os.path.join(BASE, t['dir'])
    local = {}
    for name in sorted(os.listdir(src_dir)):
        if name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')) and not name.startswith('_'):
            local[md5_file(os.path.join(src_dir, name))] = name
    print(f"[{t['dir']}] 本地图片 {len(local)} 张")

    r = requests.get(t['page'], headers=HEADERS, timeout=40)
    print('  page HTTP', r.status_code, len(r.text), 'chars')
    r.encoding = r.apparent_encoding or 'utf-8'
    candidates = []
    for m in re.finditer(t['pattern'], r.text):
        u = m.group(0)
        if u not in candidates:
            candidates.append(u)
    print('  源码中候选图片直链', len(candidates))

    root = t['page'].split('/Roller-Wheel')[0].split('/lift-tables')[0]
    found = {}
    diag = []
    for c in candidates:
        url = root + c
        try:
            resp = requests.get(url, headers=HEADERS, timeout=40)
        except Exception as e:
            print('  ERR', url, e)
            continue
        if resp.status_code != 200 or len(resp.content) < 2000:
            diag.append((c, resp.status_code, len(resp.content), None))
            continue
        h = md5_bytes(resp.content)
        size = None
        try:
            import io
            from PIL import Image
            with Image.open(io.BytesIO(resp.content)) as im:
                size = im.size
        except Exception:
            pass
        diag.append((c, resp.status_code, len(resp.content), size))
        if h in local:
            found[local[h]] = (url, 'md5')
            print('  MATCH', local[h], '<-', url, size)

    # MD5 未命中时（CDN 可能重编码），按尺寸唯一匹配兜底
    if len(found) < len(local):
        loc_size = {}
        for name in sorted(os.listdir(src_dir)):
            if name.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')) and not name.startswith('_'):
                from PIL import Image
                with Image.open(os.path.join(src_dir, name)) as im:
                    loc_size.setdefault(im.size, []).append(name)
        for c, code, ln, size in diag:
            if not size or code != 200:
                continue
            cands = loc_size.get(size, [])
            if len(cands) == 1 and cands[0] not in found:
                found[cands[0]] = (root + c, 'size_unique')
                print('  MATCH(size)', cands[0], '<-', root + c)

    result = {}
    for h, name in local.items():
        if name in found:
            result[name] = {'url': found[name][0], 'method': found[name][1]}
        else:
            result[name] = {'url': 'UNRESOLVED', 'method': None}
    out_path = os.path.join(BASE, t['out'])
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump({'page': t['page'], 'fetched_at': '2026-11-08', 'files': result},
                  f, ensure_ascii=False, indent=2)
    unresolved = [k for k, v in result.items() if v['url'] == 'UNRESOLVED']
    print('  已解析', len(found), '／未解析', len(unresolved), unresolved)
    print('  写出', out_path)


for t in TARGETS:
    try:
        resolve(t)
    except Exception as e:
        print('FAILED', t['dir'], type(e).__name__, e)
