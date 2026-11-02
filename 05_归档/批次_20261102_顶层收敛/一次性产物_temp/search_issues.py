import json, re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

# Let's inspect some key lines
# E01 - E30
candidates = []

for ep_num, items in episodes.items():
    ep_int = int(ep_num)
    for it in items:
        line = it['line']
        speaker = it['speaker']
        cn = it['cn']
        en = it['en']
        
        # Check pronoun mismatch (e.g. Matteo with she/her)
        if 'Matteo' in speaker and ('she' in en.lower() or 'her' in en.lower()) and 'miss evelyn' not in en.lower() and 'vera' not in en.lower() and 'woman' not in en.lower():
            candidates.append((ep_int, line, speaker, '代词/性别', cn, en))
            
        # Check rhetorical questions / negations
        if '怎么可能' in cn or '难道' in cn:
            candidates.append((ep_int, line, speaker, '反问/否定', cn, en))
            
        # Check 护 / 保护 / 替
        if '替我' in cn or '护' in cn:
            candidates.append((ep_int, line, speaker, '保护/替代', cn, en))

print(f"Candidates found: {len(candidates)}")
for c in candidates:
    print(f"E{c[0]:02d} L{c[1]} [{c[2]}] ({c[3]})")
    print(f"  CN: {c[4]}")
    print(f"  EN: {c[5]}")
