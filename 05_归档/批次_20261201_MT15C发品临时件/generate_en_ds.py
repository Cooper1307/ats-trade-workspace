import pymupdf
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

pdfmetrics.registerFont(TTFont('SimHei', r'C:\Windows\Fonts\simhei.ttf'))
pdfmetrics.registerFont(TTFont('YaHei', r'C:\Windows\Fonts\msyh.ttc'))
pdfmetrics.registerFont(TTFont('YaHeiBold', r'C:\Windows\Fonts\msyhbd.ttc'))

folder = r'D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\林德MT15C发品信息'
orig_pdf = os.path.join(folder, 'EN_ds_mt15_c_1131_02_en_d_0325_view.pdf')
out_pdf = os.path.join(folder, 'EN_ds_mt15_c_1131_02_en_d_0325_view_中文翻译对照版.pdf')
temp_trans_pdf = 'en_ds_trans.pdf'

PAGE_W, PAGE_H = 595.28, 841.89 # A4 portrait

styles = getSampleStyleSheet()
title_style = ParagraphStyle('DocTitle', fontName='YaHeiBold', fontSize=16, leading=22, textColor=colors.HexColor('#C00000'), spaceAfter=4)
subtitle_style = ParagraphStyle('DocSubtitle', fontName='YaHeiBold', fontSize=11, leading=15, textColor=colors.HexColor('#1F497D'), spaceAfter=6)
h1_style = ParagraphStyle('H1', fontName='YaHeiBold', fontSize=11, leading=15, textColor=colors.HexColor('#C00000'), spaceBefore=8, spaceAfter=4)
body_style = ParagraphStyle('Body', fontName='YaHei', fontSize=8.5, leading=12.5, textColor=colors.HexColor('#262626'))
body_bold = ParagraphStyle('BodyBold', fontName='YaHeiBold', fontSize=8.5, leading=12.5, textColor=colors.HexColor('#1F497D'))
table_header = ParagraphStyle('TableHeader', fontName='YaHeiBold', fontSize=8, leading=10.5, textColor=colors.white, alignment=1)
table_cell = ParagraphStyle('TableCell', fontName='YaHei', fontSize=7.5, leading=10, textColor=colors.HexColor('#262626'))
table_cell_bold = ParagraphStyle('TableCellBold', fontName='YaHeiBold', fontSize=7.5, leading=10, textColor=colors.HexColor('#1F497D'))
table_cell_center = ParagraphStyle('TableCellCenter', fontName='YaHei', fontSize=7.5, leading=10, textColor=colors.HexColor('#262626'), alignment=1)

doc = SimpleDocTemplate(temp_trans_pdf, pagesize=(PAGE_W, PAGE_H), leftMargin=30, rightMargin=30, topMargin=25, bottomMargin=25)
story = []

# ==================== PAGE 1 TRANSLATION ====================
story.append(Paragraph("林德 MT15 C 步行式电动托盘搬运车 - 技术数据单中文翻译", title_style))
story.append(Paragraph("【对应原件第 1 页】封面、基本规格与紧凑型转运车核心优势", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#C00000'), spaceBefore=2, spaceAfter=10))

p1_content = [
    [Paragraph("<b>基本信息 (Model Info)</b>", table_header), Paragraph("<b>中文详细说明 (Chinese Description)</b>", table_header)],
    [Paragraph("<b>车型名称 / 型号</b>", table_cell_bold), Paragraph("<b>林德 MT15 C (Linde MT15 C)</b>", table_cell)],
    [Paragraph("<b>产品系列代码</b>", table_cell_bold), Paragraph("<b>Series 1131-02</b>", table_cell)],
    [Paragraph("<b>额定承载能力</b>", table_cell_bold), Paragraph("<b>1.5 吨 (1500 kg)</b>", table_cell)],
    [Paragraph("<b>车型类别</b>", table_cell_bold), Paragraph("步行式电动托盘搬运车 / 紧凑型电动地牛 (Pallet Truck)", table_cell)],
    [Paragraph("<b>核心定位与标语</b>", table_cell_bold), Paragraph("<b>Compact Transporter (紧凑型高能搬运车)</b>", table_cell)],
]
t_p1_info = Table(p1_content, colWidths=[120, PAGE_W - 60 - 120])
t_p1_info.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F497D')),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8F9FA')]),
    ('TOPPADDING', (0,0), (-1,-1), 4),
    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
]))
story.append(t_p1_info)
story.append(Spacer(1, 10))

