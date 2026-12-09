"""Testa o yaw do Cristo no blend salvo, do enquadramento do mirante."""
import os
import bpy
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "renders", "favela", "favela_test.blend")
OUT = os.path.join(ROOT, "renders", "favela", "christ_yaw")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
scene.render.resolution_x = 1200
scene.render.resolution_y = 675
scene.render.resolution_percentage = 100
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception:
    pass

stone = [o for o in bpy.data.objects if o.get('stone')]
print('STONE', [(o.name, tuple(round(v, 3) for v in o.rotation_euler)) for o in stone])
obj = stone[0]
obj.rotation_mode = 'XYZ'   # o modelo importado vem em QUATERNION: rotation_euler era ignorado

cd = bpy.data.cameras.new('cam_test')
cd.lens = 28
cd.clip_end = 600
cam = bpy.data.objects.new('cam_test', cd)
scene.collection.objects.link(cam)
cam.location = (27.4, 24.8, 10.5)
d = Vector((80.0, 14.0, 9.9)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

for tag, yaw in (('A_menos90', -3.141592653589793 / 2), ('B_mais90', 3.141592653589793 / 2), ('C_zero', 0.0)):
    obj.rotation_euler.z = yaw
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(OUT, tag + '.png')
    bpy.ops.render.render(write_still=True)
print('DONE')
