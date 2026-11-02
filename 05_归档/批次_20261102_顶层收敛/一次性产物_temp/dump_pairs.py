import sys, re, json
from pathlib import Path
sys.path.append(r'D:\MyData\projects\01-活跃项目\01_翻译业务\中英剧本MTPE\tools')
from check_long_lines import is_english_line, CJK

md_path = Path(r'D:\MyData\projects\01-活跃项目\01_翻译业务\中英剧本MTPE\交接_AccioWork_Gemini_20261027\03_裙诱_中英对照_精读审校版.md')
lines = md_path.read_text(encoding='utf-8').splitlines()

episodes = {}
curr_ep = 0
prev_cn = ''
prev_cn_line = 0

for idx, line in enumerate(lines, 1):
    m_ep = re.match(r'^第(\d+)集', line.strip())
    if m_ep:
        curr_ep = int(m_ep.group(1))
    if CJK.search(line) and not re.match(r'^(第\d+集|(?:\d+-\d+|第\d+集))|^[△▲]', line.strip()):
        prev_cn = line.strip()
        prev_cn_line = idx
    if is_english_line(line):
        if curr_ep not in episodes:
            episodes[curr_ep] = []
        # parse speaker
        sp_match = re.match(r'^([A-Za-z][A-Za-z\s\(\)\'-]*?):', line.strip())
        speaker = sp_match.group(1) if sp_match else ''
        episodes[curr_ep].append({
            'line': idx,
            'cn_line': prev_cn_line,
            'speaker': speaker,
            'cn': prev_cn,
            'en': line.strip()
        })

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\temp\episodes_dump.json', 'w', encoding='utf-8') as f:
    json.dump(episodes, f, ensure_ascii=False, indent=2)

print('Dumped successfully!')
