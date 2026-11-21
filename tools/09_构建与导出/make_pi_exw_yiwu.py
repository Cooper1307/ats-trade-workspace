# -*- coding: utf-8 -*-
"""
极简形式发票（EXW Yiwu · 全不锈钢液压搬运车）生成器 + 自审断言。

用法：
    python -X utf8 tools/09_构建与导出/make_pi_exw_yiwu.py

设计要点（对齐 tools/09_构建与导出/fill_pi_from_template.py 既有范式）：
- 母版只读加载，绝不覆写；产物另存到 11_单据/ 下新文件，天然幂等可重跑。
- 只改单元格「值」与抬头一格字号，不动合并区/列宽/行高/边框/其他字体，
  ATS logo、签署区图、第二张 CDD -1.5T 规格表逐项原样保留。
- 所有待写入字符串集中在常量区，便于逐字核对。
- 同脚本内完成保真断言：媒体字节、图片锚点、合并区、列宽、行高、单元格值逐项比对。
"""
from __future__ import annotations

import hashlib
import math
import sys
import zipfile
from copy import copy
from pathlib import Path

import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.drawing.spreadsheet_drawing import AnchorMarker, OneCellAnchor
from openpyxl.drawing.xdr import XDRPositiveSize2D
from openpyxl.utils.units import pixels_to_EMU

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "00_Inbox" / "20261105_PI_EXW义乌_全不锈钢液压搬运车"
TEMPLATE = WORK / "ATS20251014MAX_PI模板_原样备份.xlsx"
PHOTO = WORK / "产品实拍_全不锈钢液压搬运车.jpg"
OUTPUT = ROOT / "11_单据" / "PI_EXW_Yiwu_Stainless_Steel_Hydraulic_Lift_Trolley_20261105.xlsx"

# ───────────────────────── 常量区：所有待写入文本的唯一真源 ─────────────────────────
COMPANY_LINE = "ATS international trading"          # 母版原文，不改
TEL_LINE = "Tel:+86 15927204010"                     # 母版原文，不改
EMAIL_LINE = "Email: atsj123@qq.com"                 # 母版原文，不改
OFFICIAL_ADDRESS = (
    "Room 2, 9th Floor, Building 5, Plot B, Shimao Shili Xinghe "
    "(Residential & Commercial Project), No.27 Zuoling Avenue, "
    "East Lake High-tech Development Zone, Wuhan City, Hubei Province, P.R.China"
)
HEADER = "\n".join((COMPANY_LINE, OFFICIAL_ADDRESS, TEL_LINE, EMAIL_LINE))

PRICE_TERM = "EXW Yiwu"
ITEM_DESC = (
    "All-stainless-steel hydraulic lift trolley, "
    "lifting height 0.7 m, load capacity 250 kg"
)
QTY = 3
UNIT_PRICE = 485
AMOUNT = QTY * UNIT_PRICE                            # 1455

REMARK_CURRENCY = "1. Currency: USD"
REMARK_DELIVERY = "7. Delivery Place: Yiwu\n    Country original: China. \n "
K13_NUMBER_FORMAT = r'#,##0\ "USD";\-#,##0\ "USD"'  # 母版是欧元符号，随币种改 USD

# 需要写入/清空的单元格（坐标 -> 新值）。标签文字与其余条款不在表内 = 逐字不动。
WRITES: dict[str, object] = {
    "I1": HEADER,
    # 未提供信息：一律留空
    "B3": None, "B4": None, "B5": None,              # BUYER / Attn. / Add.
    "K3": None,                                       # PI No.
    "K4": PRICE_TERM,
    "K5": None,                                       # PAYMENT TERM 值（原 1 = 100%）
    "B6": None,                                       # FROM（原样例 Max）
    "K6": None,                                       # PO No.
    "B7": None,                                       # ISSUE DATE
    "K7": None,                                       # QO No.（原字符串 'None'）
    "A11": None, "A12": None,                         # HS
    # 明细行 11：本单产品
    "B11": ITEM_DESC,
    "I11": QTY, "J11": UNIT_PRICE, "K11": AMOUNT,
    "L11": None,                                      # 清除 '-' 让位给实拍图
    # 明细行 12：上一单海运费样例，整行清空
    "B12": None, "I12": None, "J12": None, "K12": None, "L12": None,
    # 备注条款三处
    "A15": REMARK_CURRENCY,
    "A18": None,                                      # 交期留空
    "A21": REMARK_DELIVERY,
}
BLANK_FIELDS = ("B3", "B4", "B5", "K3", "K5", "B6", "K6", "B7", "K7", "A11", "A12", "A18")

