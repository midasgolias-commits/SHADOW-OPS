"""Assa (bake) todas as animações Mixamo no rig CC_Base do soldado e exporta o personagem para o jogo.

Como funciona:
  1. Importa o FBX do soldado, renomeia os ossos principais para os nomes Mixamo (os mesmos usados
     pelos clipes e pelo código do jogo) e renomeia os vertex groups correspondentes.
  2. Para cada clipe: importa o FBX Mixamo, prende cada osso do soldado no osso equivalente do clipe
     com Copy Rotation/Copy Location em espaço de MUNDO e assa a pose (visual keying) numa ação própria.
     Isso converte as rotações Mixamo para o rig CC sem depender de eixos/roll iguais.
  3. Mede a altura dos pés e corrige o quadril (Y local) para o pé não afundar/flutuar.
  4. Renderiza poses de QA, reduz texturas, exporta GLB com todas as ações e valida o arquivo.

Uso:
  blender --background --factory-startup --python tools/soldier/bake_soldier.py -- [--clips id1,id2] [--no-qa] [--no-export]
"""
import bpy
import os
import sys
import json
import math
import re
import struct
import tempfile
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SOLDIER_FBX = os.path.join(ROOT, "assets", "characters", "src", "tactical_soldier_02", "Tactical_Soldier_02.fbx")
ANIMS = os.path.join(ROOT, "assets", "anims")
OUT_GLB = os.path.join(ROOT, "assets", "characters", "soldier.glb")
OUT_BLEND = os.path.join(ROOT, "renders", "characters", "soldier_baked.blend")
QA_DIR = os.path.join(ROOT, "renders", "characters", "soldier_qa")
TMP_TEX = os.path.join(tempfile.gettempdir(), "opencode", "soldier_tex")
os.makedirs(QA_DIR, exist_ok=True)
os.makedirs(TMP_TEX, exist_ok=True)

# id do jogo -> (pasta, nome do arquivo)  (mesma tabela de src/core/AnimTable.js)
CLIPS = {
    "idle": ("with gun", "Rifle Idle"),
    "fire": ("with gun", "idle Firing Rifle"),
    "reload": ("with gun", "Reload idle"),
    "death": ("with gun", "Death animation"),
    "jump": ("with gun", "Rifle Jump Idle"),
    "jump_run": ("with gun", "Jump Running Forward"),
    "walk_f": ("with gun", "Walk Forward"),
    "walk_b": ("with gun", "walk Backwards Rifle"),
    "walk_l": ("with gun", "Walk Left"),
    "walk_r": ("with gun", "Walk Right"),
    "run_f": ("with gun", "Run Forward"),
    "run_b": ("with gun", "Run Backward Rifle"),
    "run_l": ("with gun", "Run Left"),
    "run_r": ("with gun", "Run Right"),
    "run_fl": ("with gun", "Run Forward Left"),
    "run_fr": ("with gun", "Run Forward Right"),
    "crouch_idle": ("crouch with rifle", "Crouch Idle"),
    "crouch_f": ("crouch with rifle", "Crouching Forward"),
    "crouch_b": ("crouch with rifle", "Crouching Backward"),
    "crouch_l": ("crouch with rifle", "Crouching Left"),
    "crouch_r": ("crouch with rifle", "Crouching Right"),
    "crouch_fire": ("crouch with rifle", "crouch Fire idle"),
    "crouch_reload": ("crouch with rifle", "Crouch reload idle"),
    "crouch_death": ("crouch with rifle", "Crouch Death"),
    "knife_idle": ("with knife", "Knife Idle"),
    "knife_f": ("with knife", "Knife Run forward"),
    "knife_b": ("with knife", "knife Running Backward"),
    "knife_l": ("with knife", "Standing_Run_Left"),
    "knife_r": ("with knife", "Standing_Run_Right"),
    "knife_hit": ("with knife", "Stabbing_3"),
    "knife_hit_run": ("with knife", "knife hit run"),
    "knife_jump": ("with knife", "Jump_1"),
    "knife_jump_run": ("with knife", "Running_Jump_2"),
    "knife_vault": ("with knife", "Big_Jump"),
    "pistol_idle": ("with pistol", "pistol idle"),
    "pistol_walk_f": ("with pistol", "pistol walk"),
    "pistol_run_f": ("with pistol", "pistol run"),
    "pistol_walk_b": ("with pistol", "pistol walk backward"),
    "pistol_run_b": ("with pistol", "pistol run backward"),
    "pistol_l": ("with pistol", "pistol strafe"),
    "pistol_r": ("with pistol", "pistol strafe (2)"),
    "pistol_jump": ("with pistol", "pistol jump"),
    "pistol_jump_run": ("with pistol", "pistol jump (2)"),
    "pistol_crouch": ("with pistol", "pistol kneeling idle"),
    "pistol_kneel_down": ("with pistol", "pistol stand to kneel"),
    "pistol_kneel_up": ("with pistol", "pistol kneel to stand"),
}

