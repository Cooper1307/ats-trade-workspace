import json

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

already_reported = {7, 503, 535, 635, 942, 1399, 1500, 1928, 1940, 1991}

for ep in range(21, 26):
    items = episodes[str(ep)]
    print(f"*** EPISODE {ep:02d} ***")
    for it in items:
        ln = it['line']
        if ln in already_reported:
            continue
        cn = it['cn']
        en = it['en']
        sp = it['speaker']
        print(f"L{ln} [{sp}]")
        print(f"  CN: {cn}")
        print(f"  EN: {en}")
