// Cast of "The Kid Who Tried to Buy a Fighter Jet from Pepsi" (rig v2 descriptions)
// Real people are drawn as generic cartoons (no likeness taken from photos); the cola is plain text, never the real logo.
const PEPSI_TEXT = (g, x, y, k = 1) => {
  g.save(); g.translate(x, y); g.scale(Math.max(0.3, k), 1);
  g.font = 'bold 34px Arial Black, Arial'; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineWidth = 7; g.strokeStyle = '#1c120e'; g.strokeText('PEPSI', 0, 0); g.fillStyle = '#f4f1e8'; g.fillText('PEPSI', 0, 0);
  g.restore(); g.textBaseline = 'alphabetic';
};

const john = { skin: '#eab58e', hair: { style: 'curtains', col: '#6b4a2e' }, outfit: 'flannel', top: '#9a3a2f', top2: '#ece6d8', pants: '#3f5f86', shoes: '#ddd6c6' };
const todd = { skin: '#dfa47c', hair: { style: 'short', col: '#8a8279' }, stubble: 0.06, lines: 1, outfit: 'jacket', top: '#2f4b66', top2: '#d8d2c2', pants: '#4a4436', shoes: '#3a2a20', band: false };
const teen = { skin: '#e2a982', hair: { style: 'spiky', col: '#2a1b14' }, glasses: 'shades', outfit: 'jacket', top: '#2b211c', top2: '#1f4fa0', pants: '#2f3a55', shoes: '#f0ece2' };
const teacher = { skin: '#efc6a2', hair: { style: 'sides', col: '#7a6a5a' }, moustache: '#7a6a5a', glasses: true, lines: 2, build: 1.22, outfit: 'shirt', top: '#e8e0c8', tie: '#8a3a2a', pants: '#6b6255', shoes: '#3a2a20' };

export const CAST = {
  // 1995-96, Seattle
  john,                                                                                   // John Leonard, 21
  john_climb: { ...john, hat: { style: 'beanie', col: '#2f6a5a' }, outfit: 'parka', top: '#d9622b', pants: '#3a3f48', shoes: '#5a3a24' },
  friend: { skin: '#8d5a3c', hair: { style: 'curly', col: '#1d1410' }, lashes: true, outfit: 'hoodie', top: '#5d7d4a', pants: '#36404f', shoes: '#e8e2d6' },
  todd,                                                                                   // Todd Hoffman, investor
  todd_climb: { ...todd, outfit: 'parka', top: '#2f5fa8', hat: { style: 'beanie', col: '#c0392b' }, pants: '#3a3f48', shoes: '#5a3a24' },
  clerk: { skin: '#c98d6b', hair: { style: 'bun', col: '#5a4030' }, glasses: true, lashes: true, build: 1.1, outfit: 'shirt', top: '#9fbbd8', nametag: true, pants: '#2b3550', shoes: '#1d1814' },
  // the commercial (our own version, not a copy)
  teen,
  teen_tee: { ...teen, glasses: false, outfit: 'tee', top: '#1f4fa0', logo: PEPSI_TEXT },
  teacher,
  teacher_wind: { ...teacher, tie: undefined, outfit: 'undershirt', shorts: '#a9c9ea', shortsDots: '#d9534f', socks: '#2a2a30', glasses: true },
  // Pepsi, lawyers, court, Pentagon
  mailroom: { skin: '#b07a55', hair: { style: 'short', col: '#2a1d16' }, hat: { style: 'capback', col: '#1f4fa0' }, outfit: 'polo', top: '#7a8a96', pants: '#3a3a40', shoes: '#2a2420' },
  spokesman: { skin: '#efc6a2', hair: { style: 'slick', col: '#b8b2a8' }, glasses: true, lines: 2, build: 1.12, outfit: 'suit', top: '#3a3a3e', tie: '#1f4fa0', pants: '#3a3a3e', shoes: '#1a1412' },
  pepsi_lawyer: { skin: '#e7b391', hair: { style: 'slick', col: '#2a1f18' }, lines: 1, outfit: 'suit', top: '#2c3446', tie: '#7a1e2a', pants: '#2c3446', shoes: '#1a1412' },
  john_lawyer: { skin: '#d9a07a', hair: { style: 'long', col: '#3a2418' }, lashes: true, outfit: 'suit', top: '#5f5a66', pants: '#5f5a66', shoes: '#1a1412' },
  judge: { skin: '#efc3a0', hair: { style: 'bob', col: '#a98f68' }, glasses: true, lashes: true, lines: 1, outfit: 'robe', top: '#1f1d24', pants: '#1f1d24', shoes: '#1a1614' },
  officer: { skin: '#d9a17b', hair: { style: 'buzz', col: '#4a3a2a' }, lines: 1, hat: 'service', outfit: 'uniform', top: '#4b5a3c', tie: '#2a2f24', ribbons: true, pants: '#3c4730', shoes: '#141210' },
  // later: Denali
  ranger: { ...john, hair: { style: 'short', col: '#5e4430' }, stubble: 0.08, lines: 1, hat: 'ranger', outfit: 'ranger', top: '#9a9480', pants: '#45503a', shoes: '#3a2a1e' }, // John, years later
  climber: { skin: '#f0c4a0', hair: { style: 'short', col: '#c99a4a' }, hat: { style: 'beanie', col: '#e0b020' }, glasses: 'shades', outfit: 'parka', top: '#3a8a5a', pants: '#33363f', shoes: '#4a3020' },
};

// names for the cast sheet
export const ROLE = {
  john: 'John Leonard (21)', john_climb: 'John, climbing guide', friend: 'Friend', todd: 'Todd Hoffman', todd_climb: 'Todd, climbing',
  clerk: 'Post office clerk', teen: 'Teen in the ad', teen_tee: 'Teen, T-shirt', teacher: 'Teacher', teacher_wind: 'Teacher after the jet',
  mailroom: 'Fulfillment worker', spokesman: 'Pepsi spokesman', pepsi_lawyer: "Pepsi's lawyer", john_lawyer: "John's lawyer", judge: 'Judge Wood',
  officer: 'Pentagon officer', ranger: 'John, Denali ranger', climber: 'Climber',
};
