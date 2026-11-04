# -*- coding: utf-8 -*-
"""工业品参数表详情图生成器（确定性渲染，零数字幻觉）。

为什么不用 AI：参数表是数字密集内容，图生图会篡改数字/错行 → 上架即「虚假参数」。
本工具用 PIL 直接排版，数值原样落图。

平台硬约束（阿里国际站详情图）：
  - 表格宽 ≤ 750px（超 750px 部分前台不展示）
  - 正文字号 ≥ 16px
  - 输出 ≤ 3M

用法：
  python tools/09_构建与导出/gen_param_table.py --spec <spec.json> --out <out.png>

spec.json 结构：
{
  "title": "…", "subtitle": "…",
  "columns": [{"label": "Model", "w": 90, "align": "left"}, …],   // w = 相对权重
  "rows": [["PA200", "100 / 200", …], …],
  "highlight_row": 4,                    // 可选，0 基
  "footnotes": ["…", "…"]
}
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"

WIDTH = 750
PAD = 22
TITLE_SIZE = 24
SUB_SIZE = 14
HEAD_SIZE = 16
CELL_SIZE = 16
NOTE_SIZE = 14
ROW_H = 38
HEAD_MIN_H = 64

INK = (26, 26, 26)
LINE = (120, 120, 120)
HEAD_BG = (242, 242, 242)
HL_BG = (255, 243, 224)   # 高亮行（浅琥珀）
HL_LINE = (218, 41, 28)   # 高亮行左侧强调条


def wrap(draw, text, font, max_w):
    """按词贪心换行。"""
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="参数表详情图生成器")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    spec = json.load(open(args.spec, encoding="utf-8"))
    cols = spec["columns"]
    rows = spec["rows"]
    hl = spec.get("highlight_row")

    f_title = ImageFont.truetype(FONT_BOLD, TITLE_SIZE)
    f_sub = ImageFont.truetype(FONT_REG, SUB_SIZE)
    f_head = ImageFont.truetype(FONT_BOLD, HEAD_SIZE)
    f_cell = ImageFont.truetype(FONT_REG, CELL_SIZE)
    f_cell_b = ImageFont.truetype(FONT_BOLD, CELL_SIZE)
    f_note = ImageFont.truetype(FONT_REG, NOTE_SIZE)

    inner = WIDTH - 2 * PAD
    total_w = sum(c.get("w", 1) for c in cols)
    col_w = [round(inner * c.get("w", 1) / total_w) for c in cols]
    col_w[-1] += inner - sum(col_w)          # 抹平取整误差
    col_x = [PAD]
    for w in col_w:
        col_x.append(col_x[-1] + w)

    # 先量高度
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    head_lines = [wrap(probe, c["label"], f_head, col_w[i] - 12) for i, c in enumerate(cols)]
    head_h = max(HEAD_MIN_H, 20 + max(len(l) for l in head_lines) * 20)

    notes = spec.get("footnotes", [])
    note_blocks = [wrap(probe, n, f_note, inner) for n in notes]
    note_h = sum(len(b) * 19 + 6 for b in note_blocks)

    top = PAD
    title_h = TITLE_SIZE + 8
    sub_h = (SUB_SIZE + 12) if spec.get("subtitle") else 0
    table_y = top + title_h + sub_h
    height = table_y + head_h + ROW_H * len(rows) + 12 + note_h + PAD

    img = Image.new("RGB", (WIDTH, height), (255, 255, 255))
    d = ImageDraw.Draw(img)

    # 标题
    d.text((PAD, top), spec["title"], font=f_title, fill=INK)
    if spec.get("subtitle"):
        d.text((PAD, top + title_h), spec["subtitle"], font=f_sub, fill=(90, 90, 90))

    # 表头
    d.rectangle([PAD, table_y, WIDTH - PAD, table_y + head_h], fill=HEAD_BG, outline=LINE, width=1)
    for i, lines in enumerate(head_lines):
        lh = 20
        y = table_y + (head_h - len(lines) * lh) / 2 + 1
        for ln in lines:
            align = cols[i].get("align", "left")
            if align == "right":
                x = col_x[i + 1] - 6 - d.textlength(ln, font=f_head)
            elif align == "center":
                x = col_x[i] + (col_w[i] - d.textlength(ln, font=f_head)) / 2
            else:
                x = col_x[i] + 6
            d.text((x, y), ln, font=f_head, fill=INK)
            y += lh

    # 数据行
    y = table_y + head_h
    for r, row in enumerate(rows):
        if r == hl:
            d.rectangle([PAD, y, WIDTH - PAD, y + ROW_H], fill=HL_BG)
            d.rectangle([PAD, y, PAD + 4, y + ROW_H], fill=HL_LINE)
        d.line([PAD, y, WIDTH - PAD, y], fill=LINE, width=1)
        for i, val in enumerate(row):
            f = f_cell_b if r == hl else f_cell
            align = cols[i].get("align", "left")
            if align == "right":
                x = col_x[i + 1] - 6 - d.textlength(val, font=f)
            elif align == "center":
                x = col_x[i] + (col_w[i] - d.textlength(val, font=f)) / 2
            else:
                x = col_x[i] + 6
            d.text((x, y + (ROW_H - CELL_SIZE) / 2 - 1), val, font=f, fill=INK)
        y += ROW_H
    d.line([PAD, y, WIDTH - PAD, y], fill=LINE, width=1)

    # 列竖线
    for i in range(1, len(cols)):
        d.line([col_x[i], table_y, col_x[i], y], fill=LINE, width=1)
    d.rectangle([PAD, table_y, WIDTH - PAD, y], outline=LINE, width=1)

    # 脚注
    ny = y + 12
    for b in note_blocks:
        for ln in b:
            d.text((PAD, ny), ln, font=f_note, fill=(90, 90, 90))
            ny += 19
        ny += 6

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    img.save(args.out, "PNG", optimize=True)
    size = os.path.getsize(args.out)
    print("[OK] %s  %dx%d  %d bytes (%.2f MB)" % (args.out, img.width, img.height, size, size / 1048576))
    if size > 3 * 1048576:
        print("[WARN] 超过 3MB 平台上限")


if __name__ == "__main__":
    main()
