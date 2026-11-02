import json, re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

# Let's inspect each episode and check for:
# 1. Negative words in CN vs EN (不, 没, 无, 非, 别) vs (not, no, never, don't, won't, can't, without)
# 2. Question marks in CN vs EN (? in cn but not in en, or vice versa)
# 3. Numbers / quantities in CN vs EN

findings = []

for ep_num in range(1, 31):
    items = episodes[str(ep_num)]
    for it in items:
        line = it['line']
        speaker = it['speaker']
        cn = it['cn']
        en = it['en']
        
        # Check if question in CN but statement in EN
        if ('？' in cn or '?' in cn) and ('?' not in en):
            findings.append((ep_num, line, speaker, '问句丢失', cn, en))
            
        # Check numbers
        cn_nums = re.findall(r'[一二两三四五六七八九十百千万\d]+', cn)
        # Check if Chinese has specific numbers like 两年零一个月, 三十箱, 三万吨, 三日, etc.

print(f"Question mark discrepancies: {len(findings)}")
for f in findings:
    print(f"E{f[0]:02d} L{f[1]} [{f[2]}]")
    print(f"  CN: {f[4]}")
    print(f"  EN: {f[5]}")
