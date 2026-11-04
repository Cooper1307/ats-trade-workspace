# -*- coding: utf-8 -*-
"""Measure the PU wheel listing copy straight out of the finished markdown."""
import io
import os
import re

D = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
DIR = D + "\\00_Inbox\\2026年10月28日商品优化\\03_PU承载轮_80x75-6204\\03_产出"
SRC = DIR + "\\清单_PU承载轮_公司介绍与FAQ_发品定稿_20261103.md"


def paragraphs_of(path, heading):
    """Return the fenced block that follows a heading."""
    txt = io.open(path, encoding="utf-8").read()
    i = txt.index(heading)
    j = txt.index("```", i) + 3
    k = txt.index("```", j)
    return txt[j:k].strip("\n")


def table_rows(path, heading):
    txt = io.open(path, encoding="utf-8").read()
    return [ln for ln in txt[txt.index(heading):].splitlines() if ln.startswith("| F")]


intro = paragraphs_of(SRC, "## 二、公司介绍")
n_intro = len(intro)
paras = [p for p in intro.split("\n\n") if p.strip()]

rows = []
txt = io.open(SRC, encoding="utf-8").read()
for line in txt.splitlines():
    if line.startswith("| F"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3:
            rows.append((cells[0], cells[1], cells[2]))

lim_q, lim_a = 150, 500
bad_q = [(r[0], len(r[1])) for r in rows if len(r[1]) > lim_q]
bad_a = [(r[0], len(r[2])) for r in rows if len(r[2]) > lim_a]

o = []
o.append("# 清单 · PU 承载轮 · 文案字符实测")
o.append("")
o.append("> 来源文件：`清单_PU承载轮_公司介绍与FAQ_发品定稿_20261103.md`")
o.append("> 全部数值由脚本 UTF-8 逐字符统计（含空格换行），非字节数、非估算。")
o.append("")
o.append("## 一、公司介绍")
o.append("")
o.append("| 项 | 实测 | 上限 | 结论 |")
o.append("| :--- | ---: | ---: | :--- |")
o.append("| 段落数 | %d | — | — |" % len(paras))
o.append("| 正文字符 | **%d** | 2000 | %s |" % (n_intro, "通过，余量 %d" % (2000 - n_intro) if n_intro <= 2000 else "超限"))
o.append("")
o.append("## 二、FAQ（本文件收录的条目）")
o.append("")
o.append("| 编号 | 问题字符 | 上限 | 回答字符 | 上限 | 结论 |")
o.append("| :--- | ---: | ---: | ---: | ---: | :--- |")
for tag, q, a in rows:
    ok = "通过" if len(q) <= lim_q and len(a) <= lim_a else "**超限**"
    o.append("| %s | %d | 150 | %d | 500 | %s |" % (tag, len(q), len(a), ok))
o.append("")
o.append("| 汇总 | 结果 |")
o.append("| :--- | :--- |")
o.append("| 收录条数 | %d |" % len(rows))
o.append("| 问题超限 | %s |" % ("0 条" if not bad_q else str(bad_q)))
o.append("| 回答超限 | %s |" % ("0 条" if not bad_a else str(bad_a)))
o.append("")
o.append("## 三、后台 FAQ 条数说明")
o.append("")
o.append("本文件只写 F2 的本品类替换版与新增 F7、F8，共 3 条文字。")
o.append("上架时 = 正本 F1、F3、F4、F5、F6（沿用原文）+ 本文件 F2 替换版 + F7 + F8 = **8 条**，正好卡在后台 8 条上限。")
o.append("F5（定制电压/线束）对纯轮件无意义，可删，删后为 7 条。")

out = "\n".join(o) + "\n"
dst = DIR + "\\清单_PU承载轮_文案字符实测_20261103.md"
io.open(dst, "w", encoding="utf-8").write(out)
print("intro_chars=", n_intro, "paras=", len(paras))
print("faq_rows=", len(rows), "bad_q=", bad_q, "bad_a=", bad_a)
for tag, q, a in rows:
    print("  ", tag, len(q), len(a))
print("out=", dst)
