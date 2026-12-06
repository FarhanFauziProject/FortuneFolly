"""Tiga Shorts 9:16 dari video 3. Tiap Short = potongan shot berurutan dari video panjang (VO + musik + SFX sama persis),
dirender ulang tegak (1080x1920) di Blender; teks hook di 2,5 detik pertama.

segs  : (kalimat awal shot pertama, kalimat awal shot terakhir) inklusif, dari blender/shots.py, harus urut naik
hook  : 1-2 baris teks besar di awal (zona aman tengah-atas)
music : (kalimat awal shot tempat mulai, file di assets/music | None = hening, gain, detik mulai di file) — satu musik utuh per Short
PV    : kamera khusus versi tegak per nomor shot: lens_k (pengali lensa; <1 = lebih lebar) dan/atau eye/tgt/lens baru
"""
SHORTS = {
    # 0:00-0:41 video panjang: lelucon bata + taruhan; berakhir di pertanyaan terbuka, loop ke "Whatever you do"
    'brick': dict(segs=[('D:d01_salesman', 'Proving it in court')], hook=['WINE WAS ILLEGAL.', "THIS WASN'T."], music=[('D:d01_salesman', 'maple-leaf-rag', 0.30, 0.0)],
                  title="They Sold Wine Bricks During Prohibition #shorts"),
    # twist Willebrandt: jaksa Prohibition jadi pengacara industri anggur (teks hook memberi konteks)
    'lawyer': dict(segs=[('For eight years, Mabel', 'D:d06_friend'), ('Someone asked Willebrandt', 'Of course they were'),
                         ('Vino Sano asked Willebrandt', "didn't take Prohibition cases")],
                   hook=['SHE ENFORCED PROHIBITION...', 'THEN SWITCHED SIDES.'], music=[('For eight years, Mabel', 'investigations', 0.24, 0.0)],
                   title="Prohibition's Top Prosecutor Switched Sides #shorts"),
    # klimaks sidang: kalimat terakhir ("you meant to make wine") nyambung ke kalimat pertama ("don't turn this into wine")
    'intent': dict(segs=[('D:d01_salesman', 'This was a real product'), ('Everyone knew what customers', 'Proving it in court'), ('D:d10_woodcock', 'D:d10_woodcock'),
                         ('That took a judge', 'then you meant to make wine')],
                   hook=["IT WAS 'JUST JUICE'...", 'A JUDGE DISAGREED.'],
                   music=[('D:d01_salesman', 'maple-leaf-rag', 0.30, 0.0), ('Everyone knew what customers', 'investigations', 0.24, 0.0),
                          ('He looked at the result', None, 0.0, 0.0), ('then you meant to make wine', 'investigations', 0.20, 62.0)],
                   title="The Judge Who Ended the Wine Brick Loophole #shorts"),
}

# kamera khusus versi tegak, dikunci ke kalimat awal shot (bukan nomor, supaya tetap benar bila daftar shot berubah)
PV = {
    'D:d01_salesman': dict(tgt=(0.05, 0.2, 0.77), lens_k=0.72),          # bata: naik ke pita tengah, label utuh
    'with a warning on the box': dict(lens_k=0.75),
    'D:d01_salesman@1.45': dict(tgt=(-0.96, 0.75, 1.3)),                 # bata di tangan penjual masuk frame
    'This was a real product': dict(lens_k=0.72),                         # dua orang muat di frame tegak
    "because then you'd have wine": dict(tgt=(-0.02, 0.0, 0.82)),         # dua gelas naik, tidak ketutup subtitle
    'Someone asked Willebrandt': dict(eye=(-2.45, -12.75, 1.75)),         # topi wartawan tidak menutup Willebrandt
}

_IDX = None
def index():
    """nomor shot tiap kalimat awal (dari blender/shots.py)"""
    global _IDX
    if _IDX is None:
        import os, sys
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender'))
        from shots import SHOTS as _S
        _IDX = {}
        for i, x in enumerate(_S): _IDX.setdefault(x['at'], i)
    return _IDX

def segs(name):
    ix = index(); return [(ix[a], ix[b]) for a, b in SHORTS[name]['segs']]

def pv_by_index():
    ix = index(); return {ix[k]: v for k, v in PV.items() if k in ix}

def shot_ids():
    ids = set()
    for nm in SHORTS:
        for a, b in segs(nm): ids.update(range(a, b + 1))
    return sorted(ids)
