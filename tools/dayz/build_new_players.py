"""Riga e anima os novos personagens (homem base mesh e Ray) com as 10 animacoes UE4.

Uso: blender --background --python tools\dayz\build_new_players.py -- man
     blender --background --python tools\dayz\build_new_players.py -- ray
"""
import bpy, os, sys, math, json
from mathutils import Vector, Quaternion

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools", "dayz"))
import retarget_lib as R

ANIM = os.path.join(ROOT, r"assets\anims\third_person\extracted\source\TPAnimations.fbx")
OUTDIR = os.path.join(ROOT, "assets", "characters", "game")
os.makedirs(OUTDIR, exist_ok=True)

ACTIONS = [
    ("Idle", "Idle"), ("Walk", "Walk"), ("Run", "Run"), ("Sprint", "Sprint"),
    ("Sneak", "Sneaking"), ("CombatIdle", "Combat_Idle"), ("Damaged", "Damaged"),
    ("FistFight", "Fist_Fight"), ("HighKick", "High_Kick"), ("KnockOut", "Knock_Out"),
]

TAG = "man"
for a in sys.argv:
    if a in ("man", "ray"):
        TAG = a

CFG = {
    "man": dict(glb=r"assets\characters\man_base_mesh\source\man_base_mesh.glb",
                scale=0.01, height=1.888, decimate=1.0,
                body_join="Object_1", body_join2=["Object_2"],
                weight_parts=["Object_0"],      # calca
                rigid_parts=["Object_3", "Object_4", "Object_5", "Object_6", "Object_7", "Object_8", "Object_9"]),
    "ray": dict(glb=r"assets\characters\ray\source\the_underwear_of_ray.glb",
                scale=1.0, height=1.636, decimate=0.18, body_join=None, body_join2=None,
                cloth_decimate=0.10, hair_decimate=0.35,
                weight_parts=[], rigid_parts=[]),
}

cfg = CFG[TAG]
print("### PERSONAGEM", TAG)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, cfg["glb"]))
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("IMPORTADO", len(meshes), "malhas")

# solta da hierarquia do Sketchfab mantendo o mundo
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
for o in list(bpy.data.objects):
    if o.type == "EMPTY":
        bpy.data.objects.remove(o, do_unlink=True)

# assa transforms
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

# escala para metros
s = cfg["scale"]
if s != 1.0:
    for o in meshes:
        o.scale = (s, s, s)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)

# centraliza e poe os pes no chao
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in meshes:
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    for v in me.vertices:
        w = o.matrix_world @ v.co
        mn = Vector((min(mn[i], w[i]) for i in range(3)))
        mx = Vector((max(mx[i], w[i]) for i in range(3)))
    ev.to_mesh_clear()
off = Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))
for o in meshes:
    o.location += off
bpy.ops.object.transform_apply(location=True, rotation=False, scale=False)
bpy.context.view_layer.update()
print("CAIXA", tuple(round(v, 3) for v in (mx - mn)), "offset", tuple(round(v, 3) for v in off))

# ---------- junta grupos ----------
def join(objs, name):
    if len(objs) < 2:
        objs[0].name = name
        return objs[0]
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    ob = bpy.context.object
    ob.name = name
    return ob


if TAG == "man":
    body = next(o for o in meshes if o.name == "Object_4")
    body.name = "ManBody"
    pants = next(o for o in meshes if o.name == "Object_2")
    lowbody = next(o for o in meshes if o.name == "Object_3")
    weight_meshes = [body]
    transfer_meshes = [pants, lowbody]
    rigid_meshes = [o for o in meshes if o not in weight_meshes and o not in transfer_meshes]
else:
    def mats(o):
        return [m.name for m in o.data.materials if m]

    bodies = [o for o in meshes if "rayBody" in o.name or (o.data and "rayBody" in o.data.name)
              or "material_body_001" in mats(o)]
    print("CORPOS", [o.name for o in bodies])
    body = join(bodies, "RayBody")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    unds = [o for o in meshes if "underwear" in o.name.lower() or "material_underwear_001" in mats(o)]
    print("ROUPAS", [o.name for o in unds])
    und = join(unds, "RayUnderwear") if unds else None
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    weight_meshes = [body]
    transfer_meshes = [und] if und else []
    rigid_meshes = [o for o in meshes if o not in weight_meshes and o not in transfer_meshes]

# decimiza (Ray)
def decimate(ob, ratio, tag):
    if ratio >= 1.0:
        return
    before = len(ob.data.polygons)
    mod = ob.modifiers.new("Dec", "DECIMATE")
    mod.ratio = ratio
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print("DECIMADO", tag, ob.name, before, "->", len(ob.data.polygons))


