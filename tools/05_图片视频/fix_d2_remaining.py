# -*- coding: utf-8 -*-
r"""酌情采纳 AI Studio 审校报告：修剩余两处 D2 轴承圆环错配。

- 04 剪叉升降台：原图除圆环错配外还渲染了错误的 `Lift Height 3000 mm`
  （深度审查 D-04：外采同款实测最高 1040 mm，3 m 属硬参数错误）→ 改 TBC
- 01 FSZ 控制板：矩形控制板误用圆环 → 改矩形机壳线框
圆环图对轮胎/轮辋/轴承是正确的，不动。
零积分、本地生成。
"""
import os
import importlib.util

BASE = r'd:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化'
TOOLS = r'd:\MyData\projects\01-活跃项目\07_外贸业务\tools\05_图片视频'
spec = importlib.util.spec_from_file_location('bsi', os.path.join(TOOLS, 'build_slot_images.py'))
bsi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bsi)
spec2 = importlib.util.spec_from_file_location('fixd2', os.path.join(TOOLS, 'fix_d2_boxdim.py'))
fixd2 = importlib.util.module_from_spec(spec2)
# 只取函数定义，不执行其 main 段副作用：该脚本无 __main__ 保护，需拦截
# 改为直接在本文件内复制 box_dim_panel 所需资源

from PIL import Image, ImageDraw
font = bsi.font
NAVY, GREY, WHITE = bsi.NAVY, bsi.GREY, bsi.WHITE


def box_dim_panel(title, dims, kind='Machine'):
    W, H = 750, 560
    im = Image.new('RGB', (W, H), WHITE)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 70), fill=NAVY)
    d.text((28, 18), title + ' — Dimensions', font=font(26, True), fill=WHITE)
    x0, y0, x1, y1 = 70, 175, 410, 400
    d.rectangle((x0, y0, x1, y1), outline=GREY, width=3)
    d.rectangle((x0 + 24, y0 + 24, x1 - 24, y1 - 24), outline=(205, 211, 220), width=2)
    d.rectangle((x0 + 18, y1, x0 + 60, y1 + 18), outline=GREY, width=2)
    d.rectangle((x1 - 60, y1, x1 - 18, y1 + 18), outline=GREY, width=2)
    ly = y1 + 52
    d.line((x0, ly, x1, ly), fill=NAVY, width=2)
    d.line((x0, ly - 8, x0, ly + 8), fill=NAVY, width=2)
    d.line((x1, ly - 8, x1, ly + 8), fill=NAVY, width=2)
    d.text(((x0 + x1) // 2 - 8, ly + 12), 'L', font=font(20, True), fill=NAVY)
    lx = x0 - 34
    d.line((lx, y0, lx, y1), fill=NAVY, width=2)
    d.line((lx - 8, y0, lx + 8, y0), fill=NAVY, width=2)
    d.line((lx - 8, y1, lx + 8, y1), fill=NAVY, width=2)
    d.text((lx - 26, (y0 + y1) // 2 - 12), 'H', font=font(20, True), fill=NAVY)
    d.line((x0 + 24, y0 + 54, x0 + 84, y0 + 54), fill=NAVY, width=2)
    d.line((x0 + 24, y0 + 48, x0 + 24, y0 + 60), fill=NAVY, width=2)
    d.line((x0 + 84, y0 + 48, x0 + 84, y0 + 60), fill=NAVY, width=2)
    d.text((x0 + 46, y0 + 58), 'W', font=font(18, True), fill=NAVY)
    d.text((28, 82), kind + ' outline, schematic only', font=font(15), fill=(110, 118, 130))
    y = 150
    for k, v in dims:
        d.text((470, y), k, font=font(17, True), fill=GREY)
        unit = '' if str(v).upper() in ('TBC',) or str(v).startswith('[') else ' mm'
        d.text((470, y + 24), str(v) + unit, font=font(17), fill=NAVY)
        d.line((470, y + 52, 720, y + 52), fill=(220, 224, 230), width=1)
        y += 90
    d.text((28, H - 34), 'Drawing is schematic. Confirm dimensions against the supplied drawing before order.',
           font=font(14), fill=(110, 118, 130))
    return im


JOBS = [
    # 04：去掉 3000 mm 错误值（实测 1040 mm），全部待核
    (os.path.join(BASE, '04_塞尔多瓦客户询盘', '03_产出', '图位',
                  'ATS-SLT500_详情D2_尺寸图_v1_750.png'),
     'Hydraulic Scissor Lift Table', 'Lift table body',
     [('Platform Length L', '1300'), ('Platform Width W', '800'), ('Lift Height H', 'TBC')]),
    # 01 FSZ：矩形控制板
    (os.path.join(BASE, '01_控制板_ATS-EC500', '03_产出', '图位',
                  'ATS-FSZ_详情D2_尺寸示意_v1_750.png'),
     'FSZ Control Board', 'Control board housing',
     [('Overall Size L', 'TBC'), ('Overall Size W', 'TBC'), ('Overall Size H', 'TBC')]),
]
for path, title, kind, dims in JOBS:
    bsi.save(box_dim_panel(title, dims, kind), path, dry=False, force=True)
print('DONE - 零 AI 生图 / 零积分')
