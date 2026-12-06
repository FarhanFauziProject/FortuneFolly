"""Properti tambahan video 3: tong, peti, kursi, pintu, rak buku, telepon, mobil & truk 1930, lampu jalan,
mimbar hakim, bendera, Capitol, gedung kota, pokok anggur, kertas/dokumen."""
import bpy, bmesh, math, random
from mathutils import Vector
from . import build as B, toon as T
from .props import tex

R = random.Random(7)

def lathe(name, profile, mat, seg=32, loc=(0, 0, 0), ink=0.01, coll=None, parent=None, rot=(0, 0, 0)):
    """putar profil [(r, z), ...] mengelilingi sumbu Z"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    rings = []
    for r, z in profile:
        rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for a in [i * 2 * math.pi / seg for i in range(seg)]])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    for ring in (rings[0], rings[-1]):
        if len(ring) > 2:
            try: bm.faces.new(ring if ring is rings[-1] else list(reversed(ring)))
            except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    return B._finish(o, mat, ink, True, coll, parent)

def barrel(name, loc=(0, 0, 0), h=0.55, r=0.2, label=True, coll=None, parent=None, rot=(0, 0, 0), label_img='keg_label.png'):
    """tong kayu Vine-Glo (5 galon) dengan simpai besi + label"""
    g = B.empty(name, loc, coll, parent); g.rotation_euler = rot
    prof = [(r * (0.86 + 0.14 * math.sin(math.pi * i / 10)), h * i / 10) for i in range(11)]
    lathe(name + '_wood', prof, T.toon('oakbarrel', '#9a6236'), coll=coll, parent=g, ink=0.012)
    for z in (0.08, 0.3, 0.7, 0.92):
        rr = r * (0.86 + 0.14 * math.sin(math.pi * z)) + 0.004
        B.cyl(f'{name}_hoop{z}', rr, 0.03, (0, 0, h * z), T.toon('hoop', '#3a3a3e'), ink=0.0, coll=coll, parent=g)
    if label:
        lb = B.plane(name + '_label', r * 1.0, r * 0.4, (0, -r * 0.995, h * 0.5), T.toon('keglabel', '#eee6ce', image=tex(label_img)), coll=coll, parent=g)
    B.cyl(name + '_bung', 0.025, 0.03, (0, -r * 0.6, h * 0.98), T.toon('cork', '#b0844f'), ink=0.004, coll=coll, parent=g)
    return g

def crate(name, size=(0.5, 0.35, 0.3), loc=(0, 0, 0), stencil=True, coll=None, parent=None, rot=(0, 0, 0)):
    o = B.box(name, size, Vector(loc) + Vector((0, 0, size[2] / 2)), None, ink=0.008, coll=coll, parent=parent, rot=rot)
    B.uv_box_project(o)
    # peti polos (v4): papan kayu gelap, bukan warna rata yang sama dengan tanah (dulu terbaca sebagai dinding kardus)
    m = T.toon('crate_st', '#be9664', image=tex('stencil_vinosano.png')) if stencil else T.toon('crate_planks', '#8e623a', image=tex('floorboards.png'))
    o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = len(o.data.materials) - 1
    return o

def chair(name, loc, rot=0.0, col='#6b4426', coll=None, parent=None):
    g = B.empty(name, loc, coll, parent); g.rotation_euler = (0, 0, rot)
    m = T.toon('chair' + col, col)
    B.box(name + '_seat', (0.44, 0.42, 0.05), (0, 0, 0.46), m, bevel=0.01, ink=0.006, coll=coll, parent=g)
    B.box(name + '_back', (0.44, 0.05, 0.5), (0, 0.2, 0.74), m, bevel=0.01, ink=0.006, coll=coll, parent=g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box(f'{name}_l{sx}{sy}', (0.04, 0.04, 0.46), (sx * 0.19, sy * 0.18, 0.23), m, ink=0.005, coll=coll, parent=g)
    return g

def door(name, loc, rot=0.0, col='#7a4d2b', glass_img=None, coll=None, parent=None):
    """pintu dengan engsel di kiri; buka = rotasi Z pada objek <name>_hinge"""
    g = B.empty(name, loc, coll, parent); g.rotation_euler = (0, 0, rot)
    frame = T.toon('doorframe', '#5c3a20')
    for sx in (-1, 1):
        B.box(f'{name}_jamb{sx}', (0.08, 0.14, 2.15), (sx * 0.5, 0, 1.075), frame, ink=0.008, coll=coll, parent=g)
    B.box(name + '_lintel', (1.08, 0.14, 0.1), (0, 0, 2.2), frame, ink=0.008, coll=coll, parent=g)
    hinge = B.empty(name + '_hinge', (-0.46, 0, 0), coll, g)
    B.box(name + '_leaf', (0.92, 0.05, 2.1), (0.46, 0, 1.05), T.toon('door' + col, col), bevel=0.01, ink=0.008, coll=coll, parent=hinge)
    if glass_img:
        B.box(name + '_glass', (0.66, 0.06, 0.8), (0.46, 0, 1.55), T.toon('frosted', '#dfe8e6'), ink=0.006, coll=coll, parent=hinge)
        B.plane(name + '_text', 0.62, 0.22, (0.46, -0.032, 1.6), T.toon('doortext_' + glass_img, '#dfe8e6', image=tex(glass_img), alpha_clip=True), coll=coll, parent=hinge)
    B.ball(name + '_knob', 0.035, (0.84, -0.05, 1.0), T.toon('brass', '#b8913f'), ink=0.004, coll=coll, parent=hinge)
    return g

def bookcase(name, loc, w=1.4, h=2.0, rot=0.0, coll=None, parent=None, glass=True):
    g = B.empty(name, loc, coll, parent); g.rotation_euler = (0, 0, rot)
    wood = T.toon('bookwood', '#5a3620')
    B.box(name + '_case', (w, 0.4, h), (0, 0, h / 2), wood, bevel=0.01, ink=0.01, coll=coll, parent=g)
    cols = ['#6e2a24', '#2d4a3a', '#2a3550', '#7a5a2a', '#4a2a3a', '#3a3a3a']
    shelves = 5
    for s in range(shelves):
        z = 0.12 + s * (h - 0.2) / shelves
        x = -w / 2 + 0.08
        while x < w / 2 - 0.12:
            bw = R.uniform(0.04, 0.07); bh = R.uniform(0.24, (h - 0.2) / shelves - 0.06)
            B.box(f'{name}_b{s}_{x:.2f}', (bw, 0.28, bh), (x + bw / 2, -0.07, z + bh / 2), T.toon('book' + cols[R.randrange(6)], cols[R.randrange(6)]), ink=0.003, coll=coll, parent=g)
            x += bw + 0.004
    if glass:
        for sx in (-1, 1):
            B.box(f'{name}_door{sx}', (w / 2 - 0.02, 0.02, h - 0.1), (sx * w / 4, -0.21, h / 2), T.toon('glasspane', '#c9d9da'), ink=0.006, coll=coll, parent=g).hide_render = True
    return g

def phone(name, loc, coll=None, parent=None):
    """telepon candlestick"""
    g = B.empty(name, loc, coll, parent); blk = T.toon('bakelite', '#1c1c1e'); br = T.toon('brass', '#b8913f')
    B.cyl(name + '_base', 0.07, 0.03, (0, 0, 0.015), blk, r2=0.06, ink=0.004, coll=coll, parent=g)
    B.cyl(name + '_stem', 0.015, 0.26, (0, 0, 0.16), blk, ink=0.004, coll=coll, parent=g)
    B.cyl(name + '_mouth', 0.035, 0.06, (0, -0.03, 0.3), blk, r2=0.045, rot=(math.radians(70), 0, 0), ink=0.004, coll=coll, parent=g)
    B.cyl(name + '_ear', 0.025, 0.09, (0.07, 0, 0.18), blk, ink=0.004, coll=coll, parent=g)
    B.tube(name + '_hook', [(0.02, 0, 0.24), (0.06, 0, 0.24), (0.07, 0, 0.22)], 0.006, br, coll=coll, parent=g)
    return g

def car(name, loc, rot=0.0, col='#2c3a4a', coll=None, parent=None):
    """mobil sedan ~1930 (bergaya kartun): kap panjang, spatbor bulat, roda jari-jari"""
    g = B.empty(name, loc, coll, parent); g.rotation_euler = (0, 0, rot)
    body = T.toon('car' + col, col); blk = T.toon('tyre', '#18181a'); chrome = T.toon('chrome', '#c8ccd0')
    B.box(name + '_chassis', (1.6, 3.6, 0.45), (0, 0, 0.7), body, bevel=0.06, ink=0.012, coll=coll, parent=g)
    B.box(name + '_cabin', (1.5, 1.8, 0.75), (0, 0.4, 1.3), body, bevel=0.08, ink=0.012, coll=coll, parent=g)
    for sx in (-1, 1):
        B.box(f'{name}_win{sx}', (0.02, 1.4, 0.42), (sx * 0.76, 0.4, 1.38), T.toon('carwin', '#9fc0cf'), ink=0.0, coll=coll, parent=g)
    B.box(name + '_ws', (1.3, 0.02, 0.42), (0, -0.51, 1.38), T.toon('carwin', '#9fc0cf'), ink=0.0, coll=coll, parent=g)
    B.box(name + '_grille', (0.7, 0.05, 0.5), (0, -1.82, 0.85), chrome, bevel=0.03, ink=0.008, coll=coll, parent=g)
    for sx in (-1, 1):
        B.ball(f'{name}_lamp{sx}', 0.12, (sx * 0.55, -1.75, 1.05), chrome, ink=0.008, coll=coll, parent=g)
        for sy, y in (('f', -1.1), ('r', 1.2)):
            B.ball(f'{name}_fender{sx}{sy}', 0.42, (sx * 0.78, y, 0.5), body, scale=(0.5, 1.15, 0.7), ink=0.012, coll=coll, parent=g)
            B.cyl(f'{name}_wheel{sx}{sy}', 0.36, 0.2, (sx * 0.8, y, 0.36), blk, rot=(0, math.pi / 2, 0), ink=0.01, coll=coll, parent=g)
            B.cyl(f'{name}_hub{sx}{sy}', 0.16, 0.22, (sx * 0.8, y, 0.36), chrome, rot=(0, math.pi / 2, 0), ink=0.006, coll=coll, parent=g)
        B.box(f'{name}_board{sx}', (0.25, 1.4, 0.05), (sx * 0.85, 0.05, 0.38), blk, ink=0.006, coll=coll, parent=g)
    return g

def truck(name, loc, rot=0.0, col='#3d4a33', coll=None, parent=None, text_img=None):
    g = B.empty(name, loc, coll, parent); g.rotation_euler = (0, 0, rot)
    body = T.toon('truck' + col, col); blk = T.toon('tyre', '#18181a')
    B.box(name + '_cab', (1.8, 1.6, 1.4), (0, -1.6, 1.3), body, bevel=0.08, ink=0.012, coll=coll, parent=g)
    B.box(name + '_hood', (1.4, 1.2, 0.8), (0, -2.9, 1.0), body, bevel=0.08, ink=0.012, coll=coll, parent=g)
    B.box(name + '_bed', (2.0, 3.6, 1.8), (0, 1.0, 1.55), T.toon('truckbox', '#d8cfb8'), bevel=0.04, ink=0.012, coll=coll, parent=g)
    B.box(name + '_win', (1.5, 0.02, 0.5), (0, -2.41, 1.6), T.toon('carwin', '#9fc0cf'), ink=0.0, coll=coll, parent=g)
    for sx in (-1, 1):
        for y in (-2.6, 0.2, 1.9):
            B.cyl(f'{name}_wh{sx}{y}', 0.42, 0.25, (sx * 0.9, y, 0.42), blk, rot=(0, math.pi / 2, 0), ink=0.01, coll=coll, parent=g)
    if text_img:
        for sx in (-1, 1):
            B.plane(f'{name}_side{sx}', 3.2, 0.9, (sx * 1.005, 1.0, 1.7), T.toon('trucktext', '#d8cfb8', image=tex(text_img)), rot=(math.pi / 2, 0, sx * math.pi / 2), coll=coll, parent=g)
    return g

def lamppost(name, loc, coll=None, parent=None):
    g = B.empty(name, loc, coll, parent); iron = T.toon('iron', '#2b2d31')
    B.cyl(name + '_base', 0.12, 0.5, (0, 0, 0.25), iron, r2=0.07, ink=0.008, coll=coll, parent=g)
    B.cyl(name + '_pole', 0.05, 3.4, (0, 0, 2.0), iron, ink=0.008, coll=coll, parent=g)
    B.ball(name + '_globe', 0.2, (0, 0, 3.85), T.flat('globe', '#fff2c8'), ink=0.008, coll=coll, parent=g)
    B.cyl(name + '_cap', 0.14, 0.1, (0, 0, 4.07), iron, r2=0.05, ink=0.006, coll=coll, parent=g)
    return g

def facade(name, loc, w=6, h=9, col='#a9553c', floors=3, coll=None, parent=None, rot=0.0, img='bricks_red.png'):
    """muka gedung bata dengan jendela berbingkai"""
    g = B.empty(name, loc, coll, parent); g.rotation_euler = (0, 0, rot)
    wall = B.box(name + '_wall', (w, 1.0, h), (0, 0.5, h / 2), None, ink=0.012, coll=coll, parent=g)
    B.uv_box_project(wall); wall.data.materials.append(T.toon('brk' + img, col, image=tex(img)))
    for p in wall.data.polygons: p.material_index = len(wall.data.materials) - 1
    uv = wall.data.uv_layers[0]
    for l in uv.data: l.uv = (l.uv[0] * w / 3, l.uv[1] * h / 3)
    trim = T.toon('trim', '#f4f0e4'); glass = T.toon('winglass', '#5d7f95')
    fh = (h - 3.4) / max(1, floors - 1)
    for f in range(1, floors):
        z = 3.4 + (f - 0.5) * fh
        n = max(2, int(w / 1.6))
        for i in range(n):
            x = -w / 2 + (i + 0.5) * w / n
            B.box(f'{name}_w{f}_{i}', (0.8, 0.06, 1.2), (x, -0.01, z), glass, ink=0.006, coll=coll, parent=g)
            B.box(f'{name}_ws{f}_{i}', (0.95, 0.12, 0.08), (x, -0.04, z - 0.64), trim, ink=0.005, coll=coll, parent=g)
    B.box(name + '_cornice', (w + 0.2, 1.2, 0.3), (0, 0.45, h), T.toon('cornice', '#d9cdb4'), ink=0.01, coll=coll, parent=g)
    return g

def vine(name, loc, coll=None, parent=None, fruit=True):
    """pokok anggur tua California (bentuk goblet, tanpa tiang)"""
    g = B.empty(name, loc, coll, parent); g.rotation_euler = (0, 0, R.uniform(0, 6.28))
    trunk = T.toon('vinetrunk', '#5b4031'); leaf = T.toon('vineleaf' , '#5f8f3e'); leaf2 = T.toon('vineleaf2', '#7aa64c')
    B.tube(name + '_trunk', [(0, 0, 0), (0.03, 0.02, 0.3), (-0.02, 0.0, 0.55)], 0.06, trunk, coll=coll, parent=g)
    for k in range(4):
        a = k * math.pi / 2 + R.uniform(-0.3, 0.3)
        tip = (0.35 * math.cos(a), 0.35 * math.sin(a), 0.85)
        B.tube(f'{name}_arm{k}', [(-0.02, 0, 0.55), (0.18 * math.cos(a), 0.18 * math.sin(a), 0.68), tip], 0.03, trunk, coll=coll, parent=g)
        B.ball(f'{name}_leaf{k}', 0.32, (tip[0], tip[1], tip[2] + 0.15), leaf if k % 2 else leaf2, scale=(1, 1, 0.65), seg=12, ink=0.01, coll=coll, parent=g)
        if fruit:
            B.ball(f'{name}_grape{k}', 0.08, (tip[0] * 1.2, tip[1] * 1.2, tip[2] - 0.08), T.toon('grapes', '#4b1d4c'), scale=(1, 1, 1.4), seg=10, ink=0.006, coll=coll, parent=g)
    return g

def paper_prop(name, img, w, loc=(0, 0, 0), rot=(0, 0, 0), coll=None, parent=None, thick=0.002, alpha=False):
    """lembar kertas datar (tergeletak) dengan rasio dari gambar"""
    im = bpy.data.images.load(tex(img), check_existing=True)
    h = w * im.size[1] / im.size[0]
    o = B.box(name, (w, h, thick), loc, None, ink=0.0025 if not alpha else 0.0, coll=coll, parent=parent, rot=rot)
    B.uv_box_project(o)
    o.data.materials.append(T.toon('paper_' + img, '#f0eadc', image=tex(img), alpha_clip=alpha))
    for p in o.data.polygons: p.material_index = len(o.data.materials) - 1
    return o

def judge_bench(name, loc, coll=None, parent=None):
    g = B.empty(name, loc, coll, parent); wood = T.toon('benchwood', '#5e3a22'); dark = T.toon('benchdark', '#46291a')
    B.box(name + '_dais', (3.6, 1.6, 0.4), (0, 0.4, 0.2), dark, ink=0.01, coll=coll, parent=g)
    B.box(name + '_front', (3.2, 0.3, 1.4), (0, -0.2, 1.1), wood, bevel=0.02, ink=0.012, coll=coll, parent=g)
    B.box(name + '_top', (3.4, 0.6, 0.06), (0, -0.05, 1.82), dark, bevel=0.01, ink=0.01, coll=coll, parent=g)
    for i in range(3):
        B.box(f'{name}_pan{i}', (0.9, 0.04, 0.9), ((i - 1) * 1.05, -0.37, 1.05), dark, bevel=0.01, ink=0.006, coll=coll, parent=g)
    B.box(name + '_chairback', (0.8, 0.12, 1.4), (0, 0.6, 1.3), T.toon('leather', '#3a1e1a'), bevel=0.06, ink=0.01, coll=coll, parent=g)
    return g

def flag(name, loc, coll=None, parent=None):
    g = B.empty(name, loc, coll, parent)
    B.cyl(name + '_pole', 0.025, 2.4, (0, 0, 1.2), T.toon('brass', '#b8913f'), ink=0.005, coll=coll, parent=g)
    B.ball(name + '_eagle', 0.06, (0, 0, 2.44), T.toon('brass', '#b8913f'), ink=0.005, coll=coll, parent=g)
    # bendera menjuntai: garis merah putih + kanton biru
    for i in range(7):
        B.box(f'{name}_s{i}', (0.06, 0.6, 0.11), (0.05, 0.3, 2.25 - i * 0.11), T.toon('fr' if i % 2 == 0 else 'fw', '#b22234' if i % 2 == 0 else '#f2f0ea'), ink=0.0, coll=coll, parent=g)
    B.box(name + '_canton', (0.065, 0.28, 0.42), (0.05, 0.14, 2.09), T.toon('fb', '#3c3b6e'), ink=0.0, coll=coll, parent=g)
    return g

def capitol(name, loc, coll=None, parent=None, s=1.0):
    """Capitol AS bergaya: alas, deret kolom, drum, kubah, lentera"""
    g = B.empty(name, loc, coll, parent); g.scale = (s, s, s)
    w = T.toon('marble', '#eceae2'); sh = T.toon('marble2', '#d6d2c6')
    B.box(name + '_base', (40, 12, 6), (0, 0, 3), w, ink=0.05, coll=coll, parent=g)
    for side in (-1, 1):
        B.box(f'{name}_wing{side}', (14, 10, 8), (side * 20, 0, 4), w, ink=0.05, coll=coll, parent=g)
    for i in range(12):
        B.cyl(f'{name}_col{i}', 0.45, 6, (-8.8 + i * 1.6, -6.3, 9), sh, ink=0.03, coll=coll, parent=g)
    B.box(name + '_ent', (20, 2, 1.2), (0, -6.3, 12.6), w, ink=0.04, coll=coll, parent=g)
    B.poly(name + '_ped', [(-10, -7.4, 13.2), (10, -7.4, 13.2), (0, -7.4, 16.5)], w, coll=coll, parent=g)
    B.cyl(name + '_drum', 7, 8, (0, 1, 16), w, seg=48, ink=0.05, coll=coll, parent=g)
    for i in range(24):
        a = i * 2 * math.pi / 24
        B.cyl(f'{name}_dc{i}', 0.3, 7, (7.4 * math.cos(a), 1 + 7.4 * math.sin(a), 16), sh, ink=0.02, coll=coll, parent=g)
    B.ball(name + '_dome', 7, (0, 1, 20), w, scale=(1, 1, 1.15), seg=48, ink=0.05, coll=coll, parent=g)
    B.cyl(name + '_lantern', 1.3, 3, (0, 1, 29), w, ink=0.03, coll=coll, parent=g)
    B.ball(name + '_statue', 0.8, (0, 1, 31.2), T.toon('bronze', '#5a4a3a'), scale=(0.6, 0.6, 1.4), ink=0.03, coll=coll, parent=g)
    return g

def skyline(name, loc, n=14, coll=None, parent=None, night=True):
    g = B.empty(name, loc, coll, parent)
    for i in range(n):
        h = R.uniform(10, 34); w = R.uniform(4, 8); bx = (i - n / 2) * 7 + R.uniform(-1, 1); by = R.uniform(0, 8)
        B.box(f'{name}_b{i}', (w, 6, h), (bx, by, h / 2), T.toon('sky' + str(i % 3), ['#2a2f45', '#323854', '#262a3c'][i % 3]), ink=0.04, coll=coll, parent=g)
        if night:
            for k in range(int(h / 2.5)):
                for j in range(int(w / 1.6)):
                    if R.random() < 0.35:
                        B.box(f'{name}_l{i}_{k}_{j}', (0.6, 0.1, 0.8), (bx - w / 2 + 0.9 + j * 1.5, by - 3.05, 2 + k * 2.4), T.flat('winlit', '#ffd98a'), ink=0.0, coll=coll, parent=g)
    return g
