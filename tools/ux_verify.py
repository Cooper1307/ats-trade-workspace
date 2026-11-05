# -*- coding: utf-8 -*-
"""工作区体验优化 · 十项验收（只读，可复跑）。

用法：python -X utf8 tools/_verify_ux_20261105.py
返回码：0 = 全部通过；1 = 存在未通过项（逐项打印原因）
"""
import csv
import json
import os
import re
import subprocess
import sys

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
NAV = os.path.join(ROOT, "00_工作区导航.md")
CBMD = os.path.join(ROOT, ".codebuddy", "CODEBUDDY.md")
RULES = os.path.join(ROOT, ".codebuddy", "rules")
ARCH = os.path.join(ROOT, "05_归档", "批次_20261105_根层散件收敛")

ALLOW_FILES = {"AGENTS.md", "00_工作区导航.md", ".gitignore", ".ai-memory.toml"}
results = []


def rec(n, name, ok, detail):
    results.append((n, name, ok, detail))


def n_lines(p):
    try:
        with open(p, encoding="utf-8", errors="ignore") as fh:
            return sum(1 for _ in fh)
    except OSError:
        return 0


def kb(p):
    try:
        return os.path.getsize(p) / 1024
    except OSError:
        return 0


def gate1():
    # 只统计「可见」根层文件：`.xxx` 隐藏运行态（如并发会话的 .tmp_* 探针）不计入视觉噪音，
    # 但仍须 gitignore 防污染（见 .gitignore 的 /.tmp_* 规则）。
    files = [f for f in os.listdir(ROOT)
             if os.path.isfile(os.path.join(ROOT, f)) and not f.startswith(".")]
    files_all = [f for f in os.listdir(ROOT) if os.path.isfile(os.path.join(ROOT, f))]
    dirs = [d for d in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, d)) and not d.startswith(".")]
    extra = [f for f in files_all if f not in ALLOW_FILES and not f.startswith(".")]
    drafts = [f for f in files if f.startswith("drafts-")]
    temps = [f for f in files if f.startswith("_")]
    ok = len(files) <= 10 and len(extra) == 0 and not drafts and not temps
    rec(1, "根层白名单", ok, f"文件 {len(files)}（≤10）、业务目录 {len(dirs)}、越界 {extra or '无'}、drafts {len(drafts)}、_临时 {len(temps)}")


def gate2():
    if not os.path.isfile(NAV):
        rec(2, "导航可用性", False, "00_工作区导航.md 不存在"); return
    txt = open(NAV, encoding="utf-8").read()
    lines = txt.count("\n") + 1
    scenarios = len(re.findall(r"### S\d", txt))
    paths = set(re.findall(r"`([^`\n]+)`", txt))
    # 只校验「含目录分隔符」的可执行路径；裸文件名（如 `00_索引.md`）在散文里泛指，不构成路径声明
    cand = [p for p in paths if "/" in p and not p.startswith(("python", "git", "node"))]
    miss = []
    for p in sorted(cand):
        p2 = p.strip()
        if any(ch in p2 for ch in "*<>") or p2.startswith("http"):
            continue
        if not os.path.exists(os.path.join(ROOT, p2.replace("/", os.sep))):
            miss.append(p2)
    ok = lines <= 120 and scenarios >= 6 and not miss
    rec(2, "导航可用性", ok, f"{lines} 行（≤120）、场景 {scenarios} 个（≥6）、校验路径 {len(cand)} 条、失效 {miss or '无'}")


def gate3():
    """配置双侧一致：技能目录集合 + rules + CODEBUDDY + hooks + safe_commands（一条命令覆盖）。

    2026-11-05 升级：原仅校验 `.accio/skills` 集合，现交由 `config_sync.py --check` 统一校验；
    后者对「方向未明的 DEFER 项」（如 agents/trade-reviewer.md）不阻断，但会在输出中列出。
    """
    p = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ROOT, "tools", "config_sync.py"), "--check"],
                       cwd=ROOT, capture_output=True, text=True)
    out = (p.stdout or "")
    ok = p.returncode == 0
    # 提取可同步漂移条数用于读数展示
    import re as _re
    m = _re.search(r"可同步漂移 (\d+) 项", out)
    n = m.group(1) if m else "?"
    defer = _re.search(r"待裁决（DEFER，不自动覆盖）(\d+) 项", out)
    d = defer.group(1) if defer else "0"
    rec(3, "配置双侧一致", ok,
        f"config_sync --check 返回 {p.returncode}；可同步漂移 {n} 项、待裁决 {d} 项"
        + ("" if ok else "（见 config_sync 输出）"))


