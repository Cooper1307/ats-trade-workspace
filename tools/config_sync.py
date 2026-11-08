# -*- coding: utf-8 -*-
"""配置双侧一致性：`.codebuddy`（真源） → `.accio`（镜像）的单向同步与漂移检测。

设计原则
--------
1. **单向**：`.codebuddy` 是唯一真源，只向 `.accio` 覆盖，不做双向合并（冲突无法裁决）。
2. **只增改不删**：全程只用 `shutil.copy2` / `copytree`；**禁止任何删除操作**（遵守红线 RD-004）。
3. **专属白名单**：Accio 平台层规则与代理永不覆盖（这些文件在 `.codebuddy` 侧不存在或不应存在）。
4. **备份先行**：每次覆盖前备份到 `.codebuddy/audit/config_sync/`，文件名带微秒时间戳（同秒多次不互相覆盖）。
5. **DEFER 不放行**：方向无法判定的条目（如两侧章节一致、仅正文不同的代理定义）既不算通过也不算失败，
   单独列出并**不阻断** `--check`，但 `--apply` 也不会动它，除非显式 `--force`。

用法
----
    python -X utf8 tools/config_sync.py --check        # 只校验：有可同步漂移返回 1，否则 0
    python -X utf8 tools/config_sync.py                # 干跑：列出将覆盖 / 豁免 / 待裁决
    python -X utf8 tools/config_sync.py --apply        # 覆盖「可同步」条目（DEFER 不动）
    python -X utf8 tools/config_sync.py --apply --force  # 连 DEFER 一起覆盖（需人工确认后使用）
    python -X utf8 tools/config_sync.py --json         # 机读输出
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, ".codebuddy")
DST = os.path.join(ROOT, ".accio")
BAK_DIR = os.path.join(SRC, "audit", "config_sync")

# ---- 专属白名单：永不覆盖、永不删除（相对 .accio 的路径，统一用 / ） ----
PROTECTED = {
    "ACCIO.md",
    "README.md",
    "rules/README.md",
    "rules/accio_deltas.md",
    "agents/README.md",
    "agents/listing-ops-operator.md",
    "todo.md",          # 各平台独立日志
    "CHANGELOG.md",     # 各平台独立日志
}

# ---- 待裁决：两侧结构一致但正文不同，方向未明，需人工比对 ----
DEFER = {
    "agents/trade-reviewer.md": "两侧同 10 章、章节标题一致、仅正文不同；无法从体积/章节判定新旧",
}

# ---- 纳入比对的配置项（相对路径；目录以 "/" 结尾表示按目录集合比对） ----
TARGETS = [
    "skills/",                  # 目录集合
    "rules/cooper_ops_persona.md",
    "rules/project_rules.md",
    "rules/trade-doc_rules.md",
    # 两份占位符归档清单 2026-11-08 移出自动加载目录，改在 rules_archive/ 下比对
    "rules_archive/_占位符清单.md",
    "rules_archive/_填充确认清单.md",
    "CODEBUDDY.md",
    "agents/trade-reviewer.md",
    "hooks/policy.py",
    "hooks/post_cmd.py",
    "hooks/safe_cmd.py",
    "safe_commands.json",
    "implementation.md",
]


def md5(p):
    try:
        with open(p, "rb") as fh:
            return hashlib.md5(fh.read()).hexdigest()
    except OSError:
        return ""


def kb(p):
    try:
        return os.path.getsize(p) / 1024
    except OSError:
        return 0.0


def lines(p):
    try:
        with open(p, encoding="utf-8", errors="ignore") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def backup(rel):
    os.makedirs(BAK_DIR, exist_ok=True)
    src = os.path.join(DST, rel.replace("/", os.sep))
    if not os.path.isfile(src):
        return None
    stem = rel.replace("/", "__")
    dst = os.path.join(BAK_DIR, f"{stem}.bak-{time.strftime('%Y%m%d_%H%M%S')}_"
                                 f"{int(time.time() * 1e6) % 1000000:06d}")
    shutil.copy2(src, dst)
    return dst


def scan():
    """返回 [(rel, state, detail)]，state ∈ SAME / DRIFT / DEFER / MISSING_SRC / DIRDIFF。"""
    rows = []
    for rel in TARGETS:
        if rel.endswith("/"):
            name = rel.rstrip("/")
            s = os.path.join(SRC, name)
            d = os.path.join(DST, name)
            sset = {x for x in os.listdir(s) if os.path.isdir(os.path.join(s, x))} if os.path.isdir(s) else set()
            dset = {x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x))} if os.path.isdir(d) else set()
            only_s, only_d = sorted(sset - dset), sorted(dset - sset)
            if not only_s and not only_d:
                rows.append((name + "/", "SAME", f"{len(sset)} 个目录，集合相等"))
            else:
                detail = f"仅真源 {len(only_s)}（{', '.join(only_s[:3])}…）｜仅镜像 {len(only_d)}（{', '.join(only_d[:3])}…）"
                rows.append((name + "/", "DIRDIFF", detail))
            continue

        s = os.path.join(SRC, rel.replace("/", os.sep))
        d = os.path.join(DST, rel.replace("/", os.sep))
        if not os.path.isfile(s):
            rows.append((rel, "MISSING_SRC", "真源不存在，跳过"))
            continue
        if not os.path.isfile(d):
            rows.append((rel, "DRIFT", "镜像缺失 → 可补齐"))
            continue
        if md5(s) == md5(d):
            rows.append((rel, "SAME", f"{kb(s):.1f}KB"))
            continue
        detail = (f"真源 {kb(s):.1f}KB/{lines(s)}行 ↔ 镜像 {kb(d):.1f}KB/{lines(d)}行")
        if rel in DEFER:
            rows.append((rel, "DEFER", detail + " ｜" + DEFER[rel]))
        else:
            rows.append((rel, "DRIFT", detail))
    return rows


def do_copy(rel):
    """覆盖单个文件（先备份、后复制、再复验）。返回 (ok, msg)。"""
    s = os.path.join(SRC, rel.replace("/", os.sep))
    d = os.path.join(DST, rel.replace("/", os.sep))
    bak = backup(rel)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    try:
        shutil.copy2(s, d)
    except OSError as e:
        return False, f"复制失败 {e}"
    if md5(s) != md5(d):
        return False, f"复验失败（md5 不一致）；备份：{os.path.relpath(bak, ROOT) if bak else '无'}"
    return True, f"已覆盖；备份 {os.path.relpath(bak, ROOT) if bak else '（此前无镜像文件）'}"


def do_copy_dirs(name, only_src):
    ok, msgs = 0, []
    for sub in only_src:
        s = os.path.join(SRC, name, sub)
        d = os.path.join(DST, name, sub)
        if os.path.exists(d):
            msgs.append(f"SKIP {sub}（镜像已存在，不覆盖）")
            continue
        try:
            shutil.copytree(s, d)
            ok += 1
            msgs.append(f"补齐 {sub}")
        except OSError as e:
            msgs.append(f"FAIL {sub}: {e}")
    return ok, msgs


def main():
    ap = argparse.ArgumentParser(description="把 .codebuddy 里的设置对照着补到 .accio（只朝一个方向补）")
    ap.add_argument("--check", action="store_true", help="只看看两边有没有不一样；有就返回 1，没有返回 0")
    ap.add_argument("--apply", action="store_true", help="执行覆盖（DEFER 不动）")
    ap.add_argument("--force", action="store_true", help="配合 --apply，连 DEFER 一起覆盖")
    ap.add_argument("--json", action="store_true", help="机读输出")
    args = ap.parse_args()

    if not os.path.isdir(SRC) or not os.path.isdir(DST):
        print("[FATAL] 缺少 .codebuddy 或 .accio")
        return 2

    rows = scan()
    drift = [r for r in rows if r[1] in ("DRIFT", "DIRDIFF")]
    defer = [r for r in rows if r[1] == "DEFER"]
    same = [r for r in rows if r[1] == "SAME"]
    missing = [r for r in rows if r[1] == "MISSING_SRC"]

    if args.json:
        print(json.dumps({"same": same, "drift": drift, "defer": defer,
                          "missing_src": missing, "protected": sorted(PROTECTED)},
                         ensure_ascii=False, indent=2))
    else:
        print("对照两套 AI 设置：左边是主本，右边是它的另一份。\n")
        print(f"两边一样：{len(same)} 处")
        if drift:
            print(f"\n有 {len(drift)} 处内容对不上，可以补齐：")
            for rel, st, d in drift:
                print(f"    {rel:<34}{d}")
        if defer:
            print(f"\n有 {len(defer)} 处拿不准哪边更新，先不动：")
            for rel, _, d in defer:
                print(f"    {rel:<34}{d}")
        if missing:
            print(f"\n主本里也找不到的 {len(missing)} 处（不用管）：")
            for rel, _, d in missing:
                print(f"    {rel:<34}{d}")
        print(f"\nAccio 自己的 {len(PROTECTED)} 份文件，任何时候都不碰。")

    if args.check:
        # --json 时不打人话，保证输出是纯 JSON，方便别的脚本直接读
        if not args.json:
            if not drift:
                print("\n两边一样，没有要补的。")
            else:
                print(f"\n有 {len(drift)} 处要补齐。")
                print("下一步：python -X utf8 tools/config_sync.py --apply（会先备份，随时能退回）")
        return 0 if not drift else 1

    if not args.apply:
        print("\n上面只是看，没动文件。要补齐就加 --apply；拿不准的那几处要人工看过才加 --force。")
        return 0

    todo = list(drift)
    if args.force:
        todo += defer
    copied, failed = 0, []
    for rel, st, _ in todo:
        if rel.endswith("/"):
            name = rel.rstrip("/")
            s = os.path.join(SRC, name)
            d = os.path.join(DST, name)
            sset = {x for x in os.listdir(s) if os.path.isdir(os.path.join(s, x))}
            dset = {x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x))} if os.path.isdir(d) else set()
            n, msgs = do_copy_dirs(name, sorted(sset - dset))
            copied += n
            for m in msgs:
                print("    " + m)
            continue
        ok, msg = do_copy(rel)
        if ok:
            copied += 1
            print(f"    已补齐 {rel:<34}{msg}")
        else:
            failed.append((rel, msg))
            print(f"    没成功 {rel:<34}{msg}")

    # 覆盖后复验
    rows2 = scan()
    drift2 = [r for r in rows2 if r[1] in ("DRIFT", "DIRDIFF")]
    print(f"\n补齐了 {copied} 处，失败 {len(failed)} 处；再查一遍，还剩 {len(drift2)} 处对不上。")
    if failed:
        print("失败的这几处，可以拿备份退回去（备份在 .codebuddy/audit/config_sync/）：")
        for rel, _ in failed:
            print(f"    {rel}")
    return 0 if (not drift2 and not failed) else 1


if __name__ == "__main__":
    sys.exit(main())
