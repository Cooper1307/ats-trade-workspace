# -*- coding: utf-8 -*-
"""工作区体验优化 · 基线复测（只读）。

输出四个维度：
  A. 根层：文件/目录清单与计数、可疑散件（drafts-* / _* 临时件）
  B. 技能双份：.codebuddy/skills vs .accio/skills 目录名差集（双向）
  C. 配置体积：CODEBUDDY.md 行数/字节、rules 各文件字节、常驻合计
  D. 审批白名单：safe_commands.json 结构与只读命令条数

用法：python -X utf8 tools/_ux_baseline_20261105.py [--json]
"""
import json
import os
import sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
AS_JSON = "--json" in sys.argv

# 根层白名单（AGENTS.md §二）
ALLOW_FILES = {"AGENTS.md", ".gitignore", ".ai-memory.toml", "CODEBUDDY.md", "00_工作区导航.md"}
ALLOW_DIRS = {
    "00_Inbox", "01_原始素材", "02_转写稿", "03_distilled", "04_审核记录", "05_归档",
    "06_Prompt", "07_工作台", "08_生图工作流", "09_阿里后台AI知识库", "10_对外交付",
    "11_单据", "98_外部规范存档", "AccioWork_MVP", "ats-trade-skills", "deliveries",
    "tools", "名片", "_私密_勿入库",
    ".codebuddy", ".accio", ".git", ".bgcheck_runs", ".scheduled-workflows",
    ".workbuddy", ".workbuddy-ai", ".buyer-execution-hooks", ".git_old_20260921",
    ".obsidian", ".tmp_imgedit", ".workctl_tmp",
}


def size(p):
    try:
        return os.path.getsize(p)
    except OSError:
        return 0


def lines(p):
    try:
        with open(p, encoding="utf-8", errors="ignore") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def a_root():
    files, dirs = [], []
    for e in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, e)
        if os.path.isdir(p):
            dirs.append(e)
        else:
            files.append({"name": e, "kb": round(size(p) / 1024, 1)})
    extra_files = [f["name"] for f in files if f["name"] not in ALLOW_FILES]
    extra_dirs = [d for d in dirs if d not in ALLOW_DIRS]
    drafts = [f["name"] for f in files if f["name"].startswith("drafts-")]
    temps = [f["name"] for f in files if f["name"].startswith("_")]
    return {
        "files": files, "dirs": dirs,
        "n_files": len(files), "n_dirs": len(dirs),
        "allow_files": sorted(ALLOW_FILES),
        "extra_files": extra_files, "extra_dirs": extra_dirs,
        "drafts": drafts, "temps": temps,
        "drafts_kb": round(sum(f["kb"] for f in files if f["name"].startswith("drafts-")), 1),
    }


def b_skills():
    cb = os.path.join(ROOT, ".codebuddy", "skills")
    ac = os.path.join(ROOT, ".accio", "skills")
    s1 = sorted(d for d in os.listdir(cb) if os.path.isdir(os.path.join(cb, d))) if os.path.isdir(cb) else []
    s2 = sorted(d for d in os.listdir(ac) if os.path.isdir(os.path.join(ac, d))) if os.path.isdir(ac) else []
    only_cb = sorted(set(s1) - set(s2))
    only_ac = sorted(set(s2) - set(s1))
    return {"n_codebuddy": len(s1), "n_accio": len(s2),
            "only_codebuddy": only_cb, "only_accio": only_ac,
            "equal": only_cb == [] and only_ac == []}


def c_context():
    cbmd = os.path.join(ROOT, ".codebuddy", "CODEBUDDY.md")
    rdir = os.path.join(ROOT, ".codebuddy", "rules")
    rules = []
    if os.path.isdir(rdir):
        for f in sorted(os.listdir(rdir)):
            p = os.path.join(rdir, f)
            if os.path.isfile(p):
                rules.append({"name": f, "kb": round(size(p) / 1024, 1)})
    core = [r for r in rules if not r["name"].startswith("_")]
    return {
        "codebuddy_md_lines": lines(cbmd),
        "codebuddy_md_kb": round(size(cbmd) / 1024, 1),
        "rules": rules,
        "rules_core_kb": round(sum(r["kb"] for r in core), 1),
        "resident_kb_est": round(size(cbmd) / 1024 + sum(r["kb"] for r in core), 1),
    }


def d_safe():
    p = os.path.join(ROOT, ".codebuddy", "safe_commands.json")
    if not os.path.isfile(p):
        return {"exists": False}
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return {"exists": True, "parse_error": str(e)}
    flat = []

    def walk(node, path=""):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}" if path else k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
        else:
            flat.append((path, str(node)))

    walk(d)
    return {"exists": True, "top_keys": list(d.keys()) if isinstance(d, dict) else type(d).__name__,
            "leaf_count": len(flat), "raw_kb": round(size(p) / 1024, 1)}


def main():
    res = {"root": a_root(), "skills": b_skills(), "context": c_context(), "safe": d_safe()}
    if AS_JSON:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return
    r = res["root"]
    print("=== A. 根层 ===")
    print(f"  文件 {r['n_files']} / 目录 {r['n_dirs']}  （白名单：文件 ≤10、目录 ≤20）")
    print(f"  越界文件 {len(r['extra_files'])}：{r['extra_files']}")
    print(f"  越界目录 {len(r['extra_dirs'])}：{r['extra_dirs']}")
    print(f"  drafts-* {len(r['drafts'])} 件 / {r['drafts_kb']} KB")
    print(f"  根层 _* 临时件 {len(r['temps'])}：{r['temps']}")
    s = res["skills"]
    print("\n=== B. 技能双份 ===")
    print(f"  .codebuddy/skills = {s['n_codebuddy']}   .accio/skills = {s['n_accio']}   相等={s['equal']}")
    print(f"  仅 codebuddy（{len(s['only_codebuddy'])}）：{s['only_codebuddy']}")
    print(f"  仅 accio（{len(s['only_accio'])}）：{s['only_accio']}")
    c = res["context"]
    print("\n=== C. 配置体积 ===")
    print(f"  CODEBUDDY.md = {c['codebuddy_md_lines']} 行 / {c['codebuddy_md_kb']} KB  （目标 ≤40 行）")
    for x in c["rules"]:
        print(f"    rules/{x['name']}  {x['kb']} KB")
    print(f"  常驻估算（CODEBUDDY + 非 _ 前缀规则）= {c['resident_kb_est']} KB  （目标 ≤30KB）")
    d = res["safe"]
    print("\n=== D. 审批白名单 ===")
    print(f"  safe_commands.json 存在={d.get('exists')}  顶层键={d.get('top_keys')}  叶子={d.get('leaf_count')}  {d.get('raw_kb')}KB")


if __name__ == "__main__":
    main()
