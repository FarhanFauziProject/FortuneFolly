// Full-timeline glitch audit (no rendering), after the audit-glitch-animasi checklist.
// Steps the whole timeline at 10 fps and reports: camera underground / behind a wall / jumping,
// actors jumping, overlapping, half inside walls, faces hidden by objects or by pop-up captions.
import { readFileSync } from 'fs';
const stub = () => new Proxy(function () {}, { get: (t, k) => k === 'width' ? 10 : stub(), apply: () => stub(), set: () => true });
globalThis.document = { createElement: () => ({ width: 1, height: 1, getContext: () => { const g = stub(); return new Proxy({}, { get: (t, k) => k === 'measureText' ? () => ({ width: 10 }) : (k === 'createRadialGradient' || k === 'createLinearGradient') ? () => ({ addColorStop() {} }) : g[k], set: () => true }); } }) };
globalThis.window = globalThis;
const WEB = new URL('../web/', import.meta.url);
const THREE = await import(new URL('lib/three.module.js', WEB));
const S = await import(new URL('sets.js', WEB)); const C = await import(new URL('cast.js', WEB)); const D = await import(new URL('dress.js', WEB));
const { buildShots } = await import(new URL('shots.js', WEB)); const CV = await import(new URL('coverage.js', WEB));
let COVER = {}; try { COVER = JSON.parse(readFileSync(new URL('coverage.json', WEB))); } catch (e) {}
const tl = JSON.parse(readFileSync(new URL('timeline.json', WEB)));
let DIALOG = []; try { DIALOG = JSON.parse(readFileSync(new URL('dialog.json', WEB))); } catch (e) {}
const OFFSCREEN_OK = new Set(['d02_sieg']); // 'Heaters.' is said while he walks in from off-screen
const SETS = { warehouse: S.warehouse(), workshop: S.workshop(), geneva: S.geneva(), kitchen: S.kitchen(), court: S.court(), store: S.store(), firestation: S.firestation() }; D.dressAll(SETS);
const fps = 30, STEP = 3, SH = buildShots(C, fps), cam = new THREE.PerspectiveCamera(36, 16 / 9, 0.05, 800), rc = new THREE.Raycaster();
const occ = {}; for (const k in SETS) { occ[k] = []; SETS[k].traverse((o) => { if (o.isMesh && !o.userData.ndSkip && !(o.material?.transparent && o.material.opacity < 0.5) && !(o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius > 100)) occ[k].push(o); }); }
const walls = {}; for (const k in SETS) walls[k] = occ[k].filter((o) => o.geometry.type === 'PlaneGeometry' && o.geometry.parameters.height > 2.5 && Math.abs(o.rotation.x) < 0.01);
for (const k in walls) console.log("dinding", k, walls[k].length, "penghalang", occ[k].length);
const vis = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
const issues = new Map(); const add = (id, msg) => { const k = id + '|' + msg; issues.set(k, (issues.get(k) || 0) + 1); };
let f0 = 0, frames = 0; const seen = {};
for (const s of tl.shots) {
  const n = Math.max(2, Math.round(s.dur * fps)); seen[s.id] = (seen[s.id] || 0) + 1; const id = seen[s.id] > 1 ? `${s.id}#${seen[s.id]}` : s.id;
  let prevCam = null, prevAct = null; globalThis.__seg = 0;
  for (let lf = 0; lf < n; lf += STEP) {
    const t = lf / Math.max(1, n - 1), plan = COVER[id], st = CV.applyCoverage({ ...SH[s.id](t, lf), key: s.id }, t, plan), G = SETS[st.set]; frames++;
    const segi = plan ? Math.min(plan.length - 1, Math.floor(t * plan.length)) : 0; if (segi !== (globalThis.__seg ?? segi)) { prevCam = null; prevAct = null; } globalThis.__seg = segi;
    for (const k in SETS) SETS[k].visible = k === st.set;
    if (G.update) G.update(st.state || {}, lf); G.updateMatrixWorld(true);
    const c = st.cam; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.fov = c.fov || 36; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    D.faceCamera(G, cam); G.updateMatrixWorld(true);
    const O = occ[st.set].filter(vis);
    if (cam.position.y < 0.08) add(id, 'kamera di bawah tanah');
    // camera behind a wall: ray from look target back to the camera crosses a wall plane
    { const L = new THREE.Vector3(...c.look), dir = cam.position.clone().sub(L), d = dir.length(); rc.set(L, dir.normalize()); rc.far = d; const h = rc.intersectObjects(walls[st.set].filter(vis), false)[0]; if (h) add(id, 'kamera di balik dinding'); }
    if (prevCam && cam.position.distanceTo(prevCam) > 0.6 * STEP / 3 * 3) add(id, 'kamera loncat');
    prevCam = cam.position.clone();
    const acts = (st.actors || []).filter((a) => a.kind !== 'hen');
    for (const d of DIALOG) if (d.key === id && lf / fps >= d.a + 0.15 && lf / fps <= d.b - 0.15 && !OFFSCREEN_OK.has(d.line)) { const a = (st.actors || [])[d.actor]; if (!a) { add(id, `pembicara ${d.line} tidak ada`); continue; } const sc = a.s || 1, hp = new THREE.Vector3(a.x, (a.y || 0) + 0.9 * 1.85 * sc, a.z).project(cam); if (!(Math.abs(hp.x) < 0.92 && Math.abs(hp.y) < 0.95 && hp.z < 1)) add(id, `pembicara ${d.line} di luar frame`); }
    acts.forEach((a, i) => {
      const sc = a.s || 1, y0 = a.y || 0, H = 1.85 * sc, head = new THREE.Vector3(a.x, y0 + 0.9 * H, a.z), ndc = head.clone().project(cam);
      const inFrame = Math.abs(ndc.x) < 0.95 && Math.abs(ndc.y) < 0.95 && ndc.z < 1;
      if (inFrame) {
        const dir = head.clone().sub(cam.position), d = dir.length(); rc.set(cam.position, dir.normalize()); rc.far = d - 0.15; const h = rc.intersectObjects(O, false)[0];
        if (h && h.distance < d - 0.4) add(id, `muka #${i} ketutup ${h.object.geometry.type}`);
        if (st.caption) { const top = st.caption.top, cy = top ? 1 - 2 * 170 / 1080 : 1 - 2 * (1080 - 200) / 1080, half = (st.caption.sub ? 170 : 110) / 1080; if (Math.abs(ndc.y - cy) < half + 0.12 && Math.abs(ndc.x) < 0.6) add(id, `teks pop-up nutup muka #${i}`); }
      }
      // half inside a wall: card edges at waist height
      const right = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion); right.y = 0; right.normalize();
      for (const sgn of [-1, 1]) { const from = new THREE.Vector3(a.x, y0 + 0.5 * H, a.z); rc.set(from, right.clone().multiplyScalar(sgn)); rc.far = 0.33 * sc; if (rc.intersectObjects(walls[st.set].filter(vis), false)[0]) add(id, `badan #${i} nembus dinding`); }
      for (let j = i + 1; j < acts.length; j++) { const b = acts[j]; if (Math.hypot(a.x - b.x, a.z - b.z) < 0.3 && Math.abs((a.y || 0) - (b.y || 0)) < 0.5) add(id, `karakter #${i} & #${j} saling tembus`); }
    });
    if (prevAct) acts.forEach((a, i) => { const p = prevAct[i]; if (p && Math.hypot(a.x - p.x, a.z - p.z) > 0.5) add(id, `karakter #${i} loncat`); });
    prevAct = acts.map((a) => ({ x: a.x, z: a.z }));
  }
  f0 += n;
}
const byShot = {}; for (const [k, v] of issues) { const [id, m] = k.split('|'); (byShot[id] = byShot[id] || []).push(`${m} (${v}x)`); }
for (const id in byShot) console.log(id.padEnd(6), byShot[id].join(' | '));
console.log(`\n${frames} frame dicek (10 fps, ${(f0 / fps).toFixed(1)} dtk), ${Object.keys(byShot).length} shot ada temuan`);
