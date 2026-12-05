"""Properti khusus video 3 (dibangun sendiri)."""
import bpy, math, os
from mathutils import Vector
from . import build as B, toon as T

TEX = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tex')
tex = lambda n: os.path.join(TEX, n)

def brick(name, flavor='port', loc=(0, 0, 0), rot=(0, 0, 0), coll=None, parent=None, scale=1.0, opened=False):
    """Bata Vino Sano: kotak karton 13 x 6 x 7 cm, label di semua sisi."""
    w, d, h = 0.13 * scale, 0.06 * scale, 0.07 * scale
    o = B.box(name, (w, d, h), (0, 0, 0), None, ink=0.0, coll=coll, parent=parent)
    B.uv_box_project(o)
    front = T.toon('brick_front_' + flavor, '#e9d6a0', image=tex(f'brick_front_{flavor}.png'))
    side = T.toon('brick_side', '#e9d6a0', image=tex('brick_side.png'))
    top = T.toon('brick_top', '#e9d6a0', image=tex('brick_top.png'))
    B.assign_by_normal(o, {'-y': front, '+y': front, '+x': side, '-x': side, '+z': top, '-z': side})
    T.outline(o, 0.0022 * scale)
    o.location = Vector(loc) + Vector((0, 0, h / 2)); o.rotation_euler = rot
    return o

def brick_block(name, loc=(0, 0, 0), coll=None, parent=None):
    """isi bata (blok anggur padat) tanpa kotak"""
    m = T.toon('brick_inside', '#4a1838', image=tex('brick_inside.png'))
    o = B.box(name, (0.125, 0.055, 0.065), Vector(loc) + Vector((0, 0, 0.0325)), m, bevel=0.006, ink=0.002, coll=coll, parent=parent)
    B.uv_box_project(o)
    return o

def jug(name, loc, coll=None, fill=0.0, liquid='#5b1f4a'):
    """galon kaca (stoneware tutup gabus)"""
    g = B.empty(name, loc, coll)
    B.cyl(name + '_body', 0.11, 0.24, (0, 0, 0.12), T.toon('glass', '#cfe3df'), ink=0.004, coll=coll, parent=g)
    B.ball(name + '_shoulder', 0.11, (0, 0, 0.24), T.toon('glass', '#cfe3df'), scale=(1, 1, 0.55), ink=0.004, coll=coll, parent=g)
    B.cyl(name + '_neck', 0.03, 0.07, (0, 0, 0.32), T.toon('glass', '#cfe3df'), ink=0.004, coll=coll, parent=g)
    B.cyl(name + '_cork', 0.028, 0.03, (0, 0, 0.365), T.toon('cork', '#b0844f'), ink=0.003, coll=coll, parent=g)
    B.tube(name + '_handle', [(0.03, 0, 0.33), (0.08, 0, 0.36), (0.1, 0, 0.29), (0.09, 0, 0.25)], 0.008, T.toon('glass', '#cfe3df'), coll=coll, parent=g)
    if fill > 0:
        B.cyl(name + '_liquid', 0.104, 0.22 * fill, (0, 0, 0.11 * fill + 0.005), T.toon('liq_' + liquid, liquid), ink=0.0, coll=coll, parent=g)
    return g

def sugar_bowl(name, loc, coll=None):
    g = B.empty(name, loc, coll)
    B.cyl(name + '_bowl', 0.06, 0.06, (0, 0, 0.03), T.toon('china', '#f3f1ea'), r2=0.075, ink=0.004, coll=coll, parent=g)
    B.ball(name + '_sugar', 0.07, (0, 0, 0.055), T.toon('sugar', '#ffffff'), scale=(1, 1, 0.3), ink=0.0, coll=coll, parent=g)
    B.cyl(name + '_band', 0.068, 0.01, (0, 0, 0.045), T.toon('blueband', '#3c63a8'), ink=0.0, coll=coll, parent=g)
    return g

