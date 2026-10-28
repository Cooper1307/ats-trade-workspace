# `.accio/scripts/` · Accio 专用脚本

> 通用脚本仍在 `.codebuddy/scripts/`（如 `audio_slicer.py`）与 `.codebuddy/skills/*/scripts/`（如 `audit_filenames.py`、`fetch_ccpr.py`、`score_rfq.py`）。**不复制**。

## 什么放这里

只有满足以下之一的脚本才放本目录：

1. 只在 Accio 环境跑（依赖平台工具/路径约定）
2. 是 `.codebuddy` 脚本的**调用封装**（不复制逻辑，只做参数预置）
3. 一次性诊断脚本，用完即删

## 约定

- PowerShell 5.1：不支持 `&&` / `||`，用 `;` 或 `if ($?)`
- 文件写 UTF-8（`Set-Content -Encoding UTF8`）
- 路径含中文，调用外部 CLI 时注意引号与编码
- 删除走回收站，不用递归删除
- 批量操作前 dry-run，执行后做文件数守恒校验

## 当前状态

（空）——本目录暂无脚本。新增时在此登记：脚本名 / 用途 / 调用方式 / 是否可复用。