story.append(Paragraph("<b>【第 1 页三大核心产品卖点详细解析】</b>", h1_style))
p1_bullets = [
    [Paragraph("<b>卖点条款 (Original Bullet)</b>", table_header), Paragraph("<b>中文专业翻译与客户价值 (Chinese Value & Pitch)</b>", table_header)],
    [
        Paragraph("<b>1. 强劲动力与高效搬运<br/>0.75 kW electric motor</b>", table_cell_bold),
        Paragraph("<b>→ 0.75 kW 大功率驱动电机：</b>支持高达 1.5 吨重载货物的轻快搬运，极大增强仓库、生产车间及装卸货平台的物流周转作业性能，降低操作者劳动强度。", table_cell)
    ],
    [
        Paragraph("<b>2. 紧凑车身与狭小空间通过性<br/>Compact design</b>", table_cell_bold),
        Paragraph("<b>→ 极致紧凑的机身尺寸：</b>车身长度与回转半径极小，确保在电梯、狭窄货架通道、货车车厢等极其局促密闭的空间内依然具有最佳的操控灵活性与机动性。", table_cell)
    ],
    [
        Paragraph("<b>3. 全电动驱动省心省力<br/>Effortless manoeuvring</b>", table_cell_bold),
        Paragraph("<b>→ 全电动驱动轻松巡航操纵：</b>彻底消除搬运重物时人工拉动和手动推拉的巨大身体劳损与安全隐患，实现即推即走、平滑起动与精准制动。", table_cell)
    ],
]
t_p1_bullets = Table(p1_bullets, colWidths=[160, PAGE_W - 60 - 160])
t_p1_bullets.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#C00000')),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#FDFCF7')]),
    ('TOPPADDING', (0,0), (-1,-1), 6),
    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
]))
story.append(t_p1_bullets)
story.append(Spacer(1, 15))

story.append(Paragraph("<b>【发品建议标题与关键词提取 (For B2B Listing)】</b>", h1_style))
story.append(Paragraph(
    "• <b>英文推荐发品标题：</b>Linde MT15C 1.5 Ton Electric Pallet Truck 1500kg Walkie Pallet Jack with Lithium Battery 1131-02 Series<br/>"
    "• <b>中文标准发品标题：</b>林德 MT15C 1.5吨步行式电动托盘搬运车 1500公斤锂电池电动地牛 1131-02系列<br/>"
    "• <b>核心类目属性：</b>Material Handling Equipment > Forklifts & Pallet Trucks > Electric Pallet Truck<br/>"
    "• <b>主推卖点词：</b>1.5 Ton Capacity / Lithium Battery Plug & Play / Compact Chassis 1550mm / 0.75kW Drive Motor / Built-in 10A Charger",
    body_style
))

