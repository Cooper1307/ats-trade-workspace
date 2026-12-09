# 批次_20261203_污染清理 · 逐条归因

> 批次建立：2026-12-03 · 工具：`tools/pollution_scan.py --archive`（P1 自动）+ 手工 `git mv`（mk_kb 去重）
> 台账：`rename_map.csv`（12 行：11 件 P1 + 1 件 mk_kb）

## 组成

1. **`01_临时探针/`（11 件）**：pollution_scan P1「自己留的临时件」——`tools/_archive/_tmp_*` 调试残件 6、`tools/03_备份件/*.bak-*` 旧备份 3、`10_对外交付/ATS_Elevator_Catalog_2026/*.bak-20261022` 2。全部被 `.gitignore` 覆盖（`*.bak-*` 等），本就未入库，物理挪移仅台账留痕。零现役引用（pollution_scan 判定时已排除引用方）。
2. **`03_mk_kb去重/`（1 件）**：`tools/07_知识库与表格/mk_kb_kb_words.py` 与同目录 `mk_kb_words.py` MD5 全等（`d08ba253…`）。该重复对自 11-04 挂账（`04_审核记录/02_审核/交接_知识库冲突排查_新会话_20261104_v01.md:204`「决定是否清理」），**2026-12-03 用户拍板「删重复留一」**：留交接引用的现役名 `mk_kb_words.py`，重复件 `git mv` 入本批保留历史。

## 回滚
P1 件照 rename_map 移回原路径即可（原件未跟踪，移回即还原）；mk_kb 件 `git mv` 反向一条命令还原。
