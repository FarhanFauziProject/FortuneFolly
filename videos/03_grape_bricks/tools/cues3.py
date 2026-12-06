"""Daftar suara video 3 dibuat dari daftar shot (selalu ikut timing VO): suasana tiap set, SFX aksi, SFX teks, musik.

  python videos/03_grape_bricks/tools/cues3.py   ->  videos/03_grape_bricks/audio/cues.json
"""
import json, os, sys
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, 'blender'))
import timing, shots as SH                      # noqa: E402

FPS = 24
S, _ = timing.resolve()
T_END = S[-1]['f1'] / FPS

# suasana per set (nama file di assets/sfx/<folder>/, gain)
AMB = {'KIT': [('real/amb-rumah', 0.10)], 'CEL': [('real/jam-tik', 0.10)], 'WARE': [('real/amb-gudang', 0.12)],
       'CAP': [('real/angin', 0.07), ('real/gumam-ruang', 0.06)], 'STR': [('real/amb-toko', 0.12)], 'NYC': [('real/amb-toko', 0.12)],
       'CHI': [('real/amb-malam', 0.16)], 'CRT': [('real/amb-pengadilan', 0.12)], 'RAID': [('real/gumam-ruang', 0.10)],
       'OFF': [('real/jam-tik', 0.07)], 'FRM': [('real/gumam-ruang', 0.08)], 'VIN': [('real/angin', 0.09)]}

# musik per bagian cerita, dijangkar ke shot (ikut timing VO): (awal kalimat shot, file di assets/music | None = hening, gain)
MUSIC_AT = [('D:d01_salesman', 'maple-leaf-rag', 0.30),            # komedi: bata + "peringatan"
            ('In 1927, federal inspectors', 'sneaky-snitch', 0.26),  # inspektur menyita
            ('And a different, much bigger', 'gaslamp-funworks', 0.24),  # peluang bisnis besar
            ('It was the lawyer', 'investigations', 0.24),         # twist Willebrandt
            ('Their product was Vine-Glo', 'gaslamp-funworks', 0.26, 40.0),  # Vine-Glo laris
            ('Then the newspapers reported', 'sneaky-snitch', 0.28, 45.0),   # ancaman Chicago (malam)
            ('In August 1931', 'investigations', 0.26, 30.0),            # razia
            ('He looked at the result', None, 0.0),                # hening sebelum putusan
            ('then you meant to make wine', 'investigations', 0.20, 62.0),  # sesudah palu
            ('Two years later, Prohibition ended', 'olde-timey', 0.28)]  # penutup
_T = {x['at']: x['f0'] / FPS for x in S}
MUSIC = [(round(_T[m[0]] if m[0] in _T else 0.0, 3), m[1], m[2], (m[3] if len(m) > 3 else 0.0)) for m in MUSIC_AT]

NEWS = ('newspaper', 'Full-page', 'reported', 'Nobody ever proved', 'Prohibition ended', 'read the ruli', 'dry movement')
cues = []
def cue(t, sfx, gain, dur=None):
    c = {'t': round(t, 3), 'sfx': sfx, 'gain': gain}
    if dur: c['dur'] = round(dur, 2)
    cues.append(c)

# 1) suasana: satu lapisan per rangkaian shot di set yang sama
run0 = 0
for i in range(1, len(S) + 1):
    if i == len(S) or S[i]['set'] != S[run0]['set']:
        a, b = S[run0]['f0'] / FPS, S[i - 1]['f1'] / FPS
        for f, g in AMB.get(S[run0]['set'], []):
            if b - a > 1.2: cue(a, f, g, b - a)
        run0 = i

