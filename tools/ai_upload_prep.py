# -*- coding: utf-8 -*-
"""Google AI Studio 上传前体检与装箱工具。

投喂 AI Studio 之前，先扫一遍：哪些能直传、哪些格式读不了、哪些体积超限。
默认只体检（干跑），加 --go 才实际转换并输出到 _upload/。

用法
----
    python -X utf8 tools/ai_upload_prep.py "<文件或目录>" [选项]

选项
----
    -o, --out DIR       输出目录（默认 <输入目录>/_upload）
    --go                实际执行转换/切片（默认只报告，不动文件）
    --limit-mb N        单文件直传体积上限（默认 9，实测网页端约 10MB 报错，留余量）
    --image-mb N        图片压缩目标（默认 4）
    --manifest          额外写一份 MANIFEST.md 清单到输出目录

判定依据（详见 03_distilled/19_AIStudio_文件上传规范.md）
----
    - 图片可读：png / jpeg / webp / heic / heif   （AVIF 不在官方清单）
    - 音频可读：mp3 / wav / aac / ogg / flac
    - 视频可读：mp4 / mov / webm
    - 文档可读：pdf
    - 文本：建议直接粘贴，不上传

行为
----
    - 一律按【魔数】验真格式，不信任扩展名（淘宝素材 AVIF/WEBP 伪装常见）
    - 图片不可读 → 转真 JPG；图片超限 → 按目标体积压缩
    - 音频超限 → 切片（mono 24kHz 64kbps，与 P1 转写流程同规格）
    - 输出永不覆盖原文件；同名冲突自动加序号
"""

import argparse
import os
import re
import shutil
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ---- 魔数表：(偏移, 字节) -> 真格式 ----------------------------------------
MAGIC = [
    (0, b"\xff\xd8\xff", "jpeg"),
    (0, b"\x89PNG\r\n\x1a\n", "png"),
    (0, b"GIF87a", "gif"),
    (0, b"GIF89a", "gif"),
    (0, b"BM", "bmp"),
    (0, b"%PDF", "pdf"),
    (0, b"II*\x00", "tiff"),
    (0, b"MM\x00*", "tiff"),
    (0, b"PK\x03\x04", "zip"),          # docx/xlsx 等容器
    (0, b"\x1a\x45\xdf\xa3", "webm"),   # 与 mkv 同族
    (0, b"ID3", "mp3"),
    (0, b"OggS", "ogg"),
    (0, b"fLaC", "flac"),
]

READABLE_IMAGE = {"png", "jpeg", "webp", "heic", "heif"}
READABLE_AUDIO = {"mp3", "wav", "aac", "ogg", "flac"}
READABLE_VIDEO = {"mp4", "mov", "webm"}
READABLE_DOC = {"pdf"}
TEXTISH = {"txt", "md", "markdown", "csv", "tsv", "json", "yaml", "yml", "log"}
IMAGE_FAMILY = READABLE_IMAGE | {"avif", "gif", "bmp", "tiff", "ico", "svg"}
AUDIO_FAMILY = READABLE_AUDIO | {"m4a", "opus", "wma"}
VIDEO_FAMILY = READABLE_VIDEO | {"avi", "mkv", "flv", "wmv", "m4v"}
UNSAFE = re.compile(r'[<>:"/\\|?*\x00-\x1f]')

EXT_ALIAS = {"jpg": "jpeg", "jpe": "jpeg", "tif": "tiff"}
PARTIAL_SUFFIX = (".download", ".crdownload", ".part", ".!ut", ".tmp", ".partial")


def human(n):
    n = float(n)
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f}{u}" if u == "B" else f"{n:.1f}{u}"
        n /= 1024
    return f"{n:.1f}TB"


def sniff(path):
    """返回真实格式（魔数优先），失败回退扩展名。"""
    try:
        with open(path, "rb") as fh:
            head = fh.read(64)
    except OSError:
        return "?", False

    for off, sig, name in MAGIC:
        if head[off:off + len(sig)] == sig:
            # RIFF 容器细分
            if sig == b"BM":
                pass
            return _refine(head, name)

    # RIFF 家族
    if head[0:4] == b"RIFF":
        kind = head[8:12]
        if kind == b"WEBP":
            return "webp", False
        if kind == b"WAVE":
            return "wav", False
        if kind == b"AVI ":
            return "avi", False
    # ISO-BMFF（mp4/mov/heic/avif）
    if head[4:8] == b"ftyp":
        brand = head[8:12].decode("latin-1", "ignore").strip().lower()
        for key, name in (("avif", "avif"), ("avis", "avif"), ("heic", "heic"),
                          ("heix", "heic"), ("hevc", "heic"), ("mif1", "heif"),
                          ("qt", "mov"), ("isom", "mp4"), ("mp4", "mp4"),
                          ("iso2", "mp4"), ("avc1", "mp4"), ("M4V", "m4v")):
            if brand.startswith(key.lower()):
                return name, False
        return "mp4", False
    # mp3 无 ID3 头
    if len(head) >= 2 and head[0] == 0xFF and head[1] in (0xFB, 0xF3, 0xF2, 0xFA):
        return "mp3", False

    ext = os.path.splitext(path)[1].lower().lstrip(".")
    return (ext or "?"), True   # True = 未能验真，仅凭扩展名


