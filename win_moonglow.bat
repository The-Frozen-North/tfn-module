@echo off
setlocal
cd /d "%~dp0"

set "MOONGLOW_DIR=%CD%\.tools\moonglow"
set "MOONGLOW_EXE=%MOONGLOW_DIR%\moonglow.exe"

if /i "%~1"=="update" goto download
if exist "%MOONGLOW_EXE%" goto run

:download
echo Downloading the latest Moonglow Toolset...
powershell -NoProfile -ExecutionPolicy Bypass -File "tools\install_moonglow.ps1" -Destination "%MOONGLOW_DIR%"
if errorlevel 1 goto failed

:run
start "" "%MOONGLOW_EXE%" --user-dir "%CD%" "%CD%"
endlocal
exit /b 0

:failed
echo.
echo Could not download the Moonglow Toolset. Check your internet connection and try again.
pause
exit /b 1
