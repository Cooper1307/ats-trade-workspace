#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ATS-EC500 五层智能电梯控制器接线图 —— 英/西双语精准打字渲染器（网格与电气术语全量校准版）
=====================================================================================

核心校准项：
  1. 原图 Y21 下方竖向矩形框 (769, 492, 789, 531) 原中文为「开门」：
     - 彻底清除施工底图顶边残留墨迹 (772..787, 493..496)；
     - 框内居中竖排渲染英文 `OPEN` / 西语 `ABRIR`（字号 8pt，不触碰上下端子圆圈与边框）。
  2. 底部显示输出组与门机继电器组 1:1 物理格位还原（消除列错位）：
     - 门机继电器组 (576..759, 620..646)：原中文「开门  关门」-> `DOOR OPEN / CLOSE (1-5)` / `APERTURA / CIERRE (1-5)`；
     - Y21 (761..797, 对应上方 [OPEN] 框)：原中文「开门显示」-> `DOOR OPEN IND.` / `IND. APERTURA`；
     - Y22 (799..836, 对应上方 [1] 框)：原中文「1/A 显示」-> `1/A DISPLAY` / `DISPLAY 1/A`；
     - Y23 (838..866, 对应上方 [2] 框)：原中文「2/B 显示」-> `2/B DISPLAY` / `DISPLAY 2/B`；
     - Y24 (887..924, 对应上方 [3] 框)：原中文「3/C 显示」-> `3/C DISPLAY` / `DISPLAY 3/C`；
     - Y25 (926..963, 对应上方 [4] 框)：原中文「4/ 公共 上下运行」-> `4 / RUN COMMON\nUP / DOWN` / `4 / COMÚN\nSUBIDA / BAJADA`；
     - Y26 (965..992, 对应上方 [5] 框)：原中文「5/ 到站报警」-> `5 / ARRIVAL GONG` / `5 / GONG LLEGADA`；
     - Y27 (994..1016, 对应上方喇叭/灯)：原中文「轿厢照明」-> `CAR LIGHTING` / `LUZ DE CABINA`。
  3. 急停灯 (b_y6) 归位至真实物理格 (313..350, 对应上方 Y6/Y7 指示灯)，消除错放至左邻空格 (283..311) 的问题。
  4. 顶部输入端子排 (X0~X27) 严格对齐真实竖向网格线 [156, 185, 351, 389, 545, 575, 613, 643, 672, 701, 730, 789, 828, 857, 886, 915]，
     彻底消除 `DN SLOWDOWN`、`DOOR INTERLOCK`、`UP LIMIT (NC)` 压竖线问题。
  5. `公共线` (COMMON 0V) 归位至 XCM 左侧原位 (102..129, 148..198)；`内部` (INTERNAL) 水平置于开关组上方净空区 (445..510, 336..351)。
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PROJECT_DIR = HERE.parent / '10_对外交付' / 'ATS-EC500_FSZ6_Wiring_Diagram_20261029'
REF_DIR = PROJECT_DIR / '01_原参考素材'
OUT_IMG_DIR = PROJECT_DIR / '04_图片交付'

CLEAN_BG = REF_DIR / 'EC500_施工底图_背景全清除.png'
RAW_ZH = REF_DIR / 'EC500_原中文接线图_截图02.png'

REORDER_BUTTON_NUMBERS = True
REORDER_DOOR_NUMBERS = True

FONT_CANDIDATES = [
    r'C:\Windows\Fonts\arialbd.ttf',
    r'C:\Windows\Fonts\calibrib.ttf',
    r'C:\Windows\Fonts\seguisb.ttf',
    r'C:\Windows\Fonts\arial.ttf',
]

NAVY = (15, 45, 110)
RED = (180, 30, 30)
WARN = (165, 55, 15)
TEAL = (20, 125, 135)
BLACK = (20, 20, 20)
BLUE = (25, 55, 165)

Box = Tuple[int, int, int, int]
Pt = Tuple[int, int]


@dataclass
class Item:
    key: str
    box: Box
    anchor: Pt
    size: float
    color: Tuple[int, int, int]
    rot: int
    en: str
    es: str
    align: str = 'center'
    short: Optional[Tuple[str, str]] = None
    note: str = ''