if cfg["decimate"] < 1.0:
    for ob in weight_meshes:
        decimate(ob, cfg["decimate"], "CORPO")
    for ob in transfer_meshes:
        decimate(ob, cfg.get("cloth_decimate", 1.0), "ROUPA")
    for ob in rigid_meshes:
        if any(m and "hair" in m.name.lower() for m in ob.data.materials):
            decimate(ob, cfg.get("hair_decimate", 1.0), "CABELO")
        elif "teeth" in ob.name.lower():
            decimate(ob, 0.12, "DENTES")
        elif "lash" in ob.name.lower():
            decimate(ob, 0.5, "CILIOS")

# ---------- medidas ----------
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
pts = []
for ob in weight_meshes:
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    pts += [ob.matrix_world @ v.co for v in me.vertices]
    ev.to_mesh_clear()
zs = [p.z for p in pts]
H = max(zs)
print("ALTURA FINAL", round(H, 4), "verts", len(pts))

# pe: y da ponta e do calcanhar
foot = [p for p in pts if p.z < 0.07 * H]
toe_y = min(p.y for p in foot)
heel_y = max(p.y for p in foot)
print("PES toe_y", round(toe_y, 3), "heel_y", round(heel_y, 3))

# mao: vertice mais distante do ombro
sx = 0.092 * H
def hand_tip(sign):
    sh = Vector((sign * sx, 0, 0.80 * H))
    cand = [p for p in pts if p.x * sign > 0.06 * H and p.z > 0.45 * H and p.z < 0.85 * H]
    best = max(cand, key=lambda p: (p - sh).length)
    return best

tipL = hand_tip(1)
tipR = hand_tip(-1)
print("MAOS L", tuple(round(v, 3) for v in tipL), "R", tuple(round(v, 3) for v in tipR))

# ---------- esqueleto ----------
arm_data = bpy.data.armatures.new("Rig")
rig = bpy.data.objects.new("Rig", arm_data)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")

hipz = 0.525 * H
shoulderz = 0.80 * H
neckz = 0.84 * H


def bone(name, head, tail, parent=None, connect=False):
    b = arm_data.edit_bones.new(name)
    b.head = head
    b.tail = tail
    b.roll = 0.0
    if parent:
        b.parent = arm_data.edit_bones[parent]
        b.use_connect = connect
    return b


bone("Hips", (0, 0, hipz), (0, 0, 0.56 * H))
bone("Spine", (0, 0, 0.56 * H), (0, 0, 0.635 * H), "Hips", True)
bone("Spine1", (0, 0, 0.635 * H), (0, 0, 0.715 * H), "Spine", True)
bone("Spine2", (0, 0, 0.715 * H), (0, 0, neckz), "Spine1", True)
bone("Neck", (0, 0, neckz), (0, 0, 0.875 * H), "Spine2", True)
bone("Head", (0, 0, 0.875 * H), (0, 0, 0.995 * H), "Neck", True)

for side, sign in (("Left", 1), ("Right", -1)):
    sh = Vector((sign * sx, 0, shoulderz))
    tip = tipL if sign > 0 else tipR
    wrist = sh + (tip - sh) * 0.82
    elbow = sh + (wrist - sh) * 0.5
    bone(side + "Shoulder", (sign * 0.015 * H, 0, 0.815 * H), sh, "Spine2")
    bone(side + "Arm", sh, elbow, side + "Shoulder", True)
    bone(side + "ForeArm", elbow, wrist, side + "Arm", True)
    bone(side + "Hand", wrist, tip, side + "ForeArm", True)

    hip = Vector((sign * 0.045 * H, 0, hipz))
    knee = Vector((sign * 0.050 * H, 0.005 * H, 0.285 * H))
    ankle_y = (toe_y + heel_y) / 2 + 0.02
    ankle = Vector((sign * 0.050 * H, ankle_y, 0.045 * H))
    toe_base = Vector((sign * 0.050 * H, toe_y + 0.03, 0.020 * H))
    toe_tip = Vector((sign * 0.050 * H, toe_y + 0.005, 0.015 * H))
    bone(side + "UpLeg", hip, knee, "Hips")
    bone(side + "Leg", knee, ankle, side + "UpLeg", True)
    bone(side + "Foot", ankle, toe_base, side + "Leg", True)
    bone(side + "ToeBase", toe_base, toe_tip, side + "Foot", True)

bpy.ops.object.mode_set(mode="OBJECT")
print("OSSOS", len(rig.data.bones), sorted(b.name for b in rig.data.bones))

# ---------- limpeza da malha para o heat weighting ----------
for ob in weight_meshes:
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=0.0001)
    bpy.ops.mesh.delete_loose()
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    print("LIMPEZA", ob.name, len(ob.data.vertices), "verts")

