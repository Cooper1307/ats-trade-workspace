# -*- coding: utf-8 -*-
"""
短版批量生成：全部 <=45s，极简关键词字幕，logo 左上。
用法：python build_short.py
产出：成片/short_*.mp4
"""
import os
import os.path as p
import subprocess

BASE = p.dirname(p.abspath(__file__))
A = p.join(BASE, "assets")
DIR = r"D:\MyData\projects\01-活跃项目\07_外贸业务\ATS MOTO 子店铺 二号店铺 摩托车汽配\03_素材库\视频素材\_下载原始"
OUT = p.join(BASE, "..", "成片")
LOGO = p.join(A, "logo_normal.png")


def build_one(out_name, src, ss, t, vf_pre, caps, dur, cap_y=None):
    """src 单输入；vf_pre 为缩放/裁切链；caps=[(png,st,en)]"""
    args = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-y"]
    if ss is not None:
        args += ["-ss", str(ss)]
    args += ["-t", str(t), "-i", src]
    args += ["-loop", "1", "-framerate", "30", "-t", str(dur), "-i", LOGO]
    for c in caps:
        args += ["-loop", "1", "-framerate", "30", "-t", str(dur), "-i", p.join(A, c[0])]
    fc = vf_pre + ",fade=t=in:st=0:d=0.3,fade=t=out:st=%.2f:d=0.6[vc];" % (dur - 0.7)
    prev = "vc"
    for i, (png, st, en) in enumerate(caps):
        idx = 2 + i
        fc += "[%d:v]format=rgba,fade=t=in:st=%.2f:d=0.25:alpha=1,fade=t=out:st=%.2f:d=0.25:alpha=1[cp%d];" % (
            idx, st + 0.05, en - 0.3, i)
        fc += "[%s][cp%d]overlay=0:%s:enable='between(t,%.2f,%.2f)'[v%d];" % (prev, i, (str(cap_y) if cap_y else "H-230"), st, en, i)
        prev = "v%d" % i
    fc += "[1:v]format=rgba[wm];[%s][wm]overlay=x=45:y=50:eof_action=pass[vo]" % prev
    args += ["-filter_complex", fc, "-map", "[vo]", "-map", "0:a?",
             "-c:v", "libx264", "-crf", "20", "-preset", "medium",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart",
             "-c:a", "aac", "-b:a", "96k",
             "-af", "volume=-4dB,afade=t=in:st=0:d=0.4,afade=t=out:st=%.2f:d=0.8" % (dur - 0.9),
             "-shortest", p.join(OUT, out_name)]
    rc = subprocess.run(args).returncode
    print(out_name, "exit", rc, os.path.getsize(p.join(OUT, out_name)) if rc == 0 else "")
    return rc


SC = "scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p"

# 1 NGK 19s 原样，只换关键词字幕
build_one("short_NGK.mp4", p.join(OUT, "NGK_C7HSA_video_v3.mp4"), None, 19,
          SC, [("s_ngk1.png", 0.5, 3.5), ("s_ngk2.png", 11.0, 16.0)], 19)

# 2 MIO 13s 原样
build_one("short_MIO.mp4", p.join(OUT, "MIO_i125_starter_motor_v4.mp4"), None, 13,
          SC, [("s_mio1.png", 0.5, 4.0), ("s_mio2.png", 5.0, 10.0)], 13)

# 3 通用火花塞短版已删（与 SparkPlug_generic_reel_v1 17s 同素材重复，用户令删）

# 4 FB 全片 80s → 截 45s（41-86 不存在，取 0-45 覆盖 C6HSA 段）
build_one("short_FB45.mp4", p.join(DIR, "facebook_reel_1053896406023545_h264.mp4"), 0, 45,
          "scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p",
          [("s_fb1.png", 0.5, 4.0), ("s_fb2.png", 15.5, 24.0)], 45)

# 5 点火锁 45s → 缩到 40s
build_one("short_IgnitionLock.mp4", p.join(DIR, "WXxZVYyd-Ek.mp4"), 105, 40,
          "crop=405:720:440:0," + SC,
          [("s_lock1.png", 0.5, 4.0), ("s_lock2.png", 8.0, 14.0)], 40, cap_y=1380)

# 6 燃油泵 58s → 截 40s（0-40 安装过程）
build_one("short_FuelPump.mp4", p.join(DIR, "How to install the fuel pump assembly to the fuel tank of mio i 125  #shortvideo #maintenance-1080x1920-avc1-mp4a.mp4"), 0, 40,
          SC, [("s_pump1.png", 0.5, 4.0), ("s_pump2.png", 30.0, 38.0)], 40)

# 7 燃油箱 45s → 缩到 40s
build_one("short_FuelTank.mp4", p.join(DIR, "原装雅马哈巧格i125赛鹰新巡鹰旭鹰新福禧AS125燃油箱汽油箱正品-淘宝网.mp4"), 0, 40,
          "crop=720:830:0:0,scale=1080:1245:flags=lanczos,pad=1080:1920:0:337:color=white,setsar=1,fps=30,format=yuv420p",
          [("s_tank1.png", 0.5, 4.0), ("s_tank2.png", 30.0, 38.0)], 40)
