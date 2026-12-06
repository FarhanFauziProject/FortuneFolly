"""Ambil teks narasi saja dari naskah.md untuk ElevenLabs (tanpa judul bab dan baris dialog >>).

Pakai: python videos/03_grape_bricks/tools/narasi.py
Hasil: videos/03_grape_bricks/audio/vo_part1.txt (HOOK s/d THE BIG MONEY) dan vo_part2.txt (LEGAL IN YOUR HOME s/d ENDING).
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPLIT_AT = '## LEGAL IN YOUR HOME'

def bagian(teks):
    isi = teks.split('---', 1)[1]          # lewati catatan di atas garis pertama
    p1, p2 = isi.split(SPLIT_AT, 1)
    return [p1, SPLIT_AT + p2]

def narasi(blok):
    par = []
    for baris in blok.splitlines():
        b = baris.strip()
        if not b or b.startswith('#') or b.startswith('>>') or b.startswith('LAYAR:'):
            continue
        par.append(b)
    return '\n\n'.join(par) + '\n'

if __name__ == '__main__':
    teks = (ROOT / 'naskah.md').read_text(encoding='utf-8')
    out = ROOT / 'audio'
    out.mkdir(exist_ok=True)
    for i, blok in enumerate(bagian(teks), 1):
        t = narasi(blok)
        (out / f'vo_part{i}.txt').write_text(t, encoding='utf-8')
        kata = len(re.sub(r'\[[^\]]*\]', '', t).split())
        print(f'vo_part{i}.txt: {len(t)} huruf, {kata} kata')
