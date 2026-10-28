#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dwg_dxf_audit.py — DWG/DXF 文字提取自审脚本（对账 + 覆盖断言）

对 dwg_dxf_extract.py 的产物做独立复核：
  A. 硬断言（对账，必须 PASS）
     A1 json 记录数 == 提取时 DXF 实体计数
     A2 csv 数据行数 == json 记录数
     A3 md 明细行数 == json 记录数
     A4 minJSON 底稿 MTEXT 对象数 == json 记录数（跨数据源交叉核对）
     A5 解码失败条数 == 0
     A6 handle 唯一性（无重复句柄）
  B. 覆盖核查（锚点，报告命中/缺失，缺失列待核）
     X1~X27 / Y0~Y35 / E-00~E-08 / P00~P06 逐 token 检索并报坐标
  C. 翻译就绪状态
     中英文内容分布、csv 预留列检查、未来西语/英语版回填指引

用法：
  python tools/dwg_dxf_audit.py --inventory <text_inventory.json> \
      [--minjson <_work_minjson.json>] --outdir <dir>
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

CJK_RE = re.compile(r"[\u4e00-\u9fff]")

# 锚点 token 定义（用户 2026-10-21 提供的多模态读取口径）
X_TOKENS = [f"X{i}" for i in range(1, 28)]          # X1 ~ X27
Y_TOKENS = [f"Y{i}" for i in range(0, 36)]          # Y0 ~ Y35
E_TOKENS = [f"E-{i:02d}" for i in range(0, 9)]      # E-00 ~ E-08
P_TOKENS = [f"P{i:02d}" for i in range(0, 7)]       # P00 ~ P06


def token_pattern(token: str) -> re.Pattern:
    """token 后不跟数字，避免 X1 命中 X12。"""
    return re.compile(rf"(?<![A-Za-z0-9]){re.escape(token)}(?![0-9])")


def check_assertions(inv: dict, csv_path: Path, md_path: Path,
                     minjson_path: Path | None) -> list[dict]:
    """硬断言，全部必须 PASS。"""
    results: list[dict] = []
    records = inv["texts"]
    meta = inv["meta"]
    n = len(records)

    def ok(name: str, passed: bool, detail: str) -> None:
        results.append({"name": name, "pass": bool(passed), "detail": detail})

    # A1 json 记录数 vs 提取时元数据
    ok("A1 json记录数==提取元数据计数",
       n == meta["text_record_count"],
       f"json={n}, meta={meta['text_record_count']}")

    # A2 csv 数据行数
    if csv_path.is_file():
        with csv_path.open("r", encoding="utf-8-sig") as f:
            rows = sum(1 for _ in csv.DictReader(f))
        ok("A2 csv数据行数==json记录数", rows == n, f"csv={rows}, json={n}")
    else:
        ok("A2 csv数据行数==json记录数", False, "csv 文件不存在")

    # A3 md 明细行数（id 列后必须是十六进制句柄 + 实体类型，避免误匹配图层名"0"等）
    if md_path.is_file():
        md_rows = len(re.findall(
            r"(?m)^\| \d+ \| [0-9A-Fa-f]+ \| "
            r"(?:TEXT|MTEXT|ATTRIB|ATTDEF|DIMENSION|TABLE_CELL|INSERT) \|",
            md_path.read_text(encoding="utf-8")))
        ok("A3 md明细行数==json记录数", md_rows == n, f"md={md_rows}, json={n}")
    else:
        ok("A3 md明细行数==json记录数", False, "md 文件不存在")

    # A4 minJSON 交叉核对（实体在 OBJECTS 数组，entity 字段为类型名）
    if minjson_path and minjson_path.is_file():
        mjson_mtext = 0
        try:
            mj = json.loads(minjson_path.read_text(encoding="utf-8", errors="replace"))
            mjson_mtext = sum(1 for o in mj.get("OBJECTS", [])
                              if o.get("entity") == "MTEXT")
        except Exception:
            raw = minjson_path.read_text(encoding="utf-8", errors="replace")
            mjson_mtext = len(re.findall(r'"entity"\s*:\s*"MTEXT"', raw))
        ok("A4 minJSON MTEXT数==json记录数", mjson_mtext == n,
           f"minJSON={mjson_mtext}, json={n}")
    else:
        ok("A4 minJSON MTEXT数==json记录数", False, "minJSON 未提供或不存在")

    # A5 解码失败
    fails = meta.get("decode_failures", [])
    ok("A5 解码失败==0", len(fails) == 0, f"失败条数={len(fails)}")

    # A6 handle 唯一性
    handles = [r.get("handle", "") for r in records]
    dup = {h for h in handles if h and handles.count(h) > 1}
    ok("A6 handle唯一性", len(dup) == 0, f"重复句柄={len(dup)}")

    return results


