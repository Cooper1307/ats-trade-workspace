#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把英文工程图纸 PDF 就地翻成中文版（不重绘图形、不动尺寸数字）。

思路（省 token 的关键）
--------------------
1. 只处理 PDF 的**文字层**：按文本行取 bbox，逐行原位替换，绝不逐像素重画；
2. 成段说明（NOTES 1–11、材料备注）做**整块替换**：把该区域英文行一次性擦除，
   再把整段中文重新排进同一块矩形，避免"一行英文对一行中文"错位；
3. 尺寸数字、字母、公差符号一律不动，只翻词；
4. 擦除用 redaction，但保留线图（PDF_REDACT_LINE_ART_NONE），不会把图纸线条擦掉。

字体：默认 C:\\Windows\\Fonts\\msyh.ttc（微软雅黑），可用 --font 指定。

用法
----
    python tools/pdf_draw_zh.py --demo                 # 直接跑本项目 16WHL001
    python tools/pdf_draw_zh.py in.pdf out.pdf         # 用内置词表跑别的图纸（未收录的词保留英文）
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import fitz

ROOT = pathlib.Path(__file__).resolve().parents[1]
SRC = ROOT / "11_单据" / "DS_CarWash" / "05_原始素材" / "16WHL001_CARRIAGE_DRIVE_WHEEL_原图_2sheets.pdf"
OUT_DIR = ROOT / "11_单据" / "DS_CarWash" / "05_原始素材" / "中文图纸"
FONT = r"C:\Windows\Fonts\msyh.ttc"

# 单行替换表：英文原文（PDF 文字层逐字）→ 中文
LINE_MAP = {
    # —— 标题栏 ——
    "PROPRIETARY INFORMATION": "专有信息",
    "THIRD ANGLE PROJECTION": "第三角投影",
    "DESCRIPTION:": "描述：",
    "DESCRIPTION": "描述",
    "NAME": "姓名",
    "DRAWN": "绘制",
    "ENG APPR.": "工程审核",
    "MFG APPR.": "制造审核",
    "UNLESS OTHERWISE SPECIFIED": "未注公差按下列",
    "ANGLES": "角度",
    "DIMENSIONS ARE IN MILLIMETERS": "尺寸单位：毫米",
    "REVISIONS": "修订记录",
    "REV": "版次",
    "BY": "编制",
    "ECN": "变更单",
    "REL.": "发布",
    "ZONE": "区域",
    "DWG.  NO.": "图号",
    "WEIGHT:": "重量：",
    "SCALE:": "比例：",
    "PROD. REV.": "产品版次",
    "SIZE": "幅面",
    "DATE": "日期",
    "SHEET": "页次",
    "OF": "共",
    "TBD": "待定",
    "NOTES:": "说明：",
    "MATERIAL": "材料",
    "PRODUCT": "产品",
    "FINISH": "表面处理",
    "PROTOTYPE – RFQ": "样件 — 询价",
    "CARRIAGE DRIVE WHEEL": "台车驱动轮",
    # —— 材料表 ——
    "BAR, 316/316L SS, Ø25mm h9 COLD FINISHED (CORE)": "316/316L 不锈钢冷拔棒 Ø25mm h9（芯轴）",
    "CAST POLYURETHANE, POLYETHER, 70A ±5 SHORE A": "浇注聚氨酯（聚醚型）70A±5 邵氏A",
    "GROUND": "磨削",
    "PASSIVATE": "钝化",
    # —— 视图与标注 ——
    "5 PU COVER": "5  聚氨酯包胶层",
    "Ø100 ±0.25 GROUND": "Ø100±0.25（磨削）",
    "Ø25 h9 STUB – COUPLER CLAMP SURFACE": "Ø25 h9 外伸段 — 联轴器夹持面",
    "2 X 45° CHAMFER, OD EDGES BOTH FACES (OR R2)": "两端外圆棱边 2×45°倒角（或 R2）",
    "PU / 316 SS BOND LINE – CRITICAL, SEE NOTES 4–7": "PU/316 不锈钢粘接线 — 关键，见说明 4~7",
    "PU FILLS 2X Ø8 CROSS HOLES + 2X GROOVES (MECHANICAL LOCK)": "PU 充满 2×Ø8 交叉孔 + 2×环槽（机械锁固）",
    "OD RUNOUT TO DATUM A": "外圆对基准 A 的跳动",
    "BOTH PU FACES TO DATUM A": "两 PU 端面对基准 A",
    "SECTION – URETHANE SECTIONED, SHAFT SHOWN WHOLE": "剖视 — 聚氨酯剖开，轴芯整件表示",
    "VIEW FROM STUB END (REDUCED)": "外伸端视图（缩小）",
    "95 BOND ZONE – BLAST + PRIME BY MOLDER": "95 粘接区 — 由成型方喷砂 + 底涂",
    "180 ±0.3 STUB – MASK: NO BLAST / PRIME / URETHANE": "180±0.3 外伸段 — 遮蔽：不喷砂／不底涂／不包胶",
    "2X GROOVE 3.0 WIDE X Ø22.0 ROOT, R0.4 ROOT CORNERS, BREAK EDGES": "2×环槽 宽3.0 × Ø22.0 槽底，槽底圆角 R0.4，去棱边",
    "2X Ø8.0 THRU ON CENTER, 90° APART (SEE SECTIONS), 0.5 X 45° BOTH ENDS": "2×Ø8.0 通孔过中心，互成 90°（见剖视），两端 0.5×45°",
    "STRAIGHTNESS, STUB": "外伸段直线度",
    "CORE SHAFT": "芯轴",
    "SECTION A-A": "A-A 剖视",
    "SECTION B-B": "B-B 剖视",
    "HOLES A AND B ARE 90° APART ABOUT SHAFT AXIS": "A、B 两孔绕轴心互成 90°",
    "PU DRIVE FACE / BOND LINE": "PU 驱动面／粘接线",
    # —— 版权声明（逐行）——
    "THE INFORMATION CONTAINED IN THIS": "本图纸所含信息为 D&S 洗车设备公司",
    "DRAWING IS THE SOLE PROPERTY OF": "独有财产。未经 D&S 洗车设备公司",
    "D&S CAR WASH EQUIPMENT COMPANY.": "书面许可，不得部分或整体复制。",
    "ANY REPRODUCTION IN PART OR AS A": "",
    "W H O L E  W I T H O U T  T H E  W R I T T E N": "",
    "P E R M I S S I O N  O F  D & S  C A R  W A S H": "",
    "EQUIPMENT COMPANY IS PROHIBITED.": "",
}

