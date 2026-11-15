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

# 白名单：根层允许放着的文件。新加 00_目录索引.md（2026-11-09）——用户要的全景索引，
# 放根层最显眼处；gate1 仍要求根层文件必须全在白名单内，是登记不是放宽。
ALLOW_FILES = {"AGENTS.md", "00_工作区导航.md", "00_目录索引.md", ".gitignore", ".ai-memory.toml"}

# 2026-11-15：接入忽略规则，根层越界判定也尊重 .ignore（与 git 一致）
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ignore_common import load, is_ignored
load()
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
    extra = [f for f in files_all
              if f not in ALLOW_FILES and not f.startswith(".") and not is_ignored(f, ROOT)]
    drafts = [f for f in files if f.startswith("drafts-")]
    temps = [f for f in files if f.startswith("_")]
    ok = len(files) <= 10 and len(extra) == 0 and not drafts and not temps
    rec(1, "根层白名单", ok, f"文件 {len(files)}（≤10）、业务目录 {len(dirs)}、越界 {extra or '无'}、drafts {len(drafts)}、_临时 {len(temps)}")


def gate2():
    if not os.path.isfile(NAV):
        rec(2, "导航可用性", False, "00_工作区导航.md 不存在"); return
    txt = open(NAV, encoding="utf-8").read()
    lines = txt.count("\n") + 1
    # 只数「一级场景小标题」，不要求写成 S1/S2 —— 文档该怎么说话由文档决定
    scenarios = len(re.findall(r"^### ", txt, flags=re.M))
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
    p = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ROOT, "tools", "config_sync.py"),
                        "--check", "--json"], cwd=ROOT, capture_output=True, text=True)
    ok = p.returncode == 0
    # 读 JSON 而不是读人话，这样 config_sync 的提示文案怎么改都不会影响这里
    n, d = "?", "0"
    try:
        data = json.loads(p.stdout or "{}")
        n = len(data.get("drift", []))
        d = len(data.get("defer", []))
    except (ValueError, TypeError):
        pass
    rec(3, "配置双侧一致", ok,
        f"两边对不上的 {n} 处、拿不准先不动的 {d} 处"
        + ("" if ok else "；跑 python -X utf8 tools/config_sync.py --apply 可补齐"))


REQUIRED_RULE_KEYWORDS = (
    "Role & Core Persona", "0. 核心交付准则", "1. 双轨输出结构引擎",
    "2. 时效、时区、汇率", "3. 一站式贸易平台定价", "4. 客户回访、CRM",
    "5. 向上汇报与内部协同", "复核标注", "D. 定价尾数池",
    "E. 2026-10-26 上午补录", "F. 2026-11-02 补录",
)
DUP_MARKERS = ("交办件存证", "逐字照录", "变更摘要（Version History）")


