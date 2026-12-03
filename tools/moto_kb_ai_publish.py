# -*- coding: utf-8 -*-
"""MOTO 阿里 AI 专用干净版导出：05_阿里AI专用知识库 -> 阿里可识别 docx + 官方 xlsx。

与 moto_kb_publish.py 的区别：本脚本不读 04_知识库（那份带内部标注），只读 05_ 干净正本。
门禁更严：禁中文、禁 [标注]、禁路径、禁待核、禁法人/一号店名、禁英文双引号、禁价格/质保数字。
用法: python tools/moto_kb_ai_publish.py
"""
import io
import os
import re
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOP = os.path.join(BASE, "ATS MOTO 子店铺 二号店铺 摩托车汽配")
SRC = os.path.join(SHOP, "05_阿里AI专用知识库")
OUT = os.path.join(SHOP, "05_阿里AI专用知识库", "导出件")
DATE = "20261203"
TPL_QA = "C:/Users/Lenovo/Downloads/02_文档与表格/私域问答知识模版.xlsx"
TPL_SALES = "C:/Users/Lenovo/Downloads/02_文档与表格/销售技巧.xlsx"

# 严格门禁：干净正本不该命中任何一条
HARD = [
    ("中文字符", re.compile(r"[\u4e00-\u9fff]")),
    ("方括号标注", re.compile(r"\[[^\]]+\]")),
    ("内部来源路径", re.compile(r"\.\./|ATS MOTO|02_蒸馏|04_知识库|03_素材库|压缩文件")),
    ("待核/置信度词", re.compile(r"待核|置信|待确认|To be confirmed|web-verify|未复核|来源", re.IGNORECASE)),
    ("法人姓名", re.compile(r"Shujun", re.IGNORECASE)),
    ("一号店主体/联系人", re.compile(r"ATS INTERNATIONAL TRADING|Cooper Chen", re.IGNORECASE)),
    ("一号店口径", re.compile(r"12[- ]?(month|个月)|800\s?USD|800美元|7\s?(to|~|-)\s?8\s?working\s?days", re.IGNORECASE)),
    ("英文双引号", re.compile(r'"')),
    ("价格数字", re.compile(r"\$\s?\d|\bUSD\s?\d|\bEUR\s?\d|\bRMB\s?\d")),
]


def gate(path):
    text = open(path, encoding="utf-8").read()
    hits = []
    for i, line in enumerate(text.split("\n"), 1):
        for name, rx in HARD:
            if rx.search(line):
                hits.append((i, name, line.strip()[:70]))
    return hits


def main():
    files = sorted(f for f in os.listdir(SRC) if f.endswith(".md"))
    print("干净正本数:", len(files))
    blocked = False
    for f in files:
        hits = gate(os.path.join(SRC, f))
        if hits:
            blocked = True
            print("阻断:", f)
            for i, name, line in hits[:6]:
                print(f"  L{i} [{name}] {line}")
        else:
            print("通过:", f)
    if blocked:
        print("存在阻断项，不生成任何导出件。")
        return 1
    os.makedirs(OUT, exist_ok=True)
    merged = []
    for f in files:
        src = os.path.join(SRC, f)
        stem = os.path.splitext(f)[0]
        docx = os.path.join(OUT, f"MOTO_AI_{stem}_{DATE}.docx")
        subprocess.run(["pandoc", src, "-o", docx, "--from", "gfm+pipe_tables", "--to", "docx"], check=True)
        merged.append(open(src, encoding="utf-8").read().strip())
        print("生成:", os.path.basename(docx))

    mdpath = os.path.join(OUT, f"MOTO_AI_合并_{DATE}.md")
    open(mdpath, "w", encoding="utf-8").write("\n\n---\n\n".join(merged))
    all_docx = os.path.join(OUT, f"MOTO_AI_合并_{DATE}.docx")
    subprocess.run(["pandoc", mdpath, "-o", all_docx, "--from", "gfm+pipe_tables", "--to", "docx"], check=True)
    print("生成:", os.path.basename(all_docx))

    # 官方私域问答模板：Q/A 从第 3 行起
    try:
        import openpyxl
    except ImportError:
        print("提示: 未安装 openpyxl，跳过 xlsx")
    else:
        qa_src = open(os.path.join(SRC, "05_qa_pairs.md"), encoding="utf-8").read()
        qa = re.findall(r"Q: (.+?)\nA: (.+?)(?=\n\n|\Z)", qa_src, re.S)
        for tpl, sheet, out_name in [
            (TPL_QA, "qa_templates", f"MOTO_AI_私域问答_{DATE}.xlsx"),
            (TPL_SALES, "Sheet1", f"MOTO_AI_销售技巧_{DATE}.xlsx"),
        ]:
            if not os.path.exists(tpl):
                print("提示: 模板未找到，跳过", tpl)
                continue
            wb = openpyxl.load_workbook(tpl)
            ws = wb[sheet]
            for r in range(3, ws.max_row + 1):
                ws.cell(r, 1).value = None
                ws.cell(r, 2).value = None
            for i, (q, a) in enumerate(qa, 3):
                ws.cell(i, 1).value = i - 2
                ws.cell(i, 2).value = f"Q: {q.strip()}\nA: {a.strip()}"
            out = os.path.join(OUT, out_name)
            wb.save(out)
            print("生成:", out_name, "问答数:", len(qa))

    print("\n干净版导出完成（终审稿，上传仍需用户批准）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
