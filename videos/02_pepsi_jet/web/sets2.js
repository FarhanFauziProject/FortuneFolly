// Sets for video 2 (Pepsi Harrier jet). Our own simplified designs from the reference photos in ../refs
// (no logos copied: the cola is plain text "PEPSI" on a blue can, the rival is a red bottle without branding).
import * as THREE from './lib/three.module.js';
import { add, box, toon, glow, M, ctex, sign, rnd, liveTex, room, table, chair, windowSky, plane, fitText } from './sets.js';
import { rbox, poster, plant, bookcase, wallClock, pendant, extra } from './dress.js';

const cyl = (rt, rb, h, n = 20) => new THREE.CylinderGeometry(rt, rb, h, n);
const grp = (P, x = 0, y = 0, z = 0, ry = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; P.add(g); return g; };
const tmc = {}; const col = (c) => tmc[c] || (tmc[c] = toon({ color: c }));
const noInk = (m) => { m.userData.noInk = true; return m; };
const nd = (m) => { m.userData.ndSkip = true; return m; };
const R = (geo, mat, x, y, z, P, rx = 0, ry = 0, rz = 0, cast = true) => { const m = add(geo, mat, x, y, z, P, cast); m.rotation.set(rx, ry, rz); return m; };
const INK = '#1c120e';

