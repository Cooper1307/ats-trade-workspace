import json
from pathlib import Path

file_path = Path(r'D:\MyData\projects\01-活跃项目\01_翻译业务\中英剧本MTPE\交接_AccioWork_Gemini_20261027\03_裙诱_中英对照_精读审校版.md')
lines = file_path.read_text(encoding='utf-8').splitlines()

target_lines = [7, 503, 535, 609, 635, 942, 1399, 1500, 1928, 1940, 1991]

for ln in target_lines:
    actual = lines[ln - 1]
    print(f"Line {ln}:")
    print(f"  Actual: {actual}")
