"""Add a subtle twill weave to the flat denim base color so the jeans read as fabric."""
import numpy as np
from PIL import Image

SRC = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\characters\urban\denim_basecolor.png"
DST = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\characters\urban\denim_basecolor_v2.png"

img = Image.open(SRC).convert("RGB")
a = np.asarray(img).astype(np.float32)
h, w, _ = a.shape
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
mask = a.max(axis=2) > 8.0

# twill: fine diagonal ribs plus a soft woven cross pattern
twill = 0.055 * np.sin(2.0 * np.pi * (xx + yy) / 3.2)
weft = 0.030 * np.sin(2.0 * np.pi * yy / 3.4)
warp = 0.030 * np.sin(2.0 * np.pi * xx / 3.4)
rng = np.random.default_rng(7)
grain = rng.normal(0.0, 0.022, size=(h, w)).astype(np.float32)
mottle = 0.035 * (np.sin(xx / 63.0) * np.sin(yy / 49.0) + 0.6 * np.sin((xx + 2 * yy) / 91.0))
shade = 1.0 + twill + weft + warp + grain + mottle

out = a * shade[..., None]
out *= np.array([0.90, 0.92, 0.96], dtype=np.float32)  # darken, keep it blue
out = np.clip(out, 0.0, 255.0)
out[~mask] = 0.0
Image.fromarray(out.astype(np.uint8)).save(DST)
print("WROTE", DST, Image.open(DST).size)
arr = np.asarray(Image.open(DST))
m = arr.max(axis=2) > 8
print("MEAN", arr[m].mean(axis=0).round(1), "STD", arr[m].std(axis=0).round(1), "COVER", round(m.mean(), 3))
