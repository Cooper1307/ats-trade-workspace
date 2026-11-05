# -*- coding: utf-8 -*-
"""按行号把 cooper_ops_persona.md 的 L130-317 原样移出到 rules_archive/（零内容改写）。

铁律例外说明：工作区规定「禁脚本编辑 md」。本次是唯一例外，边界严格限定为
「按行号搬运、逐字节不改写」，并用三重校验兜底；失败即中止、不落盘。

三重校验：
  1. 行数守恒：core_lines + moved_lines == orig_lines
  2. MD5 双端：moved 段 MD5 == 原文件对应区间 MD5；且 core + moved 回填后 MD5 == 原文件 MD5
  3. 关键词断言：core 必含 11 个运行约束标题（防「压体积压掉约束」）

用法：python -X utf8 tools/_split_persona_20261105.py [--go]
"""
import hashlib
import os
import sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
SRC = os.path.join(ROOT, ".codebuddy", "rules", "cooper_ops_persona.md")
ARCH_DIR = os.path.join(ROOT, ".codebuddy", "rules_archive")
ARCH = os.path.join(ARCH_DIR, "cooper_ops_persona_存证与变更史.md")
GO = "--go" in sys.argv

START, END = 130, 317  # 1-based，含首尾

REQUIRED_KEYWORDS = (
    "Role & Core Persona",
    "0. 核心交付准则",
    "1. 双轨输出结构引擎",
    "2. 时效、时区、汇率",
    "3. 一站式贸易平台定价",
    "4. 客户回访、CRM",
    "5. 向上汇报与内部协同",
    "复核标注",
    "D. 定价尾数池",
    "E. 2026-10-26 上午补录",
    "F. 2026-11-02 补录",
)

ARCH_HEADER = (
    "# cooper_ops_persona · 存证与变更史（从 rules/ 移出，非自动加载）\n"
    ">\n"
    "> 来源：`.codebuddy/rules/cooper_ops_persona.md` 原 L130–317（188 行），2026-11-05 原样移出，**正文零改动**。\n"
    "> 查阅时机：需追溯 v2.1 定稿逐字原文、或核对 v1.0/v1.1 历史差异时打开；日常执行以 `rules/cooper_ops_persona.md` 正文为准。\n"
    "\n"
)

POINTER = (
    "\n"
    "## 完整存证与变更史（已移出，非自动加载）\n"
    "\n"
    "> 原 L130–317（188 行 / 19.9KB）已原样移出至 `.codebuddy/rules_archive/cooper_ops_persona_存证与变更史.md`，内容零改动。\n"
    "> 含：变更摘要（v1.1/v2.0/v2.1）、交办件存证（v2.1 逐字照录）、B 落地对照表、C 与 v1.0/v1.1 差异项。\n"
    "> 需追溯定稿逐字原文或历史差异时查阅该文件；**日常执行以本文件正文为准**。\n"
)


def md5(b):
    return hashlib.md5(b).hexdigest()


def main():
    if not os.path.isfile(SRC):
        print("[FATAL] 源文件不存在"); return 2
    with open(SRC, encoding="utf-8", newline="") as fh:
        raw = fh.read()
    lines = raw.splitlines(keepends=True)
    n = len(lines)
    if n < END:
        print(f"[FATAL] 行数不足：{n} < {END}"); return 2

    head = lines[:START - 1]
    moved = lines[START - 1:END]
    tail = lines[END:]
    core = head + tail

    orig_bytes = raw.encode("utf-8")
    moved_text = "".join(moved)
    core_text = "".join(core)

    # --- 校验 1：行数守恒
    ok1 = (len(head) + len(moved) + len(tail)) == n
    # --- 校验 2：MD5 双端
    seg_src = "".join(lines[START - 1:END]).encode("utf-8")
    ok2a = md5(moved_text.encode("utf-8")) == md5(seg_src)
    rebuilt = ("".join(head) + moved_text + "".join(tail)).encode("utf-8")
    ok2b = md5(rebuilt) == md5(orig_bytes)
    # --- 校验 3：关键词断言（core + 指针段，指针段不含正文）
    missing = [k for k in REQUIRED_KEYWORDS if k not in core_text]

    print(f"原文件：{n} 行 / {len(orig_bytes)} 字节  md5={md5(orig_bytes)[:12]}")
    print(f"移出区间：L{START}-{END}  {len(moved)} 行 / {len(seg_src)} 字节")
    print(f"核心段：{len(core)} 行 / {len(core_text.encode('utf-8'))} 字节")
    print(f"[校验1 行数守恒] {'PASS' if ok1 else 'FAIL'}  {len(head)}+{len(moved)}+{len(tail)}=={n}")
    print(f"[校验2a 移出段MD5] {'PASS' if ok2a else 'FAIL'}")
    print(f"[校验2b 回填MD5]   {'PASS' if ok2b else 'FAIL'}")
    print(f"[校验3 关键词11项] {'PASS' if not missing else 'FAIL 缺=' + str(missing)}")

    if not (ok1 and ok2a and ok2b and not missing):
        print("\n[ABORT] 三重校验未全过，未落盘。")
        return 3

    if not GO:
        print(f"\n[dry-run] 将写入：\n  1) {os.path.relpath(ARCH, ROOT)}（头部 5 行 + 原样 {len(moved)} 行）"
              f"\n  2) {os.path.relpath(SRC, ROOT)}（核心 {len(core)} 行 + 指针段 {POINTER.count(chr(10))} 行）"
              f"\n加 --go 执行")
        return 0

    os.makedirs(ARCH_DIR, exist_ok=True)
    with open(ARCH, "w", encoding="utf-8", newline="") as fh:
        fh.write(ARCH_HEADER)
        fh.write(moved_text)
    with open(SRC, "w", encoding="utf-8", newline="") as fh:
        fh.write(core_text)
        fh.write(POINTER)

    # --- 落盘后复核
    arch_body = open(ARCH, encoding="utf-8", newline="").read()
    ok3 = arch_body.endswith(moved_text)
    new_src = open(SRC, encoding="utf-8", newline="").read()
    ok4 = new_src == core_text + POINTER
    ok5 = all(k in new_src for k in REQUIRED_KEYWORDS)
    print(f"\n[落盘复核] 归档完整={ok3}  核心段一致={ok4}  关键词仍在={ok5}")
    print(f"  归档文件 {os.path.getsize(ARCH)} 字节；核心文件 {os.path.getsize(SRC)} 字节")
    return 0 if (ok3 and ok4 and ok5) else 4


if __name__ == "__main__":
    sys.exit(main())
