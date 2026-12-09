"""Biblioteca de construção do mapa FAVELA 3 (autoral).

Tudo é geometria sólida: paredes com espessura e vãos reais, lajes, escadas,
telhados, caixas d'água. Cada peça que o jogador pode tocar entra na lista
COLL (AABB) usada pelo CollisionWorld do jogo.

Blender: x=leste, y=norte, z=cima. Jogo: x=leste, z=sul, y=cima.
"""
import bpy
import math
import random
from mathutils import Vector

TEXDIR = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\maps\favela3\tex"

# ------------------------------------------------------------------ materiais
# nome: (diffuse, normal, rough, cor, escala_m, alpha)
MATS_DEF = {
    "brick_red":      ("brick_red_diffuse.jpg", "brick_red_normal.jpg", "brick_red_rough.jpg", None, 2.2, False),
    "brick_dark":     ("brick_dark_diffuse.jpg", "brick_dark_normal.jpg", "brick_dark_rough.jpg", None, 2.2, False),
    "concrete":       ("concrete_diffuse.jpg", "concrete_normal.jpg", "concrete_rough.jpg", None, 3.0, False),
    "concrete_dark":  ("concrete_dark_diffuse.jpg", "concrete_dark_normal.jpg", "concrete_dark_rough.jpg", None, 3.0, False),
    "concrete_light": ("concrete_light_diffuse.jpg", "concrete_light_normal.jpg", "concrete_light_rough.jpg", None, 3.0, False),
    "plaster_white":  ("plaster_white_diffuse.jpg", "plaster_white_normal.jpg", "plaster_white_rough.jpg", None, 3.0, False),
    "plaster_blue":   ("plaster_blue_diffuse.jpg", "plaster_blue_normal.jpg", "plaster_blue_rough.jpg", None, 3.0, False),
    "plaster_green":  ("plaster_green_diffuse.jpg", "plaster_green_normal.jpg", "plaster_green_rough.jpg", None, 3.0, False),
    "plaster_pink":   ("plaster_pink_diffuse.jpg", "plaster_pink_normal.jpg", "plaster_pink_rough.jpg", None, 3.0, False),
    "plaster_yellow": ("plaster_yellow_diffuse.jpg", "plaster_yellow_normal.jpg", "plaster_yellow_rough.jpg", None, 3.0, False),
    "plaster_teal":   ("plaster_teal_diffuse.jpg", "plaster_teal_normal.jpg", "plaster_teal_rough.jpg", None, 3.0, False),
    "plaster_peach":  ("plaster_peach_diffuse.jpg", "plaster_peach_normal.jpg", "plaster_peach_rough.jpg", None, 3.0, False),
    "plaster_terra":  ("plaster_terracotta_diffuse.jpg", "plaster_terracotta_normal.jpg", "plaster_terracotta_rough.jpg", None, 3.0, False),
    "plaster_gray":   ("plaster_gray_diffuse.jpg", "plaster_gray_normal.jpg", "plaster_gray_rough.jpg", None, 3.0, False),
    "asphalt":        ("asphalt_diffuse.jpg", "asphalt_normal.jpg", "asphalt_rough.jpg", None, 5.0, False),
    "dirt":           ("dirt_diffuse.jpg", "dirt_normal.jpg", "dirt_rough.jpg", None, 5.0, False),
    "sidewalk":       ("sidewalk_diffuse.jpg", "sidewalk_normal.jpg", "sidewalk_rough.jpg", None, 2.5, False),
    "paver_gray":     ("paver_gray_diffuse.jpg", "paver_gray_normal.jpg", None, None, 2.5, False),
    "paver_dark":     ("paver_dark_diffuse.jpg", "paver_dark_normal.jpg", None, None, 2.5, False),
    "roof_tile":      ("roof_tile_diffuse.jpg", "roof_tile_normal.jpg", "roof_tile_rough.jpg", None, 2.0, False),
    "roof_red":       ("roof_red_diffuse.jpg", "roof_red_normal.jpg", "roof_red_rough.jpg", None, 2.0, False),
    "roof_gray":      ("roof_gray_diffuse.jpg", "roof_gray_normal.jpg", "roof_gray_rough.jpg", None, 2.5, False),
    "roof_rust":      ("roof_rust_diffuse.jpg", "roof_rust_normal.jpg", "roof_rust_rough.jpg", None, 2.5, False),
    "metal_door_green": ("metal_door_green_diffuse.jpg", "metal_door_green_normal.jpg", "metal_door_green_rough.jpg", None, 1.2, False),
    "metal_door_blue":  ("metal_door_blue_diffuse.jpg", "metal_door_blue_normal.jpg", "metal_door_blue_rough.jpg", None, 1.2, False),
    "metal_gate":     ("metal_gate_diffuse.jpg", "metal_gate_normal.jpg", "metal_gate_rough.jpg", None, 2.0, False),
    "wood":           ("wood_diffuse.jpg", "wood_normal.jpg", "wood_rough.jpg", None, 1.5, False),
    "wood_dark":      ("wood_dark_diffuse.jpg", "wood_dark_normal.jpg", "wood_dark_rough.jpg", None, 1.5, False),
    "tile_white":     ("tile_white_diffuse.jpg", "tile_white_normal.jpg", None, None, 1.5, False),
    "tile_blue":      ("tile_blue_diffuse.jpg", "tile_blue_normal.jpg", None, None, 1.5, False),
    "tarp_blue":      ("tarp_blue_diffuse.jpg", "tarp_blue_normal.jpg", None, None, 2.0, False),
    "tarp_gray":      ("tarp_gray_diffuse.jpg", "tarp_gray_normal.jpg", None, None, 2.0, False),
    "interior":       (None, None, None, (0.055, 0.048, 0.042), 1.0, False),
    "interior_floor": ("interior_floor_diffuse.jpg", "interior_floor_normal.jpg", "interior_floor_rough.jpg", None, 2.0, False),
    "glass":          (None, None, None, (0.035, 0.055, 0.07), 1.0, False),
    "metal_black":    (None, None, None, (0.035, 0.035, 0.038), 1.0, False),
    "metal_gray":     (None, None, None, (0.35, 0.36, 0.37), 1.0, False),
    "metal_white":    (None, None, None, (0.72, 0.72, 0.70), 1.0, False),
    "water_tank":     ("roof_water_tank_diffuse.jpg", "roof_water_tank_normal.jpg", "roof_water_tank_rough.jpg", None, 1.5, False),
    "blue_tank":      (None, None, None, (0.03, 0.16, 0.55), 1.0, False),
    "black_tank":     (None, None, None, (0.04, 0.045, 0.05), 1.0, False),
    "water":          (None, None, None, (0.18, 0.17, 0.12), 1.0, False),
    "foliage":        ("leaf_broad_bleed.png", None, None, None, 1.0, True),
    "palm_leaf":      ("leaf_palm_bleed.png", None, None, None, 1.0, True),
    "banana_leaf":    ("leaf_banana_bleed.png", None, None, None, 1.0, True),
    "grass":          ("grass_tuft_bleed.png", None, None, None, 1.0, True),
    "ivy":            ("ivy_bleed.png", None, None, None, 1.0, True),
    "trunk":          (None, None, None, (0.19, 0.14, 0.09), 1.0, False),
    "trunk_gray":     (None, None, None, (0.30, 0.28, 0.24), 1.0, False),
    "cloth_red":      (None, None, None, (0.55, 0.10, 0.09), 1.0, False),
    "cloth_white":    (None, None, None, (0.82, 0.80, 0.74), 1.0, False),
    "cloth_yellow":   (None, None, None, (0.78, 0.62, 0.10), 1.0, False),
    "plastic_blue":   (None, None, None, (0.06, 0.20, 0.55), 1.0, False),
    "plastic_dark":   (None, None, None, (0.045, 0.05, 0.055), 1.0, False),
    "tire":           (None, None, None, (0.025, 0.025, 0.028), 1.0, False),
    "rust":           (None, None, None, (0.34, 0.14, 0.06), 1.0, False),
    "leaf_dark":      (None, None, None, (0.10, 0.22, 0.07), 1.0, False),
    "leaf_mid":       (None, None, None, (0.16, 0.34, 0.10), 1.0, False),
    "leaf_light":     (None, None, None, (0.28, 0.46, 0.16), 1.0, False),
    "rock":           (None, None, None, (0.32, 0.30, 0.26), 1.0, False),
    "red_dirt":       (None, None, None, (0.32, 0.13, 0.08), 1.0, False),
    "mountain":       (None, None, None, (0.20, 0.30, 0.17), 1.0, False),
    "mountain_rock":  (None, None, None, (0.38, 0.36, 0.32), 1.0, False),
    "sky":            (None, None, None, (0.40, 0.58, 0.78), 1.0, False),
}

