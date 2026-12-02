// Part 2 of the Pepsi video: CH2 (the kid who did the math) to END. Shot ids: c2* = CH2, c3* = CH3, c4* = CH4,
// c5* = CH5, c6* = CH6, c7* = END. Cut times come from tools/potong.py (anchored on the VO words).
import * as M from './motion.js';
import { armFK } from './cast2.js';
import { CAST } from './castlist.js';

export function partTwo(C, SH) {
  const { clamp, lerp, ease, key } = M;
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const L3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
  const hh = (lf, a = 0.008) => [Math.sin(lf * 0.031) * a, Math.sin(lf * 0.047 + 1) * a * 0.7, 0];
  const mv = (p0, p1, l0, l1, t, o = {}) => { const e = (o.ease || ease.sm)(t), d = hh(o.lf || 0, o.hand ?? 0.008); return { pos: L3(p0, p1, e).map((v, i) => v + d[i]), look: L3(l0, l1, e), fov: lerp(o.fov0 || o.fov || 36, o.fov1 || o.fov || 36, e), roll: o.roll || 0 }; };
  const aim = (pos, tgt, fov, u = 0, v = 0) => { const d = [tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]], L = Math.hypot(...d), yaw = Math.atan2(d[0], d[2]), pit = Math.asin(d[1] / L), tv = Math.tan(fov * Math.PI / 360);
    const y2 = yaw + Math.atan(u * tv * 16 / 9), p2 = pit - Math.atan(v * tv); return [pos[0] + Math.sin(y2) * Math.cos(p2) * L, pos[1] + Math.sin(p2) * L, pos[2] + Math.cos(y2) * Math.cos(p2) * L]; };
  const mvA = (p0, p1, g0, g1, t, o) => mv(p0, p1, aim(p0, g0, o.fov, o.u || 0, o.v || 0), aim(p1, g1, o.fov, o.u || 0, o.v || 0), t, o);
  const R = M.ARM, AK = (t, s, K) => M.armKeys(armFK, t, s, K);
  const cap = (text, t, o = {}) => ({ text, k: seg(t, 0.06, 1.15), size: 80, ...o });
  const CAN = C.can('#1f4fa0', 'PEPSI'), CATALOG = C.paper('PEPSI STUFF', 130, 90, '#dfe8f6'), ENV = C.envelope('#efe6cf'), LETTER = C.paper('', 100, 130, '#fbf8ee');
  const WALLET = C.paper('', 86, 56, '#5a3a24'), COUPON = C.paper('FREE PEPSI', 120, 60, '#fbf8ee'), PAPERS = C.paper('', 120, 150, '#f4f1e8');
  const MIC = (g, x, y) => { g.fillStyle = '#1c120e'; g.fillRect(x - 7, y - 96, 14, 100); g.beginPath(); g.arc(x, y - 104, 19, 0, 7); g.fill(); g.fillStyle = '#5f676f'; g.beginPath(); g.arc(x, y - 104, 13, 0, 7); g.fill(); };
  const J = CAST.john, F = CAST.friend, T = CAST.todd;
  const oldJohn = { ...CAST.john, hair: { style: 'short', col: '#d9d4cc' }, lines: 3, glasses: true, stubble: 0.03 };
  const prof = { ...CAST.teacher, outfit: 'jacket', top: '#5a4a3a', top2: '#e8e0c8', tie: '#1f3d7a' };
  const reporter = { ...CAST.mailroom, hat: undefined, outfit: 'jacket', top: '#4a5a6a', top2: '#e8e0c8' };
  const kids = [
    { ...CAST.friend, outfit: 'tee', top: '#c42b22' }, { ...CAST.mailroom, outfit: 'hoodie', top: '#2f5fa8' },
    { ...CAST.teen_tee, top: '#5d7d4a', logo: undefined, hair: { style: 'short', col: '#6b4a2e' } },
    { ...CAST.clerk, build: 1, outfit: 'tee', top: '#e0b020', glasses: false, nametag: false, hair: { style: 'long', col: '#2a1b14' } }];
  const juryKids = [{ ...CAST.teen }, { ...kids[3] }, { ...kids[0], glasses: 'shades' }, { ...kids[2] }];
  const studs = [{ ...CAST.john_lawyer, outfit: 'hoodie', top: '#7a3e8a' }, { ...CAST.friend, outfit: 'tee', top: '#e0b020' }, { ...CAST.mailroom, hat: undefined, outfit: 'hoodie', top: '#3d6b4a' },
    { ...CAST.clerk, glasses: false, nametag: false, outfit: 'tee', top: '#c42b22', hair: { style: 'long', col: '#6b4a2e' } }, { ...CAST.pepsi_lawyer, outfit: 'tee', top: '#2f5fa8' }, { ...CAST.teen_tee, logo: undefined, top: '#f2efe6', glasses: true }];

  // ---------------- flat (John's apartment) ----------------
  const deskSt = (o = {}) => ({ labels: 15, item: '', pts: '', ...o });
  const SEAT_J = [0.5, -0.75], SEAT_F = [0.5, 0.15];
  const sit = (o, xz, yaw = 90, more = {}) => ({ o: { crouch: 50, ...o }, x: xz[0], z: xz[1], yaw, ...more });
  const couchWide = (t, lf) => mvA([2.3, 1.22, -0.15], [2.22, 1.21, -0.2], [0.5, 1.12, -0.3], [0.5, 1.12, -0.3], t, { lf, fov: 40 });
  const johnCU = (t, lf) => mvA([1.55, 1.27, -1.0], [1.47, 1.27, -0.96], [0.5, 1.3, -0.75], [0.5, 1.3, -0.75], t, { lf, fov: 30, v: 0.1 });
  const friendCU = (t, lf) => mvA([1.55, 1.27, 0.42], [1.47, 1.27, 0.38], [0.5, 1.3, 0.15], [0.5, 1.3, 0.15], t, { lf, fov: 30, v: 0.1 });
  const atDesk = (t, lf, u = 0.22) => mvA([0.55, 1.32, -0.15], [0.42, 1.31, -0.45], [-0.3, 1.39, -2.25], [-0.3, 1.39, -2.25], t, { lf, fov: 36, u, v: 0.28 });
  const JD = [-0.3, -2.25];
  const ins = { // desk inserts
    labels: (t, lf) => mv([-1.57, 1.22, -2.5], [-1.55, 1.12, -2.58], [-1.55, 0.78, -2.9], [-1.55, 0.78, -2.9], t, { lf, fov: 30, hand: 0.004 }),
    form: (t, lf) => mv([-1.22, 1.16, -2.46], [-1.26, 1.05, -2.56], [-1.3, 0.78, -2.82], [-1.31, 0.78, -2.82], t, { lf, fov: 32, hand: 0.004 }),
    item: (t, lf) => mv([-1.311, 0.95, -2.71], [-1.312, 0.91, -2.73], [-1.314, 0.7825, -2.806], [-1.314, 0.7825, -2.806], t, { lf, fov: 26, hand: 0.002 }),
    fine: (t, lf) => mv([-1.29, 0.96, -2.6], [-1.29, 0.91, -2.64], [-1.29, 0.783, -2.765], [-1.29, 0.783, -2.765], t, { lf, fov: 26, hand: 0.002 }),
    check: (t, lf) => mv([-0.95, 0.98, -2.5], [-0.97, 0.94, -2.53], [-0.99, 0.783, -2.66], [-0.99, 0.783, -2.66], t, { lf, fov: 26, hand: 0.003 }),
    calc: (t, lf) => mv([-0.86, 1.02, -2.64], [-0.88, 0.98, -2.68], [-0.915, 0.8, -2.88], [-0.915, 0.8, -2.88], t, { lf, fov: 26, hand: 0.003 }),
    env: (t, lf) => mv([-1.78, 1.12, -2.38], [-1.75, 1.02, -2.48], [-1.75, 0.78, -2.76], [-1.7, 0.78, -2.78], t, { lf, fov: 34, hand: 0.004 }),
    doc: (t, lf) => mv([-1.24, 1.12, -2.5], [-1.26, 1.04, -2.58], [-1.28, 0.783, -2.83], [-1.28, 0.783, -2.83], t, { lf, fov: 30, hand: 0.003 }),
  };
  const D = (name, st = {}, extra = {}) => (t, lf) => ({ set: 'flat', state: deskSt(st), cam: ins[name](t, lf), dof: { cinf: 4 }, ...(typeof extra === 'function' ? extra(t) : extra) });
  const tvCU = (t, lf) => mv([2.02, 0.84, -0.42], [2.16, 0.81, -0.42], [2.647, 0.76, -0.42], [2.647, 0.76, -0.42], t, { lf, fov: 34, hand: 0.003 });
  const tvFill = (t, lf) => mv([2.24, 0.78, -0.42], [2.3, 0.77, -0.42], [2.647, 0.76, -0.42], [2.647, 0.76, -0.42], t, { lf, fov: 30, hand: 0.002 });
  const tvSmall = (t, lf) => mv([2.36, 0.64, -0.42], [2.44, 0.625, -0.42], [2.647, 0.61, -0.42], [2.647, 0.61, -0.42], t, { lf, fov: 26, hand: 0.001 });
  const TV = (mode, cam = tvCU, o = {}) => (t, lf) => ({ set: 'flat', state: deskSt({ tv: typeof mode === 'function' ? mode(t) : mode }), cam: cam(t, lf), dof: { cinf: 2 }, ...o, caption: o.caption ? o.caption(t) : undefined });
  const PAD = [2.523, 1.25, -2.42];
  const fcCU = (t, lf, dy = 0) => mvA([1.3, 1.3 + dy, -1.1], [1.36, 1.3 + dy, -1.18], [PAD[0], PAD[1] + dy, PAD[2]], [PAD[0], PAD[1] + dy, PAD[2]], t, { lf, fov: 34 });
  const FC = (chart, n = 9, o = {}) => (t, lf) => ({ set: 'flat', state: deskSt({ chart, chartN: typeof n === 'function' ? n(t) : n }), cam: fcCU(t, lf, o.dy || 0), dof: { cinf: 2 }, caption: o.caption ? o.caption(t) : undefined });
  const calCU = (t, lf) => mv([0.95, 1.86, -2.55], [0.95, 1.9, -2.72], [0.95, 1.95, -3.47], [0.95, 1.95, -3.47], t, { lf, fov: 30 });
  const presenter = (o = {}) => ({ o: { ...J, expr: 'smile', arms: { R: R.point(1, 15) }, ...o }, x: 1.72, z: -2.62, yaw: 30 });
  const toddWatch = (o = {}) => ({ o: { ...T, expr: 'doubt', arms: { L: R.cross(-1), R: R.cross(1) }, ...o }, x: 0.55, z: -1.45, yaw: 116 });
  const chartWide = (t, lf) => mvA([-0.35, 1.5, 0.55], [-0.2, 1.5, 0.3], [1.9, 1.2, -2.3], [1.9, 1.2, -2.3], t, { lf, fov: 40 });

  // ---------------- other sets ----------------
  const walker = (o, t, a, b) => { const w = M.walk(t, 0, 1, a, b, {}); return { o: { expr: 'smile', ...o }, x: w.x, z: w.z, gait: w }; };
  const JET = (o = {}) => ({ x: 11, y: 0, z: -3.5, yaw: -60, nozzle: 90, gear: 1, ...o });
  const onLadder = (yf) => { const lx = 1.57 - 0.3425 * yf; return { x: 7.882 + 0.5 * lx, z: -1.7 + 0.866 * lx, y: yf }; };
  const crowd = (expr = 'shock', look = [9, -3]) => [
    { o: { ...kids[0], expr }, x: 1.0, z: -6.8, lookAt: look }, { o: { ...kids[1], expr }, x: 2.0, z: -7.6, lookAt: look },
    { o: { ...kids[2], expr }, x: -0.6, z: -7.4, lookAt: look }, { o: { ...kids[3], expr }, x: 0.2, z: -8.6, lookAt: look }];
  const jetHero = (t, lf) => mv([5.2, 0.6, 3.6], [5.6, 0.65, 3.1], [11, 2.6, -3.5], [11, 2.5, -3.5], t, { lf, fov: 40 });
  const jetSky = (t, lf, roll = -6) => mv([3.2, 1.2, 1.5], [3.3, 1.15, 1.6], [9, 14, -5], [10, 12, -4], t, { lf, fov: 50, roll });
  const capJet = (txt, sub) => (t) => cap(txt, t, { sub, size: 100 });
  const court = (o = {}) => ({ placard: 'UNITED STATES DISTRICT COURT', us: true, ...o });
  const judge = (k = 0, expr = 'stern', arms) => ({ o: { ...CAST.judge, expr, arms: arms || { R: R.bang(1, k, C.gavel) }, busy: true }, x: 0, z: -6.1, y: 0.75, audit: false });
  const courtWide = (t, lf) => mv([-1.6, 2.0, 1.5], [-1.2, 2.0, 0.6], [0, 1.9, -6], [0, 1.95, -6], t, { lf, fov: 36 });
  const judgeCU = (t, lf) => mv([0.4, 2.15, -3.0], [0.35, 2.12, -3.15], [0, 2.05, -6.1], [0, 2.06, -6.1], t, { lf, fov: 30 });
  const LT = [-2.9, -2.1], JT = [-2.2, -2.1], PT = [2.6, -2.1]; // John's lawyer, John (seated), Pepsi's lawyer
  const jSide = (t, lf, tgt = [-2.55, 1.3, -2.1]) => mvA([-1.2, 1.7, -4.3], [-1.3, 1.68, -4.15], tgt, tgt, t, { lf, fov: 34 });
  const pSide = (t, lf) => mvA([1.3, 1.7, -4.3], [1.4, 1.68, -4.15], [2.6, 1.35, -2.1], [2.6, 1.35, -2.1], t, { lf, fov: 32 });
  const johnSeat = (o = {}) => ({ o: { ...J, crouch: 50, ...o }, x: JT[0], z: JT[1], yaw: 180 });
  const jLawyer = (o = {}) => ({ o: { ...CAST.john_lawyer, ...o }, x: LT[0], z: LT[1], yaw: 180 });
  const pLawyer = (o = {}) => ({ o: { ...CAST.pepsi_lawyer, ...o }, x: PT[0], z: PT[1], yaw: 180 });
  const mapCam = (t, lf) => mv([2.75, 2.25, -0.6], [2.65, 2.15, -0.75], [1.35, 0.92, -1.6], [1.35, 0.92, -1.6], t, { lf, fov: 40 });
  const spokes = (o = {}) => ({ o: { ...CAST.spokesman, ...o }, x: 0.85, z: -3.35, yaw: 0, lookCam: 0.3 });
  const spokesCU = (t, lf) => mvA([0.55, 1.45, -1.35], [0.6, 1.44, -1.5], [0.85, 1.39, -3.35], [0.85, 1.39, -3.35], t, { lf, fov: 32, v: 0.12 });
  const mtn = { // mountain cameras
    camp: (t, lf) => mvA([-0.6, 1.5, 3.2], [-0.3, 1.5, 2.8], [3.6, 1.0, -4.6], [3.6, 1.0, -4.6], t, { lf, fov: 40 }),
    walk: (t, lf) => mvA([2.6, 1.3, 1.2], [2.6, 1.32, 0.6], [-0.5, 1.2, -4.0], [-0.5, 1.2, -4.6], t, { lf, fov: 38 }),
    summit: (t, lf) => mvA([-3.4, 1.4, -3.8], [-3.6, 1.45, -4.2], [-7, 3.6, -9], [-7, 3.7, -9], t, { lf, fov: 38 }),
    giant: (t, lf) => mv([0, 1.6, 8], [0, 1.7, 6.5], [0, 230, -650], [0, 245, -650], t, { lf, fov: 52 }),
    sign: (t, lf) => mvA([-1.2, 1.45, 1.0], [-1.35, 1.45, 0.7], [-3.4, 1.35, -2.2], [-3.4, 1.35, -2.2], t, { lf, fov: 38, u: 0.15 }),
  };
  const lawnWide = (t, lf) => mvA([9.5, 2.2, 13], [8.8, 2.1, 12.2], [1.0, 1.6, -3.0], [1.0, 1.6, -3.0], t, { lf, fov: 42 });
  const briefCU = (t, lf) => mvA([0.35, 1.32, 0.6], [0.32, 1.32, 0.35], [0, 1.39, -2.75], [0, 1.39, -2.75], t, { lf, fov: 32, v: 0.1 });
  const officer = (o = {}) => ({ o: { ...CAST.officer, expr: 'stern', ...o }, x: 0, z: -2.75, yaw: 0, lookCam: 0.3 });
  const ROWS = [0, 1, 2, 3, 4].map((r) => ({ y: r * 0.32, z: -3.2 + r * 1.25 + 0.05 }));
  const students = (expr = 'neutral', facing = 180, k0 = 0) => ROWS.slice(0, 4).flatMap((r, i) => [-3.4, -0.9, 1.6, 3.9].slice(0, i % 2 ? 3 : 4).map((x, j) => ({ o: { ...studs[(i * 3 + j + k0) % studs.length], expr, crouch: 50, arms: { R: R.type(1, i + j), L: R.type(-1, i * 2 + j) } }, x: x + (i % 2) * 0.6, z: r.z, y: r.y, yaw: facing, audit: false }))).slice(0, 12);

  // ================= CH2 — THE KID WHO DID THE MATH =================
  SH.c201 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: johnCU(t, lf), caption: cap('JOHN LEONARD, 21', t, { size: 70, x: 0.68 }), actors: [sit({ ...J, expr: 'neutral' }, SEAT_J), sit({ ...F, expr: 'laugh', nod: 6 * Math.sin(lf * 0.6) }, SEAT_F, 92)], dof: { cinf: 3 } });
  SH.c202 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: atDesk(t, lf), caption: cap('BUSINESS STUDENT', t, { size: 70, x: 0.32 }), actors: [{ o: { ...J, expr: 'thinking', gaze: [0, 0.7], arms: { R: R.read(1, C.paper('BUSINESS', 130, 100, '#2a3a2a')), L: R.read(-1) }, busy: true }, x: JD[0], z: JD[1], yaw: 20 }], dof: { cinf: 3 } });
  SH.c203 = (t, lf) => ({ set: 'mountain', cam: mtn.walk(t, lf), caption: cap('CLIMBING GUIDE', t, { size: 70, x: 0.7 }), actors: [walker(CAST.john_climb, t, [-1.5, -3.5], [-0.2, -3.7]), walker(CAST.climber, t, [-3.0, -4.4], [-1.7, -4.6])], dof: { cinf: 1 } });
  SH.c204 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: mvA([1.5, 1.27, -0.88], [1.42, 1.27, -0.84], [0.5, 1.32, -0.75], [0.5, 1.32, -0.75], t, { lf, fov: 24, v: 0.05 }), actors: [sit({ ...J, expr: 'deadpan' }, SEAT_J), sit({ ...F, expr: 'laugh', nod: 6 * Math.sin(lf * 0.6) }, SEAT_F, 92)], dof: { cinf: 4 } });
  SH.c205 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: couchWide(t, lf), actors: [sit({ ...J, expr: 'thinking' }, SEAT_J, 75), sit({ ...F, expr: 'smile', arms: { R: R.hold(1, CAN) } }, SEAT_F, 105)], dof: { cinf: 2 } });
  SH.c206 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: friendCU(t, lf), actors: [sit({ ...F, expr: 'grin', arms: { R: R.holdUp(1, CAN) } }, SEAT_F, 70), sit({ ...J, expr: 'thinking' }, SEAT_J)], dof: { cinf: 3 } });
  SH.c207 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: mv([2.2, 0.75, 0.35], [2.15, 0.72, 0.25], [1.7, 0.47, -0.42], [1.7, 0.47, -0.42], t, { lf, fov: 30 }), dof: { cinf: 3 } });
  SH.c208 = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), actors: [judge(0, 'thinking', { R: R.holdUp(1, C.calculator), L: R.rest() })], dof: { cinf: 4 } });
  SH.c209 = D('calc', { calc: '7000000' }, (t) => ({ caption: cap('7,000,000 POINTS', t, { size: 76 }) }));
  SH.c210 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: johnCU(t, lf), actors: [sit({ ...J, expr: t < 0.5 ? 'neutral' : 'wince', arms: { R: AK(t, 1, [[0.1, R.hold(1, CAN)], [0.4, { ik: [40, 330, 150], pole: [1, 0.7, -0.1], hand: 'grip', prop: CAN }, ease.io], [0.9, { ik: [40, 330, 150], pole: [1, 0.7, -0.1], hand: 'grip', prop: CAN }]]) }, busy: true }, SEAT_J)], dof: { cinf: 3 } });
  SH.c211 = (t, lf) => ({ set: 'flat', state: deskSt({ cal: 'DAY 1' }), cam: calCU(t, lf), caption: cap('190 POINTS A DAY', t, { size: 80 }), dof: { cinf: 2 } });
  SH.c212 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad', cal: '2096' }), cam: couchWide(t, lf), caption: cap('FOR 100 YEARS', t, { size: 90 }), actors: [sit({ ...oldJohn, expr: 'deadpan', arms: { R: R.hold(1, CAN) } }, SEAT_J, 80)], dof: { cinf: 2 } });
  SH.c213 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: johnCU(t, lf), actors: [sit({ ...J, expr: 'doubt', arms: { R: AK(t, 1, [[0.05, R.holdUp(1, CAN)], [0.6, R.rest(), ease.io]]) } }, SEAT_J)], dof: { cinf: 3 } });
  SH.c214 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: atDesk(t, lf, 0.15), actors: [{ o: { ...J, expr: 'thinking', arms: { R: AK(t, 1, [[0.1, R.rest()], [0.55, R.read(1, CATALOG), ease.io]]), L: AK(t, -1, [[0.2, R.rest()], [0.6, R.read(-1), ease.io]]) }, busy: true }, x: JD[0], z: JD[1], yaw: 20 }], dof: { cinf: 3 } });
  SH.c215 = D('fine', {}, {});
  SH.c216 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mvA([0.1, 1.45, -0.9], [0.05, 1.45, -1.05], [-0.3, 1.5, -2.25], [-0.3, 1.5, -2.25], t, { lf, fov: 40, u: 0.25, v: 0.05 }), actors: [{ o: { ...J, expr: 'thinking', gaze: [0, 0.7], arms: { R: R.read(1, CATALOG), L: R.read(-1) }, busy: true }, x: JD[0], z: JD[1], yaw: 25 }], dof: { cinf: 2 } });
  SH.c217 = D('form', {}, {});
  SH.c218 = D('fine', { hl: 2 }, {});
  SH.c219 = D('labels', {}, (t) => ({ caption: cap('15 REAL POINTS', t) }));
  SH.c220 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mvA([0.15, 1.42, -1.25], [0.1, 1.42, -1.35], [-0.3, 1.39, -2.25], [-0.3, 1.39, -2.25], t, { lf, fov: 30, u: 0.1, v: 0.1 }), actors: [{ o: { ...J, expr: t < 0.4 ? 'thinking' : 'shock', arms: { R: R.read(1, CATALOG), L: R.read(-1) }, busy: true }, x: JD[0], z: JD[1], yaw: 25 }], dof: { cinf: 3 } });
  SH.c221 = D('fine', { hl: 2 }, {});
  SH.c222 = D('fine', { hl: 2 }, (t) => ({ caption: cap('10¢ A POINT', t, { size: 96 }) }));
  SH.c223 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mvA([0.0, 1.42, -1.45], [-0.03, 1.42, -1.52], [-0.3, 1.39, -2.25], [-0.3, 1.39, -2.25], t, { lf, fov: 28, v: 0.08 }), actors: [{ o: { ...J, expr: 'grin', arms: { R: R.read(1, CATALOG), L: R.read(-1) }, busy: true }, x: JD[0], z: JD[1], yaw: 22 }], dof: { cinf: 4 } });
  SH.c224 = D('calc', {}, (t) => ({ state: deskSt({ calc: t < 0.5 ? '7000000' : 'x 0.10' }) }));
  SH.c225 = D('calc', { calc: '700000.' }, (t) => ({ caption: cap('$700,000', t, { size: 110, bg: '#c9f0c9' }) }));
  SH.c226 = (t, lf) => ({ set: 'school', state: { jet: JET({ y: 16, z: -6, yaw: -80, gear: 0, nozzle: 0 }) }, cam: jetSky(t, lf), caption: cap('U.S. MARINES', t, { size: 80 }) });
  SH.c227 = (t, lf) => ({ set: 'school', state: { jet: JET() }, cam: jetHero(t, lf), caption: cap('TENS OF MILLIONS', t, { size: 80 }) });
  SH.c228 = (t, lf) => ({ set: 'school', state: { jet: JET() }, cam: mv([6.2, 1.0, 4.6], [6.6, 1.0, 4.1], [11, 2.2, -3.5], [11, 2.1, -3.5], t, { lf, fov: 36 }), caption: cap('$23,000,000', t, { size: 110, bg: '#c9f0c9', sub: 'VALUE USED IN COURT' }) });
  SH.c229 = (t, lf) => ({ set: 'flat', state: deskSt({ chart: 'compare' }), cam: chartWide(t, lf), actors: [presenter({ expr: 'smug' })], dof: { cinf: 2 } });
  SH.c230 = FC('compare', 9, { dy: 0.15 });
  SH.c231 = FC('compare', 9, { dy: -0.25 });
  SH.c232 = TV('ad', tvCU, {});
  SH.c233 = TV('ad', tvFill, {});
  SH.c234 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mvA([0.0, 1.38, -1.25], [-0.05, 1.38, -1.35], [-0.3, 1.2, -2.25], [-0.3, 1.2, -2.25], t, { lf, fov: 34, v: -0.05 }), actors: [{ o: { ...J, expr: 'wince', arms: { R: R.holdUp(1, WALLET), L: R.shrug() }, busy: true }, x: JD[0], z: JD[1], yaw: 22 }], dof: { cinf: 3 } });
  SH.c235 = (t, lf) => ({ set: 'mountain', cam: mtn.walk(t, lf), actors: [walker(CAST.john_climb, t, [-1.4, -3.5], [-0.1, -3.7]), walker(CAST.todd_climb, t, [-2.8, -4.2], [-1.5, -4.4])], dof: { cinf: 1 } });
  SH.c236 = (t, lf) => ({ set: 'mountain', cam: mtn.camp(t, lf), actors: [{ o: { ...CAST.todd_climb, expr: 'smile', arms: { R: R.wave(1, lf * 0.3) } }, x: 3.6, z: -3.4, yaw: -30 }, { o: { ...CAST.john_climb, expr: 'smile' }, x: 1.6, z: -2.0, yaw: 130 }], dof: { cinf: 1 } });
  SH.c237 = (t, lf) => ({ set: 'mountain', cam: mvA([2.3, 1.45, -1.4], [2.25, 1.45, -1.55], [3.6, 1.39, -3.4], [3.6, 1.39, -3.4], t, { lf, fov: 30, u: -0.25, v: 0.1 }), caption: cap('TODD HOFFMAN', t, { size: 80, x: 0.7 }), actors: [{ o: { ...CAST.todd_climb, expr: 'smile' }, x: 3.6, z: -3.4, yaw: -30, lookCam: 0.4 }], dof: { cinf: 2 } });
  SH.c238 = (t, lf) => ({ set: 'po_ext', cam: mvA([-0.6, 1.45, 6.4], [-0.75, 1.45, 6.1], [1.2, 1.3, 3.6], [1.2, 1.3, 3.6], t, { lf, fov: 36, u: -0.2 }), caption: cap('BUSINESSMAN', t, { size: 70, x: 0.7 }), actors: [{ o: { ...T, expr: 'smile' }, x: 1.2, z: 3.6, yaw: 210, lookCam: 0.3 }], dof: { cinf: 2 } });
  SH.c239 = (t, lf) => ({ set: 'po_ext', cam: mvA([3.6, 1.3, 7.4], [3.9, 1.3, 7.2], [7.0, 1.0, 3.4], [7.0, 1.0, 3.4], t, { lf, fov: 38 }), caption: cap('CARS', t, { size: 90, x: 0.32 }), actors: [{ o: { ...T, expr: 'smug', arms: { R: R.present() } }, x: 6.2, z: 4.6, yaw: 200 }], dof: { cinf: 1 } });
  SH.c240 = (t, lf) => ({ set: 'lawn', state: { jet: false, sign: true, sold: t > 0.35 }, cam: mvA([-3.8, 1.5, 8.6], [-4.1, 1.5, 8.2], [-6.9, 1.2, 3.8], [-6.9, 1.2, 3.8], t, { lf, fov: 38 }), caption: cap('REAL ESTATE', t, { size: 80, x: 0.68 }), actors: [{ o: { ...T, expr: 'smug', arms: { L: R.present() } }, x: -6.2, z: 4.6, yaw: 160 }], dof: { cinf: 1 } });
  SH.c241 = (t, lf) => ({ set: 'mountain', cam: mtn.summit(t, lf), actors: [{ o: { ...CAST.todd_climb, expr: 'excited', arms: { L: R.cheer(), R: R.cheer() } }, x: -7.1, z: -8.9, y: 2.42, yaw: 40, audit: false }], dof: { cinf: 1 } });
  SH.c242 = (t, lf) => ({ set: 'flat', state: deskSt({ chart: 'plan', chartN: 0 }), cam: chartWide(t, lf), actors: [presenter({ expr: 'excited' }), toddWatch()], dof: { cinf: 2 } });
  SH.c243 = FC('plan', 1);
  SH.c244 = (t, lf) => ({ set: 'flat', state: deskSt({ chart: 'plan', chartN: 1 }), cam: mvA([0.1, 1.42, -0.2], [0.15, 1.42, -0.35], [0.55, 1.39, -1.45], [0.55, 1.39, -1.45], t, { lf, fov: 30, v: 0.1 }), actors: [toddWatch({ expr: t < 0.5 ? 'doubt' : 'thinking', arms: { R: R.chin(1) } })], dof: { cinf: 3 } });
  SH.c245 = (t, lf) => ({ set: 'school', state: { jet: JET({ x: lerp(-30, 30, t), y: 18, z: -4, yaw: 90, gear: 0, nozzle: 0, roll: -10 }) }, shake: 0.4, cam: mv([0, 1.6, 8], [0.4, 1.6, 7.6], [lerp(-20, 22, t), 14, -4], [lerp(-14, 26, t), 15, -4], t, { lf, fov: 46 }), caption: cap('AIR SHOWS', t, { size: 100 }), actors: crowd('excited', [0, 10]) });
  SH.c246 = (t, lf) => ({ set: 'school', state: { jet: JET({ y: 14, z: -8, yaw: -100, gear: 0, nozzle: 0, roll: lerp(-50, 40, ease.io(t)) }) }, cam: jetSky(t, lf, 8), caption: cap('THRILL RIDES', t, { size: 100 }) });
  SH.c247 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true }) }, cam: mvA([6.0, 1.45, 3.0], [6.25, 1.45, 2.7], [8.0, 1.39, 0.6], [8.0, 1.39, 0.6], t, { lf, fov: 38, u: -0.15 }), caption: cap('PUBLICITY', t, { size: 100, x: 0.68 }), actors: [{ o: { ...J, expr: 'grin', arms: { R: R.point(1, 25) } }, x: 8.0, z: 0.6, yaw: 230, lookCam: 0.6 }, { o: { ...reporter, expr: 'excited', arms: { R: R.holdUp(1, MIC) }, busy: true }, x: 7.0, z: 1.6, yaw: 120 }], dof: { cinf: 2 } });
  SH.c248 = (t, lf) => ({ set: 'flat', state: deskSt({ chart: 'plan', chartN: 5 }), cam: mvA([0.1, 1.42, -0.2], [0.15, 1.42, -0.35], [0.55, 1.39, -1.45], [0.55, 1.39, -1.45], t, { lf, fov: 30, v: 0.1 }), actors: [toddWatch({ expr: 'doubt', arms: { L: R.cross(-1), R: R.cross(1) } })], dof: { cinf: 3 } });
  SH.c249 = (t, lf) => ({ set: 'flat', state: deskSt({ chart: 'plan', chartN: 5 }), cam: mvA([0.6, 1.42, -0.95], [0.7, 1.42, -1.05], [1.72, 1.39, -2.62], [1.72, 1.39, -2.62], t, { lf, fov: 30, v: 0.1, u: -0.15 }), actors: [presenter({ expr: 'smug', arms: { R: R.point(1, 0) } })], dof: { cinf: 3 } });
  SH.c250 = (t, lf) => ({ set: 'flat', state: deskSt({ chart: 'plan', chartN: 5 }), cam: mvA([0.1, 1.4, 0.0], [0.2, 1.4, -0.15], [1.1, 1.2, -2.0], [1.1, 1.2, -2.0], t, { lf, fov: 36 }), actors: [{ o: { ...J, expr: 'grin', arms: { R: { fwd: 60, out: 10, bend: 20, tw: 0, hand: 'open' } } }, x: 1.45, z: -2.2, yaw: -110 }, { o: { ...T, expr: 'smile', arms: { R: { fwd: 60, out: 10, bend: 20, tw: 0, hand: 'open' } } }, x: 0.7, z: -1.95, yaw: 70 }], dof: { cinf: 2 } });
  SH.c251 = FC('investors', 9, { caption: (t) => cap('5 INVESTORS', t, { size: 90 }) });

  // ================= CH3 — THE CHECK =================
  SH.c301 = (t, lf) => ({ set: 'po_ext', cam: mv([-2.0, 1.7, 9.6], [-1.6, 1.7, 8.8], [0.2, 2.4, -4], [-0.1, 2.3, -4], t, { lf, fov: 40 }), caption: t > 0.3 ? cap('MARCH 1996', (t - 0.3) / 0.7, { top: true, size: 70, bg: '#f4f1e8' }) : undefined, actors: [walker({ ...J, arms: { R: R.hold(1, ENV) } }, t, [-2.0, 0.4], [1.4, 0.4])], dof: { cinf: 2 } });
  SH.c302 = (t, lf) => ({ set: 'po_ext', cam: mvA([3.7, 1.25, 1.7], [3.6, 1.25, 1.55], [2.6, 1.15, -0.1], [2.6, 1.15, -0.1], t, { lf, fov: 30 }), actors: [{ o: { ...J, expr: 'smile', arms: { R: AK(t, 1, [[0.1, R.hold(1, ENV)], [0.5, R.holdUp(1, ENV), ease.back], [0.75, R.holdUp(1)], [0.95, R.rest()]]) }, busy: true }, x: 2.05, z: 0.55, faceTo: [2.6, -0.1], cheat: 0.45 }], dof: { cinf: 3 } });
  SH.c303 = D('labels', { item: '1 HARRIER JET', pts: '7,000,000' }, (t) => ({ caption: cap('15 LABELS', t) }));
  SH.c304 = D('form', { item: '1 HARRIER JET', pts: '7,000,000' }, (t) => ({ caption: cap('1 ORDER FORM', t) }));
  SH.c305 = D('check', { item: '1 HARRIER JET', pts: '7,000,000' }, (t) => ({ caption: cap('$700,008.50', t, { size: 96, bg: '#c9f0c9' }) }));
  SH.c306 = D('fine', { hl: 3, item: '1 HARRIER JET', pts: '7,000,000' }, (t) => ({ caption: cap('+ SHIPPING & HANDLING', t, { size: 64 }) }));
  SH.c307 = D('env', { stamps: true }, {});
  SH.c308 = (t, lf) => ({ set: 'po', state: { weight: '3.9' }, cam: mvA([0.45, 1.3, -2.6], [0.47, 1.31, -2.72], [0.7, 1.39, -3.95], [0.7, 1.39, -3.95], t, { lf, fov: 38, v: 0.12 }), actors: [{ o: { ...CAST.clerk, expr: t < 0.4 ? 'deadpan' : 'doubt', arms: { R: R.holdUp(1, ENV) }, busy: true }, x: 0.7, z: -3.95, yaw: 0, lookCam: 0.3, audit: false }], dof: { cinf: 4 } });
  SH.c309 = (t, lf) => ({ set: 'flat', state: deskSt({ cal: 'MAR 1996' }), cam: mv([0.45, 1.45, -1.1], [0.55, 1.45, -1.3], [1.6, 1.45, -3.4], [1.6, 1.45, -3.4], t, { lf, fov: 40 }), actors: [{ o: { ...J, expr: 'neutral', arms: { L: R.pocket(-1), R: R.pocket(1) } }, x: 1.55, z: -2.85, yaw: 180 }], dof: { cinf: 2 } });
  SH.c310 = (t, lf) => ({ set: 'flat', state: deskSt({ cal: t < 0.35 ? 'APR 1996' : 'MAY 1996' }), cam: calCU(t, lf), caption: cap('6 WEEKS LATER', t, { size: 80 }), dof: { cinf: 2 } });
  SH.c311 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: atDesk(t, lf, 0.15), actors: [{ o: { ...J, expr: t < 0.5 ? 'excited' : 'thinking', arms: { R: R.read(1, LETTER), L: R.read(-1) }, busy: true }, x: JD[0], z: JD[1], yaw: 20 }], dof: { cinf: 3 } });
  SH.c312 = D('doc', { doc: 'reply' }, {});
  SH.c313 = TV('ad', tvCU, {});
  SH.c314 = D('check', { form: false }, (t) => ({ caption: cap('RETURNED', t, { size: 90, bg: '#f4c9c9' }) }));
  SH.c315 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mvA([0.0, 1.42, -1.45], [-0.03, 1.42, -1.52], [-0.3, 1.39, -2.25], [-0.3, 1.39, -2.25], t, { lf, fov: 28, v: 0.08 }), actors: [{ o: { ...J, expr: 'thinking', gaze: [0, 0.6], arms: { R: R.read(1, ENV), L: R.read(-1) }, busy: true }, x: JD[0], z: JD[1], yaw: 22 }], dof: { cinf: 4 } });
  SH.c316 = D('doc', { doc: 'coupons', form: false }, {});
  SH.c317 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mvA([0.15, 1.42, -1.25], [0.1, 1.42, -1.35], [-0.3, 1.39, -2.25], [-0.3, 1.39, -2.25], t, { lf, fov: 30, u: 0.1, v: 0.1 }), actors: [{ o: { ...J, expr: 'deadpan', arms: { R: R.holdUp(1, COUPON) }, busy: true }, x: JD[0], z: JD[1], yaw: 22 }], dof: { cinf: 3 } });
  SH.c318 = (t, lf) => ({ set: 'flat', state: deskSt(), cam: mvA([0.1, 1.42, -0.2], [0.15, 1.42, -0.35], [0.55, 1.39, -1.45], [0.55, 1.39, -1.45], t, { lf, fov: 30, v: 0.1 }), actors: [toddWatch({ expr: 'deadpan', arms: { R: R.hold(1, COUPON) } })], dof: { cinf: 3 } });
  SH.c319 = (t, lf) => ({ set: 'flat', state: deskSt({ form: false, labels: 0 }), cam: atDesk(t, lf, 0.2), actors: [{ o: { ...CAST.john_lawyer, expr: 'smug', arms: { R: R.read(1, LETTER), L: R.read(-1) }, busy: true }, x: JD[0], z: JD[1], yaw: 20 }], dof: { cinf: 3 } });
  SH.c320 = D('doc', { doc: 'law', form: false }, {});
  SH.c321 = (t, lf) => ({ set: 'hq', state: { banner: 1 }, cam: spokesCU(t, lf), actors: [spokes({ expr: t < 0.5 ? 'thinking' : 'laugh', arms: { R: R.read(1, LETTER), L: R.read(-1) }, busy: true })], dof: { cinf: 4 } });
  SH.c322 = (t, lf) => ({ set: 'hq', state: { banner: 1 }, cam: mvA([0.3, 1.5, -1.6], [0.35, 1.49, -1.72], [0.85, 1.39, -3.35], [0.85, 1.39, -3.35], t, { lf, fov: 30, u: -0.25, v: 0.1 }), caption: cap('NO REASONABLE PERSON...', t, { size: 64, x: 0.66 }), actors: [spokes({ expr: 'smug', arms: { R: R.point(1, 10) } })], dof: { cinf: 4 } });
  SH.c323 = (t, lf) => ({ set: 'court', state: court(), cam: courtWide(t, lf), dof: { cinf: 2 } });

  // ================= CH4 — WHO SUES WHO =================
  SH.c401 = (t, lf) => ({ set: 'court', state: court(), cam: mv([0, 2.6, 0.5], [0, 2.4, -0.6], [0, 1.5, -6], [0, 1.6, -6], t, { lf, fov: 40 }), actors: [judge(0, 'stern'), jLawyer({ expr: 'neutral' }), johnSeat({ expr: 'neutral' }), pLawyer({ expr: 'smug' })], dof: { cinf: 2 } });
  SH.c402 = (t, lf) => ({ set: 'court', state: court(), cam: jSide(t, lf, [-2.2, 1.25, -2.1]), actors: [johnSeat({ expr: 'doubt', arms: { R: R.shrug(), L: R.shrug() } }), jLawyer({ expr: 'neutral' })], dof: { cinf: 3 } });
  SH.c403 = (t, lf) => ({ set: 'hq', state: { banner: 0, courts: 0 }, cam: mapCam(t, lf), caption: cap('JULY 1996', t, { top: true, size: 70, bg: '#f4f1e8' }), dof: { cinf: 2 } });
  SH.c404 = (t, lf) => ({ set: 'court', state: court(), cam: pSide(t, lf), actors: [pLawyer({ expr: 'smug', arms: { R: R.present() } })], dof: { cinf: 3 } });
  SH.c405 = (t, lf) => ({ set: 'hq', state: { banner: 0, courts: ease.io(seg(t, 0.1, 0.8)) }, cam: mapCam(t, lf), dof: { cinf: 2 } });
  SH.c406 = (t, lf) => ({ set: 'court', state: court(), cam: jSide(t, lf, [-2.9, 1.4, -2.1]), caption: cap('BREACH OF CONTRACT', t, { size: 72, x: 0.64 }), actors: [jLawyer({ expr: 'stern', arms: { R: R.point(1, 10) } }), johnSeat({ expr: 'smug' })], dof: { cinf: 3 } });
  SH.c407 = (t, lf) => ({ set: 'court', state: court(), cam: jSide(t, lf, [-2.9, 1.4, -2.1]), caption: cap('FRAUD', t, { size: 100, x: 0.66 }), actors: [jLawyer({ expr: 'angry', arms: { R: R.chop(1, 0.6) } }), johnSeat({ expr: 'smug' })], dof: { cinf: 3 } });
  SH.c408 = TV('ad', tvCU, { caption: (t) => cap('MISLEADING ADVERTISING', t, { size: 70 }) });
  SH.c409 = (t, lf) => ({ set: 'hq', state: { banner: 0, courts: t * 3 }, cam: mapCam(t, lf), caption: cap('3 YEARS', t, { top: true, size: 70, bg: '#f4f1e8' }), dof: { cinf: 2 } });
  SH.c410 = (t, lf) => ({ set: 'hq', state: { banner: 0, courts: 1 + ease.io(seg(t, 0.1, 0.85)) }, cam: mv([1.95, 1.75, -0.6], [1.85, 1.7, -0.7], [1.38, 0.92, -1.55], [1.38, 0.92, -1.55], t, { lf, fov: 40 }), dof: { cinf: 2 } });
  SH.c411 = D('doc', { doc: 'dismissed', form: false, labels: 0 }, {});
  SH.c412 = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), actors: [judge(0, 'stern', { R: R.point(1, 0) })], dof: { cinf: 4 } });
  SH.c413 = (t, lf) => ({ set: 'court', state: court(), cam: jSide(t, lf, [-2.2, 1.3, -2.1]), caption: cap('≈ $88,000', t, { size: 100, bg: '#f4c9c9', x: 0.66 }), actors: [johnSeat({ expr: 'shock' }), jLawyer({ expr: 'worried' })], dof: { cinf: 3 } });
  SH.c414 = (t, lf) => ({ set: 'court', state: court(), cam: pSide(t, lf), actors: [pLawyer({ expr: 'smile', arms: { R: R.wave(1, lf * 0.25) } })], dof: { cinf: 3 } });
  SH.c415 = (t, lf) => ({ set: 'court', state: court(), cam: mvA([1.7, 1.5, -3.6], [1.75, 1.5, -3.5], [2.6, 1.39, -2.1], [2.6, 1.39, -2.1], t, { lf, fov: 30, v: 0.1 }), actors: [pLawyer({ expr: 'smug', arms: { R: R.point(1, 5) } })], dof: { cinf: 3 } });
  SH.c415b = (t, lf) => ({ set: 'court', state: court(), cam: jSide(t, lf, [-2.2, 1.3, -2.1]), actors: [johnSeat({ expr: 'deadpan' }), jLawyer({ expr: 'neutral' })], dof: { cinf: 3 } });
  SH.c416 = (t, lf) => ({ set: 'court', state: court(), cam: mvA([-1.5, 1.42, -3.6], [-1.55, 1.42, -3.5], [-2.2, 1.3, -2.1], [-2.2, 1.3, -2.1], t, { lf, fov: 30, v: 0.1 }), actors: [johnSeat({ expr: 'smug', arms: { R: R.point(1, 10) } })], dof: { cinf: 3 } });
  SH.c417 = (t, lf) => ({ set: 'school', state: { jet: JET() }, cam: mvA([5.6, 1.4, 3.2], [5.75, 1.4, 3.0], [7.0, 1.39, 1.6], [7.0, 1.39, 1.6], t, { lf, fov: 32, u: -0.2, v: 0.1 }), actors: [{ o: { ...reporter, expr: 'doubt', arms: { R: R.holdUp(1, MIC) }, busy: true }, x: 7.0, z: 1.6, yaw: 215, lookCam: 0.5 }], dof: { cinf: 2 } });
  SH.c418 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true }) }, cam: mvA([7.2, 3.3, 3.4], [7.35, 3.25, 3.1], [9.4, 2.9, 0.3], [9.4, 2.9, 0.3], t, { lf, fov: 34 }), actors: [{ o: { ...J, expr: 'grin', arms: { R: R.cheer() } }, ...onLadder(1.72), yaw: 210, audit: false }], dof: { cinf: 2 } });
  SH.c419 = (t, lf) => ({ set: 'school', state: { jet: JET() }, cam: mvA([5.4, 1.3, 2.8], [5.6, 1.3, 2.5], [7.2, 1.39, 0.9], [7.2, 1.39, 0.9], t, { lf, fov: 34, u: -0.25 }), caption: cap('A CIVILIAN?', t, { size: 90, x: 0.68 }), actors: [{ o: { ...J, expr: 'doubt', arms: { R: R.scratch(1, lf * 0.2) } }, x: 7.2, z: 0.9, yaw: 160, lookCam: 0.3 }], dof: { cinf: 2 } });
  SH.c420 = (t, lf) => ({ set: 'pentagon', cam: mv([-52, 40, 74], [-46, 35, 65], [0, 0, 0], [0, 1, 0], t, { lf, fov: 34, hand: 0.05 }), caption: cap('SEPTEMBER 1997', t, { size: 80 }) });
  SH.c421 = (t, lf) => ({ set: 'briefing', cam: briefCU(t, lf), caption: cap('NOT IN FLYING CONDITION', t, { size: 68 }), actors: [officer()], dof: { cinf: 3 } });
  SH.c422 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 0 }) }, cam: mv([6.6, 0.9, 3.9], [6.9, 0.95, 3.5], [11, 2.0, -3.5], [11, 2.0, -3.5], t, { lf, fov: 36 }), caption: cap('DEMILITARIZED FIRST', t, { size: 76, bg: '#f4c9c9' }) });
  SH.c423 = (t, lf) => ({ set: 'briefing', cam: mvA([0.6, 1.5, 1.6], [0.5, 1.48, 1.2], [0, 1.39, -2.75], [0, 1.39, -2.75], t, { lf, fov: 30, v: 0.05 }), actors: [officer({ arms: { R: R.chop(1, 0.5) } })], dof: { cinf: 3 } });
  SH.c423b = (t, lf) => ({ set: 'school', state: { jet: JET({ y: lerp(4, 0.6, ease.out(t)) }) }, shake: 0.6, cam: mv([2.0, 1.2, 8.0], [2.3, 1.22, 7.6], [6.5, 2.8, -4.5], [6.7, 2.7, -4.5], t, { lf, fov: 40 }), caption: cap('NO LANDING AT SCHOOLS', t, { size: 64, bg: '#f4c9c9' }), actors: crowd('shock', [11, -3.5]) });
  SH.c424 = (t, lf) => ({ set: 'lawn', state: {}, cam: lawnWide(t, lf), dof: { cinf: 1 } });
  SH.c425 = (t, lf) => ({ set: 'lawn', state: {}, cam: mvA([7.6, 0.75, 5.2], [7.3, 0.75, 4.9], [5.6, 0.95, 2.6], [5.6, 0.95, 2.6], t, { lf, fov: 36, u: 0.25 }), actors: [{ o: { ...J, expr: 'smug', arms: { L: R.cross(-1), R: R.cross(1) } }, x: 3.6, z: 3.2, yaw: 120 }], dof: { cinf: 2 } });

  // ================= CH5 — THE PEPSI GENERATION =================
  SH.c501 = (t, lf) => ({ set: 'court', state: court(), cam: courtWide(t, lf), caption: cap('AUGUST 1999', t, { top: true, size: 70, bg: '#f4f1e8' }), actors: [judge(0)], dof: { cinf: 2 } });
  SH.c502 = (t, lf) => ({ set: 'court', state: court(), cam: mv([0, 3.4, -2.2], [0, 3.6, -2.6], [0, 4.1, -6.94], [0, 4.15, -6.94], t, { lf, fov: 34 }), caption: cap('MANHATTAN, NEW YORK', t, { size: 70 }), dof: { cinf: 2 } });
  SH.c503 = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), caption: cap('JUDGE KIMBA WOOD', t, { size: 70, x: 0.7 }), actors: [judge(0, 'stern')], dof: { cinf: 4 } });
  SH.c504 = (t, lf) => ({ set: 'court', state: court(), cam: jSide(t, lf, [-2.9, 1.4, -2.1]), actors: [jLawyer({ expr: 'smug', arms: { R: AK(t, 1, [[0.2, R.rest()], [0.5, R.present(), ease.back]]) } }), johnSeat({ expr: 'neutral' })], dof: { cinf: 3 } });
  SH.c505 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true }) }, cam: mv([7.15, 2.3, 1.45], [7.2, 2.3, 1.3], [8.5, 2.3, -0.64], [8.5, 2.31, -0.64], t, { lf, fov: 30 }), caption: cap('YOUNG PEOPLE', t, { size: 80, x: 0.3 }), actors: [{ o: { ...CAST.teen, expr: 'smug', arms: { R: R.holdUp(1, CAN) }, busy: true }, ...onLadder(1.0), yaw: 210, lookCam: 0.5, audit: false }], dof: { cinf: 3 } });
  SH.c506 = (t, lf) => ({ set: 'school', cam: mv([-2.4, 1.6, 0.5], [-2.2, 1.6, 0.0], [0.6, 1.5, -7.6], [0.6, 1.5, -7.6], t, { lf, fov: 36 }), caption: cap('THE PEPSI GENERATION', t, { size: 72 }), actors: crowd('excited', [-2.4, 0.5]).map((a, i) => ({ ...a, o: { ...a.o, arms: { R: R.cheer(), L: i % 2 ? R.cheer() : R.hold(-1, CAN) } } })) });
  const jury = (expr = 'smug') => juryKids.map((o, i) => ({ o: { ...o, expr }, x: 4.75, z: -4.1 + i * 0.75, y: 0.32, yaw: -90, audit: false }));
  SH.c507 = (t, lf) => ({ set: 'court', state: court({ jury: true }), cam: mvA([1.6, 1.65, -1.3], [1.7, 1.65, -1.5], [4.75, 1.65, -3.0], [4.75, 1.65, -3.0], t, { lf, fov: 38 }), actors: jury('smug'), dof: { cinf: 2 } });
  SH.c508 = (t, lf) => ({ set: 'court', state: court({ jury: true }), cam: mvA([-1.4, 1.5, -3.6], [-1.45, 1.5, -3.5], [-2.9, 1.39, -2.1], [-2.9, 1.39, -2.1], t, { lf, fov: 30, v: 0.1, u: -0.2 }), actors: [jLawyer({ expr: 'excited', arms: { R: R.pointAway(1) } })], dof: { cinf: 3 } });
  SH.c509 = (t, lf) => { const k = key(t, [[0.15, 0], [0.4, 1, ease.out], [0.5, 1], [0.58, -0.05, ease.in], [0.66, 0.1, ease.out], [0.8, 0, ease.io]]); return { set: 'court', state: court(), shake: t > 0.57 && t < 0.64 ? 2 : 0, cam: judgeCU(t, lf), actors: [judge(k, 'stern')], dof: { cinf: 4 } }; };
  SH.c510 = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), caption: cap('1. AN AD IS NOT AN OFFER', t, { size: 66 }), actors: [judge(0, 'stern', { R: R.point(1, 20) })], dof: { cinf: 4 } });
  SH.c511 = D('doc', { doc: 'cat', form: false, labels: 0 }, {});
  SH.c512 = D('doc', { doc: 'cat', form: false, labels: 0 }, (t) => ({ caption: cap('53 ITEMS', t, { size: 96 }) }));
  SH.c513 = D('doc', { doc: 'cat_tattoo', form: false, labels: 0 }, (t) => ({ caption: cap('JACKET TATTOO', t, { size: 80 }) }));
  SH.c514 = D('doc', { doc: 'cat_bike', form: false, labels: 0 }, (t) => ({ caption: cap('MOUNTAIN BIKE', t, { size: 80 }) }));
  SH.c515 = D('doc', { doc: 'cat_nojet', form: false, labels: 0 }, {});
  SH.c516 = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), caption: cap('2. NO REASONABLE PERSON', t, { size: 66 }), actors: [judge(0, 'stern', { R: R.point(1, 25) })], dof: { cinf: 4 } });
  SH.c517 = (t, lf) => ({ set: 'court', state: court(), cam: mv([-0.9, 2.05, -3.4], [-0.8, 2.0, -3.6], [0, 1.95, -6.1], [0, 1.95, -6.1], t, { lf, fov: 32 }), actors: [judge(0, 'thinking', { R: R.read(1, PAPERS), L: R.read(-1) })], dof: { cinf: 4 } });
  SH.c518 = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), actors: [judge(0, 'stern', { R: R.chop(1, 0.4) })], dof: { cinf: 4 } });
  SH.c518b = (t, lf) => ({ set: 'school', state: { jet: JET({ y: lerp(5, 0.4, ease.out(t)) }), papers: seg(t, 0.3, 1) * 0.4 }, shake: 0.8, cam: mv([-6.5, 3.6, 12.5], [-6.0, 3.4, 11.8], [8, 2.5, -4], [8.5, 2.2, -4], t, { lf, fov: 40 }), actors: crowd('shock', [11, -3.5]) });
  SH.c519 = (t, lf) => ({ set: 'teen', cam: mvA([0.78, 1.42, -0.95], [0.76, 1.42, -0.88], [0.25, 1.36, 0.4], [0.25, 1.36, 0.4], t, { lf, fov: 34, u: -0.36, v: 0.04 }), caption: cap('"AN EXAGGERATED', t, { size: 60, x: 0.68, sub: 'ADOLESCENT FANTASY"' }), actors: [{ o: { ...CAST.teen, expr: 'smug' }, x: 0.25, z: 0.4, yaw: 159, lookCam: 0.6 }], dof: { cinf: 3 } });
  SH.c520 = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), caption: cap('3. NO SIGNED CONTRACT', t, { size: 66 }), actors: [judge(0, 'stern', { R: R.point(1, 30) })], dof: { cinf: 4 } });
  SH.c521 = D('doc', { doc: 'contract', form: false, labels: 0 }, {});
  SH.c522 = (t, lf) => { const k = key(t, [[0.0, 0.6], [0.25, 1, ease.out], [0.4, -0.05, ease.in], [0.5, 0.08, ease.out], [0.7, 0, ease.io]]); return { set: 'court', state: court(), shake: t > 0.38 && t < 0.48 ? 2.5 : 0, cam: judgeCU(t, lf), caption: cap('PEPSI WINS', t, { size: 100, bg: '#9fc3e0' }), actors: [judge(k, 'stern')], dof: { cinf: 4 } }; };
  SH.c523 = (t, lf) => ({ set: 'court', state: court(), cam: jSide(t, lf, [-2.55, 1.35, -2.1]), actors: [jLawyer({ expr: 'stern', arms: { R: R.holdUp(1, PAPERS) } }), johnSeat({ expr: 'stern' })], dof: { cinf: 3 } });
  SH.c524 = (t, lf) => ({ set: 'court', state: court({ placard: 'UNITED STATES COURT OF APPEALS' }), cam: courtWide(t, lf), caption: cap('APRIL 2000', t, { top: true, size: 70, bg: '#f4f1e8' }), actors: [judge(0, 'stern')], dof: { cinf: 2 } });
  SH.c525 = D('doc', { doc: 'affirmed', form: false, labels: 0 }, {});
  SH.c526 = (t, lf) => ({ set: 'flat', state: deskSt({ cal: t < 0.5 ? 'MAY 1996' : 'APR 2000' }), cam: calCU(t, lf), caption: cap('4 YEARS', t, { size: 96 }), dof: { cinf: 2 } });
  SH.c527 = (t, lf) => ({ set: 'hq', state: { banner: 0, courts: -1 }, cam: mapCam(t, lf), caption: cap('2 STATES', t, { size: 96 }), dof: { cinf: 2 } });
  SH.c528 = D('check', { form: false }, (t) => ({ caption: cap('NEVER CASHED', t, { size: 86, bg: '#f4c9c9' }) }));
  SH.c529 = (t, lf) => ({ set: 'court', state: court(), cam: mvA([0.6, 1.42, 0.6], [0.55, 1.42, 0.45], [-0.4, 1.39, -1.2], [-0.4, 1.39, -1.2], t, { lf, fov: 30, v: 0.1, u: -0.15 }), actors: [{ o: { ...T, expr: 'sad' }, x: -0.4, z: -1.2, yaw: 25 }, { o: { ...J, expr: 'sad' }, x: -1.3, z: -1.5, yaw: 40 }], dof: { cinf: 3 } });
  SH.c530 = (t, lf) => ({ set: 'court', state: court(), cam: mvA([-0.5, 1.42, 0.45], [-0.55, 1.42, 0.3], [-1.3, 1.39, -1.5], [-1.3, 1.39, -1.5], t, { lf, fov: 30, v: 0.1, u: 0.12 }), actors: [{ o: { ...J, expr: 'sad', headTilt: -6 }, x: -1.3, z: -1.5, yaw: 40 }, { o: { ...T, expr: 'sad' }, x: -0.4, z: -1.2, yaw: 25 }], dof: { cinf: 3 } });

  // ================= CH6 — JUST KIDDING =================
  SH.c601 = TV((t) => (t < 0.35 ? 'off' : t < 0.5 ? 'static' : 'ad'), tvCU, {});
  SH.c602 = TV('news', tvFill, {});
  SH.c603 = (t, lf) => ({ set: 'hq', state: { banner: 1, mics: true }, cam: mvA([0.4, 1.5, -1.2], [0.45, 1.49, -1.35], [0.85, 1.3, -3.35], [0.85, 1.3, -3.35], t, { lf, fov: 34 }), actors: [spokes({ expr: 'neutral' })], dof: { cinf: 3 } });
  SH.c604 = (t, lf) => ({ set: 'hq', state: { banner: 1, mics: true }, cam: spokesCU(t, lf), actors: [spokes({ expr: 'smug' })], dof: { cinf: 4 } });
  SH.c605 = (t, lf) => ({ set: 'hq', state: { banner: 1, mics: true }, cam: spokesCU(t, lf), actors: [spokes({ expr: 'excited', arms: { R: R.open(), L: R.open() } })], dof: { cinf: 4 } });
  SH.c606 = (t, lf) => ({ set: 'hq', state: { banner: 1, mics: true }, cam: mvA([0.62, 1.42, -2.2], [0.64, 1.42, -2.28], [0.85, 1.39, -3.35], [0.85, 1.39, -3.35], t, { lf, fov: 30, v: 0.08 }), actors: [spokes({ expr: 'smug', arms: { R: R.shrug(), L: R.shrug() } })], dof: { cinf: 4 } });
  SH.c607 = TV('ad', tvFill, {});
  SH.c608 = (t, lf) => ({ set: 'school', state: { jet: JET({ y: lerp(5, 0.4, ease.out(t)) }), papers: seg(t, 0.3, 1) * 0.4 }, shake: 0.8, cam: mv([2.0, 1.2, 8.0], [2.3, 1.22, 7.6], [6.5, 2.8, -4.5], [6.7, 2.7, -4.5], t, { lf, fov: 40 }), actors: crowd('shock', [11, -3.5]) });
  SH.c609 = TV('ad', tvCU, { caption: (t) => cap('2 CHANGES', t, { size: 96 }) });
  SH.c610 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true }) }, cam: mv([1.8, 1.25, 5.4], [2.6, 1.3, 4.4], [10, 2.2, -3.5], [10, 2.3, -3.5], t, { lf, fov: 42 }), caption: capJet('HARRIER FIGHTER', '7,000,000 PEPSI POINTS')(t), actors: [{ o: { ...CAST.teen, expr: 'smug', arms: { R: R.holdUp(1, CAN) }, busy: true }, ...onLadder(1.0), yaw: 200, audit: false }] });
  SH.c611 = (t, lf) => ({ set: 'school', state: { jet: JET({ canopy: 1, ladder: true }) }, cam: mv([2.6, 1.3, 4.4], [3.0, 1.32, 3.9], [10, 2.3, -3.5], [10, 2.3, -3.5], t, { lf, fov: 42 }), caption: capJet('HARRIER FIGHTER', '700,000,000 PEPSI POINTS')(t), actors: [{ o: { ...CAST.teen, expr: 'shock', arms: { R: R.holdUp(1, CAN) }, busy: true }, ...onLadder(1.0), yaw: 200, audit: false }] });
  SH.c612 = TV('ad700', tvCU, {});
  SH.c613 = TV('kidding', tvSmall, {});
  SH.c614 = (t, lf) => ({ set: 'hq', state: { banner: 1 }, cam: spokesCU(t, lf), actors: [spokes({ expr: 'worried', arms: { R: R.write(1, lf * 0.4), L: R.rest() } })], dof: { cinf: 4 } });
  SH.c615 = (t, lf) => ({ set: 'flat', state: deskSt({ calc: '700000.' }), cam: mvA([0.15, 1.42, -1.25], [0.1, 1.42, -1.35], [-0.3, 1.39, -2.25], [-0.3, 1.39, -2.25], t, { lf, fov: 30, u: 0.1, v: 0.1 }), actors: [{ o: { ...J, expr: 'smug', arms: { R: R.holdUp(1, C.calculator) }, busy: true }, x: JD[0], z: JD[1], yaw: 22, lookCam: 0.5 }], dof: { cinf: 3 } });

  // ================= END — THE ONE THEY TEACH =================
  SH.c701 = (t, lf) => ({ set: 'lecture', state: { screen: 'title' }, cam: mv([0, 3.1, 2.6], [0, 3.0, 1.9], [0, 2.1, -7.85], [0, 2.15, -7.85], t, { lf, fov: 44 }), caption: cap('TODAY', t, { top: true, size: 70, bg: '#f4f1e8' }), actors: students('neutral', 180), dof: { cinf: 1 } });
  SH.c702 = (t, lf) => ({ set: 'lecture', state: { screen: 'title' }, cam: mv([0.4, 2.55, -4.2], [0.2, 2.55, -4.6], [0, 2.55, -7.85], [0, 2.55, -7.85], t, { lf, fov: 46 }), dof: { cinf: 1 } });
  SH.c703 = (t, lf) => ({ set: 'lecture', state: { screen: 'title' }, cam: mv([3.4, 1.9, -6.2], [3.2, 1.95, -6.0], [0, 1.2, -1.2], [-0.2, 1.25, -1.0], t, { lf, fov: 44 }), actors: students('thinking', 180, 1), dof: { cinf: 2 } });
  SH.c704 = (t, lf) => ({ set: 'lecture', state: { screen: 'rule' }, cam: mv([0.4, 2.55, -4.2], [0.2, 2.55, -4.6], [0, 2.55, -7.85], [0, 2.55, -7.85], t, { lf, fov: 46 }), dof: { cinf: 1 } });
  SH.c705 = (t, lf) => ({ set: 'lecture', state: { screen: 'rule' }, cam: mvA([-2.6, 1.6, -4.3], [-2.7, 1.6, -4.5], [-4.0, 1.39, -7.1], [-4.0, 1.39, -7.1], t, { lf, fov: 36, u: -0.2 }), actors: [{ o: { ...prof, expr: 'smile', arms: { R: R.pointAway(1) } }, x: -4.0, z: -7.1, yaw: 25, lookCam: 0.3 }], dof: { cinf: 2 } });
  SH.c706 = (t, lf) => ({ set: 'lecture', state: { screen: 'title' }, cam: mv([-2.6, 1.7, -6.0], [-2.4, 1.72, -5.8], [0.8, 1.2, -1.4], [0.9, 1.25, -1.2], t, { lf, fov: 40 }), caption: cap('LEONARD', t, { size: 100, x: 0.7 }), actors: students('smile', 180, 2), dof: { cinf: 2 } });
  SH.c707 = (t, lf) => ({ set: 'mountain', state: { jet: { x: lerp(-260, 260, t), y: 190, z: -330, yaw: 90, roll: -8 } }, cam: mv([0, 2.0, 6], [0, 2.1, 5.5], [0, 120, -650], [0, 125, -650], t, { lf, fov: 50 }) });
  SH.c708 = (t, lf) => ({ set: 'mountain', cam: mtn.walk(t, lf), actors: [walker(CAST.ranger, t, [-1.6, -3.5], [-0.1, -3.7])], dof: { cinf: 1 } });
  SH.c709 = (t, lf) => ({ set: 'mountain', cam: mvA([1.6, 1.45, -0.2], [1.5, 1.45, -0.4], [0.4, 1.39, -2.6], [0.4, 1.39, -2.6], t, { lf, fov: 30, u: -0.25, v: 0.1 }), caption: cap('CHIEF MOUNTAINEERING', t, { size: 58, x: 0.7, sub: 'RANGER' }), actors: [{ o: { ...CAST.ranger, expr: 'smile' }, x: 0.4, z: -2.6, yaw: 30, lookCam: 0.3 }], dof: { cinf: 2 } });
  SH.c710 = (t, lf) => ({ set: 'mountain', cam: mtn.sign(t, lf), caption: cap('DENALI NATIONAL PARK', t, { size: 64, sub: 'ALASKA' }), actors: [{ o: { ...CAST.ranger, expr: 'smile' }, x: -2.0, z: -1.6, yaw: 60 }], dof: { cinf: 1 } });
  SH.c711 = (t, lf) => ({ set: 'mountain', cam: mtn.giant(t, lf), caption: cap('TALLEST IN NORTH AMERICA', t, { size: 64 }) });
  SH.c712 = (t, lf) => ({ set: 'briefing', cam: mvA([1.2, 1.5, 1.0], [1.1, 1.5, 0.7], [0, 1.39, -2.75], [0, 1.39, -2.75], t, { lf, fov: 36, u: -0.2 }), caption: cap('NATIONAL PARK SERVICE', t, { size: 60, x: 0.68, sub: 'WASHINGTON, D.C.' }), actors: [{ o: { ...CAST.ranger, expr: 'smile' }, x: 0, z: -2.75, yaw: 0, lookCam: 0.3 }], dof: { cinf: 2 } });
  SH.c713 = (t, lf) => ({ set: 'mountain', cam: mvA([2.4, 1.4, 1.4], [2.3, 1.4, 1.1], [0.9, 1.39, -1.8], [0.9, 1.39, -1.8], t, { lf, fov: 32, u: -0.1, v: 0.1 }), actors: [{ o: { ...CAST.climber, expr: 'excited', arms: { R: R.point(1, 60) } }, x: 0.9, z: -1.8, yaw: 160, lookCam: 0.2 }, { o: { ...CAST.ranger, expr: 'smile' }, x: -0.3, z: -2.6, yaw: 60 }], dof: { cinf: 2 } });
  SH.c714 = (t, lf) => ({ set: 'mountain', state: { route: true }, cam: mvA([1.3, 1.45, 0.6], [1.2, 1.45, 0.4], [-0.3, 1.39, -2.6], [-0.3, 1.39, -2.6], t, { lf, fov: 32, v: 0.1, u: 0.15 }), actors: [{ o: { ...CAST.ranger, expr: 'grin' }, x: -0.3, z: -2.6, yaw: 40, lookCam: 0.4 }], dof: { cinf: 2 } });
  SH.c715 = (t, lf) => ({ set: 'mountain', state: { jet: { x: lerp(40, -200, t), y: lerp(60, 240, t), z: lerp(-200, -420, t), yaw: -110, pitch: -8, roll: 12 } }, cam: mv([0, 1.8, 6], [0, 1.9, 5.6], [0, 90, -500], [-20, 110, -520], t, { lf, fov: 48 }) });
  SH.c716 = TV('kidding', tvCU, {});
  SH.c717 = TV('kidding', tvSmall, { caption: (t) => cap('TWO WORDS', t, { size: 80, top: true, bg: '#f4f1e8' }) });
  SH.c718 = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'kidding' }), fade: seg(t, 0.55, 1), cam: mv([2.3, 0.8, -0.42], [0.9, 1.25, 0.6], [2.647, 0.76, -0.42], [2.647, 0.85, -0.42], t, { lf, fov: 34, ease: ease.io }), dof: { cinf: 2 } });
  // ---- extra cuts (long VO lines split so no shot holds too long) ----
  SH.c219b = (t, lf) => ({ set: 'market', cam: mv([0.55, 1.15, -1.2], [0.6, 1.12, -1.5], [1.3, 1.0, -1.9], [1.3, 1.0, -2.3], t, { lf, fov: 30 }), caption: cap('FROM REAL PACKAGING', t, { size: 70 }), dof: { cinf: 3 } });
  SH.c228a = (t, lf) => ({ set: 'court', state: court(), cam: mv([-0.9, 2.05, -3.4], [-0.8, 2.0, -3.6], [0, 1.95, -6.1], [0, 1.95, -6.1], t, { lf, fov: 32 }), actors: [judge(0, 'thinking', { R: R.read(1, PAPERS), L: R.read(-1) })], dof: { cinf: 4 } });
  SH.c312b = D('doc', { doc: 'cat_nojet', form: false, labels: 0 }, {});
  SH.c313b = (t, lf) => ({ set: 'flat', state: deskSt({ tv: 'ad' }), cam: mv([2.4, 1.38, 0.55], [2.35, 1.38, 0.42], [0.5, 1.0, -0.5], [0.5, 1.02, -0.5], t, { lf, fov: 40 }), actors: [sit({ ...F, expr: 'laugh', nod: 6 * Math.sin(lf * 0.6) }, [0.52, -0.1]), sit({ ...kids[1], expr: 'laugh', nod: 5 * Math.sin(lf * 0.55 + 1) }, [0.5, -0.9], 85)], dof: { cinf: 2 } });
  SH.c322b = TV('ad', tvFill, {});
  SH.c323b = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), actors: [judge(0, 'stern')], dof: { cinf: 4 } });
  SH.c404b = (t, lf) => ({ set: 'school', state: { jet: JET() }, cam: jetHero(t, lf) });
  SH.c405a = (t, lf) => ({ set: 'court', state: court(), cam: jSide(t, lf, [-2.55, 1.35, -2.1]), actors: [jLawyer({ expr: 'stern', arms: { R: R.holdUp(1, PAPERS) } }), johnSeat({ expr: 'determined' })], dof: { cinf: 3 } });
  SH.c412b = (t, lf) => ({ set: 'court', state: court(), cam: pSide(t, lf), actors: [pLawyer({ expr: 'grin', arms: { L: R.cross(-1), R: R.cross(1) } })], dof: { cinf: 3 } });
  SH.c516b = (t, lf) => ({ set: 'school', state: { jet: JET({ y: 15, z: -6, yaw: -75, gear: 0, nozzle: 0 }) }, cam: jetSky(t, lf, 5), caption: cap('A WARPLANE?', t, { size: 90 }) });
  SH.c519a = (t, lf) => ({ set: 'court', state: court(), cam: mv([-0.9, 2.05, -3.4], [-0.8, 2.0, -3.6], [0, 1.95, -6.1], [0, 1.95, -6.1], t, { lf, fov: 32 }), actors: [judge(0, 'doubt', { R: R.read(1, PAPERS), L: R.read(-1) })], dof: { cinf: 4 } });
  SH.c525b = (t, lf) => ({ set: 'court', state: court(), cam: judgeCU(t, lf), actors: [judge(0, 'smug', { R: R.rest() })], dof: { cinf: 4 } });
  SH.c614a = (t, lf) => ({ set: 'hq', state: { banner: 1, mics: true }, cam: spokesCU(t, lf), actors: [spokes({ expr: 'smug', arms: { R: R.shrug(), L: R.shrug() } })], dof: { cinf: 4 } });
  SH.c705b = (t, lf) => ({ set: 'court', state: court(), cam: mvA([-0.5, 1.42, 0.45], [-0.55, 1.42, 0.3], [-1.3, 1.39, -1.5], [-1.3, 1.39, -1.5], t, { lf, fov: 30, v: 0.1 }), actors: [{ o: { ...J, expr: 'sad', headTilt: -6 }, x: -1.3, z: -1.5, yaw: 40 }], dof: { cinf: 3 } });
  SH.c706a = (t, lf) => ({ set: 'lecture', state: { screen: 'title' }, cam: mv([0, 3.0, 1.9], [0, 2.9, 1.4], [0, 2.15, -7.85], [0, 2.15, -7.85], t, { lf, fov: 44 }), actors: students('neutral', 180, 3), dof: { cinf: 1 } });
  return SH;
}
