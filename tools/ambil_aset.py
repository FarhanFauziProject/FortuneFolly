"""Unduh model Sketchfab (GLB) sesuai videos/03_grape_bricks/assets3d/daftar_sketchfab.json.
Token dibaca dari sketchfab_token.txt (hanya ada di laptop, tidak pernah di-push).
Hasil: assets3d/<nama>.glb + KREDIT.md (penulis & lisensi untuk deskripsi YouTube).

  python tools/ambil_aset.py
"""
import json, os, sys, urllib.request, urllib.error, zipfile, io, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'videos', '03_grape_bricks', 'assets3d')
TOKEN_FILE = os.path.join(ROOT, 'sketchfab_token.txt')
MAX_MB = 90

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) FortuneFolly/1.0'
LOG = []
def log(*a):
    s = ' '.join(str(x) for x in a); print(s); LOG.append(s)

def get(url, token=None):
    h = {'User-Agent': UA, 'Accept': '*/*'}
    if token: h['Authorization'] = f'Token {token}'
    req = urllib.request.Request(url, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=300) as r: return r.read()
    except urllib.error.HTTPError as e:
        body = e.read()[:300].decode('utf-8', 'replace')
        raise RuntimeError(f'HTTP {e.code}: {body}')

def main():
    if not os.path.exists(TOKEN_FILE): sys.exit('sketchfab_token.txt tidak ada di folder FortuneFolly')
    import re
    raw = open(TOKEN_FILE, encoding='utf-8-sig', errors='ignore').read()
    found = re.findall(r'[0-9a-fA-F]{32}', raw)
    if not found: sys.exit('tidak ada token 32 karakter di sketchfab_token.txt')
    token = found[-1]   # yang terakhir = yang paling baru ditulis
    log('token ditemukan:', len(found), 'buah, dipakai yang terakhir (isi tidak dicatat)')
    daftar = json.load(open(os.path.join(DIR, 'daftar_sketchfab.json'), encoding='utf-8'))
    kredit = []
    for a in daftar:
        out = os.path.join(DIR, a['nama'] + '.glb')
        info = json.loads(get(f"https://api.sketchfab.com/v3/models/{a['uid']}"))
        lic = (info.get('license') or {}).get('label', '?'); user = info['user']['displayName']
        kredit.append(f"- \"{info['name']}\" by {user} — {lic} — https://sketchfab.com/3d-models/{a['uid']}")
        if os.path.exists(out): log('sudah ada:', a['nama']); continue
        try:
            dl = json.loads(get(f"https://api.sketchfab.com/v3/models/{a['uid']}/download", token))
        except Exception as e:
            log('GAGAL izin unduh:', a['nama'], e); continue
        if 'glb' in dl:
            size = dl['glb'].get('size', 0) / 1e6
            if size > MAX_MB: log(f'lewati (terlalu besar {size:.0f} MB):', a['nama']); continue
            open(out, 'wb').write(get(dl['glb']['url']))
        elif 'gltf' in dl:
            z = zipfile.ZipFile(io.BytesIO(get(dl['gltf']['url'])))
            d = os.path.join(DIR, a['nama'] + '_gltf'); shutil.rmtree(d, ignore_errors=True); z.extractall(d)
        else:
            log('tidak ada format GLB/GLTF:', a['nama']); continue
        log(f"OK {a['nama']} ({lic}, {user})")
    open(os.path.join(DIR, 'KREDIT.md'), 'w', encoding='utf-8').write(
        '# Kredit aset 3D (tempel ke deskripsi YouTube)\n\n' + '\n'.join(kredit) + '\n')
    open(os.path.join(ROOT, 'qa', 'ambil_aset_log.txt'), 'w', encoding='utf-8').write('\n'.join(LOG) + '\n')
    print('selesai. kredit di assets3d/KREDIT.md, log di qa/ambil_aset_log.txt')

if __name__ == '__main__':
    main()
