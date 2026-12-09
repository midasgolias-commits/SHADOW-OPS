"""Gera versões com alpha bleed das texturas recortadas.

O contorno branco nas folhas/hera vem do RGB branco nos pixels transparentes.
Aqui o RGB é "sangrado" para fora da área opaca e as bordas semitransparentes
são misturadas com a cor da folha, sem tocar no alpha original.

Uso:
  python tools/favela/make_alpha_bleed.py
Saída:
  assets/maps/favela/tex/<nome>_bleed.png
"""
import os
import sys

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEX = os.path.join(ROOT, "assets", "maps", "favela", "tex")

# texturas recortadas que sofrem com franja branca
NAMES = ["leaf_palm", "leaf_banana", "leaf_broad", "grass_tuft", "ivy",
         "graffiti_1", "graffiti_2", "graffiti_3", "graffiti_4",
         "poster_1", "poster_2", "poster_3", "poster_4",
         "poster_5", "poster_6", "poster_7", "poster_8",
         "sign_1", "sign_2", "sign_3", "sign_4", "sign_5",
         "sign_6", "sign_7", "sign_8", "sign_9",
         "menu_1", "tag_1", "tag_2"]

# raio do bleed por textura (folhas pequenas pedem menos)
RADIUS = {"ivy": 3, "grass_tuft": 2, "leaf_broad": 4}


def bleed(name):
    src = os.path.join(TEX, name + ".png")
    dst = os.path.join(TEX, name + "_bleed.png")
    if not os.path.exists(src):
        return False
    im = Image.open(src).convert("RGBA")
    radius = RADIUS.get(name, 4)
    alpha = im.getchannel("A")
    # pré-multiplica o RGB pelo alpha antes de borrar (evita puxar o branco)
    r, g, b = im.split()[:3]
    # PIL não tem multiplicação por canal; usa a alpha como máscara
    black = Image.new("L", im.size, 0)
    rp = Image.composite(r, black, alpha)
    gp = Image.composite(g, black, alpha)
    bp = Image.composite(b, black, alpha)
    rp = rp.filter(ImageFilter.GaussianBlur(radius))
    gp = gp.filter(ImageFilter.GaussianBlur(radius))
    bp = bp.filter(ImageFilter.GaussianBlur(radius))
    ab = alpha.filter(ImageFilter.GaussianBlur(radius))
    # desmultiplica: cor = rgb_pre / alpha_borrado
    out = []
    for ch in (rp, gp, bp):
        px = ch.load()
        ap = ab.load()
        res = Image.new("L", im.size, 0)
        rpix = res.load()
        for y in range(im.height):
            for x in range(im.width):
                a = ap[x, y]
                rpix[x, y] = 0 if a < 8 else min(255, int(px[x, y] * 255 / a))
        out.append(res)
    bleed_rgb = Image.merge("RGB", tuple(out))
    # pixels opacos mantêm a cor; bordas e transparência recebem a cor sangrada
    alpha_f = alpha.point(lambda v: v)
    # máscara: 0 onde alpha=255, 255 onde alpha=0
    inv = alpha_f.point(lambda v: 255 - v)
    final_rgb = Image.composite(bleed_rgb, im.convert("RGB"), inv)
    # folhagens: escurece a borda semitransparente e endurece o alpha, para a
    # borda não misturar com o céu claro e virar contorno branco
    if name in ("leaf_palm", "leaf_banana", "leaf_broad", "grass_tuft", "ivy"):
        edge = alpha.point(lambda v: 255 if 0 < v < 250 else 0)
        dark = Image.merge("RGB", tuple(
            ch.point(lambda v: int(v * .55)) for ch in final_rgb.split()))
        final_rgb = Image.composite(dark, final_rgb, edge)
        alpha = alpha.point(lambda v: 255 if v >= 128 else 0)
    final = Image.merge("RGBA", (*final_rgb.split(), alpha))
    final.save(dst)
    print("bleed", name, "->", os.path.basename(dst))
    return True


def main():
    n = 0
    for name in NAMES:
        if bleed(name):
            n += 1
    print(f"ok {n} texturas")


if __name__ == "__main__":
    main()