# ============================================================ 中央标题区
CENTER: list[Item] = [
    Item('c01_title', (160, 240, 830, 275), (495, 258), 18, NAVY, 0,
         'ATS-EC500 5-FLOOR DOMESTIC ELEVATOR CONTROLLER',
         'CONTROLADOR DE ASCENSOR DOMÉSTICO ATS-EC500 (5 PARADAS)',
         short=('ATS-EC500 5-FLOOR DOMESTIC CONTROLLER',
                'CONTROLADOR DOMÉSTICO ATS-EC500 (5P)')),
    Item('c02_sub', (240, 278, 760, 298), (500, 288), 11, NAVY, 0,
         '(with light-curtain door-open signal)',
         '(con señal de reapertura por cortina de luz)'),
    Item('c03_warn', (150, 306, 745, 326), (447, 316), 9.5, RED, 0,
         'CRITICAL: FOR JOG, BRIDGE xcm TO x0. IF NO NC E-STOP IS USED, JUMPER xcm TO x21.',
         'IMPORTANTE: PARA JOG, PUENTEAR xcm CON x0. SIN PARADA NC, PUENTEAR xcm CON x21.',
         short=('FOR JOG: BRIDGE xcm-x0. NO NC E-STOP: JUMPER xcm-x21.',
                'JOG: PUENTEAR xcm-x0. SIN PARADA NC: PUENTEAR xcm-x21.')),
    Item('c04_bcd', (835, 234, 1012, 268), (923, 251), 8.5, WARN, 0,
         'DEFAULT: DECIMAL DISPLAY\nOPTIONAL: BCD DISPLAY',
         'POR DEFECTO: DISPLAY DECIMAL\nOPCIONAL: CÓDIGO BCD'),
    Item('c05_brand', (750, 300, 1005, 332), (877, 316), 9.5, BLACK, 0,
         'ATS INTERNATIONAL TRADING · 2026',
         'ATS INTERNATIONAL TRADING · 2026'),
]

