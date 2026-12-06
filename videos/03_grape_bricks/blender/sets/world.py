"""Seluruh dunia video 3 dalam satu file. Tiap set punya titik asal sendiri (berjauhan).

SET -> asal (x, y, z). Di dalam set, kamera default menghadap +Y.
"""
import bpy, math, random
from mathutils import Vector
from ff import build as B, toon as T, props as P, props2 as Q, chars as C
from sets import kitchen

ORIGIN = {'KIT': (0, 0, 0), 'CEL': (30, 0, 0), 'OFF': (60, 0, 0), 'FRM': (90, 0, 0), 'RAID': (120, 0, 0),
          'CRT': (150, 0, 0), 'DESK': (180, 0, 0), 'WARE': (210, 0, 0), 'STR': (1000, 0, 0), 'VIN': (2000, 0, 0),
          'CAP': (3000, 0, 0), 'CHI': (4000, 0, 0)}
R = random.Random(11)
OBJ = {}   # objek penting untuk animasi: OBJ['RAID.door'] dst.

def _coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c

def _root(code, coll):
    return B.empty('SET_' + code, ORIGIN[code], coll)

def room(code, coll, root, W, D, H, wall='#e8dcc0', floor_img='floorboards.png', floor_rep=4, wains=None, wall_img=None, wall_rep=3, ceiling=False):
    f = B.plane(f'{code}_floor', W, D, (0, 0, 0), T.toon(f'{code}_floor', '#9c6b3f', image=P.tex(floor_img)), rot=(0, 0, 0), coll=coll, parent=root)
    for l in f.data.uv_layers[0].data: l.uv = (l.uv[0] * floor_rep, l.uv[1] * floor_rep * D / W)
    wm = T.toon(f'{code}_wall', wall, image=P.tex(wall_img)) if wall_img else T.toon(f'{code}_wall', wall)
    for nm, loc, rot, w in (('back', (0, D / 2, 0), (math.pi / 2, 0, 0), W), ('left', (-W / 2, 0, 0), (math.pi / 2, 0, -math.pi / 2), D),
                            ('right', (W / 2, 0, 0), (math.pi / 2, 0, math.pi / 2), D)):
        z0 = 1.0 if wains else 0.0
        up = B.plane(f'{code}_wall_{nm}', w, H - z0, (loc[0], loc[1], z0 + (H - z0) / 2), wm, rot=rot, coll=coll, parent=root)
        if wall_img:
            for l in up.data.uv_layers[0].data: l.uv = (l.uv[0] * wall_rep * w / W, l.uv[1] * wall_rep * (H - z0) / W)
        if wains:
            lo = B.plane(f'{code}_wains_{nm}', w, 1.0, (loc[0], loc[1], 0.5), T.toon(f'{code}_wains', '#6c4a30', image=P.tex(wains)), rot=rot, coll=coll, parent=root)
            for l in lo.data.uv_layers[0].data: l.uv = (l.uv[0] * w / 1.0, l.uv[1])
    if ceiling:
        B.plane(f'{code}_ceiling', W, D, (0, 0, H), T.toon(f'{code}_ceil', '#efe8d6'), rot=(math.pi, 0, 0), coll=coll, parent=root)

def skydome(code, coll, root, top, bottom, horizon=None, r=300):
    s = B.ball(f'{code}_sky', r, (0, 0, 0), T.sky_material(f'{code}_skymat', top, bottom, horizon), seg=48, ink=0.0, coll=coll, parent=root)
    for p in s.data.polygons: p.use_smooth = True
    s.visible_shadow = False
    return s

