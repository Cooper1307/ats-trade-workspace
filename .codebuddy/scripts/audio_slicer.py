# -*- coding: utf-8 -*-
"""音频切片工具 —— 供 Google AI Studio 网页直传

把大音频压缩为 mono/24kHz/低码率并切成小段（默认 15 分钟/段，约 6.9MB），
每段 < 10MB，AI Studio 网页可直接读取（inline_data 上限 10MB）。

用法（任选其一）：
  python audio_slicer.py                     # 处理默认目录 01_原始素材/音频 下全部音频
  python audio_slicer.py -p "文件或目录路径"   # 处理指定文件或目录
  python audio_slicer.py -i                  # 交互：按提示输入/粘贴路径
  python audio_slicer.py --force             # 覆盖已存在切片（默认跳过已有）
  python audio_slicer.py --seg-min 20 --kbps 48   # 自定义切分时长/码率

注意：本机 PowerShell 直接给中文路径做命令行参数会乱码。若 -p 后找不到路径，
     脚本会自动提示改用 -i 交互输入。把文件拖到脚本上（Windows 拖放）也可。

输出：<项目>/00_Inbox/转写切片/<音频名>/partNN.mp3
"""
import argparse
import glob
import os
import subprocess
import sys

try:
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_SRC = os.path.join(BASE, r"01_原始素材\音频")
DEFAULT_OUT = os.path.join(BASE, r"00_Inbox\转写切片")
AUDIO_EXT = (".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".wma")


def parse_args():
    ap = argparse.ArgumentParser(description="音频切片工具（AI Studio 直传适配）")
    ap.add_argument("-p", "--path", help="输入文件或目录（含中文时建议用 -i）")
    ap.add_argument("-i", "--interactive", action="store_true", help="交互输入路径")
    ap.add_argument("--seg-min", type=int, default=15, help="每段时长（分钟），默认 15")
    ap.add_argument("--kbps", type=int, default=64, help="码率 kbps，默认 64")
    ap.add_argument("--force", action="store_true", help="覆盖已存在切片")
    ap.add_argument("--out", default=None, help="输出根目录，默认 %s" % DEFAULT_OUT)
    return ap.parse_args()


def collect_files(path):
    """path 为文件 → [path]；为目录 → 递归收集音频。目录不存在返回 []。"""
    if path is None:
        return []
    if os.path.isfile(path):
        return [path] if path.lower().endswith(AUDIO_EXT) else []
    if os.path.isdir(path):
        files = []
        for ext in AUDIO_EXT:
            files.extend(glob.glob(os.path.join(path, "**", "*" + ext), recursive=True))
        return sorted(files)
    return []


def pick_input(args):
    """确定输入集合：优先级 -p > -i > 默认目录。路径无效时引导交互输入。"""
    if args.interactive:
        raw = input("输入要切分的文件或目录路径（回车使用默认目录 %s）：\n> " % DEFAULT_SRC).strip().strip('"')
        if raw:
            return collect_files(raw), raw
        return collect_files(DEFAULT_SRC), DEFAULT_SRC

    files = collect_files(args.path)
    if files:
        return files, args.path

    if args.path:
        print("找不到路径（可能是中文命令行参数乱码导致）：%s" % args.path)
        raw = input("请改用粘贴输入（可直接把文件拖进来再回车）：\n> ").strip().strip('"')
        if raw:
            files = collect_files(raw)
            if files:
                return files, raw
        print("仍未找到有效音频，退回默认目录。")
    return collect_files(DEFAULT_SRC), DEFAULT_SRC


def has_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        return True
    except Exception:
        return False


def slice_file(inp, out_root, seg_sec, kbps, force):
    stem = os.path.splitext(os.path.basename(inp))[0]
    out_dir = os.path.join(out_root, stem)
    os.makedirs(out_dir, exist_ok=True)
    pattern = os.path.join(out_dir, "part%02d.mp3")
    first = os.path.join(out_dir, "part00.mp3")

    if os.path.exists(first) and not force:
        n = len([f for f in os.listdir(out_dir)
                 if f.startswith("part") and f.endswith(".mp3")])
        print("  跳过（已存在 %d 段，--force 可覆盖）：%s" % (n, os.path.basename(inp)))
        return 0

    cmd = [
        "ffmpeg", "-y", "-i", inp,
        "-ac", "1", "-ar", "24000", "-b:a", "%dk" % kbps,
        "-f", "segment", "-segment_time", str(seg_sec),
        "-reset_timestamps", "1",
        pattern,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        print("  FAIL: %s\n%s" % (os.path.basename(inp), r.stderr[-1200:]))
        return 0

    parts = [f for f in sorted(os.listdir(out_dir)) if f.startswith("part")]
    for f in parts:
        mb = os.path.getsize(os.path.join(out_dir, f)) / 1024 / 1024
        ok = "OK" if mb < 9.5 else "超限!"
        print("  %-10s %6.2f MB  %s" % (f, mb, ok))
    return len(parts)


def main():
    args = parse_args()
    if not has_ffmpeg():
        print("错误：找不到 ffmpeg，请先安装并加入 PATH。")
        sys.exit(1)

    files, src = pick_input(args)
    if not files:
        print("没有找到可处理的音频文件。")
        sys.exit(1)

    out_root = args.out or DEFAULT_OUT
    os.makedirs(out_root, exist_ok=True)
    seg_sec = args.seg_min * 60

    print("输入：%s（%d 个文件）" % (src, len(files)))
    print("输出：%s" % out_root)
    print("参数：mono 24kHz %dkbps / %d 分钟每段\n" % (args.kbps, args.seg_min))

    total = 0
    for f in files:
        print("处理：%s" % os.path.basename(f))
        total += slice_file(f, out_root, seg_sec, args.kbps, args.force)
    print("\n本次共处理 %d 段。存放于 %s" % (total, out_root))
    print("提示：每段 < 10MB 即可拖进 AI Studio 网页；拼接说明见 02_转写稿/README.md")


if __name__ == "__main__":
    main()
