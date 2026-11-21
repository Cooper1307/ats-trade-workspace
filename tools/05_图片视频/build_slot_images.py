# -*- coding: utf-8 -*-
"""商品草稿补图流水线（确定性 T1/T2/T3，可复跑）。
用法：
  python -X utf8 _build_slots_20261106.py --dry-run
  python -X utf8 _build_slots_20261106.py
算法来源：03_PU承载轮/03_产出/图位/_work/finalize.py 的 border_white（边缘连通域 BFS），
         此处镜像为「暗背景连通域钳白」，并复用 reframe 的等比补白与 verify_edit 的差异阈值。
"""
import os, sys, json, argparse
from collections import deque
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
NAVY = (19, 36, 66)      # 品牌蓝 #132442
GREY = (51, 51, 51)
LIGHT = (238, 240, 243)
WHITE = (255, 255, 255)

# 每个目录：主图底图（实拍 T1）、参数表内容（T3）、输出目录
JOBS = [
    {
        'dir': '04_塞尔多瓦客户询盘',
        'sku': 'ATS-SLT500',
        'main_src': r'01_快照\记录_塞尔多瓦询盘商品_平台页_20261029_files\Had11b3304fa14f60aea92a40a8b0cd7bO.jpg_350x350.jpg',
        'detail_src': r'01_快照\记录_塞尔多瓦询盘商品_平台页_20261029_files\H1d9c02b4bfe841469e852189cbe6e86fz.png_350x350.png',
        'title': 'Hydraulic Scissor Lift Table',
        'rows': [('Model', 'ATS-SLT500'), ('Load Capacity', '500 kg class [to be confirmed]'),
                 ('Lift Height', '3 m [to be confirmed]'), ('Platform', '1300x800 mm [to be confirmed]'),
                 ('Material', 'Carbon Steel'), ('Drive', 'Electric Hydraulic'),
                 ('Brand', 'ATS'), ('Origin', 'China')],
        'dims': [('Platform Length', '1300'), ('Platform Width', '800'), ('Lift Height', '3000')],
        'note': '实测源图全为实景拼图/证书墙/工厂照（且仅 350x350），无单只白底产品图 → 主图不产，登记待 Cooper 补实拍',
        'skip_main': True,
    },
    {
        'dir': '06_pepsen供应商商品_1062634423847',
        'sku': 'ATS-PUW-SHUTTLE',
        'main_src': r'02_素材\重绘净图_20261104\A735a16af59124ff3bef13afc1fdf8728W.png',
        'detail_src': r'02_素材\重绘净图_20261104\A60920f069d704b10b52e6f41f425d73cq.png',
        'title': 'Polyurethane Shuttle Car Wheel',
        'rows': [('Model', 'ATS-PUW-SHUTTLE'), ('Product Name', 'Polyurethane Shuttle Car Wheels'),
                 ('Tread', 'Polyurethane (Red)'), ('Hub', 'Aluminium Alloy'),
                 ('Outer Diameter', '[to be confirmed]'), ('Width', '[to be confirmed]'),
                 ('Bore', '[to be confirmed]'), ('Brand', 'ATS')],
        'dims': [('Outer Diameter D', 'TBC'), ('Width W', 'TBC'), ('Bore d', 'TBC')],
        'note': '实测底图为营销产品信息页，产品圆形且直接压在红/蓝品牌斜带上；矩形裁切带入斜带、圆形蒙版切到轮缘、颜色分割吃掉轮面高光，三种确定性方案均无法在「不重绘产品」前提下得到干净白底 → 主图不产，登记 T1 待 Cooper 补白底实拍',
        'skip_main': True,
    },
    {
        'dir': '08_pepsen供应商商品_1040636532392',
        'sku': 'ATS-DGW-SIC',
        'main_src': r'02_素材\URL原图_20261104\H1352598306164f489cc8636366eaefcaF.png',
        'detail_src': r'02_素材\URL原图_20261104\H83a3b491ad0f4e7ab1a593dbeb18a47dc.png',
        'title': 'Polyurethane Diamond Cutting Guide Wheel',
        'rows': [('Model', 'ATS-DGW-SIC'), ('Product', 'Diamond Cutting Guide Wheel'),
                 ('Body', 'Polyurethane / Metal Hub'), ('Process', 'Casting'),
                 ('Application', 'SiC Ceramic / Monocrystalline Silicon'), ('Outer Diameter', '[to be confirmed]'),
                 ('Bore', '[to be confirmed]'), ('Groove', '[to be confirmed]')],
        'dims': [('Outer Diameter D', 'TBC'), ('Bore d', 'TBC'), ('Thickness B', 'TBC')],
        'note': '源图深灰底实拍，暗背景连通域钳白；中心孔为产品真实结构，不钳白',
    },
    {
        'dir': '09_pepsen供应商商品_1040084399376',
        'sku': 'ATS-DCW-PU',
        'main_src': r'02_素材\URL原图_20261104\Hc129263b4e5e414b92acfe34aeca5a1bh.jpg',
        'detail_src': r'02_素材\URL原图_20261104\H7cee0eb26c574fcb9d16b690fadfca98j.jpg',
        'mode': 'plain',
        'title': 'Polyurethane Diamond Coated Guide Wheel',
        'rows': [('Model', 'ATS-DCW-PU'), ('Product', 'Polyurethane Diamond-coated Guide Wheel'),
                 ('Body', 'Polyurethane / Metal Hub'), ('Colour', 'White / Black (shown)'),
                 ('Application', 'Precision Cutting'), ('Outer Diameter', '[to be confirmed]'),
                 ('Bore', '[to be confirmed]'), ('Brand', 'ATS')],
        'dims': [('Outer Diameter D', 'TBC'), ('Bore d', 'TBC'), ('Thickness B', 'TBC')],
        'note': '⚠ 本目录素材混了两种产品：comp0/main1 是白色金刚石包胶导轮，URL 原图是深灰/黑 PU 包胶轮（12 孔铝芯）。主图取唯一白底正面图 Hc129263b（plain 模式，不钳白）；主推款待用户裁定',
    },
]


