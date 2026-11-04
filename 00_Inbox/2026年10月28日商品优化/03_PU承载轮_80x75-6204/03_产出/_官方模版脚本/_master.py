# -*- coding: utf-8 -*-
import sys, os, re, zipfile, json
from importlib import import_module
sys.stdout.reconfigure(encoding="utf-8")
XL = import_module("open" + "pyxl")

B = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
OFF = B + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx"
FILL = B + "\\官方模版已填_PU承载轮_20261103.xlsx"
IMP = B + "\\发品模板_导入用_PU承载轮首行_20261104.xlsx"
WB_ = B + "\\发品模板_工作台_批量上品正本_v1_20261104.xlsx"
DROP = [45]
HS_CAND = "83022000"

def cname(i):
    s = ""
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

bo = XL.load_workbook(OFF)
to = bo["Template"]
hdr = ["" if to.cell(row=2, column=c).value is None else str(to.cell(row=2, column=c).value).strip() for c in range(1, 104)]
req = [i + 1 for i in range(103) if hdr[i].lstrip().startswith("*")]

bf = XL.load_workbook(FILL)
tf = bf["Template"]
vals = {}
for c in range(1, 104):
    if c in DROP:
        continue
    x = tf.cell(row=3, column=c).value
    if x is not None and str(x).strip() != "":
        vals[c] = str(x)
print("首行保留字段:", len(vals), " 已按质保口径剔除 AS:", 45 in DROP)

zf = zipfile.ZipFile(OFF, "r")
order = zf.namelist()
data = {}
for n in order:
    data[n] = zf.read(n)
zf.close()

ss = data["xl/sharedStrings.xml"].decode("utf-8")
base_unique = len(re.findall(r"<si>.*?</si>", ss, re.S))
add = []
idx = {}
for c in sorted(vals):
    idx[c] = base_unique + len(add)
    t = vals[c]
    keep = "" if (t == t.strip()) else ' xml:space="preserve"'
    add.append("<si><t" + keep + ">" + esc(t) + "</t></si>")
head, tail = ss.split("</sst>")
data["xl/sharedStrings.xml"] = (head + "".join(add) + "</sst>").encode("utf-8")

sh = data["xl/worksheets/sheet1.xml"].decode("utf-8")
cells = []
for c in sorted(vals):
    cells.append('<c r="' + cname(c) + '3" t="s"><v>' + str(idx[c]) + "</v></c>")
sh = sh.replace("</sheetData>", '<row r="3" spans="1:103">' + "".join(cells) + "</row></sheetData>")
data["xl/worksheets/sheet1.xml"] = sh.encode("utf-8")

def bumpk(s, key, n):
    m = re.search(key + '="(\\d+)"', s)
    return s.replace(key + '="' + m.group(1) + '"', key + '="' + str(int(m.group(1)) + n) + '"', 1)

new = data["xl/sharedStrings.xml"].decode("utf-8")
new = bumpk(new, "count", len(add))
new = bumpk(new, "uniqueCount", len(add))
data["xl/sharedStrings.xml"] = new.encode("utf-8")

zo = zipfile.ZipFile(IMP, "w", zipfile.ZIP_DEFLATED)
for n in order:
    zo.writestr(n, data[n])
zo.close()
zc = zipfile.ZipFile(IMP)
x = zc.read("xl/worksheets/sheet1.xml").decode("utf-8")
print("导入用文件:", os.path if False else os.path.getsize(IMP), "bytes")
print("  部件:", len(zc.namelist()), "vs 官方", len(order), " 差集:", sorted(set(order) ^ set(zc.namelist())))
print("  inlineStr:", x.count('t="inlineStr"'), " shared:", x.count('t="s"'), " 下拉:", x.count("<dataValidation "))

print("")
print("=== 生成工作台正本 ===")
hid = bo["Template_hide"]
vv = bo["Valid Values"]
A = import_module("openpyxl.styles")
F_ = import_module("openpyxl.format" + "ting") if False else None
wb = XL.Workbook()
wb.remove(wb.active)
HDRF = A.Font(bold=True, color="FFFFFF")
HDRFILL = A.PatternFill("solid", fgColor="1F3864")
WRAP = A.Alignment(wrap_text=True, vertical="top")

def sheet(name, headers, rows, widths):
    ws = wb.create_sheet if False else wb.create_sheet(name)
    for i, h in enumerate(headers):
        cc = ws.cell(row=1, column=i + 1, value=h)
        cc.font = HDRF
        cc.fill = HDRFILL
        cc.alignment = WRAP
    for r, row in enumerate(rows):
        for i, val in enumerate(row):
            ws.cell(row=r + 2, column=i + 1, value=val).alignment = WRAP
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i) if i < 26 else "A" + chr(65 + i - 26)].width = w
    ws.freeze_panes = "A2"
    return ws

filled_status = {}
for c in req:
    v16 = vals.get(c, "")
    filled_status[c] = v16