MAT = {}
MAT_SCALE = {}


def _load_img(name, non_color=False):
    p = TEXDIR + "\\" + name
    img = bpy.data.images.get(name)
    if not img:
        img = bpy.data.images.load(p, check_existing=True)
    try:
        img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    except Exception:
        pass
    return img


def build_materials():
    for name, d in MATS_DEF.items():
        diff, norm, rough, col, scale, alpha = d
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        nodes, links = nt.nodes, nt.links
        bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
        if col:
            bsdf.inputs["Base Color"].default_value = (*col, 1)
        bsdf.inputs["Roughness"].default_value = 0.85
        if diff:
            tex = nodes.new("ShaderNodeTexImage")
            tex.image = _load_img(diff)
            tex.location = (-520, 260)
            links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
            if alpha:
                links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        if norm:
            nt_ = nodes.new("ShaderNodeTexImage")
            nt_.image = _load_img(norm, True)
            nt_.location = (-520, -20)
            nm = nodes.new("ShaderNodeNormalMap")
            nm.location = (-240, -20)
            nm.inputs["Strength"].default_value = 0.9
            links.new(nt_.outputs["Color"], nm.inputs["Color"])
            links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
        if rough:
            rt = nodes.new("ShaderNodeTexImage")
            rt.image = _load_img(rough, True)
            rt.location = (-520, -300)
            links.new(rt.outputs["Color"], bsdf.inputs["Roughness"])
        if name in ("glass",):
            bsdf.inputs["Roughness"].default_value = 0.12
            bsdf.inputs["Metallic"].default_value = 0.25
        if name in ("metal_black", "metal_gray", "metal_white", "rust"):
            bsdf.inputs["Metallic"].default_value = 0.65
            bsdf.inputs["Roughness"].default_value = 0.45
        if name == "water":
            bsdf.inputs["Roughness"].default_value = 0.18
            bsdf.inputs["Metallic"].default_value = 0.1
        if alpha:
            try:
                m.blend_method = "CLIP"
            except Exception:
                pass
            try:
                m.surface_render_method = "DITHERED"
                m.use_transparency_overlap = False
            except Exception:
                pass
            m.use_backface_culling = False
            bsdf.inputs["Alpha"].default_value = 1.0
        MAT[name] = m
        MAT_SCALE[name] = scale


# ------------------------------------------------------------------ builder
class Builder:
    def __init__(self):
        self.geo = {}          # mat -> [verts, faces, uvs]
        self.coll = []         # (x0,y0,z0,x1,y1,z1,tag)
        self.smooth_mats = {"water_tank", "blue_tank", "black_tank", "trunk", "trunk_gray",
                            "metal_black", "metal_gray", "metal_white", "rust", "water"}

    def _b(self, mat):
        if mat not in self.geo:
            self.geo[mat] = [[], [], []]
        return self.geo[mat]

    @staticmethod
    def _uv_for(p, n, scale):
        ax = max(range(3), key=lambda i: abs(n[i]))
        if ax == 2:
            u, v = p[0], p[1]
        elif ax == 0:
            u, v = p[1], p[2]
        else:
            u, v = p[0], p[2]
        return (u / scale, v / scale)

    def quad(self, mat, pts, uvs=None, smooth=False):
        g = self._b(mat)
        base = len(g[0])
        g[0].extend(pts)
        g[1].append((base, base + 1, base + 2, base + 3))
        if uvs is None:
            a, b, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
            n = (b - a).cross(c - b)
            if n.length < 1e-9:
                n = Vector((0, 0, 1))
            n.normalize()
            sc = MAT_SCALE.get(mat, 2.0)
            uvs = [self._uv_for(p, n, sc) for p in pts]
        g[2].append(tuple(uvs))

    def tri(self, mat, pts, uvs=None):
        g = self._b(mat)
        base = len(g[0])
        g[0].extend(pts)
        g[1].append((base, base + 1, base + 2))
        if uvs is None:
            a, b, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[2])
            n = (b - a).cross(c - b)
            if n.length < 1e-9:
                n = Vector((0, 0, 1))
            n.normalize()
            sc = MAT_SCALE.get(mat, 2.0)
            uvs = [self._uv_for(p, n, sc) for p in pts]
        g[2].append(tuple(uvs))

    def box(self, mat, x0, y0, z0, x1, y1, z1, coll=True, tag="concrete", faces="all", uvs=None):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4:
            return
        if faces == "all" or "s" in faces:  # -y
            self.quad(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)])
        if faces == "all" or "n" in faces:  # +y
            self.quad(mat, [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)])
        if faces == "all" or "w" in faces:  # -x
            self.quad(mat, [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)])
        if faces == "all" or "e" in faces:  # +x
            self.quad(mat, [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)])
        if faces == "all" or "d" in faces:  # -z
            self.quad(mat, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)][::-1])
        if faces == "all" or "u" in faces:  # +z
            self.quad(mat, [(x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)][::-1])
        if coll:
            self.add_coll(x0, y0, z0, x1, y1, z1, tag)

    def add_coll(self, x0, y0, z0, x1, y1, z1, tag="concrete"):
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        if x1 - x0 < 0.02 or y1 - y0 < 0.02 or z1 - z0 < 0.02:
            return
        self.coll.append((round(x0, 3), round(y0, 3), round(z0, 3),
                          round(x1, 3), round(y1, 3), round(z1, 3), tag))

    def cyl(self, mat, cx, cy, z0, z1, r, seg=12, coll=True, tag="concrete", r_top=None, cap=True):
        r_top = r if r_top is None else r_top
        ang = [2 * math.pi * i / seg for i in range(seg)]
        for i in range(seg):
            a0, a1 = ang[i], ang[(i + 1) % seg]
            p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0), z0)
            p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1), z0)
            p2 = (cx + r_top * math.cos(a1), cy + r_top * math.sin(a1), z1)
            p3 = (cx + r_top * math.cos(a0), cy + r_top * math.sin(a0), z1)
            self.quad(mat, [p0, p1, p2, p3])
        if cap:
            if r_top > 0.001:
                pts = [(cx + r_top * math.cos(a), cy + r_top * math.sin(a), z1) for a in ang]
                for i in range(1, seg - 1):
                    self.tri(mat, [pts[0], pts[i], pts[i + 1]])
            if r > 0.001:
                pts = [(cx + r * math.cos(a), cy + r * math.sin(a), z0) for a in ang]
                for i in range(1, seg - 1):
                    self.tri(mat, [pts[0], pts[i + 1], pts[i]])
        if coll:
            self.add_coll(cx - r, cy - r, z0, cx + r, cy + r, z1, tag)

    def tube(self, mat, pts, r=0.02, seg=3, coll=False):
        """Tubo fino por uma polilinha (fios, vergalhões)."""
        for i in range(len(pts) - 1):
            a, b = Vector(pts[i]), Vector(pts[i + 1])
            d = b - a
            if d.length < 1e-6:
                continue
            d.normalize()
            up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
            u = d.cross(up).normalized()
            v = d.cross(u).normalized()
            ring_a, ring_b = [], []
            for k in range(seg):
                ang = 2 * math.pi * k / seg
                off = u * (r * math.cos(ang)) + v * (r * math.sin(ang))
                ring_a.append(tuple(a + off))
                ring_b.append(tuple(b + off))
            for k in range(seg):
                k2 = (k + 1) % seg
                self.quad(mat, [ring_a[k], ring_a[k2], ring_b[k2], ring_b[k]])
        if coll:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
            self.add_coll(min(xs) - r, min(ys) - r, min(zs) - r,
                          max(xs) + r, max(ys) + r, max(zs) + r, "metal")

    def finish(self):
        objs = []
        for mat, (verts, faces, uvs) in self.geo.items():
            if not verts:
                continue
            mesh = bpy.data.meshes.new("m_" + mat)
            mesh.from_pydata(verts, [], faces)
            mesh.validate(verbose=False)
            mesh.update()
            uvl = mesh.uv_layers.new(name="UVMap")
            for pi, poly in enumerate(mesh.polygons):
                u = uvs[pi]
                for li, loop in enumerate(poly.loop_indices):
                    uvl.data[loop].uv = u[li] if li < len(u) else (0, 0)
                poly.use_smooth = mat in self.smooth_mats
            obj = bpy.data.objects.new("obj_" + mat, mesh)
            obj.data.materials.append(MAT[mat])
            bpy.context.scene.collection.objects.link(obj)
            objs.append(obj)
        return objs


