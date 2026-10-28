"""把 ATS 名片（瑞士风格 · 中文微信版）导出成随箱可打印件。

产出：
  名片/ATS_Card_D_WeChat_CN_Swiss.png   1280x720（2x 印刷清晰度）
  名片/ATS_Card_D_WeChat_CN_Swiss.pdf   页面 90 x 50.6 mm（640:360 比例，彩打即名片尺寸）

做法：只截卡片本体（剥离 tools/nav/caption），再由 PyMuPDF 贴成名片尺寸 PDF。
依赖：Chrome/Edge 无头模式 + PyMuPDF。
用法：python tools/export_card_pdf.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

import fitz  # PyMuPDF

CARD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "名片")
SRC_HTML = os.path.join(CARD_DIR, "card_sw_D_wechat_cn.html")
OUT_PNG = os.path.join(CARD_DIR, "ATS_Card_D_WeChat_CN_Swiss.png")
OUT_PDF = os.path.join(CARD_DIR, "ATS_Card_D_WeChat_CN_Swiss.pdf")
TMP_HTML = os.path.join(CARD_DIR, "_print_card_tmp.html")

BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

# 卡片本体：640 x 360 CSS px → 名片纸 90 x 50.625 mm
PAGE_W_MM, PAGE_H_MM = 90.0, 90.0 * 360.0 / 640.0


def find_browser():
    for p in BROWSERS:
        if os.path.exists(p):
            return p
    raise SystemExit("找不到 Chrome / Edge")


def extract_card(html: str) -> str:
    start = html.find('<div class="card sw">')
    if start < 0:
        raise SystemExit("没在源 HTML 里定位到 .card sw 卡片块")
    end = html.find("<script>", start)
    if end < 0:
        end = len(html)
    block = html[start:end].rstrip()
    # 去掉网格浮层（自检用，不进导出）
    block = re.sub(r'<div class="gridlines".*?</div>', "", block, flags=re.S)
    return block


def shoot(browser: str, png_path: str) -> None:
    url = "file:///" + os.path.abspath(TMP_HTML).replace("\\", "/")
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--force-device-scale-factor=2",
        "--window-size=640,360",
        "--default-background-color=FFFFFFFF",
        "--screenshot=" + png_path,
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if not os.path.exists(png_path):
        raise SystemExit("截图失败：\n" + res.stdout[-2000:] + "\n" + res.stderr[-2000:])


def build_pdf(png_path: str, pdf_path: str) -> None:
    doc = fitz.open()
    w, h = PAGE_W_MM * 72 / 25.4, PAGE_H_MM * 72 / 25.4
    page = doc.new_page(width=w, height=h)
    page.insert_image(fitz.Rect(0, 0, w, h), filename=png_path)
    doc.save(pdf_path, deflate=True)
    doc.close()


def main() -> None:
    browser = find_browser()
    with open(SRC_HTML, encoding="utf-8") as f:
        html = f.read()
    card = extract_card(html)
    tmp = (
        '<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<link rel="stylesheet" href="card.css">'
        "<style>html,body{margin:0;padding:0;background:#fff}"
        ":root{--s:1}.card{zoom:1;box-shadow:none}</style>"
        "</head><body>\n" + card + "\n</body></html>"
    )
    with open(TMP_HTML, "w", encoding="utf-8") as f:
        f.write(tmp)

    tmpdir = tempfile.mkdtemp(prefix="cardshot_")
    raw_png = os.path.join(tmpdir, "card.png")
    try:
        shoot(browser, raw_png)
        shutil.copyfile(raw_png, OUT_PNG)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
        if os.path.exists(TMP_HTML):
            os.remove(TMP_HTML)

    build_pdf(OUT_PNG, OUT_PDF)
    pix = fitz.open(OUT_PNG)  # 仅用于拿尺寸
    from PIL import Image

    with Image.open(OUT_PNG) as im:
        print("PNG:", OUT_PNG, im.size)
    print("PDF:", OUT_PDF, f"{PAGE_W_MM:.1f} x {PAGE_H_MM:.1f} mm")


if __name__ == "__main__":
    main()
