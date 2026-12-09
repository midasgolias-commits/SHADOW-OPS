"""Núcleo do gerador do mapa FAVELA no Blender.

Tudo é construído em coordenadas do Blender (X leste, Y norte, Z cima) e
exportado para o jogo em (X leste, Y cima, Z sul). As caixas de colisão são
registradas em coordenadas do jogo no JSON final.

Uso típico (dentro do Blender):
    import core
    core.reset()
    core.platform(...)
    ...
    core.export_all(...)
"""
import bpy
import bmesh
import math
import os
import json
import random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEXDIR = os.path.join(ROOT, "assets", "maps", "favela", "tex")
OUTDIR = os.path.join(ROOT, "assets", "maps", "favela")
RENDERS = os.path.join(ROOT, "renders", "favela")

MATS = {}
MAT_TILE = {}
DECAL_RECTS = {}   # nome do decalque -> (u0, v0, u1, v1) no atlas
DOOR_RECTS = {}    # nome da porta de fundo -> retangulo no atlas de portas
COLL = []          # [x0,y0,z0,x1,y1,z1,tag] em coords do Blender
STATS = {"boxes": 0, "tris": 0, "houses": 0, "props": 0}

# ------------------------------------------------------------------ reset
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 1.0
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    MATS.clear(); MAT_TILE.clear(); COLL.clear()
    B.g.clear()
    for k in STATS:
        STATS[k] = 0