RENAME = {
    'CC_Base_Hip': 'mixamorig:Hips',
    'CC_Base_Waist': 'mixamorig:Spine',
    'CC_Base_Spine01': 'mixamorig:Spine1',
    'CC_Base_Spine02': 'mixamorig:Spine2',
    'CC_Base_NeckTwist01': 'mixamorig:Neck',
    'CC_Base_Head': 'mixamorig:Head',
    'CC_Base_L_Clavicle': 'mixamorig:LeftShoulder',
    'CC_Base_L_Upperarm': 'mixamorig:LeftArm',
    'CC_Base_L_Forearm': 'mixamorig:LeftForeArm',
    'CC_Base_L_Hand': 'mixamorig:LeftHand',
    'CC_Base_R_Clavicle': 'mixamorig:RightShoulder',
    'CC_Base_R_Upperarm': 'mixamorig:RightArm',
    'CC_Base_R_Forearm': 'mixamorig:RightForeArm',
    'CC_Base_R_Hand': 'mixamorig:RightHand',
    'CC_Base_L_Thigh': 'mixamorig:LeftUpLeg',
    'CC_Base_L_Calf': 'mixamorig:LeftLeg',
    'CC_Base_L_Foot': 'mixamorig:LeftFoot',
    'CC_Base_L_ToeBase': 'mixamorig:LeftToeBase',
    'CC_Base_R_Thigh': 'mixamorig:RightUpLeg',
    'CC_Base_R_Calf': 'mixamorig:RightLeg',
    'CC_Base_R_Foot': 'mixamorig:RightFoot',
    'CC_Base_R_ToeBase': 'mixamorig:RightToeBase',
}
for side, pre in (('L', 'Left'), ('R', 'Right')):
    for cc, mx in (('Thumb', 'Thumb'), ('Index', 'Index'), ('Mid', 'Middle'), ('Ring', 'Ring'), ('Pinky', 'Pinky')):
        for i in (1, 2, 3):
            RENAME[f'CC_Base_{side}_{cc}{i}'] = f'mixamorig:{pre}Hand{mx}{i}'

QA_CLIPS = {
    'idle': 10, 'walk_f': 14, 'run_f': 10, 'crouch_idle': 10, 'crouch_f': 12,
    'fire': 8, 'reload': 24, 'death': 35, 'knife_idle': 10, 'knife_hit': 12,
    'pistol_idle': 10, 'jump': 12,
}
SKIP_FOOT_FIX = ('jump', 'vault', 'death')


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    only = None
    qa = True
    export = True
    for i, x in enumerate(a):
        if x == '--clips' and i + 1 < len(a):
            only = [s.strip() for s in a[i + 1].split(',') if s.strip()]
        elif x == '--no-qa':
            qa = False
        elif x == '--no-export':
            export = False
    return only, qa, export


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False, ignore_leaf_bones=False)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in before]


def set_action(arm, act):
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if act and act.slots:
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass


