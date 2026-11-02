import os
import re

for fname in ['dom_dump_en.html', 'dom_dump_zh.html']:
    p = os.path.join(os.environ['TEMP'], fname)
    if not os.path.exists(p):
        continue
    with open(p, 'r', encoding='utf-8') as f:
        html = f.read()

    print(f"=== {fname} ===")
    print('Undefined count:', len(re.findall(r'undefined', html, re.I)))
    print('Category sections:', len(re.findall(r'class="cat-section"', html)))
    print('Services count:', len(re.findall(r'class="cat-svc-card"', html)))
    print('Subcategory cards count:', len(re.findall(r'class="subcat-card"', html)))
    print('Model items count:', len(re.findall(r'class="model-item"', html)))
    print('Product image hits (must be 0):', len(re.findall(r'assets/products/', html)))
    subcats = re.findall(r'<h4 class="subcat-title">([^<]+)</h4>', html)
    print(f'Total subcats: {len(subcats)}')
    for i, s in enumerate(subcats[:5]):
        print(f'  {i+1}. {s}')
