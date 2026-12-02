// Motion lab for rig v2 (test scenes on the Heatball sets): walking, turning, conversation with real lip-sync,
// pose changes with anticipation/overshoot, a judge banging the gavel.
import * as M from './motion.js';
import { armFK } from './cast2.js';
import { CAST } from './castlist.js';
import { partOne } from './shots_p1.js';
import { partTwo } from './shots_p2.js';
export function buildShots(C, fps) {
  const { clamp, lerp, ease, key } = M;
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const L3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
  const hh = (lf, a = 0.01) => [Math.sin(lf * 0.031) * a, Math.sin(lf * 0.047 + 1) * a * 0.7, 0];
  const mv = (p0, p1, l0, l1, t, o = {}) => { const e = (o.ease || ease.sm)(t), d = hh(o.lf || 0); return { pos: L3(p0, p1, e).map((v, i) => v + d[i]), look: L3(l0, l1, e), fov: lerp(o.fov0 || o.fov || 36, o.fov1 || o.fov || 36, e), roll: 0 }; };
  const yawTo = (from, to) => Math.atan2(to[0] - from[0], to[1] - from[1]) * 180 / Math.PI;
  const R = M.ARM, AK = (t, s, K) => M.armKeys(armFK, t, s, K);
  const SH = {};
  SH._missing = () => ({ set: 'warehouse', cam: { pos: [0, 2, 9], look: [0, 1.5, 0] } });

  // L1: walk across the hall, stop, turn to camera, wave
  SH.lab1 = (t, lf) => {
    const cam = mv([-1.7, 1.75, 6.6], [0.35, 1.68, 6.0], [-2.0, 1.25, 2.6], [0.45, 1.3, 2.2], t, { lf, fov: 38 });
    const w = M.walk(t, 0.05, 0.62, [-2.4, 2.8], [0.6, 2.2], { yaw0: 95, yaw1: yawTo([0.6, 2.2], [cam.pos[0], cam.pos[2]]) });
    const wave = R.wave(1, lf * 0.42);
    const arms = t > 0.66 ? { R: AK(t, 1, [[0.66, R.rest()], [0.76, wave], [0.94, wave], [1.0, R.rest(), ease.io]]) } : undefined;
    return { set: 'warehouse', cam, actors: [{ o: { ...CAST.john, expr: t > 0.7 ? 'smile' : 'neutral', arms }, x: w.x, z: w.z, gait: w }], dof: { cinf: 3 } };
  };
  // L2: conversation, faces each other, real lip-sync, listener turns, beat gestures
  SH.lab2 = (t, lf) => ({ set: 'warehouse', cam: mv([0.25, 1.62, 5.4], [0.1, 1.62, 5.0], [-0.15, 1.42, 2.2], [-0.15, 1.45, 2.2], t, { lf, fov: 34 }),
    actors: [{ o: { ...CAST.john, expr: t < 0.55 ? 'doubt' : 'excited' }, x: -0.75, z: 2.45, faceTo: [0.6, 2.1] },
      { o: { ...CAST.todd, expr: t < 0.55 ? 'neutral' : 'smug', arms: { L: R.cross(-1), R: R.cross(1) } }, x: 0.6, z: 2.1, faceTo: [-0.75, 2.45] }], dof: { cinf: 4 } });
  // L3: walk toward the camera, turn, walk away (front, 3/4, profile and back views)
  SH.lab3 = (t, lf) => {
    const A0 = [1.9, 0.4], A1 = [0.2, 3.5], B1 = [1.3, -0.9], yB = yawTo(A1, B1);
    const w = t < 0.5 ? M.walk(t, 0.04, 0.44, A0, A1, { yaw1: yB }) : M.walk(t, 0.56, 0.96, A1, B1, { yaw0: yB });
    return { set: 'warehouse', cam: mv([0.4, 1.75, 7.2], [0.2, 1.7, 7.0], [0.3, 1.15, 1.6], [0.0, 1.15, 1.6], t, { lf, fov: 42 }), actors: [{ o: { ...CAST.todd, expr: 'neutral' }, x: w.x, z: w.z, gait: w }], dof: { cinf: 2 } };
  };
  // L4: pose changes with anticipation + overshoot (thinking, facepalm, shrug, hands on hips, point)
  SH.lab4 = (t, lf) => {
    const Rk = AK(t, 1, [[0.1, R.rest()], [0.2, R.chin(1)], [0.3, R.chin(1)], [0.38, R.facepalm(1)], [0.5, R.facepalm(1)], [0.58, R.shrug()], [0.68, R.shrug()], [0.76, R.hips(1)], [0.86, R.hips(1)], [0.94, R.point(1)]]);
    const Lk = AK(t, -1, [[0.1, R.rest()], [0.5, R.rest()], [0.58, R.shrug()], [0.68, R.shrug()], [0.76, R.hips(-1)], [0.86, R.hips(-1)], [0.94, R.rest()]]);
    const expr = t < 0.12 ? 'neutral' : t < 0.32 ? 'thinking' : t < 0.52 ? 'wince' : t < 0.7 ? 'worried' : t < 0.88 ? 'determined' : 'excited';
    return { set: 'warehouse', cam: mv([0.6, 1.55, 4.6], [0.5, 1.55, 4.35], [0.05, 1.32, 2.3], [0.05, 1.34, 2.3], t, { lf, fov: 34 }),
      actors: [{ o: { ...CAST.john, expr, arms: { R: Rk, L: Lk }, busy: true }, x: 0, z: 2.3, yaw: 20 }], dof: { cinf: 4 } };
  };
  // L5: the judge speaks, then bangs the gavel (wind-up, fast strike, bounce)
  SH.lab5 = (t, lf) => {
    const k = key(t, [[0.72, 0], [0.84, 1, ease.out], [0.88, 1], [0.905, -0.05, ease.in], [0.95, 0.12, ease.out], [1, 0, ease.io]]);
    return { set: 'court', cam: mv([0.35, 2.12, -2.5], [0.25, 2.1, -2.75], [0, 2.05, -6.1], [0, 2.08, -6.1], t, { lf, fov: 30 }), state: { placard: 'U.S. DISTRICT COURT · NEW YORK · 1999' },
      actors: [{ o: { ...CAST.judge, expr: t > 0.7 ? 'stern' : 'doubt', arms: { R: R.bang(1, k, C.gavel) }, busy: true }, x: 0, z: -6.1, y: 0.75, audit: false /* stand-in bench of the old set */ }], dof: { cinf: 5 } };
  };
  return partTwo(C, partOne(C, SH));
}
