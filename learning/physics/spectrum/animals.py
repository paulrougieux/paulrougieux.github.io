"""Add whales and other animals to the Raincoast animal hearing-range chart."""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

SRC, OUT = sys.argv[1], sys.argv[2]
S = 2  # output scale

src = Image.open(SRC).convert("RGB")
W0, H0 = src.size
a = np.asarray(src).astype(int)
BAR = tuple(int(v) for v in np.median(a[543:561, 420:470].reshape(-1, 3), axis=0))
TXT = (30, 28, 24)
print("bar colour", BAR)

ROW = 68
CUT = 572  # rows below this (the zone captions) are moved down
FOOT = 10  # extra room for source lines

NEW = [  # label, low Hz, high Hz, icon
    ("Humpback whale", 80, 22000, "humpback"),
    ("Blue whale & fin whale*", 7, 36000, "bluewhale"),
    ("Alligator", 100, 8000, "croc"),
    ("Chicken (bird)", 9, 7200, "chicken"),
    ("Bullfrog (frogs & toads)", 100, 3000, "frog"),
    ("Wax moth (insect)", 10000, 300000, "moth"),
]
H1 = H0 + ROW * len(NEW) + FOOT

# ---------------------------------------------------------------------------
# Extend the canvas: top part, repeated background row, moved bottom part
# ---------------------------------------------------------------------------
canvas = Image.new("RGB", (W0, H1))
canvas.paste(src.crop((0, 0, W0, CUT)), (0, 0))
row = src.crop((0, CUT, W0, CUT + 1))
for y in range(CUT, H1):
    canvas.paste(row, (0, y))
shift = ROW * len(NEW)
canvas.paste(src.crop((0, CUT, W0, H0)), (0, CUT + shift))
canvas = canvas.resize((W0 * S, H1 * S), Image.LANCZOS)
draw = ImageDraw.Draw(canvas)


def X(f):
    """Pixel position (original scale) of frequency f, fitted to the chart."""
    return 170 + (np.log10(f) - np.log10(20)) * (520 - 170) / 3


INTER = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
INTER_M = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
f_label = ImageFont.truetype(INTER, 17 * S)
f_bar = ImageFont.truetype(INTER_M, 13 * S)
f_small = ImageFont.truetype(INTER, 9 * S)


# ---------------------------------------------------------------------------
# Silhouettes (drawn large, then scaled down for anti-aliasing)
# ---------------------------------------------------------------------------
def chaikin(pts, n=4):
    pts = np.asarray(pts, float)
    for _ in range(n):
        q = 0.75 * pts + 0.25 * np.roll(pts, -1, axis=0)
        r = 0.25 * pts + 0.75 * np.roll(pts, -1, axis=0)
        pts = np.empty((2 * len(q), 2))
        pts[0::2], pts[1::2] = q, r
    return [tuple(p) for p in pts]


def shape(polys, box, k=8, lines=()):
    w, h = box
    im = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(im)
    for p in polys:
        d.polygon([(x * k, y * k) for x, y in chaikin(p)], fill=255)
    for pts, width in lines:
        pts = [(x * k, y * k) for x, y in pts]
        d.line(pts, fill=255, width=int(width * k), joint="curve")
        for x, y in pts:
            r = width * k / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return im


def humpback():
    body = [(0, 40), (6, 31), (30, 23), (70, 20), (110, 22), (128, 20), (133, 14),
            (140, 24), (165, 32), (184, 38), (204, 22), (198, 41), (205, 60), (184, 46),
            (160, 52), (120, 60), (80, 64), (40, 61), (12, 53)]
    fin = [(45, 56), (62, 57), (98, 88), (92, 90)]
    return shape([body, fin], (210, 95))


def bluewhale():
    body = [(0, 34), (8, 26), (40, 19), (100, 17), (150, 20), (168, 18), (172, 12),
            (176, 22), (200, 31), (216, 34), (234, 18), (226, 37), (235, 56), (216, 41),
            (190, 44), (140, 50), (80, 52), (30, 49), (8, 42)]
    fin = [(50, 48), (62, 49), (78, 60), (73, 61)]
    return shape([body, fin], (238, 64))


def frog():
    body = [(50, 10), (62, 14), (68, 26), (72, 50), (66, 74), (50, 82), (34, 74), (28, 50),
            (32, 26), (38, 14)]
    eyes = [[(35, 12), (41, 6), (47, 12), (41, 18)], [(53, 12), (59, 6), (65, 12), (59, 18)]]
    legs = []
    for s in (1, -1):
        mx = lambda x: 50 + s * (x - 50)  # noqa: E731
        legs.append(([(mx(36), 64), (mx(10), 58), (mx(20), 88), (mx(6), 96)], 7))
        legs.append(([(mx(20), 88), (mx(16), 100)], 3))
        legs.append(([(mx(20), 88), (mx(28), 99)], 3))
        legs.append(([(mx(34), 34), (mx(18), 44), (mx(14), 30)], 5))
        legs.append(([(mx(14), 30), (mx(6), 26)], 2.5))
        legs.append(([(mx(14), 30), (mx(14), 22)], 2.5))
    return shape([body] + eyes, (100, 104), lines=legs)