# ------------------------------------------------------------------ CELLAR (gudang bawah tanah)
def cellar():
    c = _coll('SET_CEL'); r = _root('CEL', c)
    room('CEL', c, r, 5, 4.5, 2.4, wall_img='bricks_cellar.png', floor_img='stone.png', floor_rep=3, wall_rep=3)
    wood = T.toon('beam', '#5a3a22')
    for i in range(5):
        B.box(f'CEL_beam{i}', (5, 0.18, 0.22), (0, -1.8 + i * 0.9, 2.3), wood, ink=0.01, coll=c, parent=r)
    # tangga dari kiri atas
    for i in range(9):
        B.box(f'CEL_step{i}', (0.9, 0.28, 0.06), (-2.0, -1.2 + i * 0.26, 0.25 + i * 0.25), wood, ink=0.008, coll=c, parent=r)
    B.box('CEL_stair_side', (0.06, 2.6, 2.4), (-1.53, -0.05, 1.2), wood, ink=0.008, coll=c, parent=r, rot=(math.radians(-44), 0, 0))
    # rak & toples
    Q_shelf = P.shelf('CEL_shelf', (1.4, 2.12, 1.4), 1.6, c); Q_shelf.parent = r
    P.shelf('CEL_shelf2', (1.4, 2.12, 0.8), 1.6, c).parent = r
    # tong di atas dudukan
    B.box('CEL_rack', (1.4, 0.6, 0.3), (-0.2, 1.7, 0.15), wood, ink=0.008, coll=c, parent=r)
    OBJ['CEL.keg'] = Q.barrel('CEL_keg', (-0.2, 1.7, 0.3), coll=c, parent=r)
    Q.barrel('CEL_keg_old', (0.55, 1.75, 0.3), label=False, coll=c, parent=r, rot=(0, 0, 0.6))
    for i in range(6):
        B.cyl(f'CEL_bottle{i}', 0.04, 0.3, (-1.0 + i * 0.12, 1.95, 0.15 + 0.0), T.toon('bottle', '#2f4a2e'), ink=0.004, coll=c, parent=r)
    P.bulb('CEL_bulb', (0, 0.5, 2.4), 0.6, c).parent = r
    # kalender dinding (tekstur diganti per shot)
    OBJ['CEL.cal'] = Q.paper_prop('CEL_calendar', 'cal_day1.png', 0.4, (1.0, 2.23, 1.9), (math.pi / 2, 0, 0), c, r)
    return c

# ------------------------------------------------------------------ OFFICE (Departemen Kehakiman / pengacara)
def office():
    c = _coll('SET_OFF'); r = _root('OFF', c)
    room('OFF', c, r, 5, 4.5, 3.0, wall='#7e9a86', floor_img='floorboards.png', wains='panel_dark.png')
    Q.bookcase('OFF_books1', (-1.2, 2.0, 0), 1.6, 2.1, coll=c, parent=r)
    Q.bookcase('OFF_books2', (0.6, 2.0, 0), 1.6, 2.1, coll=c, parent=r)
    desk = B.empty('OFF_desk', (0.2, 0.3, 0), c, r)
    B.box('OFF_desktop', (2.2, 1.0, 0.06), (0, 0, 0.78), T.toon('deskwood', '#4d2e1a'), bevel=0.01, ink=0.01, coll=c, parent=desk)
    B.box('OFF_desk_ped', (0.6, 0.9, 0.75), (0.75, 0, 0.375), T.toon('deskwood', '#4d2e1a'), ink=0.01, coll=c, parent=desk)
    B.box('OFF_desk_ped2', (0.6, 0.9, 0.75), (-0.75, 0, 0.375), T.toon('deskwood', '#4d2e1a'), ink=0.01, coll=c, parent=desk)
    Q.phone('OFF_phone', (-0.75, -0.1, 0.81), c, desk)
    for i in range(6):
        Q.paper_prop(f'OFF_file{i}', 'law_page.png', 0.26, (-0.3 + i * 0.12, -0.15 + (i % 2) * 0.1, 0.815 + i * 0.006), (0, 0, R.uniform(-0.3, 0.3)), c, desk)
    stack = B.empty('OFF_stack', (0.55, 0.15, 0.81), c, desk)  # tumpukan berkas perkara (tumbuh per tahun)
    OBJ['OFF.stack'] = stack
    for i in range(30):
        B.box(f'OFF_case{i}', (0.32, 0.24, 0.035), (R.uniform(-0.01, 0.01), R.uniform(-0.01, 0.01), 0.018 + i * 0.036), T.toon('folder' + str(i % 3), ['#c9a86a', '#b99458', '#d6b87c'][i % 3]), ink=0.003, coll=c, parent=stack)
    OBJ['OFF.chair'] = Q.chair('OFF_chair', (0.2, 1.05, 0), math.pi, '#3a1e1a', c, r)
    # dinding kanan: ijazah & jendela
    Q.paper_prop('OFF_diploma', 'law_page.png', 0.5, (2.48, 0.6, 1.9), (math.pi / 2, 0, math.pi / 2), c, r)
    OBJ['OFF.door'] = Q.door('OFF_door', (-2.48, 0.6, 0), math.pi / 2, '#6a4326', 'door_aag.png', c, r)
    OBJ['OFF.door_counsel'] = B.plane('OFF_door_counsel', 0.62, 0.22, (0.46, -0.033, 1.6), T.toon('doortext_counsel', '#dfe8e6', image=P.tex('door_counsel.png'), alpha_clip=True), coll=c, parent=bpy.data.objects['OFF_door_hinge'])
    OBJ['OFF.door_counsel'].hide_render = True
    Q.flag('OFF_flag', (-1.95, 1.8, 0), c, r)
    P.bulb('OFF_lamp', (0.2, 0.3, 3.0), 0.9, c).parent = r
    return c

