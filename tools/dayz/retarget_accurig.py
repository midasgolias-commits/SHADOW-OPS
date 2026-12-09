"""Retarget Mixamo clips -> AccuRIG (CC_Base) skeleton, with a T-pose reference.

Uso:
  blender --background --python tools\\dayz\\retarget_accurig.py -- --clips idle,fire,turn_l --render
  blender --background --python tools\\dayz\\retarget_accurig.py -- --all --export

O esqueleto de origem (jogo) esta em A-pose; o do AccuRIG em T-pose.
Por isso o retarget usa uma T-pose de referencia da origem:
  D = pose_origem * tpose_origem^-1
  pose_destino = D * rest_destino
"""
import bpy, os, sys, math
from mathutils import Vector, Quaternion, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC_GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
TGT_FBX = os.path.join(os.path.expanduser("~"), "Desktop", "novo rrig.fbx")
OUT = os.path.join(ROOT, "qa", "accurig")
os.makedirs(OUT, exist_ok=True)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ALL = "--all" in ARGS
RENDER = "--render" in ARGS
EXPORT = "--export" in ARGS
CLIPS = []
if "--clips" in ARGS:
    CLIPS = ARGS[ARGS.index("--clips") + 1].split(",")

# ---------------------------------------------------------------- mapping
# origem (65 ossos Mixamo) -> destino (CC_Base)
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
    for f in ("Thumb", "Index", "Middle", "Ring", "Pinky"):
        for i in (1, 2, 3):
            PAIRS[f"mixamorig:{side}Hand{f}{i}"] = f"CC_Base_{pfx}_{f}{i}"


def load_src():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC_GLB)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    mesh = next(o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 100)
    return arm, mesh


def load_tgt():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=TGT_FBX)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    mesh = next(o for o in new if o.type == "MESH" and len(o.data.vertices) > 100)
    return arm, mesh, new


def clear_pose(arm):
    if arm.animation_data:
        arm.animation_data_clear()
    for pb in arm.pose.bones:
        pb.matrix_basis.identity()
    bpy.context.view_layer.update()


def make_tpose_ref(src):
    """T-pose de referencia do esqueleto de origem (A-pose -> bracos na horizontal)."""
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


