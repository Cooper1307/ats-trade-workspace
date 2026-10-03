from pathlib import Path

p = Path(r'D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\2026年9月25日\托盘\1008 九脚网格托盘\202609260102\ats-grid-plastic-pallet-1008-nestable-advantage-01.svg')
txt = p.read_text(encoding='utf-8')

txt = txt.replace('rect x="40" y="855" width="920" height="95"', 'rect x="40" y="865" width="920" height="90"')
txt = txt.replace('translate(60, 900)', 'translate(60, 905)')
txt = txt.replace('translate(370, 900)', 'translate(370, 905)')
txt = txt.replace('translate(670, 900)', 'translate(670, 905)')
txt = txt.replace('y1="870" x2="300" y2="935"', 'y1="878" x2="300" y2="942"')
txt = txt.replace('y1="870" x2="570" y2="935"', 'y1="878" x2="570" y2="942"')
txt = txt.replace('ATS LOGISTICS ADVANTAGE', 'ATS International Trading | LOGISTICS ADVANTAGE')

p.write_text(txt, encoding='utf-8')
print('Nestable SVG perfected!')
