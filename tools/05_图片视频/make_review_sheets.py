# -*- coding: utf-8 -*-
r"""只读辅助：为每个商品目录生成图位成图目检拼板（含编号→文件名映射输出）。
用于本轮「重新深入审查」的逐张识图。拼板只写 tools 下临时目录，不动任何成品。
"""
import os
import glob
from PIL import Image, ImageDraw, ImageFont

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
OUT = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\_review_sheets'
os.makedirs(OUT, exist_ok=True)

GROUPS = {
    '01': '01_控制板_ATS-EC500',
    '02': '02_滑板车胎_9.5-250',
    '03': '03_PU承载轮_80x75-6204',
    '04': '04_塞尔多瓦客户询盘',
    '05': '05_叉车轮辋_10寸OTR_13247139',
    '06': '06_pepsen供应商商品_1062634423847',
    '07': '07_6204RS轴承_1602005862006',
    '08': '08_pepsen供应商商品_1040636532392',
    '09': '09_pepsen供应商商品_1040084399376',
    '10': '10_pepsen供应商商品_1092282096319',
    'BATCH': '202611061106',
}
SKIP_DIR = ('_work', '版式模板', '03_成图', '_1000派生_归档_20261109')
SKIP_PREFIX = ('_对比', '_tpl', '_dim_footer', 'T-', 'T_', 'SRC-', 'dbg_', 'grid_', 'V1_', 'V2_')


def collect(root):
    out = []
    for ext in ('*.png', '*.jpg', '*.jpeg'):
        for p in glob.glob(os.path.join(root, '**', ext), recursive=True):
            b = os.path.basename(p)
            rel = os.path.relpath(p, BASE).replace('\\', '/')
            if b.startswith(SKIP_PREFIX) or any(s in rel for s in SKIP_DIR):
                continue
            if os.sep + '图位' + os.sep not in p:
                continue
            out.append(p)
    return sorted(set(out))


for tag, d in GROUPS.items():
    root = os.path.join(BASE, d)
    files = collect(root)
    if not files:
        print(tag, 'NO FILES')
        continue
    cell, cols, label_h = 230, 4, 34
    rows = (len(files) + cols - 1) // cols
    sh = Image.new('RGB', (cell * cols, (cell + label_h) * rows), (238, 238, 238))
    dr = ImageDraw.Draw(sh)
    for i, p in enumerate(files):
        x, y = (i % cols) * cell, (i // cols) * (cell + label_h)
        try:
            im = Image.open(p).convert('RGB')
            im.thumbnail((cell - 10, cell - 10), Image.LANCZOS)
            bg = Image.new('RGB', (cell - 8, cell - 8), (255, 255, 255))
            bg.paste(im, ((bg.width - im.width) // 2, (bg.height - im.height) // 2))
            sh.paste(bg, (x + 4, y + 4))
        except Exception as e:
            dr.text((x + 6, y + 40), 'ERR ' + str(e)[:20], fill=(200, 0, 0))
        name = os.path.basename(p)
        dr.text((x + 4, y + cell + 2), '%d %s' % (i, name[:32]), fill=(15, 15, 15))
        dr.text((x + 4, y + cell + 16), name[32:64], fill=(90, 90, 90))
    fp = os.path.join(OUT, 'sheet_%s.png' % tag)
    sh.save(fp, 'PNG', optimize=True)
    print('=== %s (%d) -> %s' % (tag, len(files), fp))
    for i, p in enumerate(files):
        print('  %2d %s' % (i, os.path.relpath(p, BASE)))
