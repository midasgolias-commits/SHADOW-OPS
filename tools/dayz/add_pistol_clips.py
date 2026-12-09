"""Adiciona os clipes do pacote 'with pistol' ao personagem AccuRIG do jogo.

Abre qa/accurig/man_accurig_build.blend (ja com as 42 acoes do fuzil), importa cada
FBX do pacote de pistola, retargeta para o mesmo rig (mesma funcao do build_accurig)
e exporta assets/characters/game/man_game_accurig.glb com as acoes novas.

Uso:
  blender --background --python tools\\dayz\\add_pistol_clips.py
"""
import bpy, os, sys, math

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BLEND = os.path.join(ROOT, "qa", "accurig", "man_accurig_build.blend")
SRC_DIR = os.path.join(ROOT, "assets", "anims", "with pistol")
OUT_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_accurig.glb")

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

# arquivo -> nome do clipe no jogo
CLIPS = {
    "pistol idle.fbx": "pistol_idle",
    "pistol walk.fbx": "pistol_walk_f",
    "pistol walk backward.fbx": "pistol_walk_b",
    "pistol strafe.fbx": "pistol_walk_l",
    "pistol strafe (2).fbx": "pistol_walk_r",
    "pistol walk arc.fbx": "pistol_walk_fl",
    "pistol walk arc (2).fbx": "pistol_walk_fr",
    "pistol walk backward arc.fbx": "pistol_walk_bl",
    "pistol walk backward arc (2).fbx": "pistol_walk_br",
    "pistol run.fbx": "pistol_run_f",
    "pistol run backward.fbx": "pistol_run_b",
    "pistol run arc.fbx": "pistol_run_fl",
    "pistol run arc (2).fbx": "pistol_run_fr",
    "pistol run backward arc.fbx": "pistol_run_bl",
    "pistol run backward arc (2).fbx": "pistol_run_br",
    "pistol jump.fbx": "pistol_jump",
    "pistol jump (2).fbx": "pistol_jump_run",
    "pistol kneeling idle.fbx": "pistol_crouch",
    "pistol stand to kneel.fbx": "pistol_kneel_down",
    "pistol kneel to stand.fbx": "pistol_kneel_up",
}


def fcurves_of(act):
    """Blender 5: as fcurves ficam nos channelbags das camadas, nao mais em action.fcurves."""
    try:
        return list(act.fcurves)
    except Exception:
        pass
    out = []
    for L in getattr(act, "layers", []):
        for S in getattr(L, "strips", []):
            for B in getattr(S, "channelbags", []):
                out.extend(B.fcurves)
    return out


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
        q = d.rotation_difference(__import__("mathutils").Vector((sx, 0, 0)))
        M = __import__("mathutils").Matrix.Translation(h) @ q.to_matrix().to_4x4() @ __import__("mathutils").Matrix.Translation(-h)
        b.matrix = M @ b.matrix
        bpy.context.view_layer.update()
    W = src.matrix_world.to_quaternion()
    ref = {b.name: (W @ b.matrix.to_quaternion()).copy() for b in src.pose.bones}
    clear_pose(src)
    return ref


def retarget_action(src, tgt, act, new_name, tpose_ref, rest_rot):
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

    fcs = fcurves_of(new)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    print("  ", act.name, "->", new.name, "frames", start, end, "fcurves", len(fcs))
    return new


def main():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    bpy.context.scene.render.fps = 60
    bpy.context.scene.render.fps_base = 1.0
    tgt = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    print("TGT", tgt.name, len(tgt.data.bones), "actions", len(bpy.data.actions))
    from mathutils import Vector, Matrix  # noqa
    # deixa as funcoes usarem os atalhos
    globals()["Vector"] = Vector; globals()["Matrix"] = Matrix

    rest_rot = {b.name: b.matrix_local.to_quaternion().copy() for b in tgt.data.bones}
    for fname, clip in sorted(CLIPS.items()):
        path = os.path.join(SRC_DIR, fname)
        if not os.path.exists(path):
            print("FALTA", path); continue
        before_o = set(bpy.data.objects); before_a = set(bpy.data.actions)
        bpy.ops.import_scene.fbx(filepath=path)
        new_o = [o for o in bpy.data.objects if o not in before_o]
        src = next((o for o in new_o if o.type == "ARMATURE"), None)
        if not src:
            print("SEM ARMATURE", fname); continue
        acts = [a for a in bpy.data.actions if a not in before_a]
        act = src.animation_data.action if src.animation_data and src.animation_data.action else (max(acts, key=lambda a: a.frame_range[1]) if acts else None)
        if not act:
            print("SEM ACTION", fname); continue
        print("IMPORT", fname, "src", src.name, "act", act.name, tuple(act.frame_range))
        if clip in bpy.data.actions:
            bpy.data.actions.remove(bpy.data.actions[clip])
        try:
            retarget_action(src, tgt, act, clip, make_tpose_ref(src), rest_rot)
        except Exception as e:
            print("ERRO", fname, e)
            raise
        for o in new_o:
            bpy.data.objects.remove(o, do_unlink=True)
        for a in acts:
            if a.name in bpy.data.actions and a.users == 0:
                bpy.data.actions.remove(a)

    print("ACOES FINAIS", len(bpy.data.actions))
    idle = bpy.data.actions.get("idle") or next(iter(bpy.data.actions), None)
    if idle:
        tgt.animation_data.action = idle
        try:
            if idle.slots: tgt.animation_data.action_slot = idle.slots[0]
        except Exception:
            pass
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    print("SALVO", BLEND)
    bpy.ops.object.select_all(action="DESELECT")
    mesh = next(o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 100)
    tgt.select_set(True); mesh.select_set(True)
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


main()
