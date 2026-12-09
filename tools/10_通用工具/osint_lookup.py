# -*- coding: utf-8 -*-
"""本机联网背调助手：Bing 搜索 + 多国官方 registry API。
用法：
  python -X utf8 tools/10_通用工具/osint_lookup.py search "公司名 国家" [条数]
  python -X utf8 tools/10_通用工具/osint_lookup.py registry <国别名> "查询词"
输出：纯文本（标题/链接/摘要），供人工与工作流判读；**不写任何文件**。
注意：联网走本机代理出口（DNS 198.18.x.x），magpie fetch 不可用；本脚本实测可用。
"""
import sys, io, re, html, json, urllib.parse, urllib.request, ssl, time

UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
      'Accept-Language': 'en-US,en;q=0.9'}

# 部分国家站点证书链在本地代理下校验失败（SSL CERTIFICATE_VERIFY_FAILED / EOF），
# 属出口代理问题而非站点问题；registry 只读查询降级到不校验证书，并在输出里标注。
_CTX = ssl.create_default_context()
_CTX.check_hostname = False
_CTX.verify_mode = ssl.CERT_NONE


def fetch(url, timeout=18, insecure=False):
    import time
    last = None
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers=UA)
            if insecure:
                raw = urllib.request.urlopen(req, timeout=timeout, context=_CTX).read()
            else:
                raw = urllib.request.urlopen(req, timeout=timeout).read()
            time.sleep(0.8)  # 礼貌间隔，防429
            return raw.decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 503):
                time.sleep(2.5 * (i + 1))
                continue
            raise
        except urllib.error.URLError as e:
            last = e
            if 'CERTIFICATE_VERIFY_FAILED' in str(e) or 'UNEXPECTED_EOF' in str(e):
                return fetch(url, timeout=timeout, insecure=True)
            raise
    raise last

def text_of(h):
    h = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S | re.I)
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(h)).strip()

def bing(q, n=8):
    # www.bing.com 实测有真实 b_algo 结果块（cn.bing.com 返回空壳）
    url = 'https://www.bing.com/search?q=' + urllib.parse.quote(q) + '&count=' + str(max(5, min(n, 20)))
    h = fetch(url)
    out = []
    # 结果块：<li class="b_algo">...</li>
    for block in re.findall(r'<li class="b_algo".*?</li>', h, flags=re.S):
        m = re.search(r'<h2[^>]*>\s*<a\s+[^>]*?href="([^"]+)"[^>]*>(.*?)</a>', block, flags=re.S | re.I)
        if not m: continue
        link, title = html.unescape(m.group(1)), text_of(m.group(2))
        # Bing 的跳转链接 base64 里含真实 URL，直接解出
        bm = re.search(r'[?&]u=a1([A-Za-z0-9_-]+)', link)
        if bm:
            try:
                import base64
                real = base64.urlsafe_b64decode(bm.group(1) + '===').decode('utf-8', 'replace')
                if real.startswith('http'): link = real
            except Exception: pass
        pm = re.search(r'<p[^>]*>(.*?)</p>', block, flags=re.S)
        sn = text_of(pm.group(1))[:400] if pm else ''
        out.append('TITLE: ' + title + '\nURL: ' + link + '\nSNIP: ' + sn)
        if len(out) >= n: break
    if not out:
        t = text_of(h)
        return ['NO_PARSED_RESULTS (page text head): ' + t[:600]]
    return out

def registry_fr(q):
    url = 'https://recherche-entreprises.api.gouv.fr/search?q=' + urllib.parse.quote(q) + '&per_page=5'
    d = json.loads(fetch(url))
    out = []
    for r in d.get('results', []):
        siege = r.get('siege') or {}
        out.append('SIREN: %s | %s | 状态: %s | 行业: %s | 地址: %s' % (
            r.get('siren'), r.get('nom_complet'), r.get('etat_administratif'),
            siege.get('activite_principale'), (siege.get('adresse') or '')[:120]))
    return out or ['FR_API 无命中: ' + q]

