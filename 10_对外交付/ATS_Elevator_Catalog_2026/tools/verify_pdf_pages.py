import os
import re

for pdf_name in ['ATS_Elevator_Catalog_2026.pdf', 'ATS_Elevator_Catalog_2026_EN_v2.pdf']:
    p = os.path.join(r'D:\MyData\projects\01-活跃项目\07_外贸业务\10_对外交付\ATS_Elevator_Catalog_2026', pdf_name)
    if not os.path.exists(p):
        print(f"{pdf_name}: NOT FOUND")
        continue
    with open(p, 'rb') as f:
        data = f.read()
    
    # Simple PDF page count by counting /Type /Page (excluding /Pages)
    pages = len(re.findall(rb'/Type\s*/Page\b', data))
    print(f"{pdf_name}: size = {len(data):,} bytes, page count = {pages}")
