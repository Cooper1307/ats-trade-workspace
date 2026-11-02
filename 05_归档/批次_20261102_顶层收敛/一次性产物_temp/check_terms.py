import json, re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'r', encoding='utf-8') as f:
    episodes = json.load(f)

# Terminology checks:
# 1. 殿下: check if Chinese has 殿下, what does English have?
# 2. 教父: check if Chinese has 教父, what does English have?
# 3. 王室 / 王座 / 码头 / 客轮 / 会所 / 包房 / 联邦 / 墨玉扳指 / 堂主 / 军火 / 桑尼 / 大哥 / 小姐 / 摘子宫
checks = []

for ep_num, items in episodes.items():
    for it in items:
        cn = it['cn']
        en = it['en']
        line = it['line']
        speaker = it['speaker']
        
        # 殿下
        if '殿下' in cn:
            if not any(k in en for k in ['Highness', 'you', 'You', 'him', 'He', 'his', 'His', 'prince', 'Prince']):
                checks.append((ep_num, line, '殿下', cn, en))
        # 皇室 / 王室
        if '王室' in cn or '皇室' in cn:
            if 'Crown' not in en and 'royal' not in en.lower():
                checks.append((ep_num, line, '王室', cn, en))
        # 王座
        if '王座' in cn:
            if 'Throne' not in en and 'throne' not in en:
                checks.append((ep_num, line, '王座', cn, en))
        # 教父
        if '教父' in cn:
            if 'godfather' not in en.lower():
                checks.append((ep_num, line, '教父', cn, en))
        # 黑手党
        if '黑手党' in cn:
            if 'Mafia' not in en and 'mafia' not in en:
                checks.append((ep_num, line, '黑手党', cn, en))
        # 圣卡洛港
        if '圣卡洛' in cn:
            if 'Port of San Carlo' not in en and 'San Carlo' not in en:
                checks.append((ep_num, line, '圣卡洛', cn, en))
        # 墨玉扳指 / 扳指
        if '扳指' in cn:
            if 'ring' not in en.lower():
                checks.append((ep_num, line, '扳指', cn, en))
        # 堂主
        if '堂主' in cn:
            if 'capo' not in en.lower():
                checks.append((ep_num, line, '堂主', cn, en))
        # 码头
        if '码头' in cn:
            if 'dock' not in en.lower() and 'pier' not in en.lower() and 'wharf' not in en.lower():
                checks.append((ep_num, line, '码头', cn, en))
        # 军火
        if '军火' in cn:
            if 'arms' not in en.lower() and 'weapon' not in en.lower():
                checks.append((ep_num, line, '军火', cn, en))
        # 联邦
        if '联邦' in cn:
            if 'fed' not in en.lower():
                checks.append((ep_num, line, '联邦', cn, en))

print(f"Terminology mismatches: {len(checks)}")
for c in checks:
    print(f"E{int(c[0]):02d} L{c[1]} [{c[2]}]")
    print(f"  CN: {c[3]}")
    print(f"  EN: {c[4]}")
