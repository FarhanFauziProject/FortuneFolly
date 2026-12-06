// Draws the rig-v2 cut-out characters for video 3 into transparent PNG cards, one per actor per frame.
// Blender owns the world, the camera and where everybody stands; this file owns how they act:
// turn toward/away from the camera, lip-sync from the VO envelope, blinks and darting eyes, heads that turn
// to the speaker, beat gestures, idle weight shifts, walk cycles, and the pose each shot asks for.
// Coordinates arrive already converted to the three.js convention used by acting.js: x right, z = -blender y.
import * as C from './cast3.js';
import * as M from './motion.js';
import { act } from './acting.js';
import { CAST } from './castlist3.js';

const PADX = 150, PADY = 300, DW = 900, DH = 1300;    // design space of a card (person at +150, +300)
const R = M.ARM;
const cv = document.createElement('canvas'); const g = cv.getContext('2d');

// props drawn at the hand
const keg = (g, x, y) => { g.save(); g.translate(x - 6, y + 78); g.scale(1.5, 1.5);   // 5-gallon Vine-Glo keg (~0.4 m)
  const st = (f, b) => { g.beginPath(); b(); g.fillStyle = f; g.fill(); g.lineWidth = 5.5; g.strokeStyle = C.INK; g.stroke(); };
  st('#8a5a2e', () => { g.ellipse(0, 0, 70, 92, 0, 0, Math.PI * 2); });
  g.lineWidth = 6.5; g.strokeStyle = '#3a3a3a'; for (const yy of [-50, 50]) { g.beginPath(); g.ellipse(0, yy, 66, 14, 0, 0, Math.PI); g.stroke(); }
  g.fillStyle = '#efe6cc'; g.fillRect(-36, -20, 72, 34); g.lineWidth = 4; g.strokeStyle = C.INK; g.strokeRect(-36, -20, 72, 34);
  g.fillStyle = '#9a2a2c'; g.font = 'bold 15px sans-serif'; g.textAlign = 'center'; g.fillText('VINE-GLO', 0, 3);
  g.restore(); };
const glass = (g, x, y) => { g.save(); g.translate(x, y - 40);
  g.beginPath(); g.moveTo(-24, -40); g.lineTo(24, -40); g.lineTo(14, 20); g.lineTo(-14, 20); g.closePath(); g.fillStyle = '#7a1f2e'; g.fill(); g.lineWidth = 6; g.strokeStyle = C.INK; g.stroke();
  g.beginPath(); g.moveTo(0, 20); g.lineTo(0, 54); g.moveTo(-16, 54); g.lineTo(16, 54); g.stroke(); g.restore(); };
const phone = (g, x, y) => { g.save(); g.translate(x, y);
  g.beginPath(); g.ellipse(0, -10, 14, 30, 0, 0, Math.PI * 2); g.fillStyle = '#1e1e1e'; g.fill(); g.lineWidth = 6; g.strokeStyle = C.INK; g.stroke(); g.restore(); };
const brickProp = (g, x, y) => { g.save(); g.translate(x - 20, y - 40); g.scale(1.35, 1.35);   // Vino Sano brick held up to the viewer
  g.beginPath(); g.rect(-78, -46, 156, 92); g.fillStyle = '#efe2bf'; g.fill(); g.lineWidth = 8; g.strokeStyle = C.INK; g.stroke();
  g.fillStyle = '#b5372c'; g.fillRect(-74, -42, 148, 30); g.fillStyle = '#f4ead0'; g.font = 'bold 22px sans-serif'; g.textAlign = 'center'; g.fillText('VINO SANO', 0, -19);
  g.fillStyle = '#b5372c'; g.font = 'bold 15px sans-serif'; g.fillText('WARNING', 0, 12); g.fillStyle = '#6b6257'; for (let i = 0; i < 3; i++) g.fillRect(-52, 20 + i * 8, 104 - i * 18, 4);
  g.restore(); };