# 2) per shot: dokumen, teks, aksi
for s, src in zip(S, SH.SHOTS):
    t0 = s['f0'] / FPS; at = s['at']; acts = [a[0] for a in s['act']]
    if s['set'] == 'DESK':
        cue(t0 + 0.05, 'real/koran' if any(k in at for k in NEWS) else 'real/kertas', 0.32)
    for o in src.get('ov') or []:
        if o[0] == 'stamp': cue(t0 + 4 / FPS, 'real/stempel', 0.55)
        elif o[0] == 'big': cue(t0 + 2 / FPS, 'real/whoosh', 0.22)
        elif o[0] == 'count': cue(t0, 'openverse/kasir-bing', 0.30)
        if o[0] == 'cap' and o[1].startswith('$'): cue(t0 + 3 / FPS, 'openverse/kasir-bing', 0.28)
    if 'gavel' in acts: cue(t0 + 0.35, 'real/palu-hakim', 0.80)
    if 'door' in acts: cue(t0 + 0.15, 'real/pukul-keras', 0.70); cue(t0 + 0.30, 'real/pintu', 0.50)
    if 'hands_up' in acts: cue(t0 + 0.10, 'openverse/sidang-gumam-kaget', 0.30, 1.6)
    if 'phone' in acts: cue(t0 + 0.05, 'real/telepon', 0.30, 1.4)
    if 'toast' in acts: cue(t0 + 0.20, 'openverse/gabus', 0.55); cue(t0 + 0.55, 'openverse/tuang-anggur', 0.40, 1.6)
    if 'walk' in acts or 'carry' in acts: cue(t0, 'real/langkah-beton' if s['set'] in ('CEL', 'STR') else 'real/langkah-kayu', 0.30, min(2.5, (s['f1'] - s['f0']) / FPS))
    if 'flav' in acts or ('show' in acts and s['set'] == 'KIT'): cue(t0, 'real/whoosh', 0.16)
    if 'tex' in acts and s['set'] == 'CEL': cue(t0 + 0.1, 'openverse/gelembung-fermentasi', 0.22, 2.0)
    if 'wobble' in acts: cue(t0 + 0.1, 'openverse/gelembung-fermentasi', 0.25, 1.6)
    if 'swap' in acts: cue(t0 + 0.4, 'real/kertas', 0.30)
    if 'empty' in acts: cue(t0 + 0.1, 'real/kursi', 0.30)
    if at == 'D:d02_customer@1.8' or at.startswith("because then you'd have wine"): cue(t0, 'openverse/gabus', 0.45); cue(t0 + 0.15, 'openverse/tuang-anggur', 0.40, 1.8)
    if 'wink' in acts: cue(t0 + 0.12, 'real/ding', 0.25)
    if 'present' in acts and at.startswith('D:d01'): cue(t0 + 0.4, 'real/kertas', 0.25)
    if 'telegram' in at.lower() or 'wired' in at or 'He alone was' in at: cue(t0, 'openverse/morse', 0.20, 2.0)
    if s['set'] == 'OFF' and ('Mabel' in at or 'For eight years' in at): cue(t0 + 0.2, 'real/mesin-ketik', 0.22, 2.0)
    if s['set'] in ('STR', 'NYC') and ('launched' in at or 'sales office' in at): cue(t0 + 0.3, 'openverse/klakson-tua', 0.22)
    if s['set'] == 'CHI' and 'killed' in at: cue(t0, 'real/benda-jatuh', 0.25)
    if at.startswith('Someone asked Willebrandt'): cue(t0 + 0.3, 'real/kamera-lama', 0.35)
    if 'nervous' in acts and s['set'] == 'STR': cue(t0, 'real/jam-tik', 0.25, 2.0)

json.dump({'music': [{'t': t, 'file': f, 'gain': g, 'ss': ss} for t, f, g, ss in MUSIC], 'cues': sorted(cues, key=lambda c: c['t']), 'total': round(T_END, 3)},
          open(os.path.join(PROJ, 'audio', 'cues.json'), 'w'), indent=0)
print(f'{len(cues)} cue SFX, {len(MUSIC)} bagian musik, {T_END:.1f} dtk')
