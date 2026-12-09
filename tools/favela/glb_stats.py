"""Conta triangulos por material no GLB, sem Blender."""
import json
import struct
import sys
from collections import Counter

path = sys.argv[1] if len(sys.argv) > 1 else "assets/maps/favela/favela.glb"
with open(path, "rb") as f:
    data = f.read()

magic, version, length = struct.unpack_from("<III", data, 0)
assert magic == 0x46546C67, "nao e GLB"
off = 12
js = None
while off < length:
    clen, ctype = struct.unpack_from("<II", data, off)
    chunk = data[off + 8:off + 8 + clen]
    if ctype == 0x4E4F534A:
        js = json.loads(chunk.decode("utf-8"))
        break
    off += 8 + clen

mats = js["materials"]
acc = js["accessors"]
tris = Counter()
verts = Counter()
for mesh in js["meshes"]:
    for prim in mesh["primitives"]:
        mi = prim.get("material")
        name = mats[mi]["name"] if mi is not None else "(sem material)"
        if "indices" in prim:
            n = acc[prim["indices"]]["count"] // 3
        else:
            n = acc[prim["attributes"]["POSITION"]]["count"] // 3
        tris[name] += n
        verts[name] += acc[prim["attributes"]["POSITION"]]["count"]

print("GLB:", path)
print("triangulos:", sum(tris.values()), "materiais:", len(tris))
for name, n in tris.most_common():
    print(f"{n:8d}  {verts[name]:8d} verts  {name}")
