#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ATS-EC500 双语接线图 + 说明书 + 联系方式 合订 PDF 生成器

输入：10_对外交付/ATS-EC500_FSZ6_Wiring_Diagram_20261029/04_图片交付/ 下两张成图（EN / ES）
输出：同项目 05_PDF交付/ATS-EC500_Wiring_Manual_EN-ES.pdf

版式沿用同品牌既有规格书体例（Arial 字体 / ATS 抬头 / 文档号 / SHEET n OF m / 页脚联系方式）。
正文全部可检索（reportlab 文本流绘制，不烤成图片）。
"""
from __future__ import annotations

import os
import sys

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

# ------------------------------------------------------------------ 路径
HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.normpath(os.path.join(HERE, '..'))
PROJECT_DIR = os.path.join(WS, '10_对外交付', 'ATS-EC500_FSZ6_Wiring_Diagram_20261029')
SRC_DIR = os.path.join(PROJECT_DIR, '04_图片交付')
OUT_DIR = os.path.join(PROJECT_DIR, '05_PDF交付')
EN_PNG = os.path.join(SRC_DIR, 'ATS-EC500_Wiring_Diagram_EN.png')
ES_PNG = os.path.join(SRC_DIR, 'ATS-EC500_Wiring_Diagram_ES.png')
PDF_NAME = 'ATS-EC500_Wiring_Manual_EN-ES.pdf'

# ------------------------------------------------------------------ 品牌与文档信息
BRAND = 'ATS INTERNATIONAL TRADING'
WEB = 'www.atstrading.cn'
PERSON = 'Cooper Chen'
PHONE = '+86 152 8265 1307'
EMAIL = 'cooper.c@atstrading.cn'
DOC_CODE = 'ATS-EC500'
DOC_DATE = '2026-10-22'
DOC_TITLE_EN = '5-Stop Intelligent Elevator Controller'
DOC_TITLE_ES = 'Controlador inteligente de ascensor de 5 paradas'
CONFIDENTIAL = ('PROPRIETARY & CONFIDENTIAL. The information contained in this document is the property of '
                'ATS INTERNATIONAL TRADING and may not be reproduced without written consent.')

NAVY = colors.HexColor('#003399')
INK = colors.HexColor('#1A1A1A')
GREY = colors.HexColor('#6B6B6B')
RULE = colors.HexColor('#9AA3AD')
BAND = colors.HexColor('#EEF2F6')
RED = colors.HexColor('#B3261E')

# ------------------------------------------------------------------ 字体
def register_fonts() -> None:
    pairs = [('ATS', r'C:\Windows\Fonts\arial.ttf'),
             ('ATS-Bold', r'C:\Windows\Fonts\arialbd.ttf'),
             ('ATS-Italic', r'C:\Windows\Fonts\ariali.ttf')]
    for name, path in pairs:
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont(name, path))
        else:
            raise SystemExit('缺少字体: %s' % path)


F, FB, FI = 'ATS', 'ATS-Bold', 'ATS-Italic'


# ------------------------------------------------------------------ 文本工具
def wrap(c: canvas.Canvas, text: str, font: str, size: float, max_w: float) -> list[str]:
    """按宽度折行（支持 \n 硬换行）。"""
    out: list[str] = []
    for para in text.split('\n'):
        words = para.split(' ')
        line = ''
        for w in words:
            trial = (line + ' ' + w).strip()
            if c.stringWidth(trial, font, size) <= max_w or not line:
                line = trial
            else:
                out.append(line)
                line = w
        out.append(line)
    return out


def para(c: canvas.Canvas, x: float, y: float, text: str, font: str, size: float,
         max_w: float, leading: float, color=INK) -> float:
    c.setFont(font, size)
    c.setFillColor(color)
    for ln in wrap(c, text, font, size, max_w):
        c.drawString(x, y, ln)
        y -= leading
    return y


# ------------------------------------------------------------------ 页框
MARGIN = 26


def page_frame(c: canvas.Canvas, w: float, h: float, sheet: int, total: int,
               section: str) -> None:
    """顶部标题条 + 底部页脚（含联系方式）。section 需短，避免与抬头相撞。"""
    # 顶条
    c.setFillColor(NAVY)
    c.rect(0, h - 26, w, 26, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(FB, 9.5)
    c.drawString(MARGIN, h - 17.5, BRAND)
    c.setFont(F, 8.5)
    c.drawRightString(w - MARGIN, h - 17.5, '%s   SHEET %d OF %d' % (section, sheet, total))
    # 页脚第一行
    c.setStrokeColor(RULE)
    c.setLineWidth(0.6)
    c.line(MARGIN, 30, w - MARGIN, 30)
    c.setFillColor(INK)
    c.setFont(FB, 7.6)
    c.drawString(MARGIN, 20, '%s / Rev. A / %s' % (DOC_CODE, DOC_DATE))
    c.setFont(F, 7.6)
    c.drawCentredString(w / 2, 20, '%s  |  %s  |  %s' % (PERSON, PHONE, EMAIL))
    c.setFont(FB, 7.6)
    c.drawRightString(w - MARGIN, 20, WEB)
    # 页脚第二行
    c.setFillColor(GREY)
    c.setFont(FB, 6.8)
    c.drawString(MARGIN, 11, BRAND)
    c.setFont(FI, 6.2)
    c.drawRightString(w - MARGIN, 11, 'PROPRIETARY & CONFIDENTIAL — property of ATS INTERNATIONAL TRADING')


def bare_footer(c: canvas.Canvas, w: float, h: float) -> None:
    """封面用页脚（无顶条）。"""
    c.setStrokeColor(RULE)
    c.setLineWidth(0.6)
    c.line(MARGIN, 30, w - MARGIN, 30)
    c.setFillColor(INK)
    c.setFont(FB, 7.6)
    c.drawString(MARGIN, 20, '%s / Rev. A / %s' % (DOC_CODE, DOC_DATE))
    c.setFont(F, 7.6)
    c.drawCentredString(w / 2, 20, '%s  |  %s  |  %s' % (PERSON, PHONE, EMAIL))
    c.setFont(FB, 7.6)
    c.drawRightString(w - MARGIN, 20, WEB)
    c.setFillColor(GREY)
    c.setFont(FB, 6.8)
    c.drawString(MARGIN, 11, BRAND)
    c.setFont(FI, 6.2)
    c.drawRightString(w - MARGIN, 11, 'PROPRIETARY & CONFIDENTIAL — property of ATS INTERNATIONAL TRADING')


def h1(c: canvas.Canvas, x: float, y: float, text: str, size: float = 13) -> float:
    c.setFillColor(NAVY)
    c.setFont(FB, size)
    c.drawString(x, y, text)
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.9)
    c.line(x, y - 4.5, x + c.stringWidth(text, FB, size), y - 4.5)
    return y - size - 8


# ------------------------------------------------------------------ 表格
def table(c: canvas.Canvas, x: float, y: float, col_w: list[float], header: list[str],
          rows: list[list[str]], size: float = 7.4, leading: float = 9.2,
          row_pad: float = 3.0) -> float:
    """手绘表格：表头深色底 + 隔行浅底 + 细网格。返回表格底部 y。"""
    total_w = sum(col_w)
    # 表头
    c.setFillColor(NAVY)
    c.rect(x, y - 13, total_w, 13, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(FB, size)
    cx = x
    for i, htxt in enumerate(header):
        c.drawString(cx + 3, y - 9.6, htxt)
        cx += col_w[i]
    y -= 13
    # 数据行
    for r, row in enumerate(rows):
        cells = []
        hmax = size
        for i, cell in enumerate(row):
            lines = wrap(c, cell, F, size, col_w[i] - 6)
            cells.append(lines)
            hmax = max(hmax, len(lines) * leading)
        rh = hmax + row_pad
        if r % 2 == 1:
            c.setFillColor(BAND)
            c.rect(x, y - rh, total_w, rh, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont(F, size)
        cx = x
        for i, lines in enumerate(cells):
            ty = y - size
            for ln in lines:
                c.drawString(cx + 3, ty, ln)
                ty -= leading
            cx += col_w[i]
        c.setStrokeColor(RULE)
        c.setLineWidth(0.35)
        c.line(x, y - rh, x + total_w, y - rh)
        y -= rh
    # 竖线
    c.setStrokeColor(RULE)
    c.setLineWidth(0.35)
    c.line(x, y, x, y)  # 占位，避免空矩形告警
    return y


# ------------------------------------------------------------------ 内容数据
TERM_ROWS: list[list[str]] = [
    ['INPUTS / ENTRADAS', '', ''],
    ['XCM', '0 V common for the inputs', 'Común 0 V de las entradas'],
    ['X0', 'E-STOP [NO] — emergency stop, normally open; also the jog input (see note 1)',
     'PARADA [NA] — parada de emergencia, normalmente abierta; también entrada de marcha por puntos (véase la nota 1)'],
    ['X1–X5', 'Level (floor) sensors, NPN NO', 'Sensores de nivel (piso), NPN NA'],
    ['X6', 'Upward slowdown (deceleration stage)', 'Desaceleración en subida'],
    ['X7, X10–X13', 'Call buttons (landing and car call)', 'Botones de llamada (rellano y cabina)'],
    ['X14', 'Downward slowdown (deceleration stage)', 'Desaceleración en bajada'],
    ['X15', 'Door interlock (door-lock safety circuit)', 'Enclavamiento de puerta (circuito de seguridad)'],
    ['X16', 'Upper final limit switch, NC', 'Final de carrera superior, NC'],
    ['X17', 'Door-close button', 'Botón de cierre de puerta'],
    ['X20', 'Light curtain (door-reversal signal)', 'Cortina de luz (señal de inversión de puerta)'],
    ['X21', 'Stop input, normally closed (NC)', 'Entrada de parada, normalmente cerrada (NC)'],
    ['X22', 'Inspection mode — UP', 'Modo de inspección — SUBIR'],
    ['X23', 'Inspection mode — DOWN', 'Modo de inspección — BAJAR'],
    ['X24', 'Lower final limit switch, NC', 'Final de carrera inferior, NC'],
    ['X25', 'Automatic emergency-stop retention', 'Retención de parada de emergencia automática'],
    ['X26', '2 s stop / run function', 'Función de parada / marcha de 2 s'],
    ['X27', '10 s delayed automatic door close; with X17 it gives a 3 s quick door close',
     'Cierre automático retardado 10 s; con X17, cierre rápido en 3 s'],
    ['OUTPUTS / SALIDAS', '', ''],
    ['Y0 / Y1', 'Upward direction — SLOW and FAST speed outputs', 'Dirección de subida — salidas de velocidad BAJA y ALTA'],
    ['Y2 / Y3', 'Downward direction — SLOW and FAST speed outputs', 'Dirección de bajada — salidas de velocidad BAJA y ALTA'],
    ['Y4', 'Upward arrow indicator', 'Indicador de flecha hacia arriba'],
    ['Y5', 'Downward arrow indicator', 'Indicador de flecha hacia abajo'],
    ['Y6', 'Emergency-stop lamp', 'Lámpara indicadora de parada de emergencia'],
    ['Y7, Y10–Y13', 'Call-button floor lamps (floors 1–5)', 'Luces indicadoras de piso (pisos 1–5)'],
    ['Y14–Y17, Y20', 'Door-open command, floors 1–5 (P1–P5)', 'Comando de apertura de puerta, pisos 1–5 (P1–P5)'],
    ['Y21', 'Door-close command (single close relay)', 'Comando de cierre de puerta (relé único de cierre)'],
    ['Y22', 'Door-open indicator lamp', 'Indicador de puerta abierta'],
    ['Y23', 'Floor display 1/A', 'Salida de display 1/A'],
    ['Y24', 'Floor display 2/B', 'Salida de display 2/B'],
    ['Y25', 'Floor display 3/C', 'Salida de display 3/C'],
    ['Y26', 'Common run-status output', 'Salida común de marcha'],
    ['Y27', 'Arrival gong and car light', 'Gong de llegada y luz de cabina'],
    ['CM0–CM5', 'Common terminals of each output group', 'Comunes de cada grupo de salidas'],
    ['POWER / ALIMENTACIÓN', '', ''],
    ['+24V / 0V', '24 V DC control supply and 0 V common', 'Alimentación 24 V CC y común 0 V'],
    ['V+ / V-', 'DC power bus terminals', 'Terminales del bus de CC'],
    ['PE', 'Protective earth', 'Tierra de protección'],
    ['L / N', 'AC mains input', 'Entrada de red de CA'],
]

SAFETY_EN = [
    'EMERGENCY-STOP JUMPER (CRITICAL). Before power-up, check the emergency-stop chain. '
    'If there is no NC emergency-stop button, fit a jumper between XCM and X21. '
    'For jog (point-to-point travelling) operation, bridge XCM to X0.',
    'X0 is a normally-open (NO) emergency-stop input and X21 is a normally-closed (NC) stop input. '
    'Wire only the type that matches the safety circuit of the lift.',
    'X20 light-curtain input: when the beam is broken the controller reopens the door automatically. '
    'Never defeat or bypass the light curtain.',
    'X15 door interlock must be wired so that traction is inhibited while the door is not locked. '
    'Wire X17 (door-close button) as shown on the diagram.',
    'Floor indication is decimal by default and BCD can be selected; confirm the display format '
    'with ATS before commissioning.',
    'Call-button and floor-lamp numbering on the board is 1 – (blank) – 2 – 3 – 4 – 5. '
    'The door-open command positions (P1–P5) read the same way. '
    'The blank position is the internal position marked INTERNAL (common terminal CM2), '
    'not a floor call.',
    'Control supply: 24 V DC at the +24V and 0V terminals; XCM is the 0 V common for the inputs. '
    'Connect protective earth to PE and the AC mains supply to L / N as shown on the wiring diagram.',
]

SAFETY_ES = [
    'PUENTE DE PARADA DE EMERGENCIA (CRÍTICO). Antes de energizar, revise la cadena de parada de '
    'emergencia. Si no hay botonera NC, instale un puente entre XCM y X21. '
    'Para marcha por puntos, puentee XCM con X0.',
    'X0 es una entrada de parada de emergencia normalmente abierta (NA) y X21 una entrada de parada '
    'normalmente cerrada (NC). Cablee solo el tipo que corresponda al circuito de seguridad.',
    'Entrada de cortina de luz X20: al romperse el haz el controlador reabre la puerta automáticamente. '
    'Nunca anule ni puentee la cortina de luz.',
    'El enclavamiento de puerta X15 debe cablearse de modo que la tracción quede inhibida mientras la '
    'puerta no esté enclavada. Cablee X17 (botón de cierre de puerta) como se indica en el esquema.',
    'La indicación de piso es decimal por defecto y puede seleccionarse BCD; confirme el formato del '
    'display con ATS antes de la puesta en marcha.',
    'La numeración de botones de llamada y luces de piso en la placa es 1 – (libre) – 2 – 3 – 4 – 5. '
    'Los puestos de comando de apertura de puerta (P1–P5) siguen la misma numeración. '
    'El puesto libre es la posición interna marcada INTERNO (terminal común CM2), no una llamada de piso.',
    'Alimentación de control: 24 V CC en los terminales +24V y 0V; XCM es el común 0 V de las entradas. '
    'Conecte la tierra de protección a PE y la red de CA a L / N según el esquema de conexiones.',
]

OVERVIEW_EN = [
    'ATS-EC500 is a compact 5-stop intelligent elevator controller for passenger elevators and '
    'home (villa) lifts. It integrates the lift control, the door-operator control and the '
    'safety-chain monitoring in one unit with complete pluggable screw-terminal blocks.',
    'The controller drives the traction machine through the up/down contactors. It handles the landing '
    'and car call buttons, the level sensing, the slowdown stages, the door lock and the door-reversal '
    'light curtain. It reports the floor position on the car display.',
    'Features: 5 stops; NPN NO level sensing; call buttons; up / down slowdown; door interlock and '
    'door-close button; light-curtain door reversal; NC stop and NO emergency-stop inputs; inspection '
    'mode; auto emergency-stop retention; 2 s stop / run function; 10 s delayed auto door close; decimal or BCD '
    'floor display; 24 V DC control supply.',
]

OVERVIEW_ES = [
    'ATS-EC500 es un controlador inteligente compacto de 5 paradas para ascensores de pasajeros y '
    'ascensores domésticos (villa). Integra el control del ascensor, el control del motor de puertas '
    'y la supervisión de la cadena de seguridad en un solo equipo con bornes de tornillo enchufables '
    'completos.',
    'El controlador acciona la máquina de tracción a través de los contactores de subida y bajada. '
    'Gestiona los botones de llamada de rellano y de cabina, el sensado de nivel y los puntos de '
    'desaceleración (slowdown). Gestiona el enclavamiento de puerta y la cortina de luz con inversión '
    'de apertura. Informa la posición de piso en el display de cabina.',
    'Características: 5 paradas; sensado de nivel NPN NA; botones de llamada; desaceleración de '
    'subida y bajada; enclavamiento de puerta y botón de cierre; cortina de luz con inversión de '
    'puerta; entrada de parada NC y de emergencia NA; modo de inspección; retención de parada de '
    'emergencia automática; función de parada / marcha de 2 s; cierre automático retardado 10 s; '
    'display de piso decimal o BCD; alimentación de control 24 V CC.',
]

CHECKLIST = [
    ['Verify the emergency-stop jumper (XCM / X21) as required',
     'Verificar el puente de parada de emergencia (XCM / X21) según corresponda'],
    ['Check the light curtain and the door interlock operation',
     'Comprobar el funcionamiento de la cortina de luz y del enclavamiento de puerta'],
    ['Confirm the level sensor polarity (NPN NO) at X1–X5',
     'Confirmar la polaridad de los sensores de nivel (NPN NA) en X1–X5'],
    ['Set the floor display to decimal or BCD before commissioning',
     'Seleccionar el display decimal o BCD antes de la puesta en marcha'],
    ['Verify the call-button and lamp numbering 1 – (blank) – 2 – 3 – 4 – 5',
     'Verificar la numeración de botones y luces 1 – (libre) – 2 – 3 – 4 – 5'],
    ['Check the door-open (Y14–Y17, Y20) and door-close (Y21) commands',
     'Comprobar los comandos de apertura (Y14–Y17, Y20) y cierre (Y21) de puerta'],
    ['Check the upper and lower final limits (X16 / X24)',
     'Comprobar los finales de carrera superior e inferior (X16 / X24)'],
    ['Verify inspection mode UP / DOWN (X22 / X23)',
     'Verificar el modo de inspección SUBIR / BAJAR (X22 / X23)'],
    ['Release traction and brake only after the safety chain is closed',
     'Libere la tracción y el freno solo con la cadena de seguridad cerrada'],
]

SPEC_ROWS = [
    ['Model / Modelo', 'ATS-EC500'],
    ['Type / Tipo', '5-stop intelligent elevator controller / Controlador inteligente de 5 paradas'],
    ['Application / Aplicación', 'Passenger elevators, home (villa) lifts / Ascensores de pasajeros, ascensores domésticos (villa)'],
    ['Supply voltage and motor type / Tensión de alimentación y tipo de motor',
     'Confirm with ATS before ordering / Confirme con ATS antes de pedir'],
    ['Control supply / Alimentación de control', '24 V DC / 24 V CC'],
    ['Level sensing / Sensado de nivel', 'NPN NO sensors (X1–X5) / Sensores NPN NA (X1–X5)'],
    ['Floor display / Display de piso', 'Decimal (default) or BCD / Decimal (por defecto) o BCD'],
    ['Terminals / Bornes', 'Pluggable screw terminals, complete / Bornes de tornillo enchufables, completos'],
    ['Documents / Documentos', 'EN + ES wiring diagram and manual (this document) / Esquema y manual EN + ES (este documento)'],
]


# ------------------------------------------------------------------ 页面构建
def build(pdf_path: str) -> int:
    register_fonts()
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    c = canvas.Canvas(pdf_path, pagesize=A4)
    c.setTitle('%s %s / %s' % (DOC_CODE, DOC_TITLE_EN, DOC_TITLE_ES))
    c.setAuthor(BRAND)
    c.setSubject('Wiring diagram and installation manual (EN / ES)')
    PW, PH = A4
    LW, LH = landscape(A4)
    TOTAL = 8

    def new_page(size):
        c.setPageSize(size)
        c.setFillColor(colors.white)
        c.rect(0, 0, size[0], size[1], stroke=0, fill=1)

    # ---------------------------------------------------------- p1 封面
    new_page((PW, PH))
    c.setFillColor(NAVY)
    c.rect(0, PH - 210, PW, 210, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont(FB, 26)
    c.drawString(MARGIN, PH - 74, BRAND)
    c.setFont(F, 11)
    c.setFillColor(colors.HexColor('#BBD3E8'))
    c.drawString(MARGIN, PH - 96, 'Custom Engineering & Machinery Division  ·  Wuhan, China')
    c.setFont(FB, 34)
    c.setFillColor(colors.white)
    c.drawString(MARGIN, PH - 146, DOC_CODE)
    c.setFont(FB, 17)
    c.drawString(MARGIN, PH - 180, DOC_TITLE_EN)
    c.setFont(F, 14)
    c.setFillColor(colors.HexColor('#D6E3F0'))
    c.drawString(MARGIN, PH - 202, DOC_TITLE_ES)
    y = PH - 250
    c.setFillColor(INK)
    c.setFont(FB, 12)
    c.drawString(MARGIN, y, 'Wiring diagram & installation manual')
    c.setFont(F, 12)
    c.setFillColor(GREY)
    c.drawString(MARGIN, y - 20, 'Esquema de conexiones y manual de instalación')
    y -= 70
    rows = [['Document / Documento', 'ATS-EC500 Wiring Manual EN-ES'],
            ['Doc. code / Código', '%s / %s' % (DOC_CODE, DOC_DATE)],
            ['Languages / Idiomas', 'English / Español'],
            ['Pages / Páginas', '8 (including 2 full-page diagrams / incluye 2 esquemas a página completa)']]
    table(c, MARGIN, y, [150, PW - 2 * MARGIN - 150], ['Item / Concepto', 'Value / Valor'], rows, size=9, leading=11.5)
    y -= 150
    c.setFillColor(NAVY)
    c.setFont(FB, 11)
    c.drawString(MARGIN, y, 'CONTACT / CONTACTO')
    y -= 18
    for line in [BRAND, 'Website / Sitio web:  %s' % WEB,
                 'Sales contact / Contacto comercial:  %s' % PERSON,
                 'WhatsApp / Mobile:  %s      E-mail:  %s' % (PHONE, EMAIL)]:
        c.setFillColor(INK)
        c.setFont(FB if line == BRAND else F, 9.5)
        c.drawString(MARGIN, y, line)
        y -= 14
    bare_footer(c, PW, PH)
    # 封面下半留白处补范围说明
    y = 150
    c.setFillColor(NAVY)
    c.setFont(FB, 10.5)
    c.drawString(MARGIN, y, 'Scope of this document / Alcance de este documento')
    y -= 15
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.8)
    c.line(MARGIN, y, MARGIN + 250, y)
    y -= 16
    y = para(c, MARGIN, y,
             'This document contains the full wiring diagram of the ATS-EC500 in English and Spanish, '
             'the terminal function tables, the safety and commissioning notes and the ATS contact '
             'details. Keep it with the controller for the whole life of the lift.',
             F, 8.8, PW - 2 * MARGIN, 12.4)
    y -= 4
    para(c, MARGIN, y,
         'Este documento contiene el esquema de conexiones completo del ATS-EC500 en inglés y '
         'español, las tablas de terminales, las notas de seguridad y puesta en marcha y los datos '
         'de contacto de ATS. Consérvelo junto al controlador durante toda la vida del ascensor.',
         F, 8.8, PW - 2 * MARGIN, 12.4)
    c.showPage()

    # ---------------------------------------------------------- p2 目录
    new_page((PW, PH))
    page_frame(c, PW, PH, 2, TOTAL, 'CONTENTS')
    y = PH - 60
    y = h1(c, MARGIN, y, 'Contents / Contenido')
    toc = [
        ('1', 'Product overview / Resumen del producto', '3'),
        ('2', 'Wiring diagram (English) / Esquema de conexiones (inglés)', '4'),
        ('3', 'Wiring diagram (Spanish) / Esquema de conexiones (español)', '5'),
        ('4', 'Terminal tables / Tablas de terminales', '6'),
        ('5', 'Safety & commissioning notes / Notas de seguridad y puesta en marcha', '7'),
        ('6', 'Contact / Contacto', '8'),
    ]
    for no, title, pg in toc:
        c.setFillColor(NAVY)
        c.setFont(FB, 10)
        c.drawString(MARGIN + 4, y, no)
        c.setFillColor(INK)
        c.setFont(F, 10)
        c.drawString(MARGIN + 24, y, title)
        c.setFillColor(GREY)
        c.setFont(F, 10)
        c.drawRightString(PW - MARGIN, y, pg)
        c.setStrokeColor(colors.HexColor('#DCE3E9'))
        c.setLineWidth(0.4)
        c.line(MARGIN, y - 6, PW - MARGIN, y - 6)
        y -= 22
    y -= 18
    y = h1(c, MARGIN, y, 'Technical data / Datos técnicos', 12)
    table(c, MARGIN, y, [150, PW - 2 * MARGIN - 150], ['Item / Concepto', 'Specification / Especificación'],
          SPEC_ROWS, size=8.6, leading=10.4)
    y -= 40
    c.setFillColor(NAVY)
    c.setFont(FB, 11)
    c.drawString(MARGIN, y, 'Document control / Control del documento')
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.8)
    c.line(MARGIN, y - 5, PW - MARGIN, y - 5)
    y -= 16
    table(c, MARGIN, y, [150, PW - 2 * MARGIN - 150], ['Field / Campo', 'Value / Valor'],
          [['Revision / Revisión', 'A — first issue / primera emisión'],
           ['Issued / Emitido', DOC_DATE],
           ['Document owner / Responsable', 'ATS INTERNATIONAL TRADING'],
           ['Technical contact / Contacto técnico', '%s — %s — %s' % (PERSON, PHONE, EMAIL)],
           ['Sheets / Láminas', '8 sheets: cover, contents, overview, EN diagram, ES diagram, '
                                'terminal tables, safety notes, contact / 8 hojas: portada, contenido, '
                                'resumen, esquema EN, esquema ES, tablas de terminales, notas de '
                                'seguridad, contacto'],
           ['Related drawings / Planos relacionados', 'Full-page wiring diagram in English (page 4) and in '
                                                     'Spanish (page 5) / Esquema de conexiones a página '
                                                     'completa en inglés (página 4) y en español (página 5)']],
          size=8.6, leading=10.4)
    c.showPage()

    # ---------------------------------------------------------- p3 产品概览
    new_page((PW, PH))
    page_frame(c, PW, PH, 3, TOTAL, 'PRODUCT OVERVIEW')
    y = PH - 60
    y = h1(c, MARGIN, y, '1. Product overview')
    col_w = (PW - 2 * MARGIN - 24) / 2
    y1 = y
    for t in OVERVIEW_EN:
        y1 = para(c, MARGIN, y1, t, F, 9.2, col_w, 13.2)
    y2 = y
    c.setFillColor(NAVY)
    c.setFont(FB, 13)
    c.drawString(MARGIN + col_w + 24, y2, '1. Resumen del producto')
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.9)
    c.line(MARGIN + col_w + 24, y2 - 4.5, MARGIN + col_w + 24 + c.stringWidth('1. Resumen del producto', FB, 13), y2 - 4.5)
    y2 -= 21
    for t in OVERVIEW_ES:
        y2 = para(c, MARGIN + col_w + 24, y2, t, F, 9.2, col_w, 13.2)
    c.setStrokeColor(RULE)
    c.setLineWidth(0.4)
    c.line(MARGIN + col_w + 12, y, MARGIN + col_w + 12, min(y1, y2) - 4)
    y = min(y1, y2) - 22
    c.setFillColor(BAND)
    c.rect(MARGIN, y - 46, PW - 2 * MARGIN, 46, stroke=0, fill=1)
    c.setFillColor(RED)
    c.setFont(FB, 9.4)
    c.drawString(MARGIN + 10, y - 17, 'CRITICAL — EMERGENCY-STOP JUMPER / CRÍTICO — PUENTE DE PARADA DE EMERGENCIA')
    c.setFillColor(INK)
    c.setFont(F, 8.6)
    c.drawString(MARGIN + 10, y - 31, 'No NC stop button: fit a jumper between XCM and X21.  /  Sin botonera NC: instale un puente entre XCM y X21.')
    c.setFont(FI, 8.2)
    c.drawString(MARGIN + 10, y - 42, 'For jog: bridge XCM to X0.  /  Para marcha por puntos: puentee XCM con X0.')
    c.showPage()

    # ---------------------------------------------------------- p4 / p5 接线图（横向）
    for idx, (png, lang, label) in enumerate([
            (EN_PNG, 'EN', '2. WIRING DIAGRAM — ENGLISH'),
            (ES_PNG, 'ES', '3. WIRING DIAGRAM — SPANISH')]):
        new_page((LW, LH))
        page_frame(c, LW, LH, 4 + idx, TOTAL, label)
        tmp = os.path.join(os.path.dirname(pdf_path), '_tmp_%s.png' % lang)
        im = PILImage.open(png).convert('RGBA')
        bg = PILImage.new('RGB', im.size, (255, 255, 255))
        bg.paste(im, (0, 0), im)
        bg.save(tmp, 'PNG')
        avail_w = LW - 2 * MARGIN
        avail_h = LH - 26 - 30 - 14
        scale = min(avail_w / im.width, avail_h / im.height)
        w, h = im.width * scale, im.height * scale
        c.drawImage(ImageReader(tmp), (LW - w) / 2, 40 + (avail_h - h) / 2, width=w, height=h)
        os.remove(tmp)
        c.showPage()

    # ---------------------------------------------------------- p6 端子表
    new_page((PW, PH))
    page_frame(c, PW, PH, 6, TOTAL, '4. TERMINAL TABLES')
    y = PH - 58
    y = h1(c, MARGIN, y, '4. Terminal tables / Tablas de terminales', 12)
    col_w = [78, (PW - 2 * MARGIN - 78) / 2, (PW - 2 * MARGIN - 78) / 2]
    y = table(c, MARGIN, y, col_w, ['Terminal / Borne', 'Function (English)', 'Función (Español)'],
              TERM_ROWS, size=7.8, leading=9.4, row_pad=3.0)
    y -= 20
    c.setFillColor(NAVY)
    c.setFont(FB, 10.5)
    c.drawString(MARGIN, y, 'Notes on the terminal tables / Notas sobre las tablas de terminales')
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.8)
    c.line(MARGIN, y - 5, PW - MARGIN, y - 5)
    y -= 18
    for t in [
        'CM0–CM5 are the common terminals of the corresponding output groups. The positions marked INTERNAL '
        'on the diagram are reserved for internal wiring and must not be used for external loads.',
        'A range such as X1–X5 or Y10–Y13 means several terminals that share the same function; wire each of '
        'them exactly as shown on the diagram.',
        'The positions X8 / X9, X18 / X19, Y8 / Y9 and Y18 / Y19 are not used.',
        'Supply voltage and motor type: confirm with ATS before ordering.',
        'The complete wiring diagram is given on page 4 (English) and page 5 (Spanish).']:
        y = para(c, MARGIN, y, t, F, 8.4, PW - 2 * MARGIN, 11.2)
        y -= 2
    for t in [
        'CM0–CM5 son los terminales comunes de los grupos de salidas correspondientes. Los puestos marcados '
        'INTERNO en el esquema están reservados para el cableado interno y no deben usarse para cargas externas.',
        'Un rango como X1–X5 o Y10–Y13 indica varios terminales con la misma función; cablee cada uno de ellos '
        'exactamente como se indica en el esquema.',
        'Los puestos X8 / X9, X18 / X19, Y8 / Y9 y Y18 / Y19 no se utilizan.',
        'Tensión de alimentación y tipo de motor: confirme con ATS antes de pedir.',
        'El esquema de conexiones completo se encuentra en la página 4 (inglés) y la página 5 (español).']:
        y = para(c, MARGIN, y, t, F, 8.4, PW - 2 * MARGIN, 11.2)
        y -= 2
    c.showPage()

    # ---------------------------------------------------------- p7 安全与调试
    new_page((PW, PH))
    page_frame(c, PW, PH, 7, TOTAL, '5. SAFETY & COMMISSIONING')
    y = PH - 58
    col_w = (PW - 2 * MARGIN - 24) / 2
    y = h1(c, MARGIN, y, '5. Safety & commissioning notes', 12)
    c.setFillColor(NAVY)
    c.setFont(FB, 12)
    c.drawString(MARGIN + col_w + 24, y + 21, '5. Notas de seguridad y puesta en marcha')
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.9)
    c.line(MARGIN + col_w + 24, y + 16.5,
           MARGIN + col_w + 24 + c.stringWidth('5. Notas de seguridad y puesta en marcha', FB, 12), y + 16.5)
    y1 = y - 6
    y2 = y - 6
    for i, t in enumerate(SAFETY_EN):
        c.setFillColor(NAVY)
        c.setFont(FB, 8.6)
        c.drawString(MARGIN, y1, '%d.' % (i + 1))
        y1 = para(c, MARGIN + 16, y1, t, F, 8.6, col_w - 16, 11.4)
        y1 -= 5
    for i, t in enumerate(SAFETY_ES):
        c.setFillColor(NAVY)
        c.setFont(FB, 8.6)
        c.drawString(MARGIN + col_w + 24, y2, '%d.' % (i + 1))
        y2 = para(c, MARGIN + col_w + 40, y2, t, F, 8.6, col_w - 16, 11.4)
        y2 -= 5
    c.setStrokeColor(RULE)
    c.setLineWidth(0.4)
    c.line(MARGIN + col_w + 12, y, MARGIN + col_w + 12, min(y1, y2) - 4)
    # 调试检查表
    y = min(y1, y2) - 26
    c.setFillColor(NAVY)
    c.setFont(FB, 11)
    c.drawString(MARGIN, y, 'Commissioning checklist / Lista de verificación de puesta en marcha')
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.8)
    c.line(MARGIN, y - 5, PW - MARGIN, y - 5)
    y -= 16
    cw = [(PW - 2 * MARGIN - 46) / 2, (PW - 2 * MARGIN - 46) / 2, 46]
    y = table(c, MARGIN, y, cw, ['Check (English)', 'Verificación (Español)', 'OK'],
              [[a, b, ''] for a, b in CHECKLIST], size=8.2, leading=10.0, row_pad=2.6)
    c.showPage()

    # ---------------------------------------------------------- p8 联系方式
    new_page((PW, PH))
    page_frame(c, PW, PH, 8, TOTAL, '6. CONTACT')
    y = PH - 80
    c.setFillColor(NAVY)
    c.setFont(FB, 24)
    c.drawString(MARGIN, y, '6. CONTACT / CONTACTO')
    c.setStrokeColor(NAVY)
    c.setLineWidth(1.2)
    c.line(MARGIN, y - 12, PW - MARGIN, y - 12)
    y -= 52
    c.setFont(FB, 12)
    c.setFillColor(INK)
    c.drawString(MARGIN, y, BRAND)
    y -= 20
    c.setFont(F, 10)
    for line in ['Website / Sitio web:  %s' % WEB,
                 'E-mail:  %s' % EMAIL,
                 'WhatsApp / Mobile:  %s' % PHONE,
                 'Sales contact / Contacto comercial:  %s' % PERSON]:
        c.drawString(MARGIN, y, line)
        y -= 16
    y -= 14
    c.setFont(FB, 11)
    c.setFillColor(NAVY)
    c.drawString(MARGIN, y, 'Spare parts and reorders / Repuestos y pedidos adicionales')
    y -= 18
    c.setFont(F, 9.4)
    c.setFillColor(INK)
    for line in ['Send the model and the required terminal configuration to the address above; '
                 'the configuration will be confirmed before shipment.',
                 'Indique el modelo y la configuración de bornes requerida; '
                 'se confirmará la configuración antes del embarque.']:
        c.drawString(MARGIN, y, line)
        y -= 13
    y -= 10
    c.setFillColor(BAND)
    c.rect(MARGIN, y - 66, PW - 2 * MARGIN, 66, stroke=0, fill=1)
    c.setFillColor(RED)
    c.setFont(FB, 9.6)
    c.drawString(MARGIN + 12, y - 18, 'SAFETY REMINDER / RECORDATORIO DE SEGURIDAD')
    c.setFillColor(INK)
    c.setFont(F, 8.8)
    c.drawString(MARGIN + 12, y - 34, 'Verify the emergency-stop jumper (XCM / X21) before power-up, and keep the light curtain and door interlock operative at all times.')
    c.drawString(MARGIN + 12, y - 46, 'Verifique el puente de parada (XCM / X21) antes de energizar y mantenga operativos la cortina de luz y el enclavamiento de puerta.')
    c.setFillColor(GREY)
    c.setFont(FI, 7.8)
    c.drawString(MARGIN + 12, y - 60, 'See pages 3–7 for the product overview, wiring diagrams, terminal tables and safety notes. / Véanse las páginas 3–7.')
    c.showPage()

    c.save()
    return TOTAL


def main() -> int:
    pdf_path = os.path.join(OUT_DIR, PDF_NAME)
    for p in (EN_PNG, ES_PNG):
        if not os.path.exists(p):
            print('缺少成图:', p)
            return 1
    n = build(pdf_path)
    print('生成:', pdf_path, '| %d 页 | %.1f KB' % (n, os.path.getsize(pdf_path) / 1024))
    return 0


if __name__ == '__main__':
    sys.exit(main())
