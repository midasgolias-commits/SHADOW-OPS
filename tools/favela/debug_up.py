"""Debug: raios verticais sob o teto da casa_rua_2."""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import core

bpy.ops.wm.open_mainfile(filepath=os.path.join(core.RENDERS, "favela_test.blend"))
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()

hx, hy, hz, yaw = 10.0, -26.0, 0.14, math.pi
for lx, ly in ((1.3, -2.7), (1.3, -3.3), (-1.9, -2.3), (0.0, 0.0), (2.0, -2.0)):
    x = hx - lx
    y = hy - ly
    origin = Vector((x, y, hz + 1.0))
    hit, hloc, hnor, hidx, hobj, hmat = scene.ray_cast(dg, origin,
                                                       Vector((0, 0, 1)))
    if hit:
        print(f"local=({lx:+.2f},{ly:+.2f}) -> {hobj.name:22s} "
              f"z={hloc.z:6.3f} dist={hloc.z-origin.z:6.3f}")
    else:
        print(f"local=({lx:+.2f},{ly:+.2f}) -> nada")
