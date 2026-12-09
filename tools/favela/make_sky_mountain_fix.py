"""Corrige a emenda do ceu e as listras das serras.

1. sky_pano4_seamless.jpg: panorama espelhado (original + copia invertida).
   A borda esquerda encontra a esquerda e a direita encontra a direita, entao
   o wrap de 360 graus fica continuo.
2. mountain_*_soft.png: gradiente vertical + ruido de baixa frequencia, sem
   as listras verticais que pareciam tabuas na serra.
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEX = os.path.join(ROOT, "assets", "maps", "favela", "tex")


def value_noise(w, h, gw, gh, rng):
    grid = rng.random((gh, gw)).astype(np.float32)
    im = Image.fromarray((grid * 255).astype(np.uint8))
    im = im.resize((w, h), Image.BICUBIC)
    return np.asarray(im).astype(np.float32) / 255.0


def soft_mountain(path, bottom, top, seed, haze=0.0):
    w, h = 1024, 512
    rng = np.random.default_rng(seed)
    yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
    # topo (v=1) mais claro, base (v=0) mais escura
    col = np.array(bottom, np.float32) + (
        np.array(top, np.float32) - np.array(bottom, np.float32)) * yy
    col = np.repeat(col[:, None, :], w, axis=1)
    # manchas grandes + detalhe medio, sem direcao preferida
    n1 = value_noise(w, h, 7, 5, rng) - 0.5
    n2 = value_noise(w, h, 23, 13, rng) - 0.5
    n3 = value_noise(w, h, 71, 37, rng) - 0.5
    variation = (n1 * 0.16 + n2 * 0.09 + n3 * 0.04)[..., None]
    col = col + variation
    # nevoa atmosferica: clareia e puxa para o azul-acinzentado
    if haze > 0:
        haze_col = np.array([0.58, 0.58, 0.56], np.float32)
        col = col * (1.0 - haze) + haze_col * haze
    col = np.clip(col, 0.0, 1.0)
    Image.fromarray((col * 255).astype(np.uint8)).save(path, optimize=True)
    print("mountain", os.path.basename(path), Image.open(path).size)


# ---- ceu 2:1 (a versao 4:1 espelhada esticava as nuvens no Blender)
src = os.path.join(TEX, "sky_pano4.jpg")
dst = os.path.join(TEX, "sky_pano4_seamless.jpg")
im = Image.open(src).convert("RGB")
if im.width != im.height * 2:
    raise SystemExit("sky_pano4.jpg precisa ser 2:1 (equiretangular)")
im.save(dst, quality=92, subsampling=1)
print("sky", os.path.basename(dst), im.size)

# ---- serras
soft_mountain(os.path.join(TEX, "mountain_near_soft.png"),
              (0.085, 0.135, 0.090), (0.180, 0.250, 0.155), 71)
soft_mountain(os.path.join(TEX, "mountain_east_soft.png"),
              (0.120, 0.190, 0.130), (0.235, 0.320, 0.215), 72)
soft_mountain(os.path.join(TEX, "mountain_far_soft.png"),
              (0.260, 0.330, 0.330), (0.430, 0.470, 0.470), 73, haze=0.18)
