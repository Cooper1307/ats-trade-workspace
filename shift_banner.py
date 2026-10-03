from pathlib import Path

p = Path(r'D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\2026年9月25日\托盘\1008 九脚网格托盘\202609260102\ats-grid-plastic-pallet-1008-nestable-advantage-01.svg')
txt = p.read_text(encoding='utf-8')

# Shift the banner up so it doesn't clip
txt = txt.replace('rect x="40" y="880" width="920" height="85"', 'rect x="40" y="855" width="920" height="95"')
txt = txt.replace('translate(80, 918)', 'translate(80, 895)')
txt = txt.replace('translate(340, 918)', 'translate(340, 895)')
txt = txt.replace('translate(610, 918)', 'translate(610, 895)')
txt = txt.replace('y1="895" x2="300" y2="950"', 'y1="870" x2="300" y2="935"')
txt = txt.replace('y1="895" x2="570" y2="950"', 'y1="870" x2="570" y2="935"')

p.write_text(txt, encoding='utf-8')
print('Adjusted banner y to 855!')
