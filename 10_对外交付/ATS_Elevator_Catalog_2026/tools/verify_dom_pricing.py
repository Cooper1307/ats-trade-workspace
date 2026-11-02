import os
import re

for lang in ['zh', 'en']:
    p = os.path.join(os.environ['TEMP'], f'dom_dump_{lang}_v2.html')
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    print(f'=== Check DOM: {lang} ===')
    undef = len(re.findall(r'undefined', html, re.I))
    print(f'Undefined occurrences: {undef}')
    prod_imgs = len(re.findall(r'assets/products/', html))
    print(f'Product images (must be 0): {prod_imgs}')

    prices = re.findall(r'<span class="mprice">([^<]+)</span>', html)
    print(f'Rendered numeric prices count: {len(prices)}')
    print('Rendered prices:', prices)

    inq_prices = re.findall(r'<span class="mprice inq">([^<]+)</span>', html)
    print(f'Rendered inquire prices count: {len(inq_prices)}')
    print('Inquire labels:', inq_prices)

    rate_match = re.search(r'id="rateNote"[^>]*>(.*?)</div>', html, re.S)
    if rate_match:
        text = rate_match.group(1).strip()
        print('RateNote has 2026-10-22:', '2026' in text)
        print('RateNote has 6.71:', '6.71' in text)
        print('RateNote snippet:', text[:100] + '...')

    meta_match = re.search(r'class="meta"[^>]*>(.*?)</div>', html, re.S)
    if meta_match:
        text = meta_match.group(1).strip()
        print('HeroMeta has 2026-10-22:', '2026-10-22' in text)
        print('HeroMeta has 6.71:', '6.71' in text)
        print('HeroMeta text:', text)
