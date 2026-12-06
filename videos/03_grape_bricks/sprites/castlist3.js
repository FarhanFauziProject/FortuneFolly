// Cast of "They Banned Wine, So California Sold It as a Brick" (rig v2 cut-outs, 1920s-30s wardrobe).
// Names match the Blender cast (blender/sets/cast.py). Real people are generic cartoons; Willebrandt follows the
// reference photo only in broad strokes (dark waved bob, dark dress with a white collar).
const suit = (top, tie, o = {}) => ({ outfit: 'suit', top, pants: top, tie, shoes: '#241a14', ...o });
const fed = (col) => ({ style: 'fedora', col });
const wb = { skin: '#f0c9a8', hair: { style: 'bob', col: '#3e2a1e' }, lashes: true, outfit: 'robe', top: '#2e2a2c', pants: '#2e2a2c', shoes: '#1a1412' };
const agent = suit('#9a8c6c', '#2a2a2a', { skin: '#e2ad88', hair: { style: 'short', col: '#2a2018' }, hat: fed('#3a3a3a'), lines: 1 });
const partner = suit('#7f7052', '#5a2a2a', { skin: '#d9a07a', hair: { style: 'short', col: '#5a3a2a' }, hat: fed('#5a4a3a'), moustache: '#5a3a2a' });

