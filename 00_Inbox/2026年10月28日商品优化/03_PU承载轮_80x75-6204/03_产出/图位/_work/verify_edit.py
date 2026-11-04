"""Compare each de-branded result with its source photo.

Two questions: (1) did the wheel geometry move or change size, (2) is the
difference confined to the marking area. Uses silhouette bbox on white areas and
a raw difference map where the background was kept.
"""
import os
from PIL import Image, ImageChops, ImageFilter

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"

PAIRS = [
    ("SRC-01", "H4c3c414550ee4574af85c24171fe1147M.png", "img-mw0hcif5-10d2023f.png", True),
    ("SRC-02", "Hd68e1b68372d4b29843eee9999695732L.png", "img-mw0hck3v-697123df.png", True),
    ("SRC-03", "H83026bfe58194e21ac5151ed20064f75K.png", "img-mw0hd5uv-51c7c76a.png", False),
]


def silhouette(img):
    """bbox of non-white pixels plus aspect and fill ratio."""
    g = img.convert("L")
    mask = g.point(lambda v: 255 if v < 243 else 0)
    box = mask.getbbox()
    if not box:
        return None
    w = box[2] - box[0]
    h = box[3] - box[1]
    px = mask.load()
    filled = sum(1 for y in range(box[1], box[3]) for x in range(box[0], box[2]) if px[x, y])
    return {"box": box, "w": w, "h": h, "aspect": round(w / float(h), 4), "fill": round(filled / float(w * h), 4)}


for tag, src_name, out_name, white_bg in PAIRS:
    a = Image.open(os.path.join(SRC, src_name)).convert("RGB")
    b = Image.open(os.path.join(MEDIA, out_name)).convert("RGB")
    print("==", tag, "src", a.size, "out", b.size)
    if white_bg:
        sa, sb = silhouette(a), silhouette(b)
        print("   silhouette src", sa)
        print("   silhouette out", sb)
        if sa and sb:
            print("   d_aspect=%.4f  d_fill=%.4f  d_w=%d  d_h=%d" % (
                sb["aspect"] - sa["aspect"], sb["fill"] - sa["fill"],
                sb["w"] - sa["w"], sb["h"] - sa["h"]))
    bb = b.resize(a.size, Image.LANCZOS)
    diff = ImageChops.difference(a, bb).convert("L")
    strong = diff.point(lambda v: 255 if v > 40 else 0)
    box = strong.getbbox()
    n = sum(1 for v in strong.getdata() if v)
    pct = 100.0 * n / (a.width * a.height)
    print("   diff>40: pixels=%d (%.2f%%) bbox=%s" % (n, pct, box))
    strong.save(os.path.join(WORK, tag + "_diffmask.png"))
