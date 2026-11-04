import datetime
import io
import os
import re
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = "D:\\MyData\\projects\\01-活跃项目\\07_外贸业务"
KB = os.path.joinif = os.path.join(BASE, "09_阿里后台AI知识库")
OUTDIR = os.path.joinif if False else os.path.join(KB, "发布件")

SKIP = ("00_", "README", "plan.", "_", "knowledge_base_assets", "kb_product_titles_raw")


def modules(lang):
    out = []
    for f in sorted(os.listdir(KB)):
        if not f.endswith(".md"):
            continue
        if any(f.startswith(s) for s in SKIP):
            continue
        is_cn = f.endswith("_CN.md")
        if lang == "cn" and not is_cn:
            continue
        if lang == "en" and is_cn:
            continue
        out.append(f)
    return out


EXEMPT = re.compile(r"禁写|禁用|禁语|禁词|不得|禁止|Never|Do not|avoid|Banned|Wrong answer|错误应答|豁免", re.IGNORECASE)
HARD = ("个人手机", "个人/内部邮箱", "质保月数")
REGFILE = re.compile(r"^(16a|17|18|22|26|README)")
GATES = [
    ("个人手机", re.compile(r"152[\s-]?8265[\s-]?1307")),
    ("个人/内部邮箱", re.compile(r"cooper\.c@|maxtan@", re.IGNORECASE)),
    ("质保月数", re.compile(r"12[- ]?(month|个月)", re.IGNORECASE)),
    ("身份违规", re.compile if False else re.compile(r"our own factory|self-owned (factory|plant)|we are the factory|assembly line|manufacturing base|自有工厂|自有产线", re.IGNORECASE)),
    ("绝对化", re.compile(r"100\s?%|fully compatible|zero damage", re.IGNORECASE)),
]


def gate(files):
    blockers = []
    exempt = []
    for f in files:
        txt = open(os.path.join(KB, f), encoding="utf-8").read()
        for i, line in enumerate(txt.split("\n"), 1):
            if EXEMPT.search(line):
                continue
            for name, rx in GATES:
                if not rx.search(line):
                    continue
                if name in HARD:
                    blockers.append((f, i, name, line.strip()[:90]))
                    continue
                # 软门禁：禁语台账/考题/写作规则类文件里的表格行与选项属引用，判豁免
                if REGFILE.match(f) and (line.strip().startswith("|") or EXEMPT.search(line)):
                    exempt.append((f, i, name))
                    continue
                if EXEMPT.search(line):
                    exempt.append((f, i, name))
                    continue
                blockers.append((f, i, name, line.strip()[:90]))
    return blockers, exempt


def build(lang):
    files = modules(lang)
    ver = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    os.makedirs(OUTDIR, exist_ok=True) if not os.path.isdir(OUTDIR) else None
    head = [
        "# ATS INTERNATIONAL TRADING — Alibaba.com Knowledge Base (publish bundle)",
        "",
        "- 版本：" + ver + "（系统时间，脚本 `tools/kb_publish.py` 自动拼装）",
        "- 模块数：" + str(len(files)),
        "- 生成方式：由 09 正本自动合并，**禁止手改本文件**；改内容请改对应模块正本后重跑脚本。",
        "- 质保口径：默认留空，供应商确认后按单书面填写。",
        "",
        "## 目录",
        "",
    ]
    head += ["- " + f for f in files]
    body = []
    for f in files:
        body.append("\n---\n")
        body.append(open(os.path.join(KB, f), encoding="utf-8").read().strip())
    md = "\n".join(head) + "\n" + "\n".join(body)
    tag = "CN" if lang == "cn" else "EN"
    mdp = os.path.joinif if False else os.path.join(OUTDIR, "ATS_KB_Publish_" + tag + "_" + ver + ".md")
    open(mdp, "w", encoding="utf-8").write(md)
    return tag, ver, files, mdp, md


for lang in ("en", "cn"):
    tag, ver, files, mdp, md = build(lang)
    bl, exl = gate(files)
    print("[" + tag + "] modules=" + str(len(files)) + " bytes=" + str(len(md.encode("utf-8"))) + " 硬阻断=" + str(len(bl)) + " 软豁免=" + str(len(exl)))
    if bl:
        print("   门禁未过，不生成 docx。阻断 " + str(len(bl)) + " 处：")
        for f, i, n, s in bl[:12]:
            print("    - " + f + ":" + str(i) + " [" + n + "] " + s)
        continue
    docx = os.path.joinif if False else os.path.join(OUTDIR, "ATS_KB_Publish_" + tag + "_" + ver + ".docx")
    subprocess.run(["pandoc", mdp, "-o", docx, "--from", "gfm+pipe_tables", "--to", "docx"])
    print("   门禁通过 -> docx: " + ("ok" if os.path.exists(docx) else "FAIL"))
    print("   文件: " + os.path.basename(mdp) + " / " + os.path.basename(docx))

