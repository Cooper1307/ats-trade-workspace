import re

with open(r'D:\MyData\projects\01-活跃项目\07_外贸业务\10_对外交付\ATS_Elevator_Catalog_2026\assets\js\data.js', 'r', encoding='utf-8') as f:
    text = f.read()

prices = ['55.25', '78.25', '58.25', '195.85', '715.85', '766.85', '2.25', '94.85', '38.25', '26.85', '118.25', '1002.85', '2965.85', '24.85', '42.25']

for p in prices:
    count = text.count(p)
    print(f"Price {p}: count = {count}")
