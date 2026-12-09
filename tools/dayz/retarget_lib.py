"""Biblioteca de retarget: rig 'Base Human' (pxltiger) ou UE4 Mannequin -> rigs Mixamo.
Sem addons: copia a rotacao mundial relativa ao rest e o deslocamento do quadril.
"""
import re
import bpy
from mathutils import Matrix, Quaternion, Vector

# osso pxltiger (sem o prefixo "Base Human") -> osso Mixamo (sem "mixamorig:")
MAIN_MAP = [
    ("Pelvis", "Hips"),
    ("Spine1", "Spine"),
    ("Spine2", "Spine1"),
    ("Ribcage", "Spine2"),
    ("Neck", "Neck"),
    ("Head", "Head"),
    ("RThigh", "RightUpLeg"),
    ("RCalf", "RightLeg"),
    ("RFoot", "RightFoot"),
    ("RDigit11", "RightToeBase"),
    ("LLegThigh", "LeftUpLeg"),
    ("LLegCalf", "LeftLeg"),
    ("LLegFoot", "LeftFoot"),
    ("LLegDigit11", "LeftToeBase"),
    ("RArmCollarbone", "RightShoulder"),
    ("RArmUpperarm", "RightArm"),
    ("RArmForearm", "RightForeArm"),
    ("RArmPalm", "RightHand"),
    ("LArmCollarbone", "LeftShoulder"),
    ("LArmUpperarm", "LeftArm"),
    ("LArmForearm", "LeftForeArm"),
    ("LArmPalm", "LeftHand"),
]

FINGER_MAP = [
    ("RArmDigit11", "RightHandThumb1"), ("RArmDigit12", "RightHandThumb2"),
    ("RArmDigit21", "RightHandIndex1"), ("RArmDigit22", "RightHandIndex2"), ("RArmDigit23", "RightHandIndex3"),
    ("RArmDigit31", "RightHandMiddle1"), ("RArmDigit32", "RightHandMiddle2"), ("RArmDigit33", "RightHandMiddle3"),
    ("RArmDigit41", "RightHandRing1"), ("RArmDigit42", "RightHandRing2"), ("RArmDigit43", "RightHandRing3"),
    ("RArmDigit51", "RightHandPinky1"), ("RArmDigit52", "RightHandPinky2"), ("RArmDigit53", "RightHandPinky3"),
    ("LArmDigit11", "LeftHandThumb1"), ("LArmDigit12", "LeftHandThumb2"),
    ("LArmDigit21", "LeftHandIndex1"), ("LArmDigit22", "LeftHandIndex2"), ("LArmDigit23", "LeftHandIndex3"),
    ("LArmDigit31", "LeftHandMiddle1"), ("LArmDigit32", "LeftHandMiddle2"), ("LArmDigit33", "LeftHandMiddle3"),
    ("LArmDigit41", "LeftHandRing1"), ("LArmDigit42", "LeftHandRing2"), ("LArmDigit43", "LeftHandRing3"),
    ("LArmDigit51", "LeftHandPinky1"), ("LArmDigit52", "LeftHandPinky2"), ("LArmDigit53", "LeftHandPinky3"),
]


# UE4 Mannequin -> Mixamo. Nomes exatos do esqueleto do pacote "Third Person Animations".
UE4_MAP = [
    ("pelvis", "Hips"),
    ("spine_01", "Spine"),
    ("spine_02", "Spine1"),
    ("spine_03", "Spine2"),
    ("neck_01", "Neck"),
    ("head", "Head"),
    ("clavicle_l", "LeftShoulder"),
    ("upperarm_l", "LeftArm"),
    ("lowerarm_l", "LeftForeArm"),
    ("hand_l", "LeftHand"),
    ("clavicle_r", "RightShoulder"),
    ("upperarm_r", "RightArm"),
    ("lowerarm_r", "RightForeArm"),
    ("hand_r", "RightHand"),
    ("thigh_l", "LeftUpLeg"),
    ("calf_l", "LeftLeg"),
    ("foot_l", "LeftFoot"),
    ("ball_l", "LeftToeBase"),
    ("thigh_r", "RightUpLeg"),
    ("calf_r", "RightLeg"),
    ("foot_r", "RightFoot"),
    ("ball_r", "RightToeBase"),
]

