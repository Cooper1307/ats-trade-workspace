from pathlib import Path

p = Path(r'D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\2026年9月25日\托盘\1008 九脚网格托盘\202609260102\ats-grid-plastic-pallet-1008-nestable-advantage-01.svg')
txt = p.read_text(encoding='utf-8')

# Shift the banner slightly up to y=835 so baseline at 875/900 has plenty of breathing room
txt = txt.replace('rect x="40" y="865" width="920" height="90"', 'rect x="40" y="835" width="920" height="110"')
txt = txt.replace('translate(60, 905)', 'translate(60, 878)')
txt = txt.replace('translate(370, 905)', 'translate(370, 878)')
txt = txt.replace('translate(670, 905)', 'translate(670, 878)')
txt = txt.replace('y1="878" x2="300" y2="942"', 'y1="850" x2="300" y2="930"')
txt = txt.replace('y1="878" x2="570" y2="942"', 'y1="850" x2="570" y2="930"')

p.write_text(txt, encoding='utf-8')
print('Banner shifted up to 835, height 110!')