# ------------------------------------------------------------------ FARM BOARD
def farmboard():
    c = _coll('SET_FRM'); r = _root('FRM', c)
    room('FRM', c, r, 7, 5, 3.4, wall='#e7dfcc', floor_img='floorboards.png', wains='panel_oak.png')
    for x in (-2.2, 0, 2.2):
        P.window(f'FRM_win{x}', (x, 2.46, 1.9), 1.2, 1.7, c).parent = r
    tbl = B.empty('FRM_table', (0, 0.4, 0), c, r)
    B.box('FRM_cloth', (4.0, 1.4, 0.06), (0, 0, 0.78), T.toon('greencloth', '#2f3b33'), bevel=0.02, ink=0.012, coll=c, parent=tbl)
    B.box('FRM_skirt', (4.0, 1.4, 0.6), (0, 0, 0.45), T.toon('greencloth', '#2f3b33'), ink=0.012, coll=c, parent=tbl)
    for i in range(5):
        Q.paper_prop(f'FRM_paper{i}', 'memo.png', 0.24, (-1.6 + i * 0.8, -0.3, 0.815), (0, 0, R.uniform(-0.2, 0.2)), c, tbl)   # v4: memo polos (bukan grafik harga)
        Q.chair(f'FRM_chair{i}', (-1.6 + i * 0.8, 1.0, 0), math.pi, '#4a2a1a', c, r)
    OBJ['FRM.check'] = Q.paper_prop('FRM_check', 'check_farmboard.png', 0.5, (0.1, -0.35, 0.82), (0, 0, 0.05), c, tbl)
    Q.flag('FRM_flag', (3.0, 2.0, 0), c, r)
    return c

# ------------------------------------------------------------------ RAID: kantor penjualan Vino Sano, Fifth Avenue
def raid():
    c = _coll('SET_RAID'); r = _root('RAID', c)
    room('RAID', c, r, 6, 5, 3.0, wall='#d8c9a6', floor_img='floorboards.png')
    # rak tumpukan bata (instance) di dinding belakang & kanan
    brick_proto = P.brick('RAID_proto', 'port', (0, 0, -50), coll=c)
    stacks = B.empty('RAID_stacks', (0, 0, 0), c, r); OBJ['RAID.stacks'] = stacks
    for sx, sy, rot in ((-1.6, 2.2, 0), (0.4, 2.2, 0), (2.7, 0.6, math.pi / 2)):
        for row in range(9):
            for col in range(12):
                inst = bpy.data.objects.new(f'RAID_bi{sx}{row}{col}', brick_proto.data); c.objects.link(inst)
                for m in brick_proto.modifiers: pass
                inst.parent = stacks
                if rot == 0: inst.location = (sx + col * 0.135, sy, 0.04 + row * 0.072)
                else: inst.location = (sx, sy - 0.8 + col * 0.135, 0.04 + row * 0.072); inst.rotation_euler = (0, 0, rot)
                mod = inst.modifiers.new('ink', 'SOLIDIFY'); mod.thickness = -0.0022; mod.offset = 1; mod.use_flip_normals = True; mod.use_rim = False
                mod.material_offset = len(brick_proto.data.materials) - 1; mod.material_offset_rim = mod.material_offset
    desk = B.empty('RAID_desk', (-0.6, 0.2, 0), c, r)
    B.box('RAID_desktop', (1.6, 0.8, 0.05), (0, 0, 0.76), T.toon('deskwood2', '#6b4426'), ink=0.01, coll=c, parent=desk)
    B.box('RAID_deskbody', (1.5, 0.7, 0.72), (0, 0, 0.37), T.toon('deskwood2', '#6b4426'), ink=0.01, coll=c, parent=desk)
    P.brick('RAID_deskbrick', 'sherry', (0.3, -0.1, 0.785), (0, 0, 0.3), c, desk)
    Q.phone('RAID_phone', (-0.5, 0, 0.785), c, desk)
    OBJ['RAID.door'] = Q.door('RAID_door', (-1.2, -2.48, 0), 0, '#5a3a22', 'window_vinosano.png', c, r)
    Q.paper_prop('RAID_sign', 'sign_vinosano.png', 2.2, (0.6, 2.47, 2.55), (math.pi / 2, 0, 0), c, r)
    OBJ['RAID.telegram'] = Q.paper_prop('RAID_telegram', 'telegram.png', 0.3, (-0.4, 0.05, 0.79), (0, 0, -0.1), c, desk)
    return c