# ---------- pesos automaticos ----------
def procedural_weights(ob, rig, power=4.5, top=4):
    bones = [(b.name, b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones]
    for name, _, _ in bones:
        if name not in ob.vertex_groups:
            ob.vertex_groups.new(name=name)
    for v in ob.data.vertices:
        p = v.co
        ds = []
        for name, a, b in bones:
            ab = b - a
            l2 = ab.length_squared
            t = 0.0 if l2 == 0 else max(0.0, min(1.0, (p - a).dot(ab) / l2))
            d = (p - (a + ab * t)).length
            ds.append((d, name))
        ds.sort(key=lambda x: x[0])
        chosen = ds[:top]
        ws = [(1.0 / (d + 0.015) ** power, name) for d, name in chosen]
        s = sum(w for w, _ in ws)
        for w, name in ws:
            ob.vertex_groups[name].add([v.index], w / s, "REPLACE")
    print("PROCEDURAL", ob.name, len(ob.data.vertices))


for ob in weight_meshes:
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    tot = {}
    for v in ob.data.vertices:
        for ge in v.groups:
            name = ob.vertex_groups[ge.group].name
            tot[name] = tot.get(name, 0.0) + ge.weight
    print("PESOS", ob.name, "grupos", len(ob.vertex_groups),
          "com peso", len([1 for w in tot.values() if w > 0.5]))
    print("COBERTURA", [(k, round(w)) for k, w in sorted(tot.items(), key=lambda x: -x[1]) if w > 0.5][:16])
    if len([1 for w in tot.values() if w > 0.5]) == 0:
        print("HEAT FALHOU -> PROCEDURAL", ob.name)
        procedural_weights(ob, rig)


def transfer_weights(src, dst):
    bpy.ops.object.select_all(action="DESELECT")
    dst.select_set(True)
    src.select_set(True)
    bpy.context.view_layer.objects.active = src
    try:
        bpy.ops.object.data_transfer(data_type="VGROUP_WEIGHTS", vert_mapping="POLYINTERP_NEAREST",
                                     layers_select_src="ALL", layers_select_dst="NAME")
    except Exception as e:
        print("TRANSFER FALHOU", dst.name, e)
    mod = dst.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    dst.parent = rig
    print("TRANSFERIDO", dst.name, "grupos", len(dst.vertex_groups))


for ob in transfer_meshes:
    transfer_weights(body, ob)

# ---------- pecas rigidas na cabeca ----------
for ob in rigid_meshes:
    vg = ob.vertex_groups.get("Head") or ob.vertex_groups.new(name="Head")
    vg.add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = rig
    ob.parent = rig
    print("RIGIDO CABECA", ob.name)

# ---------- fonte das animacoes ----------
bpy.ops.import_scene.fbx(filepath=ANIM)
src_arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o is not rig)
src_meshes = [o for o in bpy.data.objects if o.type == "MESH" and o not in meshes and o not in weight_meshes and o not in rigid_meshes]
for o in [src_arm] + src_meshes:
    o.hide_render = True


def eval_height(objs):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    zs = []
    for ob in objs:
        oe = ob.evaluated_get(dg)
        me = oe.to_mesh()
        zs += [(oe.matrix_world @ v.co).z for v in me.vertices]
        oe.to_mesh_clear()
    return max(zs) - min(zs)


sh_src = eval_height(src_meshes)
scale = H / sh_src
print(f"escala animacao {scale:.4f} (fonte {sh_src:.3f})")

src_acts = {a.name.rsplit("|", 1)[-1]: a for a in bpy.data.actions}
print("ACOES FONTE", sorted(src_acts))

report = {}
for friendly, src_name in ACTIONS:
    act = src_acts.get(src_name)
    if not act:
        print("AUSENTE", src_name)
        continue
    rt, n, miss = R.bake_action(src_arm, rig, act, "RT_" + friendly, scale,
                                with_fingers=True, tgt_meshes=weight_meshes, mapping=R.UE4_MAP)
    print("BAKED", friendly, "ossos", n, "frames", tuple(round(x, 1) for x in rt.frame_range))
    vals = []
    a, b = rt.frame_range
    for fr in (a, a + 0.25 * (b - a), a + 0.5 * (b - a), a + 0.75 * (b - a), b):
        vals.append((round(fr, 0),) + R.edge_stretch_stats(weight_meshes, fr))
    report[friendly] = vals

