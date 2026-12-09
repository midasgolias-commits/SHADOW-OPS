"""Generate tattoo decal PNGs (white art on transparent) for the skin splat."""
import math, random
from PIL import Image, ImageDraw, ImageFont

OUT = r"C:\Users\Coutinho\Documents\Projeto Padrão\SHADOW-OPS\assets\characters\urban"
FONT_SCRIPT = r"C:\Windows\Fonts\segoescb.ttf"
FONT_GOTH = r"C:\Users\Coutinho\AppData\Local\Temp\opencode\UnifrakturCook-Bold.ttf"
WHITE = (255, 255, 255, 255)

def star(draw, cx, cy, r, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.50
        a = rot + i * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(pts, fill=WHITE)

def thug():
    W, H = 1280, 460
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_SCRIPT, 170)
    txt = "THUG LIFE"
    bb = d.textbbox((0, 0), txt, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - tw) / 2 - 70, (H - th) / 2 - bb[1] - 20), txt, font=f, fill=WHITE)
    star(d, 1160, H / 2 - 30, 78, rot=-math.pi / 2 + 0.15)
    star(d, 70, 70, 26); star(d, 118, 120, 16); star(d, 1150, 360, 22)
    img.save(OUT + r"\decal_thug.png")
    print('thug', img.size)

def stars():
    W, H = 640, 640
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rng = random.Random(7)
    for i in range(8):
        cx = rng.uniform(80, W - 80); cy = rng.uniform(70, H - 70)
        r = rng.uniform(26, 72)
        star(d, cx, cy, r, rot=rng.uniform(-3.3, -2.9))
    img.save(OUT + r"\decal_stars.png")
    print('stars', img.size)

def goth():
    W, H = 1100, 260
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT_GOTH, 190)
    txt = "BORN THUG"
    bb = d.textbbox((0, 0), txt, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((W - tw) / 2, (H - th) / 2 - bb[1] - 10), txt, font=f, fill=WHITE)
    img = img.resize((1024, 242), Image.LANCZOS)
    img.save(OUT + r"\decal_goth.png")
    print('goth', img.size)

def sleeve():
    W, H = 1024, 512
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(0, 0), (W, 0)]
    for i in range(41):
        x = W - i * W / 40
        y = 92 + 16 * math.sin(i * 0.9) + 6 * math.sin(i * 2.3)
        pts.append((x, y))
    d.polygon(pts, fill=WHITE)
    for (yy, amp, wid) in ((150, 12, 18), (205, 18, 14), (300, 10, 12), (420, 14, 16)):
        for off in (-W, 0, W):
            pts = []
            for i in range(81):
                x = off + i * W / 80
                y = yy + amp * math.sin(i * 0.55) + amp * 0.5 * math.sin(i * 1.7)
                pts.append((x, y))
            d.line(pts, fill=WHITE, width=wid, joint='curve')
    for cx, cy, r in ((130, 250, 58), (512, 255, 66), (880, 250, 54)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=15)
        d.ellipse((cx - r * 0.45, cy - r * 0.45, cx + r * 0.45, cy + r * 0.45), outline=WHITE, width=10)
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=WHITE)
        for a in range(8):
            ang = a * math.pi / 4
            d.ellipse((cx + math.cos(ang) * r * 0.75 - 5,
                       cy + math.sin(ang) * r * 0.75 - 5,
                       cx + math.cos(ang) * r * 0.75 + 5,
                       cy + math.sin(ang) * r * 0.75 + 5), fill=WHITE)
    for cx in (320, 700):
        d.polygon([(cx, 210), (cx + 26, 252), (cx, 294), (cx - 26, 252)], outline=WHITE, width=10)
    for off in (-W, 0, W):
        pts = []
        for i in range(21):
            x = off + i * W / 20
            y = 340 + (28 if i % 2 else -28)
            pts.append((x, y))
        d.line(pts, fill=WHITE, width=9, joint='curve')
    for cx, r in ((120, 20), (240, 28), (360, 16), (700, 22), (930, 26)):
        star(d, cx, 465, r)
    img.save(OUT + r"\decal_sleeve.png")
    print('sleeve', img.size)

thug(); stars(); goth(); sleeve()