# ATS 脱敏版专用覆盖（抬头换成 ATS、版权段改写、注 1 合并成一行）
ATS_EXTRA = {
    "Custom Engineering & Machinery Division": "定制工程与机械事业部",
    "PROPRIETARY & CONFIDENTIAL.": "专有且保密",
    "THE INFORMATION": "本图纸所含信息为",
    "CONTAINED IN THIS DRAWING": "ATS INTERNATIONAL TRADING",
    "IS THE PROPERTY OF ATS": "所有。未经书面许可，",
    "INTERNATIONAL TRADING.": "不得部分或整体复制。",
}

# ATS 版注 1 是合并成一行的，单独登记
ATS_NOTE1 = {
    "1. SOURCE LOCALLY: SUPPLIER TO SOURCE ALL MATERIAL AND MACHINE THE 316/316L SS CORE (SHEET 2). NO MATERIAL OR PARTS WILL BE FREE-ISSUED. QUOTE",
    "COMPLETE WHEEL DELIVERED.",
}

ATS_NOTES_ZH = """说明：
1. 材料本地采购：由供应商自行采购全部材料并加工 316/316L 不锈钢芯轴（见第 2 页）。我方不提供任何材料或零件。报价须为完整成品轮。
2. 弹性体：热浇注聚醚型聚氨酯（MDI 或 TDI 预聚体），70±5 邵氏A。不得使用聚酯型（会水解）。按材料供应商要求后固化，报价须注明牌号／规格。
3. 使用工况：洗车机台车驱动，长期浸水，接触酸性／碱性预浸剂与清洗剂（约 pH 2~13）、蜡与干燥剂；35~100°F；低扭矩。供应商须确认材料与胶粘剂适配。
4. 粘接前处理（仅嵌入区，见第 2 页）：除油；用洁净非铁质磨料喷砂（氧化铝 36~60 目），角状粗糙度 Ra 3~6µm；禁止钢丸／钢砂；4 小时内重新除油并涂底涂（Chemlok 213/219、Cilbond 49SF 或经 PU 供应商认可的同等品）。
5. 机械锁固：PU 须完全充满两交叉孔与两环槽；粘接线处不得有空隙、夹气或未粘接区；使用中不得轴向或周向滑移。
6. 粘接强度：破坏应为 PU 本体破坏（100% 橡胶保留，按 ASTM D429 Method B 或等效的“R”型破坏）；金属／底涂界面脱粘判为不合格。
7. 首件：提供粘接试片（同钢种、同前处理、同胶、同浇注）或剖切样件，附邵氏硬度读数与尺寸报告。量产：每批留 1 件粘接试片，保存 1 年。
8. 外径：浇注留量 → 后固化 → 以基准 A 定位磨／车至尺寸；表面粗糙度 Ra 3.2µm 以内，无振纹；PU 端面模压或修整，去除全部飞边。
9. 外伸段在喷砂、底涂、浇注全过程必须遮蔽：不得有底涂、PU、喷砂痕迹或划伤（联轴器夹持面）。外伸段加护套出货，单件分别装袋。
10. 可行时在 PU 外端面标记图号与批次／日期码。颜色除另有规定外按供应商标准。
11. 报价须含：(a) 按指定数量的完整成品轮；(b) 交期；(c) 所用材料与胶粘剂牌号；(d) 芯轴材料牌号／标准。"""

# 整块替换：需要擦掉后重排的行（原文以集合匹配）
NOTES_SET = {
    "SOURCE LOCALLY: SUPPLIER TO SOURCE ALL MATERIAL AND MACHINE THE 316/316L SS CORE (SHEET 2). NO MATERIAL OR PARTS WILL BE FREE-ISSUED BY D&S.",
    "QUOTE COMPLETE WHEEL DELIVERED.",
    "ELASTOMER: HOT-CAST POLYETHER-BASED POLYURETHANE (MDI OR TDI PREPOLYMER), 70 ±5 SHORE A. POLYESTER-BASED URETHANE NOT ACCEPTABLE",
    "(HYDROLYSIS). POST-CURE PER MATERIAL SUPPLIER. STATE COMPOUND/GRADE ON QUOTE.",
    "SERVICE: CAR WASH CARRIAGE DRIVE. CONTINUOUSLY WET; EXPOSED TO ACIDIC AND ALKALINE PRESOAKS/DETERGENTS (APPROX. pH 2–13), WAX AND DRYING",
    "AGENTS; 35–100°F. LOW TORQUE. SUPPLIER TO CONFIRM COMPOUND AND ADHESIVE SUITABILITY.",
    "BOND PREP (EMBEDDED ZONE ONLY, SHT 2): DEGREASE; GRIT BLAST WITH CLEAN NON-FERROUS MEDIA (ALUMINUM OXIDE 36–60 GRIT), ANGULAR PROFILE Ra 3–6",
    "µm. STEEL SHOT/GRIT NOT PERMITTED. RE-DEGREASE AND PRIME WITHIN 4 HRS WITH URETHANE-TO-METAL ADHESIVE (CHEMLOK 213/219, CILBOND 49SF OR",
    "EQUAL APPROVED BY PU SUPPLIER).",
    "MECHANICAL LOCK: URETHANE SHALL COMPLETELY FILL BOTH CROSS HOLES AND BOTH GROOVES. NO VOIDS, AIR ENTRAPMENT OR UNBONDED AREAS AT THE BOND",
    "LINE. BONDED JOINT SHALL NOT SLIP AXIALLY OR ROTATIONALLY IN SERVICE.",
    "BOND STRENGTH: FAILURE SHALL BE COHESIVE IN THE URETHANE (100% RUBBER RETENTION, 'R' FAILURE PER ASTM D429 METHOD B OR EQUIV.). ADHESIVE",
    "FAILURE AT METAL/PRIMER INTERFACE IS REJECTABLE.",
    "FIRST ARTICLE: SUPPLY BOND-TEST COUPON (SAME STEEL, PREP, ADHESIVE AND POUR) OR SECTIONED SAMPLE, WITH DUROMETER READING AND DIMENSIONAL",
    "REPORT. PRODUCTION: ONE BOND COUPON PER BATCH, RETAINED 1 YEAR.",
    "OD: CAST OVERSIZE, POST-CURE, THEN GRIND/TURN TO SIZE LOCATING ON STUB (DATUM A). FINISH Ra 3.2 µm MAX, NO CHATTER. PU FACES MOLDED OR",
    "TRIMMED; REMOVE ALL FLASH.",
    "STUB MUST BE MASKED THROUGH BLAST, PRIME AND CAST: NO PRIMER, URETHANE, BLAST MARKS OR SCRATCHES (COUPLER CLAMPING SURFACE). SHIP WITH STUB",
    "SLEEVED; PACK WHEELS INDIVIDUALLY.",
    "10. MARK DWG NO. AND BATCH/DATE CODE ON PU OUTER FACE IF PRACTICAL. COLOR: SUPPLIER STANDARD UNLESS SPECIFIED.",
    "11. QUOTE: (a) COMPLETE WHEEL AT REQUESTED QTY, (b) LEAD TIME, (c) COMPOUND + ADHESIVE USED, (d) CORE MATERIAL GRADE/STANDARD USED.",
}

