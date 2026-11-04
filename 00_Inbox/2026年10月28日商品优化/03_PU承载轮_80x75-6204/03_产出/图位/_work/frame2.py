"""Frame all white-background mains with one rule: white-pad first (never crop
off-canvas, which is what painted black bars on M3/M4), scale the subject to a
shared size, centre it.
"""
import os
from PIL import Image

HERE = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
join = os.path.join
CUT = 246
SUBJECT = 1620
BORDER = 220


def join(folder, name):
    return folder + os.sep + name


from collections import deque

JOBS = [
    ("ATS-PUW8075-6204_主图01_白底正面_v1", "img-mw0hk148-b830eb11.png"),
    ("ATS-PUW8075-6204_主图01_白底正面_v2", "img-mw0hk18g-e9fb19b4.png"),
    ("ATS-PUW8075-6204_主图02_45度_v1", "img-mw0i88ar-ef475c29.png"),
    ("ATS-PUW8075-6204_主图03_内孔_v1", "img-mw0i8h9s-53b353c9.png"),
    ("ATS-PUW8075-6204_主图04_轮面_v1", "img-mw0i8lx3-215a8c54.png"),
]


def clamp_white(img):
    g = img.convert("L")
    w, h = g.size
    gp, rp = g.load(), img.load()
    seen = bytearray(w * h)
    q = deque()
    seeds = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)]
    seeds += [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    for x, y in seeds:
        if gp[x, y] >= CUT and not seen[y * w + x]:
            seen[y * w + x] = 1
            q.append((x, y))
    n = 0
    while q:
        x, y = q.popleft()
        if rp[x, y] != (255, 255, 255):
            rp[x, y] = (255, 255, 255)
            n += 1
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and gp[nx, ny] >= CUT:
                seen[ny * w + nx] = 1
                q.append((nx, ny))
    return img, n


def frame(src):
    padded = Image.new("RGB", (src.width + BORDER * 2, src.height + BORDER * 2), (255, 255, 255))
    padded.paste(src, (BORDER, BORDER))
    m = padded.convert("L").point(lambda v: 0 if v >= CUT else 255)
    b = m.getbbox()
    long_side = max(b[2] - b[0], b[3] - b[1])
    margin = int(0.04 * long_side)
    crop = padded.crop((b[0] - margin, b[1] - margin, b[2] + margin, b[3] + margin))
    scale = SUBJECT / float(long_side)
    nw, nh = int(round(crop.width * scale)), int(round(crop.height * scale))
    subject = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", (2000, 2000), (255, 255, 255))
    canvas.paste(subject, ((2000 - nw) // 2, (2000 - nh) // 2))
    return canvas, long_side


for stem, fname in JOBS:
    raw = Image.open(join(MEDIA, fname)).convert("RGB")
    clean, n = clamp_white(raw)
    canvas, ls = frame(clean)
    p = join(OUT, stem + ".png")
    canvas.save(p, "PNG", optimize=True)
    canvas.resize((1000, 1000), Image.LANCZOS).save(join(OUT, stem + "_1000.png"), "PNG", optimize=True)
    m = canvas.convert("L").point(lambda v: 0 if v >= CUT else 255)
    b = m.getbbox()
    edge = min(canvas.convert("L").getpixel((x, y)) for x in (2, 1997) for y in (2, 1997))
    print("%-34s clamped=%7d subject=%d aspect=%.4f corner_min=%d %.2fMB" % (
        stem, n, max(b[2] - b[0], b[3] - b[1]), (b[2] - b[0]) / float(b[3] - b[1]),
        edge, (os.path.getsize(p) / 1048576.0)))