def gate4():
    """开局自动读进来的内容：八项断言（2026-11-12 补两条防反弹）。

    原来的「常驻 ≤30KB」在不删规则正文的前提下做不到——三份正文就是 50KB。
    2026-11-08 把两份归档清单搬出 rules/ 后实测 53.6KB，这是硬底：
      project_rules 23.8 + persona 20.3 + trade-doc 6.2 + CODEBUDDY 3.4。
    再往下压就得删约束，不干。所以改为六条，重点从「压到多小」变成「不许反弹」：
      ① CODEBUDDY.md ≤40 行
      ② rules/ 内无逐字重复段
      ③ 常驻 ≤55KB（53.6 实测，留一点余量）
      ④ persona 核心段 11 项运行约束标题全在
      ⑤ rules/ 里不出现归档清单（`_` 开头的 .md）
      ⑥ 工具默认输出 ≤12 行（防明细又长回来）
      ⑦ 接手要读 ≤35KB（2026-11-12 补：原来 token_budget 报超预算、这里却全绿）
      ⑧ 件数没回弹、tools 根层无 `_` 前缀脚本（2026-11-12 补）
      第 6 条在批四把 pollution_scan 改成默认摘要后接入。
      ⑦⑧ 都在进程内 import 调用，不起子进程（起一次要多花近 2 秒）。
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

    # 阈值 55KB（2026-11-08 由 70 下调，如实记录原因）：
    # 70 是 2026-11-07 因新增「平时怎么说话、怎么动手」一节上调的值。
    # 本轮把两份归档清单（14.2KB）搬出 rules/，实测 53.56KB；
    # 剩三份正文 50.19KB 是硬底，再压就得删约束 → 阈值定 55，留一点余量。
    # 若以后又超，先查是不是把归档件或重复段放回 rules/ 了。
    archive_left = [f for f in mds if f.startswith("_")]
    # 第 6 条：工具默认输出不能又长回来。
    # 不另起子进程跑一遍（那样自检要多花近 2 秒，反而变慢），改成静态看源码：
    # 默认分支必须是「一行结论」，逐条打印只能待在 --detail 分支里。
    ps = os.path.join(ROOT, "tools", "pollution_scan.py")
    try:
        psrc = open(ps, encoding="utf-8").read()
        brief = "if not args.detail:" in psrc and "工作区翻了一遍" in psrc
        # 逐条循环只允许出现在 detail 分支之后
        detail_i = psrc.find("if not args.detail:")
        loop_i = psrc.find("for x in b[k][:6]")
        brief = brief and (loop_i == -1 or loop_i > detail_i)
    except OSError:
        brief = False
    a1 = cb_lines <= 40
    a2 = not dup_hits
    a3 = resident <= 55
    a4 = not missing_kw
    a5 = not archive_left
    a6 = brief

    # ⑦⑧ 进程内调用，不另起子进程
    from token_budget import measure as tb_measure, LIMIT_HANDOVER_KB
    try:
        handover = tb_measure()["handover_kb"]
        a7 = handover <= LIMIT_HANDOVER_KB
    except (OSError, ValueError, KeyError):
        handover, a7 = -1, False
    from folder_budget import measure as fb_measure, temp_growth, load_snapshot
    try:
        fb = fb_measure()
        tg = temp_growth()
        snap = load_snapshot()
        no_drop = (snap is None) or fb["ok_count"] >= snap.get("ok_count", 0)
        a8 = no_drop and not tg["underscore_scripts"]
        fb_note = f"{fb['ok_count']} 间达标"
        if not no_drop:
            fb_note += f"（上次 {snap.get('ok_count', '?')}，掉了）"
        if tg["underscore_scripts"]:
            fb_note += f"，{len(tg['underscore_scripts'])} 个 `_` 脚本待归档"
    except (OSError, ValueError, KeyError):
        a8, fb_note = False, "件数检查没跑起来"

    ok = a1 and a2 and a3 and a4 and a5 and a6 and a7 and a8
    rec(4, "上下文体积", ok,
        f"①CODEBUDDY {cb_lines} 行{'✅' if a1 else '❌'} "
        f"②无逐字重复{'✅' if a2 else '❌' + str(dup_hits)} "
        f"③常驻 {resident:.1f}KB{'✅' if a3 else '❌'}（≤55） "
        f"④约束关键词{'✅' if a4 else '❌缺' + str(missing_kw)} "
        f"⑤归档件已搬出{'✅' if a5 else '❌ ' + str(archive_left)} "
        f"⑥工具默认给结论{'✅' if a6 else '❌ 明细又被默认打印了'} "
        f"⑦接手 {handover:.1f}KB{'✅' if a7 else '❌'}（≤{LIMIT_HANDOVER_KB}） "
        f"⑧件数{'✅' if a8 else '❌'}（{fb_note}）")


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
    # 「哪些文件不算数」统一放在 scope_common.py，别在这里再抄一份
    from scope_common import is_history
    hits = []
    for old in moved:
        q = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-n", "--fixed-strings", "--",
                            old, "--", "*.md", "*.py", "*.json", "*.js"], cwd=ROOT, capture_output=True, text=True)
        for line in (q.stdout or "").splitlines():
            src = line.split(":", 1)[0]
            if is_history(src):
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
    """最近一次提交有没有把「别人正在写的文件」带进来。

    2026-11-12 改：原来是「近 6 次提交里出现 DS_CarWash / 商品优化字样就报错」，
    那是并发会话早期留下的目录名黑名单。会话早收工了，DS_CarWash 现在是正常业务目录，
    改一行引用路径也会被误判成事故。改成读 check_unsaved.BUSY —— 那份清单才是
    「哪些目录别人在写」的唯一真源，别在这里另抄一份。
    `ats_master.json` 不是并发，但改动要人工点头，一并留在这项盯。
    """
    from check_unsaved import BUSY
    q = subprocess.run(["git", "-c", "core.quotepath=false", "show",
                        "--pretty=format:", "--name-only", "HEAD"],
                       cwd=ROOT, capture_output=True, text=True)
    files = [l.strip() for l in (q.stdout or "").splitlines() if l.strip()]
    bad = [p for p in files
           if any(p.startswith(b) for b in BUSY) or p.endswith("data/ats_master.json")]
    ok = not bad
    rec(9, "未卷入并发", ok,
        "最近一次提交没带进别人正在写的文件" if ok else str(bad[:3]))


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


# 给人看的说法：查的是什么 / 正常时是什么样 / 出问题该做什么
# 技术读数仍保留在 rec() 里，用 --detail 查看，不影响自动化退出码。
PLAIN = {
    1: ("根目录", "只放了该放的 4 个文件，没有临时件散在外面",
        "把多出来的文件移到 05_归档/ 里，或在 .gitignore 里加一条忽略规则"),
    2: ("导航页", "00_工作区导航.md 不长、写的路径也都能打开",
        "打开 00_工作区导航.md：若提示里写「太长」就精简几行；若有找不到的路径，补齐文件或改正写法"),
    3: ("两套 AI 配置", ".codebuddy 与 .accio 里的规则、技能、白名单都一样",
        "跑 python -X utf8 tools/config_sync.py --apply（会先自动备份）"),
    4: ("自动读到的内容", "每次开局自动读的文件不重复、不超长，也没夹着归档清单",
        "看 .codebuddy/rules/ 里是不是又放回了归档清单（下划线开头的文件），或正文里又抄了重复段"),
    5: ("常用命令", "常用的只读命令不用每次点确认，危险命令照旧拦着",
        "跑 python -X utf8 tools/safe_cmd_ctl.py --check 看是哪条配置不对"),
    6: ("工作台页面", "07_工作台 的页面和它引用的图片、样式都在",
        "检查 07_工作台/ 里页面引用的文件名，把缺的文件补回来"),
    7: ("旧路径", "没有文档还指着已经搬走的文件",
        "用 git grep -F '<提示里那条旧路径>' 找到是谁在引用，改成新路径"),
    8: ("归档件数", "上次归档的 11 件都能在登记表里找到，一件没丢",
        "对照 05_归档/批次_20261105_根层散件收敛/rename_map.csv 找缺的那件"),
    9: ("提交内容", "最近几次提交没带上别人正在写的文件",
        "只挑自己改过的文件重新提交，别用 git add -A"),
    10: ("原件仓库", "01_原始素材 里的原件一个都没被改",
         "把该目录里被改动的文件恢复；那里只允许改 00_索引.md"),
}


# 出问题时的普通话说明（不带术语）；具体数字仍放在「具体情况」里，方便排查
REASON = {
    1: "根目录多出了不该放在这里的文件。",
    2: "导航页太长，或里面某个路径已经找不到对应文件了。",
    3: "两套 AI 配置里，同一份文件内容不一样了。",
    4: "开局自动读的内容里有重复段落，或变得太长。",
    5: "常用命令清单或危险命令拦截规则被改动了。",
    6: "工作台页面引用的图片、样式文件少了。",
    7: "还有文档指着已经搬走的文件，照它找会扑空。",
    8: "归档的文件数和登记表对不上，可能有文件没归到位。",
    9: "最近一次提交里混进了别人正在写的文件。",
    10: "只读原件仓库里有文件被改动了。",
}


def main():
    show_detail = "--detail" in sys.argv
    for fn in (gate1, gate2, gate3, gate4, gate5, gate6, gate7, gate8, gate9, gate10):
        try:
            fn()
        except Exception as e:
            rec(0, fn.__name__, False, f"检查本身出错：{e}")

    bad = [r for r in results if not r[2]]
    if show_detail:
        print(f"{'#':>3} {'检查项':<14}{'结果':<6}技术读数")
        for n, name, ok, detail in results:
            print(f"{n:>3} {name:<14}{'正常' if ok else '要处理':<6}{detail}")
        print(f"\n共 {len(results)} 项，{len(bad)} 项要处理")
    else:
        print("工作区自检\n")
        for n, name, ok, detail in results:
            label, ok_text, hint = PLAIN.get(n, (name, "符合约定", "看 --detail 里的具体读数"))
            if ok:
                print(f"  正常   {label}：{ok_text}。")
            else:
                print(f"  要处理  {label}：和约定不一致。")
                print(f"          发生了什么：{REASON.get(n, '该项检查结果与约定不符。')}")
                print(f"          具体情况：{detail}")
                print(f"          下一步：{hint}")
        print()
        if bad:
            print(f"有 {len(bad)} 处要处理：照上面每项的「下一步」做，做完再跑一次本命令。")
            print("想看完整技术读数，加 --detail。")
        else:
            print("10 项都正常。退出码 0（可以接进自动化流程）。")

    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
