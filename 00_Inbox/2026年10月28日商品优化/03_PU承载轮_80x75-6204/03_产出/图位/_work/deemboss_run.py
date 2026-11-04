"""De-emboss the three real PU wheel photos, changing only stroke pixels.

Run with no argument: detect only. Run with "write": save clean copies.
"""
import os
import sys
from statistics import median
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\03_产出\图位\_work"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\03_PU承载轮_80x75-6204\01_快照\记录_PU承载轮_采集发布页_20261103_files"
sys.path.insert(0, HERE)
from deemboss_lib import find_strokes, cluster

JOBS = [
    ("SRC-01", "H4c3c414550ee4574af85c24171fe1147M.png", (106, 300, 430, 430)),
    ("SRC-02", "Hd68e1b68372d4b29843eee9999695732L.png", (95, 390, 520, 570)),
    ("SRC-03", "H83026bfe58194e21ac5151ed20064f75K.png", (115, 440, 520, 650)),
]


def dilate(points, pad=2):
    """Return the set of pixels covered by the strokes grown by pad."""
    out = set()
    for (x, y) in points:
        for dy in range(-pad, pad + 1):
            for dx in range(-pad, pad + 1):
                out.add((x + dx, y + dy))
    return out


def bbox_of(points, margin=1):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return min(xs) - margin, min(ys) - margin, max(xs) + margin, max(ys) + margin


def column_fill(src_px, mask, box, img_w, img_h, span=45, samples=21):
    """Replace each masked pixel with the median of nearby unmasked pixels in
    the same column, i.e. along the surface gradient."""
    x0, y0, x1, y1 = box
    filled = 0
    for x in range(x0, x1 + 1):
        ys = [y for y in range(y0, y1 + 1) if (x, y) in mask]
        if not ys:
            continue
        clean = []
        for y in range(y0 - span, y1 + span + 1):
            if 0 <= y < img_h and (x, y) not in mask:
                clean.append(y)
        if not clean:
            continue
        for y in ys:
            if not 0 <= y < img_h:
                continue
            near = sorted(clean, key=lambda c: abs(c - y))[:samples]
            if not near:
                continue
            cols = list(zip(*[src_px[x, c] for c in near]))
            src_px[x, y] = (int(median(cols[0])), int(median(cols[1])), int(median(cols[2])))
            filled += 1
    return filled


def residual_seeds(rgb, box, thresh):
    """How many emboss-like residuals remain inside box."""
    return len(find_strokes(rgb, box, thresh=thresh))


def main():
    do_write = len(sys.argv) > 1 and sys.argv[1] == "write"
    for tag, fname, rect in JOBS:
        path = os.path.join(SRC, fname)
        rgb = Image.open(path).convert("RGB")
        seeds = find_strokes(rgb, rect, thresh=7)
        pts_local = cluster(seeds)
        ox, oy = rect[0], rect[1]
        pts = [(x + ox, y + oy) for (x, y) in pts_local]
        if not pts:
            print(tag, "no emboss pixels found in", rect)
            continue
        box = bbox_of(pts, 2)
        mask = dilate(pts, 2)
        before = residual_seeds(rgb, box, 7)
        out = rgb.copy()
        px = out.load()
        filled = column_fill(px, mask, box, out.width, out.height)
        after = residual_seeds(out, box, 7)
        diff = ImageChops.difference(rgb, out)
        dbbox = diff.getbbox()
        flat = list(diff.getdata())
        changed = sum(1 for t in flat if t != (0, 0, 0))
        stray = 0
        if dbbox:
            for y in range(dbbox[1], dbbox[3] + 1):
                for x in range(dbbox[0], dbbox[2] + 1):
                    if rgb.getpixel((x, y)) != out.getpixel((x, y)) and (x, y) not in mask:
                        stray += 1
        print(tag, "strokes=", len(pts), "bbox=", box, "filled=", filled,
              "resid", before, "->", after, "changed_px=", changed,
              "outside_mask_changes=", stray, "diffbbox=", dbbox)
        if do_write:
            clean = os.path.join(HERE, tag + "_clean.png")
            out.save(clean)
            c0 = max(0, box[0] - 30), max(0, box[1] - 30)
            c1 = min(rgb.width, box[2] + 30), min(rgb.height, box[3] + 30)
            pair = Image.new("RGB", (c1[0] - c0[0], (c1[1] - c0[1]) * 2 + 8), (255, 0, 255))
            pair.paste(rgb.crop((c0[0], c0[1], c1[0], c1[1])), (0, 0))
            pair.paste(out.crop((c0[0], c0[1], c1[0], c1[1])), (0, c1[1] - c0[1] + 8))
            sc = 3
            pair = pair.resize((pair.width * sc, pair.height * sc), Image.LANCZOS)
            pair.save(os.path.join(HERE, tag + "_beforeafter.png"))
            print("   wrote", os.path.basename(clean), "and before/after strip")


if __name__ == "__main__":
    main()
