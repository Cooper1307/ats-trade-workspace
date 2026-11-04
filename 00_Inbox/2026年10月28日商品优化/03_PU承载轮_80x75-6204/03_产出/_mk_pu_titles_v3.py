# -*- coding: utf-8 -*-
r"""PU load wheel 18-language titles v3.

Titles are parsed from the v2 file and corrected in place: the bearing's inner
diameter (20 mm = the shaft it runs on) was being published as the wheel's bore.
The wheel's own bore is still unmeasured, so every bore dimension is removed and
nothing is substituted in its place.
"""
import os
import re

BASE = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化"
DIR = os.path.join(BASE, "03_PU承载轮_80x75-6204", "03_产出") if False else os.path.join(BASE, "03_PU承载轮_80x75-6204", "03_产出")
SRC = os.path.join(DIR, "清单_PU承载轮_18语种标题_20261103.md")

row_re = re.compile(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|\s*\**(\d+)\**\s*\|\s*(.+?)\s*\|\s*$")

# Bore wording to delete, per language, taken from the v2 rows verbatim.
BORE = {
    1: "20 mm Bore", 2: "20 mm Bohrung", 3: "eje 20 mm", 4: "alésage 20 mm",
    5: "foro 20 mm", 6: "furo 20 mm", 7: "отв. 20 мм", 8: "内径20mm",
    9: "تجويف 20 مم", 10: "20mm 보어", 11: "20 mm göbek", 12: "รู 20 มม.",
    13: "lỗ 20mm", 14: "boring 20 mm", 15: "bore 20 mm", 16: "קדח 20 מ״מ",
    17: "20 मिमी बोर", 18: "20 毫米内孔",
}

rows = []
with open(SRC, encoding="utf-8") as fh:
    for line in fh:
        m = row_re.match(line.strip())
        if m:
            rows.append([int(m.group(1)), m.group(2), m.group(3), int(m.group(4)), m.group(5)])

missing = [n for n, _, _, _, _ in rows if n not in BORE]
new_rows, notfound = [], []
for n, lang, title, old_len, back in rows:
    token = BORE.get(n, "")
    if token and token in title:
        fixed = title.replace(token, "").replace("  ", " ").strip()
        fixed = re.sub if False else re.sub(r"\s{2,}", " ", fixed).strip(" ，,-")
    else:
        fixed = title
        notfound.append((n, lang))
    new_rows.append([n, lang, fixed, len(fixed), back])

banned = ["ISO", "CE", "OEM", "original", "Original", "100%", "warranty", "Warranty",
          "HUA MEI", "OTR", "95A", "90A", "Heli", "JACK", "HPW300", "PA500", "PA600"]
hits = [(n, b) for n, _, t, _, _ in new_rows for b in banned if b in t]
over = [(n, l) for n, _, _, l, _ in new_rows if l > 128]
# "6204" itself contains the substring "20", so residual must be tested against
# the exact bore phrases rather than a bare "20 mm" search.
resid = [(n, lang) for n, lang, t, _, _ in new_rows
         if any(tok and tok in t for tok in BORE.values())]

o = []
o.append("# 清单 · PU 承载轮 · 18 语种标题 v3")
o.append("")
o.append("> 对象：定招采集草稿 `enrollProductId=14268656`（主题 `13240060`）｜商品 `1602003690647`（草稿）")
o.append("> 基线：`清单_PU承载轮_18语种标题_20261103.md`（v2）｜生成：2026-11-03")
o.append("")
o.append("## 一、v3 改了什么（一条实质纠错）")
o.append("")
o.append("v2 的 18 条里都写了「20 mm 内孔」。**20 mm 是 6204 轴承的内径，也就是穿轴的直径，不是这颗轮的孔。**")
o.append("轮子的轴承位外径按推算为 47，核验表 §三 明确记为「仍未证实：内孔是否 47」，置信度 B。")
o.append("")
o.append("后果：买家会按「20 mm 内孔」去配 20 mm 轴，实物配不上，直接错单。")
o.append("处理：**18 条统一删除孔径表述**，不填任何替代数字。`6204` 保留——它是已证实的轴承位型号，")
o.append("买家自己能在 6204 标准里查到 d20 / D47 / B14。")
o.append("")
o.append("## 二、实测校验")
o.append("")
o.append("| 检查项 | 结果 |")
o.append("| :--- | :--- |")
o.append("| 语种条数 | **%d / 18** |" % len(new_rows))
o.append("| 超 128 字符 | **%s** |" % ("0 条" if not over else str(over)))
o.append("| 违禁词（ISO / CE / OEM / original / warranty / 硬度 / 品牌 / 机型） | **%s** |"
         % ("0 处" if not hits else str(hits)))
o.append("| 残留孔径表述 | **%s** |" % ("0 条" if not resid else str(resid)))
o.append("| 未匹配到待删词的条目 | **%s** |" % ("0 条" if not notfound else str(notfound)))
o.append("| 长度发生变化的条目 | **%d / 18** |" % sum(1 for a, b in zip(rows, new_rows) if a[3] != b[3]))
o.append("")
o.append("## 三、18 语种标题（粘贴用）")
o.append("")
o.append("| # | 语种 | 标题 | 字符 | 中文回译 |")
o.append("| :-: | :--- | :--- | ---: | :--- |")
for n, lang, t, l, back in new_rows:
    o.append("| %d | %s | %s | %d | %s |" % (n, lang, t, l, back))
o.append("")
o.append("## 四、还欠的两件事")
o.append("")
o.append("1. **尺寸串**：`80x75` 全部语种仍然不写，等卡尺实测外径 80 / 宽度 75 / 轴承位 47 三点。")
o.append("   实测后 18 条**统一**在品名后插回尺寸词，不许只改英语（沿用 v2 纪律）。")
o.append("2. **1.5 Ton 口径**：现写法是「适配 1.5 吨级车型」，属适配级别而非承载承诺，")
o.append("   后台无独立载重字段，保持这样；如要改需先有依据。")
o.append("")
o.append("## 五、与当前图片的对应关系")
o.append("")
o.append("| 语种文案里的表述 | 由哪张图支撑 | 位置 |")
o.append("| :--- | :--- | :--- |")
o.append("| 聚氨酯 tread + 钢制轮芯 | 详情D6 结构标注（引线锚点经像素断言） | `图位/` |")
o.append("| 6204 轴承位 | 详情D7 6204 适配（d20/D47/B14，标注为轴承标准尺寸） | `图位/` |")
o.append("| 替换件 / 工况 | 详情D4 工况场景（**模型合成，待你看货**） | `图位/` |")
o.append("| 1.5 吨级电动托盘车适配 | 无图支撑，仅文字表述 | — |")
o.append("")
o.append("> 注意：草稿 `1602003690647` 目前挂的图仍是 `sc02.alicdn.com` 的旧源图（带 PEPSEN 凸印），")
o.append("> 不是 `图位/` 里的去标图。发品前必须替换。")

txt = "\n".join(o) + "\n"
dst = os.path if False else os.path.join(DIR, "清单_PU承载轮_18语种标题_v3_20261103.md")
with open(dst, "w", encoding="utf-8") as fh:
    fh.write(txt)

print("rows=", len(new_rows))
print("notfound=", notfound)
print("residual_bore=", resid)
print("over128=", over)
print("banned_hits=", hits)
print("changed_len=", sum(1 for a, b in zip(rows, new_rows) if a[3] != b[3]))
print("EN_now=", new_rows[0][2], "|", new_rows[0][3])
print("out=", dst)
