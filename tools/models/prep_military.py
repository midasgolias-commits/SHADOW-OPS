"""Inspeciona e prepara o Military Tactical Suit (Sketchfab) para o jogo.

- Importa o GLB original.
- Mostra escala, ossos, materiais e texturas.
- Renderiza frente/lado/costas para QA.
- Salva um .blend de trabalho.

Uso:
  blender --background --factory-startup --python tools/models/prep_military.py
"""
import bpy
import os
import math
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SRC = os.path.join(ROOT, "renders", "characters", "military", "military_tactical.glb")
OUT = os.path.join(ROOT, "renders", "characters", "military")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)

print("=== OBJETOS ===")
for o in bpy.context.scene.objects:
    dims = tuple(round(v, 3) for v in o.dimensions)
    print(o.type, o.name, "dims", dims, "loc", tuple(round(v, 3) for v in o.location),
          "scale", tuple(round(v, 4) for v in o.scale), "parent", o.parent.name if o.parent else None)

arm = next((o for o in bpy.context.scene.objects if o.type == 'ARMATURE'), None)
if arm:
    print("=== ARMATURE ===", arm.name, "scale", tuple(round(v, 4) for v in arm.scale),
          "dims", tuple(round(v, 3) for v in arm.dimensions))
    print("bones", len(arm.data.bones))
    for b in list(arm.data.bones)[:25]:
        print(" bone", b.name, "parent", b.parent.name if b.parent else None,
              "head", tuple(round(v, 3) for v in b.head_local), "tail", tuple(round(v, 3) for v in b.tail_local))

print("=== MATERIAIS/TEXTURAS ===")
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    imgs = [n.image.name for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
    print("mat", m.name, "imgs", imgs)
for im in bpy.data.images:
    if im.name in ('Render Result', 'Viewer Node'):
        continue
    print("img", im.name, im.size[:], im.file_format)

# Enquadramento: usa a caixa de todos os meshes (ignora o olho minúsculo)
mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
for o in bpy.context.scene.objects:
    if o.type != 'MESH':
        continue
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
center = (mins + maxs) / 2
size = maxs - mins
print("caixa mundo", tuple(round(v, 3) for v in mins), tuple(round(v, 3) for v in maxs), "tam", tuple(round(v, 3) for v in size))

# chão e luzes simples
bpy.ops.mesh.primitive_plane_add(size=max(size.x, size.y, size.z) * 4, location=(center.x, center.y, mins.z))
floor = bpy.context.object; floor.name = "QA_Floor"
mat = bpy.data.materials.new("QA_Floor"); mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bsdf.inputs['Base Color'].default_value = (0.18, 0.2, 0.23, 1)
bsdf.inputs['Roughness'].default_value = .9
floor.data.materials.append(mat)

world = bpy.data.worlds.new("World"); bpy.context.scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.035, 0.04, 0.05, 1); bg.inputs[1].default_value = .6

def add_area(name, loc, energy, color, size_):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = size_
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    direction = center - o.location
    o.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    return o

add_area("Key", center + Vector((3, -4, 2.5)), 900, (1.0, .96, .9), 3)
add_area("Fill", center + Vector((-4, -2, 1.5)), 400, (.72, .82, 1.0), 4)
add_area("Rim", center + Vector((0, 4, 3)), 700, (1.0, .93, .82), 2.5)

cam_data = bpy.data.cameras.new("QA_Cam"); cam = bpy.data.objects.new("QA_Cam", cam_data)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
cam_data.lens = 55

sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 700; sc.render.resolution_y = 900
sc.render.film_transparent = False
sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

# enquadra a figura de frente (-Y), 3/4, lado (+X) e costas (+Y)
dist = max(size.z * 1.25, size.x * 1.8, 2.5)
views = {
    "front": Vector((0, -dist, center.z + size.z * .02)),
    "three_quarter": Vector((dist * .7, -dist * .7, center.z + size.z * .02)),
    "side": Vector((dist, 0, center.z + size.z * .02)),
    "back": Vector((0, dist, center.z + size.z * .02)),
}
for name, pos in views.items():
    cam.location = pos
    direction = center - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f"military_{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER", sc.render.filepath)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "military_work.blend"))
print("SALVO", os.path.join(OUT, "military_work.blend"))
