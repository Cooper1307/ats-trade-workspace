"""Deterministic matte for the floor photograph (V3), instead of an AI repaint.

The wheel is segmented from the speckled floor by polyurethane chroma, then the
silhouette is hole-filled and the see-through opening at the bottom of the bore
is restored using local texture. Wheel pixels are copied unchanged; only the
area outside the matte becomes white.
"""
import os
import json
from collections import deque
from PIL import Image, ImageChops, ImageFilter, ImageDraw

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"
SRC_PHOTO = "img-mw0hk0vf-055e1820.png"
DS = 2


def largest_component(mask, w, h):
    seen = bytearray(w * h)
    best = None
    px = mask.load()
    for y in range(h):
        base = y * w
        for x in range(w):
            if not px[x, y] or seen[base + x]:
                continue
            q = deque([(x, y)])
            seen[base + x] = 1
            comp = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1),
                               (cx + 1, cy + 1), (cx - 1, cy - 1), (cx + 1, cy - 1), (cx - 1, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and px[nx, ny]:
                        seen[ny * w + nx] = 1
                        q.append((nx, ny))
            if best is None or len(comp) > len(best):
                best = comp
    return best


def main():
    im = Image.open(os.path.join(MEDIA, SRC_PHOTO)).convert("RGB")
    small = im.resize((im.width // DS, im.height // DS), Image.LANCZOS)
    w, h = small.size
    r, g, b = small.split()
    chroma = ImageChops.subtract(r, b)
    cream = chroma.point(lambda v: 255 if 10 <= v <= 90 else 0)
    bright = r.point(lambda v: 255 if v >= 150 else 0)
    cream = ImageChops.multiply(cream, bright)
    cream.save(os.path.join(WORK, "m1_cream.png"))
    band = largest_component(cream, w, h)
    ring = Image.new(mode="L", size=(w, h), color=0)
    ImageDraw.Draw(ring).point(band, fill=255)
    ring = ring.filter(ImageFilter.MaxFilter(5))
    ring = ring.filter(ImageFilter.MinFilter(5))
    # outer silhouette = everything not reachable from the border through non-cream
    inv = ring.point(lambda v: 0 if v else 255)
    outside = flood_from_border(inv, w, h)
    solid = ImageChops.subtract(ring, outside)
    solid = solid.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    # remove the see-through opening at the bottom of the bore: high local texture, low chroma
    lp = small.convert("L")
    tex = ImageChops.difference(lp, lp.filter(ImageFilter.BoxBlur(3))).point(lambda v: 255 if v > 16 else 0)
    tex = tex.filter(ImageFilter.MaxFilter(7))
    tex = ImageChops.multiply(tex, inv.point(lambda v: 255 if v else 0))
    keep = ImageChops.subtract(solid, tex)
    keep = keep.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3))
    keep = keep.filter(ImageFilter.GaussianBlur(0.8))
    keep = keep.resize((im.width, im.height), Image.BILINEAR)
    white = Image.new(mode="RGB", size=im.size, color=(255, 255, 255))
    out = Image.composite(im, white, keep)
    out.save(os.path.join(WORK, "V3_matte_test.png"))
    keep.resize((im.width, im.height)).save(os.path.join(WORK, "V3_matte_mask.png"))
    box = keep.getbbox()
    print("matte done. size", im.size, "wheel bbox", box,
          "subject", max(box[2] - box[0], box[3] - box[1]))
    pair = Image.new(mode="RGB", size=(im.width // 2 * 2 + 12, im.height // 2), color=(255, 0, 255))
    a = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    c = out.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    pair.paste(a, (0, 0))
    pair.paste(c, (im.width // 2 + 12, 0))
    pair.save(os.path.join(WORK, "qc_v3_matte_pair.png"))


def flood_from_border(mask, w, h):
    px = mask.load()
    out = Image.new(mode="L", size=(w, h), color=0)
    op = out.load()
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if px[x, y] and not op[x, y]:
                op[x, y] = 255
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if px[x, y] and not op[x, y]:
                op[x, y] = 255
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
            if 0 <= nx < w and 0 <= ny < h and px[nx, ny] and not op[nx, ny]:
                op[nx, ny] = 255
                q.append((nx, ny))
    return out


if __name__ == "__main__":
    main()
