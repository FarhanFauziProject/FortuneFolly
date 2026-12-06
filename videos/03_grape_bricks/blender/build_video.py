"""Rakit seluruh video 3 di Blender lalu render.

  blender -b --factory-startup -P build_video.py -- <mode> <folder_keluar> <lebar> [step] [shot_awal shot_akhir]
  mode: sheet  -> satu still per shot (frame tengah)      -> <folder>/s###.png
        anim   -> semua frame (tiap `step` frame)          -> <folder>/f#####.png
        blend  -> hanya simpan .blend (cek)
Overlay 2D (label, angka, stempel) ditempel sesudahnya oleh post.py memakai shots.json.
"""
import bpy, sys, os, math, json, time, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ff import toon as T, cam as K, chars as C
from sets import world as WD, cast as CS
import timing

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['blend', os.path.join(HERE, 'out'), '960']
MODE, OUTDIR, WIDTH = argv[0], argv[1], int(argv[2])
STEP = int(argv[3]) if len(argv) > 3 else 1
RANGE = (int(argv[4]), int(argv[5])) if len(argv) > 5 else None
SEL = [int(x) for x in os.environ.get('FF3_SHOTS', '').split(',') if x.strip()]   # mode sheet: hanya shot ini (thumbnail)
PORTRAIT = os.environ.get('FF3_PORTRAIT') == '1'                                    # Shorts 9:16 (lebar = 1080)
FRAMES = [tuple(int(v) for v in r.split('-')) for r in os.environ.get('FF3_FRAMES', '').split(',') if r.strip()]   # anim: beberapa rentang
FPS = timing.FPS
os.makedirs(OUTDIR, exist_ok=True)
t_start = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
T.setup_render(scn, WIDTH, WIDTH * 16 // 9 if PORTRAIT else WIDTH * 9 // 16, FPS)
if PORTRAIT:
    sys.path.insert(0, os.path.join(HERE, '..', 'tools')); import shorts3
    PVI = shorts3.pv_by_index()
scn.eevee.taa_render_samples = 32 if WIDTH >= 1600 else 16
T.world_color(scn, '#b9cfe0', 0.55)
WD.build_all()
CS.build()
K.sun('sun', rot=(math.radians(55), math.radians(-15), math.radians(-160)), energy=3.2)
SHOTS, DUR = timing.resolve()
scn.frame_start = 1; scn.frame_end = SHOTS[-1]['f1']
if os.environ.get('FF3_THUMBD') == '1':   # shot khusus thumbnail D (sesudah akhir video, tidak pernah ikut render animasi)
    fz = SHOTS[-1]['f1'] + 24
    SHOTS.append(dict(at='THUMB_D', set='KIT', eye=(0.0, -0.65, 0.9), tgt=(0.03, 0.1, 0.95), lens=36, mv='still', dof=0.45,
                      act=[('show', 'THB_brick'), ('show', 'THB_glass'), ('hideo', 'hero_brick'), ('hideo', 'KIT_brick2'), ('hideo', 'KIT_jug'), ('hide', 'customer'), ('hide', 'salesman')],
                      ov=[], i=999, t0=fz / FPS, t1=(fz + 6) / FPS, f0=fz, f1=fz + 6))
ENV = json.load(open(os.path.join(HERE, '..', 'audio', 'vo_env24.json')))['env']
VOT = json.load(open(os.path.join(HERE, '..', 'audio', 'vo_timeline.json'), encoding='utf8'))
LINES = VOT['lines']
SPEAKER = {'CUSTOMER': ['customer', 'cust_str'], 'SALESMAN': ['salesman'], 'INSPECTOR': ['inspector'], 'CLERK': ['clerk'],
           'NEIGHBOR': ['neighbor'], 'FRIEND': ['friend'], 'DRUGGIST': ['druggist'], 'WILLEBRANDT': ['willebrandt', 'wb_cap'],
           'WOODCOCK': ['woodcock'], 'AGENT': ['agent'], 'PARTNER': ['partner']}

# ------------------------------------------------------------------ alat bantu keyframe
def FC(o):
    """fcurves sebuah objek (Blender 5: action berslot -> channelbag)"""
    ad = getattr(o, 'animation_data', None)
    if not ad or not ad.action: return []
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception:
        return list(getattr(ad.action, 'fcurves', []) or [])

CONST_OBJS = set()   # objek yang punya kunci CONSTANT (selain visibilitas)
def key(obj, path, frame, interp='LINEAR'):
    obj.keyframe_insert(path, frame=frame)
    if interp == 'LINEAR':
        # kunci baru biasanya halus (bezier), TETAPI Blender 5 mewarisi interpolasi kunci sebelumnya:
        # sesudah kunci CONSTANT (fill/slidefrom), kunci berikutnya ikut CONSTANT -> gerak loncat di akhir. Paksa BEZIER.
        if obj.name not in CONST_OBJS: return
        interp = 'BEZIER'
    elif interp == 'CONSTANT' and path != 'hide_render':
        CONST_OBJS.add(obj.name)
    ad = obj.animation_data
    if ad and ad.action:
        for fc in FC(obj):
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if int(kp.co[0]) == frame: kp.interpolation = interp

def vis(obj, frame, visible):
    for o in [obj] + list(obj.children_recursive):
        o.hide_render = not visible
        key(o, 'hide_render', frame, 'CONSTANT')

def obj(name):
    return bpy.data.objects.get(name)

# ------------------------------------------------------------------ kamera: objek kamera + target, keduanya di-key
cam = K.camera(lens=35)
tgt = bpy.data.objects.new('CAM_target', None); scn.collection.objects.link(tgt)
con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
cam.data.dof.use_dof = True

def move_end(eye, tg, mv):
    eye, tg = Vector(eye), Vector(tg); d = tg - eye; L = d.length
    side = Vector((-d.y, d.x, 0)).normalized() if (d.x or d.y) else Vector((1, 0, 0))
    if mv == 'push': return eye + d * 0.12, tg
    if mv == 'pull': return eye - d * 0.12, tg
    if mv == 'left': return eye + side * L * 0.08, tg + side * L * 0.08
    if mv == 'right': return eye - side * L * 0.08, tg - side * L * 0.08
    if mv == 'up': return eye + Vector((0, 0, L * 0.05)), tg + Vector((0, 0, L * 0.09))
    if mv == 'down': return eye - Vector((0, 0, L * 0.05)), tg - Vector((0, 0, L * 0.09))
    if mv == 'orbit':
        r = eye - tg; a = math.radians(10)
        r2 = Vector((r.x * math.cos(a) - r.y * math.sin(a), r.x * math.sin(a) + r.y * math.cos(a), r.z))
        return tg + r2, tg
    return eye, tg

def ease(f0, f1):
    """kunci kamera pakai BEZIER supaya gerak halus di dalam shot"""
    for o in (cam, tgt):
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in FC(o):
            if fc.data_path == 'location':
                for kp in fc.keyframe_points:
                    if f0 <= kp.co[0] <= f1: kp.interpolation = 'BEZIER'

# ------------------------------------------------------------------ status default
DEFAULT_HIDDEN = ['KIT_flav_port', 'KIT_flav_sherry', 'KIT_flav_burgundy', 'KIT_flav_muscatel', 'KIT_butter', 'KIT_price2', 'KIT_glass', 'KIT_glass2', 'serviceman_carrykeg', 'OFF_door_counsel',
                  'CEL_calendar_cal_day2.png', 'CEL_calendar_cal_day3.png',
                  # v4
                  'KIT_crock', 'KIT_crock_juice', 'KIT_dropbrick', 'KIT_spoon', 'KIT_pour', 'KIT_cal_w1', 'KIT_cal_w2', 'KIT_heatball',
                  'OFF_plate_fi', 'OFF_poster_fi', 'OFF_keg_fi', 'CEL_shelfbottles_a', 'CEL_shelfbottles_b', 'VIN_spill',
                  'VIN_coop0', 'VIN_coop1', 'VIN_coop2', 'VIN_coop3', 'VIN_coop4', 'VIN_coop5', 'VIN_coop6', 'THB_brick', 'THB_glass',
                  'VIN_fisign']   # papan FRUIT INDUSTRIES baru muncul saat merger 1929 (shot 'merged into one giant')
for n in DEFAULT_HIDDEN:
    o = obj(n)
    if o: vis(o, 1, False)
for n in ('OFF_door_text', 'RAID_stacks', 'STR_soldhere', 'CEL_calendar', 'OFF_plate_doj', 'OFF_plaque_doj', 'OFF_stack', 'OFF_flag', 'hero_brick', 'KIT_jug', 'KIT_cal'):
    o = obj(n)
    if o: vis(o, 1, True)

for nm, r in CS.CAST.items():          # semua pemeran terlihat sejak frame 1 (kunci awal)
    vis(r['root'], 1, True)
    if nm == 'capone':
        for o in r['face'].children_recursive:
            if not o.name.endswith('_nose'): o.hide_render = True; key(o, 'hide_render', 1, 'CONSTANT')
for n in ('KIT_jug', 'STR_soldhere'):
    if obj(n): vis(obj(n), 1, True)
PARTS = ('root', 'body', 'spine', 'neck', 'head', 'arm_L', 'arm_R', 'el_L', 'el_R', 'leg_L', 'leg_R', 'torso', 'mouth_o', 'mouth')
NEUTRAL = {}
for nm, r in CS.CAST.items():
    NEUTRAL[nm] = {k: (r[k].location.copy(), r[k].rotation_euler.copy(), r[k].scale.copy()) for k in PARTS if r.get(k)}
    NEUTRAL[nm]['pupils'] = [p.location.copy() for p in r['pupils']]
    NEUTRAL[nm]['brows'] = [b.location.copy() for b in r['brows']]
    NEUTRAL[nm]['whites'] = [w.scale.copy() for w in r['whites']]

def cruise(k, acc):
    k = min(1.0, max(0.0, k)); a = min(0.49, max(0.01, acc)); vmax = 1 / (1 - a)
    if k < a: return 0.5 * vmax / a * k * k
    if k > 1 - a: r_ = 1 - k; return 1 - 0.5 * vmax / a * r_ * r_
    return 0.5 * vmax * a + vmax * (k - a)

def reset_rig(nm, f):
    r = CS.CAST[nm]
    for k in PARTS:
        if not r.get(k): continue
        loc, rot, sc = NEUTRAL[nm][k]
        r[k].location = loc; r[k].rotation_euler = rot; r[k].scale = sc
        key(r[k], 'location', f); key(r[k], 'rotation_euler', f); key(r[k], 'scale', f)
    for p, l in zip(r['pupils'], NEUTRAL[nm]['pupils']):
        p.location = l; key(p, 'location', f)
    for b, l in zip(r['brows'], NEUTRAL[nm]['brows']):
        b.location = l; key(b, 'location', f)
    for w, sc in zip(r['whites'], NEUTRAL[nm]['whites']):
        w.scale = sc; key(w, 'scale', f)

def pose_keys(o, path, f, target, n=12):
    """gerak berpose dengan ancang-ancang kecil lalu sedikit lewat (overshoot) sebelum berhenti"""
    base = getattr(o, path).copy()
    tgtv = target.copy() if hasattr(target, 'copy') else target
    def setv(v): setattr(o, path, v); key(o, path, f_)
    for f_, k in ((f, 0.0), (f + n // 4, -0.12), (f + (n * 3) // 4, 1.08), (f + n, 1.0)):
        setv(base.lerp(tgtv, k) if hasattr(base, 'lerp') else Euler([b + (t - b) * k for b, t in zip(base, tgtv)]))

def life(nm, f0, f1, talk_frames, yaw=0.0):
    """lapisan hidup: napas, pindah berat badan, gerak kepala; saat bicara: condong ke depan, angguk, aksen di tekanan suara.
    yaw: putaran badan atas ke arah lawan bicara (radian)."""
    r = CS.CAST[nm]; rnd = random.Random(hash((nm, f0)) & 0xffff); ph = rnd.uniform(0, 6.28)
    tor, body, neck, spine = r['torso'], r['body'], r['neck'], r['spine']
    n_sc, n_rot, b_rot, s_rot = NEUTRAL[nm]['torso'][2], NEUTRAL[nm]['neck'][1], NEUTRAL[nm]['body'][1], NEUTRAL[nm]['spine'][1]
    lean = 0.0
    for f in range(f0, f1 + 1, 4):
        t = f / FPS; k_in = min(1.0, (f - f0) / 8.0)
        tor.scale = (n_sc[0] * (1 + 0.012 * math.sin(t * 1.8 + ph)), n_sc[1] * (1 + 0.012 * math.sin(t * 1.8 + ph)), n_sc[2] * (1 + 0.02 * math.sin(t * 1.8 + ph)))
        key(tor, 'scale', f)
        nod, acc = 0.0, 0.0
        talking = f in talk_frames
        if talking:
            v = ENV[min(len(ENV) - 1, f - 1)]; nod = 0.16 * v * math.sin(t * 6 + ph); acc = 0.06 * v
        lean += ((0.07 if talking else 0.0) - lean) * 0.35          # condong pelan ke depan saat bicara
        neck.rotation_euler = (n_rot[0] + 0.05 * math.sin(t * 0.9 + ph) + nod, n_rot[1] + 0.07 * math.sin(t * 0.7 + ph * 1.3),
                               n_rot[2] + 0.09 * math.sin(t * 0.5 + ph * 0.7) + 0.45 * yaw * k_in)
        key(neck, 'rotation_euler', f)
        sw = math.sin(t * 0.45 + ph)                                  # pindah berat badan kiri-kanan
        spine.rotation_euler = (s_rot[0] + lean + acc + 0.015 * math.sin(t * 1.8 + ph), s_rot[1] + 0.035 * sw,
                                s_rot[2] + 0.04 * math.sin(t * 0.33 + ph * 1.7) + 0.5 * yaw * k_in + 0.03 * acc * 10 * math.sin(t * 3 + ph))
        key(spine, 'rotation_euler', f)
        body.rotation_euler = (b_rot[0], b_rot[1] + 0.012 * sw, b_rot[2] + 0.03 * math.sin(t * 0.4 + ph))
        body.location.x = NEUTRAL[nm]['body'][0].x + 0.015 * sw
        key(body, 'rotation_euler', f); key(body, 'location', f)
    # kedip acak tiap 2–4 dtk
    f = f0 + rnd.randint(6, 40)
    while f + 4 < f1:
        for w, sc in zip(r['whites'], NEUTRAL[nm]['whites']):
            for df, z in ((0, sc.z), (2, sc.z * 0.08), (4, sc.z)):
                w.scale = (sc.x, sc.y, z); key(w, 'scale', f + df)
        f += rnd.randint(48, 96)
    if talk_frames:   # alis naik & gestur tangan di puncak suara
        fr = sorted(talk_frames); last = -99
        for f in fr[::3]:
            v = ENV[min(len(ENV) - 1, f - 1)]
            if v > 0.75 and f - last > 14:
                for b, l in zip(r['brows'], NEUTRAL[nm]['brows']):
                    for df, dz in ((0, 0), (3, 0.02), (9, 0)):
                        b.location = (l.x, l.y, l.z + dz); key(b, 'location', f + df)
                last = f

GEST_R = ['explain', 'open', 'fist', 'explain', 'up', 'point', 'open', 'chin']
GEST_L = ['open', 'explain', 'fist']

def gesture(nm, talk_frames):
    """tangan berakting: pindah antar-pose (jelaskan, buka tangan, kepal, tunjuk) di tekanan suara, ditahan, lalu kembali ke sikap dasar."""
    r = CS.CAST[nm]; fr = sorted(talk_frames)
    if not fr: return
    rnd = random.Random(hash((nm, fr[0])) & 0xffff)
    both = len(fr) > 16 and rnd.random() < 0.55
    peaks, last = [], -99
    for f in fr:
        v = ENV[min(len(ENV) - 1, f - 1)]
        if (v > 0.55 and f - last >= 16) or f - last >= 34: peaks.append(f); last = f
    order = GEST_R[:]; rnd.shuffle(order)
    for k, f in enumerate(peaks):
        g = order[k % len(order)]
        for sd in (['R', 'L'] if both and g in ('open', 'explain') else ['R']):
            a, e = C.hand_pose(sd, g)
            n = 8 if k else 10
            pose_keys(r['arm_' + sd], 'rotation_euler', max(1, f - n // 2), a, n)
            pose_keys(r['el_' + sd], 'rotation_euler', max(1, f - n // 2), e, n)
        if not both and rnd.random() < 0.35:   # tangan kiri sesekali ikut kecil
            a, e = C.hand_pose('L', rnd.choice(GEST_L)); pose_keys(r['arm_L'], 'rotation_euler', f, a, 10); pose_keys(r['el_L'], 'rotation_euler', f, e, 10)
    end = fr[-1] + 6
    for sd in ('L', 'R'):   # kembali ke sikap dasar
        pose_keys(r['arm_' + sd], 'rotation_euler', end, NEUTRAL[nm]['arm_' + sd][1], 12)
        pose_keys(r['el_' + sd], 'rotation_euler', end, NEUTRAL[nm]['el_' + sd][1], 12)

def set_code(nm):
    loc = CS.CAST[nm]['root'].location
    best = min(WD.ORIGIN.items(), key=lambda kv: (Vector(kv[1]) - loc).length)
    return best[0]

RIG_SET = {nm: set_code(nm) for nm in CS.CAST}
PERSIST = {}

# ------------------------------------------------------------------ rakit per shot
for s in SHOTS:
    f0, f1 = s['f0'], max(s['f0'], s['f1']); fm = (f0 + f1) // 2; code = s['set']
    o = Vector(WD.ORIGIN[code])
    e0, t0 = Vector(s['eye']) + o, Vector(s['tgt']) + o
    if s.get('face'):
        nm, d, side, dz = s['face']; r = CS.CAST[nm]['root']
        a = r.rotation_euler.z; fwd = Vector((math.sin(a), -math.cos(a), 0)); rgt = Vector((math.cos(a), math.sin(a), 0))
        head = r.location + Vector((0, 0, 1.42 * r.scale.z))
        d = 2.5 * d; t0 = head - Vector((0, 0, 0.12)); e0 = head + fwd * d + rgt * side * 1.6 + Vector((0, 0, dz + 0.02))
    lens = s['lens']
    if PORTRAIT and s['i'] in PVI:             # kamera khusus versi tegak
        pv = PVI[s['i']]
        if 'eye' in pv: e0 = Vector(pv['eye']) + o
        if 'tgt' in pv: t0 = Vector(pv['tgt']) + o
        lens = pv.get('lens', lens) * pv.get('lens_k', 1.0)
    e1, t1 = move_end(e0, t0, s['mv'])
    for f, e, t in ((f0, e0, t0), (f1, e1, t1)):
        cam.location = e; tgt.location = t; key(cam, 'location', f); key(tgt, 'location', f)
        cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
        if s['dof']:
            cam.data.dof.focus_distance = (t - e).length; cam.data.dof.aperture_fstop = 8.0 if s['dof'] < 0.5 else 4.0
        else:
            cam.data.dof.focus_distance = max(1.0, (t - e).length); cam.data.dof.aperture_fstop = 64
        cam.data.dof.keyframe_insert('focus_distance', frame=f); cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
    ease(f0, f1)
    # pose netral untuk semua pemeran di set ini
    talk_map = {}
    for ln in LINES:
        la, lb = int(ln['a'] * FPS) + 1, int(ln['b'] * FPS) + 1
        for w in SPEAKER.get(ln['who'], []):
            if ('talk', w) in [tuple(a[:2]) for a in s['act']]:
                talk_map.setdefault(w, set()).update(f for f in range(max(f0, la), min(f1, lb) + 1) if (f - f0) % 4 == 0)
    arm_acts = {a[1] for a in s['act'] if a[0] in ('arm', 'hands_up', 'shrug', 'carry', 'bend', 'phone', 'toast', 'walk')}
    listen_to = next((w for w in talk_map), None)
    for nm in CS.CAST:
        if RIG_SET[nm] == code:
            reset_rig(nm, f0)
            yaw = 0.0
            if listen_to and nm != listen_to and nm != 'capone':   # pendengar memutar badan atas & kepala ke yang bicara
                me, him = CS.CAST[nm]['root'], CS.CAST[listen_to]['root']
                if (him.location - me.location).length < 4.0:
                    d = him.location - me.location; yaw = math.atan2(d.x, -d.y) - me.rotation_euler.z
                    yaw = (yaw + math.pi) % (2 * math.pi) - math.pi; yaw = max(-0.9, min(0.9, yaw))
                    for p_, sx in zip(CS.CAST[nm]['pupils'], (-1, 1)):
                        p_.location.x = 0.085 * sx + 0.03 * max(-1, min(1, yaw)); key(p_, 'location', f0 + 2)
            life(nm, f0, f1, talk_map.get(nm, set()), yaw)
            if nm in talk_map and nm not in arm_acts: gesture(nm, talk_map[nm])
    # dialog: mulut bergerak mengikuti amplop suara
    talkers = [a[1] for a in s['act'] if a[0] == 'talk']
    for ln in LINES:
        la, lb = int(ln['a'] * FPS) + 1, int(ln['b'] * FPS) + 1
        if lb < f0 or la > f1: continue
        who = [w for w in SPEAKER.get(ln['who'], []) if w in talkers]
        for w in who:
            m = CS.CAST[w]['mouth_o']
            for f in range(max(f0, la), min(f1, lb) + 1, 2):
                v = ENV[min(len(ENV) - 1, f - 1)]
                m.scale = (1.0, 0.35, 0.05 + 0.95 * v); key(m, 'scale', f)
            m.scale = (1.0, 0.35, 0.02); key(m, 'scale', min(f1, lb) + 1 if min(f1, lb) + 1 <= f1 else f1)
    fk = lambda k: int(round(f0 + (f1 - f0) * k))       # frame pada pecahan k shot ini
    def key_c(o_, path, f):                              # kunci CONSTANT (berubah tepat di frame itu)
        key(o_, path, f, 'CONSTANT')
    for a in s['act']:
        kind, *args = a
        r = CS.CAST.get(args[0]) if args and isinstance(args[0], str) else None
        if kind == 'show' and obj(args[0]):
            vis(obj(args[0]), f0, True); vis(obj(args[0]), f1 + 1, False)
        elif kind == 'flav':
            for fl in ('port', 'sherry', 'burgundy', 'muscatel'):
                vis(obj('KIT_flav_' + fl), f0, True); vis(obj('KIT_flav_' + fl), f1 + 1, False)
        elif kind == 'hide_obj_mid' and obj(args[0]):
            vis(obj(args[0]), fm, False)
        elif kind == 'hide_obj' and obj(args[0]):
            vis(obj(args[0]), f0, False); PERSIST[args[0]] = False
        elif kind == 'hide' and r:
            vis(r['root'], f0, False); vis(r['root'], f1 + 1, True)
        elif kind == 'look' and r:
            for p, sx in zip(r['pupils'], (-1, 1)):
                p.location.x = 0.085 * sx + args[1]; p.location.z = 0.03 + args[2]; key(p, 'location', f0)
        elif kind == 'turn' and r:
            hr = r['head'].rotation_euler.copy(); hr.z = args[1]; pose_keys(r['head'], 'rotation_euler', f0, hr, 10)
        elif kind == 'smile' and r:
            r['mouth'].scale = (1.25, 1, 1.4); key(r['mouth'], 'scale', f0)
        elif kind == 'wink' and r:
            eye = obj(args[0] + '_eye1')
            if eye:
                for f, z in ((fm - 3, 1.25), (fm, 0.12), (fm + 4, 1.25)):
                    eye.scale.z = z; key(eye, 'scale', f)
        elif kind == 'shake' and r:
            for k, f in enumerate(range(f0, f1, 5)):
                r['head'].rotation_euler.z = 0.25 * (1 if k % 2 else -1); key(r['head'], 'rotation_euler', f)
        elif kind == 'arm' and r:
            sd = args[1]; a0 = r['arm_' + sd].rotation_euler.copy(); e0_ = r['el_' + sd].rotation_euler.copy()
            C.pose_arm(r, sd, math.radians(args[2]), 0.1); at, et = r['arm_' + sd].rotation_euler.copy(), r['el_' + sd].rotation_euler.copy()
            r['arm_' + sd].rotation_euler = a0; r['el_' + sd].rotation_euler = e0_
            pose_keys(r['arm_' + sd], 'rotation_euler', f0 + 2, at); pose_keys(r['el_' + sd], 'rotation_euler', f0 + 2, et)
        elif kind == 'hands_up' and r:
            for sd in ('L', 'R'):
                a0 = r['arm_' + sd].rotation_euler.copy(); e0_ = r['el_' + sd].rotation_euler.copy()
                C.pose_arm(r, sd, math.radians(165), 0.3, elbow=0.35); at, et = r['arm_' + sd].rotation_euler.copy(), r['el_' + sd].rotation_euler.copy()
                r['arm_' + sd].rotation_euler = a0; r['el_' + sd].rotation_euler = e0_
                pose_keys(r['arm_' + sd], 'rotation_euler', f0, at, 8); pose_keys(r['el_' + sd], 'rotation_euler', f0, et, 8)
        elif kind == 'shrug' and r:
            for sd in ('L', 'R'):
                a0 = r['arm_' + sd].rotation_euler.copy(); e0_ = r['el_' + sd].rotation_euler.copy()
                C.pose_arm(r, sd, math.radians(20), 0.5, elbow=1.4); at, et = r['arm_' + sd].rotation_euler.copy(), r['el_' + sd].rotation_euler.copy()
                r['arm_' + sd].rotation_euler = a0; r['el_' + sd].rotation_euler = e0_
                pose_keys(r['arm_' + sd], 'rotation_euler', f0 + 3, at); pose_keys(r['el_' + sd], 'rotation_euler', f0 + 3, et)
            nb = r['neck'].rotation_euler.copy(); nb.y += 0.15; pose_keys(r['neck'], 'rotation_euler', f0 + 3, nb)
        elif kind in ('carry',) and r:
            for sd in ('L', 'R'):
                C.pose_arm(r, sd, math.radians(70), -0.05, elbow=1.5); key(r['arm_' + sd], 'rotation_euler', f0); key(r['el_' + sd], 'rotation_euler', f0)
            vis(obj('serviceman_carrykeg'), f0, True); vis(obj('serviceman_carrykeg'), f1 + 1, False)
        elif kind == 'bend' and r:
            for k, f in enumerate(range(f0, f1 + 1, 4)):      # membungkuk (menimpa goyang badan di frame yang sama)
                r['spine'].rotation_euler.x = 0.45 * min(1.0, k / 2.0); key(r['spine'], 'rotation_euler', f)
            for sd in ('L', 'R'):
                a0 = r['arm_' + sd].rotation_euler.copy(); e0_ = r['el_' + sd].rotation_euler.copy()
                C.pose_arm(r, sd, math.radians(55), 0.05, elbow=0.7); at, et = r['arm_' + sd].rotation_euler.copy(), r['el_' + sd].rotation_euler.copy()
                r['arm_' + sd].rotation_euler = a0; r['el_' + sd].rotation_euler = e0_
                pose_keys(r['arm_' + sd], 'rotation_euler', f0 + 2, at); pose_keys(r['el_' + sd], 'rotation_euler', f0 + 2, et)
        elif kind == 'phone' and r:
            r['arm_R'].rotation_euler = (math.radians(-35), math.radians(-25), 0); key(r['arm_R'], 'rotation_euler', f0)
            r['el_R'].rotation_euler = (math.radians(-140), 0, 0); key(r['el_R'], 'rotation_euler', f0)
        elif kind == 'toast' and r:
            a0 = r['arm_R'].rotation_euler.copy(); e0_ = r['el_R'].rotation_euler.copy()
            C.pose_arm(r, 'R', math.radians(75), 0.1, elbow=1.2); at, et = r['arm_R'].rotation_euler.copy(), r['el_R'].rotation_euler.copy()
            r['arm_R'].rotation_euler = a0; r['el_R'].rotation_euler = e0_
            pose_keys(r['arm_R'], 'rotation_euler', f0 + 3, at); pose_keys(r['el_R'], 'rotation_euler', f0 + 3, et)
        elif kind == 'place' and r:                      # ('place', nama, (x, y), arah): posisi khusus selama shot ini saja
            (x_, y_), yaw_ = args[1], args[2]
            r['root'].location = Vector(WD.W(RIG_SET[args[0]], x_, y_, 0)); r['root'].rotation_euler.z = yaw_
            for f_ in (f0, f1):
                key(r['root'], 'location', f_); key(r['root'], 'rotation_euler', f_)
        elif kind == 'walk' and r:
            (x0, y0), (x1, y1) = args[1], args[2]
            p0 = Vector(WD.W(RIG_SET[args[0]], x0, y0, 0)); p1 = Vector(WD.W(RIG_SET[args[0]], x1, y1, 0))
            ang = math.atan2(p1.x - p0.x, -(p1.y - p0.y))
            r['root'].rotation_euler.z = ang
            key(r['root'], 'rotation_euler', f0)
            for f in range(f0, f1 + 1):   # sama dengan motion.walk() di sprites/: percepat-jelajah-perlambat (kaki tidak meluncur)
                r['root'].location = p0.lerp(p1, cruise((f - f0) / max(1, f1 - f0), 0.22)); key(r['root'], 'location', f)
            for k, f in enumerate(range(f0, f1 + 1, 3)):   # langkah: kaki & lengan berayun berlawanan, badan naik-turun
                ph = (f - f0) / 9.0 * math.pi; sw = 0.38 * math.sin(ph)
                r['body'].location.z = 0.03 * abs(math.sin(ph)); key(r['body'], 'location', f)
                for sd, sg in (('L', 1), ('R', -1)):
                    if r.get('leg_' + sd): r['leg_' + sd].rotation_euler.x = sw * sg; key(r['leg_' + sd], 'rotation_euler', f)
                    if not any(a[0] == 'carry' for a in s['act']):
                        r['arm_' + sd].rotation_euler.x = -sw * sg * 0.8; key(r['arm_' + sd], 'rotation_euler', f)
        elif kind == 'grow' and obj(args[0]):
            st = obj(args[0]); st.scale.z = 0.15; key(st, 'scale', f0); st.scale.z = 1.0; key(st, 'scale', f1); st.scale.z = 1.0; key(st, 'scale', f1 + 1)
        elif kind == 'swap':
            vis(obj('OFF_door_text'), fm if s['mv'] == 'pull' else f0, False); vis(obj('OFF_door_counsel'), fm if s['mv'] == 'pull' else f0, True)
        elif kind == 'door' and obj(args[0] + '_hinge'):
            h = obj(args[0] + '_hinge'); h.rotation_euler.z = 0; key(h, 'rotation_euler', f0 + 2)
            h.rotation_euler.z = math.radians(args[1]); key(h, 'rotation_euler', f0 + 7)
        elif kind == 'empty' and obj(args[0]):
            vis(obj(args[0]), f0, False)
        elif kind == 'gavel' and obj(args[0]):
            g = obj(args[0])
            for f, ang in ((f0, 0.0), (fm - 4, -0.9), (fm, 0.25), (fm + 3, 0.0)):
                g.rotation_euler.x = ang; key(g, 'rotation_euler', f)
        elif kind == 'wobble' and obj(args[0]):
            g = obj(args[0])
            for k, f in enumerate(range(f0, f1, 4)):
                g.rotation_euler.y = 0.12 * (1 if k % 2 else -1); key(g, 'rotation_euler', f)
            g.rotation_euler.y = 0; key(g, 'rotation_euler', f1)
        # ---------------- v4: proses yang bercerita, match cut, progres, cahaya
        elif kind == 'fill' and obj(args[0]):            # ('fill', gelas, k0, k1): wine naik dari dasar gelas
            k0, k1 = (args[1], args[2]) if len(args) > 2 else (0.15, 0.85)
            for w in [c for c in obj(args[0]).children if 'wine' in c.name]:
                if 'z0' not in w: w['z0'] = w.location.z; w['h0'] = w.dimensions.z / max(1e-6, w.scale.z)
                z0, h0 = w['z0'], w['h0']
                def setw(sc_, f_, cst=False):
                    w.scale.z = sc_; w.location.z = z0 - h0 / 2 + h0 * sc_ / 2
                    (key_c if cst else key)(w, 'scale', f_); (key_c if cst else key)(w, 'location', f_)
                setw(1.0, max(1, f0 - 1), True); setw(0.04, f0, True); setw(0.04, fk(k0)); setw(1.0, fk(k1))
        elif kind == 'drop' and obj(args[0]):            # ('drop', objek, turun_m, k0, k1): jatuh lalu hilang (masuk tempayan)
            o_ = obj(args[0]); z_hi = o_.location.z; depth, k0, k1 = args[1], args[2], args[3]
            for f_, dz in ((f0, 0.0), (fk(k0), 0.0), (fk(k0 + (k1 - k0) * 0.65), depth * 0.45), (fk(k1), depth)):
                o_.location.z = z_hi - dz; key(o_, 'location', f_)
            o_.location.z = z_hi
            vis(o_, f0, True); vis(o_, fk(k1) + 1, False)
        elif kind == 'tilt' and obj(args[0]):            # ('tilt', objek, sumbu, derajat, k0, k1)
            o_ = obj(args[0]); ax, deg, k0, k1 = args[1], args[2], args[3], args[4]
            r0 = o_.rotation_euler.copy(); key(o_, 'rotation_euler', fk(k0))
            r1 = r0.copy(); r1[ax] += math.radians(deg); o_.rotation_euler = r1; key(o_, 'rotation_euler', fk(k1))
            o_.rotation_euler = r0
        elif kind == 'hideo' and obj(args[0]):           # ('hideo', objek): disembunyikan selama shot ini saja
            vis(obj(args[0]), f0, False); vis(obj(args[0]), f1 + 1, True)
        elif kind == 'hidek' and obj(args[0]):           # ('hidek', objek, k): hilang di pecahan k
            vis(obj(args[0]), fk(args[1]), False)
        elif kind == 'showk' and obj(args[0]):           # ('showk', objek, k): muncul di pecahan k (menetap)
            vis(obj(args[0]), fk(args[1]), True)
        elif kind == 'flip':                             # ('flip', [lembar1, lembar2, ...]): halaman kalender berganti
            names = args[0]; n_ = len(names)
            for j, nm_ in enumerate(names):
                o_ = obj(nm_)
                if not o_: continue
                vis(o_, f0 + (f1 - f0) * j // n_, True)
                if j < n_ - 1: vis(o_, f0 + (f1 - f0) * (j + 1) // n_, False)
        elif kind == 'slidefrom' and obj(args[0]):       # ('slidefrom', objek, (dx,dy,dz), k0, k1): meluncur ke tempatnya
            o_ = obj(args[0]); off = Vector(args[1]); k0, k1 = args[2], args[3]; base = o_.location.copy()
            key_c(o_, 'location', max(1, f0 - 1))
            o_.location = base + off; key_c(o_, 'location', f0); key(o_, 'location', fk(k0))
            o_.location = base; key(o_, 'location', fk(k1))
        elif kind == 'swapgroup':                        # ('swapgroup', [sembunyikan], [tampilkan]): berganti tepat di potongan
            for nm_ in args[0]:
                if obj(nm_): vis(obj(nm_), f0, False)
            for nm_ in args[1]:
                if obj(nm_): vis(obj(nm_), f0, True)
        elif kind == 'rack':                             # ('rack', fokus_awal_m, fokus_akhir_m): pindah fokus
            for f_, d_ in ((f0, args[0]), (fk(0.35), args[0]), (fk(0.75), args[1]), (f1, args[1])):
                cam.data.dof.focus_distance = d_; cam.data.dof.aperture_fstop = 2.8
                cam.data.dof.keyframe_insert('focus_distance', frame=f_); cam.data.dof.keyframe_insert('aperture_fstop', frame=f_)
        elif kind == 'sweep' and obj(args[0]):           # ('sweep', lampu, yaw0, yaw1, energi): sorot lampu mobil lewat
            L_ = obj(args[0]); rr = L_.rotation_euler.copy()
            for f_, yaw, e in ((max(1, f0 - 1), args[1], 0.0), (f0, args[1], 0.0), (fk(0.12), args[1], args[3]), (fk(0.78), args[2], args[3]), (fk(0.92), args[2], 0.0)):
                L_.rotation_euler = (rr.x, rr.y, math.radians(yaw)); key(L_, 'rotation_euler', f_)
                L_.data.energy = e; L_.data.keyframe_insert('energy', frame=f_)
        elif kind == 'flicker' and obj(args[0]):         # ('flicker', lampu): lampu jalan tersendat lalu padam
            L_ = obj(args[0]); e0_ = L_.data.get('e0', L_.data.energy); L_.data['e0'] = e0_
            for f_, e in ((max(1, f0 - 1), e0_), (f0, e0_), (fk(0.42), e0_), (fk(0.47), e0_ * 0.12), (fk(0.52), e0_), (fk(0.6), e0_ * 0.08),
                          (fk(0.64), e0_ * 0.7), (fk(0.7), 0.0), (f1, 0.0), (f1 + 1, e0_)):
                L_.data.energy = e; L_.data.keyframe_insert('energy', frame=f_)
            for fc in FC(L_.data):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
            gl = obj('CHI_lamp_globe')                         # bola lampu ikut padam-nyala (material emisi tidak terpengaruh energi lampu)
            if gl:
                for f_, e in ((max(1, f0 - 1), e0_), (fk(0.47), 0.0), (fk(0.52), e0_), (fk(0.6), 0.0), (fk(0.64), e0_), (fk(0.7), 0.0), (f1 + 1, e0_)):
                    vis(gl, f_, e > 0.3 * e0_)
        elif kind == 'tex':
            base = obj(args[0]); alt = {img: obj(args[0] + '_' + img) for img in ('cal_day2.png', 'cal_day3.png')}
            want = args[1]
            vis(base, f0, want == 'cal_day1.png')
            for img, ob in alt.items():
                if ob: vis(ob, f0, want == img)

# ------------------------------------------------------------------ kartu karakter 2D (gaya Pepsi/Heatball)
import cards as CD
CD.build(CS.CAST, RIG_SET, cam)
for s in SHOTS:                                    # v4: cahaya kunci & bayangan kontak kartu per shot
    o_ = Vector(WD.ORIGIN[s['set']]); e_, t_ = Vector(s['eye']) + o_, Vector(s['tgt']) + o_
    if s.get('face'):
        nm_ = s['face'][0]; t_ = CS.CAST[nm_]['root'].location + Vector((0, 0, 1.3)); a_ = CS.CAST[nm_]['root'].rotation_euler.z
        e_ = t_ + Vector((math.sin(a_), -math.cos(a_), 0)) * 2.5
    CD.light_shot(s['set'], s['f0'], e_, t_, RIG_SET, CS.CAST, WD.ORIGIN[s['set']])
CD.light_constant()
# v4: overlay 'links' (bukti -> INTENT): posisi layar tiap barang bukti dari kamera shot itu (shot harus 'still')
from bpy_extras.object_utils import world_to_camera_view
for s in SHOTS:
    if not any(o_[0] == 'links' for o_ in s['ov']): continue
    scn.frame_set(s['f0'] + 1)
    new = []
    for o_ in s['ov']:
        if o_[0] == 'links':
            pts = []
            for nm_, dz in o_[2]:
                ob = obj(nm_)
                if ob:
                    v_ = world_to_camera_view(scn, cam, ob.matrix_world.translation + Vector((0, 0, dz)))
                    pts.append([round(v_.x, 4), round(1 - v_.y, 4)])
            new.append(['links', o_[1], pts])
        else:
            new.append(list(o_))
    s['ov'] = new
scn.frame_set(1)
_EMA = {}
def talk_info(nm, s, f):
    """mulut ikut amplop VO bila karakter ini sedang bicara di shot ini"""
    if ('talk', nm) not in [tuple(a[:2]) for a in s['act']]: return None
    for n_, ln in enumerate(LINES):
        if nm in SPEAKER.get(ln['who'], []) and int(ln['a'] * FPS) + 1 <= f <= int(ln['b'] * FPS) + 1:
            v = ENV[min(len(ENV) - 1, f - 1)]; prev = sum(ENV[max(0, f - 7):max(1, f - 1)]) / max(1, len(ENV[max(0, f - 7):max(1, f - 1)]))
            return {'speaking': True, 'talk': round(min(1.0, v * 1.15), 3), 'emph': round(max(0.0, min(1.0, (v - prev) * 3)), 3), 'line': n_}
    return {'speaking': False, 'talk': 0}

def frames_for(s):
    if MODE.endswith('sheet'):
        lo, hi = RANGE or (0, len(SHOTS) - 1)
        if SEL: return [(s['f0'] + s['f1']) // 2] if s['i'] in SEL else []
        return [(s['f0'] + s['f1']) // 2] if lo <= s['i'] <= hi else []
    if FRAMES: return [f for f in range(s['f0'], s['f1'] + 1) if any(a <= f <= b for a, b in FRAMES)]
    f_lo, f_hi = RANGE if RANGE else (1, SHOTS[-1]['f1'])
    return [f for f in range(max(s['f0'], f_lo), min(s['f1'], f_hi) + 1) if (f - f_lo) % STEP == 0]

if MODE.startswith('prep'):
    # kepadatan piksel kartu: tegak = sisi panjang 1920 memakai sensor 36 mm, sama dengan 1080 x (36/20.25) di mode lebar
    n = CD.export_jobs(os.path.join(OUTDIR, 'jobs.json'), SHOTS, CS.CAST, RIG_SET, frames_for, talk_info, WIDTH if PORTRAIT else WIDTH * 9 // 16, lambda c: WD.ORIGIN[c])
    print(f'JOBS {n} grup frame')
elif os.environ.get('FF3_SPRITES'):
    CD.load_index(os.environ['FF3_SPRITES'])

# render lebih ringan: hanya set yang sedang dipakai shot ini yang ikut dirender (set lain tidak dievaluasi sama sekali)
if not MODE.startswith('prep') and os.environ.get('FF3_SETVIS', '1') != '0':
    SETC = {}
    for code in {x['set'] for x in SHOTS}:
        SETC[code] = bpy.data.collections.get('SET_kitchen' if code == 'KIT' else 'SET_' + code)
    FRAME_SET = {}
    for x in SHOTS:
        for f in range(x['f0'], x['f1'] + 1): FRAME_SET[f] = x['set']
    def _vis_sets(scene, *args):
        cur = FRAME_SET.get(scene.frame_current)
        if not cur: return
        for code, c in SETC.items():
            if c is not None and c.hide_render != (code != cur): c.hide_render = (code != cur)
    bpy.context.scene.render.use_lock_interface = True
    bpy.app.handlers.frame_change_pre.append(_vis_sets)

# overlay & batas shot untuk post.py
meta = [{k: s[k] for k in ('i', 'at', 'set', 'f0', 'f1', 't0', 't1', 'ov')} for s in SHOTS]
json.dump({'fps': FPS, 'frames': scn.frame_end, 'shots': meta}, open(os.path.join(OUTDIR, 'shots.json'), 'w'), indent=1, ensure_ascii=False)
print(f'RAKIT selesai {time.time() - t_start:.1f} dtk, {len(SHOTS)} shot, {scn.frame_end} frame, {len(bpy.data.objects)} objek')

# ------------------------------------------------------------------ render
if MODE == 'blend':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR, 'video3.blend'))
elif MODE == 'sheet':
    lo, hi = RANGE or (0, len(SHOTS) - 1)
    for s in ([x for x in SHOTS if x['i'] in SEL] if SEL else SHOTS[lo:hi + 1]):
        f = (s['f0'] + s['f1']) // 2
        scn.frame_set(f); scn.render.filepath = os.path.join(OUTDIR, f"s{s['i']:03d}.png")
        t = time.time(); bpy.ops.render.render(write_still=True); print(f"STILL {s['i']} f{f} {time.time() - t:.1f} dtk", flush=True)
elif MODE == 'anim':
    scn.render.filepath = os.path.join(OUTDIR, 'f#####')
    for f_lo, f_hi in (FRAMES or [RANGE if RANGE else (scn.frame_start, scn.frame_end)]):
        scn.frame_start, scn.frame_end, scn.frame_step = f_lo, f_hi, STEP
        bpy.ops.render.render(animation=True)
print('SELESAI total', round(time.time() - t_start, 1), 'dtk')
