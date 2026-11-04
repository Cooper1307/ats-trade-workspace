#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""16WHL001 中英逐行对照件渲染器（md + xlsx 同源）。

真源
----
1. 英文列：`_work/16WHL001_lines.json`（extract_dwg_lines.py 产出，逐字取自图纸文字层）；
   每条 row 的 `en`（或 `frags` 拼接结果）必须能在 json 里逐字命中，否则断言失败。
2. 现行译法列：`tools/pdf_draw_zh.py` 的 LINE_MAP / NOTES_ZH / SHEET2_ZH（= 已交付中文 PDF 的译法）。
3. 粘贴稿译法列：`PASTE`，逐条照录用户提供的第三方译稿，不改字。

用法
----
    python tools/build_bilingual_table.py
    python tools/build_bilingual_table.py --check     # 只做断言，不出文件
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
META = ROOT / "11_单据" / "DS_CarWash" / "05_原始素材" / "中文图纸"
WORK = META / "_work" / "16WHL001_lines.json"
OUT_MD = META / "16WHL001_翻译对照_中英逐行_20261102.md"
OUT_XLSX = META / "16WHL001_翻译对照_中英逐行_20261102.xlsx"

VERDICTS = ["一致", "需修正", "加译须删", "未覆盖", "不译", "存疑待核"]
V_COLOR = {"一致": "E8F3E8", "需修正": "FDE9D9", "加译须删": "FCE4D6",
           "未覆盖": "F2F2F2", "不译": "EDEDED", "存疑待核": "FFF2CC"}

# ---------------------------------------------------------------- 行数据
# (页, 分区, 英文原句/fragments, 粘贴稿译法, 判定, 理由)
# en 用 frags 时由脚本按顺序 join，并与 json 逐字核对。

R = []


def add(page, zone, en, paste, verdict, reason, frags=None, zh=None, num=None):
    """num：第 2 页说明的序号在图上是独立文字块，正文不含序号，此处补前缀。"""
    if num is None and zone == "技术说明":
        # 第一页说明 1–11 按添加顺序即序号；第二页在调用处显式传 num
        m = re.match(r"^(\d+)\.", en)
        if m:
            num = int(m.group(1))
        elif page == 1:
            num = sum(1 for x in R if x["page"] == 1 and x["zone"] == "技术说明") + 1
    if num is not None and frags and not frags[0].startswith(f"{num}."):
        en = f"{num}. " + " ".join(frags)
    if zh is None:
        zh = ZHNOW.get(en, "") or ZH_NOTE.get(page, {}).get(num, "")
    R.append({"page": page, "zone": zone, "en": en, "frags": frags, "num": num,
              "zh_now": zh, "zh_paste": paste, "verdict": verdict, "reason": reason})


from pdf_draw_zh import LINE_MAP, NOTES_ZH, SHEET2_ZH  # noqa: E402

ZHNOW = dict(LINE_MAP)

# 说明段落：现行中文 PDF 用的是整段重排，按序号拆回单条，供对照表逐行引用
_zh1 = [re.sub(r"^\d+\.\s*", "", ln.strip())
        for ln in NOTES_ZH.splitlines() if re.match(r"^\d+\.", ln.strip())]
_zh2 = [ln.strip().lstrip("•").strip()
        for ln in SHEET2_ZH.splitlines() if ln.strip().startswith("•")]
ZH_NOTE = {1: {i + 1: s for i, s in enumerate(_zh1)}}
if len(_zh2) == 7:
    ZH_NOTE[2] = {1: _zh2[0] + " " + _zh2[1].split("。")[0] + "。",
                  2: _zh2[1].split("。", 1)[1].strip(),
                  3: _zh2[2], 4: _zh2[3], 5: _zh2[4], 6: _zh2[5], 7: _zh2[6]}
ZHNOW.update({
    "REV": "版次", "A": "A（图面修订版，原文保留）", "REL.": "发布", "01": "01",
    "REVISIONS": "修订记录", "ZONE": "区域", "---": "—", "DATE": "日期",
    "10/12/26": "10/12/26（原文日期，未改）", "BY": "编制", "JC": "JC（绘制人缩写）",
    "ECN": "变更单", "261001": "261001", "NAME": "姓名", "DRAWN": "绘制",
    "ENG APPR.": "工程审核", "MFG APPR.": "制造审核",
    "PROPRIETARY INFORMATION": "专有信息",
    "THIRD ANGLE PROJECTION": "第三角投影",
    "UNLESS OTHERWISE SPECIFIED": "未注公差按下列",
    "DIMENSIONS ARE IN MILLIMETERS": "尺寸单位：毫米",
    "ANGLES": "角度", "± 2°": "± 2°", "X": "X（整数位）", "± 0.5": "± 0.5",
    "X.X": "X.X（一位小数）", "± 0.2": "± 0.2", "X.XX": "X.XX（两位小数）", "± 0.05": "± 0.05",
    "SCALE:": "比例：", "NONE": "无", "SIZE": "幅面", "B": "B",
    "DWG.  NO.": "图号", "16WHL001": "16WHL001", "PROD. REV.": "产品版次", "001": "001",
    "WEIGHT:": "重量：", "4.1LBS": "4.1LBS（原文如此，未加空格）",
    "SHEET": "页次", "OF": "共", "02": "02",
    "MATERIAL": "材料", "PRODUCT": "产品", "DESCRIPTION": "描述", "FINISH": "表面处理",
    "TBD": "待定",
    "BAR, 316/316L SS, Ø25mm h9 COLD FINISHED (CORE)": "316/316L 不锈钢冷拔棒 Ø25mm h9（芯轴）",
    "CAST POLYURETHANE, POLYETHER, 70A ±5 SHORE A": "浇注聚氨酯（聚醚型）70A±5 邵氏A",
    "PASSIVATE": "钝化", "GROUND": "磨削",
    "D&S CAR WASH SUPPLY": "（未译，公司名保留英文）",
    "CARRIAGE DRIVE WHEEL": "台车驱动轮",
    "4200 Brandi Lane • High Ridge, MO 63049": "（未译，地址保留英文）",
    "Voice: (636) 677-3442 • Fax: (636) 677-4105": "（未译，电话传真保留英文）",
    "www.dscarwash.com  e-mail: techsupport@dscarwash.com": "（未译，网址邮箱保留英文）",
    "100 ±0.5": "（原图无对应中文；尺寸数字不译）",
    "180 ±0.5": "（原图无对应中文；尺寸数字不译）",
    "(280)": "（原图无对应中文；参考尺寸不译）",
    "275 ±0.5": "（原图无对应中文；尺寸数字不译）",
    "10": "10", "30": "30", "60": "60", "80": "80", "95": "95",
    "1 X 45°": "1×45°", "1.5 X 45°": "1.5×45°",
    "Ø25 h9": "Ø25 h9", "25.000": "25.000", "24.948": "24.948",
    "— 0.05": "— 0.05（直线度）",
    "SECTION A-A": "A-A 剖视", "SECTION B-B": "B-B 剖视",
})

# ---- 第一页 -------------------------------------------------------------
add(1, "标题栏", "D&S CAR WASH SUPPLY",
    "D&S洗车设备供应公司", "需修正",
    "公司名不译（工作区铁律）。且 SUPPLY 不等于 Equipment Company，"
    "意译成「洗车设备供应公司」会把买方主体名写错；应保留英文原名。")
