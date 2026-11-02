import json, re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

neg_cn = re.compile(r'(不|没|别|未|无|莫|休|非)')
neg_en = re.compile(r'\b(no|not|never|none|nobody|nothing|neither|nor|without|stop|don\'t|doesn\'t|didn\'t|won\'t|wouldn\'t|can\'t|couldn\'t|shouldn\'t|isn\'t|aren\'t|wasn\'t|weren\'t|haven\'t|hasn\'t|hadn\'t)\b', re.I)

findings = []
for ep_num in range(1, 31):
    items = episodes[str(ep_num)]
    for it in items:
        cn = it['cn']
        en = it['en']
        has_cn = bool(neg_cn.search(cn))
        has_en = bool(neg_en.search(en))
        if has_cn and not has_en:
            findings.append((int(ep_num), it['line'], it['speaker'], 'CN有否定EN无', cn, en))
        elif not has_cn and has_en:
            findings.append((int(ep_num), it['line'], it['speaker'], 'CN无否定EN有', cn, en))

print(f"Negation differences: {len(findings)}")
for f in findings:
    print(f"E{f[0]:02d} L{f[1]} [{f[2]}] ({f[3]})")
    print(f"  CN: {f[4]}")
    print(f"  EN: {f[5]}")
