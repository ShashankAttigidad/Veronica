@echo off
setlocal
cd /d "%~dp0"
title Veronica - Install Everything

echo ==========================================================
echo   Veronica - Full Installer
echo ==========================================================
echo.
echo This installs Python, Chrome, project packages, and checks setup.
echo Do not run as Administrator unless Winget asks for it.
echo.

where winget >nul 2>nul
if errorlevel 1 goto NO_WINGET

echo [1/5] Installing Python 3.12 if needed...
winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements --silent
if errorlevel 1 echo       Python install was skipped or failed. Checking for an existing Python.

echo.
echo [2/5] Installing Google Chrome if needed...
winget install --id Google.Chrome -e --accept-source-agreements --accept-package-agreements --silent
if errorlevel 1 echo       Chrome install failed. Install it manually from https://www.google.com/chrome/

goto FIND_PYTHON


:NO_WINGET
echo Winget was not found on this PC.
echo Install these manually, then run this file again:
echo.
echo   Python 3.12: https://www.python.org/downloads/
echo   Google Chrome: https://www.google.com/chrome/
echo.
start "" "https://www.python.org/downloads/"
start "" "https://www.google.com/chrome/"
pause
exit /b 1


:FIND_PYTHON
echo.
echo [3/5] Locating Python...

set "PY="
for %%P in (
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    "%ProgramFiles%\Python312\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    "%ProgramFiles%\Python311\python.exe"
    "%LOCALAPPDATA%\Programs\Python\Python310\python.exe"
    "%ProgramFiles%\Python310\python.exe"
    "C:\Python312\python.exe"
    "C:\Python311\python.exe"
    "C:\Python310\python.exe"
) do (
    if not defined PY if exist "%%~P" set "PY=%%~P"
)

if not defined PY (
    for /f "delims=" %%P in ('py -3.12 -c "import sys; print(sys.executable)" 2^>nul') do (
        if not defined PY set "PY=%%P"
    )
)

if not defined PY (
    for /f "delims=" %%P in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do (
        if not defined PY set "PY=%%P"
    )
)

if not defined PY (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        if not defined PY set "PY=%%P"
    )
)

if not defined PY (
    echo Python was not found. Install Python 3.12 manually from:
    echo https://www.python.org/downloads/
    start "" "https://www.python.org/downloads/"
    pause
    exit /b 1
)

echo       Using Python: %PY%


:MAKE_VENV
echo.
echo [4/5] Creating virtual environment and installing packages...

"%PY%" -m venv .venv
if errorlevel 1 goto VENV_FAILED

".venv\Scripts\python.exe" -m pip install --upgrade pip setuptools wheel
if errorlevel 1 goto PIP_FAILED

".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto PIP_FAILED


:CHECK
echo.
echo [5/5] Checking setup...

".venv\Scripts\python.exe" check_setup.py
if errorlevel 1 goto CHECK_FAILED

echo.
set /p ADDSTART=Add Veronica to Windows startup? (Y/N):
if /I "%ADDSTART%"=="Y" (
    echo.
    echo Adding Veronica to startup...
    call install_startup.bat
)

echo.
echo ==========================================================
echo   Install complete.
echo   Start Veronica with: run_veronica.bat
echo ==========================================================
pause
exit /b 0


:VENV_FAILED
echo.
echo Failed to create the virtual environment.
echo Try installing Python 3.12 manually and run this file again.
pause
exit /b 1

:PIP_FAILED
echo.
echo Package installation failed. Check your internet connection and try again.
pause
exit /b 1

:CHECK_FAILED
echo.
echo Setup check did not pass. Follow the messages above and install the missing item.
pause
exit /b 1
