# -*- coding: utf-8 -*-
"""repair_delivery_package.py —— 专供客户 Fabián (ASCENDER, Colombia) 的对外交付包生成器（全图网格与防越界精修版）

严格基于 DXF 物理网格坐标与预留空白区域边界，校准全部三语（EN / ES / ZH）图纸：
  1. 参数表 (x=371..531, y=179.2..273.2)：
     - 表头 (y=263.2..273.2)：中/英/西表头统一缩至 2.9~3.2 字高，彻底解决「参数范围及含义」撞「默认值」、「Nombre」碰竖线问题
     - Name 列 (371..391, 宽20)：P00~P06 字高 4.8 (x=373.2)，彻底消除冲入 Function 列压字问题
     - Function 列 (391..456, 宽65)：
       · EN/ES 字高 1.42~1.75，左起点 x=392.8；
       · ZH 字高由 3.5 缩至 2.45 (x=393.0)，P01 折为两行 (字高 1.85)，P05/P06「选择」右移至 x=427.0，彻底消除顶线压线与越界
     - Range 列 (456..506, 宽50)：中/英/西字高缩至 2.15~2.3 (x=457.8)，上下留白不贴线
     - Value 列 (506..531, 宽25)：0/00/0000 字高 4.6 (x=508.5)，彻底收拢于格内
  2. 故障表 (x=275.3..367.3, y=57.6..192.2)：
     - 标题「当前楼层位置 / 故障报警表」字高缩至 2.8~3.0 居中；
     - 故障描述列 (275.3..352.3, 宽77)：EN/ES 字高 1.72，ZH 字高由 4.0 缩至 2.5 (x=277.0) 并下移居中，彻底消除顶格贴线与冲入 E-00/E-01 问题；
     - 故障代码列 (352.3..367.3, 宽15)：E-00~E-08 字高 3.5 (x=353.6)
  3. 调试说明框 (x=371..521, 宽150, y=42..122)：
     - 标题字高 2.8~3.0；步骤 1~5 EN/ES 字高 1.65，ZH 字高由 2.5 缩至 1.95 (x=373.0)，第5条上移至 y=58.5 避免压 y=52.0 横线
  4. 竖排端子说明文字（防越界、防撞符号专项治理）：
     - 上排左侧 24V/0V：EN/ES 移至 x=48.0/58.0, y=215.0 (字高 1.68) 避开竖线；ZH 上移至 y=244.0 (字高 1.70) 避开下方 + 号；
     - 上排 X1~X27 (x=70..266)：EN/ES 起点上移至 y=268.0，字高缩至 1.42~1.52（长词折双行），确保下端高于 y=216.0，绝不触碰 + 与 ⊕ 符号；ZH 起点上移至 y=261.0，字高缩至 1.62；
     - 下排最左 COM1 (x=51.5)：从 y=134.6 下移至 y=113.5（+ 号下方），折为双行 (字高 1.48)，消除上压 COM1 框、下触底边框问题；
     - 下排中部 Y21~Y33（位于十进制显示板 1..6↓↑ 上方，净空仅 45 单位）：Y33 折为双行 (字高 1.50)，其余缩至 1.58，彻底消除冲入 1..6↓↑ 显示框问题；
     - 下排右侧接触器列 Y35, Y0~Y2（位于 A2 线圈符号上方，净空 55 单位）：全部折为双行或缩至 1.48，彻底消除冲入底部 A2 符号问题；A2 字高缩至 1.75。
"""
from __future__ import annotations

import os
import re
import shutil
import sys
import zipfile
from pathlib import Path

import ezdxf
from ezdxf import bbox, recover
from ezdxf.addons.drawing import matplotlib as ezdxf_mpl
import fitz
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent / '10_对外交付' / 'ATS-EC500_FSZ6_Wiring_Diagram_20261029'
REF = PROJECT / '01_原参考素材'
CAD = PROJECT / '03_CAD交付'
IMG = PROJECT / '04_图片交付'
PDF = PROJECT / '05_PDF交付'
DOC = PROJECT / '06_文档'
PKG = PROJECT / '07_打包'

DELIVERY_DIR = PKG / 'ATS-EC500_FSZ6_Wiring_Delivery_20261030'
DELIVERY_CAD = DELIVERY_DIR / '01_CAD_Files'
DELIVERY_IMG = DELIVERY_DIR / '02_Wiring_Images'
DELIVERY_PDF = DELIVERY_DIR / '03_PDF_Manuals'

sys.path.insert(0, str(HERE))
from render_ec500_diagram import (  # noqa: E402
    compose_frame,
    fix_button_number_row,
    fix_door_number_row,
    get_font,
)