def alligator():
    body = [(0, 31), (4, 27), (40, 24), (47, 18), (55, 18), (60, 23), (75, 22), (100, 17),
            (140, 19), (180, 25), (222, 31), (180, 33), (140, 37), (100, 39), (70, 37),
            (40, 35), (8, 36)]
    legs = [[(72, 34), (84, 34), (92, 49), (74, 49)], [(128, 35), (142, 35), (152, 50),
                                                       (133, 50)]]
    teeth = [(10, 32), (36, 32)]
    return shape([body] + legs, (225, 54), lines=[(teeth, 1.2)])


def emoji(ch, flip=False):
    em = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    t = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((5, 5), ch, font=em, embedded_color=True)
    m = t.split()[3].point(lambda v: 255 if v > 128 else 0)
    m = m.crop(m.getbbox())
    return ImageOps.mirror(m) if flip else m


def symbola_filled(ch, flip=False):
    sy = ImageFont.truetype("/usr/share/fonts/truetype/ancient-scripts/Symbola_hint.ttf", 300)
    t = Image.new("L", (420, 320), 0)
    ImageDraw.Draw(t).text((10, 0), ch, font=sy, fill=255)
    t = t.crop(t.getbbox())
    t = ImageOps.expand(t, 4, 0)
    # fill the outline: everything not reachable from the border is inside
    inv = t.point(lambda v: 0 if v > 100 else 255)
    ImageDraw.floodfill(inv, (0, 0), 128)
    m = inv.point(lambda v: 0 if v == 128 else 255)
    m = m.crop(m.getbbox())
    return ImageOps.mirror(m) if flip else m


ICONS = {
    "humpback": (humpback(), 100),
    "bluewhale": (bluewhale(), 125),
    "croc": (alligator(), 95),
    "chicken": (emoji("\U0001F413"), 36),
    "frog": (frog(), 40),
    "moth": (emoji("\U0001F98B"), 38),
}


def paste_icon(mask, width, x, y_bottom):
    """Paste a black silhouette `width` px wide (original scale) standing on y_bottom."""
    w = int(width * S)
    h = int(mask.height * w / mask.width)
    m = mask.resize((w, h), Image.LANCZOS)
    canvas.paste((0, 0, 0), (int(x * S), int(y_bottom * S) - h), m)
    return h / S


# ---------------------------------------------------------------------------
# New rows
# ---------------------------------------------------------------------------
for i, (label, lo, hi, icon) in enumerate(NEW):
    y0 = CUT + 4 + ROW * i
    bar_top, bar_h = y0 + 34, 23
    x0, x1 = X(lo), X(hi)
    draw.rectangle((x0 * S, bar_top * S, x1 * S, (bar_top + bar_h) * S), fill=BAR)
    txt = f"{lo:,}-{hi:,} Hz"
    draw.text(((x0 + x1) / 2 * S, (bar_top + bar_h / 2 + 0.5) * S), txt, font=f_bar,
              fill=(255, 255, 255), anchor="mm")
    mask, width = ICONS[icon]
    ix = x0 + 4
    paste_icon(mask, width, ix, bar_top + 2)
    draw.text(((ix + width + 8) * S, (bar_top - 6) * S), label, font=f_label, fill=TXT,
              anchor="ls")

# ---------------------------------------------------------------------------
# Footnote and sources (bottom right)
# ---------------------------------------------------------------------------
lines = [
    "* Estimated from models (no direct hearing tests); generalized baleen-whale range, NOAA NMFS 2024.",
    "Added ranges: Univ. of Queensland/NMMF 2026 (humpback), Higgs et al. 2002 (alligator),",
    "Hill et al. 2014 (chicken), Fay 1988 via LSU (bullfrog), Moir et al. 2013 (wax moth).",
    "Added animals after the ultra-/infrasound diagram by Pierre Mion (ffden-2.phys.uaf.edu).",
    "Source: https://www.raincoast.org/wp-content/uploads/2024/05/animal-frequency-hearing-v1.1-768x690.jpg",
]
yb = H1 - 6
for k, line in enumerate(reversed(lines)):
    draw.text(((W0 - 8) * S, (yb - 12 * k) * S), line, font=f_small, fill=(70, 70, 70),
              anchor="rs")

canvas.save(OUT)
print(canvas.size)
