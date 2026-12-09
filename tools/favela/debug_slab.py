"""Debug: procura faces de concreto perto da casa_rua_2."""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import core

bpy.ops.wm.open_mainfile(filepath=os.path.join(core.RENDERS, "favela_test.blend"))
obj = bpy.data.objects.get("obj_concrete")
print("obj_concrete:", obj)
if obj:
    me = obj.data
    found = 0
    for p in me.polygons:
        c = obj.matrix_world @ p.center
        if (7.0 < c.x < 13.0 and -30 < c.y < -22
                and abs(p.normal.z) > .9):
            print(f"face z={c.z:6.3f} x={c.x:6.2f} y={c.y:6.2f} "
                  f"n=({p.normal.x:+.2f},{p.normal.y:+.2f},{p.normal.z:+.2f})")
            found += 1
            if found > 60:
                break
    print("total found:", found)
