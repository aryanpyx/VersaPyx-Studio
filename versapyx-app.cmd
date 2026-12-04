@echo off
setlocal
set ROOT=%~dp0
cd /d "%ROOT%"
if exist "%ROOT%VersaPyxStudio.exe" (
  start "" "%ROOT%VersaPyxStudio.exe" %*
) else (
  "%ROOT%.venv\Scripts\pythonw.exe" -m engine.desktop_app %*
)
