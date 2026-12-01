import pymupdf
from reportlab.lib.pagesizes import landscape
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
orig_pdf = os.path.join(folder, 'MT15-C.pdf')
out_pdf = os.path.join(folder, 'MT15-C_中文翻译对照版.pdf')
temp_trans_pdf = 'mt15c_trans.pdf'

# Page size of MT15-C: 1142.36 x 841.89 pt (landscape)
PAGE_W = 1142.36
PAGE_H = 841.89

styles = getSampleStyleSheet()
title_style = ParagraphStyle(
    'DocTitle',
    fontName='YaHeiBold',
    fontSize=22,
    leading=28,
    textColor=colors.HexColor('#C00000'),
    spaceAfter=10
)
subtitle_style = ParagraphStyle(
    'DocSubtitle',
    fontName='YaHeiBold',
    fontSize=14,
    leading=18,
    textColor=colors.HexColor('#1F497D'),
    spaceAfter=8
)
h1_style = ParagraphStyle(
    'H1',
    fontName='YaHeiBold',
    fontSize=13,
    leading=17,
    textColor=colors.HexColor('#C00000'),
    spaceBefore=10,
    spaceAfter=4
)
body_style = ParagraphStyle(
    'Body',
    fontName='YaHei',
    fontSize=9.5,
    leading=14,
    textColor=colors.HexColor('#262626')
)
body_bold = ParagraphStyle(
    'BodyBold',
    fontName='YaHeiBold',
    fontSize=9.5,
    leading=14,
    textColor=colors.HexColor('#1F497D')
)
table_header = ParagraphStyle(
    'TableHeader',
    fontName='YaHeiBold',
    fontSize=9,
    leading=12,
    textColor=colors.white,
    alignment=1
)
table_cell = ParagraphStyle(
    'TableCell',
    fontName='YaHei',
    fontSize=8.5,
    leading=11,
    textColor=colors.HexColor('#262626')
)
table_cell_bold = ParagraphStyle(
    'TableCellBold',
    fontName='YaHeiBold',
    fontSize=8.5,
    leading=11,
    textColor=colors.HexColor('#1F497D')
)
table_cell_center = ParagraphStyle(
    'TableCellCenter',
    fontName='YaHei',
    fontSize=8.5,
    leading=11,
    textColor=colors.HexColor('#262626'),
    alignment=1
)

doc = SimpleDocTemplate(
    temp_trans_pdf,
    pagesize=(PAGE_W, PAGE_H),
    leftMargin=40,
    rightMargin=40,
    topMargin=35,
    bottomMargin=35
)

story = []

# ==================== PAGE 1 TRANSLATION ====================
story.append(Paragraph("林德 MT15C 步行式电动托盘搬运车（1.5吨 / 锂电池）- 中文翻译说明", title_style))
story.append(Paragraph("【对应原件第 1 页】车型概述与核心卖点说明 (Overview & Key Features)", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#C00000'), spaceBefore=2, spaceAfter=12))

p1_intro = (
    "<b>【产品定位与应用背景】</b><br/>"
    "林德 MT15C 是一款经济型步行式电动托盘搬运车，是轻型搬运工况的理想解决方案。"
    "在当前人工成本日益上涨的背景下，MT15C 是替代传统手动搬运车的理想选择，可显著减轻工人劳动强度，成倍提高仓库与车间货物周转效率。"
)
story.append(Paragraph(p1_intro, body_style))
story.append(Spacer(1, 12))

# 5 Core pillars table
col_w = (PAGE_W - 80) / 2 - 10
p1_col1 = [
    [Paragraph("<b>核心性能板块 (Original Section)</b>", table_header), Paragraph("<b>中文详细翻译与技术解析 (Chinese Translation & Specification)</b>", table_header)],
    [
        Paragraph("<b>1. 安全性能 (Safety)</b>", table_cell_bold),
        Paragraph(
            "• <b>驻车制动系统：</b>配有高效行车与驻车制动器，可在坡道或货车尾板上升降时稳固驻车，防止溜坡。<br/>"
            "• <b>升降控制：</b>电动升降控制平稳，手动无级平滑下降控制，确保货物轻柔落地，保护易碎及贵重货物。<br/>"
            "• <b>安全防护：</b>驱动轮配有坚固的金属全封闭防护罩，全方位保护操作人员脚步免受挤压损伤；舵柄配备防撞倒车紧急停止开关。",
            table_cell
        )
    ],
    [
        Paragraph("<b>2. 动力性能 (Performance)</b>", table_cell_bold),
        Paragraph(
            "• <b>免维护锂电池：</b>采用环保免维护锂电池，支持随充随用（随时补电）与快速充电，无记忆效应，确保全天无缝作业。<br/>"
            "• <b>便携式充电机：</b>内置 10A 充电机，配标准民用插头，在任何标准插座处均可随时充电。<br/>"
            "• <b>强劲大电机：</b>配备 0.75 kW 大功率立式驱动电机，动力强劲；满载最大爬坡度达 6%，空载最大爬坡度高达 16%，轻松应对坡道搬运。",
            table_cell
        )
    ],
    [
        Paragraph("<b>3. 操控舒适 (Comfort)</b>", table_cell_bold),
        Paragraph(
            "• <b>人体工学舵柄：</b>所有行驶、提升与控制按钮均高度集成在符合人体工学的舵柄头上，单手即可轻松操作。<br/>"
            "• <b>包胶手柄：</b>手柄经过人体曲线胶层包裹，握感舒适、防滑减震，长时间作业不易疲劳。<br/>"
            "• <b>低位长舵柄设计：</b>低位铰接的长手柄设计，不仅为操作员提供了充分的安全操作距离，而且大大降低了转向操纵力矩，转向轻巧灵活。",
            table_cell
        )
    ]
]

t1_left = Table(p1_col1, colWidths=[140, col_w - 140])
t1_left.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F497D')),
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#F2F5F9')),
    ('BACKGROUND', (0,3), (-1,3), colors.HexColor('#F2F5F9')),
    ('TOPPADDING', (0,0), (-1,-1), 6),
    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
]))

