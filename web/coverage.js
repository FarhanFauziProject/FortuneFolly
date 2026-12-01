// Coverage: long shots are cut into ~3.5-4.5 s pieces, each filmed from a different angle (hard cuts),
// so no single framing hangs on screen. The variant per piece is chosen offline by tools/coverage.mjs
// (it rejects angles that end up behind walls, inside props or lose the characters) -> coverage.json.
export const VARIANTS = ['orig', 'close', 'orbitL', 'orbitR', 'wide', 'high', 'low', 'face0', 'face1', 'face2', 'face3'];
export function segCount(dur) { return dur > 3.8 ? Math.ceil(dur / 3.1) : 1; }
// face<i>: film-style close-up / reaction shot on actor i, camera on the side the scene camera is on
export function faceCam(cam, a) {
  const s = a.s || 1, H = [a.x, (a.y || 0) + 1.42 * s, a.z], P = cam.pos;
  let dx = P[0] - a.x, dz = P[2] - a.z; const n = Math.hypot(dx, dz) || 1; dx /= n; dz /= n;
  const side = 0.28, d = 1.55 * s;
  return { ...cam, pos: [H[0] + dx * d - dz * side, H[1] + 0.06, H[2] + dz * d + dx * side], look: [H[0], H[1] + 0.02, H[2]], fov: 30, roll: 0 };
}
export function variantCam(cam, v, actors) {
  if (!v || v === 'orig') return cam;
  if (v.startsWith('face')) { const a = (actors || []).filter((x) => x.kind !== 'hen')[+v.slice(4)]; return a ? faceCam(cam, a) : cam; }
  const P = cam.pos, L = cam.look, d = [P[0] - L[0], P[1] - L[1], P[2] - L[2]], fov = cam.fov || 36;
  const rot = (a, k = 1) => { const c = Math.cos(a), s = Math.sin(a); return [L[0] + (d[0] * c - d[2] * s) * k, P[1], L[2] + (d[0] * s + d[2] * c) * k]; };
  switch (v) {
    case 'close': return { ...cam, pos: [L[0] + d[0] * 0.55, L[1] + d[1] * 0.55, L[2] + d[2] * 0.55], fov: fov * 0.92 };
    case 'wide': return { ...cam, pos: [L[0] + d[0] * 1.3, L[1] + d[1] * 1.3 + 0.15, L[2] + d[2] * 1.3], fov: Math.min(52, fov * 1.12) };
    case 'orbitL': return { ...cam, pos: rot(0.45, 0.9) };
    case 'orbitR': return { ...cam, pos: rot(-0.45, 0.9) };
    case 'high': { const n = Math.hypot(d[0], d[1], d[2]); return { ...cam, pos: [P[0], L[1] + n * 0.55, P[2]], fov: fov * 1.05 }; }
    case 'low': return { ...cam, pos: [L[0] + d[0] * 0.8, Math.max(0.55, L[1] - 0.35), L[2] + d[2] * 0.8], fov: fov * 1.05, roll: (cam.roll || 0) - 3 };
  }
  return cam;
}
// st: shot state, t: 0..1 in the timeline entry, plan: array of variant names (one per piece)
export function applyCoverage(st, t, plan) {
  if (!plan || plan.length < 2 || !st.cam) return st;
  const i = Math.min(plan.length - 1, Math.floor(t * plan.length));
  if (plan[i] === 'orig') return st;
  let actors = st.actors;
  if (plan[i].startsWith('face') && actors) {
    // reaction close-up: give the face something to do (an expression that fits the chapter) instead of a blank stare
    const k = +plan[i].slice(4), real = actors.filter((x) => x.kind !== 'hen'), a = real[k];
    if (a && (!a.o.expr || a.o.expr === 'neutral')) {
      const mood = { co: ['doubt', 'smug'], ws: ['doubt', 'grin'], ge: ['smug', 'stern'], ki: ['grin', 'smile'], ap: ['doubt', 'stern'], cr: ['stern', 'doubt'], st: ['grin', 'smug'], en: ['smile', 'neutral'] }[(st.key || '').slice(0, 2)] || ['doubt', 'smile'];
      const e = mood[i % 2], j = actors.indexOf(a);
      actors = actors.slice(); actors[j] = { ...a, o: { ...a.o, expr: e, headTilt: (a.o.headTilt || 0) + (i % 2 ? 7 : -6) } };
    }
  }
  return { ...st, actors, cam: variantCam(st.cam, plan[i], st.actors), dof: st.dof ? { ...st.dof, cinf: Math.min(st.dof.cinf || 0, 5) } : st.dof };
}
