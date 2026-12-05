"""Karakter kartun Fortune Folly (kepala besar, mata besar, hidung bulat, pipi merah, garis tebal).

Hierarki: <nama> (root, di lantai) > body, head(pivot leher) > bagian wajah; arm_L/arm_R (pivot bahu).
Karakter menghadap -Y. Pose: rotasi pivot. Ekspresi: set_face().
"""
import bpy, math
from . import build as B, toon as T

UPPER, FORE, WAIST = 0.27, 0.27, 0.78
FLAT = 1.0    # rig 3D hanya kerangka posisi; yang dirender kartu 2D (sprites/)
SKIN = {'light': '#f2c7a5', 'tan': '#d9a47c', 'warm': '#e8b48f'}

def make(name, *, skin='light', hair='short', hair_col='#3b2a20', suit='#3d4f6b', shirt='#f4f1e8',
         tie='#8c2f2f', pants=None, hat=None, hat_col='#4a4038', woman=False, glasses=False,
         mustache=False, apron=None, coll=None, scale=1.0, loc=(0, 0, 0), stance=None):
    ink = 0.012
    root = B.empty(name, loc, coll)
    root.scale = (scale, scale, scale)
    sk = T.toon('skin_' + skin, SKIN.get(skin, skin))
    suitm = T.toon('cloth_' + suit, suit); shirtm = T.toon('cloth_' + shirt, shirt)
    pantsm = T.toon('cloth_' + (pants or suit), pants or suit)
    blk = T.flat('ink_flat', '#141414'); wht = T.flat('eye_white', '#fbfbf6')
    # ---- tubuh
    body = B.empty(name + '_body', (0, 0, 0), coll, root)
    if woman:
        B.cyl(name + '_skirt', 0.25, 0.62, (0, 0, 0.42), suitm, r2=0.17, ink=ink, coll=coll, parent=body)
        for sx in (-1, 1):
            B.cyl(name + f'_leg{sx}', 0.045, 0.14, (0.08 * sx, 0, 0.07), sk, ink=ink, coll=coll, parent=body)
            B.box(name + f'_shoe{sx}', (0.09, 0.16, 0.06), (0.08 * sx, -0.03, 0.03), '#241c18', bevel=0.02, ink=ink, coll=coll, parent=body)
    legs = {}
    if not woman:
        for side, sx in (('L', 1), ('R', -1)):   # kaki berengsel di pinggul (bisa mengayun saat jalan)
            hip = B.empty(f'{name}_leg_{side}', (0.1 * sx, 0, 0.76), coll, body)
            B.cyl(name + f'_leg{sx}', 0.075, 0.72, (0, 0, -0.38), pantsm, ink=ink, coll=coll, parent=hip)
            B.box(name + f'_shoe{sx}', (0.13, 0.24, 0.08), (0, -0.04, -0.72), '#241c18', bevel=0.03, ink=ink, coll=coll, parent=hip)
            legs[side] = hip
    torso = B.cyl(name + '_torso', 0.215, 0.56, (0, 0, 1.0), suitm, r2=0.19, ink=ink, coll=coll, parent=body)
    B.ball(name + '_shoulders', 0.2, (0, 0, 1.26), suitm, scale=(1.08, 0.95, 0.45), ink=ink, coll=coll, parent=body)
    # kemeja/blus di dada
    B.poly(name + '_shirt', [(-0.1, -0.215, 1.3), (0.1, -0.215, 1.3), (0, -0.212, 1.02)], shirtm, coll=coll, parent=body)
    for sx in (-1, 1):  # kerah
        B.poly(f'{name}_collar{sx}', [(0, -0.219, 1.27), (0.1 * sx, -0.219, 1.31), (0.06 * sx, -0.219, 1.2)], shirtm, coll=coll, parent=body)
    if woman:
        B.ball(name + '_jabot', 0.07, (0, -0.2, 1.22), shirtm, scale=(1.1, 0.6, 1.5), ink=ink, coll=coll, parent=body)
    elif tie:
        B.poly(name + '_tie', [(-0.022, -0.218, 1.27), (0.022, -0.218, 1.27), (0.035, -0.218, 1.07), (0, -0.218, 1.03), (-0.035, -0.218, 1.07)], T.toon('tie_' + tie, tie), coll=coll, parent=body)
    if apron:
        B.box(name + '_apron', (0.34, 0.02, 0.6), (0, -0.215, 0.82), apron, ink=ink, coll=coll, parent=body)
    B.cyl(name + '_neck', 0.07, 0.12, (0, 0, 1.33), sk, ink=0.0, coll=coll, parent=body)
    # ---- lengan lentur gaya rubber-hose: satu tabung NURBS yang ditarik hook di bahu, siku, pergelangan
    arms, elbows, wrists, sleeves = {}, {}, {}, []
    for side, sx in (('L', 1), ('R', -1)):
        piv = B.empty(f'{name}_arm_{side}', (0.24 * sx, 0, 1.24), coll, body)
        B.ball(f'{name}_shoulderball_{side}', 0.058, (0, 0, 0), suitm, ink=0.0, coll=coll, parent=piv)
        el = B.empty(f'{name}_el_{side}', (0, 0, -UPPER), coll, piv)
        wr = B.empty(f'{name}_wr_{side}', (0, 0, -FORE), coll, el)
        B.ball(f'{name}_hand_{side}', 0.066, (0, 0, -0.02), sk, scale=(0.9, 1.0, 1.1), ink=ink, coll=coll, parent=wr)
        arms[side] = piv; elbows[side] = el; wrists[side] = wr
        sl = B.tube(f'{name}_sleeve_{side}', [(0.24 * sx, 0, 1.24), (0.24 * sx, 0, 1.24 - UPPER), (0.24 * sx, 0, 1.24 - UPPER - FORE + 0.035)],
                    0.058, suitm, coll=coll, parent=body, res=16)
        sp = sl.data.splines[0]; sp.order_u = 3
        for pt, rad in zip(sp.points, (1.05, 0.95, 0.85)): pt.radius = rad
        sl.data.bevel_resolution = 6
        sleeves.append((sl, (piv, el, wr)))
    # ---- kepala (pivot leher)
    # ---- kepala (pivot leher)
    neck = B.empty(name + '_neck', (0, 0, 1.38), coll, body)      # lapisan gerak hidup (napas, angguk)
    head = B.empty(name + '_head', (0, 0, 0), coll, neck)          # lapisan aksi (menoleh, geleng)
    hz = 0.24
    B.ball(name + '_skull', 0.25, (0, 0, hz), sk, scale=(1.0, 0.92, 1.08), ink=ink * 1.2, coll=coll, parent=head)
    for sx in (-1, 1) if not woman else ():
        B.ball(f'{name}_ear{sx}', 0.055, (0.245 * sx, 0.0, hz - 0.01), sk, scale=(0.5, 0.8, 1.0), ink=ink, coll=coll, parent=head)
    face = B.empty(name + '_face', (0, -0.21, hz), coll, head)
    eyes, whites, brows = [], [], []
    for sx in (-1, 1):
        w = B.ball(f'{name}_eye{sx}', 0.062, (0.085 * sx, -0.02, 0.04), wht, scale=(1.0, 0.55, 1.25), ink=0.008, coll=coll, parent=face)
        p = B.ball(f'{name}_pupil{sx}', 0.03, (0.085 * sx, -0.055, 0.03), blk, scale=(1, 0.5, 1.15), ink=0.0, coll=coll, parent=face)
        B.ball(f'{name}_glint{sx}', 0.009, (0.085 * sx + 0.01, -0.07, 0.045), wht, ink=0.0, coll=coll, parent=face)
        bp = B.empty(f'{name}_browpiv{sx}', (0.085 * sx, -0.05, 0.135), coll, face)
        B.tube(f'{name}_brow{sx}', [(-0.045 * sx, 0, -0.005), (0.005 * sx, -0.005, 0.01), (0.045 * sx, 0.005, -0.01)], 0.011, blk, coll=coll, parent=bp)
        brows.append(bp); whites.append(w)
        B.ball(f'{name}_cheek{sx}', 0.04, (0.135 * sx, -0.012, -0.075), T.flat('cheek', '#e9908a'), scale=(1, 0.3, 0.7), ink=0.0, coll=coll, parent=face)
        eyes.append(p)
    B.ball(name + '_nose', 0.05, (0, -0.06, -0.035), T.toon('nose_' + skin, SKIN.get(skin, skin)), scale=(1, 0.9, 0.9), ink=ink, coll=coll, parent=face)
    mouth = B.tube(name + '_mouth', [(-0.06, -0.025, -0.11), (0, -0.04, -0.135), (0.06, -0.025, -0.11)], 0.009, blk, coll=coll, parent=face)
    mouth_o = B.ball(name + '_mouth_o', 0.045, (0, -0.04, -0.125), T.flat('mouthin', '#5a1a1a'), scale=(1.0, 0.35, 0.02), ink=0.006, coll=coll, parent=face)
    if woman:   # bibir merah + bulu mata
        mouth.data.materials.clear(); mouth.data.materials.append(T.flat('lips', '#a8323a')); mouth.data.bevel_depth = 0.012
        for sx in (-1, 1):
            for k in range(3):
                x = 0.085 * sx + (k - 1) * 0.03 * sx
                B.tube(f'{name}_lash{sx}{k}', [(x, -0.05, 0.105), (x + 0.012 * sx, -0.06, 0.13)], 0.005, blk, coll=coll, parent=face)
    if mustache:
        B.ball(name + '_stache', 0.06, (0, -0.05, -0.085), T.toon('hair_' + hair_col, hair_col), scale=(1.4, 0.5, 0.45), ink=ink, coll=coll, parent=face)
    if glasses:
        for sx in (-1, 1):
            B.tube(f'{name}_lens{sx}', [(0.085 * sx + 0.06 * math.cos(a), -0.07, 0.035 + 0.06 * math.sin(a)) for a in [i * math.pi / 6 for i in range(13)]], 0.006, blk, coll=coll, parent=face)
    # ---- rambut / topi
    hm = T.toon('hair_' + hair_col, hair_col)
    if hair == 'short':
        B.ball(name + '_hair', 0.262, (0, 0.03, hz + 0.06), hm, scale=(1.02, 0.95, 0.85), ink=ink, coll=coll, parent=head)
    elif hair == 'bald':
        for sx in (-1, 1):
            B.ball(f'{name}_hairside{sx}', 0.09, (0.21 * sx, 0.05, hz + 0.02), hm, scale=(0.6, 1.2, 0.9), ink=ink, coll=coll, parent=head)
    elif hair == 'bun':  # Willebrandt: gelombang ke samping + sanggul kecil tinggi di belakang
        B.ball(name + '_hair', 0.263, (0, 0.035, hz + 0.055), hm, scale=(1.03, 0.97, 0.86), ink=ink, coll=coll, parent=head)
        for sx in (-1, 1):   # belahan tengah, gelombang turun menutup telinga sampai rahang (gaya foto 1920-an)
            B.ball(f'{name}_wave{sx}', 0.12, (0.1 * sx, -0.115, hz + 0.15), hm, scale=(1.35, 0.7, 0.6), rot=(0, -0.45 * sx, 0), ink=ink, coll=coll, parent=head)
            B.ball(f'{name}_side{sx}', 0.13, (0.215 * sx, -0.01, hz - 0.03), hm, scale=(0.62, 1.05, 1.3), ink=ink, coll=coll, parent=head)
        B.ball(name + '_bun', 0.1, (0.0, 0.18, hz + 0.2), hm, ink=ink, coll=coll, parent=head)
    if hat == 'fedora':
        hc = T.toon('hat_' + hat_col, hat_col)
        B.cyl(name + '_brim', 0.36, 0.025, (0, 0, hz + 0.17), hc, ink=ink, coll=coll, parent=head)
        B.cyl(name + '_crown', 0.22, 0.17, (0, 0, hz + 0.26), hc, r2=0.19, ink=ink, coll=coll, parent=head)
        B.cyl(name + '_band', 0.222, 0.04, (0, 0, hz + 0.2), T.toon('band', '#1d1d1d'), ink=0.0, coll=coll, parent=head)
    elif hat == 'police':
        hc = T.toon('hat_' + hat_col, hat_col)
        B.cyl(name + '_crown', 0.27, 0.13, (0, 0, hz + 0.2), hc, ink=ink, coll=coll, parent=head)
        B.box(name + '_visor', (0.3, 0.16, 0.02), (0, -0.25, hz + 0.14), '#1b1b1b', bevel=0.01, ink=ink, coll=coll, parent=head, rot=(0.25, 0, 0))
        B.ball(name + '_badge', 0.035, (0, -0.27, hz + 0.21), T.toon('gold', '#d9b44a'), scale=(1, 0.3, 1), ink=0.005, coll=coll, parent=head)
    elif hat == 'cloche':
        hc = T.toon('hat_' + hat_col, hat_col)
        B.ball(name + '_cloche', 0.27, (0, 0.03, hz + 0.13), hc, scale=(1.02, 1.0, 0.72), ink=ink, coll=coll, parent=head)
        B.cyl(name + '_clobrim', 0.29, 0.02, (0, 0.02, hz + 0.12), hc, ink=ink, coll=coll, parent=head, rot=(math.radians(-6), 0, 0))
    if hat == 'straw':
        hc = T.toon('hat_straw', '#d9b86a')
        B.cyl(name + '_brim', 0.4, 0.02, (0, 0, hz + 0.17), hc, ink=ink, coll=coll, parent=head)
        B.cyl(name + '_crown', 0.2, 0.16, (0, 0, hz + 0.25), hc, r2=0.18, ink=ink, coll=coll, parent=head)
        B.cyl(name + '_band', 0.202, 0.035, (0, 0, hz + 0.2), T.toon('band_red', '#8c2f2f'), ink=0.0, coll=coll, parent=head)
    # ---- tulang punggung: semua bagian atas ikut pinggang (bisa membungkuk, memutar, condong)
    spine = B.empty(name + '_spine', (0, 0, WAIST), coll, body)
    lower = {name + '_skirt'} | {name + f'_leg{sx}' for sx in (-1, 1)} | {name + f'_shoe{sx}' for sx in (-1, 1)} | {f'{name}_leg_{s_}' for s_ in 'LR'}
    for ch in list(body.children):
        if ch is spine or ch.name in lower: continue
        ch.parent = spine; ch.location.z -= WAIST
    bpy.context.view_layer.update()
    for sl, hooks in sleeves:   # hook: titik kurva ke bahu/siku/pergelangan (pose diam = lengan lurus)
        for i, h in enumerate(hooks):
            m = sl.modifiers.new(f'hook{i}', 'HOOK'); m.object = h; m.vertex_indices_set([i])
            m.matrix_inverse = h.matrix_world.inverted() @ sl.matrix_world
            m.center = (sl.matrix_world.inverted() @ h.matrix_world).translation
        T.outline(sl, ink)
    rig = {'root': root, 'body': body, 'neck': neck, 'head': head, 'face': face, 'arm_L': arms['L'], 'arm_R': arms['R'],
           'el_L': elbows['L'], 'el_R': elbows['R'], 'wr_L': wrists['L'], 'wr_R': wrists['R'], 'spine': spine, 'leg_L': legs.get('L'), 'leg_R': legs.get('R'), 'torso': torso,
           'pupils': eyes, 'whites': whites, 'brows': brows, 'mouth': mouth, 'mouth_o': mouth_o, 'woman': woman}
    root['ff_rig'] = True
    apply_stance(rig, stance or default_stance(name, woman))
    root.scale = (scale, scale * FLAT, scale)   # 2.5D: karakter dipipihkan jadi potongan kertas, selalu dihadapkan ke kamera
    return rig

