@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
git pull --rebase --quiet
echo.
echo === AGEN FortuneFolly ===
echo Biarkan jendela ini terbuka. Claude akan memberi tugas (render, cek, kirim video) lewat GitHub.
echo Untuk berhenti: tutup jendela ini.
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File tools\agen.ps1
pause
