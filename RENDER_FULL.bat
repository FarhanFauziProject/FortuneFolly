@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
echo === Render video penuh 1920x1080 ===
python render_local.py full
echo.
echo Hasil: out\video_full.mp4
pause
