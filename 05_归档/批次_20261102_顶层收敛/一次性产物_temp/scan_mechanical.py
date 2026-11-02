import sys, re
from pathlib import Path
sys.path.append(r'D:\MyData\projects\01-活跃项目\01_翻译业务\中英剧本MTPE\tools')
from check_long_lines import is_english_line, split_sentences, SENT_P0, CJK

md_path = Path(r'D:\MyData\projects\01-活跃项目\01_翻译业务\中英剧本MTPE\交接_AccioWork_Gemini_20261027\03_裙诱_中英对照_精读审校版.md')
lines = md_path.read_text(encoding='utf-8').splitlines()

curr_ep = 0
prev_cn = ''
issues = []

for idx, line in enumerate(lines, 1):
    m_ep = re.match(r'^第(\d+)集', line.strip())
    if m_ep:
        curr_ep = int(m_ep.group(1))
    if CJK.search(line) and not re.match(r'^(第\d+集|(?:\d+-\d+|第\d+集))|^[△▲]', line.strip()):
        prev_cn = line.strip()
    if not is_english_line(line):
        continue
    
    # 1. forbidden punctuation
    if '--' in line:
        issues.append((curr_ep, idx, 'P2', '工程约束', line, '含 --'))
    if '—' in line:
        issues.append((curr_ep, idx, 'P0', '工程约束', line, '含 em-dash —'))
    if '!!' in line:
        issues.append((curr_ep, idx, 'P1', '格式', line, '含 !!'))
    if '(OS)' in line or '(os)' in line:
        issues.append((curr_ep, idx, 'P1', '格式', line, '含 (OS)'))
    if re.search(r'[\u3000-\u303f\uff01-\uff0f\uff1a-\uff20\uff3b-\uff40\uff5b-\uff65]', line):
        issues.append((curr_ep, idx, 'P0', '格式', line, '含中文标点'))
    if re.match(r'^[Tt]he\s+[A-Za-z]', line):
        issues.append((curr_ep, idx, 'P1', '格式', line, '前缀带 the'))

    # sentence length
    body = re.sub(r'^[A-Za-z][A-Za-z \'.-]*\(?[^:]*\)?:\s*', '', line.strip())
    sents = split_sentences(body)
    for s in sents:
        if len(s) >= SENT_P0:
            issues.append((curr_ep, idx, 'P0', '工程约束', line, f'单句长度 {len(s)} >= {SENT_P0}: "{s}"'))

print(f'Mechanical issues found: {len(issues)}')
for it in issues:
    print(it)