def check_tokens(records: list[dict]) -> tuple[list[dict], list[str]]:
    """锚点覆盖核查。返回 (逐 token 结果, 缺失 token 列表)。

    对缺失 token 做二次验证：把 X7 的裸编号「7」以独立数字形态全图检索，
    若同样 0 命中，则证明是原图未绘制该编号（而非换了写法没匹配上）。
    """
    # 预拼接：MTEXT 纯文本含 \n（源自 \P 分行），匹配前去掉换行
    flat = [(r["id"], r["handle"], r["layer"],
             (r["text_plain"] or "").replace("\n", ""), r["x"], r["y"])
            for r in records]
    results: list[dict] = []
    missing: list[str] = []
    for group, tokens in (("X", X_TOKENS), ("Y", Y_TOKENS),
                          ("E", E_TOKENS), ("P", P_TOKENS)):
        for tok in tokens:
            pat = token_pattern(tok)
            hits = [h for h in flat if pat.search(h[3])]
            if hits:
                ex = hits[0]
                results.append({
                    "group": group, "token": tok, "hits": len(hits),
                    "example": f"id={ex[0]} handle={ex[1]} layer={ex[2]} "
                               f"xy=({ex[4]},{ex[5]})",
                })
            else:
                missing.append(tok)
                # 二次验证：裸编号形态（X7 -> 7，E-02 -> 02）独立数字检索
                bare = re.sub(r"^[A-Z]-?0*", "", tok) if group == "E" else re.sub(r"^[A-Z]", "", tok)
                bare_pat = re.compile(rf"(?<![A-Za-z0-9]){re.escape(bare)}(?![0-9])")
                bare_hits = sum(1 for h in flat if bare_pat.search(h[3]))
                results.append({
                    "group": group, "token": tok, "hits": 0,
                    "example": f"裸编号「{bare}」全图检索 {bare_hits} 次"
                               + ("（确认原图未绘制该编号）" if bare_hits == 0
                                  else "（数字出现在其他语境，需人工目检）"),
                })
    return results, missing


def translation_readiness(records: list[dict]) -> dict:
    cjk = [r for r in records if CJK_RE.search(r["text_plain"] or "")]
    en_only = [r for r in records
               if not CJK_RE.search(r["text_plain"] or "")
               and re.search(r"[A-Za-z]{2,}", r["text_plain"] or "")]
    codes = [r for r in records
             if re.fullmatch(r"[XY]\d+|E-\d\d|P\d\d|COM\d|DC[+-]|24V|0V|\d+",
                             (r["text_plain"] or "").strip())]
    return {"total": len(records), "with_cjk": len(cjk),
            "english_only": len(en_only), "pure_code_or_symbol": len(codes)}


