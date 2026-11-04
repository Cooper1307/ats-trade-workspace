# -*- coding: utf-8 -*-
"""Build the reusable content workbook for the PU load wheel line.

Sheet 01 holds values that will be written into the backend as-is. Anything not
verified on the physical part is left empty and named in sheet 03 instead of
being filled with a placeholder number.
"""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

D = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
DIR = D + "\\00_Inbox\\2026年10月28日商品优化\\03_PU承载轮_80x75-6204\\03_产出"
PIC = DIR + "\\图位"
OUT = DIR + "\\批量上品_PU承载轮_模板_v2_20261103.xlsx"

HDR = Font(bold=True, size=11, color="FFFFFF")
FILL = PatternFill("solid", fgColor="1F1F1F")
WARN = PatternFill("solid", fgColor="FDE9E8")
OK = PatternFill("solid", fgColor="EAF7EE")
TOP = Alignment(vertical="top", wrap_text=True)

SLOTS = [
    ("主图01", "白底正面", "主图", "ATS-PUW8075-6204_主图01_白底正面_v1_1000.png", "实拍像素（与原图差异 36px，全在凸印区）"),
    ("主图01B", "白底正面 备位", "主图", "ATS-PUW8075-6204_主图01_白底正面_v2_1000.png", "实拍像素（差异 30px）"),
    ("主图02", "45 度侧视", "主图", "ATS-PUW8075-6204_主图02_45度_v1_1000.png", "模型合成视角，需看货放行"),
    ("主图03", "内孔特写", "主图", "ATS-PUW8075-6204_主图03_内孔_v1_1000.png", "模型合成视角，需看货放行"),
    ("主图04", "轮面纹理", "主图", "ATS-PUW8075-6204_主图04_轮面_v1_1000.png", "模型合成视角，需看货放行"),
    ("主图05", "成对", "主图", "ATS-PUW8075-6204_主图05_成对_v1_1000.png", "实拍像素并置，未再生成"),
    ("详情D1", "参数表", "详情", "ATS-PUW8075-6204_详情D1_参数图_v1_1000.png", "尺寸两项留空待实测"),
    ("详情D3", "结合面细节", "详情", "ATS-PUW8075-6204_详情D3_细节_v1_1000.png", "实拍裁切"),
    ("详情D4", "车间场景", "详情", "ATS-PUW8075-6204_详情D4_场景_v1_1000.png", "实拍场景，背景虚化并抹去编织袋印刷"),
    ("详情D4B", "仓库工况", "详情", "ATS-PUW8075-6204_详情D4_工况场景_v2_1000.png", "模型合成场景，需看货放行"),
    ("详情D6", "结构标注", "详情", "ATS-PUW8075-6204_详情D6_结构标注_v1_1000.png", "实拍加代码引线，锚点经像素断言"),
    ("详情D7", "6204 适配", "详情", "ATS-PUW8075-6204_详情D7_6204适配_v1_1000.png", "公开标准示意图"),
]

FIELDS = [
    ("商品标题", "取 02_多语言标题 表，英语 105 字符", "A", "已定稿 v3，已删除错误的 20mm 内孔"),
    ("Model Number", "ATS-PUW8075-6204", "A", "内部编号"),
    ("Bearing type", "6204", "A", "轴承位型号，d20 D47 B14 为公开标准"),
    ("Material", "PU", "A", "定招必填"),
    ("Application", "Forklift", "A", "定招必填"),
    ("Wheel Diameter", "留空", "B", "推算 80，未经卡尺确认不得填"),
    ("Wheel Width", "留空", "B", "草稿 75，未实测"),
    ("Place of Origin", "Hubei, China", "A", "法定登记地"),
    ("Warranty", "留空", "冲突", "定招要 3 Months，公司口径为无质保，待拍板"),
    ("Packaging", "留空", "缺依据", "无纸箱实拍、无每箱件数"),
    ("单件重量 / 体积", "留空", "缺依据", "草稿 1kg 与 10x10x10 为占位，禁止提交"),
    ("阶梯价", "留空", "缺依据", "草稿 0.01 USD 为占位，禁止提交"),
    ("货期", "留空", "缺依据", "草稿 100 天为占位"),
    ("HS Code", "留空", "缺依据", "后台已报 HSCODE_REQUIRED，交易品必填"),
]