def retarget_action(src, tgt, act, tpose_ref, rest_rot, rest_head, fps=30):
    Ws = src.matrix_world.to_quaternion()
    Wt = tgt.matrix_world.to_quaternion()
    Wti = Wt.inverted()
    Mw_s = src.matrix_world
    Mw_t = tgt.matrix_world
    Mw_ti = Mw_t.inverted()
    set_action(src, act)
    start, end = int(round(act.frame_range[0])), int(round(act.frame_range[1]))
    new = bpy.data.actions.new("ACC_" + act.name)
    if not tgt.animation_data:
        tgt.animation_data_create()
    tgt.animation_data.action = new
    try:
        if new.slots:
            tgt.animation_data.action_slot = new.slots[0]
    except Exception:
        pass
    clear_target_basis(tgt)

    # ordem pai -> filho
    order = []
    def walk(b):
        order.append(b.name)
        for c in b.children:
            walk(c)
    for b in tgt.data.bones:
        if b.parent is None:
            walk(b)

    src_bones = {b.name: b for b in src.data.bones}
    tgt_bones = {b.name: b for b in tgt.data.bones}
    pairs = [(s, t) for s, t in PAIRS.items() if s in src_bones and t in tgt_bones]
    # pai de destino para cada destino mapeado
    tgt_parent = {t: (tgt_bones[t].parent.name if tgt_bones[t].parent else None) for _, t in pairs}
    tgt_des_rot = {}

    scene = bpy.context.scene
    for f in range(start, end + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        # rotacoes de origem (mundo)
        s_pose = {s: (Ws @ src.pose.bones[s].matrix.to_quaternion()).copy() for s, _ in pairs}
        # destino pai -> filho
        for s, t in pairs:
            b = tgt_bones[t]
            D = s_pose[s] @ tpose_ref[s].inverted()
            des = (Wti @ (D @ (Wt @ rest_rot[t]))).normalized()
            tgt_des_rot[t] = des
            # base local
            if b.parent is None:
                base = rest_rot[t]
            else:
                p = b.parent.name
                pr = rest_rot[p] if p in rest_rot else tgt_bones[p].matrix_local.to_quaternion()
                pd = tgt_des_rot.get(p)
                if pd is None:
                    # pai nao mapeado: usa a rotacao de repouso (segue o pai pelo hierarchy)
                    pd = pr
                base = (pd @ pr.inverted() @ rest_rot[t]).normalized()
            q = (base.inverted() @ des).normalized()
            pb = tgt.pose.bones[t]
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = q
            pb.keyframe_insert(data_path="rotation_quaternion", frame=f)

        # quadril: translacao (bob/altura), tudo em mundo
        s_h = src.pose.bones["mixamorig:Hips"]
        t_h = tgt.pose.bones["CC_Base_Hip"]
        s_head_world = Mw_s @ s_h.head
        s_rest_world = Mw_s @ src.data.bones["mixamorig:Hips"].head_local
        delta_world = s_head_world - s_rest_world
        t_rest_world = Mw_t @ tgt.data.bones["CC_Base_Hip"].head_local
        t_head_des = Mw_ti @ (t_rest_world + delta_world)
        # matriz de quadril: rotacao desejada + cabeca desejada
        M = tgt_des_rot["CC_Base_Hip"].to_matrix().to_4x4()
        M.translation = t_head_des
        t_h.matrix = M
        t_h.keyframe_insert(data_path="location", frame=f)
        t_h.keyframe_insert(data_path="rotation_quaternion", frame=f)

    # interpolacao linear
    for fc in new.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    return new


def clear_target_basis(tgt):
    for pb in tgt.pose.bones:
        pb.matrix_basis.identity()
        pb.rotation_mode = "QUATERNION"


def clay(mat_name="CLAY"):
    m = bpy.data.materials.get(mat_name)
    if m:
        return m
    m = bpy.data.materials.new(mat_name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.52, 0.54, 0.58, 1)
    bsdf.inputs["Roughness"].default_value = 0.65
    return m


def prep_render(objs):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 620
    sc.render.resolution_y = 720
    sc.render.film_transparent = False
    w = bpy.data.worlds.get("QA_W") or bpy.data.worlds.new("QA_W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.66, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    # luz
    for name, loc, energy, size in (
        ("Key", (2.6, -3.2, 3.4), 420, 3.0),
        ("Fill", (-3.0, -2.4, 2.0), 160, 3.5),
        ("Rim", (0.8, 3.2, 3.0), 260, 2.5),
    ):
        if name in bpy.data.objects:
            continue
        L = bpy.data.lights.new(name, "AREA")
        L.energy = energy
        L.size = size
        ob = bpy.data.objects.new(name, L)
        sc.collection.objects.link(ob)
        ob.location = loc
        d = Vector((0, 0, 1.15)) - Vector(loc)
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if "QA_CAM" not in bpy.data.objects:
        cam = bpy.data.cameras.new("QA_CAM")
        ob = bpy.data.objects.new("QA_CAM", cam)
        sc.collection.objects.link(ob)
        cam.lens = 55
    ob = bpy.data.objects["QA_CAM"]
    sc.camera = ob
    ob.location = (1.75, -3.8, 1.55)
    d = Vector((0, 0, 1.05)) - Vector(ob.location)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    # chao
    if "QA_FLOOR" not in bpy.data.objects:
        bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
        fl = bpy.context.object
        fl.name = "QA_FLOOR"
        fl.data.materials.append(clay("CLAY_FLOOR"))
    # materiais clay
    for o in objs:
        if o.type != "MESH":
            continue
        o.data.materials.clear()
        o.data.materials.append(clay())
    # esconde o que nao for alvo
    return ob


def render_frame(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("SHOT", path)


def main():
    src, src_mesh = load_src()
    src_mesh.hide_render = True
    tgt, tgt_mesh, new_objs = load_tgt()
    tgt_mesh.hide_render = True
    print("SRC", src.name, len(src.data.bones), "TGT", tgt.name, len(tgt.data.bones))
    print("SRC_MW", [round(v, 4) for row in src.matrix_world for v in row])
    print("TGT_MW", [round(v, 4) for row in tgt.matrix_world for v in row])

    tpose_ref = make_tpose_ref(src)
    rest_rot = {b.name: b.matrix_local.to_quaternion().copy() for b in tgt.data.bones}
    rest_head = {b.name: b.head_local.copy() for b in tgt.data.bones}

    acts = [a for a in bpy.data.actions if a.name.startswith(("idle", "fire", "turn_l", "walk_f", "run_f", "crouch_f", "sprint_f", "jump"))]
    if CLIPS:
        acts = [a for a in bpy.data.actions if a.name in CLIPS]
    if ALL:
        acts = [a for a in bpy.data.actions if not a.name.startswith("ACC_")]
    acts = sorted(acts, key=lambda a: a.name)
    print("CLIPS", [a.name for a in acts])
    made = {}
    for act in acts:
        print("RETARGET", act.name)
        made[act.name] = retarget_action(src, tgt, act, tpose_ref, rest_rot, rest_head)

    if RENDER:
        prep_render([src_mesh, tgt_mesh])
        # renderiza origem e destino nos mesmos frames
        for act in acts:
            set_action(src, act)
            tgt.animation_data.action = made[act.name]
            try:
                if made[act.name].slots:
                    tgt.animation_data.action_slot = made[act.name].slots[0]
            except Exception:
                pass
            start, end = int(act.frame_range[0]), int(act.frame_range[1])
            for k in (0.25, 0.5, 0.75):
                f = int(round(start + (end - start) * k))
                bpy.context.scene.frame_set(f)
                bpy.context.view_layer.update()
                if k == 0.5:
                    for side, pfx in (("Left", "L"), ("Right", "R")):
                        for tag, arm, names in (
                            ("SRC", src, [f"mixamorig:{side}Arm", f"mixamorig:{side}ForeArm", f"mixamorig:{side}Hand"]),
                            ("TGT", tgt, [f"CC_Base_{pfx}_Upperarm", f"CC_Base_{pfx}_Forearm", f"CC_Base_{pfx}_Hand"]),
                        ):
                            for n in names:
                                p = arm.matrix_world @ arm.pose.bones[n].head
                                print(f"{tag}POS {act.name} {side} {n.split(':')[-1].split('_')[-1]}", [round(v, 3) for v in p])
                src_mesh.hide_render = False
                tgt_mesh.hide_render = True
                render_frame(os.path.join(OUT, f"src_{act.name}_{f:03d}.png"))
                src_mesh.hide_render = True
                tgt_mesh.hide_render = False
                render_frame(os.path.join(OUT, f"tgt_{act.name}_{f:03d}.png"))
    print("FIM")


main()