# ---------------------------------------------------------------- 常量
COMPANY_HEADER = r'{\fSimHei|b1|i0|c0|p49;ATS INTERNATIONAL TRADING  |  武汉艾特斯进出口贸易有限公司}'
COMPANY_EN = 'ATS INTERNATIONAL TRADING'
FSZ6_DOC_TITLE = {
    'en': r'{\fArial|b1|i0|c0|p49;ATS-FSZ6 WIRING DIAGRAM  |  Rev.A  |  2026}',
    'es': r'{\fArial|b1|i0|c0|p49;ESQUEMA DE CONEXIONES ATS-FSZ6  |  Rev.A  |  2026}',
    'zh': r'{\fSimHei|b1|i0|c0|p49;ATS-FSZ6 货梯/商用控制器接线图  |  Rev.A  |  2026}',
}
FSZ6_ATS_TITLE = {
    'en': r'{\fArial|b1|i0|c0|p49;ATS-FSZ6  6-FLOOR FREIGHT / COMMERCIAL ELEVATOR CONTROLLER}',
    'es': r'{\fArial|b1|i0|c0|p49;ATS-FSZ6  CONTROLADOR DE ASCENSOR DE 6 PARADAS}',
    'zh': r'{\fSimHei|b1|i0|c0|p49;ATS-FSZ6  6 层货梯/商用电梯智能控制器}',
}
DOMAINS = {
    'en': r'{\fArial|b1|i0|c0|p49;Web: www.atstrading.cn  |  atsglobalparts.com (new site, coming soon)}',
    'es': r'{\fArial|b1|i0|c0|p49;Web: www.atstrading.cn  |  atsglobalparts.com (sitio nuevo, proximamente)}',
    'zh': r'{\fSimHei|b1|i0|c0|p49;官网: www.atstrading.cn  |  atsglobalparts.com (新站筹备中)}',
}
ADDRESS = r'{\fArial|b0|i0|c0|p49;Room 2, 9th Floor, Building 5, Block B, Shimao Shili Xinghe, 27 Zuoling Avenue, Donghu High-Tech Zone, Wuhan, Hubei, China}'
CONTACT = r'{\fArial|b0|i0|c0|p49;Cooper Chen  |  Technical Sales Director  |  WhatsApp/Mobile +86 152 8265 1307  |  cooper.c@atstrading.cn}'
FSZ6_NOTE_LINE = {
    'en': r'{\fArial|b0|i0|c0|p49;NOTE: 6-floor controller with contactor outputs (A1), decimal display, fault codes (E-00~E-08) and parameter menu (P00~P06).}',
    'es': r'{\fArial|b0|i0|c0|p49;NOTA: Controlador de 6 paradas con salidas de contactor (A1), display decimal, codigos de falla (E-00~E-08) y menu de parametros (P00~P06).}',
    'zh': r'{\fSimHei|b0|i0|c0|p49;注：6 层货梯/商用板，含接触器输出(A1)、十进制显示、E-00~E-08 故障表与 P00~P06 参数说明。}',
}

CJK_RE = re.compile(r'[\u4e00-\u9fff]')
OVERLAP_HANDLES_TO_HIDE_ALL = {'330A', '330B', '3314', '3315', '27AF', '20C0'}
OVERLAP_HANDLES_TO_HIDE_EN_ES = {'239F'}


def strip_mtext_plain(t: str) -> str:
    s = re.sub(r'\\[A-Za-z][^;]*;', '', t)
    return s.replace('\\P', ' ').replace('{', '').replace('}', '').strip()


def prepare_clean_dirs():
    if DELIVERY_DIR.exists():
        shutil.rmtree(DELIVERY_DIR)
    for d in (DELIVERY_CAD, DELIVERY_IMG, DELIVERY_PDF, CAD, IMG, PDF, DOC):
        d.mkdir(parents=True, exist_ok=True)


