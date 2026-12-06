"""Pemeran + dekorasi aset jadi + set NYC. Dipanggil setelah world.build_all().

CAST[nama] = rig (lihat ff.chars). Posisi lokal per set; menghadap -Y kecuali diberi rot.
"""
import bpy, math, random
from mathutils import Vector
from ff import build as B, toon as T, props as P, props2 as Q, chars as C, assets as A
from sets import world as WD

CAST = {}
PROPS = {}

def put(name, code, x, y, rot=0.0, **kw):
    r = C.make(name, loc=WD.W(code, x, y, 0), **kw)
    r['root'].rotation_euler = (0, 0, rot)
    CAST[name] = r
    return r

def asset(code, name, x, y, z=0.0, rot=0.0, **kw):
    return A.load(name, WD.W(code, x, y, z), (0, 0, rot), **kw)

def hide_obj(name):
    o = bpy.data.objects.get(name)
    if o:
        for c in [o] + list(o.children_recursive): c.hide_render = True; c.hide_viewport = True

def nyc():
    """Fifth Avenue 1931: deretan gedung, Chrysler & 40 Wall St di latar, papan Vino Sano, truk agen."""
    c = bpy.data.collections.new('SET_NYC'); bpy.context.scene.collection.children.link(c)
    WD.ORIGIN['NYC'] = (5000, 0, 0)
    r = B.empty('SET_NYC', WD.ORIGIN['NYC'], c)
    WD.skydome('NYC', c, r, '#86a9c9', '#e8e2d2', '#d8d4c6')
    B.box('NYC_ground', (200, 200, 0.2), (0, 0, -0.1), T.toon('asphalt', '#4b4b50'), ink=0.0, coll=c, parent=r)
    B.box('NYC_walk', (80, 4, 0.18), (0, 4, 0.09), T.toon('sidewalk', '#b9b3a6'), ink=0.008, coll=c, parent=r)
    for i, x in enumerate([-15, -8, 8, 15]):
        Q.facade(f'NYC_bld{i}', (x, 6.5, 0), 6.8, [14, 18, 12, 16][i], ['#8e7a66', '#a9553c', '#9a8a72', '#7a6a5a'][i], 4, c, r)
    shop = B.empty('NYC_shop', (0, 6.0, 0), c, r)
    Q.facade('NYC_shopbld', (0, 0.5, 0), 8, 13, '#9a8a72', 4, c, shop)
    B.box('NYC_shopfront', (7.4, 0.3, 3.3), (0, -0.05, 1.65), T.toon('shopfront_red', '#5a2a24'), ink=0.012, coll=c, parent=shop)
    Q.paper_prop('NYC_sign', 'sign_vinosano.png', 6.5, (0, -0.25, 3.7), (math.pi / 2, 0, 0), c, shop)
    B.box('NYC_door', (1.1, 0.05, 2.5), (-1.5, -0.22, 1.25), T.toon('shopdoor', '#5a3a22'), ink=0.008, coll=c, parent=shop)
    B.box('NYC_win', (3.2, 0.05, 2.0), (1.6, -0.22, 1.5), T.toon('shopglass', '#a9c7d4'), ink=0.008, coll=c, parent=shop)
    Q.paper_prop('NYC_fifth', 'sign_fifth.png', 1.0, (-4.2, 2.3, 3.0), (math.pi / 2, 0, 0), c, r)
    B.cyl('NYC_signpole', 0.05, 3.2, (-4.2, 2.35, 1.6), T.toon('iron', '#2b2d31'), ink=0.006, coll=c, parent=r)
    WD.OBJ['NYC.root'] = r
    return c

