import json, re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

# The 10 lines already reported in previous response:
already_reported = {7, 503, 535, 635, 942, 1399, 1500, 1928, 1940, 1991}

# Let's inspect each episode and print all lines for thorough review
for ep_num in range(1, 31):
    items = episodes[str(ep_num)]
    print(f"=== Episode {ep_num:02d} ({len(items)} lines) ===")
    for it in items:
        ln = it['line']
        if ln in already_reported:
            continue
        print(f"L{ln:4d} [{it['speaker']}]")
        print(f"  CN: {it['cn']}")
        print(f"  EN: {it['en']}")
