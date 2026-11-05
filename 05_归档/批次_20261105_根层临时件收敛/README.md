# 批次_20261105_根层临时件收敛

> 执行日期：2026-11-05 · 原则：**只移不删**，逐条可倒查（`rename_map.csv`）。

## 背景

2026-11-04 商品优化/发品线的并发会话在**工作区根目录**留下 36 个未跟踪的临时运行件（`_edit_*`、`_q_*`、`_r_*`、`_v_*`、`_batch46_*`、一次性 `.py`），违反 `AGENTS.md` §二「根层白名单」。并发会话已静默 >15 小时（2026-11-05 14:50 实测近 60 分钟零写入），故收敛。

## 本批处理（33 件）

| 分组 | 件数 | 内容 |
|---|---:|---|
| `01_编辑载荷与图片清单/` | 13 | `_edit_tpl_*.json`、`_edit_faq_*.json`、`_edit_title_*.json`、`_edit_img_*.json`、`_del_imgs_*.json`、`_r_imgs_*.json`、`_editplan_resume_*.json` |
| `02_查询与结果快照/` | 14 | `_q_*.json`、`_r_*.json`、`_v_*.json`（阿里后台查询与结果抓取） |
| `03_一次性脚本/` | 5 | `_batch46_report.py`、`_draft_gap_scan.py`、`_draft_keys_check.py`、`_mk_del_payloads.py`、`_redact_stub.py` |
| `04_汇总与台账/` | 1 | `_batch46_summary.json` |

## 保留在根层（3 件，不移动）

| 文件 | 原因 |
|---|---|
| `_dl_assets_20261104.ps1` | 被 `.codebuddy/automations/github/memory.md` 引用 |
| `_editplan_drafts_20261104.json` | 同上 |
| `drafts-findings.txt` | 被 `04_审核记录/审核_知识库跨文档冲突逐条判定_20261104_v01.md` 与 automation memory 引用 |

## 守恒与追溯

- 逐条映射见同目录 `rename_map.csv`（原路径 / 新路径 / 分组 / 时间）。
- **零删除**；如需恢复，按映射表移回根目录即可。
- 本批不含业务正本，均为运行中间产物。

## 后续

- 根层未跟踪件由 36 → **3**（均被现役引用）。
- 建议：后续并发会话的 `_*` 临时件统一落 `_tmp/`（7 天 TTL），不再散落根目录。