export const CAST = {
  customer: suit('#6d5a45', '#2f4f7c', { skin: '#eab58e', hair: { style: 'short', col: '#5a3b26' }, pants: '#4a4038', glasses: true }),
  cust_str: suit('#6d5a45', '#2f4f7c', { skin: '#eab58e', hair: { style: 'short', col: '#5a3b26' }, pants: '#4a4038', glasses: true, hat: fed('#4a4038') }),
  salesman: suit('#8a7a5a', '#7a2a2a', { skin: '#dfa47c', hair: { style: 'slick', col: '#1d1a18' }, hat: fed('#6a5a42'), moustache: '#1d1a18', build: 1.12 }),
  serviceman: { skin: '#e2a982', hair: { style: 'short', col: '#8a5a2a' }, hat: { style: 'service', col: '#3f5b3a' }, outfit: 'uniform', top: '#3f5b3a', tie: '#2a2f24', pants: '#34492f', shoes: '#1a1412' },
  willebrandt: wb, wb_frm: wb, wb_str: { ...wb, hat: { style: 'cloche', col: '#2e2c30' } }, wb_cap: { ...wb, hat: { style: 'cloche', col: '#2e2c30' } },
  woodcock: suit('#2a3550', '#5a2a2a', { skin: '#efc6a2', hair: { style: 'sides', col: '#8a8a8a' }, glasses: true, lines: 2, build: 1.15 }),
  reporter0: suit('#5a5048', '#3a2a2a', { skin: '#e8b58f', hair: { style: 'short', col: '#2a2018' }, hat: fed('#4a4038') }),
  reporter1: suit('#3a4050', '#6a2a2a', { skin: '#c98d6b', hair: { style: 'short', col: '#6a4a2a' }, hat: fed('#2a2a2a') }),
  reporter2: suit('#6a5a48', '#2a3a5a', { skin: '#efc3a0', hair: { style: 'short', col: '#1a1a1a' }, hat: fed('#5a4a3a'), moustache: '#1a1a1a' }),
  reporter3: suit('#4a4a4a', '#5a4a2a', { skin: '#dfa47c', hair: { style: 'short', col: '#8a6a3a' }, hat: fed('#3a3a3a') }),
  board0: suit('#2e3a2e', '#3a2a2a', { skin: '#efc6a2', hair: { style: 'slick', col: '#7a7a7a' }, lines: 2 }),
  board1: suit('#3a3a46', '#3a2a2a', { skin: '#e2ad88', hair: { style: 'sides', col: '#7a7a7a' }, lines: 2, build: 1.2 }),
  board2: suit('#46362e', '#3a2a2a', { skin: '#efc3a0', hair: { style: 'short', col: '#9a9a9a' }, glasses: true, lines: 2 }),
  board3: suit('#2e2e36', '#3a2a2a', { skin: '#d9a07a', hair: { style: 'sides', col: '#6a6a6a' }, moustache: '#6a6a6a', lines: 2 }),
  board4: suit('#3e3a2e', '#3a2a2a', { skin: '#efc6a2', hair: { style: 'short', col: '#b8b2a8' }, lines: 2, build: 1.1 }),
  inspector: suit('#5a5a5e', '#2a2a4a', { skin: '#e7b391', hair: { style: 'short', col: '#4a3a2a' }, hat: fed('#4a4a4e'), glasses: true }),
  clerk: { skin: '#efc6a2', hair: { style: 'bun', col: '#8a5a2a' }, lashes: true, outfit: 'shirt', top: '#e8e2d2', tie: undefined, pants: '#5a6a7a', shoes: '#2a1d17', cuffs: true },
  agent, partner, agent_nyc: agent, partner_nyc: partner,
  manager: suit('#3a3a44', '#7a2a2a', { skin: '#e8b58f', hair: { style: 'slick', col: '#1a1a1a' }, moustache: '#1a1a1a', build: 1.1 }),
  sales1: suit('#7a6a4a', '#2a4a6a', { skin: '#eab58e', hair: { style: 'short', col: '#6a4a2a' } }),
  sales2: suit('#5a6a5a', '#6a3a2a', { skin: '#dfa47c', hair: { style: 'sides', col: '#3a3a3a' }, build: 1.15 }),
  judge: { skin: '#efc3a0', hair: { style: 'sides', col: '#d0d0d0' }, glasses: true, lines: 2, outfit: 'robe', top: '#1f1d24', pants: '#1f1d24', shoes: '#1a1614' },
  defendant1: suit('#5a4a3a', '#2a3a5a', { skin: '#e8b58f', hair: { style: 'short', col: '#3a2a1a' } }),
  defendant2: suit('#4a4a50', '#5a2a2a', { skin: '#dfa47c', hair: { style: 'sides', col: '#5a5a5a' }, build: 1.15 }),
  druggist: { skin: '#eab58e', hair: { style: 'slick', col: '#3a3a3a' }, glasses: true, outfit: 'shirt', top: '#f2f0ea', tie: '#2a3a6a', pants: '#3a3a40', shoes: '#1a1412', cuffs: true },
  neighbor: { skin: '#efc6a2', hair: { style: 'bob', col: '#6a3a2a' }, lashes: true, outfit: 'robe', top: '#8a5a6a', pants: '#8a5a6a', shoes: '#3a2a20', hat: { style: 'cloche', col: '#5a3a4a' } },
  friend: { skin: '#c98d6b', hair: { style: 'bob', col: '#2a1a1a' }, lashes: true, outfit: 'robe', top: '#4a6a7a', pants: '#4a6a7a', shoes: '#2a1d17', hat: { style: 'cloche', col: '#2a4a5a', trim: '#e8e0c8' } },
  grower: { skin: '#c98d6b', hair: { style: 'short', col: '#6a4a2a' }, hat: { style: 'straw' }, outfit: 'shirt', top: '#d8cfb8', pants: '#3d5a80', shoes: '#4a3020', stubble: 0.1 },
  grower2: { skin: '#b07a55', hair: { style: 'short', col: '#2a1a1a' }, hat: { style: 'straw', band: '#2a4a6a' }, outfit: 'shirt', top: '#e8e0c8', pants: '#5a4a3a', shoes: '#3a2a1e', moustache: '#2a1a1a' },
  capone: suit('#121216', '#1a1a1a', { skin: '#3a3440', hair: { style: 'slick', col: '#0a0a0c' }, hat: fed('#0e0e12'), build: 1.25, silhouette: true }),
  // v4: pemilik rumah di gudang bawah tanah (arc curiga -> penasaran -> senang), petani di Farm Board, apoteker Chicago malam
  homeowner: { skin: '#e7b391', hair: { style: 'sides', col: '#3a2a1a' }, outfit: 'shirt', top: '#e8e0c8', tie: undefined, pants: '#5a4a38', shoes: '#2a1d17', cuffs: true, suspenders: '#7a3a2a', moustache: '#3a2a1a', build: 1.1 },
  grower_frm: { skin: '#c98d6b', hair: { style: 'short', col: '#6a4a2a' }, outfit: 'shirt', top: '#d8cfb8', pants: '#3d5a80', shoes: '#4a3020', stubble: 0.1 },
  druggist_chi: { skin: '#e2ad88', hair: { style: 'slick', col: '#2a2a2a' }, glasses: true, outfit: 'shirt', top: '#f2f0ea', tie: '#5a2a2a', pants: '#3a3a40', shoes: '#1a1412', cuffs: true },
};
