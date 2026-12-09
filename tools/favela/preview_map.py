"""Render rápido de prévia a partir do .blend do quarteirão."""
import os
import sys
import math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector
import core

bpy.ops.wm.open_mainfile(filepath=os.path.join(core.RENDERS, "favela_test.blend"))
scene = bpy.context.scene
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 20
except Exception:
    pass

VIEWS = [
    ("prev_street", (-1.0, -27.0, 2.2), (0.0, -2.0, 3.4), 18),
    ("prev_beco", (0.0, -13.8, 1.7), (0.0, 8.0, 6.5), 24),
    ("prev_aerial", (0.0, -98.0, 72.0), (0.0, 10.0, 8.0), 34),
]

for name, loc, target, lens in VIEWS:
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 600
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam
    scene.render.filepath = os.path.join(core.RENDERS, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("ok", name)