SHEET2_NOTES_SET = {
    "MATERIAL: 316 OR 316L SS, COLD-FINISHED ROUND BAR Ø25mm h9, ASTM A276/A479 OR LOCAL EQUIVALENT",
    "(e.g. GB/T 1220 06Cr17Ni12Mo2 / 022Cr17Ni12Mo2, EN 1.4401/1.4404). SOURCED LOCALLY BY SUPPLIER.",
    "MATERIAL CERTS REQUIRED.",
    "NO WELDING ON THIS PART.",
    "REMOVE ALL BURRS, BREAK SHARP EDGES 0.3 MAX UNLESS NOTED. GROOVE AND CROSS-HOLE EDGES MUST BE",
    "BROKEN (PREVENTS CUTTING THE URETHANE).",
    "PASSIVATE PER ASTM A967 AFTER MACHINING.",
    "REMOVE ALL CUTTING FLUID BEFORE BOND PREP. BLAST AND PRIME EMBEDDED ZONE ONLY, PER SHEET 1.",
    "STUB: Ra 1.6 µm MAX, FREE OF DINGS AND SCRATCHES (COUPLER CLAMPING SURFACE). SLEEVE STUB AND",
    "BAG PARTS INDIVIDUALLY.",
    "BASELINE DIMENSIONS FROM EMBEDDED (NON-STUB) END.",
}

NOTES_ZH = """说明：
1. 材料本地采购：由供应商自行采购全部材料并加工 316/316L 不锈钢芯轴（见第 2 页）。D&S 不提供任何材料或零件。报价须为完整成品轮。
2. 弹性体：热浇注聚醚型聚氨酯（MDI 或 TDI 预聚体），70±5 邵氏A。不得使用聚酯型（会水解）。按材料供应商要求后固化，报价须注明牌号／规格。
3. 使用工况：洗车机台车驱动，长期浸水，接触酸性／碱性预浸剂与清洗剂（约 pH 2~13）、蜡与干燥剂；35~100°F；低扭矩。供应商须确认材料与胶粘剂适配。
4. 粘接前处理（仅嵌入区，见第 2 页）：除油；用洁净非铁质磨料喷砂（氧化铝 36~60 目），角状粗糙度 Ra 3~6µm；禁止钢丸／钢砂；4 小时内重新除油并涂底涂（Chemlok 213/219、Cilbond 49SF 或经 PU 供应商认可的同等品）。
5. 机械锁固：PU 须完全充满两交叉孔与两环槽；粘接线处不得有空隙、夹气或未粘接区；使用中不得轴向或周向滑移。
6. 粘接强度：破坏应为 PU 本体破坏（100% 橡胶保留，按 ASTM D429 Method B 或等效的“R”型破坏）；金属／底涂界面脱粘判为不合格。
7. 首件：提供粘接试片（同钢种、同前处理、同胶、同浇注）或剖切样件，附邵氏硬度读数与尺寸报告。量产：每批留 1 件粘接试片，保存 1 年。
8. 外径：浇注留量 → 后固化 → 以基准 A 定位磨／车至尺寸；表面粗糙度 Ra 3.2µm 以内，无振纹；PU 端面模压或修整，去除全部飞边。
9. 外伸段在喷砂、底涂、浇注全过程必须遮蔽：不得有底涂、PU、喷砂痕迹或划伤（联轴器夹持面）。外伸段加护套出货，单件分别装袋。
10. 可行时在 PU 外端面标记图号与批次／日期码。颜色除另有规定外按供应商标准。
11. 报价须含：(a) 按指定数量的完整成品轮；(b) 交期；(c) 所用材料与胶粘剂牌号；(d) 芯轴材料牌号／标准。"""

SHEET2_ZH = """材料备注：
• 材料：316 或 316L 不锈钢冷拔圆棒 Ø25mm h9，ASTM A276/A479 或本地等效（如 GB/T 1220 06Cr17Ni12Mo2 / 022Cr17Ni12Mo2，EN 1.4401/1.4404），由供应商本地采购。
• 须提供材料质保书。本件禁止焊接。
• 去全部毛刺；除注明外锐边倒角 ≤0.3；环槽与交叉孔棱边必须倒棱（防止割伤聚氨酯）。
• 加工后按 ASTM A967 钝化。
• 粘接前处理前清除全部切削液；仅对嵌入区喷砂与底涂，见第 1 页。
• 外伸段：Ra ≤1.6µm，无磕碰与划伤（联轴器夹持面）。外伸段加护套，单件装袋。
• 尺寸基准自嵌入端（非外伸端）起算。"""


def load_font() -> str:
    if not pathlib.Path(FONT).exists():
        sys.exit(f"字体不存在：{FONT}")
    return FONT


def draw_block(page, rect, text, fontfile, size=6.0) -> None:
    """在 rect（未旋转坐标，与文字层一致）内重排中文；按页面旋转让字正立。"""
    rot = page.rotation % 360
    r = fitz.Rect(rect)
    fs = size
    while fs >= 4.0:
        rc = page.insert_textbox(r, text, fontsize=fs, fontfile=fontfile,
                                 fontname="F0", align=0, lineheight=1.15,
                                 color=(0, 0, 0), rotate=rot)
        if rc >= 0:
            return
        fs -= 0.4
    page.insert_textbox(fitz.Rect(r.x0, r.y0, r.x1, r.y1 + 40), text, fontsize=4.0,
                        fontfile=fontfile, fontname="F0", align=0,
                        lineheight=1.1, rotate=rot)


