import os
import subprocess
import time

edge = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
base_dir = r'D:\MyData\projects\01-活跃项目\07_外贸业务\10_对外交付\ATS_Elevator_Catalog_2026'

jobs = [
    {
        'name': '中文版产品册 PDF',
        'url': 'file:///D:/MyData/projects/01-%E6%B4%BB%E8%B7%83%E9%A1%B9%E7%9B%AE/07_%E5%A4%96%E8%B4%B8%E4%B8%9A%E5%8A%A1/04_%E5%AF%B9%E5%A4%96%E4%BA%A4%E4%BB%98/ATS_Elevator_Catalog_2026/index.html',
        'out': os.path.join(base_dir, 'ATS_Elevator_Catalog_2026.pdf')
    },
    {
        'name': '英文版产品册 PDF (v2)',
        'url': 'file:///D:/MyData/projects/01-%E6%B4%BB%E8%B7%83%E9%A1%B9%E7%9B%AE/07_%E5%A4%96%E8%B4%B8%E4%B8%9A%E5%8A%A1/04_%E5%AF%B9%E5%A4%96%E4%BA%A4%E4%BB%98/ATS_Elevator_Catalog_2026/index_en.html',
        'out': os.path.join(base_dir, 'ATS_Elevator_Catalog_2026_EN_v2.pdf')
    }
]

for job in jobs:
    print(f"正在导出 {job['name']} 到: {job['out']} ...")
    cmd = [
        edge,
        '--headless=new',
        '--disable-gpu',
        f"--print-to-pdf={job['out']}",
        '--no-pdf-header-footer',
        job['url']
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    time.sleep(1)
    if os.path.exists(job['out']):
        size = os.path.getsize(job['out'])
        print(f"  成功生成: {job['out']} ({size:,} 字节)")
    else:
        print(f"  生成失败: {job['out']}")

print("\nPDF 导出完成！")