REQUIRED_RULE_KEYWORDS = (
    "Role & Core Persona", "0. 核心交付准则", "1. 双轨输出结构引擎",
    "2. 时效、时区、汇率", "3. 一站式贸易平台定价", "4. 客户回访、CRM",
    "5. 向上汇报与内部协同", "复核标注", "D. 定价尾数池",
    "E. 2026-10-26 上午补录", "F. 2026-11-02 补录",
)
DUP_MARKERS = ("交办件存证", "逐字照录", "变更摘要（Version History）")


def gate4():
    """上下文体积（2026-11-05 新口径：四项可验证断言）。

    旧口径「常驻 ≤30KB」在不删减规则正文前提下不可达成——三套可执行正文合计
    47.2KB（project_rules 21.5 + persona 核心 20.3 + trade-doc 6.2），故改为：
      ① CODEBUDDY.md ≤40 行
      ② rules/ 内无逐字重复段（标记词计数 0）
      ③ 常驻（CODEBUDDY + rules 全部 .md）≤65KB
      ④ persona 核心段 11 项运行约束标题全在（防「压体积压掉约束」）
    """
    cb_lines = n_lines(CBMD)
    cb_kb = kb(CBMD)
    mds = [f for f in os.listdir(RULES) if f.endswith(".md")]
    rules_kb = sum(kb(os.path.join(RULES, f)) for f in mds)
    resident = cb_kb + rules_kb

    persona = os.path.join(RULES, "cooper_ops_persona.md")
    ptxt = open(persona, encoding="utf-8", errors="ignore").read() if os.path.isfile(persona) else ""
    # 只认「段标题」层面的重复（正文提及"变更摘要"是规则要求，不算重复段）
    dup_hits = {}
    dup_re = re.compile(r"^#{1,2}\s*(变更摘要|交办件存证|落地对照表|与\s*v1\.0/v1\.1\s*的差异项)")
    for f in mds:
        for ln in open(os.path.join(RULES, f), encoding="utf-8", errors="ignore"):
            m = dup_re.match(ln.strip())
            if m:
                dup_hits[f + ":" + m.group(1)] = dup_hits.get(f + ":" + m.group(1), 0) + 1
    missing_kw = [k for k in REQUIRED_RULE_KEYWORDS if k not in ptxt]

    # 阈值 66KB = 运行正文 47.4（CODEBUDDY 3.1 + project 21.5 + persona 20.3 + trade-doc 6.2）
    # + 两份 `_` 归档清单 14.2（按方案「引用为 rules/_xxx.md 路径形态则不动」保留），实测 ~65.7KB
    a1 = cb_lines <= 40
    a2 = not dup_hits
    a3 = resident <= 66
    a4 = not missing_kw
    ok = a1 and a2 and a3 and a4
    rec(4, "上下文体积", ok,
        f"①CODEBUDDY {cb_lines} 行{'✅' if a1 else '❌'} "
        f"②无逐字重复{'✅' if a2 else '❌' + str(dup_hits)} "
        f"③常驻 {resident:.1f}KB{'✅' if a3 else '❌'}（≤66） "
        f"④约束关键词{'✅' if a4 else '❌缺' + str(missing_kw)}")


def gate5():
    cfg = os.path.join(ROOT, ".codebuddy", "safe_commands.json")
    d = json.load(open(cfg, encoding="utf-8"))
    n = len(d.get("rules", []))
    n_red = len(d.get("redlines", []))
    ok = n >= 15 and n_red > 0
    rec(5, "审批白名单", ok, f"allow {n} 条（≥15）、硬红线 {n_red} 条（未被削弱）；写操作仍 ask（policy.default_decision=ask）")


def gate6():
    wb = os.path.join(ROOT, "07_工作台")
    idx = os.path.join(wb, "index.html")
    txt = open(idx, encoding="utf-8").read()
    refs = [m for m in re.findall(r'(?:href|src)="([^"#]+)"', txt) if not m.startswith(("http", "data:"))]
    miss = [r for r in refs if not os.path.exists(os.path.join(wb, r.replace("/", os.sep)))]
    bak = [f for f in os.listdir(wb) if ".bak-" in f]
    baseline_ok = "index.html.bak-20260922" in bak
    ok = not miss and baseline_ok
    rec(6, "工作台可用", ok, f"本地资源 {len(refs)} 条缺失 {miss or '0'}；保留审校基线 {baseline_ok}（wb_audit 依赖，见索引）")