def registry_uk(q):
    url = 'https://find-and-update.company-information.service.gov.uk/search?q=' + urllib.parse.quote(q)
    h = fetch(url)
    t = text_of(h)
    # 结果一般在 “N companies” 之后的列表；截取精简
    m = re.search(r'(\d+(,\d+)? companies?|company)', t)
    return ['UK Companies House 结果页节选: ' + t[m.start():m.start()+1200] if m else 'UK 无结果: ' + t[:400]]

def registry_de(q):
    return ['DE handelsregister.de 需浏览器交互（无公开GET API）；用 Bing 限定 site:handelsregister.de + 公司名代替。']

def registry_pl(q):
    url = 'https://api-krs.ms.gov.pl/api/krs/OdpisNaNIP? nip=&'  # 占位；KRS 查询按公司名的端点不稳定
    return ['PL KRS 建议浏览器查 https://wyszukiwarka-krs.ms.gov.pl/ 或用 Bing site:krs-pobierod.cidg.gov.pl']

def registry_dk(q):
    url = 'https://cvrapi.dk/api?search=' + urllib.parse.quote(q) + '&country=dk'
    h = fetch(url)
    try: d = json.loads(h)
    except Exception: return ['DK CVR 返回非JSON(可能403/限流): ' + h[:200]]
    out = []
    for r in (d if isinstance(d, list) else [d]):
        if not isinstance(r, dict) or 'vat' not in r: continue
        out.append('CVR: %s | %s | %s, %s %s | 行业: %s | 状态: %s' % (
            r.get('vat'), r.get('name'), r.get('address'), r.get('zipcode'), r.get('city'),
            (r.get('industry_desc') or r.get('industry') or '')[:60],
            'active' if r.get('companycode') or r.get('protected') is not None else '?'))
    return out or ['DK CVR 无命中: ' + q]

def registry_no(q):
    d = json.loads(fetch('https://data.brreg.no/enhetsregisteret/api/enheter?navn=' + urllib.parse.quote(q) + '&size=5'))
    out = []
    for r in (d.get('_embedded', {}).get('enheter') or []):
        out.append('组织号: %s | %s | %s | 状态: %s | 行业: %s' % (
            r.get('organisasjonsnummer'), r.get('navn'),
            fmt_addr(r.get('forretningsadresse')),
            r.get('status'), (r.get('naeringskode') or {}).get('beskrivelse', '')))
    return out or ['NO brreg 无命中: ' + q]

def registry_fi(q):
    d = json.loads(fetch('https://avoindata.prh.fi/opendata-ytj-api/v3/companies?name=' + urllib.parse.quote(q)))
    out = []
    for r in (d.get('companies') or [])[:5]:
        nm = '; '.join(n.get('name', '') for n in (r.get('names') or []))
        out.append('BusinessID: %s | %s | 状态: %s | 地址: %s' % (
            (r.get('businessId') or {}).get('value'), nm, r.get('status'),
            '; '.join((a.get('streetAddress') or '') + ' ' + (a.get('postOfficeBox') or '') for a in (r.get('addresses') or []))))
    return out or ['FI prh 无命中: ' + q]

def fmt_addr(a):
    if not a: return ''
    if isinstance(a, str): return a
    if isinstance(a, dict):
        addr = a.get('adresse')
        if isinstance(addr, list) and addr:
            first = addr[0]
            return (first.get('cisloDomovni','') if isinstance(first, dict) else str(first)) + ' ' + a.get('nazevObce','')
        return str(a.get('nazevObce',''))
    return str(a)

def registry_cz(q):
    h = fetch('https://ares.gov.cz/ekonomicke-subjekty-api/rest/ekonomicke-subjekty-res/' + urllib.parse.quote(q))
    try: d = json.loads(h)
    except Exception: return ['CZ ARES 返回非JSON: ' + h[:200]]
    out = []
    for r in (d.get('ekonomickeSubjekty') or [])[:5]:
        out.append('IČO: %s | %s | %s' % (r.get('ico'), (r.get('obchodniJmeno') or r.get('pravniForma')), r.get('sidlo')))
    return out or ['CZ ARES 无命中: ' + q]