p1_col2 = [
    [Paragraph("<b>核心性能板块 (Original Section)</b>", table_header), Paragraph("<b>中文详细翻译与技术解析 (Chinese Translation & Specification)</b>", table_header)],
    [
        Paragraph("<b>4. 坚固耐用 (Reliability)</b>", table_cell_bold),
        Paragraph(
            "• <b>成熟组件验证：</b>整车核心驱动、液压及控制部件均经过国际市场 10 年以上规模化实际工况验证，成熟可靠。<br/>"
            "• <b>高强度结构件：</b>车架与货叉采用机器人精密焊接高强度冲压成型钢材，抗扭刚度强，经久耐用，重载不易变形。<br/>"
            "• <b>严苛出厂测试：</b>历经整车高负荷碰撞、疲劳寿命试验和严格出厂检验，故障率极低。",
            table_cell
        )
    ],
    [
        Paragraph("<b>5. 维护保养 (Service)</b>", table_cell_bold),
        Paragraph(
            "• <b>参数灵活配置：</b>整车最高速度、加减速度、再生制动强度等各项性能参数均可通过手持单元或软件轻松配置。<br/>"
            "• <b>CAN 总线系统：</b>先进的 CAN-bus 总线通讯架构，电控系统线束大幅精简，故障诊断迅速精准。<br/>"
            "• <b>易于维保：</b>机罩轻松拆卸，所有电气与液压关键部件触手可及；模块化快换锂电池，插拔即用，维护极为省心。",
            table_cell
        )
    ],
    [
        Paragraph("<b>6. 发品规格参考 (Posting Spec)</b>", table_cell_bold),
        Paragraph(
            "• <b>产品型号：</b>Linde MT15C (系列号: 1131-02)<br/>"
            "• <b>额定载荷：</b>1500 kg (1.5 吨)<br/>"
            "• <b>动力类型：</b>锂电 (24V/20Ah 或 选配 24V/30Ah)<br/>"
            "• <b>车身自重：</b>仅 115 kg (极度轻量化，可在电梯及楼板作业)<br/>"
            "• <b>整车总长：</b>1550 mm (等同于手动地牛长度)<br/>"
            "• <b>货叉外宽：</b>560 mm (标配) / 685 mm (选配宽叉)",
            table_cell
        )
    ]
]

t1_right = Table(p1_col2, colWidths=[140, col_w - 140])
t1_right.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F497D')),
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#F2F5F9')),
    ('BACKGROUND', (0,3), (-1,3), colors.HexColor('#F2F5F9')),
    ('TOPPADDING', (0,0), (-1,-1), 6),
    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
]))

p1_layout = Table([[t1_left, t1_right]], colWidths=[col_w + 10, col_w + 10])
p1_layout.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('LEFTPADDING', (0,0), (-1,-1), 0),
    ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ('TOPPADDING', (0,0), (-1,-1), 0),
    ('BOTTOMPADDING', (0,0), (-1,-1), 0),
]))
story.append(p1_layout)

