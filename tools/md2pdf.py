# -*- coding: utf-8 -*-
"""markdown → PDF（阿里生意助手知识库上传件生成）。

两条路线：
  A. 原始路线（推荐，版式与历史件一致）：pandoc 出 HTML → headless Chrome/Edge 打印 PDF。
     ⚠ 本机沙箱会**静默拦截**浏览器进程（exit 0 但不落文件），故当前不可用；在普通桌面环境可直接用：
       pandoc "<in.md>" -s --toc --toc-depth=2 -c tools/md2pdf.css --embed-resources -o "<tmp>.html"
       chrome --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="<out.pdf>" "file:///<tmp>.html"
  B. 兜底路线（本脚本默认）：pandoc 出 HTML → PyMuPDF 内置排版引擎渲染 PDF，无需浏览器。

用法：
  python tools/md2pdf.py --out <输出目录> --md <a.md> --md <b.md> [...]
  可选：--font-size 13 --css tools/md2pdf.css --keep-html
"""
import argparse
import os
import subprocess
import sys
import tempfile

import pymupdf

DEFAULT_CSS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "md2pdf.css")


def md_to_html(md_path, html_path, css_path, toc=True):
    """pandoc：markdown → 独立 HTML（内嵌 CSS）。"""
    cmd = ["pandoc", md_path, "-s", "-c", css_path, "--embed-resources", "-o", html_path]
    if toc:
        cmd += ["--toc", "--toc-depth=2"]
    subprocess.run(cmd, check=True)


def html_to_pdf_pymupdf(html_path, pdf_path, css_path, font_size=13.0):
    """PyMuPDF 排版兜底：HTML(+CSS) → 分页 PDF。"""
    html = open(html_path, encoding="utf-8").read()
    css = open(css_path, encoding="utf-8").read()
    # PyMuPDF 不认 @page，用 root 字号与页边距控制版式。
    # 覆盖规则必须**追加在样式表之后**，否则被样式表内的同名规则盖掉。
    css = css + f"\nhtml {{ font-size: {font_size}px; }}\n"
    mediabox = pymupdf.paper_rect("a4")
    where = mediabox + (42, 42, -42, -42)

    def rectfn(rect_num, filled):
        return mediabox, where, pymupdf.Identity

    story = pymupdf.Story(html=html, user_css=css)
    doc = story.write_with_links(rectfn)
    try:
        doc.subset_fonts()
    except Exception:
        pass
    doc.save(pdf_path, garbage=4, deflate=True)
    doc.close()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="markdown → PDF（知识库上传件）")
    ap.add_argument("--md", action="append", required=True, help="输入 md（可多次）")
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--css", default=DEFAULT_CSS, help="打印样式表")
    ap.add_argument("--font-size", type=float, default=13.0, help="根字号 px（控制页数）")
    ap.add_argument("--keep-html", action="store_true", help="保留中间 HTML")
    ap.add_argument("--html-dir", default=None, help="中间 HTML 输出目录（默认临时目录）")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    if args.html_dir:
        os.makedirs(args.html_dir, exist_ok=True)

    for md in args.md:
        base = os.path.splitext(os.path.basename(md))[0]
        pdf_out = os.path.join(args.out, base + ".pdf")
        if args.keep_html and args.html_dir:
            html_path = os.path.join(args.html_dir, base + ".html")
        else:
            fd, html_path = tempfile.mkstemp(suffix=".html")
            os.close(fd)

        md_to_html(md, html_path, args.css)
        html_to_pdf_pymupdf(html_path, pdf_out, args.css, args.font_size)

        d = pymupdf.open(pdf_out)
        print("[OK] %s -> %s（%d 页，%d 字节）" % (md, pdf_out, d.page_count, os.path.getsize(pdf_out)))
        d.close()

        if not (args.keep_html and args.html_dir):
            os.remove(html_path)


if __name__ == "__main__":
    main()
