# -*- coding: utf-8 -*-
"""00_Inbox 安全区「精细」文件名规范化（默认 dry-run，--apply 落盘）。
规则（真实优先，绝不丢可确认信息）：
 - 零信息垃圾名(UUID/O1CN/Hhash/image(N)/Alibaba目录页/裸哈希) -> <ctx>_<类型><NN>
 - 带日期的时间戳名(Snipaste/Weixin/ChatGPT/screencapture/ats-asset-screenshot) -> <ctx>_<类型>_<YYYYMMDD>_<NN>
 - 有意义名 + (N) 重复标记 -> 仅删除 (N)
 - 其余(有意义 PDF/zip/说明书等) -> 不动
范围：仅 00_Inbox 下安全子目录；在途(产品图片/商品优化/diego/发品)与红线(焊象/网页AI交付包)不碰。
refcheck 排除体检报告自身(自污染)。
"""
import os, re, sys, subprocess

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
REPORT_REL = r"04_审核记录\文件名体检_dryrun_20261103.md"
GO = "--apply" in sys.argv

# 安全子目录 -> 短上下文别名
DIRS = {
    r"00_Inbox\未整理": "未整理",
    r"00_Inbox\电梯维保淘宝供应商产品分类参考": "电梯维保供应商参考",
    r"00_Inbox\Fabian_Mercado资料_20261015": "Fabian_Mercado_20261015",
    r"00_Inbox\产品优化2026年10月22日 171104": "产品优化_20261022",
    r"00_Inbox\2026年10月22日fabian两个电梯pcb板物流填写信息": "fabian_PCB物流_20261022",
}

UUID = re.compile(r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}')
O1CN = re.compile(r'^O1CN')
HH = re.compile(r'^H[0-9a-fA-F]{16}', re.I)
IMGN = re.compile(r'^image\s*\(\d+\)\.', re.I)
ALIDIR = re.compile(r'alibaba manufacturer directory|suppliers,\s*manufacturers', re.I)
DUP = re.compile(r'\s*\(\d+\)(?=\.[^.]+$)')

def refcount(name):
    p = subprocess.run(["git", "-c", "core.quotepath=false", "grep", "-I", "-l",
                        "--fixed-strings", "--", name, "--", "*.md", "*.py"],
                       cwd=ROOT, capture_output=True, text=True)
    files = [x for x in (p.stdout or "").splitlines() if x.strip()]
    # 现役引用才算阻断；历史体检报告/归档副本/照录快照不算（改名不会破坏现役使用）
    EXCL = ('04_审核记录/', '05_归档/', '照录')
    live = []
    for x in files:
        xn = x.replace("\\", "/")
        if any(e in xn for e in EXCL):
            continue
        live.append(x)
    return len(live)

def extract_date(name):
    n = name
    m = re.search(r'(20\d{2})[-_]?(\d{2})[-_]?(\d{2})', n)
    if m:
        return f"{m.group(1)}{m.group(2)}{m.group(3)}"
    m = re.search(r'([A-Z][a-z]{2})\s+(\d{1,2}),\s*(20\d{2})', n)  # Sep 21, 2026
    if m:
        mon = {'Jan':'01','Feb':'02','Mar':'03','Apr':'04','May':'05','Jun':'06','Jul':'07','Aug':'08','Sep':'09','Oct':'10','Nov':'11','Dec':'12'}[m.group(1)]
        return f"{m.group(3)}{mon}{int(m.group(2)):02d}"
    return ''

def kind_of(name, ext):
    low = name.lower()
    if O1CN.match(name) or HH.match(name): return '货源图'
    if ALIDIR.search(name): return '平台页'
    if 'snipaste' in low or 'screencapture' in low or 'weixin' in low or 'chatgpt' in low: return '截图'
    if ext in ('.mp4','.webm','.mov','.avi'): return '参考视频'
    return '图'

