# -*- coding: utf-8 -*-
"""Poster edit: replace left stacker with correct model from product shot.
One-off script - delete after use. Debug images saved for visual verification."""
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
print("poster size:", poster.size, "| machine size:", mach.size)
pa = np.asarray(poster).astype(np.int32)
H, W = pa.shape[:2]
R, G, B = pa[..., 0], pa[..., 1], pa[..., 2]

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

# ---------- 1. old (left) machine mask & bbox ----------
# machine pixels: neutral dark OR yellow (exclude blue glass buildings via B-R check)
dark = (R < 95) & (G < 95) & (B < 95) & ((B - R) < 30)
yellow = (R > 140) & (G > 100) & (B < 130) & ((R - B) > 70)
mp = dark | yellow
region = np.zeros_like(mp)
region[175:, :int(W * 0.57)] = mp[175:, :int(W * 0.57)]
colc, rowc = region.sum(0), region.sum(1)
ox0, ox1 = main_span(colc, 8, 25)
oy0, oy1 = main_span(rowc, 8, 25)
print("OLD bbox: x", ox0, ox1, " y", oy0, oy1)

# mast center: weighted mean x of dark px in upper mast zone
ys = slice(oy0 + 40, min(oy0 + 300, oy1))
xs_up = np.where(dark[ys, :ox1].any(0))[0]
band = dark[ys, xs_up.min():ox1]
mastx_old = float((band.sum(0) * np.arange(band.shape[1])).sum() / max(band.sum(), 1)) + xs_up.min()
print("OLD mast center x ~", round(mastx_old, 1))

# clean old-machine mask for coverage check (open to drop noise)
oldm = region.copy()
for _ in range(1):
    oldm = oldm & np.roll(oldm, 1, 0) & np.roll(oldm, -1, 0) & np.roll(oldm, 1, 1) & np.roll(oldm, -1, 1)
for _ in range(1):
    oldm = oldm | np.roll(oldm, 1, 0) | np.roll(oldm, -1, 0) | np.roll(oldm, 1, 1) | np.roll(oldm, -1, 1)

# ---------- 2. right machine leftmost x (do-not-touch limit) ----------
region2 = np.zeros_like(mp)
region2[175:, int(W * 0.57):] = mp[175:, int(W * 0.57):]
c2 = region2.sum(0)
rx0 = main_span(c2, 8, 25)[0] + int(W * 0.57)
RIGHT_LIMIT = rx0 - 8
print("RIGHT machine min x:", rx0, "-> RIGHT_LIMIT:", RIGHT_LIMIT)

# ---------- 3. new machine alpha mask (flood-fill bg from borders) ----------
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
# erode 1px to kill white fringe, then feather
fg_e = fg & np.roll(fg, 1, 0) & np.roll(fg, -1, 0) & np.roll(fg, 1, 1) & np.roll(fg, -1, 1)
Image.fromarray((fg_e * 255).astype(np.uint8)).save(os.path.join(TMP, "dbg_fg_mask.png"))

fgc = fg_e.sum(0); fgr = fg_e.sum(1)
fx0, fx1 = main_span(fgc, 8, 25)
fx1 += 1
# vertical span from DARK pixels only (exclude ground shadow smudge)
darkm = lum < 90
dr = darkm.sum(1)
fy0, fy1 = main_span(dr, 15, 25)
fy1 += 1
print("NEW bbox: x", fx0, fx1, " y", fy0, fy1)

# new mast center: fg-weighted mean x over top zone
ys2 = slice(fy0 + 30, fy0 + 250)
nb = fg_e[ys2, fx0:fx1]
mx_rel = float((nb.sum(0) * np.arange(nb.shape[1])).sum() / max(nb.sum(), 1))
print("NEW mast center (rel to bbox left) ~", round(mx_rel, 1))

