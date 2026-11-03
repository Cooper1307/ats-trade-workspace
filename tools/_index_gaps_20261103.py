# -*- coding: utf-8 -*-
"""只列「真正需要索引」的业务目录缺口 + 04_审核记录命名不合规清单（只读）。"""
import os, re

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
FROZEN = {'01_原始素材', '05_归档'}
# 这些目录类型不需要建索引（冻结/资产/历史/QC/解压/资源）
NO_NEED = ('_source', '_files', '_解压', '_历史', '_qc', '_临时', 'references',
           'assets', 'img', 'cache', 'output_showcase', 'run_manifests',
           'saved_resource', 'skills', 'tools', '代理', '渲染抽帧', 'CAD提取',
           '外传版本', '旧稿')
SKIP = {'.git', '.git_old_20260921'}

def need_index(rel):
    low = rel.replace('\\', '/')
    if any(k in low for k in NO_NEED):
        return False
    return True

def main():
    print("=== 真正需要索引的业务子目录（有文件、无 00_索引.md）===")
    gaps = []
    for t in sorted(os.listdir(ROOT)):
        p = os.path.join(ROOT, t)
        if not os.path.isdir(p) or t.startswith('.') or t in FROZEN:
            continue
        for cur, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in SKIP and not d.endswith('_files') and d != '2']
            if cur == p:
                continue
            rel = cur.replace(ROOT + "\\", "")
            if files and need_index(rel) and not os.path.exists(os.path.join(cur, '00_索引.md')):
                gaps.append((rel, len(files)))
    gaps.sort(key=lambda x: -x[1])
    for rel, n in gaps:
        print(f"  {n:4d}  {rel}")
    print(f"  合计 {len(gaps)} 个需补索引")

    print("\n=== 04_审核记录 命名不合规（无 8 位日期 / 无 _审核 后缀）===")
    d = os.path.join(ROOT, '04_审核记录')
    for f in sorted(os.listdir(d)):
        fp = os.path.join(d, f)
        if os.path.isfile(fp) and f.lower().endswith('.md'):
            if f == '00_索引.md': continue
            bad = []
            if not re.search(r'20\d{2}[-_]?\d{2}[-_]?\d{2}', f): bad.append('无日期')
            if '审核' not in f and not f.startswith('报告_') and not f.startswith('整理_') and not f.startswith('方案_') and not f.startswith('文件名体检') and not f.startswith('清单_') and not f.startswith('联网核查'):
                bad.append('无类型前缀')
            if bad:
                print(f"  [{'+'.join(bad)}] {f}")

if __name__ == '__main__':
    main()