def bone_rest_z(arm, name, tail=False):
    b = arm.data.bones.get(name)
    if not b:
        return None
    return (b.tail_local if tail else b.head_local).z


def rename_and_groups(arm):
    # renomeia ossos
    for old, new in RENAME.items():
        b = arm.data.bones.get(old)
        if b:
            b.name = new
    # renomeia vertex groups (o armature modifier casa por nome)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    for m in meshes:
        for old, new in RENAME.items():
            vg = m.vertex_groups.get(old)
            if vg:
                vg.name = new
    # confere
    names = set()
    for m in meshes:
        names.update(vg.name for vg in m.vertex_groups)
    print('vertex groups Mixamo:', sum(1 for n in names if n.startswith('mixamorig:')), 'de', len(names))
    return meshes


def make_constraints(soldier, source):
    targets = []
    for pb in soldier.pose.bones:
        if not source.pose.bones.get(pb.name):
            continue
        c = pb.constraints.new('COPY_ROTATION')
        c.name = 'RT_ROT'
        c.target = source
        c.subtarget = pb.name
        c.target_space = 'WORLD'
        c.owner_space = 'WORLD'
        if pb.name == 'mixamorig:Hips':
            cl = pb.constraints.new('COPY_LOCATION')
            cl.name = 'RT_LOC'
            cl.target = source
            cl.subtarget = pb.name
            cl.target_space = 'WORLD'
            cl.owner_space = 'WORLD'
        targets.append(pb.name)
    return targets


def select_bones(soldier, names):
    bpy.context.view_layer.objects.active = soldier
    soldier.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='DESELECT')
    for n in names:
        pb = soldier.pose.bones.get(n)
        if pb:
            pb.bone.select = True


