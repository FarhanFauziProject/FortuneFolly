// Part 1 of the Pepsi video: cold open (post office, the order, the stakes) and chapter 1 (the cola war and the commercial).
// Shot ids follow the storyboard: co* = cold open, c1* = chapter 1. Timings come from audio/vo_timeline.json.
import * as M from './motion.js';
import { armFK } from './cast2.js';
import { CAST } from './castlist.js';

export function partOne(C, SH) {
  const { clamp, lerp, ease, key } = M;
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const L3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
  const hh = (lf, a = 0.008) => [Math.sin(lf * 0.031) * a, Math.sin(lf * 0.047 + 1) * a * 0.7, 0];
  const mv = (p0, p1, l0, l1, t, o = {}) => { const e = (o.ease || ease.sm)(t), d = hh(o.lf || 0, o.hand ?? 0.008); return { pos: L3(p0, p1, e).map((v, i) => v + d[i]), look: L3(l0, l1, e), fov: lerp(o.fov0 || o.fov || 36, o.fov1 || o.fov || 36, e), roll: o.roll || 0 }; };
  const still = (p, l, fov = 36, lf = 0) => mv(p, p, l, l, 0, { fov, lf });
  const yawTo = (from, to) => Math.atan2(to[0] - from[0], to[1] - from[1]) * 180 / Math.PI;
  const R = M.ARM, AK = (t, s, K) => M.armKeys(armFK, t, s, K);
  const cap = (text, t, o = {}) => ({ text, k: t, ...o });
  const aim = (pos, tgt, fov, u = 0, v = 0) => { const d = [tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]], L = Math.hypot(...d), yaw = Math.atan2(d[0], d[2]), pit = Math.asin(d[1] / L), tv = Math.tan(fov * Math.PI / 360);
    const y2 = yaw + Math.atan(u * tv * 16 / 9), p2 = pit - Math.atan(v * tv); return [pos[0] + Math.sin(y2) * Math.cos(p2) * L, pos[1] + Math.sin(p2) * L, pos[2] + Math.cos(y2) * Math.cos(p2) * L]; };
  const mvA = (p0, p1, g0, g1, t, o) => mv(p0, p1, aim(p0, g0, o.fov, o.u || 0, o.v || 0), aim(p1, g1, o.fov, o.u || 0, o.v || 0), t, o);
  const kids = [
    { ...CAST.friend, outfit: 'tee', top: '#c42b22' },
    { ...CAST.mailroom, outfit: 'hoodie', top: '#2f5fa8' },
    { ...CAST.teen_tee, top: '#5d7d4a', logo: undefined, hair: { style: 'short', col: '#6b4a2e' } },
    { ...CAST.clerk, build: 1, outfit: 'tee', top: '#e0b020', glasses: false, nametag: false, hair: { style: 'long', col: '#2a1b14' } },
  ];
  const ENV = C.envelope('#efe6cf'), CAN = C.can('#1f4fa0', 'PEPSI'), CATALOG = C.paper('PEPSI STUFF', 130, 90, '#dfe8f6');

  // ---------------- cold open ----------------
  // co1: rainy street, a young man walks to the post office with an envelope
  SH.co1 = (t, lf) => { const w = M.walk(t, 0.0, 1.05, [-6.2, -1.5], [-1.6, -2.0], { yaw1: 120 });
    return { set: 'po_ext', cam: mv([-2.4, 1.75, 10.5], [-1.9, 1.72, 9.2], [0.2, 2.5, -4], [-0.3, 2.3, -4], t, { lf, fov: 40 }), caption: cap('MARCH 1996', seg(t, 0.08, 1.3), { top: true, size: 70, bg: '#f4f1e8' }),
      actors: [{ o: { ...CAST.john, arms: { R: R.hold(1, ENV) } }, x: w.x, z: w.z, gait: w }], dof: { cinf: 2 } }; };
  // co2: inside, he comes through the glass door toward the counter (camera at the counter)
  SH.co2 = (t, lf) => { const w = M.walk(t, 0.0, 0.85, [0.0, 3.3], [0.3, 0.6], { yaw1: 175 });
    return { set: 'po', cam: mv([1.5, 1.5, -2.0], [1.3, 1.5, -1.6], [0.1, 1.3, 2.5], [0.2, 1.3, 1.5], t, { lf, fov: 38 }),
      actors: [{ o: { ...CAST.john, expr: t > 0.6 ? 'smile' : 'neutral', arms: { R: R.hold(1, ENV) } }, x: w.x, z: w.z, gait: w }, { o: { ...CAST.clerk }, x: 0.7, z: -3.95, yaw: 0, audit: false }], dof: { cinf: 3 } }; };
  // co3..co8: what is inside the envelope (inserts on his desk at home)
  const deskSt = (o = {}) => ({ labels: 15, item: '', pts: '', ...o });
  SH.co3 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mv([-1.78, 1.12, -2.38], [-1.75, 1.02, -2.48], [-1.75, 0.78, -2.76], [-1.7, 0.78, -2.78], t, { lf, fov: 34, hand: 0.004 }), dof: { cinf: 4 } });
  SH.co4 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mv([-1.57, 1.22, -2.5], [-1.55, 1.12, -2.58], [-1.55, 0.78, -2.9], [-1.55, 0.78, -2.9], t, { lf, fov: 30, hand: 0.004 }), caption: cap('15 PEPSI POINTS', seg(t, 0.15, 1.2), { size: 80 }), dof: { cinf: 4 } });
  SH.co5 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mv([-1.24, 1.16, -2.5], [-1.27, 1.08, -2.56], [-1.29, 0.78, -2.84], [-1.3, 0.78, -2.84], t, { lf, fov: 30, hand: 0.004 }), dof: { cinf: 4 } });
  SH.co6 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mv([-0.98, 1.12, -2.34], [-1.0, 1.04, -2.42], [-1.04, 0.78, -2.66], [-1.04, 0.78, -2.66], t, { lf, fov: 32, hand: 0.004 }), dof: { cinf: 4 } });
  SH.co6b = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mv([-0.95, 0.98, -2.5], [-0.97, 0.94, -2.53], [-0.99, 0.783, -2.66], [-0.99, 0.783, -2.66], t, { lf, fov: 26, hand: 0.003 }), caption: cap('$700,008.50', seg(t, 0.05, 1.15), { size: 96, bg: '#c9f0c9' }), dof: { cinf: 4 } });
  SH.co7 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mv([-1.22, 1.16, -2.46], [-1.26, 1.05, -2.56], [-1.3, 0.78, -2.82], [-1.31, 0.78, -2.82], t, { lf, fov: 32, hand: 0.004 }), dof: { cinf: 4 } });
  SH.co7b = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mv([-1.29, 1.0, -2.62], [-1.305, 0.95, -2.68], [-1.313, 0.782, -2.81], [-1.314, 0.782, -2.81], t, { lf, fov: 28, hand: 0.003 }), dof: { cinf: 5 } });
  // co8: "One. Harrier. Jet." - written word by word into the ITEM box
  SH.co8 = (t, lf) => { const sec = t * 2.4; const item = sec < 0.3 ? '' : sec < 0.98 ? '1' : sec < 1.42 ? '1 HARRIER' : '1 HARRIER JET';
    return { set: 'flat', state: deskSt({ item, pts: sec > 1.6 ? '7,000,000' : '' }), cam: mv([-1.311, 0.93, -2.72], [-1.312, 0.9, -2.74], [-1.314, 0.7825, -2.806], [-1.314, 0.7825, -2.806], t, { lf, fov: 24, hand: 0.002 }), dof: { cinf: 5 } }; };
  // co9-co11: at the counter
  const counter = (jo, co) => [{ o: { ...CAST.john, ...jo }, x: 0.25, z: -2.3, faceTo: [0.7, -3.95], cheat: 0.35 }, { o: { ...CAST.clerk, ...co }, x: 0.7, z: -3.95, faceTo: [0.25, -2.3], cheat: 0.3, audit: false }];
  SH.co9 = (t, lf) => ({ set: 'po', state: { weight: t > 0.25 ? '4.1' : '0.0' }, cam: mv([1.32, 1.55, -0.4], [1.28, 1.54, -0.55], [0.3, 1.2, -3.95], [0.3, 1.21, -3.95], t, { lf, fov: 28 }),
    actors: counter({}, { expr: 'deadpan', arms: { R: R.holdUp(1, ENV) }, busy: true }), dof: { cinf: 3 } });
  SH.co10 = (t, lf) => ({ set: 'po', cam: mvA([0.62, 1.32, -3.72], [0.58, 1.31, -3.62], [0.25, 1.39, -2.3], [0.25, 1.39, -2.3], t, { lf, fov: 40, v: 0.15 }),
    actors: counter({ expr: 'deadpan' }, { arms: { R: R.holdUp(1, ENV) }, busy: true }), dof: { cinf: 4 } });
  SH.co11 = (t, lf) => ({ set: 'po', cam: mvA([0.42, 1.3, -2.6], [0.45, 1.31, -2.72], [0.7, 1.39, -3.95], [0.7, 1.39, -3.95], t, { lf, fov: 38, v: 0.12 }),
    actors: [{ o: { ...CAST.clerk, expr: t < 0.3 ? 'deadpan' : 'doubt', arms: { R: R.holdUp(1, ENV) }, busy: true }, x: 0.7, z: -3.95, yaw: 0, lookCam: 0.3, audit: false }], dof: { cinf: 4 } });
  // co12: he has done the math (calculator insert)
  SH.co12 = (t, lf) => { const calc = t < 0.3 ? '7000000' : t < 0.55 ? '0.10' : '700000';
    return { set: 'flat', state: deskSt({ calc }), cam: mv([-0.86, 1.02, -2.64], [-0.88, 0.98, -2.68], [-0.915, 0.8, -2.88], [-0.915, 0.8, -2.88], t, { lf, fov: 26, hand: 0.003 }), dof: { cinf: 5 } }; };
  // co13: he has read the rules (reading the catalog, smug)
  SH.co13 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mvA([0.55, 1.32, -0.15], [0.42, 1.31, -0.45], [-0.3, 1.39, -2.25], [-0.3, 1.39, -2.25], t, { lf, fov: 36, u: 0.22, v: 0.28 }),
    actors: [{ o: { ...CAST.john, expr: t < 0.55 ? 'thinking' : 'smug', gaze: t < 0.55 ? [0, 0.7] : undefined, arms: { R: R.read(1, CATALOG), L: R.read(-1) }, busy: true }, x: -0.3, z: -2.25, yaw: 20 }], dof: { cinf: 3 } });
  // co14: four years of court (judge, gavel)
  const judge = (k, expr) => ({ o: { ...CAST.judge, expr, arms: { R: R.bang(1, k, C.gavel) }, busy: true }, x: 0, z: -6.1, y: 0.75, audit: false });
  SH.co14a = (t, lf) => ({ set: 'court', state: { placard: 'UNITED STATES DISTRICT COURT', us: true }, cam: mv([-1.6, 2.0, 1.5], [-1.2, 2.0, 0.6], [0, 1.9, -6], [0, 1.95, -6], t, { lf, fov: 36 }), actors: [judge(0, 'stern')], dof: { cinf: 2 } });
  SH.co14b = (t, lf) => { const k = key(t, [[0.1, 0], [0.4, 1, ease.out], [0.48, 1], [0.56, -0.05, ease.in], [0.64, 0.12, ease.out], [0.8, 0, ease.io]]);
    return { set: 'court', state: { placard: 'UNITED STATES DISTRICT COURT', us: true }, shake: t > 0.55 && t < 0.62 ? 2 : 0, cam: mv([0.4, 2.15, -3.0], [0.35, 2.12, -3.15], [0, 2.05, -6.1], [0, 2.06, -6.1], t, { lf, fov: 30 }), actors: [judge(k, 'stern')], dof: { cinf: 4 } }; };
  // co15: the Pentagon
  SH.co15 = (t, lf) => ({ set: 'pentagon', cam: mv([-52, 40, 74], [-44, 34, 63], [0, 0, 0], [0, 1, 0], t, { lf, fov: 34, hand: 0.05 }), caption: cap('THE PENTAGON', seg(t, 0.12, 1.2), { size: 80 }) });
  // co16: two words Pepsi never wanted on screen (a TV in static, then off)
  SH.co16 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'static' }), cam: mv([0.9, 1.15, 1.3], [1.6, 0.98, 0.35], [2.6, 0.8, -0.42], [2.62, 0.78, -0.42], t, { lf, fov: 40 }), dof: { cinf: 2 } });
  SH.co16b = (t, lf) => ({ set: 'flat', state: deskSt({ tv: t < 0.7 ? 'static' : 'off' }), fade: seg(t, 0.75, 1) * 0.9, cam: mv([2.24, 0.78, -0.42], [2.32, 0.77, -0.42], [2.647, 0.76, -0.42], [2.647, 0.76, -0.42], t, { lf, fov: 30, hand: 0.002 }) });

  // ---------------- chapter 1: the cola war ----------------
  SH.c101 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mv([-0.92, 1.08, -2.3], [-1.0, 0.95, -2.46], [-1.04, 0.78, -2.66], [-1.04, 0.78, -2.66], t, { lf, fov: 32, hand: 0.003 }), dof: { cinf: 4 } });
  SH.c102 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: mv([2.3, 1.65, 2.4], [1.9, 1.62, 2.1], [-0.4, 1.05, -1.8], [-0.5, 1.05, -1.9], t, { lf, fov: 46 }), caption: cap('1995', seg(t, 0.1, 1.2), { top: true, size: 80, bg: '#f4f1e8' }),
    actors: [{ o: { ...CAST.john, expr: 'smile', arms: { R: R.hold(1, CAN) } }, x: 1.35, z: -2.55, yaw: 20 }], dof: { cinf: 2 } });
  const execs = (eA = 'stern', eB = 'worried', armsA, armsB) => [
    { o: { ...CAST.spokesman, expr: eA, arms: armsA }, x: 0.85, z: -3.35, faceTo: [0, -1.6], cheat: 0.55 },
    { o: { ...CAST.pepsi_lawyer, expr: eB, arms: armsB || { L: R.cross(-1), R: R.cross(1) } }, x: -1.15, z: -3.35, faceTo: [0, -1.6], cheat: 0.55 }];
  SH.c103 = (t, lf) => ({ set: 'hq', state: { banner: 0 }, cam: mv([-2.9, 2.35, 2.6], [-2.5, 2.3, 2.2], [0.1, 1.05, -2.2], [0.2, 1.05, -2.2], t, { lf, fov: 44 }), caption: cap('1995', seg(t, 0.1, 1.2), { top: true, size: 80, bg: '#f4f1e8' }), actors: execs('stern', 'worried', { R: R.point(1) }), dof: { cinf: 2 } });
  SH.c104a = (t, lf) => ({ set: 'hq', state: { banner: 0 }, cam: mv([-1.6, 1.35, 0.1], [-1.2, 1.3, 0.0], [-1.1, 0.95, -1.7], [-0.8, 0.95, -1.7], t, { lf, fov: 38 }), dof: { cinf: 3 } });
  SH.c104b = (t, lf) => ({ set: 'hq', state: { banner: 0 }, cam: mvA([1.95, 1.4, -1.0], [2.1, 1.38, -1.3], [3.57, 1.5, -4.14], [3.57, 1.5, -4.14], t, { lf, fov: 40, u: 0.22, v: 0.12 }), dof: { cinf: 2 } });
  SH.c105 = (t, lf) => ({ set: 'hq', state: { banner: 0 }, cam: mv([0.6, 1.66, -1.45], [0.68, 1.64, -1.6], [0.85, 1.55, -3.35], [0.85, 1.56, -3.35], t, { lf, fov: 32 }),
    actors: [{ o: { ...CAST.spokesman, expr: t < 0.35 ? 'thinking' : 'excited', arms: { R: AK(t, 1, [[0.3, R.chin(1)], [0.48, R.point(1, 60), ease.back]]) }, busy: true }, x: 0.85, z: -3.35, yaw: 0, lookCam: 0.2 }], dof: { cinf: 4 } });
  SH.c106 = (t, lf) => ({ set: 'hq', state: { banner: ease.out(seg(t, 0.05, 0.55)) }, cam: mv([0, 1.7, 1.3], [0, 1.75, 0.9], [0, 2.1, -4.9], [0, 2.25, -4.9], t, { lf, fov: 42 }),
    actors: execs('excited', 'grin', { L: R.cheer(), R: R.cheer() }, { R: R.cheer() }), dof: { cinf: 2 } });
  SH.c107a = (t, lf) => ({ set: 'market', cam: mv([0.55, 1.5, 2.6], [0.55, 1.48, 0.6], [1.3, 0.95, -1.0], [1.3, 0.95, -3.2], t, { lf, fov: 40 }),
    actors: [{ o: { ...CAST.mailroom, expr: 'smile', arms: { R: R.present() } }, x: 0.55, z: -4.3, yaw: 90 }], dof: { cinf: 2 } });
  SH.c107b = (t, lf) => ({ set: 'market', cam: mv([0.55, 1.15, -1.2], [0.6, 1.12, -1.5], [1.3, 1.0, -1.9], [1.3, 1.0, -2.3], t, { lf, fov: 30 }), caption: cap('PEPSI POINTS', seg(t, 0.15, 1.2), { size: 80 }), dof: { cinf: 3 } });
  SH.c108 = (t, lf) => ({ set: 'flat', state: deskSt({ labels: Math.round(lerp(3, 15, ease.out(t))) }), cam: still([-1.55, 1.24, -2.52], [-1.55, 0.78, -2.9], 30, lf), dof: { cinf: 4 } });
  SH.c109 = (t, lf) => { const up = ease.back(seg(t, 0.15, 0.55)); return { set: 'po_ext', cam: mv([4.6, 1.45, 3.2], [4.3, 1.45, 3.0], [2.4, 1.15, 0.1], [2.45, 1.15, 0.1], t, { lf, fov: 36 }),
    actors: [{ o: { ...CAST.john, expr: 'smile', arms: { R: AK(t, 1, [[0.1, R.hold(1, ENV)], [0.5, R.holdUp(1, ENV), ease.back], [0.7, R.holdUp(1)], [0.9, R.rest()]]) }, busy: true }, x: 2.05, z: 0.55, faceTo: [2.6, -0.1], cheat: 0.45 }], dof: { cinf: 2 } }; };
  SH.c110 = (t, lf) => ({ set: 'hq', state: { banner: 1, pin: t > 0.12 }, cam: mv([-1.45, 1.62, -1.3], [-1.55, 1.5, -1.6], [-1.95, 0.95, -2.55], [-1.98, 0.96, -2.6], t, { lf, fov: 32 }), caption: cap('PACIFIC NORTHWEST', seg(t, 0.25, 1.25), { size: 64 }), dof: { cinf: 3 } });
  SH.c111 = (t, lf) => ({ set: 'po_ext', cam: mv([-2.6, 1.45, 4.7], [-3.4, 1.5, 4.55], [-70, 15, 2.2], [-70, 15.5, 2.1], t, { lf, fov: 40 }), caption: cap('SEATTLE', seg(t, 0.15, 1.25), { top: true, size: 80, bg: '#f4f1e8', x: 0.27 }) });
  // the ad agency films the commercial at a school
  const teenFull = { ...CAST.teen, expr: 'smug' };
  SH.c112 = (t, lf) => ({ set: 'school', state: { crew: true }, cam: mv([-8.2, 1.9, 10.2], [-7.6, 1.85, 9.6], [-2.6, 1.3, 2.4], [-2.4, 1.3, 2.2], t, { lf, fov: 44 }),
    actors: [{ o: teenFull, x: -2.4, z: 2.2, yaw: 160 }, { o: { ...CAST.mailroom, expr: 'excited', arms: { R: R.point(1) } }, x: -3.0, z: 7.4, faceTo: [-2.4, 2.2] }], dof: { cinf: 2 } });
  // the teen gets ready (mirror point of view)
  SH.c113 = (t, lf) => ({ set: 'teen', cam: mvA([0.62, 1.45, 2.45], [0.5, 1.45, 2.2], [0.0, 1.0, -0.3], [0.0, 1.0, -0.3], t, { lf, fov: 44, v: 0.05 }),
    actors: [{ o: { ...CAST.teen_tee, top: '#f2efe6', logo: undefined, expr: t < 0.6 ? 'wince' : 'neutral', talk: t < 0.6 ? { open: 0.7 * Math.sin(seg(t, 0.1, 0.6) * Math.PI), round: 0.6 } : 0, arms: { L: AK(t, -1, [[0.1, R.rest()], [0.3, R.cheer(), ease.io], [0.6, R.cheer()], [0.8, R.rest(), ease.io]]), R: AK(t, 1, [[0.1, R.rest()], [0.3, R.cheer(), ease.io], [0.6, R.cheer()], [0.8, R.rest(), ease.io]]) }, busy: true }, x: 0.0, z: -0.3, yaw: 12 }], dof: { cinf: 2 } });
  const TEEN = [0.25, 0.4], MIR = [[1.14, -1.93], 159];
  const mirShot = (t, lf, p0, p1, tgtY, fov) => mvA(p0, p1, [TEEN[0], tgtY, TEEN[1]], [TEEN[0], tgtY, TEEN[1]], t, { lf, fov, u: -0.36, v: 0.04 });
  SH.c114 = (t, lf) => ({ set: 'teen', cam: mirShot(t, lf, [1.14, 1.3, -1.93], [1.1, 1.31, -1.8], 1.0, 38), caption: cap('T-SHIRT', seg(t, 0.12, 1.2), { sub: '75 PEPSI POINTS', size: 90, x: 0.7 }),
    actors: [{ o: { ...CAST.teen_tee, expr: 'smile', arms: { R: R.hips(1), L: R.hips(-1) } }, x: TEEN[0], z: TEEN[1], yaw: MIR[1], lookCam: 0.5 }], dof: { cinf: 2 } });
  SH.c115 = (t, lf) => ({ set: 'teen', cam: mirShot(t, lf, [0.98, 1.33, -1.5], [0.95, 1.33, -1.4], 1.17, 36), caption: cap('LEATHER JACKET', seg(t, 0.12, 1.2), { sub: '1,450 PEPSI POINTS', size: 76, x: 0.68 }),
    actors: [{ o: { ...CAST.teen, glasses: false, expr: 'grin', arms: { R: AK(t, 1, [[0.1, R.rest()], [0.35, { fwd: 30, out: 20, bend: 120, tw: 40, hand: 'grip' }, ease.back], [0.8, { fwd: 30, out: 20, bend: 120, tw: 40, hand: 'grip' }]]) } }, x: TEEN[0], z: TEEN[1], yaw: MIR[1], lookCam: 0.5 }], dof: { cinf: 2 } });
  SH.c116 = (t, lf) => ({ set: 'teen', cam: mirShot(t, lf, [0.78, 1.42, -0.95], [0.76, 1.42, -0.88], 1.36, 34), caption: cap('SHADES', seg(t, 0.12, 1.2), { sub: '175 PEPSI POINTS', size: 90, x: 0.7 }),
    actors: [{ o: { ...CAST.teen, expr: 'smug' }, x: TEEN[0], z: TEEN[1], yaw: MIR[1], lookCam: 0.6 }], dof: { cinf: 3 } });
  // the jet lands at the school
  const JET = (o = {}) => ({ x: 11, y: 0, z: -3.5, yaw: -60, nozzle: 90, gear: 1, ...o });
  const crowd = (expr = 'shock', look = [9, -3]) => [
    { o: { ...kids[0], expr }, x: 1.0, z: -6.8, lookAt: look }, { o: { ...kids[1], expr }, x: 2.0, z: -7.6, lookAt: look },
    { o: { ...kids[2], expr }, x: -0.6, z: -7.4, lookAt: look }, { o: { ...kids[3], expr }, x: 0.2, z: -8.6, lookAt: look }];
  const teacher = (o = {}) => ({ o: { ...CAST.teacher, expr: 'neutral', arms: { R: R.hold(1, C.paper('', 110, 80)) }, ...o }, x: 3.9, z: -7.6, yaw: 15 });
  SH.c117 = (t, lf) => ({ set: 'school', cam: mv([-2.4, 1.7, 5.5], [-2.0, 1.75, 4.8], [2.2, 2.4, -8], [2.4, 3.0, -8], t, { lf, fov: 42 }),
    actors: [...crowd(t < 0.5 ? 'neutral' : 'doubt', [6, -2]).map((a) => ({ ...a, o: { ...a.o, gaze: t > 0.5 ? [0.3, -0.8] : undefined } })), teacher({ expr: t < 0.5 ? 'neutral' : 'doubt' })], dof: { cinf: 2 } });
  SH.c118 = (t, lf) => ({ set: 'school', state: { jet: JET({ y: lerp(26, 9, ease.out(t)), z: lerp(-9, -4.5, t), yaw: -70, gear: 1 }) }, shake: 0.6, cam: mv([3.2, 1.2, 1.5], [3.3, 1.15, 1.6], [9, 12, -5], [10, 8, -4], t, { lf, fov: 52, roll: -4 }), dof: { cinf: 0 } });
  const lawnKids = (expr) => [{ o: { ...CAST.friend, outfit: 'hoodie', top: '#e0571f', expr }, x: 1.9, z: 5.2, yaw: 134 }, { o: { ...CAST.teen_tee, top: '#2f5fa8', logo: undefined, hair: { style: 'curly', col: '#2a1b14' }, expr, arms: { R: R.point(1, 20) } }, x: 2.6, z: 4.4, yaw: 133 }];
  SH.c119 = (t, lf) => ({ set: 'school', state: { jet: JET({ y: lerp(5, 0, ease.out(seg(t, 0, 0.9))) }), papers: seg(t, 0.4, 1) * 0.3 }, shake: 0.8, cam: mv([2.0, 1.2, 8.0], [2.3, 1.22, 7.6], [6.5, 2.8, -4.5], [6.7, 2.7, -4.5], t, { lf, fov: 40 }),
    actors: [...crowd('shock', [11, -3.5]), ...lawnKids('shock')], dof: { cinf: 1 } });
  SH.c120 = (t, lf) => { const off = t > 0.42; return { set: 'school', state: { jet: JET(), papers: 0.3 + seg(t, 0, 1) * 0.7 }, shake: 1.0, cam: mv([4.15, 1.55, -5.45], [4.12, 1.55, -5.6], [3.9, 1.42, -7.6], [3.9, 1.45, -7.6], t, { lf, fov: 32 }),
    actors: [off ? { o: { ...CAST.teacher_wind, expr: 'shock', shockLines: Math.min(1, (t - 0.42) * 4), arms: { R: R.shrug(), L: R.shrug() } }, x: 3.9, z: -7.6, yaw: 15 } : teacher({ expr: 'worried', sway: 6 * Math.sin(lf * 0.5) })], dof: { cinf: 3 } }; };
  const onLadder = (yf) => { const lx = 1.57 - 0.3425 * yf; return { x: 7.882 + 0.5 * lx, z: -1.7 + 0.866 * lx, y: yf }; }; // JET() pose: x 11, z -3.5, yaw -60
  SH.c121 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true, nozzle: 90 }) }, cam: mv([4.6, 2.1, 3.6], [4.9, 2.05, 3.2], [8.6, 2.0, -0.5], [8.6, 1.9, -0.5], t, { lf, fov: 36 }),
    actors: [{ o: { ...CAST.teen, expr: 'smug', arms: { R: R.holdUp(1, CAN), L: { fwd: 60, out: 30, bend: 40, hand: 'grip' } }, busy: true }, ...onLadder(lerp(1.72, 1.0, ease.io(t))), yaw: 200, audit: false }], dof: { cinf: 2 } });
  SH.c122 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true }) }, cam: mv([7.15, 2.3, 1.45], [7.2, 2.3, 1.3], [8.5, 2.3, -0.64], [8.5, 2.31, -0.64], t, { lf, fov: 30 }),
    actors: [{ o: { ...CAST.teen, expr: 'smug', arms: { R: R.holdUp(1, CAN) }, busy: true }, ...onLadder(1.0), yaw: 210, lookCam: 0.5, audit: false }], dof: { cinf: 3 } });
  SH.c123 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true }) }, cam: mv([6.1, 1.75, -4.2], [5.8, 1.75, -4.4], [1.4, 1.35, -7.3], [1.2, 1.35, -7.4], t, { lf, fov: 40 }),
    actors: [...crowd('shock', [8.6, -0.44]), { o: { ...CAST.teacher_wind, expr: 'wince', arms: { R: R.shrug(), L: R.shrug() } }, x: 3.9, z: -7.6, yaw: 60 }], dof: { cinf: 2 } });
  SH.c124 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true }) }, cam: mv([1.8, 1.25, 5.4], [2.6, 1.3, 4.4], [10, 2.2, -3.5], [10, 2.3, -3.5], t, { lf, fov: 42 }), caption: cap('HARRIER FIGHTER', seg(t, 0.1, 1.25), { sub: '7,000,000 PEPSI POINTS', size: 100 }),
    actors: [{ o: { ...CAST.teen, expr: 'smug', arms: { R: R.holdUp(1, CAN) }, busy: true }, ...onLadder(1.0), yaw: 200, audit: false }] });
  // reactions: viewers laugh; the plan worked
  SH.c125 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: mv([2.4, 1.38, 0.55], [2.35, 1.38, 0.42], [0.5, 1.0, -0.5], [0.5, 1.02, -0.5], t, { lf, fov: 40 }),
    actors: [{ o: { ...CAST.friend, expr: 'laugh', crouch: 50, nod: 6 * Math.sin(lf * 0.6) }, x: 0.52, z: -0.1, yaw: 90 }, { o: { ...kids[1], expr: 'laugh', crouch: 50, nod: 5 * Math.sin(lf * 0.55 + 1) }, x: 0.5, z: -0.9, yaw: 85 }], dof: { cinf: 2 } });
  SH.c126 = (t, lf) => ({ set: 'hq', state: { banner: 1 }, cam: mv([0.25, 1.5, -1.45], [0.3, 1.49, -1.6], [0.85, 1.3, -3.35], [0.85, 1.31, -3.35], t, { lf, fov: 32 }),
    actors: [{ o: { ...CAST.spokesman, expr: 'smug', arms: { R: AK(t, 1, [[0.15, R.rest()], [0.45, { fwd: 45, out: 20, bend: 85, tw: 10, hand: 'thumbs' }, ease.back]]) }, busy: true }, x: 0.85, z: -3.35, yaw: -10, lookCam: 0.5 }], dof: { cinf: 4 } });
  return SH;
}
