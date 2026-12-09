"""Mostra a ação throw do soldier.glb: posições das mãos por quadro (silhueta)."""
import bpy
import os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
GLB = os.path.join(ROOT, "assets", "characters", "soldier.glb")
OUT = os.path.join(ROOT, "renders", "characters", "soldier", "throw_diag")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print('ARM', arm.name, 'ACTIONS', [a.name for a in bpy.data.actions if 'throw' in a.name.lower()])
act = bpy.data.actions['throw']
arm.animation_data_create()
# o importador deixa TODAS as ações em NLA empilhadas (a última, walk_r, vence):
# sem limpar as faixas o throw nem é avaliado e todos os quadros saem iguais.
for t in list(arm.animation_data.nla_tracks):
    arm.animation_data.nla_tracks.remove(t)
arm.animation_data.action = act
try:
    arm.animation_data.action_slot = act.slots[0]
except Exception as e:
    print('SLOT_ERR', e)
print('SLOT', arm.animation_data.action_slot, 'TRACKS', len(arm.animation_data.nla_tracks))
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = 700
scene.render.resolution_y = 700
scene.render.film_transparent = False
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_shadows = False
cam_data = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 3.2
# lado direito do personagem (mão do arremesso), com um pouco de frente
cam.location = (5.0, -1.2, 1.15)
d = Vector((0, 0, 1.05)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

names = ['Hips', 'Head', 'RightHand', 'LeftHand']
bones = {n: next((b for b in arm.pose.bones if b.name.endswith(n)), None) for n in names}
for f in range(1, 20, 2):
    scene.frame_set(f)
    bpy.context.view_layer.update()
    out = []
    for n in names:
        b = bones[n]
        if not b:
            out.append(n + '=?')
            continue
        p = arm.matrix_world @ b.head
        out.append(f"{n}=({p.x:.2f},{p.y:.2f},{p.z:.2f})")
    print('F', f, ' '.join(out))
    scene.render.filepath = os.path.join(OUT, f"f{f:03d}.png")
    bpy.ops.render.render(write_still=True)
print('DONE')