def look(rig, dx=0.0, dz=0.0):
    """geser pupil (dx, dz dalam meter, ±0.02)"""
    for p, sx in zip(rig['pupils'], (-1, 1)):
        p.location.x = 0.085 * sx + dx; p.location.z = 0.03 + dz

# ------------------------------------------------------------------ pose akting (IK tangan sederhana)
from mathutils import Euler, Vector
import zlib

SHOULDER_Z = 1.24 - WAIST
# target tangan di ruang tulang punggung untuk lengan KIRI (x positif); lengan kanan dicerminkan
HAND = {
    'down':    ((0.30, -0.06, -0.06), 0.35),   # santai, siku lunak, sedikit ke depan
    'hip':     ((0.235, -0.02, 0.07), 1.0),      # tangan di pinggang, siku keluar
    'pocket':  ((0.19, 0.03, -0.05), 0.6),
    'behind':  ((0.08, 0.20, 0.02), 0.8),
    'clasp':   ((0.03, -0.21, 0.05), 0.4),
    'lapel':   ((0.08, -0.22, 0.36), 0.5),
    'chin':    ((0.02, -0.23, 0.70), 0.6),
    'explain': ((0.27, -0.33, 0.30), 0.5),
    'open':    ((0.40, -0.26, 0.24), 0.8),
    'point':   ((0.16, -0.58, 0.42), 0.2),
    'up':      ((0.30, -0.30, 0.62), 0.6),
    'fist':    ((0.18, -0.30, 0.22), 0.5),
}
STANCE = {   # (tangan kiri, tangan kanan, condong pinggul -1..1)
    'relaxed': ('down', 'down', 0.6), 'hip_one': ('hip', 'down', 1.0), 'hips': ('hip', 'hip', 0.4),
    'behind': ('behind', 'behind', 0.2), 'clasp': ('clasp', 'clasp', 0.3), 'lapel': ('down', 'lapel', 0.7),
    'pocket': ('pocket', 'down', 0.9), 'pockets': ('pocket', 'pocket', 0.8),
}

