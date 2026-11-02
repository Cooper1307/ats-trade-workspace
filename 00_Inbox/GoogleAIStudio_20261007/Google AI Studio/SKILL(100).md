---
name: engineering-ops
description: 工程操作防坑铁律（Git / 命令行 / 工具调用）。本 skill 应在执行 git 提交/推送/回滚、修改 .gitignore 或配置文件、运行 PowerShell 命令、删除/重命名文件、以及任何涉及敏感信息扫描的工程操作时使用，避免重复踩坑浪费 token 与运行时间。
---

# 工程操作铁律（Git / 命令行 / 工具调用防坑）

> 本工作区实测踩坑经验固化，**所有平台（CodeBuddy / Qoder / Trae / WorkBuddy）都必须遵守**。执行任何工程操作（git、命令行、文件管理）前先过一遍本清单。

## Git 操作（提交 / 推送 / 配置）

1. **推送前必须三连预览**：`git status` → `git add -A` → `git diff --cached --stat` 逐级确认后再 commit/push；**重点检查 untracked 新增文件是否有意外文件**（如随手命名的 `.md`/`2.md`/`3.md`），发现异常先询问用户再继续，禁止直接 `git add -A` 后盲目提交；**大量删除（D 状态多）或仅部分文件待提交时，改用 `git add <明确路径>`，勿用 `git add -A`**。
2. **commit 消息必须单行**：PowerShell 中 `git commit -m` 传多行中文会报「string is missing the terminator」解析失败；一律用单行消息（或先写入临时文件再 `git commit -F`，用完即删）。
3. **提交前敏感信息扫描**：`git add` 前必须用 search_content 扫描 `sk-[A-Za-z0-9]{16,}` / `api_key` / `password` / `Bearer` / `token`，确认无密钥/凭证入库（memory、models 类配置尤需检查）。
4. **改 .gitignore 前先备份**；`git add` 后确认 `.gitignore` 规则仍生效（用 `git check-ignore -v` 验证）。
5. **删除/重命名文件先确认磁盘真实状态**：IDE 未保存缓冲可能造成磁盘空壳（0 字节），删除/改名后内容可能无法恢复（详见记忆教训）。

## 命令行 / 工具调用（Windows PowerShell）

6. **中文路径乱码**：PowerShell 传中文绝对路径会 GBK 乱码导致命令失败；优先用相对路径 `python tools\xxx.py`（shell 默认在项目根），或使用 IDE 工具直接读文件。
7. **工具结果复核**：`search_content` 对刚写入的内容可能受索引影响返回 0（误报），改用 `read_file` 复核确认；不要因一次空结果就重复搜索。
