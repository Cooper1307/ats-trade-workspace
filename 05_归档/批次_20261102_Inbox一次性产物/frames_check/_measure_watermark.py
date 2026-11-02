# -*- coding: utf-8 -*-
"""
Watermark text bbox measurement v5 (READ-ONLY on frames).

Changes vs v4:
  1. glyph "neighbour filter": keep a glyph-sized component only if it has
     >=2 other glyph components within 60 px. Real letters are packed;
     isolated machine blobs are dropped.
  2. line separation by row-projection PEAKS (top-2 peaks, min separation
     40 rows) + valley walk at 12% of peak height -> robust even when a
     machine seam bridges the two lines (frame_06 case).
  3. bbox refine = (low-threshold fringe mask) AND (dilate(text core, 9px))
     -> includes glyph antialiasing but never distant machine specks.
  4. saves overlay crops with the final bbox rectangle drawn, for eyeballing.
"""
import os
import sys

import numpy as np
import cv2

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
ROI_X1, ROI_Y1, ROI_X2, ROI_Y2 = 0, 550, 1080, 900
GAP_TOL = 60
NEIGH_R = 60
NEIGH_MIN = 2
MIN_XSPAN = 250


def load_gray(path):
    buf = np.fromfile(path, dtype=np.uint8)
    return cv2.imdecode(buf, cv2.IMREAD_GRAYSCALE)


def build(roi):
    bg = cv2.GaussianBlur(roi, (0, 0), 25)
    hp = roi.astype(np.int16) - bg.astype(np.int16)
    thr = max(10.0, float(np.percentile(hp, 99.5)) * 0.4)
    mask = (hp > thr).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
    comps = []
    for i in range(1, n):
        x, y, w, h, a = (int(v) for v in stats[i])
        if 20 <= h <= 110 and 6 <= w <= 260:
            comps.append((x, y, w, h, a, float(cent[i][0]), float(cent[i][1])))
    # neighbour filter
    keep = []
    for i, c in enumerate(comps):
        cnt = 0
        for j, d in enumerate(comps):
            if i == j:
                continue
            if abs(c[5] - d[5]) <= NEIGH_R and abs(c[6] - d[6]) <= NEIGH_R:
                cnt += 1
        if cnt >= NEIGH_MIN:
            keep.append(c)
    text = np.zeros_like(mask)
    for x, y, w, h, a, cx, cy in keep:
        text[y:y + h, x:x + w] = mask[y:y + h, x:x + w]
    return hp, thr, mask, text, len(comps), len(keep)


def find_line_bands(text):
    proj = text.sum(axis=1).astype(np.float64)
    if proj.max() <= 0:
        return [], proj
    k = 5
    sm = np.convolve(proj, np.ones(k) / k, mode="same")
    gmax = sm.max()
    cand = [i for i in range(1, len(sm) - 1)
            if sm[i] >= sm[i - 1] and sm[i] >= sm[i + 1] and sm[i] >= 0.3 * gmax]
    cand.sort(key=lambda i: sm[i], reverse=True)
    peaks = []
    for i in cand:
        if all(abs(i - p) >= 40 for p in peaks):
            peaks.append(i)
        if len(peaks) == 2:
            break
    peaks.sort()
    bands = []
    for p in peaks:
        base = max(8.0, 0.12 * sm[p])
        y1 = p
        while y1 > 0 and sm[y1 - 1] >= base:
            y1 -= 1
        y2 = p
        while y2 < len(sm) - 1 and sm[y2 + 1] >= base:
            y2 += 1
        bands.append((y1, y2, int(text[y1:y2 + 1].sum())))
    return bands, sm


def col_group(text, y1, y2):
    sub = text[y1:y2 + 1]
    proj = sub.sum(axis=0)
    cols = np.nonzero(proj >= 2)[0]
    if len(cols) == 0:
        return None, []
    groups, start, prev = [], cols[0], cols[0]
    for c in cols[1:]:
        if c - prev > GAP_TOL:
            groups.append((start, prev))
            start = c
        prev = c
    groups.append((start, prev))
    res = [(a, b, int(sub[:, a:b + 1].sum())) for a, b in groups]
    res.sort(key=lambda g: g[2], reverse=True)
    return res[0], res


