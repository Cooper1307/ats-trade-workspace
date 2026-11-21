# -*- coding: utf-8 -*-
"""
asset-filename-guard · 文件名体检脚本

扫描素材目录，识别乱名(UUID / Snipaste / O1CN / 平台哈希 / screencapture /
Weixin / 阿里抓取冗余 / (1)重复标记 / ATS资产截图) 与半成品(.download/.crdownload)，
给出"内容无关"的命名提案。

默认 dry-run（只报告，不落盘）；加 --apply 才真正改名（内置安全校验）。

用法:
  python -X utf8 audit_filenames.py [--root <路径>] [--apply]
"""
import os
import re
import argparse

DEFAULT_ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务\01_原始素材"

UUID_RE = re.compile(
    r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}')
HHASH_RE = re.compile(r'^H[0-9a-fA-F]{16,}')
DUP_RE = re.compile(r'(?: |\()\d+\)\.')  #  " (1)." 或 "(1)." 浏览器重复下载标记
# 网页打印标题（浏览器"打印为 PDF"会拿页面 <title> 当文件名）
WEBPRINT_RE = re.compile(
    r'alibaba manufacturer directory|suppliers,\s*manufacturers,\s*exporters', re.I)
PARTIAL_EXT = ('.download', '.crdownload')

# 2026-11-15 修：按扩展名给中性类型词，不再一律叫「图NN」。
# 旧版把 .docx / .json / .mp3 / .mp4 全提成「图01」，还从祖先目录名里
# 拼出「飞书名片」「头像」「货源图」这类臆测语义，违反本技能铁律 1（真实优先）。
KIND_BY_EXT = {
    "image": (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg", ".avif"),
    "audio": (".mp3", ".wav", ".m4a", ".aac", ".flac"),
    "doc":   (".doc", ".docx", ".pdf", ".md", ".txt", ".markdown"),
    "sheet": (".xls", ".xlsx", ".csv", ".tsv"),
    "data":  (".json", ".cfg", ".xml", ".yaml", ".yml"),
    "video": (".mp4", ".mov", ".avi", ".mkv", ".webm"),
    "pack":  (".zip", ".rar", ".7z"),
    "web":   (".html", ".htm", ".mhtml"),
}
KIND_LABEL = {
    "image": "图", "audio": "录音", "doc": "文档", "sheet": "表",
    "data": "数据", "video": "视频", "pack": "包", "web": "网页",
    "other": "文件",   # 未列出的扩展名一律归「文件NN」，绝不兜底成「图NN」
}


def kind_of(ext):
    """扩展名 → 类型键。"""
    ext = (ext or "").lower()
    for k, exts in KIND_BY_EXT.items():
        if ext in exts:
            return k
    return "other"


def measured_stamp(path):
    """文件实测日期：取 mtime；取不到用系统当天。绝不从目录名抄日期。"""
    import datetime
    try:
        return datetime.date.fromtimestamp(os.path.getmtime(path)).strftime("%Y%m%d")
    except OSError:
        return datetime.date.today().strftime("%Y%m%d")


def propose_name(path: str, kind: str, seq: int, stamp: str) -> str:
    """内容无关的中性名：类型词 + 序号 + 实测日期。

    只用可确认的信息（文件自己的扩展名、修改日期、同目录序号），
    不带任何祖先目录词，不推断文件内容。
    """
    ext = os.path.splitext(path)[1].lower()
    return "%s%02d_%s%s" % (KIND_LABEL[kind], seq, stamp, ext)


# 取上下文时跳过的祖先名（这些不算"有意义产品上下文"）：
# 项目路径前缀 + 顶层杂类目录 + 下载目录名
CONTEXT_SKIP = {'D:', 'MyData', 'projects', '01-活跃项目', '07_外贸业务',
                '01_原始素材', '产品发布素材', '图片清晰化', '未整理', '混乱', '2'}


def has_partial(dirpath):
    """目录内是否直接含半成品下载文件"""
    try:
        with os.scandir(dirpath) as it:
            for e in it:
                if e.is_file() and e.name.lower().endswith(PARTIAL_EXT):
                    return True
    except OSError:
        return False
    return False


def meaningful_context(dirpath):
    """从 dirpath 向上收集有意义祖先（自底向上），取最近两层（自顶向下）拼接。
    无有意义祖先时回落为空串（由类型占位独立成名）。"""
    parts = [p for p in dirpath.split(os.sep) if p]
    chain = []
    for name in reversed(parts):
        if name in CONTEXT_SKIP or name.isdigit() or name.endswith('_files'):
            continue
        if re.match(r'^\d{4}年\d{1,2}月\d{1,2}日$', name):  # 日期文件夹
            continue
        chain.append(name)
    if not chain:
        return ''
    # chain 为自底向上；取最深两层并翻成自顶向下
    top_down = chain[:2][::-1]
    ctx = '_'.join(top_down)
    # 上下文若与类型占位同名（如"截图"+"截图"），空置避免冗余
    return ctx


def classify(name):
    """返回 (kind, reasons, suggested_type)"""
    lower = name.lower()
    ext = os.path.splitext(name)[1].lower()
    reasons = []
    if ext in PARTIAL_EXT:
        return 'PARTIAL', reasons, None
    if UUID_RE.match(name):
        reasons.append('UUID')
    if 'snipaste' in lower:
        reasons.append('Snipaste截图')
    if 'O1CN' in name:
        reasons.append('阿里云/淘宝哈希')
    if HHASH_RE.match(name):
        reasons.append('平台哈希H')
    if 'screencapture' in lower:
        reasons.append('浏览器截图')
    if 'weixin' in lower:
        reasons.append('微信图')
    if 'buy product on alibaba' in lower:
        reasons.append('阿里抓取冗余')
    if 'ats-asset-screenshot' in lower:
        reasons.append('ATS资产截图')
    if WEBPRINT_RE.search(name):
        reasons.append('网页打印标题')
    if DUP_RE.search(name):
        reasons.append('重复标记(1)')
    if not reasons:
        return 'GOOD', reasons, None
    # 2026-11-15 修：类型词只由文件自己的扩展名决定，不从文件名或目录名猜内容。
    # 旧版这里写死「截图 / 货源图 / 平台页 / 图」，导致 .docx/.mp3/.json 全叫「图」。
    t = KIND_LABEL[kind_of(ext)]
    return 'BAD', reasons, t


def resolve_name(path, kind, start_n, used):
    """从 start_n 起递增找第一个不冲突（未占用且磁盘不存在）的中性名。"""
    dirpath = os.path.dirname(path)
    stamp = measured_stamp(path)
    n = start_n
    while True:
        cand = propose_name(path, kind, n, stamp)
        if cand not in used and not os.path.exists(os.path.join(dirpath, cand)):
            used.add(cand)
            return cand
        n += 1


def main():
    ap = argparse.ArgumentParser(description='文件名体检（asset-filename-guard）')
    ap.add_argument('--root', default=DEFAULT_ROOT, help='扫描根目录')
    ap.add_argument('--apply', action='store_true', help='实际改名（默认仅报告）')
    ap.add_argument('--report', default='', help='把映射表写成 Markdown 文件（仅 dry-run 时有效）')
    ap.add_argument('--log', default='', help='实际改名时把结果写成 UTF-8 日志（old->new / 跳过 / 缺失）')
    args = ap.parse_args()

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print('根目录不存在:', root)
        return

    active_dirs = []          # 被剪枝/跳过的下载目录（只列不改）
    bad_rows = []
    good_count = 0
    partial_count = 0
    skipped_active = 0        # 活跃目录内未被改名的非半成品文件
    seq = {}                  # (dir, type) -> 序号

    for cur, dirs, files in os.walk(root):
        # 剪枝：明确的下载/另存目标目录，不进入
        keep = []
        for d in list(dirs):
            if d.endswith('_files') or d in {'2'}:
                active_dirs.append(os.path.join(cur, d))
                continue
            keep.append(d)
        dirs[:] = keep

        cur_has_partial = has_partial(cur)
        if cur_has_partial and not (os.path.basename(cur).endswith('_files')
                                    or os.path.basename(cur) in {'2'}):
            # 本目录直接含半成品（活跃下载中），其文件只列不改名
            active_dirs.append(cur)

        context = meaningful_context(cur)
        for f in files:
            kind, reasons, t = classify(f)
            if kind == 'PARTIAL':
                partial_count += 1
                continue
            if kind == 'GOOD':
                good_count += 1
                continue
            if cur_has_partial:
                skipped_active += 1
                continue
            key = (cur, t)
            seq[key] = seq.get(key, 0) + 1
            ext = os.path.splitext(f)[1].lower()
            bad_rows.append((os.path.join(cur, f), f, context, t, ext, seq[key], '+'.join(reasons)))

    # 解析最终名：同目录内序号自动避让（含已存在文件与本次已占用）
    # 2026-11-15 修：按扩展名的类型键算中性名；context（祖先目录词）不再进文件名。
    used = set()
    resolved = []
    for (path, old, context, t, ext, start_n, reasons) in bad_rows:
        new = resolve_name(path, kind_of(ext), start_n, used)
        resolved.append((path, old, new, reasons, t))

    print("根:", root)
    print("GOOD=%d  BAD=%d  PARTIAL(跳过)=%d  活跃目录跳过=%d  活跃目录内未改名=%d"
          % (good_count, len(bad_rows), partial_count, len(active_dirs), skipped_active))

    if active_dirs:
        print("\n=== 活跃下载目录（不处理，只列）===")
        for d in active_dirs:
            print("  ", d)

    print("\n=== BAD 清单（原 -> 新 / 特征 / 类型）===")
    for path, old, new, reasons, t in resolved:
        print("  [%s] %s  ->  %s" % (reasons, old, new))
        print("       %s" % path)

    if args.report:
        try:
            with open(args.report, 'w', encoding='utf-8') as fh:
                fh.write("# 文件名体检映射表（dry-run，未落盘）\n\n")
                fh.write("根: `%s`\n\n" % root)
                fh.write("- GOOD=%d  BAD=%d  PARTIAL(跳过)=%d  活跃目录跳过=%d  活跃目录内未改名=%d\n\n"
                         % (good_count, len(bad_rows), partial_count, len(active_dirs), skipped_active))
                if active_dirs:
                    fh.write("## 活跃下载目录（只列不改）\n\n")
                    for d in active_dirs:
                        fh.write("- `%s`\n" % d)
                    fh.write("\n")
                fh.write("## 重命名映射表（BAD，共 %d 条）\n\n" % len(resolved))
                fh.write("| # | 原文件名 | 新文件名 | 特征 | 类型 | 路径 |\n")
                fh.write("| --- | --- | --- | --- | --- | --- |\n")
                for i, (path, old, new, reasons, t) in enumerate(resolved, 1):
                    fh.write("| %d | `%s` | `%s` | %s | %s | `%s` |\n"
                             % (i, old, new, reasons, t, path))
            print("\n[report] 已写入:", args.report)
        except OSError as e:
            print("\n[report] 写入失败:", e)

    if not args.apply:
        print("\n[dry-run] 未改名。加 --apply 才落盘。")
        return

    ok = skip = miss = 0
    log_lines = []
    for path, old, new, reasons, t in resolved:
        dst = os.path.join(os.path.dirname(path), new)
        if not os.path.exists(path):
            log_lines.append("MISS\t%s\t%s" % (old, path)); miss += 1; continue
        if os.path.getsize(path) == 0:
            log_lines.append("SKIP0\t%s\t%s" % (old, path)); skip += 1; continue
        if os.path.exists(dst):
            log_lines.append("SKIP_EXIST\t%s\t%s" % (new, path)); skip += 1; continue
        try:
            os.rename(path, dst)
        except OSError as e:
            log_lines.append("ERR\t%s\t%s\t%s" % (old, new, path)); skip += 1; continue
        log_lines.append("OK\t%s\t%s\t%s" % (old, new, path)); ok += 1
    summary = "\n[apply] 成功 %d  跳过 %d  缺失 %d" % (ok, skip, miss)
    print(summary)
    for ln in log_lines:
        print(ln)
    if args.log:
        try:
            with open(args.log, 'w', encoding='utf-8') as fh:
                fh.write("# 改名执行日志\n\n%s\n\n" % summary.strip())
                fh.write("| 结果 | 原文件名 | 新文件名 | 路径 |\n")
                fh.write("| --- | --- | --- | --- |\n")
                for ln in log_lines:
                    p = ln.split('\t')
                    if p[0] == 'OK':
                        fh.write("| OK | `%s` | `%s` | `%s` |\n" % (p[1], p[2], p[3]))
                    else:
                        fh.write("| %s | `%s` | — | `%s` |\n" % (p[0], p[1], p[2]))
            print("\n[log] 已写入:", args.log)
        except OSError as e:
            print("\n[log] 写入失败:", e)


if __name__ == '__main__':
    main()