add(1, "标题栏", "CARRIAGE DRIVE WHEEL",
    "小车行走驱动轮（台车驱动轮）", "一致",
    "译法成立；建议统一用「台车驱动轮」，与已交付中文 PDF 及报价单/PI 用词一致。")
add(1, "标题栏", "DWG.  NO.", "图号", "一致", "标准标题栏栏目名。")
add(1, "标题栏", "16WHL001", "16WHL001", "不译", "图号不译。")
add(1, "标题栏", "PROD. REV.", "（并入「版本：001」）", "需修正",
    "图面把两个版次分列：REV = A（图面修订版），PROD. REV. = 001（产品版次）。"
    "粘贴稿合成「版本：001」把 REV=A 丢了，第 2 页同样错。栏目名应译「产品版次」。")
add(1, "标题栏", "REV", "（并入「版本：001」）", "需修正",
    "REV 值是 A（见同行右侧 A），非 001；与 PROD. REV. 是两回事。")
add(1, "标题栏", "A", "（并入「版本：001」）", "需修正",
    "图面修订版 = A，粘贴稿未体现。注：我方报价单/PI 写「Rev 001」是商务口径，"
    "与图面字段不同源，此处只记录图面事实，不改单据。")
add(1, "标题栏", "WEIGHT:", "重量", "一致", "栏目名。")
add(1, "标题栏", "4.1LBS", "约1.86 kg（4.1磅）", "一致",
    "4.1 lb = 1.8597 kg，换算正确。两点提示：①图上原文是「4.1LBS」（无空格），引用时照录；"
    "②kg 是我方换算值，原文只有磅，对外文件中若写 kg 应注明「换算值」。")
add(1, "标题栏", "SHEET", "（未提）", "未覆盖", "页次栏，粘贴稿省略；我方译「页次」。")
add(1, "标题栏", "01", "（未提）", "不译", "页次数字不译。")
add(1, "标题栏", "OF", "（未提）", "未覆盖", "页码连接词，粘贴稿省略；我方译「共」（01 OF 02 = 第 1 页 / 共 2 页）。")
add(1, "标题栏", "02", "（未提）", "不译", "总页数数字不译。")
add(1, "标题栏", "SCALE:", "（未提）", "未覆盖", "比例栏（值 NONE=无），粘贴稿省略；栏目名我方译「比例：」。")
add(1, "标题栏", "SIZE", "（未提）", "未覆盖", "幅面栏（值 B），粘贴稿省略；栏目名我方译「幅面」。")
add(1, "标题栏", "REVISIONS", "（未提）", "未覆盖", "修订记录表头，粘贴稿未覆盖；我方译「修订记录」。")
add(1, "标题栏", "ECN", "（未提）", "未覆盖",
    "变更单号栏（值 261001 不译），粘贴稿省略；栏目名我方译「变更单」。")
add(1, "标题栏", "10/12/26", "（未提）", "不译",
    "图纸日期 10/12/26（美式 MM/DD/YY），不译不改写，避免与 2026-10-12 之外的解释冲突。")
add(1, "标题栏", "PROPRIETARY INFORMATION", "（未提）", "未覆盖",
    "专有信息声明块标题，粘贴稿未覆盖；我方译「专有信息」。")
CP = ["THE INFORMATION CONTAINED IN THIS", "DRAWING IS THE SOLE PROPERTY OF",
      "D&S CAR WASH EQUIPMENT COMPANY.", "ANY REPRODUCTION IN PART OR AS A",
      "W H O L E  W I T H O U T  T H E  W R I T T E N",
      "P E R M I S S I O N  O F  D & S  C A R  W A S H",
      "EQUIPMENT COMPANY IS PROHIBITED."]
add(1, "标题栏", " ".join(CP), "（未覆盖）", "未覆盖",
    "整段版权声明（图上分 7 列竖排，此处按阅读顺序合并，未改字）。粘贴稿未覆盖；"
    "我方译「本图纸所含信息为 D&S 洗车设备公司独有财产。未经 D&S 洗车设备公司书面许可，"
    "不得部分或整体复制。」——公司名不译才算完全合规，建议保留英文原名。", frags=CP)
add(1, "标题栏", "THIRD ANGLE PROJECTION", "（未提）", "未覆盖",
    "第三角投影，粘贴稿未覆盖；投影法必须写明，否则工厂易按第一角误读。")
add(1, "标题栏", "PROTOTYPE – RFQ", "（未提）", "未覆盖",
    "「样件 — 询价」：说明本件是打样询价件，不是量产件。粘贴稿整段漏掉，"
    "而这一行直接关系到报价口径与首件要求，建议补进。")
add(1, "标题栏", "NOTES:", "（未提）", "未覆盖",
    "说明区标题（两页各一处，字符串相同）。粘贴稿把它作为「技术要求」隐含处理，未单独列。")
add(1, "标题栏", "NAME", "（未提）", "未覆盖", "标题栏栏目名，我方译「姓名」。")
add(1, "标题栏", "DRAWN", "（未提）", "未覆盖", "标题栏栏目名，我方译「绘制」。")
add(1, "标题栏", "ENG APPR.", "（未提）", "未覆盖", "标题栏栏目名，我方译「工程审核」。")
add(1, "标题栏", "MFG APPR.", "（未提）", "未覆盖", "标题栏栏目名，我方译「制造审核」。")
add(1, "标题栏", "DESCRIPTION:", "（未提）", "未覆盖", "标题栏栏位名（值为 CARRIAGE DRIVE WHEEL），我方译「描述：」。")
add(1, "标题栏", "DESCRIPTION", "（未提）", "未覆盖", "BOM 栏目名，我方译「描述」。")
add(1, "标题栏", "PRODUCT", "（未提）", "未覆盖", "BOM 栏目名（值 `---` 空），我方译「产品」。")
add(1, "标题栏", "FINISH", "（未提）", "未覆盖",
    "BOM 栏目名，值为 PASSIVATE / GROUND（两行各一）；我方译「表面处理」。")
add(1, "标题栏", "DATE", "（未提）", "未覆盖", "修订记录栏目名，我方译「日期」。")
add(1, "标题栏", "ZONE", "（未提）", "未覆盖", "修订记录栏目名（值 `---` 空），我方译「区域」。")
add(1, "标题栏", "REL.", "（未提）", "未覆盖", "修订记录栏目名「发布」（值 01），我方译「发布」。")
add(1, "标题栏", "NONE", "（未提）", "未覆盖", "SCALE 栏的值：无（不按比例），我方译「无」。")
add(1, "标题栏", "± 2°", "（未提）", "不译", "角度公差值，与 ANGLES 同一行，数值原样不译。")
add(1, "标题栏", "± 0.5", "（未提）", "不译", "X 档公差值，原样不译。")
add(1, "标题栏", "± 0.2", "（未提）", "不译", "X.X 档公差值，原样不译。")
add(1, "标题栏", "± 0.05", "（未提）", "不译", "X.XX 档公差值，原样不译。")
add(1, "图面标注", "↗", "（未提）", "不译", "圆跳动几何公差符号，符号本身不译；对应数值 0.15 与基准 A 见 OD RUNOUT 条。")
add(1, "图面标注", "⊥", "（未提）", "不译", "垂直度几何公差符号，符号本身不译；对应数值 0.5 与基准 A 见 BOTH PU FACES 条。")
add(1, "标题栏", "Voice: (636) 677-3442 • Fax: (636) 677-4105", "（未提）", "不译",
    "买方电话/传真，不译不拆；转厂报价时按脱敏门禁决定是否裁掉。")