const jug2d = (g, x, y) => { g.save(); g.translate(x - 4, y + 64); g.scale(1.6, 1.6);   // stoneware jug of "juice" (v4: shaken by the customer)
  g.lineWidth = 5; g.strokeStyle = C.INK;
  g.beginPath(); g.arc(42, -8, 21, -1.25, 1.25); g.lineWidth = 8; g.stroke(); g.lineWidth = 5;            // pegangan
  g.beginPath(); g.ellipse(0, 18, 50, 58, 0, 0, Math.PI * 2); g.fillStyle = '#d9c9a2'; g.fill(); g.stroke();
  g.beginPath(); g.ellipse(0, -26, 30, 12, 0, 0, Math.PI * 2); g.fillStyle = '#8a5a3a'; g.fill(); g.stroke();   // glasir atas
  g.beginPath(); g.rect(-13, -60, 26, 30); g.fillStyle = '#d9c9a2'; g.fill(); g.stroke();
  g.beginPath(); g.rect(-11, -74, 22, 15); g.fillStyle = '#b0844f'; g.fill(); g.stroke();                       // gabus
  g.fillStyle = '#f4ead0'; g.fillRect(-36, 4, 72, 32); g.lineWidth = 4; g.strokeRect(-36, 4, 72, 32);
  g.fillStyle = '#7a1a2e'; g.font = 'bold 21px sans-serif'; g.textAlign = 'center'; g.fillText('JUICE', 0, 28);
  g.restore(); };
const hat2d = (g, x, y) => { g.save(); g.translate(x - 48, y + 6);   // topi jerami dipegang di depan perut (petani memohon ke Farm Board)
  g.lineWidth = 6; g.strokeStyle = C.INK;
  g.beginPath(); g.ellipse(0, 6, 118, 30, 0, 0, Math.PI * 2); g.fillStyle = '#d9b86a'; g.fill(); g.stroke();
  g.beginPath(); g.moveTo(-74, 2); g.lineTo(-68, -62); g.quadraticCurveTo(0, -74, 68, -62); g.lineTo(74, 2); g.quadraticCurveTo(0, 14, -74, 2); g.closePath(); g.fillStyle = '#e2c47a'; g.fill(); g.stroke();
  g.beginPath(); g.moveTo(-72, -14); g.quadraticCurveTo(0, -4, 72, -14); g.lineTo(70, -34); g.quadraticCurveTo(0, -24, -70, -34); g.closePath(); g.fillStyle = '#8c2f2f'; g.fill(); g.stroke();
  g.beginPath(); g.ellipse(0, -64, 68, 11, 0, 0, Math.PI * 2); g.fillStyle = '#e8cc86'; g.fill(); g.stroke();
  g.restore(); };
const bottle2d = (g, x, y) => { g.save(); g.translate(x, y - 30);   // dark wine bottle with a cream label
  g.lineWidth = 6; g.strokeStyle = C.INK;
  g.beginPath(); g.roundRect(-20, -30, 40, 96, 8); g.fillStyle = '#23402a'; g.fill(); g.stroke();
  g.beginPath(); g.rect(-8, -66, 16, 38); g.fillStyle = '#23402a'; g.fill(); g.stroke();
  g.fillStyle = '#b0844f'; g.fillRect(-7, -76, 14, 12);
  g.fillStyle = '#efe6cc'; g.fillRect(-16, 4, 32, 30); g.lineWidth = 3; g.strokeRect(-16, 4, 32, 30);
  g.fillStyle = 'rgba(255,255,255,0.35)'; g.fillRect(-14, -22, 6, 60); g.restore(); };
const funnel2d = (g, x, y) => { g.save(); g.translate(x, y - 24);   // tin funnel used when filtering
  g.lineWidth = 6; g.strokeStyle = C.INK;
  g.beginPath(); g.moveTo(-44, -40); g.lineTo(44, -40); g.lineTo(8, 10); g.lineTo(8, 40); g.lineTo(-8, 40); g.lineTo(-8, 10); g.closePath();
  g.fillStyle = '#b9bcc0'; g.fill(); g.stroke();
  g.beginPath(); g.ellipse(0, -40, 44, 9, 0, 0, Math.PI * 2); g.fillStyle = '#5b1f4a'; g.fill(); g.stroke(); g.restore(); };
