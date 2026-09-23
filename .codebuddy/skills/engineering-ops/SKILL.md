---
name: engineering-ops
description: 工程操作防坑铁律（Git / 命令行 / 工具调用）。本 skill 应在执行 git 提交/推送/回滚、修改 .gitignore 或配置文件、运行 PowerShell 命令、删除/重命名文件、以及任何涉及敏感信息扫描的工程操作时使用，避免重复踩坑浪费 token 与运行时间。
---

# 工程操作铁律（Git / 命令行 / 工具调用防坑）

> 实测踩坑经验固化，**所有平台（CodeBuddy / Qoder / Trae / Antigravity）都必须遵守**。执行任何工程操作（git、命令行、文件管理）前先过一遍本清单。

## Git 操作（提交 / 推送 / 配置）

1. **推送前必须三连预览**：`git status` → `git add -A` → `git diff --cached --stat` 逐级确认后再 commit/push；**重点检查 untracked 新增文件是否有意外文件**（如随手命名的 `.md`/`2.md`/`3.md`），发现异常先询问用户再继续，禁止直接 `git add -A` 后盲目提交。
2. **commit 消息必须单行**：PowerShell 中 `git commit -m` 传多行中文会报「string is missing the terminator」解析失败；一律用单行消息（或先写入临时文件再 `git commit -F`，用完即删）。
3. **提交前敏感信息扫描**：`git add` 前必须扫描 `sk-[A-Za-z0-9]{16,}` / `api_key` / `password` / `Bearer` / `token`，确认无密钥/凭证入库。
   **本项目额外扫描**：身份证号（18 位）、银行卡号、SWIFT Code、客户联系方式——对外仓库一律脱敏。
4. **改 .gitignore 前先备份**；`git add` 后确认 `.gitignore` 规则仍生效（用 `git check-ignore -v` 验证）。
5. **删除/重命名文件先确认磁盘真实状态**：IDE 未保存缓冲可能造成磁盘空壳（0 字节），删除/改名后内容可能无法恢复。

## 命令行 / 工具调用（Windows PowerShell）

6. **中文路径乱码**：PowerShell 传中文绝对路径会 GBK 乱码导致命令失败。
   本项目可行解法：`python -X utf8 (Resolve-Path "d:\...\07_*\script.py").Path`
7. **pip 不在 PATH**：用 `python -m pip`。
8. **PDF 解析**：用 PyMuPDF（`import fitz`）；`pypdf` / `pdfminer` 也可用；**`pdfplumber` 未安装**。
9. **工具结果复核**：`search_content` 对刚写入的内容可能受索引影响返回 0（误报），改用 `read_file` 复核确认；不要因一次空结果就重复搜索。

## 工具选型（优先通用 CLI，少写一次性脚本）

10. **通用 CLI 工具 > 一次性脚本**：通用 CLI 工具比每次写针对特定文件的一次性脚本**更稳**——**可复用、可批处理、不用每次造轮子**。
    - 接到任何"批量处理"任务，**先查本机是否已有现成 CLI 工具**；有则直接调用，**不写脚本**。
    - 确需封装时，把 CLI 命令包成**参数化可复用脚本**（如 `tools/img_1x1.ps1`），**不要写死具体路径/文件名**的一次性脚本。
    - 一次性脚本只用于 CLI 确实无法覆盖的场景，且**用完即删**。
11. **本机 CLI 工具清单见 `MEMORY.md`「本机可用工具链」**（ffmpeg / PyMuPDF / pandoc / ImageMagick / exiftool / jq 等），接活前先对照。
12. **两个易误判的假阳性**（盘点时别被坑）：
    - `convert` = Windows 自带**磁盘格式转换工具**（`C:\windows\system32\convert.exe`），**不是** ImageMagick，**禁用**。
    - `gm` = PowerShell 内置 `Get-Member` 别名，**不是** GraphicsMagick。
13. **非管理员装 CLI 工具**：本机无管理员权限，`choco install` 不可用；改用
    `winget install --id <id> --scope user --accept-source-agreements --accept-package-agreements --disable-interactivity`
    ⚠ 装完 PATH 不会自动进当前会话，需新开 shell，或当前会话执行：
    `$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")`

## 敏感信息扫描（提交 / 外发前）

14. **用 `git grep --cached` 扫暂存区，不要只靠 `search_content`**：
    `search_content`（底层 ripgrep）**默认跳过隐藏目录**（`.codebuddy/`、`.obsidian/` 等）→ 只扫可见目录会漏检（实测：第一次扫敏感值漏掉了 `.codebuddy/memory/` 里的一处手机号）。
    - 正确命令：`git grep --cached -I -n -E "pattern"`（`-I` 跳二进制，`--cached` **必须放在 pattern 之前**，否则报 `option '--cached' must come before non-option arguments`）
    - 常用模式：身份证 **`(^|[^0-9.])[0-9]{17}[0-9Xx]([^0-9]|$)`**（⚠ 不能简写为 `[0-9]{17}[0-9Xx]`：JSON 里的高精度数字如汇率 `0.050135608334381826` 会误命中 —— 2026-09-23 实测在备份 JSON 上误报 20 行）｜中国手机号 `1[3-9][0-9]{9}`｜银行卡 `[0-9]{4} [0-9]{4} [0-9]{4} [0-9]{4}`｜密钥 `(api[_-]?key|password|secret|bearer|token)[ ]*[:=]`
15. **Git 历史无法靠"后续删除"补救**：敏感值一旦进入任何一次提交，push 后永久留在历史里。发现得早（尚未 push）→ **重建仓库**是最省事的解法（把旧 `.git` 重命名为 `.git_old_YYYYMMDD` 并加进 .gitignore，再 `git init -b main` 重新提交，全程可逆、成本几秒）。
16. **脱敏要连隐藏目录一起查**：备份原件到 `_私密_勿入库/`（已 gitignore）后再改，保证可逆；改完用 `git grep --cached` 复扫确认零残留。
17. **`git add -A` 前必看体积**：本项目实测同一批待提交里同时躺着 `Acciowork installation/`（919MB）与 `03_distilled.zip`（759MB），盲提交必炸。规则：暂存区出现 >10MB 文件先停下问人。
