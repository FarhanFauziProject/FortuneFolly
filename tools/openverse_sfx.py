"""Cari dan ambil SFX dari Openverse (hanya lisensi yang boleh komersial: CC0, PDM, CC BY).

  python tools/openverse_sfx.py cari "jet engine" [jumlah]
  python tools/openverse_sfx.py ambil <id> <nama-indonesia> [--detik 0:3]
  python tools/openverse_sfx.py pasang <daftar.json>   (daftar hasil cari lewat browser; tidak memanggil API)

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

def pasang(daftar):
    """download + cut every item of a list made from browser search results (cut: full[:max] | peak:before:after | amb:secs)"""
    import numpy as np, tempfile
    SR = 44100
    items = json.load(open(daftar, encoding='utf8'))['items']
    os.makedirs(OUT, exist_ok=True)
    idx_p = os.path.join(OUT, 'INDEX.json'); idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
    tmp = tempfile.mkdtemp(prefix='ovdl_')
    for it in items:
        if it['license'] not in OK: print('lewati (lisensi)', it['name']); continue
        src = os.path.join(tmp, it['name'])
        with urllib.request.urlopen(urllib.request.Request(it['url'], headers={'User-Agent': 'FortuneFolly-sfx/1.0'}), timeout=60) as f, open(src, 'wb') as g:
            g.write(f.read())
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy(); mono = x.mean(1)
        hop = int(0.05 * SR); n = max(1, len(mono) // hop)
        env = np.array([np.sqrt(np.mean(mono[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
        db = 20 * np.log10(env); mode, *arg = it['cut'].split(':')
        if mode == 'full':
            on = np.where(db > db.max() - 45)[0]; a, b = on[0] * hop, min(len(mono), (on[-1] + 1) * hop)
            if arg: b = min(b, a + int(float(arg[0]) * SR))
        elif mode == 'peak':
            k = int(np.argmax(env)) * hop; a, b = max(0, k - int(float(arg[0]) * SR)), min(len(mono), k + int(float(arg[1]) * SR))
        else:  # amb: steady stretch near the median level
            w = int(float(arg[0]) * SR); m = max(1, w // hop); med = np.median(db)
            score = [np.mean(np.abs(db[i:i + m] - med)) for i in range(0, max(1, n - m))]; i0 = int(np.argmin(score)); a, b = i0 * hop, min(len(mono), i0 * hop + w)
        y = x[a:b].copy(); fi, fo = int(0.03 * SR), int((0.6 if mode == 'amb' else 0.3) * SR)
        if mode == 'amb': fi = int(0.5 * SR)
        y[:fi] *= np.linspace(0, 1, min(fi, len(y)))[:, None][:len(y[:fi])]; y[-fo:] *= np.linspace(1, 0, min(fo, len(y)))[:, None][-len(y[-fo:]):]
        dst = os.path.join(OUT, it['name'] + '.mp3')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-20:TP=-2', '-ar', str(SR), '-b:a', '160k', dst],
                       input=y.astype(np.float32).tobytes(), check=True)
        idx[it['name']] = {'title': it['title'], 'creator': it['creator'], 'license': it['license'], 'openverse_id': it['id'],
                           'openverse': f"https://openverse.org/audio/{it['id']}", 'file': it['url'], 'cut': it['cut'], 'detik': round(len(y) / SR, 2)}
        print(f"{it['name']:<22} {len(y) / SR:5.1f} dtk  {it['license']}  {it['creator']}")
    json.dump(idx, open(idx_p, 'w'), indent=1, ensure_ascii=False)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'cari': cari(a[1], int(a[2]) if len(a) > 2 else 20)
    elif a and a[0] == 'pasang': pasang(a[1])
    elif a and a[0] == 'ambil': ambil(a[1], a[2], a[a.index('--detik') + 1] if '--detik' in a else None)
    else: print(__doc__)
