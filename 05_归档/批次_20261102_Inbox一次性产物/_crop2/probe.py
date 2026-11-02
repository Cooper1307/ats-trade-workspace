"""测出全程品牌元素(字幕+标牌)的最底 y 坐标 -> 确定能保住机器主体的裁剪线"""
import os
import subprocess
import cv2
import numpy as np

BASE = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\_crop2"
SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\stoneplus_raw_TvpqgzXA5oc_hd.mp4"
os.makedirs(BASE, exist_ok=True)


def imread_u(p):
    return cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)


def imwrite_u(p, im):
    cv2.imencode(os.path.splitext(p)[1], im)[1].tofile(p)


times = ["0.2", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13", "14", "14.8"]
rows = []
for t in times:
    p = os.path.join(BASE, f"f_{t}.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", t, "-i", SRC,
                    "-frames:v", "1", p], check=True)
    im = imread_u(p)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)

    # 字幕: 亮 + 明显高于局部均值
    loc = cv2.blur(g, (45, 45))
    diff = g.astype(np.int16) - loc.astype(np.int16)
    sub = ((g > 226) & (diff > 8))
    sub = cv2.morphologyEx(sub.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    ys, xs = np.where(sub > 0)
    # 排除零散噪点: 只看 y<1100 的字幕候选, 且要求密度
    sel = ys < 1100
    t_bot = int(ys[sel].max()) if sel.sum() > 200 else -1
    t_left = int(xs[sel].min()) if sel.sum() > 200 else -1
    t_right = int(xs[sel].max()) if sel.sum() > 200 else -1

    # 标牌: 暗于邻域 或 偏红 (只看 y<800)
    bb, gg, rr = cv2.split(im.astype(np.int16))
    lg = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    lloc = cv2.blur(lg, (35, 35))
    darker = (lloc.astype(np.int16) - lg.astype(np.int16)) > 6
    reddish = ((rr - gg) > 12) & ((rr - bb) > 12)
    m = ((darker | reddish).astype(np.uint8))
    m[:800] = 0  # 只看上半部
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    ys2, xs2 = np.where(m > 0)
    l_bot = int(ys2.max()) if len(ys2) > 200 else -1

    print(f"t={t:>5}s  subtitle_bottom={t_bot:>5} (x:{t_left}-{t_right})   logo_bottom={l_bot}")
    rows.append((t, t_bot, l_bot))

mx_t = max(r[1] for r in rows)
mx_l = max(r[2] for r in rows)
print(f"\n>>> 全程字幕最低 y = {mx_t}")
print(f">>> 全程标牌最低 y = {mx_l}")
print(f">>> 安全裁剪线 = {max(mx_t, mx_l) + 15}")