# ------------------------------------------------------------------ materiais
def material(name, tex=None, file=None, rough=0.85, metal=0.0, alpha=False,
             normal=True, color=(0.8, 0.8, 0.8, 1.0), emission=None, tint=None,
             emission_strength=3.5):
    """Cria (ou reutiliza) um material PBR simples, compatível com glTF.

    tint: multiplica a textura por uma cor (0..1) para criar variantes baratas.
    """
    if name in MATS:
        return MATS[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emission:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    path = file or (os.path.join(TEXDIR, tex + "_diffuse.jpg") if tex else None)
    if path and os.path.exists(path):
        img = bpy.data.images.load(path, check_existing=True)
        node = nt.nodes.new("ShaderNodeTexImage")
        node.image = img
        node.interpolation = "Linear"
        node.location = (-520, 220)
        out = node.outputs["Color"]
        if tint:
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MULTIPLY"
            mix.inputs["Fac"].default_value = 1.0
            mix.inputs["Color2"].default_value = (*tint, 1.0)
            mix.location = (-240, 220)
            nt.links.new(out, mix.inputs["Color1"])
            out = mix.outputs["Color"]
        nt.links.new(out, bsdf.inputs["Base Color"])
        if alpha:
            nt.links.new(node.outputs["Alpha"], bsdf.inputs["Alpha"])
            try:
                mat.blend_method = "CLIP"
                mat.alpha_threshold = 0.38
                mat.use_backface_culling = False
            except Exception:
                pass
            try:
                mat.surface_render_method = "DITHERED"
                mat.use_transparency_overlap = False
            except Exception:
                pass
        if normal and tex:
            npath = os.path.join(TEXDIR, tex + "_normal.jpg")
            if os.path.exists(npath):
                nimg = bpy.data.images.load(npath, check_existing=True)
                nimg.colorspace_settings.name = "Non-Color"
                nnode = nt.nodes.new("ShaderNodeTexImage")
                nnode.image = nimg
                nnode.location = (-520, -120)
                nmap = nt.nodes.new("ShaderNodeNormalMap")
                nmap.location = (-220, -120)
                nmap.inputs["Strength"].default_value = 1.0
                nt.links.new(nnode.outputs["Color"], nmap.inputs["Color"])
                nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        if path:
            print("  ! textura ausente:", path)
    mat["favela_tile"] = 2.0
    MATS[name] = mat
    return mat


def init_materials():
    """Materiais usados no mapa. tile = metros cobertos por uma repetição."""
    defs = [
        # nome, variante, tile (metros por repetição), rough, metal, alpha
        ("brick_red", "brick_red", 1.0, .92, 0, False),
        ("brick_dark", "brick_dark", 1.0, .92, 0, False),
        ("plaster_teal", "plaster_teal", 1.8, .9, 0, False),
        ("plaster_green", "plaster_green", 1.8, .9, 0, False),
        ("plaster_yellow", "plaster_yellow", 1.8, .9, 0, False),
        ("plaster_pink", "plaster_pink", 1.8, .9, 0, False),
        ("plaster_blue", "plaster_blue", 1.8, .9, 0, False),
        ("plaster_white", "plaster_white", 1.8, .9, 0, False),
        ("plaster_peach", "plaster_peach", 1.8, .9, 0, False),
        ("plaster_terracotta", "plaster_terracotta", 1.8, .92, 0, False),
        ("plaster_gray", "plaster_gray", 1.8, .9, 0, False),
        ("concrete", "concrete", 2.6, .88, 0, False),
        ("concrete_dark", "concrete_dark", 2.6, .9, 0, False),
        ("concrete_light", "concrete_light", 2.6, .88, 0, False),
        ("cinder_gray", "cinder_gray", 1.6, .92, 0, False),
        ("cinder_green", "cinder_green", 1.6, .92, 0, False),
        ("roof_rust", "roof_rust", 1.6, .62, .25, False),
        ("roof_gray", "roof_gray", 1.6, .6, .3, False),
        ("roof_red", "roof_red", 1.6, .62, .25, False),
        ("roof_tile", "roof_tile", 1.6, .85, 0, False),
        ("wood", "wood", 1.2, .9, 0, False),
        ("wood_dark", "wood_dark", 1.2, .9, 0, False),
        ("metal_door_blue", "metal_door_blue", 1.8, .65, .2, False),
        ("metal_door_green", "metal_door_green", 1.8, .65, .2, False),
        ("metal_gate", "metal_gate", 1.8, .7, .25, False),

        ("dirt", "dirt", 6.0, .98, 0, False),
        ("sidewalk", "sidewalk", 2.0, .92, 0, False),
        ("interior_floor", "interior_floor", 2.0, .9, 0, False),
        ("metal_rust", "metal_rust", 1.6, .7, .3, False),
        ("water_tank", "roof_water_tank", 1.6, .55, .2, False),
        ("paver_gray", "paver_gray", 2.0, .93, 0, False),
        ("paver_dark", "paver_dark", 2.0, .94, 0, False),
        ("tile_white", "tile_white", 1.0, .45, 0, False),
        ("tile_blue", "tile_blue", 1.0, .45, 0, False),
        ("tarp_blue", "tarp_blue", 2.0, .82, 0, False),
        ("tarp_gray", "tarp_gray", 2.0, .85, 0, False),
    ]
    for name, variant, tile, rough, metal, alpha in defs:
        material(name, tex=variant, rough=rough, metal=metal, alpha=alpha)
        MAT_TILE[name] = tile
    # asfalto mais escuro e frio que a textura base
    material("asphalt", tex="asphalt", rough=.95, tint=(.44, .46, .50))
    MAT_TILE["asphalt"] = 4.0
    # areia de canteiro de obras
    material("sand", tex="dirt", rough=1.0, tint=(1.25, 1.12, .88), normal=False)
    MAT_TILE["sand"] = 5.0
    # atlas de janelas (make_windows.py): moldura, vidro e grade em um quad
    p = os.path.join(TEXDIR, "window_atlas.png")
    if os.path.exists(p):
        material("window_atlas", file=p, rough=.42, normal=False)
        MAT_TILE["window_atlas"] = 1.0
    # vista diurna do lado de dentro das janelas (make_window_day.py):
    # o vidro do atlas é escuro de propósito (reflexo visto de fora); sem
    # este quad interno a sala parece um porão com janela preta.
    p = os.path.join(TEXDIR, "window_day.png")
    if os.path.exists(p):
        m = material("window_day", file=p, rough=.55, normal=False,
                     emission=(1, 1, 1, 1), emission_strength=.85)
        nt = m.node_tree
        img = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if img and bsdf:
            nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
        MAT_TILE["window_day"] = 1.0
    # interior do quiosque da praça (make_kiosk_interior.py): prateleiras,
    # garrafas, balcão e cardápio, em vez da vista externa do window_day
    p = os.path.join(TEXDIR, "kiosk_interior.png")
    if os.path.exists(p):
        m = material("kiosk_interior", file=p, rough=.7, normal=False,
                     emission=(1, 1, 1, 1), emission_strength=.55)
        nt = m.node_tree
        img = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None)
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if img and bsdf:
            nt.links.new(img.outputs["Color"], bsdf.inputs["Emission Color"])
        MAT_TILE["kiosk_interior"] = 1.0
    # mosaico português das escadarias (make_mosaic.py)
    p = os.path.join(TEXDIR, "mosaic_wave.png")
    if os.path.exists(p):
        material("mosaic", file=p, rough=.55, normal=False,
                 tint=(.88, .86, .81))
        MAT_TILE["mosaic"] = 2.4
    p = os.path.join(TEXDIR, "mosaic_step.png")
    if os.path.exists(p):
        material("mosaic_step", file=p, rough=.55, normal=False,
                 tint=(.88, .86, .81))
        MAT_TILE["mosaic_step"] = 1.0
    p = os.path.join(TEXDIR, "mosaic_strip.png")
    if os.path.exists(p):
        material("mosaic_strip", file=p, rough=.55, normal=False,
                 tint=(.82, .80, .75))
        MAT_TILE["mosaic_strip"] = 1.0
    # concreto de muro de contenção com marcas de forma (make_concrete_form.py)
    p = os.path.join(TEXDIR, "concrete_form.png")
    if os.path.exists(p):
        material("concrete_form", file=p, rough=.92, normal=False)
        MAT_TILE["concrete_form"] = 3.6
        material("pole_gray", file=p, rough=.94, normal=False,
                 tint=(.36, .34, .31))
        MAT_TILE["pole_gray"] = 3.0
    # rocha/morro: textura de pedra tingida (barata e sem novo download)
    material("rock", tex="cinder_gray", rough=.98, tint=(.55, .60, .48))
    MAT_TILE["rock"] = 2.6
    material("rock_dark", tex="cinder_gray", rough=1.0, tint=(.34, .38, .30))
    MAT_TILE["rock_dark"] = 3.2
    # materiais lisos
    material("tank_black", color=(0.06, 0.065, 0.07, 1), rough=.5)
    material("trash_bag", color=(0.028, 0.03, 0.033, 1), rough=.32)
    material("tank_white", color=(0.82, 0.8, 0.74, 1), rough=.6)
    material("glass_dark", color=(0.05, 0.075, 0.085, 1), rough=.18, metal=.35)
    material("glass_blue", color=(0.12, 0.2, 0.24, 1), rough=.12, metal=.4)
    material("metal_black", color=(0.025, 0.028, 0.03, 1), rough=.55, metal=.4)
    material("metal_gray", color=(0.27, 0.28, 0.28, 1), rough=.62, metal=.35)
    material("metal_white", color=(0.82, 0.82, 0.8, 1), rough=.45, metal=.3)
    material("metal_blue", color=(0.10, 0.24, 0.36, 1), rough=.5, metal=.5)
    material("metal_green", color=(0.10, 0.26, 0.18, 1), rough=.55, metal=.45)
    material("olive", color=(0.15, 0.18, 0.11, 1), rough=.72, metal=.1)
    material("canvas_olive", color=(0.20, 0.22, 0.15, 1), rough=.95)
    material("paint_red", color=(0.55, 0.12, 0.08, 1), rough=.7)
    material("paint_blue", color=(0.12, 0.24, 0.38, 1), rough=.7)
    material("paint_green", color=(0.16, 0.34, 0.2, 1), rough=.7)
    material("paint_yellow", color=(0.75, 0.55, 0.14, 1), rough=.7)
    material("paint_orange", color=(0.7, 0.33, 0.1, 1), rough=.7)
    material("paint_white", color=(0.82, 0.8, 0.72, 1), rough=.75)
    material("paint_black", color=(0.04, 0.04, 0.045, 1), rough=.7)
    material("paint_brown", color=(0.30, 0.17, 0.10, 1), rough=.8)
    material("paint_cream", color=(0.80, 0.72, 0.55, 1), rough=.8)
    material("paint_teal", color=(0.10, 0.38, 0.36, 1), rough=.75)
    material("curb_green", color=(0.17, 0.26, 0.18, 1), rough=.85)
    # serras: textura suave (gradiente + ruido) no lugar das listras verticais
    p = os.path.join(TEXDIR, "mountain_near_soft.png")
    material("mountain", file=p if os.path.exists(p) else os.path.join(
        TEXDIR, "mountain_near.png"),
        rough=1, normal=False, color=(0.20, 0.25, 0.17, 1))
    # serras: a leste usa a textura de mata; a camada distante reusa a mesma
    # textura com um verde desbotado (antes era cinza e virava um morro liso)
    p = os.path.join(TEXDIR, "mountain_east_detail.png")
    material("mountain_far", file=p if os.path.exists(p) else os.path.join(
        TEXDIR, "mountain_far_soft.png"),
        rough=1, normal=False, color=(0.56, 0.64, 0.57, 1))
    p = os.path.join(TEXDIR, "mountain_east_detail.png")
    if not os.path.exists(p):
        p = os.path.join(TEXDIR, "mountain_east_soft.png")
    if os.path.exists(p):
        material("mountain_east", file=p, rough=1, normal=False)
    else:
        material("mountain_east", file=os.path.join(TEXDIR, "mountain_east.png"),
                 rough=1, normal=False, color=(0.30, 0.42, 0.33, 1),
                 tint=(0.58, 0.88, 0.60))
    material("concrete_red", color=(0.42, 0.25, 0.19, 1), rough=.9)
    material("glass_lit", color=(1, .78, .45, 1), rough=.3, emission=(1, .62, .28, 1))
    material("tile_green", color=(0.25, 0.42, 0.35, 1), rough=.5)
    material("rubber", color=(0.035, 0.035, 0.038, 1), rough=.95)
    material("chrome", color=(0.6, 0.62, 0.65, 1), rough=.25, metal=.9)
    # água fosca: com rough .12 o disco da fonte espelhava o céu encoberto e
    # virava uma tampa branca no meio da praça (H-11); escura demais virava
    # um buraco preto, então fica num cinza-azulado baixo e fosco.
    material("water", color=(0.085, 0.105, 0.105, 1), rough=.55, metal=0)
    material("water_clear", color=(0.24, 0.40, 0.44, 1), rough=.06, metal=.08)
    material("dirt_dark", color=(0.24, 0.16, 0.11, 1), rough=1)
    material("foliage", color=(0.16, 0.3, 0.1, 1), rough=.9)
    material("foliage_light", color=(0.28, 0.42, 0.15, 1), rough=.9)
    material("trunk", color=(0.2, 0.15, 0.1, 1), rough=.95)
    material("trunk_palm", color=(0.34, 0.29, 0.2, 1), rough=.95)
    material("cloth_white", color=(0.60, 0.58, 0.51, 1), rough=.95)
    material("cloth_red", color=(0.55, 0.12, 0.1, 1), rough=.95)
    material("cloth_blue", color=(0.12, 0.22, 0.4, 1), rough=.95)
    material("cloth_yellow", color=(0.75, 0.58, 0.16, 1), rough=.95)
    # tecidos com trama para os interiores (make_fabric.py)
    p = os.path.join(TEXDIR, "fabric_weave.png")
    if os.path.exists(p):
        material("fabric_rust", file=p, rough=.96, normal=False,
                 tint=(.48, .19, .13))
        material("fabric_teal", file=p, rough=.96, normal=False,
                 tint=(.12, .26, .26))
        material("fabric_cream", file=p, rough=.96, normal=False,
                 tint=(.84, .80, .70))
        for nm in ("fabric_rust", "fabric_teal", "fabric_cream"):
            MAT_TILE[nm] = 1.4
    p = os.path.join(TEXDIR, "rug_pattern.png")
    if os.path.exists(p):
        material("rug_red", file=p, rough=.98, normal=False)
        MAT_TILE["rug_red"] = 1.5
        # variantes reais de cor (o tint sobre o padrao vermelho continuava
        # lendo como tapete vermelho em todas as casas)
        pb = os.path.join(TEXDIR, "rug_blue.png")
        material("rug_blue", file=pb if os.path.exists(pb) else p,
                 rough=.98, normal=False,
                 tint=None if os.path.exists(pb) else (.60, .70, .92))
        MAT_TILE["rug_blue"] = 1.5
        pc = os.path.join(TEXDIR, "rug_cream.png")
        material("rug_cream", file=pc if os.path.exists(pc) else p,
                 rough=.98, normal=False,
                 tint=None if os.path.exists(pc) else (1.14, 1.04, .82))
        MAT_TILE["rug_cream"] = 1.5
    material("lamp", color=(.95, .58, .26, 1), rough=.4,
             emission=(1, .42, .10, 1), emission_strength=1.4)
    material("lamp_off", color=(0.7, 0.7, 0.65, 1), rough=.5)
    # adesivos (alpha)
    for i in range(1, 7):
        p = os.path.join(TEXDIR, f"graffiti_{i}.png")
        if os.path.exists(p):
            material(f"graffiti_{i}", file=p, rough=.9, alpha=True, normal=False)
    for i in range(1, 14):
        p = os.path.join(TEXDIR, f"sign_{i}.png")
        if os.path.exists(p):
            material(f"sign_{i}", file=p, rough=.8, alpha=False, normal=False)
    # cartazes e cardápio (make_posters.py)
    for i in range(1, 9):
        p = os.path.join(TEXDIR, f"poster_{i}.png")
        if os.path.exists(p):
            material(f"poster_{i}", file=p, rough=.9, alpha=True, normal=False)
    p = os.path.join(TEXDIR, "menu_1.png")
    if os.path.exists(p):
        material("menu_1", file=p, rough=.9, alpha=True, normal=False)
    # tags de spray (make_tags.py)
    for i in range(1, 3):
        p = os.path.join(TEXDIR, f"tag_{i}.png")
        if os.path.exists(p):
            material(f"tag_{i}", file=p, rough=.95, alpha=True, normal=False)
    # folhagens (geradas por make_foliage.py; alpha bleed evita contorno branco)
    for nm in ("leaf_palm", "leaf_banana", "leaf_broad", "grass_tuft", "ivy"):
        p = os.path.join(TEXDIR, nm + "_bleed.png")
        if not os.path.exists(p):
            p = os.path.join(TEXDIR, nm + ".png")
        if os.path.exists(p):
            tint = (.72, .82, .62) if nm == "leaf_broad" else None
            m = material(nm, file=p, rough=.9, alpha=True, normal=False,
                         tint=tint)
            # leve emissão só nas palmeiras/bananeiras (contra a silhueta)
            if nm in ("leaf_palm", "leaf_banana"):
                bsdf = next((n for n in m.node_tree.nodes
                             if n.type == "BSDF_PRINCIPLED"), None)
                if bsdf:
                    bsdf.inputs["Emission Color"].default_value = (.08, .16, .05, 1)
                    bsdf.inputs["Emission Strength"].default_value = .25
    # manchas de umidade/ferrugem (make_stains.py)
    for nm in ("stain_dark", "stain_green", "stain_rust"):
        p = os.path.join(TEXDIR, nm + ".png")
        if os.path.exists(p):
            material(nm, file=p, rough=.95, alpha=True, normal=False)
    # atlas de cartazes/placas/grafites/tags: 30 materiais -> 1 draw call
    p = os.path.join(TEXDIR, "decal_atlas.png")
    jp = os.path.join(TEXDIR, "decal_atlas.json")
    if os.path.exists(p) and os.path.exists(jp):
        material("decal_atlas", file=p, rough=.9, alpha=True, normal=False)
        MAT_TILE["decal_atlas"] = 1.0
        with open(jp, encoding="utf-8") as f:
            DECAL_RECTS.update(json.load(f))
    # atlas de portas das casas de fundo (4 variantes -> 1 draw call)
    p = os.path.join(TEXDIR, "door_atlas.png")
    jp = os.path.join(TEXDIR, "door_atlas.json")
    if os.path.exists(p) and os.path.exists(jp):
        material("door_atlas", file=p, rough=.9, alpha=True, normal=False)
        MAT_TILE["door_atlas"] = 1.0
        with open(jp, encoding="utf-8") as f:
            DOOR_RECTS.update(json.load(f))
        for nm in DOOR_RECTS:
            if nm not in MATS:
                # material vazio só para o nome; add_quad troca pelo atlas
                MATS[nm] = bpy.data.materials.new(nm)