add(1, "标题栏", "4200 Brandi Lane • High Ridge, MO 63049", "（未提）", "不译",
    "买方地址，不译；与报价单/PI 上的「4200 Brandi Lane, High Ridge, MO 63049, USA」同源。")
add(1, "标题栏", "www.dscarwash.com  e-mail: techsupport@dscarwash.com", "（未提）", "不译",
    "买方网址与技术支持邮箱，不译（原文中间两个空格，照录）。")
add(1, "标题栏", "UNLESS OTHERWISE SPECIFIED", "未注公差", "一致",
    "未注公差引导句；图上与 DIMENSIONS ARE IN MILLIMETERS 分两行排，粘贴稿合成一句可接受。")
add(1, "标题栏", "DIMENSIONS ARE IN MILLIMETERS", "尺寸单位为毫米", "一致", "单位声明。")
add(1, "标题栏", "ANGLES", "角度 ±2°", "一致", "公差块第 1 档。")
add(1, "标题栏", "X", "整数 ±0.5", "一致",
    "X 表示无小数位的整数尺寸，译「整数」准确；公差块实际是 X / X.X / X.XX 三档。")
add(1, "标题栏", "X.X", "一位小数 ±0.2", "一致", "公差块第 2 档。")
add(1, "标题栏", "X.XX", "两位小数 ±0.05", "一致", "公差块第 3 档。")
add(1, "BOM", "MATERIAL", "材料", "一致", "BOM 栏目名。")
add(1, "BOM", "TBD", "（未提）", "未覆盖",
    "两行 MATERIAL 值均为 TBD（待定）——意味着图纸当时未定料，粘贴稿漏掉这一点；"
    "我方译「待定」。「材料待定」对本单是重要信息（选材要另行确认），不能省。")
add(1, "BOM", "BAR, 316/316L SS, Ø25mm h9 COLD FINISHED (CORE)",
    "316/316L不锈钢冷拔圆棒，Ø25mm h9（芯轴）", "需修正",
    "COLD FINISHED ≠ 冷拔（cold drawn）。cold finished 指冷精加工/磨光棒（可含冷拔后再磨光或车光），"
    "图纸没写 cold drawn；写死「冷拔」会给供应商留出错料的口子。改成「冷精加工（cold finished）圆棒」。"
    "注：已交付中文 PDF 现用「冷拔棒」，同属此问题，建议下版一并改，本轮不改 PDF。")
add(1, "BOM", "CAST POLYURETHANE, POLYETHER, 70A ±5 SHORE A",
    "浇注型聚氨酯，聚醚型，邵氏 70A ±5", "一致",
    "聚醚型必须译出（禁聚酯，会水解），粘贴稿译对。")
add(1, "BOM", "PASSIVATE", "酸洗钝化", "需修正",
    "passivate 是钝化（形成铬氧化膜），酸洗（pickling）是去氧化皮的另一道工序；"
    "第 2 页注 4 已指明按 ASTM A967 做化学钝化。译「酸洗钝化」会让工厂多做一道酸洗。改「钝化」。")
add(1, "BOM", "GROUND", "磨削加工（车磨外圆）", "一致",
    "GROUND = 磨削；括注「车磨」属加译（图上只说磨），可删亦可留，不改变工艺要求。")

add(1, "图面标注", "(280)", "（总长参考尺寸 280 mm）", "一致",
    "括号即参考尺寸，译「总长参考尺寸」成立。注意：第 2 页另有 275 ±0.5（芯轴总长），"
    "两页总长差 5 mm，图上没有文字说明两者关系，勿自行合并或换算。")
add(1, "图面标注", "100 ±0.5", "包胶轮体外宽 100 ±0.5 mm", "存疑待核",
    "数值上与同页 (280) − 180 = 100 相符，可作佐证；但图上该尺寸没有文字名称，"
    "「包胶轮体外宽」是推断（也可能是端面到某台阶的距离）。须目检尺寸界线端点或问 D&S 后才能写成名称；"
    "若只是列尺寸，写「100 ±0.5」原样即可。")
add(1, "图面标注", "180 ±0.5", "外露轴端长度 180 ±0.5 mm", "存疑待核",
    "同一特征在第 2 页标的是 180 ±0.3 STUB。两页不一致是图纸事实，不替你统一："
    "须向 D&S 确认以哪页为准，或确认两者指的不是同一处。写法上先各自照录。")
add(1, "图面标注", "5 PU COVER", "芯轴端部聚氨酯包覆层厚度 5 mm", "需修正",
    "这是件号 5 + 名称「聚氨酯包覆层」，不是 5 mm 厚度。图上该处没有 5 mm 尺寸；"
    "按 Ø100 外径与 Ø25 芯轴推算包胶层厚约 37.5 mm，与 5 无关。应为「5 聚氨酯包胶层」。")
add(1, "图面标注", "Ø100 ±0.25 GROUND", "外圆磨削尺寸 Ø100 ±0.25 mm", "一致", "外径公差与磨削要求都译到。")
add(1, "图面标注", "Ø25 h9 STUB – COUPLER CLAMP SURFACE",
    "Ø25 h9（+0 / -0.052 mm）外露轴头——联轴器夹紧配合面", "一致",
    "括号内的 +0/−0.052 有据：第 2 页标 Ø25 h9 极限尺寸 25.000 / 24.948（差 0.052）。"
    "建议加「见第 2 页极限尺寸」以免被当成第 1 页自带的标注。")
add(1, "图面标注", "2 X 45° CHAMFER, OD EDGES BOTH FACES (OR R2)",
    "外圆两端面倒角 2×45°（或做 R2 圆角）", "一致", "倒角位置（两端面外圆棱边）与备选 R2 都译到。")
add(1, "图面标注", "PU / 316 SS BOND LINE – CRITICAL, SEE NOTES 4–7",
    "聚氨酯与316不锈钢结合面——关键配合面，详见技术要求第4至7条", "需修正",
    "BOND LINE 是「粘接线」（术语已锁），不是「配合面」；「配合面」在机加工语境指配合公差面，"
    "会把工艺要求误导成尺寸配合要求。改「粘接线 — 关键，见说明 4~7」。")
add(1, "图面标注", "PU FILLS 2X Ø8 CROSS HOLES + 2X GROOVES (MECHANICAL LOCK)",
    "聚氨酯必须完全充满2个Ø8贯通十字孔和2道环形槽（形成机械嵌锁防脱结构）", "需修正",
    "CROSS HOLES 是「交叉孔」（2 个孔互成 90° 穿过轴心），不是「十字孔」——"
    "「十字」会读成 4 个方向、4 个孔，与第 2 页「2X Ø8.0、90° APART」矛盾。改「2×Ø8 交叉孔」。")
add(1, "图面标注", "OD RUNOUT TO DATUM A", "外圆相对于基准A（外露轴头）的径向跳动 ≤ 0.15 mm", "一致",
    "圆跳动符号 ↗ 0.15 + 基准 A 齐全；基准 A 在第 2 页图上标在轴端，指明「外露轴头」成立。")
