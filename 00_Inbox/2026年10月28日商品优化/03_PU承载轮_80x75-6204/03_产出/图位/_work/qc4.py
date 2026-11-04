"""2x2 QC montage of the four new angle/scene edits."""
import os
from PIL import Image, ImageDraw

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
CELL = 520
ITEMS = [
    ("M2 45deg", "img-mw0i88ar-ef475c29.png"),
    ("M3 bore", "img-mw0i8h9s-53b353c9.png"),
    ("M4 tread", "img-mw0i8lx3-215a8c54.png"),
    ("D4 scene", "img-mw0i8oo6-c627b7f8.png"),
]

grid = Image.new("RGB", (CELL * 2 + 30, CELL * 2 + 60), (235, 235, 235))
d = ImageDraw.Draw(grid)
for i, (label, fname) in enumerate(ITEMS):
    im = Image.open(os.path.join if False else os.path.join(MEDIA, fname)).convert("RGB")
    im = im.resize((CELL, CELL), Image.LANCZOS)
    x = (i % 2) * (CELL + 30)
    y = (i // 2) * (CELL + 30) + 30
    grid.paste(im, (x, y))
    d.text((x + 6, y - 22), label, fill=(0, 0, 0))
grid.save(os.path.join(WORK, "qc_new4.png"))
print("wrote qc_new4.png", grid.size)