# ------------------------------------------------------------------ fachadas
def wall_x(b, mat, y0, y1, x0, x1, z0, z1, openings, tag="concrete"):
    """Parede que corre em X (espessura em Y). openings = [(x0,x1,z0,z1), ...]."""
    ops = sorted([o for o in openings if o[1] > x0 and o[0] < x1], key=lambda o: o[0])
    cur = x0
    for ox0, ox1, oz0, oz1 in ops:
        ox0, ox1 = max(x0, ox0), min(x1, ox1)
        if ox0 > cur + 1e-3:
            b.box(mat, cur, y0, z0, ox0, y1, z1, tag=tag)
        if oz0 > z0 + 1e-3:
            b.box(mat, ox0, y0, z0, ox1, y1, oz0, tag=tag)
        if oz1 < z1 - 1e-3:
            b.box(mat, ox0, y0, oz1, ox1, y1, z1, tag=tag)
        cur = max(cur, ox1)
    if cur < x1 - 1e-3:
        b.box(mat, cur, y0, z0, x1, y1, z1, tag=tag)


def wall_y(b, mat, x0, x1, y0, y1, z0, z1, openings, tag="concrete"):
    """Parede que corre em Y (espessura em X)."""
    ops = sorted([o for o in openings if o[1] > y0 and o[0] < y1], key=lambda o: o[0])
    cur = y0
    for oy0, oy1, oz0, oz1 in ops:
        oy0, oy1 = max(y0, oy0), min(y1, oy1)
        if oy0 > cur + 1e-3:
            b.box(mat, x0, cur, z0, x1, oy0, z1, tag=tag)
        if oz0 > z0 + 1e-3:
            b.box(mat, x0, oy0, z0, x1, oy1, oz0, tag=tag)
        if oz1 < z1 - 1e-3:
            b.box(mat, x0, oy0, oz1, x1, oy1, z1, tag=tag)
        cur = max(cur, oy1)
    if cur < y1 - 1e-3:
        b.box(mat, x0, cur, z0, x1, y1, z1, tag=tag)


def window_x(b, y_out, sign, xc, w, z0, z1, mat_frame="concrete_light",
             bars=False, glass=True, shutters=False, dark_back=True, sill=True):
    """Janela real numa parede em X. sign=-1 => lado de fora é -Y."""
    yf = y_out
    y_in = y_out - sign * 0.22
    # moldura (4 peças), levemente para fora
    d0 = min(yf, yf + sign * 0.05)
    d1 = max(yf, yf + sign * 0.05)
    b.box(mat_frame, xc - w / 2 - 0.06, d0, z0 - 0.05, xc - w / 2, d1, z1 + 0.05, tag="concrete")
    b.box(mat_frame, xc + w / 2, d0, z0 - 0.05, xc + w / 2 + 0.06, d1, z1 + 0.05, tag="concrete")
    b.box(mat_frame, xc - w / 2, d0, z1, xc + w / 2, d1, z1 + 0.06, tag="concrete")
    b.box(mat_frame, xc - w / 2, d0, z0 - 0.06, xc + w / 2, d1, z0, tag="concrete")
    if sill:
        b.box("concrete_light", xc - w / 2 - 0.1, min(yf, yf + sign * 0.12),
              z0 - 0.08, xc + w / 2 + 0.1, max(yf, yf + sign * 0.12), z0, tag="concrete")
    # vidro recuado
    if glass:
        yg = yf - sign * 0.09
        b.quad("glass", [(xc - w / 2, yg, z0), (xc + w / 2, yg, z0),
                         (xc + w / 2, yg, z1), (xc - w / 2, yg, z1)])
    # grades
    if bars:
        yb = yf + sign * 0.03
        nb = max(2, int(w / 0.16))
        for i in range(nb + 1):
            xb = xc - w / 2 + w * i / nb
            b.box("metal_black", xb - 0.012, min(yb, yb + sign * 0.025), z0,
                  xb + 0.012, max(yb, yb + sign * 0.025), z1, coll=False)
        for zz in (z0 + (z1 - z0) * 0.33, z0 + (z1 - z0) * 0.66):
            b.box("metal_black", xc - w / 2, min(yb, yb + sign * 0.02), zz - 0.012,
                  xc + w / 2, max(yb, yb + sign * 0.02), zz + 0.012, coll=False)
    # venezianas
    if shutters:
        for sx in (-1, 1):
            xa = xc + sx * (w / 2 + 0.02)
            xb = xa + sx * 0.34
            b.box("wood_dark", min(xa, xb), yf + sign * 0.02, z0,
                  max(xa, xb), yf + sign * 0.07, z1, tag="wood")
    # fundo escuro (casa fechada)
    if dark_back:
        b.box("interior", xc - w / 2, y_in, z0, xc + w / 2, y_in + sign * 0.02, z1, coll=False)


def window_y(b, x_out, sign, yc, w, z0, z1, mat_frame="concrete_light",
             bars=False, glass=True, shutters=False, dark_back=True, sill=True):
    """Janela real numa parede em Y. sign=-1 => fora é -X."""
    xf = x_out
    x_in = x_out - sign * 0.22
    d0 = min(xf, xf + sign * 0.05)
    d1 = max(xf, xf + sign * 0.05)
    b.box(mat_frame, d0, yc - w / 2 - 0.06, z0 - 0.05, d1, yc - w / 2, z1 + 0.05, tag="concrete")
    b.box(mat_frame, d0, yc + w / 2, z0 - 0.05, d1, yc + w / 2 + 0.06, z1 + 0.05, tag="concrete")
    b.box(mat_frame, d0, yc - w / 2, z1, d1, yc + w / 2, z1 + 0.06, tag="concrete")
    b.box(mat_frame, d0, yc - w / 2, z0 - 0.06, d1, yc + w / 2, z0, tag="concrete")
    if sill:
        b.box("concrete_light", min(xf, xf + sign * 0.12), yc - w / 2 - 0.1,
              z0 - 0.08, max(xf, xf + sign * 0.12), yc + w / 2 + 0.1, z0, tag="concrete")
    if glass:
        xg = xf - sign * 0.09
        b.quad("glass", [(xg, yc - w / 2, z0), (xg, yc + w / 2, z0),
                         (xg, yc + w / 2, z1), (xg, yc - w / 2, z1)])
    if bars:
        xb = xf + sign * 0.03
        nb = max(2, int(w / 0.16))
        for i in range(nb + 1):
            yb = yc - w / 2 + w * i / nb
            b.box("metal_black", min(xb, xb + sign * 0.025), yb - 0.012, z0,
                  max(xb, xb + sign * 0.025), yb + 0.012, z1, coll=False)
        for zz in (z0 + (z1 - z0) * 0.33, z0 + (z1 - z0) * 0.66):
            b.box("metal_black", min(xb, xb + sign * 0.02), yc - w / 2, zz - 0.012,
                  max(xb, xb + sign * 0.02), yc + w / 2, zz + 0.012, coll=False)
    if shutters:
        for sy in (-1, 1):
            ya = yc + sy * (w / 2 + 0.02)
            yb = ya + sy * 0.34
            b.box("wood_dark", xf + sign * 0.02, min(ya, yb), z0,
                  xf + sign * 0.07, max(ya, yb), z1, tag="wood")
    if dark_back:
        b.box("interior", x_in, yc - w / 2, z0, x_in + sign * 0.02, yc + w / 2, z1, coll=False)


