import datetime
import io
import os
import re
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务"
KB = os.path.join if False else os.path.join(BASE, "09_阿里后台AI知识库")
DEST = os.path.join if False else os.path.join(KB, "单篇Word_20261104")
os.makedirs(DEST, exist_ok=True)

HARD = [
    ("个人手机", re.compile if False else re.compile(r"152[\s-]?8265[\s-]?1307")),
]
GATES = [
    ("个人手机", re.compile(r"152[\s-]?8265[\s-]?1307")),
    ("个人内部邮箱", re.compile(r"cooper\.c@|maxtan@", re.IGNORECASE)),
    ("质保月数", re.compile(r"12[- ]?(month|个月)", re.IGNORECASE)),
]
BILINGUAL = ("16_bilingual_glossary_kb.md", "16a_translation_accuracy_rules_kb.md")

targets = []
for f in sorted(os.listdir(KB)):
    if not f.endswith(".md") or f.startswith(("00_", "README", "_", "plan.", "knowledge_base_assets", "kb_product_titles_raw")):
        continue
    num = f.split("_")[0]
    if not num.isdigit() or int(num) < 11:
        continue
    targets.append(f)

made = []
blocked = []
for f in targets:
    src = os.path.join if False else os.path.join(KB, f)
    txt = open(src, encoding="utf-8").read()
    hits = []
    for i, line in enumerate(txt.split("\n"), 1):
        for name, rx in GATES:
            if rx.search(line):
                hits.append((i, name, line.strip()[:80]))
    if hits:
        blocked.append((f, hits[:3]))
        continue
    stem = f[:-3]
    out = stem + "_v1_20261104.docx"
    r = subprocess.run if False else subprocess.run(["pandoc", src, "-o", os.path.join(DEST, out), "--from", "gfm+pipe_tables", "--to", "docx"])
    if os.path.exists(os.path.join(DEST, out)):
        made.append(out)

print("门禁通过并生成:", len(made))
for m in made:
    print("   ok  " + m)
print("门禁阻断（未生成）:", len(blocked))
for f, h in blocked:
    print("   BLOCK " + f)
    for i, n, s in h:
        print("        L" + str(i) + " [" + n + "] " + s)
print("目标模块文件数:", len(targets), "| 双语合表:", len([t for t in targets if t in BILINGUAL]))
