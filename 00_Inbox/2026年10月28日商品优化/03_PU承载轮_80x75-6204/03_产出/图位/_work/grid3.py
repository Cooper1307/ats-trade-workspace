"""Grid crops for the three source photos, to confirm emboss extent on each.

Labels are original-pixel coordinates. Diagnostic only; sources are untouched.
"""
import os
from PIL import Image
from PIL import ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"

JOBS = [
    ("g1_src01_tail.png", "H4c3c414550ee4574af85c24171fe1147M.png", (240, 330, 640, 540), 3),
    ("g2_src02_left.png", "Hd68e1b68372d4b29843eee9999695732L.png", (60, 380, 560, 660), 2),
    ("g3_src03_left.png", "H83026bfe58194e21ac5151ed20064f75K.png", (80, 420, 560, 720), 2),
]

for out_name, src_name, (x0, y0, x1, y1), scale in JOBS:
    img = Image.open(os.path.join(SRC, src_name)).convert("RGB")
    crop = img.crop((x0, y0, x1, y1))
    big = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
    draw = ImageDraw.Draw(big)
    step = 20 if scale >= 3 else 40
    for px in range(x0, x1, step):
        gx = (px - x0) * scale
        draw.line([(gx, 0), (gx, big.height)], fill=(0, 220, 0), width=2 if px % 100 == 0 else 1)
        draw.text((gx + 2, 2), str(px), fill=(255, 0, 255))
    for py in range(y0, y1, step):
        gy = (py - y0) * scale
        draw.line([(0, gy), (big.width, gy)], fill=(0, 220, 0), width=2 if py % 100 == 0 else 1)
        draw.text((2, gy + 2), str(py), fill=(0, 0, 255))
    big.save(os.path.join(HERE, out_name))
    print(out_name, big.size)
