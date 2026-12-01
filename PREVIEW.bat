@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
echo === Render preview cepat (15 fps) ===
python render_local.py preview
echo.
echo Hasil: out\preview.mp4
pause
