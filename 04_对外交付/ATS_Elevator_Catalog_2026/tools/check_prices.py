import re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\04_对外交付\ATS_Elevator_Catalog_2026\assets\js\data.js', 'r', encoding='utf-8') as f:
    text = f.read()

matches = re.findall(r'"price":\s*([0-9.]+)', text)
print('Current prices in data.js:', matches)