def build():
    nyc()
    # ---------------- aset jadi di tiap set
    hide_obj('kit_stove')
    PROPS['kit_stove'] = asset('KIT', 'stove_1920', 1.3, 1.65, size=1.15, rot=0.0)
    asset('KIT', 'polyhaven/mantel_clock_01', -0.9, 1.9, 2.27, size=0.25)
    hide_obj('OFF_phone'); asset('OFF', 'phone_candlestick', -0.55, 0.2, 0.81, size=0.33, ink=0.004)
    asset('OFF', 'typewriter_1930s', -0.05, 0.25, 0.81, length=0.42, ink=0.004)
    asset('OFF', 'polyhaven/vintage_grandfather_clock_01', 2.1, 1.9, size=2.1)
    asset('OFF', 'antique_books', 0.95, 0.4, 0.81, length=0.4, ink=0.004)
    asset('CEL', 'polyhaven/wooden_barrels_01', -1.6, 1.6, size=0.9, rot=0.3)
    asset('CEL', 'polyhaven/wine_bottles_01', 1.0, 1.9, 0.0, size=0.33)
    hide_obj('RAID_phone'); asset('RAID', 'phone_candlestick', -1.3, 0.45, 0.785, size=0.33, ink=0.004)
    asset('RAID', 'typewriter_1930s', -0.75, 0.15, 0.785, length=0.42, ink=0.004)
    PROPS['raid_dolly'] = asset('RAID', 'polyhaven/hand_truck', 1.5, -0.9, size=1.2, rot=0.4)
    asset('RAID', 'wooden_boxes', 2.0, 1.6, length=1.4)
    asset('CRT', 'typewriter_1930s', -1.5, 0.3, 0.805, length=0.42, ink=0.004)
    asset('CRT', 'antique_books', -0.9, 2.45, 1.85, length=0.4, ink=0.004)
    for nm in ('STR_car', 'STR_car2', 'STR_truck', 'STR_lamp-10', 'STR_lamp10'): hide_obj(nm)
    asset('STR', 'car_chevy_1928', -6, -2.5, rot=math.pi / 2, length=4.1, ink=0.02)
    asset('STR', 'car_ford_model_a', 12, -6, rot=-math.pi / 2, length=3.9, ink=0.02)
    PROPS['str_truck'] = asset('STR', 'truck_ford_model_b', -14, -2.8, rot=math.pi / 2, length=4.6, ink=0.02)
    for x in (-10, 10): asset('STR', 'polyhaven/street_lamp_01', x, 2.6, size=3.6)
    asset('STR', 'polyhaven/fire_hydrant', -3.2, 2.7, size=0.75)
    asset('STR', 'polyhaven/metal_trash_can', 5.2, 3.0, size=0.85)
    asset('NYC', 'bld_chrysler', 25, 90, size=75, ink=0.2)
    asset('NYC', 'truck_ford_model_b', 4, -1.5, rot=math.pi / 2, length=4.6, ink=0.02)
    asset('NYC', 'car_ford_model_a', -9, -5, rot=-math.pi / 2, length=3.9, ink=0.02)
    asset('NYC', 'polyhaven/street_lamp_01', 6, 2.6, size=3.6)
    hide_obj('CHI_car'); asset('CHI', 'car_chevy_1928', -3, 4, rot=0.2, length=4.1, ink=0.02)
    asset('CHI', 'truck_ford_model_b', 6, 8, rot=-0.4, length=4.6, ink=0.02)
    asset('VIN', 'wooden_boxes', 3.5, -2.4, length=1.6)
    # ---------------- properti tambahan khusus shot
    TOP = 0.772
    PROPS['hero'] = P.brick('hero_brick', 'port', WD.W('KIT', 0.05, 0.2, TOP), (0, 0, math.radians(-12)))
    P.brick('KIT_brick2', 'sherry', WD.W('KIT', -0.32, 0.42, TOP), (0, 0, math.radians(20)))
    P.sugar_bowl('KIT_sugar', WD.W('KIT', -0.2, 0.15, TOP))
    PROPS['butter'] = B.box('KIT_butter', (0.12, 0.06, 0.06), WD.W('KIT', 0.25, 0.2, TOP + 0.03), T.toon('butter', '#f2d77a', image=P.tex('butter.png')), ink=0.0022)
    B.uv_box_project(PROPS['butter']); PROPS['butter'].hide_render = True
    PROPS['price2'] = Q.paper_prop('KIT_price2', 'price_2.png', 0.09, WD.W('KIT', 0.06, 0.1, TOP + 0.002), (0, 0, 0.2))
    PROPS['price2'].hide_render = True
    for i, fl in enumerate(['port', 'sherry', 'burgundy', 'muscatel']):
        PROPS['flav_' + fl] = P.brick(f'KIT_flav_{fl}', fl, WD.W('KIT', -0.45 + i * 0.16, -0.05, TOP), (0, 0, 0))
    PROPS['glass_wine'] = B.empty('KIT_glass', WD.W('KIT', -0.1, 0.0, TOP))
    B.cyl('KIT_glass_bowl', 0.035, 0.08, (0, 0, 0.13), T.toon('glassw', '#d8e8e6'), r2=0.045, ink=0.003, parent=PROPS['glass_wine'])
    B.cyl('KIT_glass_wine', 0.033, 0.05, (0, 0, 0.115), T.toon('wine', '#7a1a2e'), r2=0.04, ink=0.0, parent=PROPS['glass_wine'])
    B.cyl('KIT_glass_stem', 0.005, 0.08, (0, 0, 0.05), T.toon('glassw', '#d8e8e6'), ink=0.002, parent=PROPS['glass_wine'])
    B.cyl('KIT_glass_foot', 0.03, 0.006, (0, 0, 0.003), T.toon('glassw', '#d8e8e6'), ink=0.002, parent=PROPS['glass_wine'])
    PROPS['glass_wine2'] = B.empty('KIT_glass2', WD.W('KIT', 0.06, 0.0, TOP))
    for o in PROPS['glass_wine'].children:
        cp = o.copy(); cp.data = o.data; bpy.context.scene.collection.objects.link(cp); cp.parent = PROPS['glass_wine2']
    PROPS['jug'] = P.jug('KIT_jug', WD.W('KIT', 0.38, 0.45, TOP), fill=0.6)
    PROPS['kit_cal'] = Q.paper_prop('KIT_cal', 'cal_week3.png', 0.35, WD.W('KIT', 1.95, 1.97, 1.75), (math.pi / 2, 0, 0))
    PROPS['cel_brick'] = P.brick('CEL_brick', 'port', WD.W('CEL', -0.65, 1.55, 0.3), (0, 0, 0.3))
    PROPS['gavel'] = B.empty('CRT_gavel', WD.W('CRT', 0.4, 2.45, 1.85))
    B.cyl('CRT_gavel_head', 0.04, 0.16, (0, 0, 0.05), T.toon('gavel', '#4a2a16'), rot=(0, math.pi / 2, 0), ink=0.004, parent=PROPS['gavel'])
    B.cyl('CRT_gavel_handle', 0.012, 0.22, (0.0, 0.11, 0.05), T.toon('gavel', '#4a2a16'), rot=(math.pi / 2, 0, 0), ink=0.003, parent=PROPS['gavel'])
    for i in range(3):
        k = Q.barrel(f'STR_dispkeg{i}', WD.W('STR', 1.3 + i * 0.6, 4.95, 0.18), 0.5, 0.18)
    Q.paper_prop('STR_tag1475', 'price_1475.png', 0.4, WD.W('STR', 1.3, 4.72, 0.75), (math.pi / 2, 0, 0))
    Q.paper_prop('STR_tag2450', 'price_2450.png', 0.4, WD.W('STR', 2.5, 4.72, 0.75), (math.pi / 2, 0, 0))
    Q.paper_prop('VIN_fisign', 'sign_fruitind.png', 7.0, WD.W('VIN', -18, 26.9, 3.4), (math.pi / 2, 0, 0))
    hide_obj('DESK_graph'); WD.OBJ['DESK.graph'] = Q.paper_prop('DESK_graphfull', 'graph_full.png', 0.5, WD.W('DESK', 0.98, -0.0, 0.795), (0, 0, 0.02))
    for i, nm in enumerate(['cal_1930_nov', 'cal_1931_aug', 'cal_1933_dec', 'cal_1927_nov']):   # kalender berdiri di belakang meja
        WD.OBJ['DESK.' + nm] = Q.paper_prop(f'DESK_{nm}', nm + '.png', 0.3, WD.W('DESK', -1.2 + i * 0.8, 1.3, 1.1), (math.pi / 2, 0, 0))
    # ---------------- pemeran
    put('customer', 'KIT', 0.15, 1.0, hair='short', hair_col='#5a3b26', suit='#6d5a45', tie='#2f4f7c', pants='#4a4038')
    put('salesman', 'KIT', -0.85, 0.75, rot=-0.7, hair='short', hair_col='#1d1a18', suit='#8a7a5a', tie='#7a2a2a', hat='fedora', hat_col='#6a5a42', mustache=True)
    put('serviceman', 'CEL', 0.6, 1.0, rot=0.3, suit='#3f5b3a', shirt='#e6e0cc', tie=None, hat='police', hat_col='#3f5b3a', hair='short', hair_col='#8a5a2a')
    put('willebrandt', 'OFF', 0.2, 0.95, woman=True, hair='bun', hair_col='#4a3326', suit='#4b4540', shirt='#f4f1e8', skin='light')
    put('wb_frm', 'FRM', -2.6, 0.6, rot=-0.9, woman=True, hair='bun', hair_col='#4a3326', suit='#2e2c30', shirt='#f4f1e8')
    put('wb_str', 'STR', -1.5, 3.2, rot=-1.2, woman=True, hair='bun', hair_col='#4a3326', suit='#2e2c30', shirt='#f4f1e8', hat='cloche', hat_col='#2e2c30')
    put('wb_cap', 'CAP', -1.2, -10, woman=True, hair='bun', hair_col='#4a3326', suit='#2e2c30', shirt='#f4f1e8', hat='cloche', hat_col='#2e2c30')
    put('woodcock', 'CAP', 2.0, -10.4, hair='bald', hair_col='#6a6a6a', suit='#2a3550', tie='#5a2a2a', glasses=True)
    B.box('CAP_podium', (0.6, 0.4, 0.82), WD.W('CAP', 2.0, -10.85, 0.41), T.toon('podium', '#5a3a22'), ink=0.01)
    for i, (x, y, rot) in enumerate([(-0.2, -11.6, 0.4), (0.6, -11.9, 0.0), (1.4, -11.7, -0.4), (-2.3, -11.3, 0.6)]):
        put(f'reporter{i}', 'CAP', x, y, rot=math.pi + rot, hair='short', hair_col=['#2a2018', '#6a4a2a', '#1a1a1a', '#8a6a3a'][i],
            suit=['#5a5048', '#3a4050', '#6a5a48', '#4a4a4a'][i], hat='fedora', hat_col=['#4a4038', '#2a2a2a', '#5a4a3a', '#3a3a3a'][i])
    for i, (x, col) in enumerate([(-1.6, '#2e3a2e'), (-0.8, '#3a3a46'), (0.0, '#46362e'), (0.8, '#2e2e36'), (1.6, '#3e3a2e')]):
        put(f'board{i}', 'FRM', x, 1.0, hair='bald' if i % 2 else 'short', hair_col='#7a7a7a', suit=col, shirt='#f4f1e8', tie='#3a2a2a', glasses=(i == 2))
    put('inspector', 'WARE', -0.6, -0.4, rot=0.3, hair='short', hair_col='#4a3a2a', suit='#5a5a5e', tie='#2a2a4a', hat='fedora', hat_col='#4a4a4e', glasses=True)
    put('clerk', 'WARE', 0.8, -0.5, rot=-0.4, woman=True, hair='bun', hair_col='#8a5a2a', suit='#6a7a8a', shirt='#f4f1e8')
    put('agent', 'RAID', 0.3, -0.3, rot=0.2, hair='short', hair_col='#2a2018', suit='#a89a7a', tie='#2a2a2a', hat='fedora', hat_col='#3a3a3a')
    put('partner', 'RAID', 0.95, -0.5, rot=-0.3, hair='short', hair_col='#5a3a2a', suit='#8a7a5a', tie='#5a2a2a', hat='fedora', hat_col='#5a4a3a', mustache=True)
    put('manager', 'RAID', -0.6, 0.9, hair='short', hair_col='#1a1a1a', suit='#3a3a44', tie='#7a2a2a', mustache=True)
    put('sales1', 'RAID', -1.6, 1.3, rot=0.3, hair='short', hair_col='#6a4a2a', suit='#7a6a4a', tie='#2a4a6a')
    put('sales2', 'RAID', -2.2, 0.9, rot=0.5, hair='bald', hair_col='#3a3a3a', suit='#5a6a5a', tie='#6a3a2a')
    put('judge', 'CRT', 0.0, 3.05, hair='bald', hair_col='#d0d0d0', suit='#18181c', shirt='#f4f1e8', tie=None, glasses=True)
    CAST['judge']['root'].location.z += 0.55   # berdiri di atas dais di belakang meja tinggi: kepala & bahu kelihatan
    CAST['judge']['root'].location.z += 0.4
    put('defendant1', 'CRT', -2.0, 0.95, rot=math.pi, hair='short', hair_col='#3a2a1a', suit='#5a4a3a', tie='#2a3a5a')
    put('defendant2', 'CRT', -1.3, 0.95, rot=math.pi, hair='bald', hair_col='#5a5a5a', suit='#4a4a50', tie='#5a2a2a')
    put('druggist', 'STR', 0.0, 5.3, hair='short', hair_col='#3a3a3a', suit='#f2f0ea', shirt='#f2f0ea', tie='#2a3a6a', glasses=True)
    put('neighbor', 'STR', -4.6, 3.4, rot=0.5, woman=True, hair='bun', hair_col='#6a3a2a', suit='#8a5a6a', hat='cloche', hat_col='#5a3a4a')
    put('friend', 'STR', -4.0, 3.2, rot=-0.4, woman=True, hair='bun', hair_col='#2a1a1a', suit='#4a6a7a', hat='cloche', hat_col='#2a4a5a')
    put('cust_str', 'STR', 0.9, 4.2, rot=0.2, hair='short', hair_col='#5a3b26', suit='#6d5a45', tie='#2f4f7c', pants='#4a4038', hat='fedora', hat_col='#4a4038')
    put('grower', 'VIN', 4.4, -3.3, rot=0.4, hair='short', hair_col='#6a4a2a', suit='#3d5a80', shirt='#d8cfb8', tie=None, hat='straw', skin='tan')
    put('grower2', 'VIN', 7.4, -3.1, rot=-0.5, hair='short', hair_col='#2a1a1a', suit='#5a4a3a', shirt='#e8e0c8', tie=None, hat='straw', skin='tan', mustache=True)
    put('capone', 'CHI', 3.0, 5.2, rot=0.4, hair='short', hair_col='#0a0a0c', suit='#121216', shirt='#2a2a30', tie='#1a1a1a', hat='fedora', hat_col='#0e0e12', skin='#3a3440')
    for o in CAST['capone']['face'].children_recursive:
        if not o.name.endswith('_nose'): o.hide_render = True; o.hide_viewport = True
    put('agent_nyc', 'NYC', 1.2, 1.5, rot=-0.3, hair='short', hair_col='#2a2018', suit='#a89a7a', tie='#2a2a2a', hat='fedora', hat_col='#3a3a3a')
    put('partner_nyc', 'NYC', 2.0, 1.2, rot=0.3, hair='short', hair_col='#5a3a2a', suit='#8a7a5a', tie='#5a2a2a', hat='fedora', hat_col='#5a4a3a', mustache=True)
    # tong yang dipanggul petugas Vine-Glo (muncul hanya saat 'carry')
    sv = CAST['serviceman']
    PROPS['carry_keg'] = Q.barrel('serviceman_carrykeg', (0.0, -0.3, 1.05), 0.5, 0.18, parent=sv['body'])
    PROPS['carry_keg'].rotation_euler = (math.pi / 2, 0, 0)
    # kalender gudang bawah tanah: hari 30 & 60 (bergantian dengan hari 1)
    for img in ('cal_day2.png', 'cal_day3.png'):
        o = Q.paper_prop('CEL_calendar_' + img, img, 0.4, WD.W('CEL', 1.0, 2.225, 1.9), (math.pi / 2, 0, 0))
        o.hide_render = True
    v4()
    return CAST


