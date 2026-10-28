# -*- coding: utf-8 -*-
"""整理轨 2026-10-18 阶段 1 执行脚本：批量归位/改名/删除（走回收站）。

用途：工作区结构整理阶段 1（用户已确认扫描报告方案后执行）。
安全设计：
  - 每次移动前算 MD5，移动后在目标位置复算，一致才记 OK；
  - 每批记录源目录/目标目录文件计数（前后），数量守恒校验；
  - 目标已存在则拒绝执行（防覆盖）；
  - 删除一律 send2trash（回收站），不用 rm；
  - 全程只碰本脚本内白名单路径；.git/_私密_勿入库/01_原始素材 不在任何批次中。
用法:
  python -X utf8 tools/org_move_20261018.py --list            # 列出批次计划
  python -X utf8 tools/org_move_20261018.py --batch B2a --dry-run
  python -X utf8 tools/org_move_20261018.py --batch B2a --run
"""
import argparse
import datetime
import hashlib
import json
import os
import sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
LOG = os.path.join(ROOT, "04_审核记录", "整理_工作区结构_20261018_执行记录.jsonl")

# ---------------------------------------------------------------- 批次计划
# move 批次: dest_dir 为目标目录（相对 ROOT，不存在则创建）；items 为 (源相对路径, 目标文件名或None=原名)
# rename 批次: items 为 (旧相对路径, 新相对路径)，同目录改名
# delete 批次: items 为 相对路径，send2trash

