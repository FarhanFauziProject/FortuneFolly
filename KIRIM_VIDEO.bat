@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
echo === Ambil versi terbaru ===
git pull --rebase --quiet
echo === Kecilkan video ===
python kecilkan.py || (pause & exit /b)
echo === Kirim video kecil ke GitHub untuk dicek Claude ===
git add qa\video_kecil.mp4
git -c user.name="Farhan" -c user.email="farhan@users.noreply.github.com" commit -q -m "QA: video kecil"
git push --quiet
echo.
echo Selesai. Bilang ke Claude: "video udah di-push".
pause