def v4():
    """tambahan revisi v4: proses dibuat bercerita (bukan slide), match cut kantor, progres gudang, malam Chicago, bukti sidang"""
    TOP = 0.772; col = lambda code: bpy.data.collections.get('SET_kitchen' if code == 'KIT' else 'SET_' + code)
    def hidden(o):
        for c in [o] + list(o.children_recursive): c.hide_render = True
        return o
    # ---- KIT: tempayan air -> bata dicemplungkan -> gula -> wine dituang
    kc = col('KIT')
    crock = B.empty('KIT_crock', WD.W('KIT', 0.0, 0.55, TOP), kc)
    B.cyl('KIT_crock_body', 0.11, 0.15, (0, 0, 0.075), T.toon('crock', '#cdb68a'), r2=0.1, ink=0.006, coll=kc, parent=crock)
    B.cyl('KIT_crock_band', 0.108, 0.025, (0, 0, 0.11), T.toon('crockband', '#6a4a2e'), ink=0.0, coll=kc, parent=crock)
    B.cyl('KIT_crock_water', 0.096, 0.01, (0, 0, 0.135), T.toon('water', '#7fa2b6'), ink=0.0, coll=kc, parent=crock)
    hidden(B.cyl('KIT_crock_juice', 0.097, 0.012, (0, 0, 0.136), T.toon('juice', '#4b1838'), ink=0.0, coll=kc, parent=crock))
    hidden(P.brick('KIT_dropbrick', 'port', WD.W('KIT', 0.0, 0.55, TOP + 0.33), (0, 0, 0.4), kc, scale=0.8))   # mulai tepat di atas tempayan (bukan melayang di depan wajah)
    sp = B.empty('KIT_spoon', WD.W('KIT', -0.03, 0.52, TOP + 0.24), kc); sp.rotation_euler = (0, 0, 0.2)
    B.cyl('KIT_spoon_handle', 0.006, 0.18, (-0.09, 0, 0), T.toon('silver', '#c8c8cc'), rot=(0, math.pi / 2, 0), ink=0.002, coll=kc, parent=sp)
    B.ball('KIT_spoon_bowl', 0.03, (0.02, 0, 0), T.toon('silver', '#c8c8cc'), scale=(1.2, 0.8, 0.35), ink=0.002, coll=kc, parent=sp)
    B.ball('KIT_spoon_sugar', 0.027, (0.02, 0, 0.016), T.toon('sugar', '#ffffff'), scale=(1.25, 0.95, 0.7), ink=0.0015, coll=kc, parent=sp)   # gundukan gula terlihat
    hidden(sp)
    pour = B.cyl('KIT_pour', 0.0045, 0.34, WD.W('KIT', -0.1, 0.0, TOP + 0.3), T.flat('pourwine', '#6e1428'), ink=0.0, coll=kc); hidden(pour)
    for i, img in enumerate(('cal_week1.png', 'cal_week2.png')):
        hidden(Q.paper_prop('KIT_cal_w' + str(i + 1), img, 0.35, WD.W('KIT', 1.95, 1.965 - 0.002 * i, 1.75), (math.pi / 2, 0, 0), kc))
    hb = B.empty('KIT_heatball', WD.W('KIT', 0.05, 0.2, TOP), kc); hb.rotation_euler = (0, 0, math.radians(-12))
    B.box('KIT_heatball_box', (0.13, 0.06, 0.07), (0, 0, 0.035), T.toon('hbbox', '#e07a22'), ink=0.0022, coll=kc, parent=hb)
    B.plane('KIT_heatball_label', 0.128, 0.068, (0, -0.0305, 0.035), T.toon('hblabel', '#e07a22', image=P.tex('heatball_label.png')), coll=kc, parent=hb)
    hidden(hb)
    hide_obj('DESK_graphfull')
    WD.OBJ['DESK.law25'] = Q.paper_prop('DESK_law25', 'law_page25.png', 0.36, WD.W('DESK', 0.98, 0.0, 0.795), (0, 0, 0.02), col('DESK'))
    # ---- thumbnail D (tidak dipakai di video): bata besar berlabel WARNING merah + gelas wine besar
    tb = P.brick('THB_brick', 'port', WD.W('KIT', -0.12, 0.0, TOP), (0, 0, math.radians(10)), kc, scale=2.0)
    warn = T.toon('brick_front_warn', '#e9d6a0', image=P.tex('brick_front_warn.png'))
    for i_, m_ in enumerate(tb.data.materials):
        if m_ and m_.name.startswith('brick_front'): tb.data.materials[i_] = warn
    hidden(tb)
    tg = B.empty('THB_glass', WD.W('KIT', 0.21, 0.25, TOP), kc); tg.scale = (2.1, 2.1, 2.1)
    for ch in bpy.data.objects['KIT_glass'].children:
        cp = ch.copy(); cp.data = ch.data; kc.objects.link(cp); cp.parent = tg
    hidden(tg)
    # ---- OFF: match cut jaksa -> pengacara industri (kamera & pose sama, isi ruangan berganti)
    oc = col('OFF'); desk = bpy.data.objects['OFF_desk']
    Q.paper_prop('OFF_plate_doj', 'plate_doj.png', 0.42, (-0.3, -0.42, 0.875), (math.radians(75), 0, 0), oc, desk)
    hidden(Q.paper_prop('OFF_plate_fi', 'plate_fi.png', 0.42, (-0.3, -0.42, 0.875), (math.radians(75), 0, 0), oc, desk))
    Q.paper_prop('OFF_plaque_doj', 'plaque_doj.png', 0.5, WD.W('OFF', -0.9, 1.76, 1.75), (math.pi / 2, 0, 0), oc)
    hidden(Q.paper_prop('OFF_poster_fi', 'vineglo_ad.png', 0.95, WD.W('OFF', -0.9, 1.76, 1.75), (math.pi / 2, 0, 0), oc))
    hidden(Q.barrel('OFF_keg_fi', (0.6, 0.15, 0.81), 0.36, 0.13, coll=oc, parent=desk))
    # ---- VIN: anggur dibuang (harga jatuh) + tujuh peti koperasi bergabung
    vc = col('VIN'); rg = random.Random(4)
    spill = B.empty('VIN_spill', WD.W('VIN', 5.2, -3.4, 0), vc)
    for k in range(70):
        a = rg.uniform(0, 6.28); rr = rg.uniform(0, 1) ** 0.6
        B.ball(f'VIN_spg{k}', rg.uniform(0.035, 0.06), (0.75 * rr * math.cos(a), 0.45 * rr * math.sin(a), 0.03), T.toon('grapes', '#4b1d4c'), seg=8, ink=0.004, coll=vc, parent=spill)
    for k, (x, y, rz) in enumerate(((0.55, 0.3, 0.3), (0.8, -0.15, -0.5), (0.3, 0.55, 1.2))):
        Q.crate(f'VIN_tip{k}', (0.6, 0.4, 0.3), (x, y, 0.0), False, vc, spill, rot=(math.radians(90), 0, rz))
    COOP = ['#7a3a2a', '#3a5a7a', '#5a7a3a', '#8a6a2a', '#5a3a6a', '#2a6a6a', '#8a3a5a']
    for k in range(7):
        x, z = ((k % 4) - 1.5) * 0.66 + (0.33 if k >= 4 else 0), (0.31 if k >= 4 else 0.0)
        cr = Q.crate(f'VIN_coop{k}', (0.6, 0.4, 0.3), WD.W('VIN', 5.9 + x, -4.4, z), False, vc)
        B.box(f'VIN_coopband{k}', (0.61, 0.41, 0.07), (0, 0, 0.0), T.toon('coop' + str(k), COOP[k]), ink=0.0, coll=vc, parent=cr)
    for n_ in ('CEL_calendar', 'CEL_calendar_cal_day2.png', 'CEL_calendar_cal_day3.png'):
        o_ = bpy.data.objects.get(n_)
        if o_: o_.location = (0.2, 2.225, 1.6) if o_.parent else WD.W('CEL', 0.2, 2.225, 1.6)
    # ---- CEL: rak botol terisi bertahap (hari 1 kosong, hari 30 satu rak, hari 60 penuh)
    cc = col('CEL')
    for row, z in (('a', 0.8), ('b', 1.4)):
        g = B.empty('CEL_shelfbottles_' + row, WD.W('CEL', 0, 0, 0), cc)
        for i in range(7):
            x = 0.78 + i * 0.2
            B.cyl(f'CEL_sb{row}{i}', 0.035, 0.22, (x, 2.02, z + 0.13), T.toon('bottle', '#2f4a2e'), ink=0.004, coll=cc, parent=g)
            B.cyl(f'CEL_sbn{row}{i}', 0.012, 0.08, (x, 2.02, z + 0.28), T.toon('bottle', '#2f4a2e'), ink=0.003, coll=cc, parent=g)
            B.cyl(f'CEL_sbc{row}{i}', 0.013, 0.025, (x, 2.02, z + 0.33), T.toon('cork', '#b0844f'), ink=0.002, coll=cc, parent=g)
        hidden(g)
    # ---- CHI: apotek malam + lampu jalan menyala + sorot lampu mobil yang menyapu
    hc = col('CHI'); chi = bpy.data.objects['SET_CHI']
    shop = B.empty('CHI_drug', (-2.6, 9.0, 0), hc, chi)
    Q.facade('CHI_drugbld', (0, 0.5, 0), 6, 8, '#5a4a44', 2, hc, shop, img='bricks_red.png')
    B.box('CHI_drugfront', (5.0, 0.3, 3.0), (0, -0.05, 1.5), T.toon('shopfront_n', '#1e3a2c'), ink=0.012, coll=hc, parent=shop)
    B.box('CHI_shopwin', (2.4, 0.05, 1.8), (1.2, -0.22, 1.4), T.flat('shopglow', '#f2c46a'), ink=0.008, coll=hc, parent=shop)
    B.box('CHI_shopdoor', (1.0, 0.05, 2.3), (-1.1, -0.22, 1.15), T.toon('shopdoor', '#3a2616'), ink=0.008, coll=hc, parent=shop)
    Q.paper_prop('CHI_drugsign', 'sign_drugs.png', 4.6, (0, -0.25, 3.35), (math.pi / 2, 0, 0), hc, shop)
    L = bpy.data.lights.new('CHI_lampL', 'POINT'); L.energy = 260; L.color = (1.0, 0.82, 0.55); L.shadow_soft_size = 0.15
    lo = bpy.data.objects.new('CHI_lampL', L); hc.objects.link(lo); lo.parent = chi; lo.location = (3, 6, 3.7)
    L = bpy.data.lights.new('CHI_headlight', 'SPOT'); L.energy = 0.0; L.color = (1.0, 0.95, 0.8); L.spot_size = math.radians(28); L.spot_blend = 0.4
    lo = bpy.data.objects.new('CHI_headlight', L); hc.objects.link(lo); lo.parent = chi; lo.location = (-7.0, 6.2, 0.9); lo.rotation_euler = (math.radians(90), 0, math.radians(-60))
    # ---- CRT: kartu janji salesman di meja bukti (bukti niat)
    ev = bpy.data.objects['CRT_evidence']
    Q.paper_prop('CRT_pitch', 'pitch_card.png', 0.24, (0.05, -0.22, 0.812), (0, 0, -0.15), col('CRT'), ev)
    # ---- pemeran tambahan
    put('homeowner', 'CEL', -0.8, 0.7, rot=-0.5, hair='short', hair_col='#3a2a1a', suit='#7a5a3a', shirt='#e8e0c8', tie=None, pants='#4a4038')
    put('grower_frm', 'FRM', 0.5, -0.55, rot=math.pi, hair='short', hair_col='#6a4a2a', suit='#3d5a80', shirt='#d8cfb8', tie=None, skin='tan')
    put('druggist_chi', 'CHI', -3.6, 8.25, rot=0.15, hair='short', hair_col='#3a3a3a', suit='#f2f0ea', shirt='#f2f0ea', tie='#2a3a6a', glasses=True)
