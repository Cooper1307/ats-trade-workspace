# -*- coding: utf-8 -*-
import json
REMAP = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\_extracted\三德图册_重映射型号_ATS.json'
r = json.load(open(REMAP, encoding='utf-8'))
prods = r['products']
# find a multi-row specs entry
shown=0
for p in prods:
    st = p.get('specs_table')
    if not st: continue
    print("KEYS of specs_table:", list(st.keys()))
    print("rows type:", type(st.get('rows')).__name__)
    rows = st.get('rows')
    if isinstance(rows, list) and rows:
        print("row[0] type:", type(rows[0]).__name__, "| sample:", repr(rows[0])[:200])
    else:
        print("rows sample:", repr(rows)[:200])
    shown+=1
    if shown>=3: break
# also show one with multiple rows if exists
for p in prods:
    st=p.get('specs_table')
    if st and isinstance(st.get('rows'),list) and len(st['rows'])>1:
        print("\n=== MULTI-ROW example ===")
        print("model_ats:", p['model_ats'], "| name_cn:", p['name_cn'][:50])
        print("headers:", st.get('headers'))
        for rw in st['rows'][:4]:
            print("  row:", repr(rw)[:160])
        break