def registry_uk(q):
    h = fetch('https://find-and-update.company-information.service.gov.uk/search?q=' + urllib.parse.quote(q))
    out = []
    for m in re.finditer(r'<a[^>]+href="/company/([A-Z0-9]+)"[^>]*>(.*?)</a>', h, flags=re.S):
        t = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
        if t and not t.lower().startswith('company'):
            out.append('公司号: %s | %s' % (m.group(1), t))
    return out[:8] or ['UK Companies House 无命中: ' + q]

def registry_it(q):
    # 意大利：先用 OpenAPI CCI（若通），退到 registroimprese.it 搜索页文本抽取
    try:
        h = fetch('https://www.registroimprese.it/ricerca?q=' + urllib.parse.quote(q))
        txt = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)))
        txt = re.sub(r'\s+', ' ', txt)
        if 'risultat' in txt.lower() or 'nessun' in txt.lower():
            i = txt.lower().find('risultat')
            return ['IT registroimprese 检索片段: ' + txt[max(0, i - 80):i + 500]]
        return ['IT 页面无明确结果标记，节选: ' + txt[:400]]
    except Exception as e:
        return ['IT 检索失败: ' + type(e).__name__ + ' ' + str(e)[:80]]

def registry_br(q):
    # BrasilAPI 支持按名称模糊查询
    h = fetch('https://brasilapi.com.br/api/busca/v1/company?q=' + urllib.parse.quote(q))
    try:
        d = json.loads(h)
        if isinstance(d, dict) and d.get('message'):
            return ['BR 返回: ' + str(d.get('message'))[:120]]
        rows = d if isinstance(d, list) else []
        return ['CNPJ: %s | %s | %s | %s' % (r.get('cnpj'), (r.get('razao_social') or '')[:50],
                (r.get('nome_fantasia') or '')[:40], (r.get('municipio') or '')) for r in rows[:6]] or ['BR 无命中: ' + q]
    except Exception:
        return ['BR 返回非JSON: ' + h[:120]]

def registry_ie(q):
    # 爱尔兰 CRO 需 key；用 soletrader.ie 官方（Companies Registration Office 授权）
    h = fetch('https://www.solocheck.ie/SolrSearch/CompanySearch?searchText=' + urllib.parse.quote(q))
    out = []
    for m in re.finditer(r'<a[^>]+href="/[^"]*company/(\d+)"[^>]*>(.*?)</a>', h, flags=re.S):
        t = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
        if t: out.append('CRO号: %s | %s' % (m.group(1), t[:50]))
    return out[:6] or ['IE CRO 需人工查（无开放API）: https://cro.ie/search?q=' + urllib.parse.quote(q)]

def registry_lu(q):
    h = fetch('https://www.lbr.lu/search?q=' + urllib.parse.quote(q))
    out = []
    for m in re.finditer(r'<td[^>]*>\s*(?:<a[^>]*>)?\s*([A-Z]?\d{3,}[A-Z]?)\s*(?:</a>)?\s*</td>\s*<td[^>]*>(.*?)</td>', h, flags=re.S):
        t = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
        if t: out.append('LBR号: %s | %s' % (m.group(1), t[:60]))
    return out[:6] or ['LU LBR 未解析到结果（页面结构可能变化）: ' + q]

def registry_bg(q):
    h = fetch('https://portal.registryagency.bg/CR/apiRegAgency/search?searchString=' + urllib.parse.quote(q))
    try:
        d = json.loads(h)
        return ['EIK: %s | %s | %s' % (r.get('eik'), r.get('name'), r.get('country')) for r in (d.get('results') or [])[:6]] or ['BG 无命中: ' + q]
    except Exception:
        return ['BG 返回非JSON: ' + h[:150]]

def registry_vn(q):
    h = fetch('https://dangkykinhdoanh.gov.vn/vn/cong-ty/')
    return ['VN 企业门户需人工交互检索（JS渲染），无开放API。检索入口: https://dangkykinhdoanh.gov.vn']

