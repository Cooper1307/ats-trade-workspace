# -*- coding: utf-8 -*-
r"""用 scrapling（隔离装于 D:\MyData\installations\scrapling_pkgs）实抓 1688 offer 页。
分级试 Fetcher / StealthyFetcher，如实记录每级能否突破 punish 反爬。
只读网络请求，不写盘、不登录、不刷接口、不绕过验证码（遇 captcha 即停并登记）。
"""
import sys
import re

PKG = r'D:\MyData\installations\scrapling_pkgs'
if PKG not in sys.path:
    sys.path.insert(0, PKG)

URL = 'https://detail.1688.com/offer/1092282096319.html'


def extract_html(page):
    """scrapling 响应对象取文本：依次试常见属性，全部只读。"""
    for attr in ('html', 'body', 'text', 'content', 'html_content'):
        v = getattr(page, attr, None)
        if isinstance(v, bytes):
            return v.decode('utf-8', 'ignore')
        if isinstance(v, str) and v:
            return v
    # Response.html 有时是 lxml/Selector 对象，再退一层
    v = getattr(page, 'html', None)
    if v is not None and not isinstance(v, (str, bytes)):
        for attr in ('text_content', 'raw_html', 'body'):
            w = getattr(v, attr, None)
            if isinstance(w, bytes):
                return w.decode('utf-8', 'ignore')
            if isinstance(w, str) and w:
                return w
    return None


def report(tag, status, final_url, html):
    if not html:
        print('[%s] status=%s | 取不到正文 (html/body/text 都空)' % (tag, status))
        return False
    low = html.lower()
    punish = ('_____tmd_____' in html) or ('punish' in (final_url or '').lower()) \
        or ("'action':'captcha'" in low) or ('"action":"captcha"' in low)
    captcha = any(k in html for k in ('验证码', 'captcha', '安全验证', '滑块', 'nc_wrapper', '_____tmd_____/punish'))
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.S | re.I)
    title = m.group(1).strip()[:120] if m else '(none)'
    clues = [k for k in ('offerTitle', 'subject', '"title"', 'od-pc-', 'sku',
                          'price', 'productName', 'imagePathList', 'offerId', '1688')
             if k in html]
    print('[%s] status=%s bytes=%d punish=%s captcha=%s' % (tag, status, len(html), punish, captcha))
    print('       final=%s' % (final_url or '')[:120])
    print('       title=%s' % title)
    print('       clues=%s' % clues[:12])
    ok = (not punish) and (not captcha) and len(html) > 15000
    print('       BREAKTHROUGH=%s' % ok)
    if len(html) < 3000:
        print('       ---正文前 600 字---')
        print('      ', html[:600].replace('\n', ' '))
    return ok


def final_url_of(page, default):
    for a in ('url', 'final_url', 'response_url'):
        v = getattr(page, a, None)
        if isinstance(v, str) and v:
            return v
    return default


print('scrapling import ...')
try:
    import scrapling
    print('  version', getattr(scrapling, '__version__', '?'), scrapling.__file__)
except Exception as e:
    print('  IMPORT FAIL', type(e).__name__, e)
    sys.exit(1)

# --- 1) Fetcher（curl_cffi TLS 指纹伪装 + 伪装 headers）---
try:
    from scrapling.fetchers import Fetcher
    print('\n=== Fetcher.get (impersonate chrome) ===')
    for imp in ('chrome', None):
        try:
            kw = {'timeout': 30}
            if imp:
                kw['impersonate'] = imp
            page = Fetcher.get(URL, **kw)
            html = extract_html(page)
            st = getattr(page, 'status', getattr(page, 'status_code', '?'))
            print('  impersonate=%s' % imp)
            report('Fetcher', st, final_url_of(page, URL), html)
        except Exception as e:
            print('  Fetcher.get(impersonate=%s) ERR %s %s' % (imp, type(e).__name__, str(e)[:200]))
except Exception as e:
    print('  Fetcher import ERR', type(e).__name__, e)

# --- 2) 属性探针：看清 Response 对象到底有什么 ---
try:
    from scrapling.fetchers import Fetcher
    pg = Fetcher.get(URL, timeout=30)
    print('\n=== Response 属性探针 ===')
    print('  type:', type(pg))
    print('  public attrs:', [a for a in dir(pg) if not a.startswith('_')][:40])
    for a in ('status', 'status_code', 'html', 'body', 'text', 'content', 'cookies', 'headers'):
        v = getattr(pg, a, '(missing)')
        if isinstance(v, str) and len(v) > 200:
            v = v[:200] + '...(len=%d)' % len(v)
        print('   %-12s -> %r' % (a, v if not isinstance(v, bytes) else ('bytes len=%d' % len(v))))
except Exception as e:
    print('  探针 ERR', type(e).__name__, str(e)[:200])

# --- 3) StealthyFetcher（真实浏览器指纹，需 chromium）---
try:
    from scrapling.fetchers import StealthyFetcher
    print('\n=== StealthyFetcher.fetch (headless 真实浏览器) ===')
    try:
        page = StealthyFetcher.fetch(URL, headless=True, network_idle=True, timeout=40000)
        html = extract_html(page)
        st = getattr(page, 'status', getattr(page, 'status_code', '?'))
        report('StealthyFetcher', st, final_url_of(page, URL), html)
    except Exception as e:
        print('  StealthyFetcher.fetch ERR', type(e).__name__, str(e)[:400])
except Exception as e:
    print('  StealthyFetcher not available:', type(e).__name__, str(e)[:160])

print('\nDONE')