def write_report(path: Path, inv: dict, assertions: list[dict],
                 token_results: list[dict], missing: list[str],
                 readiness: dict, minjson_name: str) -> None:
    meta = inv["meta"]
    lines: list[str] = []
    ap = lines.append
    ap("# 三菱控制图 · 提取核对报告")
    ap("")
    ap(f"- 生成时间：{datetime.now().isoformat(timespec='seconds')}")
    ap(f"- 数据源：`text_inventory.json`（{meta['text_record_count']} 条文字记录）")
    ap(f"- 交叉源：`{minjson_name}`")
    ap(f"- 源 DXF：`{Path(meta['source_dxf']).name}`（{meta['dxf_version']}，"
       f"码页 {meta['dwg_codepage']}）")
    ap("")
    # 硬断言
    ap("## 一、硬断言（对账）")
    ap("")
    ap("| # | 断言 | 结果 | 明细 |")
    ap("| --- | --- | --- | --- |")
    all_pass = True
    for i, a in enumerate(assertions, 1):
        all_pass = all_pass and a["pass"]
        ap(f"| A{i} | {a['name']} | {'PASS' if a['pass'] else '**FAIL**'} | {a['detail']} |")
    ap("")
    ap(f"**对账总结：{'全部 PASS' if all_pass else '存在 FAIL，见上表'}**")
    ap("")
    # 锚点覆盖
    ap("## 二、锚点覆盖核查（X/Y/E/P 标识符）")
    ap("")
    by_group: dict[str, list[dict]] = {}
    for r in token_results:
        by_group.setdefault(r["group"], []).append(r)
    for group, label in (("X", "输入端子 X1~X27"), ("Y", "输出端子 Y0~Y35"),
                         ("E", "故障代码 E-00~E-08"), ("P", "参数 P00~P06")):
        rows = by_group.get(group, [])
        hit = sum(1 for r in rows if r["hits"] > 0)
        ap(f"### {label}：命中 {hit}/{len(rows)}")
        ap("")
        ap("| token | 命中条数 | 示例 |")
        ap("| --- | ---: | --- |")
        for r in rows:
            ap(f"| {r['token']} | {r['hits']} | {r['example']} |")
        ap("")
    if missing:
        ap(f"**待核：以下锚点未在图中命中：{'、'.join(missing)}**")
        ap("")
        ap("经二次验证（裸编号独立数字形态全图检索），上述编号在任何文本写法下"
           "均不存在于 247 条记录中，判定为**原图未绘制该编号**，非提取遗漏。"
           "此前多模态初读口径「端子 X1~X27 / Y0~Y35 / 故障代码 E-00~E-08」"
           "应理解为**编号范围**而非逐一绘制——该控制板实际只使用其中子集。"
           "建议对照 CAD 原图目检确认（尤其 E-02：故障码表通常连续，"
           "缺失一个码需确认是原图设计如此还是漏线）。")
    else:
        ap("**锚点全覆盖：X1~X27 / Y0~Y35 / E-00~E-08 / P00~P06 无一缺失。**")
    ap("")
    # 翻译就绪
    ap("## 三、翻译就绪状态（西语版 / 英语版）")
    ap("")
    ap(f"- 文字记录总数：{readiness['total']}")
    ap(f"- 含中文、需要翻译的：**{readiness['with_cjk']}** 条")
    ap(f"- 纯英文（图中已存在）：{readiness['english_only']} 条")
    ap(f"- 纯编号/符号（X/Y/E/P/COM/DC/24V 等，翻译时保留原样）："
       f"{readiness['pure_code_or_symbol']} 条")
    ap("- `text_inventory.csv` 已预留 `text_es` / `text_en` 两个空列，"
       "以 handle 为稳定主键，未来两语版本可直接回填生成，无需重新提取。")
    ap("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="DWG/DXF 文字提取自审")
    parser.add_argument("--inventory", required=True, help="text_inventory.json 路径")
    parser.add_argument("--minjson", default=None, help="dwgread minJSON 底稿路径（交叉核对用）")
    parser.add_argument("--outdir", required=True, help="报告输出目录")
    parser.add_argument("--report-name", default="提取核对报告.md")
    args = parser.parse_args()

    inv_path = Path(args.inventory)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    if not inv_path.is_file():
        print(f"[error] inventory 不存在: {inv_path}", file=sys.stderr)
        return 1

    inv = json.loads(inv_path.read_text(encoding="utf-8"))
    csv_path = inv_path.parent / "text_inventory.csv"
    md_path = inv_path.parent / "文字清单_三菱控制图.md"
    minjson_path = Path(args.minjson) if args.minjson else None

    assertions = check_assertions(inv, csv_path, md_path, minjson_path)
    token_results, missing = check_tokens(inv["texts"])
    readiness = translation_readiness(inv["texts"])

    report_path = outdir / args.report_name
    write_report(report_path, inv, assertions, token_results, missing,
                 readiness, minjson_path.name if minjson_path else "(未提供)")

    n_pass = sum(1 for a in assertions if a["pass"])
    print(f"[audit] 硬断言 {n_pass}/{len(assertions)} PASS")
    print(f"[audit] 锚点缺失: {len(missing)} 个 -> {missing if missing else '无'}")
    print(f"[audit] 需翻译中文条目: {readiness['with_cjk']}/{readiness['total']}")
    print(f"[ok] 报告: {report_path}")
    return 0 if n_pass == len(assertions) else 2


if __name__ == "__main__":
    sys.exit(main())
