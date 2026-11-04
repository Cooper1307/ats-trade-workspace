"""Verify the second de-brand round: emboss residual, geometry, zoomed strips."""
import os
import sys
from PIL import Image, ImageChops

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
sys.path.insert(0, WORK)
from deemboss_lib import find_strokes, cluster

PAIRS = [
    ("V1", "H4c3c414550ee4574af85c24171fe1147M.png", "img-mw0hk148-b830eb11.png", (106, 300, 430, 430), True),
    ("V2", "Hd68e1b68372d4b29843eee9999695732L.png", "img-mw0hk18g-e9fb19b4.png", (95, 390, 520, 570), True),
    ("V3", "He238e2f7e3f241d7862f61eff84fad49c.png", "img-mw0hk0vf-055e1820.png", (120, 400, 600, 680), False),
]


def box_of(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def silhouette(img):
    g = img.convert("L")
    m = g.point(lambda v: 255 if v < 243 else 0)
    b = m.getbbox()
    if not b:
        return None
    w, h = b[2] - b[0], b[3] - b[1]
    return {"box": b, "aspect": round(w / float(h), 4)}


for tag, src_name, out_name, roi, white in PAIRS:
    a = Image.open(os.path.join(SRC, src_name)).convert("RGB")
    b = Image.open(os.path.join(MEDIA, out_name)).convert("RGB")
    seeds = find_strokes(a, roi, thresh=7)
    pts = [(x + roi[0], y + roi[1]) for (x, y) in cluster(seeds)]
    mb = box_of(pts)
    print("==", tag, "src", a.size, "out", b.size, "emboss_bbox", mb, "px", len(pts))
    ca = a.crop(mb)
    cb = b.resize(a.size, Image.LANCZOS).crop(mb)
    d = ImageChops.difference(ca, cb).convert("L")
    hist = d.histogram()
    tot = max(1, ca.width * ca.height)
    mean = sum(i * hist[i] for i in range(256)) / float(tot)
    print("   marking crop mean|d|=%.2f >16:%d >32:%d of %d" % (
        mean, sum(hist[16:]), sum(hist[32:]), tot))
    bb = b.resize(a.size, Image.LANCZOS)
    full = ImageChops.difference(a, bb).convert("L").point(lambda v: 255 if v > 40 else 0)
    n = sum(1 for v in full.get_flattened_data() if v)
    print("   whole-image diff>40: %d px (%.2f%%) bbox=%s" % (n, 100.0 * n / (a.width * a.height), full.getbbox()))
    if white:
        print("   silhouette", silhouette(a), "->", silhouette(bb))
    sc = 3
    strip = Image.new("RGB", (ca.width, ca.height * 2 + 6), (255, 0, 255))
    strip.paste(ca, (0, 0))
    strip.paste(cb, (0, ca.height + 6))
    strip.resize((strip.width * sc, strip.height * sc), Image.LANCZOS).save(os.path.join(WORK, tag + "_strip2.png"))
