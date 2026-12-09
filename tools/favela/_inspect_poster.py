import bpy
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath=r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\favela\favela_test.blend")
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    for slot in ob.material_slots:
        mat = slot.material
        if not mat or mat.name != "poster_2":
            continue
        idx = slot.slot_index
        uvl = ob.data.uv_layers.active
        print("OBJECT", ob.name, "quads:")
        for poly in ob.data.polygons:
            if poly.material_index != idx:
                continue
            vs = [ob.matrix_world @ ob.data.vertices[vi].co for vi in poly.vertices]
            uvs = [tuple(uvl.data[li].uv) for li in poly.loop_indices]
            c = sum(vs, Vector()) / len(vs)
            print("  center", tuple(round(v, 2) for v in c),
                  "verts", [tuple(round(v, 2) for v in p) for p in vs],
                  "uvs", [tuple(round(v, 2) for v in uv) for uv in uvs])