def table(name, loc, w=1.2, d=0.8, h=0.76, coll=None, cloth=True):
    g = B.empty(name, loc, coll)
    top = B.box(name + '_top', (w, d, 0.04), (0, 0, h - 0.02), T.toon('oak', '#9c6b3f'), bevel=0.01, ink=0.008, coll=coll, parent=g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box(f'{name}_leg{sx}{sy}', (0.06, 0.06, h - 0.04), (sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), (h - 0.04) / 2), T.toon('oak', '#9c6b3f'), ink=0.008, coll=coll, parent=g)
    if cloth:
        c = B.box(name + '_cloth', (w + 0.1, d + 0.1, 0.012), (0, 0, h + 0.006), None, ink=0.006, coll=coll, parent=g)
        B.uv_box_project(c)
        c.data.materials.append(T.toon('oilcloth', '#f0e6dc', image=tex('oilcloth.png')))
        c.data.materials.insert(0, c.data.materials.pop(index=len(c.data.materials) - 1)) if False else None
        for p in c.data.polygons: p.material_index = [i for i, m in enumerate(c.data.materials) if m and m.name.startswith('oilcloth')][0]
        for sx in (-1, 1):  # juntai di sisi depan/belakang
            pass
        B.box(name + '_drape_f', (w + 0.1, 0.01, 0.16), (0, -(d + 0.1) / 2, h - 0.07), T.toon('oilcloth', '#f0e6dc', image=tex('oilcloth.png')), ink=0.006, coll=coll, parent=g)
        B.uv_box_project(bpy.data.objects[name + '_drape_f'])
    return g

def stove(name, loc, coll=None, rot=0.0):
    """kompor besi 1920-an berkaki (acuan iklan Kitchen Kook 1928)"""
    g = B.empty(name, loc, coll); g.rotation_euler = (0, 0, rot)
    iron = T.toon('iron', '#2b2d31'); enamel = T.toon('enamel', '#ece7da'); chrome = T.toon('chrome', '#c8ccd0')
    B.box(name + '_body', (0.9, 0.62, 0.55), (0, 0, 0.62), enamel, bevel=0.02, ink=0.01, coll=coll, parent=g)
    B.box(name + '_top', (0.96, 0.66, 0.04), (0, 0, 0.91), iron, bevel=0.01, ink=0.01, coll=coll, parent=g)
    for i, (x, y) in enumerate([(-0.22, -0.14), (0.22, -0.14), (-0.22, 0.14), (0.22, 0.14)]):
        B.cyl(f'{name}_burner{i}', 0.09, 0.02, (x, y, 0.94), iron, ink=0.006, coll=coll, parent=g)
    B.box(name + '_oven', (0.4, 0.02, 0.34), (-0.2, -0.32, 0.62), T.toon('enamel_door', '#f6f2e8'), bevel=0.01, ink=0.008, coll=coll, parent=g)
    B.cyl(name + '_handle', 0.012, 0.3, (-0.2, -0.35, 0.76), chrome, rot=(0, math.pi / 2, 0), ink=0.004, coll=coll, parent=g)
    B.box(name + '_drawer', (0.36, 0.02, 0.14), (0.22, -0.32, 0.74), T.toon('enamel_door', '#f6f2e8'), bevel=0.01, ink=0.008, coll=coll, parent=g)
    B.box(name + '_back', (0.96, 0.05, 0.45), (0, 0.32, 1.14), enamel, bevel=0.01, ink=0.01, coll=coll, parent=g)
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.cyl(f'{name}_leg{sx}{sy}', 0.025, 0.36, (sx * 0.4, sy * 0.26, 0.18), iron, r2=0.018, ink=0.006, coll=coll, parent=g)
    B.cyl(name + '_pipe', 0.06, 1.3, (0.3, 0.3, 1.9), iron, ink=0.008, coll=coll, parent=g)
    for i in range(3):
        B.cyl(f'{name}_kettle{i}' if i == 0 else f'{name}_x{i}', 0.0, 0.0, (0, 0, 0), None, ink=0.0, coll=coll, parent=g) if False else None
    # ketel
    B.ball(name + '_kettle', 0.12, (0.22, -0.14, 1.03), chrome, scale=(1, 1, 0.75), ink=0.006, coll=coll, parent=g)
    B.tube(name + '_spout', [(0.32, -0.14, 1.02), (0.4, -0.14, 1.08), (0.44, -0.14, 1.12)], 0.016, chrome, coll=coll, parent=g)
    B.tube(name + '_kh', [(0.14, -0.14, 1.1), (0.22, -0.14, 1.19), (0.3, -0.14, 1.1)], 0.01, iron, coll=coll, parent=g)
    return g

