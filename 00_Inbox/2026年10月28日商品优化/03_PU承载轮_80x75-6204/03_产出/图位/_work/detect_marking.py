"""Locate embossed supplier markings on the PU face without altering the source.

Writes a debug overlay per source so the detected box can be eyeballed before
any pixel is touched. Sources are opened read-only.
"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter

SRC_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

FILES = {
    "SRC-01_white_low_800.png": "H4c3c414550ee4574af85c24171fe1147M.png",
    "SRC-02_white_top_1024.png": "Hd68e1b68372d4b29843eee9999695732L.png",
    "SRC-03_floor_34_1000.png": "H83026bfe58194e21ac5151ed20064f75K.png",
}


def marking_boxes(img, roi, thresh=14, blur=45):
    """Dark-residual boxes inside roi=(x0,y0,x1,y1) of the cream PU band."""
    gray = img.convert("L")
    big = gray.size
    crop = gray.crop(roi)
    bg = crop.filter(ImageFilter.BoxBlur(blur))
    resid = ImageChops.subtract(bg, crop)
    mask = resid.point(lambda v: 255 if v > thresh else 0)
    # cluster by row/column projection instead of full connected components
    w, h = mask.size
    px = mask.load()
    rows, cols = [], []
    for y in range(h):
        c = 0
        for x in range(w):
            if px[x, y]:
                c += 1
        rows.append(c)
    for x in range(w):
        c = 0
        for y in range(h):
            if px[x, y]:
                c += 1
        cols.append(c)
    ys = [i for i, v in enumerate(rows) if v >= 3]
    xs = [i for i, v in enumerate(cols) if v >= 3]
    if not xs or not ys:
        return None
    return (roi[0] + min(xs), roi[1] + min(ys), roi[0] + max(xs), roi[1] + max(ys))


for out_name, src_name in FILES.items():
    img = Image.open(os.path.join(SRC_DIR, src_name))
    w, h = img.size
    # left third of the PU band, below the metal collar: where the emboss sits
    roi = (int(w * 0.08), int(h * 0.38), int(w * 0.55), int(h * 0.72))
    box = marking_boxes(img, roi)
    dbg = img.convert("RGB").copy()
    d = ImageDraw.Draw(dbg)
    d.rectangle(roi, outline=(0, 128, 255), width=3)
    if box:
        pad = 14
        b = (max(0, box[0] - pad), max(0, box[1] - pad),
             min(w, box[2] + pad), min(h, box[3] + pad))
        d.rectangle(b, outline=(220, 0, 0), width=4)
    dbg.save(os.path.join(OUT_DIR, "dbg_" + out_name))
    print("%s size=%s roi=%s detected=%s" % (out_name, (w, h), roi, box))
