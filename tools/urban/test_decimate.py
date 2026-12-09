"""Test uniform decimation and render QA close-ups."""
import bpy, os, math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
RENDERS = os.path.join(ROOT, "renders", "characters", "urban_black_guy")
bpy.ops.wm.open_mainfile(filepath=os.path.join(RENDERS, "urban_stage1.blend"))
body = bpy.data.objects['GEO-body_male_realistic']
me = body.data
sc = bpy.context.scene

mod = body.modifiers.new('Dec', 'DECIMATE')
mod.decimate_type = 'COLLAPSE'
mod.ratio = 0.27
mod.use_collapse_triangulate = True
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier=mod.name)
me = body.data
print('DEC verts', len(me.vertices), 'tris', sum(len(p.vertices) - 2 for p in me.polygons))
print('HEAD verts', sum(1 for v in me.vertices if v.co.z > 1.60))
for p in me.polygons:
    p.use_smooth = True

for name, loc, target, lens in [
    ('dec_head', (0.28, -0.85, 1.72), (0, -0.02, 1.70), 85),
    ('dec_head_side', (0.85, -0.30, 1.72), (0, -0.02, 1.70), 85),
    ('dec_front', (0, -4.3, 1.0), (0, 0, 0.95), 70),
]:
    cam = sc.camera
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(RENDERS, f'wip2_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', name)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(RENDERS, "urban_stage2_dec.blend"))
print('DONE dec test')
