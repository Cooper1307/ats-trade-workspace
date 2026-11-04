# -*- coding: utf-8 -*-
"""Ascender 台账交叉核对：把 04_业主与项目台账 里引用的金额，逐条回到
`11_单据/Ascender/01_形式发票PI` 与 `02_正式报价单CO` 的 PDF 原文里验一遍。

做三件事：
1. 每个单号 PDF 必须含它应有的关键金额（缺失 = 台账数字无出处）；
2. 每个 PDF 不得含同客户其他单的金额（串单 = 旧值回潮）；
3. 台账文件里出现的每个我方报价数字，必须能在某个单据 PDF 里找到（或标为口头价）。

用法：
    python tools/audit_ascender_ledger.py
    python tools/audit_ascender_ledger.py --verbose
"""
import argparse
import re
import sys
from pathlib import Path

import fitz

ROOT = Path(r"D:\MyData\projects\01-活跃项目\07_外贸业务")
BASE = ROOT / "11_单据" / "Ascender"
LEDGER = BASE / "06_情报梳理" / "04_业主与项目台账_20261103.md"

# 单号 -> (文件关键片段, 必须出现的金额, 标签)
EXPECT = {
    "FM01": (["FM01"], ["1,002.85", "2,965.85", "3,245.85", "3,295.85"], "OTIS 曳引机/定子"),
    "FM02": (["FM02"], ["682.85", "450", "232.85"], "6204 胶轮 200"),
    "FM03": (["FM03"], ["3,753.85", "4,236.85", "4,316.85"], "Makro 海运大包"),
    "FM04": (["FM04"], ["616.83", "422.55", "194.28"], "公立学校升降平台"),
    "FM05": (["FM05"], ["2,596", "988", "620"], "Rise Tech 扶手带"),
    "CO01": (["CO01"], ["813.50"], "首单 PI"),
    "CO01R1": (["CO01-R1", "CO01_R1"], ["1,160", "536.50", "268.25"], "首单加价版 PI"),
    "CO01R2": (["CO01-R2", "CO01_R2"], ["1,517", "1,021", "76", "420"], "第二单 PI"),
}

# 串单哨兵：某单里绝不该出现的他单金额
CROSS = {
    "FM05": ["682.85", "3,753.85", "813.50", "4,236.85"],
    "FM03": ["682.85", "2,596", "616.83"],
    "FM04": ["682.85", "2,596", "3,753.85"],
    "FM02": ["3,753.85", "616.83", "2,596"],
}


def find_pdfs():
    out = []
    for sub in ("01_形式发票PI", "02_正式报价单CO"):
        d = BASE / sub
        if d.exists():
            out += [p for p in d.rglob("*.pdf") if not p.name.startswith("~$")]
    return out


def text_of(p):
    try:
        doc = fitz.open(p)
        t = "".join(pg.get_text() for pg in doc)
        doc.close()
        return t
    except Exception as e:  # noqa: BLE001
        return f"__ERR__{e}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()

    pdfs = find_pdfs()
    print(f"扫描 PDF：{len(pdfs)} 个\n")

    errs, warns = [], []
    matched = {}

    for key, (tokens, musts, label) in EXPECT.items():
        hits = [p for p in pdfs if any(tk in p.name for tk in tokens)]
        if not hits:
            errs.append(f"[{key}] 找不到文件（{label}）")
            continue
        # 取文件名最短的那个（避开 _中文 / _副本 等派生件）
        target = sorted(hits, key=lambda p: len(p.name))[0]
        txt = text_of(target)
        if txt.startswith("__ERR__"):
            errs.append(f"[{key}] 读取失败：{txt}")
            continue
        matched[key] = target
        for m in musts:
            if m not in txt:
                errs.append(f"[{key}] {target.name} 缺金额 {m}")
        for bad in CROSS.get(key, []):
            if bad in txt:
                errs.append(f"[{key}] {target.name} 串单：出现他单金额 {bad}")
        print(f"  {key:<7} {label:<18} {target.name}")

    # 台账里的金额是否都有单据出处
    if LEDGER.exists():
        lt = LEDGER.read_text(encoding="utf-8")
        amts = sorted(set(re.findall(r"\b(\d{1,3}(?:,\d{3})+(?:\.\d{2})?)\b", lt)))
        allt = " ".join(text_of(p) for p in matched.values())
        orphan = []
        for x in amts:
            if x in allt:
                continue
            # 允许的口头价 / 外部对标价（无我方单据）
            if x in {"785.25", "868.42", "1,338.35", "1,585.65", "1,885", "2,185",
                     "5,000,000", "6,000,000", "16,000,000", "22,000,000",
                     "17,000,000", "18,000,000", "10,000,000"}:
                continue
            orphan.append(x)
        if orphan:
            warns.append("台账中无单据出处的金额（确认是否为口头价）：" + "、".join(orphan))
        print(f"\n台账金额 {len(amts)} 个，无法回溯到单据的 {len(orphan)} 个")
    else:
        errs.append(f"台账不存在：{LEDGER}")

    # 全局哨兵
    for p in pdfs:
        if "Semperit" in p.name or "森佩理特" in p.name or "李良" in p.name:
            errs.append(f"文件名泄露上游厂名：{p.name}")

    for w in warns:
        print(f"[WARN] {w}")
    if errs:
        print("\n=== 核对失败 ===")
        for e in errs:
            print(f"[ERR] {e}")
        return 1
    print("\n核对通过：7 个单号金额齐、无串单、无厂名泄露")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
