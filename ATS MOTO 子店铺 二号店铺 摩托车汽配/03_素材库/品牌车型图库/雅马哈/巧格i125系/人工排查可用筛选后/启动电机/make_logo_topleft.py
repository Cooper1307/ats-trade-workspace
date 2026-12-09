# -*- coding: utf-8 -*-
"""启动电机 · ATSMOTO logo 固定左上角（2026-12-04 确定性版）

ATS logo 放左上角（阿里国际站惯例位）。左上角被 YAMAHA 标占用的图：
  - 棚拍图（图10/11/12/13/16）：把左上标块整块裁下→原位填顶栏中位色→
    裁下的标贴到右下角（这组右下角实测为干净浅底；贴前先校验该角够白，
    不过线就跳过该图交人工）。左上角贴 ATS logo。
  - 竖版分解图（图05）：顶部黑横幅+YAMAHA 整条顶栏（高=标底+余量）整条裁下，
    画面整体上移，顶栏拼到画布下方新增的页脚带（尺寸变大但比例≤1:1.3）。
  - 图01~04：左上角本就空白（标在右上），不裁不挪，直接左上盖 ATS logo。
输出 英文图片_左上logo版/ PNG；原图 英文图片/ 不动；幂等可重跑。
加水印≠可外发：YAMAHA 标/料号/条形码/合格证仍按各 _描述.txt 第四节处理。
"""
from PIL import Image
import os
import sys

SRC = "英文图片"
OUT = "英文图片_左上logo版"
LOGO_PATH = ("d:/MyData/projects/01-活跃项目/07_外贸业务/"
             "ATSMOTO 子店铺 二号店铺 摩托车汽配/公司logo/ATS_MOTO_logo_transparent.png")


def load_logo():
    im = Image.open(LOGO_PATH).convert("RGBA")
    return im.crop(im.getchannel("A").getbbox())


def top_left_mark(img):
    """左上区(宽40%×高18%，竖版收30%)红/深色包围盒。无→None。"""
    W, H = img.size
    px = img.load()
    portrait = H > W * 1.05
    zx = int(W * (0.30 if portrait else 0.50))
    zy = int(H * (0.13 if portrait else 0.18))
    box = None
    for y in range(zy):
        for x in range(zx):
            r, g, b = px[x, y]
            if (r > 140 and r - g > 50 and r - b > 50) or max(r, g, b) < 110:
                box = [x, y, x, y] if box is None else [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
    if box is not None and box[0] > W * 0.15:
        return None  # 标在右半（图01~04 YAMAHA 在右上）→ 左上视为空
    return box


def median_of(img, box):
    px = img.load()
    rs, gs, bs = [], [], []
    for y in range(box[1], box[3], 3):
        for x in range(box[0], box[2], 3):
            p = px[x, y]
            rs.append(p[0]); gs.append(p[1]); bs.append(p[2])
    m = len(rs) // 2
    return (sorted(rs)[m], sorted(gs)[m], sorted(bs)[m])


def corner_clean(img, x, y, w, h):
    from PIL import ImageStat
    st = ImageStat.Stat(img.convert("L").crop((x, y, x + w, y + h)))
    return st.mean[0] >= 185 and st.stddev[0] <= 40


def stamp(img, logo):
    W, H = img.size
    tw = int(W * 0.16)
    th = int(logo.height * tw / logo.width)
    ins = max(12, int(min(W, H) * 0.025))
    rgba = img.convert("RGBA")
    rgba.alpha_composite(logo.resize((tw, th), Image.LANCZOS), (ins, ins))
    return rgba.convert("RGB")



def portrait_h(img):
    W, H = img.size
    return H > W * 1.05


def band_bottom(img, y_from):
    """标底往下找第一条全宽浅色行(min>200)：整条顶栏的下边界。"""
    W, H = img.size
    px = img.convert("L").load()
    for y in range(y_from + 4, min(H, y_from + int(H * 0.15))):
        if all(px[x, y] > 200 for x in range(0, W, 5)):
            return y
    return min(H - 1, y_from + int(H * 0.06))


def main():
    import os as _os
    base = _os.path.dirname(_os.path.abspath(__file__))
    logo = load_logo()
    outdir = _os.path.join(base, OUT)
    _os.makedirs(outdir, exist_ok=True)
    for name in sorted(_os.listdir(_os.path.join(base, SRC))):
        if not name.lower().endswith('.png'):
            continue
        img = Image.open(_os.path.join(base, SRC, name)).convert('RGB')
        W, H = img.size
        box = top_left_mark(img)
        if box is None:
            out = stamp(img, logo)
            tag = '左上本空直接盖'
        elif portrait_h(img):
            # 图05：黑横幅留在顶部。裁左上标块→逐行按左侧锚点填白→
            # 标缩放后放底部新增白页脚带（比例封顶 1:1.3）
            pad = int(W * 0.015)
            x1 = min(W, box[2] + pad); y1b = min(H, box[3] + pad)
            patch = img.crop((0, 0, x1, y1b))
            px = img.load()
            for yy in range(0, y1b):
                c = px[max(0, x1 - int(W * 0.50)), yy]  # 标左侧白区同行取样
                for xx in range(0, x1):
                    px[xx, yy] = c
            ph = y1b
            nb = min(int(ph * 0.9), int(W * 1.295) - H)
            s = (nb - int(H * 0.01)) / float(ph)
            pw2 = int(x1 * s)
            ph2 = int(ph * s)
            canvas = Image.new("RGB", (W, H + nb), (255, 255, 255))
            canvas.paste(img, (0, 0))
            canvas.paste(patch.resize((pw2, ph2), Image.LANCZOS),
                         ((W - pw2) // 2, H + (nb - ph2) // 2))
            out = stamp(canvas, logo)
            tag = '标入底部页脚+白脚带%dpx' % nb
        else:
            pad = int(W * 0.015)
            x0 = 0
            y0 = 0
            x1 = min(W, box[2] + pad)
            y1 = min(H, box[3] + pad)
            patch = img.crop((x0, y0, x1, y1))
            px = img.load()
            fill = median_of(img, (int(W*0.02), int(H*0.005), int(W*0.20), int(H*0.015)))
            for yy in range(y0, y1):
                for xx in range(x0, x1):
                    px[xx, yy] = fill
            pw = x1 - x0
            ph = y1 - y0
            mx = W - pw - int(W * 0.02)
            my = H - ph - int(H * 0.02)
            if corner_clean(img, mx, my, pw, ph):
                img.paste(patch, (mx, my))
                out = stamp(img, logo)
                tag = '标移右下(%d,%d)' % (mx, my)
            else:
                nb = ph + int(H * 0.03)
                canvas = Image.new('RGB', (W, H + nb), (255, 255, 255))
                canvas.paste(img, (0, 0))
                canvas.paste(patch, (x0, H + (nb - ph) // 2))
                out = stamp(canvas, logo)
                tag = '右下不净→底部白页脚+%dpx' % nb
        out.save(_os.path.join(outdir, name), 'PNG', optimize=True)
        print('OK ' + name[:4] + ' ' + tag + ' -> %dx%d' % (out.width, out.height))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
