# -*- coding: utf-8 -*-
"""
按买家实际收款口径填写《中领发票模板.xls》（2026-10-24 用户裁定：参考错版本，以实收为准）
票面范围：包裹 2 —— 三菱扶梯铝合金梯级 J619001A201B ×2（中领国际物流出库 · FedEx）
单价/总价按旧版 PI 实际收款 $95.00 × 2 = $190.00（R1 的 $268.25×2 未采用，未向买家收）；
双板包裹走 4PX（已另单申报 USD 133.50），不列入本发票；$490 运费为两包合并一口价，不拆分、不申报。
"""
import os
import struct

import olefile
import xlrd
import xlwt
from xlutils.copy import copy as xl_copy
from xlwt import Alignment, Borders, Font, Pattern, Protection, XFStyle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '中领发票模板.xls')
DST = os.path.join(ROOT, '05_单据', 'Ascender', '03_出运执行件', '中领发票_CO01-R1_包裹2_三菱梯级_20261024.xls')


def parse_font_names(path):
    """从 BIFF Workbook 流按 codepage 正确解析字体名（xlrd 对 CJK 字体名解码有损）"""
    stream = olefile.OleFileIO(path).openstream('Workbook').read()
    i, n = 0, len(stream)
    biff_ver, codepage, raw_fonts = None, None, []
    while i + 4 <= n:
        rec, ln = struct.unpack('<HH', stream[i:i + 4])
        body = stream[i + 4:i + 4 + ln]
        if rec == 0x0809 and biff_ver is None:
            biff_ver = struct.unpack('<H', body[:2])[0]
        elif rec == 0x0042:
            codepage = struct.unpack('<H', body[:2])[0]
        elif rec == 0x0031:
            if biff_ver is not None and biff_ver >= 0x0600:
                cch, flags = struct.unpack('<H', body[14:16])[0], body[16]
                raw = body[17:17 + cch]
            else:
                cch, flags = body[14], body[15]
                raw = body[16:16 + cch]
            raw_fonts.append((raw, flags))
        i += 4 + ln
    enc = 'gbk' if codepage in (936, 950) else 'gbk'
    names = []
    for raw, flags in raw_fonts:
        names.append(raw.decode(enc, errors='replace') if flags & 0x01
                     else raw.decode('utf-16-le', errors='replace'))
    return names


rb = xlrd.open_workbook(SRC, formatting_info=True)
rs = rb.sheet_by_name('商业发票')
xfs, fonts, fmt_map = rb.xf_list, rb.font_list, rb.format_map
FONT_NAMES = parse_font_names(SRC)

_BORDER_COLOUR = {0: 'black', 8: 'black'}  # 64=automatic 用 xlwt 默认值


def build_style(xfi):
    """按源单元格 XF 逐一复刻 xlwt 样式（字体/边框/对齐/填充/保护/数字格式）"""
    xf = xfs[xfi]
    f = fonts[xf.font_index]
    st = XFStyle()

    fo = Font()
    fo.name = f.name if f.name == 'Arial' else '宋体'  # 模板仅 Arial/宋体两种字体（BIFF 字体名 GBK 字节 8b5b534f=宋体）
    fo.height = f.height
    fo.bold = bool(f.bold)
    fo.italic = bool(f.italic)
    fo.struck_out = bool(f.struck_out)
    fo.colour_index = f.colour_index
    fo.escapement = f.escapement
    fo.family = f.family
    fo.charset = f.character_set
    fo.outline = bool(f.outline)
    fo.shadow = bool(f.shadow)
    fo.underline = {1: Font.UNDERLINE_SINGLE, 2: Font.UNDERLINE_DOUBLE,
                    33: Font.UNDERLINE_SINGLE_ACC, 34: Font.UNDERLINE_DOUBLE_ACC}.get(
        f.underline_type, Font.UNDERLINE_NONE)
    st.font = fo

    bd = xf.border
    bo = Borders()
    bo.top = bd.top_line_style
    bo.bottom = bd.bottom_line_style
    bo.left = bd.left_line_style
    bo.right = bd.right_line_style
    bo.diag = bd.diag_line_style
    bo.need_diag1 = bool(bd.diag_down)
    bo.need_diag2 = bool(bd.diag_up)
    for attr, idx in (('top_colour', bd.top_colour_index), ('bottom_colour', bd.bottom_colour_index),
                      ('left_colour', bd.left_colour_index), ('right_colour', bd.right_colour_index),
                      ('diag_colour', bd.diag_colour_index)):
        if idx in _BORDER_COLOUR:
            setattr(bo, attr, _BORDER_COLOUR[idx])
    st.borders = bo          # XFStyle 属性是 borders（复数）；写成 border 会被 Python 当普通属性吞掉 → 边框全丢

    a = xf.alignment
    al = Alignment()
    al.horz = a.hor_align
    al.vert = a.vert_align
    al.wrap = bool(a.text_wrapped)
    al.inde = a.indent_level
    al.rota = a.rotation
    al.shri = bool(a.shrink_to_fit)
    al.dire = a.text_direction
    st.alignment = al

    bg = xf.background
    pa = Pattern()
    pa.pattern = bg.fill_pattern
    if bg.fill_pattern != 0:
        if bg.pattern_colour_index in _BORDER_COLOUR:
            pa.pattern_fore_colour = _BORDER_COLOUR[bg.pattern_colour_index]
        if bg.background_colour_index in _BORDER_COLOUR:
            pa.pattern_back_colour = _BORDER_COLOUR[bg.background_colour_index]
    st.pattern = pa

    pr = xf.protection
    po = Protection()
    po.locked = bool(pr.cell_locked)
    po.hidden = bool(pr.formula_hidden)
    st.protection = po

    fm = fmt_map.get(xf.format_key)
    st.num_format_str = fm.format_str if fm else 'General'
    return st


