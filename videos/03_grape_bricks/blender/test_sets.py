"""Render satu still per set (cek cepat). blender -b --factory-startup -P test_sets.py -- 480"""
import bpy, sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ff import toon as T, cam as K
from sets import world as WD
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
WIDTH = int(argv[0]) if argv else 480
OUT = os.path.join(HERE, 'out', 'sets'); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; T.setup_render(scn, WIDTH, WIDTH * 9 // 16); scn.eevee.taa_render_samples = 16
T.world_color(scn, '#b9cfe0', 0.55)
t0 = time.time(); WD.build_all(); print('BUILD', round(time.time() - t0, 1), 'dtk', len(bpy.data.objects), 'objek')
K.sun('sun', rot=(math.radians(55), math.radians(-15), math.radians(-160)), energy=3.2)
cam = K.camera(lens=28)
views = {'KIT': ((-1.6, -2.4, 1.55), (0.1, 0.6, 1.0)), 'CEL': ((1.6, -1.9, 1.5), (-0.3, 1.5, 0.8)), 'OFF': ((1.8, -2.0, 1.6), (-0.2, 1.2, 1.1)),
         'FRM': ((0, -2.4, 1.7), (0, 1.0, 1.0)), 'RAID': ((1.8, -2.2, 1.7), (-0.2, 1.5, 0.8)), 'WARE': ((0, -3.5, 1.7), (0, 2, 1.8)),
         'CRT': ((2.5, -3.5, 1.7), (0, 2.6, 1.4)), 'DESK': ((0, -1.1, 2.0), (0, 0.0, 0.78)), 'STR': ((4, -14, 2.5), (2, 6, 6)),
         'VIN': ((0, -12, 2.2), (0, 10, 1.0)), 'CAP': ((0, -40, 4), (0, 60, 14)), 'CHI': ((0, -10, 2), (0, 40, 12))}
for code, (eye, tgt) in views.items():
    K.aim(cam, WD.W(code, *eye), WD.W(code, *tgt))
    scn.render.filepath = os.path.join(OUT, f'{code}.png'); t0 = time.time()
    bpy.ops.render.render(write_still=True); print('RENDER', code, round(time.time() - t0, 1))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'out', 'world.blend'))
