"""Monta as folhas de contato das 14 vistas oficiais e dos 6 interiores."""
import os

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
VIEWS = os.environ.get("FAVELA_VIEWS_DIR") or os.path.join(
    ROOT, "renders", "favela", "views")

EXT = ["street_wide", "beco_up", "beco_mid", "beco_down",
       "plaza", "mirante", "mirante_cristo", "street_bar",
       "externo1_porta", "aerial"]
INT = ["int_sala_beco_esq", "int_bar_beco_dir", "int_sala_terraco2",
       "int_sala_terraco3", "int_sala_externo0", "int_sala_rua2",
       "int_sala_t2dir", "int_sala_externo1", "int_sala_externo2",
       "int_sala_externo5", "int_sala_rua1", "int_cozinha_rua1",
       "int_banheiro_t2dir", "int_quarto_externo2"]


def sheet(names, cols, tile_w, tile_h, out):
    rows = (len(names) + cols - 1) // cols
    label_h = 24
    W = cols * tile_w
    H = rows * (tile_h + label_h)
    canvas = Image.new("RGB", (W, H), (18, 18, 20))
    draw = ImageDraw.Draw(canvas)
    for i, name in enumerate(names):
        path = os.path.join(VIEWS, name + ".png")
        if not os.path.exists(path):
            print("faltando", path)
            continue
        im = Image.open(path).convert("RGB")
        im.thumbnail((tile_w, tile_h), Image.LANCZOS)
        x = (i % cols) * tile_w + (tile_w - im.width) // 2
        y = (i // cols) * (tile_h + label_h) + (tile_h - im.height) // 2
        canvas.paste(im, (x, y))
        ly = (i // cols) * (tile_h + label_h) + tile_h
        draw.rectangle([(i % cols) * tile_w, ly, (i % cols + 1) * tile_w, ly + label_h],
                       fill=(24, 24, 28))
        draw.text(((i % cols) * tile_w + 8, ly + 5), name, fill=(230, 225, 215))
    canvas.save(out, optimize=True)
    print("sheet", os.path.basename(out), canvas.size)


sheet(EXT + INT, 4, 400, 225, os.path.join(VIEWS, "_all_sheet.png"))
sheet(INT, 3, 533, 300, os.path.join(VIEWS, "_int_sheet3.png"))
