"""T-pose para auto-rig com cabelo/barba OPACOS (o AccuRIG ignora o alpha dos cards).

Recorta os cards de cabelo/barba pela textura alpha e tira a transparencia do material,
para o personagem nao aparecer careca/barba rala no AccuRIG. A malha continua unica.
"""
import bpy, os, sys, math, zipfile, shutil
import bmesh
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(ROOT, "assets", "characters", "game", "man_game_anim2.glb")
OUT = os.path.join(ROOT, "assets", "characters", "autorig")
QA = os.path.join(ROOT, "qa", "autorig")
os.makedirs(OUT, exist_ok=True)
os.makedirs(QA, exist_ok=True)
EXPORT = "export" in sys.argv
ALPHA_CUT = 0.30

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
mesh = next(o for o in bpy.data.objects if o.type == "MESH" and len(o.data.vertices) > 100)
print("IMPORT", mesh.name, len(mesh.data.vertices), "bones", len(arm.data.bones))

arm.animation_data_clear()
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
arm.data.pose_position = "POSE"
bpy.context.view_layer.update()

# T-pose (mesma logica do prep_tpose.py)
for side, sx in (("Left", 1.0), ("Right", -1.0)):
    b = arm.pose.bones[f"mixamorig:{side}Arm"]
    c = arm.pose.bones[f"mixamorig:{side}ForeArm"]
    h = b.head.copy()
    d = (c.head - h).normalized()
    q = d.rotation_difference(Vector((sx, 0, 0)))
    M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
    b.matrix = M @ b.matrix
    bpy.context.view_layer.update()

# aplica a pose na malha e tira o rig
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


def image_of(mat):
    if not mat or not mat.use_nodes:
        return None
    for n in mat.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            return n.image
    return None


def cut_alpha(mat_name):
    idx = next((i for i, m in enumerate(mesh.data.materials) if m and m.name == mat_name), None)
    if idx is None:
        print("SEM MATERIAL", mat_name)
        return
    img = image_of(mesh.data.materials[idx])
    if not img:
        print("SEM IMAGEM", mat_name)
        return
    w, h = img.size
    px = list(img.pixels[:])   # RGBA
    bm = bmesh.new()
    bm.from_mesh(mesh.data)
    uv = bm.loops.layers.uv.active
    faces = [f for f in bm.faces if f.material_index == idx]
    kill = []
    for f in faces:
        u = sum(l[uv].uv.x for l in f.loops) / len(f.loops)
        v = sum(l[uv].uv.y for l in f.loops) / len(f.loops)
        x = max(0, min(w - 1, int(u * w)))
        y = max(0, min(h - 1, int(v * h)))
        a = px[(y * w + x) * 4 + 3]
        if a < ALPHA_CUT:
            kill.append(f)
    print("CUT", mat_name, "faces", len(faces), "remover", len(kill))
    if kill:
        bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(mesh.data)
    bm.free()
    # material opaco: tira o alpha do shader e o map_d do MTL/OBJ
    mat = mesh.data.materials[idx]
    mat.use_backface_culling = False
    if mat.use_nodes:
        for n in mat.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                for inp in n.inputs:
                    if inp.name == "Alpha" and inp.is_linked:
                        for l in list(inp.links):
                            mat.node_tree.links.remove(l)
                if "Alpha" in n.inputs:
                    n.inputs["Alpha"].default_value = 1.0
    try:
        mat.blend_method = "OPAQUE"
    except Exception:
        pass
    try:
        mat.surface_render_method = "DITHERED"
    except Exception:
        pass


cut_alpha("Material__26.001")   # barba / sobrancelha
cut_alpha("Material__40.001")   # cabelo

# centro/pes no chao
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
      "verts", len(mesh.data.vertices), "tris", len(mesh.data.polygons))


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
    def shot(name, pos, tgt, lens=55):
        cam.data.lens = lens
        cam.location = pos
        d = Vector(tgt) - Vector(pos)
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(QA, name)
        bpy.ops.render.render(write_still=True)
        print("SHOT", name)
    shot(f"{tag}_front.png", (0, -3.4, 1.05), (0, 0, .95))
    shot(f"{tag}_head.png", (0.32, -0.85, 1.76), (0, -0.02, 1.74), 80)


render_previews("tpose_opaco")

if not EXPORT:
    print("PREVIEW OK")
    sys.exit(0)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(QA, "man_tpose_opaco.blend"))

texdir = os.path.join(OUT, "man_tpose_opaco_textures")
os.makedirs(texdir, exist_ok=True)
for m in mesh.data.materials:
    if not m or not m.use_nodes:
        continue
    for n in m.node_tree.nodes:
        if n.type != "TEX_IMAGE" or not n.image or not n.image.packed_file:
            continue
        im = n.image
        name = "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in im.name) + ".png"
        with open(os.path.join(texdir, name), "wb") as f:
            f.write(im.packed_file.data)
        im.filepath = os.path.join(texdir, name)

bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
bpy.context.view_layer.objects.active = mesh
fbx = os.path.join(OUT, "man_tpose_opaco.fbx")
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"},
                         embed_textures=True, path_mode="COPY", add_leaf_bones=False,
                         bake_anim=False, apply_scale_options="FBX_SCALE_NONE")
print("FBX", fbx, os.path.getsize(fbx))

objdir = os.path.join(OUT, "man_tpose_opaco_obj")
if os.path.isdir(objdir):
    shutil.rmtree(objdir)
os.makedirs(objdir, exist_ok=True)
obj = os.path.join(objdir, "man_tpose.obj")
bpy.ops.wm.obj_export(filepath=obj, export_selected_objects=True, apply_modifiers=True,
                      export_materials=True, path_mode="COPY", export_uv=True, export_normals=True)
for f in os.listdir(texdir):
    shutil.copy2(os.path.join(texdir, f), os.path.join(objdir, f))
zp = os.path.join(OUT, "man_tpose_opaco_obj.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in os.listdir(objdir):
        z.write(os.path.join(objdir, f), f)
print("OBJ ZIP", zp, os.path.getsize(zp))
print("FIM")