def _fk(rot, ex, sx):
    sh = Vector((0.24 * sx, 0, SHOULDER_Z)); R = Euler(rot).to_matrix()
    elbow = sh + R @ Vector((0, 0, -UPPER))
    hand = elbow + R @ (Euler((ex, 0, 0)).to_matrix() @ Vector((0, 0, -FORE - 0.02)))
    return elbow, hand

def solve_hand(side, tgt, elbow_out=0.6):
    """cari rotasi bahu (x,y,z) + tekuk siku supaya tangan sampai di tgt (ruang tulang punggung)."""
    sx = 1 if side == 'L' else -1; tgt = Vector(tgt)
    def cost(v):
        ax, ay, az, ex = v
        if not -2.7 <= ex <= 0.0: return 9.0
        e, h = _fk((ax, ay, az), ex, sx)
        out = (e.x * sx - 0.25) - 0.17 * elbow_out           # siku menjauh dari badan
        return (h - tgt).length_squared + 0.6 * max(0.0, -out) ** 2 + 0.002 * az * az + 0.01 * max(0.0, e.y - 0.12) ** 2
    best = None
    for start in ((-0.3, 0.2 * sx, 0.0, -0.8), (-0.8, 0.5 * sx, 0.4 * sx, -1.6), (0.2, 0.3 * sx, -0.3 * sx, -1.2), (-1.2, 0.1 * sx, 0.0, -0.3), (-0.3, -0.3 * sx, 0.0, -0.8), (-0.8, -0.5 * sx, -0.4 * sx, -1.6)):
        v = list(start); step = 0.4; c = cost(v)
        while step > 0.002:   # descent per koordinat
            moved = False
            for k in range(4):
                for d in (step, -step):
                    w = v[:]; w[k] += d; cw = cost(w)
                    if cw < c: v, c, moved = w, cw, True
            if not moved: step *= 0.5
        if best is None or c < best[0]: best = (c, v)
    ax, ay, az, ex = best[1]
    return Euler((ax, ay, az)), Euler((ex, 0, 0))

