"""Uji gaya: dapur 1927 + bata Vino Sano + pelanggan. Hasil: blender/out/look_*.png

  blender -b --factory-startup -P videos/03_grape_bricks/blender/test_look.py -- [lebar]
"""
import bpy, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for m in [k for k in sys.modules if k == 'ff' or k.startswith('ff.') or k.startswith('sets')]: del sys.modules[m]
from ff import toon as T, build as B, props as P, chars as C, cam as K
from sets import kitchen

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
WIDTH = int(argv[0]) if argv else 1920
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
T.setup_render(scn, WIDTH, WIDTH * 9 // 16)
prefs = bpy.context.preferences
try:
    print('GPU:', [d.name for d in bpy.context.preferences.system.gpu_backend and []])
except Exception: pass
T.world_color(scn, '#b9cfe0', 0.55)
kitchen.build()
K.sun('sun', rot=(math.radians(55), math.radians(-15), math.radians(-160)), energy=3.2)

# properti di meja (permukaan taplak z = 0.772)
TOP = 0.772
br = P.brick('hero_brick', 'port', (0.05, 0.2, TOP), rot=(0, 0, math.radians(-12)))
P.brick('brick2', 'sherry', (-0.32, 0.42, TOP), rot=(0, 0, math.radians(20)))
P.jug('jug', (0.38, 0.45, TOP))
P.sugar_bowl('sugar', (-0.2, 0.15, TOP))

guy = C.make('customer', hair='short', hair_col='#5a3b26', suit='#6d5a45', shirt='#f4f1e8', tie='#2f4f7c', pants='#4a4038', loc=(0.15, 1.0, 0))
guy['head'].rotation_euler = (math.radians(-14), 0, math.radians(8))
C.look(guy, -0.01, -0.018)
C.pose_arm(guy, 'R', math.radians(40), 0.05)

cam = K.camera(lens=32)
shots = {
    'wide': ((-1.6, -2.4, 1.55), (0.1, 0.6, 1.0), None),
    'brick': ((0.0, -0.22, 0.86), (0.05, 0.2, 0.81), 'VINO SANO GRAPE BRICK  ·  $2'),
    'guy': ((0.6, -0.6, 1.35), (0.1, 0.9, 1.45), 'THE CUSTOMER'),
}
for nm, (eye, tgt, cap) in shots.items():
    K.aim(cam, eye, tgt)
    cam.data.lens = 50 if nm == 'brick' else (40 if nm == 'guy' else 28)
    K.focus(cam, None, 4.0, dist=0.36) if nm == 'brick' else K.focus(cam, None)
    capobj = None
    scn.render.filepath = os.path.join(OUT, f'look_{nm}.png')
    t0 = time.time(); bpy.ops.render.render(write_still=True)
    print(f'WAKTU_RENDER {nm} {time.time() - t0:.1f} dtk')
    if capobj:
        for c in list(capobj.children_recursive) + [capobj]: bpy.data.objects.remove(c, do_unlink=True)
import time
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'look.blend'))
print('SELESAI')
