"""Empacota cartazes, placas, grafites e tags num unico atlas.

O mapa usava um material por decalque (~30 draw calls). O atlas mantem a
variedade e reduz tudo a um material; o UV de cada quad e remapeado em
core.Batch.add_quad().
"""
import glob
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TEX = os.path.join(ROOT, "assets", "maps", "favela", "tex")

COLS, ROWS = 6, 5
W = H = 2048
CW, CH = W // COLS, H // ROWS
PAD = 4

names = []
for pat in ("graffiti_*.png", "sign_*.png", "poster_*.png",
            "tag_*.png", "menu_*.png"):
    for p in sorted(glob.glob(os.path.join(TEX, pat))):
        if p.endswith("_bleed.png"):
            continue
        names.append(os.path.splitext(os.path.basename(p))[0])
names = sorted(set(names))
if len(names) > COLS * ROWS:
    raise SystemExit(f"atlas cheio: {len(names)} > {COLS * ROWS}")

atlas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
rects = {}
for i, name in enumerate(names):
    im = Image.open(os.path.join(TEX, name + ".png")).convert("RGBA")
    maxw, maxh = CW - 2 * PAD, CH - 2 * PAD
    scale = min(maxw / im.width, maxh / im.height, 1.0)
    nw = max(1, int(round(im.width * scale)))
    nh = max(1, int(round(im.height * scale)))
    im = im.resize((nw, nh), Image.LANCZOS)
    col, row = i % COLS, i // COLS
    x = col * CW + (CW - nw) // 2
    y = row * CH + (CH - nh) // 2
    atlas.alpha_composite(im, (x, y))
    rects[name] = [round(x / W, 6), round(1 - (y + nh) / H, 6),
                   round((x + nw) / W, 6), round(1 - y / H, 6)]

out_png = os.path.join(TEX, "decal_atlas.png")
out_json = os.path.join(TEX, "decal_atlas.json")
atlas.save(out_png, optimize=True)
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(rects, f, indent=1, ensure_ascii=False)
print("atlas", out_png, atlas.size, "tiles", len(rects))
