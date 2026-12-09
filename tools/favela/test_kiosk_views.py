"""Testa enquadramentos do quiosque/bar da rua perto da câmera original."""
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
    ("K4", (-18.0, -26.0, 2.0), (-16.0, -8.0, 3.0), 26),
    ("K5", (-15.0, -25.0, 2.2), (-18.0, -10.0, 2.6), 28),
    ("K6", (-21.0, -24.0, 2.0), (-17.0, -10.0, 2.8), 28),
    ("K7", (-18.0, -24.0, 2.8), (-16.0, -8.0, 2.6), 24),
]
for name, loc, tgt, lens in OPTS:
    scene.camera = add_cam("cam_" + name, loc, tgt, lens)
    scene.render.filepath = os.path.join(OUT, name + ".png")
    print("renderizando", name)
    bpy.ops.render.render(write_still=True)
print("ok kiosk opts")
