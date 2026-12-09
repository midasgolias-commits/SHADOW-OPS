"""Assa as animações no Thug 2 (rig do bot ajustado) e exporta o GLB.

O rig do Thug é o do bot (Mixamo, 41 ossos, A-pose), mas com os braços alongados
para caber na malha. Para as animações ficarem certas mesmo com o rig diferente,
cada clipe é preso por Copy Rotation/Location em espaço de mundo e assado.

Uso:
  blender --background --factory-startup --python tools/thug2/bake_thug2.py -- [--clips id1,id2] [--no-qa] [--no-export]
"""
import bpy, os, sys, json, struct, math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
BLEND = os.path.join(ROOT, "renders", "characters", "thug2", "thug2_rigged_v2.blend")
ANIMS = os.path.join(ROOT, "assets", "anims")
OUT_GLB = os.path.join(ROOT, "assets", "characters", "thug2.glb")
QA = os.path.join(ROOT, "renders", "characters", "thug2", "qa_baked")
os.makedirs(QA, exist_ok=True)

CLIPS = {
    "idle": ("with gun", "Rifle Idle"), "fire": ("with gun", "idle Firing Rifle"),
    "reload": ("with gun", "Reload idle"), "death": ("with gun", "Death animation"),
    "jump": ("with gun", "Rifle Jump Idle"), "jump_run": ("with gun", "Jump Running Forward"),
    "walk_f": ("with gun", "Walk Forward"), "walk_b": ("with gun", "walk Backwards Rifle"),
    "walk_l": ("with gun", "Walk Left"), "walk_r": ("with gun", "Walk Right"),
    "run_f": ("with gun", "Run Forward"), "run_b": ("with gun", "Run Backward Rifle"),
    "run_l": ("with gun", "Run Left"), "run_r": ("with gun", "Run Right"),
    "run_fl": ("with gun", "Run Forward Left"), "run_fr": ("with gun", "Run Forward Right"),
    "crouch_idle": ("crouch with rifle", "Crouch Idle"), "crouch_f": ("crouch with rifle", "Crouching Forward"),
    "crouch_b": ("crouch with rifle", "Crouching Backward"), "crouch_l": ("crouch with rifle", "Crouching Left"),
    "crouch_r": ("crouch with rifle", "Crouching Right"), "crouch_fire": ("crouch with rifle", "crouch Fire idle"),
    "crouch_reload": ("crouch with rifle", "Crouch reload idle"), "crouch_death": ("crouch with rifle", "Crouch Death"),
    "pistol_idle": ("with pistol", "pistol idle"), "pistol_walk_f": ("with pistol", "pistol walk"),
    "pistol_run_f": ("with pistol", "pistol run"), "pistol_walk_b": ("with pistol", "pistol walk backward"),
    "pistol_run_b": ("with pistol", "pistol run backward"), "pistol_l": ("with pistol", "pistol strafe"),
    "pistol_r": ("with pistol", "pistol strafe (2)"), "pistol_jump": ("with pistol", "pistol jump"),
    "pistol_jump_run": ("with pistol", "pistol jump (2)"), "pistol_crouch": ("with pistol", "pistol kneeling idle"),
    "pistol_kneel_down": ("with pistol", "pistol stand to kneel"), "pistol_kneel_up": ("with pistol", "pistol kneel to stand"),
}
QA_CLIPS = {'idle': 10, 'walk_f': 14, 'run_f': 9, 'fire': 8, 'reload': 24, 'death': 35,
            'crouch_idle': 10, 'pistol_idle': 10, 'jump': 12}
SKIP_FOOT = ('jump', 'death')


def args():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    only = None; qa = True; exp = True
    for i, x in enumerate(a):
        if x == '--clips' and i + 1 < len(a): only = [s.strip() for s in a[i + 1].split(',') if s.strip()]
        elif x == '--no-qa': qa = False
        elif x == '--no-export': exp = False
    return only, qa, exp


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


def min_foot_world(arm, start, end):
    lo = None
    for f in range(start, end + 1):
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        for n in ('mixamorig:LeftToeBase', 'mixamorig:RightToeBase'):
            pb = arm.pose.bones.get(n)
            if pb:
                z = (arm.matrix_world @ pb.tail).z
                lo = z if lo is None else min(lo, z)
    return lo


def add_hip_world_z(arm, act, dz_world):
    if abs(dz_world) < 0.005:
        return
    M = arm.matrix_world.to_3x3().inverted()
    d = M @ Vector((0, 0, dz_world))
    for fc in act.fcurves:
        if fc.data_path == 'pose.bones["mixamorig:Hips"].location':
            for kp in fc.keyframe_points:
                kp.co[1] += d[fc.array_index]
            fc.update()
            return


