@echo off
title Skills Cross-Platform Auto-Sync Daemon
echo ======================================================================
echo   Skills Cross-Platform Auto-Sync Daemon
echo   CodeBuddy (.codebuddy\skills) ^<--^> Accio (.accio\skills) ^<--^> AgentCore
echo ======================================================================
echo.
python "%~dp0sync_engine.py" --watch
pause
