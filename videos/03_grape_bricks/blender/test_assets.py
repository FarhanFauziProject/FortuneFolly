import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from ff import toon as T, cam as K, build as B, assets as A
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene; T.setup_render(scn, 960, 540); T.world_color(scn, '#cfdbe4', 0.7)
B.box('floor', (20, 20, 0.1), (0, 0, -0.05), T.toon('fl', '#d9cdb4'), ink=0.0)
items = [('polyhaven/wine_barrel_01', 0.9), ('polyhaven/CashRegister_01', 0.6), ('polyhaven/vintage_grandfather_clock_01', 2.0),
         ('polyhaven/street_lamp_01', 3.2), ('polyhaven/hand_truck', 1.2), ('polyhaven/wine_bottles_01', 0.35),
         ('polyhaven/vintage_cabinet_01', 1.6), ('polyhaven/fire_hydrant', 0.8)]
for i, (n, h) in enumerate(items):
    A.load(n, (-4.2 + i * 1.2, 0, 0), (0, 0, 0), size=h)
K.sun('sun', rot=(math.radians(55), math.radians(-15), math.radians(-160)), energy=3.2)
cam = K.camera(lens=30); K.aim(cam, (0, -7.5, 2.0), (0, 0, 1.0))
scn.render.filepath = os.path.join(HERE, 'out', 'assets_toon.png'); bpy.ops.render.render(write_still=True)
