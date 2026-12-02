import * as THREE from './lib/three.module.js';
import * as P from './paint.js';
import * as C from './cast.js';
import * as S from './sets.js';
import { buildShots } from './shots.js';
import { applyCoverage, variantCam } from './coverage.js';
import * as D from './dress.js';

const W = 1920, H = 1080;
const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace; renderer.toneMapping = THREE.NoToneMapping;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(36, W / H, 0.05, 800);

// ---------- sets ----------
const SETS = { warehouse: S.warehouse(), workshop: S.workshop(), geneva: S.geneva(), kitchen: S.kitchen(), court: S.court(), store: S.store(), firestation: S.firestation() };
D.dressAll(SETS);
for (const k in SETS) { SETS[k].visible = false; scene.add(SETS[k]); }
const hemi = new THREE.HemisphereLight('#ffffff', '#444444', 1); scene.add(hemi);
scene.fog = new THREE.Fog('#c9b9a6', 22, 70);
const sky = S.add(new THREE.SphereGeometry(400, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false,
  vertexShader: `varying vec3 vP; void main(){ vP=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `varying vec3 vP; void main(){ vec3 a=vec3(.98,.72,.45), b=vec3(.36,.52,.82); gl_FragColor=vec4(pow(mix(a,b,smoothstep(-.02,.35,vP.y)),vec3(2.2)),1.); }` }), 0, 0, 0, scene, false);
sky.userData.sky = true; sky.renderOrder = -1;
// dust motes (visible in every set, subtle)
const dustGeo = new THREE.BufferGeometry(); const dp = []; for (let i = 0; i < 700; i++) dp.push((S.rnd() - 0.5) * 14, S.rnd() * 5, 3 - S.rnd() * 14); dustGeo.setAttribute('position', new THREE.Float32BufferAttribute(dp, 3));
const dust = new THREE.Points(dustGeo, new THREE.PointsMaterial({ color: '#fff1cf', size: 0.03, transparent: true, opacity: 0.55, depthWrite: false })); dust.userData.ndSkip = true; scene.add(dust);

// ---------- ink normal-depth ----------
const ndMat = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vec4 p = vec4(position,1.); vec3 nn = normal;
    #ifdef USE_INSTANCING
      p = instanceMatrix * p; nn = mat3(instanceMatrix) * nn;
    #endif
    vN = normalize(normalMatrix*nn); vec4 mv = modelViewMatrix*p; vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying vec3 vN; varying float vD; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n*.5+.5, vD); }`, side: THREE.DoubleSide });
const cardNd = (map) => new THREE.ShaderMaterial({ uniforms: { map: { value: map } },
  vertexShader: `varying vec2 vUv; varying float vD; void main(){ vUv=uv; vec4 mv = modelViewMatrix*vec4(position,1.); vD=-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying float vD; void main(){ if(texture2D(map,vUv).a<.5) discard; gl_FragColor=vec4(0.,0.,0.,vD); }`, side: THREE.DoubleSide });
const solid = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); solid.needsUpdate = true; const noInkNd = cardNd(solid);

// ---------- character cards ----------
// card canvas: design space 900x1300 (person drawn at +150,+300 so raised arms and props never clip)
const CW = 1350, CH = 1950, CM = 1.85, PADX = 150, PADY = 300;
const cardGeo = new THREE.PlaneGeometry(CM * 0.9, CM * 1.3); cardGeo.translate(0, CM * 0.63, 0);
const blobTex = P.tex(P.radial('20,14,30', 0.55));
class Card {
  constructor() {
    this.c = document.createElement('canvas'); this.c.width = CW; this.c.height = CH; this.g = this.c.getContext('2d');
    this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 8;
    this.mat = new THREE.MeshBasicMaterial({ map: this.t, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide, fog: false });
    this.mesh = new THREE.Mesh(cardGeo, this.mat); this.mesh.userData.nd = cardNd(this.t); this.mesh.castShadow = true;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.t, alphaTest: 0.5 });
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false }));
    this.blob.rotation.x = -Math.PI / 2; this.blob.userData.ndSkip = true; scene.add(this.mesh, this.blob); this.key = '';
  }
  draw(key, a) { if (key === this.key) return; this.key = key; const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, CW, CH); g.setTransform(1.5, 0, 0, 1.5, PADX * 1.5, PADY * 1.5); if (a.kind === 'hen') C.hen(g, a.o); else C.person(g, a.o); this.t.needsUpdate = true; }
}
const cards = [];
const keyOf = (a) => (a.kind || 'p') + JSON.stringify(a.o, (k, v) => (typeof v === 'function' ? (v.id || v.name || String(v).length) : typeof v === 'number' ? Math.round(v * 50) / 50 : v));

