"""Cut list for part 2 (CH2..END): each shot starts on a VO word (seconds in audio/vo.mp3).
  python videos/02_pepsi_jet/tools/potong.py   -> web/timeline.json (part 1 kept, part 2 rebuilt) + web/dialog.json
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(HERE, '..', 'web'); FPS = 30
CUTS = """
c201 106.25 | c202 107.9 | c203 109.0 | c204 111.0 | c205 112.4 | c206 114.7 | c207 117.5 | c208 118.6 | c209 120.6 | c210 123.0
c211 124.6 | c212 126.4 | c213 128.4 | c214 130.0 | c215 132.2 | c216 133.6 | c217 134.6 | c218 135.7 | c219 138.2 | c219b 140.3
c220 142.5 | c221 143.5 | c222 144.9 | c223 146.3 | c224 149.4 | c225 152.2 | c226 154.4 | c227 156.3 | c228a 157.9 | c228 159.7
c229 161.6 | c230 164.2 | c231 167.2 | c232 169.3 | c233 170.9 | c234 174.0 | c235 176.6 | c236 178.3 | c237 180.2 | c238 181.5
c239 183.8 | c240 185.2 | c241 186.3 | c242 188.3 | c243 190.1 | c244 192.4 | c245 193.9 | c246 194.8 | c247 195.7 | c248 196.6
c249 198.3 | c250 201.5 | c251 203.1
c301 206.6 | c302 210.1 | c303 212.1 | c304 213.6 | c305 214.8 | c306 218.4 | c307 220.5 | c308 222.3 | c309 224.6 | c310 226.4
c311 227.6 | c312 230.5 | c312b 232.3 | c313 234.7 | c313b 236.5 | c314 239.0 | c315 240.7 | c316 241.9 | c317 244.0 | c318 246.6
c319 248.2 | c320 250.0 | c321 253.1 | c322 254.6 | c322b 256.6 | c323 258.6 | c323b 261.0
c401 263.3 | c402 265.4 | c403 268.4 | c404 270.1 | c404b 273.2 | c405a 275.5 | c405 277.4 | c406 279.5 | c407 280.8 | c408 281.8
c409 283.3 | c410 286.6 | c411 288.3 | c412 289.8 | c412b 291.5 | c413 293.7 | c414 295.5 | c415 297.4 | c415b 300.0 | c416 302.2
c417 304.7 | c418 307.3 | c419 309.1 | c420 311.8 | c421 315.3 | c422 317.1 | c423 320.8 | c423b 323.4 | c424 326.1 | c425 328.2
c501 331.4 | c502 333.3 | c503 335.0 | c504 336.5 | c505 338.8 | c506 340.8 | c507 342.4 | c508 345.8 | c509 348.4 | c510 350.2
c511 353.5 | c512 355.6 | c513 358.5 | c514 359.6 | c515 360.6 | c516 361.7 | c516b 364.0 | c517 366.5 | c518 369.2 | c518b 371.2
c519a 373.5 | c519 374.9 | c520 377.5 | c521 381.0 | c522 382.3 | c523 383.3 | c524 384.6 | c525 386.9 | c525b 389.4 | c526 391.4
c527 392.8 | c528 393.7 | c529 396.8 | c530 398.8
c601 401.5 | c602 403.7 | c603 405.4 | c604 408.8 | c605 409.8 | c606 413.0 | c607 414.2 | c608 415.7 | c609 417.4 | c610 418.6
c611 421.3 | c612 423.2 | c613 425.4 | c614a 428.6 | c614 430.7 | c615 432.5
c701 435.8 | c702 438.0 | c703 441.1 | c704 443.0 | c705 445.0 | c705b 447.4 | c706a 449.5 | c706 451.5 | c707 453.6 | c708 455.9
c709 457.5 | c710 460.0 | c711 462.3 | c712 465.2 | c713 468.2 | c714 471.8 | c715 475.0 | c716 476.9 | c717 479.8 | c718 481.3
"""
END = 483.75
SPEAK = {'d04_john': 'c205', 'd05_friend': 'c206', 'd06_john': 'c223', 'd07_todd': 'c248', 'd08_john': 'c249', 'd09_john': 'c317', 'd10_todd': 'c318', 'd11_lawyer': 'c415',
         'd12_john': 'c416', 'd13_officer': 'c423', 'd14_jlawyer': 'c508', 'd15_judge': 'c518', 'd16_todd': 'c529', 'd17_john': 'c530', 'd19_climber': 'c713', 'd20_john': 'c714'}
cuts = [(a.split()[0], float(a.split()[1])) for ln in CUTS.strip().splitlines() for a in ln.split('|')]
tl = json.load(open(os.path.join(WEB, 'timeline.json'))); p1 = [s for s in tl['shots'] if not s['id'].startswith(('c2', 'c3', 'c4', 'c5', 'c6', 'c7'))]
f = sum(max(2, int(s['dur'] * FPS + 0.5)) for s in p1); shots = list(p1); start = {}
assert abs(f / FPS - cuts[0][1]) < 0.1, (f / FPS, cuts[0])
for i, (sid, a) in enumerate(cuts):
    b = cuts[i + 1][1] if i + 1 < len(cuts) else END; fb = int(b * FPS + 0.5); assert fb - f >= 20, (sid, fb - f)
    start[sid] = f / FPS; shots.append({'id': sid, 'dur': round((fb - f) / FPS, 4)}); f = fb
json.dump({'fps': FPS, 'shots': shots}, open(os.path.join(WEB, 'timeline.json'), 'w'), indent=0)
vt = json.load(open(os.path.join(HERE, '..', 'audio', 'vo_timeline.json'))); dl = [d for d in json.load(open(os.path.join(WEB, 'dialog.json'))) if d['line'] not in SPEAK]
for l in vt['lines']:
    k = SPEAK.get(l['id'])
    if k: dl.append({'key': k, 'actor': 0, 'a': round(max(0, l['a'] - start[k]), 3), 'b': round(l['b'] - start[k], 3), 'line': l['id'], 'text': l['text']})
json.dump(dl, open(os.path.join(WEB, 'dialog.json'), 'w'), indent=1)
durs = [s['dur'] for s in shots]; print(len(shots), 'shots,', round(f / FPS, 2), 's, longest', max(durs), 'avg', round(sum(durs) / len(durs), 2), '| cuts/min', round(len(shots) / (f / FPS / 60), 1))
