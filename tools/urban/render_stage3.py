"""Render the textured stage-3 character (body was hidden by the bake step)."""
import bpy, os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_stage3.blend"))
sc = bpy.context.scene
for ob in sc.objects:
    ob.hide_render = False
    ob.hide_viewport = False
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = 48
sc.cycles.use_denoising = True

for name, loc, target, lens in [
    ('texture_front', (0, -4.3, 1.0), (0, 0, 0.95), 70),
    ('texture_3q', (2.9, -3.2, 1.12), (0, 0, 0.95), 70),
    ('texture_back', (0, 4.3, 1.0), (0, 0, 0.95), 70),
    ('texture_torso', (0.28, -1.45, 1.27), (0, -0.06, 1.26), 85),
    ('texture_arm', (-1.05, -0.95, 1.28), (-0.30, -0.02, 1.30), 95),
    ('texture_head', (0.28, -0.85, 1.72), (0, -0.02, 1.70), 85),
    ('texture_lower', (0.35, -1.8, 0.95), (0, -0.02, 0.95), 85),
]:
    cam = sc.camera
    cam.location = loc
    cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, f'wip3_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)
print('DONE render3')