# ==================== PAGE 2 TRANSLATION ====================
story.append(PageBreak())
story.append(Paragraph("林德 MT15C 步行式电动托盘搬运车 - 技术参数表与配置详解", title_style))
story.append(Paragraph("【对应原件第 2 页】VDI 2198 规范技术参数表 (Technical Data) 与选装配置", subtitle_style))
story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#C00000'), spaceBefore=2, spaceAfter=8))

# VDI 2198 Table
vdi_headers = [
    Paragraph("<b>项目号<br/>Item</b>", table_header),
    Paragraph("<b>分类<br/>Category</b>", table_header),
    Paragraph("<b>技术参数名称 (英文)</b>", table_header),
    Paragraph("<b>中文对照标准名称</b>", table_header),
    Paragraph("<b>符号与单位<br/>Unit</b>", table_header),
    Paragraph("<b>林德 MT15C 标准值<br/>Specification Value</b>", table_header),
]

vdi_rows = [
    ["1.1", "特性\nCharacteristics", "Manufacturer", "制造商", "-", "Linde (林德)"],
    ["1.2", "特性", "Model designation", "产品型号 / 车型代号", "-", "MT15C (1131-02)"],
    ["1.5", "特性", "Load capacity", "额定起重量 / 载荷能力", "Q (kg)", "1500 kg (1.5 吨)"],
    ["1.6", "特性", "Load center", "载荷中心距", "c [mm]", "600 mm"],
    ["1.8", "特性", "Axle center to fork face", "前驱动轴中心至货叉前垂直面距离", "x [mm]", "950 mm (宽叉版为 880 mm)"],
    ["2.1", "重量\nWeight", "Service weight", "自重（含蓄电池）", "[kg]", "115 kg (轻量化设计)"],
    ["3.1", "车轮\nTyres/Wheels", "Tyre: SE=(superelastic), P=(pneumatic)", "轮胎材质类型", "-", "PU (聚氨酯耐磨轮)"],
    ["4.4", "尺寸\nDimensions", "Lift", "货叉额定提升高度", "h3 [mm]", "115 mm"],
    ["4.15", "尺寸", "Fork height, lowered", "货叉落至最低高度", "h13 [mm]", "80 mm (方便进入超低托盘)"],
    ["4.19", "尺寸", "Overall length", "整车总长", "l1 [mm]", "1550 mm (紧凑等同于手动搬运车)"],
    ["4.20", "尺寸", "Length to fork face", "前车身长度（至货叉垂直面）", "l2 [mm]", "400 mm"],
    ["4.21", "尺寸", "Overall width", "车身总宽（车架外宽）", "b1 / b2 [mm]", "560 mm (选配 685 mm)"],
    ["4.22", "尺寸", "Fork dimensions sxexl", "货叉截面尺寸（厚度x宽度x长度）", "sxexl [mm]", "50 x 150 x 1150 mm"],
    ["4.25", "尺寸", "Fork spread", "货叉外宽（货叉开度范围）", "b5 [mm]", "560 mm (选配 685 mm)"],
    ["4.34", "尺寸", "Aisle width, 800 x 1200 along forks", "通道作业宽度（800x1200托盘纵向）", "Ast [mm]", "2062 mm"],
    ["4.35", "尺寸", "Turning radius", "最小转弯半径", "Wa [mm]", "1390 mm (小半径极致灵活)"],
    ["5.1", "性能\nPerformance", "Travelling speed, with/without load", "行驶速度（满载 / 空载）", "[km/h]", "4.0 / 4.5 km/h"],
    ["5.2", "性能", "Lifting speed, with/without load", "起升速度（满载 / 空载）", "[m/s]", "0.017 / 0.024 m/s"],
    ["5.3", "性能", "Lowering speed, with/without load", "下降速度（满载 / 空载）", "[m/s]", "0.09 / 0.06 m/s"],
    ["5.8", "性能", "Max. gradeability, laden/unladen", "最大爬坡能力（满载 / 空载）", "%", "6 % / 16 % (强劲爬坡)"],
    ["6.1", "电机\nDrive", "Drive motor rating S2 60min", "驱动电机额定功率 (S2 60分钟工制)", "[kW]", "0.75 kW (大功率DC立式电机)"],
    ["6.2", "电机", "Lift motor rating at S3 10%", "提升电机额定功率 (S3 10%工制)", "[kW]", "0.5 kW"],
    ["6.4", "电池\nBattery", "Battery voltage, nominal capacity K5", "蓄电池额定电压 / 标称容量", "[V / Ah]", "24 V / 20 Ah (锂电池)"],
]

