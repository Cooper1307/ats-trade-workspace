# -*- coding: utf-8 -*-
r"""命中真实页时把 HTML 存本地（后续离线解析，避免反复请求触发风控）。
只读 GET，成功即停，遇 punish 跳过。
"""
import sys
import os
import json
import time

PKG = r'D:\MyData\installations\scrapling_pkgs'
if PKG not in sys.path:
    sys.path.insert(0, PKG)
from scrapling.fetchers import Fetcher  # noqa: E402

URL = 'https://detail.1688.com/offer/1092282096319.html'
OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\10_pepsen供应商商品_1092282096319\02_素材\外采_20261109\_offer_page.html'


def main():
    res = {'tries': [], 'ok': False}
    for i in range(1, 5):
        try:
            page = Fetcher.get(URL, timeout=30)
            b = getattr(page, 'body', b'')
            body = b.decode('utf-8', 'ignore') if isinstance(b, bytes) else (b or '')
            real = len(body) > 30000 and '_____tmd_____' not in body and 'punish' not in body.lower()
            res['tries'].append({'n': i, 'bytes': len(body), 'real': real})
            if real:
                os.makedirs(os.path.dirname(OUT), exist_ok=True)
                with open(OUT, 'w', encoding='utf-8') as f:
                    f.write(body)
                res['ok'] = True
                res['saved'] = OUT
                res['bytes'] = len(body)
                break
        except Exception as e:
            res['tries'].append({'n': i, 'err': type(e).__name__})
        time.sleep(5)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