# 实拍图缩放：L 列宽 61.46 字符 ≈ 435 px；第 11 行高 365.476 pt ≈ 487 px
PHOTO_BOX_PX = 400

FAILS: list[str] = []
NOTES: list[str] = []


def check(ok: bool, label: str, detail: str = "") -> None:
    print(("PASS" if ok else "FAIL"), "—", label + ((" | " + detail) if detail else ""))
    if not ok:
        FAILS.append(label + ((" | " + detail) if detail else ""))


def media_bytes(path: Path) -> list[bytes]:
    with zipfile.ZipFile(path) as z:
        return [z.read(n) for n in sorted(z.namelist()) if n.startswith("xl/media/")]


def anchor_sig(im) -> tuple:
    a = im.anchor
    frm = (
        a._from.col, a._from.row, a._from.colOff, a._from.rowOff,
    )
    to = None
    if getattr(a, "to", None) is not None:
        to = (a.to.col, a.to.row, a.to.colOff, a.to.rowOff)
    return (type(a).__name__, frm, to)


def fit_header_font(ws) -> float | None:
    """长地址换行后须完整落在 I1:L2 内；只微调该一格字号，不动行高/列宽/logo 锚点。"""
    c = ws["I1"]
    width_chars = sum(ws.column_dimensions[x].width or 8.43 for x in "IJKL")
    avail_pt = (ws.row_dimensions[1].height or 15) + (ws.row_dimensions[2].height or 15)
    for size in (18, 16, 14, 12, 11, 10):
        chars_per_line = max(1, int(width_chars * 11.0 / size))
        lines = sum(math.ceil(len(seg) / chars_per_line) for seg in HEADER.split("\n"))
        needed = lines * size * 1.25
        if needed <= avail_pt * 0.92:
            if size != c.font.sz:
                f = copy(c.font)
                f.sz = size
                c.font = f
                NOTES.append(
                    f"抬头 I1 字号 {18}→{size}：地址 {len(OFFICIAL_ADDRESS)} 字符需换行 "
                    f"{lines} 行（原 18pt 需约 {7 * 18 * 1.25:.0f}pt > 可用 {avail_pt:.1f}pt）；"
                    "仅改该格字号，行高/列宽/logo 锚点未动"
                )
            return size
    check(False, "抬头字号自适应", "所有候选字号都放不下长地址")
    return None


