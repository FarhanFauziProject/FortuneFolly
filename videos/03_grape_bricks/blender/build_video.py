"""Rakit seluruh video 3 di Blender lalu render.

  blender -b --factory-startup -P build_video.py -- <mode> <folder_keluar> <lebar> [step] [shot_awal shot_akhir]
  mode: sheet  -> satu still per shot (frame tengah)      -> <folder>/s###.png
        anim   -> semua frame (tiap `step` frame)          -> <folder>/f#####.png
        blend  -> hanya simpan .blend (cek)
Overlay 2D (label, angka, stempel) ditempel sesudahnya oleh post.py memakai shots.json.
"""
import bpy, sys, os, math, json, time
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ff import toon as T, cam as K, chars as C
from sets import world as WD, cast as CS
import timing

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['blend', os.path.join(HERE, 'out'), '960']
MODE, OUTDIR, WIDTH = argv[0], argv[1], int(argv[2])
STEP = int(argv[3]) if len(argv) > 3 else 1
RANGE = (int(argv[4]), int(argv[5])) if len(argv) > 5 else None
FPS = timing.FPS
os.makedirs(OUTDIR, exist_ok=True)
t_start = time.time()

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
T.setup_render(scn, WIDTH, WIDTH * 9 // 16, FPS)
scn.eevee.taa_render_samples = 32 if WIDTH >= 1600 else 16
T.world_color(scn, '#b9cfe0', 0.55)
WD.build_all()
CS.build()
K.sun('sun', rot=(math.radians(55), math.radians(-15), math.radians(-160)), energy=3.2)
SHOTS, DUR = timing.resolve()
scn.frame_start = 1; scn.frame_end = SHOTS[-1]['f1']
ENV = json.load(open(os.path.join(HERE, '..', 'audio', 'vo_env24.json')))['env']
VOT = json.load(open(os.path.join(HERE, '..', 'audio', 'vo_timeline.json'), encoding='utf8'))
LINES = VOT['lines']
SPEAKER = {'CUSTOMER': ['customer', 'cust_str'], 'SALESMAN': ['salesman'], 'INSPECTOR': ['inspector'], 'CLERK': ['clerk'],
           'NEIGHBOR': ['neighbor'], 'FRIEND': ['friend'], 'DRUGGIST': ['druggist'], 'WILLEBRANDT': ['willebrandt', 'wb_cap'],
           'WOODCOCK': ['woodcock'], 'AGENT': ['agent'], 'PARTNER': ['partner']}

# ------------------------------------------------------------------ alat bantu keyframe
def key(obj, path, frame, interp='LINEAR'):
    obj.keyframe_insert(path, frame=frame)
    ad = obj.animation_data
    if ad and ad.action:
        for fc in getattr(ad.action, 'fcurves', []) or []:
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
        for fc in getattr(ad.action, 'fcurves', []) or []:
            if fc.data_path == 'location':
                for kp in fc.keyframe_points:
                    if f0 <= kp.co[0] <= f1: kp.interpolation = 'BEZIER'

# ------------------------------------------------------------------ status default
DEFAULT_HIDDEN = ['KIT_flav_port', 'KIT_flav_sherry', 'KIT_flav_burgundy', 'KIT_flav_muscatel', 'KIT_butter', 'KIT_price2', 'KIT_glass', 'KIT_glass2', 'serviceman_carrykeg', 'OFF_door_counsel',
                  'CEL_calendar_cal_day2.png', 'CEL_calendar_cal_day3.png']
for n in DEFAULT_HIDDEN:
    o = obj(n)
    if o: vis(o, 1, False)
for n in ('OFF_door_text', 'RAID_stacks', 'STR_soldhere', 'CEL_calendar'):
    o = obj(n)
    if o: vis(o, 1, True)

for nm, r in CS.CAST.items():          # semua pemeran terlihat sejak frame 1 (kunci awal)
    vis(r['root'], 1, True)
    if nm == 'capone':
        for o in r['face'].children_recursive:
            if not o.name.endswith('_nose'): o.hide_render = True; key(o, 'hide_render', 1, 'CONSTANT')
for n in ('KIT_jug', 'STR_soldhere'):
    if obj(n): vis(obj(n), 1, True)
NEUTRAL = {}
for nm, r in CS.CAST.items():
    NEUTRAL[nm] = {k: (r[k].location.copy(), r[k].rotation_euler.copy(), r[k].scale.copy()) for k in ('root', 'body', 'head', 'arm_L', 'arm_R', 'mouth_o', 'mouth')}
    NEUTRAL[nm]['pupils'] = [p.location.copy() for p in r['pupils']]

def reset_rig(nm, f):
    r = CS.CAST[nm]
    for k in ('root', 'body', 'head', 'arm_L', 'arm_R', 'mouth_o', 'mouth'):
        loc, rot, sc = NEUTRAL[nm][k]
        r[k].location = loc; r[k].rotation_euler = rot; r[k].scale = sc
        key(r[k], 'location', f); key(r[k], 'rotation_euler', f); key(r[k], 'scale', f)
    for p, l in zip(r['pupils'], NEUTRAL[nm]['pupils']):
        p.location = l; key(p, 'location', f)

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
        head = r.location + Vector((0, 0, 1.62 * r.scale.z))
        t0 = head.copy(); e0 = head + fwd * d + rgt * side + Vector((0, 0, dz))
    e1, t1 = move_end(e0, t0, s['mv'])
    for f, e, t in ((f0, e0, t0), (f1, e1, t1)):
        cam.location = e; tgt.location = t; key(cam, 'location', f); key(tgt, 'location', f)
        cam.data.lens = s['lens']; cam.data.keyframe_insert('lens', frame=f)
        if s['dof']:
            cam.data.dof.focus_distance = (t - e).length; cam.data.dof.aperture_fstop = 8.0 if s['dof'] < 0.5 else 4.0
        else:
            cam.data.dof.focus_distance = max(1.0, (t - e).length); cam.data.dof.aperture_fstop = 64
        cam.data.dof.keyframe_insert('focus_distance', frame=f); cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
    ease(f0, f1)
    # pose netral untuk semua pemeran di set ini
    for nm in CS.CAST:
        if RIG_SET[nm] == code: reset_rig(nm, f0)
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
    for a in s['act']:
        kind, *args = a
        r = CS.CAST.get(args[0]) if args else None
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
            r['head'].rotation_euler.z = args[1]; key(r['head'], 'rotation_euler', f0 + 3)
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
            C.pose_arm(r, args[1], math.radians(args[2]), 0.1); key(r['arm_' + args[1]], 'rotation_euler', f0 + 4)
        elif kind == 'hands_up' and r:
            for sd in ('L', 'R'):
                C.pose_arm(r, sd, math.radians(170), 0.25); key(r['arm_' + sd], 'rotation_euler', min(f1, f0 + 5))
        elif kind == 'shrug' and r:
            for sd in ('L', 'R'):
                C.pose_arm(r, sd, math.radians(35), 0.6); key(r['arm_' + sd], 'rotation_euler', min(f1, f0 + 5))
        elif kind in ('carry',) and r:
            for sd in ('L', 'R'):
                C.pose_arm(r, sd, math.radians(80), -0.05); key(r['arm_' + sd], 'rotation_euler', f0)
            vis(obj('serviceman_carrykeg'), f0, True); vis(obj('serviceman_carrykeg'), f1 + 1, False)
        elif kind == 'bend' and r:
            r['body'].rotation_euler.x = 0.35; key(r['body'], 'rotation_euler', f0)
            for sd in ('L', 'R'):
                C.pose_arm(r, sd, math.radians(60), 0.0); key(r['arm_' + sd], 'rotation_euler', f0)
        elif kind == 'phone' and r:
            r['arm_R'].rotation_euler = (math.radians(-150), math.radians(-30), 0); key(r['arm_R'], 'rotation_euler', f0)
        elif kind == 'toast' and r:
            C.pose_arm(r, 'R', math.radians(110), 0.1); key(r['arm_R'], 'rotation_euler', min(f1, f0 + 6))
        elif kind == 'walk' and r:
            (x0, y0), (x1, y1) = args[1], args[2]
            p0 = Vector(WD.W(RIG_SET[args[0]], x0, y0, 0)); p1 = Vector(WD.W(RIG_SET[args[0]], x1, y1, 0))
            ang = math.atan2(p1.x - p0.x, -(p1.y - p0.y))
            r['root'].rotation_euler.z = ang
            r['root'].location = p0; key(r['root'], 'location', f0); key(r['root'], 'rotation_euler', f0)
            r['root'].location = p1; key(r['root'], 'location', f1)
            for k, f in enumerate(range(f0, f1, 4)):
                r['body'].location.z = 0.025 * (k % 2); key(r['body'], 'location', f)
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
        elif kind == 'tex':
            base = obj(args[0]); alt = {img: obj(args[0] + '_' + img) for img in ('cal_day2.png', 'cal_day3.png')}
            want = args[1]
            vis(base, f0, want == 'cal_day1.png')
            for img, ob in alt.items():
                if ob: vis(ob, f0, want == img)

# overlay & batas shot untuk post.py
meta = [{k: s[k] for k in ('i', 'at', 'set', 'f0', 'f1', 't0', 't1', 'ov')} for s in SHOTS]
json.dump({'fps': FPS, 'frames': scn.frame_end, 'shots': meta}, open(os.path.join(OUTDIR, 'shots.json'), 'w'), indent=1, ensure_ascii=False)
print(f'RAKIT selesai {time.time() - t_start:.1f} dtk, {len(SHOTS)} shot, {scn.frame_end} frame, {len(bpy.data.objects)} objek')

# ------------------------------------------------------------------ render
if MODE == 'blend':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTDIR, 'video3.blend'))
elif MODE == 'sheet':
    lo, hi = RANGE or (0, len(SHOTS) - 1)
    for s in SHOTS[lo:hi + 1]:
        f = (s['f0'] + s['f1']) // 2
        scn.frame_set(f); scn.render.filepath = os.path.join(OUTDIR, f"s{s['i']:03d}.png")
        t = time.time(); bpy.ops.render.render(write_still=True); print(f"STILL {s['i']} f{f} {time.time() - t:.1f} dtk", flush=True)
elif MODE == 'anim':
    f_lo, f_hi = (RANGE if RANGE else (scn.frame_start, scn.frame_end))
    scn.frame_start, scn.frame_end, scn.frame_step = f_lo, f_hi, STEP
    scn.render.filepath = os.path.join(OUTDIR, 'f#####')
    bpy.ops.render.render(animation=True)
print('SELESAI total', round(time.time() - t_start, 1), 'dtk')
