# -*- coding: utf-8 -*-
# PowerShell 一键手动同步与状态检查脚本

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$EnginePy = Join-Path $ScriptDir "sync_engine.py"

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "   Skills 跨平台双向同步与一致性核查工具 (Accio <-> CodeBuddy)" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

if (Get-Command python -ErrorAction SilentlyContinue) {
    python $EnginePy
} else {
    Write-Error "未检测到 Python 运行环境，请检查 PATH 设置。"
}
