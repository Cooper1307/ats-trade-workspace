"""Fine 4x grid over the suspected marking area, labels are original pixels."""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"

src = "H4c3c414550ee4574af85c24171fe1147M.png"
img = Image.open(os.path.join(SRC_DIR, src)).convert("RGB")

x0, y0, x1, y1 = 40, 320, 360, 520
crop = img.crop((x0, y0, x1, y1))
scale = 4
big = crop.resize((crop.width * scale, crop.height * scale), Image.LANCZOS)
draw = ImageDraw.Draw(big)

for gx_px in range(x0, x1, 20):
    gx = (gx_px - x0) * scale
    width = 2 if gx_px % 100 == 0 else 1
    draw.line([(gx, 0), (gx, big.height)], fill=(0, 220, 0), width=width)
    draw.text((gx + 2, 2), str(gx_px), fill=(255, 0, 255))

for gy_px in range(y0, y1, 20):
    gy = (gy_px - y0) * scale
    width = 2 if gy_px % 100 == 0 else 1
    draw.line([(0, gy), (big.width, gy)], fill=(0, 220, 0), width=width)
    draw.text((2, gy + 2), str(gy_px), fill=(0, 0, 255))

big.save(os.path.join(HERE, "grid_src01_fine.png"))
print("saved", big.size)
