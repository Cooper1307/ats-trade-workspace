# -*- coding: utf-8 -*-
"""tools 根层 ≤10 治理：引用准入式分批（默认 dry-run，--go 落盘）。

判定：对每个根层文件，git grep 查 `tools/<name>` 或 `tools\\<name>` 的引用方；
排除历史/镜像/快照/本批可同步文档后，零现役引用才允许移动。
"""
import os
import subprocess
import sys
import time
from collections import defaultdict

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
BASE = "tools"
GO = "--go" in sys.argv

# 引用方排除：历史记录/镜像/名录快照/本批同步文档
EXCL = (
    '.accio/', '.codebuddy/CHANGELOG.md', '.codebuddy/memory/', '.codebuddy/plans/',
    '.workbuddy', '.workbuddy-ai', '05_归档/', '照录',
    '04_审核记录/01_体检/引用存在性体检_', '04_审核记录/01_体检/引用更新清单_',
    '07_工作台/backup/', 'ATS工作台备份_', '00_Inbox/PI制作1-',
    '04_审核记录/01_体检/清单_目录超限台账_20261104.md',
    '04_审核记录/01_体检/清单_豁免目录_20261104.md',
    '04_审核记录/方案_目录10件上限重构_20261104.md',
    'tools/01_一次性脚本/_dir10_audit_20261104.py', 'tools/01_一次性脚本/_split_20261104.py',
    'tools/01_一次性脚本/_04_refmap_20261103.py', 'tools/01_一次性脚本/_04_split_20261103.py',
    # 历史体检/执行报告与名录快照（移动不影响现役使用；本批索引另行同步）
    '04_审核记录/01_体检/文件结构与依赖体检_20261007_诊断.md',
    '04_审核记录/01_体检/工作区清理_20261025.md',
    '04_审核记录/01_体检/可用性评估报告_workspace_inventory.py.md',
    '04_审核记录/01_体检/清单_待办汇总_20261104.md',
    '04_审核记录/03_报告与方案/整理_工作区结构_20261101_执行记录.md',
    '04_审核记录/00_索引.md',
)
KEEP_ROOT = {'00_索引.md'}

# 前缀 -> 分组（每组最终 ≤10，脚本按序填充）
def group_of(n):
    if n.startswith('_'):
        return '01_一次性脚本'
    if '.bak' in n:
        return '03_备份件'
    if n.endswith('.log') or n.startswith('ddrive_clean_log_') or n == 'ddrive_scan.json':
        return '02_运行日志'
    if n.startswith(('ddrive_', 'cleanup_', 'clean_', 'disk_scan', 'rm_tree',
                     'ditto_', 'dup_scan', 'root_scan', 'clash_api', 'conflict_scan')):
        return '04_磁盘与运维工具'
    if n.startswith(('img_', 'media_', 'video_', 'contact_sheet', 'crop_', 'redact_image',
                     'svg2jpg', 'organize_product_images')):
        return '05_图片视频'
    if n.startswith(('dwg_', 'extract_dwg', 'render_ec500', 'render_ds', 'pdf_draw_zh',
                     'verify_zh', 'verify_barcode', 'qc_side_by_side')):
        return '06_CAD与图纸'
    if n.startswith(('kb_', 'mk_kb', 'fill_kb', 'i18n_backfill', 'normalize_ph',
                     'linkify_xlsx', 'sync_xlsx', 'xlsx_to_flat', 'gen_eu9', 'gen_ds_pnl')):
        return '07_知识库与表格'
    if n.startswith(('audit_', 'verify_', 'fix_audit', 'gate_', 'struct_audit',
                     'refs_scan', 'refcheck_', 'workspace_inventory')):
        return '08_审计与体检'
    if n.startswith(('build_', 'gen_', 'export_', 'embed_', 'fill_', 'make_',
                     'repair_', 'finalize_', 'archive_', 'extract_', 'md2pdf')):
        return '09_构建与导出'
    return '10_通用工具'