wb = xl_copy(rb)
ws = wb.get_sheet(0)


def put(r, c, value):
    """写入并保留该单元格原有样式（r/c 为 0-based）"""
    ws.write(r, c, value, build_style(rs.cell_xf_index(r, c)))


# ===== 寄件人（PI R1 抬头口径）=====
put(2, 1, 'ATS INTERNATIONAL TRADING\n武汉艾特斯进出口贸易有限公司')
put(3, 1, 'Room 2, 9th Floor, Building 5, Block B, Residential and Commercial Project (Shimao Shili Xinghe), '
          '27 Zuoling Avenue, Donghu New Technology Development Zone, Wuhan, Hubei, China')
put(4, 1, 'Cooper Chen')
put(5, 1, '+86 152 8265 1307')

# ===== 收件人（PI R1 买方块逐字口径）=====
put(2, 7, 'ASCENDER INGENIERIA & ELEVADORES SAS')
put(3, 7, 'CR 13 15 A 05, Barranquilla, Atlántico, Colombia')
put(3, 11, '080001')
put(4, 7, 'FABIAN ALBERTO MERCADO TERAN (Fabian Mercado)\nNIT 901318254-9 / C.C. 1051819150')
put(5, 7, '+57 323 2898631 / +57 302 2503578')

# ===== 明细行（第 8 行）：三菱扶梯铝合金梯级 =====
put(7, 1, '8431.31')                                                    # HS（PI 表头口径 for reference）
put(7, 2, '自动扶梯铝合金梯级')                                          # 中文品名
put(7, 3, 'Mitsubishi Escalator Die-Cast Aluminum Steps (1000mm Width)')  # 英文品名（PI 原文）
put(7, 4, '铝合金 Aluminum Alloy')                                       # 材质
put(7, 5, '自动扶梯配件 Escalator Part')                                  # 用途
put(7, 6, '三菱 Mitsubishi')                                             # 品牌
put(7, 7, 'J619001A201B / J619001A201')                                  # 型号（PI Part/Drawing No.）
put(7, 9, 'https://www.alibaba.com/product-detail/Escalator-Step-1000mm-Die-Cast-Aluminum_1601978760758.html')  # 产品销售链接
put(7, 10, 2)                                                            # Qty (PCS)
put(7, 11, 95.00)                                                        # Unit Value (USD) —— 买家实收口径
put(7, 12, 190.00)                                                       # Total value (USD) —— 2 × 95.00

# ===== 总计：保留模板公式 M8+M9+…+M13（Excel/WPS 打开自动重算）=====
try:
    put(13, 12, xlwt.ExcelFormula.Formula('M8+M9+M10+M11+M12+M13'))
except Exception:
    put(13, 12, xlwt.ExcelFormula.Formula('SUM(M8:M13)'))

# ===== 签发日期 =====
put(14, 0, 'Date of Issue日期：24 Oct 2026')

# ===== 清空模板占位序号 A9:A13（保留边框，仅置空）=====
for r in range(8, 13):
    put(r, 0, None)

# ===== 第 8 行加高：容纳英文品名与产品链接换行 =====
ws.row(7).height = 1950

os.makedirs(os.path.dirname(DST), exist_ok=True)
try:
    wb.save(DST)
    print('saved:', DST)
except PermissionError:
    alt = DST.replace('.xls', '_边框修正版.xls')
    wb.save(alt)
    print('saved (原文件被占用，另存):', alt)
print('parsed font names:', FONT_NAMES)
