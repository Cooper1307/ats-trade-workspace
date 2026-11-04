"""Assemble M1 deliverables: pure-white background, 2000 + 1000 PNG, and a
shape-drift check for the one variant that needed a background swap.

Background clamping is flood-filled from the image border so only real
background turns #FFFFFF; the wheel body is never touched.
"""
import os
import json
from collections import deque
from PIL import Image, ImageChops

WORK = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位"
MEDIA = r"D:\MyData\projects\01-活跃项目\07_外贸业务\media-output"

JOBS = [
    ("ATS-PUW8075-6204_主图01_白底正面_v1", "img-mw0hk148-b830eb11.png"),
    ("ATS-PUW8075-6204_主图01_白底正面_v2", "img-mw0hk18g-e9fb19b4.png"),
    ("ATS-PUW8075-6204_主图01_白底正面_v3", "img-mw0hsr4q-0663fe5f.png"),
]
CUTOFF = 246


def border_mask(img):
    """Connected near-white region that touches the frame = background."""
    g = img.convert("L")
    w, h = g.size
    px = g.load()
    bg = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if px[x, y] >= CUTOFF and not bg[y * w + x]:
                bg[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if px[x, y] >= CUTOFF and not bg[y * w + x]:
                bg[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not bg[ny * w + nx] and px[nx, ny] >= CUTOFF:
                bg[ny * w + nx] = 1
                q.append((nx, ny))
    return bg, w, h


def clamp_background(img):
    bg, w, h = border_mask(img)
    out = img.copy()
    rp = out.load()
    n = 0
    for y in range(h):
        base = y * w
        for x in range(w):
            if bg[base + x]:
                if rp[x, y] != (255, 255, 255):
                    rp[x, y] = (255, 255, 255)
                    n += 1
    return out, n


def silhouette(img):
    g = img.convert("L")
    m = g.point(lambda v: 0 if v >= CUTOFF else 255)
    b = m.getbbox()
    w, h = img.size
    px = m.load()
    area = sum(1 for y in range(b[1], b[3]) for x in range(b[0], b[2]) if px[x, y])
    cx = sum(x for y in range(b[1], b[3]) for x in range(b[0], b[2]) if px[x, y]) / float(area)
    cy = sum(y for y in range(b[1], b[3]) for x in range(b[0], b[2]) if px[x, y]) / float(area)
    return {"bbox": b, "w": b[2] - b[0], "h": b[3] - b[1],
            "aspect": round((b[2] - b[0]) / float(b[3] - b[1]), 4),
            "area": area, "area_frac": round(area / float(w * h), 4),
            "centroid": (round(cx, 1), round(cy, 1))}


def drift(tag, before_name, after_name):
    a = Image.open(os.path.join(MEDIA, before_name)).convert("RGB")
    b = Image.open(os.path.join(MEDIA, after_name)).convert("RGB")
    if a.size != b.size:
        a = a.resize(b.size, Image.LANCZOS)
    sa, sb = silhouette(a), silhouette(b)
    dw = 100.0 * (sb["w"] - sa["w"]) / float(sa["w"])
    dh = 100.0 * (sb["h"] - sa["h"]) / float(sa["h"])
    da = 100.0 * (sb["area"] - sa["area"]) / float(sa["area"])
    shift = round(((sb["centroid"][0] - sa["centroid"][0]) ** 2 +
                   (sb["centroid"][1] - sa["centroid"][1]) ** 2) ** 0.5, 1)
    print("   %s shape drift: width %+.2f%%  height %+.2f%%  area %+.2f%%  "
          "aspect %+.4f  centroid_shift %.1f px" % (tag, dw, dh, da,
                                                    sb["aspect"] - sa["aspect"], shift))
    return {"src": sa, "out": sb, "dw_pct": round(dw, 2), "dh_pct": round(dh, 2),
            "darea_pct": round(da, 2), "daspect": round(sb["aspect"] - sa["aspect"], 4),
            "centroid_shift_px": shift}


def main():
    manifest = {}
    print("== shape drift check, V3 background swap ==")
    manifest["v3_drift"] = drift("V3", "img-mw0hk0vf-055e1820.png", "img-mw0hsr4q-0663fe5f.png")
    for stem, fname in JOBS:
        src = Image.open(os.path.join(MEDIA, fname)).convert("RGB")
        clean, changed = clamp_background(src)
        big = clean.resize((2000, 2000), Image.LANCZOS)
        small = clean.resize((1000, 1000), Image.LANCZOS)
        p2 = os.path.join(OUT, stem + ".png")
        p1 = os.path.join(OUT, stem + "_1000.png")
        big.save(p2, "PNG", optimize=True)
        small.save(p1, "PNG", optimize=True)
        sil = silhouette(big)
        white_frac = sil["area_frac"]
        manifest[stem] = {
            "source_render": fname,
            "native_source_px": src.size[0],
            "bg_px_set_pure_white": changed,
            "file_2000": os.path.basename(p2),
            "mb_2000": round(os.path.getsize(p2) / 1048576.0, 2),
            "file_1000": os.path.basename(p1),
            "mb_1000": round(os.path.getsize(p1) / 1048576.0, 2),
            "silhouette": sil,
            "product_share_of_canvas": white_frac,
        }
        print("%s  native=%dpx  bg_white=%d  2000px=%.2fMB  1000px=%.2fMB  aspect=%.4f  bbox=%s" % (
            stem, src.size[0], changed, manifest[stem]["mb_2000"],
            manifest[stem]["mb_1000"], sil["aspect"], sil["bbox"]))
    fh = open(os.path.join(WORK, "manifest.json"), "w")
    fh.write(json.dumps(manifest))
    fh.close()
    print("manifest written")


if __name__ == "__main__":
    main()