// ---------- acting layer: idle sway, talking gestures, listeners turn to the speaker ----------
const isTalk = (a) => a.kind !== 'hen' && (a.o.talk || 0) > 0;
function act(a, i, f, all, talkK) {
  if (a.kind === 'hen') return a;
  const o = { ...a.o }, kT = talkK ? talkK[i] : (isTalk(a) ? 1 : 0), talking = kT > 0, ph = i * 2.1;
  const baseTilt = o.headTilt || (o.expr === 'doubt' ? 6 : 0);
  let tilt = baseTilt + Math.sin(f * 0.045 + ph) * 2.2, bob = 0;
  const arms = { L: [...((o.arms && o.arms.L) || [8, 6])], R: [...((o.arms && o.arms.R) || [8, 6])] };
  arms.L[0] += Math.sin(f * 0.05 + ph) * 3; arms.L[1] += Math.sin(f * 0.07 + ph) * 4;
  arms.R[0] += Math.sin(f * 0.055 + ph + 1) * 3; arms.R[1] += Math.sin(f * 0.075 + ph) * 4;
  if (talking) {
    tilt += Math.sin(f * 0.21 + ph) * 3.5 * kT; bob = Math.abs(Math.sin(f * 0.21 + ph)) * 0.012 * kT;
    const beat = Math.max(0, Math.sin(f * 0.11 + ph)) * kT;
    const k = Math.max(0, Math.min(1, (125 - arms.R[0]) / 30)); arms.R[0] += beat * 22 * k; arms.R[1] += beat * 30 * k + Math.sin(f * 0.16 + ph) * 10 * (1 - k) * kT;
    if (!o.propL) { const kl = Math.max(0, Math.min(1, (75 - arms.L[0]) / 30)); arms.L[0] += Math.max(0, Math.sin(f * 0.09 + ph + 2)) * 12 * kl * kT; arms.L[1] += Math.max(0, Math.sin(f * 0.13 + ph)) * 20 * kl * kT; }
  } else {
    let sp = -1, ks = 0; all.forEach((b, j) => { const kb = talkK ? talkK[j] : (isTalk(b) ? 1 : 0); if (b !== a && kb > ks) { ks = kb; sp = j; } });
    if (sp >= 0) {
      const b = all[sp], v = new THREE.Vector3(b.x - a.x, 0, b.z - a.z).applyQuaternion(camera.quaternion.clone().invert()), sg = Math.sign(v.x || 1);
      o.look = (o.look || 0) + (sg * 0.75 - (o.look || 0)) * ks; tilt += (Math.sin(f * 0.09 + ph) * 2.5 - sg * 3) * ks;
    }
  }
  o.headTilt = tilt; o.arms = arms;
  return { ...a, o, bob: bob + (a.bob || 0) };
}

