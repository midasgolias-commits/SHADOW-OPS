"""Mede as partes do Grim para posicionar as juntas do esqueleto."""
import bpy, os
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, r"assets\zombies\sketchfab\grim_src\source\Zombie Static.fbx")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC)
objs = [o for o in bpy.data.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if len(objs) > 1:
    bpy.ops.object.join()
ob = bpy.context.object
pts = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
s = 1.8 / (hi.z - lo.z)
ob.scale = (s, s, s)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
lo, hi = lo * s, hi * s
ob.location = (-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)
bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)
print("DIMS", tuple(round(x, 3) for x in ob.dimensions), "origem dos pes no z=0, frente = -Y")

# materiais = partes originais
for i, m in enumerate(ob.data.materials):
    vs = [v for v in ob.data.vertices if any(g.group == i for g in v.groups)]
    # mais confiavel: faces com esse material
    vids = set()
    for p in ob.data.polygons:
        if p.material_index == i:
            vids.update(p.vertices)
    if not vids:
        continue
    co = [ob.data.vertices[j].co for j in vids]
    print(f"PARTE {m.name}: verts {len(co)}")
    for side, cond in (("L", lambda c: c.x > 0.02), ("R", lambda c: c.x < -0.02), ("C", lambda c: abs(c.x) <= 0.02)):
        cs = [c for c in co if cond(c)]
        if not cs:
            continue
        mn = Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs)))
        mx = Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs)))
        print(f"   {side}: x[{mn.x:+.3f},{mx.x:+.3f}] y[{mn.y:+.3f},{mx.y:+.3f}] z[{mn.z:+.3f},{mx.z:+.3f}] n={len(cs)}")

# fatias horizontais do corpo (sem bracos: |x|<0.28)
print("FATIAS z, x_range, y_range")
for z0 in [0.0, 0.1, 0.2, 0.35, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7]:
    cs = [v.co for v in ob.data.vertices if z0 <= v.co.z < z0 + 0.1]
    if not cs:
        continue
    print(f" z {z0:.1f}: x[{min(c.x for c in cs):+.3f},{max(c.x for c in cs):+.3f}] y[{min(c.y for c in cs):+.3f},{max(c.y for c in cs):+.3f}] n={len(cs)}")
print("FIM")
