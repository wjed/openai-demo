@echo off
setlocal
cd /d "%~dp0"
if /i "%~1"=="check" goto check
python.exe -I -B "%~dp0live_demo.py"
if errorlevel 1 (
  echo Live launcher unavailable. Open Presenter.html for the offline replay.
  pause
)
exit /b
:check
python.exe -I -B "%~dp0live_demo.py" --check
exit /b %errorlevel%
