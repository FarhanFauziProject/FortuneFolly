// Collision + framing audit for the Pepsi video (no rendering). Steps the whole timeline frame by frame and reports:
//   body inside an object (every set mesh, instanced pallets included), characters inside each other,
//   camera inside an object or under the floor, face hidden behind an object, actor jumping between frames.
// node videos/02_pepsi_jet/tools/audit.mjs [step=1] [shot ...]
import { readFileSync } from 'fs';
const stub = () => new Proxy(function () {}, { get: (t, k) => (k === 'width' ? 10 : stub()), apply: () => stub(), set: () => true });
globalThis.document = { createElement: () => ({ width: 1, height: 1, getContext: () => new Proxy({}, { get: (t, k) => (k === 'measureText' ? () => ({ width: 10 }) : k === 'createRadialGradient' || k === 'createLinearGradient' || k === 'createPattern' ? () => ({ addColorStop() {} }) : k === 'getImageData' ? () => ({ data: new Uint8ClampedArray(4) }) : typeof k === 'string' ? stub() : undefined), set: () => true }) }) };
globalThis.window = globalThis; globalThis.Image = class {};
const WEB = new URL('../web/', import.meta.url);
const THREE = await import(new URL('lib/three.module.js', WEB));
const S = await import(new URL('sets.js', WEB)); const D = await import(new URL('dress.js', WEB)); const C2 = await import(new URL('cast2.js', WEB));
const { buildShots } = await import(new URL('shots.js', WEB)); const CV = await import(new URL('coverage.js', WEB));
const { act } = await import(new URL('acting.js', WEB));
const J = (f, d) => { try { return JSON.parse(readFileSync(new URL(f, WEB))); } catch (e) { return d; } };
const tl = J('timeline.json', { shots: [] }), COVER = J('coverage.json', {}), DIALOG = J('dialog.json', []);
const mk = S.SETLIST ? S.SETLIST : ['warehouse', 'workshop', 'geneva', 'kitchen', 'court', 'store', 'firestation'];
const SETS = {}; for (const k of mk) SETS[k] = S[k](); D.dressAll && D.dressAll(SETS);
const S2 = await import(new URL('sets2.js', WEB)); for (const k of S2.SETS2) SETS[k] = S2.BUILDERS[k](); const S3 = await import(new URL('sets3.js', WEB)); for (const k of S3.SETS3) SETS[k] = S3.BUILDERS3[k]();
const [, , stepArg = '1', ...only] = process.argv, STEP = +stepArg, fps = tl.fps || 30, SH = buildShots(C2, fps);
// obstacles: world boxes of every solid mesh (instances one by one); floors, ceilings, sky and decals are skipped
const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
function obstacles(G) {
  G.updateMatrixWorld(true); const out = [], m = new THREE.Matrix4();
  G.traverse((o) => {
    if (!(o.isMesh || o.isInstancedMesh) || !vis(o) || o.userData.ndSkip || o.userData.sky || o.userData.noCollide) return;
    if (o.material && o.material.transparent && (o.material.opacity ?? 1) < 0.5) return;
    const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox();
    const push = (b) => { const sz = b.getSize(new THREE.Vector3()); if (sz.y < 0.03 && b.max.y < 0.12) return; if (b.min.y > 2.4) return; if (Math.max(sz.x, sz.z) > 60) return; if (sz.x < 0.06 && sz.z < 0.06) return; out.push({ b, name: o.name || g.type, o }); };
    if (o.isInstancedMesh) for (let i = 0; i < o.count; i++) { o.getMatrixAt(i, m); push(g.boundingBox.clone().applyMatrix4(m).applyMatrix4(o.matrixWorld)); }
    else push(g.boundingBox.clone().applyMatrix4(o.matrixWorld));
  });
  return out;
}
const OBS = {}; for (const k in SETS) OBS[k] = [];
const cam = new THREE.PerspectiveCamera(36, 16 / 9, 0.05, 800), rc = new THREE.Raycaster();
const issues = new Map(), add = (id, msg, t) => { const k = id + '|' + msg; const v = issues.get(k) || { n: 0, t0: t, t1: t }; v.n++; v.t1 = t; issues.set(k, v); };
// body as a vertical cylinder; legs a bit narrower than the shoulders
const hitsBody = (a, b, r) => { const y0 = (a.y || 0) + 0.06, y1 = (a.y || 0) + 1.7 * (a.s || 1); if (b.max.y < y0 || b.min.y > y1) return false; const cx = Math.max(b.min.x, Math.min(a.x, b.max.x)), cz = Math.max(b.min.z, Math.min(a.z, b.max.z)); return Math.hypot(a.x - cx, a.z - cz) < r; };
let f0 = 0, frames = 0; const seen = {};
for (const s of tl.shots) {
  const n = Math.max(2, Math.round(s.dur * fps)); seen[s.id] = (seen[s.id] || 0) + 1; const id = seen[s.id] > 1 ? `${s.id}#${seen[s.id]}` : s.id;
  if (only.length && !only.includes(s.id)) { f0 += n; continue; }
  let prev = null;
  for (let lf = 0; lf < n; lf += STEP) {
    const t = lf / Math.max(1, n - 1), st = CV.applyCoverage({ ...SH[s.id](t, lf), key: s.id }, t, COVER[id]), G = SETS[st.set], sec = +(lf / fps).toFixed(2); frames++;
    for (const k in SETS) SETS[k].visible = k === st.set; if (G.update) G.update(st.state || {}, lf);
    const c = st.cam; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.fov = c.fov || 36; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    const O = (lf % 15 === 0 || !OBS[st.set]._ok) ? (OBS[st.set] = Object.assign(obstacles(G), { _ok: true })) : OBS[st.set];
    if (cam.position.y < 0.1) add(id, 'kamera di bawah lantai', sec);
    for (const ob of O) if (ob.b.containsPoint(cam.position)) add(id, `kamera di dalam ${ob.name}`, sec);
    const acts = (st.actors || []).map((a, i) => act(a, i, lf, st.actors, st, cam.position));
    acts.forEach((a, i) => {
      const where = (b) => `@(${((b.min.x + b.max.x) / 2).toFixed(1)},${((b.min.z + b.max.z) / 2).toFixed(1)})`;
      if (st.actors[i].audit !== false) for (const ob of O) { if (hitsBody(a, ob.b, 0.2 * (a.s || 1))) add(id, `#${i} nabrak ${ob.name} ${where(ob.b)}`, sec); else if (hitsBody(a, ob.b, 0.34 * (a.s || 1))) add(id, `#${i} mepet (<15 cm) ${ob.name} ${where(ob.b)}`, sec); }
      for (let j = i + 1; j < acts.length; j++) { const b = acts[j]; if (Math.hypot(a.x - b.x, a.z - b.z) < 0.45 && Math.abs((a.y || 0) - (b.y || 0)) < 0.5) add(id, `#${i} & #${j} saling tembus`, sec); }
      const head = new THREE.Vector3(a.x, (a.y || 0) + 1.42 * (a.s || 1), a.z), ndc = head.clone().project(cam);
      if (Math.abs(ndc.x) < 0.95 && Math.abs(ndc.y) < 0.95 && ndc.z < 1) { const dir = head.clone().sub(cam.position), d = dir.length(); rc.set(cam.position, dir.normalize()); rc.far = d - 0.3;
        const hit = rc.intersectObjects(O.map((q) => q.o).filter((o) => !o.isInstancedMesh || true), false)[0]; if (hit && hit.distance < d - 0.35) add(id, `muka #${i} ketutup ${hit.object.name || hit.object.geometry.type}`, sec); }
      if (prev && prev[i] && Math.hypot(a.x - prev[i].x, a.z - prev[i].z) > 0.12 * STEP) add(id, `#${i} loncat`, sec);
    });
    prev = acts.map((a) => ({ x: a.x, z: a.z }));
  }
  f0 += n;
}
const rows = [...issues].map(([k, v]) => { const [id, m] = k.split('|'); return `${id.padEnd(7)} ${m}  (${v.n}x, ${v.t0}-${v.t1}s)`; });
console.log(rows.length ? rows.join('\n') : 'BERSIH: tidak ada yang nabrak');
console.log(`\n${frames} frame dicek (tiap ${STEP} frame), ${(f0 / fps).toFixed(1)} dtk`);
