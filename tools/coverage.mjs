// Plans the coverage cuts: for every long timeline entry choose, per ~4 s piece, a camera variant that
// stays in the room, keeps characters visible and does not stare into a prop. Writes web/coverage.json.
import { readFileSync, writeFileSync } from 'fs';
const stub = () => new Proxy(function () {}, { get: (t, k) => k === 'width' ? 10 : stub(), apply: () => stub(), set: () => true });
globalThis.document = { createElement: () => ({ width: 1, height: 1, getContext: () => { const g = stub(); return new Proxy({}, { get: (t, k) => k === 'measureText' ? () => ({ width: 10 }) : (k === 'createRadialGradient' || k === 'createLinearGradient') ? () => ({ addColorStop() {} }) : g[k], set: () => true }); } }) };
globalThis.window = globalThis;
const WEB = new URL('../web/', import.meta.url);
const THREE = await import(new URL('lib/three.module.js', WEB));
const S = await import(new URL('sets.js', WEB)); const C = await import(new URL('cast.js', WEB)); const D = await import(new URL('dress.js', WEB));
const { buildShots } = await import(new URL('shots.js', WEB)); const CV = await import(new URL('coverage.js', WEB));
const tl = JSON.parse(readFileSync(new URL('timeline.json', WEB)));
const SETS = { warehouse: S.warehouse(), workshop: S.workshop(), geneva: S.geneva(), kitchen: S.kitchen(), court: S.court(), store: S.store(), firestation: S.firestation() }; D.dressAll(SETS);
const SH = buildShots(C, 30), cam = new THREE.PerspectiveCamera(36, 16 / 9, 0.05, 800), rc = new THREE.Raycaster();
const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
const occ = {}, walls = {}, boxes = {};
for (const k in SETS) { occ[k] = []; SETS[k].traverse((o) => { if (o.isMesh && !o.userData.ndSkip && !(o.material?.transparent && o.material.opacity < 0.5) && !(o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius > 100)) occ[k].push(o); });
  walls[k] = occ[k].filter((o) => o.geometry.type === 'PlaneGeometry' && o.geometry.parameters.height > 2.5 && Math.abs(o.rotation.x) < 0.01); }
