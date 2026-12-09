"""Gera a textura da serra leste (encosta florestada com cicatrizes de rocha).

A textura antiga (mountain_east_soft.png) era um verde uniforme: de perto, no
mirante, a serra lia como um morro liso. Aqui a base é ruído periódico (sem
emenda), com manchas de mata, veios verticais de erosão e lajes de rocha.

Uso: python tools/favela/gen_mountain_tex.py
Saída: assets/maps/favela/tex/mountain_east_detail.png (1024x1024)
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex", "mountain_east_detail.png")
SIZE = 1024
rng = np.random.default_rng(20261206)


def periodic_noise(sigma, seed):
    """Ruído suave e periódico via filtro gaussiano no domínio da frequência."""
    r = np.random.default_rng(seed)
    white = r.normal(size=(SIZE, SIZE))
    fx = np.fft.fftfreq(SIZE)[:, None]
    fy = np.fft.fftfreq(SIZE)[None, :]
    h = np.exp(-2.0 * (np.pi ** 2) * (sigma ** 2) * (fx ** 2 + fy ** 2))
    n = np.real(np.fft.ifft2(np.fft.fft2(white) * h))
    n -= n.min()
    n /= max(n.max(), 1e-6)
    return n


def vertical_noise(sig_along, sig_across, seed):
    """Ruído periódico esticado no eixo vertical (veios de erosão).

    sig_along suaviza ao longo das linhas (eixo Y da imagem); sig_across
    controla a largura dos veios no eixo X.
    """
    r = np.random.default_rng(seed)
    white = r.normal(size=(SIZE, SIZE))
    fr = np.fft.fftfreq(SIZE)[:, None]   # frequência ao longo das linhas
    fc = np.fft.fftfreq(SIZE)[None, :]   # frequência ao longo das colunas
    h = np.exp(-2.0 * (np.pi ** 2) * (sig_along ** 2 * fr ** 2
                                      + sig_across ** 2 * fc ** 2))
    n = np.real(np.fft.ifft2(np.fft.fft2(white) * h))
    n -= n.min()
    n /= max(n.max(), 1e-6)
    return n


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(c0, c1, t):
    t = t[..., None]
    return np.array(c0)[None, None, :] * (1 - t) + np.array(c1)[None, None, :] * t


def blend(img, color, t):
    """Mistura uma cor (3,) sobre uma imagem RGB já pronta."""
    t = t[..., None]
    return img * (1 - t) + np.array(color)[None, None, :] * t


# manchas de vegetação em várias escalas
mata = (periodic_noise(46, 11) * .42 + periodic_noise(18, 12) * .33
        + periodic_noise(6, 13) * .17 + periodic_noise(2, 14) * .08)
# copas: ruído fino que escurece/clareia em tufos
copas = periodic_noise(2.4, 21)
# veios verticais: ruído esticado no eixo Y, quebrado por ruído comum
veio = vertical_noise(45, 6.0, 31)
quebra = periodic_noise(5.0, 32)
rocha = smoothstep(.58, .80, veio * .66 + quebra * .44)
rocha *= smoothstep(.46, .68, periodic_noise(24, 33))   # falhas grandes, não pontinhos

# cor da mata: verde escuro com variação
verde = mix((0.115, 0.150, 0.095), (0.235, 0.290, 0.165), smoothstep(.2, .85, mata))
verde = blend(verde, (0.075, 0.105, 0.065), smoothstep(.55, .95, copas) * .55)
verde = blend(verde, (0.31, 0.35, 0.21), smoothstep(.72, 1.0, mata) * .28)

# rocha: cinza-esverdeada, com juntas escuras
pedra = mix((0.27, 0.28, 0.24), (0.44, 0.44, 0.37), smoothstep(.15, .85, quebra))
pedra = blend(pedra, (0.20, 0.22, 0.19), smoothstep(.62, .9, copas) * .5)
img = verde * (1 - rocha[..., None] * .78) + pedra * (rocha[..., None] * .78)

# poeira/atmosfera: leve clareada nos vales (parte de baixo do tile)
ygrad = np.linspace(0, 1, SIZE)[:, None, None]
img = img * (0.90 + 0.16 * ygrad)
# grão fino para o GLB não achatar
img += rng.normal(0, .012, img.shape[:2])[..., None]

img = np.clip(img, 0, 1)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
Image.fromarray((img * 255).astype(np.uint8), "RGB").save(OUT)
print("ok", OUT, os.path.getsize(OUT), "bytes")