// ---------- post (ink + grade + lens + dissolve), adapted from the MIT kit ----------
const rtColor = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType });
const rtNd = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const rtInk = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
const rtA = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType }), rtB = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsGeo = new THREE.PlaneGeometry(2, 2);
const fs = (mat) => { const s = new THREE.Scene(); s.add(new THREE.Mesh(fsGeo, mat)); return s; };
const VS = `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`;
const inkU = { col: { value: rtColor.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, px: { value: 2.2 }, sat: { value: 1.1 }, vig: { value: 0.25 }, gain: { value: new THREE.Color('#ffffff') }, fade: { value: 0 } };
const inkScene = fs(new THREE.ShaderMaterial({ uniforms: inkU, vertexShader: VS, fragmentShader: `uniform sampler2D col, nd; uniform vec2 res; uniform float px, sat, vig, fade; uniform vec3 gain; varying vec2 vUv;
  float edgeAt(vec2 uv, float r){ vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01) return 0.; float d = c.a; vec3 n = c.rgb*2.-1.; float e = 0.; float rr = r*clamp(7./d,.6,1.3);
    for (int i=0;i<16;i++){ float a = float(i)*.785398 + (i>7?.39:0.); float k = i>7?.5:1.; vec2 o = vec2(cos(a),sin(a))*rr*k/res; vec4 s = texture2D(nd, uv+o); float ds = s.a; bool card = dot(s.rgb,s.rgb) < .01;
      if (card && ds > 0.) continue; if (card) ds = 1e4; vec3 ns = s.rgb*2.-1.;
      e = max(e, smoothstep(.006,.02,(ds-d)/d)); if (!card && abs(ds-d)/d < .06) e = max(e, smoothstep(.88,.72,dot(n,ns))*.9); }
    return e*(1.-smoothstep(60.,200.,d)*.8); }
  void main(){ vec3 c = texture2D(col, vUv).rgb; float e = edgeAt(vUv, px); c = mix(c, vec3(.014,.01,.012), e);
    float l = dot(c, vec3(.299,.587,.114)); c = mix(vec3(l), c, sat); c *= gain; vec2 q = vUv-.5; c *= 1. - vig*dot(q,q)*2.4; c *= 1. - fade; gl_FragColor = vec4(c,1.); }` }));
const dofU = { src: { value: rtInk.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, focus: { value: 5 }, cinf: { value: 0 } };
const dofScene = fs(new THREE.ShaderMaterial({ uniforms: dofU, vertexShader: VS, fragmentShader: `uniform sampler2D src, nd; uniform vec2 res; uniform float focus, cinf; varying vec2 vUv;
  float coc(vec2 uv){ float d = texture2D(nd, uv).a; if (d <= 0.) d = 2000.; float k = 1.-focus/d; return k>0. ? cinf*k : min(-k*cinf, cinf*1.4); }
  void main(){ float c0 = coc(vUv); if (cinf < .5 || c0 < .6) { gl_FragColor = vec4(texture2D(src, vUv).rgb,1.); return; }
    vec3 acc = vec3(0.); float ws = 0.; for (int i=0;i<48;i++){ float fi=float(i); float r = sqrt((fi+.5)/48.); float a = fi*2.39996; vec2 o = vec2(cos(a),sin(a))*r*c0/res; float cs = coc(vUv+o); float w = smoothstep(r*c0-1.5, r*c0+.5, cs+.5); acc += texture2D(src, vUv+o).rgb*w; ws += w; }
    gl_FragColor = vec4(acc/max(ws,1e-3),1.); }` }));
const mixU = { a: { value: rtA.texture }, b: { value: rtB.texture }, k: { value: 0 } };
const mixScene = fs(new THREE.ShaderMaterial({ uniforms: mixU, vertexShader: VS, fragmentShader: `uniform sampler2D a, b; uniform float k; varying vec2 vUv; void main(){ gl_FragColor = linearToOutputTexel(vec4(mix(texture2D(a,vUv).rgb, texture2D(b,vUv).rgb, k),1.)); }` }));
mixScene.children[0].material.toneMapped = false;

const swapForNd = (on) => scene.traverse((o) => {
  if (!o.isMesh && !o.isPoints && !o.isLine) return;
  if (on) { o.userData.mat0 = o.material; if (o.userData.ndSkip || o.userData.sky || o.isPoints || o.isLine) { o.userData.vis0 = o.visible; o.visible = false; return; } o.material = o.userData.nd || (o.userData.noInk ? noInkNd : ndMat); }
  else { o.material = o.userData.mat0; if (o.userData.vis0 !== undefined) { o.visible = o.userData.vis0; delete o.userData.vis0; } }
});

// ---------- render one shot state into a target ----------
// focus on whoever the shot is about: the speaker if one is on screen, else the nearest visible character,
// else the camera's look target (inserts). Authored focus distances went stale once coverage moved the camera.
function autoFocus(st, acts) {
  const inv = camera.matrixWorldInverse, vis = [];
  for (const a of acts || []) { if (a.kind === 'hen') continue; const h = new THREE.Vector3(a.x, (a.y || 0) + (a.bob || 0) + 1.45 * (a.s || 1), a.z), p = h.clone().project(camera); if (Math.abs(p.x) < 0.9 && Math.abs(p.y) < 0.98 && p.z < 1) vis.push({ d: -h.applyMatrix4(inv).z, talk: (a.o.talk || 0) > 0 }); }
  const sp = vis.find((v) => v.talk); if (sp) return Math.max(0.3, sp.d);
  if (vis.length) return Math.max(0.3, Math.min(...vis.map((v) => v.d)));
  return Math.max(0.3, -new THREE.Vector3(...st.cam.look).applyMatrix4(inv).z);
}
function renderState(st, f, target) {
  for (const k in SETS) SETS[k].visible = k === st.set && !st.matte; // matte: characters only, on a flat colour (thumbnail cut-outs)
  const set = SETS[st.set], L = set.userData.look;
  hemi.color.set(L.hemi[0]); hemi.groundColor.set(L.hemi[1]); hemi.intensity = L.hemi[2];
  scene.fog.color.set(L.fog[0]); scene.fog.near = L.fog[1]; scene.fog.far = L.fog[2]; sky.visible = !!L.sky && !st.matte; dust.visible = !st.matte;
  if (set.update) set.update(st.state || {}, f);
  const c = st.cam; camera.position.set(...c.pos); if (st.shake) { const d = Math.hypot(c.pos[0] - c.look[0], c.pos[1] - c.look[1], c.pos[2] - c.look[2]), amp = st.shake * Math.min(0.05, 0.012 * d); camera.position.add(new THREE.Vector3(Math.sin(f * 1.3) * amp, Math.sin(f * 1.7 + 1) * amp * 0.8, 0)); } camera.up.set(0, 1, 0); camera.lookAt(...c.look); camera.rotateZ((c.roll || 0) * Math.PI / 180);
  camera.fov = c.fov || 36; camera.updateProjectionMatrix(); camera.updateMatrixWorld(); D.faceCamera(set, camera);
  sky.position.copy(camera.position); dust.position.set(c.look[0], -((f * 0.004) % 1) * 0.5, c.look[2]); dust.rotation.y = f * 0.0008;
  cards.forEach((cd) => { cd.mesh.visible = cd.blob.visible = false; });
  const acts = (st.actors || []).map((a, i) => act(a, i, f, st.actors, st.talkK));
  acts.forEach((a, i) => {
    const cd = cards[i] || (cards[i] = new Card());
    cd.draw(keyOf(a), a); cd.mesh.visible = true; const s = a.s || 1; cd.mesh.scale.set(s * (a.flip ? -1 : 1), s * (1 + 0.009 * Math.sin(f * 0.085 + i * 1.7)), s); // idle breathing
    cd.mesh.position.set(a.x, (a.y || 0) + (a.bob || 0), a.z); cd.mesh.rotation.set(0, Math.atan2(camera.position.x - a.x, camera.position.z - a.z), 0);
    cd.blob.visible = !a.y && !st.matte; cd.blob.position.set(a.x, 0.015, a.z); cd.blob.scale.set(0.9 * s, 0.5 * s, 1);
  });
  renderer.setRenderTarget(rtColor); renderer.setClearColor(st.matte ? st.matte : 0x000000, 1); renderer.clear(); renderer.render(scene, camera);
  const fog = scene.fog; scene.fog = null; renderer.shadowMap.autoUpdate = false;
  swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
  scene.fog = fog; renderer.shadowMap.autoUpdate = true;
  inkU.sat.value = L.sat; inkU.gain.value.set(st.gain || L.gain); inkU.fade.value = st.fade || 0;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  dofU.focus.value = st.dof?.lock ? st.dof.focus : autoFocus(st, acts); dofU.cinf.value = st.dof?.cinf ?? 0;
  renderer.setRenderTarget(target); renderer.render(dofScene, fsCam);
}

// ---------- on-screen captions: big numbers / labels that pop in, hold, fade ----------
const capC = document.createElement('canvas'); capC.width = W; capC.height = H; const capG = capC.getContext('2d');
const capT = new THREE.CanvasTexture(capC); capT.colorSpace = THREE.SRGBColorSpace;
const capScene = fs(new THREE.MeshBasicMaterial({ map: capT, transparent: true, depthTest: false, toneMapped: false })); let capKey = '';
function drawCaption(c) {
  const key = c ? JSON.stringify(c) : ''; if (key === capKey) return; capKey = key; capG.clearRect(0, 0, W, H); if (c) {
  const k = c.k ?? 1, pop = k < 0.12 ? 0.6 + 0.4 * Math.sin(k / 0.12 * Math.PI / 2) * 1.12 : k > 0.88 ? 1 : 1, alpha = Math.min(1, k / 0.06, (1 - k) / 0.1);
  const y = c.top ? 170 : H - 200; capG.save(); capG.globalAlpha = Math.max(0, alpha); capG.translate(W / 2, y); capG.scale(pop, pop); capG.rotate(c.tilt ?? -0.025);
  capG.font = `900 ${c.size || 120}px Arial Black, Arial`; capG.textAlign = 'center'; capG.textBaseline = 'middle'; const tw = capG.measureText(c.text).width;
  capG.fillStyle = c.bg || '#ffde3a'; capG.strokeStyle = '#1c120e'; capG.lineWidth = 12; const bh = (c.size || 120) * 1.25; capG.beginPath(); capG.roundRect(-tw / 2 - 40, -bh / 2, tw + 80, bh, 22); capG.fill(); capG.stroke();
  capG.fillStyle = c.col || '#1c120e'; capG.fillText(c.text, 0, 6);
  if (c.sub) { capG.font = '900 46px Arial Black, Arial'; const sw = capG.measureText(c.sub).width; capG.fillStyle = '#1c120e'; capG.beginPath(); capG.roundRect(-sw / 2 - 24, bh / 2 + 8, sw + 48, 66, 14); capG.fill(); capG.fillStyle = '#ffffff'; capG.fillText(c.sub, 0, bh / 2 + 44); }
  capG.restore(); }
  capT.needsUpdate = true;
}

// ---------- timeline ----------
let SHOTS = [], BUILD = {}, COVER = {};
const XF = 8; // dissolve frames between shots
async function loadTimeline() {
  const tl = await (await fetch('./timeline.json', { cache: 'no-store' })).json();
  const fps = tl.fps || 30; let f = 0;
  BUILD = buildShots(C, fps);
  try { COVER = await (await fetch('./coverage.json', { cache: 'no-store' })).json(); } catch (e) { COVER = {}; }
  try { DIALOG = await (await fetch('./dialog.json', { cache: 'no-store' })).json(); } catch (e) { DIALOG = []; }
  const seen = {};
  SHOTS = tl.shots.map((s) => { const n = Math.max(2, Math.round(s.dur * fps)); seen[s.id] = (seen[s.id] || 0) + 1; const key = seen[s.id] > 1 ? `${s.id}#${seen[s.id]}` : s.id; const o = { id: s.id, key, a: f, n }; f += n; if (!BUILD[s.id]) console.log('missing shot ' + s.id); return o; });
  window.TOTAL = f; window.FPS = fps;
}
// character dialogue (web/dialog.json): the speaking actor's mouth follows the line; actors with lines are silent otherwise
let DIALOG = [];
const mouth = (f) => { if (Math.sin(f * 0.045) < -0.85) return 0.001; const v = Math.abs(Math.sin(f * 0.62 + Math.sin(f * 0.23) * 1.5)) * (0.55 + 0.45 * Math.sin(f * 0.17 + 1)); return v < 0.12 ? 0.001 : 0.2 + v * 0.8; };
function speak(st, sh, f) {
  const ls = DIALOG.filter((d) => d.key === sh.key); if (!ls.length || !st.actors) return st;
  const sec = (f - sh.a) / (window.FPS || 30); st.actors = st.actors.slice();
  for (const d of ls) { const a = st.actors[d.actor]; if (!a || a.kind === 'hen') continue; const on = ls.some((e) => e.actor === d.actor && sec >= e.a && sec <= e.b); st.actors[d.actor] = { ...a, o: { ...a.o, talk: on ? mouth(f) : 0 } }; }
  return st;
}
function rawState(sh, f) { const t = Math.min(1, Math.max(0, (f - sh.a) / Math.max(1, sh.n - 1))); const st = (BUILD[sh.id] || BUILD._missing)(t, f - sh.a); st.key = sh.id; return applyCoverage(speak(st, sh, f), t, COVER[sh.key]); }
// talking ramps in and out over ~8 frames (looked up from neighbouring frames), so gestures never switch on in one frame
function stateAt(sh, f) {
  const st = rawState(sh, f); if (!st.actors || !st.actors.length) return st;
  const near = [-6, -3, 3, 6].map((d) => Math.min(sh.a + sh.n - 1, Math.max(sh.a, f + d))).map((g) => rawState(sh, g).actors || []);
  st.talkK = st.actors.map((a, i) => { let n = isTalk(a) ? 1 : 0; near.forEach((ac) => { if (ac[i] && isTalk(ac[i])) n++; }); return n / 5; });
  return st;
}

window.renderFrame = (f) => {
  let i = SHOTS.findIndex((s) => f >= s.a && f < s.a + s.n); if (i < 0) i = SHOTS.length - 1;
  const sh = SHOTS[i], st = stateAt(sh, f), end = sh.a + sh.n;
  let other = null, k = 0;
  if (SHOTS[i + 1] && f >= end - XF / 2) { other = SHOTS[i + 1]; k = (f - (end - XF / 2) + 0.5) / XF; }
  else if (SHOTS[i - 1] && f < sh.a + XF / 2) { other = SHOTS[i - 1]; k = 0.5 - (f - sh.a + 0.5) / XF; }
  let ost = other ? stateAt(other, f) : null;
  if (ost && (st.cut || ost.cut || (other === SHOTS[i + 1] ? ost.cutIn : st.cutIn))) ost = null;
  renderState(st, f, rtA);
  if (ost) renderState(ost, f, rtB);
  mixU.k.value = ost ? Math.min(0.5, Math.max(0, k)) : 0;
  renderer.setRenderTarget(null); renderer.render(mixScene, fsCam);
  drawCaption(st.caption); if (st.caption) { renderer.autoClear = false; renderer.render(capScene, fsCam); renderer.autoClear = true; }
  return true;
};
// thumbnail stills: one shot at time t, optional coverage variant and actor overrides, no caption, no dissolve
window.renderThumb = (s) => {
  const lf = Math.round((s.t || 0.5) * 300), st = (BUILD[s.id] || BUILD._missing)(s.t ?? 0.5, lf); st.key = s.id; st.caption = null;
  if (s.variant) st.cam = variantCam(st.cam, s.variant, st.actors);
  if (s.cam) st.cam = { ...st.cam, ...s.cam };
  if (s.actors && st.actors) s.actors.forEach((o, i) => { if (o && st.actors[i]) st.actors[i] = { ...st.actors[i], o: { ...st.actors[i].o, ...o } }; });
  if (s.hide && st.actors) st.actors = st.actors.filter((a, i) => !s.hide.includes(i));
  if (s.matte) { st.matte = s.matte; st.dof = { lock: true, focus: 5, cinf: 0 }; st.gain = '#ffffff'; }
  renderState(st, lf, rtA); mixU.k.value = 0; renderer.setRenderTarget(null); renderer.render(mixScene, fsCam); return true;
};
loadTimeline().then(() => { window.ready = true; }).catch((e) => { window.err = 'timeline: ' + e.message; console.log(e.stack); });