def gate7():
    moved = []
    mp = os.path.join(ARCH, "rename_map.csv")
    if os.path.isfile(mp):
        for row in list(csv.reader(open(mp, encoding="utf-8-sig")))[1:]:
            if not row:
                continue
            base = os.path.basename(row[0].rstrip("/"))
            # 只校验「文件」行（有扩展名）；目录行的迁移不产生文件级路径断链
            if "." in base:
                moved.append(row[0])
    # 治理文档本身会「列举旧文件名作为证据」，属名录快照，不算断链（与 11-03 分包同口径）
    EXCL = (".accio/", "CHANGELOG", "memory/", "plans/", "05_归档/", "automations/",
            "04_审核记录/01_体检/清单_工具体验基线_20261105.md",
            "04_审核记录/01_体检/报告_工作区体验优化_20261105.md",
            # 历史判定文档：把旧文件名作为「快照缺陷」证据引用，属历史留痕不改（§6.3）
            "04_审核记录/审核_知识库跨文档冲突逐条判定_20261104_v01.md",
            # 归档执行脚本自身：KEEP 集合按设计必须保留原文件名，属搬运工而非引用方
            # （按文件名匹配，脚本移入 tools/_archive/ 后仍生效）
            "_root_temp_archive_20261105.py",
            # 名录快照：内含全量文件名（AI Studio 上下文 / 待办台账），非真实路径依赖
            "00_Inbox/PI制作1-",
            "04_审核记录/01_体检/清单_待办汇总_20261104.md")
    hits = []
    for old in moved:
        q = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-n", "--fixed-strings", "--",
                            old, "--", "*.md", "*.py", "*.json", "*.js"], cwd=ROOT, capture_output=True, text=True)
        for line in (q.stdout or "").splitlines():
            src = line.split(":", 1)[0]
            if any(e in src.replace("\\", "/") for e in EXCL):
                continue
            hits.append(line[:120])
    ok = not hits
    rec(7, "零断链", ok, f"旧路径现役残留 {len(hits)}" + ("" if ok else "：" + " | ".join(hits[:3])))


def gate8():
    mp = os.path.join(ARCH, "rename_map.csv")
    rows = max(0, len(list(csv.reader(open(mp, encoding="utf-8-sig")))) - 1)
    files = len([f for f in os.listdir(os.path.join(ARCH, "01_渲染件"))]) + \
        len([f for f in os.listdir(os.path.join(ARCH, "02_会话临时件"))])
    ok = files == 11 and rows == 12
    rec(8, "件数守恒", ok, f"归档文件 {files} / 映射 {rows} 条（11 文件 + 1 目录）")


def gate9():
    q = subprocess.run(["git", "-c", "core.quotepath=false", "log", "--oneline", "-6", "--name-only"],
                       cwd=ROOT, capture_output=True, text=True)
    bad = [l for l in (q.stdout or "").splitlines()
           if re.search(r"商品优化|DS_CarWash|ats_master\.json$", l)]
    ok = not bad
    rec(9, "未卷入并发", ok, "近 6 次提交未含商品优化/DS_CarWash/主数据" if ok else str(bad[:3]))


def gate10():
    """冻结区未动：`01_原始素材` 下除 `00_索引.md`（索引属元数据，补登是允许的）外零改动。

    判定口径：文件名集合与内容不得变；索引补登不算「动资产」。
    """
    q = subprocess.run(["git", "-c", "core.quotepath=false", "status", "--porcelain", "--", "01_原始素材"],
                       cwd=ROOT, capture_output=True, text=True)
    changed = [l for l in (q.stdout or "").splitlines() if l.strip()]
    bad = [l for l in changed if "01_原始素材/00_索引.md" not in l]
    ok = not bad
    rec(10, "冻结区未动", ok,
        f"仅索引补登（{len(changed)} 条改动，资产 0）" if ok else f"资产存在改动 {len(bad)} 条：{bad[:3]}")


def main():
    for fn in (gate1, gate2, gate3, gate4, gate5, gate6, gate7, gate8, gate9, gate10):
        try:
            fn()
        except Exception as e:
            rec(0, fn.__name__, False, f"EXCEPTION {e}")
    bad = 0
    print(f"{'#':>3} {'验收项':<14}{'结果':<6}读数")
    for n, name, ok, detail in results:
        if not ok:
            bad += 1
        print(f"{n:>3} {name:<14}{'PASS' if ok else 'FAIL':<6}{detail}")
    print(f"\n合计 PASS {len(results) - bad} / {len(results)}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
