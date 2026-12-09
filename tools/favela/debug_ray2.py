"""Debug: raycast na câmera interna de casa_rua_2 (teto)."""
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


def world(lx, ly, lz):
    c, s = math.cos(yaw), math.sin(yaw)
    return (hx + lx * c - ly * s, hy + lx * s + ly * c, hz + lz)


loc = Vector(world(-1.90, -2.30, 1.55))
target = Vector(world(2.80, -2.30, 1.05))
d = target - loc
m = d.to_track_quat('-Z', 'Y').to_matrix()
right = m @ Vector((1, 0, 0))
up = m @ Vector((0, 1, 0))
fwd = m @ Vector((0, 0, -1))
tan_h = 18.0 / 14.0
tan_v = tan_h * 540.0 / 960.0

for v in (0.95, 0.85, 0.75, 0.65):
    for u in (-0.3, -0.1, 0.1, 0.3, 0.5):
        rd = (fwd + right * (u * tan_h) + up * (v * tan_v)).normalized()
        hit, hloc, hnor, hidx, hobj, hmat = scene.ray_cast(dg, loc, rd)
        if hit:
            print(f"u={u:+.2f} v={v:+.2f} -> {hobj.name:22s} "
                  f"dist={ (hloc-loc).length :6.2f} x={hloc.x:6.2f} "
                  f"y={hloc.y:6.2f} z={hloc.z:6.2f}")
            if hobj.name == "obj_wood_dark" and hidx >= 0:
                poly = hobj.data.polygons[hidx]
                vs = [hobj.matrix_world @ hobj.data.vertices[i].co
                      for i in poly.vertices]
                print("   face:", ", ".join(
                    f"({v.x:.2f},{v.y:.2f},{v.z:.2f})" for v in vs))
        else:
            print(f"u={u:+.2f} v={v:+.2f} -> ceu")
