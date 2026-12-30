@echo off
rem Opens the control panel. Everything it does is in tools\control_panel.
setlocal
cd /d "%~dp0"

set "CHECK=import sys, tkinter; sys.exit(sys.version_info < (3, 9))"

py -3 -c "%CHECK%" >nul 2>&1
if not errorlevel 1 (
    start "" pyw -3 tools\control_panel
    exit /b 0
)
python -c "%CHECK%" >nul 2>&1
if not errorlevel 1 (
    start "" pythonw tools\control_panel
    exit /b 0
)

echo The control panel needs Python 3.9 or newer, and it isn't on this computer.
echo.
echo Get it from https://www.python.org/downloads/ and keep the installer's usual options.
echo Then open this file again.
echo.
pause
exit /b 1
