"""Renderiza as 7 vistas obrigatórias + 6 interiores a partir do .blend.

Uso:
  blender --background --factory-startup --python tools/favela/render_views.py

Saída: renders/favela/views/*.png (1600x900, 64 amostras)
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import core

BLEND = os.path.join(core.RENDERS, "favela_test.blend")
OUT = os.environ.get("FAVELA_OUT") or os.path.join(core.RENDERS, "views")
if not os.path.isabs(OUT):
    OUT = os.path.join(core.ROOT, OUT)
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene

# testes de céu sem rebuild: FA velA_SKY_MIX / FAVELA_SKY_SAT / FAVELA_SKY_HUE
sky_mix = os.environ.get("FAVELA_SKY_MIX")
sky_sat = os.environ.get("FAVELA_SKY_SAT")
sky_hue = os.environ.get("FAVELA_SKY_HUE")
if (sky_mix or sky_sat or sky_hue) and scene.world and scene.world.node_tree:
    for n in scene.world.node_tree.nodes:
        if n.type == "MIX_RGB" and n.blend_type == "MIX" and sky_mix:
            n.inputs["Fac"].default_value = float(sky_mix)
        if n.type == "HUE_SAT":
            if sky_sat:
                n.inputs["Saturation"].default_value = float(sky_sat)
            if sky_hue:
                n.inputs["Hue"].default_value = float(sky_hue)

quick = os.environ.get("FAVELA_QUICK") == "1"
scene.render.resolution_x = 960 if quick else 1600
scene.render.resolution_y = 540 if quick else 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
try:
    scene.eevee.taa_render_samples = 24 if quick else 64
except Exception:
    pass
ONLY = [s.strip() for s in os.environ.get("FAVELA_VIEWS", "").split(",")
        if s.strip()]

# coleção de luzes temporárias de interior
int_lights = []


def add_camera(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_end = 600
    cam = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam


def world(hx, hy, hz, yaw, lx, ly, lz):
    c, s = math.cos(yaw), math.sin(yaw)
    return (hx + lx * c - ly * s, hy + lx * s + ly * c, hz + lz)


def add_interior_lights(hx, hy, hz, yaw, base=.15):
    pts = [(0.0, -2.2, 2.55), (1.5, 1.4, 2.45),
           (0.0, 0.2, 2.40), (0.0, 3.0, 2.45)]
    for i, (lx, ly, lz) in enumerate(pts):
        x, y, z = world(hx, hy, hz, yaw, lx, ly, base + lz)
        ld = bpy.data.lights.new(f"IntLight_{len(int_lights)}", "POINT")
        ld.energy = (360, 220, 150, 210)[i]
        ld.color = (1.0, .84, .66)
        ld.shadow_soft_size = .65
        lo = bpy.data.objects.new(ld.name, ld)
        scene.collection.objects.link(lo)
        lo.location = (x, y, z)
        int_lights.append(lo)


def set_lights(visible):
    for lo in int_lights:
        lo.hide_render = not visible


def render(name, cam, exposure):
    scene.camera = cam
    scene.view_settings.exposure = exposure
    scene.render.filepath = os.path.join(OUT, name + ".png")
    print("renderizando", name)
    bpy.ops.render.render(write_still=True)


# ---------------------------------------------------------------- exteriores
EXT = [
    # rua ao nível do asfalto: carros, lojas e o beco ao fundo (SUG sheet_10)
    ("street_wide", (-22.0, -15.5, 2.4), (20.0, -15.5, 3.0), 26),
    ("beco_up", (0.0, -13.2, 2.0), (0.0, 8.0, 6.8), 26),
    ("beco_mid", (0.0, -1.0, 4.8), (0.0, 16.0, 9.8), 28),
    ("beco_down", (0.0, 16.9, 10.2), (0.0, -10.0, 2.8), 24),
    # praça inteira: campinho no primeiro plano, fonte e casario ao fundo
    # praça: fonte em três níveis no centro, campinho à direita. A câmera
    # recuada em x=16 ficava 0,4 m dentro de uma parede de concreto; volta
    # para o ponto livre de x=13, com os bancos/poste fora do eixo da fonte.
    ("plaza", (-5.5, 18.6, 10.5), (0.0, 25.3, 10.1), 28),
    # mirante: do parapeito leste, com o parapeito em primeiro plano e o Cristo ao fundo
    ("mirante", (27.4, 24.8, 10.5), (80.0, 14.0, 9.9), 28),
    # a vista para leste, com o casario do talude e o Cristo Redentor
    ("mirante_cristo", (28.9, 26.7, 10.95), (110.0, 14.0, 13.0), 30),
    # quiosque da praça, de frente e sem o toldo cobrindo o quadro
    ("kiosk", (18.0, 23.5, 10.6), (20.5, 26.9, 11.1), 18),
    ("street_bar", (-19.0, -13.0, 2.6), (-19.0, -23.0, 2.2), 24),
    # porta da externo_1, liberada depois da obra parada (E-01)
    ("externo1_porta", (13.6, -8.8, 5.0), (17.2, -4.6, 4.15), 22),
    ("aerial", (72.0, -96.0, 76.0), (0.0, 14.0, 10.0), 35),
]

set_lights(False)
for name, loc, target, lens in EXT:
    if ONLY and name not in ONLY:
        continue
    cam = add_camera("cam_" + name, loc, target, lens)
    render(name, cam, 1.05)

# ---------------------------------------------------------------- interiores
# (nome, casa x/y/z, yaw, câmera local, alvo local)
INT = [
    # câmeras em pontos diferentes de cada casa (não repetir o mesmo enquadramento)
    ("int_sala_beco_esq", -5.6, -3.0, 3.0, math.pi / 2,
     (2.00, -3.30, 1.55), (-2.60, -2.20, 1.05), 14),
    ("int_bar_beco_dir", 5.6, -3.0, 3.0, -math.pi / 2,
     (1.15, -3.90, 2.05), (-0.55, 0.25, 1.45), 20),
    ("int_sala_terraco2", -5.6, 8.8, 6.0, math.pi / 2,
     (-0.15, -3.55, 1.55), (0.55, -0.60, 1.10), 16),
    ("int_sala_terraco3", -19.4, 18.6, 9.0, math.pi / 2,
     (-1.20, -2.20, 1.55), (2.90, -2.70, 1.05), 14),
    ("int_sala_externo0", -19.0, -4.0, 3.0, math.pi / 2,
     (1.90, -2.30, 1.55), (-2.80, -2.30, 1.05), 14),
    ("int_sala_rua2", 10.0, -25.72, 0.14, math.pi,
     (-1.90, -2.30, 1.55), (2.80, -2.30, 1.05), 14),
    # as cinco casas entráveis que ainda não tinham vista interna
    ("int_sala_t2dir", 5.6, 8.8, 6.0, -math.pi / 2,
     (1.60, -3.30, 1.55), (-1.90, -1.10, 1.05), 15),
    ("int_sala_externo1", 20.2, -4.2, 3.0, -math.pi / 2,
     (0.30, -3.30, 1.55), (0.00, 0.55, 1.02), 14),
    ("int_sala_externo2", -18.2, 7.6, 6.0, math.pi / 2,
     (1.80, -3.10, 1.55), (-1.80, -1.20, 1.05), 15),
    ("int_sala_externo5", 18.4, 19.2, 9.0, -math.pi / 2,
     (-1.80, -1.50, 1.55), (1.20, -3.65, 1.20), 15),
    ("int_sala_rua1", -9.0, -26.45, 0.14, math.pi,
     (1.80, -3.30, 1.55), (-1.80, -1.00, 1.05), 15),
    # vistas de ambientes específicos: cozinha, banheiro e quarto
    ("int_cozinha_rua1", -9.0, -26.45, 0.14, math.pi,
     (0.20, -1.30, 1.55), (1.40, 0.70, 1.05), 13),
    ("int_banheiro_t2dir", 5.6, 8.8, 6.0, -math.pi / 2,
     (2.45, 1.00, 1.55), (0.95, 0.20, 1.02), 10),
    ("int_quarto_externo2", -18.2, 7.6, 6.0, math.pi / 2,
     (1.70, 3.20, 1.55), (-0.80, 1.50, 1.02), 13),
]

for row in INT:
    name, hx, hy, hz, yaw, cam_l, tgt_l = row[:7]
    lens = row[7] if len(row) > 7 else 14
    if ONLY and name not in ONLY:
        continue
    add_interior_lights(hx, hy, hz, yaw)
    cam_loc = world(hx, hy, hz, yaw, *cam_l)
    cam_tgt = world(hx, hy, hz, yaw, *tgt_l)
    cam = add_camera("cam_" + name, cam_loc, cam_tgt, lens)
    set_lights(True)
    render(name, cam, 0.55)
    set_lights(False)

print("ok views")
