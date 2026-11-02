---
name: repo-sync
description: 工作区云同步 SOP（GitHub 私有仓库）。当用户要求「同步 / 推送 / 备份到 GitHub」、本地编辑后需要同步远程、排查推送失败，或需要确认哪些文件该进仓库时使用。含远程地址、提交前三查、命令序列、脱敏红线与故障处理。
---

# 工作区云同步（repo-sync）

## 0. 本工作区固定信息

| 项 | 值 |
|---|---|
| 本地工作区 | `d:\MyData\projects\01-活跃项目\07_外贸业务` |
| 远程仓库（GitHub **Private**） | **`https://github.com/Cooper1307/ats-trade-workspace.git`**（账号 Cooper1307，2026-09-21 建仓） |
| 分支 | `main` |
| 凭证 | Windows 凭据管理器（Git Credential Manager）；首次推送需交互登录一次，勾选记住后免密 |
| 仓库策略 | **Git 只管文本 / 配置 / 可版本化资产**；图片、视频、音频、Office 二进制走同步盘（见 `.gitignore`） |
| 敏感值状态（2026-09-21 起） | 本人身份证 / 手机 / 银行卡**已脱敏入库**（6 处，形如 `5116**********6417`、`152****1307`、`6214 **** **** 3382`）；**原件在本地 `_私密_勿入库/原件备份_20260921/`（已 gitignore，永不入库）**；含脱敏前历史的旧仓库归档在 `.git_old_20260921/`（已 gitignore）。**后续同步若再出现本人敏感值，按同一口径处理并同步补进原件目录** |
| 大文件红线 | 单文件 ≤ 10MB 入库（GitHub 硬上限 100MB，超限推送必失败） |

## 1. 铁律（违反即事故）

1. **禁止 `git add -A` 盲提交**：先 `git status --porcelain` 看清单，再决定加什么；禁止在未查看清单的情况下全量提交。
2. **提交前三查**（缺一不可）：
   - 体积：暂存区有无 >10MB 文件
   - 敏感：身份证（`\d{17}[\dXx]`）、银行卡、SWIFT/IBAN、`api_key`/`password`/`token`/`Bearer`
   - 意外文件：`2.md`、`新建文本文档`、安装目录（如 `Acciowork installation/`）、压缩包（`*.zip`）
3. **commit 消息单行**（PowerShell 传多行中文会报 `string is missing the terminator`）；格式 `sync: YYYYMMDD 简述`。
4. **改 `.gitignore` 前先备份**，改完必须 `git check-ignore -v <文件>` 验证规则生效。
5. **永不 `push --force`**；远程有新提交时先 `git pull --rebase` 再推。
6. **敏感字段零容忍**：客户联系方式、身份证号在**首次推送前**就要处理干净 —— 注意 **git 历史也会随推送泄露**，一旦某个提交里有过敏感值，仅靠后续删除无效，必须重建仓库或重写历史。
7. 删除文件用 `os.remove`/`os.rmdir`，大批量用 `cmd /c rmdir /s /q`；`shutil.rmtree` 在本机 shim 下会失败。

## 2. 标准同步流程（每轮编辑后）

```powershell
cd "d:\MyData\projects\01-活跃项目\07_外贸业务"

# ① 看清单（core.quotepath=false 才显示中文文件名）
git -c core.quotepath=false status --porcelain

# ② 体积 + 敏感扫描（见 §3），有问题先停下报告用户

# ③ 暂存并逐级确认
git add -A
git diff --cached --stat

# ④ 单行提交
git commit -m "sync: 20260921 工作台 v1.0 与市场情报入库"

# ⑤ 推送
git push origin main
```

## 3. 提交前扫描（PowerShell 版）

```powershell
# 体积：暂存区里 >5MB 的文件
git diff --cached --name-only | ForEach-Object { if(Test-Path $_){ $i=Get-Item $_; if($i.Length -gt 5MB){ [PSCustomObject]@{MB=[math]::Round($i.Length/1MB,2); F=$_} } } }

# 敏感：身份证 / 手机号 / 银行卡 / 密钥
#   身份证（精确，必须带前后边界）：(^|[^0-9.])[0-9]{17}[0-9Xx]([^0-9]|$)
#     ⚠ 不可简写成 [0-9]{17}[0-9Xx]：JSON 高精度小数（汇率如 0.050135608334381826）会误命中，
#       2026-09-23 实测在 07_工作台/backup/*.json 上误报 20 行
#   手机号：1[3-9][0-9]{9}
#   银行卡：[0-9]{4} [0-9]{4} [0-9]{4} [0-9]{4}
#   密钥：(api[_-]?key|password|secret|bearer|token)[ ]*[:=]
```

## 4. 关联自动化（已配置，改动后不要重复创建）

| 时间 | 任务 | 说明 |
|---|---|---|
| 工作日 21:00 | 云端同步巡检 | 查改动 → 扫描 → 提交 → 推送；有敏感/超大文件只报告不提交 |
| 每周五 17:00 | 工作台数据导出提醒 | 检查 `07_工作台/backup/` 本周是否有新备份 |
| 每周日 10:00 | 本地磁盘备份提醒 | 提醒复制工作区到 D 盘备份目录 / 移动硬盘 |

## 5. 故障处理

| 现象 | 处理 |
|---|---|
| `Support for password authentication was removed` | 用 GCM 弹窗登录，或用 Personal Access Token 当密码 |
| `GH001: Large files detected` | 加入 `.gitignore` + `git rm --cached <file>`；未推送时 `git commit --amend` |
| 推送长时间无反应 | 凭证弹窗被前台挡住；在普通终端手动 `git push` 完成一次登录 |
| 误提交了敏感信息（已推送） | 立即改密码/吊销 token → 用 `git filter-repo` 重写历史或重建仓库 → 强制推送（需用户确认） |
| 想撤销最后一次提交 | `git reset --soft HEAD~1`（严禁 `--hard`） |

## 6. 用户侧待办

- [ ] 在 GitHub 新建 **Private** 仓库（不要勾 README/.gitignore），回填本文件 §0 的 `{{GITHUB_REPO_URL}}`
- [ ] 首次 `git push` 时在弹窗完成登录并勾选记住凭证
- [ ] 建议开启 GitHub 账号两步验证（私有仓库的唯一防线是账号本身）
