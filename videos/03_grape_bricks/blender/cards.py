"""Kartu karakter 2D di dunia Blender (gaya Pepsi/Heatball).

Rig 3D di sets/cast.py tetap dipakai sebagai kerangka posisi (berdiri di mana, menghadap ke mana, berjalan),
tapi tidak dirender. Yang dirender: satu bidang tegak per karakter yang selalu menghadap kamera, bertekstur
gambar kartun dari sprites/ (digambar rig v2 di Chrome). Alurnya:
  1. build_video.py mode 'prep' -> jobs.json (posisi, kamera, dialog, aksi per frame yang perlu)
  2. sprites/make_sprites.py      -> PNG per karakter + index.json
  3. build_video.py mode render   -> handler mengganti gambar kartu tiap frame
"""
import bpy, math, json, os, bisect
from mathutils import Vector
from ff import toon as T

CM = 1.85                       # sama dengan main.js Pepsi: kartu 0.9*CM x 1.3*CM meter, kaki di z = 0
UNIT = 0.00185                  # meter per unit desain
# warna cahaya tiap set untuk kartu (kartu emisi, jadi suhu warna & terang ruangan diberikan di sini supaya karakter
# terasa berada di ruangan itu, bukan stiker): dapur hangat, gudang bawah tanah kuning redup, Chicago malam biru, dst.
TINT = {'KIT': (1.0, 0.95, 0.88), 'CEL': (0.93, 0.82, 0.66), 'WARE': (0.94, 0.94, 0.92), 'CAP': (1.0, 0.97, 0.93),
        'STR': (1.0, 0.98, 0.95), 'NYC': (0.95, 0.96, 1.0), 'CHI': (0.50, 0.55, 0.74), 'CRT': (1.0, 0.9, 0.78),
        'RAID': (0.96, 0.93, 0.86), 'OFF': (1.0, 0.93, 0.84), 'FRM': (0.95, 0.95, 0.93), 'VIN': (1.0, 0.96, 0.86)}
CARDS = {}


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


