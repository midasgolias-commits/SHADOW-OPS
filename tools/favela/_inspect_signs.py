import bpy
from mathutils import Vector

bpy.ops.wm.open_mainfile(filepath=r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\renders\favela\favela_test.blend")
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    for slot in ob.material_slots:
        mat = slot.material
        if not mat or not (mat.name.startswith("sign_") or mat.name.startswith("poster_") or mat.name == "menu_1"):
            continue
        idx = slot.slot_index
        pts = []
        for poly in ob.data.polygons:
            if poly.material_index == idx:
                for vi in poly.vertices:
                    pts.append(ob.matrix_world @ ob.data.vertices[vi].co)
        if not pts:
            continue
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        print(f"{mat.name}: {len(pts)//4} quads  min=({mn.x:.2f},{mn.y:.2f},{mn.z:.2f}) max=({mx.x:.2f},{mx.y:.2f},{mx.z:.2f})")
