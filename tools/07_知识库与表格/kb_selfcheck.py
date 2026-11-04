# -*- coding: utf-8 -*-
"""KB 扩展自检：结构对照 + 合规 lint + 隐私专名反向扫描。
只读扫描 09 目录，输出机器可读 JSON + 控制台摘要。不修改任何文件。
"""
import os, re, json, glob, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
KB = r"D:\MyData\projects\01-活跃项目\07_外贸业务\09_阿里后台AI知识库"
OUT = r"C:\Users\Lenovo".replace("Lenovo", "Lenovo") + r"\AccioWork\2026-11-03-23-33-32-757-4fba9e43\kb_selfcheck.json"

NEW = ["11_commercial_terms_and_payment", "12_export_packaging_and_marking",
       "13_lead_time_and_order_management", "14_quality_control_and_inspection",
       "15_anonymized_case_archive", "17_buyer_reply_playbook",
       "18_objection_handling_and_value_defense", "19_regional_communication_and_localization",
       "20_after_sales_support_and_parts_replenishment",
       "21_export_documents_certificates_and_customs",
       "22_prohibited_claims_and_disclaimer_register"]
SINGLE = ["16_bilingual_glossary", "16a_translation_accuracy_rules"]

# lines that legitimately mention banned words (prohibition registers)
ALLOW_RE = re.compile(r"禁写|禁用|禁语|禁词|不得|禁止|Never write|Never use|Never state|Never say|Do not write|Banned|banned|Why it fails|为何不行|Wrong answer|错误应答", re.I)

