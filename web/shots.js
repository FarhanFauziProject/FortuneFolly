// Every shot of "The Man Who Sold Banned Light Bulbs as Heaters".
// A shot = (t 0..1, local frame) -> { set, cam:{pos,look,fov,roll}, actors:[...], state:{...}, dof, cut }
export function buildShots(C, fps) {
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const sm = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
  const outE = (t) => 1 - Math.pow(1 - clamp(t), 3);
  const lerp = (a, b, t) => a + (b - a) * t;
  const L3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const blink = (lf, seed) => ((lf + seed * 17) % (70 + seed * 7)) < 3;
  // syllable-like mouth: varying openness, short closures between words, pauses between phrases
  const flap = (lf, on = true) => { if (!on) return 0; if (Math.sin(lf * 0.045) < -0.75) return 0.001; const v = Math.abs(Math.sin(lf * 0.62 + Math.sin(lf * 0.23) * 1.5)) * (0.55 + 0.45 * Math.sin(lf * 0.17 + 1)); return v < 0.12 ? 0.001 : 0.2 + v * 0.8; };
  // handheld drift so no frame is ever locked off
  const hh = (lf, a = 0.012) => [Math.sin(lf * 0.031) * a, Math.sin(lf * 0.047 + 1) * a * 0.7, 0];
  // camera move: from -> to, eased fast-in then drift
  const mv = (p0, p1, l0, l1, t, o = {}) => { const e = (o.ease || outE)(t), d = hh(o.lf || 0); return { pos: L3(p0, p1, e).map((v, i) => v + d[i]), look: L3(l0, l1, e), fov: lerp(o.fov0 || o.fov || 36, o.fov1 || o.fov || 36, e), roll: lerp(o.r0 || 0, o.r1 || 0, sm(t)) }; };

  // ---------- cast ----------
  const SIEG = { skin: '#efc19b', top: '#7b5a3c', pants: '#3a3f4a', coat: true, glasses: true, hair: C.hairSides('#b9b3a8'), moustache: '#a9a297', browCol: '#6a645c' };
  const RUDI = { skin: '#e2a982', top: '#3f6b5a', pants: '#2e3440', hair: C.hairCurly('#3a2a20'), hat: C.beard('#3a2a20') };
  const OFF = { skin: '#d9a17b', top: '#3d5c49', pants: '#2c3a32', belt: true, badge: true, hat: C.capCustoms, tie: '#1f2a24' };
  const OFF2 = { skin: '#b9825e', top: '#3d5c49', pants: '#2c3a32', belt: true, badge: true, hair: C.hairBun('#2a1b14') };
  const JUDGE = { skin: '#e8b996', top: '#1d1c22', pants: '#1d1c22', robe: true, jabot: true, glasses: true, hair: C.hairSlick('#8d8a86') };
  const LAWYER = { skin: '#c99272', top: '#2c3446', pants: '#2c3446', coat: true, tie: '#7a1e2a', hair: C.hairShort('#2a1b14') };
  const CART = (skin, hatCol, must, tie) => ({ skin, top: '#2b2a30', pants: '#2b2a30', coat: true, tie, hat: C.hatBowler(hatCol), moustache: must });
  const CH1 = { skin: '#efc6a2', top: '#22212a', pants: '#22212a', coat: true, tie: '#8a1c1c', hat: C.beard('#d8d4cc'), hair: C.hairSides('#d8d4cc'), glasses: true };
  const REP = { skin: '#d6a07a', top: '#c7542a', pants: '#2c3440', hair: C.hairBun('#5a3420') };
  const CAMM = { skin: '#8d5a3c', top: '#2f3d4f', pants: '#2c3440', hair: C.hairShort('#1a120e') };
  const FIRE = { skin: '#c48a64', top: '#2f3a4f', pants: '#2c3440', hat: C.helmetFire, belt: true };
  const P = (o, x, z, extra = {}) => ({ o, x, z, ...extra });
  // walk from p0 to p1 between t=a and t=b: position, leg cycle and a small bounce
  const walk = (t, a, b, p0, p1) => { const k = sm(seg(t, a, b)), x = lerp(p0[0], p1[0], k), z = lerp(p0[1], p1[1], k), moving = t > a && t < b, d = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * k; return { x, z, walk: moving ? d * 7 : undefined, bob: moving ? Math.abs(Math.sin(d * 7)) * 0.03 : 0 }; };
  // authored cut inside a shot: piece index and local 0..1 time (pieces match coverage pieces; see FORCE in tools/coverage.mjs)
  const mixHex = (a, b, k) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)), A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(k))).toString(16).padStart(2, '0')).join(''); };
  // blend two arm poses (so a 'take' lands in 3-4 frames instead of snapping in one)
  const LA = (A, B, k) => [lerp(A[0], B[0], k), lerp(A[1], B[1], k)];
  const part = (t, n) => { const i = Math.min(n - 1, Math.floor(t * n)); return [i, clamp(t * n - i)]; };
  const W = (o, w, extra = {}) => ({ o: { ...o, walk: w.walk }, x: w.x, z: w.z, bob: w.bob, ...extra });
  const hen = (x, z, s, happy, lf) => ({ kind: 'hen', o: { happy, look: Math.sin(lf * 0.05) }, x, z, s });

  const SH = {};
  SH._missing = () => ({ set: 'warehouse', cam: { pos: [0, 2, 9], look: [0, 1.5, 0] } });

  // ================= COLD OPEN (warehouse) =================
  SH.co1 = (t, lf) => ({ set: 'warehouse', cutIn: true, cam: mv([-1.05, 2.15, 2.6], [-0.2, 2.3, 7.8], [-1.25, 1.62, 1.7], [0, 1.6, -4], t, { lf, fov0: 30, fov1: 42, r0: -2, r1: 1 }),
    actors: [P({ ...OFF, expr: 'stern', propR: C.cutterProp, arms: { R: [lerp(120, 30, outE(t * 2)), 60], L: [8, 6] }, look: -0.4, blink: blink(lf, 1) }, -0.55, 2.4)], dof: { focus: lerp(1.2, 6, outE(t)), cinf: lerp(10, 4, t) } });
  SH.co2 = (t, lf) => ({ set: 'warehouse', cam: mv([-3.5, 3.6, 9.5], [-1.5, 3.0, 8.5], [2, 1.5, -12], [3, 1.4, -14], t, { lf, fov: 50, r0: 2, r1: -1, ease: sm }),
    actors: [P({ ...OFF, expr: t > 0.55 ? 'doubt' : 'neutral', propR: C.bulbProp(false), arms: { R: [lerp(40, 150, sm(seg(t, 0.35, 0.55))), 20], L: [6, 4] }, look: t > 0.5 ? -0.2 : 0.4, blink: blink(lf, 1) }, 0.6, 3.4), W({ ...OFF2, expr: 'doubt', propL: C.clipboardProp, arms: { L: [30, 60], R: [10 + Math.sin(lf * 0.3) * 12 * (t < 0.5), 8] }, look: -0.6, blink: blink(lf, 2) }, walk(t, 0.0, 0.5, [3.6, 1.8], [1.7, 2.6]))], dof: { focus: 8, cinf: 3 } });
  SH.co3 = (t, lf) => ({ set: 'warehouse', cam: mv([0.2, 1.8, 5.6], [0.15, 1.8, 5.2], [0.5, 1.75, 2.6], [0.5, 1.8, 2.6], t, { lf, fov: 34 }),
    actors: [P({ ...OFF, expr: t < 0.3 ? 'doubt' : t < 0.6 ? 'shock' : 'smug', shockLines: t > 0.3 && t < 0.6 ? 1 : 0, headTilt: -10 * sm(seg(t, 0.3, 0.33)) * (1 - sm(seg(t, 0.36, 0.42))), propR: C.bulbProp(t > 0.3), arms: { R: [lerp(30, 155, sm(t * 3)), 20], L: LA([6, 4], [60, 80], sm(seg(t, 0.3, 0.34)) * (1 - sm(seg(t, 0.58, 0.64)))) }, look: t > 0.6 ? 0 : 0.6, blink: blink(lf, 1) }, 0.5, 2.6, { bob: 0.05 * sm(seg(t, 0.3, 0.32)) * (1 - sm(seg(t, 0.33, 0.36))) })], dof: { focus: 2.8, cinf: 8 } });
  SH.co4 = (t, lf) => ({ set: 'warehouse', cam: mv([-0.5, 1.62, 5.8], [0.1, 1.62, 5.1], [-0.6, 1.45, 1.8], [-0.4, 1.55, 1.6], t, { lf, fov: 36, r0: 1, r1: -1 }),
    actors: [W({ ...SIEG, expr: t < 0.4 ? 'smile' : 'smug', propL: C.bulbProp(true), propR: t > 0.4 ? C.stickyProp() : null, arms: { L: [lerp(8, 60, sm(seg(t, 0.3, 0.45))), 40], R: [t > 0.4 ? lerp(20, 160, outE(seg(t, 0.4, 0.55))) : 10 + Math.sin(lf * 0.3) * 14 * (t < 0.32), 8] }, look: 0.5, blink: blink(lf, 3) }, walk(t, 0.0, 0.32, [-2.9, 3.0], [-0.9, 2.5])), P({ ...OFF, expr: t < 0.55 ? 'doubt' : 'shock', mark: t > 0.6 ? '?' : null, markK: Math.min(1, (t - 0.6) / 0.08), propL: C.clipboardProp, arms: { L: [30, 60], R: [6, 4] }, look: -0.6, blink: blink(lf, 1) }, 0.55, 2.2)], dof: { focus: 3.4, cinf: 8 } });
  SH.co5 = (t, lf) => { const [i, u] = part(t, 3);
    if (i === 0) return { set: 'warehouse', cam: mv([-1.1, 2.05, 2.8], [-1.15, 1.95, 2.55], [-1.2, 1.55, 1.65], [-1.15, 1.52, 1.65], u, { lf, fov: 30 }), state: { sticky: Math.min(1, t * 6) }, dof: { focus: 1.05, cinf: 10 } };
    const sieg = P({ ...SIEG, expr: 'smug', propR: C.bulbProp(true, 1), arms: { R: [lerp(60, 92, outE(i === 1 ? u * 2 : 1)), 30], L: [8, 6] }, look: 0.7, blink: blink(lf, 3) }, -0.9, 2.5);
    const off = P({ ...OFF, expr: i === 1 ? 'doubt' : 'shock', sweat: 1 + (lf * 0.02) % 1, shockLines: i === 2 && u < 0.35 ? 1 : 0, propL: C.clipboardProp, arms: { L: [30, 60], R: i === 2 ? [70 + Math.sin(lf * 0.9) * 25, 70] : [6, 4] }, headTilt: i === 2 ? 8 : 0, look: -0.6, blink: blink(lf, 1) }, 0.55, 2.2, { bob: i === 2 && u < 0.08 ? 0.04 : 0 });
    if (i === 1) return { set: 'warehouse', cam: mv([-0.2, 1.62, 4.75], [-0.18, 1.6, 4.5], [-0.18, 1.45, 2.35], [-0.18, 1.46, 2.35], u, { lf, fov: 44 }), state: { sticky: 1 }, actors: [sieg, off], dof: { focus: 2.3, cinf: 7 } };
    return { set: 'warehouse', cam: mv([0.72, 1.7, 3.55], [0.7, 1.69, 3.4], [0.55, 1.52, 2.2], [0.55, 1.53, 2.2], u, { lf, fov: 34 }), state: { sticky: 1 }, actors: [sieg, off], dof: { focus: 1.25, cinf: 9 } }; };
  SH.co6 = (t, lf) => ({ set: 'warehouse', cam: mv([-0.75, 1.6, 5.0], [-0.8, 1.58, 4.6], [-0.9, 1.4, 2.5], [-0.9, 1.42, 2.5], t, { lf, fov: 34, r0: -2, r1: 1 }),
    actors: [P({ ...SIEG, expr: t < 0.45 ? 'smile' : 'grin', blink: blink(lf, 3), propR: C.bulbProp(true, 0.6 + 0.4 * Math.sin(lf * 0.2)), arms: { R: [95, 45], L: [85 + Math.sin(lf * 0.4) * 6, 70] }, headTilt: 6 + Math.sin(lf * 0.1) * 3, look: 0.1 }, -0.9, 2.5)], dof: { focus: 1.8, cinf: 10 } });
  SH.co7 = (t, lf) => ({ set: 'court', cutIn: true, cam: mv([0, 2.2, 3.5], [0, 2.4, 1.5], [0, 2, -5.5], [0, 2.2, -5.8], t, { lf, fov: 40 }), state: { placard: 'VERWALTUNGSGERICHT AACHEN', score: [3, 0] },
    actors: [P({ ...JUDGE, expr: 'stern', propR: C.gavelProp, arms: { R: [lerp(60, 140, sm(seg(t, 0.4, 0.6))), 30], L: [10, 6] }, blink: blink(lf, 4) }, 0, -6.1, { y: 0.75 })], dof: { focus: 7, cinf: 3 } });
  SH.co8 = (t, lf) => ({ set: 'store', cam: mv([0.25, 1.45, 1.5], [0.3, 1.4, 0.9], [0.35, 1.25, -1.5], [0.35, 1.22, -1.5], t, { lf, fov: 36 }), state: { relabel: t > 0.4 ? 1 : 0 },
    actors: [P({ ...SIEG, expr: t < 0.4 ? 'smug' : 'grin', arms: { R: [t < 0.45 ? lerp(10, 75, sm(seg(t, 0.15, 0.38))) : lerp(75, 165, outE(seg(t, 0.45, 0.6))), t < 0.45 ? 40 : 10], L: [8, 6] }, look: t < 0.4 ? -0.6 : 0.2, blink: blink(lf, 3) }, 0.75, -2.1)], dof: { focus: 1.8, cinf: 8 } });

  // ================= CH1 workshop =================
  SH.ws1 = (t, lf) => ({ set: 'workshop', cutIn: true, cam: mv([-2.5, 2.6, 2.8], [-1, 2.0, 2.4], [1.5, 1.2, -3.5], [1.6, 1.2, -3], t, { lf, fov: 44, ease: sm }),
    actors: [W({ ...SIEG, expr: t > 0.62 ? 'smile' : 'neutral', propL: C.clipboardProp, arms: { R: t > 0.6 ? [lerp(20, 95, sm(seg(t, 0.6, 0.72))), 20] : [12 + Math.sin(lf * 0.3) * 12 * (t < 0.55), 8], L: [35, 60] }, look: 0.8, blink: blink(lf, 3) }, walk(t, 0.05, 0.55, [-0.6, -3.3], [1.9, -3.5]))], dof: { focus: 5, cinf: 3 } });
  SH.ws2 = (t, lf) => ({ set: 'workshop', cam: mv([0.4, 1.6, 1.4], [0.6, 1.55, 0.9], [0.6, 1.3, -2.2], [0.6, 1.3, -2.2], t, { lf, fov: 34 }),
    actors: [P({ ...SIEG, expr: t > 0.55 ? 'shock' : 'doubt', mark: t > 0.55 ? '!' : null, markK: Math.min(1, (t - 0.55) / 0.1), propR: C.magnifierProp, arms: { R: [lerp(120, 150, sm(seg(t, 0.5, 0.6))), 30], L: [30, 60] }, headTilt: lerp(4, -8, sm(seg(t, 0.55, 0.6))), look: t > 0.55 ? 0 : -0.3, blink: blink(lf, 3) }, 0.6, -2.3, { bob: 0.04 * sm(seg(t, 0.55, 0.57)) * (1 - sm(seg(t, 0.58, 0.62))) })], dof: { focus: 3, cinf: 6 } });
  SH.ws3 = (t, lf) => ({ set: 'workshop', cam: mv([1.3, 1.25, 0.2], [1.25, 1.15, -0.2], [1.25, 0.85, -1.25], [1.25, 0.85, -1.25], t, { lf, fov: 34 }), state: { stamp: seg(t, 0.35, 0.75) },
    actors: [P({ ...SIEG, expr: t > 0.58 ? 'shock' : 'doubt', shockLines: t > 0.58 && t < 0.8 ? 1 : 0, arms: { R: LA([20, 30], [70, 90], sm(seg(t, 0.58, 0.62))), L: LA([20, 30], [70, 90], sm(seg(t, 0.58, 0.62))) }, look: 0.3, blink: blink(lf, 3) }, 0.15, -2.3, { bob: 0.06 * sm(seg(t, 0.58, 0.6)) * (1 - sm(seg(t, 0.61, 0.65))) })], dof: { focus: 1.1, cinf: 10 } });
  SH.ws4 = (t, lf) => ({ set: 'workshop', cam: mv([0.8, 1.45, 0.4], [0.8, 1.4, 0.1], [0.9, 1.0, -1.6], [0.9, 1.05, -1.6], t, { lf, fov: 40 }), state: { pizza: true },
    actors: [P({ ...SIEG, expr: t < 0.5 ? 'doubt' : 'stern', arms: { R: [20, 30], L: [30, 50] }, look: 0.7, blink: blink(lf, 3) }, 0.1, -2.2),
      P({ skin: '#d9a17b', top: '#c42b22', pants: '#2c3440', hair: C.hairShort('#3a2a20'), expr: 'grin', propR: C.pizzaProp, arms: { R: [lerp(60, 140, 0.5 + 0.5 * Math.sin(lf * 0.25)), 60], L: [8, 6] }, talk: 0.3 + 0.3 * Math.abs(Math.sin(lf * 0.5)), look: -0.4, blink: blink(lf, 6) }, 1.75, -1.9)], dof: { focus: 1.9, cinf: 6 } });
  SH.ws5 = (t, lf) => ({ set: 'workshop', cam: mv([-0.6, 1.7, 1.6], [0.2, 1.65, 1.3], [0.6, 1.35, -2.2], [0.6, 1.35, -2.2], t, { lf, fov: 32, r0: 2, r1: -1 }),
    actors: [P({ ...SIEG, expr: 'doubt', propR: C.magnifierProp, propL: C.docProp, arms: { R: [lerp(150, 135, 0.5 + 0.5 * Math.sin(lf * 0.08)), 30], L: [60, 70] }, headTilt: Math.sin(lf * 0.06) * 6, look: Math.sin(lf * 0.09), blink: blink(lf, 3) }, 0.6, -2.3, { bob: Math.abs(Math.sin(lf * 0.06)) * 0.015 })], dof: { focus: 3.2, cinf: 6 } });
  SH.ws6 = (t, lf) => { const [i, u] = part(t, 2);
    if (i === 0) return { set: 'workshop', cam: mv([0.8, 1.32, -1.05], [0.78, 1.33, -1.15], [0.6, 1.28, -2.3], [0.6, 1.3, -2.3], u, { lf, fov: 40 }),
      actors: [P({ ...SIEG, expr: u < 0.55 ? 'doubt' : 'grin', propL: C.docProp, arms: { L: [80, 70], R: [u < 0.55 ? 20 : lerp(20, 120, outE(seg(u, 0.55, 0.75))), 30] }, headTilt: lerp(6, -4, sm(seg(u, 0.5, 0.6))), look: 0.3, blink: blink(lf, 3) }, 0.6, -2.3)], dof: { focus: 1.3, cinf: 7 } };
    return { set: 'workshop', cam: mv([0.85, 1.4, -1.0], [0.85, 1.3, -1.08], [0.8, 0.79, -1.36], [0.8, 0.79, -1.36], u, { lf, fov: 34 }), dof: { focus: 0.6, cinf: 9 } }; };
  SH.ws7 = (t, lf) => ({ set: 'workshop', cam: mv([1.5, 1.0, -0.6], [1.35, 0.95, -0.8], [1.25, 0.9, -1.25], [1.25, 0.9, -1.25], t, { lf, fov: 26, r0: -2, r1: 2 }), dof: { focus: 0.55, cinf: 12 } });
  SH.ws8 = (t, lf) => ({ set: 'workshop', cam: mv([0.6, 1.62, 1.0], [0.6, 1.62, 0.7], [0.6, 1.5, -2.3], [0.6, 1.5, -2.3], t, { lf, fov: 30 }),
    actors: [P({ ...SIEG, expr: 'smile', arms: { R: [60, 80], L: [30, 60] }, look: 0, talk: flap(lf), blink: blink(lf, 3) }, 0.6, -2.3)], dof: { focus: 3, cinf: 7 } });
  SH.ws9 = (t, lf) => ({ set: 'workshop', cam: mv([0.6, 1.45, 0.8], [0.6, 1.5, 0.3], [0.6, 1.3, -2.3], [0.6, 1.35, -2.3], t, { lf, fov: 32 }),
    actors: [P({ ...SIEG, expr: t > 0.5 ? 'grin' : 'doubt', propR: C.bulbProp(t > 0.3), arms: { R: [lerp(20, 165, outE(seg(t, 0.15, 0.35))), 10], L: [30, 60] }, look: t > 0.5 ? 0 : -0.5, blink: blink(lf, 3) }, 0.6, -2.3)], dof: { focus: 2.8, cinf: 7 } });
  SH.ws10 = (t, lf) => ({ set: 'workshop', cam: mv([1.25, 1.15, -0.2], [1.3, 1.02, -0.72], [1.25, 0.93, -1.25], [1.25, 0.93, -1.25], t, { lf, fov: lerp(34, 26, t) }), dof: { focus: lerp(1.1, 0.55, t), cinf: 6 } });

  // ================= CH2 geneva (sepia) =================
  const cartel = (t, lf, talker = -1) => [-2.4, -1.2, 0, 1.2, 2.4].map((x, i) => P(i === 2 ? { ...CH1, expr: talker === 2 ? 'smug' : 'neutral', talk: talker === 2 ? flap(lf) : 0, arms: { R: talker === 2 ? [70, 60] : [8, 6], L: [8, 6] }, blink: blink(lf, i) } : { ...CART(['#efc19b', '#d9a17b', '#e8b996', '#c99272'][i % 4], '#24201e', i % 2 ? '#3a2a20' : null, ['#8a1c1c', '#1f3d7a', '#3d5c49', '#6a4a8a'][i % 4]), expr: talker >= 0 ? (i % 2 ? 'grin' : 'smug') : 'neutral', look: (2 - i) * 0.25, blink: blink(lf, i) }, x, -2.95));
  const sus = (arr, lf) => arr.map((a, i) => (i === 2 ? a : { ...a, o: { ...a.o, expr: 'doubt', look: Math.sin(lf * 0.045 + i * 1.7) > 0 ? 0.8 : -0.8, headTilt: Math.sin(lf * 0.03 + i) * 6 } }));
  const INSP = { skin: '#e8b996', top: '#4a4a40', pants: '#2b2a30', coat: true, glasses: true, hat: C.hatBowler('#3a3530'), moustache: '#5a4a3a', tie: '#2b2a30' };
  SH.ge1 = (t, lf) => ({ set: 'geneva', cutIn: true, cam: mv([-3, 2.8, 3.2], [-1.2, 2.3, 2.6], [0, 1.4, -2], [0.3, 1.4, -2], t, { lf, fov: 44, ease: sm }), actors: cartel(t, lf), dof: { focus: 5.5, cinf: 3 } });
  SH.ge2 = (t, lf) => ({ set: 'geneva', cam: mv([-2.4, 1.5, 0.6], [0.4, 1.55, 0.9], [-2.4, 1.15, -1.6], [-0.4, 1.3, -2.6], t, { lf, fov: 40, ease: sm }), actors: sus(cartel(t, lf), lf), dof: { focus: 1.2, cinf: 9 } });
  SH.ge3 = (t, lf) => ({ set: 'geneva', cam: mv([2.2, 2.0, -1.2], [2.5, 2.1, -1.8], [3.6, 1.9, -3.6], [3.6, 2.0, -3.6], t, { lf, fov: 36 }), state: { hours: lerp(0, 2500, sm(seg(t, 0.1, 0.5))) - lerp(0, 1500, sm(seg(t, 0.6, 0.9))) }, dof: { focus: 2.6, cinf: 6 } });
  SH.ge4 = (t, lf) => { const c = cartel(t, lf, 2); c[2] = { ...c[2], bob: sm(seg(t, 0.05, 0.25)) * 0.12, o: { ...c[2].o, arms: { R: [lerp(30, 120, sm(seg(t, 0.1, 0.3))), 40], L: [lerp(8, 60, sm(seg(t, 0.1, 0.3))), 50] } } }; return { set: 'geneva', cam: mv([0, 1.7, 0.6], [0, 1.72, 0.3], [0, 1.6, -2.7], [0, 1.62, -2.7], t, { lf, fov: 32 }), actors: c, dof: { focus: 3.1, cinf: 7 } }; };
  SH.ge5 = (t, lf) => ({ set: 'geneva', cam: mv([1.5, 1.85, -1.3], [1.75, 1.8, -1.6], [3.1, 1.5, -3.4], [3.15, 1.45, -3.4], t, { lf, fov: 40, r0: -2, r1: 2 }), state: { hours: lerp(900, 1100, t), fine: t > 0.55 }, shake: t > 0.55 && t < 0.6 ? 1 : 0,
    actors: [P({ ...INSP, expr: t > 0.55 ? 'stern' : 'doubt', propL: C.clipboardProp, propR: t > 0.5 ? C.gavelProp : null, arms: { L: [40, 60], R: [t < 0.5 ? 20 : t < 0.55 ? lerp(40, 150, sm(seg(t, 0.5, 0.55))) : lerp(150, 70, outE(seg(t, 0.55, 0.62))), 30] }, look: -0.7, blink: blink(lf, 8) }, 2.6, -3.2)], dof: { focus: 1.8, cinf: 8 } });
  SH.ge6 = (t, lf) => ({ set: 'geneva', cam: mv([0, 1.6, 1.2], [0.4, 1.65, 0.9], [0, 1.5, -2.7], [0, 1.5, -2.7], t, { lf, fov: 36 }), actors: cartel(t, lf, 2), dof: { focus: 3.4, cinf: 6 } });
  SH.ge7 = (t, lf) => ({ set: 'geneva', cam: mv([0.3, 1.25, -0.6], [0.2, 1.15, -0.8], [0, 0.85, -1.5], [0, 0.85, -1.5], t, { lf, fov: 30 }), state: { coins: sm(seg(t, 0.03, 0.85)) }, dof: { focus: 0.8, cinf: 10 } });
  SH.ge8 = (t, lf) => ({ set: 'geneva', cam: mv([1.3, 1.8, -0.8], [1.55, 1.8, -1.1], [3.3, 1.65, -3.2], [3.3, 1.65, -3.2], t, { lf, fov: 44 }), state: { hours: 1001, fine: true },
    actors: [P({ ...CART('#d9a17b', '#24201e', '#3a2a20', '#1f3d7a'), expr: t > 0.3 ? 'shock' : 'doubt', shockLines: t > 0.3 ? 1 : 0, arms: { R: LA([10, 8], [80, 70], sm(seg(t, 0.3, 0.34))), L: LA([10, 8], [80, 70], sm(seg(t, 0.3, 0.34))) }, look: -0.6, blink: blink(lf, 2) }, 3.2, -2.5, { bob: 0.05 * sm(seg(t, 0.3, 0.32)) * (1 - sm(seg(t, 0.33, 0.37))) })], dof: { focus: 1.6, cinf: 8 } });
  SH.ge9 = (t, lf) => ({ set: 'geneva', cam: mv([0, 2.6, 3.0], [0, 3.2, 4.5], [0, 1.4, -2], [0, 1.6, -2], t, { lf, fov: 44 }), actors: cartel(t, lf).map((a, i) => { if (i === 2) return a; const w = walk(t, 0.45 + i * 0.03, 0.95, [a.x, a.z], [[-4.3, -3.2], [-3.6, -4.3], 0, [3.6, -4.3], [4.3, -3.2]][i]); return { ...a, x: w.x, z: w.z, bob: w.bob, o: { ...a.o, walk: w.walk, expr: 'stern' } }; }), state: { coins: 1 }, gain: L3([255, 226, 184], [150, 140, 130], t).map((v) => v / 255).reduce((s, v, i) => s + Math.round(v * 255).toString(16).padStart(2, '0'), '#'), dof: { focus: 6, cinf: 3 } });
  SH.ge10 = (t, lf) => ({ set: 'geneva', cam: mv([3.0, 2.2, -2.3], [3.2, 2.25, -2.6], [3.6, 2.0, -3.6], [3.6, 2.2, -3.6], t, { lf, fov: 30 }), state: { hours: 1000 }, dof: { focus: 1.6, cinf: 8 } });

  // ================= CH1 return / CH3 kitchen =================
  SH.ws11 = (t, lf) => { const [i, u] = part(t, 4);
    // "first the bulb was made to die early": the desk bulb flickers out
    if (i === 2) return { set: 'workshop', cam: mv([1.5, 1.0, -0.6], [1.4, 0.97, -0.75], [1.25, 0.9, -1.25], [1.25, 0.9, -1.25], u, { lf, fov: 28 }), state: { bulbLit: u < 0.35 || (u < 0.7 && Math.floor(lf / 6) % 3 !== 0) }, dof: { focus: 0.55, cinf: 12 } };
    return { set: 'workshop', cutIn: true, cam: mv([0.6, 1.65, 0.6], [0.6, 1.62, 0.9], [0.6, 1.55, -2.3], [0.6, 1.55, -2.3], t, { lf, fov: 30 }), state: { bulbLit: i < 2 },
      actors: [P({ ...SIEG, expr: t > 0.5 ? 'stern' : 'neutral', propR: C.bulbProp(true), arms: { R: [150, 20], L: [30, 60] }, look: 0, blink: blink(lf, 3) }, 0.6, -2.3)], dof: { focus: 3, cinf: 7 } }; };
  const kitchenDuo = (t, lf, eS, eR, talkS = false, extraR = {}) => [P({ ...SIEG, expr: eS, arms: { R: [40, 60], L: [30, 50] }, look: 0.5, talk: talkS ? flap(lf) : 0, blink: blink(lf, 3) }, 0.0, -2.1), P({ ...RUDI, expr: eR, arms: { R: [60, 50], L: [30, 40] }, look: -0.5, blink: blink(lf, 5), ...extraR }, 1.05, -2.0)];
  // Siegfried at the laptop: typing, then reacting to the order counter
  const typist = (t, lf, mood = 'smug', eu = 0) => P({ ...SIEG, expr: mood, euro: eu, arms: { R: [16 + Math.abs(Math.sin(lf * 0.9)) * 5, 38], L: [16 + Math.abs(Math.sin(lf * 0.9 + 1.5)) * 5, 38] }, look: 0.5, blink: blink(lf, 3) }, 0.45, -2.1);
  SH.ki1 = (t, lf) => { const d = kitchenDuo(t, lf, t > 0.6 ? 'grin' : 'smile', t > 0.6 ? 'grin' : 'doubt'); d[1] = { ...d[1], o: { ...d[1].o, arms: { R: [lerp(40, 85, sm(seg(t, 0.35, 0.45)) * (1 - sm(seg(t, 0.6, 0.68)))), 40], L: [30, 40] }, look: t < 0.6 ? -0.7 : -0.3 } }; d[0] = { ...d[0], o: { ...d[0].o, propR: t > 0.55 ? C.stickyProp('HEATBALL!') : null, arms: { R: [lerp(40, 150, sm(seg(t, 0.55, 0.67))), 20], L: [30, 50] } } };
    return { set: 'kitchen', cutIn: true, cam: mv([-1.5, 1.9, 2.0], [-0.6, 1.7, 1.6], [0.2, 1.1, -1.4], [0.2, 1.1, -1.4], t, { lf, fov: 40 }), state: { relabel: t > 0.6 ? 1 : 0, orders: 0 }, actors: d, dof: { focus: 3, cinf: 5 } }; };
  SH.ki2 = (t, lf) => { const [i, u] = part(t, 4), st = { relabel: t > 0.45 ? 1 : 0 };
    if (i === 0 || i === 2) return { set: 'kitchen', cam: mv([0.25, 1.15, -0.2], [0.2, 1.08, -0.4], [0.2, 0.98, -1.0], [0.2, 0.98, -1.0], u, { lf, fov: 30 }), state: st, dof: { focus: 0.6, cinf: 10 } };
    if (i === 1) return { set: 'kitchen', cam: mv([0.15, 1.45, 0.65], [0.12, 1.42, 0.45], [0.0, 1.2, -1.6], [0.0, 1.2, -1.6], u, { lf, fov: 42 }), state: st, shake: u > 0.78 && u < 0.86 ? 1 : 0,
      actors: [P({ ...SIEG, expr: u < 0.8 ? 'smile' : 'grin', propR: u < 0.8 ? C.stickyProp('HEATBALL') : null, arms: { R: [u < 0.5 ? 40 : u < 0.8 ? lerp(40, 160, sm(seg(u, 0.5, 0.7))) : lerp(160, 70, sm(seg(u, 0.8, 0.92))), 25], L: [30, 50] }, look: 0.5, blink: blink(lf, 3) }, -0.2, -1.95, { bob: u > 0.8 && u < 0.86 ? -0.03 : 0 })], dof: { focus: 2.4, cinf: 6 } };
    const d = kitchenDuo(t, lf, 'grin', 'grin'); d[0] = { ...d[0], o: { ...d[0].o, arms: { R: [lerp(40, 115, outE(u * 3)), 20], L: [lerp(30, 115, outE(u * 3)), 20] } } }; d[1] = { ...d[1], o: { ...d[1].o, arms: { R: [150, 20], L: [30, 40] } } };
    return { set: 'kitchen', cam: mv([0.6, 1.55, 0.95], [0.55, 1.52, 0.7], [0.45, 1.3, -1.8], [0.45, 1.3, -1.8], u, { lf, fov: 40 }), state: st, actors: d, dof: { focus: 2.6, cinf: 6 } }; };
  SH.ki3 = (t, lf) => { const [i, u] = part(t, 4), st = { relabel: 1, orders: 0 };
    if (i < 2) return { set: 'kitchen', cam: mv([1.05, 1.5, -0.1], [0.95, 1.46, -0.35], [0.5, 1.28, -1.6], [0.5, 1.3, -1.6], t * 2, { lf, fov: 42 }), state: st, actors: [typist(t, lf, 'smug')], dof: { focus: 0.6, cinf: 9 } };
    // 30 cents of every Heatball to a rainforest project
    if (i === 2) return { set: 'kitchen', cam: mv([0.45, 1.45, -0.35], [0.45, 1.43, -0.55], [0.45, 1.3, -2.1], [0.45, 1.31, -2.1], u, { lf, fov: 40 }), state: st,
      actors: [P({ ...SIEG, expr: u < 0.3 ? 'smile' : 'grin', propR: C.stickyProp('30 ct → REGENWALD'), arms: { R: [lerp(30, 140, sm(seg(u, 0.1, 0.35))), 25], L: [16, 38] }, look: 0.2, blink: blink(lf, 3) }, 0.45, -2.1)], dof: { focus: 1.7, cinf: 7 } };
    // "because, Siegfried argues..." - he makes the case, Rudolf nods along
    const d = [P({ ...SIEG, expr: 'smug', talk: flap(lf), arms: { R: [40, 50], L: [16, 38] }, look: 0.4, blink: blink(lf, 3) }, 0.45, -2.1), P({ ...RUDI, expr: 'grin', arms: { R: [30, 40], L: [8, 6] }, headTilt: Math.sin(lf * 0.25) * 6, look: -0.6, blink: blink(lf, 5) }, 1.15, -1.95)];
    return { set: 'kitchen', cam: mv([0.85, 1.5, 0.45], [0.8, 1.48, 0.2], [0.8, 1.32, -2.0], [0.8, 1.33, -2.0], u, { lf, fov: 42 }), state: st, actors: d, dof: { focus: 2.3, cinf: 6 } }; };
  SH.ki4 = (t, lf) => ({ set: 'kitchen', cam: mv([2.1, 0.8, -0.6], [2.2, 0.75, -1.0], [2.6, 0.55, -2.5], [2.6, 0.6, -2.5], t, { lf, fov: 34 }), actors: [hen(2.55, -2.35, 0.36, t > 0.4, lf)], dof: { focus: 1.6, cinf: 8 } });
  SH.ki5 = (t, lf) => ({ set: 'kitchen', cam: mv([0.6, 1.45, 0.9], [0.4, 1.5, 0.7], [0.2, 1.3, -1.8], [0.2, 1.3, -1.8], t, { lf, fov: 34 }), state: { relabel: 1 }, actors: kitchenDuo(t, lf, 'smug', 'smile', true), dof: { focus: 2.8, cinf: 6 } });
  SH.ki6 = (t, lf) => ({ set: 'kitchen', cam: mv([1.05, 1.5, -0.1], [0.95, 1.46, -0.35], [0.5, 1.28, -1.6], [0.5, 1.3, -1.6], t, { lf, fov: 42 }), state: { relabel: 1, orders: 0, warn: t > 0.3 }, actors: [typist(t, lf, t > 0.66 ? 'smug' : 'smile')], dof: { focus: 0.6, cinf: 10 } });
  SH.ki7 = (t, lf) => ({ set: 'kitchen', cam: mv([0.0, 1.7, 1.2], [0.0, 1.66, 0.8], [0.0, 1.55, -2.1], [0.0, 1.55, -2.1], t, { lf, fov: 30, r0: 1, r1: -1 }), state: { relabel: 1 },
    actors: [P({ ...SIEG, expr: 'smile', propR: C.bulbProp(true), arms: t > 0.35 ? { R: [150, 20], L: [lerp(30, 140, sm(seg(t, 0.35, 0.5))), 60] } : { R: [150, 20], L: [30, 50] }, headTilt: t > 0.35 ? 8 : 0, look: 0, talk: flap(lf), blink: blink(lf, 3) }, 0.0, -2.1)], dof: { focus: 3, cinf: 7 } });
  SH.ki8 = (t, lf) => ({ set: 'kitchen', cam: mv([1.05, 1.5, -0.1], [0.95, 1.46, -0.35], [0.5, 1.28, -1.6], [0.5, 1.3, -1.6], t, { lf, fov: 42 }), state: { relabel: 1, orders: lerp(0, 4000, sm(seg(t, 0.05, 0.75))), sold: t > 0.78 }, actors: [t < 0.4 ? typist(t, lf, 'smile') : { ...typist(t, lf, t < 0.75 ? 'shock' : 'grin', t > 0.75 ? 0.8 : 0), bob: 0.06 * sm(seg(t, 0.4, 0.42)) * (1 - sm(seg(t, 0.43, 0.47))) }], dof: { focus: 0.6, cinf: 9 } });
  SH.ki9 = (t, lf) => { const d = kitchenDuo(t, lf, 'shock', 'grin'); d[1] = { ...d[1], o: { ...d[1].o, arms: { R: [150 + Math.sin(lf * 0.5) * 20, 20], L: [30, 40] } } };
    return { set: 'kitchen', cam: mv([-1.4, 1.8, 2.2], [-1.0, 1.75, 1.8], [0.2, 1.2, -1.6], [0.2, 1.2, -1.6], t, { lf, fov: 40 }), state: { relabel: 1, orders: 4000 + 40000 * sm(t), sold: true },
    actors: [...d, P({ ...REP, expr: 'smile', propR: C.micProp, arms: { R: [95, 30], L: [8, 6] }, look: -0.7, talk: flap(lf), blink: blink(lf, 6) }, 1.4, -0.9), P({ ...CAMM, expr: 'neutral', propR: C.tvCamProp, arms: { R: [160, 20], L: [140, 30] }, look: 0.6, blink: blink(lf, 7) }, -1.3, -2.0)], dof: { focus: 3.4, cinf: 4 } }; };
  SH.ki10 = (t, lf) => ({ set: 'kitchen', cam: mv([0.0, 1.7, 1.0], [0.0, 1.75, 0.6], [0.0, 1.6, -2.1], [0.0, 1.62, -2.1], t, { lf, fov: 30 }), state: { relabel: 1 },
    actors: [P({ ...SIEG, expr: 'doubt', arms: { R: [10, 90], L: [10, 90] }, look: lerp(-0.6, 0.6, sm(t)), blink: blink(lf, 3) }, 0.0, -2.1)], dof: { focus: 3, cinf: 7 } });

  // ================= CH4 airport =================
  SH.ap1 = (t, lf) => ({ set: 'warehouse', cutIn: true, cam: mv([24, 1.6, 8], [26, 2.4, 6], [40, 4.5, -18], [40, 4.5, -20], t, { lf, fov: 42, ease: sm }), dof: { focus: 30, cinf: 2 } });
  SH.ap2 = (t, lf) => ({ set: 'warehouse', cam: mv([-0.7, 1.9, 3.5], [-0.8, 1.95, 3.1], [-0.9, 1.6, 1.4], [-0.9, 1.6, 1.4], t, { lf, fov: 32 }),
    actors: [P({ ...OFF, expr: 'doubt', propR: C.bulbProp(false), arms: { R: [lerp(30, 140, outE(seg(t, 0.2, 0.5))), 30], L: [8, 6] }, look: -0.5, blink: blink(lf, 1) }, -0.45, 1.15)], dof: { focus: 1.6, cinf: 6 } });
  SH.ap3 = (t, lf) => ({ set: 'warehouse', cam: mv([0.0, 1.62, 5.4], [0.0, 1.62, 5.0], [0.0, 1.5, 2.4], [0.0, 1.5, 2.4], t, { lf, fov: 32 }),
    actors: [P({ ...SIEG, expr: t < 0.5 ? 'smile' : 'smug', propR: C.bulbProp(false), arms: { R: [140, 20], L: [8, 6] }, look: 0.6, talk: flap(lf, t < 0.5), blink: blink(lf, 3) }, -0.7, 2.5), P({ ...OFF, expr: 'smug', propL: C.clipboardProp, arms: { L: [30, 60], R: [6, 4] }, look: -0.6, talk: flap(lf, t > 0.55), blink: blink(lf, 1) }, 0.7, 2.3)], dof: { focus: 2.9, cinf: 7 } });
  SH.ap4 = (t, lf) => ({ set: 'warehouse', cam: mv([1.3, 1.6, -0.9], [1.55, 1.55, -1.4], [2.8, 1.1, -3.5], [2.8, 1.1, -3.5], t, { lf, fov: 34 }),
    actors: [P({ ...OFF2, expr: t > 0.5 ? 'smug' : 'neutral', arms: { R: [lerp(20, 80, sm(seg(t, 0.1, 0.4))), 60], L: [8, 6] }, look: t > 0.6 ? 0 : 0.6, blink: blink(lf, 2) }, 2.5, -4.35)], state: {}, deskLit: t > 0.4, dof: { focus: 2.6, cinf: 7 } });
  SH.ap5 = (t, lf) => ({ set: 'warehouse', cam: mv([-0.9, 2.0, 7.3], [0.5, 1.85, 6.5], [0.5, 1.35, 1.6], [0.7, 1.35, 1.2], t, { lf, fov: 42, ease: sm }),
    actors: [P({ ...OFF, expr: 'stern', propR: C.clipboardProp, arms: { R: [40, 70], L: [6, 4] }, look: 0.3, talk: flap(lf, t > 0.3 && t < 0.8), blink: blink(lf, 1) }, 0.6, 3.4), P({ ...LAWYER, expr: t > 0.6 ? 'shock' : 'doubt', propL: C.docProp, arms: { L: [40, 60], R: [8, 6] }, look: -0.4, blink: blink(lf, 8) }, 1.8, 2.8),
      W({ skin: '#e2a982', top: '#f2f2ea', pants: '#3a3f4a', coat: true, glasses: true, hair: C.hairShort('#8d8a86'), expr: t > 0.55 ? 'smug' : 'neutral', propR: C.bulbProp(t > 0.55), arms: { R: [t > 0.5 ? lerp(40, 160, outE(seg(t, 0.5, 0.6))) : 30, 20], L: [8, 6] }, look: -0.5, blink: blink(lf, 9) }, walk(t, 0.05, 0.45, [-2.4, 1.6], [-0.6, 2.9]))], dof: { focus: 6.5, cinf: 4 } });
  SH.ap6 = (t, lf) => ({ set: 'warehouse', cam: mv([-6.5, 1.3, 2.5], [-5.5, 1.4, 2.0], [-6.4, 1.2, -1], [-6.4, 1.2, -1], t, { lf, fov: 38, r0: 2, r1: -1 }), shake: t > 0.5 && t < 0.55 ? 1 : 0,
    actors: [P({ ...OFF2, expr: 'stern', propR: C.stickyProp('SEIZED'), arms: { R: [t < 0.4 ? 40 : t < 0.5 ? lerp(40, 150, sm(seg(t, 0.4, 0.5))) : lerp(150, 85, outE(seg(t, 0.5, 0.58))), 20], L: [8, 6] }, look: -0.4, blink: blink(lf, 2) }, -5.5, 0.25)], dof: { focus: 3.4, cinf: 6 } });
  SH.ap7 = (t, lf) => { const [i, u] = part(t, 2);
    if (i === 0) return { set: 'warehouse', cam: mv([3.0, 3.0, -16], [2.7, 3.3, -17], [8, 1.5, -26], [8, 1.3, -27], u, { lf, fov: 46, ease: sm }), dof: { focus: 9, cinf: 2 }, gain: mixHex('#c8c0b8', '#8e8790', u) };
    // callback to the cold open: the "IT'S A HEATER!" box, left in the dark
    return { set: 'warehouse', cam: mv([-0.55, 1.9, 3.7], [-0.75, 1.82, 3.15], [-1.2, 1.5, 1.65], [-1.2, 1.5, 1.65], u, { lf, fov: 34 }), state: { sticky: 1 }, dof: { focus: 1.6, cinf: 8 }, gain: u < 0.62 ? mixHex('#8e8790', '#76707c', u) : '#4a4652' }; };
  SH.ap8 = (t, lf) => { const w = walk(t, 0.72, 1.0, [-0.4, 2.5], [-2.6, 2.2]); return { set: 'warehouse', cam: mv([0, 1.62, 4.6], [0, 1.62, 4.2], [-0.4, 1.5, 2.4], [-0.7, 1.5, 2.4], t, { lf, fov: 32 }),
    actors: [W({ ...SIEG, expr: t > 0.4 ? 'stern' : 'doubt', propR: t > 0.55 ? C.docProp : null, arms: { R: [lerp(8, 70, sm(seg(t, 0.4, 0.6))), 60], L: [8 + Math.sin(lf * 0.3) * 14 * (t > 0.72), 6] }, look: t > 0.7 ? -0.8 : 0, blink: blink(lf, 3) }, w)], dof: { focus: 2.2, cinf: 8 } }; };

  // ================= CH5 court =================
  const courtCast = (t, lf, o = {}) => [P({ ...JUDGE, expr: o.judge || 'neutral', propR: o.gavel !== undefined ? C.gavelProp : null, arms: { R: o.gavel !== undefined ? [lerp(25, 140, o.gavel), lerp(10, 30, o.gavel)] : [8, 6], L: [10, 6] }, talk: o.jTalk ? flap(lf) : 0, blink: blink(lf, 4) }, 0, -6.1, { y: 0.75 }),
    P({ ...SIEG, expr: o.sieg || 'neutral', arms: o.point ? { R: [100, 10], L: [8, 6] } : { R: [8, 6], L: [8, 6] }, look: o.point ? -0.8 : 0.4, talk: o.sTalk ? flap(lf) : 0, blink: blink(lf, 3) }, -2.6, -3.3),
    P({ ...LAWYER, expr: o.law || 'stern', propL: C.docProp, arms: { L: [30, 60], R: [8, 6] }, look: -0.4, blink: blink(lf, 8) }, 2.6, -3.3)];
  SH.cr1 = (t, lf) => ({ set: 'court', cutIn: true, cam: mv([0, 2.8, 3.4], [0, 2.2, 2.2], [0, 1.6, -4], [0, 1.6, -4.5], t, { lf, fov: 44, ease: sm }), state: { placard: 'VERWALTUNGSGERICHT AACHEN · JULI 2011', score: [0, 0] }, actors: courtCast(t, lf), dof: { focus: 6, cinf: 3 } });
  SH.cr2 = (t, lf) => ({ set: 'court', cam: mv([0.6, 1.3, -2.2], [0.4, 1.25, -2.6], [0, 1.15, -3.6], [0, 1.15, -3.6], t, { lf, fov: 30, r0: -1, r1: 1 }), state: { placard: 'VERWALTUNGSGERICHT AACHEN · JULI 2011', evLit: t > 0.5 }, dof: { focus: 1.0, cinf: 10 } });
  SH.cr3 = (t, lf) => ({ set: 'court', cam: mv([-1.6, 1.7, -0.4], [-1.9, 1.7, -0.9], [-3.4, 1.4, -3.6], [-3.4, 1.4, -3.6], t, { lf, fov: 36 }), state: { placard: 'VERWALTUNGSGERICHT AACHEN · JULI 2011' }, actors: courtCast(t, lf, { sieg: 'grin', point: true, sTalk: true }), dof: { focus: 3.4, cinf: 6 } });
  SH.cr4 = (t, lf) => ({ set: 'court', cam: mv([0, 2.0, -2.2], [0, 2.05, -2.6], [0, 2.1, -6.1], [0, 2.15, -6.1], t, { lf, fov: 32 }), state: { placard: 'VERWALTUNGSGERICHT AACHEN · JULI 2011' }, actors: courtCast(t, lf, { judge: t > 0.4 ? 'stern' : 'doubt', jTalk: t > 0.4 }), dof: { focus: 3.9, cinf: 6 } });
  SH.cr5 = (t, lf) => ({ set: 'court', cam: mv([0, 2.2, 1.5], [0, 2.3, 0.6], [0, 1.9, -5.5], [0, 2.0, -5.5], t, { lf, fov: 38 }), state: { placard: 'VERWALTUNGSGERICHT AACHEN · JULI 2011', score: [1, 0] }, actors: courtCast(t, lf, { judge: 'stern', gavel: sm(seg(t, 0.55, 0.7)), sieg: t > 0.7 ? 'shock' : 'neutral', law: 'smug' }), dof: { focus: 7, cinf: 3 } });
  SH.cr6 = (t, lf) => ({ set: 'court', cutIn: true, cam: mv([2.5, 3.0, 2.0], [1.5, 2.8, 1.2], [0, 3.4, -6.9], [0, 3.5, -6.9], t, { lf, fov: 38 }), state: { placard: 'OBERVERWALTUNGSGERICHT MÜNSTER · FEB 2012', score: [2, 0] }, actors: courtCast(t, lf, { judge: 'stern', gavel: sm(seg(t, 0.5, 0.65)), sieg: 'doubt', law: 'smug' }), dof: { focus: 9, cinf: 2 } });
  SH.cr7 = (t, lf) => ({ set: 'court', cutIn: true, cam: mv([-2.5, 3.0, 2.0], [-1.5, 2.8, 1.2], [0, 3.4, -6.9], [0, 3.5, -6.9], t, { lf, fov: 38 }), state: { placard: 'VERWALTUNGSGERICHT AACHEN · JUNI 2012', score: [3, 0] }, actors: courtCast(t, lf, { judge: 'stern', gavel: sm(seg(t, 0.55, 0.7)), sieg: 'smile', sTalk: t < 0.5, law: 'smug' }), dof: { focus: 9, cinf: 2 } });
  SH.cr8 = (t, lf) => { const [i, u] = part(t, 3), st = { placard: 'VERWALTUNGSGERICHT AACHEN · JUNI 2012', score: [3, 0] };
    if (i < 2) return { set: 'court', cam: mv([3.4, 3.2, -4.4], [3.6, 3.25, -4.8], [4.2, 3.4, -6.9], [4.2, 3.4, -6.9], t * 1.5, { lf, fov: 36, r0: -2, r1: 2 }), state: st, dof: { focus: 2.5, cinf: 6 } };
    const c = courtCast(t, lf, { judge: 'stern', sieg: 'doubt', law: 'smug' }); c[1] = { ...c[1], o: { ...c[1].o, sweat: 1 + (lf * 0.02) % 1, headTilt: lerp(0, -12, sm(u)), look: 0.2 }, bob: -0.04 * sm(u) };
    return { set: 'court', cam: mv([-2.1, 1.75, -1.55], [-2.25, 1.7, -1.85], [-2.6, 1.5, -3.3], [-2.6, 1.45, -3.3], u, { lf, fov: 36 }), state: st, actors: c, dof: { focus: 1.6, cinf: 8 } }; };
  SH.cr9 = (t, lf) => { const c = courtCast(t, lf, { sieg: t > 0.2 ? 'grin' : 'neutral', law: t > 0.55 ? 'shock' : 'stern' }); if (t > 0.2) c[1] = { ...c[1], bob: Math.abs(Math.sin(lf * 0.25)) * 0.03, o: { ...c[1].o, arms: { R: [lerp(8, 165, sm(seg(t, 0.22, 0.36))), lerp(6, 10, sm(seg(t, 0.22, 0.29)))], L: [lerp(8, 165, sm(seg(t, 0.24, 0.38))), lerp(6, 10, sm(seg(t, 0.24, 0.31)))] } } };
    return { set: 'court', cam: mv([-2.6, 1.6, -0.9], [-2.6, 1.62, -1.3], [-2.6, 1.55, -3.3], [-2.6, 1.55, -3.3], t, { lf, fov: 34 }), state: { placard: 'VERWALTUNGSGERICHT AACHEN · JUNI 2012', score: [3, 0] }, actors: c, dof: { focus: 2.2, cinf: 7 } }; };

  // ================= CH6 store + workshop =================
  SH.ws12 = (t, lf) => ({ set: 'workshop', cutIn: true, cam: mv([0.4, 1.6, 1.4], [0.6, 1.55, 0.9], [0.6, 1.3, -2.2], [0.6, 1.3, -2.2], t, { lf, fov: 34 }),
    actors: [P({ ...SIEG, expr: t < 0.35 ? 'doubt' : t < 0.75 ? 'smug' : 'grin', mark: t > 0.78 ? '!' : null, markK: Math.min(1, (t - 0.78) / 0.06), propR: t < 0.35 || t > 0.78 ? C.magnifierProp : null, propL: t >= 0.35 && t <= 0.78 ? C.newspaperProp('HEATBALL!') : null, arms: (() => { const k = sm(seg(t, 0.33, 0.38)) * (1 - sm(seg(t, 0.76, 0.82))); return { R: LA([150, 30], [80, 60], k), L: [lerp(30, 110, sm(seg(t, 0.35, 0.42)) * (1 - sm(seg(t, 0.76, 0.82)))), lerp(60, 40, k)] }; })(), look: -0.3, blink: blink(lf, 3) }, 0.6, -2.3)], dof: { focus: 3, cinf: 6 } });
  SH.st1 = (t, lf) => ({ set: 'store', cutIn: true, cam: mv([0, 1.6, 2.8], [0, 1.5, 0.4], [0, 1.2, -6], [0, 1.2, -6], t, { lf, fov: 44, ease: sm }),
    actors: [W({ ...SIEG, expr: 'smug', arms: { R: [12 + Math.sin(lf * 0.3) * 14, 8], L: [12 - Math.sin(lf * 0.3) * 14, 8] }, look: 0.4, blink: blink(lf, 3) }, walk(t, 0.0, 0.85, [-0.6, -7.2], [-0.6, -3.4])), W({ ...RUDI, expr: 'smile', arms: { R: [12 - Math.sin(lf * 0.3) * 14, 8], L: [12 + Math.sin(lf * 0.3) * 14, 8] }, look: -0.4, blink: blink(lf, 5) }, walk(t, 0.05, 0.9, [0.6, -7.5], [0.6, -3.6]))], dof: { focus: 4, cinf: 3 } });
  SH.st2 = (t, lf) => ({ set: 'store', cam: mv([-1.4, 1.45, -1.6], [-1.5, 1.4, -2.6], [-2.8, 1.15, -3.2], [-2.8, 1.15, -4.2], t, { lf, fov: 38, ease: sm }), dof: { focus: 1.5, cinf: 7 },
    actors: [P({ ...RUDI, expr: t > 0.5 ? 'grin' : 'doubt', propR: t > 0.55 ? C.bulbProp(false) : null, arms: { R: [t < 0.55 ? lerp(20, 95, sm(seg(t, 0.25, 0.5))) : lerp(95, 150, outE(seg(t, 0.55, 0.7))), 30], L: [8, 6] }, look: -0.8, blink: blink(lf, 5) }, -2.2, -3.9)] });
  SH.st3 = (t, lf) => ({ set: 'store', cam: mv([0, 1.55, 1.2], [0, 1.5, 0.8], [0, 1.25, -1.6], [0, 1.25, -1.6], t, { lf, fov: 34 }), state: { relabel: t > 0.55 ? 1 : 0 },
    actors: [P({ ...SIEG, expr: t > 0.55 ? 'grin' : 'smug', propR: t > 0.6 ? C.stickyProp('HEATBALL 2.0!') : null, arms: { R: [lerp(8, 150, sm(seg(t, 0.6, 0.71))), 10], L: [8, 6] }, look: 0.6, blink: blink(lf, 3) }, -0.7, -1.95), P({ ...RUDI, expr: t > 0.55 ? 'grin' : 'neutral', arms: { R: [lerp(30, 90, sm(seg(t, 0.3, 0.55))), 70], L: [8, 6] }, look: -0.4, blink: blink(lf, 5) }, 0.7, -1.95)], dof: { focus: 2.6, cinf: 6 } });
  SH.st4 = (t, lf) => ({ set: 'store', cam: mv([0, 1.35, -0.3], [0, 1.25, -0.55], [0, 1.15, -1.2], [0, 1.12, -1.2], t, { lf, fov: 30 }), state: { relabel: 1 }, dof: { focus: 0.7, cinf: 9 } });
  SH.st5 = (t, lf) => ({ set: 'store', cam: mv([0, 1.62, 1.4], [0, 1.62, 1.0], [0, 1.5, -1.95], [0, 1.5, -1.95], t, { lf, fov: 34 }), state: { relabel: 1 },
    actors: [P({ ...OFF, expr: 'doubt', propL: C.clipboardProp, arms: { L: [30, 60], R: [8, 6] }, look: 0.5, talk: flap(lf, t < 0.45), blink: blink(lf, 1) }, -0.7, -1.95), P({ ...SIEG, expr: 'smug', propR: C.bulbProp(true), arms: { R: [150, 20], L: [8, 6] }, look: -0.5, talk: flap(lf, t > 0.5), blink: blink(lf, 3) }, 0.7, -1.95)], dof: { focus: 3.3, cinf: 6 } });
  SH.ki11 = (t, lf) => { const [i, u] = part(t, 4), st = { relabel: 1, orders: lerp(0, 10000, sm(seg(t, 0.1, 0.8))) };
    // "not in a courtroom - in a sales report": Rudolf brings the printout, Siegfried reads it
    if (i === 2) return { set: 'kitchen', cam: mv([0.85, 1.5, 0.45], [0.8, 1.48, 0.2], [0.8, 1.32, -2.0], [0.8, 1.33, -2.0], u, { lf, fov: 42 }), state: st,
      actors: [P({ ...SIEG, expr: u < 0.5 ? 'doubt' : 'smug', arms: { R: [lerp(16, 70, sm(seg(u, 0.35, 0.55))), 40], L: [16, 38] }, look: 0.6, blink: blink(lf, 3) }, 0.45, -2.1),
        W({ ...RUDI, expr: 'grin', propL: C.docProp, arms: { L: [lerp(30, 75, sm(seg(u, 0.2, 0.45))), 50], R: [8 + Math.sin(lf * 0.3) * 12 * (1 - sm(seg(u, 0.25, 0.35))), 6] }, look: -0.6, blink: blink(lf, 5) }, walk(u, 0.0, 0.3, [1.6, -2.0], [1.1, -1.95]))], dof: { focus: 2.3, cinf: 6 } };
    return { set: 'kitchen', cutIn: true, cam: mv([1.05, 1.5, -0.1], [0.95, 1.46, -0.35], [0.5, 1.28, -1.6], [0.5, 1.3, -1.6], t, { lf, fov: 42 }), state: st, actors: [typist(t, lf, t > 0.75 ? 'grin' : 'smug', t > 0.75 ? 0.9 : 0)], dof: { focus: 0.6, cinf: 9 } }; };
  SH.st7 = (t, lf) => ({ set: 'store', cam: mv([0.4, 1.25, 0.9], [0.3, 1.3, 0.35], [0.25, 1.5, -2.1], [0.3, 1.55, -2.1], t, { lf, fov: 40, r0: -3, r1: -1 }), state: { relabel: 1 },
    actors: [P({ ...SIEG, expr: t < 0.5 ? 'smug' : 'grin', propR: C.bulbProp(true), arms: { R: [lerp(60, 160, sm(seg(t, 0.1, 0.35))), 10], L: [30, 50] }, look: 0.4, talk: 0, blink: blink(lf, 3), euro: t > 0.6 ? 0.6 : 0 }, -0.6, -1.95), P({ ...RUDI, expr: 'grin', arms: { R: [40, 60], L: [8, 6] }, look: -0.6, blink: blink(lf, 5) }, 1.25, -2.45)], dof: { focus: 2.6, cinf: 6 } });
  SH.st6 = (t, lf) => ({ set: 'store', cam: mv([0, 1.9, 2.6], [0, 1.7, 1.8], [0, 1.4, -1.9], [0, 1.45, -1.9], t, { lf, fov: 40 }), state: { relabel: 1 },
    actors: [P({ ...SIEG, expr: 'grin', propR: C.bulbProp(true), arms: { R: [165, 10], L: [lerp(8, 140, sm(seg(t, 0.3, 0.45))), 30] }, look: 0.4, blink: blink(lf, 3) }, -0.7, -1.95, { bob: Math.abs(Math.sin(lf * 0.22)) * 0.04 }), P({ ...RUDI, expr: 'grin', arms: { R: [165, 10], L: [lerp(8, 140, sm(seg(t, 0.35, 0.5))), 30] }, look: -0.4, blink: blink(lf, 5) }, 0.7, -1.95, { bob: Math.abs(Math.sin(lf * 0.22 + 1.2)) * 0.04 })], dof: { focus: 3.8, cinf: 5 } });

  // ================= ENDING =================
  SH.en1 = (t, lf) => ({ set: 'warehouse', cutIn: true, state: { noShafts: true }, cam: mv([8.5, 3.0, -17.6], [21, 3.8, -18.4], [30, 2.8, -18], [42, 3.4, -20], t, { lf, fov: 44, ease: sm }), dof: { focus: 14, cinf: 2 }, gain: '#f2e6d6' });
  SH.en2 = (t, lf) => ({ set: 'geneva', cutIn: true, cam: mv([0, 2.4, 2.6], [0, 2.2, 1.6], [0, 1.4, -2], [0, 1.4, -2], t, { lf, fov: 40 }), actors: cartel(t, lf), state: { coins: 1 }, dof: { focus: 4.5, cinf: 3 } });
  SH.en3 = (t, lf) => ({ set: 'workshop', cutIn: true, cam: mv([1.3, 1.25, 0.2], [1.25, 1.15, -0.2], [1.25, 0.85, -1.25], [1.25, 0.85, -1.25], t, { lf, fov: 34 }), state: { stamp: 1 }, dof: { focus: 1.1, cinf: 10 } });
  SH.en4 = (t, lf) => ({ set: 'firestation', cutIn: true, cam: mv([3.5, 1.7, 2.5], [2.9, 1.75, -0.4], [0, 2.0, -4.5], [2.3, 1.5, -3.6], t, { lf, fov: 44, ease: sm }),
    actors: [W({ ...FIRE, expr: t > 0.6 ? 'smile' : 'neutral', propR: C.hoseProp, arms: { R: [30, 40], L: [8 + Math.sin(lf * 0.3) * 12 * (1 - sm(seg(t, 0.42, 0.55))), 6] }, headTilt: -10 * sm(seg(t, 0.6, 0.67)), look: t > 0.6 ? -0.2 : -0.5, blink: blink(lf, 9) }, walk(t, 0.0, 0.5, [4.2, -5.2], [2.4, -3.6]))], dof: { focus: 5, cinf: 3 } });
  SH.en5 = (t, lf) => ({ set: 'firestation', cam: mv([1.9, 3.3, -1.2], [1.7, 3.5, -1.8], [1.4, 3.75, -2.6], [1.4, 3.8, -2.6], t, { lf, fov: lerp(34, 24, t) }), dof: { focus: lerp(1.6, 0.9, t), cinf: 10 } });
  SH.en6 = (t, lf) => ({ set: 'firestation', cam: mv([1.75, 3.55, -1.55], [1.6, 3.62, -1.85], [1.4, 3.8, -2.6], [1.4, 3.82, -2.6], t, { lf, fov: 30 }), fade: clamp((t - 0.82) / 0.18), dof: { focus: 0.85, cinf: 5 } });

  // engine hook: desk lamp gag in the warehouse
  const ap4 = SH.ap4; SH.ap4 = (t, lf) => { const s = ap4(t, lf); s.state = { deskLit: t > 0.4 }; return s; };

  // ---------- comedy & info layer: reaction FX, screen shake, pop-up captions ----------
  const win = (t, a, b) => (t >= a && t <= b ? (t - a) / (b - a) : null);
  const cap = (t, a, b, text, o = {}) => { const k = win(t, a, b); return k === null ? undefined : { text, k: Math.round(k * 40) / 40, ...o }; };
  const hit = (t, at, len = 0.08) => (t >= at && t < at + len ? 1 - (t - at) / len : 0);
  const fx = (id, fn) => { const f0 = SH[id]; if (f0) SH[id] = (t, lf) => { const s = f0(t, lf); fn(s, t, lf); return s; }; };
  const A = (s, i, o) => { if (s.actors && s.actors[i]) s.actors[i] = { ...s.actors[i], o: { ...s.actors[i].o, ...o } }; };
  fx('co1', (s, t) => { s.caption = cap(t, 0.12, 0.99, '40,000', { sub: 'SEIZED BY GERMAN CUSTOMS', top: true }); });
  fx('co3', (s, t) => { if (t < 0.55) A(s, 0, { mark: '?', markK: Math.min(1, t / 0.08) }); });
  fx('co5', (s, t) => { s.caption = cap(t, 0.3, 0.95, '95% HEAT', { sub: 'ONLY 5% LIGHT' }); });
  fx('co7', (s, t) => { s.shake = hit(t, 0.6); });
  fx('ws3', (s, t) => { s.shake = hit(t, 0.58, 0.1) * 1.4; s.caption = cap(t, 0.6, 0.98, 'BANNED', { bg: '#c42b22', col: '#ffffff', sub: 'EU REGULATION 244/2009', top: true }); });
  fx('ki6', (s, t) => { s.caption = cap(t, 0.7, 0.98, 'NOT SUITABLE FOR LIGHTING', { sub: 'THE HEATBALL WARNING LABEL', size: 72 }); });
  fx('ws9', (s, t) => { if (t > 0.3) A(s, 0, { mark: '!', markK: Math.min(1, (t - 0.3) / 0.08), expr: 'grin' }); });
  fx('ge3', (s, t) => { s.caption = cap(t, 0.15, 0.95, '2,500 h', { sub: 'A GOOD BULB IN 1924', top: true }); });
  fx('ge4', (s, t) => { [0, 1, 3, 4].forEach((i) => A(s, i, { shockLines: Math.min(1, t * 3), expr: 'shock' })); });
  fx('ge5', (s, t) => { if (t > 0.55) s.caption = cap(t, 0.55, 0.98, '1,000 h MAX', { bg: '#c42b22', col: '#ffffff', top: true }); });
  fx('ge8', (s, t) => { s.caption = cap(t, 0.05, 0.75, 'FINED IN CHF', { sub: 'LONGER LIFE = BIGGER FINE', top: true }); });
  fx('ki3', (s, t) => { s.caption = t < 0.5 ? cap(t, 0.08, 0.48, '€1.69', { sub: 'PER "HEATER"' }) : cap(t, 0.53, 0.74, '30¢ EACH', { sub: 'TO A RAINFOREST PROJECT' }); });
  fx('ki8', (s, t) => { if (t > 0.6) s.caption = cap(t, 0.6, 1.0, 'SOLD OUT', { bg: '#c42b22', col: '#ffffff' }); });
  fx('ki7', (s, t) => { A(s, 0, { euro: 0.5 + 0.5 * Math.abs(Math.sin(t * 12)) }); });
  fx('ap2', (s, t) => { A(s, 0, { mark: '?', markK: Math.min(1, t / 0.1) }); });
  fx('ap3', (s, t) => { if (t > 0.55) A(s, 1, { mark: '?', markK: Math.min(1, (t - 0.55) / 0.08) }); if (t > 0.6) A(s, 0, { sweat: 0.2 + (t - 0.6) * 2 }); });
  fx('ap4', (s, t) => { if (t > 0.45) A(s, 0, { mark: '!', markK: Math.min(1, (t - 0.45) / 0.08) }); });
  fx('ap5', (s, t) => { s.caption = cap(t, 0.25, 0.95, 'SHIPMENT HELD', { bg: '#c42b22', col: '#ffffff', top: true }); });
  fx('cr1', (s, t) => { s.caption = cap(t, 0.02, 1.0, 'ROUND 1', { sub: 'AACHEN · 2011', top: true }); });
  fx('cr5', (s, t) => { s.shake = hit(t, 0.7); if (t > 0.72) A(s, 1, { sweat: (t - 0.72) * 3 }); });
  fx('cr6', (s, t) => { s.shake = hit(t, 0.65); s.caption = cap(t, 0.05, 0.95, 'ROUND 2', { sub: 'MÜNSTER · FEB 2012', top: true }); });
  fx('cr7', (s, t) => { s.shake = hit(t, 0.68) * 1.3; s.caption = cap(t, 0.1, 0.6, 'ROUND 3', { sub: 'AACHEN · JUNE 2012', top: true }); });
  fx('cr9', (s, t) => { s.caption = cap(t, 0.2, 0.49, '"A SUCCESS."', { top: true }); });
  fx('st5', (s, t) => { if (t < 0.5) A(s, 0, { mark: '?', markK: Math.min(1, t / 0.08) }); });
  fx('ki11', (s, t) => { if (t > 0.76) s.caption = cap(t, 0.76, 1.0, 'SOLD', { bg: '#c42b22', col: '#ffffff' }); });
  fx('en4', (s, t) => { s.caption = cap(t, 0.3, 0.95, 'LIVERMORE, CALIFORNIA', { sub: 'GLOWING SINCE 1901', size: 84, top: true }); });
  fx('en5', (s, t) => { s.caption = cap(t, 0.2, 0.95, '1,500,000+ HOURS', { size: 100 }); });
  // ---------- camera director: snap/crash zoom (punch-in) on punchlines ----------
  const punch = (id, at, k = 0.78) => fx(id, (s, t) => { if (!s.cam) return; const e = sm(clamp((t - at) / 0.09)); s.cam = { ...s.cam, fov: (s.cam.fov || 36) * (1 - (1 - k) * e) }; });
  punch('co8', 0.25); punch('ws7', 0.45, 0.8); punch('ge4', 0.35, 0.75); punch('ki5', 0.3, 0.82); punch('ap4', 0.45, 0.84); punch('cr9', 0.55, 0.75); punch('st4', 0.1, 0.8); punch('en6', 0.25, 0.85);
  return SH;
}