def calibrate_en_es_geometry(e, lang: str, h_id: str, cur_t: str) -> str:
    """精确校准 EN / ES 每一个文字实体的字高、坐标与双行折行，确保 100% 落在预留空白区内。"""
    x_pos, y_pos = e.dxf.insert[0], e.dxf.insert[1]
    plain = strip_mtext_plain(cur_t)

    # 1. 参数表 Name 列 (P00 ~ P06): 格宽 x=[371.0, 391.0]
    if 371.0 <= x_pos <= 385.0 and 180.0 <= y_pos <= 265.0 and plain.startswith('P0'):
        e.dxf.char_height = 4.6
        e.dxf.insert = (373.5, y_pos - 1.3, 0.0)

    # 2. 参数表 Value 列 (0 / 00 / 0000): 格宽 x=[506.0, 531.0]
    elif 505.0 <= x_pos <= 520.0 and 180.0 <= y_pos <= 265.0 and plain in ('0', '00', '0000'):
        e.dxf.char_height = 4.4
        e.dxf.insert = (508.8, y_pos - 1.3, 0.0)

    # 3. 参数表表头 (Name / Function / Range / Value): y=[263.2, 273.2]
    elif 371.0 <= x_pos <= 531.0 and 265.0 <= y_pos <= 275.0:
        if x_pos < 390.0:
            e.dxf.char_height = 2.85
            e.dxf.insert = (372.5, 269.4, 0.0)
        elif x_pos > 500.0:
            e.dxf.char_height = 3.1
            e.dxf.insert = (508.0, 269.5, 0.0)
        else:
            e.dxf.char_height = 3.2
            e.dxf.insert = (x_pos + 1.0, 269.6, 0.0)

    # 4. 参数表 Range 列 (x=[456.0, 506.0], 每格高 12.0)
    elif 455.0 <= x_pos <= 475.0 and 180.0 <= y_pos <= 264.0:
        e.dxf.char_height = 2.2
        e.dxf.insert = (457.8, y_pos - 0.8, 0.0)

    # 5. 参数表 Function 列 (x=[391.0, 456.0], 宽 65.0)
    elif 390.0 <= x_pos <= 445.0 and 180.0 <= y_pos <= 264.0:
        if h_id == '3316':
            if lang == 'en':
                cur_t = r'{\fArial|b0|i0|c0|p49;Door not closed: press floor\Pbutton, current floor light\Pturns on as prompt}'
            elif lang == 'es':
                cur_t = r'{\fArial|b0|i0|c0|p49;Puerta mal cerrada: al pulsar\Pbotón de piso, el indicador\Pdel piso actual se ilumina}'
            e.dxf.char_height = 1.40
            e.dxf.insert = (392.8, 250.0, 0.0)
        elif h_id in ('32E0', '32E1', '32E2', '32E3'):
            e.dxf.char_height = 1.68
            e.dxf.insert = (392.8, y_pos + 0.6, 0.0)
        elif h_id == '32E7':
            e.dxf.char_height = 1.75
            e.dxf.insert = (392.8, 199.5, 0.0)
        elif h_id == '32FC':
            e.dxf.char_height = 1.75
            e.dxf.insert = (392.8, 187.5, 0.0)
        elif h_id in ('32E8', '32EE', '32F5', '32FB'):
            if lang == 'es':
                cur_t = (cur_t.replace('Normalmente abierto (NA)', 'Abierto (NA)')
                              .replace('Normalmente cerrado (NC)', 'Cerrado (NC)'))
            e.dxf.char_height = 1.75
            e.dxf.insert = (414.0, y_pos, 0.0)
        elif h_id in ('3300', '3306'):
            e.dxf.char_height = 1.75
            e.dxf.insert = (435.5, y_pos, 0.0)

    # 6. 故障表代码列 E-00 ~ E-08 (x=[352.3, 367.3], 宽 15.0)
    elif 350.0 <= x_pos <= 365.0 and 75.0 <= y_pos <= 175.0 and 'E-0' in plain:
        e.dxf.char_height = 3.4
        e.dxf.insert = (353.8, y_pos - 0.9, 0.0)

    # 7. 故障表描述列 (x=[275.3, 352.3], 宽 77.0)
    elif 274.0 <= x_pos <= 300.0 and 75.0 <= y_pos <= 172.0:
        e.dxf.char_height = 1.68
        e.dxf.insert = (276.8, y_pos - 0.5, 0.0)

    # 8. 故障表标题与 Current floor position (x=[275.3, 367.3], y=175..193)
    elif 274.0 <= x_pos <= 330.0 and 175.0 < y_pos <= 195.0:
        e.dxf.char_height = 2.8
        e.dxf.insert = (x_pos + 1.0, y_pos - 0.8, 0.0)

    # 9. 参数调试说明框 (x=[371.0, 521.0], 宽 150.0, y=[42.0, 122.0])
    elif 370.0 <= x_pos <= 520.0 and 42.0 <= y_pos <= 125.0:
        if y_pos > 115.0:
            e.dxf.char_height = 2.75
            e.dxf.insert = (390.0 if lang == 'es' else 398.0, 119.2, 0.0)
        else:
            if h_id == '3321' and lang == 'es':
                cur_t = (r'{\fArial|b0|i0|c0|p49;4: Pulse (más) o (menos) para ajustar el parámetro actual;\P'
                         r'pulse (izquierda) para desplazar el dígito a la izquierda.}')
            e.dxf.char_height = 1.62
            e.dxf.insert = (372.8, y_pos, 0.0)

    # 10. 下排最左 COM1 竖向长说明 (handle 3295: 原 y=134.6 压盖了 COM1 框且底端触碰外框)
    elif h_id == '3295':
        if lang == 'en':
            cur_t = r'{\fArial|b1|i0|c0|p49;Button indicator light /\Pdisplay board common}'
        else:
            cur_t = r'{\fArial|b1|i0|c0|p49;Luz indicador de botón /\Pcomún del panel}'
        e.dxf.char_height = 1.45
        e.dxf.insert = (49.2, 113.5, 0.0)

    # 11. 上排左侧 24V / 0V 竖向说明 (handle 3275, 327B: 向上生长 +Y)
    elif h_id in ('3275', '327B'):
        if lang == 'es':
            cur_t = r'{\fArial|b1|i0|c0|p49;Alimentación 24V}' if h_id == '3275' else r'{\fArial|b1|i0|c0|p49;Alimentación 0V}'
        else:
            cur_t = r'{\fArial|b1|i0|c0|p49;24V power input}' if h_id == '3275' else r'{\fArial|b1|i0|c0|p49;0V power input}'
        e.dxf.char_height = 1.65
        e.dxf.insert = (47.5 if h_id == '3275' else 57.5, 214.0, 0.0)

    # 12. 下排右侧接触器列 Y35, Y0, Y1, Y2 (handle 32AB, 32AC, 32AF, 32B0)
    elif h_id in ('32AB', '32AC', '32AF', '32B0'):
        if lang == 'en':
            mapping = {
                '32AB': r'{\fArial|b1|i0|c0|p49;Contactor common\Pterminal}',
                '32AC': r'{\fArial|b1|i0|c0|p49;Downstream contactor\Poutput A1}',
                '32AF': r'{\fArial|b1|i0|c0|p49;Upward contactor\Poutput A1}',
                '32B0': r'{\fArial|b1|i0|c0|p49;Operating contactor\Poutput A1}',
            }
        else:
            mapping = {
                '32AB': r'{\fArial|b1|i0|c0|p49;Terminal común\Pde contactor}',
                '32AC': r'{\fArial|b1|i0|c0|p49;Salida contactor\Pbajada A1}',
                '32AF': r'{\fArial|b1|i0|c0|p49;Salida contactor\Psubida A1}',
                '32B0': r'{\fArial|b1|i0|c0|p49;Salida contactor\Pde marcha A1}',
            }
        cur_t = mapping[h_id]
        e.dxf.char_height = 1.42
        e.dxf.insert = (x_pos - 1.2, 113.5, 0.0)

    # 13. 上下排端子格编号 (DC+, DC-, X1..X27, COM1, Y11..Y35, COM2, Y0..Y2，单格宽 10.0)
    elif 40.0 <= x_pos <= 275.0 and (193.0 <= y_pos <= 202.0 or 125.0 <= y_pos <= 135.0) and plain.startswith(('DC', 'X', 'Y', 'COM')):
        if plain.startswith('COM'):
            e.dxf.char_height = 2.0
            e.dxf.insert = (x_pos - 0.2, y_pos - 0.8, 0.0)
        else:
            e.dxf.char_height = 2.25
            e.dxf.insert = (x_pos + 0.6, y_pos - 0.6, 0.0)

    # 14. 按钮说明 set up / left shift (h_id 3327, 3328)
    elif h_id == '3327':
        if lang == 'es':
            cur_t = r'{\fArial|b1|i0|c0|p49;Ajuste}'
        e.dxf.char_height = 1.9
        e.dxf.insert = (222.5, 150.7, 0.0)
    elif h_id == '3328':
        if lang == 'es':
            cur_t = r'{\fArial|b1|i0|c0|p49;Desplazar izq.}'
        e.dxf.char_height = 1.9
        e.dxf.insert = (236.5, 150.7, 0.0)

    # 15. 上排竖向端子功能文字 (X1 ~ X27: y > 205, 向下生长 -Y)
    elif 65.0 <= x_pos <= 266.0 and y_pos > 205.0:
        e.dxf.char_height = 1.42 if lang == 'es' else 1.52
        e.dxf.insert = (x_pos, 268.5, 0.0)

    # 16. 下排其余竖向端子功能文字 (x=60..228, y=100..124)
    elif 60.0 <= x_pos <= 228.0 and 100.0 <= y_pos < 124.0:
        if 200.0 <= x_pos <= 206.0:
            if lang == 'en':
                cur_t = r'{\fArial|b1|i0|c0|p49;Emergency stop\Pdisplay}'
            else:
                cur_t = r'{\fArial|b1|i0|c0|p49;Display parada\Pde emergencia}'
            e.dxf.char_height = 1.48
            e.dxf.insert = (201.5, 113.5, 0.0)
        else:
            e.dxf.char_height = 1.58
            e.dxf.insert = (x_pos, 113.5, 0.0)

    # 15. 底部接触器线圈 A2 标注与底部小字
    elif plain == 'A2':
        e.dxf.char_height = 1.75
    elif 140.0 <= x_pos <= 260.0 and y_pos < 55.0:
        e.dxf.char_height = 1.85

    return cur_t