def setup_qa():
    camd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', camd)
    bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam; camd.lens = 60
    cam.location = Vector((2.5, -3.6, 1.5))
    cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE_NEXT'
    sc.render.resolution_x = 640; sc.render.resolution_y = 900; sc.eevee.taa_render_samples = 16
    sc.view_settings.view_transform = 'AgX'
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, 0))
    fl = bpy.context.object
    fm = bpy.data.materials.new('f'); fm.use_nodes = True
    fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); fb.inputs['Base Color'].default_value = (.17, .18, .2, 1)
    fl.data.materials.append(fm)
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = .8
    def area(name, loc, e, c, s):
        d = bpy.data.lights.new(name, 'AREA'); d.energy = e; d.color = c; d.size = s
        o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((0, 0, 1)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    area('K', (2.5, -3.5, 2), 800, (1, .95, .9), 3.5)
    area('F', (-3, -2, 1), 350, (.7, .8, 1), 4)
    area('R', (0, 3.5, 2.5), 600, (1, .9, .8), 3)


def main():
    only, qa, exp = args()
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    arm = bpy.data.objects['Armature']; mesh = bpy.data.objects['Thug2']
    bpy.context.scene.render.fps = 30
    actions = {}
    ids = only or list(CLIPS)
    for i, cid in enumerate(ids):
        folder, name = CLIPS[cid]
        path = os.path.join(ANIMS, folder, name + '.fbx')
        print(f'--- [{i+1}/{len(ids)}] {cid}')
        objs = import_fbx(path)
        src = next((o for o in objs if o.type == 'ARMATURE'), None)
        if not src:
            print('SEM ARMATURE'); continue
        act = src.animation_data.action if src.animation_data else None
        if act is None:
            act = next((a for a in bpy.data.actions if a.fcurves), None)
        start, end = int(act.frame_range[0]), int(act.frame_range[1])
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
        bpy.context.view_layer.objects.active = arm; arm.select_set(True)
        bpy.ops.object.mode_set(mode='POSE')
        bpy.ops.pose.select_all(action='DESELECT')
        for n in targets:
            pb = arm.pose.bones.get(n)
            if pb:
                pb.bone.select = True
        bpy.context.scene.frame_start = start; bpy.context.scene.frame_end = end
        bpy.context.scene.frame_set(start); bpy.context.view_layer.update()
        bpy.ops.nla.bake(frame_start=start, frame_end=end, step=1, only_selected=True,
                         visual_keying=True, clear_constraints=True, clear_parents=False,
                         use_current_action=False, bake_types={'POSE'})
        bpy.ops.object.mode_set(mode='OBJECT')
        baked = arm.animation_data.action
        baked.name = cid; baked.use_fake_user = True
        actions[cid] = baked
        set_action(arm, baked)
        if not any(k in cid for k in SKIP_FOOT):
            lo = min_foot_world(arm, start, end)
            rest = (arm.matrix_world @ arm.data.bones['mixamorig:LeftToeBase'].tail_local).z
            dz = rest - lo
            if abs(dz) > 0.02:
                dz = max(-0.12, min(0.12, dz))
                add_hip_world_z(arm, baked, dz)
                print(f'  pe: min {lo:.3f} repouso {rest:.3f} -> quadril {dz:+.3f} m')
            else:
                print(f'  pe ok: min {lo:.3f} repouso {rest:.3f}')
        else:
            print('  pe: pulo/morte sem correção')
        set_action(arm, None)
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)
        try:
            bpy.data.actions.remove(act, do_unlink=True)
        except Exception:
            pass
        bpy.context.view_layer.update()
    print('TOTAL ACOES', len(actions))

    if qa:
        bpy.ops.object.mode_set(mode='OBJECT')
        setup_qa()
        sc = bpy.context.scene
        for cid, frame in QA_CLIPS.items():
            act = actions.get(cid)
            if not act:
                continue
            set_action(arm, act)
            f = min(max(frame, int(act.frame_range[0])), int(act.frame_range[1]))
            sc.frame_set(f); bpy.context.view_layer.update()
            sc.render.filepath = os.path.join(QA, cid + '.png')
            bpy.ops.render.render(write_still=True)
            print('QA', cid)
        for o in list(bpy.data.objects):
            if o.type in {'CAMERA', 'LIGHT'} or (o.type == 'MESH' and o.name.startswith('Plane')):
                bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "renders", "characters", "thug2", "thug2_baked.blend"))
    print('BLEND salvo')

    if exp:
        if arm.animation_data is None:
            arm.animation_data_create()
        arm.animation_data.action = None
        for t in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(t)
        for cid, act in actions.items():
            tr = arm.animation_data.nla_tracks.new(); tr.name = cid
            st = tr.strips.new(cid, int(act.frame_range[0]), act); st.name = cid
            tr.mute = True
        bpy.ops.object.select_all(action='DESELECT')
        arm.select_set(True); mesh.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.export_scene.gltf(
            filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=False,
            export_yup=True, export_skins=True, export_morph=False,
            export_animations=True, export_animation_mode='ACTIONS', export_nla_strips=True,
            export_anim_single_armature=True, export_optimize_animation_size=True,
            export_optimize_animation_keep_anim_armature=True, export_force_sampling=True,
            export_frame_range=False, export_rest_position_armature=True,
            export_materials='EXPORT', export_image_format='WEBP', export_image_quality=82,
            export_cameras=False, export_lights=False,
        )
        print('GLB', OUT_GLB, os.path.getsize(OUT_GLB), 'bytes')
        data = open(OUT_GLB, 'rb').read()
        clen = struct.unpack_from('<I', data, 12)[0]
        js = json.loads(data[20:20 + clen].decode('utf-8'))
        anims = [a.get('name') for a in js.get('animations', [])]
        print('GLB anims', len(anims), anims)
        print('GLB skins', len(js.get('skins', [])), 'meshes', len(js.get('meshes', [])), 'nodes', len(js.get('nodes', [])))
        for i in js['scenes'][0]['nodes']:
            nd = js['nodes'][i]
            print('GLB root', i, nd.get('name'), 'scale', nd.get('scale'), 'translation', nd.get('translation'))
    print('OK')


main()
