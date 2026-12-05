"""Pembuat bentuk dasar: kotak bevel, silinder, bola, teks, plus garis luar otomatis."""
import bpy, bmesh, math
from mathutils import Vector
from . import toon

def _link(obj, coll=None, parent=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    if parent: obj.parent = parent
    return obj

def empty(name, loc=(0, 0, 0), coll=None, parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc
    return _link(e, coll, parent)

def _finish(obj, mat, ink, smooth, coll, parent):
    if mat is not None:
        obj.data.materials.append(mat if not isinstance(mat, str) else toon.toon(mat, mat))
    if smooth:
        for p in obj.data.polygons: p.use_smooth = True
    _link(obj, coll, parent)
    if ink: toon.outline(obj, ink)
    return obj

def box(name, size, loc=(0, 0, 0), mat=None, bevel=0.0, ink=0.01, coll=None, parent=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect='EDGES')
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    return _finish(o, mat, ink, bevel > 0, coll, parent)

def cyl(name, r, h, loc=(0, 0, 0), mat=None, seg=32, r2=None, ink=0.01, coll=None, parent=None, rot=(0, 0, 0), cap=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    o = _finish(o, mat, ink, False, coll, parent)
    for p in o.data.polygons:  # smooth sides, flat caps
        p.use_smooth = abs(p.normal.z) < 0.5
    return o

def ball(name, r, loc=(0, 0, 0), mat=None, scale=(1, 1, 1), seg=32, ink=0.01, coll=None, parent=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); o.location = loc; o.scale = scale; o.rotation_euler = rot
    return _finish(o, mat, ink, True, coll, parent)

def plane(name, w, h, loc=(0, 0, 0), mat=None, rot=(math.pi / 2, 0, 0), ink=0.0, coll=None, parent=None):
    """bidang tegak menghadap -Y (ke kamera default) dengan UV penuh."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new();
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    return _finish(o, mat, ink, False, coll, parent)

def tube(name, pts, r, mat=None, ink=0.0, coll=None, parent=None, res=12):
    """kurva bertebal (mulut, alis, pipa, tali)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True; cu.resolution_u = res
    sp = cu.splines.new('POLY' if len(pts) == 2 else 'NURBS'); sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts): p.co = (*c, 1)
    if sp.type == 'NURBS': sp.use_endpoint_u = True; sp.order_u = min(4, len(pts))
    o = bpy.data.objects.new(name, cu)
    if mat is not None: cu.materials.append(mat if not isinstance(mat, str) else toon.toon(mat, mat))
    _link(o, coll, parent)
    return o

def text(name, s, size, loc=(0, 0, 0), mat=None, font=None, align='CENTER', extrude=0.0, coll=None, parent=None, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new(name, cu); o.location = loc; o.rotation_euler = rot
    if mat is not None: cu.materials.append(mat)
    _link(o, coll, parent)
    return o

def assign_by_normal(obj, mats):
    """mats: dict arah->material, arah in '+x -x +y -y +z -z'; sisa memakai material slot 0."""
    me = obj.data
    order = list(mats.items())
    for _, m in order:
        if m.name not in [s.name for s in me.materials if s]: me.materials.append(m)
    names = [s.name if s else '' for s in me.materials]
    axes = {'+x': (0, 1), '-x': (0, -1), '+y': (1, 1), '-y': (1, -1), '+z': (2, 1), '-z': (2, -1)}
    for p in me.polygons:
        for d, m in order:
            a, sgn = axes[d]
            if p.normal[a] * sgn > 0.7: p.material_index = names.index(m.name)

def uv_box_project(obj):
    """UV per sisi kotak: tiap sisi 0..1 (untuk label)."""
    me = obj.data
    uv = me.uv_layers.new() if not me.uv_layers else me.uv_layers[0]
    co = [v.co for v in me.vertices]
    mn = [min(c[i] for c in co) for i in range(3)]; mx = [max(c[i] for c in co) for i in range(3)]
    span = [max(1e-6, mx[i] - mn[i]) for i in range(3)]
    for p in me.polygons:
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        u_ax, v_ax = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[a]
        flip = (a == 0 and n[0] < 0) or (a == 1 and n[1] > 0)
        for li in p.loop_indices:
            c = co[me.loops[li].vertex_index]
            u = (c[u_ax] - mn[u_ax]) / span[u_ax]; v = (c[v_ax] - mn[v_ax]) / span[v_ax]
            uv.data[li].uv = (1 - u if flip else u, v)

def poly(name, pts, mat=None, loc=(0, 0, 0), ink=0.0, coll=None, parent=None):
    """poligon datar dari titik (x, y, z) — mis. kerah kemeja berbentuk V"""
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [list(range(len(pts)))])
    o = bpy.data.objects.new(name, me); o.location = loc
    return _finish(o, mat, ink, False, coll, parent)