INTRO = "公司介绍见 清单_PU承载轮_公司介绍与FAQ_发品定稿_20261103.md 第二节；实测 1668 字符，上限 2000，已剔除线束、急停、控制器诊断、端子表、固件版本等控制板专属句子。"
FAQ = "FAQ 8 条 = 正本 F1 F3 F4 F5 F6 加本品类 F2 替换版加 F7 F8；实测问答均未超限，F2 43/303，F7 29/281，F8 53/408。"

TITLE_SRC = DIR + "\\清单_PU承载轮_18语种标题_v3_20261103.md"
titles = []
with open(TITLE_SRC, encoding="utf-8") as fh:
    for ln in fh.read().splitlines():
        if ln.startswith("| ") and ln.split("|")[1].strip().isdigit():
            c = [x.strip() for x in ln.strip().strip("|").split("|")]
            titles.append((c[0], c[1], c[2], int(c[3])))


def exists(name):
    return os.path.exists(PIC + "\\" + name)


wb = Workbook()
ws = wb.active
ws.title = "01_商品内容"
ws.append(["字段", "填报值 / 出处", "依据等级", "说明"])
for f, v, lv, note in FIELDS:
    ws.append([f, v, lv, note])
ws.append(["公司介绍", INTRO, "A", "整段替换，不与旧叉车文案混排"])
ws.append(["FAQ", FAQ, "A", "后台上限 8 条"])

ws2 = wb.create_sheet("02_多语言标题")
ws2.append(["#", "语种", "标题", "字符"])
for n, lang, t, l in titles:
    ws2.append([int(n), lang, t, l])

ws3 = wb.create_sheet("03_图片对应")
ws3.append(["图位", "内容", "用途", "文件名", "上传建议", "文件存在", "来源性质"])
for slot, what, use, fn, kind in SLOTS:
    ws3.append([slot, what, use, fn, "1000（2000 为插值）", "是" if exists(fn) else "否", kind])

ws4 = wb.create_sheet("04_待确认")
ws4.append(["#", "缺什么", "卡住哪些字段", "谁来定"])
PEND = [
    (1, "卡尺实测：外径 宽度 轴承位", "Wheel Diameter、Wheel Width、D1 参数表两行、18 语种尺寸串", "仓库量一次"),
    (2, "HS Code", "交易品发布必填", "报关口径确认后填"),
    (3, "真实阶梯价、货期、单件重尺", "价格 货期 包装 物流模板", "谭总 / 工厂"),
    (4, "Warranty 口径", "定招 3 Months 与公司口径互斥", "老板拍板"),
    (5, "纸箱与整箱实拍", "M6 包装图、D5 装箱图、包装字段", "仓库拍"),
    (6, "4 张合成图看货结论", "主图02 03 04、详情D4B 是否可上架", "你或车间"),
]
for row in PEND:
    ws4.append(list(row))

for sh in (ws, ws2, ws3, ws4):
    for cell in sh[1]:
        cell.font = HDR
        cell.fill = FILL
    sh.freeze_panes = "A2"
    for col in range(1, sh.max_column + 1):
        wide = 14
        for r in range(1, min(sh.max_row, 40) + 1):
            val = sh.cell(row=r, column=col).value
            if val is not None and len(str(val)) + 2 > wide:
                wide = len(str(val)) + 2
        sh.column_dimensions[get_column_letter(col)].width = min(wide, 78)
    for row in sh.iter_rows(min_row=2):
        hit = False
        for c in row:
            c.alignment = TOP
            if c.value and ("留空" in str(c.value) or "缺依据" in str(c.value) or "冲突" in str(c.value)):
                hit = True
        if hit:
            for c in row:
                c.fill = WARN

wb.save(OUT)
have = 0
for s in SLOTS:
    if exists(s[3]):
        have += 1
print("saved:", OUT)
print("titles:", len(titles), "images_present:", have, "of", len(SLOTS))
print("sheets:", wb.sheetnames)