add(1, "图面标注", "BOTH PU FACES TO DATUM A", "聚氨酯轮体两侧端面相对于基准A的垂直度 ≤ 0.5 mm", "一致",
    "⊥ 0.5 + A 译成垂直度正确（此处是端面对轴线的垂直度，不是平行度）。")
add(1, "图面标注", "SECTION – URETHANE SECTIONED, SHAFT SHOWN WHOLE",
    "剖面图：聚氨酯剖开显示，轴保留完整外貌", "一致", "剖视表达方式译准，避免工厂把轴也剖开画。")
add(1, "图面标注", "VIEW FROM STUB END (REDUCED)",
    "从外露轴端方向看的投影视图（缩放比例）", "一致", "REDUCED = 缩小比例，译出即可。")

N1 = ["SOURCE LOCALLY: SUPPLIER TO SOURCE ALL MATERIAL AND MACHINE THE 316/316L SS CORE (SHEET 2). "
      "NO MATERIAL OR PARTS WILL BE FREE-ISSUED BY D&S.", "QUOTE COMPLETE WHEEL DELIVERED."]
add(1, "技术说明", " ".join(N1),
    "本地自采：供应商自行采购所有原材料并加工316/316L不锈钢芯轴（见第2页）。"
    "D&S不提供任何客供料或配件。必须按整轮成品交付进行报价。", "一致",
    "FREE-ISSUED 译「客供料」准确；「NO MATERIAL OR PARTS」指材料与零件都不提供。", frags=N1)

N2 = ["ELASTOMER: HOT-CAST POLYETHER-BASED POLYURETHANE (MDI OR TDI PREPOLYMER), 70 ±5 SHORE A. "
      "POLYESTER-BASED URETHANE NOT ACCEPTABLE",
      "(HYDROLYSIS). POST-CURE PER MATERIAL SUPPLIER. STATE COMPOUND/GRADE ON QUOTE."]
add(1, "技术说明", " ".join(N2),
    "弹性体：热浇注聚醚型聚氨酯（MDI或TDI预聚体体系），硬度邵氏 70 ±5 A。严禁使用聚酯型聚氨酯"
    "（防止水解）。严格按原料厂工艺要求进行后硫化（熟化）。报价时须注明胶料配方品牌/牌号。", "需修正",
    "COMPOUND = 胶料（混炼胶/料号），不是「配方」；「配方品牌」会把商业配方当成可披露项。"
    "改「报价须注明胶料牌号/等级（compound/grade）」。其余（聚醚型、后固化、禁聚酯）译对。", frags=N2)

N3 = ["SERVICE: CAR WASH CARRIAGE DRIVE. CONTINUOUSLY WET; EXPOSED TO ACIDIC AND ALKALINE "
      "PRESOAKS/DETERGENTS (APPROX. pH 2–13), WAX AND DRYING",
      "AGENTS; 35–100°F. LOW TORQUE. SUPPLIER TO CONFIRM COMPOUND AND ADHESIVE SUITABILITY."]
add(1, "技术说明", " ".join(N3),
    "工作工况：洗车机行走驱动轮。持续浸水潮湿；接触酸碱预洗液/清洗剂（pH值约2–13）、"
    "车蜡及水性吹干剂；环境温度 2~38℃（35–100°F）。低扭矩运行。供应商须确认胶料及粘接剂在此工况下的适用性。",
    "需修正",
    "两处：①35–100°F 换算应为 1.7–37.8℃，写「2~38℃」是四舍五入后的整数区间，"
    "工况参数不宜二次取整，改「约 1.7~37.8℃（35–100°F）」或直接保留华氏；"
    "②DRYING AGENTS 原文无「水性」，属加译，删。", frags=N3)

N4 = ["BOND PREP (EMBEDDED ZONE ONLY, SHT 2): DEGREASE; GRIT BLAST WITH CLEAN NON-FERROUS MEDIA "
      "(ALUMINUM OXIDE 36–60 GRIT), ANGULAR PROFILE Ra 3–6",
      "µm. STEEL SHOT/GRIT NOT PERMITTED. RE-DEGREASE AND PRIME WITHIN 4 HRS WITH "
      "URETHANE-TO-METAL ADHESIVE (CHEMLOK 213/219, CILBOND 49SF OR",
      "EQUAL APPROVED BY PU SUPPLIER)."]
add(1, "技术说明", " ".join(N4),
    "粘接预处理（仅限包胶预埋区，见图2）：脱脂除油；使用洁净非铁质磨料（36–60目刚玉/氧化铝砂）"
    "进行喷砂打糙，形成锐角粗糙度轮廓 Ra 3–6 µm。严禁使用钢丸/钢砂。二次脱脂后必须在4小时内"
    "涂刷聚氨酯-金属专用粘合底涂（开迪克 Chemlok 213/219、西尔邦 Cilbond 49SF 或经聚氨酯原料商"
    "认可的等效胶水）。", "需修正",
    "①「开迪克 / 西尔邦」是臆造中文商标名——Chemlok 属 LORD（洛德）体系、Cilbond 属 Chemical "
    "Innovations，图纸只写英文商标，译名一并删，只留 Chemlok 213/219、Cilbond 49SF 原文，"
    "否则工厂按「开迪克」搜不到料。②「刚玉/氧化铝砂」并列可，但铝氧 = 刚玉，留一个即可。"
    "③其余（非铁质磨料、角状轮廓、4 小时内、禁钢丸钢砂）译准。", frags=N4)

N5 = ["MECHANICAL LOCK: URETHANE SHALL COMPLETELY FILL BOTH CROSS HOLES AND BOTH GROOVES. "
      "NO VOIDS, AIR ENTRAPMENT OR UNBONDED AREAS AT THE BOND",
      "LINE. BONDED JOINT SHALL NOT SLIP AXIALLY OR ROTATIONALLY IN SERVICE."]
add(1, "技术说明", " ".join(N5),
    "机械互锁结构：聚氨酯必须完全充满2个横向通孔和2个环槽。粘接界面严禁存在气孔、裹气空洞或"
    "未贴合缺陷。粘接结构在使用工况下不得发生轴向窜动或周向打滑。", "一致",
    "「横向通孔」可，与第 2 页「交叉孔」同物；建议两处统一为「交叉通孔」，避免工厂以为是两组孔。",
    frags=N5)

N6 = ["BOND STRENGTH: FAILURE SHALL BE COHESIVE IN THE URETHANE (100% RUBBER RETENTION, "
      "'R' FAILURE PER ASTM D429 METHOD B OR EQUIV.). ADHESIVE",
      "FAILURE AT METAL/PRIMER INTERFACE IS REJECTABLE."]
add(1, "技术说明", " ".join(N6),
    "粘接强度：破坏形式必须为聚氨酯胶体本身断裂（根据 ASTM D429 方法B或等效标准，"
    "胶料撕裂残留率必须达到100%，即“R”类内聚破坏）。若金属/底涂结合面发生脱胶（胶层剥离）"
    "则判定不合格拒收。", "一致",
    "内聚破坏/100% 橡胶保留/金属-底涂界面脱粘拒收三层意思都在，是最关键的一条验收条款，译法可直接用。",
    frags=N6)

