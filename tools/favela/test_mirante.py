"""Testa enquadramentos alternativos do mirante sobre o .blend salvo."""
import math
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BLEND = os.path.join(ROOT, "renders", "favela", "favela_test.blend")
OUT = os.path.join(ROOT, "renders", "favela", "mirante_opts")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.resolution_percentage = 50
scene.view_settings.exposure = 1.05


def add_cam(name, loc, tgt, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_width = 36
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return cam


OPTS = [
    ("A_atual", (27.4, 24.8, 10.50), (80.0, 14.0, 9.9), 28),
    ("B_sul", (27.4, 28.8, 10.50), (74.0, 0.0, 8.8), 26),
    ("C_norte", (27.4, 20.2, 10.50), (70.0, 40.0, 8.8), 26),
    ("D_meio", (27.4, 24.8, 10.50), (62.0, 30.0, 10.2), 24),
]

for name, loc, tgt, lens in OPTS:
    scene.camera = add_cam("cam_" + name, loc, tgt, lens)
    scene.render.filepath = os.path.join(OUT, name + ".png")
    print("renderizando", name)
    bpy.ops.render.render(write_still=True)
print("ok mirante opts")