const SKIP = new Set(['co1', 'en1', 'en6', 'ws10', 'co8', 'ws7', 'ge4', 'ki5', 'ap4', 'st4', 'en5']);
let DIALOG = []; try { DIALOG = JSON.parse(readFileSync(new URL('dialog.json', WEB))); } catch (e) {}
const OFFSCREEN_OK = new Set(['d02_sieg']);
const place = (st, lf) => { const G = SETS[st.set]; for (const k in SETS) SETS[k].visible = k === st.set; if (G.update) G.update(st.state || {}, lf); G.updateMatrixWorld(true); const c = st.cam; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.fov = c.fov || 36; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); D.faceCamera(G, cam); G.updateMatrixWorld(true); return G; };
const heads = (st) => (st.actors || []).filter((a) => a.kind !== 'hen').map((a) => new THREE.Vector3(a.x, (a.y || 0) + 0.9 * 1.85 * (a.s || 1), a.z));
function seen(st) { const O = occ[st.set].filter(vis); let n = 0; for (const h of heads(st)) { const p = h.clone().project(cam); if (Math.abs(p.x) > 0.9 || Math.abs(p.y) > 0.9 || p.z > 1) continue; const dir = h.clone().sub(cam.position), d = dir.length(); rc.set(cam.position, dir.normalize()); rc.far = d - 0.15; const hit = rc.intersectObjects(O, false)[0]; if (!hit || hit.distance > d - 0.4) n++; } return n; }
const CEIL = { warehouse: 10.2, workshop: 3.4, geneva: 4.0, kitchen: 2.8, court: 4.7, store: 3.8, firestation: 4.6 };
const BAN = { ws4: ['close', 'high', 'orbitR', 'orbitL', 'low'], co2: ['wide', 'face1'], en4: ['wide'], ap5: ['close', 'wide'], ap2: ['close'] };
// pieces that must show the laptop screen up close (the order counter is the joke)
// 'orig' = the shot authors that piece itself (part() in shots.js)
const FORCE = { ki8: { 1: 'close' }, ki11: { 1: 'close', 2: 'orig', 3: 'close' }, ki3: { 1: 'close', 2: 'orig', 3: 'orig' }, co5: { 1: 'orig', 2: 'orig' }, ws6: { 1: 'orig' }, ki2: { 1: 'orig', 2: 'orig', 3: 'orig' }, cr8: { 1: 'orbitR', 2: 'orig' }, ws4: { 2: 'orig' }, ap7: { 1: 'orig' }, ki6: { 1: 'close' }, ws11: { 1: 'face0', 2: 'orig', 3: 'face0' } };
function ok(st) {
  const O = occ[st.set].filter(vis), L = new THREE.Vector3(...st.cam.look);
  if (cam.position.y < 0.15 || cam.position.y > CEIL[st.set]) return false;
  // nothing may sit right in front of the lens anywhere in the middle of the frame
  for (const [nx, ny] of [[0, 0], [-0.5, 0], [0.5, 0], [0, -0.5], [0, 0.5]]) { rc.setFromCamera(new THREE.Vector2(nx, ny), cam); rc.far = 0.45; if (rc.intersectObjects(O, false)[0]) return false; }
  { const dir = cam.position.clone().sub(L), d = dir.length(); rc.set(L, dir.normalize()); rc.far = d; if (rc.intersectObjects(walls[st.set].filter(vis), false)[0]) return false; }
  { const dir = L.clone().sub(cam.position), d = dir.length(); rc.set(cam.position, dir.normalize()); rc.far = d; const h = rc.intersectObjects(O, false)[0]; if (h && h.distance < Math.min(0.5, d * 0.5)) return false; }
  for (const o of O) { if (o.isInstancedMesh || o.geometry.type === 'PlaneGeometry') continue; if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); const s = b.getSize(new THREE.Vector3()); if (s.x < 10 && s.z < 10 && b.expandByScalar(0.08).containsPoint(cam.position)) return false; }
  return true;
}
function faceOk(st, i) { if (st.caption) return false; const a = (st.actors || []).filter((x) => x.kind !== 'hen')[i]; if (!a) return false; const h = new THREE.Vector3(a.x, (a.y || 0) + 1.45 * (a.s || 1), a.z), p = h.clone().project(cam); if (Math.abs(p.x) > 0.3 || Math.abs(p.y) > 0.4) return false; const O = occ[st.set].filter(vis), dir = h.clone().sub(cam.position), d = dir.length(); rc.set(cam.position, dir.normalize()); rc.far = d - 0.12; return !rc.intersectObjects(O, false)[0]; }
const out = {}, cnt = {}; let pieces = 0, cut = 0;
for (const e of tl.shots) {
  cnt[e.id] = (cnt[e.id] || 0) + 1; const key = cnt[e.id] > 1 ? `${e.id}#${cnt[e.id]}` : e.id;
  const nseg = CV.segCount(e.dur); if (nseg < 2 || SKIP.has(key) || SKIP.has(e.id)) continue;
  const n = Math.round(e.dur * 30), plan = ['orig'], h = [...key].reduce((a, c) => a * 31 + c.charCodeAt(0), 7);
  const na = (SH[e.id](0.5, 1).actors || []).filter((x) => x.kind !== 'hen').length, faces = Array.from({ length: Math.min(4, na) }, (_, i) => 'face' + i);
  const order = ['close', 'orbitL', 'wide', 'orbitR', 'high'];
  const origClose = (() => { const st = SH[e.id](0.5, 1); place(st, 1); return heads(st).some((h) => h.distanceTo(cam.position) < 2.3); })();
  if (FORCE[key]) for (const k in FORCE[key]) if (+k >= nseg) console.error(`PERINGATAN: FORCE ${key}[${k}] tapi shot cuma ${nseg} potongan`);
  for (let i = 1; i < nseg; i++) {
    let pick = 'orig';
    if (FORCE[key] && FORCE[key][i]) { plan.push(FORCE[key][i]); pieces++; cut++; continue; }
    for (let j = 0; j < 12; j++) {
      const fr = faces.map((_, q) => faces[(q + i + h) % faces.length]); const cand = [...(i % 2 ? fr : []), ...order.map((_, q) => order[(h + i * 2 + q) % order.length]), ...(i % 2 ? [] : fr), 'low']; if (j >= cand.length) break; const v = cand[j]; if (v === plan[i - 1] || (!v.startsWith('face') && plan.includes(v) && plan.length < 5) || (BAN[key] || []).includes(v)) continue;
      if (v.startsWith('face') && (plan.filter((x) => x.startsWith('face')).length >= 2 || origClose)) continue;
      let good = true;
      for (let lf = Math.floor(n * i / nseg); lf < Math.floor(n * (i + 1) / nseg) && good; lf += 3) {
        const t = lf / (n - 1), st = SH[e.id](t, lf), want = (() => { place(st, lf); return seen(st); })();
        const vs = { ...st, cam: CV.variantCam(st.cam, v, st.actors) }; place(vs, lf);
        if (!ok(vs) || (want > 0 && seen(vs) === 0) || (v.startsWith('face') && !faceOk(vs, +v.slice(4)))) good = false;
      }
      if (good) { pick = v; break; }
    }
    plan.push(pick); pieces++; if (pick !== 'orig') cut++;
  }
  // dialogue: a piece in which someone speaks must show the speaker(s); one speaker -> prefer their close-up
  const lines = DIALOG.filter((x) => x.key === key && !OFFSCREEN_OK.has(x.line));
  for (let i = 0; i < nseg && lines.length; i++) {
    if (FORCE[key] && FORCE[key][i] === 'orig') continue; // authored piece
    const p0 = e.dur * i / nseg, p1 = e.dur * (i + 1) / nseg, here = lines.map((d) => ({ d, a: Math.max(p0, d.a), b: Math.min(p1, d.b) })).filter((x) => x.b - x.a >= 0.5); if (!here.length) continue;
    const sees = (v) => { for (const { d, a, b } of here) { let okn = 0, tot = 0; for (let sec = a; sec <= b; sec += 0.1) { const lf = Math.round(sec * 30), t = lf / (n - 1), st = SH[e.id](t, lf), vs = { ...st, cam: CV.variantCam(st.cam, v, st.actors) }; place(vs, lf); if (!ok(vs)) return false; const ac = (st.actors || [])[d.actor]; tot++; if (!ac) continue; const h = new THREE.Vector3(ac.x, (ac.y || 0) + 0.9 * 1.85 * (ac.s || 1), ac.z).project(cam); if (Math.abs(h.x) < 0.85 && Math.abs(h.y) < 0.9 && h.z < 1) okn++; } if (!(tot > 0 && okn / tot > 0.97)) return false; } return true; };
    if (sees(plan[i])) continue;
    const ids = [...new Set(here.map((x) => x.d.actor))], k = (SH[e.id](0.5, 1).actors || []).slice(0, ids[0]).filter((x) => x.kind !== 'hen').length;
    const capd = (() => { for (let sec = p0; sec < p1; sec += 0.25) { const lf = Math.round(sec * 30); if (SH[e.id](lf / (n - 1), lf).caption) return true; } return false; })(); // no face close-up under a caption
    const cands = (ids.length === 1 && !capd ? ['face' + k] : []).concat(['orig', 'wide', 'close', 'orbitL', 'orbitR', 'low', 'high']).filter((v) => !(BAN[key] || []).includes(v));
    const pick = cands.find((v) => sees(v));
    if (pick) { if (plan[i] === 'orig' && pick !== 'orig') cut++; plan[i] = pick; } else console.error(`PERINGATAN: ${key} potongan ${i}: tidak ada sudut yang memperlihatkan ${here.map((x) => x.d.line).join('+')}`);
  }
  out[key] = plan;
}
writeFileSync(new URL('coverage.json', WEB), JSON.stringify(out, null, 1));
for (const k in out) console.log(k.padEnd(6), out[k].join(' → '));
console.log(`\n${Object.keys(out).length} shot dipecah, ${cut}/${pieces} potongan dapat angle baru`);