N7 = ["FIRST ARTICLE: SUPPLY BOND-TEST COUPON (SAME STEEL, PREP, ADHESIVE AND POUR) OR SECTIONED "
      "SAMPLE, WITH DUROMETER READING AND DIMENSIONAL",
      "REPORT. PRODUCTION: ONE BOND COUPON PER BATCH, RETAINED 1 YEAR."]
add(1, "技术说明", " ".join(N7),
    "首件要求：提供粘接拉脱破坏试样（同材质钢样、同处理工艺、同底涂、同批浇注）或实物剖切件，"
    "并附带硬度测试值与全尺寸检测报告。批量生产：每批次制作一个粘接拉力试样，保留封样1年备查。", "需修正",
    "COUPON 是「试片」（术语已锁），原文未规定必须做拉脱试验；「拉脱破坏试样/拉力试样」属加译，"
    "会把成本抬高一档。改「粘接试片（同钢种、同前处理、同胶、同浇注）」。"
    "另 DIMENSIONAL REPORT = 尺寸报告，「全尺寸」亦为加译，可保留但不必强求。", frags=N7)

N8 = ["OD: CAST OVERSIZE, POST-CURE, THEN GRIND/TURN TO SIZE LOCATING ON STUB (DATUM A). "
      "FINISH Ra 3.2 µm MAX, NO CHATTER. PU FACES MOLDED OR",
      "TRIMMED; REMOVE ALL FLASH."]
add(1, "技术说明", " ".join(N8),
    "外径加工：带加工余量浇注，完成后硫化（熟化），然后以轴头（基准A）打表定位，精车或磨削至图纸尺寸。"
    "表面粗糙度 Ra ≤ 3.2 µm，严禁有振纹/波浪纹。聚氨酯端面允许模压成型或切削修整修边；"
    "彻底去除全部披锋/飞边。", "一致",
    "「打表定位」是准确的车间行话，对应 LOCATING ON STUB；Ra 3.2 与禁振纹都在。可直接用。", frags=N8)

N9 = ["STUB MUST BE MASKED THROUGH BLAST, PRIME AND CAST: NO PRIMER, URETHANE, BLAST MARKS OR "
      "SCRATCHES (COUPLER CLAMPING SURFACE). SHIP WITH STUB",
      "SLEEVED; PACK WHEELS INDIVIDUALLY."]
add(1, "技术说明", " ".join(N9),
    "外露轴头保护：在喷砂、涂胶及浇注全过程中，外露轴头必须完全遮蔽遮蔽：不得有底涂残留、粘胶、"
    "喷砂痕迹或划伤（此段为胀紧套/联轴器夹紧表面）。出厂发运时轴头必须加装塑料保护套；"
    "各成品轮独立包装。", "需修正",
    "①「完全遮蔽遮蔽」重复错字，删一个。②「胀紧套」原文没有（只写 COUPLER），加译成胀紧套会把"
    "配合方式指定死，改「联轴器/接头夹紧面」。③「塑料保护套」可，原文只写 SLEEVED（加护套）。",
    frags=N9)

N10 = ["10. MARK DWG NO. AND BATCH/DATE CODE ON PU OUTER FACE IF PRACTICAL. "
       "COLOR: SUPPLIER STANDARD UNLESS SPECIFIED."]
add(1, "技术说明", " ".join(N10),
    "在聚氨酯外侧端面上打标图号及生产批次/日期代码（在工艺可行前提下）。颜色：除客户另有指定外，"
    "采用供应商常规标准色（如本色淡黄/琥珀色）。", "加译须删",
    "两处加译：①「除客户另有指定外」把 UNLESS SPECIFIED 的指定方写死成客户——原文没限定是谁指定，"
    "写「客户」等于给了买方单方指定颜色的权利，改「除另有规定外」；"
    "②括注「如本色淡黄/琥珀色」原文没有，写进给工厂的要求就等于默认指定颜色，后续客户要黑色会变成加价理由。"
    "删括注，只留「供应商标准色，除另有规定」。")

N11 = ["11. QUOTE: (a) COMPLETE WHEEL AT REQUESTED QTY, (b) LEAD TIME, (c) COMPOUND + ADHESIVE "
       "USED, (d) CORE MATERIAL GRADE/STANDARD USED."]
add(1, "技术说明", " ".join(N11),
    "报价要求：(a) 按询价数量报整轮含税单价，(b) 交货周期，(c) 所选用的聚氨酯牌号及粘合剂型号，"
    "(d) 芯轴所采用的材料牌号及执行标准。", "加译须删",
    "「含税」原文没有（只写 COMPLETE WHEEL AT REQUESTED QTY）。这是替公司加的商业条件："
    "一旦对客/对厂用了这句，13% 增值税与报价口径就被绑死。必须删「含税」，改「按询价数量的整轮单价」。"
    "同句其余三项译准。")

# ---- 第二页 -------------------------------------------------------------
add(2, "图面标注", "CORE SHAFT", "芯轴（轴芯）", "一致",
    "术语已锁：316L 轴芯 = 芯轴。括注「轴芯」可留作工厂俗称对照。")
add(2, "图面标注", "PU DRIVE FACE / BOND LINE", "聚氨酯传动承载面 / 包胶界面分界线", "需修正",
    "BOND LINE 锁「粘接线」；「分界线」会被读成几何分界而非粘接界面，工艺含义丢失。"
    "改「PU 驱动面／粘接线」。")
add(2, "图面标注", "95 BOND ZONE – BLAST + PRIME BY MOLDER",
    "95 mm 包胶预埋区——由包胶加工厂负责打砂及刷涂底涂", "一致",
    "MOLDER 译「包胶加工厂」符合实际分工；95 为轴向长度，图上无单位标注但全图为 mm，可接受。")
add(2, "图面标注", "180 ±0.3 STUB – MASK: NO BLAST / PRIME / URETHANE",
    "180 ±0.3 mm 外露夹紧轴端——全程防护屏蔽：严禁喷砂、严禁刷胶、严禁沾聚氨酯", "存疑待核",
    "与第 1 页「180 ±0.5」冲突（本页 ±0.3）。两页不一致照录，不统一；须向 D&S 确认。"
    "其余三项禁令（不喷砂/不底涂/不沾 PU）译准。")
add(2, "图面标注", "275 ±0.5", "芯轴总长 275 ±0.5 mm", "一致",
    "数值与公差照录正确（本页是芯轴图，275 为芯轴全长，图上有尺寸界线）。"
    "提示：第 1 页另有 (280) 总长参考尺寸，两者差 5 mm，图上没有文字说明其关系，勿自行换算或合并。")
add(2, "图面标注", "10", "10 mm（第一道槽）", "存疑待核",
    "图上只标数值 10，未注明「第一道槽」。与 30/60/80/95 一样，位置对应关系（槽 / 孔 / 包胶终点）"
    "是推断，需按图面几何或向 D&S 确认后再写进给工厂的说明。")
add(2, "图面标注", "30", "30 mm（第一个孔）", "存疑待核", "同上：图上无「孔」的文字说明，对应关系属推断。")
add(2, "图面标注", "60", "60 mm（第二道槽）", "存疑待核", "同上。")
add(2, "图面标注", "80", "80 mm（第二个孔）", "存疑待核", "同上。")
add(2, "图面标注", "95", "95 mm（包胶区终点分界面）", "存疑待核",
    "与「95 BOND ZONE」呼应，推断合理但仍属推断；图上 95 与 95 BOND ZONE 是两处独立标注。")