# ------------------------------------------------------------------ WAREHOUSE: penyitaan FDA 1927 (dus ditumpuk ke langit-langit)
def warehouse():
    c = _coll('SET_WARE'); r = _root('WARE', c)
    room('WARE', c, r, 10, 8, 4.5, wall_img='bricks_red.png', floor_img='stone.png', floor_rep=5, wall_rep=4)
    proto = Q.crate('WARE_proto', (0.5, 0.35, 0.3), (0, 0, -50), True, c)
    for gx in range(-3, 4):
        for gy in range(0, 4):
            h = R.randint(6, 13)
            for k in range(h):
                inst = bpy.data.objects.new(f'WARE_c{gx}{gy}{k}', proto.data); c.objects.link(inst); inst.parent = r
                inst.location = (gx * 1.1 + R.uniform(-0.05, 0.05), 0.5 + gy * 0.8, 0.15 + k * 0.31)
                inst.rotation_euler = (0, 0, R.uniform(-0.05, 0.05))
                mod = inst.modifiers.new('ink', 'SOLIDIFY'); mod.thickness = -0.008; mod.offset = 1; mod.use_flip_normals = True; mod.use_rim = False
                mod.material_offset = 0; mod.material_offset_rim = 0
    OBJ['WARE.tag'] = Q.paper_prop('WARE_tag', 'tag_cases.png', 0.9, (0.2, -0.05, 1.6), (math.pi / 2, 0, 0.0), c, r)
    return c

# ------------------------------------------------------------------ COURTROOM Kansas City
def courtroom():
    c = _coll('SET_CRT'); r = _root('CRT', c)
    room('CRT', c, r, 9, 8, 4.2, wall='#d9cbb0', floor_img='floorboards.png', wains='panel_dark.png')
    B.box('CRT_upperpanel', (9, 0.1, 2.2), (0, 3.93, 2.2), T.toon('CRT_wood', '#5e3a22', image=P.tex('panel_dark.png')), ink=0.01, coll=c, parent=r)
    B.uv_box_project(bpy.data.objects['CRT_upperpanel'])
    Q.judge_bench('CRT_bench', (0, 2.6, 0), c, r)
    Q.flag('CRT_flag', (-2.4, 3.3, 0), c, r)
    B.cyl('CRT_seal', 0.55, 0.06, (0, 3.86, 3.4), T.toon('seal', '#c9a74a'), rot=(math.pi / 2, 0, 0), ink=0.012, coll=c, parent=r)
    B.cyl('CRT_seal_in', 0.4, 0.07, (0, 3.85, 3.4), T.toon('sealblue', '#2b3b6b'), rot=(math.pi / 2, 0, 0), ink=0.0, coll=c, parent=r)
    ev = B.empty('CRT_evidence', (1.2, 0.6, 0), c, r); OBJ['CRT.evidence'] = ev
    B.box('CRT_evtable', (1.6, 0.8, 0.05), (0, 0, 0.78), T.toon('deskwood', '#4d2e1a'), ink=0.01, coll=c, parent=ev)
    B.box('CRT_evbody', (1.5, 0.7, 0.74), (0, 0, 0.38), T.toon('deskwood', '#4d2e1a'), ink=0.01, coll=c, parent=ev)
    OBJ['CRT.keg'] = Q.barrel('CRT_keg', (-0.35, 0, 0.805), 0.45, 0.16, coll=c, parent=ev, label_img='keg_label_ukiah.png')   # perkara Ukiah, bukan Vine-Glo
    for i in range(3):
        B.cyl(f'CRT_bottle{i}', 0.04, 0.3, (0.2 + i * 0.12, 0.05, 0.955), T.toon('bottle', '#2f4a2e'), ink=0.004, coll=c, parent=ev)
    Q.paper_prop('CRT_book', 'tag_service.png', 0.25, (0.45, -0.2, 0.81), (0, 0, 0.3), c, ev)   # buku servis rumah (bukti)
    dt = B.empty('CRT_deftable', (-1.6, 0.4, 0), c, r)
    B.box('CRT_dtop', (2.0, 0.8, 0.05), (0, 0, 0.78), T.toon('deskwood', '#4d2e1a'), ink=0.01, coll=c, parent=dt)
    B.box('CRT_dbody', (1.9, 0.7, 0.74), (0, 0, 0.38), T.toon('deskwood', '#4d2e1a'), ink=0.01, coll=c, parent=dt)
    for i in range(3):
        for k in range(2):
            B.box(f'CRT_gal{i}{k}', (3.4, 0.4, 0.5), ((-2.2 if k == 0 else 2.2), -1.6 - i * 0.9, 0.45), T.toon('pew', '#5e3a22'), ink=0.01, coll=c, parent=r)
            B.box(f'CRT_galb{i}{k}', (3.4, 0.08, 0.6), ((-2.2 if k == 0 else 2.2), -1.4 - i * 0.9, 0.95), T.toon('pew', '#5e3a22'), ink=0.01, coll=c, parent=r)
    return c

