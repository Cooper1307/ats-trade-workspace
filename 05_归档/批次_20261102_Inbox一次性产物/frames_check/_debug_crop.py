# -*- coding: utf-8 -*-
"""Debug helper: save ROI crop + mask overlay PNGs for visual verification."""
import os
import sys

import numpy as np
import cv2

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = os.path.dirname(os.path.abspath(__file__))
ROI_X1, ROI_Y1, ROI_X2, ROI_Y2 = 100, 600, 1000, 1400


def load_gray(path):
    buf = np.fromfile(path, dtype=np.uint8)
    return cv2.imdecode(buf, cv2.IMREAD_GRAYSCALE)


for i in range(1, 7):
    p = os.path.join(ROOT, "frame_%02d.jpg" % i)
    img = load_gray(p)
    roi = img[ROI_Y1:ROI_Y2, ROI_X1:ROI_X2]
    bg = cv2.GaussianBlur(roi, (0, 0), 25)
    hp = roi.astype(np.int16) - bg.astype(np.int16)
    thr = max(10.0, float(np.percentile(hp, 99.5)) * 0.4)
    mask = (hp > thr).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))

    vis = cv2.cvtColor(roi, cv2.COLOR_GRAY2BGR)
    vis[mask > 0] = (0, 0, 255)
    vis = cv2.resize(vis, (540, 480), interpolation=cv2.INTER_AREA)

    out = os.path.join(ROOT, "_dbg_%02d_overlay.png" % i)
    cv2.imencode(".png", vis)[1].tofile(out)
    print("saved", os.path.basename(out), "thr=%.1f" % thr)
print("DONE")