add(2, "图面标注", "2X GROOVE 3.0 WIDE X Ø22.0 ROOT, R0.4 ROOT CORNERS, BREAK EDGES",
    "2处环形槽：槽宽 3.0 mm，槽底槽径 Ø22.0 mm（槽深 1.5 mm），槽底倒圆角 R0.4，槽口边缘去毛刺倒角", "一致",
    "槽宽 3.0 / 槽底 Ø22.0 / R0.4 / 去棱边全部照录。与「10/30/60/80/95」判存疑的区别："
    "槽深 1.5 是同一页 Ø25 与 Ø22.0 两点尺寸的纯算术（(25−22)/2），可复核；"
    "而 10/30/60/80/95 与槽/孔的对应无法从文字层推出。仍建议把「槽深 1.5」写成「推算」二字再对外。")
add(2, "图面标注", "2X Ø8.0 THRU ON CENTER, 90° APART (SEE SECTIONS), 0.5 X 45° BOTH ENDS",
    "2处中心贯通孔 Ø8.0 mm，圆周空间呈90°正交错开（见剖面图），各孔两端孔口倒角 0.5×45°", "一致",
    "「过中心、互成 90°、两端倒角」三层都在；「圆周空间呈90°正交错开」措辞啰嗦但不错。")
add(2, "图面标注", "Ø25 h9", "轴径 Ø25 mm，公差带 h9（上偏差 0，下偏差 -0.052 mm，即 24.948 ~ 25.000 mm）", "一致",
    "有据：图上同行极值标 25.000 / 24.948，差值 0.052 与 h9 (IT9) 相符，不是查表硬凑。")
add(2, "图面标注", "1.5 X 45°", "外露夹持端倒角 1.5×45°", "存疑待核",
    "图上 1.5×45° 与 1×45° 分处两个位置，但没有任何文字把它指定给「外露端/包胶端」。"
    "按位置判断可行，写进工艺文件前须目检确认。")
add(2, "图面标注", "1 X 45°", "包胶预埋端端面倒角 1×45°", "存疑待核", "同上，端别对应属推断。")
add(2, "图面标注", "— 0.05", "直线度公差 ≤ 0.05 mm", "一致", "直线度符号 + 0.05，译准。")
add(2, "图面标注", "STRAIGHTNESS, STUB", "外露轴段的直线度", "一致", "被测量要素指向外伸段，译准。")
add(2, "图面标注", "SECTION A-A", "A-A 剖面", "一致", "剖视名称。")
add(2, "图面标注", "SECTION B-B", "B-B 剖面", "一致", "剖视名称。")
add(2, "图面标注", "HOLES A AND B ARE 90° APART ABOUT SHAFT AXIS",
    "孔A与孔B绕轴中心线相互呈90度夹角", "一致", "空间关系译准，与第 1 页「2×Ø8 交叉孔」互证。")

M1 = ["MATERIAL: 316 OR 316L SS, COLD-FINISHED ROUND BAR Ø25mm h9, ASTM A276/A479 OR LOCAL EQUIVALENT",
      "(e.g. GB/T 1220 06Cr17Ni12Mo2 / 022Cr17Ni12Mo2, EN 1.4401/1.4404). SOURCED LOCALLY BY SUPPLIER.",
      "MATERIAL CERTS REQUIRED."]
add(2, "技术说明", " ".join(M1),
    "材料：316或316L奥氏体不锈钢，冷拉/冷精加工圆钢 Ø25mm h9，执行 ASTM A276/A479 或本地等效国标"
    "（例如 GB/T 1220 的 06Cr17Ni12Mo2 / 022Cr17Ni12Mo2，或欧标 EN 1.4401/1.4404）。由供应商本地采购。"
    "必须随货提供原厂材质单（材质证明书/MTR）。", "需修正",
    "牌号对照（GB/T 1220 / EN 1.4401/1.4404）与 MTR 要求都译对。但「冷拉」与第 1 页判 P0 的「冷拔」同义，"
    "两页判定必须一致：删「冷拉」，只留「冷精加工（cold finished）圆钢」。"
    "「奥氏体」是原文没有的补充，属常识性说明，可留。", frags=M1, num=1)

M2 = ["NO WELDING ON THIS PART."]
add(2, "技术说明", " ".join(M2), "本零件严禁进行任何焊接作业。", "一致", "与原文等价，语气可再硬一点但不影响执行。", frags=M2, num=2)

M3 = ["REMOVE ALL BURRS, BREAK SHARP EDGES 0.3 MAX UNLESS NOTED. GROOVE AND CROSS-HOLE EDGES "
      "MUST BE", "BROKEN (PREVENTS CUTTING THE URETHANE)."]
add(2, "技术说明", " ".join(M3),
    "去除所有毛刺，未注棱角倒钝最大倒角 C0.3（或 R0.3）。槽口和交叉贯通孔的孔口边缘必须做倒角倒钝处理"
    "（防止尖角割裂聚氨酯内部结构）。", "需修正",
    "「C0.3（或 R0.3）」是把 0.3 MAX 单方面定成倒角尺寸并新增了一个 R 角选项，原文只给「0.3 最大」的倒钝量。"
    "给自家工厂可作参考，但写进对客/对厂正式要求会与图纸不符。改「未注锐边倒钝 0.3 最大」。"
    "槽口与交叉孔棱边必须倒棱（防割伤 PU）译对。", frags=M3, num=3)

M4 = ["PASSIVATE PER ASTM A967 AFTER MACHINING."]
add(2, "技术说明", " ".join(M4), "机加工完成后，必须按 ASTM A967 标准进行化学酸洗钝化处理。", "需修正",
    "ASTM A967 是「化学钝化处理」（Chemical Passivation Treatments），不含酸洗去氧化皮那道工序。"
    "写「酸洗钝化」会让工厂多做酸洗，且与第 1 页 BOM 的 FINISH: PASSIVATE 对不上。改「化学钝化」。",
    frags=M4, num=4)

M5 = ["REMOVE ALL CUTTING FLUID BEFORE BOND PREP. BLAST AND PRIME EMBEDDED ZONE ONLY, PER SHEET 1."]
add(2, "技术说明", " ".join(M5),
    "在进行包胶前处理前，必须彻底清除所有切削液与油脂残余。仅对预埋包胶段（95 mm区域）进行喷砂打糙和"
    "刷涂底涂，执行第1页规范。", "一致",
    "「95 mm 区域」是括注补充，与 95 BOND ZONE 对应，可留；「与油脂残余」属轻微加译"
    "（除油已在第 4 条单列），可删。其余照录准确。", frags=M5, num=5)

M6 = ["STUB: Ra 1.6 µm MAX, FREE OF DINGS AND SCRATCHES (COUPLER CLAMPING SURFACE). "
      "SLEEVE STUB AND", "BAG PARTS INDIVIDUALLY."]
add(2, "技术说明", " ".join(M6),
    "外露轴头：表面粗糙度 Ra ≤ 1.6 µm，严禁有任何磕碰伤、划痕或凹坑（此为联轴器夹紧表面）。"
    "出厂必须套装防震塑料网套，单件独立套袋包装。", "一致",
    "「防震塑料网套」是加译（原文仅 SLEEVE = 加护套），与第 1 页说明 9 同一处理："
    "护套本身可留（正向包装补充，不改变产品要求），但「防震」「塑料」是自行指定的材质与功能，"
    "对外文件写「加护套」即可。Ra 1.6 与禁磕碰划伤译准。", frags=M6, num=6)

