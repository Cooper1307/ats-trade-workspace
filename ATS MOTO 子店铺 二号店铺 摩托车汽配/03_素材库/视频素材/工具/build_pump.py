# -*- coding: utf-8 -*-
"""
燃油泵安装片：源 58.6s 竖屏 1080x1920 原生，直接加 logo + 产品字幕。
源：How to install the fuel pump assembly...mp4
输出：FuelPump_install_v1.mp4
用法：python build_pump.py
"""
import os
import os.path as p
import subprocess

BASE = p.dirname(p.abspath(__file__))
A = p.join(BASE, "assets")
DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\03_素材库\视频素材\_下载原始"
OUT_DIR = p.join(BASE, "..", "成片")
SRC = p.join(DIR, "How to install the fuel pump assembly to the fuel tank of mio i 125  #shortvideo #maintenance-1080x1920-avc1-mp4a.mp4")
OUT = p.join(OUT_DIR, "FuelPump_install_v1.mp4")

LOGO = p.join(A, "logo_normal.png")
CAP1 = p.join(A, "cap_pump.png")
CAP2 = p.join(A, "cap_pump2.png")

# 源已是 1080x1920，无需裁切缩放
fc = (
    "[0:v]setsar=1,fps=30,format=yuv420p,fade=t=in:st=0:d=0.4,fade=t=out:st=57.8:d=0.8[vc];"
    "[2:v]format=rgba,fade=t=in:st=0.5:d=0.3:alpha=1,fade=t=out:st=4.2:d=0.3:alpha=1[cp1];"
    "[vc][cp1]overlay=0:H-250:enable='between(t,0.5,4.5)'[v1];"
    "[3:v]format=rgba,fade=t=in:st=48.1:d=0.3:alpha=1,fade=t=out:st=55.7:d=0.3:alpha=1[cp2];"
    "[v1][cp2]overlay=0:H-250:enable='between(t,48.0,56.0)'[v2];"
    "[1:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1[wm];"
    "[v2][wm]overlay=x=45:y=50:eof_action=pass[vo]"
)

cmd = [
    "ffmpeg", "-hide_banner", "-loglevel", "warning", "-y",
    "-i", SRC,
    "-loop", "1", "-framerate", "30", "-t", "58", "-i", LOGO,
    "-loop", "1", "-framerate", "30", "-t", "58", "-i", CAP1,
    "-loop", "1", "-framerate", "30", "-t", "58", "-i", CAP2,
    "-filter_complex", fc,
    "-map", "[vo]", "-map", "0:a?",
    "-c:v", "libx264", "-crf", "20", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "-c:a", "aac", "-b:a", "96k",
    "-af", "volume=-4dB,afade=t=in:st=0:d=0.5,afade=t=out:st=57.0:d=1.0",
    "-shortest",
    OUT,
]
res = subprocess.run(cmd)
print("ffmpeg exit:", res.returncode)
if res.returncode == 0:
    print("out:", OUT, os.path.getsize(OUT), "bytes")
