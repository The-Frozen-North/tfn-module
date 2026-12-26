@echo off
setlocal DisableDelayedExpansion
set "entry=%~dp0integrations\roleweaver\automate.py"
if defined RW_PYTHON goto explicit
if defined VIRTUAL_ENV if exist "%VIRTUAL_ENV%\Scripts\python.exe" (
    set "RW_PYTHON=%VIRTUAL_ENV%\Scripts\python.exe"
    goto explicit
)
where py.exe >nul 2>&1
if not errorlevel 1 (
    py -3 -B -u "%entry%" %*
    goto finish
)
set "RW_PYTHON=python"
:explicit
"%RW_PYTHON%" -B -u "%entry%" %*
:finish
set "result=%errorlevel%"
if "%result%"=="9009" echo Install Python 3.12 or newer, or set RW_PYTHON to python.exe. 1>&2
exit /b %result%