def door_x(b, y_out, sign, xc, w, z0, h, mat="metal_door_green", open_=False, frame="concrete_light"):
    """Porta real numa parede em X."""
    b.box(frame, xc - w / 2 - 0.07, min(y_out, y_out + sign * 0.06), z0,
          xc - w / 2, max(y_out, y_out + sign * 0.06), z0 + h + 0.07, tag="concrete")
    b.box(frame, xc + w / 2, min(y_out, y_out + sign * 0.06), z0,
          xc + w / 2 + 0.07, max(y_out, y_out + sign * 0.06), z0 + h + 0.07, tag="concrete")
    b.box(frame, xc - w / 2, min(y_out, y_out + sign * 0.06), z0 + h,
          xc + w / 2, max(y_out, y_out + sign * 0.06), z0 + h + 0.07, tag="concrete")
    # degrau
    b.box("concrete_light", xc - w / 2 - 0.15, min(y_out, y_out + sign * 0.35), z0 - 0.14,
          xc + w / 2 + 0.15, max(y_out, y_out + sign * 0.35), z0, tag="concrete")
    if not open_:
        b.box(mat, xc - w / 2 + 0.02, y_out + sign * 0.02, z0 + 0.02,
              xc + w / 2 - 0.02, y_out + sign * 0.07, z0 + h - 0.02, tag="wood")
        # maçaneta
        b.box("metal_black", xc + w * 0.32, y_out + sign * 0.07, z0 + 1.0,
              xc + w * 0.38, y_out + sign * 0.11, z0 + 1.06, coll=False)
    else:
        # folha aberta encostada na parede
        b.box(mat, xc + w / 2, y_out + sign * 0.02, z0 + 0.02,
              xc + w / 2 + 0.05, y_out + sign * (w + 0.06), z0 + h - 0.02, tag="wood")


def door_y(b, x_out, sign, yc, w, z0, h, mat="metal_door_green", open_=False, frame="concrete_light"):
    b.box(frame, min(x_out, x_out + sign * 0.06), yc - w / 2 - 0.07, z0,
          max(x_out, x_out + sign * 0.06), yc - w / 2, z0 + h + 0.07, tag="concrete")
    b.box(frame, min(x_out, x_out + sign * 0.06), yc + w / 2, z0,
          max(x_out, x_out + sign * 0.06), yc + w / 2 + 0.07, z0 + h + 0.07, tag="concrete")
    b.box(frame, min(x_out, x_out + sign * 0.06), yc - w / 2, z0 + h,
          max(x_out, x_out + sign * 0.06), yc + w / 2, z0 + h + 0.07, tag="concrete")
    b.box("concrete_light", min(x_out, x_out + sign * 0.35), yc - w / 2 - 0.15, z0 - 0.14,
          max(x_out, x_out + sign * 0.35), yc + w / 2 + 0.15, z0, tag="concrete")
    if not open_:
        b.box(mat, x_out + sign * 0.02, yc - w / 2 + 0.02, z0 + 0.02,
              x_out + sign * 0.07, yc + w / 2 - 0.02, z0 + h - 0.02, tag="wood")
        b.box("metal_black", x_out + sign * 0.07, yc + w * 0.32, z0 + 1.0,
              x_out + sign * 0.11, yc + w * 0.38, z0 + 1.06, coll=False)
    else:
        b.box(mat, x_out + sign * 0.02, yc + w / 2, z0 + 0.02,
              x_out + sign * (w + 0.06), yc + w / 2 + 0.05, z0 + h - 0.02, tag="wood")


# ------------------------------------------------------------------ casa
FH = 2.75
WALL_T = 0.22


def _front_geom(front, x0, y0, x1, y1):
    if front == "south":
        return "x", y0, -1, x0, x1, y0, y1
    if front == "north":
        return "x", y1, 1, x0, x1, y0, y1
    if front == "west":
        return "y", x0, -1, y0, y1, x0, x1
    return "y", x1, 1, y0, y1, x0, x1


def _add_win(b, axis, out, sign, uc, w, z0, z1, bars=True, glass=True, shutters=False, dark=True):
    if axis == "x":
        window_x(b, out, sign, uc, w, z0, z1, bars=bars, glass=glass, shutters=shutters, dark_back=dark)
    else:
        window_y(b, out, sign, uc, w, z0, z1, bars=bars, glass=glass, shutters=shutters, dark_back=dark)


def _add_door(b, axis, out, sign, uc, w, z0, h, mat, open_=False):
    if axis == "x":
        door_x(b, out, sign, uc, w, z0, h, mat=mat, open_=open_)
    else:
        door_y(b, out, sign, uc, w, z0, h, mat=mat, open_=open_)