_CACHE = {}
def hand_pose(side, key):
    k = (side, key)
    if k not in _CACHE:
        (x, y, z), eo = HAND[key]; sx = 1 if side == 'L' else -1
        _CACHE[k] = solve_hand(side, (x * sx, y, z), eo)
    return _CACHE[k]

def set_hand(rig, side, key):
    a, e = hand_pose(side, key); rig['arm_' + side].rotation_euler = a; rig['el_' + side].rotation_euler = e

def default_stance(name, woman):
    pool = ['relaxed', 'hip_one', 'lapel', 'pocket', 'relaxed', 'behind'] if not woman else ['clasp', 'relaxed', 'lapel', 'hip_one']
    return pool[zlib.crc32(name.encode()) % len(pool)]

def apply_stance(rig, stance):
    l, r, lean = STANCE[stance]; rig['stance'] = stance
    flip = -1 if zlib.crc32(rig['root'].name.encode()) % 2 else 1     # pinggul condong ke kiri/kanan
    set_hand(rig, 'L', l); set_hand(rig, 'R', r)
    sp = rig['spine']; sp.rotation_euler = (0.03, 0.05 * lean * flip, 0.06 * lean * flip)   # kontrapposto: pinggul miring, bahu berlawanan
    rig['neck'].rotation_euler = (-0.03, -0.06 * lean * flip, 0.0)
    if rig.get('leg_L'):
        rig['leg_L' if flip > 0 else 'leg_R'].rotation_euler = (0.0, 0.08 * flip, 0.12 * flip)   # kaki santai sedikit keluar
        rig['body'].location.x = -0.02 * flip

def pose_arm(rig, side, raise_fwd=0.0, out=0.0, elbow=None):
    """raise_fwd: radian bahu ke depan, out: radian ke samping, elbow: tekuk siku (radian, default menyesuaikan)"""
    a = rig['arm_' + side]; sx = 1 if side == 'L' else -1
    a.rotation_euler = (-raise_fwd, (0.1 + out) * sx, 0)   # x negatif = tangan ke depan (ke -Y)
    if elbow is None: elbow = 0.28 + 0.35 * min(1.0, raise_fwd / 1.6)
    rig['el_' + side].rotation_euler = (-elbow, 0, 0)