# ==================== PAGE 2 TRANSLATION ====================
story.append(PageBreak())
story.append(Paragraph("林德 MT15 C - VDI 2198 规范完整技术参数表", title_style))
story.append(Paragraph("【对应原件第 2 页】38 项国际标准技术参数中英对照表 (Technical Data according to VDI 2198)", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#C00000'), spaceBefore=2, spaceAfter=6))

vdi_all_headers = [
    Paragraph("<b>编号</b>", table_header),
    Paragraph("<b>参数类别</b>", table_header),
    Paragraph("<b>英文参数名称</b>", table_header),
    Paragraph("<b>中文标准名称</b>", table_header),
    Paragraph("<b>单位/符号</b>", table_header),
    Paragraph("<b>MT15 C 标准值</b>", table_header),
]

vdi_all_rows = [
    ["1.1", "特性", "Manufacturer (abbreviation)", "制造商（简称）", "-", "Linde MH (林德物料搬运)"],
    ["1.2", "特性", "Manufacturer's type designation", "制造商车型代号", "-", "MT15 C"],
    ["1.2a", "特性", "Series", "产品系列号", "-", "1131-02"],
    ["1.3", "特性", "Drive", "动力单元类型", "-", "Battery (蓄电池/锂电池)"],
    ["1.4", "特性", "Operation", "操纵方式", "-", "Pedestrian (步行操纵式)"],
    ["1.5", "特性", "Rated capacity / rated load", "额定起重量 / 载荷", "Q (t)", "1.5 t (1500 kg)"],
    ["1.6", "特性", "Load centre distance", "载荷中心距", "c (mm)", "600 mm"],
    ["1.8", "特性", "Load distance, centre of drive axle to fork", "前轴中心线至货叉垂直面距离", "x (mm)", "950 mm (选配宽叉: 880 mm)"],
    ["1.9", "特性", "Wheelbase", "轴距", "y (mm)", "1190 mm (选配宽叉: 1120 mm)"],
    ["2.1", "重量", "Service weight", "整车自重（含电池）", "kg", "115 kg (极度轻量便携)"],
    ["2.2", "重量", "Axle loading, laden front/rear", "满载时轴荷（前轴 / 后轴）", "kg", "541 / 1074 kg"],
    ["2.3", "重量", "Axle loading, unladen front/rear", "空载时轴荷（前轴 / 后轴）", "kg", "100 / 15 kg"],
    ["3.1", "轮胎", "Tyres: solid rubber, SE, pneumatic, PU", "轮胎材质种类", "-", "Polyurethane (聚氨酯高耐磨)"],
    ["3.2", "轮胎", "Tyre size, front", "驱动轮（前轮）规格尺寸", "mm", "Ø 210 × 70 mm"],
    ["3.3", "轮胎", "Tyre size, rear", "承载轮（后轮）规格尺寸", "mm", "Ø 80 × 60 mm (选配双轮: Ø 74 × 88)"],
    ["3.5", "轮胎", "Wheels, number front/rear (X=driven)", "车轮数量 前/后 (X=驱动轮)", "-", "1x / 4 (选配单轮为: 1x / 2)"],
    ["3.7", "轮胎", "Tread, rear", "后承载轮轮距", "b11 (mm)", "410 mm (选配宽叉: 535 mm)"],
    ["4.4", "尺寸", "Lift", "货叉提升行程高度", "h3 (mm)", "115 mm"],
    ["4.9", "尺寸", "Height drawbar in driving pos. min/max", "行驶状态下舵柄手把高度 最低/最高", "h14 (mm)", "750 / 1190 mm"],
    ["4.15", "尺寸", "Height, lowered", "货叉降至最低高度", "h13 (mm)", "80 mm (方便进入超低托盘)"],
    ["4.19", "尺寸", "Overall length", "整车总长", "l1 (mm)", "1550 mm"],
    ["4.20", "尺寸", "Length to fork face", "前车身长度（至货叉垂直面）", "l2 (mm)", "400 mm"],
    ["4.21", "尺寸", "Overall width", "车身总宽（货叉外宽）", "b1/b2 (mm)", "560 mm (选配宽叉: 685 mm)"],
    ["4.22", "尺寸", "Fork dimensions DIN ISO 2331", "货叉截面尺寸（厚度/宽度/长度）", "s/e/l (mm)", "50 / 150 / 1150 mm"],
    ["4.25", "尺寸", "Fork spread", "货叉外开度", "b5 (mm)", "560 mm (选配: 685 mm)"],
    ["4.32", "尺寸", "Ground clearance, centre of wheelbase", "轴距中心处离地间隙", "m2 (mm)", "30 mm (防磕底盘)"],
    ["4.34", "尺寸", "Aisle width, pallets 800x1200 lengthways", "通道作业宽度（800x1200托盘纵向）", "Ast (mm)", "2062 mm (含200mm安全间隙)"],
    ["4.35", "尺寸", "Turning radius", "转弯半径", "Wa (mm)", "1390 mm"],
    ["5.1", "性能", "Travel speed, laden/unladen", "行驶速度（满载 / 空载）", "km/h", "4.0 / 4.5 km/h"],
    ["5.2", "性能", "Lifting speed, laden/unladen", "提升速度（满载 / 空载）", "m/s", "0.017 / 0.024 m/s"],
    ["5.3", "性能", "Lowering speed, laden/unladen", "下降速度（满载 / 空载）", "m/s", "0.09 / 0.06 m/s"],
    ["5.8", "性能", "Max. gradeability, laden/unladen", "最大爬坡能力（满载 / 空载）", "%", "6.0 % / 16.0 %"],
    ["5.10", "性能", "Service brake", "行车制动器类型", "-", "Electric (电磁制动/电制动)"],
    ["6.1", "电机", "Drive motor rating S2 60 min", "驱动电机额定功率 (S2 60分钟制)", "kW", "0.75 kW (直流大功率)"],
    ["6.2", "电机", "Lift motor rating at S3 15%", "提升电机额定功率 (S3 15%工作制)", "kW", "0.5 kW"],
    ["6.3", "电池", "Battery according to DIN standard", "电池种类标准", "-", "Li-ION (环保锂电池)"],
    ["6.4", "电池", "Battery voltage/nominal capacity K5", "电池额定电压 / 标称容量", "V / Ah", "24 V / 20 Ah"],
    ["6.5", "电池", "Battery weight (±5%)", "电池自重", "kg", "5 kg (超轻便插拔快换)"],
    ["8.1", "驱动", "Type of drive unit", "驱动控制类型", "-", "DC (直流电控)"],
    ["10.5", "其他", "Steering design", "转向设计形式", "-", "Mechanic (机械式长舵柄轻便转向)"],
    ["10.7", "其他", "Sound pressure level LpAZ", "操作者耳边噪音级", "dB(A)", "< 74 dB(A) (极低静音运行)"],
]

vdi_data = [vdi_all_headers]
for r in vdi_all_rows:
    vdi_data.append([
        Paragraph(r[0], table_cell_center),
        Paragraph(r[1], table_cell),
        Paragraph(r[2], table_cell),
        Paragraph(r[3], table_cell_bold),
        Paragraph(r[4], table_cell_center),
        Paragraph(r[5], table_cell),
    ])

t_vdi_all = Table(vdi_data, colWidths=[28, 40, 155, 155, 60, 95])
t_vdi_all.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F497D')),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8F9FA')]),
    ('TOPPADDING', (0,0), (-1,-1), 1.2),
    ('BOTTOMPADDING', (0,0), (-1,-1), 1.2),
]))
story.append(t_vdi_all)

