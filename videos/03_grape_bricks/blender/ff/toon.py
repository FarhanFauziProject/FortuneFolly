"""Gaya Fortune Folly di Blender: toon 3 tingkat (Shader to RGB, EEVEE) + garis luar hitam (inverted hull).

Semua warna diberi dalam hex sRGB. Render pakai view transform 'Standard' supaya warna datar tidak pudar.
"""
import bpy, os

_cache = {}

def hex2lin(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), a)

def _ramp_toon(nt, base, shade=0.62, deep=0.42, rim=1.08):
    """diffuse -> shader to RGB -> ramp 3 tingkat dikali warna dasar"""
    diff = nt.nodes.new('ShaderNodeBsdfDiffuse'); diff.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    nt.links.new(diff.outputs[0], s2r.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = (deep, deep, deep, 1)
    el[1].position = 0.18; el[1].color = (shade, shade, shade, 1)
    e3 = el.new(0.45); e3.color = (1, 1, 1, 1)
    e4 = el.new(0.92); e4.color = (rim, rim, rim, 1)
    nt.links.new(s2r.outputs['Color'], ramp.inputs['Fac'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    nt.links.new(ramp.outputs['Color'], mul.inputs[6])
    if isinstance(base, str):
        mul.inputs[7].default_value = hex2lin(base)
    else:  # socket (texture)
        nt.links.new(base, mul.inputs[7])
    return mul.outputs[2]

def toon(name, color, image=None, emission=0.0, alpha_clip=False):
    """Material toon. color = hex; image = path png (dipakai sebagai warna dasar)."""
    key = (name, color, image, emission)
    if key in _cache: return _cache[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    base = color
    tex = None
    if image:
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(image, check_existing=True)
        tex.interpolation = 'Cubic'
        base = tex.outputs['Color']
    col = _ramp_toon(nt, base)
    if emission:
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
        nt.links.new(col, em.inputs['Color']); shader = em.outputs[0]
    else:
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
        nt.links.new(col, em.inputs['Color']); shader = em.outputs[0]
    if tex is not None and alpha_clip:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(tex.outputs['Alpha'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(shader, mx.inputs[2])
        shader = mx.outputs[0]
        m.surface_render_method = 'DITHERED'
    nt.links.new(shader, out.inputs['Surface'])
    m.diffuse_color = hex2lin(color) if isinstance(color, str) else (1, 1, 1, 1)
    _cache[key] = m
    return m

def flat(name, color):
    """Warna rata tanpa bayangan (layar, teks, mata)."""
    key = ('flat', name, color)
    if key in _cache: return _cache[key]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = hex2lin(color); nt.links.new(em.outputs[0], out.inputs['Surface'])
    _cache[key] = m
    return m

def ink_material():
    """kulit luar terbalik: sisi dekat kamera (backfacing) transparan, sisi jauh hitam -> tampak hanya di tepi"""
    if 'INK' in bpy.data.materials: return bpy.data.materials['INK']
    m = bpy.data.materials.new('INK'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    ink = nt.nodes.new('ShaderNodeEmission'); ink.inputs['Color'].default_value = hex2lin('#141414')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mx.inputs[0])
    nt.links.new(ink.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = False
    m.surface_render_method = 'DITHERED'
    return m

def outline(obj, width=0.012):
    """tambahkan kulit hitam terbalik (solidify, flip normal)."""
    if obj.type not in ('MESH', 'CURVE', 'FONT'): return obj
    ink = ink_material()
    if ink.name not in [s.name for s in obj.data.materials if s]:
        obj.data.materials.append(ink)
    idx = [i for i, s in enumerate(obj.data.materials) if s and s.name == 'INK'][0]
    mod = obj.modifiers.new('ink', 'SOLIDIFY')
    mod.thickness = -abs(width); mod.offset = 1.0
    mod.use_flip_normals = True; mod.use_rim = False
    mod.material_offset = idx; mod.material_offset_rim = idx
    mod.use_quality_normals = True
    return obj

def setup_render(scene, w=1920, h=1080, fps=30):
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.fps = fps
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.render.film_transparent = False
    ee = scene.eevee
    for attr, val in (('taa_render_samples', 48), ('use_shadows', True), ('use_raytracing', False), ('shadow_ray_count', 2), ('shadow_step_count', 8), ('use_shadow_jitter_viewport', False)):
        if hasattr(ee, attr): setattr(ee, attr, val)
    scene.render.image_settings.file_format = 'PNG'

def world_color(scene, hexcol='#bfd8e6', strength=1.0):
    w = scene.world or bpy.data.worlds.new('W'); scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = hex2lin(hexcol); bg.inputs['Strength'].default_value = strength

def sky_material(name, top, bottom, horizon=None):
    """gradien langit datar untuk kubah (bola terbalik) — bawah→atas"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    el = ramp.color_ramp.elements
    el[0].position = 0.5; el[0].color = hex2lin(bottom)
    el[1].position = 1.0; el[1].color = hex2lin(top)
    if horizon:
        e = el.new(0.53); e.color = hex2lin(horizon)
    nt.links.new(ramp.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m
