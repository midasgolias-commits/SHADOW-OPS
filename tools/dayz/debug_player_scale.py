"""Diagnostico de escala: onde o bbox cresce ao montar o jogador."""
import bpy, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(ROOT, r"assets\characters\survivor_female\glb\survivor.glb")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
ad = rig.animation_data
print("ACAO RIG", ad.action.name if ad and ad.action else None)
print("HIP POSE", tuple(round(x, 3) for x in rig.pose.bones["mixamorig:Hips_00"].location))

ico = bpy.data.objects.get("Icosphere")
if ico:
    bpy.data.objects.remove(ico, do_unlink=True)

def zrange(objs):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        pts += [oe.matrix_world @ v.co for v in me.vertices]
        oe.to_mesh_clear()
    if not pts:
        return None
    return (round(min(p.x for p in pts), 3), round(max(p.x for p in pts), 3),
            round(min(p.y for p in pts), 3), round(max(p.y for p in pts), 3),
            round(min(p.z for p in pts), 3), round(max(p.z for p in pts), 3))

meshes = [o for o in bpy.data.objects if o.type == "MESH"]
print("TOTAL ANTES", zrange(meshes))
for o in sorted(meshes, key=lambda x: x.name):
    print("M", o.name, zrange([o]), "parent", o.parent.name if o.parent else None,
          "ptype", o.parent_type, "bone", o.parent_bone)

# limpa pose
if rig.animation_data:
    rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
print("TOTAL SEM POSE", zrange(meshes))

# props: parent_clear keep transform
props = [o for o in meshes if not any(m.type == "ARMATURE" for m in o.modifiers)]
for o in props:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
bpy.context.view_layer.update()
print("TOTAL APOS SOLTAR", zrange(meshes))
for o in sorted(props, key=lambda x: x.name):
    print("P", o.name, zrange([o]))
print("FIM")
