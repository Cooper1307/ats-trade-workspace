"""Final M1 assembly.

1. Valid drift test for the background-swapped variant: measure pixel delta only
   inside the wheel interior of the white-background result.
2. Frame every variant the same way: crop to the wheel, scale to a common
   subject size, centre on a pure white 2000 x 2000 canvas. Wheel pixels are only
   cropped, resampled and padded - never repainted.
"""
import os
import json
from collections import deque
from PIL import Image, ImageChops, ImageFilter

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
CUT = 246
SUBJECT = 1620
JOBS = [
    ("ATS-PUW8075-6204_主图01_白底正面_v1", "img-mw0hk148-b830eb11.png"),
    ("ATS-PUW8075-6204_主图01_白底正面_v2", "img-mw0hk18g-e9fb19b4.png"),
    ("ATS-PUW8075-6204_主图01_白底正面_v3", "img-mw0hsr4q-0663fe5f.png"),
]


def white_mask(img):
    return img.convert("L").point(lambda v: 0 if v >= CUT else 255)


def border_white(img):
    g = img.convert("L")
    w, h = g.size
    px = g.load()
    bg = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if px[x, y] >= CUT and not bg[y * w + x]:
                bg[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if px[x, y] >= CUT and not bg[y * w + x]:
                bg[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny * w + nx] and px[nx, ny] >= CUT:
                bg[ny * w + nx] = 1
                q.append((nx, ny))
    out = img.copy()
    rp = out.load()
    n = 0
    for y in range(h):
        base = y * w
        for x in range(w):
            if bg[base + x] and rp[x, y] != (255, 255, 255):
                rp[x, y] = (255, 255, 255)
                n += 1
    return out, n


def interior_delta(before, after, erode=14):
    """Mean |delta| over the wheel interior of `after`, sampled from `before`."""
    if before.size != after.size:
        before = before.resize(after.size, Image.LANCZOS)
    mask = white_mask(after).filter(ImageFilter.MinFilter(erode | 1))
    diff = ImageChops.difference(before, after).convert("L")
    kept = ImageChops.multiply(diff, mask)
    hist = kept.histogram()
    inside = sum(mask.histogram()[128:])
    if inside == 0:
        return None
    return {"px_tested": inside, "mean_abs_delta": round(sum(i * hist[i] for i in range(256)) / float(inside), 2),
            "pct_over_32": round(100.0 * sum(hist[33:]) / float(inside), 3)}


def frame(img):
    """Centre the wheel at a common subject size on a 2000 px white canvas."""
    m = white_mask(img)
    b = m.getbbox()
    w, h = b[2] - b[0], b[3] - b[1]
    long_side = max(w, h)
    scale = SUBJECT / float(long_side)
    pad = int(0.06 * long_side)
    crop = img.crop((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + pad))
    nw, nh = int(round(crop.width * scale)), int(round(crop.height * scale))
    res = crop.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGB", (2000, 2000), (255, 255, 255))
    canvas.paste(res, ((2000 - nw) // 2, (2000 - nh) // 2))
    mb = white_mask(canvas).getbbox()
    return canvas, {"subject_px": max(mb[2] - mb[0], mb[3] - mb[1]),
                    "bbox": mb, "aspect": round((mb[2] - mb[0]) / float(mb[3] - mb[1]), 4),
                    "centred": [round((mb[0] + mb[2]) / 2.0 - 1000, 1), round((mb[1] + mb[3]) / 2.0 - 1000, 1)]}


def main():
    print("== V3 background swap: wheel-interior delta (floor result vs white result) ==")
    before = Image.open(os.path.join(MEDIA, "img-mw0hk0vf-055e1820.png")).convert("RGB")
    after = Image.open(os.path.join(MEDIA, "img-mw0hsr4q-0663fe5f.png")).convert("RGB")
    print("   ", interior_delta(before, after))
    result = {}
    for stem, fname in JOBS:
        raw = Image.open(os.path.join(MEDIA, fname)).convert("RGB")
        clean, changed = border_white(raw)
        big, meta = frame(clean)
        small = big.resize((1000, 1000), Image.LANCZOS)
        p2 = os.path.join(OUT, stem + ".png")
        p1 = os.path.join(OUT, stem + "_1000.png")
        big.save(p2, "PNG", optimize=True)
        small.save(p1, "PNG", optimize=True)
        corner = big.getpixel((4, 4))
        result[stem] = dict(meta, native=raw.size[0], bg_set_white=changed,
                            corner=corner, mb2=round(os.path.getsize(p2) / 1048576.0, 2),
                            mb1=round(os.path.getsize if False else os.path.getsize(p1) / 1048576.0, 2))
        print("%s native=%dpx subject=%dpx aspect=%.4f offcentre=%s corner=%s %.2fMB/%.2fMB" % (
            stem, raw.size[0], meta["subject_px"], meta["aspect"], meta["centred"], corner,
            result[stem]["mb2"], result[stem]["mb1"]))
    fh = open(os.path.join(WORK, "manifest2.json"), "w")
    fh.write(json.dumps(result))
    fh.close()


if __name__ == "__main__":
    main()
