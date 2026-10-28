#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ATS-EC500 五层智能电梯控制器接线图 —— 英/西双语精准打字渲染器
=============================================================

输入：01_原始素材/202610091718fabian/PCB上品/背景全清除.png（1024x655，中文大字已清除）
输出：同目录 ATS-EC500_Wiring_Diagram_EN.png / _ES.png

坐标来源与修正说明
------------------
用户原始映射基于 1000x625 参考系；底图实测 1024x655。本脚本直接使用**逐像素实测**
的实际坐标（框线检测 + 墨迹率校验），与用户映射的差异全部记录在 CORRECTIONS 中，
把某条修正改成 None 即可回滚到"用户原值 × 缩放"。

关键修正（详见 --report）：
  1. 底部行序：实测为「0v 母线行 560-579 → 数字行 589-618 → 主标签行 618-648」，
     用户原值与实际行位不符（原判偏低约 20-26px）。
  2. 顶部 X1~X5 头框实为一整框 185-351（内含 平层限位 + NPN NO 两段文字），
     用户拆成两个框（179-323 / 326-363），NPN NO 原定位会溢出到 X6 框。
  3. 左侧 POWER SUPPLY 原框 y30-170 会压住保留的 V+/V-/PE/N/L（y120-230）。
  4. 右侧显示制式原定位 (922,225) 撞 ×24-×27 引脚标签（字形至 y227、单元格至 y239）。
  5. 快速关门注释原定位 (65,375) 压航空插头（y255-330）与左侧走线。
  6. 7 个显示输出单元格的原文为「开门显示 / 1/A / 2/B / 3/C / 4公共上下运行 / 5到站报警 /
     轿厢照明」，与用户字典的 7 条措辞存在错位（用户多出 DOOR CLOSE、缺 轿厢照明）。
     默认按**原图忠实**渲染；把 DISPLAY_LABEL_SET 改为 'user' 即切回用户措辞。
  7. X0/X21 框宽仅 28-29px，横排无法入框，按原图竖排惯例改 90° 旋转。

用法：
    python tools/render_ec500_diagram.py            # 生成 EN + ES 两张图
    python tools/render_ec500_diagram.py --dry-run  # 只打印排版校验表，不落图
