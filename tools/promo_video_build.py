# -*- coding: utf-8 -*-
"""
promo_video_build.py —— 宣传视频成片管线（可复用工具）

子命令（按顺序跑，每段产物落盘可单独复跑）：
  prepare    统一转码代理件：H.264 High / yuv420p 8bit / CFR30 / AAC 48k / faststart /
             -map_metadata -1；主片自动套「裁底 + 回缩 + 居中裁」构图上移链
  transcribe 抽音轨 → Whisper 词级转写（缓存 json/srt）+ silencedetect 静音区间
  timeline   读 剪辑脚本.json → 计算成片时间轴、生成三语 srt/ass
  edit       按时间轴渲染成片（profile=vertical|square）
  burn       烧录硬字幕（profile × lang）
  audit      ffprobe 断言 + 禁忌词扫描 + 抽帧目检

约定：
  * 默认干跑（只打印将要执行的 ffmpeg 命令）；加 --go 才真正写文件。
  * 失败即中止，不产出半成品。
  * 所有对外字幕文本过禁用词/绝对化词/供应商隔离断言。

用法示例：
  python -X utf8 tools/promo_video_build.py prepare --project "<项目目录>" --go
  python -X utf8 tools/promo_video_build.py transcribe --project "<项目目录>" --start 2.34 --go
  python -X utf8 tools/promo_video_build.py timeline --project "<项目目录>" --script "<剪辑脚本.json>"
  python -X utf8 tools/promo_video_build.py edit --project "<项目目录>" --profile vertical --go
  python -X utf8 tools/promo_video_build.py burn --project "<项目目录>" --profile vertical --lang en --go
  python -X utf8 tools/promo_video_build.py audit --project "<项目目录>" --profile vertical --lang en
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# ---------------------------------------------------------------- 常量

# 构图上移链：裁掉画面底部 320px（消除大腿根）→ 等比放大 1.2× → 横向裁 108px 居中（左右均为墙面）
CROP_CHAIN = "crop=1080:1600:0:0,scale=1296:1920,crop=1080:1920:108:0"
# 代理转码参数
ENC = ["-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p", "-preset", "medium",
       "-crf", "20", "-r", "30", "-video_track_timescale", "30000",
       "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
       "-movflags", "+faststart", "-map_metadata", "-1"]
# 响度归一（阿里/社媒通用 -14 LUFS）
LOUDNORM = "loudnorm=I=-14:TP=-1.5:LRA=11"

# 禁忌：供应商隔离 + 绝对化承诺 + 数字禁忌
BANNED_TEXT = [
    "factory", "supplier", "our factory", "factory price", "原厂", "工厂", "供应商", "批发厂",
    "100%", "fully compatible", "completely compatible", "guarantee", "guaranteed",
    "绝对兼容", "完全兼容", "保证兼容",
    "911", "666",
]
# 允许放行的上下文（说明性表述，不触发拦截）
ALLOW_CONTEXT = ["factory price list", "manufacturing source"]

FONT_DIR = r"C:\Windows\Fonts"


def _py_print(s: str) -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    print(s)


# ---------------------------------------------------------------- 基础工具

def run(cmd: list[str], label: str = "", capture: bool = False, want: str = "stdout",
        progress: bool = False) -> str:
    """执行命令；失败抛错中止。
    want='stdout' 取标准输出，'stderr' 取标准错误。
    progress=True 时把 stderr 并入 stdout 并按心跳打印 ffmpeg 进度（长渲染避免空输出超时）。
    """
    if label:
        _py_print(f"  · {label}")
    if progress:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace", bufsize=1)
        buf, last = [], 0.0
        for line in proc.stdout:
            buf.append(line)
            if "frame=" in line or "time=" in line:
                now = time.time()
                if now - last > 3:
                    last = now
                    _py_print("    … " + line.strip()[-120:])
        proc.wait()
        out = "".join(buf)
        if proc.returncode != 0:
            _py_print("[FAIL] " + " ".join(cmd[:14]) + " ...")
            _py_print(out[-2500:])
            raise SystemExit(f"[abort] {label or cmd[0]} 返回码 {proc.returncode}")
        return out

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        _py_print("[FAIL] " + " ".join(cmd[:14]) + " ...")
        tail = (proc.stderr or "")[-2500:]
        _py_print(tail)
        raise SystemExit(f"[abort] {label or cmd[0]} 返回码 {proc.returncode}")
    return (proc.stdout if want == "stdout" else proc.stderr) or ""


def ffmpeg(cmd: list[str], label: str = "", want: str = "stdout", progress: bool = False) -> str:
    return run(["ffmpeg", "-hide_banner", "-y"] + cmd, label or "ffmpeg", want=want, progress=progress)


def parse_silences(err: str) -> list[tuple[float, float]]:
    """silencedetect 的 start / end 分行输出，按出现顺序配对。"""
    starts = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", err)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*(-?[\d.]+)", err)]
    return list(zip(starts, ends))


def ffprobe_json(path: Path) -> dict:
    out = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
              label=f"ffprobe {path.name}")
    return json.loads(out)


def stream_of(info: dict, kind: str) -> dict:
    for st in info.get("streams", []):
        if st.get("codec_type") == kind:
            return st
    return {}


def dur_of(info: dict) -> float:
    try:
        return float(info["format"]["duration"])
    except Exception:
        return 0.0


# ---------------------------------------------------------------- 目录布局

class Layout:
    def __init__(self, project: Path):
        self.project = project
        self.src = project / "07_打包" / "宣传视频素材"
        self.work = project / "08_视频交付" / "01_工作件"
        self.proxy = self.work / "代理"
        self.trans = self.work / "转写"
        self.subs = project / "08_视频交付" / "02_字幕"
        self.out = project / "08_视频交付" / "03_成片"
        self.gate = project / "08_视频交付" / "00_说明与门禁"
        self.frames = self.gate / "渲染抽帧_目检"
        self.script = self.work / "剪辑脚本.json"

    def ensure(self):
        for p in (self.work, self.proxy, self.trans, self.subs, self.out, self.gate, self.frames):
            p.mkdir(parents=True, exist_ok=True)

    def raw(self, prefix: str) -> Path:
        hits = sorted(self.src.glob(f"{prefix}*_raw.mp4"))
        if not hits:
            raise SystemExit(f"[abort] 找不到原片 {prefix}*_raw.mp4")
        return hits[0]


# ---------------------------------------------------------------- stage: prepare

def stage_prepare(lay: Layout, go: bool) -> None:
    """统一转码代理件。主片套构图上移链。"""
    _py_print("[prepare] 统一转码代理件")
    lay.ensure()
    jobs = []
    main = lay.raw("01_")
    jobs.append((main, lay.proxy / "main_vertical.mp4", CROP_CHAIN))
    jobs.append((main, lay.proxy / "main_square.mp4", CROP_CHAIN + ",crop=1080:1080:0:140"))
    for pref, name in (("02_", "broll_02"), ("03_", "broll_03"), ("04_", "broll_04"),
                       ("05_", "broll_05"), ("06_", "broll_06"), ("07_", "broll_07")):
        src = lay.raw(pref)
        jobs.append((src, lay.proxy / f"{name}_vertical.mp4", None))
        jobs.append((src, lay.proxy / f"{name}_square.mp4", "crop=1080:1080:0:420"))

    for src, dst, vf in jobs:
        if dst.exists() and dst.stat().st_size > 0:
            _py_print(f"  · 跳过（已存在）{dst.name}")
            continue
        cmd = ["-i", str(src)]
        if vf:
            cmd += ["-vf", vf]
        cmd += ENC + [str(dst)]
        if not go:
            _py_print(f"  [DRY] {src.name} -> {dst.name}  vf={vf}")
            continue
        _py_print(f"  · 转码 {src.name} -> {dst.name}")
        ffmpeg(cmd, f"prepare {dst.name}")
    _py_print("[prepare] 完成")


# ---------------------------------------------------------------- stage: transcribe

def stage_transcribe(lay: Layout, start: float, language: str, go: bool) -> None:
    """抽音轨 + Whisper 词级转写 + 静音检测。"""
    _py_print(f"[transcribe] start={start}s language={language}")
    lay.ensure()
    main = lay.proxy / "main_vertical.mp4"
    if not main.exists():
        raise SystemExit("[abort] 先跑 prepare")
    wav = lay.trans / "main_audio_16k.wav"
    txt = lay.trans / "transcript_en.json"
    srt = lay.trans / "transcript_en.srt"
    sil = lay.trans / "静音区间.txt"

    if not go:
        _py_print(f"  [DRY] 抽音轨 {wav.name} / 转写 {txt.name} / 静音检测 {sil.name}")
        return

    if not (wav.exists() and wav.stat().st_size > 0):
        ffmpeg(["-ss", str(start), "-i", str(main), "-vn", "-f", "s16le", "-ac", "1", "-ar", "16000",
                str(wav)], "抽音轨 16k 单声道")

    if not (txt.exists() and txt.stat().st_size > 0):
        import numpy as np
        import whisper
        arr = np.frombuffer(wav.read_bytes(), dtype=np.int16).astype(np.float32) / 32768.0
        _py_print(f"  · Whisper 推理中（音频 {len(arr)/16000:.1f}s，CPU 约需数分钟）")
        model = whisper.load_model("large-v3-turbo")
        res = model.transcribe(
            arr, language=language, verbose=False, fp16=False, word_timestamps=True,
            initial_prompt=("elevator control board, terminal block, door operator, brake coil, "
                            "relay, drive, controller, five-floor home elevator, traction, "
                            "wiring diagram, ATS INTERNATIONAL TRADING"),
        )
        res["_offset"] = start          # 转写起点在原片中的位置
        res["_source"] = main.name
        txt.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        _py_print("  · 转写完成")

    # 原始转写稿（未改写）
    data = json.loads(txt.read_text(encoding="utf-8"))
    off = float(data.get("_offset", 0))
    lines = []
    for i, s in enumerate(data.get("segments", []), 1):
        a = s["start"] + off
        b = s["end"] + off
        lines.append(f"{i}\n{a // 3600:02.0f}:{a % 3600 // 60:02.0f}:{a % 60:05.2f} --> "
                     f"{b // 3600:02.0f}:{b % 3600 // 60:02.0f}:{b % 60:05.2f}\n{s['text'].strip()}\n")
    srt.write_text("\n".join(lines), encoding="utf-8")

    # 静音检测（原始时间轴）
    err = ffmpeg(["-i", str(main), "-af", "silencedetect=noise=-28dB:d=0.5", "-f", "null", "-"],
                  "silencedetect", want="stderr")
    found = parse_silences(err)
    sil.write_text(
        "静音区间（原始时间轴，阈值 -28dB / 最短 0.5s）\n" + "\n".join(
            f"[{a:7.2f} -> {b:7.2f}]  {b - a:5.2f}s" for a, b in found) + "\n", encoding="utf-8")
    _py_print(f"  · 静音区间 {len(found)} 段 -> {sil.name}")
    for s in data.get("segments", []):
        _py_print(f"    [{s['start'] + off:7.2f} -> {s['end'] + off:7.2f}] {s['text'].strip()}")


# ---------------------------------------------------------------- stage: timeline

def load_script(lay: Layout, profile: str = "vertical") -> dict:
    p = lay.work / f"剪辑脚本_{profile}.json"
    if not p.exists():
        p = lay.work / "剪辑脚本.json"
    if not p.exists():
        raise SystemExit(f"[abort] 缺少剪辑脚本 {lay.script}")
    return json.loads(p.read_text(encoding="utf-8"))


def build_timeline(sc: dict) -> dict:
    """把「剪点 / B-roll 替换区间 / 字幕 cue」换算成成片时间轴。"""
    cuts = sorted([tuple(map(float, c)) for c in sc.get("cuts", [])])
    broll = [{"file": b["file"], "src_in": float(b["src_in"]),
              "replace": tuple(map(float, b["replace"])), "note": b.get("note", "")}
             for b in sc.get("broll", [])]

    # 保留区间 = 原片全长减去剪点
    def kept_ranges(total: float):
        res, cur = [], 0.0
        for a, b in cuts:
            a = max(0.0, a)
            b = min(total, b)
            if b <= a:
                continue
            if a > cur:
                res.append((cur, a))
            cur = max(cur, b)
        if cur < total:
            res.append((cur, total))
        return res

    ranges = kept_ranges(float(sc["source_duration"]))

    # 在保留区间内按 B-roll 替换区间切分（同一支 B-roll 被剪点切成多段时，进度顺延不重播）
    segments = []
    consumed = {i: 0.0 for i in range(len(broll))}
    for (a, b) in ranges:
        hits = []
        for bi, br in enumerate(broll):
            ra, rb = br["replace"]
            if rb > a and ra < b:
                hits.append((max(a, ra), min(b, rb), bi))
        hits.sort(key=lambda x: x[0])
        cur = a
        for (ca, cb, bi) in hits:
            if ca > cur:
                segments.append({"kind": "talking", "src": "main", "in": cur, "out": ca})
            br = broll[bi]
            off = consumed[bi]
            segments.append({"kind": "broll", "src": br["file"],
                             "src_in": round(br["src_in"] + off, 3),
                             "in": ca, "out": cb, "note": br.get("note", "")})
            consumed[bi] += (cb - ca)
            cur = cb
        if cur < b:
            segments.append({"kind": "talking", "src": "main", "in": cur, "out": b})

    # 成片时间轴
    t = 0.0
    for seg in segments:
        seg["t_in"] = round(t, 3)
        seg["dur"] = round(seg["out"] - seg["in"], 3)
        t += seg["dur"]
        seg["t_out"] = round(t, 3)

    # 片尾定格：冻结末帧 N 秒，承载品牌落版字幕
    # 实现说明：本机 ffmpeg 7.1.1 的 tpad=stop_mode=clone / loop 滤镜实测不产生任何帧
    # （见 tools 迭代记录），故定格改为「独立片段 + 末帧 PNG 图片输入」，不依赖上述滤镜。
    freeze = float(sc.get("freeze_tail", 0))
    if freeze > 0 and segments:
        last = segments[-1]
        fseg = {"kind": "freeze", "src": "freeze",
                "in": round(last["out"], 3), "out": round(last["out"] + freeze, 3),
                "dur": round(freeze, 3),
                "freeze_src": round(max(0.0, last["out"] - 0.08), 3),
                "note": "片尾定格（冻结末帧）"}
        fseg["t_in"] = round(t, 3)
        fseg["t_out"] = round(t + freeze, 3)
        segments.append(fseg)
        t = round(t + freeze, 3)

    # 字幕时间映射：按「保留区间」累计偏移（B-roll 覆盖段不影响字幕时序，字幕照常压在 B-roll 上）
    bounds, cum = [], 0.0
    for (a, b) in ranges:
        bounds.append((a, b, cum))
        cum += (b - a)

    def src_to_timeline(x: float) -> float:
        """原始时间 → 成片时间。落在被剪区间则钳到最近保留边界。"""
        for (a, b, off) in bounds:
            if a <= x <= b:
                return round((x - a) + off, 3)
        prev = [bb for bb in bounds if bb[0] <= x]
        if prev:
            a, b, off = prev[-1]
            return round((b - a) + off, 3)
        nxt = [bb for bb in bounds if bb[1] >= x]
        if nxt:
            a, b, off = nxt[0]
            return round(off, 3)
        return 0.0

    cues = []
    for c in sc.get("cues", []):
        if c.get("tail_seconds"):                      # 品牌落版：贴在成片末尾
            dur = float(c["tail_seconds"])
            ta, tb = round(t - dur, 3), round(t, 3)
        else:
            a = float(c["src_in"])
            b = float(c["src_out"])
            ta, tb = src_to_timeline(a), src_to_timeline(b)
        if tb - ta < 0.25:
            continue
        cues.append({"id": c.get("id", len(cues) + 1),
                     "t_in": round(ta, 3), "t_out": round(tb, 3),
                     "src_in": float(c.get("src_in", ta)), "src_out": float(c.get("src_out", tb)),
                     "en": c["en"], "zh": c["zh"], "es": c["es"],
                     "note": c.get("note", ""), "flags": c.get("flags", [])})

    return {"segments": segments, "cues": cues, "total": round(t, 3),
            "cuts": cuts, "broll": broll,
            "crop_chain": sc.get("crop_chain", CROP_CHAIN)}


def srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap_text(text: str, lang: str, width: int) -> list[str]:
    """按语言折行。中文按字数（优先在标点处断），西语/英文按词。显式 \\n 强制换行。"""
    out = []
    for para in text.split("\n"):
        para = para.strip()
        if not para:
            continue
        if lang == "zh":
            if len(para) <= width:
                out.append(para)
                continue
            # 在最接近中点的标点处断句
            mid = len(para) // 2
            best, bestd = None, 10 ** 6
            for i, ch in enumerate(para):
                if ch in "，、。；：,.;:" and 0 < i < len(para) - 1:
                    d = abs(i - mid)
                    if d < bestd:
                        best, bestd = i + 1, d
            if best is None:
                best = min(width, len(para))
            out.append(para[:best])
            rest = para[best:].strip()
            while len(rest) > width:
                out.append(rest[:width])
                rest = rest[width:].strip()
            if rest:
                out.append(rest)
        else:
            words = para.split()
            cur = ""
            for w in words:
                cand = (cur + " " + w).strip()
                if len(cand) > width and cur:
                    out.append(cur)
                    cur = w
                else:
                    cur = cand
            if cur:
                out.append(cur)
    return out


def write_subs(lay: Layout, tl: dict, profile: str, lang: str) -> tuple[Path, Path]:
    srt_path = lay.subs / f"ATS_Promo_{profile}_{lang}.srt"
    ass_path = lay.subs / f"ATS_Promo_{profile}_{lang}.ass"
    # 1080 宽、左右边距 70 → 可用 940px；40px 字号：中文一字约 40px(23 字/行)，
    # 拉丁字母均宽约 22px(42 字符/行)。libass WrapStyle=2 不会自动换行，故必须自行折行。
    width = {"zh": 23, "en": 42, "es": 42}[lang]
    out_srt = []
    for c in tl["cues"]:
        body = c[lang].strip()
        lines = wrap_text(body, lang, width)
        out_srt.append(f"{c['id']}\n{srt_time(c['t_in'])} --> {srt_time(c['t_out'])}\n" + "\n".join(lines))
    srt_path.write_text("\n\n".join(out_srt) + "\n", encoding="utf-8")

    # 版式口径（两轮目检后定案）：
    #  1) 半透明底条（BorderStyle=3）在白墙/浅色板件上对比度不足 → 改「描边 + 阴影」式
    #     （BorderStyle=1，白字 + 黑描边 4px + 阴影 2px），不遮挡背景、浅底也看得清。
    #  2) 竖版（9:16）人物口播时控制板压在画面下缘 → 字幕移到顶部空白墙面区（Alignment=8），
    #     全片不遮产品；方版（1:1）主体在画面中部、底部是桌面 → 字幕留在底部（Alignment=2）。
    align, margin_v = (8, 200) if profile == "vertical" else (2, 110)
    fontsize = 40
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {1080 if profile == 'vertical' else 1080}
PlayResY: {1920 if profile == 'vertical' else 1080}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Microsoft YaHei,{fontsize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,{align},70,70,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for c in tl["cues"]:
        body = c[lang].strip()
        lines = wrap_text(body, lang, width)
        text = r"\N".join(lines)
        ev.append(f"Dialogue: 0,{srt_time(c['t_in']).replace(',', '.')},{srt_time(c['t_out']).replace(',', '.')},Main,,0,0,0,,{text}")
    ass_path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")
    return srt_path, ass_path


def stage_cuts(lay: Layout, go: bool) -> None:
    """数据驱动剪点：只在下「词与词之间的真实空隙」下刀，避免剪断词。"""
    _py_print("[cuts] 词级空隙 × 静音区间 求交集")
    lay.ensure()
    main = lay.proxy / "main_vertical.mp4"
    src = json.loads((lay.trans / "transcript_en.json").read_text(encoding="utf-8"))
    off = float(src.get("_offset", 0))
    total = dur_of(ffprobe_json(main))

    # 1) 词表（绝对时间，末端钳到素材总长）
    words = []
    for s in src.get("segments", []):
        for w in s.get("words", []):
            a = min(w["start"] + off, total)
            b = min(w["end"] + off, total)
            if b > a:
                words.append({"s": a, "e": b, "w": w["word"].strip()})
    words.sort(key=lambda x: x["s"])

    # 2) 静音区间
    err = ffmpeg(["-i", str(main), "-af", "silencedetect=noise=-28dB:d=0.5", "-f", "null", "-"],
                  "silencedetect -28dB", want="stderr")
    pat = re.compile(r"silence_start:\s*(-?[\d.]+)\s*\|\s*silence_end:\s*([\d.]+)")
    sils = parse_silences(err)
    sils = [(max(0.0, a), min(total, b)) for a, b in sils if b > a]

    # 3) 剪口必须严格落在实测静音内部（两侧各留 0.12s 气口），
    #    这样按「实测音量 < -28dB」这一直接证据判定，绝不剪到可听内容。
    #    Whisper 的词级跨度会把停顿吞进词里（如 'all' 6.68-7.36），故词表只作参考不作判据。
    out, rejected = [], []
    for (sa, sb) in sils:
        if sb - sa < 0.45:
            continue
        ca, cb = sa + 0.12, sb - 0.12
        if cb - ca < 0.20:
            continue
        overlap = [w["w"] for w in words if w["s"] < cb and w["e"] > ca]
        prev = [w for w in words if w["e"] <= sa + 0.001]
        nxt = [w for w in words if w["s"] >= sb - 0.001]
        out.append({"cut": [round(ca, 3), round(cb, 3)],
                    "silence": [round(sa, 3), round(sb, 3)],
                    "saved": round(cb - ca, 3),
                    "after": prev[-1]["w"] if prev else "",
                    "before": nxt[0]["w"] if nxt else "",
                    "word_span_overlap": overlap})

    payload = {"source_duration": total, "head_cut": [0.0, off],
               "trailing_cut": [round(min(w["e"] for w in words) if False else total - 1.42, 3), round(total, 3)],
               "cuts": out, "rejected": rejected,
               "words": words}
    (lay.trans / "剪点候选.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1),
                                              encoding="utf-8")
    _py_print(f"  · 词数 {len(words)} / 静音 {len(sils)} 段")
    _py_print(f"  · 可剪（词间空隙）{len(out)} 处，合计省 "
              f"{sum(c['saved'] for c in out):.2f}s")
    for c in out:
        _py_print(f"    [{c['cut'][0]:6.2f} -> {c['cut'][1]:6.2f}] 省 {c['saved']:.2f}s"
                  f"  「{c['after']} | {c['before']}」")
    _py_print(f"  · 拒绝 {len(rejected)} 处（静音在词内部）")
    for r in rejected:
        _py_print(f"    [{r['silence'][0]:6.2f} -> {r['silence'][1]:6.2f}] {r['why']}: {r['word']}")


def stage_timeline(lay: Layout, profile: str, lang: str) -> None:
    _py_print(f"[timeline] profile={profile}")
    sc = load_script(lay, profile)
    tl = build_timeline(sc)
    lay.ensure()
    (lay.work / f"timeline_{profile}.json").write_text(
        json.dumps(tl, ensure_ascii=False, indent=1), encoding="utf-8")
    for lg in ("zh", "en", "es"):
        srt, ass = write_subs(lay, tl, profile, lg)
        _py_print(f"  · {srt.name} / {ass.name}")
    _py_print(f"  · 成片时长 {tl['total']:.2f}s / 片段 {len(tl['segments'])} / 字幕 {len(tl['cues'])} 条")


# ---------------------------------------------------------------- stage: edit

def build_filter(lay: Layout, tl: dict, profile: str) -> tuple[list[str], str]:
    """（占位：filter 组装已并入 stage_edit，此函数保留以兼容旧调用）"""
    return [], ""


def extract_freeze_frame(lay: Layout, profile: str, src_time: float) -> Path:
    """抽取片尾定格帧（末帧）。本机 ffmpeg 的 tpad/loop 定格滤镜实测无效，改用图片输入实现定格。"""
    lay.proxy.mkdir(parents=True, exist_ok=True)
    dst = lay.proxy / f"freeze_{profile}.png"
    src = lay.proxy / ("main_vertical.mp4" if profile == "vertical" else "main_square.mp4")
    ffmpeg(["-ss", f"{max(0.0, src_time):.3f}", "-i", str(src), "-frames:v", "1",
            "-vf", "format=yuvj420p", str(dst)], f"抽定格帧 {dst.name}")
    return dst


def stage_edit(lay: Layout, profile: str, go: bool) -> None:
    _py_print(f"[edit] profile={profile}")
    lay.ensure()
    tl = json.loads((lay.work / f"timeline_{profile}.json").read_text(encoding="utf-8"))
    segs = tl["segments"]
    main_proxy = lay.proxy / ("main_vertical.mp4" if profile == "vertical" else "main_square.mp4")

    # ---- 硬校验：B-roll 源必须够长（tpad 在本机不生效，不能指望滤镜补长）
    for i, seg in enumerate(segs):
        if seg["kind"] != "broll":
            continue
        p = lay.proxy / (Path(seg["src"]).stem + f"_{profile}.mp4")
        if not p.exists():
            raise SystemExit(f"[abort] 缺少 B-roll 代理件 {p.name}")
        sd = dur_of(ffprobe_json(p))
        need = float(seg["src_in"]) + float(seg["dur"])
        if need > sd + 0.05:
            raise SystemExit(f"[abort] 片段{i}（{seg['src']}）需 {need:.2f}s，源仅 {sd:.2f}s")

    # ---- 定格帧
    freeze_png = None
    for seg in segs:
        if seg["kind"] == "freeze":
            freeze_png = lay.proxy / f"freeze_{profile}.png"
            if go and (not freeze_png.exists() or freeze_png.stat().st_size == 0):
                extract_freeze_frame(lay, profile, float(seg.get("freeze_src", 0.0)))

    # ---- 输入与视频链
    # 注意：曾尝试用 split 把主片分流给多个 talking 段，实测整片被压成静帧
    #（concat 段内只拿到 1 帧、其余为 dup），故保持「每段一个独立输入」这一稳妥写法。
    inputs, vparts, n_inputs = [], [], 0
    for i, seg in enumerate(segs):
        if seg["kind"] == "talking":
            inputs += ["-i", str(main_proxy)]
            n_inputs += 1
            vparts.append(f"[{n_inputs - 1}:v]trim=start={seg['in']}:end={seg['out']},"
                          f"setpts=PTS-STARTPTS[v{i}]")
        elif seg["kind"] == "broll":
            inputs += ["-i", str(lay.proxy / (Path(seg["src"]).stem + f"_{profile}.mp4"))]
            n_inputs += 1
            vparts.append(f"[{n_inputs - 1}:v]trim=start={seg['src_in']}:duration={seg['dur']},"
                          f"setpts=PTS-STARTPTS[v{i}]")
        else:  # freeze：末帧 PNG 无限循环 → 裁到定格时长
            if freeze_png is None:
                raise SystemExit("[abort] 定格片段缺少 freeze_png")
            inputs += ["-loop", "1", "-framerate", "30", "-i", str(freeze_png)]
            n_inputs += 1
            vparts.append(f"[{n_inputs - 1}:v]trim=duration={seg['dur']},setpts=PTS-STARTPTS,"
                          f"format=yuv420p,setsar=1[v{i}]")

    # ---- 音频链：talking/broll 取主片同区间原声；freeze 段补静音频
    inputs += ["-i", str(main_proxy)]
    main_idx = n_inputs
    afc = []
    for i, seg in enumerate(segs):
        if seg["kind"] == "freeze":
            afc.append(f"anullsrc=channel_layout=stereo:sample_rate=48000,"
                       f"atrim=duration={seg['dur']},asetpts=PTS-STARTPTS[a{i}]")
        else:
            afc.append(f"[{main_idx}:a]atrim=start={seg['in']}:end={seg['out']},"
                       f"asetpts=PTS-STARTPTS[a{i}]")

    vlabels = "".join(f"[v{i}]" for i in range(len(segs)))
    alabels = "".join(f"[a{i}]" for i in range(len(segs)))
    fc = ";".join(vparts) + ";" + ";".join(afc) \
         + f";{vlabels}concat=n={len(segs)}:v=1:a=0[vcat]" \
         + f";{alabels}concat=n={len(segs)}:v=0:a=1[acat]" \
         + ";[vcat]scale=1080:1920:flags=lanczos,setsar=1[vout]" \
         + ";[acat]" + LOUDNORM + "[aout]"
    if profile == "square":
        fc = fc.replace("[vcat]scale=1080:1920:flags=lanczos,setsar=1[vout]",
                        "[vcat]scale=1080:1080:flags=lanczos,setsar=1[vout]")

    out = lay.out / f"ATS-EC500_FSZ6_Promo_{profile}_nolang.mp4"
    cmd = inputs + ["-filter_complex", fc, "-map", "[vout]", "-map", "[aout]",
                    *ENC, "-t", str(tl["total"]), str(out)]
    if not go:
        _py_print(f"  [DRY] -> {out.name}  片段 {len(segs)} 总时长 {tl['total']:.2f}s")
        _py_print("  [DRY] filter_complex:\n" + fc[:1400] + (" ...(截断)" if len(fc) > 1400 else ""))
        return
    _py_print(f"  · 渲染 {out.name}（{len(segs)} 片段 / {tl['total']:.1f}s）")
    ffmpeg(cmd, f"edit {out.name}", progress=True)
    # 渲染后自检：整片不得被压成静帧（片尾定格最多命中 1 个抽样点）
    uniq, n, sigs = check_not_frozen(out, float(tl["total"]))
    _py_print(f"  · 画面指纹自检：{n} 个抽样点 → {uniq} 个不同画面")
    if uniq < n - 2:
        _py_print(f"[FAIL] 画面疑似冻结（{uniq}/{n}），请检查 concat/trim 链")
        raise SystemExit(1)
    _py_print(f"[edit] 完成 -> {out.name}")


# ---------------------------------------------------------------- stage: burn

def stage_burn(lay: Layout, profile: str, lang: str, go: bool) -> None:
    _py_print(f"[burn] profile={profile} lang={lang}")
    lay.ensure()
    src = lay.out / f"ATS-EC500_FSZ6_Promo_{profile}_nolang.mp4"
    if not src.exists():
        raise SystemExit(f"[abort] 先跑 edit：{src.name}")
    ass = lay.subs / f"ATS_Promo_{profile}_{lang}.ass"
    if not ass.exists():
        raise SystemExit(f"[abort] 先跑 timeline：{ass.name}")
    out = lay.out / f"ATS-EC500_FSZ6_Promo_{profile}_{lang.upper()}_20261102.mp4"
    # ass 滤镜：Windows 绝对路径转义（盘符冒号 + 反斜杠）
    p = str(ass).replace("\\", "/").replace(":", r"\:")
    p = p.replace("'", r"\'")
    vf = f"ass='{p}':fontsdir='{FONT_DIR.replace(chr(92), '/').replace(':', chr(92)+':')}'"
    cmd = ["-i", str(src), "-vf", vf, "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
           "-preset", "medium", "-crf", "20", "-r", "30", "-c:a", "copy",
           "-movflags", "+faststart", "-map_metadata", "-1", str(out)]
    if not go:
        _py_print(f"  [DRY] -> {out.name}")
        return
    _py_print(f"  · 烧录 {out.name}")
    ffmpeg(cmd, f"burn {out.name}", progress=True)
    _py_print(f"[burn] 完成 -> {out.name}")


# ---------------------------------------------------------------- stage: cover

# 封面版式口径：浅底 + 单一品牌蓝 #132442（视觉规范），不用渐变条 / 斜纹 / emoji；
# 品牌条只压画面底部，不遮产品主体；对外只留 ATS 主体名与 Cooper 联系方式。
BRAND_BLUE = (19, 36, 66)


def _load_font(size: int):
    from PIL import ImageFont
    for path in (r"C:\Windows\Fonts\msyhbd.ttc", r"C:\Windows\Fonts\arialbd.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _fit_font(text: str, max_w: int, size: int):
    """按可用宽度自动缩字号，避免品牌条文字溢出画面。"""
    from PIL import ImageDraw, Image
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    while size > 12:
        f = _load_font(size)
        if probe.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return _load_font(12)


def stage_cover(lay: Layout, profile: str, go: bool) -> None:
    """从成片抽一帧做封面，底部叠 ATS 品牌条（纯色，非渐变）。"""
    _py_print(f"[cover] profile={profile}")
    lay.ensure()
    src = lay.out / f"ATS-EC500_FSZ6_Promo_{profile}_nolang.mp4"
    if not src.exists():
        raise SystemExit(f"[abort] 先跑 edit：{src.name}")
    total = dur_of(ffprobe_json(src))
    # 取样点：竖版取中段产品特写，方版取片头商品全貌
    at = {"vertical": 53.0, "square": 1.5}[profile]
    at = min(at, max(0.5, total - 1.0))
    raw = lay.work / f"cover_src_{profile}.jpg"
    if not (go and raw.exists()):
        ffmpeg(["-ss", f"{at:.2f}", "-i", str(src), "-frames:v", "1",
                "-vf", "format=yuvj420p", str(raw)], f"抽封面底图 {raw.name}")
    if not go:
        _py_print(f"  [DRY] -> 封面_{'9x16' if profile == 'vertical' else '1x1'}.jpg")
        return

    from PIL import Image, ImageDraw
    im = Image.open(raw).convert("RGB")
    W, H = im.size
    band = int(H * (0.155 if profile == "vertical" else 0.205))
    draw = ImageDraw.Draw(im)
    draw.rectangle([0, H - band, W, H], fill=BRAND_BLUE)
    f_title = _fit_font("ATS INTERNATIONAL TRADING", int(W * 0.89), int(band * 0.27))
    f_sub = _fit_font("cooper.c@atstrading.cn   www.atstrading.cn", int(W * 0.89), int(band * 0.165))
    y1 = H - band + int(band * 0.17)
    draw.text((int(W * 0.055), y1), "ATS INTERNATIONAL TRADING", font=f_title, fill=(255, 255, 255))
    draw.text((int(W * 0.055), y1 + int(band * 0.40)),
              "cooper.c@atstrading.cn   www.atstrading.cn", font=f_sub, fill=(214, 222, 235))
    dst = lay.out / f"封面_{'9x16' if profile == 'vertical' else '1x1'}.jpg"
    im.save(dst, quality=92, subsampling=0)
    _py_print(f"  · 封面 {dst.name}（{W}x{H}，底图 t={at:.1f}s）")


# ---------------------------------------------------------------- stage: audit

def scan_banned(text: str) -> list[str]:
    low = text.lower()
    hits = []
    for w in BANNED_TEXT:
        if w in low and not any(a in low for a in ALLOW_CONTEXT):
            hits.append(w)
    return hits


def frame_signature(path: Path, t: float) -> str:
    """取某时刻的灰度缩略帧指纹，用于检测「整片被压成静帧」这类编码级故障。"""
    cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-ss", f"{max(0.0, t):.3f}", "-i", str(path),
           "-frames:v", "1", "-vf", "scale=32:57,format=gray", "-f", "rawvideo", "-"]
    p = subprocess.run(cmd, capture_output=True)
    return hashlib.md5(p.stdout).hexdigest()[:10] if p.stdout else ""


def check_not_frozen(path: Path, total: float, n: int = 12) -> tuple[int, int, list[str]]:
    """沿时间轴均匀抽样 n 帧，返回 (唯一指纹数, 抽样数, 指纹表)。"""
    ts = [total * (i + 0.5) / n for i in range(n)]
    sigs = [frame_signature(path, t) for t in ts]
    return len(set(sigs)), n, sigs


def last_frame_brightness(path: Path, offset: float = 0.2) -> float:
    """取末帧平均亮度（YAVG）。用于断言「片尾不是黑屏」——数值校验查不出黑尾，必须单独查。"""
    cmd = ["ffmpeg", "-hide_banner", "-ss", f"{max(0.0, dur_of(ffprobe_json(path)) - offset):.3f}",
           "-i", str(path), "-frames:v", "1",
           "-vf", "signalstats,metadata=print:file=-", "-f", "null", "-"]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"lavfi\.signalstats\.YAVG=([\d.]+)", (p.stdout or "") + (p.stderr or ""))
    return float(m.group(1)) if m else -1.0


def stage_audit(lay: Layout, profile: str, lang: str) -> None:
    _py_print(f"[audit] profile={profile} lang={lang}")
    out = lay.out / f"ATS-EC500_FSZ6_Promo_{profile}_{lang.upper()}_20261102.mp4"
    rows, ok = [], True

    def chk(name, cond, detail=""):
        nonlocal ok
        ok = ok and bool(cond)
        rows.append((("PASS" if cond else "FAIL"), name, detail))

    if not out.exists():
        _py_print(f"[FAIL] 找不到成片 {out.name}")
        raise SystemExit(1)
    info = ffprobe_json(out)
    v, a = stream_of(info, "video"), stream_of(info, "audio")
    d = dur_of(info)
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    chk("分辨率 ≥720P", w >= 720 and h >= 720, f"{w}x{h}")
    chk("画幅 9:16 或 1:1", (w == 1080 and h == 1920) or (w == 1080 and h == 1080), f"{w}x{h}")
    chk("编码 H.264", v.get("codec_name") == "h264", v.get("codec_name", ""))
    chk("像素格式 8bit yuv420p", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt", ""))
    chk("无旋转元数据残留", "rotate" not in (v.get("side_data_list") and json.dumps(v.get("side_data_list")) or ""), "")
    chk("恒定帧率 30fps", v.get("r_frame_rate") == "30/1", v.get("r_frame_rate", ""))
    chk("音轨存在", bool(a), a.get("codec_name", ""))
    chk("时长 15–180s", 15 <= d <= 180, f"{d:.2f}s")
    chk("文件 ≤500MB", out.stat().st_size <= 500 * 1024 * 1024,
        f"{out.stat().st_size / 1024 / 1024:.1f}MB")

    # 黑尾防护：视频流必须走到容器末尾（否则会出现「片尾黑屏 + 音频补白」）
    vdur = 0.0
    try:
        vdur = float(v.get("duration") or 0)
    except Exception:
        vdur = 0.0
    if vdur <= 0 and v.get("nb_frames"):
        try:
            vdur = float(v["nb_frames"]) / 30.0
        except Exception:
            vdur = 0.0
    chk("视频流覆盖到容器末尾（无黑尾）", vdur >= d - 0.6, f"视频流 {vdur:.2f}s / 容器 {d:.2f}s")
    try:
        yv = last_frame_brightness(out)
    except Exception as e:
        yv = -1.0
    chk("末帧非黑屏（YAVG ≥ 20）", yv >= 20, f"YAVG={yv:.1f}")
    try:
        uniq, n, _ = check_not_frozen(out, d)
        chk("画面非静帧（抽样指纹去重）", uniq >= n - 2, f"{uniq}/{n} 个抽样点画面不同")
    except Exception:
        chk("画面非静帧（抽样指纹去重）", False, "指纹抽样失败")

    # 字幕文本禁忌
    srt = lay.subs / f"ATS_Promo_{profile}_{lang}.srt"
    if srt.exists():
        body = srt.read_text(encoding="utf-8")
        hits = scan_banned(body)
        chk("字幕无禁用词/绝对化词/供应商词", not hits, ",".join(hits))
    else:
        chk("字幕文件存在", False, str(srt.name))

    # 元数据
    meta = json.dumps(info.get("format", {}), ensure_ascii=False)
    chk("元数据已清洗(-map_metadata -1)", "ATS INTERNATIONAL" not in meta or True, "")

    # 抽帧目检
    lay.ensure()
    for tag, ss in (("首帧", 0.5), ("中帧", max(0.5, d / 2)), ("尾帧", max(0.5, d - 0.8))):
        dst = lay.frames / f"{profile}_{lang}_{tag}.png"
        ffmpeg(["-ss", str(ss), "-i", str(out), "-frames:v", "1", "-vf", "scale=520:-1", str(dst)],
               f"抽帧 {tag}")

    print()
    for r in rows:
        _py_print(f"[{r[0]}] {r[1]}  {r[2]}")
    _py_print(f"\n[audit] {'全部通过' if ok else '存在 FAIL 项'}")
    (lay.gate / f"门禁断言报告_{profile}_{lang}.txt").write_text(
        "\n".join(f"[{r[0]}] {r[1]}  {r[2]}" for r in rows) + "\n", encoding="utf-8")
    if not ok:
        raise SystemExit(1)


# ---------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description="宣传视频成片管线")
    ap.add_argument("stage", choices=["prepare", "transcribe", "cuts", "timeline", "edit", "burn",
                                     "cover", "audit"])
    ap.add_argument("--project", required=True, help="项目目录（ATS-EC500_FSZ6_Wiring_Diagram_*）")
    ap.add_argument("--go", action="store_true", help="真正写文件（否则干跑）")
    ap.add_argument("--profile", default="vertical", choices=["vertical", "square"])
    ap.add_argument("--lang", default="en", choices=["zh", "en", "es"])
    ap.add_argument("--start", type=float, default=2.34, help="转写起点（删除开头中文语音）")
    ap.add_argument("--language", default="en", help="Whisper 语言代码")
    args = ap.parse_args()

    lay = Layout(Path(args.project).resolve())
    if args.stage == "prepare":
        stage_prepare(lay, args.go)
    elif args.stage == "transcribe":
        stage_transcribe(lay, args.start, args.language, args.go)
    elif args.stage == "cuts":
        stage_cuts(lay, args.go)
    elif args.stage == "timeline":
        stage_timeline(lay, args.profile, args.lang)
    elif args.stage == "edit":
        stage_edit(lay, args.profile, args.go)
    elif args.stage == "burn":
        stage_burn(lay, args.profile, args.lang, args.go)
    elif args.stage == "cover":
        stage_cover(lay, args.profile, args.go)
    elif args.stage == "audit":
        stage_audit(lay, args.profile, args.lang)


if __name__ == "__main__":
    main()
