@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "options="
if /i "%~1"=="--test" set "options=--no-browser"
set "runtime=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist "%runtime%" (
    "%runtime%" analysis.py %options%
) else (
    python analysis.py %options%
)
if errorlevel 1 (
    echo Analysis failed. Check the error above.
    pause
    exit /b 1
)
echo Analysis complete.
exit /b 0
