# -*- coding: utf-8 -*-
"""safe_commands.json 正规维护入口（替代已缺失的 scctl.py）。

为什么需要它：`.codebuddy/safe_commands.json` 的 `_comment` 与 W-027 原先指向
`.codebuddy/skills/safe-command-guard/scripts/scctl.py`，但该脚本与技能均已不存在，
导致改白名单只能手改 JSON（易破坏结构、无备份、无校验）。本工具补上这条路。

硬约束：
  - 只操作 allow 层 `rules`；**绝不改 `redlines`**（硬红线层不参与白名单覆盖）。
  - 写前自动备份到 `.codebuddy/audit/`，写后 `json.load` 复验 + 结构与唯一性校验。
  - 不使用 `shutil.rmtree`（红线 RD-004）。

用法：
  python -X utf8 tools/safe_cmd_ctl.py --list
  python -X utf8 tools/safe_cmd_ctl.py --check
  python -X utf8 tools/safe_cmd_ctl.py --add --id W-033 --match exact --cmd "git rev-parse --show-toplevel" --note "仓库根，只读"
  python -X utf8 tools/safe_cmd_ctl.py --add --id W-034 --match prefix --cmd "git grep *" --note "全仓检索，只读"
"""
import argparse
import json
import os
import re
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, ".codebuddy", "safe_commands.json")
BAK_DIR = os.path.join(ROOT, ".codebuddy", "audit")

# 明显会改变工作区状态的动词：出现即拒绝加入 allow 层
WRITE_HINTS = re.compile(
    r"(^|\s)(rm|del|erase|mv|move|cp|copy|mkdir|rmdir|touch|"
    r"git\s+(add|commit|push|reset|checkout|switch|restore|clean|merge|rebase|tag|stash)|"
    r"set-content|add-content|out-file|new-item|remove-item|rename-item|move-item|copy-item|"
    r"sed\s+-i|tee|>|>>)",
    re.I,
)


def load():
    with open(CFG, encoding="utf-8") as fh:
        return json.load(fh)


def backup():
    os.makedirs(BAK_DIR, exist_ok=True)
    # 微秒级时间戳：避免同一秒内多次追加时备份互相覆盖
    dst = os.path.join(BAK_DIR, "safe_commands.bak-" +
                       time.strftime("%Y%m%d_%H%M%S") + f"_{int(time.time() * 1e6) % 1000000:06d}.json")
    shutil.copy2(CFG, dst)  # 复制而非移动/删除
    return dst


def validate(d):
    errs = []
    if not isinstance(d.get("rules"), list):
        errs.append("rules 不是 list")
    if not isinstance(d.get("redlines"), list):
        errs.append("redlines 不是 list")
    ids, cmds = [], []
    for i, r in enumerate(d.get("rules", [])):
        if not isinstance(r, dict):
            errs.append(f"rules[{i}] 不是对象"); continue
        for k in ("id", "match", "cmd"):
            if k not in r:
                errs.append(f"rules[{i}] 缺字段 {k}")
        if r.get("match") not in ("exact", "prefix"):
            errs.append(f"rules[{i}] match 非法：{r.get('match')}")
        ids.append(r.get("id")); cmds.append(r.get("cmd"))
    dup_id = {x for x in ids if ids.count(x) > 1}
    dup_cmd = {x for x in cmds if cmds.count(x) > 1}
    if dup_id:
        errs.append(f"id 重复：{sorted(dup_id)}")
    if dup_cmd:
        errs.append(f"cmd 重复：{sorted(dup_cmd)}")
    return errs


def dangling_scripts(d):
    """检出 cmd 里指向不存在脚本的白名单条目（如已删除的 scctl.py）。"""
    out = []
    for r in d.get("rules", []):
        cmd = str(r.get("cmd", ""))
        for m in re.finditer(r"([\w./\\\-]+\.py)\b", cmd):
            rel = m.group(1).replace("\\", "/")
            if rel.startswith("./"):
                rel = rel[2:]
            full = os.path.join(ROOT, rel.replace("/", os.sep))
            if not os.path.isfile(full):
                out.append((r.get("id"), rel))
    return out