# ============================================================ 顶部输入端子区
# 真实竖向网格线 x: [156, 185, 351, 389, 545, 575, 613, 643, 672, 701, 730, 789, 828, 857, 886, 915]
TOP: list[Item] = [
    # 原图「开关电源」仅在 V+ 红线 (y=152) 上方的净空框 (4..39, 19..144) 内
    Item('t_psu', (4, 19, 39, 144), (21, 81), 8.5, BLACK, 90,
         'SWITCHING\nPOWER SUPPLY', 'FUENTE DE\nALIMENTACIÓN',
         short=('POWER SUPPLY', 'FUENTE ALIM.')),
    # 原图「公共线」位于 XCM (x=132) 左侧、V+ 红线 (y=152) 上方的净空区 (103..130, 96..146)
    Item('t_comm', (103, 96, 130, 146), (116, 121), 7.5, BLACK, 90,
         'COMMON 0V', 'LÍNEA COMÚN'),
    # X0: [156..185], center x=170
    Item('t_x0', (158, 17, 183, 91), (170, 54), 8, RED, 90,
         'E-STOP [NO]', 'PARADA [NA]'),
    # X1~X5: [185..351], y=[18..52]
    Item('t_lvl', (188, 18, 294, 52), (241, 35), 9.5, BLACK, 0,
         'LEVELING SENSORS', 'SENSORES DE NIVEL',
         short=('LEVEL SENSORS', 'SENSORES NIVEL')),
    Item('t_npn', (296, 18, 349, 52), (322, 35), 8.5, BLUE, 0,
         'NPN NO', 'NPN NA'),
    # X6: [351..389], center x=370
    Item('t_x6', (353, 17, 387, 91), (370, 54), 8, BLACK, 90,
         'UP SLOWDOWN\nSIGNAL', 'SEÑAL DECEL.\nSUBIDA',
         short=('UP SLOWDOWN', 'DECEL. SUBIDA')),
    # X7~X13: [389..545], center x=467
    Item('t_call', (392, 18, 542, 52), (467, 35), 11, BLACK, 0,
         'CALL BUTTONS', 'BOTONES DE LLAMADA',
         short=('CALL BUTTONS', 'BOTONES LLAMADA')),
    # X14: [545..575], center x=560
    Item('t_x14', (547, 17, 573, 91), (560, 54), 7.5, BLACK, 90,
         'DN SLOWDOWN\nSIGNAL', 'SEÑAL DECEL.\nBAJADA',
         short=('DN SLOWDOWN', 'DECEL. BAJADA')),
    # X15: [575..613], center x=594（原中文：门锁、关门到位检测）
    Item('t_x15', (577, 17, 611, 91), (594, 54), 7.2, BLACK, 90,
         'DOOR LOCK &\nCLOSE DETECT', 'ENCLAV. PUERTA\nY CIERRE',
         short=('DOOR INTERLOCK', 'ENCLAV. PUERTA')),
    # X16: [613..643], center x=628（原中文：上极限（常闭））
    Item('t_x16', (615, 17, 641, 91), (628, 54), 7.5, RED, 90,
         'UP LIMIT (NC)', 'LÍM. SUP. (NC)'),
    # X17: [643..672], center x=657（原中文：关门按钮信号）
    Item('t_x17', (645, 17, 670, 91), (657, 54), 7.2, BLACK, 90,
         'DOOR CLOSE\nBUTTON', 'BOTÓN CIERRE\nPUERTA',
         short=('DOOR CLOSE BTN', 'BOTÓN CIERRE')),
    # X20: [672..701], center x=686（原中文：光幕信号开门）
    Item('t_x20', (674, 17, 699, 91), (686, 54), 7.2, BLACK, 90,
         'LIGHT CURTAIN\nDOOR OPEN', 'CORTINA DE LUZ\nAPERTURA',
         short=('LIGHT CURTAIN', 'CORTINA LUZ')),
    # X21: [701..730], center x=715（原中文：STOP【常闭】）
    Item('t_x21_stop', (703, 52, 728, 91), (715, 71), 8.5, RED, 90,
         'STOP', 'STOP'),
    Item('t_x21_nc', (703, 17, 728, 50), (715, 33), 7.5, RED, 90,
         '[NC]', '[NC]'),
    # X22~X23: [730..789], split at x=760
    Item('t_insp', (732, 17, 787, 46), (759, 31), 8, RED, 0,
         'INSPECTION', 'INSPECCIÓN', short=('INSPECT.', 'INSPECC.')),
    Item('t_up', (732, 49, 758, 91), (745, 70), 7.5, RED, 90,
         'UP', 'SUBIR'),
    Item('t_down', (762, 49, 787, 91), (774, 70), 7.5, RED, 90,
         'DOWN', 'BAJAR'),
    # X24: [789..828], center x=808（原中文：下极限（常闭））
    Item('t_x24', (791, 17, 826, 91), (808, 54), 7.5, RED, 90,
         'DN LIMIT (NC)', 'LÍM. INF. (NC)'),
    # X25: [828..857], center x=842（原中文：选择 急停自复位 用自锁功能）
    Item('t_x25', (830, 17, 855, 91), (842, 54), 6.8, BLACK, 90,
         'E-STOP SELF-LOCK\n/ AUTO-RESET', 'PARADA ENCLAV.\n/ AUTO-RESET',
         short=('E-STOP LOCK/RST', 'STOP BLOQ./RST')),
    # X26: [857..886], center x=871（原中文：运行中、长按本层按钮2s停机）
    Item('t_x26', (859, 17, 884, 91), (871, 54), 6.8, BLACK, 90,
         'HOLD 2s IN RUN\nTO STOP CAR', 'PULSAR 2s EN\nMARCHA: PARAR',
         short=('2s HOLD TO STOP', '2s PULSAR PARAR')),
    # X27: [886..915], center x=900（原中文：选择 自动延时10秒关门）
    Item('t_x27', (888, 17, 913, 91), (900, 54), 6.8, BLACK, 90,
         '10s AUTO DELAY\nDOOR CLOSE', 'CIERRE AUTO\nRETARDO 10s',
         short=('10s AUTO CLOSE', 'CIERRE 10s')),
]