UE4_FINGER_MAP = [
    ("thumb_01_l", "LeftHandThumb1"), ("thumb_02_l", "LeftHandThumb2"), ("thumb_03_l", "LeftHandThumb3"),
    ("index_01_l", "LeftHandIndex1"), ("index_02_l", "LeftHandIndex2"), ("index_03_l", "LeftHandIndex3"),
    ("middle_01_l", "LeftHandMiddle1"), ("middle_02_l", "LeftHandMiddle2"), ("middle_03_l", "LeftHandMiddle3"),
    ("ring_01_l", "LeftHandRing1"), ("ring_02_l", "LeftHandRing2"), ("ring_03_l", "LeftHandRing3"),
    ("pinky_01_l", "LeftHandPinky1"), ("pinky_02_l", "LeftHandPinky2"), ("pinky_03_l", "LeftHandPinky3"),
    ("thumb_01_r", "RightHandThumb1"), ("thumb_02_r", "RightHandThumb2"), ("thumb_03_r", "RightHandThumb3"),
    ("index_01_r", "RightHandIndex1"), ("index_02_r", "RightHandIndex2"), ("index_03_r", "RightHandIndex3"),
    ("middle_01_r", "RightHandMiddle1"), ("middle_02_r", "RightHandMiddle2"), ("middle_03_r", "RightHandMiddle3"),
    ("ring_01_r", "RightHandRing1"), ("ring_02_r", "RightHandRing2"), ("ring_03_r", "RightHandRing3"),
    ("pinky_01_r", "RightHandPinky1"), ("pinky_02_r", "RightHandPinky2"), ("pinky_03_r", "RightHandPinky3"),
]


def norm_bone(name):
    return name.replace("mixamorig:", "")


def norm_target_bone(name):
    """Nome do osso alvo sem prefixo nem sufixo numerico do glTF (_00, _011...)."""
    n = norm_bone(name)
    return re.sub(r"_\d+$", "", n)


def find_src_bone(src_bones, key):
    prefix = "Base Human" + key
    hits = [b for b in src_bones if b.name.startswith(prefix)]
    if not hits:
        return None
    hits.sort(key=lambda b: len(b.name))
    return hits[0]


def find_src_bone_exact(src_bones, key):
    """Para esqueletos com nomes exatos (UE4). Evita ossos auxiliares (DEF_, GB_, TB_)."""
    for b in src_bones:
        if b.name == key:
            return b
    hits = [b for b in src_bones if norm_bone(b.name).lower().endswith(key.lower())]
    if not hits:
        return None
    hits.sort(key=lambda b: len(b.name))
    return hits[0]


def build_map(src_arm, tgt_arm, with_fingers=True, mapping=None):
    tgt_by = {}
    for b in tgt_arm.data.bones:
        k = norm_target_bone(b.name)
        if k not in tgt_by or len(b.name) < len(tgt_by[k].name):
            tgt_by[k] = b
    if mapping is None:
        mapping = MAIN_MAP + (FINGER_MAP if with_fingers else [])
        find = find_src_bone
    else:
        find = find_src_bone_exact
    pairs = []
    missing = []
    for sk, tk in mapping:
        sb = find(src_arm.data.bones, sk)
        tb = tgt_by.get(tk)
        if sb and tb:
            pairs.append((sb, tb))
        elif not tb:
            missing.append((sk, tk))
    # ordena por profundidade do osso alvo (pais primeiro)
    pairs.sort(key=lambda p: len(p[1].parent_recursive))
    return pairs, missing


def rest_local_rot(bone):
    if bone.parent:
        m = bone.parent.matrix_local.inverted() @ bone.matrix_local
    else:
        m = bone.matrix_local
    return m.to_quaternion()


def rig_heights(src_meshes, tgt_meshes):
    def h(objs):
        pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        return max(p.z for p in pts) - min(p.z for p in pts)
    return h(src_meshes), h(tgt_meshes)


def clear_animation(arm):
    ad = arm.animation_data
    if not ad:
        return
    ad.action = None
    try:
        ad.use_nla = False
    except Exception:
        pass
    for t in ad.nla_tracks:
        t.mute = True


def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def set_action(arm, act):
    ad = arm.animation_data or arm.animation_data_create()
    try:
        ad.use_nla = False
    except Exception:
        pass
    for t in ad.nla_tracks:
        t.mute = True
    ad.action = act
    try:
        if act and act.slots:
            ad.action_slot = act.slots[0]
    except Exception:
        pass
    bpy.context.view_layer.update()