def _refine(head, name):
    if name == "zip" and head[:4] == b"PK\x03\x04":
        return "zip", False
    return name, False


def classify(fmt):
    if fmt in READABLE_IMAGE:
        return "image-ok"
    if fmt in IMAGE_FAMILY:
        return "image-bad"
    if fmt in READABLE_AUDIO:
        return "audio-ok"
    if fmt in AUDIO_FAMILY:
        return "audio-bad"
    if fmt in READABLE_VIDEO:
        return "video-ok"
    if fmt in VIDEO_FAMILY:
        return "video-bad"
    if fmt in READABLE_DOC:
        return "doc-ok"
    if fmt in TEXTISH:
        return "text"
    if fmt == "zip":
        return "container"
    return "unknown"


def run(cmd):
    p = subprocess.run(cmd, capture_output=True)
    return p.returncode == 0, (p.stderr or b"").decode("utf-8", "ignore")


def unique(dst):
    if not os.path.exists(dst):
        return dst
    base, ext = os.path.splitext(dst)
    i = 2
    while os.path.exists(f"{base}_{i}{ext}"):
        i += 1
    return f"{base}_{i}{ext}"


def to_jpg(src, dst):
    ok, _ = run(["ffmpeg", "-v", "error", "-y", "-i", src, "-frames:v", "1", dst])
    return ok


def shrink_image(src, dst, target_mb):
    """按体积目标压缩（q 步进），尺寸不变。"""
    for q in (3, 4, 6, 8, 12, 18, 24, 31):
        ok, _ = run(["ffmpeg", "-v", "error", "-y", "-i", src, "-q:v", str(q), dst])
        if ok and os.path.getsize(dst) <= target_mb * 1024 * 1024:
            return q
    return None


def slice_audio(src, outdir, limit_mb, stem):
    """切成不超过 limit_mb 的 mp3 段（mono 24kHz 64kbps，与 P1 转写同规格）。"""
    ok, _ = run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "24000",
                 "-b:a", "64k", "-f", "segment",
                 "-segment_time", "900",
                 os.path.join(outdir, f"{stem}_part%02d.mp3")])
    if not ok:
        return []
    made = sorted(f for f in os.listdir(outdir)
                  if f.startswith(stem + "_part") and f.endswith(".mp3"))
    return made


