@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
echo === Render 1 gambar per shot untuk cek glitch ===
python render_local.py sheet
echo.
echo Kirim file out\cek_glitch.jpg ke Claude untuk dicek.
pause
