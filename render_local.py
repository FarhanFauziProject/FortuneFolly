"""Fortune Folly renderer - runs on your own computer (uses your GPU through Chrome).

  python render_local.py full              -> out/video_full.mp4  (1920x1080, all frames, + vo.mp3 if present)
  python render_local.py preview           -> out/preview.mp4     (every 2nd frame, 15 fps, quick check)
  python render_local.py stills 45 150 225 -> out/still_0045.jpg ...
  python render_local.py gpu               -> cek GPU yang dipakai (harus NVIDIA RTX)
  python render_local.py sheet             -> out/cek_glitch.jpg  (one still per shot, to check for glitches)

Timing lives in web/timeline.json (one entry per shot, duration in seconds).
Put the ElevenLabs voice-over in this folder as vo.mp3 and it is mixed in automatically.
"""
import sys, os, base64, time, functools, threading, subprocess, http.server, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'out')
# proyek.json (optional) = the video being worked on; without it this renders the Heatball video in web/
import json as _json
PROJ = _json.load(open(os.path.join(ROOT, 'proyek.json'), encoding='utf8')) if os.path.exists(os.path.join(ROOT, 'proyek.json')) else None
WEB = os.path.join(ROOT, PROJ['web']) if PROJ else os.path.join(ROOT, 'web')
OUTV = os.path.join(ROOT, PROJ.get('out', 'out')) if PROJ else OUT  # finished videos of this project
os.makedirs(OUT, exist_ok=True); os.makedirs(OUTV, exist_ok=True)


def ffmpeg_exe():
    exe = shutil.which('ffmpeg')
    if exe:
        return exe
    import imageio_ffmpeg  # pip install imageio-ffmpeg (ships its own ffmpeg)
    return imageio_ffmpeg.get_ffmpeg_exe()


def find_vo():
    if PROJ:
        return None  # the project's mixer (campur) adds narration, dialogue and SFX afterwards
    for name in ('vo.mp3', 'vo.wav', 'vo.m4a'):
        p = os.path.join(ROOT, name)
        if os.path.exists(p):
            return p
    return None


handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=WEB)
handler.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/index.html'
GRAB = "(f)=>{window.renderFrame(f);return document.getElementById('c').toDataURL('image/jpeg',0.95)}"


