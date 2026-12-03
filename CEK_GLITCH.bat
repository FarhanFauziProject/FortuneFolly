@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
echo === Ambil versi terbaru ===
git pull --rebase --quiet
echo === Render 1 gambar per shot untuk cek glitch ===
python render_local.py sheet || (pause & exit /b)
if not exist qa mkdir qa
copy /y out\cek_glitch.jpg qa\cek_glitch.jpg >nul
echo === Kirim hasil ke GitHub untuk dicek Claude ===
git add qa\cek_glitch.jpg
git -c user.name="Farhan" -c user.email="farhan@users.noreply.github.com" commit -q -m "QA: cek_glitch sheet" 
git push --quiet
echo.
echo Selesai. Bilang ke Claude: "cek glitch udah di-push".
pause