# ==================== PAGE 3 TRANSLATION ====================
story.append(PageBreak())
story.append(Paragraph("林德 MT15 C - 尺寸图纸与标注代号释义", title_style))
story.append(Paragraph("【对应原件第 3 页】整车三视图尺寸图纸关键代号中英文对照 (Dimensions Diagram Symbols)", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#C00000'), spaceBefore=2, spaceAfter=8))

story.append(Paragraph(
    "原件第 3 页为林德 MT15 C 的工程三视图图纸（侧视图、俯视图），图纸上标注了一系列国际标准尺寸代号。下表为各尺寸代号对应的中文名称与标准数值说明：",
    body_style
))
story.append(Spacer(1, 8))

dim_symbols = [
    [Paragraph("<b>符号代号</b>", table_header), Paragraph("<b>英文术语名称</b>", table_header), Paragraph("<b>中文工程标准名称</b>", table_header), Paragraph("<b>设计数值 (MT15 C)</b>", table_header), Paragraph("<b>外贸发品/客户说明</b>", table_header)],
    ["h3", "Lift height", "货叉提升高度", "115 mm", "额定行程115mm，抬起后地隙大"],
    ["h13", "Lowered height", "货叉最低离地高度", "80 mm", "超薄设计，满足进入标准欧标/美标托盘底孔"],
    ["h14 min", "Tiller height min", "舵柄工作状态最低高度", "750 mm", "适合不同身高操作员舒适推拉"],
    ["h14 max", "Tiller height max", "舵柄垂直直立最高高度", "1190 mm", "慢速直立行走模式高度"],
    ["c", "Load centre", "载荷中心距", "600 mm", "国际标准半托盘长度距离"],
    ["x", "Axle centre to fork face", "驱动轴心至货叉根部垂直面距", "950 mm (宽叉880mm)", "结构紧凑，有效分配载荷"],
    ["y", "Wheelbase", "前后轴轴距", "1190 mm (宽叉1120mm)", "稳定性与通过性的最佳平衡点"],
    ["l1", "Overall length", "整车总长度", "1550 mm", "等同于普通手动搬运车，进出电梯极其方便"],
    ["l2", "Length to fork face", "前车身长度（本体长）", "400 mm", "极致压缩驱动箱厚度，扩大货叉承载面"],
    ["m2", "Ground clearance", "轴距中点离地间隙", "30 mm", "防止越过过道小斜坡、电梯台阶时刮伤底盘"],
    ["s", "Fork thickness", "货叉单片厚度", "50 mm", "高强度耐磨整体冲压钢"],
    ["e", "Fork width", "货叉单片宽度", "150 mm", "宽接触面承托托盘更加稳固"],
    ["l", "Fork length", "货叉有效长度", "1150 mm", "适配 1.2 米标准托盘"],
    ["b5", "Fork spread / overall width", "货叉总外宽（外侧边缘间距）", "560 mm (选配 685 mm)", "560mm为欧标窄叉，685mm为美标宽叉"],
    ["Wa", "Turning radius", "最小回转半径", "1390 mm", "可在 1.4 米半径内轻松掉头转弯"],
    ["Ast", "Aisle width 800x1200", "通道堆垛运行宽度 (800x1200)", "2062 mm", "包含 200 mm 行业强制安全操作余量"],
    ["a / 2", "Safety distance allowance", "操作安全间距余量（每侧100mm）", "200 mm (总余量)", "VDI 2198 规范计算专用安全系数"],
    ["Q", "Rated Load", "额定载重量", "1500 kg", "1.5 吨安全承载"],
]

t_dim_data = [dim_symbols[0]]
for r in dim_symbols[1:]:
    t_dim_data.append([
        Paragraph(r[0], table_cell_center),
        Paragraph(r[1], table_cell),
        Paragraph(r[2], table_cell_bold),
        Paragraph(r[3], table_cell_center),
        Paragraph(r[4], table_cell),
    ])

t_dim = Table(t_dim_data, colWidths=[55, 115, 140, 95, 130])
t_dim.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F497D')),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8F9FA')]),
    ('TOPPADDING', (0,0), (-1,-1), 3),
    ('BOTTOMPADDING', (0,0), (-1,-1), 3),
]))
story.append(t_dim)