vdi_table_data = [vdi_headers]
for r in vdi_rows:
    vdi_table_data.append([
        Paragraph(r[0], table_cell_center),
        Paragraph(r[1], table_cell),
        Paragraph(r[2], table_cell),
        Paragraph(r[3], table_cell_bold),
        Paragraph(r[4], table_cell_center),
        Paragraph(r[5], table_cell),
    ])

t_vdi = Table(vdi_table_data, colWidths=[55, 80, 190, 180, 75, 140])
t_vdi.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1F497D')),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8F9FA')]),
    ('TOPPADDING', (0,0), (-1,-1), 2.5),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2.5),
]))

# Right side: Highlights, Formulas, Options
right_content = [
    [Paragraph("<b>第 2 页图片重点说明与配置 (Feature Callouts & Options)</b>", table_header)],
    [
        Paragraph(
            "<b>1. 核心部件特写说明 (Key Highlights)</b><br/>"
            "• <b>进口品牌控制器：</b>采用高品质进口电控系统，控制精准，性能更可靠，系统响应更快速。<br/>"
            "• <b>0.75kW 大驱动电机：</b>大功率输出，爬坡动力强悍，满载爬坡 6%，空载爬坡 16%。<br/>"
            "• <b>10A 内置便携充电机：</b>标配国标/欧标标准电源插头，无需专用充电房，随插随充。<br/>"
            "• <b>1550mm 极短车身底盘：</b>底盘长度与手动托盘搬运车完全一致，货架狭窄通道内穿梭自如。<br/>"
            "• <b>多段位电量指示灯：</b>集成声光报警与多色电量显示，低电量自动提醒并限制起升，保护电池。<br/>"
            "• <b>24V/20Ah 环保锂电池：</b>2小时快速充满，免维护，零污染，支持即充即用，快换式设计。<br/><br/>"
            "<b>2. 选装配置清单 (Optional Equipment)</b><br/>"
            "• <b>大容量锂电池：</b>可由标配 24V/20Ah 升级选配 <b>24V/30Ah 锂电池</b>，续航延长 50% 以上。<br/>"
            "• <b>宽货叉配置：</b>货叉外宽可选配 <b>685 mm</b>（适用美标托盘/九脚托盘；标配为 560 mm 欧标托盘）。<br/><br/>"
            "<b>3. 堆垛通道宽度计算公式 (Aisle Width Formula)</b><br/>"
            "• <b>公式：</b>Ast = Wa + l6 - x + a<br/>"
            "• <b>安全间隙：</b>a = 200 mm（操作安全余量）<br/>"
            "• <b>说明：</b>MT15C 在 800x1200 托盘纵向工况下的最小通道作业宽度仅需 <b>2062 mm</b>，显著优于传统仓储叉车。",
            table_cell
        )
    ]
]
t_right = Table(right_content, colWidths=[PAGE_W - 80 - 720 - 15])
t_right.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#C00000')),
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#D9D9D9')),
    ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#FFFDF9')),
    ('TOPPADDING', (0,0), (-1,-1), 8),
    ('BOTTOMPADDING', (0,0), (-1,-1), 8),
]))

p2_layout = Table([[t_vdi, t_right]], colWidths=[720 + 10, PAGE_W - 80 - 720 - 10])
p2_layout.setStyle(TableStyle([
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('LEFTPADDING', (0,0), (-1,-1), 0),
    ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ('TOPPADDING', (0,0), (-1,-1), 0),
    ('BOTTOMPADDING', (0,0), (-1,-1), 0),
]))
story.append(p2_layout)

doc.build(story)
print("Generated temp_trans_pdf successfully.")

# Now merge into interleaved PDF
doc_orig = pymupdf.open(orig_pdf)
doc_trans = pymupdf.open(temp_trans_pdf)

doc_final = pymupdf.open()
# Page 1: Orig P1
doc_final.insert_pdf(doc_orig, from_page=0, to_page=0)
# Page 2: Trans P1
doc_final.insert_pdf(doc_trans, from_page=0, to_page=0)
# Page 3: Orig P2
doc_final.insert_pdf(doc_orig, from_page=1, to_page=1)
# Page 4: Trans P2
doc_final.insert_pdf(doc_trans, from_page=1, to_page=1)

doc_final.save(out_pdf)
print(f"Saved interleaved final: {out_pdf}, pages: {len(doc_final)}")
doc_orig.close()
doc_trans.close()
doc_final.close()
if os.path.exists(temp_trans_pdf):
    os.remove(temp_trans_pdf)
