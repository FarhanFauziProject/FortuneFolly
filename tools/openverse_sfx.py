"""Cari dan ambil SFX dari Openverse (hanya lisensi yang boleh komersial: CC0, PDM, CC BY).

  python tools/openverse_sfx.py cari "jet engine" [jumlah]
  python tools/openverse_sfx.py ambil <id> <nama-indonesia> [--detik 0:3]

Hasil masuk ke assets/sfx/openverse/<nama>.mp3 dan dicatat di assets/sfx/openverse/INDEX.json
(judul, pembuat, lisensi, tautan) supaya atribusi CC BY bisa ditulis di deskripsi video.
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'sfx', 'openverse')
API = 'https://api.openverse.org/v1/audio/'
OK = {'cc0', 'pdm', 'by'}

def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'FortuneFolly-sfx/1.0'}), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                body = e.read().decode('utf8', 'ignore'); print('dibatasi Openverse:', body[:120]); raise SystemExit(2)
            if i == 2: raise
            time.sleep(3)

def cari(q, n=20):
    p = {'q': q, 'license': 'cc0,pdm,by', 'page_size': n, 'category': 'sound_effect'}
    d = get(API + '?' + urllib.parse.urlencode(p))
    for r in d.get('results', []):
        dur = (r.get('duration') or 0) / 1000
        print(f"{r['id']}  {r['license']:<4} {dur:5.1f}s  {r.get('source', ''):<10} {r['title'][:60]!r}  oleh {r.get('creator', '')[:24]}")
    print(f"({d.get('result_count', 0)} hasil)")

def ambil(i, nama, detik=None):
    r = get(API + i + '/')
    if r['license'] not in OK: raise SystemExit(f"lisensi {r['license']} tidak dipakai")
    os.makedirs(OUT, exist_ok=True)
    src = os.path.join('/tmp', f'ov_{i}')
    with urllib.request.urlopen(urllib.request.Request(r['url'], headers={'User-Agent': 'FortuneFolly-sfx/1.0'}), timeout=60) as f, open(src, 'wb') as g:
        g.write(f.read())
    cut = []
    if detik:
        a, b = (float(x) for x in detik.split(':')); cut = ['-ss', str(a), '-t', str(b - a)]
    dst = os.path.join(OUT, nama + '.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *cut, '-i', src, '-ac', '2', '-ar', '44100', '-af', 'afade=t=out:st=0:d=0,loudnorm=I=-20:TP=-2',
                    '-b:a', '160k', dst], check=True)
    if detik:  # fade out the cut end
        tmp = dst + '.tmp.mp3'; dur = b - a
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst, '-af', f'afade=t=out:st={max(0, dur - 0.4)}:d=0.4', '-b:a', '160k', tmp], check=True); os.replace(tmp, dst)
    idx_p = os.path.join(OUT, 'INDEX.json'); idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
    idx[nama] = {'title': r['title'], 'creator': r.get('creator'), 'license': r['license'], 'license_version': r.get('license_version'),
                 'license_url': r.get('license_url'), 'landing': r.get('foreign_landing_url'), 'source': r.get('source'), 'openverse_id': i, 'cut': detik}
    json.dump(idx, open(idx_p, 'w'), indent=1, ensure_ascii=False)
    print('simpan', dst, r['license'], r.get('creator'))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'cari': cari(a[1], int(a[2]) if len(a) > 2 else 20)
    elif a and a[0] == 'ambil': ambil(a[1], a[2], a[a.index('--detik') + 1] if '--detik' in a else None)
    else: print(__doc__)