const paper = (g, x, y) => { g.save(); g.translate(x, y - 50); g.fillStyle = '#f4efdf'; g.fillRect(-55, -70, 110, 140); g.lineWidth = 6; g.strokeStyle = C.INK; g.strokeRect(-55, -70, 110, 140);
  g.fillStyle = '#9a9384'; for (let i = 0; i < 5; i++) g.fillRect(-40, -50 + i * 22, 80 - (i % 2) * 20, 7); g.restore(); };

// how each character stands when nothing else is asked (variety instead of identical arms everywhere)
const IDLE = {
  salesman: { L: 'hips' }, woodcock: { L: 'cross', R: 'cross' }, judge: {}, manager: { R: 'pocket' }, agent: { L: 'hips' },
  partner: { R: 'pocket' }, inspector: { L: 'hips' }, druggist: { L: 'cross', R: 'cross' }, willebrandt: { L: 'cross', R: 'cross' },
  wb_cap: { L: 'cross', R: 'cross' }, reporter1: { R: 'pocket' }, reporter3: { L: 'pocket' }, grower2: { L: 'hips', R: 'hips' },
  sales2: { R: 'pocket' }, board1: { L: 'cross', R: 'cross' }, cust_str: { L: 'pocket' },
};
const armOf = (name, s) => (name === 'cross' ? R.cross(s) : name === 'hips' ? R.hips(s) : name === 'pocket' ? R.pocket(s) : R.rest(s));

