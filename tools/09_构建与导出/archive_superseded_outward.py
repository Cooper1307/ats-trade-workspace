import io
import os
import re
import shutil
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# 工作区路径集中放在 tools/paths_common.py，换机器不用改这里。
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths_common import (ROOT as BASE, ARCHIVE_SUPERSEDED_DIR as ARCH,
                          ARCHIVE_SUPERSEDED_MAP as MP_PATH)

KB = os.path.join(BASE, "09_阿里后台AI知识库")
DEST = os.path.join(KB, "单篇Word_20261104")
APPLY = "--apply" in sys.argv


def count_files(root):
    n = 0
    for dirpath, dirnames, filenames in os.walk(root):
        n += len(filenames)
    return n


def gate_block(text):
    pats = [
        re.compile(r"152[\s-]?8265[\s-]?1307"),
        re.compile(r"cooper\.c@|maxtan@", re.IGNORECASE),
        re.compile(r"12[- ]?(month|个月)", re.IGNORECASE),
    ]
    bad = []
    for i, line in enumerate(text.split("\n"), 1):
        for rx in pats:
            if rx.search(line):
                bad.append((i, line.strip()[:80]))
    return bad


# 1) 补 16a 单篇 Word
src16a = os.path.join(KB, "16a_translation_accuracy_rules_kb.md")
t16a = open(src16a, encoding="utf-8").read()
b = gate_block(t16a)
if b:
    print("16a 门禁阻断:", b[:3])
else:
    out16a = os.path.join(DEST, "16a_translation_accuracy_rules_kb_v1_20261104.docx")
    if os.path.exists(out16a):
        print("16a 已存在")
    else:
        subprocess.run(["pandoc", src16a, "-o", out16a, "--from", "gfm+pipe_tables", "--to", "docx"])
        print("16a 生成:", "ok" if os.path.exists(out16a) else "FAIL")


# 2) 旧对外件清单（只认 10 月版：docx/pdf 且不含 v2_/v3_ 版本戳）
def is_old(name):
    if not (name.endswith(".docx") or name.endswith(".pdf")):
        return False
    return ("v2_20261104" not in name) and ("v3_20261104" not in name)


plan = []
for f in sorted(os.listdir(KB)):
    p = os.path.join(KB, f)
    if os.path.isfile(p) and is_old(f):
        plan.append((p, os.path.join(ARCH, "09根目录", f)))

wd = os.path.join(KB, "外传版本")
if os.path.isdir(wd):
    for f in sorted(os.listdir(wd)):
        p = os.path.join(wd, f)
        if os.path.isfile(p) and is_old(f):
            plan.append((p, os.path.join(ARCH, "外传版本", f)))

fb = os.path.join(KB, "kb_backup_for_feishu")
if os.path.isdir(fb):
    for dirpath, dirnames, filenames in os.walk(fb):
        for f in sorted(filenames):
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, fb)
            plan.append((p, os.path.join(ARCH, "kb_backup_for_feishu", rel)))

print("待归档文件数:", len(plan))
by_group = {}
for s, d in plan:
    g = os.path.relpath(d, ARCH).split(os.sep)[0]
    by_group[g] = by_group.get(g, 0) + 1
print("分组:", by_group)

if not APPLY:
    print("\n[演练模式] 未移动任何文件。加 --apply 才执行。")
    for s, d in plan[:6]:
        print("   ", os.path.relpath(s, KB), "->", os.path.relpath(d, BASE))
    sys.exit(0)

before = count_files(BASE)
moved = 0
skipped = 0
log = []
for s, d in plan:
    if os.path.exists(d):
        skipped += 1
        print("SKIP 目标已存在:", d)
        continue
    os.makedirs(os.path.dirname if False else __import__("os").path.dirname(d), exist_ok=True)
    shutil.move(s, d)
    moved += 1
    log.append((s, d))

after = count_files(BASE)
mp = MP_PATH
with open(mp, "w", encoding="utf-8") as fh:
    fh.write("原路径\t归档路径\n")
    for a, c in log:
        fh.write(a + "\t" + c + "\n")
print("移动:", moved, "跳过:", skipped)
print("移动前文件总数:", before, "移动后:", after, "守恒:", before == after)
