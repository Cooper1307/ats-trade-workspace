# -*- coding: utf-8 -*-
"""生成「批量上品表」· 叉车钢制轮辋 10 寸 / 采集草稿 13247139

产出：批量上品_叉车轮辋10寸OTR_20261103.xlsx
  01_填报卡     人读：字段 / 填报值 / 现值 / 置信度 / 状态
  02_批量导入   机读：一行一商品，一列一字段（对齐后台发布页顺序）
  03_图片清单   图位 / 内容 / 目标文件名 / 规格 / 状态
  04_待核清单   阻塞项与责任人

用法：python build_batch_excel.py
"""
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

sys.stdout.reconfigure(encoding="utf-8")

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "批量上品_叉车轮辋10寸OTR_20261103.xlsx")

NAVY = PatternFill("solid", fgColor="1F3866")
GREY = PatternFill("solid", fgColor="F2F2F2")
RED = PatternFill("solid", fgColor="FDE9E9")
YEL = PatternFill("solid", fgColor="FFF7E0")
GRN = PatternFill("solid", fgColor="EAF5EA")
THIN = Border(*[Side(style="thin", color="D9D9D9")] * 4)
HDR_FONT = Font(color="FFFFFF", bold=True, size=10)
TITLE = Font(bold=True, size=13, color="1F3866")
NOTE = Font(italic=True, size=9, color="A6262D")

TITLE_EN = ("Steel Forklift Rim 10 Inch 5.00-10 6.5-10 Wheel for Electric Forklift "
            "Pallet Truck Material Handling Spare Parts")
KW = ("forklift rim 10 inch steel wheel\n5.00-10 steel rim forklift\n"
      "6.5-10 rim pallet truck wheel\nforklift wheel rim replacement part\n"
      "solid tire steel rim warehouse truck\nmaterial handling wheel rim 10 inch\n"
      "forklift spare wheel rim steel hub\n10 inch rim for pneumatic tire forklift")

