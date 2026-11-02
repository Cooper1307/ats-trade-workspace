# -*- coding: utf-8 -*-
"""Poster edit v2: replace left stacker with correct model.
Fixes: stricter old-machine mask, correct right-machine limit, auto placement search,
zone-aware sliver patching, alpha resize bug."""
import os
from collections import deque
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

POSTER_SRC = r"C:\Users\Lenovo\AppData\Local\CodeBuddyExtension\Data\db68e682-cd0f-4c02-a7f1-93abc945482a\CodeBuddyIDE\db68e682-cd0f-4c02-a7f1-93abc945482a\history\fa1bf09654a0f6a3057cd5f7a9584538\c6f7c1f9a5184fb38055a174078ec6d7\assets\image.5f21e05336.png"
MACHINE_SRC = r"C:\Users\Lenovo\AppData\Local\CodeBuddyExtension\Data\db68e682-cd0f-4c02-a7f1-93abc945482a\CodeBuddyIDE\db68e682-cd0f-4c02-a7f1-93abc945482a\history\fa1bf09654a0f6a3057cd5f7a9584538\c6f7c1f9a5184fb38055a174078ec6d7\assets\image.04f4a326ca.png"
WS = r"d:\MyData\projects\01-活跃项目\07_外贸业务"
TMP = os.path.join(WS, ".tmp_imgedit")
OUT = os.path.join(WS, "generated-images")
os.makedirs(TMP, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

poster = Image.open(POSTER_SRC).convert("RGB")
mach = Image.open(MACHINE_SRC).convert("RGB")
pa = np.asarray(poster).astype(np.int32)
H, W = pa.shape[:2]
R, G, B = pa[..., 0], pa[..., 1], pa[..., 2]
lum_p = 0.299 * R + 0.587 * G + 0.114 * B

def main_span(cnt, thr, maxgap):
    idx = np.where(cnt > thr)[0]
    if len(idx) == 0:
        return None
    runs, s, p = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - p <= maxgap:
            p = i
        else:
            runs.append((s, p)); s, p = i, i
    runs.append((s, p))
    return max(runs, key=lambda r: r[1] - r[0])

# ---------- 1. old machine mask (strict: true black or yellow) ----------
dark = (lum_p < 70) & (np.abs(R - B) < 28)
yellow = (R > 140) & (G > 100) & (B < 130) & ((R - B) > 70)
mp = dark | yellow
region = np.zeros_like(mp)
region[175:, :int(W * 0.57)] = mp[175:, :int(W * 0.57)]
# opening: 2x erode + 2x dilate to drop thin noise
def open_m(m, it):
    for _ in range(it):
        m = m & np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1)
    for _ in range(it):
        m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
oldm_raw = region.copy()
colc, rowc = oldm_raw.sum(0), oldm_raw.sum(1)
ox0, ox1 = main_span(colc, 8, 25)
oy0, oy1 = main_span(rowc, 8, 25)
print("OLD bbox(raw): x", ox0, ox1, " y", oy0, oy1)
oldm = open_m(oldm_raw, 2)
colc2, rowc2 = oldm.sum(0), oldm.sum(1)
ox0, ox1 = main_span(colc2, 8, 25)
oy0, oy1 = main_span(rowc2, 8, 25)
print("OLD bbox(opened): x", ox0, ox1, " y", oy0, oy1)
Image.fromarray((oldm * 255).astype(np.uint8)).save(os.path.join(TMP, "dbg_oldmask.png"))

# handle zone diagnostic: column spans of oldm in rows 480-720
hz = oldm[480:720]
hzc = np.where(hz.sum(0) > 2)[0]
if len(hzc):
    print("old handle-zone cols 480-720: min", hzc.min(), "max", hzc.max())

# mast center
ys = slice(oy0 + 40, min(oy0 + 300, oy1))
dsub = oldm[ys]
mastx_old = float((dsub.sum(0) * np.arange(W)).sum() / max(dsub.sum(), 1))
print("OLD mast center x ~", round(mastx_old, 1))

