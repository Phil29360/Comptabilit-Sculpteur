@echo off
setlocal
set "APPDIR=%~dp0"
if "%APPDIR:~-1%"=="\" set "APPDIR=%APPDIR:~0,-1%"
echo Creation du raccourci "Comptabilite Sculpteur" sur le bureau...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0creer_raccourci.ps1" -Dossier "%APPDIR%"
echo.
pause