def refine(hp, text, y1, y2, x1, x2, low_thr):
    core = np.zeros_like(text)
    core[y1:y2 + 1, x1:x2 + 1] = text[y1:y2 + 1, x1:x2 + 1]
    dil = cv2.dilate(core, np.ones((9, 9), np.uint8))
    low = (hp > low_thr).astype(np.uint8)
    low = cv2.morphologyEx(low, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    fin = (low & dil)
    ys, xs = np.nonzero(fin)
    if len(xs) == 0:
        return None
    return (ROI_X1 + int(xs.min()), ROI_Y1 + int(ys.min()),
            ROI_X1 + int(xs.max()), ROI_Y1 + int(ys.max()))


def main():
    for i in range(1, 7):
        p = os.path.join(ROOT, "frame_%02d.jpg" % i)
        img = load_gray(p)
        if img is None:
            print("frame_%02d.jpg FAILED TO LOAD" % i)
            continue
        roi = img[ROI_Y1:ROI_Y2, ROI_X1:ROI_X2]
        hp, thr, mask, text, n_g, n_t = build(roi)
        low_thr = max(8.0, thr * 0.6)
        bands, sm = find_line_bands(text)

        print("=" * 100)
        print("frame_%02d.jpg  size=%dx%d  thr=%.1f  glyph_comps=%d -> after neighbour filter=%d"
              % (i, img.shape[1], img.shape[0], thr, n_g, n_t))
        prof = sm[ROI_Y1 - 550:0] if False else None
        # print row profile y=600..860 for verification
        rows = list(range(600 - ROI_Y1, 860 - ROI_Y1))
        vals = [int(sm[r]) if 0 <= r < len(sm) else 0 for r in rows]
        print("  row profile (y:count) y600-860:")
        print("    " + " ".join("%d:%d" % (600 + k, v) for k, v in enumerate(vals)))
        out = []
        for y1, y2, cnt in bands:
            g, groups = col_group(text, y1, y2)
            if g is None or (g[1] - g[0] + 1) < MIN_XSPAN:
                print("  band y %d-%d px=%d -> no valid text group" % (ROI_Y1 + y1, ROI_Y1 + y2, cnt))
                continue
            x1, x2, gpx = g
            rb = refine(hp, text, y1, y2, x1, x2, low_thr)
            print("  band y %d-%d (px=%d) col groups %s -> picked x %d-%d (px=%d)"
                  % (ROI_Y1 + y1, ROI_Y1 + y2, cnt,
                     [(ROI_X1 + a, ROI_X1 + b, c) for a, b, c in groups],
                     ROI_X1 + x1, ROI_X1 + x2, gpx))
            if rb:
                print("    BBOX: x1=%d y1=%d x2=%d y2=%d  (w=%d h=%d)"
                      % (rb[0], rb[1], rb[2], rb[3], rb[2] - rb[0] + 1, rb[3] - rb[1] + 1))
                out.append(rb)
        # overlay with bbox rectangles
        vis = cv2.cvtColor(roi, cv2.COLOR_GRAY2BGR)
        vis[mask > 0] = (0, 0, 255)
        for j, (x1, y1, x2, y2) in enumerate(out, 1):
            cv2.rectangle(vis, (x1 - ROI_X1, y1 - ROI_Y1), (x2 - ROI_X1, y2 - ROI_Y1),
                          (0, 255, 0), 2)
        vis = cv2.resize(vis, (675, 400), interpolation=cv2.INTER_AREA)
        f = os.path.join(ROOT, "_dbg_%02d_final.png" % i)
        cv2.imencode(".png", vis)[1].tofile(f)
        print("  saved %s" % os.path.basename(f))
    print("=" * 100)
    print("DONE")


if __name__ == "__main__":
    main()
