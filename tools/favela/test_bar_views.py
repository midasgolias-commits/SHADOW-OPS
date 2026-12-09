"""Testa enquadramentos do bar/quiosque da rua no .blend salvo."""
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
    ("B1_rua", (-18.0, -28.5, 2.2), (-19.0, -19.0, 2.2), 30),
    ("B2_3q", (-24.0, -27.0, 2.4), (-19.0, -18.0, 2.2), 32),
    ("B3_3q", (-13.0, -27.0, 2.2), (-19.0, -18.0, 2.2), 32),
    ("B4_baixo", (-18.0, -27.0, 1.7), (-19.0, -18.0, 2.4), 28),
]
for name, loc, tgt, lens in OPTS:
    scene.camera = add_cam("cam_" + name, loc, tgt, lens)
    scene.render.filepath = os.path.join(OUT, name + ".png")
    print("renderizando", name)
    bpy.ops.render.render(write_still=True)
print("ok bar opts")