def house(b, x0, y0, x1, y1, base, floors=2, wall_mats=("brick_red", "brick_red"),
          front="south", door_u=None, door_mat="metal_door_green", shop=False,
          balcony=False, tank=True, ac=False, awning=None, sign_mat=None,
          enterable=False, ext_stair=False, roof="flat", rebar=False, dish=False,
          bars=True, side_windows=True, door_open=False, roof_tank_color="blue_tank"):
    """Casa sólida com vãos reais. base = topo do terreno."""
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    t = WALL_T
    top = base + floors * FH + 0.14
    axis, out, sign, u0, u1, _, _ = _front_geom(front, x0, y0, x1, y1)
    uw = u1 - u0

    # fundação + laje térrea
    b.box("concrete_dark", x0, y0, base - 1.4, x1, y1, base, tag="concrete")
    for i in range(floors):
        z = base + i * FH
        b.box("concrete", x0, y0, z, x1, y1, z + 0.14, tag="floor")

    # paredes por andar
    for i in range(floors):
        z0 = base + i * FH + 0.14
        z1 = base + (i + 1) * FH
        mat = wall_mats[min(i, len(wall_mats) - 1)]
        # vãos da frente
        ops_f = []
        door_here = (i == 0)
        door_c = door_u if door_u is not None else (u0 + u1) / 2
        if door_here:
            dw = 2.7 if shop else 1.05
            dh = 2.45 if shop else 2.12
            ops_f.append((door_c - dw / 2, door_c + dw / 2, z0, z0 + dh))
        if balcony and i == 1:
            bw = 0.95
            ops_f.append((door_c - bw / 2, door_c + bw / 2, z0, z0 + 2.1))
        # janelas da frente (andares de cima; térreo se não for loja)
        if i > 0 or not shop:
            n = max(1, int((uw - 0.6) / 2.3))
            for k in range(n):
                uc = u0 + uw * (k + 1) / (n + 1)
                if door_here and abs(uc - door_c) < 1.6:
                    continue
                if balcony and i == 1:
                    continue
                ww = 1.0 if uw > 3.4 else 0.85
                ops_f.append((uc - ww / 2, uc + ww / 2, z0 + 1.02, z0 + 2.12))
        # vãos laterais/fundos
        ops_s = []
        ops_n = []
        ops_w = []
        ops_e = []
        if side_windows:
            if y1 - y0 > 3.2:
                for j, (zz0, zz1) in enumerate([(base + 1.02, base + 2.12)] if floors == 1 else
                                               [(base + 1.02, base + 2.12), (base + FH + 1.02, base + FH + 2.12)]):
                    if zz1 > base + floors * FH:
                        continue
                    if front != "south":
                        ops_s.append((y0 + (y1 - y0) * 0.5 - 0.5, y0 + (y1 - y0) * 0.5 + 0.5, zz0, zz1))
                    if front != "north":
                        ops_n.append((y0 + (y1 - y0) * 0.5 - 0.5, y0 + (y1 - y0) * 0.5 + 0.5, zz0, zz1))
            if x1 - x0 > 3.2:
                for j, (zz0, zz1) in enumerate([(base + 1.02, base + 2.12)] if floors == 1 else
                                               [(base + 1.02, base + 2.12), (base + FH + 1.02, base + FH + 2.12)]):
                    if zz1 > base + floors * FH:
                        continue
                    if front != "west":
                        ops_w.append((x0 + (x1 - x0) * 0.5 - 0.5, x0 + (x1 - x0) * 0.5 + 0.5, zz0, zz1))
                    if front != "east":
                        ops_e.append((x0 + (x1 - x0) * 0.5 - 0.5, x0 + (x1 - x0) * 0.5 + 0.5, zz0, zz1))

        # paredes
        if front == "south":
            wall_x(b, mat, y0, y0 + t, x0, x1, z0, z1, ops_f)
            wall_x(b, mat, y1 - t, y1, x0, x1, z0, z1, ops_n)
            wall_y(b, mat, x0, x0 + t, y0 + t, y1 - t, z0, z1, ops_w)
            wall_y(b, mat, x1 - t, x1, y0 + t, y1 - t, z0, z1, ops_e)
        elif front == "north":
            wall_x(b, mat, y1 - t, y1, x0, x1, z0, z1, ops_f)
            wall_x(b, mat, y0, y0 + t, x0, x1, z0, z1, ops_s)
            wall_y(b, mat, x0, x0 + t, y0 + t, y1 - t, z0, z1, ops_w)
            wall_y(b, mat, x1 - t, x1, y0 + t, y1 - t, z0, z1, ops_e)
        elif front == "west":
            wall_y(b, mat, x0, x0 + t, y0, y1, z0, z1, ops_f)
            wall_y(b, mat, x1 - t, x1, y0, y1, z0, z1, ops_e)
            wall_x(b, mat, y0, y0 + t, x0 + t, x1 - t, z0, z1, ops_s)
            wall_x(b, mat, y1 - t, y1, x0 + t, x1 - t, z0, z1, ops_n)
        else:
            wall_y(b, mat, x1 - t, x1, y0, y1, z0, z1, ops_f)
            wall_y(b, mat, x0, x0 + t, y0, y1, z0, z1, ops_w)
            wall_x(b, mat, y0, y0 + t, x0 + t, x1 - t, z0, z1, ops_s)
            wall_x(b, mat, y1 - t, y1, x0 + t, x1 - t, z0, z1, ops_n)

        # detalhes dos vãos da frente
        if i == 0:
            _add_door(b, axis, out, sign, door_c, 2.7 if shop else 1.05, z0,
                      2.45 if shop else 2.12, door_mat, open_=door_open or enterable)
            if shop:
                # balcão interno + prateleira
                if enterable:
                    b.box("wood_dark", x0 + 0.7, y0 + 1.4, z0, x1 - 0.7, y0 + 2.0, z0 + 1.05, tag="wood")
        # janelas
        for (ox0, ox1, oz0, oz1) in ops_f:
            if i == 0 and abs((ox0 + ox1) / 2 - door_c) < 0.7:
                continue
            if balcony and i == 1 and abs((ox0 + ox1) / 2 - door_c) < 1.5:
                continue
            uc = (ox0 + ox1) / 2
            _add_win(b, axis, out, sign, uc, ox1 - ox0, oz0, oz1, bars=bars,
                     glass=True, shutters=(i > 0 and int(uc * 7) % 5 == 0), dark=not enterable)
        for ops, ax, oo, ss in ((ops_s, "x", y0, -1), (ops_n, "x", y1, 1),
                                (ops_w, "y", x0, -1), (ops_e, "y", x1, 1)):
            for (oa, ob, oz0, oz1) in ops:
                _add_win(b, ax, oo, ss, (oa + ob) / 2, ob - oa, oz0, oz1,
                         bars=True, glass=True, shutters=False, dark=not enterable)

        # sacada
        if balcony and i == 1:
            bw = 2.3
            if axis == "x":
                yb0 = out + sign * 0.0
                yb1 = out + sign * 0.95
                b.box("concrete_light", door_c - bw / 2, min(yb0, yb1), z0 - 0.14,
                      door_c + bw / 2, max(yb0, yb1), z0, tag="concrete")
                railing(b, door_c - bw / 2, min(yb0, yb1) + (0.05 if sign < 0 else 0),
                        door_c + bw / 2, max(yb0, yb1) - (0.05 if sign > 0 else 0), z0, 1.0)
                # porta da sacada
                _add_door(b, axis, out, sign, door_c, 0.95, z0, 2.05, "metal_door_blue", open_=True)
            else:
                xb0 = out
                xb1 = out + sign * 0.95
                b.box("concrete_light", min(xb0, xb1), door_c - bw / 2, z0 - 0.14,
                      max(xb0, xb1), door_c + bw / 2, z0, tag="concrete")
                railing(b, min(xb0, xb1) + (0.05 if sign < 0 else 0), door_c - bw / 2,
                        max(xb0, xb1) - (0.05 if sign > 0 else 0), door_c + bw / 2, z0, 1.0)
                _add_door(b, axis, out, sign, door_c, 0.95, z0, 2.05, "metal_door_blue", open_=True)

    # telhado
    if roof == "gable":
        roof_gable(b, x0, y0, x1, y1, top, mat="roof_tile")
    elif roof == "shed":
        roof_shed(b, x0, y0, x1, y1, top, mat="roof_rust")
    else:
        roof_flat(b, x0, y0, x1, y1, top, mat="concrete", tank=tank, tank_color=roof_tank_color,
                  rebar=rebar, dish=dish)

    # escada externa até a porta do 1º andar
    if ext_stair:
        if front == "south":
            ext_stairs(b, x0 + 0.3, y0, -1, base, door_c, 1.0, floors=1)
        elif front == "north":
            ext_stairs(b, x0 + 0.3, y1, 1, base, door_c, 1.0, floors=1)
        elif front == "west":
            ext_stairs_y(b, y0 + 0.3, x0, -1, base, door_c, 1.0, floors=1)
        else:
            ext_stairs_y(b, y0 + 0.3, x1, 1, base, door_c, 1.0, floors=1)

    # toldo/placa
    if awning:
        awning_fn(b, axis, out, sign, u0 + 0.3, u1 - 0.3, base + 2.55, awning)
    if sign_mat:
        sign_plane(b, sign_mat, axis, out, sign, u0 + 0.4, u1 - 0.4, base + 2.62, base + 3.15)

    # ar-condicionado
    if ac:
        if axis == "x":
            ac_unit(b, "x", out, sign, u0 + uw * 0.75, base + FH + 1.55)
        else:
            ac_unit(b, "y", out, sign, u0 + uw * 0.75, base + FH + 1.55)


