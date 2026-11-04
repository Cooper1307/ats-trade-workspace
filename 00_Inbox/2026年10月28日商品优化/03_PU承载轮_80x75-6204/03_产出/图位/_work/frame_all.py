"""Rebuild every white-background main image from its de-branded render through
one pipeline: clamp background to #FFFFFF, then the shared frame() box.

One resample per file, identical subject size and centring across the set.
"""
import os
import sys
from PIL import Image

HERE = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
join = os.path.join
sys.path.insert(0, HERE)
import finalize

JOBS = [
    ("ATS-PUW8075-6204_主图01_白底正面_v1", "img-mw0hk148-b830eb11.png"),
    ("ATS-PUW8075-6204_主图01_白底正面_v2", "img-mw0hk18g-e9fb19b4.png"),
    ("ATS-PUW8075-6204_主图02_45度_v1", "img-mw0i88ar-ef475c29.png"),
    ("ATS-PUW8075-6204_主图03_内孔_v1", "img-mw0i8h9s-53b353c9.png"),
    ("ATS-PUW8075-6204_主图04_轮面_v1", "img-mw0i8lx3-215a8c54.png"),
]

for stem, fname in JOBS:
    raw = Image.open(join(MEDIA, fname)).convert("RGB")
    clean, n = finalize.border_white(raw)
    framed, meta = finalize.frame(clean)
    framed.save(join(OUT, stem + ".png"), "PNG", optimize=True)
    framed.resize((1000, 1000), Image.LANCZOS).save(join(OUT, stem + "_1000.png"), "PNG", optimize=True)
    p = join(OUT, stem + ".png")
    print("%-34s native=%dpx clamped=%d subject=%d aspect=%.4f off=%s corner=%s %.2fMB" % (
        stem, raw.size[0], n, meta["subject_px"], meta["aspect"], meta["centred"],
        framed.getpixel((3, 3)), os.path.getsize(p) / 1048576.0))
