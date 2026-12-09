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
sc.cycles.samples = 32
sc.cycles.use_denoising = True
sc.render.resolution_x = 700
sc.render.resolution_y = 700
for name, loc, target, lens in [
    ('hand_front', (0.95, -0.85, 1.10), (0.48, -0.27, 1.07), 85),
    ('hand_side', (0.10, -0.55, 1.06), (0.48, -0.27, 1.07), 85),
    ('hand_top', (0.55, -0.45, 1.45), (0.48, -0.27, 1.05), 85),
]:
    cam = sc.camera
    cam.location = loc
    cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, f'wip4_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)
print('DONE')