# ------------------------------------------------------------------ lote
class Batch:
    def __init__(self):
        self.g = {}

    def _grp(self, mat):
        key = mat.name
        if key not in self.g:
            self.g[key] = {"v": [], "f": [], "uv": []}
        return self.g[key]

    def add_quad(self, mat, pts, uvs):
        # decalques vao para o atlas unico; o UV 0..1 vira o retangulo do tile
        rect = DECAL_RECTS.get(mat.name)
        if rect:
            u0, v0, u1, v1 = rect
            uvs = [(u0 + u * (u1 - u0), v0 + v * (v1 - v0))
                   for (u, v) in uvs]
            mat = MATS["decal_atlas"]
        else:
            rect = DOOR_RECTS.get(mat.name)
            if rect:
                u0, v0, u1, v1 = rect
                uvs = [(u0 + u * (u1 - u0), v0 + v * (v1 - v0))
                       for (u, v) in uvs]
                mat = MATS["door_atlas"]
        g = self._grp(mat)
        b = len(g["v"])
        g["v"].extend(pts)
        g["uv"].extend(uvs)
        g["f"].append((b, b + 1, b + 2, b + 3))

    def add_tri(self, mat, pts, uvs):
        g = self._grp(mat)
        b = len(g["v"])
        g["v"].extend(pts)
        g["uv"].extend(uvs)
        g["f"].append((b, b + 1, b + 2))

    def add_box(self, mat, x0, y0, z0, x1, y1, z1, xf=None, tile=None,
                coll=True, tag="concrete", uv=True):
        """Caixa alinhada aos eixos locais; xf aplica translação/rotação."""
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        t = tile or MAT_TILE.get(mat.name, 2.0)
        lpts = [
            (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
        ]
        pts = [xf.p(*p) for p in lpts] if xf else lpts
        # faces: ordem CCW vista de fora
        faces = [
            ((0, 1, 5, 4), (0, -1)),   # -Y
            ((2, 3, 7, 6), (0, 1)),    # +Y
            ((3, 0, 4, 7), (-1, 0)),   # -X
            ((1, 2, 6, 5), (1, 0)),    # +X
            ((0, 3, 2, 1), (0, 0)),    # -Z
            ((4, 5, 6, 7), (0, 0)),    # +Z
        ]
        for idx, (nx, ny) in faces:
            q = [pts[i] for i in idx]
            lq = [lpts[i] for i in idx]
            if uv:
                if nx != 0:
                    uvs = [(lq[i][1] / t, lq[i][2] / t) for i in range(4)]
                elif ny != 0:
                    uvs = [(lq[i][0] / t, lq[i][2] / t) for i in range(4)]
                else:
                    uvs = [(lq[i][0] / t, lq[i][1] / t) for i in range(4)]
            else:
                uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
            self.add_quad(mat, q, uvs)
        STATS["boxes"] += 1
        if coll:
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zs = [p[2] for p in pts]
            add_coll(min(xs), min(ys), min(zs), max(xs), max(ys), max(zs), tag)

    def add_cylinder(self, mat, cx, cy, z0, z1, r, seg=12, xf=None,
                     coll=False, tag="concrete", caps=True, tile=None, r_top=None):
        t = tile or MAT_TILE.get(mat.name, 2.0)
        rt = r if r_top is None else r_top
        ring0 = []; ring1 = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ca, sa = math.cos(a), math.sin(a)
            ring0.append((cx + ca * r, cy + sa * r, z0))
            ring1.append((cx + ca * rt, cy + sa * rt, z1))
        if xf:
            ring0 = [xf.p(*p) for p in ring0]
            ring1 = [xf.p(*p) for p in ring1]
        for i in range(seg):
            j = (i + 1) % seg
            u0, u1 = i / seg, (i + 1) / seg
            self.add_quad(mat, [ring0[i], ring0[j], ring1[j], ring1[i]],
                          [(u0 * 2 * math.pi * r / t, z0 / t),
                           (u1 * 2 * math.pi * r / t, z0 / t),
                           (u1 * 2 * math.pi * r / t, z1 / t),
                           (u0 * 2 * math.pi * r / t, z1 / t)])
        if caps:
            c0 = (cx, cy, z0); c1 = (cx, cy, z1)
            if xf:
                c0 = xf.p(*c0); c1 = xf.p(*c1)
            for i in range(seg):
                j = (i + 1) % seg
                self.add_tri(mat, [c0, ring0[j], ring0[i]],
                             [(0.5, 0.5), (0.5 + .5 * math.cos(2*math.pi*j/seg), .5 + .5*math.sin(2*math.pi*j/seg)),
                              (0.5 + .5 * math.cos(2*math.pi*i/seg), .5 + .5*math.sin(2*math.pi*i/seg))])
                self.add_tri(mat, [c1, ring1[i], ring1[j]],
                             [(0.5, 0.5), (0.5 + .5 * math.cos(2*math.pi*i/seg), .5 + .5*math.sin(2*math.pi*i/seg)),
                              (0.5 + .5 * math.cos(2*math.pi*j/seg), .5 + .5*math.sin(2*math.pi*j/seg))])
        if coll:
            xs = [p[0] for p in ring0 + ring1]; ys = [p[1] for p in ring0 + ring1]
            zs = [p[2] for p in ring0 + ring1]
            add_coll(min(xs), min(ys), min(zs), max(xs), max(ys), max(zs), tag)

    def add_torus(self, mat, cx, cy, cz, R, r, seg=12, sides=6, axis="z",
                  xf=None, coll=False, tag="rubber"):
        pts = []
        allp = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ca, sa = math.cos(a), math.sin(a)
            ring = []
            for j in range(sides):
                b = 2 * math.pi * j / sides
                rr = R + r * math.cos(b)
                zz = r * math.sin(b)
                if axis == "z":
                    p = (cx + ca * rr, cy + sa * rr, cz + zz)
                else:  # eixo X (roda em pé)
                    p = (cx + zz, cy + sa * rr, cz + ca * rr)
                p = xf.p(*p) if xf else p
                ring.append(p); allp.append(p)
            pts.append(ring)
        for i in range(seg):
            j = (i + 1) % seg
            for k in range(sides):
                l = (k + 1) % sides
                self.add_quad(mat, [pts[i][k], pts[j][k], pts[j][l], pts[i][l]],
                              [(0, 0), (1, 0), (1, 1), (0, 1)])
        if coll:
            xs = [p[0] for p in allp]; ys = [p[1] for p in allp]; zs = [p[2] for p in allp]
            add_coll(min(xs), min(ys), min(zs), max(xs), max(ys), max(zs), tag)

    def add_tube(self, mat, points, radius=0.02, sides=4, tile=1.0, xf=None):
        """Tubo simples por uma polilinha (fios)."""
        if xf:
            points = [xf.p(*p) for p in points]
        rings = []

        for i, p in enumerate(points):
            p = Vector(p)
            if i == 0:
                tan = Vector(points[1]) - p
            elif i == len(points) - 1:
                tan = p - Vector(points[-2])
            else:
                tan = Vector(points[i + 1]) - Vector(points[i - 1])
            tan.normalize()
            up = Vector((0, 0, 1))
            if abs(tan.dot(up)) > 0.95:
                up = Vector((1, 0, 0))
            n1 = tan.cross(up).normalized()
            n2 = tan.cross(n1).normalized()
            ring = []
            for j in range(sides):
                a = 2 * math.pi * j / sides
                ring.append(tuple(p + n1 * math.cos(a) * radius + n2 * math.sin(a) * radius))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for j in range(sides):
                k = (j + 1) % sides
                self.add_quad(mat, [rings[i][j], rings[i + 1][j], rings[i + 1][k], rings[i][k]],
                              [(i, j / sides), (i + 1, j / sides), (i + 1, (j + 1) / sides), (i, (j + 1) / sides)])

    def flush(self):
        for name, g in self.g.items():
            if not g["f"]:
                continue
            mesh = bpy.data.meshes.new("mesh_" + name)
            mesh.from_pydata(g["v"], [], g["f"])
            mesh.validate()
            mesh.update()
            uv = mesh.uv_layers.new(name="UVMap")
            li = 0
            for poly in mesh.polygons:
                n = poly.loop_total
                for k in range(n):
                    if li + k < len(g["uv"]):
                        uv.data[poly.loop_start + k].uv = g["uv"][li + k]
                li += n
            if name.startswith("mountain"):
                for poly in mesh.polygons:
                    poly.use_smooth = True
            obj = bpy.data.objects.new("obj_" + name, mesh)
            obj.data.materials.append(MATS[name])
            bpy.context.scene.collection.objects.link(obj)
        STATS["tris"] = sum(len(m.polygons) for m in bpy.data.meshes)


# ------------------------------------------------------------------ colisão
def add_coll(x0, y0, z0, x1, y1, z1, tag="concrete"):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    z0, z1 = min(z0, z1), max(z0, z1)
    if x1 - x0 < 0.01 or y1 - y0 < 0.01 or z1 - z0 < 0.01:
        return
    COLL.append([round(x0, 3), round(y0, 3), round(z0, 3),
                 round(x1, 3), round(y1, 3), round(z1, 3), tag])


class Xf:
    """Transformação local -> mundo (rotação em Z + translação)."""
    def __init__(self, x=0, y=0, z=0, yaw=0):
        self.x, self.y, self.z, self.yaw = x, y, z, yaw
        self.c = math.cos(yaw); self.s = math.sin(yaw)

    def p(self, lx, ly, lz):
        return (self.x + lx * self.c - ly * self.s,
                self.y + lx * self.s + ly * self.c,
                self.z + lz)

    def compose(self, other):
        """Aplica `other` (local) e depois este xf."""
        ox, oy, oz = self.p(other.x, other.y, other.z)
        return Xf(ox, oy, oz, self.yaw + other.yaw)



# ------------------------------------------------------------------ terreno e plataformas
def platform(x0, y0, x1, y1, z, top_mat="sidewalk", base_mat="concrete",
             top_th=0.06, base_th=1.2, coll=True):
    """Laje de plataforma: base concreta + capa de piso."""
    b = B
    b.add_box(MATS[base_mat], x0, y0, z - base_th, x1, y1, z - top_th,
              tile=MAT_TILE.get(base_mat, 3.0), coll=coll, tag="concrete")
    b.add_box(MATS[top_mat], x0, y0, z - top_th, x1, y1, z,
              tile=MAT_TILE.get(top_mat, 3.0), coll=False, tag="floor")


def curb(x0, y0, x1, y1, z, h=0.14, w=0.22, mat="paint_green", along="x"):
    """Meio-fio pintado de verde."""
    b = B
    if along == "x":
        b.add_box(MATS[mat], x0, y0 - w / 2, z, x1, y0 + w / 2, z + h, coll=False)
    else:
        b.add_box(MATS[mat], x0 - w / 2, y0, z, x0 + w / 2, y1, z + h, coll=False)


def retaining_wall(x0, y0, x1, y1, z_bottom, z_top, mat="concrete_dark",
                   coping=True, graffiti=True):
    b = B
    b.add_box(MATS[mat], x0, y0, z_bottom, x1, y1, z_top, tile=3.5, tag="concrete")
    if coping:
        b.add_box(MATS["concrete_light"], x0 - .05, y0 - .05, z_top, x1 + .05, y1 + .05, z_top + .12,
                  tile=2.5, coll=False)
    if graffiti:
        # faixa de grafite na face sul, se o muro for comprido em X
        if abs(x1 - x0) > 4:
            for i, g in enumerate(("graffiti_1", "graffiti_2", "graffiti_3", "graffiti_4")):
                if g not in MATS:
                    continue
                cx = x0 + (x1 - x0) * (0.2 + 0.22 * i)
                w = min(4.2, (x1 - x0) * 0.24)
                zc = z_bottom + (z_top - z_bottom) * 0.55
                h = min(2.2, (z_top - z_bottom) * 0.6)
                b.add_quad(MATS[g],
                           [(cx - w / 2, y0 - .015, zc - h / 2),
                            (cx + w / 2, y0 - .015, zc - h / 2),
                            (cx + w / 2, y0 - .015, zc + h / 2),
                            (cx - w / 2, y0 - .015, zc + h / 2)],
                           [(0, 0), (1, 0), (1, 1), (0, 1)])


def graffiti_y(x, y0, y1, z0, z1, mat="graffiti_1", facing=1, flip=False):
    """Adesivo de grafite numa face vertical que corre em Y (normal ±X)."""
    if mat not in MATS:
        return
    if facing >= 0:
        pts = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]
    else:
        pts = [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]
    uvs = [(1, 0), (0, 0), (0, 1), (1, 1)] if flip else [(0, 0), (1, 0), (1, 1), (0, 1)]
    B.add_quad(MATS[mat], pts, uvs)


