"""Testa correcoes de peso do ombro no man_game_anim2.glb e renderiza comparativos.

Uso:
  blender --background --python tools\\dayz\\man_shoulder_fix.py
  blender --background --python tools\\dayz\\man_shoulder_fix.py -- apply out.glb
"""
import bpy, os, sys, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
OUT = os.path.join(ROOT, "qa", "man_fix")
os.makedirs(OUT, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "test"
DST = argv[1] if len(argv) > 1 else ""

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB))
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = bpy.data.objects.get("Character")
print("ARMATURE", arm.name, "MESH", mesh.name, "VERTS", len(mesh.data.vertices), "BONES", len(arm.data.bones))
print("MATERIALS", [m.name for m in mesh.data.materials])
for im in bpy.data.images:
    print("IMAGE", im.name, im.size[:], im.file_format, im.packed_file.size if im.packed_file else 0)

# lixo da cena original (esfera invisivel sem material)
for o in list(bpy.data.objects):
    if o.type == "MESH" and o is not mesh:
        print("DELETE", o.name)
        bpy.data.objects.remove(o, do_unlink=True)

gidx = {g.name: g.index for g in mesh.vertex_groups}
name_of = {v: k for k, v in gidx.items()}


def read_weights(v):
    return {g.group: g.weight for g in v.groups if g.weight > 0}


def write_weights(vi, w):
    for g in list(mesh.data.vertices[vi].groups):
        mesh.vertex_groups[g.group].remove([vi])
    s = sum(w.values())
    if s <= 0:
        return
    for g, x in w.items():
        if x / s > 1e-4:
            mesh.vertex_groups[g].add([vi], x / s, "REPLACE")


def ss(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def reweight(strength=1.0, lo=-4.5, hi=7.5, radial=11.0, base=.13):
    """Puxa o cap do deltoide para o osso do braco, com gradiente (sem costura dura)."""
    total = 0
    for side in ("Left", "Right"):
        b_arm = f"mixamorig:{side}Arm"
        J = arm.data.bones[b_arm].head_local
        C = arm.data.bones[f"mixamorig:{side}ForeArm"].head_local
        D = (C - J).normalized()
        i_arm = gidx[b_arm]
        i_sh = gidx[f"mixamorig:{side}Shoulder"]
        i_s2 = gidx["mixamorig:Spine2"]
        i_s1 = gidx["mixamorig:Spine1"]
        for v in mesh.data.vertices:
            rel = v.co - J
            p = rel.dot(D)
            rad = (rel - D * p).length
            if p < lo or p > 22.0 or rad > radial:
                continue
            w = read_weights(v)
            A = w.get(i_arm, 0.0)
            ramp = base + (0.88 - base) * ss(lo, hi, p)
            ramp *= 1.0 - .45 * ss(8.5, radial, rad)      # fora do braco: menos
            ramp *= 1.0 - .55 * ss(20.0, 30.0, abs(p))       # muito longe: menos
            target = A + (ramp - A) * strength
            move = target - A
            if move <= 1e-4:
                continue
            pool = w.get(i_sh, 0) + w.get(i_s2, 0) + w.get(i_s1, 0)
            if pool <= 1e-6:
                continue
            w[i_arm] = target
            for g in (i_sh, i_s2, i_s1):
                w[g] = max(0.0, w.get(g, 0) - move * w.get(g, 0) / pool)
            write_weights(v.index, w)
            total += 1
    print("REWEIGHT", total)


# guarda os pesos originais para poder voltar entre variantes
orig = {v.index: read_weights(v) for v in mesh.data.vertices}
orig = {k: {g: x for g, x in w.items()} for k, w in orig.items()}


def restore():
    for vi, w in orig.items():
        write_weights(vi, {g: x for g, x in w.items()})


def setup_scene():
    act = bpy.data.actions["run_f"]
    arm.animation_data_create()
    arm.animation_data.action = act
    # o jogo zera o root motion do quadril: faz o mesmo so para o render
    for fc in act.fcurves:
        if fc.data_path == 'pose.bones["mixamorig:Hips"].location':
            for kp in fc.keyframe_points:
                kp.co[1] = 0.0
            fc.update()
    fs, fe = act.frame_range
    bpy.context.scene.frame_set(int(fs + (fe - fs) * 0.42))
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 640
    sc.render.resolution_y = 640
    wd = bpy.data.worlds.new("W")
    sc.world = wd
    wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (.55, .6, .65, 1)
    wd.node_tree.nodes["Background"].inputs[1].default_value = .9
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 3.2
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = 70
    return cam


def shot(cam, name, pos, tgt):
    cam.location = pos
    d = Vector(tgt) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.render.filepath = os.path.join(OUT, name)
    bpy.ops.render.render(write_still=True)
    print("SHOT", name)


if MODE == "apply":
    reweight(1.0)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = arm
    kw = dict(filepath=os.path.abspath(DST), use_selection=True, export_yup=True,
              export_animations=True, export_animation_mode="ACTIONS", export_nla_strips=False)
    # PNG (AUTO): nao reencoda as texturas originais em WebP
    bpy.ops.export_scene.gltf(**kw)
    print("GLB", DST, os.path.getsize(DST), "acts", len(bpy.data.actions))
else:
    cam = setup_scene()
    views = [
        ("front", (1.35, -1.55, 1.62), (0.10, 0.0, 1.36)),
        ("back", (1.15, 1.45, 1.62), (0.10, 0.0, 1.36)),
        ("side", (2.35, 0.15, 1.50), (0.02, 0.0, 1.36)),
    ]
    variants = [
        ("orig", None),
        ("soft", lambda: reweight(.55, base=.18, hi=9.0)),
        ("strong", lambda: reweight(1.0, base=.10, hi=6.5)),
    ]
    for tag, fn in variants:
        restore()
        if fn:
            fn()
        bpy.context.view_layer.update()
        for vname, pos, tgt in views:
            shot(cam, f"sh_{tag}_{vname}.png", pos, tgt)
    restore()