def window(name, loc, w=1.0, h=1.2, coll=None, sky='#a9d3ec'):
    g = B.empty(name, loc, coll)
    wood = T.toon('trim', '#f4f0e4')
    B.plane(name + '_sky', w, h, (0, 0.03, 0), T.flat('sky_' + sky, sky), coll=coll, parent=g)
    B.box(name + '_sill', (w + 0.16, 0.12, 0.05), (0, -0.05, -h / 2 - 0.02), wood, bevel=0.01, ink=0.008, coll=coll, parent=g)
    for x in (-w / 2, 0, w / 2):
        B.box(f'{name}_v{x:.2f}', (0.05, 0.06, h), (x, 0, 0), wood, ink=0.006, coll=coll, parent=g)
    for z in (-h / 2, 0, h / 2):
        B.box(f'{name}_h{z:.2f}', (w, 0.06, 0.05), (0, 0, z), wood, ink=0.006, coll=coll, parent=g)
    cur = T.toon('curtain', '#f0e6dc', image=tex('oilcloth.png'))
    for sx in (-1, 1):
        c = B.box(f'{name}_curtain{sx}', (0.26, 0.04, h + 0.25), (sx * (w / 2 + 0.06), -0.08, 0.05), cur, bevel=0.015, ink=0.008, coll=coll, parent=g)
        B.uv_box_project(c)
    B.cyl(name + '_rod', 0.015, w + 0.7, (0, -0.1, h / 2 + 0.2), T.toon('brass', '#b8913f'), rot=(0, math.pi / 2, 0), ink=0.004, coll=coll, parent=g)
    return g

def bulb(name, loc, cord=0.8, coll=None, lit=True):
    g = B.empty(name, loc, coll)
    B.tube(name + '_cord', [(0, 0, 0), (0, 0, -cord)], 0.006, T.flat('cord', '#1a1a1a'), coll=coll, parent=g)
    B.cyl(name + '_sock', 0.025, 0.05, (0, 0, -cord - 0.02), T.toon('brass', '#b8913f'), ink=0.004, coll=coll, parent=g)
    B.ball(name + '_glass', 0.045, (0, 0, -cord - 0.08), T.flat('bulb_on', '#fff3c4') if lit else T.toon('bulb_off', '#e8e3d0'), scale=(1, 1, 1.25), ink=0.004, coll=coll, parent=g)
    if lit:
        L = bpy.data.lights.new(name + '_L', 'POINT'); L.energy = 25; L.color = (1, 0.88, 0.7); L.shadow_soft_size = 0.02; L.use_shadow = False
        lo = bpy.data.objects.new(name + '_L', L); lo.location = (0, 0, -cord - 0.15); (coll or bpy.context.scene.collection).objects.link(lo); lo.parent = g
    return g

def shelf(name, loc, w=1.0, coll=None):
    g = B.empty(name, loc, coll)
    wood = T.toon('shelfwood', '#8a5a34')
    B.box(name + '_board', (w, 0.22, 0.03), (0, 0, 0), wood, ink=0.006, coll=coll, parent=g)
    for sx in (-1, 1):
        B.box(f'{name}_brk{sx}', (0.03, 0.18, 0.14), (sx * (w / 2 - 0.1), 0.02, -0.08), wood, ink=0.005, coll=coll, parent=g)
    cols = ['#c94f3d', '#e2b53b', '#4f7bb5', '#6e9a50', '#d9d2c0']
    for i, x in enumerate([-0.36, -0.18, 0.0, 0.18, 0.36][: int(w / 0.2)]):
        hgt = 0.12 + 0.05 * (i % 2)
        B.cyl(f'{name}_jar{i}', 0.055, hgt, (x, 0, 0.015 + hgt / 2), T.toon('jar' + cols[i], cols[i]), ink=0.005, coll=coll, parent=g)
        B.cyl(f'{name}_lid{i}', 0.058, 0.02, (x, 0, 0.025 + hgt), T.toon('tin', '#9aa0a6'), ink=0.004, coll=coll, parent=g)
    return g