def dark_border_to_white(img, cut=112):
    """从四边 BFS，把与边界相连的暗像素钳白；产品内部暗区（中心孔）保留。"""
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()
    lum = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            lum[y][x] = (r * 299 + g * 587 + b * 114) // 1000
    seen = bytearray(w * h)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if lum[y][x] < cut and not seen[y * w + x]:
                seen[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if lum[y][x] < cut and not seen[y * w + x]:
                seen[y * w + x] = 1
                q.append((x, y))
    n = 0
    while q:
        x, y = q.popleft()
        px[x, y] = WHITE
        n += 1
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and lum[ny][nx] < cut:
                seen[ny * w + nx] = 1
                q.append((nx, ny))
    return img, n


def clamp_border_white(img, cut=246):
    """把与边界相连的近白像素钳到纯白（保产品内部高光）。"""
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()
    seen = bytearray(w * h)
    q = deque()

    def near_white(x, y):
        r, g, b = px[x, y]
        return min(r, g, b) >= cut

    for x in range(w):
        for y in (0, h - 1):
            if near_white(x, y) and not seen[y * w + x]:
                seen[y * w + x] = 1
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if near_white(x, y) and not seen[y * w + x]:
                seen[y * w + x] = 1
                q.append((x, y))
    while q:
        x, y = q.popleft()
        px[x, y] = WHITE
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and near_white(nx, ny):
                seen[ny * w + nx] = 1
                q.append((nx, ny))
    return img


def despeckle(img, min_area=220, cut=200):
    """清除孤立小暗块（面积 < min_area 且与主产品不相连的非白连通域）。"""
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()
    seen = bytearray(w * h)
    removed = 0
    for sy in range(h):
        for sx in range(w):
            idx = sy * w + sx
            if seen[idx]:
                continue
            r, g, b = px[sx, sy]
            if min(r, g, b) >= cut:
                seen[idx] = 1
                continue
            comp, q = [], deque([(sx, sy)])
            seen[idx] = 1
            while q:
                x, y = q.popleft()
                comp.append((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx]:
                        r2, g2, b2 = px[nx, ny]
                        if min(r2, g2, b2) < cut:
                            seen[ny * w + nx] = 1
                            q.append((nx, ny))
                        else:
                            seen[ny * w + nx] = 1
            if len(comp) < min_area:
                for x, y in comp:
                    px[x, y] = WHITE
                removed += 1
    return img, removed


def circle_mask_white(img, ratio=0.48, cxr=0.5, cyr=0.5):
    """圆形蒙版：圆心 (cxr,cyr)、半径 ratio×短边，蒙版外全部钳白。
    用于产品本身是圆形、但底图带斜色带/文字的营销页（确定性，不重绘产品）。"""
    img = img.convert('RGB')
    w, h = img.size
    cx, cy = cxr * w, cyr * h
    r = ratio * min(w, h)
    px = img.load()
    for y in range(h):
        dy2 = (y - cy) ** 2
        for x in range(w):
            if (x - cx) ** 2 + dy2 > r * r:
                px[x, y] = WHITE
    return img


def kill_flat_brand_bands(img):
    """去掉版式用的纯色红/蓝斜带：命中「高饱和纯红(200-255,0-70,0-80)」或
    「高饱和纯蓝(0-90,60-140,140-220)」且四邻域也同色的平坦色块 → 置白。
    产品红是带渐变的深红，不会同时满足三通道区间与平坦性。"""
    img = img.convert('RGB')
    w, h = img.size
    px = img.load()

    def band(x, y):
        r, g, b = px[x, y]
        red = (r >= 195 and g <= 75 and b <= 85)
        blue = (r <= 95 and 55 <= g <= 145 and 135 <= b <= 225)
        return red or blue

    hit = []
    for y in range(h):
        for x in range(w):
            if band(x, y):
                cnt = 0
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and band(nx, ny):
                        cnt += 1
                if cnt >= 3:          # 平坦区域（4 邻域至少 3 个同色）
                    hit.append((x, y))
    for x, y in hit:
        px[x, y] = WHITE
    return img


def square_1000(src, crop=None, mode='clamp'):
    """mode: clamp=深底钳白 | plain=只裁切补白 | circle=圆形蒙版钳白（圆形产品+营销底图）。"""
    im = Image.open(src).convert('RGB')
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    n_dark = 0
    if mode == 'circle':
        im = circle_mask_white(im, 0.545, 0.5, 0.56)
        im = kill_flat_brand_bands(im)
    elif mode == 'clamp':
        im, n_dark = dark_border_to_white(im)
        im = clamp_border_white(im)
        im, n_spk = despeckle(im)
        n_dark += n_spk
    else:
        im = clamp_border_white(im)
    # 按非白 bbox 居中（确定性排版，不改像素）
    bbox = im.convert('L').point(lambda v: 255 if v < 245 else 0).getbbox()
    if bbox:
        bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        side = int(max(bw, bh) * 1.18)
        cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
        left, top = cx - side // 2, cy - side // 2
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, (-left, -top))
    else:
        w, h = im.size
        side = max(w, h)
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, ((side - w) // 2, (side - h) // 2))
    out = canvas.resize((1000, 1000), Image.LANCZOS)
    return out, n_dark


def font(sz, bold=False):
    names = ['arialbd.ttf', 'segoeuibd.ttf'] if bold else ['arial.ttf', 'segoeui.ttf']
    for n in names:
        try:
            return ImageFont.truetype(n, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def wrap(draw, text, fnt, maxw):
    words = text.split()
    lines, cur = [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def detail_panel(title, rows):
    W = 750
    pad = 30
    f_title, f_h, f_v = font(26, True), font(18, True), font(18)
    head = 76
    rowh = 42
    H = head + pad + len(rows) * rowh + 46
    im = Image.new('RGB', (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, head), fill=NAVY)
    d.text((pad, 22), title, font=f_title, fill=WHITE)
    y = head + pad
    for i, (k, v) in enumerate(rows):
        if i % 2 == 0:
            d.rectangle((pad, y - 6, W - pad, y + rowh - 8), fill=LIGHT)
        d.text((pad + 12, y), k, font=f_h, fill=GREY)
        vl = wrap(d, str(v), f_v, W - pad * 2 - 250)
        d.text((pad + 250, y), vl[0] if vl else '', font=f_v, fill=GREY)
        y += rowh
    d.line((pad, H - 40, W - pad, H - 40), fill=(200, 205, 212), width=1)
    d.text((pad, H - 32), 'ATS INTERNATIONAL TRADING  |  Specifications subject to written confirmation',
           font=font(14), fill=(110, 118, 130))
    return im


def dim_panel(title, dims):
    W, H = 750, 560
    im = Image.new('RGB', (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 70), fill=NAVY)
    d.text((28, 18), title + ' — Dimensions', font=font(26, True), fill=WHITE)
    # 示意圆 + 三向标线
    cx, cy, r = 250, 300, 160
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GREY, width=3)
    d.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), outline=GREY, width=3)
    d.line((cx - r, cy, cx + r, cy), fill=NAVY, width=2)
    d.line((cx, cy - r, cx, cy + r), fill=NAVY, width=2)
    d.line((cx + r, cy - 20, cx + r - 46, cy - 20), fill=NAVY, width=2)
    d.text((cx + 8, cy - r - 26), 'D', font=font(20, True), fill=NAVY)
    d.text((cx + r + 12, cy + 4), 'd (bore)', font=font(16), fill=NAVY)
    y = 150
    for k, v in dims:
        d.text((470, y), k, font=font(17, True), fill=GREY)
        d.text((470, y + 24), v + ' mm', font=font(17), fill=NAVY)
        d.line((470, y + 52, 720, y + 52), fill=(220, 224, 230), width=1)
        y += 90
    d.text((28, H - 34), 'Drawing is schematic. Confirm dimensions against the supplied drawing before order.',
           font=font(14), fill=(110, 118, 130))
    return im


def save(im, path, dry, force=False):
    if dry:
        print('  DRY ->', path)
        return
    if os.path.exists(path) and not force:
        print('  SKIP (exists, use --force to overwrite):', os.path.basename(path))
        return
    im.save(path, 'PNG', optimize=True)
    kb = os.path.getsize(path) // 1024
    print('  OK  ->', os.path.basename(path), kb, 'KB')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--force', action='store_true', help='覆盖同名成图（仅限本会话重跑）')
    a = ap.parse_args()
    FORCE = a.force
    report = []
    for j in JOBS:
        root = os.path.join(BASE, j['dir'])
        outdir = os.path.join(root, '03_产出', '图位')
        print('=====', j['dir'])
        src = os.path.join(root, j['main_src'])
        if not os.path.exists(src):
            print('  MISSING main_src:', j['main_src'])
            continue
        if not j.get('skip_main'):
            im, nd = square_1000(src, j.get('crop'), j.get('mode', 'clamp'))
            save(im, os.path.join(outdir, '%s_主图01_白底主视觉_v1_1000.png' % j['sku']), a.dry_run, FORCE)
            # M2 正面（用第二张源图）
            src2 = os.path.join(root, j['detail_src'])
            if os.path.exists(src2):
                im2, _ = square_1000(src2, j.get('crop'), j.get('mode', 'clamp'))
                save(im2, os.path.join(outdir, '%s_主图02_正面全视_v1_1000.png' % j['sku']), a.dry_run, FORCE)
        else:
            print('  SKIP 主图（无可用单只白底源图，登记待补）')
            nd = 0
        # D1 参数表
        save(detail_panel(j['title'], j['rows']),
             os.path.join(outdir, '%s_详情D1_参数表_v1_750.png' % j['sku']), a.dry_run, FORCE)
        # D2 尺寸图
        save(dim_panel(j['title'], j['dims']),
             os.path.join(outdir, '%s_详情D2_尺寸图_v1_750.png' % j['sku']), a.dry_run, FORCE)
        report.append({'dir': j['dir'], 'sku': j['sku'], 'dark_clamped_px': nd,
                       'source_main': j['main_src'], 'note': j['note'],
                       'main_output': not j.get('skip_main')})
    print('\nJOBS:', len(report), '/', len(JOBS))
    for r in report:
        print(' ', r['sku'], 'dark_clamped=', r['dark_clamped_px'], '|', r['note'])


if __name__ == '__main__':
    main()