def main():
    ap = argparse.ArgumentParser(description="AI Studio 上传前体检与装箱")
    ap.add_argument("path", help="文件或目录")
    ap.add_argument("-o", "--out", default=None, help="输出目录")
    ap.add_argument("--go", action="store_true", help="实际转换（默认只报告）")
    ap.add_argument("--limit-mb", type=float, default=9.0, help="单文件直传上限 MB")
    ap.add_argument("--image-mb", type=float, default=4.0, help="图片压缩目标 MB")
    ap.add_argument("--manifest", action="store_true", help="写 MANIFEST.md")
    args = ap.parse_args()

    p = os.path.abspath(args.path)
    if os.path.isfile(p):
        files, base = [p], os.path.dirname(p)
    else:
        base = p
        files = [os.path.join(p, f) for f in sorted(os.listdir(p))
                 if os.path.isfile(os.path.join(p, f))]
    if not files:
        print("没有可处理的文件")
        return

    outdir = args.out or os.path.join(base, "_upload")
    limit = args.limit_mb * 1024 * 1024

    print(f"体检 {len(files)} 个文件  直传上限 {args.limit_mb:g}MB  "
          f"模式={'执行' if args.go else '干跑（加 --go 才转换）'}\n")
    print(f"{'判定':<8} {'体积':>9}  {'真实格式':<8} 文件")
    print("-" * 100)

    rows, todo = [], []
    for f in files:
        size = os.path.getsize(f)
        fmt, guessed = sniff(f)
        kind = classify(fmt)
        over = size > limit
        name = os.path.basename(f)
        ext = os.path.splitext(name)[1].lower().lstrip(".")
        ext_n = EXT_ALIAS.get(ext, ext)
        mismatch = bool(ext_n) and ext_n != fmt and fmt not in ("zip", "?")
        partial = name.lower().endswith(PARTIAL_SUFFIX)

        if partial:
            action, flag = "重新下载", "残缺"
        elif kind == "image-bad":
            action, flag = "转换真JPG", "需转换"
        elif kind.startswith("image-"):
            if mismatch:
                action, flag = "别名归位", "改名"
            elif over:
                action, flag = "压缩", "超限"
            else:
                action, flag = "直传", "OK"
        elif kind == "audio-ok":
            action, flag = ("切片", "超限") if over else ("直传", "OK")
        elif kind == "text":
            action, flag = "直接粘贴", "粘贴"
        elif kind in ("video-ok", "doc-ok"):
            action = ("转图或裁页" if kind == "doc-ok" else "压缩") if over else "直传"
            flag = "超限" if over else "OK"
        elif kind == "container":
            action, flag = "解开取内部图/文本", "需解包"
        else:
            action, flag = "先确认格式", "存疑"

        notes = []
        if mismatch:
            notes.append(f"实为 {fmt}，扩展名 .{ext}")
        if guessed:
            notes.append("仅凭扩展名判定")
        if partial:
            notes.append("下载未完成")
        note = ("（" + "；".join(notes) + "）") if notes else ""

        print(f"{flag:<8} {human(size):>9}  {fmt:<8} {name} {note}")
        rows.append((name, fmt, human(size), flag, action))
        if action not in ("直传", "直接粘贴"):
            todo.append((f, fmt, kind, over, action))

    print("-" * 100)
    from collections import Counter
    print(f"\n直传可用 {len(files) - len(todo)} / 需处理 {len(todo)}")
    if todo:
        print("待处理明细：", dict(Counter(a for *_, a in todo)))

    if args.manifest and args.go:
        os.makedirs(outdir, exist_ok=True)
        with open(os.path.join(outdir, "MANIFEST.md"), "w", encoding="utf-8") as fh:
            fh.write(f"# AI Studio 上传装箱清单\n\n来源：`{base}`\n\n")
            fh.write("| 文件 | 真实格式 | 体积 | 判定 | 建议 |\n| :-- | :-- | --: | :-- | :-- |\n")
            for n, fm, sz, fl, ac in rows:
                fh.write(f"| `{n}` | {fm} | {sz} | {fl} | {ac} |\n")

    if not args.go:
        print("\n提示：以上仅为体检。加 --go 才会实际转换/切片并输出到 _upload/")
        return

    os.makedirs(outdir, exist_ok=True)
    print(f"\n开始处理 -> {outdir}")
    done = 0
    for f, fmt, kind, over, action in todo:
        stem = UNSAFE.sub("_", os.path.splitext(os.path.basename(f))[0])
        if action == "重新下载":
            print(f"  [跳过] {os.path.basename(f)} 下载未完成，先重新下载")
        elif action == "别名归位":
            ext_out = "jpg" if fmt == "jpeg" else fmt
            dst = unique(os.path.join(outdir, stem + "." + ext_out))
            shutil.copy2(f, dst)
            print(f"  [改名] {os.path.basename(f)} -> {os.path.basename(dst)}（字节零损失，未重编码）")
            done += 1
        elif kind == "image-bad":
            dst = unique(os.path.join(outdir, stem + ".jpg"))
            if to_jpg(f, dst):
                print(f"  [转换] {os.path.basename(f)} -> {os.path.basename(dst)} ({human(os.path.getsize(dst))})")
                done += 1
            else:
                print(f"  [失败] {os.path.basename(f)} 转换失败")
        elif kind.startswith("image-") and over:
            dst = unique(os.path.join(outdir, stem + ".jpg"))
            q = shrink_image(f, dst, args.image_mb)
            if q:
                print(f"  [压缩] {os.path.basename(f)} -> {os.path.basename(dst)} "
                      f"(q={q}, {human(os.path.getsize(dst))})")
                done += 1
            else:
                print(f"  [失败] {os.path.basename(f)} 压缩未达标，需人工处理")
        elif kind == "audio-ok" and over:
            made = slice_audio(f, outdir, args.limit_mb, stem)
            print(f"  [切片] {os.path.basename(f)} -> {len(made)} 段")
            done += len(made)
        elif kind in ("container", "audio-bad", "video-bad") or kind == "unknown":
            print(f"  [跳过] {os.path.basename(f)}（{kind}）需人工确认")
        elif kind in ("video-ok", "doc-ok") and over:
            print(f"  [跳过] {os.path.basename(f)}（{fmt} 超限，建议走 Drive 或渲染成图）")

    print(f"\n完成：处理 {done} 项，输出目录 {outdir}")
    print("原文件一律未改动。")


if __name__ == "__main__":
    main()
