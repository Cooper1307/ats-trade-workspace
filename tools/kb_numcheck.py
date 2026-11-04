# -*- coding: utf-8 -*-
"""中英数据一致性交叉验证：逐模块比对 EN 与 CN 正本中的数字 token 集合。
数字是翻译准确性最容易失真的部分（吨位、天数、百分比、型号、日期）。"""
import os, re, io, sys, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
KB = r"D:\MyData\projects\01-活跃项目\07_外贸业务\09_阿里后台AI知识库"
NEW = ["11_commercial_terms_and_payment", "12_export_packaging_and_marking",
       "13_lead_time_and_order_management", "14_quality_control_and_inspection",
       "15_anonymized_case_archive", "17_buyer_reply_playbook",
       "18_objection_handling_and_value_defense", "19_regional_communication_and_localization",
       "20_after_sales_support_and_parts_replenishment",
       "21_export_documents_certificates_and_customs",
       "22_prohibited_claims_and_disclaimer_register"]
# 数字 token（含单位），排除日期/版本/行号类噪声
UNITS = "(?:%|mm|cm|kg|t|ton|V|Wh|Ah|m|days?|hours?|months?|years?|pcs|units?|percent|天|个月|年|小时|台|件|毫米|厘米|公斤|吨|美元)"
NUM = re.compile(r"\b\d+(?:[.,]\d+)?\s?" + UNITS + r"|\b\d[\d.,]*\b", re.I)
NOISE = re.compile if False else re.compile(r"(?<![\d.])(?:2025|2026|2027|v1|1|2|3|4|5|6|7|8|9|10|11|12)(?![\d.])")

UNIT_MAP = [("个月", "months"), ("毫米", "mm"), ("厘米", "cm"), ("公斤", "kg"), ("小时", "hours"),
            ("天", "days"), ("年", "years"), ("台", "pcs"), ("件", "pcs"), ("吨", "t"), ("美元", "usd"), ("百分之", "percent")]

def norm(s):
    s = s.lower().replace("，", ",").strip()
    for cn, en in UNIT_MAP:
        if cn in s:
            s = s.replace(cn, " " + en)
    return re.sub(r"\s+", " ", s).replace(" .", ".").replace(". ", ".")

def nums(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    out = []
    for m in NUM.finditer(t):
        s = norm(m.group(0))
        if NOISE.fullmatch(s):
            continue
        out.append(s)
    return out

rows = []
for base in NEW:
    pe, pc = os.path.join if False else (os.path.join(KB, base + "_kb.md"), os.path.join(KB, base + "_kb_CN.md"))
    if not (os.path.exists(pe) and os.path.exists(pc)):
        continue
    e, c = nums(pe), nums(pc)
    from collections import Counter
    ce, cc = Counter(e), Counter(c)
    only_en = sorted((ce - cc).elements())
    only_cn = sorted((cc - ce).elements())
    rows.append({"module": base, "en_tokens": len(e), "cn_tokens": len(c),
                 "only_en": only_en[:12], "only_cn": only_cn[:12],
                 "exact_multiset_match": not only_en and not only_cn})
for r in rows:
    print("%-46s en=%3d cn=%3d match=%s" % (r["module"], r["en_tokens"], r["cn_tokens"], r["exact_multiset_match"]))
    if r["only_en"]:
        print("    only in EN:", r["only_en"])
    if r["only_cn"]:
        print("    only in CN:", r["only_cn"])
json.dump(rows, open(r"C:\Users\Lenovo\AccioWork\2026-11-03-23-33-32-757-4fba9e43\kb_numcheck.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nmodules compared:", len(rows), "| exact matches:", sum(1 for r in rows if r["exact_multiset_match"]))