def graffiti_x(y, x0, x1, z0, z1, mat="graffiti_1", facing=1, flip=False):
    """Adesivo de grafite numa face vertical que corre em X (normal ±Y)."""
    if mat not in MATS:
        return
    if facing >= 0:
        pts = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    else:
        pts = [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)]
    uvs = [(1, 0), (0, 0), (0, 1), (1, 1)] if flip else [(0, 0), (1, 0), (1, 1), (0, 1)]
    B.add_quad(MATS[mat], pts, uvs)


def puddle(x, y, z, r=1.0, seed=0):
    """Poça d'água rasa (disco) para quebrar o piso."""
    B.add_cylinder(MATS["water"], x, y, z, z + .006, r, seg=16, coll=False, caps=True)


# ------------------------------------------------------------------ exportação
def game_box(b):
    x0, y0, z0, x1, y1, z1, tag = b
    # Blender (x,y,z) -> jogo (x, z, -y)
    return [x0, z0, -y1, x1, z1, -y0, tag]


def export_colliders(path, bounds, extra=None):
    boxes = [game_box(b) for b in COLL]
    data = {"boxes": boxes, "bounds": bounds}
    if extra:
        data.update(extra)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))
    return len(boxes)


def export_glb(path):
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=False,
        export_apply=True, export_yup=True, export_texcoords=True,
        export_normals=True, export_materials="EXPORT",
        export_vertex_color="MATERIAL",
        export_cameras=False, export_lights=False,
        export_image_format="AUTO", export_optimize_animation_size=False,
        export_animations=False,
    )