# ATS 规格书成品修版：源 PDF 文字层被切成碎片而留下的英文残尾（按实测 bbox 擦除）
SPEC_RESIDUE = {
    0: [
        fitz.Rect(466.0, 454.5, 474.5, 541.0),   # "DGE BOTH FACES (OR R2)" 倒角调用线尾部残留
        fitz.Rect(301.0, 409.0, 309.0, 412.5),   # 2×Ø8 通孔标注后孤立的 ")"
        fitz.Rect(535.0, 646.0, 542.0, 673.0),   # 表头 "DESCRIPTION" 被切开后的 "CRIPTION"
        fitz.Rect(525.8, 682.5, 532.8, 693.0),   # 标题栏里孤立的 "RE)"
    ],
    1: [
        fitz.Rect(300.8, 444.5, 309.2, 673.0),   # 第 2 页 2X Ø8.0 通孔调用线英文原句（中文已另绘）
        fitz.Rect(280.5, 434.3, 289.5, 481.4),   # 第 2 页 CORE SHAFT 英文原句
        fitz.Rect(140.6, 281.7, 149.6, 328.8),   # 第 2 页 SECTION B-B 英文原句
    ],
}
# 标题栏版权格：四句挤在窄格里 → 整格重排
SPEC_COPYRIGHT_BOX = fitz.Rect(69.0, 487.0, 113.0, 555.0)
SPEC_COPYRIGHT_LINES = [
    "本图纸所含信息为 ATS",
    "INTERNATIONAL TRADING",
    "所有。未经书面许可，",
    "不得部分或整体复制。",
]


def fix_spec_page(page, pno, fontfile) -> None:
    rects = list(SPEC_RESIDUE.get(pno, []))
    rects.append(SPEC_COPYRIGHT_BOX)
    for r in rects:
        page.add_redact_annot(r, fill=False, cross_out=False)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                          graphics=fitz.PDF_REDACT_LINE_ART_NONE)
    # 窄格里 insert_textbox 只能落一行，改成按竖排逐列 insert_text（行距 6pt，自右向左）
    rot = page.rotation % 360
    for i, ln in enumerate(SPEC_COPYRIGHT_LINES):
        page.insert_text((108.5 - i * 6.0, 489.5), ln, fontsize=4.8,
                         fontfile=fontfile, fontname="F0", color=(0, 0, 0), rotate=rot)


def main() -> None:
    ap = argparse.ArgumentParser(description="英文工程图纸 PDF → 中文对照版（原位替换文字层）")
    ap.add_argument("src", nargs="?", default=None)
    ap.add_argument("dst", nargs="?", default=None)
    ap.add_argument("--preset", choices=["dwgs", "ats", "quote", "pi"], default="dwgs",
                    help="dwgs=客户原图；ats=ATS 脱敏版规格书；quote=正式报价单；pi=形式发票")
    ap.add_argument("--demo", action="store_true", help="跑本项目默认图纸")
    ap.add_argument("--font", default=FONT)
    ap.add_argument("--stamp", default="内部中文对照版（非受控）· ATS 2026-11-02 · 不得外发")
    ap.add_argument("--dry-run", action="store_true", help="只打印替换计划，不出文件")
    ap.add_argument("--report", default=None, help="把保留英文的行清单写到该文件")
    args = ap.parse_args()

    if args.preset in ("quote", "pi"):
        run_doc(args)
        return

    if args.preset == "ats":
        default_src = ROOT / "11_单据" / "DS_CarWash" / "04_对外交付" / "ATS-DW100-280_Carriage_Drive_Wheel_Specification.pdf"
        default_dst = ROOT / "11_单据" / "DS_CarWash" / "05_原始素材" / "中文图纸" / "ATS-DW100-280_Carriage_Drive_Wheel_Specification_中文.pdf"
    else:
        default_src = SRC
        default_dst = OUT_DIR / "16WHL001_中文图纸_20261102.pdf"

    src = pathlib.Path(args.src) if args.src else default_src
    dst = pathlib.Path(args.dst) if args.dst else default_dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    fontfile = args.font if pathlib.Path(args.font).exists() else load_font()
    line_map = dict(LINE_MAP)
    if args.preset == "ats":
        line_map.update(ATS_EXTRA)

    doc = fitz.open(str(src))
    stats = {"line": 0, "block": 0, "skip": 0}

    for pno, page in enumerate(doc):
        note_set = set(NOTES_SET if pno == 0 else SHEET2_NOTES_SET)
        if pno == 0:
            note_set |= ATS_NOTE1
            note_set |= {f"{i}." for i in range(1, 12)}
        else:
            note_set |= {f"{i}." for i in range(1, 8)}
        if pno == 0:
            note_zh = ATS_NOTES_ZH if args.preset == "ats" else NOTES_ZH
        else:
            note_zh = SHEET2_ZH

        lines = []
        for blk in page.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                txt = "".join(s["text"] for s in ln["spans"]).strip()
                if not txt:
                    continue
                size = max(s["size"] for s in ln["spans"])
                lines.append((txt, fitz.Rect(ln["bbox"]), size))

        # 1) 成段说明：整块擦除 + 重排
        block_rect = None
        for txt, rect, _ in lines:
            if txt in note_set:
                block_rect = rect if block_rect is None else block_rect | rect
        if block_rect is not None:
            for txt, rect, _ in lines:
                if txt in note_set:
                    page.add_redact_annot(fitz.Rect(rect), fill=(1, 1, 1))
            page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                                  graphics=fitz.PDF_REDACT_LINE_ART_NONE)
            draw_block(page, fitz.Rect(block_rect.x0, block_rect.y0, block_rect.x1,
                                       block_rect.y1 + 6), note_zh, fontfile, size=6.0)
            stats["block"] += 1

        # 2) 单行替换
        for txt, rect, size in lines:
            if txt in note_set:
                continue
            zh = line_map.get(txt)
            if zh is None:
                stats["skip"] += 1
                continue
            page.add_redact_annot(fitz.Rect(rect), fill=(1, 1, 1))
            page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                                  graphics=fitz.PDF_REDACT_LINE_ART_NONE)
            if not zh:
                stats["line"] += 1
                continue
            rot = page.rotation % 360
            r = fitz.Rect(rect)
            # 竖排框：文字沿 y 轴走，按 bbox 高度压字号
            fs = size if rot not in (90, 270) else min(size, max(2.6, r.height / max(len(zh), 1) * 0.95))
            page.insert_text((r.x0, r.y0), zh, fontsize=fs, fontfile=fontfile,
                             fontname="F0", color=(0, 0, 0), rotate=rot)
            stats["line"] += 1

        # 3) 页脚标注：内部对照版
        if args.stamp:
            fh = page.rect.height
            page.insert_text((page.rect.x0 + 6, fh - 4), args.stamp,
                             fontsize=5.5, fontfile=fontfile, fontname="F0",
                             color=(0.55, 0.55, 0.55))

        # 4) 成品修版（仅 ats）：擦掉源文件切分残留 + 重排标题栏版权段
        if args.preset == "ats":
            fix_spec_page(page, pno, fontfile)

    doc.save(str(dst), garbage=3, deflate=True)
    doc.close()
    print(f"saved: {dst}")
    print(f"单行替换 {stats['line']} 处｜整块替换 {stats['block']} 段｜保留原文 {stats['skip']} 行")


