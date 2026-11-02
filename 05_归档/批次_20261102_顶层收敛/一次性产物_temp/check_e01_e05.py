import json, re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

already_reported = {7, 503, 535, 635, 942, 1399, 1500, 1928, 1940, 1991}

def analyze_ep(ep_start, ep_end):
    for ep in range(ep_start, ep_end + 1):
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

analyze_ep(1, 5)
