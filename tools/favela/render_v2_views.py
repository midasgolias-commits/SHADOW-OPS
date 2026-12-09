"""Vistas de conferência da FAVELA V2 a partir de favela_v2.blend.

Não reconstrói a cena: abre o .blend salvo e só cria câmeras. Serve para
iterar enquadramento sem pagar o build inteiro.

Uso:
  blender -b renders/favela/favela_v2.blend -P tools/favela/render_v2_views.py
  $env:FAVELA_VIEWS="v2_cristo_praca,v2_praca"; blender -b ... -P ...

Saída: renders/favela/<nome>.png (960x540, 24 amostras).
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import core

OUT = os.path.join(core.RENDERS, "v2_check")
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 55
scene.render.image_settings.file_format = "PNG"
try:
    scene.eevee.taa_render_samples = 24
except Exception:
    pass

ONLY = [s.strip() for s in os.environ.get("FAVELA_VIEWS", "").split(",")
        if s.strip()]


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


# Blender: X leste, Y norte, Z cima.
VIEWS = [
    # rua no nível do asfalto
    ("v2_rua", (-30.0, -20.5, 1.8), (24.0, -12.0, 7.0), 30),
    ("v2_rua_leste", (34.0, -20.5, 1.8), (-18.0, -14.0, 7.0), 30),
    # escadaria principal
    ("v2_escada", (8.9, -16.0, 1.7), (8.9, 2.0, 9.5), 28),
    ("v2_escada_topo", (8.9, -2.5, 7.8), (8.9, 8.0, 9.4), 26),
    # becos
    ("v2_beco1", (-28.0, -9.2, 4.3), (28.0, -8.0, 6.0), 26),
    ("v2_beco2", (28.0, -0.1, 7.9), (-28.0, -0.1, 7.0), 26),
    # praça
    ("v2_praca", (16.0, 11.0, 11.0), (-6.0, 22.0, 11.0), 28),
    ("v2_praca_fonte", (-8.0, 10.0, 10.8), (0.0, 17.0, 10.4), 32),
    # Cristo pelo eixo, da praça e do portão (agora pequeno e distante)
    ("v2_cristo_praca", (0.0, 9.0, 10.9), (0.0, 84.0, 30.0), 38),
    ("v2_cristo_gate", (0.0, 22.0, 10.9), (0.0, 84.0, 31.0), 38),
    # borda norte da praça, ruína e casario
    ("v2_praca_norte", (0.0, 9.5, 10.9), (0.0, 27.0, 14.5), 32),
    ("v2_ruina", (-1.0, 10.5, 10.9), (-13.0, 26.0, 12.5), 32),
    # mirante leste e vista
    ("v2_mirante", (28.5, 22.5, 11.6), (44.0, 8.0, 8.0), 30),
    # laje da fileira 2 vista da praça
    ("v2_laje", (14.0, 3.8, 12.4), (0.0, 8.0, 9.6), 24),
    # aéreos
    ("v2_aereo_sul", (-26.0, -44.0, 38.0), (2.0, 30.0, 18.0), 28),
    ("v2_aereo_norte", (40.0, 100.0, 52.0), (0.0, 14.0, 8.0), 30),
    # site A: da rua olhando para a calçada norte e a loja do site
    ("v2_siteA", (0.0, -20.6, 2.2), (5.0, -15.8, 1.2), 30),
    # topo da escada interna do bar: vê o vão, a guarda e a saída do corredor
    ("v2_bar_topo", (3.75, -12.8, 4.2), (3.6, -11.0, 3.0), 24),
    # quarto de cima, do mesmo ponto do still do jogo (parede leste)
    ("v2_bar_upper", (5.05, -11.31, 4.55), (7.3, -11.31, 4.45), 24),
    # descida vista do topo
    ("v2_bar_stair", (2.8, -11.05, 4.35), (2.8, -14.2, 0.8), 24),
]

for (name, loc, target, lens) in VIEWS:
    if ONLY and name not in ONLY:
        continue
    cam = add_camera("chk_" + name, loc, target, lens)
    scene.camera = cam
    scene.render.filepath = os.path.join(OUT, name + ".png")
    print("render", name)
    bpy.ops.render.render(write_still=True)

print("ok v2 views")
