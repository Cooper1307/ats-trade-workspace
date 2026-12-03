# -*- coding: utf-8 -*-
"""MOTO 二号店知识库导出：模块 md -> 门禁 -> 阿里后台可识别格式。

产物（在 04_知识库/02_可上传/）：
  1) MOTO_KB_<模块>_20261203.docx  —— 每模块一份，pandoc 生成
  2) MOTO_KB_合并_20261203.docx    —— 全模块合并终审稿
  3) MOTO_私域问答_20261203.xlsx   —— 官方模板 qa_templates 工作表（若模板存在）
门禁不过不出件。用法: python tools/moto_kb_publish.py
"""
import glob
import io
import os
import re
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = os.path.join(BASE, "ATS MOTO 子店铺 二号店铺 摩托车汽配")
MODULES = os.path.join(SHOP, "04_知识库", "01_模块正本")
OUT = os.path.join(SHOP, "04_知识库", "02_可上传")
TPL = "C:/Users/Lenovo/Downloads/02_文档与表格/私域问答知识模版.xlsx"
DATE = "20261203"

# 硬门禁：命中即阻断
HARD = [
    ("英文双引号", re.compile(r'"')),
    ("法人姓名", re.compile(r"Shujun Tan", re.IGNORECASE)),
    ("一号店主体", re.compile(r"ATS INTERNATIONAL TRADING", re.IGNORECASE)),
    ("一号店联系人", re.compile(r"Cooper Chen", re.IGNORECASE)),
    ("一号店质保口径", re.compile(r"12[- ]?(month|个月)|12个月", re.IGNORECASE)),
    ("一号店免运费口径", re.compile(r"800\s?USD|800美金|800美元", re.IGNORECASE)),
    ("一号店交期口径", re.compile(r"7\s?(to|~|-)\s?8\s?(working\s?days|天)", re.IGNORECASE)),
    ("内部标注残留", re.compile(r"\[待核\]|\[内部\]|待 web-verify|主会话未二次复核")),
]
# 这些词出现在"反例/内部提醒"行时豁免（含 禁/不得/红线/待核/不出现 等）
EXEMPT = re.compile(r"不得|禁止|禁入|红线|待核|未核|内部|不出现|不构成|不是|不写|非对外|参照|误拼|拼写错误|矛盾", re.IGNORECASE)


def gate(path):
    text = open(path, encoding="utf-8").read()
    hits = []
    for i, line in enumerate(text.split("\n"), 1):
        if EXEMPT.search(line):
            continue
        for name, rx in HARD:
            if rx.search(line):
                hits.append((i, name, line.strip()[:70]))
    return hits


def strip_internal(text):
    """导出前剥掉内部标注行：法人 [内部] 行、主体关系内部提示行、免责声明中的内部提醒。"""
    out = []
    for line in text.split("\n"):
        if "[内部]" in line or "法定代表人" in line or "法人姓名" in line:
            continue
        if "ATS INTERNATIONAL TRADING" in line:
            continue
        out.append(line)
    return "\n".join(out)


def main():
    files = sorted(f for f in os.listdir(MODULES) if f.endswith(".md"))
    print("模块数:", len(files))
    blocked = False
    passed = []
    for f in files:
        hits = gate(os.path.join(MODULES, f))
        if hits:
            blocked = True
            print("阻断:", f)
            for i, name, line in hits[:6]:
                print(f"  L{i} [{name}] {line}")
        else:
            passed.append(f)
            print("通过:", f)
    if blocked:
        print("存在阻断项，不生成任何导出件。")
        return 1
    if not passed:
        print("无模块可导出。")
        return 1

    merged = []
    for f in passed:
        src = os.path.join(MODULES, f)
        stem = os.path.splitext(f)[0]
        clean = strip_internal(open(src, encoding="utf-8").read())
        # 逐模块 docx（用脱敏后的临时 md，不改正本）
        tmp = os.path.join(OUT, f"._{stem}_{DATE}.md")
        open(tmp, "w", encoding="utf-8").write(clean)
        docx = os.path.join(OUT, f"MOTO_KB_{stem}_{DATE}.docx")
        subprocess.run(["pandoc", tmp, "-o", docx, "--from", "gfm+pipe_tables", "--to", "docx"], check=True)
        os.remove(tmp)
        merged.append(clean.strip())
        print("生成:", os.path.basename(docx))

    # 合并终审稿
    mdpath = os.path.join(OUT, f"MOTO_KB_合并_{DATE}.md")
    open(mdpath, "w", encoding="utf-8").write("\n\n---\n\n".join(merged))
    all_docx = os.path.join(OUT, f"MOTO_KB_合并_{DATE}.docx")
    subprocess.run(["pandoc", mdpath, "-o", all_docx, "--from", "gfm+pipe_tables", "--to", "docx"], check=True)
    print("生成:", os.path.basename(all_docx))

    # 官方私域问答 Excel：从 M05 抽 Q/A，写入模板 qa_templates 的第3行起
    if os.path.exists(TPL):
        try:
            import openpyxl
        except ImportError:
            print("提示: 未安装 openpyxl，跳过 xlsx（pip install openpyxl）")
        else:
            m05 = open(os.path.join(MODULES, "M05_buyer_qa.md"), encoding="utf-8").read()
            qa = re.findall(r"\*\*Q\*\*: (.+?)\n\n\*\*A\*\*: (.+?)(?=\n\n|\Z)", m05, re.S)
            wb = openpyxl.load_workbook(TPL)
            ws = wb["qa_templates"] if "qa_templates" in wb.sheetnames else wb.active
            for r in range(3, ws.max_row + 1):
                ws.cell(r, 1).value = None
                ws.cell(r, 2).value = None
            for i, (q, a) in enumerate(qa, 3):
                ws.cell(i, 1).value = i - 2
                ws.cell(i, 2).value = f"Q: {q.strip()}\nA: {a.strip()}"
            outxlsx = os.path.join(OUT, f"MOTO_私域问答_{DATE}.xlsx")
            wb.save(outxlsx)
            print("生成:", os.path.basename(outxlsx), "问答数:", len(qa))
    else:
        print("提示: 官方模板未找到，跳过 xlsx:", TPL)

    print("\n全部导出完成（终审稿，上传仍需用户批准）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
