# -*- coding: utf-8 -*-
"""
淘宝燃油箱片：裁掉底部中文硬字幕带，加 logo + 英文产品字幕。
源：原装雅马哈...淘宝网.mp4 (720x960, 45.5s)
裁 720x830（去底部130px字幕）→ 放大 1080x1245，pad 白边补 1080x1920
输出：FuelTank_showcase_v1.mp4
用法：python build_tank.py
"""
import os
import os.path as p
import subprocess

BASE = p.dirname(p.abspath(__file__))
A = p.join(BASE, "assets")
DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\03_素材库\视频素材\_下载原始"
OUT_DIR = p.join(BASE, "..", "成片")
SRC = p.join(DIR, "原装雅马哈巧格i125赛鹰新巡鹰旭鹰新福禧AS125燃油箱汽油箱正品-淘宝网.mp4")
OUT = p.join(OUT_DIR, "FuelTank_showcase_v1.mp4")

LOGO = p.join(A, "logo_normal.png")
CAP1 = p.join(A, "cap_tank.png")
CAP2 = p.join(A, "cap_tank2.png")

# 720x830 裁切 → 1080x1245 → 上下 pad 补 1080x1920（各 337px）
fc = (
    "[0:v]split[bg][fg];"
    "[bg]scale=1080:1920:flags=lanczos,crop=1080:1920,boxblur=40:2,eq=brightness=-0.12[bgv];"
    "[fg]crop=720:830:0:0,scale=1080:1245:flags=lanczos[fga];"
    "[bgv][fga]overlay=0:(H-h)/2,setsar=1,fps=30,format=yuv420p,"
    "fade=t=in:st=0:d=0.4,fade=t=out:st=44.6:d=0.8[vc];"
    "[2:v]format=rgba,fade=t=in:st=0.5:d=0.3:alpha=1,fade=t=out:st=4.2:d=0.3:alpha=1[cp1];"
    "[vc][cp1]overlay=0:H-330:enable='between(t,0.5,4.5)'[v1];"
    "[3:v]format=rgba,fade=t=in:st=35.1:d=0.3:alpha=1,fade=t=out:st=43.2:d=0.3:alpha=1[cp2];"
    "[v1][cp2]overlay=0:H-330:enable='between(t,35.0,43.5)'[v2];"
    "[1:v]format=rgba,fade=t=in:st=0:d=0.5:alpha=1[wm];"
    "[v2][wm]overlay=x=45:y=50:eof_action=pass[vo]"
)

cmd = [
    "ffmpeg", "-hide_banner", "-loglevel", "warning", "-y",
    "-i", SRC,
    "-loop", "1", "-framerate", "30", "-t", "45", "-i", LOGO,
    "-loop", "1", "-framerate", "30", "-t", "45", "-i", CAP1,
    "-loop", "1", "-framerate", "30", "-t", "45", "-i", CAP2,
    "-filter_complex", fc,
    "-map", "[vo]", "-map", "0:a?",
    "-c:v", "libx264", "-crf", "20", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
    "-c:a", "aac", "-b:a", "96k",
    "-af", "volume=-4dB,afade=t=in:st=0:d=0.5,afade=t=out:st=44.0:d=1.0",
    "-shortest",
    OUT,
]
res = subprocess.run(cmd)
print("ffmpeg exit:", res.returncode)
if res.returncode == 0:
    print("out:", OUT, os.path.getsize(OUT), "bytes")
