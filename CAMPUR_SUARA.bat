@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
echo === Ambil versi terbaru ===
git pull --rebase --quiet
echo === Campur suara (SFX asli + VO kalau ada vo.mp3) ke video terakhir ===
python tools\campur_suara.py || (pause & exit /b)
echo.
echo Hasil: out\video_final.mp4  - tonton, lalu KIRIM_VIDEO.bat kalau mau dicek Claude.
pause
