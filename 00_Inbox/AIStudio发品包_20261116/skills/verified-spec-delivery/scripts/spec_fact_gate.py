#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
spec_fact_gate.py — 对外规格书「只输出已确认数据」闸门 + 多语种 PDF 出图

用法：
    python spec_fact_gate.py --manifest X.json --out Y.pdf [--preview-dir DIR] [--keep-html]

闸门规则：
    每个字段/每行/每个价格必须带 src（来源编号）与 conf。
    conf 只允许 verified / derived；出现 inferred / unconfirmed / fabricated 直接退出码 2。
    被拦下时不得绕过，只能补来源或删字段。

依赖：
    Microsoft Edge（headless 打印 PDF）、PyMuPDF（页数校验与预览）
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ALLOWED_CONF = ("verified", "derived")

CSS = """
@page { size: %(page)s; margin: 11mm 13mm 9mm 13mm; }
* { box-sizing: border-box; }
body { margin:0; padding:0; font-family:"Helvetica Neue",Helvetica,Arial,"Segoe UI",sans-serif;
       color:#132442; background:#fff; font-size:8.8pt; line-height:1.35;
       -webkit-print-color-adjust:exact; print-color-adjust:exact; }
.page { page-break-after: always; }
.page:last-child { page-break-after: auto; }
header { border-bottom:2pt solid #132442; padding-bottom:3.2mm; margin-bottom:3.2mm;
         display:flex; justify-content:space-between; align-items:flex-end; }
.brand { font-size:12pt; font-weight:700; letter-spacing:.04em; }
.brand small { display:block; font-size:6.4pt; font-weight:400; letter-spacing:.18em; color:#6b7280; margin-top:1.3mm; }
.doc-meta { text-align:right; font-size:6.8pt; color:#6b7280; line-height:1.55; }
.doc-meta strong { color:#132442; }
h1 { font-size:13pt; margin:0 0 1.2mm; font-weight:700; letter-spacing:-.01em; }
.sub { font-size:8pt; color:#5b6472; margin:0 0 3.2mm; }
h2 { font-size:7.8pt; font-weight:700; letter-spacing:.14em; text-transform:uppercase;
     color:#132442; margin:4mm 0 1.8mm; padding-bottom:1mm; border-bottom:.75pt solid #c9ced6; }
table { width:100%; border-collapse:collapse; }
th,td { text-align:left; padding:1.35mm 2.3mm; border-bottom:.5pt solid #e3e6ea; vertical-align:top; }
th { font-size:6.6pt; letter-spacing:.08em; text-transform:uppercase; color:#6b7280; font-weight:600; background:#f6f7f9; }
td.k { width:34%; color:#3d4757; white-space:nowrap; }
td.v { font-weight:600; }
tr.hl td { background:#fdf6e9; }
.grid2 { display:flex; gap:5mm; } .grid2 > div { flex:1; }
.price-box { border:1pt solid #132442; }
.price-head { background:#132442; color:#fff; padding:1.7mm 3.2mm; font-size:6.6pt; letter-spacing:.14em; text-transform:uppercase; }
.price-row { display:flex; justify-content:space-between; align-items:baseline;
             padding:1.9mm 3.2mm; border-bottom:.5pt solid #e3e6ea; font-size:8.6pt; }
.price-row:last-child { border-bottom:none; }
.price-row b { font-size:11pt; }
.price-note { font-size:6.8pt; color:#6b7280; padding:0 3.2mm 2mm; line-height:1.4; }
ul { margin:0; padding-left:4mm; } li { margin-bottom:.8mm; }
.muted { color:#6b7280; }
.legend { font-size:6.4pt; color:#9aa1ac; margin-top:1.4mm; }
footer { margin-top:3.6mm; padding-top:1.8mm; border-top:.75pt solid #c9ced6;
         font-size:6.3pt; color:#8b93a0; display:flex; justify-content:space-between; }
.mono { font-variant-numeric: tabular-nums; }
"""

MATRIX_CSS = """
body { font-size:7.3pt; line-height:1.2; }
header { padding-bottom:2mm; margin-bottom:2mm; }
.brand { font-size:10.5pt; } .brand small { font-size:5.8pt; }
h1 { font-size:11pt; margin-bottom:.8mm; }
.sub { font-size:6.8pt; margin-bottom:2mm; }
th,td { padding:.7mm 1.7mm; }
th { font-size:6pt; }
footer { margin-top:2mm; padding-top:1.4mm; }
"""

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def resolve(node, locale):
    """节点取值：字符串原样返回；字典按 locale 取，缺则回落 en，再缺取第一个。"""
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, dict):
        if locale in node:
            return str(node[locale])
        if "en" in node:
            return str(node["en"])
        return str(next(iter(node.values())))
    return str(node)


class Gate(object):
    def __init__(self):
        self.errors = []
        self.dropped = []

    def cell(self, obj, where, src=None, conf=None):
        src = obj.get("src", src) if isinstance(obj, dict) else src
        conf = obj.get("conf", conf) if isinstance(obj, dict) else conf
        if not src:
            self.errors.append("%s: 缺 src（来源编号）" % where)
        if conf not in ALLOWED_CONF:
            self.errors.append("%s: conf=%r 不在允许集 %s" % (where, conf, list(ALLOWED_CONF)))
        return src, conf


