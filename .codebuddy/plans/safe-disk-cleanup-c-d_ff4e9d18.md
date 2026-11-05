---
name: safe-disk-cleanup-c-d
overview: "在不触碰任何实际业务数据（D:\\MyData 全树）和浏览器 Cookie 的前提下，安全清理 C: 与 D: 盘的“系统级安全垃圾”，回收空间解除两盘几乎满盘（C 仅余 ~141MB、D 仅余 ~621MB）的危机。采用 Windows 自带 DISM 组件清理 + 一个带硬排除清单的 PowerShell 脚本，逐类清理临时文件、回收站、Windows Update 下载缓存、浏览器缓存（仅缓存、不含 Cookie）。"
todos:
  - id: write-script
    content: 编写 safe-cleanup.ps1（内置 D:\MyData 与 Cookie 硬排除白名单），落盘到 D:\MyData\installations\scripts\
    status: completed
  - id: dism-clean
    content: "以管理员运行 DISM 组件存储清理（/startcomponentcleanup /resetbase）回收 C: 系统空间"
    status: completed
    dependencies:
      - write-script
  - id: run-script
    content: 以管理员运行脚本，清理临时文件/回收站/Update缓存/浏览器缓存(保Cookie)/缩略图/pip·nuget 缓存
    status: completed
    dependencies:
      - dism-clean
  - id: verify-report
    content: 校验释放空间并输出前后对比报告，确认无数据/Cookie 丢失
    status: completed
    dependencies:
      - run-script
---

## 用户需求

清理 C 盘与 D 盘的「安全垃圾」，在释放空间的同时，绝不丢失任何实际业务数据（尤其 D:\MyData 工作区全树）与浏览器 Cookie 等登录态文件。由 AI 自行选择最优、最稳妥的方案。

## 产品概述

一套面向 Windows 的安全磁盘清理方案：以系统自带工具（DISM + PowerShell）为主，不引入任何第三方清理软件，避免误删风险。核心机制是「显式白名单删除 + 硬排除清单守护」，确保只对已知安全的系统/缓存垃圾下手。

## 核心特性

- 回收 C 盘与 D 盘被安全垃圾占用的空间（当前 C 仅余约 141MB、D 仅余约 621MB，已极告急）
- 硬排除 D:\MyData 整个目录树，任何清理动作都不会触及工作区真实数据
- 硬排除浏览器 Cookie / 登录态 / 历史等文件，只清理缓存子目录，登录状态零损失
- 清理范围覆盖：Windows 组件存储、用户与系统临时目录、回收站、Windows Update 下载缓存、Delivery Optimization 缓存、缩略图缓存、浏览器缓存、pip/nuget 包缓存
- 每次删除前审计路径、全程写日志、结束输出释放空间前后对比报告，可回溯

## 技术栈选择

