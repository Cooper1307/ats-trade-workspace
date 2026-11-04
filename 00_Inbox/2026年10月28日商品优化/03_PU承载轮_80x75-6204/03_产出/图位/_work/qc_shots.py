"""QC images: V3 before/after the background swap, and a final three-up lineup."""
import os
from PIL import Image

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"

a = Image.open(os.path.join(MEDIA, "img-mw0hk0vf-055e1820.png")).convert("RGB")
b = Image.open(os.path.join(MEDIA, "img-mw0hsr4q-0663fe5f.png")).convert("RGB")
box = (300, 500, 1700, 1900)
ca, cb = a.crop(box), b.crop(box)
w, h = ca.size
strip = Image.new("RGB", (w * 2 + 12, h), (255, 0, 255))
strip.paste(ca, (0, 0))
strip.paste(cb, (w + 12, 0))
strip = strip.resize((int(strip.width * 0.62), int(strip.height * 0.62)), Image.LANCZOS)
strip.save(os.path.join(WORK, "qc_v3_pair.png"))
print("qc_v3_pair.png  left = de-branded floor photo, right = after background swap")

files = ["ATS-PUW8075-6204_主图01_白底正面_v1.png",
         "ATS-PUW8075-6204_主图01_白底正面_v2.png",
         "ATS-PUW8075-6204_主图01_白底正面_v3.png"]
tiles = [Image.open(os.path.join(OUT, f)).convert("RGB").resize((460, 460), Image.LANCZOS) for f in files]
line = Image.new("RGB", (460 * 3 + 24, 460), (240, 240, 240))
for i, t in enumerate(tiles):
    line.paste(t, (i * (460 + 12), 0))
line.save(os.path.join(WORK, "qc_m1_lineup.png"))
print("qc_m1_lineup.png  v1 | v2 | v3")
