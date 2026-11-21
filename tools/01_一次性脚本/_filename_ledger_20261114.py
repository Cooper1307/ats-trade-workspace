# -*- coding: utf-8 -*-
"""只读：生成 151 件 BAD 文件名的全量台账（只报不改）。

数据来源全部实测：
  · 四屋 BAD 清单 = 修好的 audit_filenames.py dry-run 输出
  · 引用数 = who_mentions.scan() 批量查询
  · 禁改判定 = 路径前缀 + 引用数 + 磁盘状态
输出：04_审核记录/01_体检/清单_文件名体检_20261114.csv
"""

import csv
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from who_mentions import scan

AUDIT = os.path.join(ROOT, ".codebuddy", "skills", "asset-filename-guard",
                     "scripts", "audit_filenames.py")
OUT = os.path.join(ROOT, "04_审核记录", "01_体检",
                   "清单_文件名体检_20261114.csv")
ROOMS = ["00_Inbox", "05_归档", "deliveries", "11_单据"]

# 禁改判定：按顺序命中即停。理由写进台账，不臆测。
FORBID = (
    ("01_原始素材/", "冻结只读区，规则禁止改名"),
    ("00_Inbox/2026年10月28日商品优化/", "并发会话在写，避开"),
    ("00_Inbox/客户档案/", "并发会话在写，避开"),
    ("00_Inbox/20261109_SWE120", "并发会话在写，避开"),
    ("00_Inbox/whatsapp聊天记录/", "红线区，禁动"),
    ("00_Inbox/焊象", "红线区，禁动"),
    ("00_Inbox/_网页AI交付包", "红线区，禁动"),
    ("05_归档/", "归档箱存量，只进不改"),
    ("11_单据/", "单证/客户资料，改名需授权"),
    ("deliveries/", "脚本产物（UUID 名），默认不动"),
    ("00_Inbox/diego/", "活跃客户素材线，避免打断在谈项目"),
    ("00_Inbox/Fabian_Mercado资料", "同一客户两版，历史按证据取消合并"),
    ("00_Inbox/GoogleAIStudio", "并发会话导出批次，等收工"),
    ("设计文件/", "并发会话正在改名分组，避开"),
    ("06_Prompt/", "并发会话正在改名分组，避开"),
)


def collect(room):
    """跑 dry-run，解析 [特征] 原名 -> 提案名 + 下一行绝对路径。"""
    p = subprocess.run([sys.executable, "-X", "utf8", AUDIT,
                        "--root", os.path.join(ROOT, room)],
                       cwd=ROOT, capture_output=True, text=True)
    lines = (p.stdout or "").splitlines()
    rows, i = [], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("  [") and "  ->  " in line and "]" in line:
            feat = line[3:line.index("]")]
            rest = line[line.index("]") + 2:]
            old, _, prop = rest.partition("  ->  ")
            path = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if path and os.path.isabs(path):
                rows.append({"path": path, "old": old.strip(),
                             "proposal": prop.strip(), "feature": feat,
                             "room": room})
            i += 2
        else:
            i += 1
    return rows


def forbid_reason(rel):
    for prefix, why in FORBID:
        if rel.startswith(prefix):
            return why
    return ""


def is_example_ref(line):
    """技能文档里拿坏名当示例列在表格中，不是真的引用了那个文件。

    实测证据：`.codebuddy/skills/asset-filename-guard/SKILL.md` L74
    `| 阿里云/淘宝哈希 | O1CN01L5...webp … |`，是规则说明里的样本。
    """
    src = line.split(":", 1)[0].replace("\\", "/")
    body = line.split(":", 2)[-1] if line.count(":") >= 2 else ""
    return ("/skills/" in src and src.endswith("SKILL.md")
            and body.strip().startswith("|") and "`" in body)


def main():
    all_rows = []
    for room in ROOMS:
        got = collect(room)
        print("  %-14s BAD %3d 件" % (room, len(got)))
        all_rows.extend(got)

    # 一次批量查引用（复用 who_mentions.scan，不起 151 个子进程）
    names = sorted({r["old"] for r in all_rows})
    print("  查引用：%d 个不同文件名…" % len(names))
    try:
        refs = scan(names)
    except Exception as e:
        print("  引用查询失败：%s（台账引用列留空，不用猜）" % e)
        refs = {}

    out_rows = []
    for i, r in enumerate(all_rows, 1):
        rel = os.path.relpath(r["path"], ROOT).replace("\\", "/")
        d = refs.get(r["old"], {})
        groups = d.get("groups", {})
        # 过滤掉技能文档里把坏名当示例列出的行（不是真引用）
        active = [x for x in (list(groups.get("active", []))
                              + list(groups.get("ok", [])))
                  if not is_example_ref(x)]
        n_ref = len(active)
        srcs = "; ".join(x.split(":", 1)[0].replace("\\", "/")
                         for x in active[:3])
        why = forbid_reason(rel)
        try:
            size_kb = round(os.path.getsize(r["path"]) / 1024, 1)
        except OSError:
            size_kb = -1

        target = os.path.join(os.path.dirname(r["path"]), r["proposal"])
        if why:
            verdict = "只登记不改"
        elif n_ref:
            why = "有 %d 处现役引用" % n_ref
            verdict = "只登记不改"
        elif size_kb == 0:
            why = "0 字节空壳"
            verdict = "只登记不改"
        elif os.path.exists(target):
            why = "目标名已存在"
            verdict = "只登记不改"
        else:
            verdict = "可改名"

        out_rows.append({
            "序号": i, "屋子": r["room"], "相对路径": rel,
            "原文件名": r["old"], "命中特征": r["feature"],
            "提案名": r["proposal"], "大小KB": size_kb,
            "现役引用数": n_ref, "引用方示例": srcs,
            "禁改/阻断原因": why, "处置结论": verdict,
        })

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out_rows[0]))
        w.writeheader()
        w.writerows(out_rows)

    from collections import Counter
    c = Counter(x["处置结论"] for x in out_rows)
    rc = Counter(x["禁改/阻断原因"] for x in out_rows if x["禁改/阻断原因"])
    print("\n台账共 %d 件 → %s" % (len(out_rows), os.path.relpath(OUT, ROOT)))
    print("  可改名 %d / 只登记不改 %d" % (c.get("可改名", 0), c.get("只登记不改", 0)))
    print("\n阻断原因分布：")
    for k, v in rc.most_common(10):
        print("  %3d  %s" % (v, k))
    print("\n可改名清单：")
    for x in out_rows:
        if x["处置结论"] == "可改名":
            print("  " + x["相对路径"] + "  ->  " + x["提案名"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
