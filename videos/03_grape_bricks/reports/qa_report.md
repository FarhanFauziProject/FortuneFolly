# Laporan QA video 3: "They Banned Wine, So California Sold It as a Brick" (v3)

Versi: naskah v3, VO ElevenLabs v3, 139 shot, 5:15.6, render Blender 5.3 di laptop (RTX 4050), 1920x1080 24 fps.
Pembanding: v2 (6:35), dinilai 65/100 oleh audit luar (lihat `../audit/before_revision.md`).

## Putaran QA yang dijalankan
| Putaran | Isi | Temuan | Status |
|---|---|---|---|
| Lembar v3-1 (139 still) | semua shot | close-up penjual kosong (kamera di dalam dinding), angka 1,122 dobel | diperbaiki |
| Lembar v3-2 | semua shot + thumbnail | kedipan terbaca sebagai lingkaran kosong; gelas terpotong; "7 CO-OPS" menutup muka; berkas menutup Willebrandt; tong sidang berlabel Vine-Glo (perkara Ukiah); kalender razia "12 Agustus" tanpa sumber; iklan satu halaman = berita; harga $14.75 dobel | diperbaiki |
| Lembar v3-3 | semua shot + thumbnail | kedipan menghadap samping (ikut lawan bicara) | diperbaiki (lirik kamera) |
| Klip uji 0:00-0:24 (gerak + suara lengkap) | pembuka | tidak ada glitch; loudness -14,1 LUFS; musik di bawah VO | lolos |
| Lembar Shorts 9:16 (61 still) | shot yang dipakai Shorts | 6 kamera perlu versi tegak (bata, dua orang, gelas, over-the-shoulder) | diperbaiki |
| Render full 1920 | seluruh video | (diisi sesudah ditonton) | |

## Penilaian sendiri (jujur, skala audit luar)
| Aspek | Nilai | Catatan |
|---|---|---|
| Hook 0-30 dtk | 9/10 | Lelucon diperagakan dalam 6 dtk, taruhan + pertanyaan inti di 0:40 |
| Struktur & retensi | 8,5/10 | Pertanyaan inti dibayar di sidang; twist Willebrandt; re-hook Capone di 3:16; ending 20 dtk |
| Visual & sinematik | 7,5/10 | 12 set 3D, DOF di close-up, potongan rata-rata 2,3 dtk. Batasan: karakter 2D tidak menerima bayangan/cahaya dunia 3D (hanya warna per set) |
| Akting karakter | 7,5/10 | Momen khusus (presentasi bata, kedip ke kamera, facepalm, gelisah, angkat tangan, lemas saat palu). Gerak mulut ikut amplop suara, bukan fonem |
| Tata kamera | 8/10 | push/pull/orbit/low-angle hakim/OTS/insert/match cut; beberapa wide masih statis |
| Audio | 8,5/10 | Musik per bagian, hening sebelum putusan, 142 SFX, ducking, -14 LUFS |
| Subtitle | 9/10 | Dibakar (maks 2 baris, angka dalam digit) + SRT |
| Thumbnail | 8/10 | 3 pilihan untuk Test & Compare, terbaca di ukuran HP |
| Akurasi sejarah | 9,5/10 | Semua klaim bersumber; koreksi tercatat di `../audit/historical_fact_check.md` |
| Teknis | (sesudah ditonton) | Master CRF 16 preset medium, tune animation |

## Batasan yang diketahui
- Karakter adalah kartu 2D di dunia 3D: tidak ada bayangan jatuh dari lampu set ke karakter, hanya bayangan kontak.
- Gerak mulut berdasarkan kekerasan suara, bukan bentuk huruf.
- Ancaman Capone dan razia Fifth Avenue hanya punya satu sumber utama (TIME / Chicago Tribune); VO memakai kata hati-hati.
