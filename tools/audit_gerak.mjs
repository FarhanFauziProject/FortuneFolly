// Motion audit (no rendering): steps every frame (30 fps) inside each coverage piece and reports
// things that read as glitches in the video but not in storyboard stills:
// camera/actor jumps, arms or head snapping, expressions/props/captions that blink on for a few frames,
// talking that flips on/off (the acting layer would snap gestures), actors appearing mid-piece.
import { readFileSync } from 'fs';
const stub = () => new Proxy(function () {}, { get: (t, k) => k === 'width' ? 10 : stub(), apply: () => stub(), set: () => true });
globalThis.document = { createElement: () => ({ width: 1, height: 1, getContext: () => { const g = stub(); return new Proxy({}, { get: (t, k) => k === 'measureText' ? () => ({ width: 10 }) : (k === 'createRadialGradient' || k === 'createLinearGradient') ? () => ({ addColorStop() {} }) : g[k], set: () => true }); } }) };
globalThis.window = globalThis;
const WEB = new URL('../web/', import.meta.url);
const C = await import(new URL('cast.js', WEB));
const { buildShots } = await import(new URL('shots.js', WEB)); const CV = await import(new URL('coverage.js', WEB));
let COVER = {}; try { COVER = JSON.parse(readFileSync(new URL('coverage.json', WEB))); } catch (e) {}
const tl = JSON.parse(readFileSync(new URL('timeline.json', WEB)));
const fps = 30, SH = buildShots(C, fps);
const only = process.argv[2] ? new Set(process.argv[2].split(',')) : null;
const issues = new Map(); const add = (id, msg, t) => { const k = id + '|' + msg; const v = issues.get(k) || { n: 0, t }; v.n++; issues.set(k, v); };
const ang = (a, b) => { const d = (x) => { const l = Math.hypot(...x); return x.map((v) => v / l); }; const u = d(a), v = d(b); return Math.acos(Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1] + u[2] * v[2]))) * 180 / Math.PI; };
const arm = (o, s) => (o.arms && o.arms[s]) || [8, 6];
const propKey = (p) => (p ? (typeof p === 'function' ? p.name || 'fn' : JSON.stringify(p).slice(0, 40)) : '');
// same talking ramp + gesture layer as web/main.js act(), without the camera-dependent listener turn
const isTalk = (a) => a.kind !== 'hen' && (a.o.talk || 0) > 0;
function actSim(a, i, f, kT) {
  const o = { ...a.o }, ph = i * 2.1; let tilt = (o.headTilt || (o.expr === 'doubt' ? 6 : 0)) + Math.sin(f * 0.045 + ph) * 2.2, bob = 0;
  const arms = { L: [...((o.arms && o.arms.L) || [8, 6])], R: [...((o.arms && o.arms.R) || [8, 6])] };
  if (kT > 0) {
    tilt += Math.sin(f * 0.21 + ph) * 3.5 * kT; bob = Math.abs(Math.sin(f * 0.21 + ph)) * 0.012 * kT; const beat = Math.max(0, Math.sin(f * 0.11 + ph)) * kT;
    const k = Math.max(0, Math.min(1, (125 - arms.R[0]) / 30)); arms.R[0] += beat * 22 * k; arms.R[1] += beat * 30 * k + Math.sin(f * 0.16 + ph) * 10 * (1 - k) * kT;
    if (!o.propL) { const kl = Math.max(0, Math.min(1, (75 - arms.L[0]) / 30)); arms.L[0] += Math.max(0, Math.sin(f * 0.09 + ph + 2)) * 12 * kl * kT; arms.L[1] += Math.max(0, Math.sin(f * 0.13 + ph)) * 20 * kl * kT; }
  }
  return { ...a, o: { ...o, arms, headTilt: tilt }, bob: bob + (a.bob || 0) };
}
let t0 = 0, total = 0; const seen = {};
for (const s of tl.shots) {
  seen[s.id] = (seen[s.id] || 0) + 1; const id = seen[s.id] > 1 ? `${s.id}#${seen[s.id]}` : s.id;
  const n = Math.max(2, Math.round(s.dur * fps)); if (only && !only.has(s.id) && !only.has(id)) { t0 += s.dur; continue; }
  const plan = COVER[id]; let prev = null, seg = -1, hist = [];
  for (let lf = 0; lf < n; lf++) {
    const t = lf / (n - 1), sg = plan ? Math.min(plan.length - 1, Math.floor(t * plan.length)) : 0;
    const raw = (g) => { g = Math.max(0, Math.min(n - 1, g)); const tt = g / (n - 1); return CV.applyCoverage({ ...SH[s.id](tt, g), key: s.id }, tt, plan); };
    const st = raw(lf); total++;
    if (st.actors) { const near = [-6, -3, 3, 6].map((d) => raw(lf + d).actors || []); const F = Math.round(t0 * fps) + lf; st.actors = st.actors.map((a, i) => { if (a.kind === 'hen') return a; let c = isTalk(a) ? 1 : 0; near.forEach((ac) => { if (ac[i] && isTalk(ac[i])) c++; }); return actSim(a, i, F, c / 5); }); }
    if (sg !== seg) { seg = sg; prev = null; hist = []; }
    const at = (t0 + lf / fps).toFixed(1);
    const acts = (st.actors || []).filter((a) => a.kind !== 'hen');
    const cur = { cam: st.cam, acts, cap: st.caption ? st.caption.text || 'cap' : '', state: JSON.stringify(st.state || {}) };
    if (prev) {
      const c0 = prev.cam, c1 = st.cam;
      if (Math.hypot(...c1.pos.map((v, i) => v - c0.pos[i])) > 0.25) add(id, 'kamera loncat', at);
      const dir0 = c0.look.map((v, i) => v - c0.pos[i]), dir1 = c1.look.map((v, i) => v - c1.pos[i]); if (ang(dir0, dir1) > 6) add(id, 'kamera berputar mendadak', at);
      if (Math.abs((c1.fov || 36) - (c0.fov || 36)) > 3) add(id, 'zoom loncat', at);
      if (acts.length !== prev.acts.length) add(id, 'jumlah tokoh berubah di tengah potongan', at);
      acts.forEach((a, i) => {
        const p = prev.acts[i]; if (!p) return; const o = a.o, q = p.o;
        if (Math.hypot(a.x - p.x, a.z - p.z) > 0.15 || Math.abs((a.y || 0) - (p.y || 0)) > 0.1) add(id, `tokoh #${i} loncat tempat`, at);
        for (const sd of ['L', 'R']) { const A = arm(o, sd), B = arm(q, sd); if (Math.abs(A[0] - B[0]) > 22 || Math.abs(A[1] - B[1]) > 30) add(id, `tangan ${sd} #${i} loncat`, at); }
        if (Math.abs((o.headTilt || 0) - (q.headTilt || 0)) > 9) add(id, `kepala #${i} loncat`, at);
        if (Math.abs((a.bob || 0) - (p.bob || 0)) > 0.06) add(id, `badan #${i} loncat naik-turun`, at);
      });
    }
    hist.push(cur); if (hist.length > 6) hist.shift();
    // something switched on and back off (or off and back on) within 4 frames
    if (hist.length >= 3) {
      const last = hist[hist.length - 1];
      for (let back = 2; back <= Math.min(5, hist.length - 1); back++) {
        const a0 = hist[hist.length - 1 - back], mid = hist.slice(hist.length - back, hist.length - 1);
        if (a0.cap === last.cap && mid.some((h) => h.cap !== last.cap)) add(id, 'teks kedip', at);
        if (a0.state === last.state && mid.some((h) => h.state !== last.state)) add(id, 'properti set kedip', at);
        last.acts.forEach((a, i) => {
          const b0 = a0.acts[i]; if (!b0) return;
          const keyset = { expr: (x) => x.o.expr || '', propR: (x) => propKey(x.o.propR), propL: (x) => propKey(x.o.propL), mark: (x) => x.o.mark || '', talk: (x) => ((x.o.talk || 0) > 0 ? 'on' : 'off') };
          for (const k in keyset) { const f = keyset[k]; if (f(b0) === f(a) && mid.some((h) => h.acts[i] && f(h.acts[i]) !== f(a))) add(id, `${k} #${i} kedip`, at); }
        });
      }
    }
    prev = cur;
  }
  t0 += s.dur;
}
const byShot = {}; for (const [k, v] of issues) { const [id, m] = k.split('|'); (byShot[id] = byShot[id] || []).push(`${m} (${v.n}x, ~${v.t}s)`); }
for (const id in byShot) console.log(id.padEnd(7), byShot[id].join(' | '));
console.log(`\n${total} frame dicek (30 fps), ${Object.keys(byShot).length} shot ada temuan gerak`);