BATCHES = {
    "B1_delete": {
        "op": "delete",
        "note": "删除建议 D1-D7（用户 2026-10-18 确认执行），走回收站",
        "items": [
            ".tmp",
            "__spacetest.tmp",
            "__spacetest2.tmp",
            ".md",
            "06_Prompt/空文件_0B_20260915.md",
            "06_Prompt/空文件_待确认_20260910.md",
            "06_Prompt/供不应求产品筛选_区域热卖流量_重复2_202609111610_20260915.md",
        ],
    },
    "B2a": {
        "op": "move",
        "dest_dir": "05_归档/根部散记_20261018",
        "note": "时间戳散记组 7 件，无扩展名者随移补 .md",
        "items": [
            ("202609281725", "202609281725.md"),
            ("202610021820", "202610021820.md"),
            ("2026年9月26日1835", "2026年9月26日1835.md"),
            ("202609272025.md", None),
            ("202609301008.md", None),
            ("202610021327.md", None),
            ("2026年9月28日算账.md", None),
        ],
    },
    "B2b": {
        "op": "move",
        "dest_dir": "05_归档/根部散记_20261018",
        "note": "产品/业务工作稿组 5 件，塑料牛眼轮补 .md",
        "items": [
            ("电动滚筒.md", None),
            ("货梯.md", None),
            ("商品分组.md", None),
            ("fabian源头厂家.md", None),
            ("塑料牛眼轮", "塑料牛眼轮.md"),
        ],
    },
    "B3": {
        "op": "move",
        "dest_dir": "02_转写稿",
        "note": "AI Studio 导出归 02_转写稿（胶囊目录约定）",
        "items": [
            ("202610051230aistudio聊天记录.md", None),
        ],
    },
    "B3r": {
        "op": "rename",
        "note": "02_转写稿/2026年9月8日 原地补 .md（全工作区无引用）",
        "items": [
            ("02_转写稿/2026年9月8日", "02_转写稿/2026年9月8日.md"),
        ],
    },
    "B4": {
        "op": "move",
        "dest_dir": "05_归档/根部散件_20261018",
        "note": "业务散件组 10 件（含名实错配 5 件，零改动归档）",
        "items": [
            ("_wx_crop.png", None),
            ("DeepSeek_Harness_安装与配置指南.md", None),
            ("外贸课堂.md", None),
            ("【客户信息】.md", None),
            ("brief_result.json", None),
            ("YS-BLD170A_Santermans_荷兰语邮件_变体1_PWM接线图版.md", None),
            ("阿里征品申诉_13151074_钢制货架属性矛盾.md", None),
            ("YS-BLD170A_Santermans_荷兰语邮件_变体2_Markdown表版.md", None),
            ("YS-BLD170A_Santermans_荷兰语邮件_变体3_纯文本表版.md", None),
            ("YS-BLD170A_Santermans_荷兰语邮件_变体4_HTML表版.md", None),
        ],
    },
    "B5": {
        "op": "move",
        "dest_dir": "04_审核记录/欧洲九大背调_20261013",
        "note": "欧洲九大背调组 10 件（报告 5 + html + 生成器 2 + xlsx/csv）",
        "items": [
            ("欧洲九大目标实体商业背调报告_20261013.md", None),
            ("欧洲九大目标实体商业背调报告_20261013.pdf", None),
            ("欧洲九大目标实体商业背调报告_20261013.pptx", None),
            ("欧洲九实体尽调报告_HTML版_20261013.pdf", None),
            ("欧洲九实体尽调报告_HTML版_20261013.pptx", None),
            ("ai_studio_code.html", None),
            ("gen_dd_ppt.js", None),
            ("gen_html_deck_ppt.js", None),
            ("欧洲九家目标客户背调与采购渠道分析_20261013.xlsx", None),
            ("欧洲九家目标客户背调与采购渠道分析_20261013_AIStudio合并版.csv", None),
        ],
    },
    "B6a": {
        "op": "move",
        "dest_dir": "tools/_archive/20261018_托盘与生图工作流脚本",
        "note": "9 个一次性脚本（10-07 诊断用户既有裁决：tools/_archive 归档保留）",
        "items": [
            ("batch_render_finished_assets.py", None),
            ("generate_ai_composite_suites.py", None),
            ("generate_pallet_suites.py", None),
            ("shift_banner.py", None),
            ("shift_banner_proper.py", None),
            ("test_render_script.py", None),
            ("tune_nestable_svg.py", None),
            ("tune_technical_svg.py", None),
            ("tune_technical_svg_2.py", None),
        ],
    },
    "B6b": {
        "op": "move",
        "note": "生图资产 2 件→08_生图工作流；C 盘清理脚本→tools/",
        "items": [
            ("nestable_no_image.svg", "08_生图工作流/nestable_no_image.svg"),
            ("render_spec.html", "08_生图工作流/render_spec.html"),
            ("clean_c_drive.ps1", "tools/clean_c_drive.ps1"),
        ],
    },
    "B7": {
        "op": "move",
        "note": "提示词/模板 3 件→06_Prompt；阿里官方规范→98_外部规范存档",
        "items": [
            ("公司背调prompt202610131122.md", "06_Prompt/公司背调prompt202610131122.md"),
            ("RFQ杀招如何在报价前发现对方联系方式.md", "06_Prompt/RFQ杀招如何在报价前发现对方联系方式.md"),
            ("托盘类目上架Prompt模板_即插即用版.md", "06_Prompt/托盘类目上架Prompt模板_即插即用版.md"),
            ("阿里官方规则文档-商品发布指南-2025版.md", "98_外部规范存档/阿里官方规则文档-商品发布指南-2025版.md"),
        ],
    },
    "B8": {
        "op": "move",
        "dest_dir": "04_审核记录",
        "note": "核验档案 2 件+内部报告 1 件→04_审核记录",
        "items": [
            ("1008九脚网格塑料托盘_商品上架信息核验表.md", None),
            ("1111九脚网格塑料托盘_商品上架信息核验表.md", None),
            ("报告一：全时间线复盘与未来全流程作战方案 报告二：给老板 Max 的高阶经营汇报与战略决策报告.md", None),
        ],
    },
    "B8b": {
        "op": "move",
        "dest_dir": "05_归档/店铺数据与产品资料_20260929_20261018",
        "note": "产品资料组 3 件",
        "items": [
            ("ATS-1008_VDI_2198_Datasheet.png", None),
            ("ATS产品册_最新版.pdf", None),
            ("star_rating_raw.json", None),
        ],
    },
    "B9": {
        "op": "move",
        "note": "zip×2→_zip抢救；gitignore 备份→05_归档 根。.codebuddy (2).zip 按胶囊要求单独问用户，不动",
        "items": [
            (".codebuddy.zip", "05_归档/_zip抢救_20261015/.codebuddy.zip"),
            ("AccioWork_MVP.zip", "05_归档/_zip抢救_20261015/AccioWork_MVP.zip"),
            (".gitignore.bak-20260925", "05_归档/.gitignore.bak-20260925"),
        ],
    },
    "B10": {
        "op": "rename",
        "note": "06_Prompt 坏名/无扩展名补正名（用户确认方案；改前已核无路径式引用）",
        "items": [
            ("06_Prompt/.md", "06_Prompt/工业配件素材获取与视频生成体系_20260915.md"),
            ("06_Prompt/.md'", "06_Prompt/工业品主图心法_参数化超级符号_20260915.md"),
            ("06_Prompt/。md", "06_Prompt/欧美备件免登录库与1688以图搜图_20260915.md"),
            ("06_Prompt/202609161121", "06_Prompt/上下文压缩总结Prompt_ClaudeCode_20260916.md"),
        ],
    },
}


