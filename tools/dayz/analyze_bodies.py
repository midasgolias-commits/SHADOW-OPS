"""Mede pontos do corpo (fatias) dos dois personagens e o esqueleto UE4 de referencia."""
import bpy, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CASES = [
    ("man", os.path.join(ROOT, r"assets\characters\man_base_mesh\source\man_base_mesh.glb"), 0.01),
    ("ray", os.path.join(ROOT, r"assets\characters\ray\source\the_underwear_of_ray.glb"), 1.0),
]


def world_verts(objs):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        pts += [mw @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return pts


for tag, path, s in CASES:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if s != 1.0:
        bpy.ops.object.select_all(action="DESELECT")
        for o in bpy.data.objects:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        for o in bpy.data.objects:
            if o.parent is None:
                o.scale = (s, s, s)
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        for o in bpy.data.objects:
            o.select_set(True)
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    pts = world_verts(meshes)
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    lo = Vector((min(xs), min(ys), min(zs))); hi = Vector((max(xs), max(ys), max(zs)))
    H = hi.z - lo.z
    print("=" * 80)
    print("CASO", tag, "H", round(H, 3), "bbox", tuple(round(v, 3) for v in (hi - lo)), "zmin", round(lo.z, 3))
    print("FATIAS z% -> x[min,max] largura | y[min,max] prof | n")
    for i in range(0, 101, 2):
        z = lo.z + H * i / 100
        band = [p for p in pts if abs(p.z - z) < H * 0.006]
        if not band:
            continue
        bx = (min(p.x for p in band), max(p.x for p in band))
        by = (min(p.y for p in band), max(p.y for p in band))
        print(f"  {i:3d}% z={z:5.3f} x[{bx[0]:6.3f},{bx[1]:6.3f}] w={bx[1]-bx[0]:5.3f} y[{by[0]:5.3f},{by[1]:5.3f}] n={len(band)}")

# esqueleto UE4
print("=" * 80)
bpy.ops.wm.read_factory_settings(use_empty=True)
ANIM = os.path.join(ROOT, r"assets\anims\third_person\extracted\source\TPAnimations.fbx")
bpy.ops.import_scene.fbx(filepath=ANIM)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
print("UE4", arm.name, "ossos", len(arm.data.bones), "escala", tuple(round(x, 4) for x in arm.matrix_world.to_scale()))
bpy.context.view_layer.update()
for name in ["root", "pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head",
             "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l",
             "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r",
             "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r", "foot_r", "ball_r",
             "index_01_l", "index_02_l", "index_03_l"]:
    b = arm.data.bones.get(name)
    if not b:
        print("SEM", name)
        continue
    h = arm.matrix_world @ b.head_local
    t = arm.matrix_world @ b.tail_local
    print(f"  {name:14s} head=({h.x:6.3f},{h.y:6.3f},{h.z:6.3f}) tail=({t.x:6.3f},{t.y:6.3f},{t.z:6.3f})")
print("FIM")
