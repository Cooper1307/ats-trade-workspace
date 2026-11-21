# -*- coding: utf-8 -*-
r"""用 scrapling 抓 1688 offer 1092282096319 真实商品页（10 号商品身份核验）。

实测（2026-11-09）：
  - 裸 requests / web_fetch：_____tmd_____/punish 反爬页
  - Fetcher(impersonate='chrome')：多数被拦
  - Fetcher() 默认 curl_cffi 指纹：可命中真实页，但有随机性
  - StealthyFetcher(headless)：进 Captcha Interception
策略：FetcherSession 保持 cookie + 先访问首页预热 + 目标页重试；
     只读 GET，不登录、不刷接口、不执行页面脚本、不绕过验证码（遇 captcha 跳过该次）。
输出 JSON 到 stdout，不写盘（落盘由上层 md 台账人工整理，遵守"文档手写"纪律）。
"""
import sys
import re
import json
import time
import html as htmlmod

PKG = r'D:\MyData\installations\scrapling_pkgs'
if PKG not in sys.path:
    sys.path.insert(0, PKG)

from scrapling.fetchers import Fetcher, FetcherSession  # noqa: E402

URL = 'https://detail.1688.com/offer/1092282096319.html'
HOME = 'https://www.1688.com/'
MAX_TRY = 10


def is_real_page(body: str) -> bool:
    return len(body) > 30000 and '_____tmd_____' not in body \
        and 'punish' not in body.lower() and 'Captcha' not in body[:500]


def clean(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = htmlmod.unescape(s)
    return re.sub(r'\s+', ' ', s).strip()


def parse(body: str):
    out = {}
    m = re.search(r'<title[^>]*>(.*?)</title>', body, re.S | re.I)
    out['title_raw'] = clean(m.group(1)) if m else None
    for key in ('keywords', 'description'):
        m = re.search(r'<meta[^>]+name=["\']%s["\'][^>]+content=["\'](.*?)["\']' % key, body, re.S | re.I)
        if not m:
            m = re.search(r'<meta[^>]+content=["\'](.*?)["\'][^>]+name=["\']%s["\']' % key, body, re.S | re.I)
        out['meta_' + key] = clean(m.group(1))[:300] if m else None
    for key, pat in {
        'subject': r'"subject"\s*:\s*"([^"]{2,200})"',
        'offerId': r'"offerId"\s*:\s*"?(\d{6,})"?',
        'price': r'"price"\s*:\s*"?([\d.]+)"?',
        'unit': r'"unit"\s*:\s*"([^"]{1,20})"',
        'companyName': r'"companyName"\s*:\s*"([^"]{2,120})"',
        'loginId': r'"loginId"\s*:\s*"([^"]{1,80})"',
    }.items():
        m = re.search(pat, body)
        out[key] = m.group(1) if m else None
    imgs = re.findall(r'(https?:)?//[a-z0-9.\-]*\.(?:alicdn|1688)\.com/[^\s"\'<>\\]+\.(?:jpg|jpeg|png|webp)', body, re.I)
    seen, uniq = set(), []
    for u in imgs:
        full = ('https:' + u) if u.startswith('//') else u
        if full not in seen:
            seen.add(full); uniq.append(full)
    out['image_urls'] = uniq[:40]
    out['image_count'] = len(uniq)
    return out


def body_of(page):
    b = getattr(page, 'body', None)
    if isinstance(b, bytes):
        return b.decode('utf-8', 'ignore')
    return b if isinstance(b, str) else None


def main():
    result = {'url': URL, 'strategy': 'FetcherSession + home warmup + retry', 'tries': [], 'ok': False}
    # 预热：会话内先访问首页种 cookie
    with FetcherSession() as s:
        try:
            s.get(HOME, timeout=25)
            result['warmup'] = 'home 200'
        except Exception as e:
            result['warmup'] = 'home ERR %s' % type(e).__name__
        for i in range(1, MAX_TRY + 1):
            try:
                page = s.get(URL, timeout=30)
                body = body_of(page) or ''
                real = is_real_page(body)
                headers = dict(getattr(page, 'headers', {}) or {})
                result['tries'].append({
                    'n': i, 'bytes': len(body), 'real': real,
                    'b2c_auction': headers.get('b2c_auction'),
                    'at_autype': headers.get('at_autype'),
                })
                if real:
                    result['ok'] = True
                    result['parsed'] = parse(body)
                    break
            except Exception as e:
                result['tries'].append({'n': i, 'err': '%s: %s' % (type(e).__name__, str(e)[:120])})
            time.sleep(1.2)
    # 会话外再补几把：全局 Fetcher（复现上次成功的"预请求→裸请求"序列）
    if not result['ok']:
        result['fallback'] = 'module-level Fetcher sequence'
        for i in range(1, 5):
            try:
                Fetcher.get(URL, timeout=30, impersonate='chrome')  # 预热
                page = Fetcher.get(URL, timeout=30)                    # 裸指纹
                body = body_of(page) or ''
                real = is_real_page(body)
                result['tries'].append({'n': 'fb%d' % i, 'bytes': len(body), 'real': real})
                if real:
                    result['ok'] = True
                    result['parsed'] = parse(body)
                    break
            except Exception as e:
                result['tries'].append({'n': 'fb%d' % i, 'err': type(e).__name__})
            time.sleep(1.0)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