def calibrate_zh_geometry(e, h_id: str, t: str) -> str:
    """精确校准中文版 (ZH) 所有表格文字与竖排端子文字，消除字号过大、压横线及跨列碰撞。"""
    plain = strip_mtext_plain(t)
    x_pos, y_pos = e.dxf.insert[0], e.dxf.insert[1]

    # 1. 参数表表头 (名称 / 参数功能 / 参数范围及含义 / 默认值, y=263.2..273.2)
    # 原字高 5.0 导致「参数范围及含义」冲过 x=506 竖线撞上「默认值」
    if 371.0 <= x_pos <= 531.0 and 265.0 <= y_pos <= 275.0:
        e.dxf.char_height = 3.0
        if x_pos < 390.0:
            e.dxf.insert = (375.0, 269.5, 0.0)
        elif x_pos < 450.0:
            e.dxf.insert = (409.0, 269.5, 0.0)
        elif x_pos < 505.0:
            e.dxf.insert = (459.0, 269.5, 0.0)
        else:
            e.dxf.insert = (509.0, 269.5, 0.0)

    # 2. 参数表 Name 列 (P00 ~ P06)
    elif 371.0 <= x_pos <= 385.0 and 180.0 <= y_pos <= 265.0 and plain.startswith('P0'):
        e.dxf.char_height = 4.6
        e.dxf.insert = (373.5, y_pos - 1.3, 0.0)

    # 3. 参数表 Value 列 (0 / 00 / 0000)
    elif 505.0 <= x_pos <= 520.0 and 180.0 <= y_pos <= 265.0 and plain in ('0', '00', '0000'):
        e.dxf.char_height = 4.4
        e.dxf.insert = (508.8, y_pos - 1.3, 0.0)

    # 4. 参数表 Function 列 (x=391.0..456.0)
    elif 390.0 <= x_pos <= 445.0 and 180.0 <= y_pos <= 264.0:
        if h_id == '269C':
            # P01 长说明折为两行并下移居中，避免贴上横线 y=251.2
            t = r'{\fSimSun|b1|i0|c134|p2;\C256;门未关好按选层按钮\P当前指示灯亮起提示}'
            e.dxf.char_height = 1.85
            e.dxf.insert = (393.0, 248.8, 0.0)
        elif h_id in ('269B', '269A', '27B1', '2BB9'):
            # P00, P02, P03, P04 功能名：字高从 3.5 缩至 2.45，右移至 x=393.0 并下移居中
            e.dxf.char_height = 2.45
            e.dxf.insert = (393.0, y_pos - 1.4, 0.0)
        elif h_id in ('2BBA', '2D40'):
            # P05 急停信号\、P06 上下限位\
            e.dxf.char_height = 2.45
            e.dxf.insert = (393.0, y_pos - 1.0, 0.0)
        elif h_id in ('2BD3', '2BD7', '2D41', '2D42'):
            # 常开 / 常闭
            e.dxf.char_height = 1.95
            e.dxf.insert = (415.0, y_pos - 0.4, 0.0)
        elif h_id in ('2BD8', '2D43'):
            # 选择
            e.dxf.char_height = 2.45
            e.dxf.insert = (427.0, y_pos - 1.0, 0.0)

    # 5. 参数表 Range 列 (x=456.0..506.0)
    elif 455.0 <= x_pos <= 475.0 and 180.0 <= y_pos <= 264.0:
        t = (t.replace('/No flashing', '')
              .replace('/flicker', '')
              .replace('/No prompt', '')
              .replace('/prompt', '')
              .replace('/Do not set', ''))
        e.dxf.char_height = 2.15
        e.dxf.insert = (458.0, y_pos - 1.2, 0.0)

    # 6. 故障表代码列 E-00 ~ E-08
    elif 350.0 <= x_pos <= 365.0 and 75.0 <= y_pos <= 175.0 and 'E-0' in plain:
        e.dxf.char_height = 3.4
        e.dxf.insert = (353.8, y_pos - 0.9, 0.0)

    # 7. 故障表标题与描述列 (x=275.3..352.3)
    elif 274.0 <= x_pos <= 330.0 and 75.0 <= y_pos <= 195.0:
        if y_pos > 175.0:
            # 当前楼层位置 / 故障报警表
            e.dxf.char_height = 2.9
            e.dxf.insert = (x_pos + 1.0, y_pos - 1.2, 0.0)
        else:
            # 急停(X22)闭合\断开 等各行：原字高 4.0 顶破上横线，缩至 2.45 并下移居中
            e.dxf.char_height = 2.45
            e.dxf.insert = (277.0, y_pos - 1.6, 0.0)

    # 8. 参数调试说明框 (x=371.0..521.0, y=42.0..122.0)
    elif 370.0 <= x_pos <= 520.0 and 42.0 <= y_pos <= 125.0:
        if y_pos > 115.0:
            # 标题「参数调试说明」：原字高 5.0 贴上下横线，缩至 3.1
            e.dxf.char_height = 3.1
            e.dxf.insert = (424.0, 118.8, 0.0)
        else:
            # 移除 26EC 内联的 \H0.6x; 倍率，避免 ezdxf 行距失真下坠撞上第 5 条
            t = t.replace(r'\H0.6x;', '')
            y_map = {
                '26E7': 108.5,
                '26EE': 98.5,
                '26E8': 88.5,
                '26EC': 78.8,
                '26ED': 58.8,
            }
            e.dxf.char_height = 1.95
            e.dxf.insert = (373.0, y_map.get(h_id, y_pos - 1.2), 0.0)

    # 9. 上下排端子格编号 (DC+, DC-, X1..X27, COM1, Y11..Y35, COM2, Y0..Y2)
    elif 40.0 <= x_pos <= 275.0 and (193.0 <= y_pos <= 202.0 or 125.0 <= y_pos <= 135.0):
        if plain.startswith(('DC', 'X', 'Y', 'COM')):
            e.dxf.char_height = 2.0 if plain.startswith('COM') else 2.25
            e.dxf.insert = (x_pos + (0.0 if plain.startswith('COM') else 0.5), y_pos - 0.6, 0.0)

    # 10. 上排竖向中文端子说明 (y > 205)：字高缩至 1.62 并上提起点，避免底部「入」字触碰 + 号上横线
    elif 45.0 <= x_pos <= 266.0 and y_pos > 205.0:
        e.dxf.char_height = 1.62
        if x_pos < 65.0:
            e.dxf.insert = (x_pos, 242.0, 0.0)
        elif y_pos > 245.0:
            e.dxf.insert = (x_pos, 260.0, 0.0)
        else:
            e.dxf.insert = (x_pos, max(y_pos + 3.0, 238.0), 0.0)

    # 11. 下排竖向中文端子说明 (y=95..124)：字高缩至 1.62，避免接触器列触碰底部 A2 圆圈
    elif 45.0 <= x_pos <= 266.0 and 95.0 <= y_pos < 124.0:
        e.dxf.char_height = 1.62
        e.dxf.insert = (x_pos, min(y_pos, 111.0), 0.0)

    # 12. 十进制显示板 (x=154.0, y=51.5)：原字高 5.0 过大，缩至 3.2
    elif '十进制显示板' in plain:
        e.dxf.char_height = 3.2
        e.dxf.insert = (156.0, 50.5, 0.0)
    elif plain == 'A2':
        e.dxf.char_height = 1.75

    return t


