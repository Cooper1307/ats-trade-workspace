# -*- coding: utf-8 -*-
import json, re

SRC = r"D:\MyData\projects\01-活跃项目\07_外贸业务\_batch46_summary.json"
OUT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\00_Inbox\2026年10月28日商品优化\审核_46条草稿缺口清单_20261104.md"

raw = open(SRC, encoding="utf-8-sig").read().strip()
obj = json.JSONDecoder().raw_decode(raw)[0]
if isinstance(obj, dict) and "result" in obj and isinstance(obj["result"], str):
    obj = json.JSONDecoder().raw_decode(obj["result"].lstrip())[0]
items = obj if isinstance(obj, list) else obj.get("items", [])

BRAND = re.compile(r"heli|linde|kalmar|nobelift|tiantong|zdlh|denori|xiaomi|redmi|toyota|nistern|hyundai|jungheinrich|hangcha|dober", re.I)
WARNT = re.compile(r"1 year|warrant", re.I)
ABS = re.compile(r"complete ce|100%|fully compatible|zero damage|strict accordance", re.I)
TRADE = re.compile = re.compile(r"we are a trading company", re.I)

rows, risks = [], []
for it in items:
    gaps = []
    t = (it.get("ti") or "").strip()
    fqt = it.get("fqt") or ""
    if not t: gaps.append("标题空")
    if not it.get("lp"): gaps.append("缺价格")
    if not it.get("mq"): gaps.append("缺MOQ")
    im = it.get("im") or 0
    if im == 0: gaps.append("缺主图")
    elif im < 4: gaps.append("主图%d张<4" % im)
    if not it.get("wt"): gaps.append("缺重量")
    if not it.get("pm"): gaps.append("缺长宽高")
    if not it.get("pd"): gaps.append("缺发货期")
    if not it.get("tp"): gaps.append("缺运费模板")
    if (it.get("fq") or 0) == 0: gaps.append("无FAQ")
    if not it.get("sp"): gaps.append("无卖点")
    if not it.get("di"): gaps.append("无商详图")
    fl = []
    if BRAND.search(t): fl.append("标题品牌词")
    if WARNT.search(t): fl.append("标题质保词")
    if ABS.search(t): fl.append("标题绝对化")
    if TRADE.search(fqt): fl.append("FAQ自称trading company")
    if re.search(r"complete ce certification", fqt, re.I): fl.append("FAQ complete CE")
    if ABS.search(fqt): fl.append("FAQ绝对化")
    rows.append((it["id"], t[:58] or "(空)", len(gaps) and "、".join(gaps) or "OK", "、".join(fl) or "-"))
    if fl: risks.append(it["id"])

from collections import Counter
gapstat = Counter()
for r in rows:
    for g in (r[2].split("、") if r[2] != "OK" else []):
        gapstat[re.sub(r"\d+张<4", "不足4", g)] += 1

lines = ["# 46条草稿缺口清单（2026-11-04，批量计划 edit-426a67e682da18c05c0e21e0ad7c39d0）", ""]
lines += ["数据来源：workctl editflow plan-edit 冻结基线（46/46 查询完成，needs_parameters）。缺口=草稿当前字段为空；红线=仅扫描标题与FAQ文本。", ""]
lines += ["| ID | 标题(截58) | 缺什么 | 红线标记 |", "|---|---|---|---|"]
for r in rows:
    lines.append("| %s | %s | %s | %s |" % r)
lines += ["", "## 缺口统计（46条中）"]
for k, v in gapstat.most_common():
    lines.append("- %s：%d 条" % (k, v))
lines += ["", "## 红线草稿清单（%d 条，需文案修复）" % len(risks), ", ".join(risks), ""]
lines += ["## 说明", "- 1602003367909 已于本轮完成 FAQ 合规改写与标题去品牌词（详见回读回执），其余红线条目的文案修复待用户逐条确认。", "- 价格/件重尺/运费模板缺失一律不代填，等实测与成本底价。"]
open(OUT, "w", encoding="utf-8").write("\n".join(lines))
print("WROTE", OUT, len(rows), "rows, red-line:", len(risks))
for r in rows:
    if r[3] != "-":
        print("RISK", r[0], r[3], "|", r[2][:60])
