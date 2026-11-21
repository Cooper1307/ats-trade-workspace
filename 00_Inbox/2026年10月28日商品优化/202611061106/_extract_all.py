import re, os, glob, json

base = r"d:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106"

def find_html(d):
    hs = glob.glob(os.path.join(base, d, "*.html"))
    return hs[0] if hs else None

for d in sorted(os.listdir(base)):
    if not d.isdigit(): 
        continue
    h = find_html(d)
    if not h:
        print("===", d, "NO HTML"); continue
    data = open(h, encoding="utf-8", errors="ignore").read()
    # title
    titles = re.findall(r'id="productTitle"[^>]*?value="([^"]*)"', data)
    if not titles:
        titles = re.findall(r'name="productTitle"[^>]*?value="([^"]*)"', data)
    # all inputs with a real value
    inputs = {}
    for m in re.finditer(r'<input\b(?:"[^"]*"|[^>])*?>', data):
        tag = m.group(0)
        name = re.search(r'name="([^"]*)"', tag)
        idd = re.search(r'id="([^"]*)"', tag)
        val = re.search(r'value="([^"]*)"', tag)
        key = (name.group(1) if name else (idd.group(1) if idd else None))
        v = val.group(1) if val else ""
        if key and v.strip():
            inputs[key] = v
    # images in _files (product images = alicdn style png_350x350)
    imgs = sorted(set(re.findall(r'([A-Za-z0-9_]+?\.png_350x350\.png)', data)))
    # attributes: custom attr inputs often id like p-XXXXXX
    attrs = {k:v for k,v in inputs.items() if re.match(r'p-\d+', k)}
    print("="*70)
    print("FOLDER", d, "| itemId:", (re.search(r'itemId=(\d+)', data) or [None,'?'])[1])
    print("  TITLE:", titles[0] if titles else "(none)")
    print("  TITLE len:", len(titles[0]) if titles else 0)
    print("  MOQ:", inputs.get('minOrderQuantity'), "| pkgWeight:", inputs.get('pkgWeight'),
          "| text:", inputs.get('text'))
    print("  custom attrs:", attrs)
    print("  #images(350x350):", len(imgs))
    # any other meaningful inputs
    skip={'multilangInfo','y','product_en','CatId','productTitle'}
    others={k:v for k,v in inputs.items() if k not in skip and k not in attrs and k!='productTitle'}
    if others: print("  other inputs:", others)
