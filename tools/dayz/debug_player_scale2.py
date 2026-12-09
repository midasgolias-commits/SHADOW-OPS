"""Testa a ordem correta: soltar pais mantendo transformacao, medir, juntar, aplicar escala."""
import bpy, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(ROOT, r"assets\characters\survivor_female\glb\survivor.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
ico = bpy.data.objects.get("Icosphere")
if ico:
    bpy.data.objects.remove(ico, do_unlink=True)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]

if rig.animation_data:
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()

def world_bbox(objs):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        pts += [oe.matrix_world @ v.co for v in me.vertices]
        oe.to_mesh_clear()
    lo = [round(min(p[i] for p in pts), 3) for i in range(3)]
    hi = [round(max(p[i] for p in pts), 3) for i in range(3)]
    return lo, hi

print("ANTES", world_bbox(meshes))
print("RIG world scale", tuple(round(x, 4) for x in rig.matrix_world.to_scale()),
      "loc", tuple(round(x, 3) for x in rig.matrix_world.to_translation()),
      "rot", tuple(round(x, 2) for x in rig.matrix_world.to_euler()))

bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.context.view_layer.update()
print("APOS SOLTAR", world_bbox(meshes))
print("RIG world scale", tuple(round(x, 4) for x in rig.matrix_world.to_scale()))

for o in list(bpy.data.objects):
    if o.type == "EMPTY":
        bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()
print("APOS EMPTIES", world_bbox(meshes))

# junta
body = max(meshes, key=lambda o: len(o.data.vertices))
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
body = bpy.context.object
print("JOIN", world_bbox([body]), "obj scale", tuple(round(x, 3) for x in body.scale))

# aplica rotacao/escala nos dois
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True); body.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.context.view_layer.update()
print("APOS APPLY", world_bbox([body]), "rig scale", tuple(round(x, 3) for x in rig.scale))
print("HIP", tuple(round(x, 3) for x in (rig.matrix_world @ rig.data.bones["Hips"].head_local)))
print("FIM")