def main():
    plan = []
    for rel, ctx in DIRS.items():
        d = os.path.join(ROOT, rel)
        if not os.path.isdir(d): continue
        seq = {}
        walk_files = []
        for cur, wdirs, files in os.walk(d):
            # 铁律：不碰活跃下载/网页另存目录（*_files/ 与 2/），只列不改
            wdirs[:] = [x for x in wdirs if not x.endswith('_files') and x != '2']
            for f in sorted(files):
                walk_files.append((cur, f))
        for cur, f in walk_files:
            p = os.path.join(cur, f)
            if not os.path.isfile(p): continue
            if os.path.getsize(p) == 0: continue
            ext = os.path.splitext(f)[1].lower()
            is_garbage = (UUID.match(f) or O1CN.match(f) or HH.match(f) or IMGN.match(f)
                          or ALIDIR.search(f) or 'snipaste' in f.lower() or 'screencapture' in f.lower()
                          or 'weixin image' in f.lower() or f.lower().startswith('chatgpt image'))
            if is_garbage:
                k = kind_of(f, ext); dt = extract_date(f)
                key = (k, dt); seq[key] = seq.get(key, 0) + 1
                nn = f"{seq[key]:02d}"
                base = f"{ctx}_{k}_{dt}_{nn}" if dt else f"{ctx}_{k}{nn}"
                new = base + ext
                plan.append((p, f, new, '垃圾名→中性'))
            else:
                m = DUP.search(f)
                if m:
                    new = DUP.sub('', f)
                    if new and new != f:
                        plan.append((p, f, new, '仅删(N)副本标记'))
    # 冲突消解 + refcheck
    used = set()
    final = []
    for p, old, new, why in plan:
        d = os.path.dirname(p)
        base, ext = os.path.splitext(new)
        cand = new; k = 1
        while cand in used or os.path.exists(os.path.join(d, cand)):
            cand = f"{base}_{k:02d}{ext}"; k += 1
        used.add(cand)
        rc = refcount(old)
        final.append((p, old, cand, why, rc))
    print(f"候选 {len(final)} 条；其中被外部引用(将跳过) {sum(1 for x in final if x[4])} 条")
    for p, old, new, why, rc in final:
        tag = f"REF{rc}" if rc else "ok  "
        print(f"  [{tag}] {old}  ->  {new}   ({why})")
    todo = [x for x in final if x[4] == 0]
    print(f"可安全改名: {len(todo)}")
    if not GO:
        print("[dry-run] 未改名"); return
    ok = skip = 0
    log = []
    for p, old, new, why, rc in todo:
        if not os.path.exists(p): print("  MISS", p); skip += 1; continue
        dst = os.path.join(os.path.dirname(p), new)
        if os.path.exists(dst): print("  SKIP_EXIST", dst); skip += 1; continue
        os.rename(p, dst); ok += 1
        rel = os.path.dirname(p).replace(ROOT + "\\", "").replace("\\", "/")
        log.append((rel, old, new))
    print(f"[apply] 改名 {ok}  跳过 {skip}")
    # 写执行记录
    logp = os.path.join(ROOT, r"04_审核记录\文件名体检_执行_20261103.md")
    with open(logp, "a", encoding="utf-8") as fh:
        fh.write("\n# 文件名体检执行记录（00_Inbox 安全区）20261103\n\n")
        fh.write(f"范围：未整理 / 电梯维保淘宝供应商产品分类参考 / Fabian_Mercado资料_20261015 / "
                 f"产品优化2026年10月22日 171104 / fabian两个pcb板物流填写信息\n"
                 f"规则：零信息垃圾名→中性名(保留日期)；有意义名只删(N)；受现役引用阻断者不改。\n"
                 f"结果：改名 {ok} 条、跳过 {skip} 条；被现役引用阻断 {sum(1 for x in final if x[4])} 条（如 双路驱动器说明书.pdf / Fabian Mercado(1).zip / O1CN 货源图）。\n\n")
        fh.write("| 目录 | 原名 | 新名 |\n|---|---|---|\n")
        for rel, old, new in log:
            fh.write(f"| {rel} | `{old}` | `{new}` |\n")
    print("[log]", logp)

if __name__ == '__main__':
    main()
