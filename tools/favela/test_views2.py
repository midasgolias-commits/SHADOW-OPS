"""Testa enquadramentos do mirante e do quiosque da praça no .blend salvo."""
import os
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BLEND = os.path.join(ROOT, "renders", "favela", "favela_test.blend")
OUT = os.path.join(ROOT, "renders", "favela", "view_opts2")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.exposure = 1.05
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    pass


def add_cam(name, loc, tgt, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 600
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return cam


OPTS = [
    ("M1_atual", (27.4, 24.8, 10.5), (80.0, 14.0, 9.9), 28),
    ("M2_cristo", (26.5, 24.8, 10.7), (150.0, 18.0, 14.0), 35),
    ("M3_largo", (25.5, 25.5, 11.0), (100.0, 22.0, 12.0), 30),
    ("K1_praca", (12.5, 19.5, 11.5), (20.5, 26.9, 10.8), 32),
    ("K2_praca", (14.0, 17.0, 11.8), (20.5, 26.9, 11.0), 30),
    ("K3_praca", (10.0, 20.0, 11.3), (20.5, 26.9, 10.6), 35),
]
for name, loc, tgt, lens in OPTS:
    scene.camera = add_cam("cam_" + name, loc, tgt, lens)
    scene.render.filepath = os.path.join(OUT, name + ".png")
    print("renderizando", name)
    bpy.ops.render.render(write_still=True)
print("ok view opts2")