def min_foot_z(soldier, start, end):
    """Menor altura (armature space, cm) da ponta dos pés ao longo do clipe."""
    lo = None
    for f in range(start, end + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        for n in ('mixamorig:LeftToeBase', 'mixamorig:RightToeBase'):
            pb = soldier.pose.bones.get(n)
            if pb:
                z = pb.tail.z
                lo = z if lo is None else min(lo, z)
    return lo


def add_hip_offset(act, dy):
    if abs(dy) < 0.01:
        return
    for fc in act.fcurves:
        if fc.data_path == 'pose.bones["mixamorig:Hips"].location' and fc.array_index == 1:
            for kp in fc.keyframe_points:
                kp.co[1] += dy
            fc.update()
            return


def setup_qa_scene():
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 640
    sc.render.resolution_y = 900
    sc.render.image_settings.file_format = 'PNG'
    sc.eevee.taa_render_samples = 12
    sc.view_settings.view_transform = 'AgX'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.035, 0.038, 0.045, 1)
    bg.inputs[1].default_value = 0.55

    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, 0))
    gm = bpy.data.materials.new('chao_qa')
    gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.11, 0.11, 0.12, 1)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    bpy.context.object.data.materials.append(gm)

    bpy.ops.object.light_add(type='SUN', location=(0, 0, 6))
    sun = bpy.context.object
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3))
    fill = bpy.context.object
    fill.data.energy = 300
    fill.data.size = 4
    d = Vector((0, 0, 1.0)) - fill.location
    fill.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    bpy.ops.object.camera_add(location=(2.8, -3.5, 1.35))
    cam = bpy.context.object
    cam.data.lens = 65
    d = Vector((0, 0, 0.95)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    return cam


def render_qa(soldier, actions, cam):
    sc = bpy.context.scene
    for cid, frame in QA_CLIPS.items():
        act = actions.get(cid)
        if not act:
            continue
        set_action(soldier, act)
        f = min(max(frame, int(act.frame_range[0])), int(act.frame_range[1]))
        sc.frame_set(f)
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(QA_DIR, cid + '.png')
        bpy.ops.render.render(write_still=True)
        print('QA', cid, 'frame', f)


def resize_images():
    """Reduz para 2048 (cabeça/corpo) / 1024 (roupas) / 512 (olhos etc.) e recarrega como PNG."""
    import shutil
    if os.path.isdir(TMP_TEX):
        shutil.rmtree(TMP_TEX, ignore_errors=True)
    os.makedirs(TMP_TEX, exist_ok=True)
    for img in list(bpy.data.images):
        if img.name == 'Render Result' or img.size[0] == 0 or img.size[1] == 0:
            continue
        name = img.name
        if any(k in name for k in ('Head', 'Body')):
            side = 2048
        elif any(k in name for k in ('Eye', 'Teeth', 'Tongue', 'Cornea', 'Tear', 'Nails', 'Eyelash')):
            side = 512
        else:
            side = 1024
        w, h = img.size
        if max(w, h) > side:
            k = side / max(w, h)
            img.scale(max(1, int(w * k)), max(1, int(h * k)))
        cs = img.colorspace_settings.name
        path = os.path.join(TMP_TEX, re.sub(r'[^A-Za-z0-9_.-]+', '_', name) + '.png')
        img.filepath_raw = path
        img.file_format = 'PNG'
        img.save()
        new = bpy.data.images.load(path)
        new.name = name
        try:
            new.colorspace_settings.name = cs
        except Exception:
            pass
        for mat in bpy.data.materials:
            if mat.use_nodes:
                for n in mat.node_tree.nodes:
                    if n.type == 'TEX_IMAGE' and n.image is img:
                        n.image = new
        bpy.data.images.remove(img)
        print('TEX', name, '->', new.size[:])


def export_glb(soldier, meshes, actions):
    # tracks NLA (o exportador ACTIONS enxerga as ações)
    if soldier.animation_data is None:
        soldier.animation_data_create()
    soldier.animation_data.action = None
    for t in list(soldier.animation_data.nla_tracks):
        soldier.animation_data.nla_tracks.remove(t)
    for cid, act in actions.items():
        tr = soldier.animation_data.nla_tracks.new()
        tr.name = cid
        st = tr.strips.new(cid, int(act.frame_range[0]), act)
        st.name = cid
        tr.mute = True

    # convenção do jogo: arquivo em centímetros (o jogo aplica escala .01)
    soldier.scale = (1.0, 1.0, 1.0)
    bpy.context.view_layer.update()

    bpy.ops.object.select_all(action='DESELECT')
    soldier.select_set(True)
    for m in meshes:
        m.select_set(True)
    bpy.context.view_layer.objects.active = soldier

    bpy.ops.export_scene.gltf(
        filepath=OUT_GLB,
        export_format='GLB',
        use_selection=True,
        export_apply=False,
        export_yup=True,
        export_skins=True,
        export_morph=False,
        export_animations=True,
        export_animation_mode='ACTIONS',
        export_nla_strips=True,
        export_anim_single_armature=True,
        export_optimize_animation_size=True,
        export_optimize_animation_keep_anim_armature=True,
        export_force_sampling=True,
        export_frame_range=False,
        export_rest_position_armature=True,
        export_materials='EXPORT',
        export_image_format='WEBP',
        export_image_quality=80,
        export_extras=False,
        export_cameras=False,
        export_lights=False,
    )
    print('GLB', OUT_GLB, os.path.getsize(OUT_GLB), 'bytes')


def glb_stats(path):
    data = open(path, 'rb').read()
    magic, ver, total = struct.unpack_from('<III', data, 0)
    clen, ctype = struct.unpack_from('<II', data, 12)
    js = json.loads(data[20:20 + clen].decode('utf-8'))
    anims = [a.get('name', '?') for a in js.get('animations', [])]
    imgs = js.get('images', [])
    tex_bytes = 0
    for im in imgs:
        bv = im.get('bufferView')
        if bv is not None:
            tex_bytes += js['bufferViews'][bv].get('byteLength', 0)
    print('GLB magic', magic, 'version', ver, 'total', total)
    print('GLB animacoes', len(anims), anims)
    print('GLB imagens', len(imgs), 'bytes', tex_bytes, [im.get('mimeType') for im in imgs])
    print('GLB malhas', len(js.get('meshes', [])), 'materiais', len(js.get('materials', [])), 'skins', len(js.get('skins', [])), 'nos', len(js.get('nodes', [])))
    expected = set(CLIPS)
    missing = expected - set(anims)
    extra = set(anims) - expected
    print('GLB faltando:', sorted(missing), 'extras:', sorted(extra))


def main():
    only, qa, export = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)

    objs = import_fbx(SOLDIER_FBX)
    soldier = next(o for o in objs if o.type == 'ARMATURE')
    meshes = rename_and_groups(soldier)
    print('soldado:', soldier.name, 'ossos:', len(soldier.data.bones), 'malhas:', len(meshes))

    actions = {}
    ids = only or list(CLIPS)
    for i, cid in enumerate(ids):
        folder, name = CLIPS[cid]
        path = os.path.join(ANIMS, folder, name + '.fbx')
        print(f'--- [{i+1}/{len(ids)}] {cid} ({path})')
        clip_objs = import_fbx(path)
        src = next((o for o in clip_objs if o.type == 'ARMATURE'), None)
        if not src:
            print('SEM ARMATURE', path)
            continue
        act = src.animation_data.action if src.animation_data else None
        if act is None:
            act = next((a for a in bpy.data.actions if a.fcurves), None)
        start, end = int(act.frame_range[0]), int(act.frame_range[1])
        print('  clip', act.name, start, end, 'frames')

        targets = make_constraints(soldier, src)
        set_action(soldier, None)
        select_bones(soldier, targets)
        bpy.context.scene.frame_start = start
        bpy.context.scene.frame_end = end
        bpy.context.scene.frame_set(start)
        bpy.context.view_layer.update()

        bpy.ops.nla.bake(frame_start=start, frame_end=end, step=1, only_selected=True,
                         visual_keying=True, clear_constraints=True, clear_parents=False,
                         use_current_action=False, bake_types={'POSE'})
        bpy.ops.object.mode_set(mode='OBJECT')

        baked = soldier.animation_data.action
        baked.name = cid
        baked.use_fake_user = True
        actions[cid] = baked
        set_action(soldier, baked)

        # correção de altura dos pés
        if not any(k in cid for k in SKIP_FOOT_FIX):
            lo = min_foot_z(soldier, start, end)
            rest = bone_rest_z(soldier, 'mixamorig:LeftToeBase', tail=True) or 1.87
            dy = rest - lo
            if abs(dy) > 0.25:
                dy = max(-12.0, min(12.0, dy))
                add_hip_offset(baked, dy)
                print(f'  pe: min {lo:.2f} cm, repouso {rest:.2f} cm -> quadril {dy:+.2f} cm')
            else:
                print(f'  pe ok: min {lo:.2f} cm (repouso {rest:.2f})')
        else:
            print('  pe: pulo/morte, sem correção')

        # limpa a fonte
        set_action(soldier, None)
        for o in clip_objs:
            bpy.data.objects.remove(o, do_unlink=True)
        try:
            bpy.data.actions.remove(act, do_unlink=True)
        except Exception:
            pass
        bpy.context.view_layer.update()

    print('TOTAL ACOES', len(actions))

    if qa:
        bpy.ops.object.mode_set(mode='OBJECT')
        cam = setup_qa_scene()
        render_qa(soldier, actions, cam)
        # remove os objetos de QA antes de salvar/exportar
        for o in list(bpy.data.objects):
            if o.type in {'CAMERA', 'LIGHT'} or (o.type == 'MESH' and o.name.startswith('Plane')):
                bpy.data.objects.remove(o, do_unlink=True)

    # salva o blend de trabalho (escala 0.01, para futuros renders)
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print('BLEND', OUT_BLEND)

    if export:
        resize_images()
        export_glb(soldier, meshes, actions)
        glb_stats(OUT_GLB)
    print('OK')


main()