// shot actions (from blender/shots.py) -> pose and face for one actor at shot time t (seconds) of T
function pose(nm, acts, t, T) {
  const o = {}; const id = IDLE[nm] || {}; let arms = { L: armOf(id.L, -1), R: armOf(id.R, 1) };
  // every authored move: a small counter-move first (anticipation), then past the target and back (follow-through)
  const ramp = (a = 0.04, b = 0.5) => M.ease.back(M.clamp((t - a) / (b - a)), 1.1);
  const set = (side, target) => { const s = side === 'R' ? 1 : -1; arms[side] = M.armMix(C.armFK, s, arms[side], target, ramp()); };
  for (const a of acts) {
    const k = a[0];
    if (k === 'smile') o.expr = 'smile';
    else if (k === 'look') o.gaze = [M.clamp(a[2] / 0.03, -1, 1), M.clamp(-a[3] / 0.03, -1, 1)];
    else if (k === 'turn') o.headTurn = a[2] * 57.3 * M.ease.sm(t / 0.5);
    else if (k === 'shake') { set('R', { fwd: 62, out: 16, bend: 18, tw: 0, hand: 'open' }); o.expr = o.expr || 'smile'; o.busy = true; }
    else if (k === 'arm') { const side = a[2] || 'R'; set(side, { fwd: Math.min(150, a[3] || 60) * 0.9, out: 30, bend: 10, tw: 0, hand: 'point' }); o.busy = true; }
    else if (k === 'hands_up') { set('L', R.cheer(-1)); set('R', R.cheer(1)); o.expr = 'shock'; o.busy = true; }
    else if (k === 'shrug') { set('L', R.shrug(-1)); set('R', R.shrug(1)); o.expr = 'doubt'; o.busy = true; }
    else if (k === 'carry') { arms.L = R.hold(-1); arms.R = R.hold(1, keg); o.busy = true; }
    else if (k === 'bend') { o.lean = 18 * M.ease.sm(t / 0.6); o.crouch = 40 * M.ease.sm(t / 0.6); set('R', R.hold(1)); o.busy = true; }
    else if (k === 'phone') { set('R', R.phone(1)); arms.R = { ...arms.R, prop: phone }; o.busy = true; }
    else if (k === 'toast') { set('R', R.holdUp(1)); arms.R = { ...arms.R, prop: glass }; o.expr = 'grin'; o.busy = true; }
    else if (k === 'read') { set('R', R.read(1)); arms.R = { ...arms.R, prop: paper }; o.busy = true; }
    else if (k === 'expr') o.expr = a[2];
    // ---- hero acting (each has a start, a peak and a settle) ----
    else if (k === 'present') {                      // salesman shows the brick and taps the warning
      const tap = t > 0.3 ? Math.max(0, Math.sin((t - 0.3) * 10)) : 0;
      arms.R = { ik: [44, 468, 190], pole: [1, 0.7, -0.1], hand: 'grip', prop: brickProp };
      arms.L = { ik: [6, 470 - 14 * tap, 236 + 10 * tap], pole: [-1, 0.5, -0.3], hand: 'point' }; o.expr = o.expr || 'scheme'; o.busy = true; }
    else if (k === 'wink') { const t0 = a[2] === undefined ? 0.25 : a[2]; const w = M.clamp((t - t0) / 0.08) * (1 - M.clamp((t - t0 - 0.45) / 0.1));
      o.wink = 1; o.winkK = w; if (w > 0.2) { o.expr = 'smug'; o.headTilt = (o.headTilt || 0) + 5 * w; } }
    else if (k === 'glance') { o.lookCam = 1; o.gaze = [0, 0]; }
    else if (k === 'react') {                         // anticipation -> hit -> settle
      const tp = a[3] === undefined ? 0.3 : a[3];
      if (t < tp) { o.crouch = (o.crouch || 0) + 10 * M.clamp(t / tp); }
      else { const d = t - tp; o.expr = a[2]; o.browUp = (o.browUp || 0) + 16 * Math.exp(-d * 3.5); o.lean = (o.lean || 0) - 6 * Math.exp(-d * 3); o.headTilt = (o.headTilt || 0) + 4 * Math.exp(-d * 2); } }
    else if (k === 'facepalm') { set('R', R.facepalm(1)); o.expr = o.expr || 'sad'; o.busy = true; }
    else if (k === 'clap') { const c = 0.5 + 0.5 * Math.sin(t * 13); arms.L = R.clap(-1, c); arms.R = R.clap(1, c); o.expr = o.expr || 'grin'; o.busy = true; }
    else if (k === 'nervous') { o.sweat = (t * 0.7) % 1; o.expr = o.expr || 'worried'; o.gaze = [0.8 * Math.sin(t * 2.6), 0.1]; o.headTurn = (o.headTurn || 0) + 10 * Math.sin(t * 1.3); }
    else if (k === 'slump') { const s_ = M.ease.sm(M.clamp(t / 0.7)); o.lean = (o.lean || 0) + 8 * s_; o.crouch = (o.crouch || 0) + 26 * s_; o.expr = o.expr || 'sad'; o.headTilt = (o.headTilt || 0) - 4 * s_; }
    else if (k === 'nod') { o.nod = (o.nod || 0) + 9 * Math.sin(t * 9) * Math.exp(-t * 1.2); }
    else if (k === 'headshake') { o.headTurn = (o.headTurn || 0) + 20 * Math.sin(t * 10) * Math.exp(-t * 1.1); o.expr = o.expr || 'stern'; }
    // ---- v4 acting ----
    else if (k === 'leanin') {                        // conspiratorial lean: a small rock back, then in, held
      const u = M.clamp(t / 0.45); o.lean = (o.lean || 0) + (t < 0.12 ? -3 * Math.sin(t / 0.12 * Math.PI) : 10 * M.ease.outBack(u, 1.2)); o.browUp = (o.browUp || 0) + 6 * u; }
    else if (k === 'shifty') {                        // eyes dart left, right, then back to the listener
      if (t < 0.32) o.gaze = [-0.95, 0.05]; else if (t < 0.64) o.gaze = [0.95, 0.05];
      o.headTurn = (o.headTurn || 0) + (t < 0.32 ? -9 : t < 0.64 ? 9 : 0) * (1 - M.clamp((t - 0.64) / 0.2)); }
    else if (k === 'slowblink') { const u = (t - (a[2] || 0.05)) / 0.42; if (u > 0 && u < 1) o.blink = Math.sin(u * Math.PI); }
    else if (k === 'innocent') { o.gaze = [-0.55, -0.95]; o.expr = o.expr || 'smile'; o.headTilt = (o.headTilt || 0) + 7 * M.ease.sm(t / 0.4); }
    else if (k === 'shakejug') {                      // both hands on the jug, shaken hard, with a grin
      const sh = 16 * Math.sin(t * 27) * M.clamp(t / 0.2);
      arms.L = { ik: [-62, 400 + sh, 150], pole: [-1, 0.6, -0.2], hand: 'grip' };     // jug di depan dada (label JUICE di atas subtitle, mulut tetap terlihat)
      arms.R = { ik: [62, 400 + sh, 150], pole: [1, 0.6, -0.2], hand: 'grip', prop: jug2d };
      o.shift = (o.shift || 0) + 4 * Math.sin(t * 27); o.expr = o.expr || 'grin'; o.busy = true; }
    else if (k === 'holdbottle') {                    // raise a bottle to the light and examine it
      const u = M.ease.back(M.clamp((t - 0.05) / 0.6), 1.1);
      arms.R = M.armMix(C.armFK, 1, arms.R, { ik: [96, 300, 150], pole: [1, 0.8, -0.1], hand: 'grip', prop: bottle2d }, u);
      arms.R.prop = bottle2d; o.gaze = [0.7, -0.6]; o.expr = o.expr || 'doubt'; o.headTilt = (o.headTilt || 0) + 5 * u; o.busy = true; }
    else if (k === 'bottle') { set('R', R.holdUp(1, bottle2d)); arms.R = { ...arms.R, prop: bottle2d }; o.busy = true; }
    else if (k === 'filter') { set('R', R.hold(1, funnel2d)); arms.R = { ...arms.R, prop: funnel2d }; set('L', R.hold(-1)); o.lean = (o.lean || 0) + 8; o.busy = true; }
    else if (k === 'crossarms') { set('L', R.cross(-1)); set('R', R.cross(1)); o.expr = o.expr || 'doubt'; o.busy = true; }
    else if (k === 'sniff') { o.lean = (o.lean || 0) + 12 * M.ease.sm(t / 0.5); o.blink = t > 0.3 ? 0.85 : undefined; o.expr = o.expr || 'smile'; }
    else if (k === 'hatinhand') { set('L', R.hold(-1)); set('R', R.hold(1, hat2d)); o.hat = undefined; o.expr = o.expr || 'worried'; o.busy = true; }
  }
  o.arms = arms;
  return o;
}