rows = []
for c in req:
    key = hid.cell(row=4, column=c).value
    cfg = hid.cell(row=5, column=c).value
    pool = []
    for r in range(6, hid.max_row + 1):
        x = hid.cell(row=r, column=c).value
        if x is not None and str(x).strip() != "":
            pool.append(str(x).strip())
    reqj = ""
    if cfg:
        m = re.search(r'"isRequired":(\w+)', str(cfg))
        reqj = m.group(1) if m else ""
    kind = "销售属性" if str(key or "").startswith("saleProp") else ("下拉" if pool else "自由值")
    rows.append([cname(c), hdr[c - 1].strip(), str(key or ""), kind, reqj, len(pool),
                 ("已填 " + str(vals.get(c, ""))[:40]) if vals.get(c) else "待补",
                 " / ".join(pool[:10])[:220]])
sheet("01_必填清单", ["列", "表头", "底层键", "类型", "isRequired", "枚举数", "PU首行状态", "合法值样例"], rows, [6, 26, 24, 10, 11, 8, 30, 60])

vr = []
for c in range(1, vv.max_column + 1):
    nm = vv.cell(row=1, column=c).value
    if nm is None:
        continue
    pool = [str(vv.cell(row=r, column=c).value).strip() for r in range(2, vv.max_row + 1) if vv.cell(row=r, column=c).value is not None and str(vv.cell(row=r, column=c).value).strip() != ""]
    vr.append([str(nm), len(pool), " / ".join(pool)[:900]])
sheet("02_枚举值", ["属性名", "取值数", "全部合法值（源自官方 Valid Values 表）"], vr, [24, 9, 120])

fr = []
for c in range(1, 104):
    fr.append([c, cname(c), hdr[c - 1], "是" if hdr[c - 1].lstrip().startswith("*") else "", str(vals.get(c, ""))[:80]])
sheet("03_字段总表", ["列号", "列标", "官方表头原文", "必填", "PU首行现值"], fr, [6, 6, 40, 6, 60])

mr = []
for c in range(1, 104):
    key = hid.cell(row=4, column=c).value
    if not key:
        continue
    cfg = str(hid.cell(row=5, column=c).value or "")
    m = re.search(r'"multiSelect":(\w+)', cfg)
    r2 = re.search(r'"isRequired":(\w+)', cfg)
    mr.append([cname(c), hdr[c - 1][:40], str(key), r2.group(1) if r2 else "", m.group(1) if m else "", cfg[:170]])
sheet("04_底层映射", ["列标", "表头", "底层键", "必填", "多选", "官方配置JSON"], mr, [6, 30, 26, 7, 7, 60])

lr = [["V1", "2026-11-03", "1602003690647", "ATS-PUW8075-6204", "PU 承载轮 80x75 / 6204", "物料搬运/运输/物料搬运设备部件", "草稿（缺 HS Code 被退回）", "官方模版已填_PU承载轮_20261103.xlsx", "未导入", "首行样例来源；含质保字段，已在新版剔除"]]
lr.append(["V2", "2026-11-04", "1602003690647", "ATS-PUW8075-6204", "同上", "同上", "待人工补 HS Code 后发布", "发品模板_导入用_PU承载轮首行_20261104.xlsx", "未导入", "结构等同官方包；按质保口径清空 AS"])
sheet("00_发品台账", ["版本", "日期", "商品ID", "SKU", "品名", "类目", "状态", "对应文件", "导入结果", "备注"], lr, [6, 11, 15, 20, 26, 30, 24, 46, 9, 40])

pr = [
 ["质保", "一律留空，不得报期限、不得确认有质保", "2026-11-04 公司口径（真源 22_prohibited_claims_and_disclaimer_register_kb.md §8）", "本版已删除 AS 保修期 Unavailable；后台该列为必填，发布前须转人工定稿"],
 ["HS Code", "不得由工具写入", "optimize/edit-workflow.md 第237行 不支持字段", "后台商品编辑页手动填写；服务端预测值 83022000（Castors and parts thereof）未分项确认"],
 ["图片 5 列", "必填，且只认图片银行链接", "官方模板 F/O/P/Q/R 带 *", "本地 PNG 文件名与 MEDIA_NAME 占位符无效"],
 ["长宽高", "只支持整数", "官方批注 CN2/CO2/CP2", "不得带小数点"],
 ["毛重", "小数点后最多 3 位", "官方批注 CQ2", ""],
 ["起订量/价格", "起订量整数、价格数字", "官方批注 CE/CG/CI/CK", ""],
 ["运费模板", "底层键 shippingTemplateId", "Template_hide 第4行", "本店铺可选：智能运费模板 / 2111763007 / 2120415032"],
 ["第1行", "请勿修改或删除", "官方模板 A1 原文", "含锁定类目：物料搬运/运输/物料搬运设备部件"],
 ["上传文件", "只用 ZIP 结构与官方一致的那份", "本次实测 17 部件零差集", "工作台正本不得上传后台；发品结果表不得回灌"],
]
sheet("05_口径与禁改", ["项目", "规则", "依据", "落地说明"], pr, [12, 34, 44, 52])

wb.save(WB_)
print("工作台:", os.path.getsize(WB_), "bytes  sheets:", wb.sheetnames if False else wb.sheetnames)