# ---------- 4. placement ----------
oh = oy1 - oy0
fh = fy1 - fy0
fw = fx1 - fx0
s = oh / fh                      # match old machine height
s = min(s, (RIGHT_LIMIT - mastx_old) / (fw - mx_rel))   # do not touch right machine
s = min(s, (oy1 - 175) / fh)     # keep below title text
new_w, new_h = int(round(fw * s)), int(round(fh * s))
left = int(round(mastx_old - mx_rel * s))
top = int(round(oy1 - fh * s))
print(f"scale={s:.3f}  new {new_w}x{new_h}  placed at ({left},{top})  right_edge={left+new_w}")

# ---------- 5. coverage check: old-machine pixels not covered by new ----------
cov = np.zeros((H, W), bool)
fg_crop = fg_e[fy0:fy1, fx0:fx1]
fg_big = np.asarray(Image.fromarray((fg_crop * 255).astype(np.uint8)).resize((new_w, new_h), Image.NEAREST)) > 128
x0c, y0c = max(left, 0), max(top, 0)
x1c, y1c = min(left + new_w, W), min(top + new_h, H)
cov[y0c:y1c, x0c:x1c] = fg_big[y0c - top:y1c - top, x0c - left:x1c - left]
uncov = oldm & ~cov
print("uncovered old-machine px:", int(uncov.sum()))
if uncov.sum():
    uc = np.where(uncoc := uncov)
    print("  uncov bbox: x", uc[1].min(), uc[1].max(), " y", uc[0].min(), uc[0].max())
    above = uncov & (np.arange(H)[:, None] < 760)
    print("  uncov above floor(760):", int(above.sum()))

# ---------- 6. composite ----------
base = np.asarray(poster).copy()
# patch slivers: clone from far-left of old bbox, same row (sky/floor aligns horizontally)
if uncov.sum():
    uy, ux = np.where(uncov)
    src_x = ox0 - 45
    ok = (src_x >= 0)
    patched = 0
    for yy, xx in zip(uy, ux):
        sx = src_x
        if sx < 0 or oldm[yy, sx]:
            continue
        base[yy, xx] = base[yy, sx]
        patched += 1
    print("patched slivers:", patched, "/", int(uncov.sum()))
img = Image.fromarray(base)

# soft contact shadow under new machine footprint
sh = Image.new("L", img.size, 0)
d = ImageDraw.Draw(sh)
cx = left + int(new_w * 0.45)
half = int(new_w * 0.38)
gy = oy1
d.ellipse([cx - half, gy - 16, cx + half, gy + 12], fill=70)
sh = sh.filter(ImageFilter.GaussianBlur(10))
black = Image.new("RGB", img.size, (20, 20, 20))
img = Image.composite(black, img, sh.point(lambda v: int(v * 0.55)))

# paste cutout
cut = mach.crop((fx0, fy0, fx1, fy1)).convert("RGBA")
alpha = Image.fromarray((fg_crop * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
cut.putalpha(alpha.resize((new_w, new_h), Image.LANCZOS))
img = img.convert("RGBA")
img.alpha_composite(cut, (left, top))
img = img.convert("RGB")

out_final = os.path.join(OUT, "SEMI-ELECTRIC_STACKER_左机替换_v1_20260908.png")
img.save(out_final)
print("SAVED:", out_final)

# debug overlay: old bbox + limit + placement
dbg = poster.copy()
dr2 = ImageDraw.Draw(dbg)
dr2.rectangle([ox0, oy0, ox1, oy1], outline=(255, 0, 0), width=3)
dr2.line([RIGHT_LIMIT, 175, RIGHT_LIMIT, H - 1], fill=(0, 160, 255), width=3)
dr2.rectangle([left, top, left + new_w, top + new_h], outline=(0, 200, 0), width=2)
dr2.line([int(mastx_old), oy0, int(mastx_old), oy1], fill=(255, 0, 255), width=2)
dbg.save(os.path.join(TMP, "dbg_layout.png"))
print("done")