def main():
    ap = argparse.ArgumentParser(description="safe_commands.json 维护（allow 层）")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--add", action="store_true")
    ap.add_argument("--repoint", action="store_true", help="修改既有条目的 cmd（用于修复悬挂脚本引用）")
    ap.add_argument("--id")
    ap.add_argument("--match", choices=["exact", "prefix"])
    ap.add_argument("--cmd")
    ap.add_argument("--note", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not os.path.isfile(CFG):
        print(f"[FATAL] 不存在：{CFG}"); return 2

    d = load()

    if args.list:
        print(f"redlines（硬红线，{len(d.get('redlines', []))} 条，只读展示）")
        for r in d.get("redlines", []):
            print(f"  {r.get('id'):8} {r.get('pattern')[:70]}")
        print(f"\nrules（allow 层，{len(d.get('rules', []))} 条）")
        for r in d.get("rules", []):
            print(f"  {r.get('id'):8} {r.get('match'):6} {r.get('cmd')}")
        return 0

    if args.check:
        errs = validate(d)
        dang = dangling_scripts(d)
        print("检查「哪些命令不用每次点确认」这份清单：\n")
        print(f"  格式对不对：{'没问题' if not errs else '有问题'}")
        for e in errs[:8]:
            print(f"      · {e}")
        print(f"  有没有指向不存在的脚本：{'没有' if not dang else str(len(dang)) + ' 处'}")
        for i, p in dang:
            print(f"      · {i} 指向 {p}，但这个文件已经没了")
        print(f"  清单条数：不用确认的 {len(d.get('rules', []))} 条，"
              f"无论如何都拦住的 {len(d.get('redlines', []))} 条")
        ok = not errs and not dang
        if ok:
            print("\n这份清单没问题。")
        else:
            print("\n这份清单有地方不对。改法：用 --add 加一条、--repoint 改一条的指向；"
                  "改之前会自动备份。")
        return 0 if ok else 1

    if args.add:
        if not (args.id and args.match and args.cmd):
            print("[FATAL] --add 需要 --id --match --cmd"); return 2
        if WRITE_HINTS.search(args.cmd):
            print(f"[REFUSE] 该命令疑似会改变工作区状态，不得加入 allow 层：{args.cmd}")
            return 3
        if any(r.get("id") == args.id for r in d.get("rules", [])):
            print(f"[REFUSE] id 已存在：{args.id}"); return 4
        if any(str(r.get("cmd")) == args.cmd for r in d.get("rules", [])):
            print(f"[SKIP] cmd 已存在：{args.cmd}"); return 0
        entry = {"id": args.id, "match": args.match, "cmd": args.cmd,
                 "note": args.note or "只读", "added": time.strftime("%Y-%m-%d"), "enabled": True}
        d["rules"].append(entry)
        errs = validate(d)
        if errs:
            print("[FATAL] 追加后校验失败，未写入：")
            for e in errs:
                print("  - " + e)
            return 5
        if args.dry_run:
            print("[dry-run] 将追加：" + json.dumps(entry, ensure_ascii=False))
            return 0
        bak = backup()
        with open(CFG, "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        json.load(open(CFG, encoding="utf-8"))  # 复验可解析
        print(f"[OK] 追加 {args.id}；备份 {os.path.relpath(bak, ROOT)}；rules 现 {len(d['rules'])} 条")
        return 0

    if args.repoint:
        if not (args.id and args.cmd):
            print("[FATAL] --repoint 需要 --id --cmd"); return 2
        if WRITE_HINTS.search(args.cmd):
            print(f"[REFUSE] 目标命令疑似会改变工作区状态：{args.cmd}"); return 3
        hit = [r for r in d.get("rules", []) if r.get("id") == args.id]
        if not hit:
            print(f"[FATAL] 未找到 id：{args.id}"); return 4
        old = hit[0].get("cmd")
        hit[0]["cmd"] = args.cmd
        if args.match:
            hit[0]["match"] = args.match
        if args.note:
            hit[0]["note"] = args.note
        errs = validate(d)
        if errs:
            print("[FATAL] 修改后校验失败，未写入：")
            for e in errs:
                print("  - " + e)
            return 5
        if args.dry_run:
            print(f"[dry-run] {args.id}: {old}  ->  {args.cmd}")
            return 0
        bak = backup()
        with open(CFG, "w", encoding="utf-8") as fh:
            json.dump(d, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        json.load(open(CFG, encoding="utf-8"))
        print(f"[OK] {args.id} 已改指向；备份 {os.path.relpath(bak, ROOT)}")
        return 0

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
