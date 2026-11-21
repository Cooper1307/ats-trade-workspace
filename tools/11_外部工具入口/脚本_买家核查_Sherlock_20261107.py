#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""按用户名核查公开平台上有没有同名账号，结果留痕到 deliveries/。

用法（在工作区根目录跑）：
    python -X utf8 tools/11_外部工具入口/脚本_买家核查_Sherlock_20261107.py 某买家用户名
    python -X utf8 tools/11_外部工具入口/脚本_买家核查_Sherlock_20261107.py 某买家用户名 --site LinkedIn --site GitHub

边界（重要）：
    这里查到的只是「某公开平台上是否存在这个用户名」，不等于身份确认。
    对外单证里的买家姓名、头衔、邮箱、电话，只认买家平台档案或买家本人原话，
    本脚本的结果不得写进 PI / 合同 / 发票等对外文件。
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SHERLOCK_EXE = Path(r"D:\MyData\installations\sherlock\.venv\Scripts\sherlock.exe")
WORKSPACE = Path(__file__).resolve().parents[2]
DELIVERIES = WORKSPACE / "deliveries"
LEDGER = DELIVERIES / "sherlock_核查台账.csv"

# 默认只查这几个，避免一次向 482 个站点发请求。
# 需要换范围就用 --site 重复指定；--site 一给，默认清单整体作废。
DEFAULT_SITES = [
    "LinkedIn",
    "GitHub",
    "Twitter",
    "Instagram",
    "Reddit",
    "Pinterest",
    "YouTube",
    "Medium",
]

LEDGER_FIELDS = [
    "时间", "用户名", "站点范围", "找到数", "未查成数", "结果文件", "台账说明",
]

# 终端里的颜色码和超链接转义，留痕前先去掉
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]|\x1b\][^\x07]*(?:\x07|\x1b\\)")
HIT = re.compile(r"^\s*\[\+\]\s*(.+?):\s*(\S+)\s*$")
# [-] 站点: Not Found! 是「确实没这个账号」；其余 [-] 行是没查成
MISS = re.compile(r"^\s*\[-\]\s*(.+?):\s*(.+?)\s*$")


def check_username(value: str) -> str:
    """只放行常见用户名字符，顺手挡掉路径穿越。"""
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", value):
        raise argparse.ArgumentTypeError(
            "用户名只能用字母、数字、点、下划线、连字符，长度 1-64；"
            "别带路径分隔符或空格"
        )
    return value


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Sherlock 买家用户名核查（限定站点 + 自动留痕）"
    )
    p.add_argument("username", type=check_username, help="要核查的用户名")
    p.add_argument(
        "--site",
        action="append",
        dest="sites",
        metavar="站点名",
        help="限定站点，可重复；给了就替代默认清单",
    )
    p.add_argument("--timeout", type=int, default=10, help="单站等待秒数，默认 10")
    p.add_argument(
        "--all-sites",
        action="store_true",
        help="明确要查全部 482 个站点时才加；很慢，且容易被限流",
    )
    return p.parse_args()


def build_command(args: argparse.Namespace) -> list[str]:
    cmd = [
        str(SHERLOCK_EXE),
        args.username,
        "--timeout",
        str(args.timeout),
        "--no-color",
        "--print-all",
        "--print-found",
        "--local",
    ]
    if not args.all_sites:
        for site in (args.sites or DEFAULT_SITES):
            cmd += ["--site", site]
    return cmd


def parse_hits(raw: str) -> tuple[list[dict], list[dict]]:
    """挑出 [+] 命中行；把非 Not Found 的 [-] 行单独记为「未查成」。"""
    hits: list[dict] = []
    failed: list[dict] = []
    for line in ANSI.sub("", raw).splitlines():
        m = HIT.match(line)
        if m:
            hits.append({"站点": m.group(1).strip(), "地址": m.group(2).strip()})
            continue
        m = MISS.match(line)
        if m and not m.group(2).strip().lower().startswith("not found"):
            failed.append({"站点": m.group(1).strip(), "原因": m.group(2).strip()})
    return hits, failed


def append_ledger(row: dict) -> None:
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    is_new = not LEDGER.is_file()
    with LEDGER.open("a", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=LEDGER_FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(row)


def main() -> int:
    args = parse_args()

    if not SHERLOCK_EXE.is_file():
        print(f"找不到 Sherlock：{SHERLOCK_EXE}", file=sys.stderr)
        return 2
    if args.all_sites and args.sites:
        print("--all-sites 和 --site 不能一起用", file=sys.stderr)
        return 2

    sites = [] if args.all_sites else (args.sites or DEFAULT_SITES)
    scope = "全部站点" if args.all_sites else "、".join(sites)
    started = datetime.now()
    stamp = started.strftime("%Y%m%d_%H%M%S")

    out_dir = DELIVERIES / started.strftime("%Y%m%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"sherlock_{args.username}_{stamp}"
    json_path = out_dir / f"{stem}.json"
    log_path = out_dir / f"{stem}.txt"

    cmd = build_command(args)
    print(f"用户名：{args.username}")
    print(f"站点范围：{scope}")
    print(f"结果目录：{out_dir}")
    print("提醒：结果仅供内部核查参考，不得写进对外单证。\n")

    budget = max(180, args.timeout * (len(sites) if sites else 482) * 2)
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=budget,
        )
    except subprocess.TimeoutExpired:
        print("整体超时，已中止。请缩小站点范围或调大 --timeout。", file=sys.stderr)
        return 3

    raw = (proc.stdout or "") + (proc.stderr or "")
    clean = ANSI.sub("", raw).strip()
    hits, failed = parse_hits(raw)

    payload = {
        "时间": started.isoformat(timespec="seconds"),
        "用户名": args.username,
        "站点范围": sites if sites else "全部站点",
        "命令": " ".join(cmd),
        "退出码": proc.returncode,
        "找到数": len(hits),
        "命中": hits,
        "未查成数": len(failed),
        "未查成": failed,
        "读法": "未查成不等于没有这个账号，多为代理/超时/该站用户名格式限制，需重试后再下结论",
        "边界说明": "结果仅供内部核查参考；不得写进 PI / 合同 / 发票等对外单证",
    }
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    log_path.write_text(
        "\n".join(
            [
                f"时间：{payload['时间']}",
                f"用户名：{args.username}",
                f"站点范围：{scope}",
                f"命令：{payload['命令']}",
                f"退出码：{proc.returncode}",
                "",
                clean,
            ]
        ),
        encoding="utf-8",
    )

    append_ledger(
        {
            "时间": payload["时间"],
            "用户名": args.username,
            "站点范围": scope,
            "找到数": str(len(hits)),
            "未查成数": str(len(failed)),
            "结果文件": str(log_path.relative_to(WORKSPACE)),
            "台账说明": "结果仅供内部核查，不得写进对外单证",
        }
    )

    print(clean or "（Sherlock 没有输出内容）")
    print(f"\n找到账号数：{len(hits)}")
    if failed:
        print(f"未查成站点数：{len(failed)}（{'、'.join(x['站点'] for x in failed)}）")
        print("注意：未查成不等于没有这个账号，多为代理或超时，需重试后再下结论。")
    print(f"结果：{json_path}")
    print(f"留痕：{log_path}")
    print(f"台账：{LEDGER}")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
