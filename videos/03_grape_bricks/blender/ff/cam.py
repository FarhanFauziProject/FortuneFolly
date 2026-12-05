"""Kamera, cahaya, dan label kuning Fortune Folly (teks Anton hitam di kotak kuning bergaris hitam)."""
import bpy, math, os
from mathutils import Vector
from . import build as B, toon as T

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'assets', 'fonts')
ANTON = os.path.abspath(os.path.join(FONTS, 'Anton-Regular.ttf'))

def camera(name='CAM', lens=35):
    c = bpy.data.cameras.new(name); c.lens = lens; c.clip_start = 0.02; c.clip_end = 700
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o

def aim(cam, eye, target, roll=0.0):
    cam.location = Vector(eye)
    d = Vector(target) - Vector(eye)
    q = d.to_track_quat('-Z', 'Y'); cam.rotation_euler = q.to_euler()
    cam.rotation_euler.rotate_axis('Z', roll)

def sun(name, rot=(0.9, 0.2, -0.6), energy=3.0, color=(1, 0.96, 0.9), angle=0.01):
    L = bpy.data.lights.new(name, 'SUN'); L.energy = energy; L.color = color; L.angle = angle
    o = bpy.data.objects.new(name, L); o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o)
    return o

def caption(cam, s, pos=(0.0, -0.36), size=0.075, dist=1.0, color='#f6d33c', text_col='#141414', name=None):
    """label kuning di ruang kamera. pos = (x, y) relatif tinggi layar (-0.5..0.5 vertikal)."""
    name = name or 'CAP_' + s[:12]
    lens = cam.data.lens; sensor = cam.data.sensor_width
    scn = bpy.context.scene; aspect = scn.render.resolution_x / scn.render.resolution_y
    half_w = dist * sensor / (2 * lens)          # setengah lebar bidang pandang pada jarak dist
    half_h = half_w / aspect
    g = B.empty(name, (pos[0] * 2 * half_h, pos[1] * 2 * half_h, -dist), None, cam)
    t = B.text(name + '_t', s, size * 2 * half_h, (0, 0, 0.002), T.flat('captxt', text_col), font=ANTON, parent=g, rot=(0, 0, 0))
    bpy.context.view_layer.update()
    # ukuran kotak dari jumlah huruf (Anton sempit ~0.48 em per huruf)
    tw = max(1, len(s)) * size * 2 * half_h * 0.47 + size * 2 * half_h * 0.7
    th = size * 2 * half_h * 1.45
    B.plane(name + '_bg', tw, th, (0, 0, 0), T.flat('capbg', color), rot=(0, 0, 0), parent=g)
    B.plane(name + '_border', tw + th * 0.14, th * 1.14, (0, 0, -0.002), T.flat('capborder', '#141414'), rot=(0, 0, 0), parent=g)
    g.rotation_euler = (0, 0, math.radians(-1.5))
    return g

def focus(cam, target_obj=None, fstop=2.8, dist=None):
    cam.data.dof.use_dof = target_obj is not None or dist is not None
    if target_obj is not None: cam.data.dof.focus_object = target_obj
    if dist is not None: cam.data.dof.focus_distance = dist
    cam.data.dof.aperture_fstop = fstop