B = Batch()


def _patch_outline(x0, x1, z0, z1, seed):
    """Contorno irregular de 10 pontos (plano 2D) para reboco caído."""
    rnd = random.Random(seed)
    w, h = x1 - x0, z1 - z0
    return [
        (x0 + w * rnd.uniform(.04, .15), z0 + h * rnd.uniform(-.01, .01)),
        (x0 + w * rnd.uniform(-.01, .01), z0 + h * rnd.uniform(.24, .40)),
        (x0 + w * rnd.uniform(0, .05), z0 + h * rnd.uniform(.58, .76)),
        (x0 + w * rnd.uniform(.05, .17), z1 + h * rnd.uniform(-.01, .01)),
        (x0 + w * rnd.uniform(.45, .62), z1 + h * rnd.uniform(0, .015)),
        (x1 - w * rnd.uniform(.05, .14), z1 + h * rnd.uniform(-.01, .01)),
        (x1 + w * rnd.uniform(-.01, .01), z0 + h * rnd.uniform(.55, .72)),
        (x1 + w * rnd.uniform(-.01, .01), z0 + h * rnd.uniform(.20, .36)),
        (x1 - w * rnd.uniform(.04, .14), z0 + h * rnd.uniform(-.01, .01)),
        (x0 + w * rnd.uniform(.32, .50), z0 + h * rnd.uniform(0, .015)),
    ]


