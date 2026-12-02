// Pose sheets for rig v2 (2D card drawings only, no 3D render): node tools/posesheet.mjs <sheet> <out.png>
import { createRequire } from 'module';
const require = createRequire('/tmp/canvastest/');
const { createCanvas } = require('@napi-rs/canvas');
import * as C from '../web/cast2.js';
import { CAST, ROLE } from '../web/castlist.js';
import * as M from '../web/motion.js';

const [, , which = 'turn', out = '/tmp/sheet.png'] = process.argv;
const cell = (w, h) => ({ w, h });
function grid(rows, cols, cw, ch, draw, label) {
  const cv = createCanvas(cols * cw, rows * ch), g = cv.getContext('2d');
  g.fillStyle = '#f3efe6'; g.fillRect(0, 0, cv.width, cv.height);
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    g.save(); g.translate(c * cw, r * ch); g.strokeStyle = '#d8d0c0'; g.strokeRect(0, 0, cw, ch);
    g.beginPath(); g.moveTo(0, ch - 18); g.lineTo(cw, ch - 18); g.strokeStyle = '#b9ae98'; g.stroke();
    draw(g, r, c); g.restore();
    if (label) { g.fillStyle = '#333'; g.font = '14px sans-serif'; g.fillText(label(r, c), c * cw + 6, r * ch + 16); }
  }
  return cv;
}
// draw a person in a cell: design 600x1000 (feet at 980) scaled to the cell
function put(g, o, cw, ch, k = 0.42, dx = 0) { g.save(); g.translate(cw / 2 - 300 * k + dx, ch - 18 - 980 * k); g.scale(k, k); C.person(g, o); g.restore(); }

