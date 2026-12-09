"""Gera placas de loja para o mapa FAVELA."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "maps", "favela", "tex")
os.makedirs(OUT, exist_ok=True)

SIGNS = [
    ("PADARIA", "#F2E8D0", "#7A2E1E", "#C0392B"),
    ("BAR DO ZÉ", "#1B1B1B", "#F2C14E", "#C0392B"),
    ("MERCADINHO", "#F2C14E", "#1B1B1B", "#2E86AB"),
    ("LANCHONETE", "#C0392B", "#F7F1E1", "#F2C14E"),
    ("AÇOUGUE", "#F7F1E1", "#7A2E1E", "#C0392B"),
    ("SALÃO", "#D8A7A0", "#4A2A2A", "#F2C14E"),
    ("OFICINA", "#2E86AB", "#F7F1E1", "#1B1B1B"),
    ("FARMÁCIA", "#F7F1E1", "#2E7D4F", "#C0392B"),
    ("BEBIDAS", "#F2C14E", "#1B1B1B", "#2E86AB"),
    ("CASA DA VÓ", "#5A8F4E", "#F7F1E1", "#F2C14E"),
    ("HORTIFRUTI", "#F2E8D0", "#2E7D4F", "#F2C14E"),
    ("TABACARIA", "#1B1B1B", "#F2C14E", "#F7F1E1"),
    ("VENDE-SE", "#F7F1E1", "#7A2E1E", "#C0392B"),
]

FONTS = [r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\arialbd.ttf"]


def font(size):
    for p in FONTS:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


for i, (text, bg, fg, border) in enumerate(SIGNS, 1):
    W, H = 512, 128
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)
    d.rectangle((4, 4, W - 5, H - 5), outline=border, width=6)
    f = font(62)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - tw) / 2 - bb[0], (H - th) / 2 - bb[1]), text, font=f, fill=fg)
    img.save(os.path.join(OUT, f"sign_{i}.png"))

print("placas ok")