# ============================================================ 底部输出端子区
# 真实竖向网格线 x: [97, 166, 224, 253, 282, 312, 351, 545, 575, 760, 798, 837, 867, 886, 925, 964, 993, 1016]
BOTTOM: list[Item] = [
    Item('b_slow1', (100, 590, 134, 616), (117, 603), 7.5, RED, 0, 'SLOW', 'BAJA'),
    Item('b_fast1', (137, 590, 164, 616), (150, 603), 7.5, RED, 0, 'FAST', 'ALTA'),
    Item('b_slow2', (168, 590, 194, 616), (181, 603), 7.5, RED, 0, 'SLOW', 'BAJA'),
    Item('b_fast2', (196, 590, 222, 616), (209, 603), 7.5, RED, 0, 'FAST', 'ALTA'),
    Item('b_up', (99, 620, 164, 646), (131, 633), 9, RED, 0, 'UPWARD', 'SUBIDA'),
    Item('b_down', (168, 620, 222, 646), (195, 633), 9, RED, 0, 'DOWNWARD', 'BAJADA'),
    # Y4: [224..253], center x=238
    Item('b_y4', (226, 590, 251, 647), (238, 618), 7.5, BLACK, 90,
         'UP ARROW', 'FLECHA SUBIDA', short=('UP ARROW', 'FLECHA SUB.')),
    # Y5: [253..282], center x=267
    Item('b_y5', (255, 590, 280, 647), (267, 618), 7.5, BLACK, 90,
         'DOWN ARROW', 'FLECHA BAJADA', short=('DOWN ARROW', 'FLECHA BAJ.')),
    # Y6~Y7: 原中文「急停灯」在格 [312..351] (center x=331)，[282..312] 为空格
    Item('b_y6', (314, 590, 349, 647), (331, 618), 7.5, BLACK, 90,
         'E-STOP LAMP', 'LUZ PARADA', short=('E-STOP LAMP', 'LUZ STOP')),
    # 按钮指示灯组: [351..545]
    Item('b_lights', (354, 620, 543, 646), (448, 633), 10.5, BLUE, 0,
         'BUTTON LIGHTS (1-5)', 'LUCES DE BOTONES (1-5)',
         short=('BUTTON LIGHTS (1-5)', 'LUCES BOTONES (1-5)')),
    # 开门/关门继电器组: [575..760]（原中文：开门   关门）
    Item('b_doors', (577, 620, 758, 646), (667, 633), 10, RED, 0,
         'DOOR OPEN / CLOSE (1-5)', 'APERTURA / CIERRE PUERTA (1-5)',
         short=('DOOR OPEN / CLOSE (1-5)', 'APERTURA / CIERRE (1-5)')),
    # 原图青色「内  部」：水平置于 X20~X23 开关上方净空区 (445..510, 336..351)，不压开关引线
    Item('b_internal', (445, 336, 510, 351), (477, 343), 8, TEAL, 0,
         'INTERNAL', 'INTERNO'),
    # Y21 竖向矩形框内部 (771..787, 495..528)：原中文为竖排「开门」
    Item('b_y21_box', (771, 495, 787, 528), (779, 511), 7.5, BLACK, 90,
         'OPEN', 'ABRIR'),
    # 显示输出组 7 格（严格 1:1 对应上方 [OPEN] [1] [2] [3] [4] [5] [喇叭]）
    # Cell 1 [760..798], center x=779 (对应 Y21 [OPEN] 框): 原中文「开门显示」
    Item('b_y21', (762, 590, 796, 647), (779, 618), 7.2, BLACK, 90,
         'DOOR OPEN\nINDICATOR', 'INDICADOR\nAPERTURA',
         short=('DOOR OPEN IND.', 'IND. APERTURA')),
    # Cell 2 [798..837], center x=817 (对应 Y22 [1] 框): 原中文「1/A 显示」
    Item('b_y22', (800, 590, 835, 647), (817, 618), 7.5, BLACK, 90,
         '1/A DISPLAY', 'DISPLAY 1/A'),
    # Cell 3 [837..867], center x=852 (对应 Y23 [2] 框): 原中文「2/B 显示」
    Item('b_y23', (839, 590, 865, 647), (852, 618), 7.5, BLACK, 90,
         '2/B DISPLAY', 'DISPLAY 2/B'),
    # [867..886] 为 CM5 留空分隔列
    # Cell 4 [886..925], center x=905 (对应 Y24 [3] 框): 原中文「3/C 显示」
    Item('b_y24', (888, 590, 923, 647), (905, 618), 7.5, BLACK, 90,
         '3/C DISPLAY', 'DISPLAY 3/C'),
    # Cell 5 [925..964], center x=944 (对应 Y25 [4] 框): 原中文「4/ 公共 上下运行」
    Item('b_y25', (927, 590, 962, 647), (944, 618), 6.8, BLACK, 90,
         '4 / COMMON\nUP-DN RUN', '4 / COMÚN\nSUBIDA/BAJADA',
         short=('4 / RUN COMMON', '4 / MARCHA COM.')),
    # Cell 6 [964..993], center x=978 (对应 Y26 [5] 框): 原中文「5/ 到站报警」
    Item('b_y26', (966, 590, 991, 647), (978, 618), 6.8, BLACK, 90,
         '5 / ARRIVAL\nGONG', '5 / GONG\nLLEGADA',
         short=('5 / ARRIVAL', '5 / LLEGADA')),
    # Cell 7 [993..1016], center x=1004 (对应 Y27 喇叭/照明): 原中文「轿厢照明」
    Item('b_y27', (995, 590, 1015, 647), (1005, 618), 7.0, BLACK, 90,
         'CAR LIGHTING', 'LUZ CABINA',
         short=('CAR LIGHT', 'LUZ CABINA')),
]