def _emit_tri(mat, pts, uvs, normal, xf):
    """Triângulo local com a normal voltada para `normal` (espaço local)."""
    a = Vector(pts[1]) - Vector(pts[0])
    b = Vector(pts[2]) - Vector(pts[0])
    if a.cross(b).dot(Vector(normal)) < 0:
        pts = [pts[0], pts[2], pts[1]]
        uvs = [uvs[0], uvs[2], uvs[1]]
    B.add_tri(MATS[mat], [xf.p(*p) for p in pts], uvs)


def _emit_quad(mat, pts, uvs, normal, xf):
    """Quadrilátero local com a normal voltada para `normal` (espaço local)."""
    a = Vector(pts[1]) - Vector(pts[0])
    b = Vector(pts[2]) - Vector(pts[0])
    if a.cross(b).dot(Vector(normal)) < 0:
        pts = list(reversed(pts))
        uvs = list(reversed(uvs))
    B.add_quad(MATS[mat], [xf.p(*p) for p in pts], uvs)


def _patch_fan(mat, outline, depth, uvf, xf, normal):
    """Triangula o contorno em leque, com UV absoluto (escala do tijolo)."""
    cx = sum(p[0] for p in outline) / len(outline)
    cz = sum(p[1] for p in outline) / len(outline)
    cuv = uvf(cx, cz)
    n = len(outline)
    for i in range(n):
        a = outline[i]
        b = outline[(i + 1) % n]
        _emit_tri(mat, [(cx, cz, depth), (a[0], a[1], depth),
                        (b[0], b[1], depth)],
                  [cuv, uvf(*a), uvf(*b)], normal, xf)