# ------------------------------------------------------------------ telhados
def roof_flat(b, x0, y0, x1, y1, z, mat="concrete", tank=True, tank_color="blue_tank",
              rebar=False, dish=False):
    b.box(mat, x0 - 0.1, y0 - 0.1, z, x1 + 0.1, y1 + 0.1, z + 0.14, tag="floor")
    zz = z + 0.14
    # platibanda
    for (a0, b0, a1, b1) in ((x0 - 0.1, y0 - 0.1, x1 + 0.1, y0 + 0.05),
                             (x0 - 0.1, y1 - 0.05, x1 + 0.1, y1 + 0.1),
                             (x0 - 0.1, y0 + 0.05, x0 + 0.05, y1 - 0.05),
                             (x1 - 0.05, y0 + 0.05, x1 + 0.1, y1 - 0.05)):
        b.box(mat, a0, b0, zz, a1, b1, zz + 0.72, tag="concrete")
        b.box("concrete_light", a0 - 0.02, b0 - 0.02, zz + 0.72, a1 + 0.02, b1 + 0.02, zz + 0.82, coll=False)
    if tank:
        tx = x0 + 0.95
        ty = y0 + 0.95
        water_tank(b, tx, ty, zz, color=tank_color)
    if rebar:
        for i in range(4):
            xx = x0 + 0.3 + i * 0.35
            b.tube("rust", [(xx, y1 - 0.12, zz), (xx, y1 - 0.12, zz + 0.75)], r=0.018)
        for i in range(3):
            yy = y0 + 0.4 + i * 0.35
            b.tube("rust", [(x1 - 0.12, yy, zz), (x1 - 0.12, yy, zz + 0.7)], r=0.018)
    if dish:
        dish_fn(b, x1 - 0.7, y1 - 0.7, zz + 0.1)


def roof_gable(b, x0, y0, x1, y1, z, mat="roof_tile", rise=1.35, over=0.35):
    zz = z + 0.14
    ridge_y = (y0 + y1) / 2
    # águas
    b.quad(mat, [(x0 - over, y0 - over, zz), (x0 - over, ridge_y, zz + rise),
                 (x1 + over, ridge_y, zz + rise), (x1 + over, y0 - over, zz)])
    b.quad(mat, [(x1 + over, y1 + over, zz), (x1 + over, ridge_y, zz + rise),
                 (x0 - over, ridge_y, zz + rise), (x0 - over, y1 + over, zz)])
    # oitões
    b.tri(mat, [(x0, y0, zz), (x0, ridge_y, zz + rise), (x0, y1, zz)])
    b.tri(mat, [(x1, y1, zz), (x1, ridge_y, zz + rise), (x1, y0, zz)])
    # volume sólido (colisão) até a cumeeira
    b.box("concrete_dark", x0, y0, zz, x1, y1, zz + rise * 0.55, tag="concrete")
    b.box(mat, x0 - over, ridge_y - 0.06, zz + rise - 0.06, x1 + over, ridge_y + 0.06, zz + rise + 0.06, coll=False)


def roof_shed(b, x0, y0, x1, y1, z, mat="roof_rust", drop=0.85):
    zz = z + 0.14
    b.quad(mat, [(x0 - 0.25, y0 - 0.25, zz + drop), (x1 + 0.25, y0 - 0.25, zz + drop),
                 (x1 + 0.25, y1 + 0.25, zz), (x0 - 0.25, y1 + 0.25, zz)])
    b.tri("concrete_light", [(x0, y0, zz), (x0, y0, zz + drop), (x0, y1, zz)])
    b.tri("concrete_light", [(x1, y1, zz), (x1, y0, zz + drop), (x1, y0, zz)])
    b.box("concrete_dark", x0, y0, zz, x1, y1, zz + 0.35, tag="concrete")
    # apoios
    for xx in (x0 + 0.2, x1 - 0.2):
        b.box("metal_black", xx - 0.03, y0 - 0.2, zz, xx + 0.03, y0 - 0.14, zz + drop, coll=False)


def water_tank(b, cx, cy, z, color="blue_tank", r=0.62, h=1.35):
    # base
    for dx in (-0.4, 0.4):
        for dy in (-0.4, 0.4):
            b.box("concrete_dark", cx + dx - 0.06, cy + dy - 0.06, z, cx + dx + 0.06, cy + dy + 0.06, z + 0.35, coll=False)
    b.box("concrete_light", cx - 0.55, cy - 0.55, z + 0.35, cx + 0.55, cy + 0.55, z + 0.43, tag="concrete")
    b.cyl(color, cx, cy, z + 0.43, z + 0.43 + h, r, seg=14, tag="metal")
    b.cyl("metal_gray", cx, cy, z + 0.43 + h, z + 0.43 + h + 0.08, r * 0.55, seg=12, coll=False)
    b.tube("metal_gray", [(cx + r * 0.7, cy, z + 0.43 + h * 0.3),
                          (cx + r * 0.7, cy, z + 0.1)], r=0.025)


def dish_fn(b, x, y, z):
    b.cyl("metal_gray", x, y, z, z + 0.06, 0.42, seg=12, coll=False)
    b.box("metal_gray", x - 0.03, y - 0.03, z + 0.06, x + 0.03, y + 0.03, z + 0.55, coll=False)


def ac_unit(b, axis, out, sign, uc, z):
    if axis == "x":
        y0 = min(out, out + sign * 0.42); y1 = max(out, out + sign * 0.42)
        b.box("metal_white", uc - 0.42, y0, z, uc + 0.42, y1, z + 0.55, tag="metal")
        yy = out + sign * 0.43
        b.box("metal_gray", uc - 0.30, min(yy, yy + sign * 0.01), z + 0.1,
              uc + 0.30, max(yy, yy + sign * 0.01), z + 0.45, coll=False)
        for i in range(3):
            b.box("metal_black", uc - 0.3, min(yy, yy + sign * 0.015), z + 0.15 + i * 0.1,
                  uc + 0.3, max(yy, yy + sign * 0.015), z + 0.17 + i * 0.1, coll=False)
    else:
        x0 = min(out, out + sign * 0.42); x1 = max(out, out + sign * 0.42)
        b.box("metal_white", x0, uc - 0.42, z, x1, uc + 0.42, z + 0.55, tag="metal")
        xx = out + sign * 0.43
        b.box("metal_gray", min(xx, xx + sign * 0.01), uc - 0.30, z + 0.1,
              max(xx, xx + sign * 0.01), uc + 0.30, z + 0.45, coll=False)
        for i in range(3):
            b.box("metal_black", min(xx, xx + sign * 0.015), uc - 0.3, z + 0.15 + i * 0.1,
                  max(xx, xx + sign * 0.015), uc + 0.3, z + 0.17 + i * 0.1, coll=False)


def awning_fn(b, axis, out, sign, u0, u1, z, mat="tarp_blue", depth=1.15):
    if axis == "x":
        y1 = out + sign * depth
        b.quad(mat, [(u0, out, z), (u1, out, z), (u1, y1, z - 0.22), (u0, y1, z - 0.22)])
        b.quad(mat, [(u0, y1, z - 0.22), (u1, y1, z - 0.22), (u1, out, z), (u0, out, z)])
        for u in (u0 + 0.15, u1 - 0.15):
            b.box("metal_black", u - 0.025, y1 - 0.025, z - 0.9, u + 0.025, y1 + 0.025, z - 0.2, tag="metal")
    else:
        x1 = out + sign * depth
        b.quad(mat, [(out, u0, z), (out, u1, z), (x1, u1, z - 0.22), (x1, u0, z - 0.22)])
        b.quad(mat, [(x1, u0, z - 0.22), (x1, u1, z - 0.22), (out, u1, z), (out, u0, z)])
        for u in (u0 + 0.15, u1 - 0.15):
            b.box("metal_black", x1 - 0.025, u - 0.025, z - 0.9, x1 + 0.025, u + 0.025, z - 0.2, tag="metal")


