# -*- coding: utf-8 -*-
import json, re
REMAP = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\_extracted\三德图册_重映射型号_ATS.json'
r = json.load(open(REMAP, encoding='utf-8'))
prods = r['products']

flag_suffix = ('-SERIES','-SPECIAL','-BATTERY','-MANUAL')
has_flag = [p for p in prods if any(s in p['model_ats'] for s in flag_suffix)]
families = []  # entries that look like multi-submodel families
multi_row = 0
for p in prods:
    st = p.get('specs_table')
    rows = st.get('rows',[]) if st else []
    if len(rows) > 1:
        multi_row += 1
    # family detection: name contains 系列/(...)/、 or specs multi-row
    nm = p.get('name_cn','')
    is_fam = ('系列' in nm) or ('(' in nm and ')' in nm) or ('/' in nm) or len(rows)>1
    if is_fam:
        families.append((p['model_ats'], nm, len(rows), [rw[0] if rw else '' for rw in rows][:6]))

print("total products:", len(prods))
print("ATS codes with -SERIES/-SPECIAL/-BATTERY/-MANUAL flag:", len(has_flag))
for x in has_flag: print("   FLAG:", x['model_ats'], '|', x['name_cn'][:40])
print("\nentries with multi-row specs_table:", multi_row)
print("\nfamilies (potential split targets) count:", len(families))
print("\n--- sample families (ats | name | #rows | first-col-of-rows) ---")
for x in families[:25]:
    print(f"  {x[0]} | rows={x[2]} | {x[3]}")
    print(f"     name: {x[1][:70]}")
