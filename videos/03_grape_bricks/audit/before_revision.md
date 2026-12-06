# Audit video 3 sebelum revisi (v2, 6:35, render versi kerja 960p)

Penilaian luar (ChatGPT): 65/100. Ringkasan masalah yang ditemukan di versi kerja dan sumbernya di proyek:

| Masalah | Di mana | Tindakan di v3 |
|---|---|---|
| Hook diceritakan, bukan diperagakan; 30 dtk pertama penuh larangan | naskah v2 COLD OPEN | Dibuka adegan penjual-pelanggan + kedipan + wine dituang (0–6 dtk), baru narasi |
| Tidak ada pertanyaan inti yang jelas sampai akhir | naskah v2 | "Everyone knew... proving it in court was a different story" di 0:37, dibayar di sidang |
| Bab Farm Board/Fruit Industries ~60 dtk administratif | naskah v2 CH2 | Dipadatkan ~35 dtk |
| Willebrandt muncul sebagai biografi | naskah v2 CH2 | Plot twist + match cut meja jaksa → papan nama pengacara |
| Rekap berulang "By 1931 the joke..." | naskah v2 CH5 | Dibuang |
| Ending ~45 dtk | naskah v2 ENDING | ~20 dtk, langsung ke video Heatball |
| Fakta lemah: "2,000 cases", "kicked in the door", gelas "wine" di iklan | naskah v2 | Dikoreksi (lihat historical_fact_check.md) |
| Karakter: gestur otomatis, tak ada momen akting khusus | sprites/acting.js | Aksi baru di sprite_main.js: present, wink, glance, react, facepalm, clap, nervous, slump, nod, headshake |
| Karakter seperti stiker (emisi polos) | blender/cards.py | Warna cahaya per set (hangat/dingin/redup) + bayangan kontak; lihat batasan di QA |
| Musik ragtime terus-menerus | tools/cues3.py | Musik per bagian cerita, hening sebelum putusan |
| Belum ada subtitle | – | tools/subtitles3.py: SRT + subtitle dibakar |
| Label kuning di bawah tabrakan dengan subtitle | blender/post.py | Label pindah ke atas |

Yang dipakai ulang tanpa diubah: dunia Blender (12 set), aset 3D, rig kartu 2D (cast3.js), pipeline agen laptop,
dialog ElevenLabs yang masih dipakai (11 dari 14 baris).
