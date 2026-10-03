from pathlib import Path

p = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\2026年9月25日\托盘\1008 九脚网格托盘\202609260102\ats-grid-plastic-pallet-1008-technical-data-sheet-01.svg")
txt = p.read_text(encoding="utf-8")

# Shift the whole equipment card up to y=600 and expand height to 370
txt = txt.replace('rect x="40" y="625" width="920" height="340"', 'rect x="40" y="605" width="920" height="365"')
txt = txt.replace('text x="65" y="655" class="sec-header"', 'text x="65" y="635" class="sec-header"')

txt = txt.replace('g transform="translate(65, 675)"', 'g transform="translate(65, 655)"')
txt = txt.replace('line x1="65" y1="735" x2="920" y2="735"', 'line x1="65" y1="715" x2="920" y2="715"')

txt = txt.replace('g transform="translate(65, 745)"', 'g transform="translate(65, 725)"')
txt = txt.replace('line x1="65" y1="805" x2="920" y2="805"', 'line x1="65" y1="785" x2="920" y2="785"')

txt = txt.replace('g transform="translate(65, 815)"', 'g transform="translate(65, 795)"')
txt = txt.replace('line x1="65" y1="875" x2="920" y2="875"', 'line x1="65" y1="855" x2="920" y2="855"')

txt = txt.replace('g transform="translate(65, 885)"', 'g transform="translate(65, 865)"')

p.write_text(txt, encoding="utf-8")
print("Shifted equipment card to 605, height 365!")
