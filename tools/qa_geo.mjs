// Geometry QA without rendering: for every shot, sample t, check each actor is in frame,
// not hidden behind set geometry, and that the camera is not inside an object.
import { readFileSync } from 'fs';
const stub = () => new Proxy(function () {}, { get: (t, k) => k === 'width' ? 10 : k === Symbol.toPrimitive ? () => 0 : stub(), apply: () => stub(), set: () => true });
globalThis.document = { createElement: () => { const c = { width: 1, height: 1, getContext: () => { const g = stub(); return new Proxy({}, { get: (t, k) => k === 'measureText' ? () => ({ width: 10 }) : g[k], set: () => true }); } }; return c; } };
globalThis.window = globalThis;
const WEB = new URL('../web/', import.meta.url);
const THREE = await import(new URL('lib/three.module.js', WEB));
const S = await import(new URL('sets.js', WEB));
const C = await import(new URL('cast.js', WEB));
const { buildShots } = await import(new URL('shots.js', WEB));
const tl = JSON.parse(readFileSync(new URL('timeline.json', WEB)));
const SETS = { warehouse: S.warehouse(), workshop: S.workshop(), geneva: S.geneva(), kitchen: S.kitchen(), court: S.court(), store: S.store(), firestation: S.firestation() };
const D = await import(new URL('dress.js', WEB)); D.dressAll(SETS);
const BUILD = buildShots(C, 30);
const cam = new THREE.PerspectiveCamera(36, 16 / 9, 0.05, 800);
const rc = new THREE.Raycaster();
const only = process.argv[2] ? new Set(process.argv[2].split(',')) : null;
const occluders = (G) => { const a = []; G.traverse((o) => { if (o.isMesh && o.visible && !o.userData.ndSkip && !(o.material?.transparent && o.material.opacity < 0.5)) a.push(o); }); return a; };
const visibleChain = (o) => { for (let p = o; p; p = p.parent) if (!p.visible) return false; return true; };
let issues = 0; const seen = new Set();
for (const s of tl.shots) {
  if (seen.has(s.id) || (only && !only.has(s.id))) continue; seen.add(s.id);
  const fn = BUILD[s.id]; if (!fn) { console.log(s.id, 'MISSING'); continue; }
  const n = Math.round(s.dur * 30), msgs = new Set();
  for (const t of [0.05, 0.5, 0.95]) {
    const st = fn(t, Math.round(t * n)); const G = SETS[st.set]; G.updateMatrixWorld(true);
    if (G.update) G.update(st.state || {}, Math.round(t * n)); G.updateMatrixWorld(true);
    const c = st.cam; cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.fov = c.fov || 36; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    D.faceCamera(G, cam); G.updateMatrixWorld(true);
    const occ = occluders(G).filter(visibleChain);
    // camera inside a box?
    for (const o of occ) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); if (o.isInstancedMesh) continue; const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); if (b.containsPoint(cam.position) && o.geometry.type !== 'PlaneGeometry' && !(o.geometry.type === 'SphereGeometry' && o.geometry.parameters.radius > 100)) msgs.add(`cam inside ${o.geometry.type} @${b.getCenter(new THREE.Vector3()).toArray().map(v => v.toFixed(1))}`); }
    (st.actors || []).forEach((a, i) => {
      const sc = a.s || 1, y0 = a.y || 0, H = 1.85 * sc; const name = a.kind === 'hen' ? 'hen' : (a.o.robe ? 'judge' : a.o.top || 'p') + '#' + i;
      const pts = [[0, 0.9], [0, 0.62], [0, 0.35], [-0.18, 0.62], [0.18, 0.62]].map(([dx, h]) => new THREE.Vector3(a.x + dx * sc, y0 + h * H, a.z));
      let vis = 0, inF = 0, blockers = new Set();
      for (const p of pts) {
        const ndc = p.clone().project(cam); if (Math.abs(ndc.x) < 0.98 && Math.abs(ndc.y) < 0.98 && ndc.z < 1) inF++;
        const dir = p.clone().sub(cam.position); const d = dir.length(); rc.set(cam.position, dir.normalize()); rc.far = d - 0.12;
        const hit = rc.intersectObjects(occ, false)[0]; if (!hit) vis++; else blockers.add(`${hit.object.geometry.type}${hit.object.material?.map ? '' : ''}@${hit.point.toArray().map(v => v.toFixed(1))}`);
      }
      for (const o of occ) { if (o.isInstancedMesh || o.geometry.type === 'PlaneGeometry') continue; if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); const sz = b.getSize(new THREE.Vector3()); if (sz.x > 5 || sz.z > 5) continue; if (b.containsPoint(new THREE.Vector3(a.x, y0 + 0.4 * H, a.z))) msgs.add(`${name} stands inside ${o.geometry.type}@${b.getCenter(new THREE.Vector3()).toArray().map(v => v.toFixed(1))}`); }
      if (inF < 3) msgs.add(`${name} out of frame (${inF}/5 pts)`);
      if (vis < 3) msgs.add(`${name} hidden ${5 - vis}/5 by ${[...blockers][0]}`);
    });
  }
  if (msgs.size) { issues++; console.log(s.id.padEnd(5), [...msgs].join(' | ')); }
}
console.log(`\n${seen.size} shots checked, ${issues} with issues`);
