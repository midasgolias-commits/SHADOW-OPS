"""Veículos CC-BY (Sketchfab) e cadeira CC0 (Poly Haven) do mapa FAVELA.

Os modelos entram com poucos triângulos e **um único material** para não
estourar o orçamento de draw calls: a cor de cada material/textura é assada
em atributo de cor por vértice (`Col`). O GLB leva COLOR_0 e um material
`imported_vc`; o three.js pinta os carros com essas cores.

Licenças:
  - Fiat Uno, Kombi, Fusca, Chevette, CB750: CC-BY (Sketchfab, créditos em
    docs/favela/CREDITOS-MODELOS.md).
  - Cadeira monobloc: CC0 (Poly Haven, plastic_monobloc_chair_01).
"""
import math
import os
from array import array

import bpy
from mathutils import Vector

from core import add_coll

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SRC = os.path.join(ROOT, "assets", "maps", "favela", "models", "src")

# kind -> (arquivo, comprimento alvo em m, triângulos alvo, inverter 180°)
SPECS = {
    "uno":      ("fiat_uno.glb", 3.65, 1150, False),
    "kombi":    ("vw_kombi.glb", 4.30, 2500, False),
    "fusca":    ("vw_fusca.glb", 4.00, 3800, True),
    "chevette": ("chevette.glb", 4.15, 4400, False),
    "cb750":    ("cb750.glb", 2.10, 2900, False),
    "chair":    ("monobloc/monobloc.gltf", 0.63, 500, False),
    # estátua importada (Creazilla Open License): escala pela ALTURA, 30 m.
    # A 150 m do mirante o Cristo tem ~90 px de altura: 10,8k tris eram
    # detalhe invisível e estouravam a meta de 320k do GLB (revisão I).
    "christ":   ("christ/christ.glb", 30.0, 2400, False, "z"),
}

TEMPLATES = {}
INSTANCES = []
_MAT = None
_STONE_MAT = None


def _mesh_bbox(objs):
    mn = Vector((1e9, 1e9, 1e9))
    mx = Vector((-1e9, -1e9, -1e9))
    for o in objs:
        if o.type != "MESH":
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            mn.x = min(mn.x, w.x); mn.y = min(mn.y, w.y); mn.z = min(mn.z, w.z)
            mx.x = max(mx.x, w.x); mx.y = max(mx.y, w.y); mx.z = max(mx.z, w.z)
    return mn, mx


def _flatten(new):
    """Tira pais/empties e aplica transformações nos meshes."""
    for o in new:
        if o.parent is not None:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return meshes


def _join(meshes):
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = "model_" + obj.name
    return obj


def _tri_count(obj):
    return sum(max(0, len(p.vertices) - 2) for p in obj.data.polygons)