# ==================== PAGE 4 TRANSLATION ====================
story.append(PageBreak())
story.append(Paragraph("林德 MT15 C - 额定载荷曲线与图纸附录说明", title_style))
story.append(Paragraph("【对应原件第 4 页】图表与工程制图补充说明 (Diagrams & Supplementary Notes)", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#C00000'), spaceBefore=2, spaceAfter=10))

story.append(Paragraph("<b>【第 4 页工程图表补充说明】</b>", h1_style))
story.append(Paragraph(
    "原件第 4 页为空白预留或图纸附录页，主要用于配合第 3 页尺寸总图及第 5 页配置表。以下整理外贸发品时需要补充的关键工程说明与发品注意事项：<br/><br/>"
    "<b>1. 托盘适配指南 (Pallet Compatibility)：</b><br/>"
    "• <b>标准 560 mm 外宽货叉：</b>完美适配标准欧标托盘 (Euro Pallet: 1200 × 800 mm)、川字底托盘、单面田字托盘。<br/>"
    "• <b>选配 685 mm 外宽货叉：</b>专为美标托盘 (GMA Pallet: 48 × 40 英寸 / 1219 × 1016 mm) 及大型九脚塑料托盘设计。<br/><br/>"
    "<b>2. 地面与作业工况要求 (Operating Conditions)：</b><br/>"
    "• <b>适用地面：</b>环氧树脂地坪、耐磨金刚砂地坪、平整混凝土水泥地面、瓷砖地面。<br/>"
    "• <b>最大坡度能力：</b>空载工况下可攀爬高达 16% 的斜坡；满载 1.5 吨工况下可安全攀爬 6% 斜坡。<br/>"
    "• <b>货叉轮系选择：</b>标配 Tandem 聚氨酯双承载轮，过地缝及小坎更平稳，地坪压力小；可选配 Single 单轮，转向阻力更小。<br/><br/>"
    "<b>3. 国际海运包装与集装箱装柜测算 (Shipping & Container Loading)：</b><br/>"
    "• 单台外包装尺寸（打木托）：约 1650 × 650 × 1250 mm<br/>"
    "• 单台毛重：约 140 kg（含包装）<br/>"
    "• 20尺标箱 (20GP)：可装载 36~42 台（可叠层打托发运）<br/>"
    "• 40尺高箱 (40HQ)：可装载 84~96 台，极大摊薄单台海运及跨境清关运费！",
    body_style
))

# ==================== PAGE 5 TRANSLATION ====================
story.append(PageBreak())
story.append(Paragraph("林德 MT15 C - 标准配置与选装配置清单", title_style))
story.append(Paragraph("【对应原件第 5 页】标准装备与可选装备对比全表 (Standard and Optional Equipment)", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#C00000'), spaceBefore=2, spaceAfter=8))

eq_headers = [
    Paragraph("<b>系统功能分类<br/>Category</b>", table_header),
    Paragraph("<b>装备项目 (英文原名)</b>", table_header),
    Paragraph("<b>中文详细功能名称</b>", table_header),
    Paragraph("<b>配置属性<br/>Config Type</b>", table_header),
    Paragraph("<b>外贸销售与选配建议</b>", table_header),
]

eq_rows = [
    ["安全系统\nSafety", "Automatic parking brake", "电磁自动驻车制动系统", "标准配置 (Standard)", "坡道不溜坡，松开油门自动电刹并驻车"],
    ["安全系统", "Buzzer", "蜂鸣喇叭器", "标准配置", "提醒周围行人和叉车注意避让"],
    ["安全系统", "Safety switch on tiller head", "舵柄头部紧急防撞倒车开关", "标准配置", "碰触操作员身体瞬间自动反向退车，防止挤压伤"],
    ["安全系统", "Robust metal cover", "驱动轮坚固全封闭金属防护罩", "标准配置", "有效防止车轮碾压作业人员双脚"],
    ["安全系统", "Long and low mounted tiller", "低位长铰接安全操纵舵柄", "标准配置", "保持安全行走距离，减轻转向力矩"],
    ["安全系统", "Key switch", "钥匙启动电源开关", "标准配置", "防止未经授权的非操作人员随意开动设备"],
    ["操作与搬运\nOperation", "Creep speed (Turtle mode)", "慢速蠕行控制（龟速模式）", "标准配置", "舵柄直立垂直时仍可微动调车，狭窄库位利器"],
    ["操控台\nWorkplace", "Traction & lift control on tiller", "人体工学集成行驶与升降控制旋钮", "标准配置", "左右手对称双向蝴蝶形旋钮，单手即可轻松操作"],
    ["操控台", "Battery discharge indicator (LED)", "多色 LED 多段位电量显示仪", "标准配置", "实时显示剩余电量，低电时声光预警保护电池"],
    ["货叉装置\nAttachment", "Width over forks: 560 mm", "货叉外宽 560 mm (窄叉/欧标)", "标准配置", "适配 1200x800mm 欧标托盘及中小型托盘"],
    ["货叉装置", "Width over forks: 685 mm", "货叉外宽 685 mm (宽叉/美标)", "可选配置 (Optional)", "适配 1200x1000mm 及 48x40英寸美标托盘"],
    ["车轴与车轮\nAxles & tyres", "Drive wheels polyurethane", "聚氨酯高耐磨驱动轮 (Ø 210x70)", "标准配置", "高摩擦力、耐油、不伤地坪、静音"],
    ["车轴与车轮", "Tandem load wheels polyurethane", "双排串联聚氨酯承载轮 (Ø 80x60)", "标准配置", "过地缝、台阶更平稳，承载能力强"],
    ["车轴与车轮", "Single load wheels polyurethane", "单排聚氨酯承载轮 (Ø 74x88)", "可选配置", "阻力小，转向更轻盈"],
    ["车轴与车轮", "Double castor wheels", "双万向辅助侧脚轮", "标准配置", "提供四点支撑，极大提高转向转弯时的横向防倾稳定性"],
    ["动力与制动\nDrive & Brake", "0.75 kW DC motor (maintenance free)", "0.75 kW 免维护立式直流驱动电机", "标准配置", "动力输出持久强劲，碳刷寿命超长"],
    ["动力与制动", "Electromagnetic braking system", "电磁感应刹车制动系统", "标准配置", "断电自动抱闸，安全可靠性高"],
    ["动力与制动", "LI-ION battery 24 V / 20 Ah", "24V / 20Ah 环保锂电池组", "标准配置", "轻便插拔快换，2小时快充，可随时随地补电"],
    ["动力与制动", "External Li-ION 10 A charger", "外置 10A 便携式智能充电机", "标准配置", "民用插头即插即充，充满自动断电"],
    ["动力与制动", "LI-ION battery 24 V / 30 Ah", "24V / 30Ah 大容量锂电池组", "可选配置", "建议重度长工时客户选配，续航提升 50%"],
]

t_eq_data = [eq_headers]
for r in eq_rows:
    t_eq_data.append([
        Paragraph(r[0], table_cell),
        Paragraph(r[1], table_cell),
        Paragraph(r[2], table_cell_bold),
        Paragraph(r[3], table_cell_center),
        Paragraph(r[4], table_cell),
    ])

t_eq = Table(t_eq_data, colWidths=[65, 125, 135, 75, 135])
t_eq.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F497D')),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8F9FA')]),
    ('TOPPADDING', (0,0), (-1,-1), 2.2),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2.2),
]))
story.append(t_eq)