def _patch_ring(mat, outline, wall_d, brick_d, lip_d, uvf, xf, normal,
                tile):
    """Moldura de reboco quebrado, com 3,5 cm de faixa e espessura real."""
    cx = sum(p[0] for p in outline) / len(outline)
    cz = sum(p[1] for p in outline) / len(outline)
    out = []
    for (px, pz) in outline:
        dx, dz = px - cx, pz - cz
        d = math.hypot(dx, dz) or 1.0
        out.append((px + dx / d * .035, pz + dz / d * .035))
    n = len(outline)

    def luv(u, v):
        return (u / tile, v / tile)

    for i in range(n):
        a = outline[i]
        b = outline[(i + 1) % n]
        ao = out[i]
        bo = out[(i + 1) % n]
        # topo da faixa, paralelo à parede
        _emit_quad(mat, [(a[0], a[1], lip_d), (b[0], b[1], lip_d),
                         (bo[0], bo[1], lip_d), (ao[0], ao[1], lip_d)],
                   [luv(*a), luv(*b), luv(*bo), luv(*ao)], normal, xf)
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dz = cx - mx, cz - mz
        if normal[0]:        # parede XZ (normal ±Y)
            nin, nout = (dx, 0.0, dz), (-dx, 0.0, -dz)
        else:                # parede YZ (normal ±X)
            nin, nout = (0.0, dx, dz), (0.0, -dx, -dz)
        # espessura do reboco na borda do buraco (face voltada ao centro)
        _emit_quad(mat, [(a[0], a[1], brick_d), (b[0], b[1], brick_d),
                         (b[0], b[1], lip_d), (a[0], a[1], lip_d)],
                   [luv(*a), luv(*b), luv(*b), luv(*a)], nin, xf)
        # aba externa, descendo da faixa até a parede
        _emit_quad(mat, [(ao[0], ao[1], wall_d), (bo[0], bo[1], wall_d),
                         (bo[0], bo[1], lip_d), (ao[0], ao[1], lip_d)],
                   [luv(*ao), luv(*bo), luv(*bo), luv(*ao)], nout, xf)