def fix_dxf_and_render_publications():
    """修复三语 DXF（EN / ES / ZH-EN）并直接同源渲染 PDF / SVG / PNG。"""
    print('==> [1/4] 修复三语 DXF（EN / ES / ZH-EN）并同源渲染 PDF / SVG / PNG...')
    cad_src = REF / 'EC500_CAD提取_20261021'
    dxf_sources = {
        'en': ('三菱控制图_英语版.dxf', 'ATS-FSZ6_Wiring_EN.dxf', 'ATS-FSZ6_Wiring_EN', 'ATS-FSZ6_Wiring_Diagram_EN.png'),
        'es': ('三菱控制图_西语版.dxf', 'ATS-FSZ6_Wiring_ES.dxf', 'ATS-FSZ6_Wiring_ES', 'ATS-FSZ6_Wiring_Diagram_ES.png'),
        'zh': ('三菱控制图_ASCII.dxf', 'ATS-FSZ6_Wiring_ZH-EN.dxf', 'ATS-FSZ6_Wiring_ZH', 'ATS-FSZ6_Wiring_Diagram_ZH.png'),
    }

    for d in (CAD, IMG):
        for old_f in list(d.glob('ATS-FSZ6_*')) + list(d.glob('ATS-EC500_*.dxf')) + list(d.glob('*原厂*')) + list(d.glob('*三菱*')):
            if old_f.exists():
                old_f.unlink()

    doc_en_ref, _ = recover.readfile(cad_src / '三菱控制图_英语版.dxf')
    en_only_handles = set()
    for e in doc_en_ref.modelspace():
        if e.dxftype() in ('TEXT', 'MTEXT'):
            t = e.dxf.text if e.dxftype() == 'TEXT' else e.text
            plain = strip_mtext_plain(t)
            if not CJK_RE.search(t) and not re.match(r'^(DC[+-]|X\d+|Y\d+|COM\d|E-\d+|P0\d|\d+|A[12]|\+|-|↑|↓|━)$', plain):
                en_only_handles.add(e.dxf.handle.upper())

    for lang, (src_name, dxf_out_name, pub_stem, png_out_name) in dxf_sources.items():
        doc, _ = recover.readfile(cad_src / src_name)
        msp = doc.modelspace()

        for layer_name in ('FRAME', 'NOTE', 'ZH', 'EN_REF'):
            if layer_name in doc.layers:
                for e in list(msp):
                    if e.dxf.layer == layer_name:
                        msp.delete_entity(e)

        doc.layers.add('FRAME', color=7)
        doc.layers.add('NOTE', color=7)
        if lang == 'zh':
            doc.layers.add('ZH', color=7)
            en_ref_layer = doc.layers.add('EN_REF', color=7)
            en_ref_layer.off()

        for e in msp:
            if e.dxftype() in ('TEXT', 'MTEXT'):
                h_id = e.dxf.handle.upper()
                if h_id in OVERLAP_HANDLES_TO_HIDE_ALL or (lang in ('en', 'es') and h_id in OVERLAP_HANDLES_TO_HIDE_EN_ES):
                    e.dxf.invisible = 1
                    continue

                t = e.dxf.text if e.dxftype() == 'TEXT' else e.text
                if h_id == '1D88':
                    t = t.replace(r'\H1.4x;', '').replace(r'\H0.71429x;', '')
                if 'Door Lock N Building' in t:
                    t = t.replace('Door Lock N Building', 'Door Lock Signal Input')
                if 'Cerradura de puerta piso N' in t:
                    t = t.replace('Cerradura de puerta piso N', 'Entrada cerradura de puerta')
                if r'门\P锁\PN\P楼' in t or '门锁楼' in t:
                    t = t.replace(r'门\P锁\PN\P楼', r'门\P锁\P信\P号\P输\P入').replace('门锁楼', '门锁输入')

                if lang == 'zh':
                    if CJK_RE.search(t) and e.dxf.layer == '0':
                        e.dxf.layer = 'ZH'
                    elif h_id in en_only_handles and e.dxf.layer == '0':
                        e.dxf.layer = 'EN_REF'
                        e.dxf.invisible = 1

                if lang in ('en', 'es') and not CJK_RE.search(t):
                    t = (t.replace(r'\fSimHei', r'\fArial')
                          .replace(r'\fSimSun', r'\fArial')
                          .replace('|c134|', '|c0|'))
                    t = calibrate_en_es_geometry(e, lang, h_id, t)
                elif lang == 'zh' and e.dxf.get('invisible', 0) == 0:
                    t = calibrate_zh_geometry(e, h_id, t)

                if e.dxftype() == 'TEXT':
                    e.dxf.text = t
                else:
                    e.text = t

        x_left, x_right = 25.0, 538.0

        # 页眉（y > 294.0 净空区）
        msp.add_line((x_left, 294.0), (x_right, 294.0), dxfattribs={'layer': 'FRAME'})
        ent = msp.add_mtext(COMPANY_HEADER, dxfattribs={'layer': 'FRAME', 'char_height': 2.8, 'width': 320.0})
        ent.set_location((x_left, 315.0))
        ent = msp.add_mtext(FSZ6_DOC_TITLE[lang], dxfattribs={'layer': 'FRAME', 'char_height': 2.8, 'width': 210.0, 'attachment_point': 3})
        ent.set_location((x_right, 315.0))
        ent = msp.add_mtext(FSZ6_ATS_TITLE[lang], dxfattribs={'layer': 'FRAME', 'char_height': 4.0, 'width': 480.0})
        ent.set_location((x_left, 304.5))

        # 页脚（y < -58.0 净空区）
        msp.add_line((x_left, -58.0), (x_right, -58.0), dxfattribs={'layer': 'FRAME'})
        ent = msp.add_mtext(ADDRESS, dxfattribs={'layer': 'FRAME', 'char_height': 2.3, 'width': 500.0})
        ent.set_location((x_left, -61.0))
        ent = msp.add_mtext(CONTACT, dxfattribs={'layer': 'FRAME', 'char_height': 2.3, 'width': 500.0})
        ent.set_location((x_left, -66.5))
        ent = msp.add_mtext(DOMAINS[lang], dxfattribs={'layer': 'FRAME', 'char_height': 2.3, 'width': 500.0})
        ent.set_location((x_left, -72.0))
        ent = msp.add_mtext(FSZ6_NOTE_LINE[lang], dxfattribs={'layer': 'NOTE', 'char_height': 2.1, 'width': 500.0})
        ent.set_location((x_left, -77.5))

        for target_dir in (CAD, DELIVERY_CAD):
            doc.saveas(target_dir / dxf_out_name)
        print(f'   已生成 DXF: {dxf_out_name}')

        ext = bbox.extents(msp, fast=False)
        w, h = ext.size[0], ext.size[1]
        size_in = (16.0, 16.0 * (h / w))

        pdf_out = CAD / f'{pub_stem}.pdf'
        svg_out = CAD / f'{pub_stem}.svg'
        png_out = IMG / png_out_name

        ezdxf_mpl.qsave(msp, pdf_out, bg='#FFFFFF', dpi=200, size_inches=size_in)
        ezdxf_mpl.qsave(msp, svg_out, bg='#FFFFFF', dpi=200, size_inches=size_in)
        ezdxf_mpl.qsave(msp, png_out, bg='#FFFFFF', dpi=200, size_inches=size_in)

        shutil.copyfile(pdf_out, DELIVERY_CAD / pdf_out.name)
        shutil.copyfile(svg_out, DELIVERY_CAD / svg_out.name)
        shutil.copyfile(png_out, DELIVERY_IMG / png_out.name)
        print(f'   已同源渲染: {pdf_out.name}, {svg_out.name}, {png_out.name}')


