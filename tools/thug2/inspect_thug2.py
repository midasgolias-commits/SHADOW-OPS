"""Inspeciona o Thug 2 (GLB estático da Sketchfab) e renderiza para ver pose/escala."""
import bpy
import os
from mathutils import Vector

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SRC = os.path.join(ROOT, "renders", "characters", "thug2", "thug_2.glb")
OUT = os.path.join(ROOT, "renders", "characters", "thug2", "qa")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
print("=== THUG2 ===")
tris = 0
for o in objs:
    me = o.data
    me.calc_loop_triangles()
    tris += len(me.loop_triangles)
    print("MESH", o.name, "verts", len(me.vertices), "tris", len(me.loop_triangles),
          "scale", tuple(round(v, 5) for v in o.scale), "loc", tuple(round(v, 3) for v in o.location),
          "mats", [m.name if m else None for m in o.data.materials])
print("TOTAL tris", tris)
for m in bpy.data.materials:
    if m.use_nodes:
        imgs = [n.image.name for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]
        print("mat", m.name, imgs)

mins = Vector((1e9, 1e9, 1e9)); maxs = Vector((-1e9, -1e9, -1e9))
deps = bpy.context.evaluated_depsgraph_get()
for o in objs:
    ev = o.evaluated_get(deps); me = ev.to_mesh(); mw = ev.matrix_world
    for v in me.vertices:
        w = mw @ v.co
        for i in range(3):
            mins[i] = min(mins[i], w[i]); maxs[i] = max(maxs[i], w[i])
    ev.to_mesh_clear()
center = (mins + maxs) / 2; size = maxs - mins
print("CAIXA", tuple(round(v, 3) for v in mins), tuple(round(v, 3) for v in maxs), "tam", tuple(round(v, 3) for v in size))

bpy.ops.mesh.primitive_plane_add(size=10, location=(center.x, center.y, mins.z))
floor = bpy.context.object
fm = bpy.data.materials.new('QA_Floor'); fm.use_nodes = True
fb = next(n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
fb.inputs['Base Color'].default_value = (.16, .17, .2, 1); fb.inputs['Roughness'].default_value = .9
floor.data.materials.append(fm)
world = bpy.data.worlds.new('World'); bpy.context.scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.035, .04, .05, 1); bg.inputs[1].default_value = .6

def area(name, loc, energy, color, s):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = color; d.size = s
    o = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (center - o.location).to_track_quat('-Z', 'Y').to_euler()

area('Key', center + Vector((3, -4, 2.5)), 900, (1, .96, .9), 4)
area('Fill', center + Vector((-4, -2, 1.5)), 400, (.72, .82, 1), 4)
area('Rim', center + Vector((0, 4, 3)), 700, (1, .93, .82), 3)

camd = bpy.data.cameras.new('QA_Cam'); cam = bpy.data.objects.new('QA_Cam', camd)
bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
camd.lens = 55
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE_NEXT'
sc.render.resolution_x = 640; sc.render.resolution_y = 900
sc.eevee.taa_render_samples = 24
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'

dist = max(size.z * 1.5, size.x * 1.4, 2.5)
for name, pos in {
    'front': center + Vector((0, -dist, 0)),
    'three_quarter': center + Vector((dist * .7, -dist * .7, 0)),
    'side': center + Vector((dist, 0, 0)),
    'back': center + Vector((0, dist, 0)),
}.items():
    cam.location = pos
    cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f'thug2_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER', sc.render.filepath)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "renders", "characters", "thug2", "thug2_inspect.blend"))
print('SALVO')
