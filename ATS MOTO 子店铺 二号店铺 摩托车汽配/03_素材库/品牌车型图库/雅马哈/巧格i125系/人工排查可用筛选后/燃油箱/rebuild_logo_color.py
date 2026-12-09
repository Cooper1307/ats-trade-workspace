# -*- coding: utf-8 -*-
"""燃油箱 · 英文图片_带logo调色 重做（2026-12-07）

12-07 版缺陷（QC 逐张核实）：图01/02 顶部横幅切残+底部重复、图03/05 残影、
图04/06 中部 YAMAHA 标残留、图07 logo 反白发灰、图08 顶部残影。
根因：调色脚本对"顶部横幅版式"失效。

本版策略（分版式定点处理，原图 英文图片/ 不动）：
  A. 图01：顶部黑字标题横幅原样保留（英文卖点句，本变体定位=带品牌信息详情图）；
     右上 YAMAHA 标裁除填白；左上角盖 ATS logo（标题横幅下方若空则压横幅下缘）。
  B. 图02：左上本空（标签在中部）→ 直接左上盖 logo；右上 YAMAHA 标裁除填白。
  C. 图03/04/12/13/14/18：左上是 YAMAHA 标+Revs Your Heart（红标+黑标语）→
     复用 12-04 验证的 wordmark 检测（含黑标语扩展），整块裁下→原位填白→
     标缩放入底部白页脚带→左上盖 ATS logo。
  D. 深底图07 在中文组（不在此列）；本组 8 张全白底。
输出覆盖 英文图片_带logo调色/；幂等可重跑。加水印≠可外发（标签料号红线仍在）。
"""
from PIL import Image
import os
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

SRC = "英文图片"
OUT = "英文图片_带logo调色"
LOGO_PATH = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    '..', '..', '..', '..', '..', '..', '公司logo', 'ATS_MOTO_logo_transparent.png'))
LOGO_W = 0.16
INSET_R = 0.025


def load_logo():
    im = Image.open(LOGO_PATH).convert("RGBA")
    return im.crop(im.getchannel("A").getbbox())


def find_mark(img):
    """左上/右上 YAMAHA wordmark 检测（含下方黑标语），返回 bbox 或 None。
    与 12-04 泛化版同逻辑：顶部22%内最宽连续红列段 + 下方黑标语扩展。"""
    W, H = img.size
    px = img.load()
    zy = int(H * 0.22)
    step = 2
    runs = []
    cur = None
    for x in range(0, W, step):
        n = 0
        for y in range(0, zy, step):
            r, g, b = px[x, y]
            if r > 140 and r - g > 50 and r - b > 50:
                n += 1
        if n > 0:
            cur = [x, x] if cur is None else [cur[0], x]
        else:
            if cur is not None:
                if cur[1] - cur[0] > W * 0.02:
                    runs.append(cur)
                cur = None
    if cur is not None and cur[1] - cur[0] > W * 0.02:
        runs.append(cur)
    if not runs:
        return None
    merged = [list(runs[0])]
    for a, b in runs[1:]:
        if a - merged[-1][1] < W * 0.03:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    a, b = max(merged, key=lambda r: r[1] - r[0])
    if b - a < W * 0.08:
        return None
    ymin = ymax = None
    for y in range(zy):
        n = 0
        for x in range(a, b + 1, step):
            r, g, b2 = px[x, y]
            if r > 140 and r - g > 50 and r - b2 > 50:
                n += 1
        if n > 2:
            if ymin is None:
                ymin = y
            ymax = y
    if ymin is None:
        return None
    # 黑标语扩展（Revs Your Heart 在红标下）
    slog = ymax
    for y in range(ymax + 1, min(H, ymax + int(H * 0.10))):
        dark = 0
        for x in range(a, b + 1, step):
            r, g, b2 = px[x, y]
            if max(r, g, b2) < 130:
                dark += 1
        if dark > 1:
            slog = y
    pad = int(W * 0.015)
    return (max(0, a - pad), max(0, ymin - pad),
            min(W, b + pad + 2), min(H, slog + pad + 2))


def fill_white(img, bbox):
    """bbox 逐行填右侧锚点色（白底图右侧锚点即背景白）。"""
    px = img.load()
    W = img.width
    x0, y0, x1, y1 = bbox
    for y in range(y0, y1):
        c = px[min(W - 1, x1 + 8), y]
        for x in range(x0, x1):
            px[x, y] = (c[0], c[1], c[2])


