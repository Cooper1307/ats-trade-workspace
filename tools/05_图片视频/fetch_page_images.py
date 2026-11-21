# -*- coding: utf-8 -*-
"""从公开产品页抓取图片直链（只读探测，不自动下载）。"""
import sys
import re
import requests
from urllib.parse import urljoin

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}


def main(url, want=None):
    try:
        r = requests.get(url, timeout=25, headers=UA)
        print('status', r.status_code, 'len', len(r.text))
        html = r.text
    except Exception as e:
        print('ERR', str(e)[:120])
        return
    pat = re.compile(r'''<img[^>]+?(?:src|data-src|data-original)\s*=\s*["']([^"']+)["']''', re.I)
    imgs = pat.findall(html)
    imgs += re.findall(r'''["'](https?://[^"']+\.(?:jpg|jpeg|png|webp))["']''', html, re.I)
    seen = []
    for i in imgs:
        full = urljoin(url, i)
        if full in seen:
            continue
        seen.append(full)
        if want and not any(k in full.lower() for k in want):
            continue
        print(full[:160])


if __name__ == '__main__':
    u = sys.argv[1]
    kw = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    main(u, kw)