# (字段, 填报值, 现值, 置信度, 状态, 备注)
ROWS = [
    ("商品标题", TITLE_EN, "HUA MEI Factory Custom Forklift Rims 10 Inches OTR 5.00-10 & 6.5-10 Steel Wheels New 4 Piece Set Industrial Use Warehouse Hotels", "A", "可填", "112/128 字符；已删厂名 HUA MEI、4 Piece Set、OTR"),
    ("商品关键词", KW, "ball bearing forklift rims / warehouse industrial steel wheels / new condition OTR rims", "A", "可填", "273/384 字符；原稿 83 字符且 OTR 错配"),
    ("类目", "物料搬运 >> 运输 >> 物料搬运设备部件", "同（未改）", "A", "可填", "与定招主题叶子类目一致，不要动"),
    ("品牌", "ATS", "（空）", "B", "可填", "—"),
    ("型号", "ATS-RIM10-50010 / ATS-RIM10-65010", "（空）", "B", "可填", "两个规格各一型号"),
    ("原产地", "China", "China", "A", "可填", "保留"),
    ("省份", "Shandong", "Shandong", "A", "可填", "采集自山东供应商；实际发货仓不同则改"),
    ("状态 Condition", "New", "New", "A", "可填", "保留"),
    ("保修期", "Not Applicable", "1 Year", "A", "可填", "用户 2026-11-03 定：无政策依据一律写无质保"),
    ("适用行业", "Cold Storage / Garment Shops / Hotels / Logistics / Warehouse / Manufacturing Plant / Machinery Repair Shops", "Cold Storage / Garment Shops / Hotels / Logistics / Warehouse", "B", "可填", "补 2 项"),
    ("轮圈材质", "Steel", "Steel", "A", "可填", "保留"),
    ("轴承属性", "（删除，待确认含轴承后再填）", "Ball Bearing", "D", "待核", "轮辋本体通常无轴承"),
    ("展示厅地点", "（清空）", "3270618", "A", "可填", "数字串误填，必须清空"),
    ("重量（千克）", "8", "8", "D", "待实测", "若 1 件=4 只，8kg 严重低报"),
    ("载荷能力（规格）", "1000 kg", "1000 kg", "B", "可填", "详情须写明「单只额定」"),
    ("材质（规格）", "Steel", "（空）", "B", "可填", "类目必填规格项"),
    ("物料搬运设备配件类型", "[后台枚举现查，选最接近 Rim / Wheel 的项]", "（空）", "B", "可填", "不臆造枚举名"),
    ("销售方式", "按件卖 / Piece", "按件卖 / Piece", "A", "待裁定", "先定「1 件=1 只还是 1 套 4 只」"),
    ("MOQ", "50", "50", "A", "待裁定", "按定招主题 minOrdQty 要求调整"),
    ("阶梯价 1", "[待底价]", "50–99 件 US$42", "D", "待核", "采集默认值，不得对外引用"),
    ("阶梯价 2", "[待底价]", "100–199 件 US$41", "D", "待核", "同上"),
    ("阶梯价 3", "[待底价]", "≥200 件 US$40", "D", "待核", "同上"),
    ("发货期（天）", "[待供应商排期，须 ≤30]", "（空）", "D", "待核", "定招与交易品的共同卡点"),
    ("每件毛重 kg", "[待实测]", "（空）", "D", "待实测", "带包装称"),
    ("每件长 cm", "[待实测]", "（空）", "D", "待实测", "含包装外廓"),
    ("每件宽 cm", "[待实测]", "（空）", "D", "待实测", "同上"),
    ("每件高 cm", "[待实测]", "（空）", "D", "待实测", "同上"),
    ("箱规", "[待装箱单]", "（空）", "D", "待核", "只/箱 + 外箱三边 + 外箱毛重"),
    ("物流属性", "普货", "普货", "A", "可填", "保留"),
    ("物流提供方式", "[运费模板 / 买卖双方协商物流]", "（空）", "B", "待核", "四项齐后才可选模板"),
    ("美国 HS 编码", "[后台候选，8431.20 项下细分]", "未选", "B", "待核", "平台不支持自由输入"),
    ("商品卖点", "[见方案 §九，5 条共 521 字符]", "（空）", "A", "可填", "已过门禁"),
    ("公司介绍", "[见方案 §十，1,619 字符]", "1,680 字符（不锈钢模板）", "A", "可填", "整段替换"),
    ("FAQ", "[见方案 §十一，8 条]", "5 条（不锈钢模板）", "A", "可填", "整段替换"),
    ("产品证书", "[有真实证书才关联]", "未关联", "D", "待核", "无证则不关联，放弃定招金标"),
    ("主图", "[M1–M6，见图片清单]", "0 张", "A", "待生成", "不得用定招主题原图"),
    ("详情图", "[D1–D5，见图片清单]", "0 张", "A", "待生成", "—"),
]

# 批量导入：列顺序对齐后台发布页
COLS = [
    ("商品标题", TITLE_EN),
    ("商品关键词", KW.replace("\n", " | ")),
    ("类目", "物料搬运 >> 运输 >> 物料搬运设备部件"),
    ("品牌", "ATS"),
    ("型号1", "ATS-RIM10-50010"),
    ("型号2", "ATS-RIM10-65010"),
    ("原产地", "China"),
    ("省份", "Shandong"),
    ("Condition", "New"),
    ("保修期", "Not Applicable"),
    ("适用行业", "Cold Storage; Garment Shops; Hotels; Logistics; Warehouse; Manufacturing Plant; Machinery Repair Shops"),
    ("轮圈材质", "Steel"),
    ("载荷能力", "1000 kg"),
    ("材质(规格)", "Steel"),
    ("配件类型", "[后台枚举现查]"),
    ("售卖单位", "Piece"),
    ("MOQ", 50),
    ("阶梯价1_USD", "[待底价]"),
    ("阶梯价2_USD", "[待底价]"),
    ("阶梯价3_USD", "[待底价]"),
    ("发货期_天", "[待核<=30]"),
    ("毛重_kg", "[待实测]"),
    ("长_cm", "[待实测]"),
    ("宽_cm", "[待实测]"),
    ("高_cm", "[待实测]"),
    ("箱规", "[待装箱单]"),
    ("物流属性", "普货"),
    ("美国HS", "[待选]"),
    ("主图文件名", "M1_rim_white_2000.jpg; M2_rim_45deg_2000.jpg; M3_rim_bolthole_2000.jpg; M4_rim_weld_2000.jpg; M5_rim_two_sizes_2000.jpg; M6_rim_packing_2000.jpg"),
    ("详情图文件名", "D1_spec_2000x1500.png; D2_dimension_2000x1500.png; D3_detail_2000x1500.png; D4_scene_2000x1500.jpg; D5_packing_2000x1500.jpg"),
    ("定招主题", "13936248"),
    ("采集ID", "13247139"),
]

