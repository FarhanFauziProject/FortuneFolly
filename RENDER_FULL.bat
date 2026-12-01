@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
echo === Render video penuh 1920x1080 ===
python render_local.py full || (pause & exit /b)
echo === Tempel VO + SFX ===
python tools\campur_suara.py
echo.
echo Hasil: out\video_final.mp4  (gambar + VO + SFX)
pause