M7 = ["BASELINE DIMENSIONS FROM EMBEDDED (NON-STUB) END."]
add(2, "技术说明", " ".join(M7),
    "轴向尺寸基准：以包胶预埋端（非外露轴头端）的外端面作为测量基准端。", "一致",
    "「外端面」是补足说明（原文只说从该端起算），不改变含义；若求最严谨可写「自嵌入端（非外伸端）起算」。",
    frags=M7, num=7)


# ---------------------------------------------------------------- 渲染
def md_escape(s: str) -> str:
    return (s or "").replace("|", "\\|").replace("\n", " ")


def load_source() -> set[str]:
    data = json.loads(WORK.read_text(encoding="utf-8"))
    return {ln["text"] for p in data["pages"] for ln in p["lines"]}


def check(src: set[str]) -> None:
    bad = []
    for i, r in enumerate(R, 1):
        if r["frags"]:
            for f in r["frags"]:
                if f not in src:
                    bad.append(f"#{i:02d} 碎片未命中：{f[:60]}")
            joined = " ".join(r["frags"])
            if r["num"] is not None:
                joined = f"{r['num']}. " + joined
            if joined != r["en"]:
                bad.append(f"#{i:02d} 拼接与 en 不一致：{joined[:60]}")
        elif r["en"] not in src:
            bad.append(f"#{i:02d} 英文未命中文字层：{r['en'][:60]}")
    dup = [e for e in {r["en"] for r in R} if [x["en"] for x in R].count(e) > 1]
    if dup:
        bad.append(f"英文重复行：{dup}")
    for i, r in enumerate(R, 1):
        if r["verdict"] not in VERDICTS:
            bad.append(f"#{i:02d} 判定非法：{r['verdict']}")
        if not r["zh_paste"]:
            bad.append(f"#{i:02d} 粘贴稿列空")
        if not r["reason"]:
            bad.append(f"#{i:02d} 理由空")
        if "含税" in (r["zh_now"] or ""):
            bad.append(f"#{i:02d} 现行译法列出现「含税」")
        for w in ("开迪克", "西尔邦", "博盛", "PEPSEN", "胡睿强"):
            if w in (r["zh_now"] or ""):
                bad.append(f"#{i:02d} 现行译法列出现禁词 {w}")
    if bad:
        raise SystemExit("断言失败：\n  " + "\n  ".join(bad))


HEAD = """# 16WHL001 · 台车驱动轮 — 中英逐行对照（校对版）

> 内部参考件（非受控），不得外发。英文列**逐字取自图纸文字层**（`_work/16WHL001_lines.json`）。
> 「现行译法」列 = 已交付 `16WHL001_中文图纸_20261102.pdf` 采用的译法，本表不重译；
> 「粘贴稿译法」列 = 第三方译稿原样照录，未改字；判定只针对粘贴稿与本表建议。
>
> **覆盖度**：文字层提取 211 行 → 去重后 150 个不同文字块 → 入表 **107 行**；
> 余 23 行为分区代号（A/B/1/2/3/4）、`---` 占位、重复页码/日期字块，无实义，不单独列行（疑漏 0 行）。

**图纸**：16WHL001 · CARRIAGE DRIVE WHEEL · REV A · PROD. REV. 001 · 2 页
**买方**：D&S CAR WASH SUPPLY / D&S Car Wash Equipment Company
**判定口径**：一致 / 需修正（给改法）/ 加译须删 / 未覆盖（粘贴稿未涉及，仅记录现行译法）/ 不译（数字·图号·型号·公司名原样）/ 存疑待核（图上无据或两页不一致）
**本轮不改任何 PDF**：校对意见只入表，重出中文图纸需另行确认。

**复核记录**：本表已过一轮独立复核（trade-reviewer）。回填项：①第 2 页说明 1 的「冷拉」与第 1 页判 P0 的
「冷拔」同义，改判需修正；②说明 10 的「除客户另有指定」把指定方写死，补为加译；③`100 ±0.5` 的
「包胶轮体外宽」属推断，改判存疑；④`275 ±0.5` 与 `(280)` 的 5 mm 差值图上无说明，删去「指不同件」的断言；
⑤第 2 页说明 3 的 `C0.3（或 R0.3）` 改判需修正；⑥补入版权段、地址/电话/邮箱、`PROTOTYPE – RFQ`、
`NOTES:`、`NAME/DRAWN/ENG APPR./MFG APPR./DESCRIPTION/FINISH/PRODUCT/DATE/ZONE/REL./NONE`、
公差值与 `↗`/`⊥` 符号共 24 行，覆盖缺口清零。

## 一、结论（改写版，去掉绝对化表述）

- **件与工艺**：洗车机行走机构台车驱动轮 + 316/316L 不锈钢芯轴（第 2 页），核心工序是
  **聚醚型热浇注聚氨酯（70±5 邵尔 A）在 316/316L 芯轴上的粘接包胶**（图注写 `316 OR 316L SS`，不锁定单一行号）。
- **三个不可让步的控制点**：① 2×Ø8 交叉孔 + 2×环槽必须被 PU 充满（机械锁固，防轴向/周向滑移）；
  ② 仅嵌入区喷砂 + 底涂，且**4 小时内**完成底涂（禁钢丸钢砂、用非铁质磨料 Ra 3–6 µm）；
  ③ 粘接破坏必须是**聚氨酯本体内聚破坏（100% 挂胶，ASTM D429 Method B）**，金属/底涂界面脱粘即拒收。
- **置信度表述**：英文列逐字对应图纸文字层；中文释义中凡属推断（槽深 1.5、h9 极限偏差换算、
  10/30/60/80/95 与槽/孔的对应、1×45° 与 1.5×45° 的端别）均已在理由列标注为推断，不作定论。
  **一切以图纸原件为准。**

"""


