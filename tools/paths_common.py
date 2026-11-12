# -*- coding: utf-8 -*-
"""脚本里写死的工作区路径，集中放这一处。

以前每个脚本各写一份 `BASE = "D:\\..."`，换台机器或工作区挪位置就全断。
现在从 `scope_common.project_root()` 拿根，其余按相对路径拼。

用法：
    import sys, os
    sys.path.insert(0, "tools 的绝对路径")   # 子目录里的脚本要先加到 tools 的路径
    from paths_common import ROOT, ARCHIVE_SUPERSEDED_MAP

2026-11-12 只接了 `archive_superseded_outward.py` 一处做样板。
其它写死路径（尤其 audio_slicer.py）只登记、先不改，见下方 KNOWN_HARDCODED。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scope_common import project_root

ROOT = project_root()

# 旧对外件停用归档（archive_superseded_outward.py 用）
ARCHIVE_SUPERSEDED_DIR = os.path.join(ROOT, "05_归档", "批次_20261104_旧对外件停用归档")
ARCHIVE_SUPERSEDED_MAP = os.path.join(
    ROOT, "04_审核记录", "98_临时产物", "_临时_旧对外件归档对照_20261104.tsv")

# 音频与转写（audio_slicer.py 用，当前只登记不接）
AUDIO_SOURCE_DIR = os.path.join(ROOT, "01_原始素材", "音频")
TRANSCRIPT_SLICE_DIR = os.path.join(ROOT, "00_Inbox", "转写切片")

# 已知仍写死在脚本里的路径。改它们会牵动一整组文件，需单独授权，本轮不动。
KNOWN_HARDCODED = (
    ("tools/09_构建与导出/archive_superseded_outward.py", "已接本模块"),
    (".codebuddy/scripts/audio_slicer.py",
     "DEFAULT_SRC / DEFAULT_OUT 写死，牵动转写切片 21 件整组归位"),
    ("tools/convert_02_avif.py", "指向商品优化批次的输出目录，并发会话在写"),
    ("tools/check_03_residue.py", "指向商品优化批次的图位目录，并发会话在写"),
    ("tools/audit_slot_gaps.py", "指向商品优化批次根目录，并发会话在写"),
    ("tools/05_图片视频/build_01_07_slots.py", "指向商品优化批次根目录，并发会话在写"),
)
