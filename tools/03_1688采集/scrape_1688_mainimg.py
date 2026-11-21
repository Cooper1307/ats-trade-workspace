# -*- coding: utf-8 -*-
r"""温和抓 10 号(offer 1092282096319)真实页主图 URL（scrapling Fetcher 默认指纹）。
- 长间隔重试，命中即停；遇 punish/captcha 跳过，不刷接口、不执行页面脚本、不绕过验证码。
- 只读解析主图 CDN 直链并下载到 10 号 02_素材/外采_20261109/（供核验，不直接进图位）。
- 输出 JSON 报告到 stdout；不写任何 md（文档由人工整理）。
"""
import sys
import os
import re
import json
import time
import html as htmlmod

PKG = r'D:\MyData\installations\scrapling_pkgs'
if PKG not in sys.path:
    sys.path.insert(0, PKG)
import requests  # noqa: E402
from scrapling.fetchers import Fetcher  # noqa: E402

URL = 'https://detail.1688.com/offer/1092282096319.html'
OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\10_pepsen供应商商品_1092282096319\02_素材\外采_20261109'


def is_real(body):
    return len(body) > 30000 and '_____tmd_____' not in body and 'punish' not in body.lower()


def body_of(page):
    b = getattr(page, 'body', None)
    return b.decode('utf-8', 'ignore') if isinstance(b, bytes) else (b if isinstance(b, str) else '')


def main_imgs(body):
    urls, seen = [], set()
    # 1688 主图常见字段
    for pat in [
        r'"imagePathList"\s*:\s*\[(.*?)\]',
        r'"originalImage"\s*:\s*"([^"]+)"',
        r'"mainImage"\s*:\s*"([^"]+)"',
        r'"imageURI"\s*:\s*"([^"]+)"',
    ]:
        for m in re.finditer(pat, body, re.S):
            chunk = m.group(1)
            for u in re.findall(r'(?:https?:)?//[^\s"\'<>\\]+?\.(?:jpg|jpeg|png|webp)', chunk, re.I):
                full = ('https:' + u) if u.startswith('//') else u
                full = htmlmod.unescape(full)
                # 去掉 1688 尺寸后缀，取原图
                full = re.sub(r'_\d+x\d+\.(jpg|jpeg|png|webp)$', r'.\1', full)
                if full not in seen and 'alicdn' in full:
                    seen.add(full); urls.append(full)
    # 兜底：全页 alicdn 图片
    if not urls:
        for u in re.findall(r'(?:https?:)?//[^\s"\'<>\\]+?\.(?:jpg|jpeg|png|webp)', body, re.I):
            full = ('https:' + u) if u.startswith('//') else u
            if 'alicdn' in full and full not in seen:
                seen.add(full); urls.append(full)
    return urls[:12]


def main():
    res = {'url': URL, 'tries': [], 'ok': False, 'downloaded': []}
    body = ''
    for i in range(1, 4):
        try:
            page = Fetcher.get(URL, timeout=30)
            body = body_of(page)
            h = dict(getattr(page, 'headers', {}) or {})
            real = is_real(body)
            res['tries'].append({'n': i, 'bytes': len(body), 'real': real,
                                 'b2c_auction': h.get('b2c_auction'),
                                 'at_autype': h.get('at_autype')})
            if real:
                res['ok'] = True
                m = re.search(r'<title[^>]*>(.*?)</title>', body, re.S | re.I)
                res['title'] = re.sub(r'\s+', ' ', htmlmod.unescape(re.sub(r'<[^>]+>', ' ', m.group(1)))).strip() if m else None
                res['main_img_urls'] = main_imgs(body)
                break
        except Exception as e:
            res['tries'].append({'n': i, 'err': type(e).__name__})
        time.sleep(6)
    if res['ok'] and res.get('main_img_urls'):
        os.makedirs(OUT, exist_ok=True)
        for j, u in enumerate(res['main_img_urls'][:8], 1):
            try:
                r = requests.get(u, timeout=25, headers={'User-Agent': 'Mozilla/5.0'})
                if r.status_code == 200 and len(r.content) > 3000:
                    fn = os.path.join(OUT, 'offer1092282096319_main_%02d.jpg' % j)
                    with open(fn, 'wb') as f:
                        f.write(r.content)
                    res['downloaded'].append({'file': os.path.basename(fn), 'url': u, 'bytes': len(r.content)})
            except Exception as e:
                res['downloaded'].append({'url': u, 'err': type(e).__name__})
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
