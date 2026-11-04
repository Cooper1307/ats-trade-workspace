"""Quantify how much changed in the marking area and build before/after strips.

Threshold 40 was too coarse for a faint emboss, so measure several bands and
emit a zoomed comparison strip per source.
"""
import os
from PIL import Image, ImageChops

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"

PAIRS = [
    ("SRC-01", "H4c3c414550ee4574af85c24171fe1147M.png", "img-mw0hcif5-10d2023f.png", (110, 300, 340, 420)),
    ("SRC-02", "Hd68e1b68372d4b29843eee9999695732L.png", "img-mw0hck3v-697123df.png", (100, 390, 420, 540)),
    ("SRC-03", "H83026bfe58194e21ac5151ed20064f75K.png", "img-mw0hd5uv-51c7c76a.png", (150, 430, 480, 600)),
]

for tag, src_name, out_name, box in PAIRS:
    a = Image.open(os.path.join(SRC, src_name)).convert("RGB")
    b = Image.open(os.path.join(MEDIA, out_name)).convert("RGB").resize(a.size, Image.LANCZOS)
    ca = a.crop(box)
    cb = b.crop(box)
    d = ImageChops.difference(ca, cb).convert("L")
    hist = d.histogram()
    total = ca.width * ca.height
    mean = sum(i * hist[i] for i in range(256)) / float(total)
    over = {t: sum(hist[t:]) for t in (8, 16, 32, 64)}
    print("%s crop=%s mean|d|=%.2f  >8:%d >16:%d >32:%d >64:%d of %d" % (
        tag, box, mean, over[8], over[16], over[32], over[64], total))
    sc = 3
    strip = Image.new("RGB", (ca.width, ca.height * 2 + 6), (255, 0, 255))
    strip.paste(ca, (0, 0))
    strip.paste(cb, (0, ca.height + 6))
    strip = strip.resize((strip.width * sc, strip.height * sc), Image.LANCZOS)
    strip.save(os.path.join(WORK, tag + "_strip.png"))
