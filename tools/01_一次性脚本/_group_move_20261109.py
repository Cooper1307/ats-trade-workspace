# -*- coding: utf-8 -*-
"""按分组搬文件，并把「现役引用」里的旧路径改成新路径。

用法：
    python -X utf8 tools/_group_move_20261109.py            # 干跑
    python -X utf8 tools/_group_move_20261109.py --go       # 执行

只改「现役引用」：照录件、归档、治理报告、变更记忆、名录快照一律不动
（它们提到旧文件名是「当时的记录」，改了反而失真）。

规则：
  · 行内出现完整旧路径 `目录/文件名` → 换成 `目录/子目录/文件名`
  · 行内只有裸文件名，且引用方与被搬文件同目录 → 换成完整新路径
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from who_mentions import scan
from scope_common import project_root, is_history, is_redline

ROOT = project_root()
BASE = "04_审核记录"

# 文件名 → 子目录（None = 留根层）
GROUPS = {
    # 报告与方案
    "报告_00_Inbox命名与结构体检_20261103.md": "03_报告与方案",
    "报告_客户档案标准化体检_20261105.md": "03_报告与方案",
    "报告_工作区命名与目录结构优化_20261028.md": "03_报告与方案",
    "整理_工作区结构_20261018_扫描报告.md": "03_报告与方案",
    "整理_工作区结构_20261102_执行记录.md": "03_报告与方案",
    "方案_00Inbox与01原始素材_命名优化_20261028.md": "03_报告与方案",
    "方案_工作区结构治理_20261103.md": "03_报告与方案",
    "方案_目录10件上限重构_20261104.md": "03_报告与方案",
    # 悍象 PA 系列
    "悍象C2C3_变体路线预研_20261019.md": "04_悍象PA",
    "悍象PA_上线后运营与复制路线图_20261018.md": "04_悍象PA",
    "悍象PA_后台填报_纯净版_20261018.md": "04_悍象PA",
    "悍象PA_系列7SKU发品方案_20261018.md": "04_悍象PA",
    "悍象PA电动葫芦_上架信息核验表_20261016.md": "04_悍象PA",
    "悍象PA电动葫芦_上架执行方案_MVP_20261016.md": "04_悍象PA",
    "悍象新品_候选池盘点与批次建议_20261018.md": "04_悍象PA",
    "缺口盘点_悍象铺货剩余任务_20261020.md": "04_悍象PA",
    # 联网核查
    "联网核查记录_20261002.md": "05_经营与发品/01_联网核查",
    "联网核查记录_20261018.md": "05_经营与发品/01_联网核查",
    # 审核类
    "报价单_ATS-CO-20261019-FM04_20261019_审核.md": "02_审核",
    "供应商背调_河北悍象起重机械_20261016.md": "02_审核",
    "上架台账_在架与在途商品_20261018.md": "02_审核",
    "定价规则存量扫描_20260929.md": "02_审核",
    "价格合规化变更审计_20260929.md": "02_审核",
    # 体检类
    "文件名体检_执行_20261103.md": "01_体检",
    "引用存在性体检_根目录_20261007.md": "01_体检",
    "引用断链体检_20261007.md": "01_体检",
    # 底稿与快照
    "FBYS-HA素材盘点_20261018.md": "06_底稿与快照",
    "归档实测事实底稿_20261025.md": "06_底稿与快照",
    "草稿4_PA500_最小改动优化补丁_20261023.md": "06_底稿与快照",
    # 临时产物
    "_临时_kb全面审校_20261104.json": "98_临时产物",
    "_临时_旧对外件归档对照_20261104.tsv": "98_临时产物",
    "_分包_20261103_rename_map.csv": "98_临时产物",
    # 留根层：被照录件锁住的 5 件 + 并发会话正在写的改名映射表
    "产品单页_ATS-STC90_ESTC90-Pro_20261001_审核.md": None,
    "对外邮件_Faizane_Martino_20260921_审核.md": None,
    "文件名体检_执行日志_20261002.md": None,
    "生图工作流_截图问题修复_20260925_审核.md": None,
    "铁律防呆回写_20260929.md": None,
    "改名_06_Prompt到设计文件_映射表_20261109.csv": None,
}

# 名录快照：整份文件就是「全量文件名清单」，改名/搬家照旧保留原写法
SNAPSHOT = ("目录整理_", "改名_", "16_bilingual_glossary_kb.md",
            "ATS_KB_Publish_", "_临时_kb")


def is_snapshot(path):
    p = path.replace("\\", "/")
    return any(s in p for s in SNAPSHOT)


def skip_ref(src):
    """这个引用方要不要跳过（不改）。

    除了通用的历史/红线/快照判定，还有四种「本工作区特有」的不改：
      · 工作台状态基线 `shop_status_*.json`（索引里标了禁改）
      · 主数据 `ats_master.json`（改前要授权）
      · `todo_archive.md` 存档
      · `tools/refcheck_*.py` 当年的一次性体检脚本（路径映射按设计保留旧写法）
    """
    s = src.replace("\\", "/")
    return (is_history(s) or is_redline(s) or is_snapshot(s)
            or s.startswith("04_审核记录/01_体检/")
            or "shop_status_" in s
            or s.endswith("data/ats_master.json")
            or s.endswith("todo_archive.md")
            or s.startswith("tools/refcheck_"))


def main():
    go = "--go" in sys.argv
    plan = {f: g for f, g in GROUPS.items() if g}
    missing = [f for f in GROUPS
               if not os.path.isfile(os.path.join(ROOT, BASE, f.replace("/", os.sep)))]
    if missing:
        print("以下文件不存在（可能已搬或改过名），先核对：")
        for m in missing:
            print("    " + m)
        if go:
            return 1

    res = scan(list(plan.keys()))
    edits = {}          # 引用方 → [(行号, 旧行, 新行)]
    for f, sub in plan.items():
        old_rel = f"{BASE}/{f}"
        new_rel = f"{BASE}/{sub}/{f}"
        r = res.get(f)
        if not r:
            continue
        for line in r["groups"]["ok"] + r["groups"]["active"]:
            src, _, rest = line.partition(":")
            if skip_ref(src):
                continue
            rest2 = rest.split(":", 1)[1] if ":" in rest else rest
            if old_rel in rest2:
                new_line = rest2.replace(old_rel, new_rel)
            elif f in rest2:
                # 裸名：引用方和被搬文件同目录才安全替换
                if os.path.dirname(src.replace("\\", "/")) == BASE:
                    new_line = rest2.replace(f, new_rel)
                else:
                    continue
            else:
                continue
            if new_line != rest2:
                edits.setdefault(src.replace("\\", "/"), []).append(
                    (int(rest.split(":", 1)[0]), rest2, new_line))

    print(f"计划搬 {len(plan)} 件；要改的引用方 {len(edits)} 个，共 "
          f"{sum(len(v) for v in edits.values())} 行。")
    for src, items in sorted(edits.items()):
        print(f"  {len(items):3d} 行  {src}")
    if not go:
        print("\n干跑结束。确认无误后加 --go。")
        return 0

    # 1) 搬文件
    moved = 0
    for f, sub in plan.items():
        s = f"{BASE}/{f}"
        d = f"{BASE}/{sub}/{f}"
        os.makedirs(os.path.join(ROOT, os.path.dirname(d.replace("/", os.sep))), exist_ok=True)
        q = subprocess.run(["git", "-c", "core.quotepath=false", "ls-files", "--", s],
                           cwd=ROOT, capture_output=True, text=True)
        if (q.stdout or "").strip():
            subprocess.run(["git", "-c", "core.quotepath=false", "mv", "--", s, d],
                           cwd=ROOT, check=False)
        else:
            os.replace(os.path.join(ROOT, s.replace("/", os.sep)),
                       os.path.join(ROOT, d.replace("/", os.sep)))
        moved += 1
    print(f"\n搬移 {moved} 件。")

    # 2) 改引用（按行号倒序改，避免行号漂移）
    changed = 0
    for src, items in edits.items():
        p = os.path.join(ROOT, src.replace("/", os.sep))
        if not os.path.isfile(p):
            continue
        lines = open(p, encoding="utf-8", newline="").read().splitlines(keepends=True)
        for ln, _old, new in sorted(items, key=lambda x: -x[0]):
            if 1 <= ln <= len(lines):
                eol = "\r\n" if lines[ln - 1].endswith("\r\n") else ("\n" if lines[ln - 1].endswith("\n") else "")
                lines[ln - 1] = new + eol
                changed += 1
        open(p, "w", encoding="utf-8", newline="").write("".join(lines))
    print(f"改了 {changed} 行引用。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
