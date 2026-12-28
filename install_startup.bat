@echo off
set "SOURCE=%~dp0run_veronica.bat"
set "STARTUP=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Veronica.bat"
copy /Y "%SOURCE%" "%STARTUP%" >nul
echo.
echo Veronica will now start automatically when you sign in.
echo To stop this, delete Veronica.bat from the Startup folder.
echo.
pause
