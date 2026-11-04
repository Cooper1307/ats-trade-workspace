"""Render a coordinate-gridded zoom of the PU band so marking coordinates can be
read off by eye. Output is diagnostic only."""
import os
from PIL import Image, ImageDraw

SRC_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

JOBS = [
    ("grid_src01.png", "H4c3c414550ee4574af85c24171fe1147M.png"),
    ("grid_src02.png", "Hd68e1b68372d4b29843eee9999695732L.png"),
    ("grid_src03.png", "H83026bfe58194e21ac5151ed20064f75K.png"),
]

for out_name, src_name in JOBS:
    img = Image.open(os.path.join(SRC_DIR, src_name)).convert("RGB")
    w, h = img.size
    crop_box = (0, int(h * 0.30), w, int(h * 0.80))
    crop = img.crop(crop_box)
    scale = 2
    big = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    step = 50
    for x in range(0, w, 50):
        gx = (x - crop_box[0]) * scale
        d.line([(gx, 0), (gx, big.height)], fill=(0, 200, 0), width=1)
        if x % 100 == 0:
            d.text((gx + 2, 2), str(x), fill=(255, 0, 255))
    for y in range(int(h * 0.30), int(h * 0.80), 50):
        gy = (y - crop_box[1]) * scale
        d.line([(0, gy), (big.width, gy)], fill=(0, 200, 0), width=1)
        d.text((2, gy + 2), str(y), fill=(0, 0, 255))
    big.save(os.path.join(OUT_DIR, out_name))
    print(out_name, "source", src_name, "orig", (w, h), "crop", crop_box, "grid label = original px")
