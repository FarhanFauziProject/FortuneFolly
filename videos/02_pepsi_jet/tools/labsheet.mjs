// 2D motion check (characters only, no 3D set): emulates the renderer's timeline, lip-sync and acting layer,
// projects each actor with the shot camera (pinhole) and draws the rig-v2 cards. node tools/labsheet.mjs out.png [shot ...]
import { createRequire } from 'module';
const require = createRequire('/tmp/canvastest/');
const { createCanvas } = require('@napi-rs/canvas');
import fs from 'fs';
import * as C from '../web/cast2.js';
import { buildShots } from '../web/shots.js';
import { act, isTalk } from '../web/acting.js';
const W = '../web/'.replace('../', new URL('..', import.meta.url).pathname);
const tl = JSON.parse(fs.readFileSync(W + 'timeline.json')), DIALOG = JSON.parse(fs.readFileSync(W + 'dialog.json'));
let MOUTH = {}; try { MOUTH = JSON.parse(fs.readFileSync(W + 'mouth.json')); } catch (e) {}
const fps = tl.fps || 30, SH = buildShots(C, fps);
let f0 = 0; const SHOTS = tl.shots.map((s) => { const n = Math.max(2, Math.round(s.dur * fps)); const o = { id: s.id, key: s.id, a: f0, n }; f0 += n; return o; });
function speak(st, sh, f) {
  const ls = DIALOG.filter((d) => d.key === sh.key); if (!ls.length || !st.actors) return st; const sec = (f - sh.a) / fps; st.actors = st.actors.slice();
  ls.forEach((d, n) => { const a = st.actors[d.actor]; if (!a || !(sec >= d.a && sec <= d.b)) return; const m = MOUTH[d.line], i = Math.floor((sec - d.a) * ((m && m.fps) || 30));
    st.actors[d.actor] = { ...a, o: { ...a.o, talk: m ? { open: m.o[i] || 0, round: m.r[i] || 0 } : 0.5, emph: m ? m.e[i] || 0 : 0, speaking: true, line: n } }; });
  return st;
}
const raw = (sh, f) => { const t = Math.min(1, Math.max(0, (f - sh.a) / Math.max(1, sh.n - 1))); const st = SH[sh.id](t, f - sh.a); return speak(st, sh, f); };
function stateAt(sh, f) { const st = raw(sh, f); if (!st.actors) return st; const near = [-6, -3, 3, 6].map((d) => raw(sh, Math.min(sh.a + sh.n - 1, Math.max(sh.a, f + d))).actors || []);
  st.talkK = st.actors.map((a, i) => { let n = isTalk(a) ? 1 : 0; near.forEach((ac) => { if (ac[i] && isTalk(ac[i])) n++; }); return n / 5; }); return st; }
// pinhole camera
function camera(c) { const p = c.pos, l = c.look; let f = [l[0] - p[0], l[1] - p[1], l[2] - p[2]]; const n = Math.hypot(...f); f = f.map((v) => v / n);
  let r = [f[2], 0, -f[0]]; const rn = Math.hypot(...r); r = r.map((v) => -v / rn); const u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]];
  return { p, f, r, u, foc: 270 / Math.tan(((c.fov || 36) * Math.PI) / 360) }; }
const project = (cam, q) => { const d = [q[0] - cam.p[0], q[1] - cam.p[1], q[2] - cam.p[2]], z = d[0] * cam.f[0] + d[1] * cam.f[1] + d[2] * cam.f[2]; return { x: 480 + (cam.foc * (d[0] * cam.r[0] + d[1] * cam.r[1] + d[2] * cam.r[2])) / z, y: 270 - (cam.foc * (d[0] * cam.u[0] + d[1] * cam.u[1] + d[2] * cam.u[2])) / z, z }; };
const [, , out = '/tmp/lab.png', ...only] = process.argv, use = SHOTS.filter((s) => !only.length || only.includes(s.id)), per = 6;
const cv = createCanvas(per * 480, use.length * 270), g = cv.getContext('2d');
use.forEach((sh, r) => { for (let c = 0; c < per; c++) {
  const f = sh.a + Math.round((sh.n - 1) * (c + 0.5) / per), st = stateAt(sh, f), cam = camera(st.cam);
  const camPos = { x: cam.p[0], y: cam.p[1], z: cam.p[2] }, acts = (st.actors || []).map((a, i) => act(a, i, f, st.actors, st, camPos));
  const tile = createCanvas(960, 540), t = tile.getContext('2d'); const gr = t.createLinearGradient(0, 0, 0, 540); gr.addColorStop(0, '#cfd8e3'); gr.addColorStop(1, '#b6a58c'); t.fillStyle = gr; t.fillRect(0, 0, 960, 540);
  t.strokeStyle = 'rgba(60,50,40,0.35)'; t.lineWidth = 1; for (let k = -6; k <= 6; k++) { for (const [a, b] of [[[k, 0, -8], [k, 0, 8]], [[-8, 0, k], [8, 0, k]]]) { const A = project(cam, a), B = project(cam, b); if (A.z > 0.2 && B.z > 0.2) { t.beginPath(); t.moveTo(A.x, A.y); t.lineTo(B.x, B.y); t.stroke(); } } }
  acts.map((a) => ({ a, p: project(cam, [a.x, a.y || 0, a.z]) })).sort((u, v) => v.p.z - u.p.z).forEach(({ a, p }) => {
    if (p.z < 0.2) return; const k = (cam.foc / p.z) * 0.00185 * (a.s || 1); t.save(); t.translate(p.x - 300 * k, p.y - 980 * k); t.scale(k, k); C.person(t, a.o); t.restore(); });
  g.drawImage(tile, c * 480, r * 270, 480, 270); g.fillStyle = '#000'; g.fillRect(c * 480, r * 270, 150, 18); g.fillStyle = '#ff0'; g.font = '12px sans-serif'; g.fillText(`${sh.id} ${((f - sh.a) / fps).toFixed(1)}s`, c * 480 + 4, r * 270 + 13);
} });
fs.writeFileSync(out, cv.toBuffer('image/png')); console.log('wrote', out);
