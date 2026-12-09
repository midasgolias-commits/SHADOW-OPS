"""Debug: identifica o que aparece num pixel da vista (raycast)."""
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

loc = Vector((7.0, 13.0, 10.3))
target = Vector((0.0, 26.0, 9.9))
d = target - loc
q = d.to_track_quat('-Z', 'Y')
m = q.to_matrix()
right = m @ Vector((1, 0, 0))
up = m @ Vector((0, 1, 0))
fwd = m @ Vector((0, 0, -1))
tan_h = 18.0 / 20.0
tan_v = tan_h * 540.0 / 960.0

for v in (0.85, 0.7, 0.55, 0.4):
    for u in (-0.95, -0.75, -0.55, -0.35, -0.15):
        rd = (fwd + right * (u * tan_h) + up * (v * tan_v)).normalized()
        hit, hloc, hnor, hidx, hobj, hmat = scene.ray_cast(dg, loc, rd)
        if hit:
            print(f"u={u:+.2f} v={v:+.2f} -> {hobj.name:22s} "
                  f"dist={ (hloc-loc).length :6.2f} z={hloc.z:6.2f}")
        else:
            print(f"u={u:+.2f} v={v:+.2f} -> ceu")
