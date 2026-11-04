# -*- coding: utf-8 -*-
"""从剪辑脚本 / 时间线 JSON 生成三语字幕底稿、剪辑脚本（人读版）、成片规格 CSV。

一次性小工具：只做 JSON → Markdown/CSV 的排版，不做业务判断。
用法：python tools/10_通用工具/promo_video_gen_docs.py --project "<项目目录>"
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def tc(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    root = Path(args.project).resolve()
    work = root / "08_视频交付" / "01_工作件"
    out_dir = root / "08_视频交付" / "03_成片"

    # ---------- 1) 三语字幕底稿（竖版 + 方版）
    md = ["# 字幕底稿 · 三语对照（ATS 电梯控制板宣传片）", "",
          "> 真源：`01_工作件/剪辑脚本_{profile}.json`（cue 定义）→ `timeline_{profile}.json`（成片时间轴）。",
          "> 字幕文件：`02_字幕/ATS_Promo_{profile}_{lang}.srt / .ass`（外挂可编辑）+ 成片硬字幕。", "",
          "> 改词流程：改 `剪辑脚本_{profile}.json` 的 cue → 跑 `timeline` 重生成 srt/ass → 跑 `burn` 重烧 → 跑 `audit` 复验。",
          ""]
    csv_rows = [["profile", "id", "成片入点", "成片出点", "原片入点", "原片出点", "EN", "ZH", "ES", "备注", "标记"]]
    for profile in ("vertical", "square"):
        sc = json.loads((work / f"剪辑脚本_{profile}.json").read_text(encoding="utf-8"))
        tl = json.loads((work / f"timeline_{profile}.json").read_text(encoding="utf-8"))
        cues = {c["id"]: c for c in sc.get("cues", [])}
        md += [f"## {'竖版 9:16' if profile == 'vertical' else '方版 1:1'}"
               f"（{tl['total']:.2f}s / 片段 {len(tl['segments'])} / 字幕 {len(tl['cues'])} 条）", "",
               "| # | 成片时间 | EN | 中文 | ES | 备注 |",
               "|---|---|---|---|---|---|"]
        for c in tl["cues"]:
            src = cues.get(c["id"], {})
            md.append(f"| {c['id']} | {tc(c['t_in'])}–{tc(c['t_out'])} | {c['en']} | {c['zh']} | "
                      f"{c['es']} | {src.get('note', '')} |")
            csv_rows.append([profile, c["id"], tc(c["t_in"]), tc(c["t_out"]),
                             f"{c['src_in']:.2f}", f"{c['src_out']:.2f}",
                             c["en"], c["zh"], c["es"], src.get("note", ""),
                             ";".join(src.get("flags", []))])
        md.append("")
    (work / "字幕底稿_三语对照.md").write_text("\n".join(md), encoding="utf-8")

    # ---------- 2) 剪辑脚本（人读版）
    md2 = ["# 剪辑脚本（人读版 · 数据驱动）", "",
           "> 真源：`01_工作件/剪辑脚本_{profile}.json`；剪点依据：`转写/剪点候选.json`（Whisper 词级 + 静音实测）。",
           "> 判定口径：剪口必须严格落在实测静音区间内部（两侧各留 0.12s 气口），绝不剪到可听内容。", ""]
    for profile in ("vertical", "square"):
        sc = json.loads((work / f"剪辑脚本_{profile}.json").read_text(encoding="utf-8"))
        tl = json.loads((work / f"timeline_{profile}.json").read_text(encoding="utf-8"))
        md2 += [f"## {'竖版 9:16' if profile == 'vertical' else '方版 1:1'}", "",
                f"- 原片时长：{sc['source_duration']:.2f}s　剪口：{len(sc.get('cuts', []))} 处"
                f"　B-roll：{len(sc.get('broll', []))} 段　片尾定格：{sc.get('freeze_tail', 0)}s"
                f"　成片时长：{tl['total']:.2f}s", "", "### 剪口", "", "| # | 原片区间 | 剪掉 |", "|---|---|---|"]
        for i, c in enumerate(sorted(sc.get("cuts", [])), 1):
            md2.append(f"| {i} | {c[0]:.2f}–{c[1]:.2f} | {c[1] - c[0]:.2f}s |")
        md2 += ["", "### B-roll 替换", "", "| 素材 | 替换原片区间 | 取用起点 | 用途 |", "|---|---|---|---|"]
        for b in sc.get("broll", []):
            md2.append(f"| {b['file']} | {b['replace'][0]:.2f}–{b['replace'][1]:.2f} | "
                       f"{b['src_in']:.2f} | {b.get('note', '')} |")
        md2 += ["", "### 成片时间轴（片段级）", "", "| # | 类型 | 原片区间 | 成片区间 | 时长 |", "|---|---|---|---|---|"]
        for i, s in enumerate(tl["segments"]):
            md2.append(f"| {i} | {s['kind']} | {s['in']:.2f}–{s['out']:.2f} | "
                       f"{s['t_in']:.2f}–{s['t_out']:.2f} | {s['dur']:.2f}s |")
        md2.append("")
    (work / "剪辑脚本.md").write_text("\n".join(md2), encoding="utf-8")

    # ---------- 3) 成片规格与剪点 CSV
    with (out_dir / "技术参数与剪辑点清单.csv").open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(csv_rows)
    print("[gen] 字幕底稿_三语对照.md / 剪辑脚本.md / 技术参数与剪辑点清单.csv 已生成")


if __name__ == "__main__":
    main()
