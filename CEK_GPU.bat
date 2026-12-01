@echo off
cd /d "%~dp0"
call _setup.bat || exit /b
python render_local.py gpu
pause