PII = {
    "mobile_cn": re.compile if False else re.compile
}
PATTERNS = [
    ("mobile_cn", re.compile(r"(?<![0-9])1[3-9][0-9]{9}(?![0-9])")),
    ("subaccount_id", re.compile if False else re.compile(r"cn15[0-9]{7}[a-z]{4}")),
    ("long_digits", re.compile(r"(?<![0-9.])[0-9]{12,19}(?![0-9.])")),
    ("uscc", re.compile(r"91420105[0-9A-Z]{8}")),
    ("swift", re.compile(r"CMBCCNBS|SWIFT[:：]")),
    ("personal_email", re.compile(r"(cooper\.c|maxtan|spring\.ma|luca\.l)@", re.I)),
    ("double_quote", re.compile(r"\"")),
    ("emoji", re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")),
    ("abs_claim", re.compile(r"\b100\s*%|fully compatible|zero damage|guaranteed|lifetime free|strict accordance", re.I)),
    ("own_factory", re.compile(r"our own factory|self-owned (factory|plant)|assembly line|manufacturing base|we are the factory", re.I)),
    ("ai_tell", re.compile(r"\bdelve[sd]?\b|\bcrucial\b|\bpivotal\b|\btestament\b|\bvibrant\b|\bseamless\b|\belevate\b|hope this message finds you well", re.I)),
]
# 隐私专名反向扫描（真源里出现过的内部/客户专名，新库中出现即命中）
PROPER = ["悍象", "博盛", "PEPSEN", "CHILWEE", "Fabian", "法比安", "Diego", "Jerry", "Patrick",
          "Martino", "Faizane", "谭舒俊", "Max Tan", "许云珍", "杨柳", "刘网", "代婉", "陈露",
          "马骐", "连鹏飞", "Murray", "杨斌", "三德", "三菱", "Mitsubishi",
          "D&S", "127923485732000", "127923485710000", "42010510203142"]

def read(p):
    return open(p, encoding="utf-8", errors="replace").read()

def struct(t):
    h = len(re.findall(r"(?m)^#{1,4} ", t))
    qa = len(re.findall(r"\*\*Q[:*]", t)) + len(re.findall(r"\*\*Buyer wording", t)) + len(re.findall(r"\*\*Q：", t))
    rows = len(re.findall(r"(?m)^\|", t))
    return h, qa, rows

def lint(path, t):
    """Return (violations, exempt, proper_hits).

    Exempt rule (documented in the audit report): a line that is itself a
    prohibition register (Do not write / 禁写 / Banned ...) or a table row in a
    register or glossary file, where the banned literal is quoted in the first
    cell or in the misuse column, is classified EXEMPT-QUOTE, not a violation.
    """
    base = os.path.basename(path)
    register_file = bool(re.match(r"(16|22)_", base)) or base.startswith("_")
    violations, exempt = {}, {}
    for name, rx in PATTERNS:
        v, x = [], []
        for i, line in enumerate(t.splitlines(), 1):
            if not rx.search(line):
                continue
            if ALLOW_RE.search(line):
                x.append(i)
            elif register_file and line.lstrip().startswith("|"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                rest = " | ".join(cells[1:])
                if not rx.search(rest) or (len(cells) >= 5 and rx.search(cells[4])):
                    x.append(i)
                else:
                    v.append(i)
            else:
                v.append(i)
        if v:
            violations[name] = v
        if x:
            exempt[name] = x
    proper = []
    for w in PROPER:
        rx = re.compile(r"\b" + re.escape(w) + r"\b") if re.match(r"[A-Za-z0-9]", w) else None
        for i, line in enumerate(t.splitlines(), 1):
            ok = rx.search(line) if rx else (w in line)
            if ok:
                proper.append({"word_masked": w[:2] + "***", "line": i,
                               "category": "oem_brand_term" if w in ("三菱", "Mitsubishi") else "private_name"})
    return violations, exempt, proper

report = {"files": [], "parity": [], "summary": {}}
tot_hits = 0
for base in NEW:
    pe, pc = os.path.join(KB, base + "_kb.md"), os.path.join(KB, base + "_kb_CN.md")
    for p in (pe, pc):
        if not os.path.exists(p):
            report["files"].append({"file": os.path.basename(p), "MISSING": True})
            tot_hits += 1
            continue
        t = read(p)
        hits, exempt, proper = lint(p, t)
        h, qa, rows = struct(t)
        report["files"].append({"file": os.path.basename(p), "bytes": len(t.encode("utf-8")),
                                "headings": h, "qa": qa, "table_rows": rows,
                                "lint": hits, "exempt_quote": exempt,
                                "proper_name_hits": len(proper), "proper_detail": proper[:8]})
        tot_hits += sum(len(v) for v in hits.values()) + len(proper)
    if os.path.exists(pe) and os.path.exists(pc):
        e, c = struct(read(pe)), struct(read(pc))
        report["parity"].append({"module": base,
                                 "en": {"H": e[0], "QA": e[1], "rows": e[2]},
                                 "cn": {"H": c[0], "QA": c[1], "rows": c[2]},
                                 "headings_match": e[0] == c[0], "rows_match": e[2] == c[2]})
for base in SINGLE:
    p = os.path.join(KB, base + "_kb.md")
    if not os.path.exists(p):
        report["files"].append({"file": base, "MISSING": True}); tot_hits += 1; continue
    t = read(p)
    hits, exempt, proper = lint(p, t)
    h, qa, rows = struct(t)
    report["files"].append({"file": os.path.basename(p), "bytes": len(t.encode("utf-8")),
                            "headings": h, "qa": qa, "table_rows": rows,
                            "lint": hits, "exempt_quote": exempt,
                            "proper_name_hits": len(proper), "proper_detail": proper[:8]})
    tot_hits += sum(len(v) for v in hits.values()) + len(proper)

# 存量 01~10 对照扫描（只报告，不改动）
legacy = []
for p in sorted(glob.glob(os.path.join(KB, "0*_kb*.md"))):
    t = read(p)
    hits, exempt, proper = lint(p, t)
    legacy.append({"file": os.path.basename(p), "lint": {k: v[:5] for k, v in hits.items()},
                   "exempt_quote": {k: v[:3] for k, v in exempt.items()},
                   "proper_name_hits": len(proper)})
report["legacy_01_10"] = legacy
report["summary"] = {"new_modules": len(NEW) + len(SINGLE), "total_lint_hits_new": tot_hits,
                     "legacy_files_scanned": len(legacy)}
json.dump(report, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("== NEW MODULES ==")
for f in report["files"]:
    if f.get("MISSING"):
        print("MISSING:", f["file"]); continue
    ex = f.get("exempt_quote", {})
    print("%-56s bytes=%6d H=%3d QA=%2d rows=%3d VIOL=%s exemptQ=%d proper=%d" % (
        f["file"][:56], f["bytes"], f["headings"], f["qa"], f["table_rows"],
        ",".join("%s:%s" % (k, v) for k, v in f["lint"].items()) or "0",
        sum(len(v) for v in ex.values()), f["proper_name_hits"]))
print("\n== EN/CN PARITY ==")
for p in report["parity"]:
    print("%-46s H %s/%s %s  rows %s/%s %s" % (p["module"], p["en"]["H"], p["cn"]["H"],
          "OK" if p["headings_match"] else "DIFF", p["en"]["rows"], p["cn"]["rows"],
          "OK" if p["rows_match"] else "DIFF"))
print("\n== LEGACY 01~10 (report only) ==")
for l in report["legacy_01_10"]:
    if l["lint"] or l["proper_name_hits"]:
        print("%-52s VIOL=%s exemptQ=%s proper=%d" % (l["file"], l["lint"], l.get("exempt_quote"), l["proper_name_hits"]))
print("\nTOTAL new-module compliance hits:", tot_hits)
print("report:", OUT)



