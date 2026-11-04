# -*- coding: utf-8 -*-
"""把目录里每张微信截图的顶部标题条裁出来，纵向拼成一张联系表。
用于一眼看清「哪个文件名对应哪个会话」，避免逐张点开。
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

SRC = Path(__file__).resolve().parent
OUT = SRC / "_会话名一览.png"
STRIP_H = 62
TARGET_W = 620
ORDER_FILE = SRC / "_order.txt"


def collect():
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    files = [p for p in SRC.iterdir() if p.suffix.lower() in exts and not p.name.startswith("_")]
    if ORDER_FILE.exists():
        order = [ln.strip() for ln in ORDER_FILE.read_text(encoding="utf-8").splitlines() if ln.strip()]
        pos = {n: i for i, n in enumerate(order)}
        files.sort(key=lambda p: (pos.get(p.name, 999), p.name))
    else:
        files.sort(key=lambda p: p.name)
    return files


def main():
    files = collect()
    if not files:
        print("没有找到图片")
        return 1
    rows = []
    for p in files:
        im = Image.open(p).convert("RGB")
        w, h = im.size
        strip = im.crop((0, 0, w, min(STRIP_H, h)))
        scale = TARGET_W / strip.width
        strip = strip.resize((TARGET_W, max(1, int(strip.height * scale))), Image.LANCZOS)
        rows.append((p.name, strip))

    pad = 18
    total_h = sum(r[1].height + pad for r in rows) + 10
    sheet = Image.new("RGB", (TARGET_W + 250, total_h), (255, 255, 255))
    dr = ImageDraw.Draw(sheet)
    y = 5
    for i, (name, strip) in enumerate(rows, 1):
        sheet.paste(strip, (250, y))
        dr.text((6, y + strip.height // 2 - 5), f"{i:02d} {name[:34]}", fill=(0, 0, 0))
        dr.line([(0, y + strip.height + pad // 2), (sheet.width, y + strip.height + pad // 2)], fill=(220, 220, 220))
        y += strip.height + pad
    sheet.save(OUT)
    print(f"OK -> {OUT}  ({len(rows)} 张, {sheet.width}x{sheet.height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
