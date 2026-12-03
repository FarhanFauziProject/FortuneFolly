@echo off
cd /d "%~dp0"
echo === Ambil versi terbaru dari GitHub ===
git pull --rebase
pause