def render_md() -> str:
    total = len(R)
    cnt = {v: sum(1 for r in R if r["verdict"] == v) for v in VERDICTS}
    out = [HEAD, "## 二、判定统计\n"]
    out.append("| 判定 | 行数 |\n| :--- | ---: |")
    for v in VERDICTS:
        out.append(f"| {v} | {cnt[v]} |")
    out.append(f"| **合计** | **{total}** |\n")

    for pg, title in ((1, "三、第一页（Sheet 1）· 总成与包胶要求"),
                      (2, "四、第二页（Sheet 2）· 芯轴 Core Shaft")):
        rows = [r for r in R if r["page"] == pg]
        out.append(f"## {title}\n")
        zone = None
        for r in rows:
            if r["zone"] != zone:
                zone = r["zone"]
                out.append(f"### {zone}\n")
                out.append("| 英文原句（图纸文字层逐字） | 现行译法（已交付 PDF） | 粘贴稿译法 | 判定 | 理由 |")
                out.append("| :--- | :--- | :--- | :--- | :--- |")
            out.append("| `{}` | {} | {} | **{}** | {} |".format(
                md_escape(r["en"]), md_escape(r["zh_now"]) or "—",
                md_escape(r["zh_paste"]), r["verdict"], md_escape(r["reason"])))
        out.append("")

    out.append("## 五、校对记录汇总\n")
    out.append("### 5.1 必改（P0，涉及事实或商业口径）\n")
    for r in R:
        if r["verdict"] in ("需修正", "加译须删"):
            out.append(f"- **{r['verdict']}** · `{_cut(r['en'], 70)}`  \n  {r['reason']}")
    out.append("\n### 5.2 存疑待核（图上无据或两页冲突）\n")
    for r in R:
        if r["verdict"] == "存疑待核":
            out.append(f"- `{_cut(r['en'], 70)}` — {r['reason']}")
    out.append("\n### 5.3 粘贴稿未覆盖（仅记录现行译法，供补齐）\n")
    miss = [r["en"] for r in R if r["verdict"] == "未覆盖"]
    out.append(f"共 {len(miss)} 行，粘贴稿整段没提到，建议按本表补进：\n")
    out.append("　".join(f"`{_cut(e, 60)}`" for e in miss))
    out.append("\n\n### 5.4 可直接采纳（一致）\n")
    ok = [r["en"] for r in R if r["verdict"] == "一致"]
    out.append("共 " + str(len(ok)) + " 行：\n")
    out.append("　".join(f"`{_cut(e, 48)}`" for e in ok))
    out.append("")
    return "\n".join(out)


def _cut(s: str, n: int) -> str:
    """按词边界截断并加省略号，避免出现 `...PREPOL` 这种半截词。"""
    if len(s) <= n:
        return s
    cut = s[:n]
    if " " in cut:
        cut = cut[:cut.rfind(" ")]
    return cut + " …"


GLOSSARY = """## 附录 · 供应商行话对照（内部参考，不得外发）

> 已删去臆造中文商标名（开迪克 / 西尔邦），只保留图纸原文商标；「替代料建议」一栏仅供内部沟通参考，
> **不得写进对客文件**，也不得作为对工厂的强制指定。

| 图纸英文原词 | 规范译法 | 车间行话 | 内部备注 |
| :--- | :--- | :--- | :--- |
| Cast Polyurethane (PU) | 浇注型聚氨酯（CPU） | 热浇注 PU / 聚氨酯包胶 | 区别于注塑 TPU；液体料混浇后硫化成型 |
| Polyether-based | 聚醚型 | 耐水解胶 | 聚酯型水解稳定性差，图纸明确禁用 |
| Core Shaft | 芯轴 | 铁芯 / 轴子 | 行业通称，与材质无关 |
| Grit Blast (non-ferrous) | 非铁质磨料喷砂 | 打白刚玉砂 | 36–60 目；禁钢丸钢砂，避免铁污染引起点蚀 |
| Urethane-to-metal adhesive | 聚氨酯-金属粘接底涂 | 包胶底涂 | 图纸指定 `Chemlok 213/219`、`Cilbond 49SF` 或经 PU 料商认可的等效品；商标只写英文原文 |
| Cohesive failure ('R' failure) | 本体内聚破坏 | 100% 挂胶 / 扯断破坏 | 金属面须留满胶，脱壳即拒收 |
| Mechanical lock | 机械锁固 | 开槽打通孔 / 灌胶穿钉 | 2 槽 + 2×Ø8 交叉孔，粘接失效时仍防窜动 |
| Stub (coupler surface) | 外伸段 / 轴头 | 夹持端 / 轴头子 | 联轴器夹紧面，全工序遮蔽（不喷砂/不底涂/不沾 PU） |
| Sleeve stub | 轴头加护套 | 套塑料网套 | 单件装袋，防周转碰伤 |
| Passivate (ASTM A967) | 化学钝化 | 过钝化液 | **不是酸洗**（pickling 是另一道工序） |
| Post-cure | 后固化 / 二段硫化 | 烘房二次熟化 | 按材料供应商工艺执行，硬度与强度在此定型 |
"""


def render_xlsx() -> int:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    ws = wb.active
    ws.title = "逐行对照"
    head = ["序号", "页", "分区", "英文原句（图纸文字层）", "现行译法（已交付PDF）",
            "粘贴稿译法", "判定", "理由"]
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="132442")
        c.alignment = Alignment(vertical="center", wrap_text=True)
    for i, r in enumerate(R, 1):
        ws.append([i, r["page"], r["zone"], r["en"], r["zh_now"] or "—",
                   r["zh_paste"], r["verdict"], r["reason"]])
        fill = PatternFill("solid", fgColor=V_COLOR[r["verdict"]])
        ws.cell(row=i + 1, column=7).fill = fill
        for col in range(1, 9):
            ws.cell(row=i + 1, column=col).alignment = Alignment(
                vertical="top", wrap_text=True)
    widths = [6, 5, 10, 58, 34, 40, 10, 62]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:H{len(R) + 1}"

    ws2 = wb.create_sheet("判定统计")
    ws2.append(["判定", "行数"])
    for v in VERDICTS:
        ws2.append([v, sum(1 for r in R if r["verdict"] == v)])
    ws2.append(["合计", len(R)])
    ws2["A1"].font = Font(bold=True)
    ws2["B1"].font = Font(bold=True)

    ws3 = wb.create_sheet("存疑待核")
    ws3.append(["序号", "页", "英文原句", "待核问题"])
    for i, r in enumerate([x for x in R if x["verdict"] == "存疑待核"], 1):
        ws3.append([i, r["page"], r["en"], r["reason"]])
    for i, w in enumerate([6, 5, 46, 90], 1):
        ws3.column_dimensions[get_column_letter(i)].width = w

    wb.save(str(OUT_XLSX))
    return len(R)


def coverage(src: set[str]) -> tuple[list[str], list[str]]:
    """未进表的文字层行：区分「无实义」（分区代号/占位/纯数字）与「疑似漏审」。"""
    used = set()
    for r in R:
        used |= set(r["frags"] or [r["en"]])
    trivial, semantic = [], []
    for s in sorted(src - used):
        if (len(s) <= 3 and re.fullmatch(r"[A-Z0-9.\-]{1,3}", s)) or re.fullmatch(r"[\s\-\d./]+", s):
            trivial.append(s)
        else:
            semantic.append(s)
    return trivial, semantic


def main() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    src = load_source()
    check(src)
    trivial, semantic = coverage(src)
    print(f"覆盖：文字层 {len(src)} 行 → 入表 {len(R)} 行（碎片并入后），"
          f"未入表 {len(trivial) + len(semantic)} 行 "
          f"（无实义 {len(trivial)} / 疑漏 {len(semantic)}）")
    if semantic:
        print("  疑漏：" + "｜".join(semantic))
    cnt = {v: sum(1 for r in R if r["verdict"] == v) for v in VERDICTS}
    print(f"行数 {len(R)}｜" + "｜".join(f"{v} {cnt[v]}" for v in VERDICTS))
    if args.check:
        print("断言全部通过（英文逐字命中 / 无重复行 / 判定合法 / 禁词清零）")
        return

    md = render_md()
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md + "\n" + GLOSSARY, encoding="utf-8")
    n = render_xlsx()
    assert n == len(R) and md.count("| `") >= len(R), "md/xlsx 行数不一致"
    print(f"saved: {OUT_MD}")
    print(f"saved: {OUT_XLSX}（{n} 行）")


if __name__ == "__main__":
    main()
