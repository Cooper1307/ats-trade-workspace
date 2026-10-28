# ============================================================
# C 盘安全清理脚本  (clean_c_drive.ps1)
# 用途：清理可安全删除的 C 盘垃圾，释放空间。
# 运行方式：右键 →「使用 PowerShell 运行」并选择「以管理员身份运行」，
#           或在管理员终端执行：powershell -ExecutionPolicy Bypass -File 本脚本路径
# 安全范围：仅清理系统临时文件 / 回收站 / 崩溃转储 / Windows 自带清理工具。
# 不含：个人文档、下载、图片、OneDrive 同步目录（误删会丢数据或删云端文件）。
# ============================================================

# --- 管理员自检 ---
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Write-Host "⚠ 请以【管理员身份】运行此脚本，否则部分清理（Windows 目录/组件存储）会失败。" -ForegroundColor Yellow
    Write-Host "右键本文件 → 以管理员身份运行 PowerShell，再执行：powershell -ExecutionPolicy Bypass -File `"$PSCommandPath`"" -ForegroundColor Yellow
    pause
    exit 1
}

function FreeSpaceGB { return [math]::Round((Get-PSDrive C).Free / 1GB, 2) }
function Fmt($b){ if ($b -ge 1GB) { return "{0:N2} GB" -f ($b/1GB) } else { return "{0:N1} MB" -f ($b/1MB) } }

$bBefore = FreeSpaceGB
Write-Host ("=== 清理前 C 盘剩余: {0} GB ===" -f $bBefore) -ForegroundColor Cyan

# --- 0. 二次确认，防误跑 ---
$ans = Read-Host "即将清理 C 盘临时文件/回收站/崩溃转储并运行 Windows 磁盘清理，是否继续？(Y/N)"
if ($ans -notmatch '^[Yy]') { Write-Host "已取消。" ; exit 0 }

# --- 1. 清空回收站（所有驱动器）---
Write-Host "`n[1/6] 清空回收站..." -ForegroundColor Green
try { Clear-RecycleBin -DriveLetter C -Force -ErrorAction Stop; Write-Host "    回收站已清空" } catch { Write-Host ("    回收站清理跳过: {0}" -f $_.Exception.Message) }

# --- 2. 清空用户临时目录 %TEMP% ---
Write-Host "[2/6] 清理用户临时目录 ($env:TEMP)..." -ForegroundColor Green
try {
    $del = Get-ChildItem $env:TEMP -Recurse -Force -ErrorAction SilentlyContinue
    $n = 0
    foreach ($it in $del) { try { Remove-Item $it.FullName -Recurse -Force -ErrorAction SilentlyContinue; $n++ } catch {} }
    Write-Host ("    已尝试删除 {0} 个临时项" -f $n)
} catch { Write-Host "    跳过" }

# --- 3. 清空 C:\Windows\Temp ---
Write-Host "[3/6] 清理 C:\Windows\Temp ..." -ForegroundColor Green
try {
    Get-ChildItem "C:\Windows\Temp" -Recurse -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "    完成"
} catch { Write-Host "    跳过" }

# --- 4. 清空崩溃转储 CrashDumps ---
Write-Host "[4/6] 清理崩溃转储目录..." -ForegroundColor Green
$cd = "C:\Users\$env:USERNAME\AppData\Local\CrashDumps"
if (Test-Path $cd) { try { Remove-Item "$cd\*" -Recurse -Force -ErrorAction SilentlyContinue; Write-Host "    已清理 $cd" } catch { Write-Host "    跳过" } }
else { Write-Host "    无崩溃转储目录" }

# --- 5. Windows 磁盘清理（自带工具，安全自动清 Windows 更新缓存等）---
Write-Host "[5/6] 运行 Windows 磁盘清理 (cleanmgr /verylowdisk)..." -ForegroundColor Green
Write-Host "    这步会跑 1~3 分钟，请稍候..."
try { Start-Process -FilePath "cleanmgr.exe" -ArgumentList "/verylowdisk" -Wait -ErrorAction Stop; Write-Host "    完成" } catch { Write-Host ("    跳过: {0}" -f $_.Exception.Message) }

# --- 6. 组件存储清理（WinSxS，常可回收数 GB；仅删被取代的旧版本，安全）---
Write-Host "[6/6] 清理 Windows 组件存储 (DISM StartComponentCleanup)..." -ForegroundColor Green
try { DISM.exe /Online /Cleanup-Image /StartComponentCleanup /NoRestart | Out-Null; Write-Host "    完成" } catch { Write-Host "    跳过" }

$bAfter = FreeSpaceGB
Write-Host ("`n=== 清理后 C 盘剩余: {0} GB  (释放约 {1} GB) ===" -f $bAfter, [math]::Round($bAfter - $bBefore, 2)) -ForegroundColor Cyan
Write-Host "`n提示：若空间仍紧张，大头通常在 ① OneDrive 同步目录 ② C:\Program Files 安装的程序 ③ 个人下载/视频。"
Write-Host "     这些请手动处理（不要把 OneDrive 文件夹当垃圾删，会同步删除云端文件）。"
pause
