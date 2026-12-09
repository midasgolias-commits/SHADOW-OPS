"""Monta o personagem com o rig do AccuRIG (CC_Base) + as 42 animacoes do jogo.

- renomeia os ossos mapeados do CC para mixamorig:* (o codigo/IK/armas continua igual)
- retargeta as 42 acoes Mixamo (A-pose) para o rig novo (T-pose)
- usa as texturas/materiais originais do jogo
- exporta assets/characters/game/man_game_accurig.glb

Uso:
  blender --background --python tools\\dayz\\build_accurig.py
  blender --background --python tools\\dayz\\build_accurig.py -- --no-export
"""
import bpy, os, sys, math, json
from mathutils import Vector, Quaternion, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_FBX = os.path.join(os.path.expanduser("~"), "Desktop", "novo rrig.fbx")
OUT_DIR = os.path.join(ROOT, "qa", "accurig")
OUT_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_accurig.glb")
os.makedirs(OUT_DIR, exist_ok=True)
EXPORT = "--no-export" not in sys.argv
ONLY = set()
for _a in sys.argv:
    if _a.startswith("--only="):
        ONLY = set(x for x in _a.split("=", 1)[1].split(",") if x)

PAIRS = {
    "mixamorig:Hips": "CC_Base_Hip",
    "mixamorig:Spine": "CC_Base_Waist",
    "mixamorig:Spine1": "CC_Base_Spine01",
    "mixamorig:Spine2": "CC_Base_Spine02",
    "mixamorig:Neck": "CC_Base_NeckTwist01",
    "mixamorig:Head": "CC_Base_Head",
    "mixamorig:LeftShoulder": "CC_Base_L_Clavicle",
    "mixamorig:LeftArm": "CC_Base_L_Upperarm",
    "mixamorig:LeftForeArm": "CC_Base_L_Forearm",
    "mixamorig:LeftHand": "CC_Base_L_Hand",
    "mixamorig:RightShoulder": "CC_Base_R_Clavicle",
    "mixamorig:RightArm": "CC_Base_R_Upperarm",
    "mixamorig:RightForeArm": "CC_Base_R_Forearm",
    "mixamorig:RightHand": "CC_Base_R_Hand",
    "mixamorig:LeftUpLeg": "CC_Base_L_Thigh",
    "mixamorig:LeftLeg": "CC_Base_L_Calf",
    "mixamorig:LeftFoot": "CC_Base_L_Foot",
    "mixamorig:LeftToeBase": "CC_Base_L_ToeBase",
    "mixamorig:RightUpLeg": "CC_Base_R_Thigh",
    "mixamorig:RightLeg": "CC_Base_R_Calf",
    "mixamorig:RightFoot": "CC_Base_R_Foot",
    "mixamorig:RightToeBase": "CC_Base_R_ToeBase",
}
for side, pfx in (("Left", "L"), ("Right", "R")):
    for f, cf in (("Thumb", "Thumb"), ("Index", "Index"), ("Middle", "Mid"), ("Ring", "Ring"), ("Pinky", "Pinky")):
        for i in (1, 2, 3):
            PAIRS[f"mixamorig:{side}Hand{f}{i}"] = f"CC_Base_{pfx}_{cf}{i}"


def clear_pose(arm):
    if arm.animation_data:
        arm.animation_data_clear()
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()


def set_action(arm, act):
    if not arm.animation_data:
        arm.animation_data_create()
    arm.animation_data.action = act
    try:
        slots = list(act.slots)
        if slots:
            arm.animation_data.action_slot = slots[0]
    except Exception:
        pass


def make_tpose_ref(src):
    clear_pose(src)
    for side, sx in (("Left", 1.0), ("Right", -1.0)):
        b = src.pose.bones[f"mixamorig:{side}Arm"]
        c = src.pose.bones[f"mixamorig:{side}ForeArm"]
        h = b.head.copy()
        d = (c.head - h).normalized()
        q = d.rotation_difference(Vector((sx, 0, 0)))
        M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
        b.matrix = M @ b.matrix
        bpy.context.view_layer.update()
    W = src.matrix_world.to_quaternion()
    ref = {b.name: (W @ b.matrix.to_quaternion()).copy() for b in src.pose.bones}
    clear_pose(src)
    return ref