def stamp(img, logo, use_white_logo=False):
    W, H = img.size
    tw = int(W * LOGO_W)
    th = max(1, int(logo.height * tw / logo.width))
    ins = max(12, int(min(W, H) * INSET_R))
    rgba = img.convert("RGBA")
    lg = logo
    if use_white_logo:
        # 深底反白：不适用本组（全白底），保留接口
        pass
    rgba.alpha_composite(lg.resize((tw, th), Image.LANCZOS), (ins, ins))
    return rgba.convert("RGB")


def process_banner(img, logo):
    """图01 型：顶部黑字标题+右上 YAMAHA。裁右上标填白，左上标题下方盖 logo。"""
    W, H = img.size
    bbox = find_mark(img)
    if bbox and bbox[0] > W * 0.5:
        fill_white(img, bbox)  # 右上标
    # 标题横幅下缘找空位盖 logo（横幅约占顶部 12%）
    banner_bottom = int(H * 0.115)
    tw = int(W * LOGO_W)
    th = max(1, int(logo.height * tw / logo.width))
    rgba = img.convert("RGBA")
    # 标签占左上（标题横幅下方）→ logo 放右上（YAMAHA 标已裁除的空位）
    rgba.alpha_composite(logo.resize((tw, th), Image.LANCZOS), (W - tw - max(12, int(min(W, H) * INSET_R)), max(12, int(min(W, H) * INSET_R))))
    return rgba.convert("RGB"), "横幅保留+右上标裁除+logo右上"


def process_plain(img, logo):
    """图02 型：左上空 → 直接盖 logo；右上标裁除。"""
    W, H = img.size
    bbox = find_mark(img)
    tag = "A直接盖"
    if bbox and bbox[0] > W * 0.5:
        fill_white(img, bbox)
        tag = "A直接盖+右上标裁除"
    return stamp(img, logo), tag


def process_mark(img, logo, dark_fill=False):
    """图03~18 型：左上 YAMAHA 标+标语 → 裁下填白→缩放入底部页脚带→左上盖 logo。
    dark_fill=True（深底白字标）：不搬运，标区用左邻深色整块填掉，无页脚带。"""
    W, H = img.size
    bbox = find_mark(img)
    if bbox is None:
        return stamp(img, logo), "未检出标,直接盖"
    if dark_fill:
        px = img.load()
        x0, y0, x1, y1 = bbox
        # 深底图标语是白字（Revs Your Heart），检测不到 → 向下多填 12%H
        y1 = min(H, y1 + int(H * 0.12))
        # 取标块右侧 8px 列的平均色作为填充色（深底）
        cs = [px[min(W-1, x1 + 8), y] for y in range(y0, y1, 4)]
        c = tuple(int(sum(v[i] for v in cs) / len(cs)) for i in range(3))
        for y in range(y0, y1):
            for x in range(x0, x1):
                px[x, y] = c
        return stamp(img, logo), "深底标就地填色"
    x0, y0, x1, y1 = bbox
    pw, ph = x1 - x0, y1 - y0
    patch = img.crop(bbox)
    fill_white(img, bbox)
    need = ph + int(H * 0.03)
    canvas = Image.new("RGB", (W, H + need), (255, 255, 255))
    canvas.paste(img, (0, 0))
    s = min(0.8, (need - int(H * 0.01)) / float(ph))
    s = max(0.3, s)
    nw, nh = max(1, int(pw * s)), max(1, int(ph * s))
    canvas.paste(patch.resize((nw, nh), Image.LANCZOS),
                 ((W - nw) // 2, H + (need - nh) // 2))
    return stamp(canvas, logo), "标入页脚带+%dpx(缩%.2f)" % (need, s)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    logo = load_logo()
    os.makedirs(os.path.join(here, OUT), exist_ok=True)
    plan = {
        '图01': 'banner', '图02': 'plain',
        '图03': 'mark', '图04': 'mark', '图12': 'mark',
        '图13': 'mark', '图14': 'mark', '图18': 'mark',
    }
    for name in sorted(os.listdir(os.path.join(here, SRC))):
        if not name.endswith('.png'):
            continue
        key = name[:3]
        mode = plan.get(key, 'mark')
        img = Image.open(os.path.join(here, SRC, name)).convert('RGB')
        if mode == 'banner':
            out, tag = process_banner(img, logo)
        elif mode == 'plain':
            out, tag = process_plain(img, logo)
        elif key == '图14':
            out, tag = process_mark(img, logo, dark_fill=True)
        else:
            out, tag = process_mark(img, logo)
        out.save(os.path.join(here, OUT, name), 'PNG', optimize=True)
        print('OK %s [%s] %s -> %dx%d' % (name[:24], mode, tag, out.width, out.height))
    print('完成 → %s/' % OUT)
    return 0


if __name__ == '__main__':
    sys.exit(main())