# ============================================================
# 第二部分：商务单证（正式报价单 / 形式发票）中文对照版
#   --preset quote / pi
#   单证是 /Rotate=0 的横排文档，段落是「逐行碎片」（一句英文被拆成多行），
#   因此必须按「块」整段擦除后重排；单行标签/值走单行替换。
#   块用「首行前缀 + 预期行数」定位，前缀唯一即锁定，行数不符会告警。
# ============================================================

DOC_DIR = ROOT / "11_单据" / "DS_CarWash" / "04_对外交付"
ZH_DOC_DIR = ROOT / "11_单据" / "DS_CarWash" / "05_原始素材" / "中文图纸"

DOC_PRESETS = {
    "quote": ("ATS_Formal_Quote_Drive_Wheel_DS.pdf",
              "ATS_Formal_Quote_Drive_Wheel_DS_中文.pdf"),
    "pi": ("ATS_PI_20261019_DS01.pdf",
           "ATS_PI_20261019_DS01_中文.pdf"),
}

# —— 报价单 QT-ATS-20261019-DS01：单行替换 ——
QUOTE_LINE = {
    "Page 1": "第 1 页",
    "Quotation No. QT-ATS-20261019-DS01": "报价单号 QT-ATS-20261019-DS01",
    "Date of Issue: 19 Oct 2026": "签发日期：2026 年 10 月 19 日",
    "Currency: USD (US Dollar)": "币种：USD（美元）",
    "Validity: 15 calendar days (expires 03 Nov 2026)": "有效期：15 个日历日（至 2026-11-03 失效）",
    "Document Version: v1.2 (Final Commercial Binding)": "文件版本：v1.2（最终商务约束版）",
    "Custom Engineering & Machinery Division": "定制工程与机械事业部",
    "FORMAL QUOTATION": "正式报价单",
    "TO / BUYER": "致／买方",
    "Phone: +1 636-253-1182": "电话：+1 636-253-1182",
    "Email: jcanfield@dscarwash.com": "邮箱：jcanfield@dscarwash.com",
    "CONDITIONS & DELIVERY": "交货条件",
    "Volume Tier 1 -- Prototype Run (First Article)": "第一档 — 样件批（首件）",
    "Quantity": "数量",
    "8 pcs": "8 件",
    "$42.65 / pc": "$42.65 / 件",
    "Lead Time": "交期",
    "Remarks": "备注",
    "Volume Tier 2 -- Production Run (indicative only, to be agreed between ATS and D&S)":
        "第二档 — 量产（仅供参考，须 ATS 与 D&S 书面约定）",
    "First Production Run (100 pcs) -- FOB": "首批量产（100 件）— FOB",
    "$36.98 / pc": "$36.98 / 件",
    "What the 100-pcs price includes": "100 件价格所含内容",
    "Individual protective sleeving, batch MTR and ASTM A967 passivation certificates per drawing Note 1.":
        "单件保护护套、批次 MTR 与 ASTM A967 钝化证书，按图纸说明 1。",
    "Annual volume (300 pcs and above) -- FOB": "年用量（300 件及以上）— FOB",
    "$34.85 / pc": "$34.85 / 件",
    "Tooling credit at annual volume": "年用量档模具费冲抵",
    "20-25 calendar days": "20-25 个自然日",
    "DISCLAIMERS": "免责声明",
    "AUTHORIZED BY ATS": "ATS 授权",
    "Shujun Tan (Max Tan) -- CEO": "Shujun Tan（Max Tan）— 首席执行官",
    "Date: 19 Oct 2026": "日期：2026 年 10 月 19 日",
    "CONFIRMED BY BUYER": "买方确认",
    "Signature / Name / Date": "签字／姓名／日期",
}

# —— 报价单：整块重排（前缀 → (中文, 预期英文行数)）——
QUOTE_BLOCK = {
    "Technical Desk: Cooper Chen": (
        "技术对接：Cooper Chen ｜ 手机／WhatsApp：+86 152 8265 1307 ｜ 邮箱："
        "cooper.c@atstrading.cn ｜ 网站：www.atstrading.cn", 2),
    "FX Base: 1 USD = 6.7208": (
        "汇率基准：1 USD = 6.7208 CNY（中国货币网 CFETS 人民币中间价，2026-10-19 09:15，"
        "chinamoney.com.cn）", 2),
    "Origin: Wuhan / Shanghai, China": (
        "产地：中国武汉／上海\n"
        "贸易术语：DAP High Ridge, MO 63049, USA（Incoterms 2020）— 门到门交货\n"
        "发运：国际快递空运（FedEx Priority／UPS Express）；空运在途约 5-8 天（货代确认）\n"
        "包装：1 个加强出口纸箱 ｜ 45 x 35 x 30 cm ｜ 约 17.0 kg（37.5 lbs），按图纸说明 9"
        "（Ø25 mm h9 外伸段遮蔽加护套，单件防刮袋装）\n"
        "付款：100% 预付，经阿里贸易保障（支持信用卡／电汇／Apple Pay）\n"
        "模具费：$285.00 模具费为一次性收费，累计产量达 500 件后按双方书面确认冲抵订单", 13),
    "Item: Custom 316/316L SS core": (
        "品名：定制 316/316L 不锈钢芯轴、热浇注聚醚型 PU 台车驱动轮（ATS-DW100-280／图纸 "
        "16WHL001 Rev 001）· 外径 Ø100 ±0.25 mm（对基准 A），总长 280 mm，Ø25 mm h9 外伸段，"
        "70 ± 5 邵氏A，约 4.1 lbs/件", 2),
    "Unit Price (FOB basis": ("单价（FOB 基准 — 门到门运费另列于下）", 2),
    "Dedicated Precision Casting Mold": ("专用精密铸造模具 — 1 套（双腔，一次性模具费）", 2),
    "Package Total (Tier 1": ("套餐合计（第一档：8 件 + 模具费，运费基准）", 2),
    "Door-to-Door Priority Air Courier (prepaid": (
        "门到门优先空运快递（预付，High Ridge, MO 63049）", 2),
    "TOTAL DAP HIGH RIDGE, MO": ("合计 DAP High Ridge, MO — 门到门交货", 2),
    "16-18 working days / approx.": (
        "16-18 个工作日／约 22-25 个自然日（模具 + CNC 芯轴车削 10-12 天；PU 浇注、后固化、"
        "外圆磨削 5-6 天）", 2),
    "Includes one bond-test coupon": (
        "含 1 件粘接试片（同 316L 钢、同前处理、同胶、同浇注）及硬度与 CMM 报告，另附芯轴 MTR 与 "
        "ASTM A967 钝化证书。如买方提供 FedEx／UPS 到付账号，$294.80 运费可冲抵，净额回到 $626.20。", 3),
    "Technical Compliance: fully compliant": (
        "技术符合性：完全符合图纸 16WHL001 Rev 001 的全部 11 条说明。严禁使用聚酯型 PU（pH 2-13 水解）；"
        "非铁质磨料喷砂并配 Chemlok 213/219 底涂；A967 钝化；按 ASTM D429 Method B 的聚氨酯本体"
        "（“R”型）破坏。PU 配方与胶粘剂须在生产前书面确认（说明 2、11）。第二档价格仅供参考，"
        "须经 ATS 与 D&S 书面同意。", 3),
    "FREIGHT & SURCHARGES:": (
        "运费与附加费：预付的 USD $294.80 门到门送货费按订舱时的承运人燃油指数与货物重量锁定。"
        "若实际毛重或体积重超过申报的约 17.0 kg，或承运人加收超出所报旺季额度的附加费，"
        "ATS 将在发货前通知买方；超出部分由双方协商解决。\n"
        "清关：DAP 条件不含美国进口关税与税费，包括依 Section 301 适用的任何关税。"
        "发票金额超过 USD 800 最低免税门槛，故货物按正式入境清关；归类、关税、税费及目的地费用"
        "由买方独自承担。\n"
        "知识产权：专用双腔模具仅为 D&S 生产而制造，不得用于为任何第三方制造本零件。", 11),
    "DOCUMENT NATURE:": (
        "文件性质：仅供商务与报关参考，非税务发票，亦非可流通票据。\n"
        "汇率政策：USD 价基于 1 USD = 6.7208 CNY（中国货币网 CFETS 中间价，2026-10-19 09:15，"
        "chinamoney.com.cn），有效期内固定。超出 ±2.0% 区间（6.5864 - 6.8552 CNY）时，"
        "ATS 可在付款前书面重新确认。", 6),
    # 单行但过长/易错的行，走块逻辑（预期行数=1）
    "Reference: Carriage Drive Wheel": (
        "参考：台车驱动轮 ATS-DW100-280（图纸 16WHL001 Rev 001）· 定制热浇注聚醚型聚氨酯包覆 "
        "316/316L 不锈钢芯轴 · DAP High Ridge, MO 63049, USA", 1),
    "$285.00 -- credited back against the order upon cumulative production of 500 pcs":
        ("$285.00 — 累计产量达 500 件后按双方书面确认冲抵订单", 1),
    "$100 of the $285.00 tooling fee is refunded upon reaching 300 pcs total":
        ("$285.00 模具费中的 $100 在累计达到 300 件后返还", 1),
    "Issued for commercial and customs reference purposes only; destination taxes":
        ("仅供商务与报关参考；不含目的地税费。  |  DAP High Ridge, MO 63049, USA（Incoterms 2020）", 1),
}

