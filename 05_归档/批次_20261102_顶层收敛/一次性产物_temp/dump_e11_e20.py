import json

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

for ep_num in range(11, 21):
    ep = episodes[str(ep_num)]
    print(f"==================== Episode {ep_num:02d} ====================")
    for it in ep:
        print(f"L{it['line']:4d} [{it['speaker']}]")
        print(f"   CN: {it['cn']}")
        print(f"   EN: {it['en']}")
