# -*- coding: utf-8 -*-
r"""202611061106 批次补图（确定性，不重绘产品）。
原始存档是浏览器「网页完整」另存的 350×350 缩略图；能用者放大到 1000² 白底主图，
如实标注 T2（实拍缩略放大、清晰度受限，待实拍替换）。
就地补 03_产出/图位/，不搬动 01_快照 html 与 _files（保证可追溯）。
"""
import os
import glob
import importlib.util
from PIL import Image

TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\202611061106'
WHITE = (255, 255, 255)


def files_dir(n):
    d = os.path.join(BASE, n)
    subs = [x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x)) and x != '03_产出']
    return os.path.join(d, subs[0])


def out_dir(n):
    p = os.path.join(BASE, n, '03_产出', '图位')
    os.makedirs(p, exist_ok=True)
    return p


def square_1000(im):
    bw = im.convert('L').point(lambda v: 255 if v < 245 else 0)
    bbox = bw.getbbox()
    w, h = im.size
    if bbox:
        bwid, bhei = bbox[2] - bbox[0], bbox[3] - bbox[1]
        side = int(max(bwid, bhei) * 1.14)
        cx, cy = (bbox[0] + bbox[2]) // 2, (bbox[1] + bbox[3]) // 2
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, (-(cx - side // 2), -(cy - side // 2)))
    else:
        side = max(w, h)
        canvas = Image.new('RGB', (side, side), WHITE)
        canvas.paste(im, ((side - w) // 2, (side - h) // 2))
    return canvas.resize((1000, 1000), Image.LANCZOS)


def make_main(n, prefix, src_name, out_name, tag):
    fd = files_dir(n)
    hits = glob.glob(os.path.join(fd, src_name + '*'))
    if not hits:
        print('  MISS', n, src_name)
        return
    im = Image.open(hits[0]).convert('RGB')
    final = square_1000(im)
    p = os.path.join(out_dir(n), out_name)
    final.save(p, 'PNG', optimize=True)
    print('  OK  %-6s %-52s %s %dKB' % (n, out_name[:52], tag, os.path.getsize(p) // 1024))


make_main('3', 'ATS-MLT200', 'H15abdf15a49e470c955f6877aa0c8d65d',
          'ATS-MLT200_主图01_白底45度_v1_1000.png', '手动升降台 白底单主体')
make_main('4', 'ATS-S6204RS', 'Had24a74908fd4134a1d291a9e58fc949n',
          'ATS-S6204RS_主图01_白底正面_v1_1000.png', '6204RS 黑封正面')
make_main('5', 'ATS-S6204RS', 'Had24a74908fd4134a1d291a9e58fc949n',
          'ATS-S6204RS_主图01_白底正面_v1_1000.png', '6204RS 黑封正面')
make_main('5', 'ATS-S6204RS', 'Hb405ffd7603c443c93ac469bfe65adf3N',
          'ATS-S6204RS_主图02_白底45度_v1_1000.png', '6204RS 金属盖侧视')
make_main('5', 'ATS-S6204RS', 'H27504d9ab0134b21abb2b84f725dca7eq',
          'ATS-S6204RS_主图03_三只混装_v1_1000.png', '6204RS 三只混装')
make_main('5', 'ATS-S6204RS', 'Hd2e35d7dd1874e3194d265b5b95ceb61b',
          'ATS-S6204RS_主图04_红封正面_v1_1000.png', '6204RS 红封')
make_main('6', 'ATS-ICJ', 'H1eb3124473c4433b9cebed013849a8008',
          'ATS-ICJ_主图01_白底三视_v1_1000.png', '操纵杆三只')
make_main('6', 'ATS-ICJ', 'He8b73787542044f286681296c36e88c7D',
          'ATS-ICJ_主图02_白底组合_v1_1000.png', '操纵杆组合')

print('DONE')
