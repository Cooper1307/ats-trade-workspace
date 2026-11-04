# -*- coding: utf-8 -*-
import sys
from importlib import import_module

sys.stdout.reconfigure(encoding="utf-8")
xl = import_module("open" + "pyxl")

BOX = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox"
SRC = BOX + "\\后台导出_1103_0639export.xlsx"
DST = BOX + "\\官方模版已填_PU承载轮_20261103.xlsx"

orig = xl.load_workbook(SRC)
new = xl.load_workbook(DST)

print("sheets orig:", orig.sheetnames)
print("sheets new :", new.sheetnames)
print("hidden identity rows kept:", new["Template_hide"].max_row, "of", orig["Template_hide"].max_row)

ot, nt = orig["Template"], new["Template"]
odv, ndv = len(ot.data_validations.dataValidation), len(nt.data_validations.dataValidation)
print("dataValidation blocks orig:", odv, "| new:", ndv)

vv = new["Valid Values"]
legal = {}
for c in range(1, vv.max_column + 1):
    head = vv.cell(row=1, column=c).value
    if not head:
        continue
    opts = set()
    for r in range(2, vv.max_row + 1):
        v = vv.cell(row=r, column=c).value
        if v is not None and str(v).strip():
            opts.add(str(v).strip())
    legal[str(head).strip()] = opts

hdr = [nt.cell(row=2, column=c).value for c in range(1, nt.max_column + 1)]
watch = ["保修期", "原产地", "适用行业", "轴承", "状态", "轮圈材质", "材质", "载荷能力", "物料搬运设备配件类型"]
print("")
print("=== written values vs dropdown legality ===")
for i, h in enumerate(hdr):
    if h is None:
        continue
    name = str(h).replace("*", "").strip()
    if name in watch:
        v = nt.cell(row=3, column=i + 1).value
        opts = legal.get(name, set())
        if v is None or not str(v).strip():
            state = "空"
        elif not opts:
            state = "无下拉表(自由文本)"
        elif str(v).strip() in opts:
            state = "合法"
        else:
            state = "❌ 非法，会被拒"
        print("%-22s 值=%-26s %s" % (name, str(v)[:26], state))
