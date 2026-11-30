@echo off
echo Creation du raccourci "Comptabilite Sculpteur" sur le bureau...
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0creer_raccourci.ps1" -Dossier "%~dp0"
echo.
echo Termine. Un raccourci avec le logo est maintenant sur ton bureau.
pause
