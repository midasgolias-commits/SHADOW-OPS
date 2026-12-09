"""Gera variantes tingidas das texturas CC0 e adesivos de grafite para o mapa FAVELA.

Uso:
    python tools/favela/make_tints.py

Entrada : assets/maps/favela/textures/<asset>/{diffuse,normal,rough,ao}.jpg
Saida   : assets/maps/favela/tex/<variante>_{diffuse,normal,rough,ao}.jpg
          assets/maps/favela/tex/graffiti_<n>.png
"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEX = os.path.join(ROOT, "assets", "maps", "favela", "textures")
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")

# variante: (asset base, cor alvo, forca da cor 0..1, contraste)
VARIANTS = {
    "brick_red":        ("brick_wall_001", "#8A5A46", 0.62, 1.05),
    "brick_dark":       ("brick_wall_02",  "#6E4A3C", 0.62, 1.10),
    "plaster_teal":     ("painted_plaster_wall", "#2F8C80", 0.78, 1.00),
    "plaster_green":    ("painted_plaster_wall", "#4F8A3C", 0.78, 1.00),
    "plaster_yellow":   ("painted_plaster_wall", "#D9AC3F", 0.78, 1.00),
    "plaster_pink":     ("painted_plaster_wall", "#D98F8A", 0.72, 1.00),
    "plaster_blue":     ("painted_plaster_wall", "#3F7FA6", 0.78, 1.00),
    "plaster_white":    ("painted_plaster_wall", "#E6E0D0", 0.78, 1.00),
    "plaster_peach":    ("painted_plaster_wall", "#DFA87E", 0.72, 1.00),
    "plaster_terracotta": ("painted_plaster_wall", "#B06A4A", 0.72, 1.02),
    "plaster_gray":     ("painted_plaster_wall", "#A8A49A", 0.72, 1.00),
    "concrete":         ("concrete_wall_006", "#9A9890", 0.35, 1.05),
    "concrete_dark":    ("concrete_wall_006", "#7E7C74", 0.45, 1.10),
    "concrete_light":   ("concrete_block_wall", "#B0ACA2", 0.45, 1.00),
    "cinder_gray":      ("concrete_block_wall_02", "#A8A49A", 0.70, 1.05),
    "cinder_green":     ("concrete_block_wall_02", "#6E8F6A", 0.75, 1.05),
    "roof_rust":        ("corrugated_iron_02", "#8A5A44", 0.55, 1.05),
    "roof_gray":        ("corrugated_iron_03", "#8C8C88", 0.55, 1.00),
    "roof_red":         ("corrugated_iron_02", "#A34E3A", 0.55, 1.05),
    "roof_tile":        ("clay_roof_tiles_02", "#B05A3C", 0.35, 1.05),
    "wood":             ("wood_planks", "#7A5A3E", 0.60, 1.05),
    "wood_dark":        ("wood_planks", "#5A4030", 0.65, 1.10),
    "metal_door_blue":  ("painted_metal_shutter", "#4A7FA5", 0.75, 1.00),
    "metal_door_green": ("painted_metal_shutter", "#4E7A58", 0.75, 1.00),
    "metal_gate":       ("painted_metal_shutter", "#6E7A7A", 0.60, 1.00),
    "asphalt":          ("asphalt_03", "#4A4A48", 0.45, 1.05),
    "dirt":             ("brown_mud_02", "#8B5A3C", 0.45, 1.05),
    "sidewalk":         ("concrete_floor_worn_001", "#8E8A80", 0.52, 1.02),
    "interior_floor":   ("concrete_floor_worn_001", "#8A8070", 0.45, 1.00),
    "roof_water_tank":  ("painted_metal_shutter", "#2E5F8A", 0.85, 1.00),
    "metal_rust":       ("rust_coarse_01", "#8A6A52", 0.55, 1.10),
}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tint(src_path, dst_path, target, strength, contrast):
    im = Image.open(src_path).convert("RGB")
    # luminancia normalizada (media ~0.55) para manter o detalhe da foto
    lum = ImageOps.grayscale(im)
    stat = ImageStat_mean(lum)
    mean = max(12.0, stat)
    px = lum.load()
    w, h = lum.size
    # versao em cor alvo * fator de luz
    out = Image.new("RGB", (w, h))
    op = out.load()
    tr, tg, tb = target
    for y in range(h):
        for x in range(w):
            f = (px[x, y] / mean) ** contrast
            f = max(0.25, min(1.65, f))
            # mistura: parte cor alvo, parte cor original (preserva variacao de tijolo)
            r = tr * f
            g = tg * f
            b = tb * f
            op[x, y] = (
                max(0, min(255, int(r))),
                max(0, min(255, int(g))),
                max(0, min(255, int(b))),
            )
    # mistura com a foto original para nao perder manchas
    mix = Image.blend(im, out, strength)
    # leve dessaturacao e poeira
    gray = ImageOps.grayscale(mix).convert("RGB")
    mix = Image.blend(mix, gray, 0.05)
    mix.save(dst_path, quality=84, optimize=True)


def ImageStat_mean(img):
    # media simples sem depender de ImageStat
    hist = img.histogram()
    total = sum(hist)
    if not total:
        return 128.0
    return sum(i * v for i, v in enumerate(hist)) / total


def main():
    os.makedirs(OUT, exist_ok=True)
    only = [s for s in os.environ.get("TINTS", "").split(",") if s]
    for name, (base, color, strength, contrast) in VARIANTS.items():
        if only and name not in only:
            continue
        src_dir = os.path.join(TEX, base)
        if not os.path.isdir(src_dir):
            print("SKIP", name, "sem", base)
            continue
        src = os.path.join(src_dir, "diffuse.jpg")
        if not os.path.exists(src):
            print("SKIP", name, "sem diffuse")
            continue
        tint(src, os.path.join(OUT, name + "_diffuse.jpg"), hex_rgb(color), strength, contrast)
        for kind in ("normal", "rough", "ao"):
            s = os.path.join(src_dir, kind + ".jpg")
            if os.path.exists(s):
                d = os.path.join(OUT, name + "_" + kind + ".jpg")
                if not os.path.exists(d):
                    Image.open(s).save(d, quality=82, optimize=True)
        print("ok", name)
    make_graffiti()


# ---------------------------------------------------------------- grafite
FONT_CANDIDATES = [
    r"C:\Windows\Fonts\ariblk.ttf",
    r"C:\Windows\Fonts\impact.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]

TAGS = [
    ("KZ", "#A83228"), ("MVR", "#20201E"), ("TX9", "#2E6E8A"),
    ("PIR", "#4E7A48"), ("ZKO", "#C79A3E"), ("RDO", "#E8E0CE"),
]


def load_font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_graffiti():
    """Pixação suja: letras tortas, spray e escorrido (não é letreiro)."""
    import random
    W, H = 1024, 512
    for i, (text, color_hex) in enumerate(TAGS, 1):
        rnd = random.Random(i * 131)
        col = hex_rgb(color_hex)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        font = load_font(300)
        widths = [d.textlength(ch, font=font) for ch in text]
        total = sum(widths) + 24 * (len(text) - 1)
        x = (W - total) / 2
        base_y = H * 0.54
        for ch, cw in zip(text, widths):
            cx = x + cw / 2
            cy = base_y + rnd.randint(-22, 22)
            # halo de spray
            for _ in range(8):
                d.text((cx + rnd.randint(-10, 10), cy + rnd.randint(-10, 10)), ch,
                       font=font, anchor="mm", fill=col + (rnd.randint(18, 46),),
                       stroke_width=rnd.randint(10, 22), stroke_fill=col + (30,))
            d.text((cx, cy), ch, font=font, anchor="mm", fill=col + (238,),
                   stroke_width=7, stroke_fill=col + (205,))
            x += cw + 24
        # respingos
        for _ in range(520):
            px, py = rnd.randint(0, W - 1), rnd.randint(0, H - 1)
            r = rnd.randint(1, 5)
            d.ellipse((px, py, px + r, py + r),
                      fill=col + (rnd.randint(40, 170),))
        # escorridos
        for _ in range(18):
            px = rnd.randint(40, W - 40)
            py = rnd.randint(80, H - 120)
            d.line((px, py, px + rnd.randint(-4, 4), py + rnd.randint(30, 130)),
                   fill=col + (rnd.randint(50, 120),), width=rnd.randint(2, 5))
        # riscos e setas
        for _ in range(12):
            x0, y0 = rnd.randint(0, W), rnd.randint(0, H)
            d.line((x0, y0, x0 + rnd.randint(-160, 160),
                    y0 + rnd.randint(-50, 50)),
                   fill=col + (rnd.randint(25, 70),), width=rnd.randint(1, 4))
        img = img.filter(ImageFilter.GaussianBlur(0.6))
        img.save(os.path.join(OUT, f"graffiti_{i}.png"))
    print("grafite ok")


if __name__ == "__main__":
    main()