def main():
    from playwright.sync_api import sync_playwright
    mode = sys.argv[1] if len(sys.argv) > 1 else 'full'
    with sync_playwright() as p:
        # Real window (not headless) + ANGLE on Direct3D 11 so Chrome uses the GPU, placed off-screen.
        args = ['--ignore-gpu-blocklist', '--enable-gpu', '--enable-gpu-rasterization', '--use-angle=d3d11',
                '--force_high_performance_gpu', '--window-position=-2400,0', '--window-size=1940,1150']
        try:
            browser = p.chromium.launch(channel='chrome', headless=False, args=args)
        except Exception:
            browser = p.chromium.launch(headless=False, args=args)
        page = browser.new_page(viewport={'width': 1920, 'height': 1080})
        gpu = page.evaluate("""() => { const g = document.createElement('canvas').getContext('webgl2'); if (!g) return 'NO WEBGL';
            const e = g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER); }""")
        print('GPU yang dipakai:', gpu, '| proyek:', PROJ['web'] if PROJ else 'web (Heatball)')
        if 'NVIDIA' not in gpu.upper() and 'RTX' not in gpu.upper():
            print('!! BUKAN RTX. Buka Settings > System > Display > Graphics, tambahkan Google Chrome,')
            print('!! pilih Options > High performance (NVIDIA), simpan, lalu jalankan lagi.')
            if mode == 'gpu':
                browser.close(); return
        elif mode == 'gpu':
            print('OK, render akan memakai RTX.'); browser.close(); return
        logs = []
        def report(msg):
            try:
                os.makedirs(os.path.join(ROOT, 'qa'), exist_ok=True)
                with open(os.path.join(ROOT, 'qa', 'render_error.txt'), 'w', encoding='utf8') as fh: fh.write(msg + '\n\n' + '\n'.join(logs[-60:]))
                subprocess.run(['git', 'add', '--', 'qa/render_error.txt'], cwd=ROOT)
            except Exception:
                pass
        page.on('pageerror', lambda e: (print('PAGE ERROR:', e), logs.append('PAGE ERROR: ' + str(e))))
        page.on('console', lambda m: logs.append(f'{m.type}: {m.text}'))
        page.goto(URL)
        try:
            page.wait_for_function('window.ready || window.err', timeout=300000)
        except Exception as e:
            report('timeout waiting for the page: ' + str(e)); raise
        if page.evaluate('window.err'):
            print('Error:', page.evaluate('window.err')); report('window.err: ' + str(page.evaluate('window.err'))); sys.exit(1)
        total, fps = page.evaluate('window.TOTAL'), page.evaluate('window.FPS || 30')

        if mode == 'sheet' and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobs', 'thumb.json')):
            # thumbnail candidates: full-size stills stacked into cek_glitch.jpg (the agent sends that file back)
            import io, json
            from PIL import Image
            specs = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jobs', 'thumb.json'))); ims = []
            for k, s in enumerate(specs):
                data = page.evaluate("(s)=>{window.renderThumb(s);return document.getElementById('c').toDataURL('image/png')}", s)
                ims.append(Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')); print(f'thumb {k + 1}/{len(specs)}', flush=True)
            sheet = Image.new('RGB', (1920, 1080 * len(ims)))
            for k, im in enumerate(ims): sheet.paste(im.resize((1920, 1080)), (0, k * 1080))
            out = os.path.join(OUT, 'cek_glitch.jpg'); sheet.save(out, quality=93); print('Selesai:', out)
            browser.close(); return

        if mode == 'sheet':
            import io, json
            from PIL import Image, ImageDraw
            tl = json.load(open(os.path.join(WEB, 'timeline.json'))); f0 = 0; tiles = []
            try: cover = json.load(open(os.path.join(WEB, 'coverage.json')))
            except Exception: cover = {}
            seen, jobs = {}, []
            for sh in tl['shots']:  # one still per CUT (coverage pieces included), from the middle of each piece
                n = max(2, round(sh['dur'] * fps)); seen[sh['id']] = seen.get(sh['id'], 0) + 1
                key = sh['id'] if seen[sh['id']] == 1 else f"{sh['id']}#{seen[sh['id']]}"; parts = len(cover.get(key, [])) or ((PROJ or {}).get('frames_per_shot', 1))
                for p in range(parts): jobs.append((f0 + int(n * (p + 0.5) / parts), key + (f' {p + 1}/{parts}' if parts > 1 else '')))
                f0 += n
            sbdir = os.path.join(OUT, 'sb'); os.makedirs(sbdir, exist_ok=True)  # full-size stills too, so each cut can be checked up close
            for f in os.listdir(sbdir):
                if f.endswith('.jpg'): os.remove(os.path.join(sbdir, f))
            for k, (fr, name) in enumerate(jobs):
                data = page.evaluate(GRAB, fr)
                big = Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')
                big.resize((960, 540)).save(os.path.join(sbdir, f"{k + 1:02d}_{name.split(' ')[0].replace('#', '_')}.jpg"), quality=88)
                cell = big.resize((640, 360)); dc = ImageDraw.Draw(cell); dc.rectangle([0, 0, 150, 16], fill='#000'); dc.text((3, 2), f"{k + 1}. {name}  {fr / fps:.1f}s", fill='#ff0')
                if k % 9 == 0: grid = Image.new('RGB', (1920, 1080))
                grid.paste(cell, ((k % 9 % 3) * 640, (k % 9 // 3) * 360))
                if k % 9 == 8 or k == len(jobs) - 1: grid.save(os.path.join(sbdir, f'g_{k // 9:02d}.jpg'), quality=85)  # 3x3 review sheets
                im = big.resize((480, 270))
                d = ImageDraw.Draw(im); d.rectangle([0, 0, 190, 22], fill='#000'); d.text((4, 4), f"{k + 1}. {name}  {fr / fps:.1f}s", fill='#ff0')
                tiles.append(im); print(f'shot {k + 1}/{len(jobs)}', flush=True)
            cols = PROJ.get('frames_per_shot', 6) if PROJ else 6; cols = cols if cols > 1 else 6; rows = (len(tiles) + cols - 1) // cols; sheet = Image.new('RGB', (cols * 480, rows * 270), '#000')
            for k, im in enumerate(tiles): sheet.paste(im, ((k % cols) * 480, (k // cols) * 270))
            out = os.path.join(OUT, 'cek_glitch.jpg'); sheet.save(out, quality=85); print('Selesai:', out)
            browser.close(); return

        if mode == 'stills':
            for f in [int(x) for x in sys.argv[2:]] or [0, total // 2, total - 1]:
                data = page.evaluate(GRAB, f)
                open(os.path.join(OUT, f'still_{f:04d}.jpg'), 'wb').write(base64.b64decode(data.split(',')[1]))
                print('still', f)
            browser.close(); return

        step = 2 if mode == 'preview' else 1
        out_fps = fps // step
        silent = os.path.join(OUTV, '_video_noaudio.mp4')
        ff = subprocess.Popen([ffmpeg_exe(), '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(out_fps), '-c:v', 'mjpeg', '-i', '-',
                               '-c:v', 'libx264', '-crf', '17' if step == 1 else '24', '-preset', 'medium' if step == 1 else 'veryfast',
                               '-pix_fmt', 'yuv420p', silent], stdin=subprocess.PIPE)
        frames = list(range(0, total, step)); t0 = time.time()
        for i, f in enumerate(frames):
            try:
                data = page.evaluate(GRAB, f)
            except Exception as e:
                report(f'frame {f}: {e}'); raise
            ff.stdin.write(base64.b64decode(data.split(',')[1]))
            if i % 30 == 0:
                el = time.time() - t0; left = el / (i + 1) * (len(frames) - i - 1)
                print(f'frame {i + 1}/{len(frames)}  ~{left / 60:.1f} menit lagi', flush=True)
        ff.stdin.close(); ff.wait(); browser.close()

    target = os.path.join(OUTV, 'video_full.mp4' if step == 1 else 'preview.mp4')
    vo = find_vo()
    if vo:
        subprocess.run([ffmpeg_exe(), '-v', 'error', '-y', '-i', silent, '-i', vo, '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', target], check=True)
        os.remove(silent); print('VO digabung:', os.path.basename(vo))
    else:
        os.replace(silent, target); print('Belum ada vo.mp3 - video tanpa suara.')
    print('Selesai:', target, f'({total / fps:.1f} detik)')


if __name__ == '__main__':
    main()
    srv.shutdown()