def _mapped_children(pairs):
    """Para cada osso alvo, o par (fonte, alvo) do filho mapeado que define a direcao do membro."""
    by_parent = {}
    for s, t in pairs:
        if t.parent:
            by_parent.setdefault(t.parent.name, []).append((s, t))
    out = {}
    for s, t in pairs:
        kids = by_parent.get(t.name, [])
        if not kids:
            out[t.name] = None
            continue
        # mao -> indicador; pe -> dedo do pe; resto -> primeiro filho
        pref = [k for k in kids if "Index1" in k[1].name]
        pref = pref or [k for k in kids if "ToeBase" in k[1].name]
        out[t.name] = (pref or kids)[0]
    return out


def build_rest_alignment(src_arm, tgt_arm, pairs):
    """Correcao da pose de repouso (A-pose x T-pose) por osso, em espaco de mundo.
    qAlign leva a direcao do membro no alvo ate a direcao no pxltiger."""
    kids = _mapped_children(pairs)
    align = {}
    for sb, tb in pairs:
        k = kids.get(tb.name)
        if not k:
            continue
        s2, t2 = k
        s0 = (src_arm.matrix_world @ s2.head_local) - (src_arm.matrix_world @ sb.head_local)
        t0 = (tgt_arm.matrix_world @ t2.head_local) - (tgt_arm.matrix_world @ tb.head_local)
        if s0.length < 1e-6 or t0.length < 1e-6:
            continue
        align[tb.name] = t0.normalized().rotation_difference(s0.normalized())
    return align


def _is_limb_bone(tb):
    n = norm_bone(tb.name)
    return any(k in n for k in ("Shoulder", "Arm", "Hand", "UpLeg", "Leg", "Foot", "ToeBase",
                                "HandThumb", "HandIndex", "HandMiddle", "HandRing", "HandPinky"))