- 清理引擎：Windows 自带 `DISM`（组件存储清理）+ PowerShell 脚本（`Remove-Item` / `Clear-RecycleBin` / `Get-ChildItem`）
- 不安装任何第三方清理工具（避免未知删除行为），全部走系统受控接口
- 执行方式：因本环境命令层会剥离  `与 PowerShell 变量，清理逻辑必须落盘为脚本文件，再用 `powershell -File` 调用，既规避变量被吞，也便于把排除清单固化进文件

## 实现思路

采用「两阶段 + 硬守护」策略：

1. **阶段一 DISM 组件存储清理**：`dism /online /cleanup-image /startcomponentcleanup /resetbase`。这是系统托管、零数据/零 Cookie 风险的最大单笔空间回收来源（常达数 GB），且不会触碰用户文件。
2. **阶段二 脚本化安全删除**：一个自带「显式白名单 + 硬排除」的 PowerShell 脚本，仅对下列已知安全目标下手，且对每条路径做守卫判断后再删。

### 关键决策与取舍

- **为什么不用 cleanmgr GUI**：图形界面无法嵌入可审计的排除清单，也无法对 D:\MyData 做递归硬守护；脚本化可把「删什么 / 不删什么」写成代码，可复跑、可审计。
- **为什么浏览器只删缓存子目录**：Cookie 保存在 `User Data\Default\Cookies`、`Network\Cookies`、`Cookies-journal`、`Login Data`、`Web Data` 等文件，与 `Cache / Code Cache / GPUCache / Media Cache / Service Worker\CacheStorage` 是不同目录。脚本只递归删除缓存子目录名，天然绕开 Cookie；再叠加文件名/路径守卫做双保险。
- **D 盘保守策略**：D 盘主体是真实数据。除回收站（\$Recycle.Bin）外，D 盘不主动扫描未知目录；所有明确清理目标默认位于 C 盘用户/系统目录，D 盘仅通过回收站与显式白名单释放空间，最大限度保护数据。

### 性能与可靠性

- DISM 为系统原生，耗时主要取决于组件数量，通常数分钟，无额外开销。
- 脚本删除走 `Get-ChildItem -Force` 枚举后批量 `Remove-Item -Recurse -Force`，对大目录（如 SoftwareDistribution\Download）逐目录处理并在日志记字节数，避免一次性爆内存。
- 全程 `try/catch`，单文件/单目录失败不影响整体，错误写入日志。

## 实现要点（防回归）

- **硬排除清单（最高优先级守卫）**：任何待删路径若解析后位于 `D:\MyData\` 之下，或路径含 `Cookies` / `Login Data` / `Web Data` 且不在允许缓存子目录内，立即跳过并记日志。此守卫在删除函数入口统一生效，不依赖调用方自觉。
- **仅白名单可删**：删除函数只接受预定义的允许根（见下），不在清单内的路径一律不处理。
- **日志与报告**：脚本输出 `safe-cleanup-report.txt`（含每类释放字节数、总释放、跳过项），便于用户回滚核查。
- **权限**：DISM、Windows\Temp、Clear-RecycleBin 需管理员提权；脚本以「管理员 PowerShell」运行，并在开头检测 `[Security.Principal.WindowsIdentity]::GetCurrent()` 是否为 Admin，否则报错退出，不静默降权执行。

## 架构设计

```
[管理员 PowerShell]
   ├── DISM /startcomponentcleanup /resetbase   → 清理 C: 组件存储（系统托管，安全）
   └── powershell -File safe-cleanup.ps1
            ├── Safe-Remove(白名单路径)  → 守卫(排除 D:\MyData / Cookie) → Remove-Item + 记字节
            ├── Clear-RecycleBin -DriveLetter C,D
            └── 输出 safe-cleanup-report.txt + 前后空间对比
```

## 目录结构

```
D:\MyData\installations\scripts\
└── safe-cleanup.ps1   # [NEW] 安全清理主脚本。内置：①允许删除白名单根（用户Temp、C:\Windows\Temp、
                       #   SoftwareDistribution\Download、WER、DeliveryOptimization\Cache、缩略图db、
                       #   Chrome/Edge/Firefox 缓存子目录、pip/nuget 缓存）；②硬排除守卫（拒绝任何位于
                       #   D:\MyData 之下或匹配 Cookie/Login Data/Web Data 的路径）；③管理员权限检测；
                       #   ④逐类删除并累计字节；⑤调用 Clear-RecycleBin 清空 C/D 回收站；
                       #   ⑥生成 safe-cleanup-report.txt 与前/后可用空间对比。
```

## 关键清理白名单（脚本内固化）

- `C:\Users\Lenovo\AppData\Local\Temp\*`
- `C:\Windows\Temp\*`
- `C:\Windows\SoftwareDistribution\Download\*`
- `C:\ProgramData\Microsoft\Windows\WER\*`
- `C:\Users\Lenovo\AppData\Local\Microsoft\Windows\DeliveryOptimization\Cache\*`
- `C:\Users\Lenovo\AppData\Local\Microsoft\Windows\Explorer\thumbcache_*.db`
- 浏览器（仅缓存子目录）：`...\Chrome\User Data\*\Cache|Code Cache|GPUCache|Media Cache|Service Worker\CacheStorage`、`...\Edge\User Data\*\...`、`...\Mozilla\Firefox\Profiles\*\cache2|startupCache`
- `C:\Users\Lenovo\AppData\Local\pip\cache\*`、`...\NuGet\Cache\*`
- 回收站：`Clear-RecycleBin -DriveLetter C,D -Force`