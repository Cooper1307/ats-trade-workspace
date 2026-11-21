# -*- coding: utf-8 -*-
"""批 3：04_审核记录 / 00_Inbox 根层 ≤10 治理（引用准入，默认 dry-run，--go 落盘）。"""
import os
import subprocess
import sys
import csv
import time

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
GO = "--go" in sys.argv

EXCL = (
    '.accio/', '.codebuddy/CHANGELOG.md', '.codebuddy/memory/', '.codebuddy/plans/',
    '.workbuddy', '05_归档/', '照录', '07_工作台/backup/', 'ATS工作台备份_',
    '00_Inbox/PI制作1-', '04_审核记录/01_体检/引用存在性体检_',
    '04_审核记录/01_体检/引用更新清单_', '04_审核记录/01_体检/文件结构与依赖体检_',
    '04_审核记录/01_体检/工作区清理_', '04_审核记录/03_报告与方案/整理_工作区结构_',
    '04_审核记录/03_报告与方案/方案_目录10件上限重构_20261104.md',
    '04_审核记录/01_体检/清单_目录超限台账_20261104.md',
)

# 并发会话今日在写 / 红线区：一律跳过（不动、不判定）
def concurrent(n):
    return ('20261104' in n or n.startswith(('cco-rag-', 'diagnosis-'))
            or n.startswith('_网页AI交付包_FBYS-HA') or '焊象' in n)

# 04_审核记录 分组规则（按类型并入已存在的二级分组）
def g04(n):
    if n.startswith('_临时_'):
        return '98_临时产物'
    if n.startswith(('引用', '文件名体检', '文件结构', '整理_', '工作区清理', 'C盘', '归档实测', '清单_工作区', '可用性评估')):
        return '01_体检'
    if n.endswith('_审核.md') or n.startswith(('审核_', '报价单_')):
        return '02_审核'
    if n.startswith(('报告_', '方案_', '报告一')):
        return '03_报告与方案'
    if n.startswith('悍象'):
        return '04_悍象PA'
    return '05_经营与发品'

# 00_Inbox 根层分组规则：按类型 + 年月，语义化且每组 ≤10
def g00(n):
    if n.endswith(('.xlsx', '.csv', '.zip', '.json', '.txt')) or n.startswith(('_tmp_', 'PI制作1', '后台导出', '发品模板', '官方模版')):
        return '06_模板与数据'
    if n.endswith(('.mp4', '.png', '.jpg', '.webp')):
        return '07_素材与参考'
    if '照录' in n or n.startswith(('ATS石材装备', 'Gemini联网核验')):
        m = __import__('re').match(r'(20\d{2})(\d{2})(\d{2})', n)
        if m:
            y, mo, dd = m.group(1), m.group(2), int(m.group(3))
            if y == '2026' and mo == '09':
                return '01_照录_202609'
            if y == '2026' and mo == '10':
                if dd <= 3:
                    return '02_照录_202610_01至03'
                if dd <= 15:
                    return '03_照录_202610_05至15'
                return '04_照录_202610下旬'
            return '05_照录_202611及其他'
        if '20261009' in n:
            return '03_照录_202610_05至15'
        return '05_照录_202611及其他'
    return '08_其他文档'

ZONES = [
    ('04_审核记录', g04, {'00_索引.md', '_分包_20261103_rename_map.csv'}),
    ('00_Inbox', g00, {'00_索引.md'}),
]


def live_refs(zone, name):
    hits = []
    for pat in (zone + "/" + name, zone + "\\" + name):
        p = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-l",
                            "--fixed-strings", "--", pat, "--", "*.md", "*.py", "*.json"],
                           cwd=ROOT, capture_output=True, text=True)
        for x in (p.stdout or "").splitlines():
            if not x.strip():
                continue
            if x.strip().replace("\\", "/") == zone + "/" + name:
                continue
            # 同域内部索引/报告不阻断（本批由域索引统一登记）
            if x.startswith(zone.replace('/', os.sep)) or x.startswith(zone + '/'):
                continue
            if x not in hits:
                hits.append(x)
    return [x for x in hits if not any(e in x.replace("\\", "/") for e in EXCL)]


def main():
    all_log, all_keep = [], []
    for zone, gfn, keep_names in ZONES:
        base = os.path.join(ROOT, zone)
        files = sorted(f for f in os.listdir(base) if os.path.isfile(os.path.join(base, f)))
        plan, keep = [], []
        for f in files:
            if f in keep_names or concurrent(f):
                continue
            refs = live_refs(zone, f)
            if refs:
                keep.append((f, refs))
            else:
                plan.append((f, gfn(f)))
        print(f"=== {zone} 根层 {len(files)}（含索引）；零现役引用可移动 {len(plan)}；被引用保留 {len(keep)} ===")
        for f, refs in keep[:8]:
            print(f"  KEEP {f} <- {', '.join(refs[:2])}")
        print(f"  ... 共 {len(keep)} 个 KEEP")
        from collections import defaultdict
        buckets = defaultdict(list)
        for f, g in plan:
            buckets[g].append(f)
        groups = defaultdict(list)
        for g, names in buckets.items():
            for i, n in enumerate(names):
                sub = g if len(names) <= 10 else f"{g}_{i//10+1:02d}"
                groups[sub].append(n)
        for g in sorted(groups):
            print(f"  [{g}] {len(groups[g])}")
            for n in groups[g]:
                print(("    GO   " if GO else "    DRY  ") + n)
        all_keep += [(zone, f, r) for f, r in keep]
        if GO:
            for g in sorted(groups):
                gdir = os.path.join(base, g)
                os.makedirs(gdir, exist_ok=True)
                for n in groups[g]:
                    src_rel, dst_rel = f"{zone}/{n}", f"{zone}/{g}/{n}"
                    src = os.path.join(ROOT, src_rel.replace("/", os.sep))
                    dst = os.path.join(ROOT, dst_rel.replace("/", os.sep))
                    if not os.path.isfile(src) or os.path.exists(dst):
                        print("  SKIP", src_rel); continue
                    p = subprocess.run(["git", "ls-files", "--", src_rel], cwd=ROOT, capture_output=True, text=True)
                    if (p.stdout or "").strip():
                        subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", src_rel, dst_rel],
                                       cwd=ROOT, check=True)
                    else:
                        os.rename(src, dst)
                    all_log.append((src_rel, dst_rel, g))
            print(f"  执行后 {zone} 根层文件 = {len([f for f in os.listdir(base) if os.path.isfile(os.path.join(base, f))])}")
    if not GO:
        print("\n[dry-run] 未移动；加 --go 执行")
        return
    logp = os.path.join(ROOT, "04_审核记录", "01_体检", "_roots_split_20261104_map.csv")
    with open(logp, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["原路径", "新路径", "分组", "执行时间"])
        for a, b, g in all_log:
            w.writerow([a, b, g, time.strftime("%Y-%m-%d %H:%M:%S")])
    print(f"\n[apply] 共移动 {len(all_log)}；保留 {len(all_keep)}；[log] {logp}")


if __name__ == '__main__':
    main()
