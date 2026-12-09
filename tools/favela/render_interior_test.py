"""Teste rápido de interior: abre o .blend e renderiza a sala de uma casa."""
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
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
try:
    scene.eevee.taa_render_samples = 32
except Exception:
    pass
scene.view_settings.exposure = 0.85

# garante o brilho das luminárias no .blend antigo
for m in bpy.data.materials:
    if m.name == "lamp" and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                n.inputs["Emission Strength"].default_value = 4.0

# luz suave de interiores
for (lx, ly, lz, en) in [(-6.1, -3.5, 5.55, 500), (-5.6, -1.0, 5.45, 380)]:
    ld = bpy.data.lights.new("InteriorTest", "POINT")
    ld.energy = en
    ld.color = (1.0, .84, .66)
    ld.shadow_soft_size = .45
    lo = bpy.data.objects.new("InteriorTest", ld)
    scene.collection.objects.link(lo)
    lo.location = (lx, ly, lz)

cd = bpy.data.cameras.new("cam_interior")
cd.lens = 16
cd.clip_end = 200
cam = bpy.data.objects.new("cam_interior", cd)
scene.collection.objects.link(cam)
cam.location = (-2.4, -0.4, 4.75)
d = Vector((-7.6, -5.5, 4.35)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
scene.render.filepath = os.path.join(core.RENDERS, "int_test.png")
bpy.ops.render.render(write_still=True)
print("ok int_test")
