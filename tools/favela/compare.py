"""Monta pranchas de comparação render x referência.

Uso (fora do Blender):
  python tools/favela/compare.py --render renders/favela/prev_street.png \
      --refs SUG:1,60,120 DXD:1,60,120 PENHA:1,60,120 \
      --out renders/favela/compare_street.jpg

  # uma folha inteira (contact sheet) também funciona como caminho
  python tools/favela/compare.py --render ... --refs ../refs-shadowops/sheets/SUG/sheet_01.jpg
"""
import argparse
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SHEETS = os.path.abspath(os.path.join(ROOT, "..", "refs-shadowops", "sheets"))


def font(size):
    for p in (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def resolve_ref(spec):
    """Aceita caminho, 'SUG' ou 'SUG:1,60,120'."""
    if os.path.exists(spec):
        return [spec]
    m = re.match(r"^([A-Za-z0-9_-]+)(?::([0-9,\s]+))?$", spec)
    if not m:
        raise SystemExit(f"referência não encontrada: {spec}")
    sheet, idx = m.group(1), m.group(2)
    frames = os.path.join(SHEETS, sheet, "frames")
    if not os.path.isdir(frames):
        raise SystemExit(f"pasta de frames não encontrada: {frames}")
    files = sorted(f for f in os.listdir(frames) if f.lower().endswith(".jpg"))
    if not files:
        raise SystemExit(f"sem frames em {frames}")
    if idx:
        nums = [int(x) for x in idx.replace(" ", "").split(",") if x]
    else:
        nums = [1, len(files) // 2, len(files)]
    out = []
    for n in nums:
        n = max(1, min(len(files), n))
        out.append(os.path.join(frames, f"f_{n:05d}.jpg"))
    return out


def fit(im, w):
    h = max(1, int(im.height * w / im.width))
    return im.resize((w, h), Image.LANCZOS)


def label(draw, xy, text, fnt, fill=(235, 235, 235)):
    draw.text(xy, text, font=fnt, fill=fill)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", nargs="+", required=True)
    ap.add_argument("--refs", nargs="+", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, "renders", "favela",
                                                 "compare_board.jpg"))
    ap.add_argument("--width", type=int, default=1100)
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--gap", type=int, default=10)
    ap.add_argument("--margin", type=int, default=18)
    ap.add_argument("--ref-width", type=int, default=0,
                    help="largura de cada referência (0 = automático)")
    args = ap.parse_args()

    refs = []
    for spec in args.refs:
        refs.extend(resolve_ref(spec))
    renders = [p for p in args.render if os.path.exists(p)]
    if not renders:
        raise SystemExit("nenhum render encontrado")

    W = args.width
    gap, margin = args.gap, args.margin
    f_title = font(22)
    f_label = font(16)
    f_small = font(14)

    # seções
    render_imgs = []
    for p in renders:
        im = Image.open(p).convert("RGB")
        im = fit(im, W - margin * 2)
        render_imgs.append((p, im))
    ref_w = args.ref_width or (W - margin * 2 - gap * (args.cols - 1)) // args.cols
    ref_imgs = []
    for p in refs:
        im = Image.open(p).convert("RGB")
        im = fit(im, ref_w)
        ref_imgs.append((p, im))

    head = 34
    render_h = sum(head + im.height + gap for _, im in render_imgs)
    rows = (len(ref_imgs) + args.cols - 1) // args.cols
    # altura da linha = maior imagem da linha
    ref_h = 0
    for r in range(rows):
        chunk = ref_imgs[r * args.cols:(r + 1) * args.cols]
        ref_h += head + max(im.height for _, im in chunk) + gap
    H = margin * 2 + render_h + 18 + ref_h
    canvas = Image.new("RGB", (W, H), (24, 24, 26))
    d = ImageDraw.Draw(canvas)

    y = margin
    label(d, (margin, y - 2), "RENDERS SHADOW OPS · FAVELA", f_title,
          (255, 255, 255))
    y += head
    for p, im in render_imgs:
        canvas.paste(im, (margin, y))
        d.text((margin, y - 19), os.path.basename(p), font=f_small,
               fill=(200, 200, 200))
        y += im.height + gap

    y += 8
    d.line((margin, y, W - margin, y), fill=(80, 80, 84), width=1)
    y += 10
    label(d, (margin, y), "REFERÊNCIAS (vídeos estudados)", f_title,
          (255, 255, 255))
    y += head

    for r in range(rows):
        chunk = ref_imgs[r * args.cols:(r + 1) * args.cols]
        row_h = max(im.height for _, im in chunk)
        x = margin
        for p, im in chunk:
            canvas.paste(im, (x, y))
            name = os.path.basename(p)
            parent = os.path.basename(os.path.dirname(os.path.dirname(p)))
            d.text((x, y - 19), f"{parent} · {name}", font=f_small,
                   fill=(200, 200, 200))
            x += ref_w + gap
        y += row_h + gap

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    canvas.save(args.out, quality=91)
    print("ok", args.out, canvas.size)


if __name__ == "__main__":
    main()
