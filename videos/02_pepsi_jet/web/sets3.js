// Sets for part 2 of the Pepsi video: mountains (climbing trip, Denali), a suburban lawn (the jet as a lawn
// ornament, Todd's real estate), a Pentagon press briefing and a law-school lecture hall. Our own simple designs.
import * as THREE from './lib/three.module.js';
import { add, box, toon, glow, ctex, sign, rnd, liveTex, room, plane, fitText } from './sets.js';
import { rbox, poster, plant, wallClock } from './dress.js';
import { harrier, can3d } from './sets2.js';

const cyl = (rt, rb, h, n = 20) => new THREE.CylinderGeometry(rt, rb, h, n);
const grp = (P, x = 0, y = 0, z = 0, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; P.add(g); return g; };
const tmc = {}; const col = (c) => tmc[c] || (tmc[c] = toon({ color: c }));
const noInk = (m) => { m.userData.noInk = true; return m; };
const R = (geo, mat, x, y, z, P, rx = 0, ry = 0, rz = 0, cast = true) => { const m = add(geo, mat, x, y, z, P, cast); m.rotation.set(rx, ry, rz); return m; };
const finish = (G, u0) => { G.update = (st, f) => { if (u0) u0(st || {}, f || 0); for (const a of G.userData.anims || []) a(f || 0, st || {}); }; return G; };
const anim = (G, fn) => (G.userData.anims || (G.userData.anims = [])).push(fn);
const sun = (G, pos, k = 1.8, ext = 30) => { const s = new THREE.DirectionalLight('#fff1d6', k); s.position.set(...pos); s.castShadow = true; s.shadow.mapSize.set(2048, 2048); Object.assign(s.shadow.camera, { left: -ext, right: ext, top: ext, bottom: -ext, near: 1, far: 200 }); s.shadow.bias = -0.0008; s.shadow.normalBias = 0.03; G.add(s); return s; };
const tex = {};
const grassT = () => tex.grass || (tex.grass = ctex(256, 256, (g, w, h) => { g.fillStyle = '#6f9a4a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '60,110,40' : '140,180,90'},${0.35 * rnd()})`; g.fillRect(rnd() * w, rnd() * h, 2, 4); } }, [40, 40]));
const snowT = () => tex.snow || (tex.snow = ctex(256, 256, (g, w, h) => { g.fillStyle = '#eef3f7'; g.fillRect(0, 0, w, h); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '190,205,220' : '255,255,255'},${0.5 * rnd()})`; g.fillRect(rnd() * w, rnd() * h, 3, 2); } }, [60, 60]));
const usFlagT = () => tex.us || (tex.us = ctex(380, 200, (g, w, h) => { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? '#f4f1e8' : '#b8282b'; g.fillRect(0, i * h / 13, w, h / 13 + 1); } g.fillStyle = '#1f3570'; g.fillRect(0, 0, w * 0.42, h * 7 / 13); g.fillStyle = '#f4f1e8'; for (let r = 0; r < 5; r++) for (let c = 0; c < 6; c++) { g.beginPath(); g.arc(14 + c * 25 + (r % 2) * 6, 12 + r * 20, 4, 0, 7); g.fill(); } }));
const indoorFlag = (P, x, z, h = 2.4) => { const g = grp(P, x, 0, z); add(cyl(0.025, 0.025, h, 10), col('#c9a85a'), 0, h / 2, 0, g); add(cyl(0.2, 0.24, 0.06, 16), col('#3a2a20'), 0, 0.03, 0, g); add(new THREE.SphereGeometry(0.05, 10, 8), col('#c9a85a'), 0, h + 0.03, 0, g);
  const cl = new THREE.PlaneGeometry(0.95, 0.6, 10, 4), p0 = cl.attributes.position.array.slice(); for (let i = 0; i < p0.length; i += 3) { const u = (p0[i] + 0.475) / 0.95; cl.attributes.position.array[i + 2] = Math.sin(u * 5) * 0.05 * u; cl.attributes.position.array[i + 1] = p0[i + 1] - u * u * 0.12; }
  R(cl, toon({ map: usFlagT(), side: THREE.DoubleSide }), 0.5, h - 0.4, 0, g, 0, 0, 0, false); return g; };

// ====================================================================
// SET mountain: snowy range (camp, rope team, summit rock) with one giant massif standing for Denali
// ====================================================================
const peak = (P, x, z, r, h, seg = 7, rot = 0) => { const g = grp(P, x, 0, z, rot); add(new THREE.ConeGeometry(r, h, seg, 1), toon({ color: '#7d8794', flatShading: true }), 0, h / 2, 0, g); const cap = add(new THREE.ConeGeometry(r * 0.56, h * 0.56, seg, 1), toon({ color: '#f4f7fa', flatShading: true }), 0, h - h * 0.28 + 0.01 * h, 0, g); cap.scale.set(1.02, 1, 1.02); return g; };
export function mountain() {
  const G = new THREE.Group(); G.name = 'mountain';
  plane(4000, 4000, toon({ map: snowT() }), 0, 0, 0, G, 0, -Math.PI / 2);
  // the giant (Denali) and its neighbours, far away; mid ridges; near drifts and rocks
  peak(G, 0, -650, 380, 600, 9, 0.3); peak(G, -330, -600, 230, 320, 7); peak(G, 350, -580, 250, 340, 8, 0.5);
  for (let i = 0; i < 9; i++) peak(G, -400 + i * 100 + rnd() * 30, -280 - rnd() * 60, 50 + rnd() * 30, 60 + rnd() * 50, 6 + (i % 3), rnd());
  for (let i = 0; i < 14; i++) { const d = add(new THREE.SphereGeometry(1, 12, 8), toon({ map: snowT() }), -40 + i * 6 + rnd() * 3, 0, -14 - rnd() * 22, G); d.scale.set(3 + rnd() * 4, 0.8 + rnd() * 1.2, 2 + rnd() * 3); }
  for (let i = 0; i < 10; i++) { const r = add(new THREE.DodecahedronGeometry(0.3 + rnd() * 0.5, 0), toon({ color: '#5f666e', flatShading: true }), -9 + rnd() * 18, 0.1, -3 - rnd() * 9, G); r.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3); }
  // summit rock (someone stands on top at y 2.4)
  const sr = add(new THREE.ConeGeometry(2.6, 2.6, 7, 1), toon({ color: '#6c7480', flatShading: true }), -7, 1.1, -9, G); sr.scale.set(1, 1, 0.8); add(new THREE.CylinderGeometry(0.7, 1.2, 0.3, 7), toon({ map: snowT() }), -7, 2.3, -9, G);
  const sumFlag = grp(G, -6.6, 2.35, -9.1); add(cyl(0.02, 0.02, 1.3, 6), col('#2b2f33'), 0, 0.65, 0, sumFlag); R(new THREE.PlaneGeometry(0.55, 0.35), toon({ color: '#d9622b', side: THREE.DoubleSide }), 0.28, 1.1, 0, sumFlag, 0, 0, 0, false);
  // camp: two tents, packs, ice axes, a rope coil
  const tent = (x, z, c, ry) => { const t = grp(G, x, 0, z, ry); const m = add(new THREE.ConeGeometry(1.25, 1.35, 4, 1), toon({ color: c, flatShading: true }), 0, 0.67, 0, t); m.rotation.y = Math.PI / 4; noInk(add(new THREE.PlaneGeometry(0.6, 0.8), col('#2b2f33'), 0, 0.42, 0.62, t, false)).rotation.x = -0.45; return t; };
  tent(3.2, -4.5, '#e0571f', 0.3); tent(6.0, -6.2, '#e0b020', -0.2);
  for (const [x, z, c] of [[2.2, -3.0, '#2f5fa8'], [4.6, -3.6, '#c0392b']]) { add(rbox(0.4, 0.62, 0.28, 0.08), col(c), x, 0.31, z, G); add(rbox(0.3, 0.14, 0.24, 0.05), col('#2b2f33'), x, 0.66, z, G); }
  for (const [x, z] of [[1.6, -2.6], [1.8, -2.7]]) { R(cyl(0.02, 0.02, 0.75, 6), col('#2b2f33'), x, 0.35, z, G, 0.15, 0, 0.1); add(box(0.24, 0.04, 0.03), col('#9aa0a6'), x, 0.72, z, G); }
  for (let i = 0; i < 4; i++) R(new THREE.TorusGeometry(0.22 - i * 0.012, 0.02, 6, 20), col('#d9622b'), 3.9, 0.03 + i * 0.03, -2.9, G, Math.PI / 2, 0, 0, false);
  // park sign (plain wooden sign, our own design)
  const sg = grp(G, -9.0, 0, -0.5, 0.5); for (const s of [-1, 1]) add(box(0.12, 1.6, 0.12), col('#5a3a24'), s * 1.0, 0.8, 0, sg); add(rbox(2.4, 0.9, 0.1, 0.03), col('#6b4a2e'), 0, 1.35, 0.02, sg);
  plane(2.2, 0.78, toon({ map: sign(2.2, 0.78, '#6b4a2e', '#f4ecd0', [{ t: 'DENALI', size: 120, y: 0.4 }, { t: 'NATIONAL PARK', size: 70, y: 0.78 }], false) }), 0, 1.35, 0.08, sg);
  // a dotted route line up the giant (shown for the 'fastest way up' joke)
  const route = grp(G, 0, 0, 0); route.visible = false; for (let i = 0; i < 30; i++) { const k = i / 29, y = 30 + k * 560, r = 380 * (1 - y / 600); noInk(add(new THREE.SphereGeometry(5, 8, 6), glow('#e0571f'), Math.sin(k * 11) * r * 0.25, y, -650 + r * 0.97, route, false)); }
  const jet = harrier(); G.add(jet); jet.visible = false; jet.setPose({ gearDown: 0 });
  sun(G, [-30, 60, 40], 2.0, 30);
  Object.assign(G.userData, { look: { hemi: ['#f4f8fc', '#9aa6b2', 1.25], fog: ['#dfe9f2', 150, 1100], sky: true, skyCols: [[0.86, 0.92, 0.97], [0.34, 0.56, 0.86]], noDust: true, sat: 1.05, gain: '#ffffff' }, sumFlag, route });
  return finish(G, (st) => { route.visible = !!st.route; sumFlag.visible = st.flag !== false; const J = st.jet; jet.visible = !!J; if (J) { jet.position.set(J.x, J.y, J.z); jet.rotation.set((J.pitch || 0) * Math.PI / 180, (J.yaw || 0) * Math.PI / 180, (J.roll || 0) * Math.PI / 180); jet.setPose({ nozzle: J.nozzle ?? 0, gearDown: 0 }); } });
}

// ====================================================================
// SET lawn: a suburban house with a picket fence; the jet parked on the lawn; a pink flamingo; a real-estate sign
// ====================================================================
export function lawn() {
  const G = new THREE.Group(); G.name = 'lawn';
  plane(400, 400, toon({ map: grassT() }), 0, 0, 0, G, 0, -Math.PI / 2);
  add(box(80, 0.03, 2.4), col('#b4b0a6'), 0, 0.015, 5.6, G); add(box(80, 0.02, 9), col('#4c4f54'), 0, 0.01, 11.5, G);
  add(box(1.4, 0.025, 11), col('#c9c4b8'), -2.5, 0.013, -1.2, G);
  // the house
  const H = grp(G, 0, 0, -10); add(box(13, 3.6, 7), col('#e9dfc8'), 0, 1.8, 0, H);
  const roofS = new THREE.Shape(); roofS.moveTo(-7.2, 0); roofS.lineTo(7.2, 0); roofS.lineTo(0, 3.1); roofS.closePath(); const roofG = new THREE.ExtrudeGeometry(roofS, { depth: 7.6, bevelEnabled: false }); roofG.translate(0, 0, -3.8);
  add(roofG, toon({ color: '#7a3e30', flatShading: true }), 0, 3.6, 0, H);
  for (const x of [-4.5, -1.5, 3.2, 5.6]) { if (x === -1.5) continue; noInk(add(box(1.3, 1.3, 0.06), col('#3a4e60'), x, 1.9, 3.52, H)); add(box(1.5, 0.1, 0.12), col('#f4f1e8'), x, 1.2, 3.56, H); for (const s of [-1, 1]) add(box(0.3, 1.4, 0.05), col('#2f5a3c'), x + s * 0.82, 1.9, 3.53, H); }
  add(box(1.1, 2.2, 0.08), col('#7a3e30'), -1.2, 1.1, 3.52, H); add(box(2.4, 0.18, 1.2), col('#c9c4b8'), -1.2, 0.09, 4.1, H);
  // picket fence along the sidewalk with a gate gap for the path
  const fence = grp(G, 0, 0, 4.2); for (let x = -16; x <= 16; x += 0.32) { if (Math.abs(x + 2.5) < 0.8) continue; add(box(0.09, 1.0, 0.04), col('#f4f1e8'), x, 0.5, 0, fence); add(new THREE.ConeGeometry(0.065, 0.12, 4), col('#f4f1e8'), x, 1.06, 0, fence).rotation.y = Math.PI / 4; }
  for (const y of [0.3, 0.8]) { add(box(14.2, 0.07, 0.04), col('#f4f1e8'), -9.6, y, -0.04, fence); add(box(14.2, 0.07, 0.04), col('#f4f1e8'), 4.6, y, -0.04, fence); }
  // trees, mailbox
  for (const [x, z] of [[-11, -4], [10, -6], [13, 2]]) { add(cyl(0.18, 0.24, 2.6, 10), col('#4a3220'), x, 1.3, z, G); for (let i = 0; i < 4; i++) add(new THREE.IcosahedronGeometry(1.6 - i * 0.2, 1), col(i % 2 ? '#3f6a3c' : '#4f7a46'), x + (rnd() - 0.5), 3.1 + i * 0.6, z + (rnd() - 0.5), G); }
  const mb = grp(G, -4.0, 0, 4.9); add(box(0.08, 1.0, 0.08), col('#5a3a24'), 0, 0.5, 0, mb); add(rbox(0.25, 0.28, 0.5, 0.08), col('#2b2f33'), 0, 1.1, 0, mb);
  // the jet on the lawn (too big for it), and a pink flamingo next to it
  const jet = harrier(); G.add(jet); jet.position.set(1.0, 0, -2.0); jet.rotation.y = Math.PI / 2 - 0.12;
  const fl = grp(G, 5.6, 0, 2.6, -0.5); for (const s of [-1, 1]) add(cyl(0.012, 0.012, 0.62, 6), col('#2b2f33'), s * 0.04, 0.31, 0, fl); const body = add(new THREE.SphereGeometry(0.2, 14, 10), col('#f27aa8'), 0, 0.72, 0, fl); body.scale.set(1.4, 0.85, 0.7);
  const neck = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[0.18, 0.78, 0], [0.3, 0.95, 0], [0.22, 1.12, 0], [0.3, 1.24, 0]].map((p) => new THREE.Vector3(...p))), 12, 0.035, 6); add(neck, col('#f27aa8'), 0, 0, 0, fl);
  add(new THREE.SphereGeometry(0.07, 10, 8), col('#f27aa8'), 0.3, 1.26, 0, fl); R(new THREE.ConeGeometry(0.03, 0.12, 8), col('#2b2f33'), 0.4, 1.22, 0, fl, 0, 0, -2.0);
  // real-estate sign (FOR SALE, or SOLD)
  const re = grp(G, -7.2, 0, 3.4, 0.25); add(box(0.08, 2.2, 0.08), col('#f4f1e8'), 0, 1.1, 0, re); add(box(1.2, 0.06, 0.06), col('#f4f1e8'), 0.5, 2.1, 0, re);
  const reT = liveTex(256, 160, (g, w, h, sold) => { g.fillStyle = '#f4f1e8'; g.fillRect(0, 0, w, h); g.strokeStyle = '#1f3570'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10); g.fillStyle = '#1f3570'; g.font = 'bold 44px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('FOR SALE', w / 2, 70); if (sold) { g.save(); g.translate(w / 2, 100); g.rotate(-0.12); g.fillStyle = '#c42b22'; g.fillRect(-118, -30, 236, 56); g.fillStyle = '#fff'; g.font = 'bold 46px Arial Black, Arial'; g.fillText('SOLD', 0, 14); g.restore(); } else { g.font = 'bold 26px Arial'; g.fillText('CALL TODAY', w / 2, 120); } });
  reT.set('0', false); R(new THREE.PlaneGeometry(0.9, 0.56), toon({ map: reT, side: THREE.DoubleSide }), 0.6, 1.75, 0.05, re, 0, 0, 0, false);
  sun(G, [-25, 35, 25], 2.0, 30);
  Object.assign(G.userData, { look: { hemi: ['#f6efe0', '#6a7a5a', 1.15], fog: ['#cfe0ea', 50, 220], sky: true, skyCols: [[0.86, 0.92, 0.96], [0.3, 0.52, 0.86]], noDust: true, sat: 1.12, gain: '#ffffff' }, jet, fl });
  return finish(G, (st) => { jet.visible = st.jet !== false; fl.visible = st.jet !== false; reT.set(st.sold ? '1' : '0', !!st.sold); re.visible = !!st.sign; });
}

// ====================================================================
// SET briefing: a Pentagon press room - blue curtain, podium, flags
// ====================================================================
export function briefing() {
  const G = new THREE.Group(); G.name = 'briefing';
  const curtain = toon({ map: ctex(256, 256, (g, w, h) => { for (let x = 0; x < w; x += 16) { const gr = g.createLinearGradient(x, 0, x + 16, 0); gr.addColorStop(0, '#1a2d5e'); gr.addColorStop(0.5, '#2a4382'); gr.addColorStop(1, '#1a2d5e'); g.fillStyle = gr; g.fillRect(x, 0, 16, h); } }, [6, 1]) });
  room(G, 9, 7, 3.4, curtain, toon({ color: '#4a5260' }), { front: 3, ceiling: toon({ color: '#2b2f35' }) });
  const hd = liveTex(1024, 160, (g, w, h, txt) => { g.fillStyle = '#1a2d5e'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9c44a'; g.font = 'bold 84px Arial Narrow, Arial'; g.textAlign = 'center'; fitText(g, txt, w / 2, 108, w - 60); }); hd.set('p', 'THE PENTAGON · PRESS BRIEFING');
  plane(3.2, 0.5, toon({ map: hd }), 0, 2.7, -3.97, G); plane(9, 3.4, curtain, 0, 1.7, 3, G, Math.PI);
  const pod = grp(G, 0, 0, -2.2); add(rbox(1.0, 0.86, 0.55, 0.03), col('#5a3a24'), 0, 0.43, 0, pod); add(box(1.1, 0.06, 0.62), col('#4a2e1a'), 0, 0.89, 0, pod);
  plane(0.62, 0.36, toon({ map: ctex(256, 150, (g, w, h) => { g.fillStyle = '#5a3a24'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9c44a'; g.beginPath(); g.arc(w / 2, h / 2, 62, 0, 7); g.fill(); g.fillStyle = '#1a2d5e'; g.beginPath(); g.arc(w / 2, h / 2, 54, 0, 7); g.fill(); g.fillStyle = '#e9c44a'; g.beginPath(); for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + k * Math.PI * 2 / 5; g.lineTo(w / 2 + Math.cos(a) * 30, h / 2 + Math.sin(a) * 30); g.lineTo(w / 2 + Math.cos(a + Math.PI / 5) * 30 * 0.4, h / 2 + Math.sin(a + Math.PI / 5) * 30 * 0.4); } g.fill(); }) }), 0, 0.52, 0.28, pod);
  for (const s of [-1, 1]) { R(cyl(0.008, 0.008, 0.34, 6), col('#2b2f33'), s * 0.12, 1.05, 0.12, pod, 0.5, 0, s * 0.2); add(new THREE.SphereGeometry(0.03, 8, 6), col('#2b2f33'), s * 0.16, 1.2, 0.2, pod); }
  indoorFlag(G, -2.2, -3.4); indoorFlag(G, 2.2, -3.4);
  // reporters' chairs and a TV camera at the back of the room
  for (let r = 0; r < 2; r++) for (let i = -3; i <= 3; i++) { const c = grp(G, i * 0.8, 0, 0.6 + r * 1.0); add(box(0.45, 0.05, 0.42), col('#2b2f35'), 0, 0.45, 0, c); add(box(0.45, 0.42, 0.05), col('#2b2f35'), 0, 0.7, 0.2, c); for (const sx of [-0.18, 0.18]) for (const sz of [-0.16, 0.16]) add(box(0.03, 0.45, 0.03), col('#9aa0a6'), sx, 0.22, sz, c); }
  const cam = grp(G, 2.6, 0, 2.4, Math.PI * 0.95); for (const a of [0, 2.1, 4.2]) R(cyl(0.015, 0.015, 1.4, 6), col('#2b2f33'), Math.sin(a) * 0.25, 0.65, Math.cos(a) * 0.25, cam, Math.cos(a) * 0.35, 0, -Math.sin(a) * 0.35); add(rbox(0.3, 0.3, 0.55, 0.04), col('#1d1f22'), 0, 1.45, 0, cam);
  const k = new THREE.DirectionalLight('#fff4e2', 1.4); k.position.set(2, 6, 6); k.castShadow = true; k.shadow.mapSize.set(1024, 1024); Object.assign(k.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 0.5, far: 30 }); G.add(k);
  const p = new THREE.PointLight('#ffe7c2', 5, 10, 1.4); p.position.set(0, 2.6, 0); G.add(p);
  Object.assign(G.userData, { look: { hemi: ['#e8ecf4', '#3a3f4a', 1.15], fog: ['#1a1d24', 12, 30], sat: 1.05, gain: '#ffffff' } });
  return finish(G, (st) => { const t = st.sign || 'THE PENTAGON · PRESS BRIEFING'; hd.set(t, t); });
}

// ====================================================================
// SET lecture: a law-school lecture hall today (tiered desks, laptops, a big screen with the case)
// ====================================================================
export function lecture() {
  const G = new THREE.Group(); G.name = 'lecture';
  room(G, 14, 12, 4.6, col('#e6dfcc'), toon({ color: '#8a6a4a' }), { front: 4, ceiling: col('#f2efe6') });
  add(box(14, 0.9, 0.04), col('#8a6a4a'), 0, 0.45, -7.97, G);
  const scr = liveTex(1024, 576, (g, w, h, page) => {
    g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); g.fillStyle = '#7a1e2a'; g.fillRect(0, 0, w, 70); g.fillStyle = '#fff'; g.font = 'bold 34px Georgia'; g.fillText('CONTRACTS · LECTURE 3', 30, 47);
    g.fillStyle = '#1c120e'; g.textAlign = 'center';
    if (page === 'rule') { g.font = 'bold 64px Georgia'; fitText(g, 'An ad is usually', w / 2, 250, w - 120); fitText(g, 'NOT an offer.', w / 2, 340, w - 120); g.fillStyle = '#7a1e2a'; g.font = 'italic 34px Georgia'; g.fillText('Leonard v. PepsiCo, Inc. (1999)', w / 2, 450); }
    else { g.font = 'italic bold 78px Georgia'; fitText(g, 'Leonard v. PepsiCo, Inc.', w / 2, 270, w - 100); g.font = '40px Georgia'; g.fillText('S.D.N.Y. 1999 · aff’d 2d Cir. 2000', w / 2, 360); g.fillStyle = '#7a1e2a'; g.font = 'bold 34px Arial'; g.fillText('Is an advertisement an offer?', w / 2, 460); }
  }); scr.set('title', 'title');
  add(box(6.4, 3.6, 0.08), col('#2b2f33'), 0, 2.55, -7.9, G); noInk(plane(6.2, 3.48, new THREE.MeshBasicMaterial({ map: scr }), 0, 2.55, -7.85, G));
  const lect = grp(G, -4.2, 0, -6.6, 0.3); add(rbox(0.8, 1.0, 0.5, 0.03), col('#5a3a24'), 0, 0.5, 0, lect); add(box(0.9, 0.05, 0.6), col('#4a2e1a'), 0, 1.02, 0, lect);
  // tiered rows: risers, long desks, laptops and notebooks
  const rows = []; for (let r = 0; r < 5; r++) { const y = r * 0.32, z = -3.2 + r * 1.25; if (r) add(box(14, y, 1.25), col('#a8895f'), 0, y / 2, z, G); add(box(11, 0.06, 0.5), col('#c9a875'), 0, y + 0.72, z - 0.35, G); add(box(11, 0.7, 0.04), col('#8a6a4a'), 0, y + 0.36, z - 0.59, G);
    for (let i = 0; i < 9; i++) { const x = -4.8 + i * 1.2 + (rnd() - 0.5) * 0.2; if (rnd() < 0.7) { const lp = grp(G, x, y + 0.75, z - 0.35, (rnd() - 0.5) * 0.3); add(box(0.34, 0.015, 0.24), col('#9aa0a6'), 0, 0.008, 0, lp); R(box(0.34, 0.22, 0.012), col('#5f676f'), 0, 0.11, -0.12, lp, -0.25); } else add(box(0.22, 0.012, 0.3), col('#f4f1e8'), x, y + 0.756, z - 0.35, G); }
    rows.push({ y, z }); }
  wallClock(G, 5.4, 3.4, -7.96, 0, '#2b2f33'); plane(14, 4.6, col('#e6dfcc'), 0, 2.3, 4, G, Math.PI); for (const x of [-3, 3]) add(box(1.6, 2.4, 0.08), col('#8a6a4a'), x, 1.2 + 1.6, 3.96, G);
  for (const z of [-5, -1.5, 2]) noInk(add(box(2.6, 0.05, 0.4), glow('#f4fbff'), 0, 4.57, z, G, false));
  const k = new THREE.DirectionalLight('#fff4e2', 1.2); k.position.set(3, 8, 6); k.castShadow = true; k.shadow.mapSize.set(2048, 2048); Object.assign(k.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 0.5, far: 40 }); G.add(k);
  const p = new THREE.PointLight('#fff1d8', 6, 16, 1.4); p.position.set(0, 3.6, -2); G.add(p);
  Object.assign(G.userData, { look: { hemi: ['#f8f4ea', '#6a6056', 1.15], fog: ['#c9c2b4', 14, 40], sat: 1.05, gain: '#ffffff' }, rows });
  return finish(G, (st) => { scr.set(st.screen || 'title', st.screen || 'title'); });
}

export const SETS3 = ['mountain', 'lawn', 'briefing', 'lecture'];
export const BUILDERS3 = { mountain, lawn, briefing, lecture };
