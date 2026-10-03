from pathlib import Path

p = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\2026年9月25日\托盘\1008 九脚网格托盘\202609260102\ats-grid-plastic-pallet-1008-technical-data-sheet-01.svg")
txt = p.read_text(encoding="utf-8")

# Let's compress vertical spacing slightly so Row 4 fits comfortably inside y: 640 to 955:
# Current:
# y=640, height=315 -> bottom is 955
# Header: y=675
# Row 1: y=700, line: y=750
# Row 2: y=765, line: y=815
# Row 3: y=830, line: y=880
# Row 4: y=895 (baseline 927) -> slightly too tight with 955

# New tighter layout:
# rect x="40" y="630" width="920" height="330" rx="8"
# Header: y=660
# Row 1: translate(65, 680), line: y1=735
# Row 2: translate(65, 745), line: y1=800
# Row 3: translate(65, 810), line: y1=865
# Row 4: translate(65, 875) (baseline 907, bottom border at 960 -> 53px safe margin!)

txt = txt.replace('rect x="40" y="640" width="920" height="315"', 'rect x="40" y="625" width="920" height="340"')
txt = txt.replace('text x="65" y="675" class="sec-header"', 'text x="65" y="655" class="sec-header"')

txt = txt.replace('g transform="translate(65, 700)"', 'g transform="translate(65, 675)"')
txt = txt.replace('line x1="65" y1="750" x2="920" y2="750"', 'line x1="65" y1="735" x2="920" y2="735"')

txt = txt.replace('g transform="translate(65, 765)"', 'g transform="translate(65, 745)"')
txt = txt.replace('line x1="65" y1="815" x2="920" y2="815"', 'line x1="65" y1="805" x2="920" y2="805"')

txt = txt.replace('g transform="translate(65, 830)"', 'g transform="translate(65, 815)"')
txt = txt.replace('line x1="65" y1="880" x2="920" y2="880"', 'line x1="65" y1="875" x2="920" y2="875"')

txt = txt.replace('g transform="translate(65, 895)"', 'g transform="translate(65, 885)"')

p.write_text(txt, encoding="utf-8")
print("Adjusted vertical layout of technical data sheet SVG!")
