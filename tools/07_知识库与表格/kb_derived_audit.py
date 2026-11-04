import io
import os
import re
import sys
import zipfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
KB = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务\\09_阿里后台AI知识库"

PATS = {
    "12个月质保": re.compile(r"12[- ]?(month|个月)", re.I),
    "个人手机": re.compile(r"152\s?8265\s?1307|15282651307"),
    "个人邮箱": re.compile(r"cooper\.c@|maxtan@", re.I),
    "绝对化": re.compile(r"100\s?%|fully compatible|zero damage|guarantee", re.I),
    "自有工厂类": re.compile(r"our own factory|assembly line|manufacturing base|自有工厂", re.I),
}


def docx_text(path):
    try:
        z = zipfile.ZipFile(path)
    except Exception as e:
        return None
    try:
        xml = z.read("word/document.xml") if "word/document.xml" in z.namelist() else z.read("word/document.xml")
    except Exception:
        try:
            xml = z.read("word/document.xml")
        except Exception:
            return None
    t = xml.decode("utf-8", errors="replace")
    return re.sub("<[^>]+>", "", t)


def scan(folder):
    p = os.path.join if False else os.path.join(KB, folder)
    if not os.path.isdir(p):
        print("MISSING " + folder)
        return
    print("### " + folder)
    tot = {}
    for dp, dn, fn in os.walk(p):
        for x in sorted(fn):
            fp = os.path.join(dp, x)
            rel = os.path.relpath(fp, p)
            if x.endswith(".docx"):
                t = docx_text(fp)
                if t is None:
                    print("   [无法解包] " + rel)
                    continue
            elif x.endswith((".md", ".txt")):
                t = open(fp, encoding="utf-8", errors="replace").read()
            else:
                continue
            row = {}
            for k, rx in PATS.items():
                c = len(rx.findall(t))
                if c:
                    row[k] = c
                    tot[k] = tot.get(k, 0) + c
            if row:
                print("   " + rel[:66] + " :: " + str(row))
    print("   小计: " + str(tot))
    print("")


for f in ["外传版本", "kb_backup_for_feishu", "kb_xlsx"]:
    scan(f)

print("=== 模块 10 抬头行原文 ===")
for name, ln in [("10_customization_and_oem_engineering_kb.md", 8), ("10_customization_and_oem_engineering_kb_CN.md", 7), ("_internal_kb_fact_check.md", 61)]:
    lines = open(os.path.join(KB, name), encoding="utf-8").read().split("\n")
    print("  " + name + ":" + str(ln) + "| " + lines[ln - 1].strip()[:150])
