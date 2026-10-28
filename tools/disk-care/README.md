# ATS DiskCare

Windows 磁盘清理与占用分析工具（本机 PowerShell 5.1，无需安装）。

## 快速使用

```powershell
# 1. 只扫描，不删（默认）
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\disk-care\DiskCare.ps1

# 2. 扫描 + 清理安全类别
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\disk-care\DiskCare.ps1 -Mode Clean

# 3. 找 C 盘最大的文件夹（用于人工判断）
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\disk-care\DiskCare.ps1 -Mode Analyze -Top 20
```

或双击 `Run-DiskCare.cmd`（不带参数=扫描，`Run-DiskCare.cmd clean`=清理，`analyze`=占用分析）。

## 参数

| 参数 | 说明 |
|---|---|
| `-Mode Scan\|Clean\|Analyze` | 默认 `Scan` |
| `-Categories a,b` | 只处理指定类别，默认取配置里 `level=1` 的全部 |
| `-IncludeRecycleBin` | 附带清空回收站（不可恢复，需显式开关） |
| `-KeepRecentHours N` | 覆盖"跳过最近 N 小时内修改的文件"的窗口 |
| `-AnalyzeRoot <path>` | Analyze 模式的根目录，默认 `C:\` |
| `-Top N` | Analyze 模式列出前 N 个文件夹，默认 15 |
| `-ConfigPath <path>` | 换一份配置 |

## 安全设计

- 只清配置里列出的路径，**永不触碰**桌面、文档、下载、图片、`Windows\Installer`、`WinSxS`、盘根目录。
- 删除的是类别目录下的**子项**，不删类别目录本身（避免某些程序因目录消失而报错）。
- 临时目录默认跳过最近 24 小时内的文件，防止删掉正在运行的程序正在用的临时文件。
- 跳过所有符号链接/联接点（`ReparsePoint`），不会跟着链接跑出目标范围。
- 每个类别的失败数单独记录，锁定中的文件只计数不报错中断。
- 目标路径反查保护：若解析结果等于盘根、用户主目录、`AppData`、桌面/文档/下载/图片，或目录内含 `.git`、或等于当前工作目录，一律 `SKIP` 不参与清理。用于防住 `%TEMP%` 被改成项目目录后 `-Mode Clean` 误删源码的情况。
- 每次运行落一份 JSON 日志到 `logs/`，含机器、系统、管理员状态、各类别前后字节数。

## 类别与风险等级

| 类别 | 等级 | 需要管理员 | 内容 |
|---|---|---|---|
| user-temp | 1 | 否 | 用户临时目录（保留 24h 内） |
| windows-temp | 1 | 是 | `C:\Windows\Temp` |
| browser-cache | 1 | 否 | Edge / Chrome / Firefox / Brave 缓存（不含 Cookie） |
| ide-cache | 1 | 否 | VS Code 缓存与日志 |
| thumbnail-cache | 1 | 否 | 资源管理器缩略图/图标缓存 |
| crash-dumps | 1 | 否 | 崩溃转储、Minidump、MEMORY.DMP |
| error-reporting | 1 | 否 | Windows 错误报告队列 |
| windows-update-cache | 1 | 是 | 更新下载缓存 |
| delivery-optimization | 1 | 否 | 传递优化缓存 |
| windows-logs | 1 | 是 | CBS / DISM 服务日志 |
| prefetch | 2 | 是 | 预读文件（可能让前几次启动变慢） |
| package-cache | 2 | 否 | npm / pip / yarn 下载缓存（重装依赖会重新下载） |

非管理员运行时，`requiresAdmin` 的类别会自动记为 0 删除、不中断。

## 已知边界

- 不清理 `C:\Windows\Installer`（删了会导致程序无法卸载/修复）。
- 不压缩 `WinSxS`（需管理员执行 `DISM /Online /Cleanup-Image /StartComponentCleanup /ResetBase`，本工具不代跑）。
- 不动休眠文件与页面文件（那是 `powercfg /h off` 和虚拟内存设置，属系统配置变更）。
- 不判断"哪个大文件夹可以删"，只给体积排序，删不删由人决定。

## 目录

```
tools/disk-care/
  DiskCare.ps1           主脚本
  disk-care.config.json  类别配置（可自行增删路径）
  Run-DiskCare.cmd       双击启动器
  logs/                  每次运行的 JSON 日志与占用报告
```