ITEMS = CENTER + TOP + BOTTOM


def apply_label_set(items: list[Item]) -> list[Item]:
    return list(items)


_font_cache: dict[int, ImageFont.FreeTypeFont] = {}
_cjk_cache: dict[int, ImageFont.FreeTypeFont] = {}

CJK_FONT_CANDIDATES = [
    r'C:\Windows\Fonts\msyhbd.ttc',
    r'C:\Windows\Fonts\msyh.ttc',
    r'C:\Windows\Fonts\simhei.ttf',
    r'C:\Windows\Fonts\simsun.ttc',
]

HEADER_BAND = 30
FOOTER_BAND = 44

COMPANY_LINE = 'ATS INTERNATIONAL TRADING  ｜  武汉艾特斯进出口贸易有限公司'
DOC_TITLE = {
    'en': 'ATS-EC500 WIRING DIAGRAM  ·  Rev.A  ·  2026',
    'es': 'ESQUEMA DE CONEXIONES ATS-EC500  ·  Rev.A  ·  2026',
    'zh': 'ATS-EC500 家用电梯控制器接线图  ·  Rev.A  ·  2026',
}
ADDRESS_LINE = ('Room 2, 9th Floor, Building 5, Block B, Shimao Shili Xinghe, 27 Zuoling Avenue, '
                'Donghu High-Tech Zone, Wuhan, Hubei, China')
CONTACT_LINE = ('Cooper Chen · Technical Sales Director · WhatsApp/Mobile +86 152 8265 1307 · '
                'cooper.c@atstrading.cn')
DOMAIN_LINE = {
    'en': 'www.atstrading.cn  ·  atsglobalparts.com (new site, coming soon)',
    'es': 'www.atstrading.cn  ·  atsglobalparts.com (sitio nuevo, próximamente)',
    'zh': 'www.atstrading.cn  ·  atsglobalparts.com（新站筹备中）',
}


def get_font(size: float) -> ImageFont.FreeTypeFont:
    px = max(6, int(round(size)))
    if px not in _font_cache:
        for fp in FONT_CANDIDATES:
            if os.path.exists(fp):
                _font_cache[px] = ImageFont.truetype(fp, px)
                break
        else:
            _font_cache[px] = ImageFont.load_default()
    return _font_cache[px]


def get_cjk_font(size: float) -> ImageFont.FreeTypeFont:
    px = max(6, int(round(size)))
    if px not in _cjk_cache:
        for fp in CJK_FONT_CANDIDATES:
            if os.path.exists(fp):
                _cjk_cache[px] = ImageFont.truetype(fp, px)
                break
        else:
            _cjk_cache[px] = get_font(px)
    return _cjk_cache[px]


def compose_frame(diagram: Image.Image, direction: str) -> Image.Image:
    w, h = diagram.size
    total_h = HEADER_BAND + h + FOOTER_BAND
    canvas = Image.new('RGBA', (w, total_h), (255, 255, 255, 255))
    canvas.paste(diagram, (0, HEADER_BAND))
    d = ImageDraw.Draw(canvas)

    navy = (15, 45, 110)
    grey = (70, 75, 85)
    line = (180, 185, 195)

    title_font = get_cjk_font(9) if direction == 'zh' else get_font(9)
    domain_font = get_cjk_font(8) if direction == 'zh' else get_font(7.5)
    d.line([(0, HEADER_BAND - 1), (w, HEADER_BAND - 1)], fill=line, width=1)
    d.text((6, 6), COMPANY_LINE, font=get_cjk_font(10), fill=navy)
    d.text((w - 6, 8), DOC_TITLE[direction], font=title_font, fill=grey, anchor='ra')

    y0 = HEADER_BAND + h
    d.line([(0, y0), (w, y0)], fill=line, width=1)
    d.text((6, y0 + 5), ADDRESS_LINE, font=get_font(7.5), fill=grey)
    d.text((6, y0 + 16), CONTACT_LINE, font=get_font(7.5), fill=grey)
    d.text((w - 6, y0 + 27), DOMAIN_LINE[direction], font=domain_font, fill=navy, anchor='ra')
    return canvas


