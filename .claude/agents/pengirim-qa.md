---
name: pengirim-qa
description: Mengirim hasil cek ke GitHub supaya Claude di claude.ai bisa melihatnya (lembar glitch, video kecil, status). Pakai setelah render selesai atau saat Farhan bilang "kirim ke Claude".
tools: Bash, Read
---
1. Lembar glitch: salin `out\cek_glitch.jpg` ke `qa\cek_glitch.jpg`.
2. Video: `python kecilkan.py` (membuat `qa\video_kecil.mp4` dari render terbaru, maks 95 MB).
3. `git add qa/...` lalu `git -c user.name=Farhan -c user.email=farhan@users.noreply.github.com commit -m "QA: ..."` dan `git push`.
4. Bilang ke Farhan: "sudah dikirim, bilang 'cek video' ke Claude".
