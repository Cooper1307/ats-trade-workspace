# -*- coding: utf-8 -*-
"""Build the 18-language title sheet v2 by re-measuring the existing source.

Titles are parsed out of the original file rather than retyped, so no character
can be corrupted in transcription. Every length below is measured here.
"""
import os
import re

SRC_DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化"
RIM = os.path.join(SRC_DIR, "05_叉车轮辋_10寸OTR_13247139", "03_产出")
OLD = os.path.join if False else os.path.join
SRC = os.path.join(RIM, "清单_叉车轮辋10寸OTR_18语种标题_20261103.md")

row_re = re.compile(r"^\|\s*(\d+)\s*\|\s*([^|]+?)\s*\|\s*(.+?)\s*\|\s*(\d+)\s*\|\s*$")

rows = []
with open(SRC, encoding="utf-8") as fh:
    for line in fh:
        m = row_re.match(line.strip())
        if m:
            rows.append((int(m.group(1)), m.group(2), m.group(3), int(m.group(4))))

banned = ["HUA MEI", "4 Piece Set", "OTR", "OEM", "CE", "Original", "100%"]
spec = "5.00-10"

drift = [(n, old, len(t)) for n, name, t, old in rows if len(t) != old]
over = [(n, len(t)) for n, name, t, old in rows if len(t) > 128]
hits = [(n, b) for n, name, t, old in rows for b in banned if b in t]
spec_bad = [n for n, name, t, old in rows if spec not in t]
longest = max(rows, key=lambda r: len(r[2]))

# Rows whose wording leans "wheel assembly" rather than "rim".
rim_sensitive = [6, 7, 9, 11, 12, 14, 15]

out = []
out.append("# 清单 · 18 语种标题 v2（叉车钢制轮辋 10 寸 / 草稿 13247139）")
out.append("")
out.append("> 基线：`清单_叉车轮辋10寸OTR_18语种标题_20261103.md`（标题原文照搬，未改写任何一个字符）")
out.append("> v2 变化：字符数改为脚本实测；标注「纯轮辋 / 带轴承总成」二口径敏感行；补图片对应关系。")
out.append("> 本轮生成：2026-11-03")
out.append("")
out.append("## 一、实测校验")
out.append("")
out.append("| 检查项 | 结果 |")
out.append("| :--- | :--- |")
out.append("| 解析到标题条数 | **%d / 18** |" % len(rows))
out.append("| 超 128 字符 | **%s** |" % ("0 条" if not over else str(over)))
out.append("| 最长一条 | %s（%d 字符） |" % (longest[1], len(longest[2])))
out.append("| 违禁词命中 | **%s** |" % ("0 处" if not hits else str(hits)))
out.append("| 规格码 5.00-10 保留原写法 | **%s** |" % ("全部通过" if not spec_bad else str(spec_bad)))
out.append("| 与原表标注字符数的偏差 | **%s** |" % ("0（原表实测准确）" if not drift else str(drift)))
out.append("")
out.append("## 二、全量标题")
out.append("")
out.append("| # | 语种 | 标题 | 字符 | 口径敏感 |")
out.append("| :-: | :--- | :--- | :-: | :--- |")
for n, name, t, old in rows:
    flag = "现写法偏「车轮」" if n in rim_sensitive else "—"
    out.append("| %d | %s | %s | %d | %s |" % (n, name, t, len(t), flag))
out.append("")
out.append("## 三、口径分叉（决定了才动译文）")
out.append("")
out.append("核验表 §二-4 未结：**卖的是纯轮辋，还是带轴承轮毂总成**。这直接决定下面 7 条要不要改词。")
out.append("")
out.append("| 若确认 | 需改的条目 | 改法 |")
out.append("| :--- | :--- | :--- |")
out.append("| 纯轮辋（不含轴承） | %s | 把「车轮」类词收敛到本地「轮辋」词：俄 обод、日 リム、韩 림、泰 ขอบังคับ、越 vành、印尼 velg、希 חישוק |" % ", ".join(str(i) for i in rim_sensitive))
out.append("| 带轴承总成 | 全部 | 主体词改 Wheel Assembly，载荷改按轴承额定动载荷写，标题里 1000 kg 口径重算 |")
out.append("")
out.append("> 一致性铁律（沿用原表 §二）：**先定口径，再定译词**，不要逐条各译各的。")
out.append("")
out.append("## 四、与图片的对应关系（v2 新增）")
out.append("")
out.append("当前轮辋**没有任何本体实拍图**，`03_产出/图位/` 下只有代码出的版式件：")
out.append("")
out.append("| 文件 | 性质 | 能否支撑标题口径 |")
out.append("| :--- | :--- | :--- |")
out.append("| `03_成图/D1_spec_2000x1500.png` | 参数图（A 级 6 行） | 可，但含「Rim / per rim」单件口径，见下 |")
out.append("| `版式模板/T-SPEC / T-DIM / T-DETAIL` | 空版式 | 否 |")
out.append("")
out.append("**已发现的口径自相矛盾（本轮自查）**：D1 参数图同一张里写了 `Steel Forklift Rim`（轮辋）"
           "又写 `1000 kg per rim`（单件），而批量表属性写 `轴承 = Ball Bearing`。三处口径必须一次定。")
out.append("")
out.append("## 五、上架操作提醒（沿用原表）")
out.append("")
out.append("1. 后台「多语言信息组件」逐条粘贴，不要用机翻一键生成后直接提交。")
out.append("2. 每条粘贴后看后台计数器是否 ≤128；后台与本表不一致时以后台为准。")
out.append("3. 阿拉伯语、希伯来语属 RTL，粘贴后检查是否乱序。")
out.append("4. 某语种后台不开放填写就跳过，不要用英文顶替（平台判重复）。")

txt = "\n".join(out) + "\n"
dst = os.path.join(RIM, "清单_叉车轮辋10寸OTR_18语种标题_v2_20261103.md") if False else os.path.join(RIM, "清单_叉车轮辋10寸OTR_18语种标题_v2_20261103.md")
with open(dst, "w", encoding="utf-8") as fh:
    fh.write(txt)

print("rows=", len(rows), "drift=", drift, "over=", over, "hits=", hits, "spec_bad=", spec_bad)
print("out=", dst)