IMG = [
    ("M1", "轮辋正面白底全图", "M1_rim_white_2000.jpg", "2000×2000 1:1 纯白", "待拍", "定招首图判定项，必须是同结构轮辋本体"),
    ("M2", "45° 侧视白底", "M2_rim_45deg_2000.jpg", "2000×2000 1:1 纯白", "待拍", "露出轮辋深度与安装面"),
    ("M3", "螺栓孔与安装面特写", "M3_rim_bolthole_2000.jpg", "2000×2000 1:1 纯白", "待拍", "配合尺寸图用"),
    ("M4", "焊缝与涂装特写", "M4_rim_weld_2000.jpg", "2000×2000 1:1 纯白", "待拍", "—"),
    ("M5", "两规格同框", "M5_rim_two_sizes_2000.jpg", "2000×2000 1:1 纯白", "待拍", "5.00-10 vs 6.50-10，不标字"),
    ("M6", "包装状态", "M6_rim_packing_2000.jpg", "2000×2000 1:1 纯白", "待拍", "单只 + 整托"),
    ("D1", "参数图 Specifications", "D1_spec_2000x1500.png", "2000×1500", "待实测后排版", "原生矢量文本，禁烤字进图"),
    ("D2", "尺寸图 Dimensions", "D2_dimension_2000x1500.png", "2000×1500", "待实测", "数值未实测不得出图"),
    ("D3", "细节三宫格", "D3_detail_2000x1500.png", "2000×1500", "待拍", "焊缝 / 涂装 / 气门嘴孔"),
    ("D4", "场景图（装车）", "D4_scene_2000x1500.jpg", "2000×1500", "待拍", "不得出现他人车标与铭牌"),
    ("D5", "包装与装箱", "D5_packing_2000x1500.jpg", "2000×1500", "待拍", "单只→整箱→整托"),
]

TODO = [
    ("1", "1 件 = 1 只 还是 1 套 4 只", "标题 / 卖点 / 价格 / 箱规 / 毛重全部挂在这条", "供应商书面"),
    ("2", "单只净重 + 带包装毛重", "物流四要素 → 交易品资格", "台秤照片"),
    ("3", "单只长宽高（含包装）", "物流三边、运费模板", "卷尺照片"),
    ("4", "是否含轴承、轴承型号", "品名、属性、载荷口径", "供应商书面或实物照"),
    ("5", "5.00-10 与 6.5-10 是一个 SKU 还是两个", "规格与阶梯价结构", "供应商书面"),
    ("6", "钢圈牌号与表面处理（喷漆/镀锌）", "材质属性、卖点", "图纸或供应商"),
    ("7", "适配机型吨位（1.5t/2t/3t）", "适用行业、关键词", "供应商适配表"),
    ("8", "含税出厂价三档", "定价", "报价单"),
    ("9", "CE / 2006/42/EC 等任一证书", "定招产品证书条件", "证书扫描件 + 持证人"),
    ("10", "实际生产交期（天，≤30）", "定招 + 交易品共同卡点", "生产排期"),
    ("11", "美国 HS 候选", "美国 HS 编码", "后台候选列表"),
    ("12", "实际发货仓是否山东", "省份、发货仓", "供应商确认"),
]


