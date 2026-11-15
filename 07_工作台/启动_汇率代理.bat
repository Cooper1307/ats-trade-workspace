@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo ============================================================
echo  ATS 工作台 - 中国货币网汇率中间价本地代理
echo ============================================================
echo  数据源 : 中国货币网 chinamoney.com.cn (CFETS 官方)
echo  监听   : 127.0.0.1:8787  (仅本机，不对局域网开放)
echo  用途   : 给 07_工作台/index.html 的汇率区提供官方中间价
echo.
echo  启动后回到工作台点汇率区「刷新」；关掉本窗口即停止。
echo  不启动也能用工作台，汇率会自动降级并明确标注来源。
echo ============================================================
echo.
python -X utf8 ".codebuddy\skills\fx-chinamoney\scripts\fx_proxy.py" --host 127.0.0.1 --port 8787
echo.
echo 代理已退出（或 Python 不在 PATH）。按任意键关闭窗口。
pause >nul