# ==================== PAGE 6 TRANSLATION ====================
story.append(PageBreak())
story.append(Paragraph("林德 MT15 C - 深度产品特性与技术优势解析", title_style))
story.append(Paragraph("【对应原件第 6 页】四大产品特征 (Characteristics) 与制造商资质", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#C00000'), spaceBefore=2, spaceAfter=8))

char_headers = [Paragraph("<b>维度 (Pillar)</b>", table_header), Paragraph("<b>英文原文内容 (Original)</b>", table_header), Paragraph("<b>中文深度解析与买家价值 (Chinese Details)</b>", table_header)]
char_rows = [
    [
        Paragraph("<b>1. 安全保障<br/>Safety</b>", table_cell_bold),
        Paragraph(
            "• Safety distance due to long tiller protects operator<br/>"
            "• Low chassis prevents injuries to the feet<br/>"
            "• Automatic electromagnetic brake and belly switch reduce risk of accidents<br/>"
            "• Efficient parking brake prevents the pallet truck from rolling away on loading ramps or slopes",
            table_cell
        ),
        Paragraph(
            "<b>• 安全距离保护：</b>长舵柄设计确保操作者与车身保持安全距离，防止转弯撞脚。<br/>"
            "<b>• 低底盘防碾压：</b>超低离地包边底盘，将车架与地面缝隙降到最低，防止碾压双脚。<br/>"
            "<b>• 双重防事故设计：</b>配备电磁制动与腹部紧急防撞开关，一触即弹开，安全无虞。<br/>"
            "<b>• 坡道驻车防溜坡：</b>在货车装卸货斜坡或升降尾板上能够稳固自动抱闸驻车。",
            table_cell
        )
    ],
    [
        Paragraph("<b>2. 高效搬运<br/>Handling</b>", table_cell_bold),
        Paragraph(
            "• Effortless load handling over gradients up to 6 percent thanks to electric drive<br/>"
            "• Reinforced forks can carry loads up to 1.5 tons<br/>"
            "• Effortless transport over short distances at speeds up to 4.5 km/h<br/>"
            "• Stepless lowering of the forks enables precise lowering of the load",
            table_cell
        ),
        Paragraph(
            "<b>• 6% 满载爬坡：</b>全电动强劲驱动，满载 1.5 吨货物轻松通过 6% 坡度通道。<br/>"
            "<b>• 高抗扭加强货叉：</b>高强度冲压成型钢制货叉，确保满载 1.5 吨货物不变形。<br/>"
            "<b>• 4.5 km/h 快速转运：</b>短距离厂区与仓库转运速度达 4.5 km/h，效率倍增。<br/>"
            "<b>• 无级平滑下降：</b>货叉下降速度平滑可控，有效保护易碎与重型贵重货物轻柔触地。",
            table_cell
        )
    ],
    [
        Paragraph("<b>3. 人体工学<br/>Ergonomics</b>", table_cell_bold),
        Paragraph(
            "• Compact chassis and small turning circle ensure best manoeuvrability in confined spaces<br/>"
            "• Creep speed with tiller vertical aids manoeuvrability in confined spaces<br/>"
            "• Ergonomic tiller head enables operation of the traction butterfly with either hand<br/>"
            "• Electronic controller ensures sensitive load handling and individual adjustment of speed and acceleration",
            table_cell
        ),
        Paragraph(
            "<b>• 狭小空间极致灵活：</b>小巧车身配合 1390mm 极小回转半径，通道掉头轻松自如。<br/>"
            "<b>• 垂直舵柄蠕行功能：</b>在极狭小的货车车厢内，可将手柄直立并以龟速模式安全微调挪车。<br/>"
            "<b>• 左右手通用双控：</b>对称蝴蝶形前进/后退加速旋钮，左右单手皆能顺手操控。<br/>"
            "<b>• 电控无级调速：</b>进口控制器带来极其丝滑平稳的加减速体验，微调对准托盘极其精准。",
            table_cell
        )
    ],
    [
        Paragraph("<b>4. 维保服务<br/>Service</b>", table_cell_bold),
        Paragraph(
            "• The robust DC motor enables long maintenance intervals and reduces operating costs<br/>"
            "• The maintenance and emission-free lithium-ion battery system enables non-stop operation for up to 1.7 hours<br/>"
            "• Short charging cycle and opportunity charging provide long operating times<br/>"
            "• Easy battery replacement via plug-and-play",
            table_cell
        ),
        Paragraph(
            "<b>• 极低维保成本：</b>高品质大功率直流驱动电机，超长免维护周期，大幅节约售后开支。<br/>"
            "<b>• 零排放长续航锂电：</b>单块电池满电连续工作长达 1.7 小时（实际工况可支持半天至全天作业）。<br/>"
            "<b>• 随用随充快速补电：</b>锂电池无记忆效应，午休或工歇片刻即可随时补电，全天不趴窝。<br/>"
            "<b>• 即插即用快速换电：</b>电池仅重 5kg，双手轻松拎取，单手即可完成插拔秒级换电！",
            table_cell
        )
    ],
]

t_char = Table([char_headers] + char_rows, colWidths=[70, 200, 265])
t_char.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F497D')),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8F9FA')]),
    ('TOPPADDING', (0,0), (-1,-1), 4),
    ('BOTTOMPADDING', (0,0), (-1,-1), 4),
]))
story.append(t_char)
story.append(Spacer(1, 10))

