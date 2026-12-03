# Kirim file besar ke penyimpanan Zernio dalam 10 bagian kecil, supaya koneksi yang putus-putus
# cukup mengulang satu bagian saja (bukan dari nol). Link upload dibuat Claude di jobs/upload.json.
#   python tools\upload_chunks.py
import json, os, sys, time, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cfg = json.load(open(os.path.join(ROOT, 'jobs', 'upload.json'), encoding='utf8'))
src = os.path.join(ROOT, *cfg['file'].split('/'))
size = os.path.getsize(src)
if size != cfg['size']:
    sys.exit(f'Ukuran {src} = {size} byte, harusnya {cfg["size"]}. Bilang ke Claude.')
urls = cfg['urls']; n = len(urls); ch = -(-size // n)
print(f'{os.path.basename(src)}: {size / 1e6:.0f} MB, dikirim dalam {n} bagian. Jangan tutup jendela ini.', flush=True)
t0 = time.time()
with open(src, 'rb') as f:
    for i, u in enumerate(urls):
        f.seek(i * ch); data = f.read(ch)
        for k in range(1, 11):
            try:
                t = time.time()
                req = urllib.request.Request(u, data=data, method='PUT', headers={'Content-Type': 'application/octet-stream'})
                with urllib.request.urlopen(req, timeout=300) as r:
                    r.read()
                print(f'  bagian {i + 1}/{n} OK  ({len(data) / 1e6:.0f} MB, {len(data) / 1024 / (time.time() - t):.0f} KB/s)', flush=True)
                break
            except Exception as e:
                print(f'  bagian {i + 1}/{n} putus, coba lagi ({k}/10): {e}', flush=True)
                time.sleep(5)
        else:
            sys.exit(f'Bagian {i + 1} gagal 10 kali. Kirim tulisan ini ke Claude.')
print(f'SELESAI dalam {(time.time() - t0) / 60:.0f} menit. Bilang "udah" ke Claude.')
