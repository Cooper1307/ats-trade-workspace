# -*- coding: utf-8 -*-
"""
extract_text.py · 多格式文本抽取 CLI（可复用）

把 docx / pdf / pptx / xlsx / csv / txt 抽成纯文本打印到 stdout，
供蒸馏/审查读取。不改动源文件。

用法:
  python -X utf8 extract_text.py <文件> [--limit N]
  --limit N   最多输出 N 行（防超大文件刷屏），默认 0=不限
"""
import os
import sys
import argparse


def _docx(path):
    import docx
    d = docx.Document(path)
    out = []
    for p in d.paragraphs:
        if p.text.strip():
            out.append(p.text)
    for ti, t in enumerate(d.tables, 1):
        out.append("\n[表格 %d]" % ti)
        for row in t.rows:
            cells = [c.text.strip() for c in row.cells]
            out.append(" | ".join(cells))
    return "\n".join(out)


def _pdf(path):
    import fitz
    doc = fitz.open(path)
    out = []
    for pi in range(doc.page_count):
        out.append("\n--- 第 %d 页 ---" % (pi + 1))
        out.append(doc[pi].get_text())
    return "\n".join(out)


def _pptx(path):
    from pptx import Presentation
    prs = Presentation(path)
    out = []
    for si, slide in enumerate(prs.slides, 1):
        out.append("\n=== 幻灯片 %d ===" % si)
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    txt = "".join(r.text for r in para.runs).strip()
                    if txt:
                        out.append(txt)
            if shape.has_table:
                for row in shape.table.rows:
                    out.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n".join(out)


def _xlsx(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    out = []
    for ws in wb.worksheets:
        out.append("\n### 表: %s (维度 %d x %d)" % (ws.title, ws.max_row, ws.max_column))
        for row in ws.iter_rows(values_only=True):
            cells = ["" if v is None else str(v) for v in row]
            if any(cells):
                out.append(" | ".join(cells))
    return "\n".join(out)


def _csv(path):
    import csv
    out = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f):
            out.append(" | ".join(row))
    return "\n".join(out)


def _txt(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def extract(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return _docx(path)
    if ext == ".pdf":
        return _pdf(path)
    if ext == ".pptx":
        return _pptx(path)
    if ext in (".xlsx", ".xlsm"):
        return _xlsx(path)
    if ext == ".csv":
        return _csv(path)
    if ext in (".txt", ".md"):
        return _txt(path)
    # doc / 其他二进制：尝试读文本失败就报错
    return "[不支持的扩展名: %s]" % ext


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", help="待抽取文件")
    ap.add_argument("--limit", type=int, default=0, help="最多输出行数，0=不限")
    args = ap.parse_args()
    if not os.path.isfile(args.file):
        print("文件不存在:", args.file)
        return 1
    text = extract(args.file)
    lines = text.splitlines()
    if args.limit and len(lines) > args.limit:
        lines = lines[: args.limit]
        lines.append("\n... [--limit 截断，剩余 %d 行]" % (len(text.splitlines()) - args.limit))
    sys.stdout.write("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
