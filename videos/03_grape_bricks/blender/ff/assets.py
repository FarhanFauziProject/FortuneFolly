"""Impor aset 3D luar (Poly Haven glTF, Sketchfab GLB) lalu ubah ke gaya Fortune Folly:
warna dasar diambil dari tekstur/warna asli, dipakai di material toon 3 tingkat + garis tinta.

  root = A.load('polyhaven/wine_barrel_01', size=0.9, loc=(...))    # tinggi 0.9 m
  root = A.load('car_chevy_1928.glb', length=4.2)                    # panjang 4.2 m
Objek diimpor sekali (prototipe tersembunyi), panggilan berikutnya membuat salinan tertaut.
"""
import bpy, os
from mathutils import Vector
from . import toon as T

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'assets3d')
_proto = {}

def _path(name):
    p = os.path.join(ROOT, name)
    if os.path.isdir(p):
        for f in os.listdir(p):
            if f.endswith(('.gltf', '.glb')): return os.path.join(p, f)
        for d, _, fs in os.walk(p):
            for f in fs:
                if f.endswith(('.gltf', '.glb')): return os.path.join(d, f)
    if os.path.exists(p): return p
    if os.path.exists(p + '.glb'): return p + '.glb'
    raise FileNotFoundError(name)

def _toonify(mat, flat_light=False):
    """ganti node material jadi toon, pakai tekstur base color asli kalau ada"""
    if mat is None or mat.get('ff_toon'): return mat
    img, col = None, (0.7, 0.7, 0.7, 1)
    if mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                bc = n.inputs['Base Color']; col = tuple(bc.default_value)
                for l in bc.links:
                    src = l.from_node
                    while src and src.type != 'TEX_IMAGE' and src.inputs:
                        nxt = [x for i in src.inputs for x in i.links]
                        src = nxt[0].from_node if nxt else None
                    if src is not None and src.type == 'TEX_IMAGE': img = src.image
    nt = mat.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if img is not None:
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
        # sedikit dipudarkan & disaturasi supaya cocok dengan palet kartun
        hsv = nt.nodes.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = 1.15; hsv.inputs['Value'].default_value = 1.05
        nt.links.new(tex.outputs['Color'], hsv.inputs['Color'])
        base = hsv.outputs['Color']
    else:
        rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = col; base = rgb.outputs[0]
    shade = T._ramp_toon(nt, base)
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(shade, em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    mat['ff_toon'] = True
    return mat

def _import(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=_path(name))
    new = [o for o in bpy.data.objects if o not in before]
    coll = bpy.data.collections.new('ASSET_' + os.path.basename(name)); bpy.context.scene.collection.children.link(coll)
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o)
        if o.type == 'MESH':
            for s in o.material_slots: _toonify(s.material)
            o.data.materials.append(T.ink_material())
    bpy.context.view_layer.layer_collection.children[coll.name].exclude = True   # sumber disembunyikan, instance tetap tampil
    # ukuran asli (bounding box dunia)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == 'MESH' for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    _proto[name] = (coll, mn, mx)
    return _proto[name]

def load(name, loc=(0, 0, 0), rot=(0, 0, 0), size=None, length=None, scale=None, coll=None, parent=None, ink=None):
    """salinan aset sebagai instance koleksi, diskalakan ke tinggi `size` atau panjang terpanjang `length`; alas di z=0"""
    pc, mn, mx = _proto.get(name) or _import(name)
    dims = mx - mn
    s = scale or (size / max(dims.z, 1e-6) if size else (length / max(dims.x, dims.y, 1e-6) if length else 1.0))
    e = bpy.data.objects.new('A_' + os.path.basename(name), None)
    e.instance_type = 'COLLECTION'; e.instance_collection = pc
    (coll or bpy.context.scene.collection).objects.link(e)
    # geser supaya titik tengah bawah ada di asal
    pc.instance_offset = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    e.location = loc; e.rotation_euler = rot; e.scale = (s, s, s)
    if parent: e.parent = parent
    # garis tinta tebalnya ikut skala: atur per prototipe sekali
    if not pc.get('ff_ink'):
        w = (ink or 0.01) / max(s, 1e-6)
        for o in pc.objects:
            if o.type == 'MESH':
                idx = len(o.data.materials) - 1
                m = o.modifiers.new('ink', 'SOLIDIFY'); m.thickness = -w; m.offset = 1; m.use_flip_normals = True
                m.use_rim = False; m.material_offset = idx; m.material_offset_rim = idx
        pc['ff_ink'] = True
    return e