let cv;
if (which === 'cast') {
  // lineup for review: every character at a 3/4 angle with its name, plus a front view
  const names = Object.keys(CAST), cols = 6, rows = Math.ceil(names.length / cols), cw = 330, chh = 560;
  cv = grid(rows, cols, cw, chh, (g, r, c) => { const n = names[r * cols + c]; if (!n) return;
    put(g, { ...CAST[n], turn: 0, expr: 'neutral' }, cw, chh - 30, 0.36, -70);
    put(g, { ...CAST[n], turn: 35, expr: 'smile' }, cw, chh - 30, 0.36, 75);
    g.fillStyle = '#222'; g.font = 'bold 19px sans-serif'; g.textAlign = 'center'; g.fillText(ROLE[n] || n, cw / 2, chh - 10); g.textAlign = 'left'; }, () => '');
} else if (which === 'turn') {
  const names = Object.keys(CAST), turns = [0, 30, 60, 90, 135, 180, -45, -90];
  cv = grid(names.length, turns.length, 260, 460, (g, r, c) => put(g, { ...CAST[names[r]], turn: turns[c], expr: 'neutral' }, 260, 460), (r, c) => `${names[r]} ${turns[c]}°`);
} else if (which === 'expr') {
  const ex = C.EXPRESSIONS; const o = CAST.john;
  cv = grid(2, Math.ceil(ex.length / 2), 260, 300, (g, r, c) => { const e = ex[r * Math.ceil(ex.length / 2) + c]; if (!e) return; g.save(); g.translate(0, 210); put(g, { ...o, expr: e, turn: (c % 3 - 1) * 25 }, 260, 300, 0.62); g.restore(); }, (r, c) => ex[r * Math.ceil(ex.length / 2) + c] || '');
} else if (which === 'arms') {
  const P = [
    ['rest', {}], ['point fwd', { R: { fwd: 80, out: 10, bend: 5, hand: 'point' } }], ['wave', { R: { fwd: 10, out: 120, bend: 70, tw: -20, hand: 'open' } }],
    ['shrug', { L: { fwd: 20, out: 35, bend: 95, tw: -40, hand: 'open' }, R: { fwd: 20, out: 35, bend: 95, tw: -40, hand: 'open' } }],
    ['think', { R: { fwd: 30, out: 5, bend: 140, tw: 35, hand: 'fist' }, L: { fwd: 25, out: 8, bend: 95, tw: 60 } }],
    ['hold can', { R: { fwd: 40, out: 8, bend: 80, tw: 15, hand: 'grip', prop: C.can() } }],
    ['hips', { L: { fwd: -5, out: 40, bend: 100, tw: -80, hand: 'fist' }, R: { fwd: -5, out: 40, bend: 100, tw: -80, hand: 'fist' } }],
    ['present', { R: { fwd: 45, out: 45, bend: 25, tw: -20, hand: 'open' } }],
    ['arms up', { L: { fwd: 30, out: 150, bend: 20, hand: 'open' }, R: { fwd: 30, out: 150, bend: 20, hand: 'open' } }],
    ['facepalm', { R: { fwd: 25, out: 0, bend: 150, tw: 20, wrist: 30, hand: 'open' } }],
  ];
  const turns = [0, 45, 90, -60];
  cv = grid(P.length, turns.length, 260, 460, (g, r, c) => put(g, { ...CAST.john, turn: turns[c], arms: P[r][1] }, 260, 460), (r, c) => `${P[r][0]} ${turns[c]}°`);
}
if (which === 'walk' || which === 'walk3q') {
  // a 2 m walk in 2.4 s at 10 fps; profile (or 3/4) view, each frame placed where the body really is,
  // so a planted foot must sit on exactly the same spot from frame to frame
  const U = 1 / 0.00185, k = 0.3, fps = 10, dur = 2.4, N = Math.round(dur * fps) + 4, turn = which === 'walk' ? 90 : 55;
  cv = createCanvas(1500, 760); const g = cv.getContext('2d'); g.fillStyle = '#f3efe6'; g.fillRect(0, 0, 1500, 760);
  const base = 120, gy = 380; g.strokeStyle = '#b9ae98'; g.beginPath(); g.moveTo(0, gy); g.lineTo(1500, gy); g.stroke();
  const prev = {}; let slide = 0;
  for (let i = 0; i <= N; i++) {
    const t = i / (dur * fps), w = M.walk(t, 0, 1, [0, 0], [2, 0], { yaw0: 90, yaw1: 90 });
    const o = { ...CAST.john, turn, legs: { L: { f: w.legs.L.f * U, up: w.legs.L.up * U, pitch: w.legs.L.pitch }, R: { f: w.legs.R.f * U, up: w.legs.R.up * U, pitch: w.legs.R.pitch } },
      arms: { L: w.arms.L, R: w.arms.R }, lean: w.lean, headTurn: w.headTurn };
    for (const f of ['L', 'R']) { const wx = w.x + w.legs[f].f, up = w.legs[f].up; if (up === 0 && prev[f] && prev[f].up === 0) slide = Math.max(slide, Math.abs(wx - prev[f].wx)); prev[f] = { wx, up }; if (up === 0) { g.fillStyle = f === 'L' ? '#2a8' : '#c42'; g.fillRect(base + wx * U * k * Math.sin(turn * Math.PI / 180) - 2, gy + 4 + (f === 'L' ? 0 : 6), 4, 4); } }
    const row = i % 2, x = base + w.x * U * k * Math.sin(turn * Math.PI / 180) - 300 * k;
    g.save(); g.globalAlpha = 0.9; g.translate(x, (row ? 740 : gy) - 980 * k); g.scale(k, k); C.person(g, o); g.restore();
    g.fillStyle = '#333'; g.font = '12px sans-serif'; g.fillText(String(i), x + 300 * k - 4, (row ? 740 : gy) + 14);
  }
  g.fillStyle = '#111'; g.font = '16px sans-serif'; g.fillText(`max foot slide while planted: ${(slide * 1000).toFixed(1)} mm`, 20, 24);
}
if (which === 'film' || which === 'film3q') {
  // filmstrip: fixed camera window, one panel per frame (10 fps): a planted foot stays on the same mark
  const U = 1 / 0.00185, k = 0.27, fps = 10, dur = 2.4, turn = which === 'film' ? 90 : 50, sx = Math.sin(turn * Math.PI / 180);
  const frames = []; for (let i = 0; i <= 25; i++) frames.push(i);
  const pw = 2.6 * U * k * sx + 160, ph = 330, cols = 6, rows = Math.ceil(frames.length / cols);
  cv = createCanvas(cols * pw, rows * ph); const g = cv.getContext('2d'); g.fillStyle = '#f3efe6'; g.fillRect(0, 0, cv.width, cv.height);
  frames.forEach((i, n) => {
    const px = (n % cols) * pw, py = Math.floor(n / cols) * ph, gy = py + ph - 24;
    g.strokeStyle = '#cfc6b4'; g.strokeRect(px, py, pw, ph); g.strokeStyle = '#b9ae98'; g.beginPath(); g.moveTo(px, gy); g.lineTo(px + pw, gy); g.stroke();
    for (let m = 0; m <= 26; m++) { g.fillStyle = '#d8d0c0'; g.fillRect(px + 60 + m * 0.1 * U * k * sx, gy, 1, 6); }
    const t = i / (dur * fps), w = M.walk(t, 0, 1, [0, 0], [2, 0], { yaw0: 90, yaw1: 90 });
    const o = { ...CAST.john, turn, legs: { L: { f: w.legs.L.f * U, up: w.legs.L.up * U, pitch: w.legs.L.pitch }, R: { f: w.legs.R.f * U, up: w.legs.R.up * U, pitch: w.legs.R.pitch } },
      arms: { L: w.arms.L, R: w.arms.R }, lean: w.lean, headTurn: w.headTurn };
    g.save(); g.beginPath(); g.rect(px, py, pw, ph); g.clip(); g.translate(px + 60 + w.x * U * k * sx - 300 * k, gy - 980 * k); g.scale(k, k); C.person(g, o); g.restore();
    g.fillStyle = '#333'; g.font = '13px sans-serif'; g.fillText(`${i}  (${(i / fps).toFixed(1)}s)`, px + 6, py + 16);
  });
}
import('fs').then((fs) => { fs.writeFileSync(out, cv.toBuffer('image/png')); console.log('wrote', out, cv.width, cv.height); });
