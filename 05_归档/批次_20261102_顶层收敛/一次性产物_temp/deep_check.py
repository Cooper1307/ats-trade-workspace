import json

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

# Let's print out lines that might have subtle issues
# Let's check E01 - E10, E11 - E20, E21 - E30
for ep_num in range(1, 31):
    items = episodes[str(ep_num)]
    for it in items:
        cn = it['cn']
        en = it['en']
        line = it['line']
        sp = it['speaker']
        
        # Check if line contains unidiomatic phrasing or potential issues
        # e.g. "I won't call the police" vs "I won't call the cops" (cops is more underworld)
        # "Mister... you're looking for a girl"