def sign_plane(b, mat, axis, out, sign, u0, u1, z0, z1):
    if axis == "x":
        y = out + sign * 0.04
        pts = [(u0, y, z0), (u1, y, z0), (u1, y, z1), (u0, y, z1)]
        if sign > 0:
            pts = pts[::-1]
    else:
        x = out + sign * 0.04
        pts = [(x, u0, z0), (x, u1, z0), (x, u1, z1), (x, u0, z1)]
        if sign > 0:
            pts = pts[::-1]
    b.quad(mat, pts, uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def railing(b, x0, y0, x1, y1, z, h=1.0):
    # assume linha em X ou Y
    if abs(x1 - x0) >= abs(y1 - y0):
        b.box("metal_black", x0, (y0 + y1) / 2 - 0.03, z, x1, (y0 + y1) / 2 + 0.03, z + 0.06, coll=False)
        n = max(2, int(abs(x1 - x0) / 0.14))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            b.box("metal_black", x - 0.012, (y0 + y1) / 2 - 0.012, z, x + 0.012, (y0 + y1) / 2 + 0.012, z + h, coll=False)
        b.add_coll(min(x0, x1), (y0 + y1) / 2 - 0.04, z, max(x0, x1), (y0 + y1) / 2 + 0.04, z + h, "metal")
    else:
        b.box("metal_black", (x0 + x1) / 2 - 0.03, y0, z, (x0 + x1) / 2 + 0.03, y1, z + 0.06, coll=False)
        n = max(2, int(abs(y1 - y0) / 0.14))
        for i in range(n + 1):
            y = y0 + (y1 - y0) * i / n
            b.box("metal_black", (x0 + x1) / 2 - 0.012, y - 0.012, z, (x0 + x1) / 2 + 0.012, y + 0.012, z + h, coll=False)
        b.add_coll((x0 + x1) / 2 - 0.04, min(y0, y1), z, (x0 + x1) / 2 + 0.04, max(y0, y1), z + h, "metal")


def ext_stairs(b, x_start, y_out, sign, z_base, door_c, width, floors=1, rise=0.18, run=0.28):
    n = int(floors * FH / rise)
    for i in range(n):
        z = z_base + (i + 1) * rise
        y0 = y_out + sign * (i * run)
        y1 = y_out + sign * ((i + 1) * run)
        b.box("concrete_light", x_start, min(y0, y1), z_base, x_start + width, max(y0, y1), z, tag="concrete")
    # corrimão
    ztop = z_base + n * rise
    b.box("metal_black", x_start + width - 0.04, min(y_out, y_out + sign * n * run), ztop,
          x_start + width, max(y_out, y_out + sign * n * run), ztop + 0.95, coll=False)
    b.add_coll(x_start + width - 0.05, min(y_out, y_out + sign * n * run), ztop,
               x_start + width, max(y_out, y_out + sign * n * run), ztop + 1.0, "metal")


def ext_stairs_y(b, y_start, x_out, sign, z_base, door_c, width, floors=1, rise=0.18, run=0.28):
    n = int(floors * FH / rise)
    for i in range(n):
        z = z_base + (i + 1) * rise
        x0 = x_out + sign * (i * run)
        x1 = x_out + sign * ((i + 1) * run)
        b.box("concrete_light", min(x0, x1), y_start, z_base, max(x0, x1), y_start + width, z, tag="concrete")
    ztop = z_base + n * rise
    b.box("metal_black", min(x_out, x_out + sign * n * run), y_start + width - 0.04, ztop,
          max(x_out, x_out + sign * n * run), y_start + width, ztop + 0.95, coll=False)
    b.add_coll(min(x_out, x_out + sign * n * run), y_start + width - 0.05, ztop,
               max(x_out, x_out + sign * n * run), y_start + width, ztop + 1.0, "metal")


# ------------------------------------------------------------------ rua/terraço
def slab_street(b, x0, y0, x1, y1, z, mat="asphalt", thickness=0.35, curb=False):
    b.box("concrete_dark", x0, y0, z - thickness, x1, y1, z - 0.05, tag="concrete")
    b.box(mat, x0, y0, z - 0.05, x1, y1, z, tag="floor")
    if curb:
        b.box("concrete_light", x0, y0, z, x1, y0 + 0.18, z + 0.13, tag="concrete")
        b.box("concrete_light", x0, y1 - 0.18, z, x1, y1, z + 0.13, tag="concrete")


def sidewalk(b, x0, y0, x1, y1, z, mat="sidewalk"):
    b.box("concrete_dark", x0, y0, z - 0.25, x1, y1, z - 0.04, tag="concrete")
    b.box(mat, x0, y0, z - 0.04, x1, y1, z + 0.1, tag="floor")


def terrace(b, x0, y0, x1, y1, z_top, depth=2.5, top_mat="dirt", face_mat="concrete_dark"):
    b.box(face_mat, x0, y0, z_top - depth, x1, y1, z_top - 0.06, tag="concrete")
    b.box(top_mat, x0, y0, z_top - 0.06, x1, y1, z_top, tag="floor")
    b.box("concrete_light", x0 - 0.04, y0 - 0.04, z_top - 0.02, x1 + 0.04, y0 + 0.06, z_top + 0.1, coll=False)


def stairs_y(b, x0, x1, y_start, y_end, z0, z1, mat="concrete_light", rail=True):
    n = max(1, int(round((z1 - z0) / 0.17)))
    dy = (y_end - y_start) / n
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 1) / n
        ya = y_start + dy * i
        yb = y_start + dy * (i + 1)
        b.box(mat, x0, min(ya, yb), z0 - 0.4, x1, max(ya, yb), z, tag="concrete")
    if rail:
        for xx in (x0 + 0.06, x1 - 0.06):
            b.add_coll(xx - 0.04, min(y_start, y_end), z1, xx + 0.04, max(y_start, y_end), z1 + 1.0, "metal")
            for i in range(0, n + 1, 3):
                yy = y_start + dy * i
                zz = z0 + (z1 - z0) * i / n
                b.box("metal_black", xx - 0.018, yy - 0.018, zz, xx + 0.018, yy + 0.018, zz + 1.0, coll=False)
            b.box("metal_black", xx - 0.02, min(y_start, y_end), z1 + 0.95, xx + 0.02, max(y_start, y_end), z1 + 1.0, coll=False)


def stairs_x(b, y0, y1, x_start, x_end, z0, z1, mat="concrete_light", rail=True):
    n = max(1, int(round((z1 - z0) / 0.17)))
    dx = (x_end - x_start) / n
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 1) / n
        xa = x_start + dx * i
        xb = x_start + dx * (i + 1)
        b.box(mat, min(xa, xb), y0, z0 - 0.4, max(xa, xb), y1, z, tag="concrete")
    if rail:
        for yy in (y0 + 0.06, y1 - 0.06):
            b.add_coll(min(x_start, x_end), yy - 0.04, z1, max(x_start, x_end), yy + 0.04, z1 + 1.0, "metal")
            b.box("metal_black", min(x_start, x_end), yy - 0.02, z1 + 0.95,
                  max(x_start, x_end), yy + 0.02, z1 + 1.0, coll=False)


def pole(b, x, y, z, h=9.0, arm=True):
    b.cyl("concrete_dark", x, y, z, z + h, 0.17, seg=8, r_top=0.12)
    if arm:
        b.box("wood_dark", x - 0.9, y - 0.05, z + h - 0.55, x + 0.9, y + 0.05, z + h - 0.45, coll=False)
        for dx in (-0.75, 0, 0.75):
            b.cyl("metal_white", x + dx, y, z + h - 0.45, z + h - 0.35, 0.06, seg=6, coll=False)
    b.box("metal_gray", x - 0.05, y - 0.05, z + 4.2, x + 0.05, y + 0.05, z + 4.5, coll=False)


def wire(b, p0, p1, sag=0.7, r=0.016, n=10):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = p0[0] + (p1[0] - p0[0]) * t
        y = p0[1] + (p1[1] - p0[1]) * t
        z = p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)
        pts.append((x, y, z))
    b.tube("metal_black", pts, r=r, seg=3)


