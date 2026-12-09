# -*- coding: utf-8 -*-
"""
FB Reel v2：全片 80s 保留原时长，烧英文对照字幕（红线段 27.5-33.5s 空窗），
logo 左上角常驻，马来语环境声压低。
源：facebook_reel_1053896406023545_h264.mp4 (540x960, 80s)
输出：SparkPlug_full_reel_v2.mp4 (1080x1920)
用法：python build_fb_v2.py
"""
import os
import os.path as p
import subprocess

BASE = p.dirname(p.abspath(__file__))
A = p.join(BASE, "assets")
DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\03_素材库\视频素材\_下载原始"
OUT_DIR = p.join(BASE, "..", "成片")
SRC = p.join(DIR, "facebook_reel_1053896406023545_h264.mp4")
OUT = p.join(OUT_DIR, "SparkPlug_full_reel_v2.mp4")

LOGO = p.join(A, "logo_normal.png")
# (字幕文件, 起, 止) —— 红线段 27.5-33.5s 无英文条
TIMELINE = [
    ("fb2_w1.png", 3.0, 8.5),
    ("fb2_w2.png", 9.5, 15.5),
    ("fb2_w3.png", 15.5, 24.5),
    ("fb2_w4.png", 24.5, 27.5),
    ("fb2_w5.png", 34.0, 41.5),
    ("fb2_w6.png", 41.5, 48.5),
    ("fb2_w7.png", 49.0, 57.5),
    ("fb2_w8.png", 57.5, 66.0),
    ("fb2_w9.png", 72.0, 79.0),
]

inputs = ["-i", SRC, "-loop", "1", "-framerate", "30", "-t", "80", "-i", LOGO]
for name, _, _ in TIMELINE:
    inputs += ["-loop", "1", "-framerate", "30", "-t", "80", "-i", p.join(A, name)]

# 视频链：放大到 1080x1920（540x960 整 2 倍，无 pad 需要）
fc = "[0:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p[base];"
# logo
fc += "[1:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1[wm];"
# 字幕链：每条独立 fade in/out，按 enable 窗口 overlay，链式叠
prev = "base"
for i, (name, st, en) in enumerate(TIMELINE):
    idx = i + 2  # 输入序号
    tag = "cp%d" % i
    fc += "[%d:v]format=rgba,fade=t=in:st=%.2f:d=0.3:alpha=1,fade=t=out:st=%.2f:d=0.3:alpha=1[%s];" % (
        idx, st + 0.1, en - 0.4, tag)
    out_tag = "v%d" % i
    fc += "[%s][%s]overlay=0:H-260:enable='between(t,%.2f,%.2f)'[%s];" % (prev, tag, st, en, out_tag)
    prev = out_tag
fc += "[%s][wm]overlay=x=45:y=50:eof_action=pass[vo]" % prev

cmd = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-y"] + inputs + [
    "-filter_complex", fc,
    "-map", "[vo]", "-map", "0:a?",
    "-c:v", "libx264", "-crf", "20", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "-c:a", "aac", "-b:a", "96k",
    "-af", "volume=-8dB,afade=t=in:st=0:d=0.5,afade=t=out:st=79.0:d=1.0",
    "-shortest",
    OUT,
]
res = subprocess.run(cmd)
print("ffmpeg exit:", res.returncode)
if res.returncode == 0:
    print("out:", OUT, os.path.getsize(OUT), "bytes")