# ------------------------------------------------------------------ DESK: meja insert (dokumen, cek, koran, kalender)
def desk():
    c = _coll('SET_DESK'); r = _root('DESK', c)
    B.box('DESK_top', (3.0, 2.0, 0.08), (0, 0, 0.74), T.toon('deskgreen', '#3c5a46'), bevel=0.02, ink=0.0, coll=c, parent=r)
    B.box('DESK_blotter', (1.6, 1.1, 0.01), (0, 0, 0.785), T.toon('blotter', '#5b3a26'), ink=0.004, coll=c, parent=r)
    B.box('DESK_floor', (30, 30, 0.1), (0, 0, -0.05), T.toon('deskfloor', '#2a2420'), ink=0.0, coll=c, parent=r)
    B.plane('DESK_back', 30, 10, (0, 6, 4), T.toon('deskback', '#3a3028'), coll=c, parent=r)
    # lampu meja hijau
    lamp = B.empty('DESK_lamp', (1.1, 0.6, 0.78), c, r)
    B.cyl('DESK_lamp_base', 0.1, 0.03, (0, 0, 0.015), T.toon('brass', '#b8913f'), ink=0.005, coll=c, parent=lamp)
    B.cyl('DESK_lamp_pole', 0.012, 0.4, (0, 0, 0.2), T.toon('brass', '#b8913f'), ink=0.004, coll=c, parent=lamp)
    B.cyl('DESK_lamp_shade', 0.1, 0.1, (-0.08, 0, 0.42), T.toon('lampgreen', '#2f6a44'), rot=(0, math.pi / 2, 0), ink=0.006, coll=c, parent=lamp)
    L = bpy.data.lights.new('DESK_L', 'AREA'); L.energy = 40; L.size = 1.5
    lo = bpy.data.objects.new('DESK_L', L); c.objects.link(lo); lo.parent = r; lo.location = (0, -0.3, 2.2)
    slots = {}
    # tiap dokumen di slot sendiri (kamera ke slot yang dipakai)
    items = [('law', 'law_page.png', 0.45), ('check', 'check_farmboard.png', 0.6), ('news_capone', 'news_capone.png', 0.5),
             ('news_vineglo', 'news_vineglo.png', 0.5), ('news_ruling', 'news_ruling.png', 0.5), ('news_repeal', 'news_repeal.png', 0.5),
             ('telegram', 'telegram.png', 0.55), ('graph', 'graph.png', 0.62), ('map_chicago', 'map_chicago.png', 0.6),
             ('map_us', 'map_us.png', 0.8), ('ad', 'vineglo_ad.png', 0.8), ('cal', 'cal_1930_nov.png', 0.3)]
    for i, (k, img, w) in enumerate(items):
        x = -1.0 + (i % 4) * 0.66; y = -0.55 + (i // 4) * 0.55
        o = Q.paper_prop(f'DESK_{k}', img, w * 0.8, (x, y, 0.79 + 0.001 * i), (0, 0, R.uniform(-0.04, 0.04)), c, r)
        OBJ['DESK.' + k] = o
    return c

# ------------------------------------------------------------------ STREET Milwaukee 1930: apotek + billboard
def street():
    c = _coll('SET_STR'); r = _root('STR', c)
    skydome('STR', c, r, '#7fb6dd', '#dcecf4', '#cfe3ee')
    B.box('STR_ground', (120, 120, 0.2), (0, 0, -0.1), T.toon('asphalt', '#4b4b50'), ink=0.0, coll=c, parent=r)
    B.box('STR_walk', (60, 4, 0.18), (0, 4, 0.09), T.toon('sidewalk', '#b9b3a6'), ink=0.008, coll=c, parent=r)
    B.box('STR_walk2', (60, 4, 0.18), (0, -12, 0.09), T.toon('sidewalk', '#b9b3a6'), ink=0.008, coll=c, parent=r)
    for i in range(-12, 13):
        B.box(f'STR_dash{i}', (1.4, 0.15, 0.01), (i * 2.6, -4, 0.005), T.flat('dash', '#e9e2c8'), ink=0.0, coll=c, parent=r)
    # deretan gedung
    cols = ['#a9553c', '#8e4a36', '#b8763f', '#9a5f4a']
    for i, x in enumerate([-21, -14, 7.5, 14.5, 21.5]):
        Q.facade(f'STR_bld{i}', (x, 6.5, 0), 6.8, R.choice([9, 11, 13]), cols[i % 4], 3 + i % 2, c, r)
    # apotek di tengah
    ds = B.empty('STR_drug', (0, 6.0, 0), c, r)
    Q.facade('STR_drugbld', (0, 0.5, 0), 8, 10, '#7a6a5a', 3, c, ds, img='bricks_red.png')
    B.box('STR_drugfront', (7.4, 0.3, 3.3), (0, -0.05, 1.65), T.toon('shopfront', '#2f5a44'), ink=0.012, coll=c, parent=ds)
    for sx in (-1, 1):
        B.box(f'STR_shopwin{sx}', (2.6, 0.05, 2.0), (sx * 2.1, -0.22, 1.5), T.toon('shopglass', '#a9c7d4'), ink=0.008, coll=c, parent=ds)
    B.box('STR_shopdoor', (1.1, 0.05, 2.5), (0, -0.22, 1.25), T.toon('shopdoor', '#5a3a22'), ink=0.008, coll=c, parent=ds)
    Q.paper_prop('STR_drugsign', 'sign_drugs.png', 7.0, (0, -0.25, 3.7), (math.pi / 2, 0, 0), c, ds)
    OBJ['STR.soldhere'] = Q.paper_prop('STR_soldhere', 'sign_soldhere.png', 1.3, (2.1, -0.26, 1.7), (math.pi / 2, 0, 0), c, ds)
    # tenda bergaris
    for k in range(10):
        B.box(f'STR_awn{k}', (0.74, 1.6, 0.04), (-3.33 + k * 0.74, -1.0, 3.05), T.toon('awn' + str(k % 2), '#c94f3d' if k % 2 else '#f2ede0'), ink=0.004, coll=c, parent=ds, rot=(math.radians(-18), 0, 0))
    # billboard raksasa di atap gedung kanan
    bb = B.empty('STR_billboard', (9, 8.0, 13.5), c, r); OBJ['STR.billboard'] = bb
    Q.paper_prop('STR_ad', 'vineglo_ad.png', 12.0, (0, 0, 3.0), (math.pi / 2, 0, 0), c, bb, thick=0.2)
    for sx in (-5, -1.7, 1.7, 5):
        B.box(f'STR_bbleg{sx}', (0.25, 0.25, 6.0), (sx, 0.4, 0.0), T.toon('bbwood', '#5a4a3a'), ink=0.01, coll=c, parent=bb)
    B.box('STR_bbcatwalk', (12.4, 0.8, 0.12), (0, -0.4, 0.4), T.toon('bbwood', '#5a4a3a'), ink=0.01, coll=c, parent=bb)
    for x in (-10, 10):
        Q.lamppost(f'STR_lamp{x}', (x, 2.6, 0), c, r)
    OBJ['STR.car'] = Q.car('STR_car', (-6, -2.5, 0), math.pi / 2, '#2c3a4a', c, r)
    Q.car('STR_car2', (12, -6, 0), -math.pi / 2, '#5a2a24', c, r)
    OBJ['STR.truck'] = Q.truck('STR_truck', (-14, -2.8, 0), math.pi / 2, '#4a5a3a', c, r)
    return c

# ------------------------------------------------------------------ VINEYARD California
def vineyard():
    c = _coll('SET_VIN'); r = _root('VIN', c)
    skydome('VIN', c, r, '#5aa3d8', '#f3e3b8', '#e9d9a8')
    g = B.box('VIN_ground', (300, 300, 0.2), (0, 0, -0.1), T.toon('dirt', '#b58a5a'), ink=0.0, coll=c, parent=r)
    for i in range(5):  # bukit
        B.ball(f'VIN_hill{i}', 60, (-150 + i * 75, 140 + (i % 2) * 30, -38), T.toon('hill' + str(i % 2), '#8aa45c' if i % 2 else '#a7b46a'), scale=(1.4, 0.8, 0.9), seg=24, ink=0.08, coll=c, parent=r)
    for row in range(10):
        for k in range(16):
            Q.vine(f'VIN_v{row}_{k}', (-20 + k * 2.6, 2 + row * 2.4, 0), c, r)
    # tumpukan peti anggur berlebih
    cr = B.empty('VIN_crates', (6, -2, 0), c, r); OBJ['VIN.crates'] = cr
    for k in range(40):
        Q.crate(f'VIN_crate{k}', (0.6, 0.4, 0.3), ((k % 5) * 0.65 - 1.3, ((k // 5) % 2) * 0.45, (k // 10) * 0.31), False, c, cr)
        B.ball(f'VIN_cg{k}', 0.2, ((k % 5) * 0.65 - 1.3, ((k // 5) % 2) * 0.45, (k // 10) * 0.31 + 0.3), T.toon('grapes', '#4b1d4c'), scale=(1.3, 0.8, 0.35), seg=10, ink=0.006, coll=c, parent=cr)
    farm = B.empty('VIN_farm', (-18, 30, 0), c, r)
    B.box('VIN_house', (8, 6, 4), (0, 0, 2), T.toon('farmwhite', '#ece4d0'), ink=0.04, coll=c, parent=farm)
    B.poly('VIN_roof_f', [(-4.4, -3.3, 4), (4.4, -3.3, 4), (4.4, 0, 7), (-4.4, 0, 7)], T.toon('roofred', '#8a3a2c'), coll=c, parent=farm)
    return c

# ------------------------------------------------------------------ CAPITOL Washington
def capitol_set():
    c = _coll('SET_CAP'); r = _root('CAP', c)
    skydome('CAP', c, r, '#3f5e8c', '#f0b98a', '#e8a678')
    B.box('CAP_lawn', (400, 400, 0.2), (0, 0, -0.1), T.toon('lawn', '#6f8f4c'), ink=0.0, coll=c, parent=r)
    Q.capitol('CAP_bld', (0, 60, 0), c, r, 1.0)
    for i in range(-6, 7):
        if i: B.ball(f'CAP_tree{i}', 3, (i * 9, 30, 3), T.toon('tree', '#3f6a3a'), scale=(1, 1, 1.3), seg=16, ink=0.03, coll=c, parent=r)
    return c

# ------------------------------------------------------------------ CHICAGO malam
def chicago():
    c = _coll('SET_CHI'); r = _root('CHI', c)
    skydome('CHI', c, r, '#0e1430', '#3a2c4a', '#5a3a4a')
    B.box('CHI_ground', (400, 400, 0.2), (0, 0, -0.1), T.toon('wetstreet', '#1e2230'), ink=0.0, coll=c, parent=r)
    Q.skyline('CHI_sky', (0, 40, 0), 18, c, r)
    Q.lamppost('CHI_lamp', (3, 6, 0), c, r)
    Q.car('CHI_car', (-3, 4, 0), 0.2, '#14161c', c, r)
    return c

def build_all():
    sets = {}
    k = kitchen.build(); r = _root('KIT', k)
    for o in list(k.objects):
        if o.parent is None and o is not r: o.parent = r
    sets['KIT'] = k
    for code, fn in (('CEL', cellar), ('OFF', office), ('FRM', farmboard), ('RAID', raid), ('WARE', warehouse), ('CRT', courtroom),
                     ('DESK', desk), ('STR', street), ('VIN', vineyard), ('CAP', capitol_set), ('CHI', chicago)):
        sets[code] = fn()
    return sets

def W(code, x=0, y=0, z=0):
    """koordinat lokal set -> dunia"""
    o = ORIGIN[code]; return (o[0] + x, o[1] + y, o[2] + z)