# ---------- Idle relaxado ----------
def relax_idle():
    act = bpy.data.actions.get("RT_Idle")
    if not act:
        return
    R.set_action(rig, act)
    chain = ["LeftArm", "LeftForeArm", "LeftHand", "RightArm", "RightForeArm", "RightHand"]
    nxt = {"LeftArm": "LeftForeArm", "LeftForeArm": "LeftHand", "LeftHand": "LeftHand",
           "RightArm": "RightForeArm", "RightForeArm": "RightHand", "RightHand": "RightHand"}
    dirs = {
        "LeftArm": Vector((0.30, -0.06, -1.0)), "LeftForeArm": Vector((0.16, -0.20, -1.0)),
        "LeftHand": Vector((0.10, -0.16, -1.0)),
        "RightArm": Vector((-0.30, -0.06, -1.0)), "RightForeArm": Vector((-0.16, -0.20, -1.0)),
        "RightHand": Vector((-0.10, -0.16, -1.0)),
    }
    rest_local = {b: R.rest_local_rot(rig.data.bones[b]) for b in chain}
    rest_world = {b: (rig.matrix_world @ rig.data.bones[b].matrix_local).to_quaternion() for b in chain}
    rest_dir = {}
    for b in chain:
        bo = rig.data.bones[b]
        ch = rig.data.bones.get(nxt[b])
        d = (ch.head_local - bo.head_local) if ch and ch != bo else (bo.tail_local - bo.head_local)
        rest_dir[b] = d.normalized()

    def world_rot(name):
        return (rig.matrix_world @ rig.pose.bones[name].matrix).to_quaternion()

    start, end = int(act.frame_range[0]), int(act.frame_range[1])
    for f in range(start, end + 1):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        wrot = {}
        for b in chain:
            tb = rig.data.bones[b]
            parent = tb.parent
            parent_pose = wrot.get(parent.name) or (world_rot(parent.name) if parent else Quaternion())
            T = rest_dir[b].rotation_difference(dirs[b].normalized()) @ rest_world[b]
            basis = (parent_pose @ rest_local[b]).inverted() @ T
            basis.normalize()
            pb = rig.pose.bones[b]
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = basis
            wrot[b] = T
        bpy.context.view_layer.update()
        for b in chain:
            rig.pose.bones[b].keyframe_insert("rotation_quaternion", frame=f, group=b)
    print("IDLE RELAXADO", start, end)


relax_idle()

# ---------- limpeza ----------
keep = set(weight_meshes) | set(transfer_meshes) | set(rigid_meshes) | {rig}
for o in list(bpy.data.objects):
    if o not in keep:
        bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions):
    if not a.name.startswith("RT_"):
        bpy.data.actions.remove(a)
for a in list(bpy.data.actions):
    if a.name.startswith("RT_"):
        a.name = a.name[3:]
print("ACOES", sorted(a.name for a in bpy.data.actions))
R.set_action(rig, bpy.data.actions.get("Idle"))
scene.frame_set(0)

# ---------- so o primeiro UV e texturas no maximo 2k ----------
for o in weight_meshes + transfer_meshes + rigid_meshes:
    while len(o.data.uv_layers) > 1:
        o.data.uv_layers.remove(o.data.uv_layers[-1])
    if len(o.data.uv_layers) > 1:
        print("UVS EXTRA", o.name, len(o.data.uv_layers))

MAXTEX = 2048
for img in bpy.data.images:
    if img.type != "IMAGE":
        continue
    w, h = img.size
    if not w or not h or max(w, h) <= MAXTEX:
        continue
    k = MAXTEX / max(w, h)
    img.scale(max(1, round(w * k)), max(1, round(h * k)))
    print("TEXTURA REDUZIDA", img.name, w, "x", h, "->", img.size[0], "x", img.size[1])

# ---------- export ----------
RIGNAME = "Rig_" + TAG
rig.name = RIGNAME
rig.data.name = RIGNAME
glb = os.path.join(OUTDIR, f"player_{TAG}.glb")
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
for o in weight_meshes + transfer_meshes + rigid_meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = rig

props = bpy.ops.export_scene.gltf.get_rna_type().properties
kw = dict(filepath=glb, use_selection=True, export_yup=True,
          export_animations=True, export_animation_mode="ACTIONS", export_nla_strips=False)
try:
    ids = [i.identifier for i in props["export_image_format"].enum_items]
    if "WEBP" in ids:
        kw["export_image_format"] = "WEBP"
        if "export_image_quality" in props:
            kw["export_image_quality"] = 90
except Exception:
    pass
bpy.ops.export_scene.gltf(**kw)
print("GLB", glb, os.path.getsize(glb), "bytes")

blend = os.path.join(OUTDIR, f"player_{TAG}.blend")
bpy.ops.wm.save_as_mainfile(filepath=blend)
print("BLEND", blend)

with open(os.path.join(OUTDIR, f"qa_{TAG}.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print("FIM", TAG)