def md5_file(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def count_files(d):
    n = 0
    for _dirpath, _dirnames, filenames in os.walk(d):
        n += len(filenames)
    return n


def count_direct(d):
    """直接文件计数（不含子目录）——同树移动的守恒校验必须用直接计数。"""
    if not os.path.isdir(d):
        return 0
    return sum(1 for fn in os.listdir(d) if os.path.isfile(os.path.join(d, fn)))


def log_rec(rec):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    rec["ts"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def norm(item):
    """统一为 (src, dst_abs)；dst 为 None 时=目标目录+原文件名。"""
    if isinstance(item, str):
        return item, None
    return item[0], item[1]


def run_batch(name, spec, dry_run):
    op = spec["op"]
    items = spec["items"]
    print(f"\n=== {name} [{op}] {spec.get('note','')}  items={len(items)}  dry_run={dry_run}")

    # 解析并预检
    plan = []
    errors = []
    for it in items:
        src_rel, dst_name = norm(it)
        src = os.path.join(ROOT, src_rel)
        if op == "delete":
            dst = None
        elif op == "rename":
            dst = os.path.join(ROOT, dst_name)
        elif spec.get("dest_dir"):
            dst = os.path.join(ROOT, spec["dest_dir"], dst_name or os.path.basename(src_rel))
        else:  # move 且 item 自带全目标路径
            dst = os.path.join(ROOT, dst_name)
        if not os.path.isfile(src):
            errors.append(f"源缺失: {src_rel}")
            continue
        if dst is not None and os.path.exists(dst):
            errors.append(f"目标已存在(拒绝覆盖): {os.path.relpath(dst, ROOT)}")
            continue
        plan.append((src, dst, src_rel))

    for e in errors:
        print("  [PRE-FAIL]", e)
    if errors:
        print(f"  => 预检未过（{len(errors)} 处），本批不执行")
        log_rec({"batch": name, "op": op, "dry_run": dry_run, "result": "PRE-FAIL", "errors": errors})
        return False

    # 守恒基线（直接计数：同盘 rename 在同一子树内移动时，祖先递归计数不变，
    # 必须比对「直接位于源目录/目标目录下的文件数」）
    src_dirs = sorted({os.path.dirname(s) for s, _d, _r in plan})
    dst_dirs = sorted({os.path.dirname(d) for _s, d, _r in plan if d is not None})
    base = {d: count_direct(d) for d in set(src_dirs) | set(dst_dirs)}
    for d in dst_dirs:
        if not os.path.isdir(d) and not dry_run:
            os.makedirs(d, exist_ok=True)
            print(f"  [mkdir] {os.path.relpath(d, ROOT)}")

    file_log = []
    ok, fail = 0, 0
    dst_desc = lambda d: os.path.relpath(d, ROOT) if d else "(回收站)"
    for src, dst, src_rel in plan:
        try:
            h1 = md5_file(src)
            if not dry_run:
                if op == "delete":
                    import send2trash
                    try:
                        send2trash.send2trash(os.path.abspath(src))
                    except Exception as de:  # noqa: BLE001
                        # 已知坑：本环境下 send2trash 完成后会抛 WinError 2（校验步骤误报）；
                        # 以「源文件已消失」为成功判据（回收站内 $R 文件已人工核验存在）。
                        if os.path.exists(src):
                            raise
                        print(f"  [TRASH*] {src_rel}  md5={h1[:12]}  (send2trash 误报 {de}，源已消失，判成功)")
                    else:
                        print(f"  [TRASH] {src_rel}  md5={h1[:12]}")
                    file_log.append({"src": src_rel, "dst": None, "md5": h1, "op": "delete"})
                else:
                    os.rename(src, dst)
                    h2 = md5_file(dst)
                    if h2 != h1:
                        raise IOError(f"MD5 不一致! {h1} -> {h2}")
                    print(f"  [OK] {src_rel} -> {dst_desc(dst)}  md5={h1[:12]}")
                    file_log.append({"src": src_rel, "dst": os.path.relpath(dst, ROOT), "md5": h1, "op": op})
            else:
                print(f"  [DRY] {src_rel} -> {dst_desc(dst)}  md5={h1[:12]}")
            ok += 1
        except Exception as e:  # noqa: BLE001
            fail += 1
            print(f"  [FAIL] {src_rel}: {e}")

    if not dry_run:
        after = {d: count_direct(d) for d in base}
        for d in sorted(base):
            print(f"  [count] {os.path.relpath(d, ROOT)}: {base[d]} -> {after[d]} (delta {after[d]-base[d]:+d})")
        if op == "move":
            lost = sum(base[d] - after[d] for d in src_dirs)
            gained = sum(after[d] - base[d] for d in dst_dirs)
            conserved = (lost == ok) and (gained == ok)
            print(f"  [conservation] 源目录直减={lost} 目标目录直增={gained} moved_ok={ok} -> {'PASS' if conserved else 'FAIL'}")
        elif op == "rename":
            conserved = all(after[d] == base[d] for d in base)
            print(f"  [conservation] rename 目录直接计数不变 -> {'PASS' if conserved else 'FAIL'}")
        else:  # delete
            lost = sum(base[d] - after[d] for d in src_dirs)
            conserved = lost == ok
            print(f"  [conservation] 删除数={lost} deleted_ok={ok} -> {'PASS' if conserved else 'FAIL'}")
        log_rec({
            "batch": name, "op": op, "dry_run": False,
            "items_total": len(items), "ok": ok, "fail": fail,
            "conserved": bool(conserved),
            "counts": {os.path.relpath(d, ROOT): [base[d], after[d]] for d in sorted(base)},
            "files": file_log,
        })
        if not conserved:
            print("  !! 数量守恒未过")
            return False
    else:
        log_rec({"batch": name, "op": op, "dry_run": True, "items_total": len(items), "precheck": "PASS"})
    return fail == 0


def verify_batch(name, spec):
    """复核模式：源应不存在、目标应存在且 MD5 与首扫一致（从 JSONL 历史记录取期望值；
    无历史记录时只验证存在性与源消失）。"""
    op = spec["op"]
    print(f"\n=== VERIFY {name} [{op}]")
    # 从日志取期望 MD5
    expect = {}
    if os.path.isfile(LOG):
        with open(LOG, encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except Exception:
                    continue
                if rec.get("batch") == name and rec.get("files"):
                    for f in rec["files"]:
                        expect[f["src"]] = f
    bad = 0
    for it in spec["items"]:
        src_rel, dst_name = norm(it)
        src = os.path.join(ROOT, src_rel)
        if op == "delete":
            if os.path.exists(src):
                print(f"  [BAD] 应已删除但仍存在: {src_rel}")
                bad += 1
            else:
                print(f"  [OK] 已删除: {src_rel}")
            continue
        if op == "rename":
            dst = os.path.join(ROOT, dst_name)
        elif spec.get("dest_dir"):
            dst = os.path.join(ROOT, spec["dest_dir"], dst_name or os.path.basename(src_rel))
        else:
            dst = os.path.join(ROOT, dst_name)
        if os.path.exists(src):
            print(f"  [BAD] 源仍存在: {src_rel}")
            bad += 1
            continue
        if not os.path.isfile(dst):
            print(f"  [BAD] 目标缺失: {os.path.relpath(dst, ROOT)}")
            bad += 1
            continue
        h = md5_file(dst)
        exp = expect.get(src_rel, {}).get("md5")
        if exp and h != exp:
            print(f"  [BAD] MD5 不符: {src_rel} -> {os.path.relpath(dst, ROOT)} {h[:12]} != {exp[:12]}")
            bad += 1
        else:
            print(f"  [OK] {os.path.relpath(dst, ROOT)}  md5={h[:12]}" + (" (与执行记录一致)" if exp else " (无历史MD5可比)"))
    print(f"  => verify {'PASS' if bad == 0 else f'FAIL({bad})'}")
    return bad == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--batch", action="append")
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    if args.list:
        for name, spec in BATCHES.items():
            print(f"{name:10s} [{spec['op']:6s}] {len(spec['items'])} 项  {spec.get('note','')}")
        return
    if args.verify:
        all_ok = True
        for name in (args.batch or list(BATCHES)):
            if name not in BATCHES:
                print(f"未知批次: {name}")
                all_ok = False
                continue
            all_ok = verify_batch(name, BATCHES[name]) and all_ok
        print("\nVERIFY 总计:", "全部通过" if all_ok else "存在不一致")
        return
    if not args.batch:
        print("用法: --list | --batch B2a [--dry-run | --run] | --verify [--batch ...]")
        return
    if not (args.run or args.dry_run):
        print("必须显式给 --dry-run 或 --run")
        return

    all_ok = True
    for name in args.batch:
        if name not in BATCHES:
            print(f"未知批次: {name}")
            all_ok = False
            continue
        ok = run_batch(name, BATCHES[name], dry_run=args.dry_run)
        all_ok = all_ok and ok
        if not ok:
            print(f"!! {name} 未通过，停止后续批次")
            break
    print("\n总计:", "全部通过" if all_ok else "有失败/未过守恒，已停止")


if __name__ == "__main__":
    main()