def validate(m):
    g = Gate()
    layout = m.get("layout", "fields")
    if layout == "fields":
        for si, sec in enumerate(m.get("sections", [])):
            for ri, row in enumerate(sec.get("rows", [])):
                g.cell(row, "sections[%d].rows[%d]" % (si, ri))
        p = m.get("prices") or {}
        for i, it in enumerate(p.get("items", [])):
            g.cell(it, "prices.items[%d]" % i)
    elif layout == "matrix":
        for gi, grp in enumerate(m.get("groups", [])):
            for ri, row in enumerate(grp.get("rows", [])):
                g.cell(row, "groups[%d].rows[%d]" % (gi, ri))
        for i, col in enumerate(m.get("columns", [])):
            if not isinstance(col.get("label"), (str, dict)):
                g.errors.append("columns[%d]: label 非法" % i)
    else:
        g.errors.append("未知 layout: %r" % layout)
    for i, pl in enumerate(m.get("price_lines", [])):
        g.cell(pl, "price_lines[%d]" % i)
    return g


def html_fields(m, loc, css):
    t = lambda n: resolve(n, loc)
    parts = []
    parts.append('<div class="page">')
    parts.append('<header><div class="brand">%s<small>%s</small></div>'
                 '<div class="doc-meta"><strong>%s</strong><br>%s<br>%s</div></header>'
                 % (m.get("brand", "ATS INTERNATIONAL TRADING"),
                    m.get("brand_sub", ""),
                    t(m.get("doc_type")), m.get("ref", ""), t(m.get("customer_line"))))
    parts.append('<h1>%s</h1>' % t(m.get("title")))
    if m.get("subtitle"):
        parts.append('<p class="sub">%s</p>' % t(m["subtitle"]))
    for sec in m.get("sections", []):
        parts.append('<h2>%s</h2>' % t(sec.get("heading")))
        rows = sec.get("rows", [])
        if sec.get("columns"):
            cols = sec["columns"]
            parts.append("<table><tr><th>&nbsp;</th>"
                         + "".join("<th>%s</th>" % t(c.get("label")) for c in cols) + "</tr>")
            for r in rows:
                cells = r.get("cells", [])
                tds = "".join('<td class="v">%s</td>' % t(cells[i] if i < len(cells) else "")
                              for i in range(len(cols)))
                parts.append('<tr><td class="k">%s</td>%s</tr>' % (t(r.get("label")), tds))
            parts.append("</table>")
            continue
        if sec.get("two_col"):
            half = (len(rows) + 1) // 2
            chunks = [rows[:half], rows[half:]]
            parts.append('<div class="grid2">')
            for ch in chunks:
                parts.append("<div><table>")
                for r in ch:
                    cls = ' class="hl"' if r.get("hl") else ""
                    parts.append('<tr%s><td class="k">%s</td><td class="v">%s</td></tr>'
                                 % (cls, t(r.get("label")), t(r.get("value"))))
                parts.append("</table></div>")
            parts.append("</div>")
        else:
            parts.append("<table>")
            for r in rows:
                cls = ' class="hl"' if r.get("hl") else ""
                parts.append('<tr%s><td class="k">%s</td><td class="v">%s</td></tr>'
                             % (cls, t(r.get("label")), t(r.get("value"))))
            parts.append("</table>")
    p = m.get("prices")
    if p:
        parts.append('<h2>%s</h2>' % t(p.get("heading")))
        parts.append('<div class="price-box"><div class="price-head">%s</div>' % t(p.get("head", "")))
        for it in p.get("items", []):
            parts.append('<div class="price-row"><span>%s</span><b>%s</b></div>'
                         % (t(it.get("label")), t(it.get("amount"))))
        if p.get("note"):
            parts.append('<div class="price-note">%s</div>' % t(p["note"]))
        parts.append("</div>")
    for sec in m.get("lists", []):
        parts.append('<h2>%s</h2>' % t(sec.get("heading")))
        parts.append('<div class="grid2">')
        items = sec.get("items", [])
        half = (len(items) + 1) // 2
        for ch in (items[:half], items[half:]):
            parts.append("<div><ul>")
            for it in ch:
                parts.append("<li>%s</li>" % t(it))
            parts.append("</ul></div>")
        parts.append("</div>")
    if m.get("notes"):
        parts.append('<p class="muted" style="font-size:7.2pt;margin:2mm 0 0;">%s</p>' % t(m["notes"]))
    fu = m.get("footer", {})
    parts.append('<footer><span>%s</span><span>%s</span></footer>'
                 % (t(fu.get("left")), t(fu.get("right")).replace("{page}", "__PAGE__")))
    parts.append("</div>")
    return "\n".join(parts)