# —— 形式发票 PI-ATS-20261019-DS01：单行替换 ——
PI_LINE = {
    "Page 1": "第 1 页",
    "Page 2": "第 2 页",
    "PI No. PI-ATS-20261019-DS01": "形式发票号 PI-ATS-20261019-DS01",
    "Date of Issue: 19 Oct 2026": "签发日期：2026 年 10 月 19 日",
    "Currency: USD (US Dollar)": "币种：USD（美元）",
    "Validity: 15 calendar days (expires 03 Nov 2026)": "有效期：15 个日历日（至 2026-11-03 失效）",
    "Document Version: v1.2 (Final Commercial Binding)": "文件版本：v1.2（最终商务约束版）",
    "Custom Engineering & Machinery Division": "定制工程与机械事业部",
    "PROFORMA INVOICE": "形式发票",
    "BILL TO / SHIP TO": "账单抬头／收货方",
    "Phone: +1 636-253-1182": "电话：+1 636-253-1182",
    "Email: jcanfield@dscarwash.com": "邮箱：jcanfield@dscarwash.com",
    "CONDITIONS & DELIVERY": "交货条件",
    "No": "序号",
    ".": "",
    "Description / Specification": "品名／规格",
    "Qty": "数量",
    "Unit Price (USD)": "单价（USD）",
    "Total (USD)": "合计（USD）",
    "1 Set": "1 套",
    "8 Pcs": "8 件",
    "1 Lot": "1 批",
    "TOTAL INVOICE AMOUNT (DAP High Ridge, MO -- DOOR DELIVERY)": "发票总额（DAP High Ridge, MO — 门到门交货）",
    "FREIGHT COLLECT OPTION (CREDIT ADJUSTMENT)": "运费到付选项（冲抵调整）",
    "PAYMENT / BENEFICIARY": "付款／收款信息",
    "Beneficiary Name: ATS INTERNATIONAL TRADING": "收款人名称：ATS INTERNATIONAL TRADING",
    "REMARKS & QUALITY ASSURANCE": "备注与质量保证",
    "DISCLAIMERS": "免责声明",
    "AUTHORIZED BY ATS": "ATS 授权",
    "Shujun Tan (Max Tan) -- CEO": "Shujun Tan（Max Tan）— 首席执行官",
    "Date: 19 Oct 2026": "日期：2026 年 10 月 19 日",
    "CONFIRMED BY BUYER": "买方确认",
    "Signature / Name / Date": "签字／姓名／日期",
}

