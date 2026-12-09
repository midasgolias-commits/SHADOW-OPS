"""Recorta a foto renderizada para 360x560 com margem transparente (padrão das fotos da mochila)."""
from PIL import Image

ROOT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS"
SRC = ROOT + r"\renders\characters\urban_black_guy\menu_urban.png"
DST = ROOT + r"\assets\ui\chars\urban.png"

im = Image.open(SRC).convert("RGBA")
alpha = im.getchannel("A")
box = alpha.getbbox()
if not box:
    raise SystemExit("render sem pixels opacos")
x0, y0, x1, y1 = box
w, h = x1 - x0, y1 - y0
pad = int(max(w, h) * .06)

cw, ch = w + pad * 2, h + pad * 2
target = 360 / 560
if cw / ch < target:
    cw = int(ch * target)
else:
    ch = int(cw / target)

cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
left, top = cx - cw // 2, cy - ch // 2
crop = im.crop((left, top, left + cw, top + ch))
out = crop.resize((360, 560), Image.LANCZOS)
out.save(DST, "PNG", optimize=True)
print("foto", DST, out.size, "bbox", box, "crop", (left, top, cw, ch))
