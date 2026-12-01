# Real recorded SFX from BigSoundBank.com (Joseph Sardin, CC0 1.0).
#   python tools/realsfx.py cari <word>          -> list id | title | length | description
#   python tools/realsfx.py ambil <id> <name> [max_seconds]  -> assets/sfx/real/<name>.mp3 (+ INDEX.json)
import json, os, re, subprocess, sys, urllib.request, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, 'assets', 'sfx', 'real'); os.makedirs(DIR, exist_ok=True)
IDX = os.path.join(DIR, 'INDEX.json')
UA = {'User-Agent': 'Mozilla/5.0'}
def get(url): return subprocess.run(['curl', '-sL', '--max-time', '60', url], capture_output=True, check=True).stdout
def cari(q):
    h = get('https://bigsoundbank.com/search?q=' + urllib.parse.quote(q)).decode('utf8', 'ignore')
    for blk in h.split("<div class='resultats'>")[1:]:
        m = re.search(r"href='/([^']+)-s(\d{4,5})\.html'>([^<]+)</a>", blk); d = re.search(r"</div></div><div>(.*?)<a href='/categories", blk, re.S); L = re.search(r'Length: ([0-9:]+)', blk)
        if m: print(f"{m.group(2)} | {html.unescape(m.group(3))} | {L.group(1) if L else '?'} | {html.unescape(re.sub('<[^>]+>', '', d.group(1)))[:110] if d else ''}")
def ambil(i, name, maxs=3.0):
    raw = os.path.join(DIR, f'_{i}.mp3'); open(raw, 'wb').write(get(f'https://bigsoundbank.com/UPLOAD/mp3/{i}.mp3'))
    out = os.path.join(DIR, name + '.mp3'); fo = max(0.05, min(0.4, float(maxs) * 0.15))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', raw, '-af', f'silenceremove=start_periods=1:start_threshold=-45dB,atrim=0:{maxs},afade=t=out:st={max(0, float(maxs) - fo)}:d={fo},aresample=44100', '-ac', '2', '-b:a', '160k', out], check=True); os.remove(raw)
    idx = json.load(open(IDX)) if os.path.exists(IDX) else {}
    idx[name] = {'id': i, 'source': f'https://bigsoundbank.com/sound-{i}', 'license': 'CC0 1.0 (BigSoundBank, Joseph Sardin)', 'max_s': float(maxs)}
    json.dump(idx, open(IDX, 'w'), indent=1, ensure_ascii=False); print('ok', out)
if __name__ == '__main__':
    import urllib.parse
    {'cari': lambda: cari(sys.argv[2]), 'ambil': lambda: ambil(*sys.argv[2:])}[sys.argv[1]]()
