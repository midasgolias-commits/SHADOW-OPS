"""Inspeciona os dois novos personagens: tamanho, rig, texturas e render de conferencia."""
import bpy, os, math
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "renders", "players")
os.makedirs(OUT, exist_ok=True)

CASES = [
    ("man", os.path.join(ROOT, r"assets\characters\man_base_mesh\source\man_base_mesh.glb")),
    ("ray", os.path.join(ROOT, r"assets\characters\ray\source\the_underwear_of_ray.glb")),
]


def mat(name, rgb, rough=0.9):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value = (*rgb, 1)
    n.inputs["Roughness"].default_value = rough
    return m


for tag, path in CASES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=path)

    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    print("=" * 70)
    print("CASO", tag, "| malhas", len(meshes), "| armaduras", len(arms), "| animacoes", len(bpy.data.actions))

    dg = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    verts = 0
    tris = 0
    for o in meshes:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        verts += len(me.vertices)
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
        for v in me.vertices:
            w = o.matrix_world @ v.co
            mn = Vector((min(mn[i], w[i]) for i in range(3)))
            mx = Vector((max(mx[i], w[i]) for i in range(3)))
        ev.to_mesh_clear()
    print("TAMANHO", tuple(round(x, 3) for x in (mx - mn)), "| z", round(mn.z, 3), "a", round(mx.z, 3))
    print("GEOMETRIA", verts, "verts |", tris, "tris")
    if arms:
        for a in arms:
            print("BONES", a.name, len(a.data.bones), [b.name for b in a.data.bones][:40])
    for img in bpy.data.images:
        if img.name != "Render Result":
            print("IMG", img.name, tuple(img.size), img.file_format, img.packed_file is not None)
    for m in bpy.data.materials:
        if m.use_nodes:
            texs = [n.image.name for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
            print("MAT", m.name, "tex", texs)

    # cena de render
    h = mx.z - mn.z
    cx = (mn.x + mx.x) / 2
    cy = (mn.y + mx.y) / 2
    bpy.ops.mesh.primitive_plane_add(size=30, location=(cx, cy, mn.z))
    bpy.context.object.data.materials.append(mat("piso", (0.12, 0.125, 0.135)))
    bpy.ops.mesh.primitive_plane_add(size=30, location=(cx, cy + 7, h * 0.55), rotation=(math.radians(90), 0, 0))
    bpy.context.object.data.materials.append(mat("fundo", (0.045, 0.05, 0.06)))

    world = bpy.data.worlds.new("W")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.04, 0.05, 0.065, 1)
    bg.inputs["Strength"].default_value = 1.0
    scene.world = world

    def area(nm, loc, power, size, color=(1, 1, 1), target=None):
        d = bpy.data.lights.new(nm, type="AREA")
        d.energy = power
        d.size = size
        d.color = color
        o = bpy.data.objects.new(nm, d)
        bpy.context.collection.objects.link(o)
        o.location = loc
        tg = target or Vector((cx, cy, mn.z + h * 0.55))
        o.rotation_euler = (tg - o.location).to_track_quat("-Z", "Y").to_euler()

    area("key", (cx - 4.5, cy - 6.5, mn.z + h * 1.5), 900, 5)
    area("fill", (cx + 5.5, cy - 4.5, mn.z + h * 0.85), 320, 4.5, (0.85, 0.9, 1.0))
    area("rim", (cx + 0.5, cy + 4.2, mn.z + h * 1.3), 700, 3.5, (1.0, 0.95, 0.85))

    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("cam", cam_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam

    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.render.image_settings.file_format = "PNG"
    scene.render.resolution_x = 760
    scene.render.resolution_y = 1000
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    scene.view_settings.exposure = 0.4

    for nm, pos, scale in (
        ("frente", (cx, cy - 9, mn.z + h * 0.55), h * 1.16),
        ("3q", (cx - 6.2, cy - 6.2, mn.z + h * 0.6), h * 1.16),
        ("rosto", (cx, cy - 9, mn.z + h * 0.9), h * 0.34),
    ):
        cam.location = Vector(pos)
        tgt = Vector((cx, cy, mn.z + h * (0.55 if nm != "rosto" else 0.9)))
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam_data.ortho_scale = scale
        scene.render.filepath = os.path.join(OUT, f"{tag}_{nm}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDER", scene.render.filepath)
print("FIM")
