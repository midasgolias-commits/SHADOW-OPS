"""Inspeciona e renderiza o CB750 fonte (GLB) para achar a roda solta."""
import bpy, os
from mathutils import Vector

SRC = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\maps\favela\models\src\cb750.glb"
OUT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\favela\cb750_qa"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
objs = [o for o in bpy.data.objects if o.type == 'MESH']
print('MESHES', len(objs))
for o in objs:
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    mn = tuple(round(min(v[i] for v in bb), 2) for i in range(3))
    mx = tuple(round(max(v[i] for v in bb), 2) for i in range(3))
    print('OBJ', o.name, 'parent', o.parent.name if o.parent else None, 'verts', len(o.data.vertices),
          'mods', [m.type for m in o.modifiers], 'mn', mn, 'mx', mx)
# render 4 views
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE_NEXT'
scene.render.resolution_x = 900
scene.render.resolution_y = 600
scene.render.film_transparent = False
scene.world = bpy.data.worlds.new('W')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (0.6, 0.65, 0.7, 1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1.2
# sun
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 4
so = bpy.data.objects.new('Sun', sd); scene.collection.objects.link(so)
so.rotation_euler = (0.9, 0.2, 0.7)
# floor
bpy.ops.mesh.primitive_plane_add(size=20)
# camera
cd = bpy.data.cameras.new('Cam'); cd.lens = 50
cam = bpy.data.objects.new('Cam', cd); scene.collection.objects.link(cam); scene.camera = cam

bb = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
mx = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
ctr = (mn + mx) / 2
print('BBOX', tuple(round(v, 2) for v in mn), tuple(round(v, 2) for v in mx), 'SIZE', tuple(round(v, 2) for v in (mx - mn)))
views = {
    'side': (ctr + Vector((4.5, 0, 1.6)), ctr),
    'front': (ctr + Vector((0, -4.5, 1.6)), ctr),
    'back': (ctr + Vector((0, 4.5, 1.6)), ctr),
    '3q': (ctr + Vector((3.4, -3.4, 2.2)), ctr),
}
for name, (loc, tgt) in views.items():
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
print('DONE')
