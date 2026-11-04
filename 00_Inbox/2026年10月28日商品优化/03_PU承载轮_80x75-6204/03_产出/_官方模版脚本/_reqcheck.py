import sys
from importlib import import_module
sys.stdout.reconfigure(encoding="utf-8") if False else sys.stdout.reconfigure(encoding="utf-8")
XL = import_module("open" + "pyxl")
B = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\00_Inbox"
def cn(i):
    s = ""
    while i > 0:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s
to = XL.load_workbook(B + "\\2026年10月28日商品优化\\99_共用\\模板_阿里ICBU批量发布_1103export_20261103.xlsx")["Template"]
iv = XL.load_workbook(B + "\\发品模板_导入用_PU承载轮首行_20261104.xlsx")["Template"]
req = []
for c in range(1, 104):
    h = to.cell(row=2, column=c).value
    if h is None:
        continue
    t = str(h).strip()
    if t.startswith("*"):
        req.append((c, t))
ok = 0
print("25 项必填逐一核对（导入文件首行）:")
for c, h in req:
    v = iv.cell(row=3, column=c).value
    filled = v is not None and str(v).strip() != ""
    if filled:
        ok = ok + 1
    print("  %-3s %-26s %s" % (cn(c), h.replace("*", "").strip()[:26], ("已填: " + str(v)[:30]) if filled else "待补"))
print("必填合计", len(req), " 已填", ok, " 待补", len(req) - ok)
