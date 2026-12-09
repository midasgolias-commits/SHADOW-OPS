"""Debug: lista todas as camadas acima de um ponto da casa_rua_2."""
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
for lx, ly in ((0.0, 0.0), (1.3, -2.7)):
    origin = Vector((hx - lx, hy - ly, hz + 1.0))
    print(f"--- local ({lx},{ly})")
    for k in range(8):
        hit, hloc, hnor, hidx, hobj, hmat = scene.ray_cast(
            dg, origin, Vector((0, 0, 1)))
        if not hit:
            print("  nada")
            break
        print(f"  {hobj.name:22s} z={hloc.z:6.3f}")
        origin = hloc + Vector((0, 0, 0.002))
