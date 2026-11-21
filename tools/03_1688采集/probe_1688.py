# -*- coding: utf-8 -*-
"""只读实测 1688 offer 页当前返回（基线），不写盘、不绕过、不臆造。
用于判断：是否仍需 scrapling 这类反反爬浏览器工具。
"""
import requests

URL = 'https://detail.1688.com/offer/1092282096319.html'
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                  '(KHTML, like Gecko) Chrome/124.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

def probe(tag, extra):
    h = dict(HEADERS); h.update(extra)
    try:
        r = requests.get(URL, headers=h, timeout=25, allow_redirects=True)
    except Exception as e:
        print('[%s] ERR %s: %s' % (tag, type(e).__name__, e))
        return
    txt = r.text
    enc = r.apparent_encoding or r.encoding
    flags = {
        'punish': '_____tmd_____' in r.url or 'punish' in r.url or '_____tmd_____' in txt,
        'captcha': any(k in txt for k in ('验证码', 'captcha', '安全验证', '滑块', 'nc_wrapper', '_____tmd_____/punish')),
        'login': any(k in txt for k in ('login.1688', '请登录', 'passport', 'loginSubmit')),
        'offer_title': any(k in txt for k in ('offerTitle', 'mod-detail', 'od-pc-', 'subject', 'sku')),
    }
    print('[%s] HTTP %s | final=%s' % (tag, r.status_code, r.url[:120]))
    print('       bytes=%d enc=%s flags=%s' % (len(r.content), enc, flags))
    # 打印 <title> 或前 200 字可读文本，判断到底是什么页
    import re
    m = re.search(r'<title[^>]*>(.*?)</title>', txt, re.S | re.I)
    print('       title=', (m.group(1).strip()[:120] if m else '(none)'))

probe('plain', {})
probe('with-referer-cookie', {
    'Referer': 'https://www.1688.com/',
    'Accept-Encoding': 'gzip, deflate',
})
print('DONE')
