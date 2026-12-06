"""Tiga Shorts 9:16 dari video 3. Tiap Short = potongan shot berurutan dari video panjang (VO + musik + SFX sama persis),
dirender ulang tegak (1080x1920) di Blender; teks hook di 2,5 detik pertama.

segs  : (shot_awal, shot_akhir) inklusif, nomor shot di blender/shots.py, harus urut naik
hook  : 1-2 baris teks besar di awal (zona aman tengah-atas)
PV    : kamera khusus versi tegak per nomor shot: lens_k (pengali lensa; <1 = lebih lebar) dan/atau eye/tgt/lens baru
"""
SHORTS = {
    # 0:00-0:42 video panjang: lelucon bata + taruhan; berakhir di pertanyaan terbuka, loop ke "Whatever you do"
    'brick': dict(segs=[(0, 19)], hook=['WINE WAS ILLEGAL.', "THIS WASN'T."],
                  title="They Sold Wine Bricks During Prohibition #shorts"),
    # twist Willebrandt: jaksa Prohibition jadi pengacara industri anggur
    'lawyer': dict(segs=[(15, 16), (55, 62), (85, 87), (114, 117)], hook=['SHE ENFORCED PROHIBITION...', 'THEN SWITCHED SIDES.'],
                   title="Prohibition's Top Prosecutor Switched Sides #shorts"),
    # klimaks sidang: kalimat terakhir ("you meant to make wine") nyambung ke kalimat pertama ("don't turn this into wine")
    'intent': dict(segs=[(0, 4), (18, 19), (90, 90), (120, 131)], hook=["IT WAS 'JUST JUICE'...", 'A JUDGE DISAGREED.'],
                   title="The Judge Who Ended the Wine Brick Loophole #shorts"),
}

PV = {}


def shot_ids():
    ids = set()
    for sh in SHORTS.values():
        for a, b in sh['segs']: ids.update(range(a, b + 1))
    return sorted(ids)