def fix_ec500_images():
    """生成全英文规范命名的 EC500 四张图片（EN / ES / ZH / EN_with_Card）。"""
    print('==> [2/4] 生成全英文命名的 EC500 接线图（含中文图数字校准与名片合成图重生成）...')
    src_raw = REF / 'EC500_原中文接线图_截图02.png'
    im_a = Image.open(src_raw).convert('RGBA')
    draw_a = ImageDraw.Draw(im_a)
    draw_a.rectangle([353, 591, 385, 612], fill=(255, 255, 255, 255))
    fix_button_number_row(im_a)
    fix_door_number_row(im_a)

    draw_a = ImageDraw.Draw(im_a)
    draw_a.rectangle([760, 329, 995, 356], fill=(255, 255, 255, 255))
    draw_a.text((877, 342), 'ATS INTERNATIONAL TRADING · 2026', font=get_font(10), fill='#000000', anchor='mm')

    framed_a = compose_frame(im_a, 'zh')
    zh_clean_name = 'ATS-EC500_Wiring_Diagram_ZH.png'
    for d in (IMG, DELIVERY_IMG):
        framed_a.save(d / zh_clean_name, 'PNG')
    print(f'   已生成: {zh_clean_name}')

    # 用最新渲染的 EN 成图重新合成带电子名片图
    en_png = IMG / 'ATS-EC500_Wiring_Diagram_EN.png'
    card_path = HERE.parent / '10_对外交付' / '电子名片_Cooper_202604' / '02_输出交付' / 'Cooper_Card_A_1050x600.png'
    card_clean_name = 'ATS-EC500_Wiring_Diagram_EN_with_Card.png'
    if en_png.exists() and card_path.exists():
        diag = Image.open(en_png).convert('RGBA')
        card = Image.open(card_path).convert('RGBA')
        w, h = diag.size
        target_w = int(w * 0.50)
        target_h = int(card.height * target_w / card.width)
        card_small = card.resize((target_w, target_h), Image.LANCZOS)
        pad = 12
        canvas = Image.new('RGBA', (w, h + target_h + pad * 2), (255, 255, 255, 255))
        canvas.paste(diag, (0, 0))
        canvas.paste(card_small, ((w - target_w) // 2, h + pad))
        canvas.save(IMG / card_clean_name, 'PNG')

    for clean_name in ('ATS-EC500_Wiring_Diagram_EN.png', 'ATS-EC500_Wiring_Diagram_ES.png', card_clean_name):
        src_f = IMG / clean_name
        if src_f.exists():
            shutil.copyfile(src_f, DELIVERY_IMG / clean_name)
            print(f'   已同步: {clean_name}')


def create_standard_pdf(images: list[Path], out_path: Path, title: str):
    """使用标准 A4 横向画幅（842 x 595 pt）合成无畸变、无跳跃的标准 PDF。"""
    PAGE_W, PAGE_H = 842.0, 595.0
    doc = fitz.open()

    for img_path in images:
        img_doc = fitz.open(str(img_path))
        img_rect = img_doc[0].rect
        pdf_bytes = img_doc.convert_to_pdf()
        img_doc.close()

        src_page = fitz.open('pdf', pdf_bytes)
        page = doc.new_page(width=PAGE_W, height=PAGE_H)

        margin = 18.0
        avail_w = PAGE_W - margin * 2
        avail_h = PAGE_H - margin * 2

        scale = min(avail_w / img_rect.width, avail_h / img_rect.height)
        fit_w = img_rect.width * scale
        fit_h = img_rect.height * scale
        target_rect = fitz.Rect(
            (PAGE_W - fit_w) / 2,
            (PAGE_H - fit_h) / 2,
            (PAGE_W + fit_w) / 2,
            (PAGE_H + fit_h) / 2,
        )

        page.show_pdf_page(target_rect, src_page, 0)
        src_page.close()

    doc.set_metadata({
        'title': title,
        'author': COMPANY_EN,
        'creator': 'ATS Engineering',
        'producer': 'PyMuPDF',
    })
    doc.save(out_path)
    doc.close()


def fix_pdfs():
    """生成标准 A4 横向合并 PDF。"""
    print('==> [3/4] 生成标准 A4 横向合订 PDF（7 页全量图集，842x595 pt）...')
    ec500_imgs = [
        DELIVERY_IMG / 'ATS-EC500_Wiring_Diagram_EN.png',
        DELIVERY_IMG / 'ATS-EC500_Wiring_Diagram_ES.png',
        DELIVERY_IMG / 'ATS-EC500_Wiring_Diagram_ZH.png',
        DELIVERY_IMG / 'ATS-EC500_Wiring_Diagram_EN_with_Card.png',
    ]
    fsz6_imgs = [
        DELIVERY_IMG / 'ATS-FSZ6_Wiring_Diagram_EN.png',
        DELIVERY_IMG / 'ATS-FSZ6_Wiring_Diagram_ES.png',
        DELIVERY_IMG / 'ATS-FSZ6_Wiring_Diagram_ZH.png',
    ]

    main_pdf_name = 'ATS-EC500_FSZ6_Wiring_Images_20261030.pdf'
    create_standard_pdf(ec500_imgs + fsz6_imgs, PDF / main_pdf_name, 'ATS-EC500 & ATS-FSZ6 Wiring Diagrams (EN / ES / ZH)')
    shutil.copyfile(PDF / main_pdf_name, DELIVERY_PDF / main_pdf_name)
    print(f'   已生成对客合订 PDF: {main_pdf_name} (7 pages, A4 landscape)')

    create_standard_pdf(ec500_imgs, PDF / 'ATS-EC500_Wiring_Manual_20261030.pdf', 'ATS-EC500 Wiring Diagrams')
    create_standard_pdf(fsz6_imgs, PDF / 'ATS-FSZ6_Wiring_Diagrams_20261030.pdf', 'ATS-FSZ6 Wiring Diagrams')


def pack_zip():
    """压制专供 Fabián 的 17 件纯净交付 ZIP。"""
    print('==> [4/4] 压制专供 Fabián 的 17 件纯净交付 ZIP...')
    zip_path = PKG / 'ATS-EC500_FSZ6_Wiring_Delivery_20261030.zip'
    if zip_path.exists():
        zip_path.unlink()

    count = 0
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(DELIVERY_DIR):
            for file in sorted(files):
                abs_f = Path(root) / file
                rel_f = abs_f.relative_to(DELIVERY_DIR)
                zf.write(abs_f, str(rel_f))
                count += 1
    print(f'   已生成: {zip_path.name} (共 {count} 件文件, {zip_path.stat().st_size // 1024} KB)')


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    prepare_clean_dirs()
    fix_dxf_and_render_publications()
    fix_ec500_images()
    fix_pdfs()
    pack_zip()


if __name__ == '__main__':
    main()
