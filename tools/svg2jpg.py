# -*- coding: utf-8 -*-
"""
svg2jpg.py —— SVG 矢量图精确渲染成 1000x1000 商品主图（零外部生图 API 成本）。

为什么存在：
    浏览器直接打开 SVG 或按视口截图时，会把 SVG 按视口缩放，导致「底部内容被裁掉」。
    本工具用 HTML 包装 + 固定 CSS 画布尺寸，保证 viewBox 与输出像素 1:1 映射。

依赖：本机 Chrome 或 Edge（headless 渲染）+ ffmpeg（转码）。无 Python 第三方库依赖。

用法：
    python tools/svg2jpg.py -i <svg文件或目录> [-o 输出目录] [-s 1000] [-q 95] [-f jpg]

防坑：
    - 中文路径：先把 SVG 复制到 ASCII 临时目录再渲染（Chrome 对 file:// 中文 URL 会失败）
    - 原 SVG 永不覆盖，一律输出到独立目录
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

HTML_TMPL = """<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
  html,body{{margin:0;padding:0;width:{size}px;height:{size}px;overflow:hidden;background:#ffffff;}}
  body>svg{{display:block;width:{size}px;height:{size}px;}}
</style></head><body>
{svg}
</body></html>
"""


def find_browser():
    for p in CHROME_CANDIDATES:
        if Path(p).exists():
            return p
    raise SystemExit("未找到 Chrome 或 Edge，请先安装。")


def probe_dims(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    ).stdout.strip()
    return out


def render_one(browser, svg_path: Path, dst: Path, size: int, quality: int, fmt: str, tmp: Path, idx: int):
    src = tmp / f"src{idx}.svg"
    html = tmp / f"src{idx}.html"
    png = tmp / f"src{idx}.png"
    profile = tmp / "profile"

    shutil.copyfile(svg_path, src)
    svg_text = src.read_text(encoding="utf-8", errors="ignore")
    html.write_text(HTML_TMPL.format(size=size, svg=svg_text), encoding="utf-8")

    uri = "file:///" + str(html).replace("\\", "/")
    if png.exists():
        png.unlink()

    cmd = [
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        "--no-first-run", "--no-default-browser-check", "--disable-extensions",
        "--force-device-scale-factor=1", f"--window-size={size},{size}",
        f"--user-data-dir={profile}", f"--screenshot={png}", uri,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not png.exists():
        raise RuntimeError(f"浏览器未生成截图 (exit={r.returncode}) {r.stderr[:200]}")

    dims = probe_dims(png)
    if dims != f"{size},{size}":
        print(f"    note 画布 {dims} -> 归一 {size}x{size}")

    # JPG 质量映射：ffmpeg -q:v 1~31，数值越小质量越高
    jpeg_q = max(1, round((100 - quality) * 31 / 100))
    enc = ["-frames:v", "1", "-update", "1"]
    enc += ["-q:v", str(jpeg_q)] if fmt == "jpg" else []
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(png),
         "-vf", f"scale={size}:{size}:flags=lanczos,format=rgb24", *enc, str(dst)],
        check=True,
    )
    return dst.stat().st_size // 1024


def main():
    ap = argparse.ArgumentParser(description="SVG -> 精确尺寸 JPG/PNG 渲染器")
    ap.add_argument("-i", "--input", required=True, help="SVG 文件或目录")
    ap.add_argument("-o", "--output", help="输出目录（默认 <输入>/svg_渲染输出）")
    ap.add_argument("-s", "--size", type=int, default=1000, help="输出边长，默认 1000")
    ap.add_argument("-q", "--quality", type=int, default=95, help="JPG 质量，默认 95")
    ap.add_argument("-f", "--format", choices=["jpg", "png"], default="jpg")
    args = ap.parse_args()

    inp = Path(args.input)
    if inp.is_dir():
        files = sorted(p for p in inp.iterdir() if p.suffix.lower() == ".svg")
        base_dir = inp
    else:
        files = [inp]
        base_dir = inp.parent
    if not files:
        raise SystemExit(f"没有找到 SVG：{args.input}")

    out_dir = Path(args.output) if args.output else base_dir / "svg_渲染输出"
    out_dir.mkdir(parents=True, exist_ok=True)

    browser = find_browser()
    print(f"browser : {browser}")
    print(f"输出目录: {out_dir}")
    print(f"待渲染  : {len(files)} 个\n")

    tmp = Path(tempfile.gettempdir()) / f"svg2jpg_{uuid.uuid4().hex[:8]}"
    (tmp / "profile").mkdir(parents=True, exist_ok=True)

    ok = fail = 0
    try:
        for i, f in enumerate(files, 1):
            try:
                dst = out_dir / f"{f.stem}.{args.format}"
                kb = render_one(browser, f, dst, args.size, args.quality, args.format, tmp, i)
                print(f"  OK   {f.name}  ->  {kb} KB")
                ok += 1
            except Exception as e:  # noqa: BLE001
                print(f"  FAIL {f.name} : {e}")
                fail += 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\n完成：成功 {ok} / 失败 {fail}   输出 -> {out_dir}")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