# ---------- 2. right machine leftmost x ----------
x_start = ox1 + 12
c2 = oldm_raw[:, x_start:].sum(0)
nz = np.where(c2 > 8)[0]
rx0 = int(nz.min()) + x_start
RIGHT_LIMIT = rx0 - 8
print("RIGHT machine min x:", rx0, "-> RIGHT_LIMIT:", RIGHT_LIMIT)

# ---------- 3. new machine mask (flood-fill bg from borders) ----------
ma = np.asarray(mach).astype(np.int32)
H2, W2 = ma.shape[:2]
r, g, b = ma[..., 0], ma[..., 1], ma[..., 2]
lum = 0.299 * r + 0.587 * g + 0.114 * b
sat = ma.max(2) - ma.min(2)
bglike = (lum > 160) & (sat < 50)
bg = np.zeros((H2, W2), bool)
dq = deque()
for x in range(W2):
    for y in (0, H2 - 1):
        if bglike[y, x] and not bg[y, x]:
            bg[y, x] = True; dq.append((y, x))
for y in range(H2):
    for x in (0, W2 - 1):
        if bglike[y, x] and not bg[y, x]:
            bg[y, x] = True; dq.append((y, x))
while dq:
    y, x = dq.popleft()
    for ny, nx in ((y+1, x), (y-1, x), (y, x+1), (y, x-1)):
        if 0 <= ny < H2 and 0 <= nx < W2 and bglike[ny, nx] and not bg[ny, nx]:
            bg[ny, nx] = True; dq.append((ny, nx))
fg = ~bg
fg = fg & np.roll(fg, 1, 0) & np.roll(fg, -1, 0) & np.roll(fg, 1, 1) & np.roll(fg, -1, 1)
Image.fromarray((fg * 255).astype(np.uint8)).save(os.path.join(TMP, "dbg_fg_mask.png"))

fgc, fgr = fg.sum(0), fg.sum(1)
fx0, fx1 = main_span(fgc, 8, 25)
fx1 += 1
darkm = lum < 90
fy0, fy1 = main_span(darkm.sum(1), 15, 25)
fy1 += 1
fw, fh = fx1 - fx0, fy1 - fy0
fg_crop = fg[fy0:fy1, fx0:fx1]
print("NEW bbox: x", fx0, fx1, " y", fy0, fy1, " ->", fw, "x", fh)

ys2 = slice(fy0 + 30, fy0 + 250)
nb = fg[ys2, fx0:fx1]
mx_rel = float((nb.sum(0) * np.arange(nb.shape[1])).sum() / max(nb.sum(), 1))
print("NEW mast center rel:", round(mx_rel, 1))

# ---------- 4. auto placement search ----------
oy1_ground = int(np.where(oldm[900:].sum(1) > 15)[0].max()) + 900  # true wheel bottom
print("old wheel bottom ~", oy1_ground)
uy, ux = np.where(oldm)
best = None
for s in np.arange(0.75, 0.845, 0.005):
    nw, nh = int(round(fw * s)), int(round(fh * s))
    if nw <= 0 or nh <= 0:
        continue
    fg_big = np.asarray(Image.fromarray((fg_crop * 255).astype(np.uint8)).resize((nw, nh), Image.NEAREST)) > 128
    for left in range(-60, 160, 3):
        right = left + nw
        top = oy1_ground - nh
        if right > RIGHT_LIMIT + 2 or left < -50 or top < 172:
            continue
        cov = np.zeros((H, W), bool)
        x0c, y0c = max(left, 0), max(top, 0)
        x1c, y1c = min(right, W), min(top + nh, H)
        if x1c <= x0c or y1c <= y0c:
            continue
        cov[y0c:y1c, x0c:x1c] = fg_big[y0c - top:y1c - top, x0c - left:x1c - left]
        unc = int((oldm & ~cov).sum())
        mast_shift = abs((left + mx_rel * s) - mastx_old)
        key = (unc, round(mast_shift, 1), -s)
        if best is None or key < best[0]:
            best = (key, s, left, top, nw, nh, unc)
