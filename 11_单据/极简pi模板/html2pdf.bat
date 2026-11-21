@echo off
rem HTML to PDF via Edge headless. Usage: drag an .html file onto this .bat
rem Chinese-path workaround: render to an ASCII temp name, then rename in place.
setlocal EnableDelayedExpansion
set "EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" (
  echo [ERROR] Edge not found. Open the HTML in a browser and print to PDF instead.
  pause
  exit /b 1
)
if "%~1"=="" (
  echo [ERROR] Drag an .html file onto this bat.
  pause
  exit /b 1
)

set "SRC=%~1"
set "DIR=%~dp1"
set "NAME=%~n1"

rem 1) copy source to ASCII temp name in same dir (Edge fails on CJK output paths)
set "TMPHTML=%DIR%__tmp_print.html"
copy /y "%SRC%" "%TMPHTML%" >nul
set "TMPPDF=%DIR%__tmp_print.pdf"
if exist "%TMPPDF%" del "%TMPPDF%" >nul

rem 2) render
"%EDGE%" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="%TMPPDF%" "%TMPHTML%"

rem 3) rename pdf to the real (possibly Chinese) name
if exist "%TMPPDF%" (
  copy /y "%TMPPDF%" "%DIR%%NAME%.pdf" >nul
  del "%TMPPDF%" >nul
  echo [OK] PDF saved: "%DIR%%NAME%.pdf"
) else (
  echo [ERROR] Export failed - Edge did not produce the PDF.
  endlocal
  pause
  exit /b 1
)

rem 4) cleanup temp html
del "%TMPHTML%" >nul
endlocal
