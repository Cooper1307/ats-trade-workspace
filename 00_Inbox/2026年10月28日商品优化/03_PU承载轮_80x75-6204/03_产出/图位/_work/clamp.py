"""Clamp the background of the AI angle renders to exact #FFFFFF and re-emit
both sizes. Flood fills from the frame border only, so the soft contact shadow
and the wheel are left alone."""
import os
from collections import deque
from PIL import Image

OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
join = os.path.join
CUT = 246
FILES = [
    "ATS-PUW8075-6204_主图02_45度_v1",
    "ATS-PUW8075-6204_主图03_内孔_v1",
    "ATS-PUW8075-6204_主图04_轮面_v1",
    "ATS-PUW8075-6204_详情D3_细节_v1",
]


def clamp(stem):
    path = join(OUT, stem + ".png")
    img = Image.open(path).convert("RGB")
    w, h = img.size
    g = img.convert("L")
    gp = g.load()
    rp = img.load()
    bg = bytearray(w * h)
    q = deque()
    seeds = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)]
    seeds += [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    for x, y in seeds:
        if gp[x, y] >= CUT and not bg[y * w + x]:
            bg[y * w + x] = 1
            q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny * w + nx] and gp[nx, ny] >= CUT:
                bg[ny * w + nx] = 1
                q.append((nx, ny))
    n = 0
    for y in range(h):
        base = y * w
        for x in range(w):
            if bg[base + x] and rp[x, y] != (255, 255, 255):
                rp[x, y] = (255, 255, 255)
                n += 1
    img.save(path, "PNG", optimize=True)
    img.resize((1000, 1000), Image.LANCZOS).save(join(OUT, stem + "_1000.png"), "PNG", optimize=True)
    chk = Image.open(path)
    print("%s clamped=%d corner=%s size=%s %.2fMB" % (
        stem, n, chk.getpixel if False else chk.getpixel((3, 3)), chk.size,
        os.path.getsize(path) / 1048576.0))
    chk.close()


for stem in FILES:
    clamp(stem)
