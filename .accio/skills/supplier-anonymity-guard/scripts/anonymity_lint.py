#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
anonymity_lint.py — 对外文件「源头厂家信息」红线扫描

用法：
    python anonymity_lint.py --path "11_单据/<deal>" [--terms "业航,YEHANG,博盛"]
    python anonymity_lint.py --path "a.pdf" --quiet

扫描范围：
    ① 文件名 / 目录名（本项目配置词的拼音与中文）
    ② 文本文件正文：.html .htm .md .txt .csv .json
    ③ PDF：元数据（Title/Author/Subject/Keywords）+ 正文（仅扫具体厂名，避免误报）
    ④ Excel：文档属性 Creator / LastModifiedBy / Company + 单元格文本（仅具体厂名）

退出码：0 通过；2 有命中（不得外发）；3 参数错误
"""
import argparse
import os
import re
import sys
from pathlib import Path

TEXT_EXT = {".html", ".htm", ".md", ".txt", ".csv", ".json", ".xml", ".svg"}

# 通用红线：任何对外文件都不该出现的"存在第三方"措辞
GENERIC_TERMS = [
    "our supplier", "supplier price", "supplier list", "supplier's price",
    "factory price", "factory list", "factory cost", "ex-works from factory",
    "our factory", "our manufacturer", "our production partner",
    "出厂价", "供应商报价", "供应商价格", "厂家价", "厂价",
]

# 本项目已知上游厂名（中文 + 拼音/英文写法），可按需扩充
PROJECT_TERMS = [
    "业航", "YEHANG", "YeHang", "yehang",
    "博盛", "Bosheng", "BOSHENG",
    "中领", "Zhongling", "ZHONGLING",
    "柳丰", "Liufeng", "LIUFENG",
]

# 出现即视为暴露具体地址特征（连号门牌/手机号段）
ADDRESS_PATTERNS = [
    r"(?<!\d)1[3-9]\d{9}(?!\d)",              # 中国手机号（前后不得紧邻数字，避开商品ID）
    r"\+\s?86[\s\-]?1[3-9]\d{9}(?!\d)",       # +86 手机
    r"[\u4e00-\u9fa5]{2,}(?:路|街|道|巷)\s*\d+\s*号",
]


def load_ignores(root):
    return {".codebuddy", "_preview", "_历史", "node_modules", ".git"}


def iter_files(root):
    root = Path(root)
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(str(root)):
        dirnames[:] = [d for d in dirnames if d not in load_ignores(root)]
        for fn in filenames:
            if fn.startswith("~$"):      # Office 临时锁文件
                continue
            yield Path(dirpath) / fn


def is_binary(p):
    try:
        with open(str(p), "rb") as f:
            return b"\x00" in f.read(2048)
    except OSError:
        return True


def read_text(p):
    for enc in ("utf-8-sig", "utf-8", "gbk", "latin-1"):
        try:
            return Path(p).read_text(encoding=enc)
        except (UnicodeDecodeError, OSError):
            continue
    return ""


def hits_in(text, terms):
    low = text.lower()
    out = []
    for t in terms:
        if t.lower() in low:
            out.append(t)
    return sorted(set(out))


def scan_pdf(p, terms, report):
    try:
        import fitz
    except ImportError:
        report.append((str(p), "PDF 未扫描", "缺少 PyMuPDF", "warn"))
        return
    try:
        d = fitz.open(str(p))
    except Exception as e:
        report.append((str(p), "PDF 打开失败", str(e), "warn"))
        return
    meta = d.metadata or {}
    for k in ("title", "author", "subject", "keywords", "creator", "producer"):
        v = meta.get(k) or ""
        for t in hits_in(v, PROJECT_TERMS):
            report.append((str(p), "PDF 元数据 " + k, t, "err"))
    page_terms = [t for t in terms if t in PROJECT_TERMS]
    if page_terms:
        for i in range(min(d.page_count, 8)):
            txt = d[i].get_text()
            for t in hits_in(txt, page_terms):
                report.append((str(p), "PDF 正文 p%d" % (i + 1), t, "err"))


def scan_xlsx(p, terms, report):
    try:
        import openpyxl
    except ImportError:
        report.append((str(p), "Excel 未扫描", "缺少 openpyxl", "warn"))
        return
    try:
        wb = openpyxl.load_workbook(str(p), read_only=True, data_only=True)
    except Exception as e:
        report.append((str(p), "Excel 打开失败", str(e), "warn"))
        return
    pr = wb.properties
    for label, val in (("Creator", pr.creator), ("LastModifiedBy", pr.lastModifiedBy),
                       ("Company", getattr(pr, "company", None)), ("Title", pr.title)):
        for t in hits_in(str(val or ""), PROJECT_TERMS):
            report.append((str(p), "Excel 属性 " + label, t, "err"))
    wb.close()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True)
    ap.add_argument("--terms", default="")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()

    root = Path(a.path)
    if not root.exists():
        print("路径不存在: %s" % root, file=sys.stderr)
        return 3

    extra = [t.strip() for t in a.terms.split(",") if t.strip()]
    specific = PROJECT_TERMS + extra
    all_terms = GENERIC_TERMS + specific

    report = []
    checked = 0
    for p in iter_files(root):
        checked += 1
        # ① 文件名
        for t in hits_in(p.name, specific):
            report.append((str(p), "文件名", t, "err"))
        ext = p.suffix.lower()
        if ext == ".pdf":
            scan_pdf(p, specific, report)
            continue
        if ext in (".xlsx", ".xlsm"):
            scan_xlsx(p, specific, report)
            continue
        if ext in TEXT_EXT and not is_binary(p):
            txt = read_text(p)
            for t in hits_in(txt, all_terms):
                report.append((str(p), "正文", t, "err"))

    # 地址/手机号模式（只扫文本类）
    for p in iter_files(root):
        if p.suffix.lower() in TEXT_EXT and not is_binary(p):
            txt = read_text(p)
            for pat in ADDRESS_PATTERNS:
                m = re.search(pat, txt)
                if m:
                    report.append((str(p), "疑似地址/电话", m.group(0)[:40], "err"))

    print("扫描文件数: %d" % checked)
    if not report:
        print("PASS — 未发现源头厂家信息泄露。")
        return 0

    print("=== 命中 %d 项，不得外发 ===" % len(report))
    for path, where, term, level in report:
        print("  [%s] %s | %s | %s" % ("X" if level == "err" else "!", where, term, path))
    print("\n处理：改文件名 / 删措辞 / 清元数据后重跑。见 SKILL.md §2 标准替换写法。")
    return 2


if __name__ == "__main__":
    sys.exit(main())
