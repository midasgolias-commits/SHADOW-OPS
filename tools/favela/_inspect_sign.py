import bpy

o = bpy.data.objects["obj_sign_2"]
print("=== sign_2 polys bar ===")
for p in o.data.polygons:
    vs = [o.data.vertices[i].co for i in p.vertices]
    cx = sum(v.x for v in vs) / len(vs)
    cy = sum(v.y for v in vs) / len(vs)
    cz = sum(v.z for v in vs) / len(vs)
    if -21 <= cx <= -17 and -23 <= cy <= -20:
        print("center", round(cx, 2), round(cy, 2), round(cz, 2),
              "normal", tuple(round(n, 2) for n in p.normal),
              "verts", [(round(v.x, 2), round(v.y, 2), round(v.z, 2)) for v in vs])

print("=== objects near bar front ===")
for ob in bpy.data.objects:
    if ob.type != "MESH":
        continue
    for p in ob.data.polygons:
        vs = [ob.data.vertices[i].co for i in p.vertices]
        cx = sum(v.x for v in vs) / len(vs)
        cy = sum(v.y for v in vs) / len(vs)
        cz = sum(v.z for v in vs) / len(vs)
        if -20.5 <= cx <= -17.5 and -22.1 <= cy <= -21.5 and 3.3 <= cz <= 4.0:
            print(ob.name, [m.name for m in ob.data.materials],
                  "center", round(cx, 2), round(cy, 2), round(cz, 2),
                  "normal", tuple(round(n, 2) for n in p.normal))
            break
