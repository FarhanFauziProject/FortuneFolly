"""Karakter kartun Fortune Folly (kepala besar, mata besar, hidung bulat, pipi merah, garis tebal).

Hierarki: <nama> (root, di lantai) > body, head(pivot leher) > bagian wajah; arm_L/arm_R (pivot bahu).
Karakter menghadap -Y. Pose: rotasi pivot. Ekspresi: set_face().
"""
import bpy, math
from . import build as B, toon as T

SKIN = {'light': '#f2c7a5', 'tan': '#d9a47c', 'warm': '#e8b48f'}

def make(name, *, skin='light', hair='short', hair_col='#3b2a20', suit='#3d4f6b', shirt='#f4f1e8',
         tie='#8c2f2f', pants=None, hat=None, hat_col='#4a4038', woman=False, glasses=False,
         mustache=False, apron=None, coll=None, scale=1.0, loc=(0, 0, 0)):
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
    # ---- lengan (pivot di bahu)
    arms, elbows = {}, {}
    for side, sx in (('L', 1), ('R', -1)):   # bahu -> lengan atas -> siku -> lengan bawah -> tangan
        piv = B.empty(f'{name}_arm_{side}', (0.24 * sx, 0, 1.24), coll, body)
        B.ball(f'{name}_shoulderball_{side}', 0.062, (0, 0, 0), suitm, ink=0.0, coll=coll, parent=piv)
        B.cyl(f'{name}_sleeve_{side}', 0.06, 0.27, (0, 0, -0.135), suitm, r2=0.056, ink=ink, coll=coll, parent=piv)
        el = B.empty(f'{name}_el_{side}', (0, 0, -0.27), coll, piv)
        B.ball(f'{name}_elbowball_{side}', 0.056, (0, 0, 0), suitm, ink=0.0, coll=coll, parent=el)
        B.cyl(f'{name}_fore_{side}', 0.055, 0.24, (0, 0, -0.12), suitm, r2=0.05, ink=ink, coll=coll, parent=el)
        B.ball(f'{name}_hand_{side}', 0.065, (0, 0, -0.26), sk, ink=ink, coll=coll, parent=el)
        piv.rotation_euler = (-0.06, 0.1 * sx, 0); el.rotation_euler = (-0.28, 0, 0)   # pose santai: siku sedikit menekuk
        arms[side] = piv; elbows[side] = el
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
    rig = {'root': root, 'body': body, 'neck': neck, 'head': head, 'face': face, 'arm_L': arms['L'], 'arm_R': arms['R'],
           'el_L': elbows['L'], 'el_R': elbows['R'], 'leg_L': legs.get('L'), 'leg_R': legs.get('R'), 'torso': torso,
           'pupils': eyes, 'whites': whites, 'brows': brows, 'mouth': mouth, 'mouth_o': mouth_o, 'woman': woman}
    root['ff_rig'] = True
    return rig

def look(rig, dx=0.0, dz=0.0):
    """geser pupil (dx, dz dalam meter, ±0.02)"""
    for p, sx in zip(rig['pupils'], (-1, 1)):
        p.location.x = 0.085 * sx + dx; p.location.z = 0.03 + dz

def pose_arm(rig, side, raise_fwd=0.0, out=0.0, elbow=None):
    """raise_fwd: radian bahu ke depan, out: radian ke samping, elbow: tekuk siku (radian, default menyesuaikan)"""
    a = rig['arm_' + side]; sx = 1 if side == 'L' else -1
    a.rotation_euler = (-raise_fwd, (0.1 + out) * sx, 0)   # x negatif = tangan ke depan (ke -Y)
    if elbow is None: elbow = 0.28 + 0.35 * min(1.0, raise_fwd / 1.6)
    rig['el_' + side].rotation_euler = (-elbow, 0, 0)
