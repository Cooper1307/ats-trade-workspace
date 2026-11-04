"""Final contact sheet over everything in the delivery folder."""
import os
from PIL import Image

OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
WORK = os.path.join(OUT, "_work")
join = os.path.join
CELL = 400
FILES = [
    ("M1 v1", "ATS-PUW8075-6204_主图01_白底正面_v1.png"),
    ("M1 v2", "ATS-PUW8075-6204_主图01_白底正面_v2.png"),
    ("M2 45", "ATS-PUW8075-6204_主图02_45度_v1.png"),
    ("M3 bore", "ATS-PUW8075-6204_主图03_内孔_v1.png"),
    ("M4 tread", "ATS-PUW8075-6204_主图04_轮面_v1.png"),
    ("M5 pair", "ATS-PUW8075-6204_主图05_成对_v1.png"),
    ("D1 spec", "ATS-PUW8075-6204_详情D1_参数图_v1.png"),
    ("D3 detail", "ATS-PUW8075-6204_详情D3_细节_v1.png"),
    ("D4 scene", "ATS-PUW8075-6204_详情D4_场景_v1.png"),
]

cols = 3
rows = (len(FILES) + cols - 1) // cols
grid = Image.new("RGB", (cols * CELL + (cols + 1) * 14, rows * CELL + (rows + 1) * 14 + rows * 26), (232, 232, 232))
from PIL import ImageDraw
d = ImageDraw.Draw(grid)
for i, (label, fname) in enumerate(FILES):
    im = Image.open(join(OUT, fname)).convert("RGB").resize((CELL, CELL), Image.LANCZOS)
    r, c = divmod(i, cols)
    x = 14 + c * (CELL + 14)
    y = 14 + r * (CELL + 40)
    grid.paste(im, (x, y + 26))
    d.text((x + 4, y + 4), label, fill=(20, 20, 20))
grid.save(join(WORK, "final_grid.png"))
print("wrote final_grid.png", grid.size)
for label, fname in FILES:
    p = join(OUT, fname)
    im = Image.open(p)
    print("%-11s %-52s %sx%s %.2fMB" % (label, fname, im.width, im.height, os.path.getsize(p) / 1048576.0))

