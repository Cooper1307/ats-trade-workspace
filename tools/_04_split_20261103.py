# -*- coding: utf-8 -*-
"""04_审核记录 分包执行：把零现役引用的 43 件移入 5 个分组 + 2 个既有子目录归组。
只移不删、不改名；生成 _分包_20261103_rename_map.csv；默认 dry-run，--go 落盘。"""
import os, csv, subprocess, sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
BASE = "04_审核记录"
GO = "--go" in sys.argv

GROUPS = {
    "01_体检": [
        "C盘垃圾扫描报告_20261019.md", "refcheck_20261101_raw.txt",
        "可用性评估报告_workspace_inventory.py.md", "工作区清理_20261025.md",
        "引用存在性体检_20261007.md", "引用存在性体检_20261025.md",
        "引用存在性体检_20261025_重排后.md", "引用存在性体检_整理复跑_业务区_20261018.md",
        "引用存在性体检_整理复跑_根目录_20261018.md", "文件名体检_dryrun_当前残留_20260928.md",
        "文件名体检_dryrun_终态_20260928.md", "文件名体检_执行日志_20260928.md",
        "文件名体检_执行日志_第二批_20260928.md", "文件名体检_映射表_20260928.md",
        "文件结构与依赖体检_20261007_诊断.md", "清单_工作区_存档与建档待办_20261028.md",
    ],
    "02_审核": [
        "产品册_ATS_意语样张_3页_20261001_审核.md",
        "对外邮件_VaughnBurton_30MWp支架报价_20261006_审核.md",
        "工作台_ATS外贸工作台v1.1_20260923_审核.md",
        "上架审核_蓝色塑料托盘_20260922",          # 既有子目录
    ],
    "03_报告与方案": [
        "报告_全工作区结构与命名索引排查_20261103.md",
        "报告_工作区简化与索引更新_20261102.md",
        "整理_工作区结构_20261101_执行记录.md",
        # 注：`欧洲九大背调_20261013/` 被 tools/gen_eu9_customer_matrix_xlsx.py 等 5 个在用脚本
        #     按路径引用，**保留根层不移动**（避免断链）。
    ],
    "04_悍象PA": [
        "悍象PA600_禁改区异常事件取证报告_20261019.md",
        "悍象PA电动葫芦_型号裁定方案A与B_20261016.md",
        "悍象_发品去重与规格归并方案_20261026.md",
    ],
    "05_经营与发品": [
        "AI助手网关与跨工具记忆配置报告_20261027.md", "WhatsApp全量导出方案_20261026.md",
        "p31_待确认清单_20261008.md", "价格合规版复核扫描_20260929.md",
        "价格合规终裁表_20260929.md", "商品信息知识库全面审校_20261027.md",
        "定向征品目录_仓储与物流_20260925.md", "市场热卖与行业趋势核查边界_20260925.md",
        "待办清单_货梯4品_20260925.md", "联网核查记录_20260908.md",
        "联网核查记录_20260917.md", "联网核查记录_20260921.md",
        "联网核查记录_20260922.md", "联网核查记录_20260925.md",
        "联网核查记录_20260926.md", "联网核查记录_20260927.md",
        "联网核查记录_20261001.md", "联网核查记录_20261006.md",
    ],
}

def tracked(rel):
    p = subprocess.run(["git", "ls-files", "--", rel], cwd=ROOT, capture_output=True, text=True)
    return bool((p.stdout or "").strip())

def main():
    rows, ok, skip = [], 0, 0
    for grp, names in GROUPS.items():
        gdir = os.path.join(ROOT, BASE, grp)
        if GO and not os.path.isdir(gdir):
            os.makedirs(gdir, exist_ok=True)
        for n in names:
            src = os.path.join(ROOT, BASE, n)
            dst = os.path.join(gdir, n)
            if not os.path.exists(src):
                print("MISS", n); skip += 1; continue
            if os.path.exists(dst):
                print("EXIST", grp + "/" + n); skip += 1; continue
            sz = 0
            if os.path.isfile(src):
                sz = os.path.getsize(src)
            else:
                for cur, _d, fs in os.walk(src):
                    for f in fs:
                        try: sz += os.path.getsize(os.path.join(cur, f))
                        except OSError: pass
            rows.append([BASE + "/" + n, BASE + "/" + grp + "/" + n, sz, grp + " 归组", "0"])
            if GO:
                rel = BASE + "/" + n
                try:
                    if tracked(rel):
                        subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", rel,
                                        BASE + "/" + grp + "/" + n], cwd=ROOT, check=True)
                    else:
                        import shutil
                        if os.path.isdir(src):
                            # 保留结构：逐项 move（不用 rmtree）
                            os.makedirs(dst, exist_ok=True)
                            for cur, _d, fs in os.walk(src):
                                for f in fs:
                                    s = os.path.join(cur, f)
                                    r = os.path.relpath(s, src)
                                    d = os.path.join(dst, r)
                                    os.makedirs(os.path.dirname(d), exist_ok=True)
                                    os.rename(s, d)
                            # 自底向上删空目录
                            for cur, ds, fs in os.walk(src, topdown=False):
                                if not os.listdir(cur):
                                    os.rmdir(cur)
                        else:
                            os.rename(src, dst)
                except Exception as e:
                    print("ERR", n, e); skip += 1; continue
            ok += 1
            print(("GO " if GO else "DRY "), grp + "/" + n)

    csvp = os.path.join(ROOT, BASE, "_分包_20261103_rename_map.csv")
    if GO:
        with open(csvp, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["旧路径", "新路径", "大小(B)", "原因", "现役引用数"])
            w.writerows(rows)
        print("\n[rename_map]", csvp)
    print(f"\n{'[apply]' if GO else '[dry-run]'} 处理 {ok}  跳过 {skip}  共 {len(rows)} 条")

if __name__ == "__main__":
    main()
