import subprocess, tempfile
from pathlib import Path

chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
svg_file = Path(r'D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材\产品发布素材\2026年9月25日\托盘\1008 九脚网格托盘\202609260102\ats-grid-plastic-pallet-1008-nestable-advantage-01.svg')
html_tmp = Path(tempfile.gettempdir()) / 'render_test_fix.html'
svg_code = svg_file.read_text(encoding='utf-8')

html_content = (
    "<!DOCTYPE html><html><head><meta charset='utf-8'>"
    "<style>* { margin:0; padding:0; box-sizing:border-box; } "
    "html, body { width:1000px; height:1000px; overflow:hidden; background:#fff; } "
    "svg { display:block; width:1000px; height:1000px; }</style></head><body>"
    + svg_code +
    "</body></html>"
)
html_tmp.write_text(html_content, encoding='utf-8')

out_png = Path(tempfile.gettempdir()) / 'test_chrome_fix.png'
if out_png.exists():
    out_png.unlink()

user_data = Path(tempfile.gettempdir()) / 'cdfix'
cmd = [
    chrome,
    '--headless=new',
    '--disable-gpu',
    '--no-sandbox',
    '--force-device-scale-factor=1',
    '--hide-scrollbars',
    f'--user-data-dir={user_data}',
    '--window-size=1000,1000',
    f'--screenshot={out_png}',
    html_tmp.as_uri()
]
subprocess.run(cmd, timeout=30)
print('Screenshot generated:', out_png.exists())
