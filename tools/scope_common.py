# -*- coding: utf-8 -*-
"""哪些文件是「当时的记录」，哪些是「别碰的」。

这份清单以前散在好几个脚本里，各改各的，容易漏一处、也容易两边说法不一样。
现在放一处：ux_verify.py、pollution_scan.py、who_mentions.py 都从这里取。

加一条新规矩时改这个文件就够了，不用挨个脚本翻。
"""

import os

# 路径里带这些，就当是历史、快照、镜像或日志，不当作「现在还在用它」
HISTORY_MARKS = (
    ".accio/",                      # 另一套工具的镜像，跟着真源走
    ".workbuddy/", ".workbuddy-ai/",
    ".bgcheck_runs/", ".scheduled-workflows/", ".obsidian/",
    ".git_old_20260921/",
    ".codebuddy/plans/", ".codebuddy/audit/", ".codebuddy/memory/",
    ".codebuddy/CHANGELOG.md",
    "05_归档/",                     # 办完收进仓库的
    "04_审核记录/01_体检/",         # 整理报告，会列举旧文件名当证据
    "04_审核记录/02_审核/审核_知识库跨文档冲突逐条判定_20261104_v01.md",
    "07_工作台/backup/",
    "PI制作1-",                     # AI 上下文快照，里面是全量文件名（2026-11-07 已搬进 00_Inbox/03_参考与数据/，按文件名匹配，在哪都算）
    "CHANGELOG", "memory/", "plans/", "automations/",
    "_root_temp_archive_20261105.py",  # 搬运脚本自己，按设计要保留原文件名
    "tools/org_move_20261018.py",      # 当年的搬运脚本，路径映射表按设计保留旧写法
)

# 给按「前缀」判定的脚本用（pollution_scan 的 P7）
HISTORY_PREFIXES = HISTORY_MARKS

# 治理报告：会列举旧文件名当证据，按「历史留痕不改」的约定不动。
# 只给 who_mentions 分类用，不并入上面那份，免得改动 ux_verify / pollution_scan 的判定口径。
GOVERNANCE_MARKS = (
    "04_审核记录/整理_", "04_审核记录/方案_", "04_审核记录/报告_",
    "04_审核记录/引用存在性体检_", "04_审核记录/引用断链体检_",
    "04_审核记录/文件名体检_",
    "04_审核记录/03_报告与方案/整理_",  # 整理报告搬进 03_报告与方案 后，前缀多了中间层
    # 2026-11-12 补：同样的报告搬进子目录后，名字前缀仍是「方案_ / 报告_」，
    # 老规则只认根层 `04_审核记录/方案_`，漏判成「要跟着改」。
    "04_审核记录/03_报告与方案/方案_", "04_审核记录/03_报告与方案/报告_",
    # 2026-11-12 补：断链清单 CSV 会逐条列「失效路径」，测试用例会写字面量做断言，
    # 两者都在举例，不是真的引用了那个文件。不排掉会把自己造的文件误判成断链。
    "清单_P7断链三栏_", "tools/tests/",
)


def is_governance(rel):
    """是不是整理/体检类报告（只在分类提示里用，不影响检查判定）。"""
    return any(m in str(rel).replace("\\", "/") for m in GOVERNANCE_MARKS)


# 断链分类用的排除标记（2026-11-12 收进来，不再散在各个一次性脚本里）。
# 名录快照、照录件、状态基线里提到旧文件名是「当时的记录」。
# 注意：这只给 P7 断链分类用，不并入 HISTORY_MARKS——
# pollution_scan 的 P7 判定口径保持不变，别把真断链也排掉。
REFERENCE_SKIP_MARKS = (
    # 名录快照：整份文件就是把全部文件名列一遍
    "目录整理_", "改名_", "16_bilingual_glossary_kb.md",
    "ATS_KB_Publish_", "_临时_kb",
    # 状态基线与主数据
    "shop_status_", "data/ats_master.json",
    # 存档与备份
    "todo_archive.md", "CHANGELOG_archive.md", "AGENTS.full.md",
    "00_索引_存档.md",
    # 当年的一次性体检脚本与归档脚本
    "tools/refcheck_", "tools/01_一次性脚本/", "tools/_archive/",
    # 2026-11-12 补：这几类引用方按性质属「当时的记录」，但不在上面那些前缀里，
    # 曾被误判成「真要改」。只给断链分类用，不动搬文件时的引用判定。
    "04_审核记录/02_审核/审核_",
    "04_审核记录/04_悍象PA/",
    "11_单据/_历史/",
    "11_单据/DS_CarWash/00_索引_README.md",  # 迁出登记表，写的是迁移事实
)


def is_reference_skip(rel):
    """这条引用方要不要跳过（只给断链分类用，不影响 P7 判定）。"""
    p = str(rel).replace("\\", "/")
    return (is_history(p) or is_redline(p) or is_governance(p)
            or any(m in p for m in REFERENCE_SKIP_MARKS))


# 红线区：这些目录和清单里的东西一律不动，连「要不要改」都不用问
REDLINE_MARKS = (
    "_网页AI交付包_FBYS-HA_",
    "whatsapp聊天记录/",
    "焊象电葫芦继续优化-",
    "_私密_勿入库/",
    "01_原始素材/",                 # 只读原件仓库
)


def is_history(rel):
    """给一个相对路径，判断是不是当时的记录。"""
    return any(m in str(rel).replace("\\", "/") for m in HISTORY_MARKS)


def is_redline(rel):
    """给一个相对路径，判断是不是别碰的红线件。"""
    return any(m in str(rel).replace("\\", "/") for m in REDLINE_MARKS)


def project_root():
    """脚本都在 tools/ 下，往上两级就是工作区根。"""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
