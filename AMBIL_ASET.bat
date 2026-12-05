@echo off
rem Unduh aset 3D Sketchfab video 3 memakai token di sketchfab_token.txt, lalu push modelnya (tanpa token).
cd /d %~dp0
git pull
python tools\ambil_aset.py
git add videos\03_grape_bricks\assets3d qa\ambil_aset_log.txt
git -c user.name=Farhan -c user.email=farhan@users.noreply.github.com commit -m "Aset 3D Sketchfab video 3"
git push
echo Selesai. Bilang ke Claude: "aset sudah di-push".
pause