def _decimate(obj, target):
    tris = _tri_count(obj)
    if tris <= target * 1.02:
        return
    mod = obj.modifiers.new("dec", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = max(0.01, target / tris)
    mod.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def _find_tex(socket, depth=0):
    if not socket.is_linked or depth > 6:
        return None
    node = socket.links[0].from_node
    if node.type == "TEX_IMAGE" and node.image:
        return node.image
    for inp in node.inputs:
        img = _find_tex(inp, depth + 1)
        if img:
            return img
    return None


def _base_color(mat):
    if not mat or not mat.use_nodes:
        return (0.5, 0.5, 0.5)
    nt = mat.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not bsdf:
        return (0.5, 0.5, 0.5)
    inp = bsdf.inputs["Base Color"]
    if inp.is_linked:
        src = inp.links[0].from_node
        if src.type == "RGB":
            c = src.outputs[0].default_value
            return (c[0], c[1], c[2])
    c = inp.default_value
    return (c[0], c[1], c[2])


def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _image_buffer(img):
    """Pixels crus (sRGB) em array('f'); uma imagem por vez."""
    w, h = img.size
    if w < 2 or h < 2:
        return 0, 0, None
    buf = array("f", [0.0]) * (w * h * 4)
    try:
        img.pixels.foreach_get(buf)
    except Exception:
        return 0, 0, None
    return w, h, buf


def _bake_vertex_colors(obj):
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    # criar o atributo ANTES de pegar a UV: o new() realoca as camadas e
    # invalida a referência antiga de uv_layers.active.data
    if "Col" not in me.color_attributes:
        me.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
    uv = me.uv_layers.active.data
    col = me.color_attributes["Col"]
    flat = [0.5, 0.5, 0.5, 1.0] * len(me.loops)
    mats = list(me.materials)
    # agrupa por material: uma textura carregada por vez (memória baixa)
    groups = {}
    for poly in me.polygons:
        groups.setdefault(poly.material_index, []).append(poly)
    for mi, polys in groups.items():
        mat = mats[mi] if 0 <= mi < len(mats) else None
        bsdf = None
        if mat and mat.use_nodes:
            bsdf = next((n for n in mat.node_tree.nodes
                         if n.type == "BSDF_PRINCIPLED"), None)
        tex = _find_tex(bsdf.inputs["Base Color"]) if bsdf else None
        base = _base_color(mat)
        w = h = 0
        buf = None
        if tex:
            w, h, buf = _image_buffer(tex)
        for poly in polys:
            for li in poly.loop_indices:
                c = None
                if buf is not None:
                    u, v = uv[li].uv
                    x = int((u % 1.0) * w) % w
                    y = int((v % 1.0) * h) % h
                    p = (y * w + x) * 4
                    c = (_srgb_to_linear(buf[p]), _srgb_to_linear(buf[p + 1]),
                         _srgb_to_linear(buf[p + 2]))
                if c is None:
                    c = base
                k = li * 4
                flat[k] = c[0]
                flat[k + 1] = c[1]
                flat[k + 2] = c[2]
                flat[k + 3] = 1.0
        del buf
    col.data.foreach_set("color", flat)


def _vc_material():
    global _MAT
    if _MAT:
        return _MAT
    mat = bpy.data.materials.new("imported_vc")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.42
    bsdf.inputs["Metallic"].default_value = 0.12
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    vc.location = (-320, 120)
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    mat["favela_tile"] = 1.0
    _MAT = mat
    return mat


def _stone_material():
    """Material da estátua: pedra clara, fosca, sem brilho de carro."""
    global _STONE_MAT
    if _STONE_MAT:
        return _STONE_MAT
    mat = bpy.data.materials.new("imported_stone")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = 0.86
    bsdf.inputs["Metallic"].default_value = 0.0
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    vc.location = (-320, 120)
    nt.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    mat["favela_tile"] = 1.0
    _STONE_MAT = mat
    return mat


def _load(kind):
    spec = SPECS[kind]
    file, target, target_tris, flip = spec[:4]
    axis = spec[4] if len(spec) > 4 else "y"
    path = os.path.join(SRC, file)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = _flatten(new)
    if not meshes:
        raise RuntimeError("modelo sem mesh: " + path)
    obj = _join(meshes)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mn, mx = _mesh_bbox([obj])
    if flip:
        obj.rotation_euler.z = math.pi
        bpy.ops.object.transform_apply(rotation=True)
        mn, mx = _mesh_bbox([obj])
    span = (mx.z - mn.z) if axis == "z" else (mx.y - mn.y)
    if span > 0.01:
        s = target / span
        obj.scale = (s, s, s)
        bpy.ops.object.transform_apply(scale=True)
    _decimate(obj, target_tris)
    print("  bake", kind, flush=True)
    _bake_vertex_colors(obj)
    print("  origem", kind, flush=True)
    # origem no centro da base
    mn, mx = _mesh_bbox([obj])
    cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    for v in obj.data.vertices:
        v.co.x -= cx
        v.co.y -= cy
        v.co.z -= mn.z
    obj.data.update()
    print("  material", kind, flush=True)
    # material único
    obj.data.materials.clear()
    obj.data.materials.append(_vc_material())
    for p in obj.data.polygons:
        p.material_index = 0
    print("  unlink", kind, flush=True)
    # tira da cena até a hora de posicionar
    for coll in list(obj.users_collection):
        coll.objects.unlink(obj)
    print("MODELO", kind, "tris", _tri_count(obj),
          "dims", round(mx.x - mn.x, 2), round(mx.y - mn.y, 2),
          round(mx.z - mn.z, 2))
    return obj


def prepare():
    """Carrega todos os modelos. Chamar depois de B.flush()."""
    for kind in SPECS:
        try:
            TEMPLATES[kind] = _load(kind)
        except Exception as e:
            print("! modelo falhou", kind, e)


def place(kind, x, y, z, yaw=0.0, collide=True, tag="car", scale=1.0):
    """Duplica um modelo posicionado no mundo. scale ajusta a altura final."""
    tmpl = TEMPLATES.get(kind)
    if not tmpl:
        return None
    dup = tmpl.copy()
    dup.data = tmpl.data
    bpy.context.scene.collection.objects.link(dup)
    dup.location = (x, y, z)
    dup.scale = (scale, scale, scale)
    # Os GLBs importados entram em QUATERNION: sem trocar o modo, o
    # rotation_euler é ignorado e todo carro fica atravessado na rua. Vale
    # para todos os modelos (antes só o Cristo era corrigido).
    dup.rotation_mode = "XYZ"
    dup.rotation_euler = (0.0, 0.0, yaw)
    bpy.context.view_layer.update()
    if collide:
        mn, mx = _mesh_bbox([dup])
        add_coll(mn.x, mn.y, mn.z, mx.x, mx.y, mx.z, tag)
    if kind == "christ":
        dup["stone"] = 1
    INSTANCES.append(dup)
    return dup


def _join_group(objs, name, mat, label):
    if not objs:
        return None
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.name = name
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.material_index = 0
    print("MODELOS", label, "tris", _tri_count(obj))
    return obj


def finalize():
    """Junta carros/cadeiras e a estátua em dois objetos (2 draw calls)."""
    global INSTANCES
    if not INSTANCES:
        return
    stone = [o for o in INSTANCES if o.get("stone")]
    rest = [o for o in INSTANCES if not o.get("stone")]
    _join_group(rest, "imported_vehicles", _vc_material(), "veículos")
    _join_group(stone, "imported_christ", _stone_material(), "Cristo")
    print("MODELOS juntados:", len(INSTANCES))
    for tmpl in TEMPLATES.values():
        if tmpl.name in bpy.data.objects:
            bpy.data.objects.remove(tmpl, do_unlink=True)
    INSTANCES = []