def measure_multiline(text: str, font: ImageFont.FreeTypeFont, spacing: int = 2) -> Tuple[int, int]:
    dummy = Image.new('RGBA', (4, 4))
    d = ImageDraw.Draw(dummy)
    bb = d.multiline_textbbox((0, 0), text, font=font, spacing=spacing, align='center')
    return int(round(bb[2] - bb[0])), int(round(bb[3] - bb[1]))


def fit_text(item: Item, lang: str) -> Tuple[str, ImageFont.FreeTypeFont, int, int, bool]:
    primary = item.en if lang == 'en' else item.es
    box_w = item.box[2] - item.box[0] - 2
    box_h = item.box[3] - item.box[1] - 2
    avail_w, avail_h = (box_h, box_w) if item.rot == 90 else (box_w, box_h)

    candidates = [primary]
    if item.short:
        short_t = item.short[0] if lang == 'en' else item.short[1]
        if short_t not in candidates:
            candidates.append(short_t)

    used_short = False
    for idx, txt in enumerate(candidates):
        sz = float(item.size)
        while sz >= 5.5:
            f = get_font(sz)
            tw, th = measure_multiline(txt, f)
            if tw <= avail_w and th <= avail_h:
                return txt, f, tw, th, (idx > 0)
            sz -= 0.5
        used_short = True

    txt = candidates[-1]
    f = get_font(5.5)
    tw, th = measure_multiline(txt, f)
    return txt, f, tw, th, used_short


def draw_item(canvas: Image.Image, item: Item, lang: str) -> dict:
    txt, font, tw, th, used_short = fit_text(item, lang)
    pad = 4
    dummy = Image.new('RGBA', (4, 4))
    bb = ImageDraw.Draw(dummy).multiline_textbbox((0, 0), txt, font=font, spacing=2, align=item.align)
    bw, bh = int(round(bb[2] - bb[0])), int(round(bb[3] - bb[1]))
    tile = Image.new('RGBA', (bw + pad * 2, bh + pad * 2), (255, 255, 255, 0))
    d = ImageDraw.Draw(tile)
    # 抵消字体基线偏移 (bb[0], bb[1])，确保字形墨迹严格居中于 tile 内部且四边留有完整 pad 像素净空
    d.multiline_text((pad - bb[0], pad - bb[1]), txt, font=font, fill=item.color + (255,), spacing=2, align=item.align)
    if item.rot == 90:
        tile = tile.rotate(90, expand=True)

    cx, cy = item.anchor
    px = int(round(cx - tile.width / 2))
    py = int(round(cy - tile.height / 2))
    bx1, by1, bx2, by2 = item.box
    px = max(bx1, min(px, bx2 - tile.width))
    py = max(by1, min(py, by2 - tile.height))

    canvas.alpha_composite(tile, (px, py))
    return {
        'key': item.key,
        'text': txt.replace('\n', ' / '),
        'font_px': font.size,
        'used_short': used_short,
    }


BUTTON_SLOT_MOVES = [
    ((435, 594, 453, 609), (357, 594, 375, 609)),
    ((467, 594, 485, 609), (435, 594, 453, 609)),
    ((501, 594, 519, 609), (467, 594, 485, 609)),
    ((527, 594, 545, 609), (501, 594, 519, 609)),
]


def clean_y21_door_open_box(base: Image.Image) -> None:
    """清除施工底图中 Y21 竖向框 (769..789, 492..531) 顶边残留的「开」字笔画墨迹，以及 X21 格 (703..728, 52..90) 未擦除的旧 STOP 底字。"""
    d = ImageDraw.Draw(base)
    d.rectangle([770, 493, 788, 528], fill=(255, 255, 255, 255))
    d.line([(769, 492), (789, 492)], fill=(20, 20, 20, 255), width=1)
    d.rectangle([703, 52, 728, 90], fill=(255, 255, 255, 255))