def _card_mesh():
    me = bpy.data.meshes.get('ff_card')
    if me: return me
    w, h, z0 = CM * 0.9, CM * 1.3, CM * 0.63 - CM * 0.65
    me = bpy.data.meshes.new('ff_card')
    me.from_pydata([(-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z0 + h), (-w / 2, 0, z0 + h)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new();
    for i, co in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = co
    return me


def _material(nm, img, tint):
    m = bpy.data.materials.new('card_' + nm); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Linear'
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    mul.inputs[7].default_value = (*tint, 1.0)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    # cahaya kunci set (v4): sisi kartu yang menghadap lampu utama lebih terang, sisi lain lebih gelap; diatur per shot
    # (keyside -1..1 = arah lampu di layar, keyg = kekuatan, keyb = redup bila lampu di belakang karakter)
    uv = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'], sep.inputs[0])
    def val(name, v):
        n = nt.nodes.new('ShaderNodeValue'); n.name = n.label = name; n.outputs[0].default_value = v; return n
    ks, kg, kb = val('keyside', 0.0), val('keyg', 0.0), val('keyb', 1.0)
    def math_(op, a_, b_, c_=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a_, b_, c_)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: nt.links.new(x, n.inputs[i])
        return n.outputs[0]
    g1 = math_('MULTIPLY_ADD', sep.outputs['X'], 2.0, -1.0)                  # -1 kiri .. +1 kanan
    g2 = math_('MULTIPLY', math_('MULTIPLY', g1, ks.outputs[0]), kg.outputs[0])
    lf = math_('MAXIMUM', math_('MULTIPLY', math_('ADD', g2, 1.0), kb.outputs[0]), 0.45)
    sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'
    nt.links.new(mul.outputs[2], sc.inputs[0]); nt.links.new(lf, sc.inputs['Scale'])
    nt.links.new(tex.outputs['Color'], mul.inputs[6]); nt.links.new(sc.outputs[0], em.inputs['Color']); nt.links.new(tex.outputs['Alpha'], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    for attr, v in (('surface_render_method', 'DITHERED'), ('blend_method', 'CLIP'), ('use_backface_culling', False)):
        if hasattr(m, attr):
            try: setattr(m, attr, v)
            except Exception: pass
    return m


def _blob_material():
    m = bpy.data.materials.get('card_blob')
    if m: return m
    m = bpy.data.materials.new('card_blob'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.0, 2.0, 1.0)
    rp = nt.nodes.new('ShaderNodeMapRange'); rp.name = 'blobdark'; rp.inputs['From Min'].default_value = 0.0; rp.inputs['From Max'].default_value = 0.9; rp.inputs['To Max'].default_value = 0.42
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.03, 0.02, 0.03, 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs[0], gr.inputs['Vector']); nt.links.new(gr.outputs['Fac'], rp.inputs['Value'])
    nt.links.new(rp.outputs[0], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    for attr, v in (('surface_render_method', 'DITHERED'), ('blend_method', 'BLEND')):
        if hasattr(m, attr):
            try: setattr(m, attr, v)
            except Exception: pass
    return m


def build(cast, rig_set, cam):
    """satu kartu + bayangan kontak per karakter; rig 3D disembunyikan dari render"""
    me = _card_mesh(); coll = bpy.context.scene.collection
    blank = bpy.data.images.new('card_blank', 4, 4, alpha=True); blank.pixels[:] = [0.0] * 64
    for nm, r in cast.items():
        root = r['root']
        # sembunyikan semua geometri rig (kunci hide_render lama dibuang)
        for o in root.children_recursive:
            if o.type in ('MESH', 'CURVE', 'SURFACE', 'META', 'FONT'):
                if o.animation_data and o.animation_data.action:
                    for fc in FC(o):
                        if fc.data_path == 'hide_render':
                            for kp in fc.keyframe_points: kp.co[1] = 1.0
                o.hide_render = True; o.hide_viewport = True
        img = bpy.data.images.new('cardimg_' + nm, 4, 4, alpha=True); img.pixels[:] = [0.0] * 64
        card = bpy.data.objects.new('card_' + nm, me.copy()); coll.objects.link(card)
        card.data.materials.append(_material(nm, img, TINT.get(rig_set[nm], (1.0, 1.0, 1.0))))
        c = card.constraints.new('COPY_LOCATION'); c.target = root
        c = card.constraints.new('COPY_SCALE'); c.target = root
        c = card.constraints.new('LOCKED_TRACK'); c.target = cam; c.track_axis = 'TRACK_NEGATIVE_Y'; c.lock_axis = 'LOCK_Z'
        for attr in ('visible_shadow',):
            if hasattr(card, attr): setattr(card, attr, False)
        blob = bpy.data.objects.new('cardblob_' + nm, bpy.data.meshes.new('blob_' + nm)); coll.objects.link(blob)
        blob.data.from_pydata([(-0.45, -0.28, 0.012), (0.45, -0.28, 0.012), (0.45, 0.28, 0.012), (-0.45, 0.28, 0.012)], [], [(0, 1, 2, 3)])
        blob.data.materials.append(_blob_material())
        c = blob.constraints.new('COPY_LOCATION'); c.target = root
        c = blob.constraints.new('COPY_SCALE'); c.target = root
        if hasattr(blob, 'visible_shadow'): blob.visible_shadow = False
        # tampil/sembunyi ikut kunci hide_render root (aksi 'hide'/'show')
        ad = root.animation_data
        if ad and ad.action:
            for fc in FC(root):
                if fc.data_path != 'hide_render': continue
                for kp in fc.keyframe_points:
                    for o in (card, blob):
                        o.hide_render = bool(kp.co[1] > 0.5); o.keyframe_insert('hide_render', frame=int(kp.co[0]))
        CARDS[nm] = {'card': card, 'img': img, 'blob': blob}


# ------------------------------------------------------------------ data untuk sprites/
def _ev(o, path, idx, f, default):
    ad = o.animation_data
    if ad and ad.action:
        for fc in FC(o):
            if fc.data_path == path and fc.array_index == idx: return fc.evaluate(f)
    return default


def export_jobs(path, shots, cast, rig_set, frames_for_shot, talk_info, res_y, set_origin):
    """jobs.json: per frame yang dirender, posisi kamera + semua karakter di set itu (koordinat three.js)"""
    cam = bpy.context.scene.camera
    tgt = bpy.data.objects.get('CAM_target')
    groups = []
    for s in shots:
        code = s['set']; T_ = max(1, s['f1'] - s['f0']) / 24.0
        names = [nm for nm in cast if rig_set[nm] == code]
        if not names: continue
        acts_by = {}
        for a in s['act']:
            if len(a) > 1 and isinstance(a[1], str): acts_by.setdefault(a[1], []).append(list(a))
        for f in frames_for_shot(s):
            ce = Vector([_ev(cam, 'location', i, f, cam.location[i]) for i in range(3)])
            ct = Vector([_ev(tgt, 'location', i, f, tgt.location[i]) for i in range(3)])
            lens = _ev(cam.data, 'lens', 0, f, cam.data.lens)
            view = (ct - ce).normalized(); hfov = 2 * math.atan(18.0 / lens)
            actors = []
            for nm in names:
                root = cast[nm]['root']
                p = Vector([_ev(root, 'location', i, f, root.location[i]) for i in range(3)])
                hidden = _ev(root, 'hide_render', 0, f, 0.0) > 0.5
                if hidden: continue
                head = p + Vector((0, 0, 1.3 * root.scale.z)); d = head - ce
                if d.length < 0.05 or d.normalized().dot(view) < math.cos(min(1.5, hfov / 2 + 0.55)): continue
                yaw = _ev(root, 'rotation_euler', 2, f, root.rotation_euler.z)
                px_m = res_y / (max(0.2, d.length) * (36.0 / lens) * 0.5625)
                k = min(3.0, max(0.5, round(px_m * UNIT * 1.15 * 4) / 4))
                A = {'n': nm, 'x': round(p.x, 4), 'z': round(-p.y, 4), 'yaw': round(math.degrees(yaw), 2), 't': round((f - s['f0']) / 24.0, 3), 'T': round(T_, 3),
                     'acts': acts_by.get(nm, []), 'k': k}
                ti = talk_info(nm, s, f)
                if ti: A.update(ti)
                for a in acts_by.get(nm, []):
                    if a[0] == 'walk':
                        (x0, y0), (x1, y1) = a[2], a[3]; o = set_origin(code)
                        A['walk'] = {'t0': 0.0, 't1': T_, 'P0': [o[0] + x0, -(o[1] + y0)], 'P1': [o[0] + x1, -(o[1] + y1)]}
                actors.append(A)
            if actors: groups.append({'f': f, 'shot': s['i'], 'cam': [round(ce.x, 4), round(-ce.y, 4)], 'actors': actors})
    json.dump({'groups': groups}, open(path, 'w'))
    return len(groups)


# ------------------------------------------------------------------ ganti gambar kartu tiap frame
_INDEX = {}; _DIR = ''; _CUR = {}


def load_index(sprite_dir):
    global _INDEX, _DIR
    _DIR = sprite_dir; idx = json.load(open(os.path.join(sprite_dir, 'index.json')))
    _INDEX = {}
    for nm, d in idx.items():
        L = sorted((int(f), fn) for f, fn in d.items()); _INDEX[nm] = ([a for a, _ in L], [b for _, b in L])
    bpy.context.scene.render.use_lock_interface = True
    if on_frame not in bpy.app.handlers.frame_change_pre: bpy.app.handlers.frame_change_pre.append(on_frame)


def on_frame(scene, *args):
    f = scene.frame_current
    for nm, c in CARDS.items():
        lst = _INDEX.get(nm)
        if not lst: continue
        i = bisect.bisect_right(lst[0], f) - 1      # frame terdekat <= f (render dengan step / karakter tak terlihat)
        if i < 0: continue
        fn = lst[1][i]
        if _CUR.get(nm) == fn: continue
        _CUR[nm] = fn; img = c['img']
        img.filepath = os.path.join(_DIR, fn); img.source = 'FILE'; img.reload()


# ------------------------------------------------------------------ v4: cahaya kunci & bayangan kontak per shot
KEY = {'KIT': ((-1.6, 1.6, 2.2), 0.34), 'CEL': ((0.0, 0.5, 2.4), 0.42), 'OFF': ((2.4, 0.6, 2.0), 0.32), 'FRM': ((0.0, 2.4, 2.0), 0.22),
       'RAID': ((2.6, 0.0, 2.5), 0.3), 'WARE': ((0.0, 0.0, 4.2), 0.2), 'CRT': ((-4.2, 1.0, 3.6), 0.36), 'CHI': ((3.0, 6.0, 3.7), 0.7)}
SUN = (-0.14, 0.82, 0.55)                     # arah ke matahari global (build_video: K.sun)
BLOB = {'VIN': 0.55, 'STR': 0.5, 'CAP': 0.5, 'NYC': 0.5, 'CHI': 0.3, 'CEL': 0.36}


def light_shot(code, f0, eye, tgt, rig_set, cast, origin):
    """kunci nilai cahaya kartu untuk satu shot (CONSTANT: berganti tepat di potongan)"""
    v = Vector((tgt.x - eye.x, tgt.y - eye.y, 0))
    if v.length < 1e-6: return
    v.normalize(); right = Vector((v.y, -v.x, 0))
    key_, g = KEY.get(code, (None, 0.22))
    for nm, c in CARDS.items():
        if rig_set.get(nm) != code: continue
        p = cast[nm]['root'].location + Vector((0, 0, 1.3))
        L = (Vector(origin) + Vector(key_) - p) if key_ else Vector(SUN)
        L.normalize()
        side = max(-1.0, min(1.0, L.dot(right) / max(0.35, Vector((L.x, L.y, 0)).length)))
        back = max(0.0, L.dot(v))                    # lampu di belakang karakter (searah pandang kamera) -> depan lebih gelap
        nt = c['card'].data.materials[0].node_tree
        for nm_, val_ in (('keyside', side), ('keyg', g), ('keyb', 1.0 - 0.14 * back)):
            n = nt.nodes.get(nm_); n.outputs[0].default_value = val_; n.outputs[0].keyframe_insert('default_value', frame=f0)
    bm = bpy.data.materials.get('card_blob')
    if bm:
        rp = bm.node_tree.nodes.get('blobdark'); rp.inputs['To Max'].default_value = BLOB.get(code, 0.42)
        rp.inputs['To Max'].keyframe_insert('default_value', frame=f0)


def light_constant():
    for m in [c['card'].data.materials[0] for c in CARDS.values()] + [bpy.data.materials.get('card_blob')]:
        if not m: continue
        ad = m.node_tree.animation_data
        if not (ad and ad.action): continue
        for fc in FC(m.node_tree):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
