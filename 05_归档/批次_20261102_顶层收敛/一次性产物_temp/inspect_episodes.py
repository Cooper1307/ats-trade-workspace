import json, re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

# Let's write an inspection script to print episodes
def show_ep(ep_num):
    ep = episodes.get(str(ep_num), [])
    print(f"=== Episode {ep_num:02d} ({len(ep)} lines) ===")
    for item in ep:
        print(f"L{item['line']} [{item['speaker']}]")
        print(f"  CN: {item['cn']}")
        print(f"  EN: {item['en']}")
        print()

# Print E01-E05
for i in range(1, 6):
    show_ep(i)