def bake_action(src_arm, tgt_arm, src_act, name, scale, with_fingers=True, only_main=False, tgt_meshes=None, mapping=None):
    """Cria uma action no rig alvo copiando a animacao da action fonte."""
    if mapping is not None and not only_main:
        mapping = mapping + (UE4_FINGER_MAP if with_fingers else [])
    pairs, missing = build_map(src_arm, tgt_arm, with_fingers=with_fingers and not only_main,
                               mapping=mapping if not only_main else (mapping or MAIN_MAP))
    hips_pair = next(((s, t) for s, t in pairs if norm_target_bone(t.name) == "Hips"), None)
    if not hips_pair:
        raise RuntimeError("sem osso Hips no alvo")

    kids = _mapped_children(pairs)
    rest_arm = {b.name: b.matrix_local.to_quaternion() for b in tgt_arm.data.bones}
    rest_local = {tb.name: rest_local_rot(tb) for sb, tb in pairs}
    src_world = src_arm.matrix_world
    tgt_world = tgt_arm.matrix_world

    # direcao de repouso de cada membro (junta -> junta) no alvo, em mundo
    rest_limb = {}
    for sb, tb in pairs:
        k = kids.get(tb.name)
        if k and _is_limb_bone(tb):
            s2, t2 = k
            d = (tgt_world @ t2.head_local) - (tgt_world @ tb.head_local)
            if d.length > 1e-6:
                rest_limb[tb.name] = (d.normalized(), src_world, s2, tb)

    clear_animation(tgt_arm)
    tgt_act = bpy.data.actions.new(name)
    tgt_act.use_fake_user = True
    ad = tgt_arm.animation_data or tgt_arm.animation_data_create()
    ad.action = tgt_act
    try:
        if tgt_act.slots:
            ad.action_slot = tgt_act.slots[0]
    except Exception:
        pass
    ad.use_nla = False

    reset_pose(tgt_arm)
    set_action(src_arm, src_act)
    start = int(round(src_act.frame_range[0]))
    end = int(round(src_act.frame_range[1]))
    scene = bpy.context.scene
    prev_q = {}
    tgt_inv = tgt_arm.matrix_world.inverted()
    tgt_world_q_inv = tgt_arm.matrix_world.to_quaternion().inverted()
    identity = Quaternion()

    for f in range(start, end + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()

        # cinematica direta: rotacao de mundo calculada osso a osso (pai antes do filho)
        wrot = dict(rest_arm)

        for sb, tb in pairs:
            spb = src_arm.pose.bones[sb.name]
            tpb = tgt_arm.pose.bones[tb.name]
            S = (src_arm.matrix_world @ spb.matrix).to_quaternion()
            S0 = (src_arm.matrix_world @ sb.matrix_local).to_quaternion()
            T0 = (tgt_arm.matrix_world @ tb.matrix_local).to_quaternion()

            if tb.name in rest_limb:
                # membro: aponta a junta do alvo exatamente para a direcao da fonte
                t0, _sw, s2, _tb = rest_limb[tb.name]
                s2pb = src_arm.pose.bones[s2.name]
                s = (src_arm.matrix_world @ s2pb.head) - (src_arm.matrix_world @ spb.head)
                if s.length < 1e-6:
                    T = (S @ S0.inverted()) @ T0
                else:
                    T = t0.rotation_difference(s.normalized()) @ T0
            else:
                T = (S @ S0.inverted()) @ T0

            T_arm = tgt_world_q_inv @ T
            parent_pose = wrot[tb.parent.name] if tb.parent else identity
            basis = (parent_pose @ rest_local[tb.name]).inverted() @ T_arm
            basis.normalize()
            if tb.name in prev_q and prev_q[tb.name].dot(basis) < 0:
                basis.negate()
            prev_q[tb.name] = basis.copy()
            tpb.rotation_mode = "QUATERNION"
            tpb.rotation_quaternion = basis
            wrot[tb.name] = T_arm

        bpy.context.view_layer.update()

        # quadril: translacao (mundo) + rotacao ja calculada
        sb, tb = hips_pair
        spb = src_arm.pose.bones[sb.name]
        tpb = tgt_arm.pose.bones[tb.name]
        src_head = src_arm.matrix_world @ spb.head
        src_rest = src_arm.matrix_world @ sb.head_local
        tgt_rest = tgt_arm.matrix_world @ tb.head_local
        desired_world = tgt_rest + (src_head - src_rest) * scale
        T_arm = wrot[tb.name]
        tpb.rotation_mode = "QUATERNION"
        desired_arm = tgt_inv @ desired_world
        tpb.matrix = Matrix.Translation(desired_arm) @ T_arm.to_matrix().to_4x4()
        bpy.context.view_layer.update()

        # corrige a altura para o ponto mais baixo da malha ficar no chao
        if tgt_meshes:
            dg = bpy.context.evaluated_depsgraph_get()
            min_z = 1e9
            for ob in tgt_meshes:
                oe = ob.evaluated_get(dg)
                em = oe.to_mesh()
                for v in em.vertices:
                    z = (oe.matrix_world @ v.co).z
                    if z < min_z:
                        min_z = z
                oe.to_mesh_clear()
            if min_z < 1e8:
                desired_world.z -= min_z
                desired_arm = tgt_inv @ desired_world
                tpb.matrix = Matrix.Translation(desired_arm) @ T_arm.to_matrix().to_4x4()
                bpy.context.view_layer.update()

        # keyframes de todos os ossos mapeados
        for sb2, tb2 in pairs:
            tgt_arm.pose.bones[tb2.name].keyframe_insert("rotation_quaternion", frame=f, group=tb2.name)
        tpb.keyframe_insert("location", frame=f, group=tb.name)

    # interpolacao linear e sem extrapolacao
    for fc in tgt_act.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    tgt_act.frame_range  # noqa
    return tgt_act, len(pairs), missing


def edge_stretch_stats(mesh_objs, frame):
    """Retorna (max_ratio, p99_ratio, dims) das arestas avaliadas vs rest."""
    bpy.context.scene.frame_set(int(frame))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    worst = 0.0
    ratios = []
    dims = None
    allpts = []
    for ob in mesh_objs:
        me = ob.data
        rest_len = {}
        for e in me.edges:
            a, b = e.vertices
            rest_len[e.index] = (me.vertices[a].co - me.vertices[b].co).length
        oe = ob.evaluated_get(dg)
        em = oe.to_mesh()
        pts = [oe.matrix_world @ v.co for v in em.vertices]
        if pts:
            allpts += pts
        for e in em.edges:
            a, b = e.vertices
            r = rest_len.get(e.index)
            if not r or r < 1e-6:
                continue
            ratio = (em.vertices[a].co - em.vertices[b].co).length / r
            ratios.append(ratio)
            worst = max(worst, ratio)
        oe.to_mesh_clear()
    ratios.sort()
    p99 = ratios[int(len(ratios) * 0.99)] if ratios else 0
    if allpts:
        lo = Vector((min(p.x for p in allpts), min(p.y for p in allpts), min(p.z for p in allpts)))
        hi = Vector((max(p.x for p in allpts), max(p.y for p in allpts), max(p.z for p in allpts)))
        dims = tuple(round(x, 3) for x in (hi - lo))
    return round(worst, 2), round(p99, 2), dims