# —— 形式发票：整块重排 ——
PI_BLOCK = {
    "Technical Desk: Cooper Chen": (
        "技术对接：Cooper Chen ｜ 手机／WhatsApp：+86 152 8265 1307 ｜ 邮箱："
        "cooper.c@atstrading.cn ｜ 网站：www.atstrading.cn", 2),
    "FX Base: 1 USD = 6.7208": (
        "汇率基准：1 USD = 6.7208 CNY（中国货币网 CFETS 人民币中间价，2026-10-19 09:15，"
        "chinamoney.com.cn）", 2),
    "Reference: Prototype Carriage Drive Wheel": (
        "参考：样件台车驱动轮 ATS-DW100-280（图纸 16WHL001 Rev 001）· 形式发票号 "
        "PI-ATS-20261019-DS01 · 样件批：8 件 + 专用模具 + 预付门到门送货", 2),
    "Origin: Wuhan / Shanghai, China": (
        "产地：中国武汉／上海\n"
        "贸易术语：DAP High Ridge, MO 63049, USA（Incoterms 2020）— 门到门交货\n"
        "发运方式：国际快递空运（FedEx Priority／UPS Express）；空运在途约 5-8 天（货代确认）\n"
        "包装：1 个加强出口纸箱 ｜ 45 x 35 x 30 cm ｜ 约 17.0 kg（37.5 lbs），按图纸说明 9"
        "（Ø25 mm h9 外伸段遮蔽加护套，单件防刮袋装）\n"
        "交期：收到定金并技术冻结后 16-18 个工作日（约 22-25 个自然日）至工厂发货（模具与 CNC "
        "芯轴车削 10-12 天；热浇注聚醚型 PU 成型、后固化与外圆精磨 5-6 天），含首件检验\n"
        "付款：100% 预付，经阿里贸易保障（支持信用卡／电汇／Apple Pay）\n"
        "模具费：$285.00 模具费为一次性收费，累计产量达 500 件后按双方书面确认冲抵订单", 17),
    "Dedicated Dual-Cavity Precision Casting Tooling Mold": (
        "ATS-DW100-280 专用双腔精密铸造模具 — 定制重力浇注模具，一次性收费；累计产量达 500 件后"
        "按双方书面确认冲抵订单", 3),
    "Prototype Carriage Drive Wheel -- Ref:": (
        "样件台车驱动轮 — 参考：图纸 #16WHL001 Rev 001／ATS-DW100-280。芯轴：冷拔 316/316L 不锈钢 "
        "Ø25 mm h9，2×Ø8 mm 交叉孔 + 双环槽，按 ASTM A967 钝化。弹性体：热浇注聚醚型 PU，"
        "70 ± 5 邵氏A，耐 pH 2-13 水解与化学品。粘接：非铁质磨料喷砂 + Chemlok 底涂，按 ASTM D429 "
        "Method B。外径：后固化后以基准 A 磨至 Ø100 ± 0.25 mm", 5),
    "Door-to-Door Priority Air Courier Delivery (Prepaid)": (
        "门到门优先空运快递（预付）— 直送 D&S 工厂：High Ridge, MO 63049；按约 17 kg 计费重，"
        "承运 UPS Express／FedEx Priority；含干线运输、旺季燃油附加费与尾板派送", 3),
    "If the Buyer elects to charge": (
        "若买方选择将国际运费计入 D&S 公司快递账号（FedEx／UPS 到付）并提供账号，"
        "第 3 项（$294.80）即时冲抵扣除。", 2),
    "1. Quality compliance: all 11": (
        "1. 质量符合性：符合图纸 16WHL001 Rev 001 的全部 11 条技术说明；严禁使用聚酯型 PU。"
        "PU 配方牌号与胶粘剂体系须在生产前书面确认（图纸说明 2 与 11）。\n"
        "2. 首件：1 件粘接试片（同 316L 钢、同表面处理、同胶、同浇注），附硬度读数与完整 CMM "
        "尺寸报告，按图纸说明 7；每个生产批次留 1 件试片，保存 1 年。\n"
        "3. 证书：随货提供 316/316L 不锈钢芯轴的材质证明（MTR）与 ASTM A967 钝化证书。收到定金并"
        "技术冻结后 16-18 个工作日发货；快递空运在途约 5-8 天。有效期 15 个日历日（至 2026-11-03 失效）。", 6),
    "FREIGHT & SURCHARGES:": (
        "运费与附加费：预付的 USD $294.80 门到门送货费按订舱时的承运人燃油指数与货物重量锁定。"
        "若实际毛重或体积重超过申报的约 17.0 kg，或承运人加收超出所报旺季额度的附加费，"
        "ATS 将在发货前通知买方；超出部分由双方协商解决。\n"
        "清关：DAP 条件不含美国进口关税与税费，包括依 Section 301 适用的任何关税。"
        "发票金额超过 USD 800 最低免税门槛，故货物按正式入境清关；归类、关税、税费及目的地费用"
        "由买方独自承担。\n"
        "知识产权：专用双腔模具仅为 D&S 生产而制造，不得用于为任何第三方制造本零件。\n"
        "文件性质：仅供商务与报关参考，非税务发票，亦非可流通票据。\n"
        "汇率政策：USD 价基于 1 USD = 6.7208 CNY（中国货币网 CFETS 中间价，2026-10-19 09:15，"
        "chinamoney.com.cn），有效期内固定。超出 ±2.0% 区间（6.5864 - 6.8552 CNY）时，"
        "ATS 可在付款前书面重新确认。", 8),
    "Note: Polyester-based polyurethane strictly excluded": (
        "注：严禁使用聚酯型聚氨酯（防止水解）。所有粘接按 ASTM D429 执行。", 1),
    # 单行但过长，走块逻辑（预期行数=1）
    "SAY: UNITED STATES DOLLARS NINE HUNDRED TWENTY-ONE": (
        "大写：美元 玖佰贰拾壹元整（SAY: NINE HUNDRED TWENTY-ONE AND 00/100 ONLY）", 1),
    "ADJUSTED NET TOTAL (FOB Shanghai / Ningbo": (
        "调整后净额（FOB 中国上海／宁波，Incoterms 2020）：$626.20 USD。", 1),
    "Account No. (USD): 127923485732000": (
        "美元账号：127923485732000     开户行：CHINA MERCHANTS BANK, HEAD OFFICE, "
        "SHENZHEN, P.R.CHINA", 1),
    "Official secure payment link": (
        "阿里贸易保障订单的官方安全付款链接由 ATS 直接生成（cooper.c@atstrading.cn）。"
        "付款确认后发货。", 1),
    "Issued for commercial and customs reference purposes only; destination taxes": (
        "仅供商务与报关参考；不含目的地税费。  |  DAP High Ridge, MO 63049, USA（Incoterms 2020）", 1),
}

DOC_TABLES = {
    "quote": (QUOTE_LINE, QUOTE_BLOCK),
    "pi": (PI_LINE, PI_BLOCK),
}


def _font_obj(path: str):
    try:
        return fitz.Font(fontfile=path)
    except Exception:
        return None


def _collect_lines(page):
    """按 y 排序的文本行（含 origin / 字号 / 颜色）。"""
    rows = []
    for blk in page.get_text("dict")["blocks"]:
        for ln in blk.get("lines", []):
            txt = "".join(s["text"] for s in ln["spans"]).strip()
            if not txt:
                continue
            sp = max(ln["spans"], key=lambda s: s["size"])
            rows.append({
                "txt": txt,
                "rect": fitz.Rect(ln["bbox"]),
                "origin": fitz.Point(ln["spans"][0]["origin"]),
                "size": sp["size"],
                "color": sp["color"],
            })
    rows.sort(key=lambda d: (round(d["rect"].y0, 1), d["rect"].x0))
    return rows


