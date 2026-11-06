# -*- coding: utf-8 -*-
"""技能单向镜像与漂移检测（.codebuddy/skills -> .accio/skills）。

设计原则：
  1. **单向**：以 `.codebuddy/skills` 为唯一真源，只向 `.accio/skills` 补齐，不做双向合并（避免冲突无法裁决）。
  2. **只增不删**：镜像过程绝不删除 `.accio` 侧任何目录（遵守红线 RD-004，禁用 shutil.rmtree）。
  3. **默认干跑**：不加参数只打印；`--apply` 才落盘；`--check` 只校验并以返回码表达结果（可入门禁）。

用法：
  python -X utf8 tools/skills_sync.py --check        # 只校验：集合不等则返回 1
  python -X utf8 tools/skills_sync.py                # 干跑：列出将补齐/将覆盖
  python -X utf8 tools/skills_sync.py --apply        # 补齐缺失技能目录
  python -X utf8 tools/skills_sync.py --apply --force  # 额外覆盖 SKILL.md 内容不一致的已存在技能
"""
import argparse
import hashlib
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, ".codebuddy", "skills")
DST = os.path.join(ROOT, ".accio", "skills")


def skill_dirs(base):
    if not os.path.isdir(base):
        return []
    return sorted(d for d in os.listdir(base)
                  if os.path.isdir(os.path.join(base, d)) and not d.startswith("__"))


def md5(p):
    try:
        with open(p, "rb") as fh:
            return hashlib.md5(fh.read()).hexdigest()
    except OSError:
        return ""


def scan():
    s = skill_dirs(SRC)
    d = skill_dirs(DST)
    only_src = [x for x in s if x not in d]
    only_dst = [x for x in d if x not in s]
    differ = []
    for name in [x for x in s if x in d]:
        a = os.path.join(SRC, name, "SKILL.md")
        b = os.path.join(DST, name, "SKILL.md")
        if os.path.isfile(a) and os.path.isfile(b) and md5(a) != md5(b):
            differ.append(name)
    return {"src": s, "dst": d, "only_src": only_src, "only_dst": only_dst, "differ": differ}


def main():
    ap = argparse.ArgumentParser(description="把 .codebuddy/skills 里缺的技能补到 .accio/skills（只补不删）")
    ap.add_argument("--check", action="store_true", help="只校验；集合不等或存在内容差异则返回 1")
    ap.add_argument("--apply", action="store_true", help="补齐 .accio 侧缺失技能目录")
    ap.add_argument("--force", action="store_true", help="配合 --apply，覆盖 SKILL.md 内容不一致的已存在技能")
    args = ap.parse_args()

    if not os.path.isdir(SRC):
        print(f"[FATAL] 真源不存在：{SRC}")
        return 2

    r = scan()
    print("对照两边的技能文件夹：\n")
    print(f"  主本 .codebuddy/skills：{len(r['src'])} 个")
    print(f"  另一份 .accio/skills  ：{len(r['dst'])} 个")
    if r["only_src"]:
        print(f"\n  主本有、另一份没有（可以补过去）：{len(r['only_src'])} 个")
        for x in r["only_src"]:
            print(f"      · {x}")
    if r["only_dst"]:
        print(f"\n  另一份有、主本没有（不删，要人看一眼）：{len(r['only_dst'])} 个")
        for x in r["only_dst"]:
            print(f"      · {x}")
    if r["differ"]:
        print(f"\n  两边都有但内容不一样：{len(r['differ'])} 个")
        for x in r["differ"]:
            print(f"      · {x}")

    if args.check:
        ok = not r["only_src"] and not r["only_dst"] and not r["differ"]
        if ok:
            print("\n两边的技能一样，不用动。")
        else:
            print("\n两边的技能对不上。")
            print("下一步：python -X utf8 tools/skills_sync.py --apply（只补缺的，不删东西）")
        return 0 if ok else 1

    if not args.apply:
        print("\n上面只是看，没动文件。要补就加 --apply；内容不一样的要人工确认后再加 --force。")
        return 0

    os.makedirs(DST, exist_ok=True)
    copied = 0
    for name in r["only_src"]:
        src = os.path.join(SRC, name)
        dst = os.path.join(DST, name)
        shutil.copytree(src, dst)  # 目标不存在，安全
        copied += 1
        print(f"  copied {name}")

    forced = 0
    if args.force:
        for name in r["differ"]:
            src = os.path.join(SRC, name, "SKILL.md")
            dst = os.path.join(DST, name, "SKILL.md")
            try:
                shutil.copy2(src, dst)
                forced += 1
                print(f"  forced {name}/SKILL.md")
            except OSError as e:
                print(f"  [WARN] {name}: {e}")

    print(f"\n[apply] 补齐 {copied} 个技能目录；覆盖 {forced} 份 SKILL.md")
    r2 = scan()
    ok = not r2["only_src"] and not r2["only_dst"] and not r2["differ"]
    print("[verify] " + ("PASS（双侧一致）" if ok else
                         f"仍有漂移：only_src={len(r2['only_src'])} only_dst={len(r2['only_dst'])} differ={len(r2['differ'])}"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