const keyOf = (o, k) => k + JSON.stringify(o, (kk, v) => (typeof v === 'function' ? (v.name || 'f') : typeof v === 'number' ? Math.round(v * 20) / 20 : v));

// one batch = list of {f, cam:[x,z], actors:[{n, x, z, yaw, t, T, talk, emph, speaking, line, acts, walk, k}]}
// returns per actor: {n, f, key, png|null (null = same as an earlier key)}
const seen = new Set();
window.drawBatch = (groups) => {
  const out = [];
  for (const G of groups) {
    const all = G.actors.map((A) => {
      const base = CAST[A.n] || CAST.customer;
      const o = { ...base, ...pose(A.n, A.acts || [], A.t, A.T) };
      if (A.speaking) { o.talk = A.talk; o.emph = A.emph; o.speaking = true; o.line = A.line; }
      const a = { o, x: A.x, z: A.z, yaw: A.yaw, s: 1 };
      if (o.lookCam) a.lookAt = [G.cam[0], G.cam[1]];   // glance: look straight into the lens
      if (A.walk) { const w = M.walk(A.t, A.walk.t0, A.walk.t1, A.walk.P0, A.walk.P1, {}); a.gait = w; a.x = w.x; a.z = w.z; }
      return a;
    });
    all.forEach((a, i) => {
      const A = G.actors[i];
      const r = act(a, i, G.f, all, {}, { x: G.cam[0], z: G.cam[1] });
      const o = r.o; const k = A.k || 1.5;
      const key = keyOf(o, k);
      if (seen.has(key)) { out.push({ n: A.n, f: G.f, key, png: null }); return; }
      seen.add(key);
      cv.width = Math.round(DW * k); cv.height = Math.round(DH * k);
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, cv.width, cv.height);
      g.setTransform(k, 0, 0, k, PADX * k, PADY * k);
      C.person(g, o);
      if (o.silhouette) { g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-atop'; g.fillStyle = 'rgba(12,10,16,0.93)'; g.fillRect(0, 0, cv.width, cv.height); g.globalCompositeOperation = 'source-over'; }
      out.push({ n: A.n, f: G.f, key, png: cv.toDataURL('image/png') });
    });
  }
  return out;
};
window.ready = true;
