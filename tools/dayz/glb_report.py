"""Compara a estrutura de dois GLBs: materiais, texturas e UVs (TEXCOORD)."""
import json, struct, sys, os


def read_glb(path):
    with open(path, "rb") as f:
        data = f.read()
    magic, version, length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "nao e GLB"
    off = 12
    js = None
    while off < length:
        clen, ctype = struct.unpack_from("<II", data, off)
        off += 8
        chunk = data[off:off + clen]
        off += clen
        if ctype == 0x4E4F534A:
            js = json.loads(chunk.decode("utf-8"))
    return js


for path in sys.argv[1:]:
    g = read_glb(path)
    print("=" * 90)
    print(os.path.basename(path), f"{os.path.getsize(path)/1048576:.2f} MB")
    print("meshes", len(g.get("meshes", [])), "| nodes", len(g.get("nodes", [])),
          "| materials", len(g.get("materials", [])), "| images", len(g.get("images", [])),
          "| textures", len(g.get("textures", [])), "| animations", len(g.get("animations", [])))

    def texinfo(t):
        if not t:
            return None
        ti = t.get("index")
        tex = g["textures"][ti]
        src = tex.get("source")
        img = g["images"][src] if src is not None else {}
        return dict(tex=ti, uv=t.get("texCoord", 0), img=img.get("name"),
                    mime=img.get("mimeType"), size=len(img.get("uri", "")) if img.get("uri") else None)

    for i, m in enumerate(g.get("materials", [])):
        pbr = m.get("pbrMetallicRoughness", {})
        print(f" MAT {i} '{m.get('name')}' alpha={m.get('alphaMode')} double={m.get('doubleSided')}")
        print("   base ", texinfo(pbr.get("baseColorTexture")), "factor", pbr.get("baseColorFactor"))
        print("   mr   ", texinfo(pbr.get("metallicRoughnessTexture")), "metal", pbr.get("metallicFactor"), "rough", pbr.get("roughnessFactor"))
        print("   nrm  ", texinfo(m.get("normalTexture")), "scale", (m.get("normalTexture") or {}).get("scale"))
        print("   occ  ", texinfo(m.get("occlusionTexture")), "strength", (m.get("occlusionTexture") or {}).get("strength"))
        print("   emis ", texinfo(m.get("emissiveTexture")), "factor", m.get("emissiveFactor"))

    print(" IMAGES:")
    for i, img in enumerate(g.get("images", [])):
        print(f"   {i}: name={img.get('name')} mime={img.get('mimeType')} uri={str(img.get('uri'))[:60]}")

    print(" MESHES:")
    for i, me in enumerate(g.get("meshes", [])):
        for j, p in enumerate(me.get("primitives", [])):
            attrs = p.get("attributes", {})
            uvs = sorted(a for a in attrs if a.startswith("TEXCOORD"))
            print(f"   MESH {i} '{me.get('name')}' prim {j} mat={p.get('material')} uvs={uvs} pos_attr={attrs.get('POSITION')}")
