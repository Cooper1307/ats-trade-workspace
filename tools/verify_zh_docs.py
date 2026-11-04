#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""中文对照版验收：页数 / 金额逐字一致 / 无供应商厂名 / 有灰字戳 / 无整行英文残留。

用法：python tools/verify_zh_docs.py
"""
import pathlib
import re
import sys

import fitz

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = pathlib.Path(__file__).resolve().parents[1]
DEAL = ROOT / "11_单据" / "DS_CarWash"
ZH = DEAL / "05_原始素材" / "中文图纸"

PAIRS = [
    (DEAL / "05_原始素材" / "16WHL001_CARRIAGE_DRIVE_WHEEL_原图_2sheets.pdf",
     ZH / "16WHL001_中文图纸_20261102.pdf"),
    (DEAL / "04_对外交付" / "ATS-DW100-280_Carriage_Drive_Wheel_Specification.pdf",
     ZH / "ATS-DW100-280_Carriage_Drive_Wheel_Specification_中文.pdf"),
    (DEAL / "04_对外交付" / "ATS_Formal_Quote_Drive_Wheel_DS.pdf",
     ZH / "ATS_Formal_Quote_Drive_Wheel_DS_中文.pdf"),
    (DEAL / "04_对外交付" / "ATS_PI_20261019_DS01.pdf",
     ZH / "ATS_PI_20261019_DS01_中文.pdf"),
]

BANNED = ["博盛", "PEPSEN", "胡睿强", "BOSHENG"]
STAMP = "内部中文对照版"
AMT = re.compile(r"\$[\d,]+\.\d{2}")
NUM = re.compile(r"\d+(?:[.,]\d+)?")
# 允许整行保持英文的：联系方式 / 银行 / 型号图号 / 签名栏
ALLOW = re.compile(
    r"^[\s\W]*$|ATS INTERNATIONAL|D&S CAR WASH|D&S Car Wash|^Room 2|^Xinghe|^China$|^Jerry|"
    r"^4200 Brandi|^www\.|^cooper\.|^jcanfield|^_____|^Shujun|^CHINA MERCHANTS|"
    r"^\d|^[A-Z]{1,2}$|SPECIFICATION|DRAWING|CARRIAGE|DRIVE|WHEEL|REV$|^SHEET|^SCALE",
    re.I,
)

fail = []
for src, zh in PAIRS:
    if not zh.exists():
        fail.append(f"缺文件：{zh.name}")
        continue
    ds, dz = fitz.open(str(src)), fitz.open(str(zh))
    ts = "\n".join(p.get_text() for p in ds)
    tz = "\n".join(p.get_text() for p in dz)
    tag = zh.name

    if ds.page_count != dz.page_count:
        fail.append(f"{tag} 页数不一致 {ds.page_count}->{dz.page_count}")

    miss = sorted(set(AMT.findall(ts)) - set(AMT.findall(tz)))
    if miss:
        fail.append(f"{tag} 金额丢失：{miss}")

    for b in BANNED:
        if b.lower() in tz.lower():
            fail.append(f"{tag} 出现供应商字样：{b}")

    if STAMP not in tz:
        fail.append(f"{tag} 缺灰字戳")

    zh_chars = len(re.findall(r"[\u4e00-\u9fff]", tz))
    if zh_chars < 30:
        fail.append(f"{tag} 中文字符仅 {zh_chars}，可能没替换")

    # 整行英文残留（逐行筛，排除白名单）
    residue = []
    for line in tz.splitlines():
        s = line.strip()
        if len(s) < 8 or not re.search(r"[A-Za-z]{4}", s):
            continue
        if len(re.findall(r"[\u4e00-\u9fff]", s)) >= 2:
            continue
        if ALLOW.search(s):
            continue
        residue.append(s[:70])
    print(f"{tag}: 页 {dz.page_count}｜中文 {zh_chars} 字｜金额 {len(set(AMT.findall(tz)))} 个｜"
          f"疑残留 {len(residue)} 行")
    for r in residue[:12]:
        print("   · " + r)
    ds.close()
    dz.close()

print()
if fail:
    print("FAIL")
    for f in fail:
        print("  ✗ " + f)
    sys.exit(1)
print("PASS 全项通过")