# 原中文图 (RAW_ZH) 中各数字在各自格内的精确紧致区域（绝不触碰竖向网格线 [351, 389, 419, 448, 487, 516, 545]）
BLUE_DIGIT_SRC = {
    1: (425, 595, 444, 607),
    2: (454, 595, 472, 608),
    3: (493, 593, 512, 607),
    4: (521, 595, 540, 608),
    5: (357, 595, 375, 607),
}
# 按钮指示灯 6 个物理格 [x_left, x_right]：1 空 2 3 4 5
BLUE_CELLS = [
    (351, 389, 1),
    (389, 419, None),
    (419, 448, 2),
    (448, 487, 3),
    (487, 516, 4),
    (516, 545, 5),
]

RED_DIGIT_SRC = {
    1: (581, 597, 599, 606),
    2: (620, 595, 637, 608),
    3: (650, 595, 666, 608),
    4: (678, 596, 695, 607),
    5: (737, 595, 755, 607),
}
# 开门/关门 6 个物理格 [x_left, x_right]：1 空 2 3 4 5
RED_CELLS = [
    (575, 604, 1),
    (604, 643, None),
    (643, 672, 2),
    (672, 701, 3),
    (701, 721, 4),
    (721, 760, 5),
]


def fix_button_number_row(base: Image.Image) -> bool:
    """从 RAW_ZH 提取紧致数字块，在不触碰任何竖向网格线的前提下，按「1 空 2 3 4 5」居中置入 6 个物理格。"""
    if not REORDER_BUTTON_NUMBERS or not RAW_ZH.exists():
        return False
    raw = Image.open(RAW_ZH).convert('RGBA')
    digits = {k: raw.crop(box) for k, box in BLUE_DIGIT_SRC.items()}

    draw = ImageDraw.Draw(base)
    for xl, xr, d_num in BLUE_CELLS:
        # 仅抹白格内净空区 (xl+1 .. xr-1, 590 .. 616)，完整保留竖向网格线 xl 与 xr
        draw.rectangle([xl + 1, 590, xr - 1, 616], fill=(255, 255, 255, 255))
        if d_num is not None:
            patch = digits[d_num]
            pw, ph = patch.size
            tx = xl + ((xr - xl) - pw) // 2
            ty = 590 + (26 - ph) // 2
            base.paste(patch, (tx, ty))
    return True


def fix_door_number_row(base: Image.Image) -> bool:
    """从 RAW_ZH 提取紧致红数字块，在不触碰任何竖向网格线的前提下，按「1 空 2 3 4 5」居中置入 6 个物理格。"""
    if not REORDER_DOOR_NUMBERS or not RAW_ZH.exists():
        return False
    raw = Image.open(RAW_ZH).convert('RGBA')
    digits = {k: raw.crop(box) for k, box in RED_DIGIT_SRC.items()}

    draw = ImageDraw.Draw(base)
    for xl, xr, d_num in RED_CELLS:
        draw.rectangle([xl + 1, 590, xr - 1, 616], fill=(255, 255, 255, 255))
        if d_num is not None:
            patch = digits[d_num]
            pw, ph = patch.size
            tx = xl + ((xr - xl) - pw) // 2
            ty = 590 + (26 - ph) // 2
            base.paste(patch, (tx, ty))
    return True


def render_language(lang: str, out_path: Path) -> list[dict]:
    base = Image.open(CLEAN_BG).convert('RGBA')
    clean_y21_door_open_box(base)
    fix_button_number_row(base)
    fix_door_number_row(base)
    logs = []
    for it in apply_label_set(ITEMS):
        info = draw_item(base, it, lang)
        logs.append(info)
    framed = compose_frame(base, lang)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    framed.convert('RGB').save(out_path, 'PNG', optimize=True)
    return logs


def main() -> int:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    en_out = OUT_IMG_DIR / 'ATS-EC500_Wiring_Diagram_EN.png'
    es_out = OUT_IMG_DIR / 'ATS-EC500_Wiring_Diagram_ES.png'
    render_language('en', en_out)
    render_language('es', es_out)
    print(f'[OK] Rendered: {en_out.name}, {es_out.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