_, s, left, top, nw, nh, unc = best
right = left + nw
print(f"BEST: scale={s:.3f} pos=({left},{top}) size={nw}x{nh} right={right} uncovered={unc}")

# coverage with best
fg_big = np.asarray(Image.fromarray((fg_crop * 255).astype(np.uint8)).resize((nw, nh), Image.NEAREST)) > 128
cov = np.zeros((H, W), bool)
x0c, y0c = max(left, 0), max(top, 0)
x1c, y1c = min(right, W), min(top + nh, H)
cov[y0c:y1c, x0c:x1c] = fg_big[y0c - top:y1c - top, x0c - left:x1c - left]
uncov = oldm & ~cov
print("final uncovered px:", int(uncov.sum()))
uu = np.where(uncov)
if len(uu[0]):
    print("  uncov bbox: x", uu[1].min(), uu[1].max(), " y", uu[0].min(), uu[0].max())
    print("  above y760:", int((uncov[:760]).sum()), " below y760:", int((uncov[760:]).sum()))

# ---------- 5. composite ----------
base = np.asarray(poster).copy()
unc_set = set(zip(uu[0].tolist(), uu[1].tolist()))
patched, failed = 0, 0
for yy, xx in zip(uu[0].tolist(), uu[1].tolist()):
    cands = []
    if yy >= 760:
        cands = [(yy, ox0 - 45), (yy, ox0 - 90), (yy - 120, xx)]
    else:
        cands = [(yy - 85, xx), (yy - 170, xx), (yy, ox0 - 45), (yy + 85, xx)]
    done = False
    for sy, sx in cands:
        if 0 <= sy < H and 0 <= sx < W and not oldm[sy, sx] and (sy, sx) not in unc_set:
            base[yy, xx] = base[sy, sx]
            done = True
            break
    if done:
        patched += 1
    else:
        failed += 1
print("patched:", patched, " failed:", failed)
img = Image.fromarray(base)

# soft contact shadow
sh = Image.new("L", img.size, 0)
d = ImageDraw.Draw(sh)
cx = left + int(nw * 0.45)
half = int(nw * 0.38)
d.ellipse([cx - half, oy1_ground - 16, cx + half, oy1_ground + 12], fill=70)
sh = sh.filter(ImageFilter.GaussianBlur(10))
black = Image.new("RGB", img.size, (20, 20, 20))
img = Image.composite(black, img, sh.point(lambda v: int(v * 0.55)))

# paste cutout
cut = mach.crop((fx0, fy0, fx1, fy1)).resize((nw, nh), Image.LANCZOS).convert("RGBA")
alpha = Image.fromarray((fg_crop * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
cut.putalpha(alpha)
img = img.convert("RGBA")
img.alpha_composite(cut, (left, top))
img = img.convert("RGB")

out_final = os.path.join(OUT, "SEMI-ELECTRIC_STACKER_左机替换_v1_20260908.png")
img.save(out_final)
print("SAVED:", out_final)

dbg = poster.copy()
dr2 = ImageDraw.Draw(dbg)
dr2.rectangle([ox0, oy0, ox1, oy1], outline=(255, 0, 0), width=3)
dr2.line([RIGHT_LIMIT, 175, RIGHT_LIMIT, H - 1], fill=(0, 160, 255), width=3)
dr2.rectangle([left, top, right, top + nh], outline=(0, 200, 0), width=2)
dr2.line([int(mastx_old), oy0, int(mastx_old), oy1], fill=(255, 0, 255), width=2)
dbg.save(os.path.join(TMP, "dbg_layout.png"))
print("done")
