@echo off
rem Uji gaya Blender video 3 di RTX 4050: render 3 still Full HD, catat waktu, push ke GitHub untuk dicek Claude.
cd /d %~dp0
git pull
set BL="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
if not exist %BL% (echo Blender 5.3 tidak ketemu di %BL% & pause & exit /b 1)
%BL% -b --factory-startup -P videos\03_grape_bricks\blender\test_look.py -- 1920 > qa\uji_blender_log.txt 2>&1
findstr /C:"WAKTU_RENDER" /C:"Error" qa\uji_blender_log.txt
copy /y videos\03_grape_bricks\blender\out\look_wide.png qa\uji_blender_wide.png
copy /y videos\03_grape_bricks\blender\out\look_brick.png qa\uji_blender_brick.png
copy /y videos\03_grape_bricks\blender\out\look_guy.png qa\uji_blender_guy.png
git add qa\uji_blender_*
git -c user.name=Farhan -c user.email=farhan@users.noreply.github.com commit -m "QA: uji Blender video 3 di laptop"
git push
echo Selesai. Bilang ke Claude: "uji blender sudah di-push".
pause
