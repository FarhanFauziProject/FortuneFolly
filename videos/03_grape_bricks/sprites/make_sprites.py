"""Gambar kartu karakter 2D (rig Pepsi v2) untuk video 3 dari jobs.json buatan Blender.

  python make_sprites.py <jobs.json> <folder_keluar>

Hasil: <folder_keluar>/<nama>/<kunci>.png + index.json {nama: {frame: file}}. Kartu yang sama persis
(pose, wajah, resolusi) hanya digambar sekali.
"""
import base64, hashlib, http.server, json, os, sys, threading, time, functools

HERE = os.path.dirname(os.path.abspath(__file__))


def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a, **k): pass
    h = functools.partial(Q, directory=HERE)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main(jobs_path, out):
    jobs = json.load(open(jobs_path, encoding='utf-8'))
    groups = jobs['groups']
    os.makedirs(out, exist_ok=True)
    index, keyfile = {}, {}
    srv = serve(); url = f'http://127.0.0.1:{srv.server_address[1]}/render.html'
    from playwright.sync_api import sync_playwright
    t0 = time.time(); n_draw = 0
    with sync_playwright() as p:
        try: br = p.chromium.launch(channel='chrome', headless=True)
        except Exception: br = p.chromium.launch(headless=True)
        pg = br.new_page(); pg.on('pageerror', lambda e: print('JS error:', e, flush=True))
        pg.goto(url); pg.wait_for_function('window.ready === true', timeout=60000)
        B = 12
        for i in range(0, len(groups), B):
            res = pg.evaluate('(g) => window.drawBatch(g)', groups[i:i + B])
            for r in res:
                fn = keyfile.get(r['key'])
                if fn is None:
                    h = hashlib.md5(r['key'].encode()).hexdigest()[:16]
                    fn = f"{r['n']}/{h}.png"; keyfile[r['key']] = fn
                    if r['png']:
                        os.makedirs(os.path.join(out, r['n']), exist_ok=True)
                        with open(os.path.join(out, fn), 'wb') as fh: fh.write(base64.b64decode(r['png'].split(',', 1)[1]))
                        n_draw += 1
                index.setdefault(r['n'], {})[str(r['f'])] = fn
            if (i // B) % 25 == 0:
                print(f'kartu: grup {i + len(res) and min(i + B, len(groups))}/{len(groups)}, digambar {n_draw}, {time.time() - t0:.0f} dtk', flush=True)
        br.close()
    json.dump(index, open(os.path.join(out, 'index.json'), 'w'), indent=0)
    print(f'KARTU selesai: {n_draw} gambar unik, {sum(len(v) for v in index.values())} pemakaian, {time.time() - t0:.0f} dtk', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