def build() -> None:
    for p in (TEMPLATE, PHOTO):
        if not p.is_file():
            raise FileNotFoundError(f"缺少输入素材：{p}")

    wb = openpyxl.load_workbook(TEMPLATE)
    ws = wb["Proforma Invoice"]

    # 1) 单元格值级最小替换，并留差异清单
    diffs: list[tuple[str, str, str]] = []
    for coord, value in WRITES.items():
        old = ws[coord].value
        if old != value:
            diffs.append((coord, repr(old)[:48], repr(value)[:48]))
        ws[coord] = value

    # 2) 抬头长地址换行适配（wrap_text 母版已开启）
    fit_header_font(ws)

    # 3) 随币种改 USD 的合计数字格式（母版为 €，不改会显示 1,455 €）
    old_fmt = ws["K13"].number_format
    ws["K13"].number_format = K13_NUMBER_FORMAT
    NOTES.append(f"K13 数字格式欧元符号→USD（币种已改 USD），原值 {old_fmt!r}")

    # 4) K13 合计公式保留；设置打开即重算
    if ws["K13"].value != "=SUM(K11:K12)":
        ws["K13"] = "=SUM(K11:K12)"
    if wb.calculation is not None:
        wb.calculation.fullCalcOnLoad = True

    # 5) L11 插入产品实拍图（OneCellAnchor，等比缩放，留边距居中）
    img = XLImage(str(PHOTO))
    ow, oh = img.width, img.height
    side = min(PHOTO_BOX_PX, PHOTO_BOX_PX * ow // max(ow, oh), PHOTO_BOX_PX * oh // max(ow, oh))
    w = side * ow // max(ow, oh)
    h = side * oh // max(ow, oh)
    img.width, img.height = w, h
    col_px, row_px = 435, 487
    img.anchor = OneCellAnchor(
        _from=AnchorMarker(
            col=11, row=10,
            colOff=pixels_to_EMU(max(0, (col_px - w) // 2)),
            rowOff=pixels_to_EMU(max(0, (row_px - h) // 2)),
        ),
        ext=XDRPositiveSize2D(cx=pixels_to_EMU(w), cy=pixels_to_EMU(h)),
    )
    ws.add_image(img)
    NOTES.append(f"L11 插入实拍图：源 {ow}x{oh}px → {w}x{h}px（等比，居中留白）")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    wb.save(OUTPUT)

    print(f"产物：{OUTPUT}")
    print(f"字节：{OUTPUT.stat().st_size}  MD5：{hashlib.md5(OUTPUT.read_bytes()).hexdigest()[:12]}")
    print(f"变更单元格：{len(diffs)} 处")
    for coord, old, new in diffs:
        print(f"  {coord:<5} {old}  ->  {new}")
    for n in NOTES:
        print("  注：" + n)
    audit(wb, ws, diffs)


def audit(src_wb, src_ws, diffs) -> None:
    """与母版备份逐项比对，任何漂移都判 FAIL。"""
    print("── 自审断言 ──")
    base = openpyxl.load_workbook(TEMPLATE)
    bs = base["Proforma Invoice"]
    out = openpyxl.load_workbook(OUTPUT)
    os_ = out["Proforma Invoice"]

    check(out.sheetnames == base.sheetnames, "工作表名称与顺序", str(out.sheetnames))
    check(sorted(str(x) for x in os_.merged_cells.ranges)
          == sorted(str(x) for x in bs.merged_cells.ranges), "34 处合并区域不变",
          f"母版 {len(bs.merged_cells.ranges)} / 产物 {len(os_.merged_cells.ranges)}")

    # openpyxl 重写会把 10.309859154929578 写成 ...58，属浮点尾数噪声，用 1e-9 容差
    bw = {k: v.width for k, v in bs.column_dimensions.items()}
    ow = {k: v.width for k, v in os_.column_dimensions.items()}
    cw_diff = [(k, bw.get(k), ow.get(k)) for k in set(bw) | set(ow)
               if not (bw.get(k) is not None and ow.get(k) is not None
                       and abs(bw[k] - ow[k]) < 1e-9)]
    check(not cw_diff, "全部列宽不变（容差 1e-9）", str(cw_diff[:3]))

    bh = {k: v.height for k, v in bs.row_dimensions.items() if v.height}
    oh = {k: v.height for k, v in os_.row_dimensions.items() if v.height}
    rh_diff = [(k, bh.get(k), oh.get(k)) for k in set(bh) | set(oh)
               if not (bh.get(k) is not None and oh.get(k) is not None
                       and abs(bh[k] - oh[k]) < 1e-9)]
    check(not rh_diff, "全部行高不变（容差 1e-9）",
          f"母版 {len(bh)} 项 / 产物 {len(oh)} 项, 差异 {rh_diff[:3]}")

    # 图片字节：母版所有 media 必须原样出现在产物里
    bm, om = media_bytes(TEMPLATE), media_bytes(OUTPUT)
    check(all(b in om for b in bm), "母版媒体文件字节零改动",
          f"母版 {len(bm)} / 产物 {len(om)}（新增 1 张实拍图）")
    check(len(os_._images) == 3, "主表图片数 = 3（原 2 + 实拍图 1）", str(len(os_._images)))
    # openpyxl 重排了 _images 顺序，按锚点签名集合比对而非按序比对
    base_sigs = [anchor_sig(i) for i in bs._images]
    out_sigs = [anchor_sig(i) for i in os_._images]
    check(all(sig in out_sigs for sig in base_sigs), "原 2 张图锚点零漂移（集合比对）")
    check(sum(1 for s in out_sigs if s[0] == "OneCellAnchor" and (s[1][0], s[1][1]) == (11, 10)) == 1,
          "新增实拍图锚定 L11")
    s2b, s2o = base["CDD -1.5T"], out["CDD -1.5T"]
    check(len(s2o._images) == len(s2b._images) == 2, "第二张规格表 2 张图片保留")
    check([anchor_sig(i) for i in s2o._images] == [anchor_sig(i) for i in s2b._images],
          "第二张规格表图片锚点零漂移")

    # 单元格值：白名单之外逐格保真（含第二张规格表全部单元格）
    changed = {d[0] for d in diffs}
    drift: list[str] = []
    for title, sheet_b, sheet_o, allowed in (("Proforma Invoice", bs, os_, changed),
                                             ("CDD -1.5T", s2b, s2o, set())):
        maxr = max(sheet_b.max_row, sheet_o.max_row)
        maxc = max(sheet_b.max_column, sheet_o.max_column)
        for r in range(1, maxr + 1):
            for c in range(1, maxc + 1):
                cb, co = sheet_b.cell(r, c), sheet_o.cell(r, c)
                if cb.value != co.value and cb.coordinate not in allowed:
                    drift.append(f"{title}!{cb.coordinate}")
    check(not drift, "白名单外单元格逐格保真", "漂移 " + ",".join(drift[:10]) if drift else "0 处")

    # 字段精确值
    check(os_["I1"].value == HEADER, "抬头官方地址逐字相等", f"{len(HEADER)} 字符")
    check(os_["I1"].value.split("\n")[0] == COMPANY_LINE
          and os_["I1"].value.split("\n")[-2:] == [TEL_LINE, EMAIL_LINE],
          "抬头公司名 / Tel / Email 三行母版原文未动")
    check(os_["K4"].value == PRICE_TERM, "PRICE TERM = EXW Yiwu")
    check(os_["A15"].value == REMARK_CURRENCY, "备注 1 币种 = USD")
    check(os_["A21"].value == REMARK_DELIVERY, "备注 7 交货地 = Yiwu（保留 Country original 行）")
    check(all(os_[x].value is None for x in BLANK_FIELDS),
          "未提供字段全部留空", "/".join(BLANK_FIELDS))
    check(os_["A16"].value == bs["A16"].value and os_["A20"].value == bs["A20"].value
          and os_["A22"].value == bs["A22"].value and os_["A23"].value == bs["A23"].value,
          "其余备注条款与银行信息逐字不动")
    check(os_["B11"].value == ITEM_DESC, "产品英文货描逐字相等")
    check((os_["I11"].value, os_["J11"].value, os_["K11"].value) == (QTY, UNIT_PRICE, AMOUNT),
          "明细 3 × 485 = 1455（独立算术核对）", str(QTY * UNIT_PRICE))
    check(os_["K13"].value == "=SUM(K11:K12)", "K13 合计公式保留")
    check(all(os_[x].value is None for x in ("B12", "I12", "J12", "K12", "L12")),
          "第 12 行旧海运费样例清空")
    check("€" not in os_["K13"].number_format and "USD" in os_["K13"].number_format,
          "合计数字格式不含欧元符号")
    check(AMOUNT == 1455 and ".00" not in f"{AMOUNT}", "金额无 .00 装饰尾数")

    # 残留样例值扫描（银行信息含合法 'ACCOUNT NO. (EURO)'，作为人工过目告警）
    banned = ("ATS20250918", "CIF", "Genova", "2800", "3,600", "45 days", "Max", "EURO")
    for word in banned:
        hits = [c.coordinate for row in os_.iter_rows() for c in row
                if isinstance(c.value, str) and word in c.value]
        if hits:
            legal = all(h == "A22" for h in hits) and word == "EURO"
            print(f"  {'INFO' if legal else 'WARN'} — 残留 {word!r} 命中 {hits}"
                  + ("（银行账号币种标签，按『银行信息不动』合法保留）" if legal else ""))
            if not legal:
                FAILS.append(f"残留样例值 {word} @ {hits}")
    check(not any(f.startswith("残留样例值") for f in FAILS), "无未授权的旧样例残留")

    # 文件完整性
    with zipfile.ZipFile(OUTPUT) as z:
        check(z.testzip() is None, "xlsx 压缩包无损坏")
    check(OUTPUT.stat().st_size > 100_000, "产物文件大小合理", f"{OUTPUT.stat().st_size} B")


def main() -> int:
    build()
    print("── 结论 ──")
    if FAILS:
        for f in FAILS:
            print("FAIL:", f)
        print(f"共 {len(FAILS)} 项未通过")
        return 1
    print("全部断言 PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
