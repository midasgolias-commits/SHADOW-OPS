"""Assa as animações do jogo no rig Mixamo do Military Tactical Suit e exporta o GLB.

- Importa o FBX original (rig Mixamo, texturas na pasta textures/).
- Reconstrói materiais (albedo + normal) e reduz as texturas para caber no jogo.
- Ajusta a altura para ~1,84 m (igual ao soldado).
- Para cada clipe do jogo: importa o FBX Mixamo, prende os ossos com Copy Rotation/Location
  em espaço de mundo e assa a pose no rig do Military.
- Corrige a altura do quadril para o pé não afundar.
- Renderiza QA e exporta assets/characters/military.glb.

Uso:
  blender --background --factory-startup --python tools/military/bake_military.py -- [--clips id1,id2] [--no-qa] [--no-export]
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
MIL_FBX = os.path.join(ROOT, "renders", "characters", "military", "source_fbx", "Anim_Idle_MIL_R5.fbx")
TEX_DIR = os.path.join(ROOT, "renders", "characters", "military", "source_fbx", "textures")
ANIMS = os.path.join(ROOT, "assets", "anims")
OUT_GLB = os.path.join(ROOT, "assets", "characters", "military.glb")
OUT_BLEND = os.path.join(ROOT, "renders", "characters", "military", "military_baked.blend")
QA_DIR = os.path.join(ROOT, "renders", "characters", "military", "qa_baked")
TMP_TEX = os.path.join(tempfile.gettempdir(), "opencode", "military_tex")
os.makedirs(QA_DIR, exist_ok=True)
os.makedirs(TMP_TEX, exist_ok=True)

TARGET_HEIGHT = 1.84

# id do jogo -> (pasta, nome do arquivo) — mesma tabela de src/core/AnimTable.js (sem faca)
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
QA_CLIPS = {'idle': 10, 'walk_f': 14, 'run_f': 10, 'crouch_idle': 10, 'fire': 8,
            'reload': 24, 'death': 35, 'pistol_idle': 10, 'jump': 12, 'crouch_f': 12}
SKIP_FOOT_FIX = ('jump', 'death')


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
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True, automatic_bone_orientation=False,
                             ignore_leaf_bones=False)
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


def relink_and_materials():
    files = {f.lower(): os.path.join(TEX_DIR, f) for f in os.listdir(TEX_DIR)}
    for img in list(bpy.data.images):
        if img.name in ('Render Result', 'Viewer Node'):
            continue
        base = os.path.basename(img.filepath.replace('\\', '/')).lower()
        if base in files:
            img.filepath = files[base]
            img.reload()

    def tex_for(mat_name, kind):
        norm = lambda s: ''.join(ch for ch in s.lower() if ch.isalnum())
        key = norm(mat_name)
        cands = []
        for low, path in files.items():
            base = os.path.basename(low)
            if kind not in base:
                continue
            stem = low.rsplit('.', 1)[0]
            stem = stem.replace('albedo', '').replace('normal', '').strip('_- ')
            score = 0
            if norm(stem).startswith(key):
                score = len(key)
            elif key.startswith(norm(stem)):
                score = len(stem)
            if score:
                cands.append((score, path))
        cands.sort(reverse=True)
        return cands[0][1] if cands else None

    ALIAS = {'GreenCap': 'Cap', 'HeadphonesT': 'Headphones'}
    for m in list(bpy.data.materials):
        if not m.users:
            continue
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
        bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); bsdf.location = (280, 0)
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
        bsdf.inputs['Roughness'].default_value = .78
        bsdf.inputs['Metallic'].default_value = 0.0
        query = ALIAS.get(m.name, m.name)
        alb = tex_for(query, 'albedo')
        nor = tex_for(query, 'normal')
        if alb:
            n = nt.nodes.new('ShaderNodeTexImage'); n.location = (-380, 260)
            n.image = bpy.data.images.load(alb, check_existing=True)
            n.image.colorspace_settings.name = 'sRGB'
            nt.links.new(n.outputs['Color'], bsdf.inputs['Base Color'])
        if nor:
            n = nt.nodes.new('ShaderNodeTexImage'); n.location = (-380, -220)
            n.image = bpy.data.images.load(nor, check_existing=True)
            n.image.colorspace_settings.name = 'Non-Color'
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (-80, -220)
            nt.links.new(n.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
        if 'eye' in m.name.lower():
            bsdf.inputs['Roughness'].default_value = .15
        print('MAT', m.name, 'albedo', os.path.basename(alb) if alb else '-',
              'normal', os.path.basename(nor) if nor else '-')


def add_hip_offset(act, dy):
    if abs(dy) < 0.005:
        return
    for fc in act.fcurves:
        if fc.data_path == 'pose.bones["mixamorig:Hips"].location' and fc.array_index == 1:
            for kp in fc.keyframe_points:
                kp.co[1] += dy
            fc.update()
            return


def min_foot_z(arm, start, end):
    lo = None
    for f in range(start, end + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        for n in ('mixamorig:LeftToeBase', 'mixamorig:RightToeBase'):
            pb = arm.pose.bones.get(n)
            if pb:
                z = pb.tail.z
                lo = z if lo is None else min(lo, z)
    return lo


def setup_qa_scene(center, size):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = 640
    sc.render.resolution_y = 900
    sc.render.image_settings.file_format = 'PNG'
    sc.eevee.taa_render_samples = 12
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('World')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.035, 0.038, 0.045, 1)
    bg.inputs[1].default_value = 0.55

    bpy.ops.mesh.primitive_plane_add(size=8, location=(center.x, center.y, 0))
    gm = bpy.data.materials.new('chao_qa'); gm.use_nodes = True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.14, 0.15, 0.17, 1)
    gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    bpy.context.object.data.materials.append(gm)

    bpy.ops.object.light_add(type='SUN', location=(0, 0, 6))
    sun = bpy.context.object; sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(55), 0, math.radians(-35))
    bpy.ops.object.light_add(type='AREA', location=(-3, -3, 3))
    fill = bpy.context.object; fill.data.energy = 300; fill.data.size = 4
    fill.rotation_euler = (Vector((0, 0, 1.0)) - fill.location).to_track_quat('-Z', 'Y').to_euler()

    bpy.ops.object.camera_add(location=(2.8, -3.5, 1.35))
    cam = bpy.context.object; cam.data.lens = 65
    cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    return cam


def render_qa(arm, actions, cam):
    sc = bpy.context.scene
    for cid, frame in QA_CLIPS.items():
        act = actions.get(cid)
        if not act:
            continue
        set_action(arm, act)
        f = min(max(frame, int(act.frame_range[0])), int(act.frame_range[1]))
        sc.frame_set(f)
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(QA_DIR, cid + '.png')
        bpy.ops.render.render(write_still=True)
        print('QA', cid, 'frame', f)


def resize_images():
    import shutil
    if os.path.isdir(TMP_TEX):
        shutil.rmtree(TMP_TEX, ignore_errors=True)
    os.makedirs(TMP_TEX, exist_ok=True)
    done = set()
    for img in list(bpy.data.images):
        if img.name in ('Render Result', 'Viewer Node') or img.size[0] == 0 or img.size[1] == 0:
            continue
        if img.name in done:
            continue
        done.add(img.name)
        name = img.name
        side = 2048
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


def export_glb(arm, meshes, actions):
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = None
    for t in list(arm.animation_data.nla_tracks):
        arm.animation_data.nla_tracks.remove(t)
    for cid, act in actions.items():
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
    tex_bytes = sum(js['bufferViews'][im['bufferView']].get('byteLength', 0) for im in imgs if im.get('bufferView') is not None)
    print('GLB magic', magic, 'version', ver, 'total', total)
    print('GLB animacoes', len(anims), anims)
    print('GLB imagens', len(imgs), 'bytes', tex_bytes, [im.get('mimeType') for im in imgs])
    print('GLB malhas', len(js.get('meshes', [])), 'materiais', len(js.get('materials', [])),
          'skins', len(js.get('skins', [])), 'nos', len(js.get('nodes', [])))
    missing = set(CLIPS) - set(anims)
    print('GLB faltando:', sorted(missing), 'extras:', sorted(set(anims) - set(CLIPS)))
    mins = [1e9] * 3; maxs = [-1e9] * 3
    for m in js.get('meshes', []):
        for p in m.get('primitives', []):
            ai = p.get('attributes', {}).get('POSITION')
            if ai is None:
                continue
            a = js['accessors'][ai]
            if 'min' in a:
                for i in range(3):
                    mins[i] = min(mins[i], a['min'][i]); maxs[i] = max(maxs[i], a['max'][i])
    print('GLB POSITION bounds', [round(v, 1) for v in mins], [round(v, 1) for v in maxs],
          'size', [round(maxs[i] - mins[i], 1) for i in range(3)])
    roots = js['scenes'][0]['nodes']
    for i in roots:
        nd = js['nodes'][i]
        print('GLB root', i, nd.get('name'), 'scale', nd.get('scale'), 'translation', nd.get('translation'))
    print('GLB bones', len(js['skins'][0]['joints']) if js.get('skins') else 0)


def main():
    only, qa, export = args()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30

    objs = import_fbx(MIL_FBX)
    arm = next(o for o in objs if o.type == 'ARMATURE')
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    arm.name = 'Armature'
    print('military:', arm.name, 'ossos:', len(arm.data.bones), 'malhas:', len(meshes))

    # altura: 1,84 m (mesma do soldado)
    top = arm.data.bones['mixamorig:HeadTop_End'].head_local.z
    low = min(arm.data.bones[n].head_local.z for n in ('mixamorig:LeftToeBase', 'mixamorig:RightToeBase'))
    factor = TARGET_HEIGHT / (top - low)
    arm.scale = (factor, factor, factor)
    bpy.context.view_layer.update()
    print('escala', round(factor, 5), 'altura alvo', TARGET_HEIGHT)

    relink_and_materials()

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

        targets = []
        for pb in arm.pose.bones:
            if not src.pose.bones.get(pb.name):
                continue
            c = pb.constraints.new('COPY_ROTATION')
            c.name = 'RT_ROT'; c.target = src; c.subtarget = pb.name
            c.target_space = 'WORLD'; c.owner_space = 'WORLD'
            if pb.name == 'mixamorig:Hips':
                cl = pb.constraints.new('COPY_LOCATION')
                cl.name = 'RT_LOC'; cl.target = src; cl.subtarget = pb.name
                cl.target_space = 'WORLD'; cl.owner_space = 'WORLD'
            targets.append(pb.name)

        set_action(arm, None)
        bpy.context.view_layer.objects.active = arm
        arm.select_set(True)
        bpy.ops.object.mode_set(mode='POSE')
        bpy.ops.pose.select_all(action='DESELECT')
        for n in targets:
            pb = arm.pose.bones.get(n)
            if pb:
                pb.bone.select = True
        bpy.context.scene.frame_start = start
        bpy.context.scene.frame_end = end
        bpy.context.scene.frame_set(start)
        bpy.context.view_layer.update()
        bpy.ops.nla.bake(frame_start=start, frame_end=end, step=1, only_selected=True,
                         visual_keying=True, clear_constraints=True, clear_parents=False,
                         use_current_action=False, bake_types={'POSE'})
        bpy.ops.object.mode_set(mode='OBJECT')

        baked = arm.animation_data.action
        baked.name = cid
        baked.use_fake_user = True
        actions[cid] = baked
        set_action(arm, baked)

        if not any(k in cid for k in SKIP_FOOT_FIX):
            lo = min_foot_z(arm, start, end)
            rest = arm.data.bones['mixamorig:LeftToeBase'].tail_local.z
            dy = rest - lo
            if abs(dy) > 0.02:
                dy = max(-0.12, min(0.12, dy))
                add_hip_offset(baked, dy)
                print(f'  pe: min {lo:.3f} m, repouso {rest:.3f} m -> quadril {dy:+.3f} m')
            else:
                print(f'  pe ok: min {lo:.3f} m (repouso {rest:.3f})')
        else:
            print('  pe: pulo/morte, sem correção')

        set_action(arm, None)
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
        cam = setup_qa_scene(Vector((0, 0, 0)), Vector((1, 1, 1.84)))
        render_qa(arm, actions, cam)
        for o in list(bpy.data.objects):
            if o.type in {'CAMERA', 'LIGHT'} or (o.type == 'MESH' and o.name.startswith('Plane')):
                bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print('BLEND', OUT_BLEND)

    if export:
        resize_images()
        export_glb(arm, meshes, actions)
        glb_stats(OUT_GLB)
    print('OK')


main()