def brick_patch_x(xf, y, x0, x1, z0, z1, mat="brick_red", out=-1,
                  lip_mat="plaster_white"):
    """Reboco caído numa parede em X (normal ±Y), com tijolo e espessura.

    O buraco é um polígono irregular; o tijolo fica 2 cm atrás de uma moldura
    de reboco quebrada, para não ler como decalque plano.
    """
    if mat not in MATS:
        return
    w, h = x1 - x0, z1 - z0
    if w < .28 or h < .20:
        return
    outline = _patch_outline(x0, x1, z0, z1,
                             int((x0 + x1) * 97 + (z0 + z1) * 131))
    normal = (0.0, float(out), 0.0)
    _patch_fan(mat, outline, y + out * .004,
               lambda u, v: (u, v), xf, normal)
    if lip_mat not in MATS:
        lip_mat = "plaster_white"
    if lip_mat in MATS:
        _patch_ring(lip_mat, outline, y, y + out * .004, y + out * .025,
                    lambda u, v: (u, v), xf, normal,
                    MAT_TILE.get(lip_mat, 1.8))


def brick_patch_y(xf, x, y0, y1, z0, z1, mat="brick_red", out=-1,
                  lip_mat="plaster_white"):
    """Reboco caído numa parede em Y (normal ±X), com tijolo e espessura."""
    if mat not in MATS:
        return
    w, h = y1 - y0, z1 - z0
    if w < .28 or h < .20:
        return
    outline = _patch_outline(y0, y1, z0, z1,
                             int((y0 + y1) * 89 + (z0 + z1) * 151))
    normal = (float(out), 0.0, 0.0)
    _patch_fan(mat, outline, x + out * .004,
               lambda u, v: (u, v), xf, normal)
    if lip_mat not in MATS:
        lip_mat = "plaster_white"
    if lip_mat in MATS:
        _patch_ring(lip_mat, outline, x, x + out * .004, x + out * .025,
                    lambda u, v: (u, v), xf, normal,
                    MAT_TILE.get(lip_mat, 1.8))
