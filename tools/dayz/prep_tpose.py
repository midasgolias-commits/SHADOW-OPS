"""Prepara o novo homem para auto-rig (Mixamo): T-pose, UMA malha, sem rig e com as texturas.

Uso:
  blender --background --python tools\\dayz\\prep_tpose.py            (so renderiza a previa)
  blender --background --python tools\\dayz\\prep_tpose.py -- export  (gera FBX + OBJ zip)
"""
import bpy, os, sys, math, zipfile, shutil
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
OUT = os.path.join(ROOT, "assets", "characters", "autorig")
QA = os.path.join(ROOT, "qa", "autorig")
os.makedirs(OUT, exist_ok=True)
os.makedirs(QA, exist_ok=True)
EXPORT = "export" in sys.argv

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = next(o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 100)
print("IMPORT", mesh.name, len(mesh.data.vertices), "bones", len(arm.data.bones))

# sem animacao: pose de bind (A-pose)
arm.animation_data_clear()
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
arm.data.pose_position = "POSE"
bpy.context.view_layer.update()


def bone_world(name):
    return arm.matrix_world @ arm.pose.bones[name].head


# ---- levanta os bracos para T-pose (humeros na horizontal, palmas para baixo) ----
for side, sx in (("Left", 1.0), ("Right", -1.0)):
    b = arm.pose.bones[f"mixamorig:{side}Arm"]
    c = arm.pose.bones[f"mixamorig:{side}ForeArm"]
    h = b.head.copy()                    # espaco da armature (eixo X = lado, Y = cima, Z = frente)
    t = c.head.copy()
    d = (t - h).normalized()
    q = d.rotation_difference(Vector((sx, 0, 0)))
    M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
    b.matrix = M @ b.matrix
    bpy.context.view_layer.update()
    h2 = b.head
    t2 = arm.pose.bones[f"mixamorig:{side}ForeArm"].head
    print("ARM", side, "antes", [round(v, 3) for v in d], "depois", [round(v, 3) for v in (t2 - h2).normalized()])


def apply_pose():
    bpy.context.view_layer.objects.active = mesh
    mesh.select_set(True)
    mod = next((m for m in mesh.modifiers if m.type == "ARMATURE"), None)
    if mod:
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for o in list(bpy.data.objects):
        if o is not mesh:
            bpy.data.objects.remove(o, do_unlink=True)
    mesh.vertex_groups.clear()
    for m in list(mesh.modifiers):
        mesh.modifiers.remove(m)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # centro em X/Y, pes no chao
    pts = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    mesh.location.x -= (lo.x + hi.x) / 2
    mesh.location.y -= (lo.y + hi.y) / 2
    mesh.location.z -= lo.z
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.context.view_layer.update()
    pts = [mesh.matrix_world @ v.co for v in mesh.data.vertices]
    print("FINAL bounds", [round(min(p[i] for p in pts), 3) for i in range(3)],
          [round(max(p[i] for p in pts), 3) for i in range(3)],
          "height", round(max(p.z for p in pts) - min(p.z for p in pts), 3),
          "verts", len(mesh.data.vertices), "tris", len(mesh.data.polygons), "mats", len(mesh.data.materials))


def render_previews(tag):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x = 560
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
    cam.data.lens = 55
    def shot(name, pos, tgt):
        cam.location = pos
        d = Vector(tgt) - Vector(pos)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(QA, name)
        bpy.ops.render.render(write_still=True)
        print("SHOT", name)
    shot(f"{tag}_front.png", (0, -3.4, 1.05), (0, 0, .95))
    shot(f"{tag}_side.png", (3.4, 0, 1.05), (0, 0, .95))


if not EXPORT:
    render_previews("tpose")
    print("PREVIEW OK (sem exportar)")
    sys.exit(0)

apply_pose()
render_previews("tpose")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(QA, "man_tpose.blend"))

# ---- texturas em arquivos (nomes legiveis) ----
texdir = os.path.join(OUT, "man_tpose_textures")
os.makedirs(texdir, exist_ok=True)
used = []
for m in mesh.data.materials:
    if not m or not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type != "TEX_IMAGE" or not n.image:
            continue
        im = n.image
        if not im.packed_file:
            continue
        ext = ".png"
        name = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in im.name) + ext
        dst = os.path.join(texdir, name)
        with open(dst, "wb") as f:
            f.write(im.packed_file.data)
        if im.filepath != dst:
            im.filepath = dst
        used.append(name)
print("TEXTURAS", sorted(set(used)))

# ---- FBX com texturas EMBUTIDAS (um arquivo so) ----
bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
bpy.context.view_layer.objects.active = mesh
fbx = os.path.join(OUT, "man_tpose.fbx")
bpy.ops.export_scene.fbx(
    filepath=fbx, use_selection=True, object_types={"MESH"},
    embed_textures=True, path_mode="COPY",
    add_leaf_bones=False, bake_anim=False, apply_scale_options="FBX_SCALE_NONE",
)
print("FBX", fbx, os.path.getsize(fbx))

# ---- OBJ + MTL + texturas (zip) ----
objdir = os.path.join(OUT, "man_tpose_obj")
if os.path.isdir(objdir):
    shutil.rmtree(objdir)
os.makedirs(objdir, exist_ok=True)
obj = os.path.join(objdir, "man_tpose.obj")
bpy.ops.wm.obj_export(
    filepath=obj, export_selected_objects=True, apply_modifiers=True,
    export_materials=True, path_mode="COPY", export_uv=True, export_normals=True,
)
for f in os.listdir(texdir):
    shutil.copy2(os.path.join(texdir, f), os.path.join(objdir, f))
zp = os.path.join(OUT, "man_tpose_obj_texturas.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in os.listdir(objdir):
        z.write(os.path.join(objdir, f), f)
print("OBJ ZIP", zp, os.path.getsize(zp))
print("FIM")
