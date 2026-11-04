import io
import json
import os
import re
import sys
import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务"
KB = os.path.join(BASE, "09_阿里后台AI知识库")
OUT = "C:\\Users\\Lenovo\\AccioWork\\2026-11-03-23-33-32-757-4fba9e43\\audit_20261104.json"

R = {}
now = datetime.datetime.now()


def mdfiles(d):
    return sorted([f for f in os.listdir(d) if f.endswith(".md")])


allmd = mdfiles(KB)
R["inventory"] = {
    "root_md": len(allmd),
    "docx_root": len([f for f in os.listdir(KB) if f.endswith(".docx")]),
    "pdf_root": len([f for f in os.listdir(KB) if f.endswith(".pdf")]),
    "final_dir": len(mdfiles(os.path.join(KB, "外传版本"))) if os.path.isdir(os.path.join(KB, "外传版本")) else 0,
    "subdirs": [d for d in os.listdir(KB) if os.path.isdir(os.path.join(KB, d))],
}

# 1) EN/CN parity for every pair
pairs = []
for f in allmd:
    if f.endswith("_CN.md"):
        base = f[:-len("_CN.md")]
        en = base + ".md"
        if en in allmd:
            te = open(os.path.join(KB, en), encoding="utf-8").read()
            tc = open(os.path.join(KB, f), encoding="utf-8").read()
            he = len(re.findall("(?m)^#{1,4} ", te))
            hc = len(re.findall("(?m)^#{1,4} ", tc))
            re_ = len([l for l in te.split("\n") if l.strip().startswith("|")])
            rc = len([l for l in tc.split("\n") if l.strip().startswith("|")])
            if he != hc or re_ != rc:
                pairs.append({"en": en, "cn": f, "H": [he, hc], "rows": [re_, rc]})
R["parity_mismatch"] = pairs

# 2) compliance + privacy
PII = {
    "cn_mobile": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)|\+86[\s-]?1[3-9]\d{9}"),
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "id_card": re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)"),
    "uscc": re.compile(r"(?<!\d)[0-9A-HJ-NP-RT-UW-Y]{2}\d{6}[0-9A-HJ-NP-RT-UW-Y]{10}(?!\d)"),
}
BAN = {
    "dbl_quote": re.compile(r"\""),
    "abs_claim": re.compile(r"100\s?%|fully compatible|zero damage|guarantee[d]? by us|完全兼容|绝对不会"),
    "own_factory": re.compile(r"our own factory|we manufacture everything|assembly line|manufacturing base|自有工厂|自有产线", re.I),
    "emoji": re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]"),
    "placeholder": re.compile(r"\[Brand Name\]|\{\{|\bTODO\b|TBD"),
}
comp = []
emails = {}
for f in allmd:
    txt = open(os.path.join(KB, f), encoding="utf-8").read()
    n = 0
    hits = {}
    for line in txt.split("\n"):
        n += 1
        for k, rx in BAN.items():
            if rx.search(line):
                hits.setdefault(k, []).append(n)
        for k, rx in PII.items():
            m = rx.search(line)
            if m:
                if k == "email":
                    emails.setdefault(m.group(0).lower(), []).append(f + ":" + str(n))
                else:
                    hits.setdefault(k, []).append(str(n) + ":" + m.group(0)[:4] + "***")
    if hits:
        comp.append({"file": f, "hits": {k: len(v) for k, v in hits.items()}, "sample": {k: v[:3] for k, v in hits.items()}})
R["compliance"] = comp
R["emails_found"] = {k: v[:3] for k, v in emails.items()}

# 3) warranty-blank guard (company decision 20261104)
WG = re.compile(r"(12|24|36|6)[- ]?(month|个月)")
SAFE = re.compile(r"blank|not stated|待核实|默认不|书面|subject to|confirmed|不是|无保修|耗材|禁止|禁语", re.I)
war = []
for f in allmd:
    if f.startswith("plan.") or "raw_" in f:
        continue
    txt = open(os.path.join(KB, f), encoding="utf-8").read()
    n = 0
    for line in txt.split("\n"):
        n += 1
        if WG.search(line) and re.search("warrant|质保|保修|support", line, re.I) and not SAFE.search(line):
            war.append(f + ":" + str(n) + "| " + line.strip()[:110])
R["warranty_residual"] = war

# 4) reference integrity: cited paths must exist
CITE = re.compile(r"`([^`\n]+?\.(?:md|json|py|xlsx|doc|docx))`")
bad = []
for f in allmd:
    txt = open(os.path.join(KB, f), encoding="utf-8").read()
    for c in set(CITE.findall(txt)):
        c2 = c.strip().lstrip("/")
        if not os.path.isabs(c2) and "*" in c2:
            continue
        cands = [os.path.join(BASE, c2), os.path.join(KB, c2)]
        if not any(os.path.exists(x) for x in cands):
            name = os.path.basename(c2)
            found = False
            for dp, dn, fn in os.walk(BASE):
                if os.sep + ".git" + os.sep in dp:
                    continue
                if name in fn:
                    found = True
                    break
            if not found:
                bad.append({"file": f, "cited": c2})
R["broken_citations"] = bad[:40]
R["broken_citation_count"] = len(bad)

# 5) derived-file staleness (docx/pdf older than source md)
stale = []
for f in os.listdir(KB):
    if f.endswith((".docx", ".pdf")):
        dt = os.path.getmtime(os.path.join(KB, f))
        stem = re.split(r"[_（(]", f)[0]
        srcs = [m for m in allmd if m.startswith(stem.split(".")[0][:2] + "_")]
        for s in srcs:
            if os.path.getmtime(os.path.join(KB, s)) > dt:
                age_d = round((now - datetime.datetime.fromtimestamp(dt)).days, 1)
                src_d = round((now - datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(KB, s))) ).days, 1) if False else round((now - datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(KB, s)))).days, 1)
                stale.append({"derived": f, "derived_age_days": age_d, "newer_source": s, "source_age_days": src_d})
                break
R["stale_derived"] = stale

# 6) structure/naming audit
struct = []
for f in allmd:
    if f.endswith("_CN.md"):
        continue
    if f.startswith("_"):
        continue
    if not re.match(r"^\d{2}_", f):
        struct.append({"file": f, "issue": "无两位编号前缀（非模块正本？）"})
    elif f[:-3] + "_CN.md" not in allmd:
        struct.append({"file": f, "issue": "缺 CN 对应正本"})
R["structure_notes"] = struct

json.dump(R, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("inventory:", R["inventory"])
print("parity_mismatch:", len(R["parity_mismatch"]))
for p in R["parity_mismatch"][:8]:
    print("   ", p)
print("compliance_files_with_hits:", len(R["compliance"]))
for c in R["compliance"][:12]:
    print("   ", c["file"], c["hits"])
print("emails:", list(R["emails_found"].keys()))
print("warranty_residual:", len(R["warranty_residual"]))
for w in R["warranty_residual"][:6]:
    print("   ", w)
print("broken_citations:", R["broken_citation_count"])
for b in R["broken_citations"][:12]:
    print("   ", b["file"], "->", b["cited"])
print("stale_derived:", len(R["stale_derived"]))
for s in R["stale_derived"][:12]:
    print("   ", s)
print("structure_notes:", len(R["structure_notes"]))
for s in R["structure_notes"][:10]:
    print("   ", s)
