# -*- coding: utf-8 -*-
"""
WXx 点火锁片：100-145s 核心安装段，横屏裁竖带 + logo + 产品字幕条。
源：WXxZVYyd-Ek.mp4 (1280x720, 144.9s)
输出：IgnitionLock_install_v1.mp4 (1080x1920)
保留原教学英文硬字幕（用户口径）。
用法：python build_lock.py
"""
import os
import os.path as p
import subprocess

BASE = p.dirname(p.abspath(__file__))
A = p.join(BASE, "assets")
DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\03_素材库\视频素材\_下载原始"
OUT_DIR = p.join(BASE, "..", "成片")
SRC = p.join(DIR, "WXxZVYyd-Ek.mp4")
OUT = p.join(OUT_DIR, "IgnitionLock_install_v1.mp4")

LOGO = p.join(A, "logo_normal.png")
CAP1 = p.join(A, "cap_lock.png")
CAP2 = p.join(A, "cap_lock2.png")

# 源 1280x720。裁 405x720 @ x=440（锁体居中带）→ 放大 1080x1920
# 字幕：0.5-4s 产品名；8-12s 适配提示
fc = (
    "[0:v]crop=405:720:440:0,scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p,"
    "fade=t=in:st=0:d=0.4,fade=t=out:st=44.2:d=0.8[vc];"
    "[2:v]format=rgba,fade=t=in:st=0.5:d=0.3:alpha=1,fade=t=out:st=3.7:d=0.3:alpha=1[cp1];"
    "[vc][cp1]overlay=0:1380:enable='between(t,0.5,4.0)'[v1];"
    "[3:v]format=rgba,fade=t=in:st=8.1:d=0.3:alpha=1,fade=t=out:st=11.7:d=0.3:alpha=1[cp2];"
    "[v1][cp2]overlay=0:1380:enable='between(t,8.0,12.0)'[v2];"
    "[1:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1[wm];"
    "[v2][wm]overlay=x=45:y=50:eof_action=pass[vo]"
)

cmd = [
    "ffmpeg", "-hide_banner", "-loglevel", "warning", "-y",
    "-ss", "100", "-t", "45", "-i", SRC,
    "-loop", "1", "-framerate", "30", "-t", "45", "-i", LOGO,
    "-loop", "1", "-framerate", "30", "-t", "45", "-i", CAP1,
    "-loop", "1", "-framerate", "30", "-t", "45", "-i", CAP2,
    "-filter_complex", fc,
    "-map", "[vo]", "-map", "0:a?",
    "-c:v", "libx264", "-crf", "20", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "-c:a", "aac", "-b:a", "96k",
    "-af", "volume=-4dB,afade=t=in:st=0:d=0.5,afade=t=out:st=44.0:d=1.0",
    OUT,
]
res = subprocess.run(cmd)
print("ffmpeg exit:", res.returncode)
if res.returncode == 0:
    print("out:", OUT, os.path.getsize(OUT), "bytes")
