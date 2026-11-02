"""精确测标牌(Plus)在全程的位置范围 -> 决定拼接方案上段安全线"""
import os
import subprocess
import cv2
import numpy as np

BASE = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\_crop2"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\stoneplus_raw_TvpqgzXA5oc_hd.mp4"


def imread_u(p):
    return cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)


times = ["0.2", "1", "2", "4", "6", "8", "10", "12", "14", "14.8"]
for t in times:
    p = os.path.join(BASE, f"lg_{t}.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", t, "-i", SRC,
                    "-frames:v", "1", p], check=True)
    im = imread_u(p)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    # 标牌: 局部对比度低(平面) + 偏红边框/黑字, 只在 y<760 内找
    loc = cv2.blur(g, (35, 35))
    darker = (loc.astype(np.int16) - g.astype(np.int16)) > 6
    b, gg, r = cv2.split(im.astype(np.int16))
    reddish = ((r - gg) > 12) & ((r - b) > 12)
    m = ((darker | reddish).astype(np.uint8)) * 255
    m[760:, :] = 0
    # 面积过滤: 只保留面积>=80 的连通域(排除噪点), 并限制在标牌大致 x 范围 150-700
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if a >= 80 and x < 720 and x + w > 120:
            keep[lab == i] = 255
    ys, xs = np.where(keep > 0)
    if len(ys) > 0:
        print(f"t={t:>5}s  logo y:{ys.min()}-{ys.max()}  x:{xs.min()}-{xs.max()}  px={len(ys)}")
    else:
        print(f"t={t:>5}s  logo: none")