def html_matrix(m, loc, css):
    t = lambda n: resolve(n, loc)
    parts = ['<div class="page">']
    parts.append('<header><div class="brand">%s<small>%s</small></div>'
                 '<div class="doc-meta"><strong>%s</strong><br>%s<br>%s</div></header>'
                 % (m.get("brand", "ATS INTERNATIONAL TRADING"),
                    m.get("brand_sub", ""),
                    t(m.get("doc_type")), m.get("ref", ""), t(m.get("customer_line"))))
    parts.append('<h1>%s</h1>' % t(m.get("title")))
    if m.get("subtitle"):
        parts.append('<p class="sub">%s</p>' % t(m["subtitle"]))
    cols = m.get("columns", [])
    parts.append("<table>")
    parts.append("<tr>" + "".join('<th style="width:%s">%s</th>' % (c.get("w", "auto"), t(c.get("label")))
                                  for c in cols) + "</tr>")
    for grp in m.get("groups", []):
        parts.append('<tr><td colspan="%d" style="background:#132442;color:#fff;font-size:7pt;'
                     'letter-spacing:.12em;text-transform:uppercase;font-weight:700;">%s</td></tr>'
                     % (len(cols), t(grp.get("heading"))))
        for row in grp.get("rows", []):
            cells = row.get("cells", [])
            tds = []
            for i in range(len(cols)):
                v = cells[i] if i < len(cells) else ""
                cls = "mono" if i >= len(cols) - 2 else ""
                tds.append('<td class="%s">%s</td>' % (cls, t(v)))
            parts.append("<tr>" + "".join(tds) + "</tr>")
    parts.append("</table>")
    if m.get("notes"):
        parts.append('<p class="muted" style="font-size:7pt;margin:2.2mm 0 0;">%s</p>' % t(m["notes"]))
    if m.get("legend"):
        parts.append('<p class="legend">%s</p>' % t(m["legend"]))
    fu = m.get("footer", {})
    parts.append('<footer><span>%s</span><span>%s</span></footer>'
                 % (t(fu.get("left")), t(fu.get("right")).replace("{page}", "__PAGE__")))
    parts.append("</div>")
    return "\n".join(parts)


def build_html(m):
    orientation = m.get("orientation", "portrait")
    page = "A4 landscape" if orientation == "landscape" else "A4"
    css = CSS.replace("%(page)s", page)
    if m.get("layout") == "matrix":
        css += MATRIX_CSS
    locales = m.get("locales", ["en"])
    total = len(locales)
    pages = []
    for i, loc in enumerate(locales):
        body = html_matrix(m, loc, css) if m.get("layout") == "matrix" else html_fields(m, loc, css)
        body = body.replace("__PAGE__", "%d / %d" % (i + 1, total))
        pages.append(body)
    return ("<!DOCTYPE html><html><head><meta charset='utf-8'><title>%s</title><style>%s</style></head><body>%s</body></html>"
            % (resolve(m.get("title"), locales[0]), css, "\n".join(pages)))


def find_edge():
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--preview-dir", default=None)
    ap.add_argument("--keep-html", action="store_true")
    a = ap.parse_args()

    man = json.loads(Path(a.manifest).read_text(encoding="utf-8"))
    g = validate(man)
    if g.errors:
        print("=== 闸门拦截：" + str(len(g.errors)) + " 项 ===", file=sys.stderr)
        for e in g.errors:
            print("  [X] " + e, file=sys.stderr)
        print("\n处理办法：为每个字段补 src（来源编号），或把没有来源的字段从 manifest 删除。", file=sys.stderr)
        return 2

    html = build_html(man)
    out = Path(a.out)
    tmp_html = Path(os.environ.get("TEMP", ".")) / (out.stem + "_" + str(os.getpid()) + ".html")
    tmp_html.write_text(html, encoding="utf-8")
    if a.keep_html:
        out.with_suffix(".html").write_text(html, encoding="utf-8")

    edge = find_edge()
    if not edge:
        print("找不到 Microsoft Edge，无法渲染 PDF。", file=sys.stderr)
        return 3

    tmp_pdf = tmp_html.with_suffix(".pdf")
    subprocess.run([edge, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=%s" % tmp_pdf, "file:///" + str(tmp_html).replace("\\", "/")],
                   check=False, timeout=180)
    if not tmp_pdf.exists():
        print("Edge 未产出 PDF。", file=sys.stderr)
        return 4

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(tmp_pdf.read_bytes())

    try:
        import fitz
        d = fitz.open(str(out))
        print("PDF: %s  页数=%d  版式=%s" % (out.name, d.page_count, man.get("orientation", "portrait")))
        if a.preview_dir:
            pd = Path(a.preview_dir); pd.mkdir(parents=True, exist_ok=True)
            for i in range(d.page_count):
                d[i].get_pixmap(dpi=110).save(str(pd / ("%s_p%d.png" % (out.stem, i + 1))))
            print("预览图: %s" % pd)
        expect = len(man.get("locales", ["en"]))
        if d.page_count < expect:
            print("⚠ 页数 %d 少于语种数 %d，可能内容被截断。" % (d.page_count, expect), file=sys.stderr)
    except ImportError:
        print("（未安装 PyMuPDF，跳过页数校验）")

    for p in (tmp_html, tmp_pdf):
        try:
            p.unlink()
        except OSError:
            pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
