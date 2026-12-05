"""SET: dapur rumah Amerika 1927 (acuan: iklan Congoleum 1927, Kitchen Kook 1928).
Lantai linoleum kotak biru, dinding atas krem, panel kayu hijau, jendela bertirai gingham, kompor besi, meja bertaplak.
Kamera default melihat ke +Y; dinding belakang di y=+2, dinding kiri x=-2.25.
"""
import bpy, math
from ff import build as B, toon as T, props as P

def build(coll_name='SET_kitchen'):
    coll = bpy.data.collections.new(coll_name); bpy.context.scene.collection.children.link(coll)
    W, D, H = 4.5, 4.0, 2.8
    floor = B.plane('kit_floor', W, D, (0, 0, 0), T.toon('linoleum', '#e9e4d2', image=P.tex('linoleum.png')), rot=(0, 0, 0), coll=coll)
    uv = floor.data.uv_layers[0]
    for l in uv.data: l.uv = (l.uv[0] * 4.5, l.uv[1] * 4.0)
    wall = T.toon('wallpaint', '#efe2bd'); wains = T.toon('wainscot', '#6c8460', image=P.tex('wainscot.png'))
    for nm, loc, rot, w in (('back', (0, D / 2, 0), (math.pi / 2, 0, 0), W), ('left', (-W / 2, 0, 0), (math.pi / 2, 0, -math.pi / 2), D),
                            ('right', (W / 2, 0, 0), (math.pi / 2, 0, math.pi / 2), D)):
        up = B.plane(f'kit_wall_{nm}', w, H - 1.0, (loc[0], loc[1], 1.0 + (H - 1.0) / 2), wall, rot=rot, coll=coll)
        lo = B.plane(f'kit_wains_{nm}', w, 1.0, (loc[0], loc[1], 0.5), wains, rot=rot, coll=coll)
        for l in lo.data.uv_layers[0].data: l.uv = (l.uv[0] * w / 1.0, l.uv[1])
        rail = B.box(f'kit_rail_{nm}', (w if nm == 'back' else 0.05, 0.05 if nm == 'back' else w, 0.06),
                     (loc[0] + (0.02 if nm == 'left' else -0.02 if nm == 'right' else 0), loc[1] - (0.02 if nm == 'back' else 0), 1.0),
                     T.toon('trim', '#f4f0e4'), ink=0.006, coll=coll)
    B.plane('kit_ceiling', W, D, (0, 0, H), T.toon('ceiling', '#f3ecd6'), rot=(math.pi, 0, 0), coll=coll)
    P.window('kit_window', (-0.7, D / 2 - 0.04, 1.65), 1.0, 1.1, coll)
    P.stove('kit_stove', (1.3, D / 2 - 0.4, 0), coll)
    P.shelf('kit_shelf', (-0.6, D / 2 - 0.12, 2.25), 1.0, coll)
    P.table('kit_table', (0, 0.35, 0), coll=coll)
    P.bulb('kit_bulb', (0, 0.35, H), 0.75, coll)
    # jam dinding
    clk = B.cyl('kit_clock', 0.16, 0.04, (-2.22, 0.6, 2.0), T.toon('clockface', '#f7f3e6'), rot=(0, math.pi / 2, 0), ink=0.01, coll=coll)
    B.tube('kit_clock_h', [(-2.19, 0.6, 2.0), (-2.19, 0.6, 2.09)], 0.008, T.flat('ink_flat', '#141414'), coll=coll)
    B.tube('kit_clock_m', [(-2.19, 0.6, 2.0), (-2.19, 0.49, 2.0)], 0.006, T.flat('ink_flat', '#141414'), coll=coll)
    return coll