// ---------- shared textures / props ----------
let _T = null;
const T = () => _T || (_T = {
  can: ctex(256, 256, (g, w, h) => {
    g.fillStyle = '#1f4fa0'; g.fillRect(0, 0, w, h); g.fillStyle = '#d0d4d8'; g.fillRect(0, 0, w, 18); g.fillRect(0, h - 18, w, 18);
    g.fillStyle = '#c42b22'; g.fillRect(0, h * 0.62, w, 22); g.fillStyle = '#f4f1e8'; g.fillRect(0, h * 0.62 + 22, w, 6);
    g.fillStyle = '#ffffff'; g.font = 'bold 44px Arial Black, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (const x of [w * 0.25, w * 0.75]) { g.save(); g.translate(x, h * 0.42); g.rotate(-Math.PI / 2); g.fillText('PEPSI', 0, 0); g.restore(); }
  }),
  pack: ctex(512, 256, (g, w, h) => {
    g.fillStyle = '#1f4fa0'; g.fillRect(0, 0, w, h); g.fillStyle = '#c42b22'; g.fillRect(0, h * 0.7, w, 28);
    g.fillStyle = '#fff'; g.font = 'bold 92px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('PEPSI', w * 0.42, 120); g.font = 'bold 34px Arial'; g.fillText('12 CANS', w * 0.42, 168);
    g.save(); g.translate(w * 0.84, 92); g.rotate(-0.2); g.fillStyle = '#ffde3a'; g.beginPath(); for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8, r = i % 2 ? 46 : 64; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.fill();
    g.fillStyle = '#c42b22'; g.font = 'bold 26px Arial Black, Arial'; g.fillText('4', 0, -4); g.font = 'bold 15px Arial'; g.fillText('POINTS', 0, 18); g.restore();
  }),
  rivalLabel: ctex(256, 64, (g, w, h) => { g.fillStyle = '#b8231c'; g.fillRect(0, 0, w, h); g.strokeStyle = '#f4f1e8'; g.lineWidth = 6; g.beginPath(); g.moveTo(0, h * 0.55); g.bezierCurveTo(w * 0.3, h * 0.2, w * 0.6, h * 0.9, w, h * 0.45); g.stroke(); }),
  label: ctex(128, 96, (g, w, h) => { g.fillStyle = '#f4f1e8'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f4fa0'; g.fillRect(6, 6, w - 12, h - 12); g.fillStyle = '#fff'; g.font = 'bold 22px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('PEPSI', w / 2, 40); g.font = 'bold 15px Arial'; g.fillText('1 POINT', w / 2, 66); }),
  check: ctex(1024, 440, (g, w, h) => {
    g.fillStyle = '#e9f1e4'; g.fillRect(0, 0, w, h); g.strokeStyle = '#9fb59a'; g.lineWidth = 3; for (let y = 0; y < h; y += 14) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + 6); g.stroke(); }
    g.strokeStyle = '#4a5a48'; g.lineWidth = 8; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#2a3428'; g.font = 'bold 30px Georgia'; g.fillText('JOHN D. R. LEONARD', 40, 64); g.font = '24px Georgia'; g.fillText('SEATTLE, WA', 40, 96); g.font = 'bold 28px Georgia'; g.fillText('No. 1001', w - 200, 64);
    g.font = '26px Georgia'; g.fillText('PAY TO THE', 40, 190); g.fillText('ORDER OF', 40, 220); g.fillStyle = '#ffffff'; g.fillRect(w - 330, 160, 290, 64); g.strokeStyle = '#2a3428'; g.lineWidth = 3; g.strokeRect(w - 330, 160, 290, 64);
    g.fillStyle = '#1f2a8a'; g.font = 'italic bold 40px Georgia, serif'; g.fillText('Pepsi Stuff', 210, 212); g.font = 'bold 44px Arial'; g.fillText('$700,008.50', w - 320, 208);
    g.font = 'italic 30px Georgia, serif'; g.fillText('Seven hundred thousand eight and 50/100', 60, 290); g.strokeStyle = '#2a3428'; g.beginPath(); g.moveTo(40, 300); g.lineTo(w - 140, 300); g.stroke();
    g.fillStyle = '#2a3428'; g.font = '24px Georgia'; g.fillText('DOLLARS', w - 130, 300); g.strokeStyle = '#1f2a8a'; g.lineWidth = 4; g.beginPath(); g.moveTo(w - 380, 390); g.bezierCurveTo(w - 330, 340, w - 280, 420, w - 220, 370); g.bezierCurveTo(w - 180, 340, w - 140, 400, w - 90, 380); g.stroke();
    g.strokeStyle = '#2a3428'; g.lineWidth = 3; g.beginPath(); g.moveTo(w - 400, 400); g.lineTo(w - 60, 400); g.stroke();
  }),
  rain: ctex(256, 512, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = 'rgba(220,230,240,0.55)'; g.lineWidth = 2; for (let i = 0; i < 90; i++) { const x = rnd() * w, y = rnd() * h, l = 18 + rnd() * 30; g.beginPath(); g.moveTo(x, y); g.lineTo(x - 3, y + l); g.stroke(); } }),
  usflag: ctex(380, 200, (g, w, h) => { for (let i = 0; i < 13; i++) { g.fillStyle = i % 2 ? '#f4f1e8' : '#b8282b'; g.fillRect(0, i * h / 13, w, h / 13 + 1); } g.fillStyle = '#1f3570'; g.fillRect(0, 0, w * 0.42, h * 7 / 13); g.fillStyle = '#f4f1e8'; for (let r = 0; r < 5; r++) for (let c = 0; c < 6; c++) { g.beginPath(); g.arc(14 + c * 25 + (r % 2) * 6, 12 + r * 20, 4, 0, 7); g.fill(); } }),
  lino: ctex(256, 256, (g, w, h) => { for (let y = 0; y < h; y += 64) for (let x = 0; x < w; x += 64) { g.fillStyle = (x + y) / 64 % 2 ? '#d9d3c2' : '#b9c3b9'; g.fillRect(x, y, 64, 64); } g.strokeStyle = 'rgba(60,60,50,.25)'; g.lineWidth = 2; for (let i = 0; i <= w; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } }, [6, 6]),
  carpet: ctex(256, 256, (g, w, h) => { g.fillStyle = '#5a6a7a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '40,50,60' : '120,130,140'},${0.15 * rnd()})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); } }, [8, 8]),
  wood: ctex(256, 256, (g, w, h) => { g.fillStyle = '#9a6a3e'; g.fillRect(0, 0, w, h); for (let x = 0; x < w; x += 32) { g.fillStyle = `rgba(60,30,10,${0.15 + 0.1 * ((x / 32) % 3)})`; g.fillRect(x, 0, 30, h); g.fillStyle = 'rgba(40,20,8,.6)'; g.fillRect(x + 30, 0, 2, h); } for (let i = 0; i < 40; i++) { g.strokeStyle = 'rgba(70,40,20,.25)'; g.beginPath(); const x = rnd() * w; g.moveTo(x, 0); g.bezierCurveTo(x + 6, h / 3, x - 6, h * 2 / 3, x + 3, h); g.stroke(); } }, [4, 4]),
  grass: ctex(256, 256, (g, w, h) => { g.fillStyle = '#6f9a4a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '60,110,40' : '140,180,90'},${0.35 * rnd()})`; g.fillRect(rnd() * w, rnd() * h, 2, 4); } }, [40, 40]),
  asphalt: ctex(256, 256, (g, w, h) => { g.fillStyle = '#4c4f54'; g.fillRect(0, 0, w, h); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? '30,30,34' : '120,120,124'},${0.3 * rnd()})`; g.fillRect(rnd() * w, rnd() * h, 2, 2); } }, [20, 20]),
  pave: ctex(256, 256, (g, w, h) => { g.fillStyle = '#b4b0a6'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(70,68,64,.5)'; g.lineWidth = 3; for (let i = 0; i <= w; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } }, [16, 16]),
  brickRed: ctex(512, 512, (g, w, h) => { g.fillStyle = '#d8cfc0'; g.fillRect(0, 0, w, h); for (let r = 0; r < 16; r++) for (let c = -1; c < 9; c++) { const x = c * 64 + (r % 2) * 32, y = r * 32; g.fillStyle = `hsl(${8 + rnd() * 8},${42 + rnd() * 10}%,${36 + rnd() * 8}%)`; g.fillRect(x + 2, y + 2, 60, 28); } }, [6, 3]),
});

// a cola can at hand scale (s: 1 = real size 66 x 122 mm)
export function can3d(P, x, y, z, s = 1, ry = 0) { const g = grp(P, x, y, z, ry); g.scale.setScalar(s); const m = [toon({ map: T().can }), col('#c9cdd2'), col('#c9cdd2')]; add(cyl(0.033, 0.033, 0.122, 18), m, 0, 0.061, 0, g); return g; }
// the rival: an unbranded red curvy bottle
const bottleGeo = (() => { let g; return () => g || (g = new THREE.LatheGeometry([[0, 0], [0.034, 0], [0.036, 0.02], [0.03, 0.06], [0.036, 0.1], [0.034, 0.14], [0.022, 0.19], [0.014, 0.22], [0.014, 0.245], [0, 0.245]].map(([a, b]) => new THREE.Vector2(a, b)), 18)); })();
export function bottle3d(P, x, y, z, s = 1) { const g = grp(P, x, y, z); g.scale.setScalar(s); add(bottleGeo(), col('#7a1d18'), 0, 0, 0, g); add(cyl(0.0372, 0.0372, 0.03, 18, 1, true), toon({ map: T().rivalLabel, side: THREE.DoubleSide }), 0, 0.085, 0, g); add(cyl(0.0145, 0.0145, 0.012, 12), col('#c42b22'), 0, 0.25, 0, g); return g; }
const pLabel = () => T().pLabel || (T().pLabel = ctex(256, 64, (g, w, h) => { g.fillStyle = '#1f4fa0'; g.fillRect(0, 0, w, h); g.fillStyle = '#c42b22'; g.fillRect(0, h * 0.74, w, 9); g.fillStyle = '#fff'; g.font = 'bold 30px Arial Black, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle'; for (const x of [0.25, 0.75]) g.fillText('PEPSI', w * x, h * 0.4); }));
export function pbottle3d(P, x, y, z, s = 1) { const g = grp(P, x, y, z); g.scale.setScalar(s); add(bottleGeo(), col('#3a2414'), 0, 0, 0, g); add(cyl(0.0372, 0.0372, 0.045, 18), toon({ map: pLabel() }), 0, 0.09, 0, g); add(cyl(0.0145, 0.0145, 0.012, 12), col('#1f4fa0'), 0, 0.25, 0, g); return g; }
const flag = (P, x, z, h = 7) => { const g = grp(P, x, 0, z); add(cyl(0.05, 0.07, h, 10), col('#d8d8d2'), 0, h / 2, 0, g); add(new THREE.SphereGeometry(0.09, 10, 8), M.gold, 0, h + 0.05, 0, g); const f = R(new THREE.PlaneGeometry(1.9, 1.0, 12, 1), toon({ map: T().usflag, side: THREE.DoubleSide }), 0.97, h - 0.6, 0, g, 0, 0, 0, false); const pos = f.geometry.attributes.position, x0 = []; for (let i = 0; i < pos.count; i++) x0.push(pos.getX(i)); f.userData.wave = (t) => { for (let i = 0; i < pos.count; i++) { const u = (x0[i] + 0.95) / 1.9; pos.setZ(i, Math.sin(t * 0.12 + u * 5) * 0.12 * u); } pos.needsUpdate = true; f.geometry.computeVertexNormals(); }; return f; };
const sedan = (P, x, z, ry, c = '#7a2a2a') => { const g = grp(P, x, 0, z, ry); add(rbox(1.8, 0.6, 4.5, 0.12), col(c), 0, 0.62, 0, g); add(rbox(1.6, 0.5, 2.3, 0.14), col(c), 0, 1.12, -0.2, g); const gl = add(rbox(1.62, 0.36, 2.0, 0.1), col('#2c3a48'), 0, 1.14, -0.2, g); gl.scale.set(1.01, 1, 1.01); for (const [wx, wz] of [[-0.82, 1.4], [0.82, 1.4], [-0.82, -1.45], [0.82, -1.45]]) R(cyl(0.33, 0.33, 0.24, 18), col('#1d1f22'), wx, 0.33, wz, g, 0, 0, Math.PI / 2); add(box(1.7, 0.12, 0.08), col('#c9cdd2'), 0, 0.5, 2.27, g); for (const s of [-1, 1]) noInk(add(box(0.3, 0.12, 0.04), glow('#fff4d0'), s * 0.6, 0.72, 2.26, g, false)); return g; };
const rainBox = (G, cx, cz, w, d, h = 7, n = 1500) => {
  const pts = []; for (let i = 0; i < n; i++) { const x = cx + (rnd() - 0.5) * w, y = rnd() * h, z = cz + (rnd() - 0.5) * d; pts.push(x, y, z, x - 0.02, y - 0.32, z); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  const ln = new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ color: '#cfd9e3', transparent: true, opacity: 0.55, depthWrite: false })); ln.userData.ndSkip = true; G.add(ln);
  const base = Float32Array.from(pts); return (f) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i += 2) { let y = base[i * 3 + 1] - ((f * 0.35) % h); if (y < 0.32) y += h; p.setY(i, y); p.setY(i + 1, y - 0.32); } p.needsUpdate = true; };
};
const anim = (G, fn) => (G.userData.anims || (G.userData.anims = [])).push(fn);
const finish = (G, u0) => { const an = () => G.userData.anims || []; G.update = (st, f) => { if (u0) u0(st || {}, f || 0); for (const a of an()) a(f || 0, st || {}); }; return G; };
const lightSet = (G, { key = ['#fff3e0', 1.5, [3, 8, 4]], fill = ['#ffe7c2', 5, [0, 2.6, 0], 12] } = {}) => {
  const k = new THREE.DirectionalLight(key[0], key[1]); k.position.set(...key[2]); k.castShadow = true; k.shadow.mapSize.set(2048, 2048); Object.assign(k.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 0.5, far: 40 }); k.shadow.bias = -0.0006; k.shadow.normalBias = 0.02; G.add(k);
  const p = new THREE.PointLight(fill[0], fill[1], fill[3], 1.5); p.position.set(...fill[2]); G.add(p); return { k, p };
};

// ====================================================================
// SET po_ext: a 1990s post office on a rainy Seattle street (facade, mailbox, parked cars, skyline at the street's end)
// ====================================================================
export function po_ext() {
  const G = new THREE.Group(); G.name = 'po_ext';
  plane(200, 200, toon({ map: T().asphalt }), 0, 0, 0, G, 0, -Math.PI / 2);
  add(box(60, 0.028, 5), toon({ map: T().pave }), 0, 0.014, -1.5, G); add(box(60, 0.06, 0.2), col('#9a968c'), 0, 0.03, 1.05, G);
  // facade
  const F = grp(G, 0, 0, -4);
  add(box(16, 7, 0.4), toon({ map: T().brickRed }), 0, 3.5, -0.2, F);
  add(box(16.4, 0.5, 0.6), col('#d8cfc0'), 0, 7.1, -0.1, F); add(box(16.2, 0.25, 0.5), col('#d8cfc0'), 0, 3.4, 0.02, F);
  for (const x of [-5.5, -2.8, 2.8, 5.5]) { noInk(add(box(1.7, 2.0, 0.06), col('#334656'), x, 1.9, 0.02, F)); add(box(1.9, 0.12, 0.25), col('#e9e2cc'), x, 0.85, 0.08, F); for (const y of [1.9]) add(box(0.06, 2.0, 0.08), col('#e9e2cc'), x, y, 0.06, F); noInk(add(box(1.6, 1.6, 0.06), col('#3a4e60'), x, 5.2, 0.02, F)); }
  // entrance: steps, glass double door, sign
  add(box(3.2, 0.15, 1.2), col('#bdb8ac'), 0, 0.075, 0.5, F); add(box(2.6, 0.15, 0.6), col('#c9c4b8'), 0, 0.225, 0.2, F);
  const door = noInk(add(box(2.0, 2.5, 0.06), col('#2c3a48'), 0, 1.55, 0.03, F)); add(box(0.08, 2.5, 0.1), col('#c9cdd2'), 0, 1.55, 0.06, F);
  for (const s of [-1, 1]) add(box(0.1, 0.5, 0.06), col('#c9cdd2'), s * 0.25, 1.5, 0.1, F);
  add(box(0.4, 3.2, 0.4), col('#d8cfc0'), -1.35, 1.6, 0.15, F); add(box(0.4, 3.2, 0.4), col('#d8cfc0'), 1.35, 1.6, 0.15, F);
  add(box(5.6, 0.62, 0.6), col('#d8cfc0'), 0, 3.51, 0.2, F); add(box(5.8, 0.1, 0.7), col('#c9c0b0'), 0, 3.86, 0.2, F);
  plane(5.2, 0.5, toon({ map: sign(5.2, 0.5, '#1f3570', '#f4f1e8', [{ t: 'UNITED STATES POST OFFICE', size: 66 }], false) }), 0, 3.5, 0.51, F);
  const fl = flag(G, -6.5, -2.4, 6.5);
  // blue collection mailbox at the curb
  const mb = grp(G, 2.6, 0.0, -0.1); add(rbox(0.55, 0.95, 0.6, 0.06), col('#24408a'), 0, 0.75, 0, mb); add(new THREE.CylinderGeometry(0.3, 0.3, 0.55, 20, 1, false, 0, Math.PI), col('#24408a'), 0, 1.22, 0, mb).rotation.set(0, 0, Math.PI / 2);
  for (const s of [-1, 1]) for (const zz of [-1, 1]) add(box(0.05, 0.3, 0.05), col('#1d2a5a'), s * 0.22, 0.15, zz * 0.24, mb);
  plane(0.42, 0.2, toon({ map: sign(4.2, 2, '#24408a', '#f4f1e8', [{ t: 'U.S. MAIL', size: 120 }], false) }), 0, 0.95, 0.31, mb); add(box(0.4, 0.05, 0.02), col('#11182c'), 0, 1.12, 0.305, mb);
  // street life: cars, lamp posts, trees
  sedan(G, -10.5, 3.2, Math.PI / 2, '#6a2a2a'); sedan(G, 7.5, 3.2, Math.PI / 2, '#2f4f6a'); sedan(G, -14, 6.5, -Math.PI / 2, '#5a5a52');
  for (const x of [-9, 9]) { add(cyl(0.07, 0.09, 4.5, 10), col('#2b2f33'), x, 2.25, 0.6, G); add(box(0.7, 0.12, 0.25), col('#2b2f33'), x - 0.3, 4.5, 0.6, G); noInk(add(box(0.4, 0.06, 0.18), glow('#ffe6b0'), x - 0.5, 4.42, 0.6, G, false)); }
  for (const x of [-12, 12]) { add(cyl(0.12, 0.16, 2.4, 10), col('#4a3220'), x, 1.2, -1, G); for (let i = 0; i < 4; i++) add(new THREE.IcosahedronGeometry(1.1 - i * 0.12, 1), col(i % 2 ? '#3f6a3c' : '#4f7a46'), x + (rnd() - 0.5) * 0.6, 2.8 + i * 0.5, -1 + (rnd() - 0.5) * 0.6, G); }
  // buildings across the street and skyline at the end of the street (looking toward -x)
  for (let i = 0; i < 6; i++) add(box(7, 8 + (i % 3) * 3, 6), col(['#8a8f96', '#9a8f84', '#7f8a90'][i % 3]), -26 + i * 9.5, (8 + (i % 3) * 3) / 2, 12, G);
  const sky = plane(120, 50, new THREE.MeshBasicMaterial({ map: ctex(1024, 420, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7f8c99'); gr.addColorStop(1, '#c4ccd2'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26; i++) { const bw = 30 + rnd() * 40, bh = 60 + rnd() * 160, bx = i * 40 - 10; g.fillStyle = ['#6e7a86', '#64707c', '#7a8692'][i % 3]; g.fillRect(bx, h - bh, bw, bh); g.fillStyle = 'rgba(230,220,180,.35)'; for (let yy = h - bh + 8; yy < h - 8; yy += 14) for (let xx = bx + 5; xx < bx + bw - 6; xx += 10) if (rnd() < 0.5) g.fillRect(xx, yy, 5, 7); }
    // a needle-like tower (our own silhouette of a city landmark)
    const nx = w * 0.5; g.fillStyle = '#4c5762'; g.beginPath(); g.moveTo(nx - 30, h); g.lineTo(nx - 7, h - 250); g.lineTo(nx + 7, h - 250); g.lineTo(nx + 30, h); g.fill();
    g.beginPath(); g.moveTo(nx - 70, h - 262); g.lineTo(nx + 70, h - 262); g.lineTo(nx + 40, h - 240); g.lineTo(nx - 40, h - 240); g.fill(); g.beginPath(); g.moveTo(nx - 46, h - 262); g.lineTo(nx + 46, h - 262); g.lineTo(nx + 30, h - 276); g.lineTo(nx - 30, h - 276); g.fill();
    g.fillRect(nx - 2, h - 318, 4, 46); g.fillStyle = 'rgba(255,230,170,.45)'; g.fillRect(nx - 60, h - 256, 120, 4);
  }), fog: false }), -70, 22, 2, G, Math.PI / 2); noInk(sky);
  anim(G, rainBox(G, 0, 1, 30, 14, 8, 1800)); anim(G, (f) => fl.userData.wave(f));
  lightSet(G, { key: ['#dfe8f0', 0.9, [-6, 12, 8]], fill: ['#ffe6c0', 3, [0, 3.5, -2.5], 10] });
  Object.assign(G.userData, { look: { hemi: ['#c9d4de', '#4a4e54', 1.15], fog: ['#a9b4be', 14, 70], sky: true, skyCols: [[0.72, 0.76, 0.8], [0.5, 0.56, 0.62]], noDust: true, sat: 0.85, gain: '#eef3f8' }, door, mb });
  return finish(G, null);
}

// ====================================================================
// SET po: inside the post office (counter, scale, P.O. boxes, posters, line stanchions, glass door to the rainy street)
// ====================================================================
export function po() {
  const G = new THREE.Group(); G.name = 'po';
  const W = 11, D = 9, H = 3.4;
  plane(W, D + 2, toon({ map: T().lino }), 0, 0, -D / 2 + 3, G, 0, -Math.PI / 2);
  plane(W, H, col('#e6dfcc'), 0, H / 2, -D + 3, G); plane(D + 2, H, col('#e6dfcc'), -W / 2, H / 2, -D / 2 + 3, G, Math.PI / 2); plane(D + 2, H, col('#e6dfcc'), W / 2, H / 2, -D / 2 + 3, G, -Math.PI / 2);
  plane(W, D + 2, col('#f2efe6'), 0, H, -D / 2 + 3, G, 0, Math.PI / 2);
  add(box(W, 1.0, 0.04), col('#3c5a86'), 0, 0.5, -D + 3.03, G); for (const s of [-1, 1]) add(box(0.04, 1.0, D + 2), col('#3c5a86'), s * (W / 2 - 0.03), 0.5, -D / 2 + 3, G);
  // front wall with glass door (seen when the camera looks toward +z)
  const FZ = 3.9;
  add(box(W / 2 - 1.2, H, 0.2), col('#e6dfcc'), -(W / 4 + 0.6), H / 2, FZ, G); add(box(W / 2 - 1.2, H, 0.2), col('#e6dfcc'), W / 4 + 0.6, H / 2, FZ, G); add(box(2.4, H - 2.5, 0.2), col('#e6dfcc'), 0, 2.5 + (H - 2.5) / 2, FZ, G);
  const street = windowSky(G, 0, 1.25, FZ - 0.02, 2.4, 2.5, Math.PI, '#9aa6b2', '#c8d0d6', 'city'); street.position.z = FZ + 0.12;
  add(box(0.08, 2.5, 0.12), col('#c9cdd2'), 0, 1.25, FZ - 0.05, G);
  poster(G, -2.3, 1.75, FZ - 0.11, 0.9, 1.2, Math.PI, (g, w, h) => { const k = w / 380; g.scale(k, k); w = 380; h /= k; g.fillStyle = '#f4f1e8'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f3570'; g.fillRect(0, 0, w, 70); g.fillStyle = '#fff'; g.font = 'bold 40px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('USE ZIP CODES', w / 2, 50);
    g.fillStyle = '#c42b22'; g.font = 'bold 86px Arial Black, Arial'; g.fillText('98101', w / 2, 200); g.fillStyle = '#1f3570'; g.font = 'bold 28px Arial'; g.fillText('FASTER MAIL', w / 2, 260); g.strokeStyle = '#1f3570'; g.lineWidth = 6; g.strokeRect(60, 300, w - 120, 110); g.beginPath(); g.moveTo(60, 300); g.lineTo(w / 2, 360); g.lineTo(w - 60, 300); g.stroke(); });
  poster(G, 2.4, 1.75, FZ - 0.11, 0.9, 1.2, Math.PI, (g, w, h) => { const k = w / 380; g.scale(k, k); w = 380; h /= k; g.fillStyle = '#e9f0f6'; g.fillRect(0, 0, w, h); g.fillStyle = '#1c120e'; g.font = 'bold 34px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('STAMP', w / 2, 52); g.fillText('COLLECTING', w / 2, 92);
    const cs = ['#c42b22', '#2f5fa8', '#e0b020', '#3d6b4a', '#7a3e8a', '#d9622b']; for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) { const x = 52 + c * 92, y = 130 + r * 92; g.fillStyle = '#fff'; g.fillRect(x, y, 80, 80); g.fillStyle = cs[(r * 3 + c) % 6]; g.fillRect(x + 8, y + 8, 64, 64); g.fillStyle = '#fff'; g.font = 'bold 22px Arial'; g.fillText('32¢', x + 40, y + 48); } });
  const bench = grp(G, -3.9, 0, FZ - 0.45, Math.PI); add(box(1.6, 0.06, 0.45), col('#8a6a3a'), 0, 0.45, 0, bench); add(box(1.6, 0.4, 0.05), col('#8a6a3a'), 0, 0.75, -0.2, bench); for (const sx of [-0.7, 0.7]) add(box(0.06, 0.45, 0.4), col('#2b2f33'), sx, 0.225, 0, bench);
  // counter with three windows
  const CZ = -3.2; add(rbox(7, 0.72, 0.8, 0.03), col('#b08458'), 0, 0.36, CZ, G); add(box(7.2, 0.06, 0.95), col('#e9e2cc'), 0, 0.75, CZ, G);
  for (const x of [-3.4, -1.15, 1.15, 3.4]) add(box(0.08, 1.5, 0.08), col('#c9cdd2'), x, 1.53, CZ - 0.25, G);
  add(box(7, 0.08, 0.1), col('#c9cdd2'), 0, 2.3, CZ - 0.25, G);
  [-2.3, 0, 2.3].forEach((x, i) => plane(1.2, 0.26, toon({ map: sign(4.6, 1, i === 1 ? '#1f3570' : '#5a6a78', '#f4f1e8', [{ t: `WINDOW ${i + 1}`, size: 90 }], false) }), x, 2.5, CZ - 0.25, G));
  // scale with display, stamps, envelopes
  const scaleG = grp(G, 0.45, 0.78, CZ + 0.05); add(rbox(0.4, 0.08, 0.32, 0.02), col('#2b2f35'), 0, 0.04, 0, scaleG); add(box(0.34, 0.02, 0.28), col('#c9cdd2'), 0, 0.09, 0, scaleG);
  const disp = liveTex(256, 96, (g, w, h, txt) => { g.fillStyle = '#123018'; g.fillRect(0, 0, w, h); g.fillStyle = '#7dff8a'; g.font = 'bold 64px Courier New, monospace'; g.textAlign = 'center'; g.fillText(txt, w / 2, 70); });
  disp.set('0.0', '0.0 oz'); const dm = R(new THREE.PlaneGeometry(0.2, 0.075), new THREE.MeshBasicMaterial({ map: disp }), 0, 0.07, 0.165, scaleG, -0.4); noInk(dm);
  for (let i = 0; i < 5; i++) add(box(0.22, 0.012, 0.11), col(['#f4f1e8', '#e9dcc0'][i % 2]), -0.6 + i * 0.03, 0.782 + i * 0.012, CZ + 0.1, G);
  add(rbox(0.14, 0.1, 0.1, 0.02), col('#c42b22'), -1.2, 0.83, CZ - 0.1, G);
  // back wall: P.O. boxes and posters, clock, flag
  plane(4.2, 2.2, toon({ map: ctex(512, 268, (g, w, h) => { g.fillStyle = '#8a6a3a'; g.fillRect(0, 0, w, h); for (let r = 0; r < 8; r++) for (let c = 0; c < 14; c++) { const x = 6 + c * 36, y = 6 + r * 32; g.fillStyle = '#c9a85a'; g.fillRect(x, y, 32, 28); g.fillStyle = '#4a3418'; g.fillRect(x + 4, y + 4, 24, 12); g.fillStyle = '#e9d9a0'; g.fillRect(x + 22, y + 19, 4, 4); } }) }), -3.2, 1.55, -D + 3.04, G);
  poster(G, 1.6, 1.8, -D + 3.04, 1.0, 1.3, 0, (g, w, h) => { g.fillStyle = '#f4f1e8'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f3570'; g.font = 'bold 40px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('STAMPS', w / 2, 60); g.fillStyle = '#c42b22'; g.fillRect(40, 90, w - 80, 160); g.fillStyle = '#fff'; g.font = 'bold 70px Georgia'; g.fillText('32¢', w / 2, 200); g.fillStyle = '#1f3570'; g.font = 'bold 26px Arial'; g.fillText('FIRST CLASS 1996', w / 2, h - 40); });
  poster(G, 3.4, 1.8, -D + 3.04, 1.0, 1.3, 0, (g, w, h) => { g.fillStyle = '#e9f0f6'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f3570'; g.font = 'bold 34px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('PRIORITY', w / 2, 60); g.fillText('MAIL', w / 2, 100); for (let i = 0; i < 3; i++) { g.fillStyle = '#c9d6e4'; g.fillRect(40 + i * 10, 140 + i * 30, w - 100, 60); g.strokeStyle = '#1f3570'; g.lineWidth = 4; g.strokeRect(40 + i * 10, 140 + i * 30, w - 100, 60); } });
  wallClock(G, 0, 2.85, -D + 3.03); const fl = flag(G, 4.6, -D + 3.6, 2.6); fl.parent.scale.setScalar(0.55);
  // line stanchions
  for (let i = 0; i < 4; i++) { const x = -4.6 + i * 1.1; add(cyl(0.025, 0.025, 0.95, 8), col('#b9a46a'), x, 0.475, -0.6, G); add(cyl(0.16, 0.18, 0.04, 16), col('#b9a46a'), x, 0.02, -0.6, G); if (i < 3) add(box(1.1, 0.05, 0.01), col('#7a1d18'), x + 0.55, 0.86, -0.6, G); }
  // fluorescent lights
  for (const z of [-4.5, -1.5, 1.5]) for (const x of [-2.5, 2.5]) noInk(add(box(1.8, 0.04, 0.3), glow('#f4fbff'), x, H - 0.03, z, G, false));
  plant(G, -4.8, 2.8, 1.1); plant(G, 4.8, -4.8, 1.1);
  anim(G, (f) => fl.userData.wave(f * 0.3));
  lightSet(G, { key: ['#f2f8ff', 1.2, [2, 9, 6]], fill: ['#f4fbff', 7, [0, 3.0, -1], 14] });
  Object.assign(G.userData, { look: { hemi: ['#f2f4f0', '#6a6a60', 1.15], fog: ['#c8ccc4', 14, 40], sat: 1.0, gain: '#fbfbf6' }, disp });
  return finish(G, (st) => { const w = st.weight || '0.0'; disp.set(w, `${w} oz`); });
}

// ====================================================================
// SET flat: John's Seattle apartment 1995/96 (desk with the order, CRT TV, couch, climbing gear, rainy window)
// ====================================================================
export function flat() {
  const G = new THREE.Group(); G.name = 'flat';
  room(G, 7, 6.5, 2.7, col('#7d9a8a'), toon({ map: T().wood }), { front: 3, ceiling: col('#ece6d6') });
  add(box(7, 0.12, 0.03), col('#e9e2cc'), 0, 0.06, -3.48, G);
  // rainy window on the back wall + rain streak overlay
  windowSky(G, 1.6, 1.6, -3.48, 1.8, 1.3, 0, '#7f8c99', '#b9c2ca', 'city');
  const rt = T().rain.clone(); rt.needsUpdate = true; rt.wrapS = rt.wrapT = THREE.RepeatWrapping; const rainM = new THREE.MeshBasicMaterial({ map: rt, transparent: true, depthWrite: false }); const rp = plane(1.8, 1.3, rainM, 1.6, 1.6, -3.44, G); noInk(rp); nd(rp);
  anim(G, (f) => { rt.offset.y = (f * 0.02) % 1; });
  // desk against the back wall (left)
  const DX = -1.4, DZ = -2.95; table(G, DX, DZ, 1.6, 0.75, 0.75, col('#b08458'), col('#5a3a24'));
  const desk = grp(G, DX, 0.78, DZ);
  add(box(0.14, 0.04, 0.14), col('#2b2f33'), -0.62, 0.02, -0.2, desk); R(box(0.025, 0.42, 0.025), col('#2b2f33'), -0.62, 0.22, -0.2, desk, 0, 0, -0.35); const shade = R(new THREE.ConeGeometry(0.11, 0.13, 16, 1, true), col('#3d6b4a'), -0.54, 0.43, -0.2, desk, 0, 0, 2.4, false); shade.material = shade.material.clone(); shade.material.side = THREE.DoubleSide;
  const lampL = new THREE.PointLight('#ffd49a', 2.2, 3, 2); lampL.position.set(DX - 0.45, 1.15, DZ); G.add(lampL);
  // calculator with a live display
  const calc = liveTex(256, 80, (g, w, h, txt) => { g.fillStyle = '#a9c29a'; g.fillRect(0, 0, w, h); g.fillStyle = '#1c2a18'; g.font = 'bold 54px Courier New, monospace'; g.textAlign = 'right'; g.fillText(txt, w - 12, 60); }); calc.set('0', '0');
  const cg = grp(desk, 0.5, 0, 0.12, -0.3); add(rbox(0.12, 0.018, 0.17, 0.008), col('#3a3d42'), 0, 0.009, 0, cg); noInk(R(new THREE.PlaneGeometry(0.1, 0.03), new THREE.MeshBasicMaterial({ map: calc }), 0, 0.0195, -0.055, cg, -Math.PI / 2));
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) add(box(0.018, 0.006, 0.016), col(c === 3 ? '#c9a85a' : '#cfd3d8'), -0.036 + c * 0.024, 0.02, -0.02 + r * 0.024, cg, false);
  // catalog, cans, mug with pens
  const cat = add(box(0.21, 0.012, 0.28), toon({ map: ctex(256, 340, (g, w, h) => { g.fillStyle = '#1f4fa0'; g.fillRect(0, 0, w, h); g.fillStyle = '#c42b22'; g.fillRect(0, h * 0.7, w, 40); g.fillStyle = '#fff'; g.font = 'bold 54px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('PEPSI', w / 2, 90); g.fillText('STUFF', w / 2, 150); g.font = 'bold 22px Arial'; g.fillText('CATALOG 1995', w / 2, 200); }) }), 0.2, 0.006, -0.2, desk); cat.rotation.y = 0.25;
  for (let i = 0; i < 6; i++) can3d(desk, -0.35 + (i % 3) * 0.075, i < 3 ? 0 : 0.122, -0.28 + (i < 3 ? 0 : 0.0) + (i % 3 === 1 ? 0.01 : 0), 1, i * 0.7);
  add(cyl(0.04, 0.035, 0.1, 14), col('#c42b22'), -0.62, 0.05, 0.1, desk); for (let i = 0; i < 3; i++) R(cyl(0.004, 0.004, 0.14, 6), col(['#1f3d7a', '#2b2f35', '#c42b22'][i]), -0.62 + (i - 1) * 0.012, 0.13, 0.1, desk, 0, 0, (i - 1) * 0.15);
  // the order: 15 labels, order form (live, the item gets written), check, envelope
  const labels = grp(desk, -0.15, 0, 0.05); labels.userData.dynamic = true;
  for (let i = 0; i < 15; i++) { const m = R(new THREE.PlaneGeometry(0.06, 0.045), toon({ map: T().label }), (i % 5) * 0.066 - 0.13, 0.002 + i * 0.0004, Math.floor(i / 5) * 0.052 - 0.05, labels, -Math.PI / 2, 0, (rnd() - 0.5) * 0.4, false); m.userData.i = i; }
  const form = liveTex(512, 680, (g, w, h, item, pts, hl) => {
    g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, w, h); if (hl) { g.fillStyle = 'rgba(255,226,58,.85)'; g.fillRect(18, 462 + (hl - 1) * 24, 476, 26); } g.fillStyle = '#1f4fa0'; g.fillRect(0, 0, w, 90); g.fillStyle = '#fff'; g.font = 'bold 44px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('PEPSI STUFF', w / 2, 52); g.font = 'bold 22px Arial'; g.fillText('ORDER FORM', w / 2, 80);
    g.textAlign = 'left'; g.fillStyle = '#2a2a2a'; g.font = 'bold 22px Arial'; ['NAME', 'ADDRESS', 'CITY / STATE'].forEach((t, i) => { g.fillText(t, 24, 140 + i * 50); g.fillRect(170, 146 + i * 50, 310, 2); });
    g.font = 'italic 26px Georgia'; g.fillStyle = '#1f2a8a'; g.fillText('John Leonard', 180, 140); g.fillText('Seattle, WA', 180, 240);
    g.fillStyle = '#2a2a2a'; g.font = 'bold 24px Arial'; g.fillText('ITEM', 24, 330); g.fillText('POINTS', 330, 330); g.strokeStyle = '#2a2a2a'; g.lineWidth = 3; g.strokeRect(20, 342, 300, 90); g.strokeRect(326, 342, 166, 90);
    g.fillStyle = '#1f2a8a'; g.font = 'italic bold 34px Georgia'; if (item) fitText(g, item, 36, 400, 270); if (pts) fitText(g, pts, 336, 400, 150);
    g.fillStyle = hl ? '#2a2a2a' : '#6a6a6a'; g.font = '15px Arial'; ['Minimum of 15 original Pepsi Points required with each order.', 'Additional points may be purchased for 10¢ each.', 'Add $10 shipping and handling.'].forEach((t, i) => g.fillText(t, 24, 480 + i * 24));
    g.fillStyle = '#c42b22'; g.fillRect(0, h - 30, w, 30);
  });
  form.set('', '', '');
  const formM = R(new THREE.PlaneGeometry(0.2, 0.266), toon({ map: form }), 0.12, 0.0025, 0.12, desk, -Math.PI / 2, 0, 0.12, false);
  const checkM = R(new THREE.PlaneGeometry(0.2, 0.086), toon({ map: T().check }), 0.36, 0.003, 0.3, desk, -Math.PI / 2, 0, -0.08, false);
  const env = grp(desk, -0.4, 0.004, 0.22, 0.2); add(box(0.24, 0.008, 0.11), col('#efe6cf'), 0, 0, 0, env);
  R(new THREE.PlaneGeometry(0.236, 0.106), toon({ map: ctex(512, 230, (g, w, h) => { g.fillStyle = '#efe6cf'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2a2a'; g.font = '18px Georgia'; g.fillText('J. LEONARD', 14, 28); g.fillText('SEATTLE, WA', 14, 50);
    g.fillStyle = '#c42b22'; g.fillRect(w - 78, 12, 62, 72); g.strokeStyle = '#f4f1e8'; g.setLineDash([4, 4]); g.lineWidth = 3; g.strokeRect(w - 74, 16, 54, 64); g.setLineDash([]); g.fillStyle = '#fff'; g.font = 'bold 22px Georgia'; g.textAlign = 'center'; g.fillText('32¢', w - 47, 56);
    g.strokeStyle = 'rgba(60,60,70,.55)'; g.lineWidth = 2; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(w - 150, 22 + i * 12); g.bezierCurveTo(w - 130, 14 + i * 12, w - 110, 30 + i * 12, w - 90, 22 + i * 12); g.stroke(); }
    g.fillStyle = '#1f2a8a'; g.font = 'italic bold 34px Georgia'; g.fillText('PEPSI STUFF', w / 2 + 20, 140); g.font = 'italic 24px Georgia'; g.fillText('Order Department', w / 2 + 20, 176); }) }), 0, 0.0045, 0, env, -Math.PI / 2, 0, 0, false);
  const pen = grp(desk, -0.1, 0.006, 0.2); R(cyl(0.004, 0.004, 0.13, 8), col('#1f3d7a'), 0, 0, 0, pen, 0, 0, Math.PI / 2);
  const envStamps = ctex(512, 230, (g, w, h) => { g.fillStyle = '#efe6cf'; g.fillRect(0, 0, w, h); g.fillStyle = '#1f2a8a'; g.font = 'italic bold 30px Georgia'; g.textAlign = 'center'; g.fillText('PEPSI STUFF', w * 0.36, 160); const cs = ['#c42b22', '#2f5fa8', '#3d6b4a', '#e0b020']; for (let r = 0; r < 3; r++) for (let c = 0; c < 7; c++) { if (r > 0 && c < 4) continue; const x = 216 + c * 42 - (r > 0 ? 0 : 0), y = 8 + r * 50; g.fillStyle = cs[(r + c) % 4]; g.fillRect(x, y, 36, 44); g.strokeStyle = '#f4f1e8'; g.lineWidth = 3; g.strokeRect(x + 3, y + 3, 30, 38); } });
  const envTop = env.children[1], envTop0 = envTop.material.map;
  // documents that take the order form's place on the desk (letters, coupons, contract, case file)
  const docT = liveTex(512, 680, (g, w, h, page) => {
    const head = (t, c) => { g.fillStyle = c; g.fillRect(0, 0, w, 80); g.fillStyle = '#fff'; g.font = 'bold 36px Arial Black, Arial'; g.textAlign = 'center'; g.fillText(t, w / 2, 54); g.textAlign = 'left'; };
    const lines = (y0, n, x0 = 36, x1 = 470) => { g.fillStyle = '#9aa0a6'; for (let i = 0; i < n; i++) g.fillRect(x0, y0 + i * 26, x1 - x0 - (i % 4 === 3 ? 120 : 0), 6); };
    g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a2a2a';
    if (page === 'reply') { head('PEPSI STUFF', '#1f4fa0'); g.fillStyle = '#2a2a2a'; g.font = '22px Georgia'; g.fillText('Dear Mr. Leonard,', 36, 140); lines(170, 3); g.fillStyle = '#1c120e'; g.font = 'bold 23px Georgia'; g.fillText('...not part of the', 36, 290); g.fillText('Pepsi Stuff collection.', 36, 320); lines(350, 3); g.font = 'bold 23px Georgia'; g.fillStyle = '#1c120e'; g.fillText('...a humorous and entertaining ad.', 36, 460); lines(490, 2); g.font = 'italic 22px Georgia'; g.fillText('Sincerely, Fulfillment Center', 36, 600); }
    else if (page === 'law') { g.fillStyle = '#2a2a2a'; g.font = 'bold 30px Georgia'; g.textAlign = 'center'; g.fillText('LAW OFFICES', w / 2, 60); g.fillRect(60, 76, w - 120, 3); g.textAlign = 'left'; g.font = '22px Georgia'; g.fillText('Re: Harrier Jet (7,000,000 points)', 36, 140); lines(170, 4); g.fillStyle = 'rgba(255,226,58,.85)'; g.fillRect(30, 286, 452, 40); g.fillStyle = '#1c120e'; g.font = 'bold 26px Georgia'; g.fillText('10 BUSINESS DAYS', 36, 314); lines(350, 5); g.font = 'italic 24px Georgia'; g.fillText('Attorney for J. Leonard', 36, 560); }
    else if (page === 'coupons') { g.fillStyle = '#e9e2cc'; g.fillRect(0, 0, w, h); for (let i = 0; i < 3; i++) { const y = 30 + i * 215; g.fillStyle = '#fbf8ee'; g.fillRect(24, y, w - 48, 190); g.setLineDash([10, 8]); g.strokeStyle = '#1f4fa0'; g.lineWidth = 4; g.strokeRect(32, y + 8, w - 64, 174); g.setLineDash([]); g.fillStyle = '#1f4fa0'; g.font = 'bold 54px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('FREE', w / 2, y + 85); g.fillStyle = '#c42b22'; g.font = 'bold 40px Arial Black, Arial'; g.fillText('PEPSI', w / 2, y + 140); g.textAlign = 'left'; } }
    else if (page.startsWith('cat')) { head('PEPSI STUFF CATALOG', '#1f4fa0'); const items = ['T-SHIRT', 'CAP', 'SHADES', 'LEATHER JACKET', 'DUFFEL BAG', 'JACKET TATTOO', 'MOUNTAIN BIKE', 'BEACH TOWEL', 'PHONE CARD'];
      items.forEach((it, i) => { const x = 22 + (i % 3) * 160, y = 100 + Math.floor(i / 3) * 170, hot = (page === 'cat_tattoo' && i === 5) || (page === 'cat_bike' && i === 6); g.fillStyle = hot ? '#ffe23a' : '#e9f0f6'; g.fillRect(x, y, 148, 156); g.strokeStyle = hot ? '#c42b22' : '#9fb3c8'; g.lineWidth = hot ? 8 : 3; g.strokeRect(x, y, 148, 156);
        g.fillStyle = '#1f4fa0'; if (i === 6) { g.strokeStyle = '#1f4fa0'; g.lineWidth = 6; for (const cx of [x + 42, x + 106]) { g.beginPath(); g.arc(cx, y + 80, 24, 0, 7); g.stroke(); } g.beginPath(); g.moveTo(x + 42, y + 80); g.lineTo(x + 74, y + 52); g.lineTo(x + 106, y + 80); g.stroke(); } else if (i === 5) { g.save(); g.translate(x + 74, y + 72); g.rotate(-0.2); g.fillRect(-34, -26, 68, 52); g.fillStyle = '#fff'; g.font = 'bold 18px Arial'; g.textAlign = 'center'; g.fillText('PEPSI', 0, 6); g.restore(); } else g.fillRect(x + 44, y + 36, 60, 70);
        g.fillStyle = '#1c120e'; g.font = 'bold 17px Arial'; g.textAlign = 'center'; g.fillText(it, x + 74, y + 140); g.textAlign = 'left'; });
      g.fillStyle = '#6a6a6a'; g.font = 'bold 20px Arial'; g.fillText('53 ITEMS', 22, 640);
      if (page === 'cat_nojet') { g.save(); g.translate(w / 2, 360); g.rotate(-0.2); g.strokeStyle = '#c42b22'; g.lineWidth = 12; g.strokeRect(-170, -60, 340, 120); g.fillStyle = '#c42b22'; g.font = 'bold 76px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('NO JET', 0, 26); g.restore(); } }
    else if (page === 'contract') { head('CONTRACT', '#4a2e1a'); lines(130, 14); g.fillStyle = '#2a2a2a'; g.fillRect(60, 560, 250, 3); g.font = '20px Georgia'; g.fillText('Signature', 60, 590); }
    else if (page === 'dismissed' || page === 'affirmed') { head(page === 'dismissed' ? 'CASE FILE' : 'COURT OF APPEALS', '#2c3446'); lines(130, page === 'affirmed' ? 2 : 12); g.save(); g.translate(w / 2, 400); g.rotate(-0.25); g.strokeStyle = '#c42b22'; g.lineWidth = 10; g.strokeRect(-190, -55, 380, 110); g.fillStyle = '#c42b22'; g.font = 'bold 64px Arial Black, Arial'; g.textAlign = 'center'; g.fillText(page === 'dismissed' ? 'DISMISSED' : 'AFFIRMED', 0, 24); g.restore(); }
  });
  const docM = R(new THREE.PlaneGeometry(0.2, 0.266), toon({ map: docT }), 0.12, 0.0035, 0.12, desk, -Math.PI / 2, 0, 0.12, false); docM.visible = false;
  // flip chart for the business plan (and the price comparison)
  const fc = grp(G, 2.55, 0, -2.45, -0.75); for (const s of [-1, 1]) R(box(0.04, 1.75, 0.04), col('#7a5434'), s * 0.42, 0.88, 0, fc, 0, 0, s * 0.05); R(box(0.04, 1.6, 0.04), col('#7a5434'), 0, 0.78, -0.35, fc, 0.22);
  const fcT = liveTex(600, 800, (g, w, h, page, n) => {
    g.fillStyle = '#fbfaf4'; g.fillRect(0, 0, w, h); g.lineCap = 'round'; g.textAlign = 'left'; const mk = (t, x, y, c = '#1f3d7a', sz = 50) => { g.fillStyle = c; g.font = `bold ${sz}px Comic Sans MS, Arial`; g.fillText(t, x, y); };
    if (page === 'plan') { mk('BUSINESS PLAN', 40, 90, '#c42b22', 54); g.strokeStyle = '#c42b22'; g.lineWidth = 5; g.beginPath(); g.moveTo(40, 110); g.lineTo(520, 110); g.stroke();
      [['1. BUY JET', '$700,000'], ['2. AIR SHOWS', ''], ['3. THRILL RIDES', ''], ['4. PUBLICITY', '']].forEach(([a, b], i) => { if (i < n) { mk(a, 40, 220 + i * 130); if (b) mk(b, 330, 290, '#3d6b4a', 46); } }); if (n > 4) mk('$ $ $', 200, 760, '#3d6b4a', 70); }
    else if (page === 'compare') { mk('HARRIER JET', 40, 90, '#2a2a2a', 44); g.fillStyle = '#c42b22'; g.fillRect(70, 160, 180, 520); g.fillStyle = '#1f4fa0'; g.fillRect(350, 664, 180, 16); g.strokeStyle = '#2a2a2a'; g.lineWidth = 5; g.beginPath(); g.moveTo(40, 684); g.lineTo(560, 684); g.stroke();
      mk('$23,000,000', 30, 140, '#c42b22', 40); mk('$700,000', 340, 640, '#1f4fa0', 40); mk('WORTH', 100, 740, '#2a2a2a', 36); mk('PRICE', 380, 740, '#2a2a2a', 36); }
    else if (page === 'investors') { mk('INVESTORS', 120, 100, '#c42b22', 56); for (let i = 0; i < 5; i++) { const x = 80 + i * 110, y = 360; g.strokeStyle = '#1f3d7a'; g.lineWidth = 8; g.beginPath(); g.arc(x, y - 90, 30, 0, 7); g.moveTo(x, y - 60); g.lineTo(x, y + 40); g.moveTo(x - 40, y - 20); g.lineTo(x + 40, y - 20); g.moveTo(x, y + 40); g.lineTo(x - 30, y + 110); g.moveTo(x, y + 40); g.lineTo(x + 30, y + 110); g.stroke(); } }
  });
  const fcP = R(new THREE.PlaneGeometry(0.9, 1.2), toon({ map: fcT }), 0, 1.25, 0.04, fc, 0, 0, 0, false); add(box(0.98, 0.06, 0.08), col('#2b2f33'), 0, 1.86, 0.03, fc);
  // wall calendar (time jumps)
  const calT = liveTex(256, 300, (g, w, h, m) => { g.fillStyle = '#fbfaf4'; g.fillRect(0, 0, w, h); g.fillStyle = '#c42b22'; g.fillRect(0, 0, w, 80); g.fillStyle = '#fff'; g.font = 'bold 40px Arial Black, Arial'; g.textAlign = 'center'; g.fillText(m, w / 2, 56); g.fillStyle = '#6a6a6a'; for (let r = 0; r < 5; r++) for (let c = 0; c < 7; c++) g.fillRect(14 + c * 34, 100 + r * 38, 26, 28); });
  calT.set('MAR 1996', 'MAR 1996'); const calM = plane(0.42, 0.5, toon({ map: calT }), -0.3, 1.75, -3.47, G);
  // CRT TV on a stand (front right), screen is live (static / the ad / a channel)
  const tvG = grp(G, 2.9, 0, -0.4, -Math.PI / 2); add(rbox(0.8, 0.5, 0.5, 0.03), col('#5a3a24'), 0, 0.25, 0, tvG); add(rbox(0.62, 0.48, 0.5, 0.05), col('#2b2f35'), 0, 0.74, 0, tvG); add(rbox(0.5, 0.08, 0.32, 0.02), col('#1d1f22'), 0, 0.55, 0.05, tvG);
  const jetSil = (g, x, y, k, c = '#6f7880') => { g.save(); g.translate(x, y); g.scale(k, k); g.fillStyle = c; g.beginPath(); g.moveTo(-70, 2); g.quadraticCurveTo(-30, -12, 10, -12); g.lineTo(34, -12); g.quadraticCurveTo(60, -6, 78, 4); g.quadraticCurveTo(40, 12, -10, 12); g.lineTo(-66, 8); g.closePath(); g.fill();
    g.beginPath(); g.moveTo(-64, 0); g.lineTo(-84, -30); g.lineTo(-70, -30); g.lineTo(-44, -6); g.closePath(); g.fill(); g.beginPath(); g.moveTo(-6, 4); g.lineTo(-40, 30); g.lineTo(-22, 30); g.lineTo(22, 6); g.closePath(); g.fill();
    g.fillStyle = '#2d4256'; g.beginPath(); g.ellipse(34, -11, 18, 7, 0, Math.PI, 0); g.fill(); g.restore(); };
  const adPic = (g, w, h, pts, kid) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#4f8fd8'); gr.addColorStop(1, '#cfe6f6'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = '#6f9a4a'; g.fillRect(0, h * 0.72, w, h * 0.28);
    g.fillStyle = '#a3472e'; g.fillRect(0, h * 0.34, w * 0.42, h * 0.4); g.fillStyle = '#d8cfc0'; g.fillRect(0, h * 0.3, w * 0.44, 8); g.fillStyle = '#3a4e60'; for (let r = 0; r < 2; r++) for (let c = 0; c < 4; c++) g.fillRect(8 + c * 32, h * 0.4 + r * 34, 18, 20);
    jetSil(g, w * 0.66, h * 0.62, 1.05); g.fillStyle = '#26292c'; g.fillRect(w * 0.6, h * 0.67, 5, 16); g.fillRect(w * 0.74, h * 0.67, 5, 16);
    g.fillStyle = '#1c120e'; g.fillRect(0, h - 44, w, 44); g.fillStyle = '#ffde3a'; g.font = 'bold 21px Arial Black, Arial'; g.textAlign = 'center'; g.fillText(pts + ' PEPSI POINTS', w / 2, kid ? h - 24 : h - 15); if (kid) { g.fillStyle = '#ffffff'; g.font = 'bold 15px Arial'; g.fillText('JUST KIDDING', w / 2, h - 7); } };
  const tv = liveTex(640, 480, (g, W, H, mode, k) => {
    if (mode === 'static') { const id = g.createImageData(W, H); if (!id || !id.data || typeof id.data.length !== 'number') return; for (let i = 0; i < id.data.length; i += 4) { const v = (Math.random() * 255) | 0; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); return; }
    g.save(); g.scale(2, 2); const w = 320, h = 240;
    if (mode === 'ad') adPic(g, w, h, '7,000,000', false);
    else if (mode === 'ad700') adPic(g, w, h, '700,000,000', false);
    else if (mode === 'kidding') adPic(g, w, h, '700,000,000', true);
    else if (mode === 'news') { g.fillStyle = '#1f3570'; g.fillRect(0, 0, w, h); g.fillStyle = '#2a4382'; for (let i = 0; i < 6; i++) g.fillRect(0, i * 40, w, 2); g.fillStyle = '#cfe6f6'; g.fillRect(16, 22, 138, 96); g.strokeStyle = '#f4f1e8'; g.lineWidth = 4; g.strokeRect(16, 22, 138, 96); jetSil(g, 86, 72, 0.72);
      g.fillStyle = '#3a3a3e'; g.beginPath(); g.moveTo(176, 200); g.quadraticCurveTo(180, 150, 236, 148); g.quadraticCurveTo(292, 150, 296, 200); g.fill(); g.fillStyle = '#f4f1e8'; g.beginPath(); g.moveTo(222, 150); g.lineTo(236, 176); g.lineTo(250, 150); g.fill(); g.fillStyle = '#c42b22'; g.fillRect(232, 156, 8, 30);
      g.fillStyle = '#e8c9a8'; g.beginPath(); g.ellipse(236, 104, 34, 40, 0, 0, 7); g.fill(); g.fillStyle = '#5a4030'; g.beginPath(); g.ellipse(236, 78, 36, 22, 0, Math.PI, 0); g.fill(); g.fillRect(200, 76, 8, 22); g.fillRect(264, 76, 8, 22);
      g.fillStyle = '#1c120e'; g.beginPath(); g.arc(224, 104, 3.5, 0, 7); g.arc(248, 104, 3.5, 0, 7); g.fill(); g.strokeStyle = '#1c120e'; g.lineWidth = 3; g.beginPath(); g.arc(236, 118, 9, 0.2, Math.PI - 0.2); g.stroke();
      g.fillStyle = '#c42b22'; g.fillRect(0, h - 50, w, 50); g.fillStyle = '#fff'; g.font = 'bold 19px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('MAN SUES PEPSI FOR JET', w / 2, h - 19); g.fillStyle = '#ffde3a'; g.fillRect(0, h - 56, 86, 16); g.fillStyle = '#1c120e'; g.font = 'bold 12px Arial'; g.fillText('NEWS', 43, h - 44); }
    else if (mode === 'off') { g.fillStyle = '#1a2024'; g.fillRect(0, 0, w, h); }
    else { g.fillStyle = '#2a3a52'; g.fillRect(0, 0, w, h); }
    g.restore();
  }); tv.set('off', 'off');
  const scr = R(new THREE.PlaneGeometry(0.46, 0.34), new THREE.MeshBasicMaterial({ map: tv }), -0.02, 0.76, 0.253, tvG); noInk(scr);
  // couch facing the TV, rug, coffee table
  const couch = grp(G, 0.5, 0, -0.4, Math.PI / 2); add(rbox(2.0, 0.42, 0.85, 0.08), col('#8a4a3a'), 0, 0.21, 0, couch); add(rbox(2.0, 0.5, 0.22, 0.08), col('#7a3e30'), 0, 0.62, -0.33, couch); for (const s of [-1, 1]) add(rbox(0.22, 0.6, 0.85, 0.08), col('#7a3e30'), s * 0.99, 0.3, 0, couch);
  plane(2.4, 1.8, col('#b9a47a'), 1.7, 0.006, -0.4, G, 0, -Math.PI / 2);
  add(rbox(0.5, 0.06, 0.9, 0.02), col('#7a5434'), 1.7, 0.42, -0.4, G); for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(box(0.04, 0.4, 0.04), col('#5a3a24'), 1.7 + sx * 0.2, 0.2, -0.4 + sz * 0.4, G);
  can3d(G, 1.65, 0.45, -0.3, 1, 0.3); can3d(G, 1.75, 0.45, -0.55, 1, 1.3);
  // climbing life: mountain poster, coiled rope, ice axe, bookcase
  poster(G, -1.4, 1.75, -3.47, 1.0, 0.75, 0, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#8fb6dc'); gr.addColorStop(1, '#e9f1f6'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = '#f4f6f8'; g.beginPath(); g.moveTo(10, h - 20); g.lineTo(w * 0.45, 40); g.lineTo(w - 10, h - 20); g.fill(); g.fillStyle = '#9aa6b2'; g.beginPath(); g.moveTo(w * 0.45, 40); g.lineTo(w * 0.62, h - 20); g.lineTo(w * 0.36, h - 20); g.fill(); g.fillStyle = '#2a3a4a'; g.font = 'bold 22px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('CLIMB HIGHER', w / 2, h - 4); });
  poster(G, -3.48, 1.7, -0.6, 0.8, 1.1, Math.PI / 2, (g, w, h) => { g.fillStyle = '#2a3a2a'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9c44a'; g.font = 'bold 30px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('BUSINESS', w / 2, 60); g.fillText('101', w / 2, 100); g.fillStyle = '#f4f1e8'; for (let i = 0; i < 6; i++) g.fillRect(30, 140 + i * 30, w - 60 - (i % 2) * 40, 10); });
  const rope = grp(G, -3.44, 1.3, 0.9, Math.PI / 2); for (let i = 0; i < 5; i++) R(new THREE.TorusGeometry(0.18 - i * 0.008, 0.018, 8, 24), col('#d9622b'), 0, -i * 0.02, 0.02 * i, rope, 0, 0, 0, false);
  bookcase(G, -3.2, -2.2, Math.PI / 2, 1.2, 1.8, '#5a3a24');
  wallClock(G, 0.2, 2.15, -3.47, 0, '#5a3a24');
  plane(7, 2.7, col('#7d9a8a'), 0, 1.35, 3, G, Math.PI); add(box(7, 0.12, 0.03), col('#e9e2cc'), 0, 0.06, 2.98, G); add(box(1.0, 2.1, 0.06), col('#5a3a24'), -1.8, 1.05, 2.96, G); add(box(1.12, 0.08, 0.08), col('#e9e2cc'), -1.8, 2.14, 2.95, G);
  for (let i = 0; i < 3; i++) add(rbox(0.5, 0.06, 0.12, 0.02), col(['#d9622b', '#2f5fa8', '#3d6b4a'][i]), 0.6 + i * 0.1, 1.5 - i * 0.02, 2.9, G); add(box(1.2, 0.04, 0.2), col('#5a3a24'), 0.7, 1.42, 2.88, G);
  lightSet(G, { key: ['#d6e2ee', 1.0, [6, 6, -8]], fill: ['#ffe2b8', 4, [0, 2.4, 0], 9] });
  Object.assign(G.userData, { look: { hemi: ['#e8ece6', '#5a5048', 1.05], fog: ['#3a3430', 10, 28], sat: 1.05, gain: '#ffffff' }, calc, form, tv, labels, env, checkM, formM, docM, fc });
  return finish(G, (st) => {
    calc.set(String(st.calc ?? '0'), String(st.calc ?? '0')); const it = st.item || '', pts = st.pts || '', hl = st.hl || 0; form.set(it + '|' + pts + '|' + hl, it, pts, hl);
    docM.visible = !!st.doc; if (st.doc) docT.set(st.doc, st.doc); fc.visible = !!st.chart; if (st.chart) fcT.set(st.chart + (st.chartN ?? 9), st.chart, st.chartN ?? 9); calT.set(st.cal || 'MAR 1996', st.cal || 'MAR 1996');
    const em = st.stamps ? envStamps : envTop0; if (envTop.material.map !== em) { envTop.material.map = em; envTop.material.needsUpdate = true; } tv.set(st.tv === 'static' ? 'static' + Math.floor(Math.random() * 4) : st.tv || 'off', st.tv || 'off');
    const nl = st.labels ?? 15; labels.children.forEach((m) => { m.visible = m.userData.i < nl; }); env.visible = st.env !== false; checkM.visible = st.check !== false; formM.visible = st.form !== false;
  });
}

// ====================================================================
// SET teen: the commercial's teenage bedroom (mirror, bed, posters, sunny suburb window)
// ====================================================================
export function teen() {
  const G = new THREE.Group(); G.name = 'teen';
  room(G, 6, 5.5, 2.6, col('#9cc3e0'), toon({ map: T().wood }), { front: 3, ceiling: col('#f4f1e8') });
  windowSky(G, -1.4, 1.55, -2.48, 1.6, 1.2, 0, '#8fc1ee', '#e8f3fb', 'yard');
  // standing mirror (a bright pane, not a real reflection)
  const mir = grp(G, 1.2, 0, -2.1, -0.35); add(rbox(0.8, 1.8, 0.06, 0.03), col('#b08458'), 0, 0.95, 0, mir); noInk(add(box(0.66, 1.62, 0.02), toon({ color: '#d8ecf6' }), 0, 0.95, 0.035, mir)); for (const s of [-1, 1]) R(box(0.05, 0.5, 0.05), col('#7a5434'), s * 0.3, 0.2, -0.15, mir, 0.5);
  noInk(R(new THREE.PlaneGeometry(0.12, 1.3), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, opacity: 0.5 }), -0.15, 1.0, 0.05, mir, 0, 0, 0.35, false));
  // bed, nightstand, closet, posters, clothes
  add(rbox(1.2, 0.45, 2.0, 0.08), col('#2f5fa8'), -1.9, 0.25, -1.0, G); add(rbox(1.2, 0.12, 2.0, 0.05), col('#e8e2d0'), -1.9, 0.52, -1.0, G); add(rbox(0.6, 0.16, 0.4, 0.06), col('#f4f1e8'), -1.9, 0.62, -1.8, G); add(rbox(1.25, 0.9, 0.08, 0.03), col('#7a5434'), -1.9, 0.55, -2.04, G);
  add(rbox(1.2, 2.1, 0.6, 0.03), col('#e9e2cc'), 2.3, 1.05, -2.1, G); add(box(0.02, 1.9, 0.01), col('#b9b0a0'), 2.3, 1.05, -1.79, G);
  poster(G, -0.1, 1.8, -2.47, 0.7, 0.9, 0, (g, w, h) => { g.fillStyle = '#1d1f22'; g.fillRect(0, 0, w, h); g.fillStyle = '#e0571f'; g.font = 'bold 54px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('SKATE', w / 2, 90); g.strokeStyle = '#f4f1e8'; g.lineWidth = 10; g.beginPath(); g.ellipse(w / 2, h * 0.62, 90, 26, -0.3, 0, 7); g.stroke(); });
  poster(G, -2.97, 1.7, -0.4, 0.8, 1.0, Math.PI / 2, (g, w, h) => { g.fillStyle = '#e9c44a'; g.fillRect(0, 0, w, h); g.fillStyle = '#1d1f22'; g.font = 'bold 46px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('MONSTER', w / 2, 80); g.fillText('TRUCKS', w / 2, 130); g.beginPath(); g.arc(w * 0.3, h * 0.75, 40, 0, 7); g.arc(w * 0.7, h * 0.75, 40, 0, 7); g.fill(); });
  plant(G, 0.4, -2.2, 0.8);
  plane(6, 2.6, col('#9cc3e0'), 0, 1.3, 3, G, Math.PI); add(box(6, 0.12, 0.03), col('#e9e2cc'), 0, 0.06, 2.98, G);
  add(box(1.0, 2.1, 0.06), col('#b08458'), 1.6, 1.05, 2.96, G); add(box(1.12, 0.08, 0.08), col('#e9e2cc'), 1.6, 2.14, 2.95, G); add(cyl(0.035, 0.035, 0.05, 10), col('#c9a85a'), 1.22, 1.0, 2.92, G).rotation.x = Math.PI / 2;
  poster(G, -0.6, 1.65, 2.97, 0.75, 1.0, Math.PI, (g, w, h) => { g.fillStyle = '#2f5fa8'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffde3a'; g.font = 'bold 40px Arial Black, Arial'; g.textAlign = 'center'; g.fillText('BMX', w / 2, 70); g.strokeStyle = '#f4f1e8'; g.lineWidth = 8; for (const x of [w * 0.3, w * 0.7]) { g.beginPath(); g.arc(x, h * 0.62, 34, 0, 7); g.stroke(); } g.beginPath(); g.moveTo(w * 0.3, h * 0.62); g.lineTo(w * 0.5, h * 0.45); g.lineTo(w * 0.7, h * 0.62); g.stroke(); });
  add(rbox(1.1, 0.75, 0.5, 0.03), col('#e9e2cc'), -2.0, 0.375, 2.7, G); add(rbox(0.36, 0.22, 0.24, 0.03), col('#2b2f33'), -2.1, 0.86, 2.7, G); for (const sx of [-0.1, 0.1]) add(cyl(0.06, 0.06, 0.02, 14), col('#5a5e64'), -2.1 + sx, 0.86, 2.57, G).rotation.x = Math.PI / 2;
  lightSet(G, { key: ['#fff4dc', 1.5, [-4, 7, 3]], fill: ['#fff1d8', 5, [0, 2.4, 0], 9] });
  Object.assign(G.userData, { look: { hemi: ['#f8f4ea', '#6a6a60', 1.2], fog: ['#c9d4de', 10, 28], sat: 1.15, gain: '#ffffff' } });
  return finish(G, null);
}

// ====================================================================
// SET hq: the cola war room (map table with blue cans vs red bottles, PEPSI STUFF banner, market-share chart)
// ====================================================================
const US = [[0.05, 0.12], [0.18, 0.08], [0.3, 0.12], [0.45, 0.1], [0.58, 0.12], [0.7, 0.16], [0.78, 0.1], [0.86, 0.06], [0.92, 0.12], [0.88, 0.22], [0.92, 0.3], [0.86, 0.42], [0.82, 0.58], [0.78, 0.72], [0.82, 0.9], [0.76, 0.92], [0.7, 0.78], [0.58, 0.76], [0.5, 0.86], [0.44, 0.94], [0.38, 0.8], [0.3, 0.72], [0.2, 0.7], [0.1, 0.56], [0.04, 0.4], [0.03, 0.24]];
const lerpN = (a, b, k) => a + (b - a) * k;
export function hq() {
  const G = new THREE.Group(); G.name = 'hq';
  room(G, 10, 8, 3.4, M.panel, toon({ map: T().carpet }), { front: 3, ceiling: col('#e9e2cc') });
  for (let i = 0; i < 3; i++) windowSky(G, -3 + i * 3, 1.8, -4.96, 2.2, 1.8, 0, '#9fc3e0', '#e8f0f4', 'garden');
  // map table: the battlefield
  const map = ctex(1024, 640, (g, w, h) => {
    g.fillStyle = '#7fa6c4'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9dcb4'; g.beginPath(); US.forEach(([x, y], i) => (i ? g.lineTo(x * w, y * h) : g.moveTo(x * w, y * h))); g.closePath(); g.fill(); g.strokeStyle = '#6a5a3a'; g.lineWidth = 5; g.stroke();
    g.strokeStyle = 'rgba(106,90,58,.35)'; g.lineWidth = 2; for (let x = 0.15; x < 0.9; x += 0.1) { g.beginPath(); g.moveTo(x * w, 0.08 * h); g.lineTo(x * w + 20, 0.9 * h); g.stroke(); }
    g.fillStyle = '#2a3a4a'; g.font = 'bold 30px Georgia'; g.fillText('COLA WAR · 1995', 30, h - 26);
  });
  const mapTop = toon({ map: map });
  add(rbox(4.6, 0.12, 2.8, 0.04), col('#4a2e1a'), 0, 0.84, -1.6, G); plane(4.4, 2.6, mapTop, 0, 0.905, -1.6, G, 0, -Math.PI / 2);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(box(0.12, 0.84, 0.12), col('#3a2414'), sx * 2.1, 0.42, -1.6 + sz * 1.2, G);
  // Pacific Northwest highlight + flag (shown in the test-market shot)
  const pnw = noInk(R(new THREE.CircleGeometry(0.26, 24), new THREE.MeshBasicMaterial({ color: '#ffde3a', transparent: true, opacity: 0.55, depthWrite: false }), -2.0, 0.912, -2.6, G, -Math.PI / 2, 0, 0, false)); nd(pnw);
  const pin = grp(G, -1.98, 0.905, -2.62); add(cyl(0.008, 0.008, 0.36, 6), col('#2b2f33'), 0, 0.18, 0, pin); R(new THREE.PlaneGeometry(0.3, 0.16), toon({ map: sign(3, 1.6, '#c42b22', '#fff', [{ t: 'TEST MARKET', size: 64, y: 0.4 }, { t: 'OCT 1995', size: 70, y: 0.75 }], false), side: THREE.DoubleSide }), 0.15, 0.3, 0, pin, 0, 0, 0, false);
  // armies: blue cans (right / east) vs more red bottles (left / west) - instanced
  const armies = grp(G, 0, 0.91, -1.6); armies.userData.dynamic = true;
  const canI = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.033, 0.033, 0.122, 14), [toon({ map: T().can }), col('#c9cdd2'), col('#c9cdd2')], 40), botI = new THREE.InstancedMesh(bottleGeo(), col('#7a1d18'), 60);
  const dm = new THREE.Object3D(); let ci = 0, bi = 0;
  for (let r = 0; r < 5; r++) for (let c = 0; c < 8; c++) { dm.position.set(0.5 + c * 0.16 + (r % 2) * 0.05, 0.061, -0.7 + r * 0.32); dm.rotation.y = rnd() * 6; dm.scale.setScalar(1.6); dm.updateMatrix(); canI.setMatrixAt(ci++, dm.matrix); }
  for (let r = 0; r < 6; r++) for (let c = 0; c < 10; c++) { dm.position.set(-1.9 + c * 0.15 + (r % 2) * 0.05, 0, -0.85 + r * 0.32); dm.rotation.y = 0; dm.scale.setScalar(1.25); dm.updateMatrix(); botI.setMatrixAt(bi++, dm.matrix); }
  canI.count = ci; botI.count = bi; canI.castShadow = botI.castShadow = true; armies.add(canI, botI);
  const botM = []; for (let i = 0; i < bi; i++) { const m = new THREE.Matrix4(); botI.getMatrixAt(i, m); botM.push(m); }
  const PNW = [-2.0, -1.0], hid = new THREE.Matrix4().makeScale(0, 0, 0); let pinNow = null;
  const setPin = (on) => { if (on === pinNow) return; pinNow = on; botM.forEach((m, i) => { const p = new THREE.Vector3().setFromMatrixPosition(m); botI.setMatrixAt(i, on && Math.hypot(p.x - PNW[0], p.z - PNW[1]) < 0.6 ? hid : m); }); botI.instanceMatrix.needsUpdate = true; };
  const pinAt = (x, z, label) => { const p = grp(G, x, 0.905, z); add(cyl(0.008, 0.008, 0.36, 6), col('#2b2f33'), 0, 0.18, 0, p); R(new THREE.PlaneGeometry(0.34, 0.11), toon({ map: sign(3.4, 1.1, '#1f3570', '#fff', [{ t: label, size: 72 }], false), side: THREE.DoubleSide }), 0.17, 0.31, 0, p, 0, 0, 0, false); return p; };
  const NY = [1.5, -2.38], FL = [1.28, -0.72], pinNY = pinAt(...NY, 'NEW YORK'), pinFL = pinAt(...FL, 'FLORIDA');
  const folder = grp(G, 0, 0, 0); add(box(0.2, 0.025, 0.14), col('#d9b26a'), 0, 0, 0, folder); add(box(0.08, 0.026, 0.02), col('#c9a15a'), -0.05, 0.001, -0.075, folder);
  const mics = grp(G, 0.85, 0, -2.95); for (let i = 0; i < 4; i++) { const x = (i - 1.5) * 0.09; R(cyl(0.006, 0.006, 0.94, 6), col('#2b2f33'), x, 0.47, 0, mics, (i - 1.5) * 0.04); add(new THREE.SphereGeometry(0.035, 10, 8), col(['#2b2f33', '#c42b22', '#1f4fa0', '#2b2f33'][i]), x + (i - 1.5) * 0.02, 0.96, 0.02, mics); }
  const pnwCans = grp(G, -2.0, 0.91, -2.6); for (let i = 0; i < 7; i++) can3d(pnwCans, Math.cos(i * 0.9) * (i ? 0.13 : 0), 0, Math.sin(i * 0.9) * (i ? 0.11 : 0), 1.6, i);
  // banner + chart
  const bannerT = sign(5, 1.2, '#1f4fa0', '#ffffff', [{ t: 'PEPSI STUFF', size: 120 }], false);
  const banner = grp(G, 0, 3.0, -4.84); const bm = R(new THREE.PlaneGeometry(4, 0.95), toon({ map: bannerT }), 0, -0.475, 0.02, banner, 0, 0, 0, false); add(cyl(0.03, 0.03, 4.2, 8), col('#b9a46a'), 0, 0, 0.05, banner).rotation.z = Math.PI / 2;
  const chart = grp(G, 3.6, 0, -4.2, -0.5); for (const s of [-1, 1]) R(box(0.05, 2.0, 0.05), col('#7a5434'), s * 0.55, 1.0, 0, chart, 0, 0, s * 0.06); add(box(1.3, 1.0, 0.03), col('#fbf8ee'), 0, 1.5, 0.05, chart);
  plane(1.2, 0.9, toon({ map: ctex(480, 360, (g, w, h) => { g.fillStyle = '#fbf8ee'; g.fillRect(0, 0, w, h); g.fillStyle = '#1c120e'; g.font = 'bold 34px Arial'; g.textAlign = 'center'; g.fillText('MARKET SHARE', w / 2, 44); g.fillStyle = '#b8231c'; g.fillRect(90, 100, 120, 200); g.fillStyle = '#1f4fa0'; g.fillRect(270, 170, 120, 130); g.fillStyle = '#1c120e'; g.fillRect(60, 300, 360, 4); g.font = 'bold 30px Arial'; g.fillText('THEM', 150, 340); g.fillText('US', 330, 340); }) }), 0, 1.5, 0.07, chart);
  for (const x of [-3.6, 3.6]) chair(G, x, 0.6, Math.PI, col('#2b2f35')); plant(G, -4.4, -4.2, 1.3);
  plane(10, 3.4, M.panel, 0, 1.7, 3, G, Math.PI);
  pendant(G, G, 0, 3.4, -1.6, 0.6, '#2b2f33', '#ffe2b0', 1.6);
  lightSet(G, { key: ['#fff3e0', 1.3, [2, 7, 6]], fill: ['#ffe7c2', 5, [0, 2.8, -1], 12] });
  Object.assign(G.userData, { look: { hemi: ['#f4ead8', '#4a3a2c', 1.05], fog: ['#3a2e24', 12, 30], sat: 1.05, gain: '#ffffff' }, banner, pin, pnw, pnwCans, folder, mics });
  return finish(G, (st) => { const u = st.banner ?? 1; bm.scale.y = Math.max(0.001, u); bm.position.y = -0.475 * u; banner.visible = u > 0.001; pin.visible = !!st.pin; pnw.visible = !!st.pin; pnwCans.visible = !!st.pin; setPin(!!st.pin);
    const cs = st.courts; pinNY.visible = pinFL.visible = cs != null; folder.visible = cs != null && cs >= 0; armies.visible = cs == null;
    if (cs != null && cs >= 0) { const k = (1 - Math.cos(cs * Math.PI)) / 2, a = cs % 1; folder.position.set(lerpN(NY[0], FL[0], k), 0.93 + Math.sin(a * Math.PI) * 0.35 * (cs > 0 && cs < 99 ? 1 : 0), lerpN(NY[1], FL[1], k)); folder.rotation.y = cs * 2; }
    mics.visible = !!st.mics; });
}

// ====================================================================
// SET market: supermarket soft-drink aisle (blue 12-packs with POINTS, red bottles, PEPSI STUFF end cap)
// ====================================================================
export function market() {
  const G = new THREE.Group(); G.name = 'market';
  room(G, 9, 12, 3.6, col('#e9ece6'), toon({ map: T().lino }), { front: 3, ceiling: col('#f2f4f0') });
  const shelf = (sx, fill) => { const o = Math.sign(sx); add(box(0.06, 2.05, 8), col('#c9cdd2'), sx + o * 0.33, 1.02, -3.5, G); add(box(0.72, 0.14, 8), col('#9aa0a6'), sx, 0.07, -3.5, G); add(box(0.74, 0.05, 8), col('#c9cdd2'), sx, 2.05, -3.5, G);
    for (const z of [-7.5, 0.5]) add(box(0.72, 2.05, 0.05), col('#c9cdd2'), sx, 1.02, z, G);
    for (let l = 0; l < 4; l++) { add(box(0.75, 0.04, 8), col('#9aa0a6'), sx - o * 0.02, 0.18 + l * 0.5, -3.5, G); add(box(0.04, 0.07, 8), col(l % 2 ? '#c42b22' : '#1f4fa0'), sx - o * 0.385, 0.2 + l * 0.5, -3.5, G); fill(sx - o * 0.12, 0.2 + l * 0.5, l); } };
  const packM = [toon({ map: T().pack }), toon({ map: T().pack }), col('#1f4fa0'), col('#1f4fa0'), toon({ map: T().pack }), toon({ map: T().pack })];
  shelf(1.6, (x, y) => { for (let i = 0; i < 18; i++) { const b = add(box(0.3, 0.22, 0.42), packM, x, y + 0.11, -7.2 + i * 0.43, G); b.rotation.y = -Math.PI / 2 + (rnd() - 0.5) * 0.06; } });
  shelf(-1.6, (x, y, l) => { for (let i = 0; i < 30; i++) (l % 2 ? bottle3d : pbottle3d)(G, x + (rnd() - 0.5) * 0.14, y, -7.25 + i * 0.26, 1.6); });
  plane(1.6, 0.4, toon({ map: sign(4, 1, '#1f3570', '#ffffff', [{ t: 'SOFT DRINKS · 7', size: 90 }], false), side: THREE.DoubleSide }), 0, 3.0, -1.0, G);
  // PEPSI STUFF end cap with a catalog stand
  const ec = grp(G, -3.2, 0, 1.5, 0.4); add(rbox(1.2, 0.9, 0.8, 0.03), col('#1f4fa0'), 0, 0.45, 0, ec); for (let i = 0; i < 6; i++) add(box(0.3, 0.22, 0.42), packM, -0.35 + (i % 3) * 0.35, 1.01 + Math.floor(i / 3) * 0.23, 0, ec).rotation.y = Math.PI / 2;
  R(new THREE.PlaneGeometry(1.1, 0.9), toon({ map: sign(4, 3.3, '#c42b22', '#ffffff', [{ t: 'PEPSI STUFF', size: 100, y: 0.3 }, { t: 'COLLECT POINTS', size: 60, y: 0.58 }, { t: 'GET STUFF', size: 60, y: 0.8 }], false), side: THREE.DoubleSide }), 0, 2.0, 0, ec, 0, 0, 0, false);
  plane(9, 3.6, col('#e9ece6'), 0, 1.8, 3, G, Math.PI);
  for (const z of [-6, -3, 0]) noInk(add(box(2.2, 0.05, 0.3), glow('#f4fbff'), 0, 3.57, z, G, false));
  lightSet(G, { key: ['#f2f8ff', 1.2, [2, 8, 5]], fill: ['#f4fbff', 8, [0, 3.2, -3], 14] });
  Object.assign(G.userData, { look: { hemi: ['#f2f6f8', '#6a7076', 1.2], fog: ['#c8d0d4', 12, 30], sat: 1.08, gain: '#f8fbff' } });
  return finish(G, null);
}

// ====================================================================
// The Harrier: a stylised AV-8B (nose toward +z). Parts: canopy (opens), 4 swivelling nozzles, gear.
// ~14 m long, 9 m span. Our own build from reference photos.
// ====================================================================
export function harrier() {
  const H = new THREE.Group(); H.name = 'harrier';
  const grey = col('#8d969e'), dark = col('#5f676f'), black = col('#26292c'), glass = toon({ color: '#2d4256', side: THREE.DoubleSide });
  const prof = [[0, -7.0], [0.32, -6.6], [0.5, -5.2], [0.72, -3.0], [0.86, -0.5], [0.9, 1.5], [0.82, 3.2], [0.66, 4.6], [0.42, 5.8], [0.16, 6.8], [0, 7.1]].map(([r, z]) => new THREE.Vector2(r, z));
  // the lathe runs along +y; turning it +90 deg about x points the nose to +z
  const fus = R(new THREE.LatheGeometry(prof, 24), grey, 0, 1.75, 0, H, Math.PI / 2, 0, 0); fus.scale.set(1.05, 1, 0.85);
  // spine and cockpit canopy
  add(rbox(0.7, 0.5, 6.5, 0.2), grey, 0, 2.45, -1.6, H);
  const canopy = grp(H, 0, 2.38, 3.6); const cg = R(new THREE.SphereGeometry(0.6, 20, 12, 0, Math.PI * 2, 0, Math.PI / 2), glass, 0, 0, 0, canopy); cg.scale.set(0.95, 0.9, 2.2);
  // intakes either side behind the cockpit
  for (const s of [-1, 1]) { add(rbox(0.55, 1.25, 2.5, 0.2), grey, s * 0.86, 1.85, 1.75, H); add(box(0.4, 1.0, 0.05), black, s * 0.9, 1.85, 3.0, H, false); }
  // wings: shoulder mounted, swept, drooping (anhedral)
  const wingShape = new THREE.Shape(); wingShape.moveTo(0, 2.0); wingShape.lineTo(4.6, -0.6); wingShape.lineTo(4.6, -1.4); wingShape.lineTo(0, -2.2); wingShape.closePath();
  const wingGeo = new THREE.ExtrudeGeometry(wingShape, { depth: 0.12, bevelEnabled: false }); wingGeo.rotateX(Math.PI / 2);
  const outr = []; for (const s of [-1, 1]) { const w = R(wingGeo, grey, 0, 2.45, -0.6, H, 0, 0, s * -0.21); w.scale.x = s; const ow = grp(H, s * 4.35, 0, -1.0); add(cyl(0.06, 0.06, 1.2, 8), dark, 0, 0.88, 0, ow); R(cyl(0.28, 0.28, 0.16, 16), black, 0, 0.28, 0, ow, 0, 0, Math.PI / 2); outr.push(ow); }
  // tail fin + tailplanes (anhedral)
  const fin = new THREE.Shape(); fin.moveTo(0, 0); fin.lineTo(1.9, 0); fin.lineTo(0.5, 1.6); fin.lineTo(-0.2, 1.6); fin.closePath(); const finG = new THREE.ExtrudeGeometry(fin, { depth: 0.1, bevelEnabled: false }); finG.rotateY(-Math.PI / 2); R(finG, grey, 0.05, 2.3, -7.0, H);
  const tp = new THREE.Shape(); tp.moveTo(0, 0.8); tp.lineTo(2.2, -0.2); tp.lineTo(2.2, -0.7); tp.lineTo(0, -0.8); tp.closePath(); const tpG = new THREE.ExtrudeGeometry(tp, { depth: 0.08, bevelEnabled: false }); tpG.rotateX(Math.PI / 2);
  for (const s of [-1, 1]) { const t = R(tpG, grey, 0, 2.0, -6.2, H, 0, 0, s * -0.26); t.scale.x = s; }
  // four swivelling nozzles
  const nozzles = []; for (const s of [-1, 1]) for (const z of [1.2, -0.9]) { const n = grp(H, s * 1.0, 1.35, z); const b = R(cyl(0.34, 0.3, 0.9, 16), black, 0, -0.35, 0, n); R(new THREE.TorusGeometry(0.31, 0.04, 6, 16), dark, 0, -0.8, 0, n, Math.PI / 2, 0, 0, false); nozzles.push(n); }
  // gear: nose and main (centreline)
  const gear = grp(H, 0, 0, 0); outr.forEach((o) => gear.attach(o)); for (const [z, r] of [[3.4, 0.3], [-1.6, 0.42]]) { add(cyl(0.08, 0.08, 1.0, 8), dark, 0, 0.8, z, gear); R(cyl(r, r, 0.3, 16), black, 0, r, z, gear, 0, 0, Math.PI / 2); }
  // markings: stencilled number and a plain star
  R(new THREE.PlaneGeometry(1.6, 0.5), toon({ map: sign(3.2, 1, '#8d969e', '#2b2f33', [{ t: 'MARINES', size: 120 }], false), transparent: true }), 0.8, 1.95, -3.0, H, 0, Math.PI / 2, 0, false);
  H.userData = { canopy, nozzles, gear };
  H.setPose = ({ nozzle = 90, canopyOpen = 0, gearDown = 1 } = {}) => { nozzles.forEach((n) => { n.rotation.x = (90 - nozzle) * Math.PI / 180; }); canopy.rotation.x = -canopyOpen * 0.9; canopy.position.y = 2.38 + canopyOpen * 0.1; gear.visible = gearDown > 0.5; };
  H.setPose({}); return H;
}

// ====================================================================
// SET school: 1990s high school front lawn - brick building, flagpole, bike rack, school bus, the Harrier, a film crew
// ====================================================================
export function school() {
  const G = new THREE.Group(); G.name = 'school';
  plane(400, 400, toon({ map: T().grass }), 0, 0, 0, G, 0, -Math.PI / 2);
  add(box(40, 0.04, 9), toon({ map: T().pave }), 0, 0.02, -7.5, G); add(box(3.2, 0.04, 20), toon({ map: T().pave }), -6, 0.021, 2, G);
  plane(60, 14, toon({ map: T().asphalt }), 0, 0.005, 20, G, 0, -Math.PI / 2);
  // building
  const B = grp(G, 0, 0, -14);
  add(box(34, 8.4, 6), toon({ map: T().brickRed }), 0, 4.2, -3, B); add(box(34.4, 0.5, 6.4), col('#d8cfc0'), 0, 8.5, -3, B);
  for (let fl = 0; fl < 2; fl++) for (let i = -7; i <= 7; i++) { if (Math.abs(i) < 2 && fl === 0) continue; noInk(add(box(1.4, 1.6, 0.06), col('#3a4e60'), i * 2.2, 2.2 + fl * 3.6, 0.02, B)); add(box(1.6, 0.12, 0.2), col('#e9e2cc'), i * 2.2, 1.35 + fl * 3.6, 0.1, B); }
  add(box(7, 1.0, 1.2), col('#d8cfc0'), 0, 5.3, 0.6, B); for (const x of [-3, -1, 1, 3]) add(cyl(0.22, 0.25, 4.8, 14), col('#ece6d6'), x, 2.4, 0.8, B);
  noInk(add(box(2.6, 2.6, 0.06), col('#2c3a48'), 0, 1.3, 0.02, B)); for (let i = 0; i < 4; i++) add(box(7 - i * 0.6, 0.15, 0.4), col('#c9c4b8'), 0, 0.075 + i * 0.15, 1.8 - i * 0.4, B);
  plane(6.2, 0.8, toon({ map: sign(6.2, 0.8, '#d8cfc0', '#2a3a5a', [{ t: 'WESTVIEW HIGH SCHOOL', size: 84 }], false) }), 0, 5.3, 1.22, B);
  const fl = flag(G, -9, -9.5, 9);
  // bike rack (the jet lands next to it), benches, trees
  const rack = grp(G, 5.4, 0, -6.0); for (let i = 0; i < 7; i++) { const lp = R(new THREE.TorusGeometry(0.35, 0.025, 6, 16, Math.PI), col('#9aa0a6'), i * 0.45, 0.02, 0, rack, 0, Math.PI / 2, 0); } add(box(2.9, 0.04, 0.04), col('#9aa0a6'), 1.35, 0.02, 0, rack);
  for (let i = 0; i < 3; i++) { const bk = grp(rack, 0.4 + i * 0.9, 0, 0.1, 0); for (const z of [-0.5, 0.5]) R(new THREE.TorusGeometry(0.3, 0.025, 6, 18), col('#1d1f22'), 0, 0.32, z, bk, 0, Math.PI / 2, 0, false); add(box(0.04, 0.04, 0.9), col(['#c42b22', '#2f5fa8', '#e0b020'][i]), 0, 0.55, 0, bk); }
  for (const [x, z] of [[-14, -8], [14, -8], [-18, 4], [18, 6]]) { add(cyl(0.18, 0.24, 3, 10), col('#4a3220'), x, 1.5, z, G); for (let i = 0; i < 4; i++) add(new THREE.IcosahedronGeometry(1.7 - i * 0.2, 1), col(i % 2 ? '#3f6a3c' : '#4f7a46'), x + (rnd() - 0.5), 3.4 + i * 0.7, z + (rnd() - 0.5), G); }
  // yellow school bus parked on the road
  const bus = grp(G, -12, 0, 18, Math.PI / 2); add(rbox(2.4, 2.4, 10, 0.18), col('#f2b51b'), 0, 1.6, 0, bus); add(rbox(2.3, 1.0, 1.4, 0.12), col('#f2b51b'), 0, 0.95, 5.5, bus); noInk(add(box(2.42, 0.7, 9.4, 0.1), col('#2c3a48'), 0, 2.2, -0.2, bus)); add(box(2.44, 0.12, 9.9), col('#1d1f22'), 0, 1.4, 0, bus);
  for (const [x, z] of [[-1.1, 4], [1.1, 4], [-1.1, -3.4], [1.1, -3.4]]) R(cyl(0.5, 0.5, 0.3, 16), col('#1d1f22'), x, 0.5, z, bus, 0, 0, Math.PI / 2);
  plane(4, 0.5, toon({ map: sign(4, 0.5, '#f2b51b', '#1d1f22', [{ t: 'SCHOOL BUS', size: 100 }], false) }), -1.23, 2.75, 0, bus, -Math.PI / 2);
  // the Harrier
  const jet = harrier(); G.add(jet); jet.position.set(10, 0, -1.5); jet.rotation.y = -Math.PI / 2 + 0.4; jet.userData.dynamic = true;
  // ladder at the cockpit (shown after landing)
  const ladder = grp(jet, 1.45, 0, 3.6); for (const s of [-1, 1]) R(box(0.05, 2.5, 0.05), col('#c9cdd2'), s * 0.2, 1.2, 0, ladder, 0, 0, s * 0.02); for (let i = 0; i < 6; i++) add(box(0.4, 0.04, 0.05), col('#c9cdd2'), 0, 0.3 + i * 0.38, 0, ladder); ladder.rotation.z = 0.33;
  // papers blown by the jet wash
  const papers = grp(G, 0, 0, 0); papers.userData.dynamic = true; for (let i = 0; i < 14; i++) { const p = R(new THREE.PlaneGeometry(0.22, 0.28), toon({ color: '#f7f3e6', side: THREE.DoubleSide }), 0, 0, 0, papers, 0, 0, 0, false); p.userData.seed = [rnd(), rnd(), rnd()]; }
  // film crew (for the 'making the commercial' shot)
  const crew = grp(G, -4, 0, 6, Math.PI * 0.9); for (const a of [0, 2.1, 4.2]) R(cyl(0.02, 0.02, 1.5, 6), col('#2b2f33'), Math.sin(a) * 0.3, 0.7, Math.cos(a) * 0.3, crew, Math.cos(a) * 0.4, 0, -Math.sin(a) * 0.4);
  add(rbox(0.5, 0.4, 0.7, 0.05), col('#1d1f22'), 0, 1.6, 0, crew); R(cyl(0.12, 0.14, 0.35, 16), col('#1d1f22'), 0, 1.62, 0.5, crew, Math.PI / 2); R(cyl(0.22, 0.22, 0.06, 16), col('#1d1f22'), 0, 1.95, -0.05, crew, 0, 0, Math.PI / 2); R(cyl(0.22, 0.22, 0.06, 16), col('#1d1f22'), 0, 1.95, -0.4, crew, 0, 0, Math.PI / 2);
  const chairD = grp(crew, 1.2, 0, 0.6); for (const s of [-1, 1]) for (const zz of [-1, 1]) add(box(0.04, 0.9, 0.04), col('#7a5434'), s * 0.22, 0.45, zz * 0.2, chairD); add(box(0.5, 0.04, 0.42), col('#1d1f22'), 0, 0.5, 0, chairD); add(box(0.5, 0.3, 0.03), col('#1d1f22'), 0, 0.85, -0.2, chairD);
  const light = grp(crew, -1.4, 0, 0.4); add(cyl(0.03, 0.03, 2.2, 6), col('#2b2f33'), 0, 1.1, 0, light); add(rbox(0.5, 0.4, 0.3, 0.04), col('#2b2f33'), 0, 2.3, 0, light); noInk(add(box(0.42, 0.32, 0.02), glow('#fff6e0'), 0, 2.3, 0.16, light, false));
  // sky light
  const sun = new THREE.DirectionalLight('#fff1d6', 2.0); sun.position.set(-20, 30, 18); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 120 }); sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.03; G.add(sun);
  anim(G, (f) => fl.userData.wave(f));
  Object.assign(G.userData, { look: { hemi: ['#f6efe0', '#6a7a5a', 1.15], fog: ['#cfe0ea', 40, 160], sky: true, skyCols: [[0.86, 0.92, 0.96], [0.3, 0.52, 0.86]], noDust: true, sat: 1.15, gain: '#ffffff' }, jet, crew, papers, ladder });
  return finish(G, (st, f) => {
    const J = st.jet || { x: 10, y: 0, z: -1.5, yaw: -50 }; jet.visible = !!st.jet; jet.position.set(J.x ?? 10, J.y ?? 0, J.z ?? -1.5); jet.rotation.set((J.pitch || 0) * Math.PI / 180, (J.yaw ?? -50) * Math.PI / 180, (J.roll || 0) * Math.PI / 180);
    jet.setPose({ nozzle: J.nozzle ?? 90, canopyOpen: J.canopy || 0, gearDown: J.gear ?? 1 }); ladder.visible = !!J.ladder;
    crew.visible = !!st.crew;
    const pw = st.papers || 0; papers.visible = pw > 0; papers.children.forEach((p, i) => { const [a, b, c] = p.userData.seed, k = pw; p.position.set(2 + a * 3 + k * (2 + b * 5), 0.5 + k * (1 + c * 3) + Math.sin(f * 0.2 + i) * 0.2, -3 + b * 2 - k * c * 3); p.rotation.set(f * 0.1 * (a + 0.5), f * 0.13 * (b + 0.5), f * 0.08); });
  });
}

// ====================================================================
// SET pentagon: an aerial view of a five-sided office ring (at 1:10 scale) with lawns, roads and parking lots
// ====================================================================
export function pentagon() {
  const G = new THREE.Group(); G.name = 'pentagon';
  plane(600, 600, toon({ map: T().grass }), 0, 0, 0, G, 0, -Math.PI / 2);
  const ring = (rOut, rIn, h, mat, y = 0) => { const s = new THREE.Shape(), hole = new THREE.Path(); for (let i = 0; i < 5; i++) { const a = i * Math.PI * 2 / 5 - Math.PI / 2; (i ? s.lineTo.bind(s) : s.moveTo.bind(s))(Math.cos(a) * rOut, Math.sin(a) * rOut); (i ? hole.lineTo.bind(hole) : hole.moveTo.bind(hole))(Math.cos(a) * rIn, Math.sin(a) * rIn); } s.closePath(); hole.closePath(); s.holes.push(hole); const g = new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false }); g.rotateX(-Math.PI / 2); return add(g, mat, 0, y, 0, G); };
  ring(30, 27, 2.4, col('#d6d0c2')); ring(29.6, 27.4, 0.05, col('#8a8a86'), 2.4);
  for (const [o, i] of [[25.5, 22.5], [21, 18], [16.5, 13.5]]) { ring(o, i, 2.4, col('#cfc9bb')); ring(o - 0.3, i + 0.3, 0.05, col('#8a8a86'), 2.4); }
  ring(13.5, 6, 0.05, toon({ map: T().grass }), 0.02);
  const pl = (x, z, w, d, ry) => { const p = add(box(w, 0.02, d), toon({ map: T().asphalt }), x, 0.01, z, G); p.rotation.y = ry; for (let i = 0; i < 6; i++) { const c = add(box(0.5, 0.25, 1), col(['#c42b22', '#f4f1e8', '#2f5fa8', '#2b2f35'][i % 4]), x + (i - 3) * 1.2, 0.13, z, G); c.rotation.y = ry; } };
  pl(-40, 20, 24, 14, 0.3); pl(38, 26, 26, 12, -0.4); pl(0, -45, 30, 12, 0);
  for (const [x, z] of [[-50, -20], [50, -15], [-30, 45], [20, 50]]) for (let i = 0; i < 4; i++) add(new THREE.IcosahedronGeometry(2.2, 1), col('#3f6a3c'), x + i * 4, 2, z + (i % 2) * 3, G);
  const sun = new THREE.DirectionalLight('#fff1d6', 1.8); sun.position.set(-40, 60, 30); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -60, right: 60, top: 60, bottom: -60, near: 1, far: 200 }); G.add(sun);
  Object.assign(G.userData, { look: { hemi: ['#f2ede0', '#6a7a5a', 1.1], fog: ['#cfdbe4', 90, 260], sky: true, skyCols: [[0.86, 0.92, 0.96], [0.3, 0.52, 0.86]], noDust: true, sat: 1.0, gain: '#ffffff' } });
  return finish(G, null);
}

export const SETS2 = ['po_ext', 'po', 'flat', 'teen', 'hq', 'market', 'school', 'pentagon'];
export const BUILDERS = { po_ext, po, flat, teen, hq, market, school, pentagon };
