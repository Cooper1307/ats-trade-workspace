# -*- coding: utf-8 -*-
"""外汇水单命名规范化：从 PDF 内容提取银行/账单日期，保留原号（可追溯）。
新名 = 外汇水单_<CITI-SG|CITI-HK|BANK>_<YYYYMMDD|->__<原号>.pdf
默认 dry-run；--apply 用 git mv（已跟踪）/ os.rename（未跟踪）。
"""
import os, re, subprocess, sys
import fitz

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
DIR = os.path.join(ROOT, r"11_单据\外汇水单_20261103")
GO = "--apply" in sys.argv
SELF_DOCS = ("方案_工作区结构治理_20261103", "文件名体检_执行_20261103")

def refcount(name):
    p = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-l",
                        "--fixed-strings", "--", name, "--", "*.md", "*.py", "*.json", "*.txt", "*.csv"],
                       cwd=ROOT, capture_output=True, text=True)
    files = [x for x in (p.stdout or "").splitlines() if x.strip()]
    files = [x for x in files if not any(s in x for s in SELF_DOCS)]
    return len(files)

def tracked(rel):
    p = subprocess.run(["git", "ls-files", "--", rel], cwd=ROOT, capture_output=True, text=True)
    return bool((p.stdout or "").strip())

def parse(pdf):
    doc = fitz.open(pdf)
    t = " ".join(doc[0].get_text().split())
    up = t.upper()
    # 类型
    if "PAYCARD" in up or "PAYMENT DETAILS" in up or "ORDER NO" in up:
        typ = "平台支付记录"
    else:
        typ = "外汇水单"
    # 银行
    bank = ""
    if "CITIBANK" in up:
        if "HONGKONG" in up or "HONG KONG" in up:
            bank = "CITI-HK"
        elif "SINGAPORE" in up:
            bank = "CITI-SG"
        else:
            bank = "CITI"
    elif "BANK OF CHINA" in up:
        bank = "BOC"
    elif "HSBC" in up:
        bank = "HSBC"
    # 日期（优先 YYYY-MM-DD，再 DD/MM/YYYY 或 DD-MM-YYYY）
    dt = ""
    m = re.search(r'(20\d{2})[-/](\d{1,2})[-/](\d{1,2})', t)
    if m:
        dt = f"{m.group(1)}{int(m.group(2)):02d}{int(m.group(3)):02d}"
    else:
        m = re.search(r'(\d{1,2})[-/](\d{1,2})[-/](20\d{2})', t)
        if m:
            dt = f"{m.group(3)}{int(m.group(2)):02d}{int(m.group(1)):02d}"
    return typ, bank, dt

def main():
    files = [f for f in sorted(os.listdir(DIR)) if f.lower().endswith(".pdf")]
    plan = []
    for f in files:
        if f.startswith("外汇水单_") or f.startswith("平台支付记录_"): continue
        p = os.path.join(DIR, f)
        typ, bank, dt = parse(p)
        stem = os.path.splitext(f)[0]
        seg = [typ]
        if bank: seg.append(bank)
        if dt: seg.append(dt)
        seg.append(stem)
        new = "_".join(seg) + ".pdf"
        rc = refcount(stem)
        plan.append((f, new, rc))
    print(f"候选 {len(plan)}；被引用(跳过) {sum(1 for x in plan if x[2])}")
    for f, new, rc in plan:
        print(f"  [{'REF'+str(rc) if rc else 'ok'}] {f}  ->  {new}")
    todo = [x for x in plan if x[2] == 0]
    print(f"可改 {len(todo)}")
    if not GO:
        print("[dry-run]"); return
    ok = skip = 0
    for f, new, rc in todo:
        src = os.path.join(DIR, f); dst = os.path.join(DIR, new)
        if not os.path.exists(src): print("  MISS", f); skip += 1; continue
        if os.path.exists(dst): print("  EXIST", new); skip += 1; continue
        rel = os.path.relpath(src, ROOT)
        if tracked(rel):
            subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", rel,
                            os.path.relpath(dst, ROOT)], cwd=ROOT, check=False)
        else:
            os.rename(src, dst)
        ok += 1
    print(f"[apply] 改名 {ok}  跳过 {skip}")

if __name__ == "__main__":
    main()