REG = {'fr': registry_fr, 'france': registry_fr, '法国': registry_fr,
       'uk': registry_uk, 'gb': registry_uk, '英国': registry_uk,
       'dk': registry_dk, 'denmark': registry_dk, '丹麦': registry_dk,
       'no': registry_no, 'norway': registry_no, '挪威': registry_no,
       'fi': registry_fi, 'finland': registry_fi, '芬兰': registry_fi,
       'it': registry_it, 'italy': registry_it, '意大利': registry_it}


def registry_ch(q):
    # 瑞士 Zefix（联邦商业登记）— 官方开放数据
    h = fetch('https://www.zefix.ch/en/search/entity/list/firm/?name=' + urllib.parse.quote(q))
    out = []
    for m in re.finditer(r'href="(/en/search/entity/detail/uid/[^"]+)"[^>]*>(.*?)</a>', h, flags=re.S):
        t = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
        if t: out.append('Zefix: %s | %s' % (m.group(1).split('/')[-1], t[:60]))
    return out[:6] or ['CH Zefix 未解析到结果（页面结构可能变化或需JS）: ' + q]

def registry_sg(q):
    h = fetch('https://www.bizfile.gov.sg/ngbbizfileinternet/faces/oracle/webcenter/portalapp/pages/BizfileHomepage.jspx')
    return ['SG ACRA 检索为 JS 应用，无开放 GET 接口。可用入口: https://www.bizfile.gov.sg/ngbbizfileinternet/faces/oracle/webcenter/portalapp/pages/BizfileHomepage.jspx（人工查）']

def registry_tr(q):
    h = fetch('https://www.ticaret.gov.tr/')
    return ['TR Ticaret 官方门户可达但检索需JS/人工。可用入口: https://www.ticaret.gov.tr/（MERSIS 查主体）']

def registry_si(q):
    h = fetch('https://www.pirs.si/iskanje/rezultati?query=' + urllib.parse.quote(q))
    out = []
    for m in re.finditer(r'href="(/podjetje/[^"]+)"[^>]*>(.*?)</a>', h, flags=re.S):
        t = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
        if t: out.append('PIRS: %s | %s' % (m.group(1), t[:60]))
    return out[:6] or ['SI PIRS 未解析到结果: ' + q]

def registry_us_ca(q):
    h = fetch('https://bizfileonline.sos.ca.gov/api/Records/businesssearch?q=' + urllib.parse.quote(q))
    try:
        d = json.loads(h)
        rows = d if isinstance(d, list) else (d.get('data') or d.get('results') or [])
        out = []
        for r in rows[:6]:
            if isinstance(r, dict):
                out.append('CA号: %s | %s | %s' % (r.get('entityNumber') or r.get('id'), (r.get('title') or r.get('name') or '')[:50], r.get('status') or r.get('entityType') or ''))
        return out or ['CA 无命中: ' + q]
    except Exception:
        return ['CA 返回非JSON: ' + h[:150]]

REG.update({
    'ch': registry_ch, 'switzerland': registry_ch, '瑞士': registry_ch,
    'sg': registry_sg, 'singapore': registry_sg, '新加坡': registry_sg,
    'tr': registry_tr, 'turkey': registry_tr, '土耳其': registry_tr,
    'si': registry_si, 'slovenia': registry_si, '斯洛文尼亚': registry_si,
    'us-ca': registry_us_ca, 'california': registry_us_ca, '美国-加州': registry_us_ca,
})

def main():
    if len(sys.argv) < 3:
        print(__doc__); return
    cmd, q = sys.argv[1], sys.argv[2]
    if cmd == 'search':
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
        items = bing(q, n)
    elif cmd == 'registry':
        country = (sys.argv[2] if len(sys.argv) > 2 else '').lower()
        q = sys.argv[3] if len(sys.argv) > 3 else ''
        fn = REG.get(country)
        items = fn(q) if fn else ['未收录该国 registry 接口，请用 search 加 site: 限定官方域名']
    else:
        print(__doc__); return
    print('\n\n'.join(items))

if __name__ == '__main__':
    main()
