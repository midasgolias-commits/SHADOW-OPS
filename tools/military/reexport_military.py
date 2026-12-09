"""Reexporta o military.glb a partir do blend assado, sem os 4 clipes herdados do FBX.

O export anterior usou export_animation_mode='ACTIONS', que exporta TODAS as ações
compatíveis com a armadura — inclusive as sobras do FBX original. Aqui as ações fora
da tabela do jogo são removidas e só os 36 clipes assados viram NLA/GLB.

Uso:
  blender --background --factory-startup --python tools/military/reexport_military.py
"""
import bpy, os, json, struct

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "renders", "characters", "military", "military_baked.blend")
OUT_GLB = os.path.join(ROOT, "assets", "characters", "military.glb")

CLIPS = {
    "idle", "fire", "reload", "death", "jump", "jump_run",
    "walk_f", "walk_b", "walk_l", "walk_r",
    "run_f", "run_b", "run_l", "run_r", "run_fl", "run_fr",
    "crouch_idle", "crouch_f", "crouch_b", "crouch_l", "crouch_r",
    "crouch_fire", "crouch_reload", "crouch_death",
    "pistol_idle", "pistol_walk_f", "pistol_run_f", "pistol_walk_b", "pistol_run_b",
    "pistol_l", "pistol_r", "pistol_jump", "pistol_jump_run",
    "pistol_crouch", "pistol_kneel_down", "pistol_kneel_up",
}


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    arm = bpy.data.objects['Armature']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    print('acoes antes:', sorted(a.name for a in bpy.data.actions))
    keep = {}
    for a in list(bpy.data.actions):
        if a.name in CLIPS:
            keep[a.name] = a
        else:
            a.use_fake_user = False
            bpy.data.actions.remove(a)
    missing = CLIPS - set(keep)
    print('faltando:', sorted(missing))
    print('acoes depois:', sorted(keep))

    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = None
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    for cid, act in keep.items():
        tr = arm.animation_data.nla_tracks.new()
        tr.name = cid
        st = tr.strips.new(cid, int(act.frame_range[0]), act)
        st.name = cid
        tr.mute = True

    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=False,
        export_yup=True, export_skins=True, export_morph=False,
        export_animations=True, export_animation_mode='ACTIONS', export_nla_strips=True,
        export_anim_single_armature=True, export_optimize_animation_size=True,
        export_optimize_animation_keep_anim_armature=True, export_force_sampling=True,
        export_frame_range=False, export_rest_position_armature=True,
        export_materials='EXPORT', export_image_format='WEBP', export_image_quality=80,
        export_extras=False, export_cameras=False, export_lights=False,
    )
    print('GLB', OUT_GLB, os.path.getsize(OUT_GLB), 'bytes')
    data = open(OUT_GLB, 'rb').read()
    clen = struct.unpack_from('<I', data, 12)[0]
    js = json.loads(data[20:20 + clen].decode('utf-8'))
    anims = [a.get('name') for a in js.get('animations', [])]
    print('GLB anims', len(anims), sorted(anims))
    print('extras', sorted(set(anims) - CLIPS), 'faltando', sorted(CLIPS - set(anims)))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print('BLEND salvo')


main()
