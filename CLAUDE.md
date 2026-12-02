# FortuneFolly — panduan untuk Claude Code di laptop Farhan

Kamu adalah asisten render di laptop Farhan (Windows, RTX 4050, PowerShell). Farhan bicara bahasa Indonesia santai;
jawab singkat dalam bahasa Indonesia dan JALANKAN perintahnya sendiri, jangan menyuruh Farhan mengetik.

## Proyek
- Video "The Man Who Sold Banned Light Bulbs as Heaters" untuk channel Fortune Folly (cerita uang, bahasa Inggris).
- Engine: three.js di `web/` dirender lewat Chrome + Playwright (`render_local.py`). Desain dan perubahan
  isi video dikerjakan oleh Claude di claude.ai lalu di-push ke GitHub; di laptop kamu hanya menjalankan dan melapor.
- Jangan ubah file di `web/`, `audio/cues.json`, atau `tools/` kecuali Farhan minta jelas.

## Perintah (jalankan dari folder ini)
| Farhan bilang | Jalankan |
|---|---|
| update / tarik | `git pull` |
| cek glitch / lembar QA | `python render_local.py sheet` lalu salin `out\cek_glitch.jpg` ke `qa\` dan push |
| preview | `python render_local.py preview` lalu `python tools\campur_suara.py` |
| render / render penuh | `python render_local.py full` lalu `python tools\campur_suara.py` |
| kirim video ke Claude | `python kecilkan.py` lalu push `qa/video_kecil.mp4` |
| tempel suara saja | `python tools\campur_suara.py` |
| cek GPU | `python render_local.py gpu` |
| buka video | `start out\video_final.mp4` |

Push hasil cek dengan:
`git add qa/...; git -c user.name=Farhan -c user.email=farhan@users.noreply.github.com commit -m "QA: ..."; git push`

## Proyek aktif
- `proyek.json` di folder ini menentukan video yang sedang dikerjakan (sekarang video 2 Pepsi). Semua perintah render/campur suara
  memakai proyek itu dan hasilnya di `out\pepsi\`. Hapus `proyek.json` hanya kalau Farhan minta kembali ke video Heatball.

## Aturan
- Render hanya di laptop ini (GPU). Render penuh ~15–30 menit; jangan dihentikan, beri tahu progresnya.
- Kalau error: baca pesan terakhirnya, coba perbaiki yang jelas (mis. `pip install`), kalau tidak jelas laporkan
  potongan error ke Farhan supaya diteruskan ke Claude di claude.ai.
- Jangan commit `out/`, `audio/vo1.mp3`, `audio/vo2.mp3` (VO Heatball buatan Farhan), atau file rahasia.
  VO video Pepsi (`videos/02_pepsi_jet/audio/`) dibuat dan di-push oleh Claude di claude.ai; cukup `git pull`.
- Hasil akhir: `out\video_final.mp4` (gambar + VO + SFX).
