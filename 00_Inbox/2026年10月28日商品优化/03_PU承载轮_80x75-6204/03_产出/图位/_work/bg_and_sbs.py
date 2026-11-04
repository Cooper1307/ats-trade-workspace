"""Background whiteness of each result + full-frame side-by-side for SRC-03."""
import os
from PIL import Image

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"

OUTS = [
    ("SRC-01", "img-mw0hcif5-10d2023f.png"),
    ("SRC-02", "img-mw0hck3v-697123df.png"),
    ("SRC-03", "img-mw0hd5uv-51c7c76a.png"),
]

for tag, out_name in OUTS:
    im = Image.open(os.path.join(MEDIA, out_name)).convert("RGB")
    w, h = im.size
    band = 12
    px = im.load()
    vals = []
    for x in range(w):
        for y in list(range(band)) + list(range(h - band, h)):
            vals.append(px[x, y])
    for y in range(h):
        for x in list(range(band)) + list(range(w - band, w)):
            vals.append(px[x, y])
    n = len(vals)
    mean = tuple(round(sum(v[i] for v in vals) / float(n), 1) for i in range(3))
    pure = sum(1 for v in vals if v == (255, 255, 255))
    print("%s size=%s border_mean=%s pure_white_in_border=%d/%d (%.1f%%)" % (
        tag, (w, h), mean, pure, n, 100.0 * pure / n))

a = Image.open(os.path.join(SRC, "H83026bfe58194e21ac5151ed20064f75K.png")).convert("RGB")
b = Image.open(os.path.join(MEDIA, "img-mw0hd5uv-51c7c76a.png")).convert("RGB")
side = 700
a2 = a.resize((side, side), Image.LANCZOS)
b2 = b.resize((side, side), Image.LANCZOS)
cmp_ = Image.new("RGB", (side * 2 + 10, side), (255, 0, 255))
cmp_.paste(a2, (0, 0))
cmp_.paste(b2, (side + 10, 0))
cmp_.save(os.path.join(WORK, "SRC-03_sbs.png"))
print("wrote SRC-03_sbs.png (left = source photo, right = de-branded result)")