def _take_group(rows, idx, n):
    """从 idx 起取同栏、纵向下连续的 n 行。"""
    base = rows[idx]
    group, last = [base], base
    for r in rows[idx + 1:]:
        if len(group) >= n:
            break
        bc = (base["rect"].x0 + base["rect"].x1) / 2
        rc = (r["rect"].x0 + r["rect"].x1) / 2
        same_col = (abs(r["rect"].x0 - base["rect"].x0) <= 2
                    or abs(r["rect"].x1 - base["rect"].x1) <= 2
                    or abs(rc - bc) <= 2)
        gap = r["rect"].y0 - last["rect"].y1
        if same_col and -0.55 * base["size"] <= gap <= 0.75 * base["size"] \
                and r["rect"].y0 > last["rect"].y0:
            group.append(r)
            last = r
    return group


def _rgb(c):
    return ((c >> 16 & 255) / 255.0, (c >> 8 & 255) / 255.0, (c & 255) / 255.0)


def _ink_rect(r):
    """按基线算字符实墨区。

    bbox 是字体度量框（1.377×size），单证明细行行距只有 1.06×size，
    相邻行 bbox 会互相重叠；直接用 bbox 做 redaction 会把上下行的字一起删掉。
    """
    o, s = r["origin"], r["size"]
    return fitz.Rect(r["rect"].x0 - 0.4, o.y - 0.45 * s, r["rect"].x1 + 0.4, o.y + 0.10 * s)


def _fit_size(text, avail, fs, fobj, floor=4.2):
    """把字号压到单行放得下。"""
    while fs > floor:
        w = fobj.text_length(text, fontsize=fs) if fobj else len(text) * fs * 0.92
        if w <= avail:
            break
        fs -= 0.1
    return fs, (fobj.text_length(text, fontsize=fs) if fobj else len(text) * fs * 0.92)


def run_doc(args) -> None:
    try:  # 控制台可能为 GBK，Ø/± 等字符会炸
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    preset = args.preset
    fn_src, fn_dst = DOC_PRESETS[preset]
    src = pathlib.Path(args.src) if args.src else DOC_DIR / fn_src
    dst = pathlib.Path(args.dst) if args.dst else ZH_DOC_DIR / fn_dst
    line_map, block_map = DOC_TABLES[preset]
    fontfile = args.font if pathlib.Path(args.font).exists() else load_font()
    fobj = _font_obj(fontfile)

    doc = fitz.open(str(src))
    stats = {"line": 0, "block": 0, "skip": 0}
    residue: list[str] = []
    warns: list[str] = []

    for pno, page in enumerate(doc):
        W, H = page.rect.width, page.rect.height
        rows = _collect_lines(page)
        erase, ops, used = [], [], set()

        # 1) 整块：前缀定位 → 取 n 行 → 擦除 → 重排
        for prefix, (zh, n) in block_map.items():
            hits = [i for i, r in enumerate(rows) if r["txt"].startswith(prefix)]
            if len(hits) != 1:
                if hits:
                    warns.append(f"p{pno+1} 块前缀命中 {len(hits)} 处：{prefix[:50]}")
                continue
            idx = hits[0]
            group = _take_group(rows, idx, n)
            if len(group) != n:
                warns.append(f"p{pno+1} 块行数不符（预期 {n} 实取 {len(group)}）：{prefix[:50]}")
            rect = group[0]["rect"]
            for g in group[1:]:
                rect |= g["rect"]
            for g in group:
                erase.append(g)
                used.add(id(g))
            ops.append(("block", group[0], rect, zh, group[0]["size"], group[0]["color"]))
            stats["block"] += 1

        # 2) 单行
        for r in rows:
            if id(r) in used:
                continue
            if r["txt"] in line_map:
                zh = line_map[r["txt"]]
                erase.append(r)
                used.add(id(r))
                stats["line"] += 1
                if zh:
                    ops.append(("line", r, r["rect"], zh, r["size"], r["color"]))
            else:
                stats["skip"] += 1
                residue.append(f"p{pno+1} y={r['rect'].y0:6.1f} x={r['rect'].x0:6.1f} "
                               f"sz={r['size']:4.1f} | {r['txt']}")

        if args.dry_run:
            for i, op in enumerate(ops):
                kind, base, rect, zh, sz, _c = op
                print(f"  p{pno+1} #{i:02d} {kind:5s} sz={sz:4.1f} rect="
                      f"({rect.x0:.0f},{rect.y0:.0f},{rect.x1:.0f},{rect.y1:.0f}) | {zh[:40]}")
            continue

        # 3) 一次性擦除（不填色，保留深色底条），再落字
        for r in erase:
            page.add_redact_annot(_ink_rect(r), fill=False, cross_out=False)
        if erase:
            page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,
                                  graphics=fitz.PDF_REDACT_LINE_ART_NONE)

        # 3b) 自检：擦除是否误伤相邻的「保留行」（行距过紧曾把上一行地址吃掉半截）
        kept = page.get_text()
        for r in rows:
            if id(r) in used:
                continue
            if r["txt"][:24] not in kept:
                warns.append(f"p{pno+1} 疑似误删保留行：{r['txt'][:44]}")

        for kind, base, rect, zh, sz, color in ops:
            c = _rgb(color)
            if kind == "line":
                avail = min(max(rect.width * 1.35 + 30, rect.width + 24), W - 30 - rect.x0)
                fs, w = _fit_size(zh, avail, sz, fobj)
                if rect.x1 > W - 55:          # 右对齐行：贴右边缘
                    x = rect.x1 - w
                else:
                    x = rect.x0
                page.insert_text((x, base["origin"].y), zh, fontsize=fs, fontfile=fontfile,
                                 fontname="F0", color=c)
            else:
                box = fitz.Rect(rect.x0, rect.y0 - 0.6, min(rect.x1, W - 26), rect.y1 + 2.5)
                fs = sz
                while fs >= 4.0:
                    rc = page.insert_textbox(box, zh, fontsize=fs, fontfile=fontfile,
                                             fontname="F0", color=c, align=0, lineheight=1.24)
                    if rc >= 0:
                        break
                    fs -= 0.2

        # 4) 页脚灰字戳
        if args.stamp:
            page.insert_text((page.rect.x0 + 34, H - 5.5), args.stamp,
                             fontsize=5.5, fontfile=fontfile, fontname="F0",
                             color=(0.55, 0.55, 0.55))

    if args.dry_run:
        print("—— 未匹配（保留英文/数字）——")
        for s in residue:
            print("  " + s)
        for w in warns:
            print("  [警告] " + w)
        return

    doc.save(str(dst), garbage=3, deflate=True)
    doc.close()
    print(f"saved: {dst}")
    print(f"单行替换 {stats['line']} 处｜整块替换 {stats['block']} 段｜保留原文 {stats['skip']} 行")
    for w in warns:
        print("  [警告] " + w)
    if args.report:
        pathlib.Path(args.report).write_text("\n".join(residue), encoding="utf-8")
        print(f"report: {args.report}")


if __name__ == "__main__":
    main()