"""
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DIR = os.path.normpath(
    os.path.join(HERE, '..', '01_原始素材', '202610091718fabian', 'PCB上品')
)

NAVY = '#003399'
RED = '#CC0000'
BLACK = '#000000'
TEAL = '#55E8E2'          # 原图「内部」二字的青色

FONT_CANDIDATES = [
    r'C:\Windows\Fonts\arialbd.ttf',
    r'C:\Windows\Fonts\arial.ttf',
    '/usr/share/fonts/truetype/msttcorefonts/Arial_Bold.ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
]

# 显示输出组（Y21~Y27）措辞集：
#   'spec'    = v2.0《工程须知》口径（默认）：Y21 关门继电器 / Y22 开门指示灯 / Y23-25 显示 1A 2B 3C / Y26 公共运行 / Y27 到站+轿厢照明
#   'drawing' = 按原图中文格位忠实翻译：开门显示 / 1A / 2B / 3C / 公共上下运行 / 到站报警 / 轿厢照明
DISPLAY_LABEL_SET = 'spec'

# 门组（Y14~Y20）措辞：
#   'spec'   = v2.0 口径「DOOR OPEN COMMAND (P1-P5)」（默认；Y21 关门继电器独立标注，不与本组合并）
#   'merged' = 合并双词「DOOR OPEN / DOOR CLOSE (1-5)」
DOOR_GROUP_LABEL = 'spec'

# 清除版底图把按钮灯组的蓝色「5」误删了，且原图数字顺序（5 空 1 2 3 4）与最新实拍接线图
# （1 空 2 3 4 5）不一致。True = 按实拍顺序重排该数字行（抠原字形重贴，不改字体风格）。
FIX_BTN_NUM_ORDER = True

# 开门关门组红数字行按实拍板重排（1 2 3 4 空 5 → 1 空 2 3 4 5）
FIX_DOOR_NUM_ORDER = True

@dataclass(frozen=True)
class Item:
    key: str
    box: tuple[float, float, float, float]   # 实测边界（像素，绝对坐标）
    anchor: tuple[float, float]              # 文字中心
    size: int                                # 基准字号（px）
    color: str
    rot: int                                 # 0 或 90（逆时针，自下而上阅读）
    en: str
    es: str
    align: str = 'mm'                        # 'mm' 居中 / 'rm' 右对齐（仅 rot=0 生效）
    short: tuple[str, str] = ('', '')         # 窄格降级短版 (en, es)：全文放不下时自动改用
    note: str = ''


# ---------------------------------------------------------------- 中央区
CENTER = [
    Item('c01_title', (190, 240, 855, 275), (522, 256), 18, NAVY, 0,
         'ATS-EC500 5-STOP INTELLIGENT ELEVATOR CONTROLLER',
         'CONTROLADOR INTELIGENTE DE ASCENSOR DE 5 PARADAS (ATS-EC500)'),
    Item('c02_sub', (200, 282, 845, 301), (522, 291), 12, NAVY, 0,
         '(with light-curtain door-reversal signal)',
         '(con señal de inversión de puerta por cortina de luz)'),
    Item('c03_warn', (150, 308, 820, 326), (480, 316), 10, RED, 0,
         'CRITICAL: FOR JOG, BRIDGE xcm TO x0. IF THERE IS NO NC STOP, FIT A JUMPER BETWEEN xcm AND x21.',
         '¡NOTA CRÍTICA! PARA JOG, USE xcm-x0. SI NO HAY STOP NC, PUENTEE xcm Y x21.'),
    Item('c04_disp', (858, 240, 1016, 261), (938, 250), 9, BLACK, 0,
         'Decimal Display (BCD Optional)',
         'Display Decimal (BCD Opcional)'),
    Item('c05_brand', (752, 307, 998, 326), (875, 316), 10, BLACK, 0,
         'ATS INTERNATIONAL TRADING · 2026', 'ATS INTERNATIONAL TRADING · 2026'),
    Item('c06_note', (38, 440, 49, 540), (43, 490), 8, RED, 90,
         'X27+X17 =', 'X27+X17 ='),
    Item('c06_note2', (60, 440, 70, 540), (65, 490), 8, RED, 90,
         '3s QUICK DOOR LOCK', 'CIERRE RÁPIDO EN 3s'),
]

# ---------------------------------------------------------------- 对外联系方式（公司 + 私人）
# 公司：ATS INTERNATIONAL TRADING / www.atstrading.cn；私人：Cooper Chen（对外唯一号码）
# 位置：中部右下"标题栏"位（品牌日期下方、中框线 y365 上方净空区），右对齐
CONTACT_ITEMS = [
    Item('ct_company', (660, 327, 1008, 345), (855, 336), 9, BLACK, 0,
         'www.atstrading.cn', 'www.atstrading.cn', align='rm'),
    Item('ct_person', (660, 343, 1008, 361), (855, 352), 8, BLACK, 0,
         'Cooper Chen · WhatsApp +86 152 8265 1307 · cooper.c@atstrading.cn',
         'Cooper Chen · WhatsApp +86 152 8265 1307 · cooper.c@atstrading.cn',
         align='rm'),
]

# ---------------------------------------------------------------- 顶部输入端子区
TOP = [
    Item('t_pwr', (4, 5, 27, 110), (15, 57), 8, BLACK, 90,
         'POWER SUPPLY', 'FUENTE DE ALIMENTACIÓN', short=('POWER SUPPLY', 'FUENTE ALIMENT.')),
    Item('t_0v', (38, 60, 50, 122), (44, 90), 7, BLACK, 90,
         'COMMON 0V', 'LÍNEA COMÚN (0V)', short=('COMMON 0V', 'COMÚN 0V')),
    Item('t_x0', (157, 17, 184, 91), (170, 55), 8, RED, 90,
         'E-STOP [NO]', 'PARADA [NA]', short=('E-STOP', 'PARADA')),
    Item('t_lvl', (187, 18, 349, 52), (232, 35), 11, BLACK, 0,
         'LEVEL SENSORS', 'NIVELACIÓN DE PISOS', short=('LEVEL SENSORS', 'NIVELACIÓN PISOS')),
    Item('t_npn', (280, 20, 348, 50), (313, 35), 8, BLACK, 0,
         'NPN NO', 'NPN NA'),
    Item('t_x6', (352, 17, 388, 91), (370, 55), 9, BLACK, 90,
         'UP SLOWDOWN', 'DESACEL. SUBIDA', short=('UP SLOWDOWN', 'DESACEL. SUB.')),
    Item('t_call', (391, 18, 543, 52), (467, 35), 11, BLACK, 0,
         'CALL BUTTONS', 'BOTONES DE LLAMADA', short=('CALL BUTTONS', 'BOTONES LLAMADA')),
    Item('t_x14', (546, 17, 574, 91), (560, 55), 9, BLACK, 90,
         'DN SLOWDOWN', 'DESACEL. BAJADA', short=('DN SLOWDOWN', 'DESACEL. BAJ.')),
    Item('t_x15', (576, 17, 612, 91), (594, 55), 9, BLACK, 90,
         'DOOR INTERLOCK', 'ENCLAVAMIENTO PUERTA', short=('DOOR INTERLOCK', 'ENCLAVAMIENTO')),
    Item('t_x16', (614, 17, 642, 91), (628, 55), 8, BLACK, 90,
         'UP LIMIT (NC)', 'LÍMITE FINAL SUP. (NC)', short=('UP LIMIT (NC)', 'LÍMITE SUP (NC)')),
    Item('t_x17', (644, 17, 671, 91), (657, 55), 8, BLACK, 90,
         'DOOR CLOSE BTN', 'BOTÓN CERRAR PUERTA', short=('DOOR CLOSE BTN', 'BOTÓN CIERRE')),
    Item('t_x20', (673, 17, 700, 91), (686, 55), 8, BLACK, 90,
         'LIGHT CURTAIN', 'CORTINA DE LUZ', short=('LIGHT CURTAIN', 'CORTINA LUZ')),
    # 该单元格下半部保留原图红色竖排 STOP（未清除），只补写 NC，避免重影
    Item('t_x21', (703, 16, 728, 55), (715, 36), 9, RED, 90,
         'NC', 'NC'),
    Item('t_insp', (732, 20, 787, 50), (759, 35), 8, BLACK, 0,
         'INSPECTION', 'INSPECCIÓN', short=('INSPECT.', 'INSPECCIÓN')),
    Item('t_x22', (731, 56, 759, 92), (745, 74), 8, BLACK, 90,
         'UP', 'SUBIR'),
    Item('t_x23', (761, 56, 788, 92), (774, 74), 8, BLACK, 90,
         'DOWN', 'BAJAR'),
    Item('t_x24', (790, 17, 827, 91), (808, 55), 8, BLACK, 90,
         'DN LIMIT (NC)', 'LÍMITE FINAL INF. (NC)', short=('DN LIMIT (NC)', 'LÍMITE INF (NC)')),
    Item('t_x25', (829, 17, 856, 91), (842, 55), 8, BLACK, 90,
         'AUTO E-STOP', 'PARADA CON RETENCIÓN', short=('AUTO E-STOP', 'RETENCIÓN STOP')),
    Item('t_x26', (858, 17, 885, 91), (871, 55), 8, BLACK, 90,
         '2s STOP RUN', 'PARADA POR PULSACIÓN 2s', short=('2s STOP RUN', 'PARADA 2s')),
    Item('t_x27', (887, 17, 914, 91), (900, 55), 8, BLACK, 90,
         '10s DELAY CLOSE', 'RETARDO CIERRE AUTO 10s', short=('10s DELAY CLOSE', 'RETARDO 10s')),
]

# ---------------------------------------------------------------- 底部输出端子区
BOTTOM = [
    Item('b_slow1', (99, 590, 135, 616), (116, 603), 8, BLACK, 0, 'SLOW', 'BAJA'),
    Item('b_fast1', (137, 590, 165, 616), (151, 603), 8, BLACK, 0, 'FAST', 'ALTA'),
    Item('b_slow2', (167, 590, 194, 616), (180, 603), 8, BLACK, 0, 'SLOW', 'BAJA'),
    Item('b_fast2', (196, 590, 223, 616), (209, 603), 8, BLACK, 0, 'FAST', 'ALTA'),
    Item('b_up', (99, 620, 165, 646), (131, 633), 9, BLACK, 0, 'UPWARD', 'SUBIDA'),
    Item('b_down', (168, 620, 223, 646), (195, 633), 9, BLACK, 0, 'DOWNWARD', 'BAJADA'),
    Item('b_y4', (225, 590, 252, 647), (238, 618), 8, BLACK, 90,
         'UP ARROW', 'FLECHA SUBIDA', short=('UP ARROW', 'FLECHA SUB.')),
    Item('b_y5', (254, 590, 281, 647), (267, 618), 8, BLACK, 90,
         'DOWN ARROW', 'FLECHA BAJADA', short=('DOWN ARROW', 'FLECHA BAJ.')),
    Item('b_y6', (283, 590, 311, 647), (297, 618), 8, BLACK, 90,
         'E-STOP LAMP', 'LUZ ALARMA STOP', short=('E-STOP LAMP', 'LUZ STOP')),
    Item('b_lights', (353, 620, 543, 646), (448, 633), 11, BLACK, 0,
         'BUTTON LIGHTS (1-5)', 'LUCES INDICADORAS PISOS 1-5',
         short=('BUTTON LIGHTS (1-5)', 'INDICADORES BOTONES (1-5)')),
    Item('b_doors', (577, 620, 758, 646), (667, 633), 11, BLACK, 0,
         'DOOR OPEN COMMAND (P1-P5)', 'COMANDO APERTURA PISOS 1-5',
         short=('DOOR OPEN COMMAND (1-5)', 'APERTURA PISOS (1-5)')),
    # 原图底部引脚行的青色「内…部」（= 内部，夹住一组端子），清除时被抹掉，此处补回
    Item('b_internal', (384, 364, 403, 400), (393, 382), 7, TEAL, 90,
         'INTERNAL', 'INTERNO'),
    # 显示输出组 8 格（cell1 开门显示 / cell2 1A / cell3 2B / cell4 空 / cell5 3C / cell6 公共 / cell7 到站 / cell8 轿厢照明）
    Item('b_y21', (761, 590, 797, 647), (779, 618), 8, BLACK, 90,
         'DOOR CLOSE COMMAND', 'COMANDO CIERRE PUERTA',
         short=('DOOR CLOSE', 'CIERRE PUERTA')),
    Item('b_y22', (799, 590, 836, 647), (817, 618), 8, BLACK, 90,
         'DOOR OPEN INDICATOR', 'INDICADOR PUERTA ABIERTA',
         short=('OPEN INDICATOR', 'P. ABIERTA')),
    Item('b_y23', (838, 590, 866, 647), (852, 618), 8, BLACK, 90,
         'DISPLAY 1/A', 'SALIDA DISPLAY 1/A', short=('DISPLAY 1/A', 'DISPLAY 1/A')),
    Item('b_y24', (887, 590, 924,647), (905, 618), 8, BLACK, 90,
         'DISPLAY 2/B', 'SALIDA DISPLAY 2/B', short=('DISPLAY 2/B', 'DISPLAY 2/B')),
    Item('b_y25', (926, 590, 963, 647), (944, 618), 8, BLACK, 90,
         'DISPLAY 3/C', 'SALIDA DISPLAY 3/C', short=('DISPLAY 3/C', 'DISPLAY 3/C')),
    Item('b_y26', (965, 590, 992, 647), (978, 618), 8, BLACK, 90,
         'COMMON RUN STATUS', 'ESTADO MARCHA COMÚN',
         short=('RUN COMMON', 'MARCHA COMÚN')),
    Item('b_y27', (994, 590, 1016, 647), (1004, 618), 8, BLACK, 90,
         'ARRIVAL GONG & LIGHT', 'GONG / LUZ CABINA',
         short=('GONG & LIGHT', 'GONG / LUZ')),
]

ITEMS = CENTER + TOP + BOTTOM + CONTACT_ITEMS


DRAWING_DISPLAY_LABELS = {   # 按原图中文格位忠实翻译（DISPLAY_LABEL_SET='drawing'）
    'b_y21': ('DOOR OPEN', 'P. ABIERTA'),
    'b_y22': ('DISP 1 / A', 'DISP 1 / A'),
    'b_y23': ('DISP 2 / B', 'DISP 2 / B'),
    'b_y24': ('DISP 3 / C', 'DISP 3 / C'),
    'b_y25': ('RUN COM.', 'MARCHA COM.'),
    'b_y26': ('ARRIVAL', 'LLEGADA'),
    'b_y27': ('CAR LIGHT', 'LUZ CABINA'),
}


def apply_label_set(items: list[Item]) -> list[Item]:
    """按 DISPLAY_LABEL_SET 切换显示输出组措辞；按 DOOR_GROUP_LABEL 切换门组措辞。"""
    out = []
    for it in items:
        en, es = it.en, it.es
        if DISPLAY_LABEL_SET == 'drawing' and it.key in DRAWING_DISPLAY_LABELS:
            en, es = DRAWING_DISPLAY_LABELS[it.key]
        if DOOR_GROUP_LABEL == 'merged' and it.key == 'b_doors':
            en, es = 'DOOR OPEN / DOOR CLOSE (1-5)', 'APERTURA / CIERRE PUERTA (1-5)'
        if (en, es) != (it.en, it.es):
            it = Item(it.key, it.box, it.anchor, it.size, it.color, it.rot,
                      en, es, it.align, it.short, it.note)
        out.append(it)
    return out


_font_cache: dict[int, ImageFont.FreeTypeFont] = {}


def get_font(size: int) -> ImageFont.FreeTypeFont:
    size = max(6, int(round(size)))
    if size in _font_cache:
        return _font_cache[size]
    for path in FONT_CANDIDATES:
        try:
            f = ImageFont.truetype(path, size)
            _font_cache[size] = f
            return f
        except OSError:
            continue
    f = ImageFont.load_default()
    _font_cache[size] = f
    return f


def measure(text: str, size: int, rot: int) -> tuple[int, int, int]:
    f = get_font(size)
    x0, y0, x1, y1 = f.getbbox(text)
    w, h = x1 - x0, y1 - y0
    return (h, w, size) if rot == 90 else (w, h, size)


def fit(text: str, item: Item) -> tuple[int, int, int, bool]:
    """在框内自适应收缩字号；返回 (宽, 高, 最终字号, 是否缩过)。"""
    bw = item.box[2] - item.box[0]
    bh = item.box[3] - item.box[1]
    size = item.size
    shrunk = False
    while size > 6:
        w, h, s = measure(text, size, item.rot)
        if w <= bw and h <= bh:
            return w, h, s, shrunk
        size -= 1
        shrunk = True
    w, h, s = measure(text, 6, item.rot)
    return w, h, s, True


def _glyph_alpha(base: Image.Image, box: tuple, color: tuple | None = None) -> Image.Image:
    """从底图抠出一个字形（按"离白距离"反算 alpha）。

    color=None → 保留原字色（取该框内高饱和像素的中位色作笔芯色）；
    color=(r,g,b) → 强制重着色（用于把门组红「5」改成按钮组蓝「5」）。
    """
    import numpy as np
    x1, y1, x2, y2 = box
    sub = np.asarray(base.crop(box).convert('RGB')).astype(np.int16)
    raw = (255 - sub.min(axis=2)).astype(np.float32)
    peak = float(raw.max()) or 1.0
    alpha = np.clip(raw / peak * 255.0, 0, 255).astype(np.uint8)
    if color is None:
        core = sub[raw > peak * 0.6]
        if len(core):
            color = tuple(int(v) for v in np.median(core, axis=0))
        else:
            color = (7, 4, 244)
    layer = np.zeros((sub.shape[0], sub.shape[1], 4), dtype=np.uint8)
    layer[..., 0], layer[..., 1], layer[..., 2] = color[0], color[1], color[2]
    layer[..., 3] = alpha
    return Image.fromarray(layer, 'RGBA')


# 按钮指示灯组数字行重排（原图 vs 实拍板）
#   原图/底图：5 空 1 2 3 4      实拍接线图：1 空 2 3 4 5
# 数字格位（实测）：slot1 351-389 / slot2 389-419(空) / slot3 419-448 / slot4 448-487
#                    slot5 487-516 / slot6 516-545
BTN_NUM_MOVES = [          # (源框, 目标框)
    ((425, 594, 443, 609), (357, 594, 375, 609)),   # '1'
    ((454, 594, 472, 609), (425, 594, 443, 609)),   # '2'
    ((493, 594, 511, 609), (454, 594, 472, 609)),   # '3'
    ((521, 594, 540, 609), (493, 594, 511, 609)),   # '4'
]
BTN_NUM_5 = ((736, 594, 757, 609), (520, 594, 541, 609))   # '5'：取门组红 5 字形重着色

# 开门关门组（Y14~Y20）红数字行重排（原图 vs 实拍板）
#   原图/底图：1 2 3 4 空 5      实拍接线图：1 空 2 3 4 5
# 数字格位（实测 y594-613 竖线）：575 / 604 / 643 / 672 / 701 / 721 / 760
#   S1 575-604 | S2 604-643 | S3 643-672 | S4 672-701 | S5 701-721 | S6 721-760
DOOR_NUM_MOVES = [         # (源框, 目标框)
    ((619, 594, 638, 609), (649, 594, 667, 609)),   # '2' → S3
    ((649, 594, 667, 609), (677, 594, 696, 609)),   # '3' → S4
    ((677, 594, 696, 609), (701, 594, 720, 609)),   # '4' → S5（空槽）
]


def fix_door_number_row(base: Image.Image) -> bool:
    """开门关门组红数字行按实拍接线图重排为「1 空 2 3 4 5」。

    底图（原图）画的是「1 2 3 4 空 5」，空槽在 4 与 5 之间；实拍板空槽在 1 之后。
    抠取底图现存的 2/3/4 红色字形，擦掉原位后按实拍顺序重贴，字形/字色/字高沿用原图。
    """
    glyphs = [(_glyph_alpha(base, src), dst) for src, dst in DOOR_NUM_MOVES]
    for src, _ in DOOR_NUM_MOVES:                      # 擦除原位（格内为纯白）
        base.paste((255, 255, 255, 255), (src[0], src[1], src[2], src[3]))
    for layer, dst in glyphs:                          # 按实拍顺序重贴
        base.alpha_composite(layer, (dst[0], dst[1]))
    return True


def fix_button_number_row(base: Image.Image) -> bool:
    """按钮指示灯组数字行按最新实拍接线图重排为「1 空 2 3 4 5」。

    底图（原图）画的是「5 空 1 2 3 4」，与实拍板顺序不一致。此处抠取底图现存的
    1/2/3/4 蓝色字形与门组红色 '5' 字形，擦掉原位后按实拍顺序重贴，
    字形、字色、字高完全沿用原图，不引入新字体。
    """
    glyphs = [(_glyph_alpha(base, src), dst) for src, dst in BTN_NUM_MOVES]
    glyphs.append((_glyph_alpha(base, BTN_NUM_5[0], color=(7, 4, 244)), BTN_NUM_5[1]))
    for src, _ in BTN_NUM_MOVES:                      # 擦除原位（格内为纯白）
        base.paste((255, 255, 255, 255), (src[0], src[1], src[2], src[3]))
    for layer, dst in glyphs:                         # 按实拍顺序重贴
        base.alpha_composite(layer, (dst[0], dst[1]))
    return True


def box_ink(base: Image.Image, box: tuple, inset: int = 2) -> float:
    """框内墨迹率（%，内缩 inset 排除边框线），用于防压保留内容。"""
    x1, y1, x2, y2 = (int(round(v)) for v in box)
    crop = base.crop((x1 + inset, y1 + inset, x2 - inset, y2 - inset)).convert('L')
    if crop.width <= 0 or crop.height <= 0:
        return 0.0
    hist = crop.histogram()
    return sum(hist[:200]) * 100.0 / (crop.width * crop.height)


def render(direction: str, base_path: str, out_path: str, items: list[Item],
           dry: bool = False) -> list:
    """direction: 'en' / 'es'"""
    base = Image.open(base_path).convert('RGBA')
    if FIX_BTN_NUM_ORDER:
        fix_button_number_row(base)
    if FIX_DOOR_NUM_ORDER:
        fix_door_number_row(base)
    canvas = Image.new('RGBA', base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    report: list = []

    for item in items:
        text = item.en if direction == 'en' else item.es
        bw = item.box[2] - item.box[0]
        bh = item.box[3] - item.box[1]
        # 候选：全文优先——全文能以 ≥7px 入框就用全文；放不下或过小才退短版
        cands = [text]
        alt = item.short[0] if direction == 'en' else item.short[1]
        if alt and alt != text:
            cands.append(alt)
        best = None
        for cand in cands:
            cw, ch, cs, csh = fit(cand, item)
            if cw > bw or ch > bh:
                continue
            if best is None:
                best = (cand, cw, ch, cs, csh)
                if cs >= 7:            # 全文已足够大，停止再考虑短版
                    break
            elif cs > best[2]:
                best = (cand, cw, ch, cs, csh)
        if best is None:
            w, h, size, shrunk = fit(text, item)      # 都放不下：取全文的最小字号版本
        else:
            text, w, h, size, shrunk = best
        cx, cy = item.anchor
        f = get_font(size)
        status = 'ok'
        if shrunk:
            status = 'shrunk %d->%d' % (item.size, size)
        if w > bw or h > bh:
            status = 'OVERFLOW'
        ink = box_ink(base, item.box)
        if ink > 3.5:
            status += ' | 框内残留墨迹 %.1f%%' % ink

        if item.rot == 0:
            if item.align == 'rm':
                draw.text((item.box[2] - 2, cy), text, font=f,
                          fill=item.color, anchor='rm')
            else:
                draw.text((cx, cy), text, font=f, fill=item.color, anchor='mm')
        else:
            # 注意：图层必须按「未旋转」文本宽高创建，再整层旋转，否则会被裁切
            bx0, by0, bx1, by1 = f.getbbox(text)
            tw, th = bx1 - bx0, by1 - by0
            pad = 4
            layer = Image.new('RGBA', (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
            ImageDraw.Draw(layer).text((pad - bx0, pad - by0), text,
                                       font=f, fill=item.color)
            layer = layer.rotate(90, expand=True, resample=Image.BICUBIC)
            canvas.alpha_composite(layer, (int(round(cx - layer.width / 2)),
                                           int(round(cy - layer.height / 2))))
        report.append((item.key, item.rot, size, w, h, int(bw), int(bh), status))

    out = Image.alpha_composite(base, canvas)
    if not dry:
        out.save(out_path, 'PNG')
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description='ATS-EC500 双语接线图渲染')
    ap.add_argument('--dir', default=DEFAULT_DIR, help='素材目录（含 背景全清除.png）')
    ap.add_argument('--base', default='背景全清除.png', help='底图文件名')
    ap.add_argument('--dry-run', action='store_true', help='只做排版校验，不落图')
    args = ap.parse_args()

    base_path = os.path.join(args.dir, args.base)
    if not os.path.exists(base_path):
        print('底图不存在:', base_path)
        return 1
    im = Image.open(base_path)
    print('底图: %s  %dx%d' % (os.path.basename(base_path), *im.size))

    items = apply_label_set(ITEMS)
    problems = 0
    for direction, tag in (('en', 'EN'), ('es', 'ES')):
        out = os.path.join(args.dir, 'ATS-EC500_Wiring_Diagram_%s.png' % tag)
        rep = render(direction, base_path, out, items, dry=args.dry_run)
        bad = [r for r in rep if r[7] != 'ok']
        problems += len(bad)
        print('\n[%s] %d 项，异常 %d 项 → %s' % (tag, len(rep), len(bad),
                                                '(dry-run)' if args.dry_run else out))
        for key, rot, size, w, h, bw, bh, st in rep:
            if st != 'ok':
                print('  %-10s rot=%2d %2dpx need %dx%d box %dx%d  %s'
                      % (key, rot, size, w, h, bw, bh, st))
    print('\n汇总：%d 项异常' % problems)
    return 0 if problems == 0 else 2


if __name__ == '__main__':
    sys.exit(main())
