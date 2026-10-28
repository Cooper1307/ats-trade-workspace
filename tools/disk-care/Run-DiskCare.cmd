@echo off
rem ATS DiskCare launcher
rem   Run-DiskCare.cmd            -> scan only
rem   Run-DiskCare.cmd clean      -> scan + clean safe categories
rem   Run-DiskCare.cmd analyze    -> top folders on C:
setlocal
set "SCRIPT=%~dp0DiskCare.ps1"
set "MODE=%~1"
if "%MODE%"=="" set "MODE=Scan"
if /i "%MODE%"=="clean" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -Mode Clean
) else if /i "%MODE%"=="analyze" (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -Mode Analyze
) else (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT%" -Mode Scan
)
echo.
pause