def live_refs(name):
    hits = []
    for pat in ("tools/" + name, "tools\\" + name):
        p = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-l",
                            "--fixed-strings", "--", pat, "--", "*.md", "*.py", "*.json", "*.ps1"],
                           cwd=ROOT, capture_output=True, text=True)
        for x in (p.stdout or "").splitlines():
            if not x.strip():
                continue
            # 排除脚本自身 docstring 里的 `tools/<name>` 自引用
            if x.strip().replace("\\", "/") == "tools/" + name:
                continue
            if x not in hits:
                hits.append(x)
    return [x for x in hits if not any(e in x.replace("\\", "/") for e in EXCL)]


def main():
    root_abs = os.path.join(ROOT, BASE)
    files = sorted(f for f in os.listdir(root_abs) if os.path.isfile(os.path.join(root_abs, f)))
    plan, keep = [], []
    for f in files:
        if f in KEEP_ROOT:
            continue
        refs = live_refs(f)
        if refs:
            keep.append((f, refs))
        else:
            plan.append((f, group_of(f)))

    # 每组拆到 ≤10
    buckets = defaultdict(list)
    for f, g in plan:
        buckets[g].append(f)
    final_groups = defaultdict(list)
    for g, names in buckets.items():
        for i, n in enumerate(names):
            sub = g if len(names) <= 10 else f"{g}_{i//10+1:02d}"
            final_groups[sub].append(n)

    print(f"根层文件 {len(files)}（含索引）；零现役引用可移动 {len(plan)}；被引用保留根层 {len(keep)}")
    print("\n=== A 类：被现役引用，保留根层（前 20）===")
    for f, refs in keep[:20]:
        print(f"  {f}  <- {len(refs)} : {', '.join(refs[:2])}")
    print(f"  ... 共 {len(keep)} 个")
    print("\n=== 分组（每组 ≤10）===")
    for g in sorted(final_groups):
        print(f"  [{g}] {len(final_groups[g])}")
        for n in final_groups[g]:
            print(("    GO   " if GO else "    DRY  ") + n)

    if not GO:
        print("\n[dry-run] 未移动；加 --go 执行")
        return

    moved = skipped = 0
    log = []
    for g in sorted(final_groups):
        gdir = os.path.join(root_abs, g)
        os.makedirs(gdir, exist_ok=True)
        for n in final_groups[g]:
            src_rel, dst_rel = f"{BASE}/{n}", f"{BASE}/{g}/{n}"
            src, dst = os.path.join(ROOT, src_rel.replace("/", os.sep)), os.path.join(ROOT, dst_rel.replace("/", os.sep))
            if not os.path.isfile(src) or os.path.exists(dst):
                print("  SKIP", src_rel); skipped += 1; continue
            p = subprocess.run(["git", "ls-files", "--", src_rel], cwd=ROOT, capture_output=True, text=True)
            if (p.stdout or "").strip():
                subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", src_rel, dst_rel],
                               cwd=ROOT, check=True)
            else:
                os.rename(src, dst)
            moved += 1
            log.append((src_rel, dst_rel, g))
    print(f"\n[apply] 移动 {moved} 跳过 {skipped}")

    # 铁律：不用脚本写 md；映射日志写 CSV，报告由 write_to_file 手写
    logp = os.path.join(ROOT, "04_审核记录", "01_体检", "_tools_split_20261104_map.csv")
    import csv
    with open(logp, "a", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["原路径", "新路径", "分组", "执行时间"])
        for a, b, g in log:
            w.writerow([a, b, g, time.strftime("%Y-%m-%d %H:%M:%S")])
    print("[log]", logp)
    print("\n=== 执行后根层文件数 ===")
    print(len([f for f in os.listdir(root_abs) if os.path.isfile(os.path.join(root_abs, f))]))


if __name__ == '__main__':
    main()