# ------------------------------------------------------------------ vegetação
def palm(b, x, y, z, h=9.0, seed=0):
    rnd = random.Random(seed)
    n = 6
    lean_x = rnd.uniform(-0.12, 0.12)
    lean_y = rnd.uniform(-0.12, 0.12)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        x0 = x + lean_x * h * t0; x1 = x + lean_x * h * t1
        y0 = y + lean_y * h * t0; y1 = y + lean_y * h * t1
        r0 = 0.20 - 0.08 * t0; r1 = 0.20 - 0.08 * t1
        b.cyl("trunk_gray", x0, y0, z + h * t0, z + h * t1 + 0.01, r0, seg=8, r_top=r1, coll=(i == 0))
    cx, cy = x + lean_x * h, y + lean_y * h
    nf = 9
    for i in range(nf):
        ang = 2 * math.pi * i / nf + rnd.uniform(-0.12, 0.12)
        droop = rnd.uniform(0.55, 1.25)
        L = rnd.uniform(2.8, 4.2)
        # folha em 4 segmentos, com ponta caída
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        pts = []
        for k in range(5):
            t = k / 4
            rr = L * t
            zz = z + h + 0.15 - droop * t * t
            w = 0.42 * (1 - 0.25 * t)
            pts.append(((cx + dx * rr - px * w, cy + dy * rr - py * w, zz),
                        (cx + dx * rr + px * w, cy + dy * rr + py * w, zz)))
        for k in range(4):
            a0, a1 = pts[k]; b0, b1 = pts[k + 1]
            b.quad("palm_leaf", [a0, a1, b1, b0],
                   uvs=[(0, k / 4), (1, k / 4), (1, (k + 1) / 4), (0, (k + 1) / 4)])
    # folhas secas
    for i in range(3):
        ang = 2 * math.pi * (i + 0.3) / 3
        dx, dy = math.cos(ang), math.sin(ang)
        b.quad("trunk", [(cx, cy, z + h), (cx + dx * 2.2, cy + dy * 2.2, z + h - 1.2),
                         (cx + dx * 2.4, cy + dy * 2.4, z + h - 1.3), (cx, cy, z + h + 0.05)])


def tree(b, x, y, z, h=5.5, spread=3.4, seed=0, simple=False):
    rnd = random.Random(seed)
    b.cyl("trunk", x, y, z, z + h * 0.62, 0.22, seg=7, r_top=0.13)
    n = 5 if not simple else 3
    for i in range(n):
        ang = 2 * math.pi * i / n + rnd.uniform(-0.3, 0.3)
        tilt = rnd.uniform(0.35, 0.75)
        s = spread * rnd.uniform(0.75, 1.05)
        dx, dy = math.cos(ang), math.sin(ang)
        cz = z + h * 0.75 + rnd.uniform(-0.4, 0.4)
        # plano vertical virado para fora, levemente inclinado
        px, py = -dy, dx
        a = (x + dx * s * 0.15 - px * s * 0.55, y + dy * s * 0.15 - py * s * 0.55, cz - s * 0.55)
        bb = (x + dx * s * 0.15 + px * s * 0.55, y + dy * s * 0.15 + py * s * 0.55, cz - s * 0.55)
        c = (x + dx * s * 0.15 + px * s * 0.55 + dx * s * 0.2, y + dy * s * 0.15 + py * s * 0.55 + dy * s * 0.2, cz + s * 0.55)
        d = (x + dx * s * 0.15 - px * s * 0.55 + dx * s * 0.2, y + dy * s * 0.15 - py * s * 0.55 + dy * s * 0.2, cz + s * 0.55)
        b.quad("foliage", [a, bb, c, d], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])
    # copa central
    for i in range(2):
        ang = rnd.uniform(0, math.pi)
        dx, dy = math.cos(ang), math.sin(ang)
        s = spread * 0.9
        a = (x - dx * s, y - dy * s, z + h * 0.7)
        bb = (x + dx * s, y + dy * s, z + h * 0.7)
        c = (x + dx * s, y + dy * s, z + h * 0.7 + s * 1.1)
        d = (x - dx * s, y - dy * s, z + h * 0.7 + s * 1.1)
        b.quad("foliage", [a, bb, c, d], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def banana(b, x, y, z, h=2.2, seed=0):
    rnd = random.Random(seed)
    b.cyl("trunk", x, y, z, z + h * 0.5, 0.12, seg=6)
    for i in range(7):
        ang = 2 * math.pi * i / 7 + rnd.uniform(-0.2, 0.2)
        L = rnd.uniform(1.4, 2.2)
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        cz = z + h * 0.5
        a = (x - px * 0.18, y - py * 0.18, cz)
        bb = (x + px * 0.18, y + py * 0.18, cz)
        c = (x + dx * L + px * 0.32, y + dy * L + py * 0.32, cz + L * 0.45)
        d = (x + dx * L - px * 0.32, y + dy * L - py * 0.32, cz + L * 0.45)
        b.quad("banana_leaf", [a, bb, c, d], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def bush(b, x, y, z, s=1.0, seed=0):
    rnd = random.Random(seed)
    for i in range(3):
        ang = 2 * math.pi * i / 3 + rnd.uniform(-0.3, 0.3)
        dx, dy = math.cos(ang), math.sin(ang)
        px, py = -dy, dx
        a = (x - px * s * 0.6, y - py * s * 0.6, z)
        bb = (x + px * s * 0.6, y + py * s * 0.6, z)
        c = (x + px * s * 0.6 + dx * 0.15, y + py * s * 0.6 + dy * 0.15, z + s)
        d = (x - px * s * 0.6 + dx * 0.15, y - py * s * 0.6 + dy * 0.15, z + s)
        b.quad("foliage", [a, bb, c, d], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


def grass_tuft(b, x, y, z, s=0.6, seed=0):
    rnd = random.Random(seed)
    for i in range(2):
        ang = rnd.uniform(0, math.pi)
        dx, dy = math.cos(ang) * s * 0.5, math.sin(ang) * s * 0.5
        a = (x - dx, y - dy, z)
        bb = (x + dx, y + dy, z)
        c = (x + dx, y + dy, z + s)
        d = (x - dx, y - dy, z + s)
        b.quad("grass", [a, bb, c, d], uvs=[(0, 0), (1, 0), (1, 1), (0, 1)])


# ------------------------------------------------------------------ fundo
def bg_house(b, x0, y0, x1, y1, base, floors=2, mat="plaster_white", roof_mat="roof_gray",
             tank=True, tank_color="blue_tank", seed=0):
    rnd = random.Random(seed)
    top = base + floors * FH + 0.14
    b.box(mat, x0, y0, base - 1.0, x1, y1, top, tag="concrete")
    b.box(roof_mat, x0 - 0.08, y0 - 0.08, top, x1 + 0.08, y1 + 0.08, top + 0.12, tag="floor")
    # platibanda
    for (a0, b0, a1, b1) in ((x0 - 0.08, y0 - 0.08, x1 + 0.08, y0 + 0.02),
                             (x0 - 0.08, y1 - 0.02, x1 + 0.08, y1 + 0.08),
                             (x0 - 0.08, y0 + 0.02, x0 + 0.02, y1 - 0.02),
                             (x1 - 0.02, y0 + 0.02, x1 + 0.08, y1 - 0.02)):
        b.box(mat, a0, b0, top + 0.12, a1, b1, top + 0.65, coll=False)
    # janelas escuras reais (caixas embutidas)
    for i in range(floors):
        z = base + i * FH + 1.0
        for side in range(4):
            if side == 0:
                yy = y0 - 0.02
                for k in range(max(1, int((x1 - x0) / 2.5))):
                    xx = x0 + (x1 - x0) * (k + 1) / (max(1, int((x1 - x0) / 2.5)) + 1)
                    b.box("interior", xx - 0.4, yy - 0.04, z, xx + 0.4, yy + 0.02, z + 1.05, coll=False)
            elif side == 2:
                xx = x0 - 0.02
                for k in range(max(1, int((y1 - y0) / 2.5))):
                    yy = y0 + (y1 - y0) * (k + 1) / (max(1, int((y1 - y0) / 2.5)) + 1)
                    b.box("interior", xx - 0.04, yy - 0.4, z, xx + 0.02, yy + 0.4, z + 1.05, coll=False)
    if tank:
        tx = x0 + 0.7
        ty = y0 + 0.7
        water_tank(b, tx, ty, top + 0.12, color=tank_color, r=0.5, h=1.1)
    if rnd.random() < 0.35:
        # caixa d'água extra / toldo
        b.box("roof_rust", x0 + 0.3, y0 + 0.3, top + 0.12, x1 - 0.3, y1 - 0.3, top + 0.2, coll=False)