def style_header(ws, row, ncol, widths):
    for i in range(1, ncol + 1):
        c = ws.cell(row, i)
        c.fill, c.font, c.border = NAVY, HDR_FONT, THIN
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]


wb = Workbook()

# ---------- 01 填报卡 ----------
ws = wb.active
ws.title = "01_填报卡"
ws["A1"] = "批量上品填报卡 · 叉车钢制轮辋 10 寸 OTR"
ws["A1"].font = TITLE
ws["A2"] = ("采集草稿 enrollProductId=13247139 ｜ 定招主题 13936248 ｜ 快照 2026-11-03 17:41 ｜ "
            "「待核/待实测」的格子一律不得猜填")
ws["A2"].font = NOTE
hdr = ["#", "字段", "填报值（照抄）", "现值（采集稿）", "置信度", "状态", "备注"]
for i, h in enumerate(hdr, 1):
    ws.cell(4, i, h)
style_header(ws, 4, len(hdr), [5, 20, 46, 46, 8, 10, 44])

r = 5
for idx, (f, new, old, conf, st, note) in enumerate(ROWS, 1):
    vals = [idx, f, new, old, conf, st, note]
    for i, v in enumerate(vals, 1):
        c = ws.cell(r, i, v)
        c.border = THIN
        c.alignment = Alignment(vertical="top", wrap_text=True)
    fill = GRN if st == "可填" else (YEL if st in ("待核", "待实测", "待生成") else RED)
    for i in range(1, len(hdr) + 1):
        ws.cell(r, i).fill = fill
    r += 1
ws.freeze_panes = "A5"

# ---------- 02 批量导入 ----------
ws2 = wb.create_sheet("02_批量导入")
ws2["A1"] = "批量导入行（一行一商品，列顺序按后台发布页字段顺序；实际导入仍须对齐平台模板表头）"
ws2["A1"].font = NOTE
for i, (k, _) in enumerate(COLS, 1):
    ws2.cell(3, i, k)
style_header(ws2, 3, len(COLS), [46] + [18] * (len(COLS) - 2) + [16])
for i, (_, v) in enumerate(COLS, 1):
    c = ws2.cell(4, i, v)
    c.border = THIN
    c.alignment = Alignment(vertical="top", wrap_text=True)
ws2.freeze_panes = "B4"

# ---------- 03 图片清单 ----------
ws3 = wb.create_sheet("03_图片清单")
ws3["A1"] = "图位清单（交 AccioWork）｜主图必须 1:1 纯白无字；详情图原生矢量文本"
ws3["A1"].font = NOTE
h3 = ["位", "内容", "目标文件名", "规格", "状态", "备注"]
for i, h in enumerate(h3, 1):
    ws3.cell(3, i, h)
style_header(ws3, 3, len(h3), [6, 26, 34, 20, 14, 46])
r = 4
for row in IMG:
    for i, v in enumerate(row, 1):
        c = ws3.cell(r, i, v)
        c.border = THIN
        c.alignment = Alignment(vertical="top", wrap_text=True)
    ws3.cell(r, 5).fill = YEL
    r += 1

# ---------- 04 待核清单 ----------
ws4 = wb.create_sheet("04_待核清单")
ws4["A1"] = "阻塞项（拿不到就不填，别猜）"
ws4["A1"].font = NOTE
h4 = ["#", "待核项", "影响", "谁来给"]
for i, h in enumerate(h4, 1):
    ws4.cell(3, i, h)
style_header(ws4, 3, len(h4), [5, 40, 44, 22])
r = 4
for row in TODO:
    for i, v in enumerate(row, 1):
        c = ws4.cell(r, i, v)
        c.border = THIN
        c.alignment = Alignment(vertical="top", wrap_text=True)
        c.fill = RED
    r += 1

wb.save(OUT)
print("SAVED", OUT)
print("size", os.path.getsize(OUT), "bytes")
print("sheets", wb.sheetnames)