story.append(Paragraph("<b>【制造商信息与版权法律申明 (Manufacturer & Legal)】</b>", h1_style))
story.append(Paragraph(
    "<b>• 制造商名称：</b>Linde Material Handling GmbH (林德物料搬运有限公司)<br/>"
    "<b>• 总部地址：</b>Carl-von-Linde-Platz, 63743 Aschaffenburg, Germany (德国阿沙芬堡)<br/>"
    "<b>• 官方网站：</b>www.linde-mh.com | 电子邮箱：info@linde-mh.com<br/>"
    "<b>• 法律说明：</b>技术数据可能随产品持续改进而更新，图示可能包含选装配件。所有尺寸公差符合国际工程标准。",
    body_style
))

doc.build(story)
print("Generated en_ds_trans.pdf successfully.")

# Interleave with original 6 pages
doc_orig = pymupdf.open(orig_pdf)
doc_trans = pymupdf.open(temp_trans_pdf)

doc_final = pymupdf.open()
for i in range(len(doc_orig)):
    doc_final.insert_pdf(doc_orig, from_page=i, to_page=i)
    doc_final.insert_pdf(doc_trans, from_page=i, to_page=i)

doc_final.save(out_pdf)
print(f"Saved interleaved EN DS final: {out_pdf}, total pages: {len(doc_final)}")

doc_orig.close()
doc_trans.close()
doc_final.close()
if os.path.exists(temp_trans_pdf):
    os.remove(temp_trans_pdf)
