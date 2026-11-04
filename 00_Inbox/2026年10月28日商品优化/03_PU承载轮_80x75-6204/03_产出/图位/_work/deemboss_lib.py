"""Mask-restricted removal of embossed supplier markings on a PU surface.

Only stroke pixels change. Everything else is copied byte-for-byte, which is
what makes "shape unchanged" provable instead of eyeballed.
"""
from PIL import Image, ImageFilter, ImageChops


def _cream(rgb_px, x, y):
    r, g, b = rgb_px[x, y]
    if abs(r - g) > 26:
        return False
    if r < 150 or (r + g + b) > 730:
        return False
    return True


def find_strokes(rgb, rect, thresh=7, blur=13):
    """Pixels darker/lighter than their local cream background, inside rect."""
    x0, y0, x1, y1 = rect
    gray = rgb.convert("L").crop(rect)
    bg = gray.filter(ImageFilter.BoxBlur(blur))
    gp, bp, rp = gray.load(), bg.load(), rgb.load()
    seeds = {}
    for y in range(gray.height):
        for x in range(gray.width):
            g, b = gp[x, y], bp[x, y]
            d = (b - g) if b > g else (g - b)
            if d < thresh:
                continue
            if not _cream(rp, x0 + x, y0 + y):
                continue
            seeds[(x, y)] = d
    return seeds


def cluster(seeds, reach=90):
    """Group stroke pixels into one emboss band: union-find then keep the
    cluster set nearest the largest component."""
    keys = list(seeds)
    parent = {k: k for k in keys}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    index = {}
    for (x, y) in keys:
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                n = (x + dx, y + dy)
                if n in seeds:
                    index.setdefault((x, y), []).append(n)
    for a, ns in index.items():
        for b in ns:
            union(a, b)
    groups = {}
    for k in keys:
        groups.setdefault(find(k), []).append(k)
    comps = sorted(groups.values(), key=len, reverse=True)
    if not comps:
        return []
    anchor = comps[0]
    ax = sum(p[0] for p in anchor) / len(anchor)
    ay = sum(p[1] for p in anchor) / len(anchor)
    keep = []
    for comp in comps:
        cx = sum(p[0] for p in comp) / len(comp)
        cy = sum(p[1] for p in comp) / len(comp)
        if len(comp) >= 4 and abs(cx - ax) <= reach and abs(cy - ay) <= reach * 0.6:
            keep.extend(comp)
    return keep
