# -*- coding: utf-8 -*-
"""目录 10 件上限治理：只读复测超限台账 + 自动豁免分类。"""
import os

ROOT = r"D:\MyData\projects\01-活跃项目\07_外贸业务"
SKIP_DIR_NAMES = {'.git', '.git_old_20260921', 'node_modules', '__pycache__',
                  '.obsidian', '.accio', '.codebuddy', '.workbuddy', '.workbuddy-ai',
                  '.workctl_tmp', '.bgcheck_runs', '.scheduled-workflows',
                  '.buyer-execution-hooks'}
FROZEN_TOP = {'01_原始素材'}
RED_LINE_TOP = {'_私密_勿入库'}

def exempt(top, rel):
    """返回豁免理由；空串=可治理候选。"""
    if top in FROZEN_TOP:
        return '冻结区(只读原件 / 图集路径依赖)'
    if top in RED_LINE_TOP:
        return '红线(gitignore 脱敏区)'
    if top.startswith('.'):
        return '隐藏运行态(工具/平台数据，gitignore)'
    parts = rel.replace('\\', '/').split('/')
    low = '/'.join(parts).lower()
    if any(p.endswith('_files') for p in parts):
        return '网页另存(文件名=链接依赖)'
    if any(p == '2' for p in parts):
        return '网页另存 2/(文件名=链接依赖)'
    if '_source' in parts or 'img' in parts and '_source' in low:
        return '语雀导出源图(路径依赖)'
    for k in ('_解压', '_qc', '_历史', 'references', 'backup', 'cache',
              'run_manifests', 'output_showcase', '_产物', 'saved_resource'):
        if k in parts:
            return '运行态/资源/历史容器(不逐层治理)'
    if 'whatsapp聊天记录' in rel:
        return '红线(被 chat-voice-mirror 按路径引用)'
    if '_网页AI交付包_FBYS-HA' in rel or '焊象电葫芦继续优化' in rel:
        return '红线(禁改名禁移动)'
    if rel.startswith('05_归档'):
        return '归档批次制(rename_map.csv 倒查依赖)'
    if rel.startswith('名片'):
        return '强耦合单元(html/css/png 相对引用)'
    if rel.startswith('08_生图工作流\\machinery_asset_engine'):
        return 'Python 扁平导入(需包化重构，非移动)'
    if rel.startswith('AccioWork_MVP'):
        return '历史归档域红线(勿在此目录增删)'
    return ''

def main():
    rows = []
    for cur, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIR_NAMES]
        rel = os.path.relpath(cur, ROOT)
        if rel == '.':
            continue
        n = len(files)
        if n <= 10:
            continue
        top = rel.split(os.sep)[0]
        rows.append((top, rel, n, exempt(top, rel)))
    rows.sort(key=lambda x: (x[0], -x[2]))

    from collections import defaultdict
    by_top = defaultdict(lambda: [0, 0, 0, 0])  # dirs, files, exempt_dirs, exempt_files
    for top, rel, n, why in rows:
        by_top[top][0] += 1
        by_top[top][1] += n
        if why:
            by_top[top][2] += 1
            by_top[top][3] += n

    print('=== 分域台账（超10件目录 / 涉及文件 / 其中豁免 / 可治理）===')
    print(f'{"域":<22}{"目录":>6}{"文件":>8}{"豁免目录":>10}{"候选目录":>10}{"候选文件":>10}')
    for top in sorted(by_top, key=lambda k: -(by_top[k][1] - by_top[k][3])):
        d, f, ed, ef = by_top[top]
        print(f'{top:<22}{d:>6}{f:>8}{ed:>10}{d-ed:>10}{f-ef:>10}')
    tot = [sum(v[i] for v in by_top.values()) for i in range(4)]
    print(f'{"合计":<22}{tot[0]:>6}{tot[1]:>8}{tot[2]:>10}{tot[0]-tot[2]:>10}{tot[1]-tot[3]:>10}')

    print('\n=== 可治理候选（按文件数降序，前 60）===')
    cand = [r for r in rows if not r[3]]
    for top, rel, n, _ in sorted(cand, key=lambda x: -x[2])[:60]:
        print(f'  {n:>4}  {rel}')
    print(f'\n候选合计 {len(cand)} 目录 / {sum(r[2] for r in cand)} 文件')

if __name__ == '__main__':
    main()
