"""Storyboard stills on the cloud server (no GPU: Chrome headless with SwiftShader WebGL). Video renders stay on the laptop.

  python tools/render_cloud.py <out_dir> [shot_id ...]

Writes one still per shot (middle frame) as <out_dir>/NN_<id>.jpg (960x540) and a contact sheet <out_dir>/sheet.jpg.
"""
import sys, os, io, json, base64, functools, threading, http.server
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = json.load(open(os.path.join(ROOT, 'proyek.json'), encoding='utf8'))
WEB = os.path.join(ROOT, PROJ['web'])
out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sb'; only = set(sys.argv[2:]); os.makedirs(out, exist_ok=True)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=WEB))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
GRAB = "(f)=>{window.renderFrame(f);return document.getElementById('c').toDataURL('image/jpeg',0.92)}"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
                          args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--no-sandbox'])
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    logs = []; page.on('console', lambda m: logs.append(f'{m.type}: {m.text}')); page.on('pageerror', lambda e: logs.append('PAGE ERROR: ' + str(e)))
    page.goto(URL)
    page.wait_for_function('window.ready || window.err', timeout=600000)
    if page.evaluate('window.err'): print('ERR', page.evaluate('window.err')); print('\n'.join(logs[-30:])); sys.exit(1)
    fps = page.evaluate('window.FPS || 30')
    tl = json.load(open(os.path.join(WEB, 'timeline.json'))); f0 = 0; jobs = []
    for sh in tl['shots']:
        n = max(2, round(sh['dur'] * fps))
        if not only or sh['id'] in only: jobs.append((f0 + n // 2, sh['id'], f0 / fps))
        f0 += n
    tiles = []
    for k, (fr, sid, t0) in enumerate(jobs):
        try: data = page.evaluate(GRAB, fr)
        except Exception as e: print('SHOT ERROR', sid, str(e)[:300], flush=True); continue
        im = Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB').resize((960, 540))
        im.save(os.path.join(out, f'{k + 1:02d}_{sid}.jpg'), quality=90)
        t = im.resize((480, 270)); d = ImageDraw.Draw(t); d.rectangle([0, 0, 200, 22], fill='#000'); d.text((4, 4), f'{k + 1}. {sid}  {t0:.1f}s', fill='#ff0'); tiles.append(t)
        print(f'{k + 1}/{len(jobs)} {sid}', flush=True)
    errs = [l for l in logs if 'ERROR' in l.upper()]
    if errs: print('\n'.join(errs[-10:]))
    cols = 6; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 480, rows * 270), '#000')
    for k, t in enumerate(tiles): sheet.paste(t, ((k % cols) * 480, (k // cols) * 270))
    sheet.save(os.path.join(out, 'sheet.jpg'), quality=88); print('sheet', os.path.join(out, 'sheet.jpg'))
    b.close()
