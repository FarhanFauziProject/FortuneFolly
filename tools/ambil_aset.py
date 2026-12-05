"""Unduh model Sketchfab (GLB) sesuai videos/03_grape_bricks/assets3d/daftar_sketchfab.json.
Token dibaca dari sketchfab_token.txt (hanya ada di laptop, tidak pernah di-push).
Hasil: assets3d/<nama>.glb + KREDIT.md (penulis & lisensi untuk deskripsi YouTube).

  python tools/ambil_aset.py
"""
import json, os, sys, urllib.request, zipfile, io, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'videos', '03_grape_bricks', 'assets3d')
TOKEN_FILE = os.path.join(ROOT, 'sketchfab_token.txt')
MAX_MB = 90

def get(url, token=None):
    req = urllib.request.Request(url, headers={'Authorization': f'Token {token}'} if token else {})
    with urllib.request.urlopen(req, timeout=300) as r: return r.read()

def main():
    if not os.path.exists(TOKEN_FILE): sys.exit('sketchfab_token.txt tidak ada di folder FortuneFolly')
    token = open(TOKEN_FILE, encoding='utf-8-sig').read().strip()
    daftar = json.load(open(os.path.join(DIR, 'daftar_sketchfab.json'), encoding='utf-8'))
    kredit = []
    for a in daftar:
        out = os.path.join(DIR, a['nama'] + '.glb')
        info = json.loads(get(f"https://api.sketchfab.com/v3/models/{a['uid']}"))
        lic = (info.get('license') or {}).get('label', '?'); user = info['user']['displayName']
        kredit.append(f"- \"{info['name']}\" by {user} — {lic} — https://sketchfab.com/3d-models/{a['uid']}")
        if os.path.exists(out): print('sudah ada:', a['nama']); continue
        try:
            dl = json.loads(get(f"https://api.sketchfab.com/v3/models/{a['uid']}/download", token))
        except Exception as e:
            print('GAGAL izin unduh:', a['nama'], e); continue
        if 'glb' in dl:
            size = dl['glb'].get('size', 0) / 1e6
            if size > MAX_MB: print(f'lewati (terlalu besar {size:.0f} MB):', a['nama']); continue
            open(out, 'wb').write(get(dl['glb']['url']))
        elif 'gltf' in dl:
            z = zipfile.ZipFile(io.BytesIO(get(dl['gltf']['url'])))
            d = os.path.join(DIR, a['nama'] + '_gltf'); shutil.rmtree(d, ignore_errors=True); z.extractall(d)
        else:
            print('tidak ada format GLB/GLTF:', a['nama']); continue
        print(f"OK {a['nama']} ({lic}, {user})")
    open(os.path.join(DIR, 'KREDIT.md'), 'w', encoding='utf-8').write(
        '# Kredit aset 3D (tempel ke deskripsi YouTube)\n\n' + '\n'.join(kredit) + '\n')
    print('selesai. kredit di assets3d/KREDIT.md')

if __name__ == '__main__':
    main()
