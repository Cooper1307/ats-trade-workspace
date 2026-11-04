"""Re-frame the three AI angle renders inside the same subject box as v1/v2.

The source is first padded with white so a subject that touches an edge gains
margin instead of being cropped into black corners.
"""
import os
from PIL import Image

OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
join = os.path.join
CUT = 246
SUBJECT = 1620
PAD = 140

FILES = [
    "ATS-PUW8075-6204_主图01_白底正面_v1",
    "ATS-PUW8075-6204_主图01_白底正面_v2",
    "ATS-PUW8075-6204_主图02_45度_v1",
    "ATS-PUW8075-6204_主图03_内孔_v1",
    "ATS-PUW8075-6204_主图04_轮面_v1",
]


def box_of(img):
    m = img.convert("L").point(lambda v: 0 if v >= CUT else 255)
    return m.getbbox()


for stem in FILES:
    p = join(OUT, stem + ".png")
    src = Image.open(p).convert("RGB")
    padded = Image.new("RGB", (src.width + PAD * 2, src.height + PAD * 2), (255, 255, 255))
    padded.paste(src, (PAD, PAD))
    b = box_of(padded)
    long_side = max(b[2] - b[0], b[3] - b[1])
    margin = int(0.05 * long_side)
    crop = padded.crop((b[0] - margin, b[1] - margin, b[2] + margin, b[3] + margin))
    scale = SUBJECT / float(max(crop.width, crop.height))
    nw, nh = int(round(crop.width * scale)), int(round(crop.height * scale))
    subject = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new if False else Image.new
    canvas = Image.new("RGB", (2000, 2000), (255, 255, 255))
    canvas.paste(subject, ((2000 - nw) // 2, (2000 - nh) // 2))
    canvas.save(p, "PNG", optimize=True)
    canvas.resize((1000, 1000), Image.LANCZOS).save(join(OUT, stem + "_1000.png"), "PNG", optimize=True)
    nb = box_of(canvas)
    print("%-34s subject=%d aspect=%.4f offcentre=%s corner=%s %.2fMB" % (
        stem, max(nb[2] - nb[0], nb[3] - nb[1]),
        (nb[2] - nb[0]) / float(nb[3] - nb[1]),
        (round((nb[0] + nb[2]) / 2.0 - 1000, 1), round((nb[1] + nb[3]) / 2.0 - 1000, 1)),
        canvas.getpixel((3, 3)), os.path.getsize(p) / 1048576.0))