def retarget_action(src, tgt, act, old_name, new_name, tpose_ref, rest_rot):
    Ws = src.matrix_world.to_quaternion()
    Wt = tgt.matrix_world.to_quaternion()
    Wti = Wt.inverted()
    Mw_s, Mw_t = src.matrix_world, tgt.matrix_world
    Mw_ti = Mw_t.inverted()

    set_action(src, act)
    start, end = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    new = bpy.data.actions.new(new_name)
    new.use_fake_user = True
    if not tgt.animation_data:
        tgt.animation_data_create()
    tgt.animation_data.action = new
    try:
        if new.slots:
            tgt.animation_data.action_slot = new.slots[0]
    except Exception:
        pass
    for pb in tgt.pose.bones:
        pb.matrix_basis.identity()
        pb.rotation_mode = "QUATERNION"

    src_names = set(b.name for b in src.data.bones)
    tgt_names = set(b.name for b in tgt.data.bones)
    pairs = [(n, n) for n in PAIRS.keys() if n in src_names and n in tgt_names]
    tgt_bones = {b.name: b for b in tgt.data.bones}

    def _depth(b):
        d = 0
        p = b.parent
        while p:
            d += 1
            p = p.parent
        return d
    ordered_bones = sorted(tgt.data.bones, key=_depth)

    scene = bpy.context.scene
    for f in range(start, end + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        s_pose = {n: (Ws @ src.pose.bones[n].matrix.to_quaternion()).copy() for n, _ in pairs}
        s_h = src.pose.bones["mixamorig:Hips"]
        s_head_world = Mw_s @ s_h.head
        s_rest_world = Mw_s @ src.data.bones["mixamorig:Hips"].head_local
        t_rest_world = Mw_t @ tgt.data.bones["mixamorig:Hips"].head_local
        t_head_des = Mw_ti @ (t_rest_world + (s_head_world - s_rest_world))
        src_of = {t: s for s, t in pairs}
        des_all = {}
        # percorre TODOS os ossos (inclusive os intermediarios do CC) para propagar a
        # rotacao desejada; antes, CC_Base_Pelvis/NeckTwist02 ficavam no repouso e os
        # filhos (pernas, cabeca) herdavam 48-55 graus de erro
        for tb in ordered_bones:
            t = tb.name
            if t in src_of:
                s = src_of[t]
                D = s_pose[s] @ tpose_ref[s].inverted()
                des = (Wti @ (D @ (Wt @ rest_rot[t]))).normalized()
                pb = tgt.pose.bones[t]
                pb.rotation_mode = "QUATERNION"
                if t == "mixamorig:Hips":
                    M = des.to_matrix().to_4x4()
                    M.translation = t_head_des
                    pb.matrix = M
                    pb.keyframe_insert(data_path="location", frame=f)
                    pb.keyframe_insert(data_path="rotation_quaternion", frame=f)
                else:
                    p = tb.parent
                    pr = rest_rot[p.name] if p else rest_rot[t]
                    pd = des_all.get(p.name, pr) if p else rest_rot[t]
                    base = (pd @ pr.inverted() @ rest_rot[t]).normalized()
                    q = (base.inverted() @ des).normalized()
                    pb.rotation_quaternion = q
                    pb.keyframe_insert(data_path="rotation_quaternion", frame=f)
                des_all[t] = des
            else:
                p = tb.parent
                pr = rest_rot[t]
                if p is None:
                    des_all[t] = pr
                else:
                    pd = des_all.get(p.name, rest_rot[p.name])
                    des_all[t] = (pd @ rest_rot[p.name].inverted() @ pr).normalized()

    for fc in new.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    print("  ", old_name, "->", new.name, "frames", start, end, "fcurves", len(new.fcurves))
    return new


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # o GLB de origem e 60 fps; importar a 24 fps truncava os clipes (0-51 em vez de 0-127)
    bpy.context.scene.render.fps = 60
    bpy.context.scene.render.fps_base = 1.0
    print("FPS", bpy.context.scene.render.fps)
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)
    src = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    src_mesh = next(o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 100)
    src.hide_render = True; src_mesh.hide_render = True
    src_action_names = [a.name for a in bpy.data.actions]
    if ONLY:
        src_action_names = [n for n in src_action_names if n in ONLY]
    print("CLIPS", len(src_action_names), sorted(src_action_names))

    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=TGT_FBX)
    new_objs = [o for o in bpy.data.objects if o not in before]
    tgt = next(o for o in new_objs if o.type == "ARMATURE")
    tgt_mesh = next(o for o in new_objs if o.type == "MESH" and len(o.data.vertices) > 100)
    bpy.context.scene.render.fps = 60
    bpy.context.scene.render.fps_base = 1.0
    print("SRC", src.name, len(src.data.bones), "TGT", tgt.name, len(tgt.data.bones), "MESH", len(tgt_mesh.data.vertices), "FPS", bpy.context.scene.render.fps)

    # 1. renomeia ossos + vertex groups CC -> mixamorig
    ren = {v: k for k, v in PAIRS.items()}
    renamed = 0
    for old, new in ren.items():
        b = tgt.data.bones.get(old)
        if b:
            b.name = new; renamed += 1
    for vg in tgt_mesh.vertex_groups:
        if vg.name in ren:
            vg.name = ren[vg.name]
    print("RENAMED", renamed, "bones")

    # 2. texturas/materiais do jogo
    if len(src_mesh.data.materials) == len(tgt_mesh.data.materials):
        # troca o material de cada slot NO LUGAR (clear() zerava o material_index das faces)
        for i, m in enumerate(src_mesh.data.materials):
            tgt_mesh.data.materials[i] = m
        print("MATERIAIS", [m.name for m in tgt_mesh.data.materials])
    else:
        print("AVISO: numero de materiais diferente", len(src_mesh.data.materials), len(tgt_mesh.data.materials))

    # 3. T-pose de referencia + rest do destino
    tpose_ref = make_tpose_ref(src)
    rest_rot = {b.name: b.matrix_local.to_quaternion().copy() for b in tgt.data.bones}

    # 4. retarget das 42 acoes (renomeia as de origem para liberar os nomes)
    clips = [a for a in bpy.data.actions if a.name in src_action_names]
    original = {a.name: a for a in clips}
    for name, a in original.items():
        a.name = "SRC_" + name
    for name, a in sorted(original.items()):
        try:
            retarget_action(src, tgt, a, name, name, tpose_ref, rest_rot)
        except Exception as e:
            print("ERRO", name, e)
            raise

    # remove acoes antigas (origem renomeadas como SRC_ e as do FBX)
    keep = set(src_action_names)
    for a in list(bpy.data.actions):
        if a.name not in keep:
            bpy.data.actions.remove(a)

    # deixa a acao idle no armature para o export
    idle = bpy.data.actions.get("idle") or next(iter(bpy.data.actions), None)
    if idle:
        tgt.animation_data.action = idle
        try:
            if idle.slots: tgt.animation_data.action_slot = idle.slots[0]
        except Exception:
            pass

    # remove a origem (o blend fica so com o rig novo; a origem esta no GLB de referencia)
    for o in list(bpy.data.objects):
        if o in (src, src_mesh):
            bpy.data.objects.remove(o, do_unlink=True)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT_DIR, "man_accurig_build.blend"))
    print("SALVO", os.path.join(OUT_DIR, "man_accurig_build.blend"))

    if EXPORT:
        bpy.ops.object.select_all(action="DESELECT")
        tgt.select_set(True); tgt_mesh.select_set(True)
        bpy.context.view_layer.objects.active = tgt
        kw = dict(filepath=OUT_GLB, export_format="GLB", use_selection=True,
                  export_yup=True, export_texcoords=True, export_normals=True,
                  export_materials="EXPORT", export_image_format="AUTO",
                  export_animations=True, export_animation_mode="ACTIONS",
                  export_nla_strips=False, export_anim_single_armature=True,
                  export_bake_animation=False)
        try:
            bpy.ops.export_scene.gltf(**kw)
        except TypeError as e:
            print("AJUSTE EXPORT", e)
            for k in ("export_anim_single_armature", "export_bake_animation", "export_image_format"):
                kw.pop(k, None)
            bpy.ops.export_scene.gltf(**kw)
        print("GLB", OUT_GLB, os.path.getsize(OUT_GLB))
    print("FIM")


main()
