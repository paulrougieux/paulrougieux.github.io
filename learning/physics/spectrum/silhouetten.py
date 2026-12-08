"""Vectorise the animal silhouettes of Animal_Hearing_Ranges.png into TikZ pics.

Usage: python silhouetten.py Animal_Hearing_Ranges.png silhouetten.tex [kontrolle.png]

Writes one TikZ pic per animal (``silh/<name>``), anchored at its bottom-left corner
and scaled to fit a box of BOX_W x BOX_H cm, plus a Lua table ``silh_breite`` with the
width of each pic. The sperm whale is not in the PNG and is drawn from a polygon.
Needs numpy, pillow and potracer (pure-Python port of potrace).
"""
import sys
from collections import deque

import numpy as np
import potrace
from PIL import Image, ImageDraw, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
SHEET = sys.argv[3] if len(sys.argv) > 3 else None
BOX_W, BOX_H = 1.5, 0.62  # cm
UP = 2  # upscaling before tracing, for smoother curves

# Crop boxes (x0, y0, x1, y1) in the 1536 x 2216 px PNG
BOXES = {
    "fledermaus": (1252, 300, 1398, 378),
    "delfin": (540, 372, 720, 508),
    "mensch": (340, 385, 455, 568),
    "katze": (1000, 580, 1135, 692),
    "rennmaus": (500, 735, 630, 824),
    "hund": (276, 876, 445, 988),
    "elefant": (98, 1010, 278, 1138),
    "buckelwal": (480, 1146, 690, 1224),
    "blauwal": (236, 1300, 492, 1362),
    "alligator": (500, 1455, 700, 1498),
    "huhn": (258, 1544, 346, 1638),
    "ochsenfrosch": (506, 1684, 596, 1770),
    "wachsmotte": (968, 1834, 1062, 1908),
}


def silhouette_mask(img, box):
    """Black (not navy, not light) pixels of the largest blobs inside box."""
    a = np.asarray(img.crop(box)).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dark = (a.max(axis=2) < 110) & (b - r < 40)
    # connected components; keep blobs of at least 10 % of the largest one
    lab = np.zeros(dark.shape, int)
    sizes = [0]
    h, w = dark.shape
    for y0 in range(h):
        for x0 in range(w):
            if dark[y0, x0] and not lab[y0, x0]:
                n = len(sizes)
                lab[y0, x0] = n
                q, size = deque([(y0, x0)]), 0
                while q:
                    y, x = q.popleft()
                    size += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = y + dy, x + dx
                            if 0 <= yy < h and 0 <= xx < w and dark[yy, xx] and not lab[yy, xx]:
                                lab[yy, xx] = n
                                q.append((yy, xx))
                sizes.append(size)
    keep = [i for i, s in enumerate(sizes) if i and s >= 0.1 * max(sizes)]
    m = np.isin(lab, keep)
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def chaikin(pts, n=4):
    pts = np.asarray(pts, float)
    for _ in range(n):
        q = 0.75 * pts + 0.25 * np.roll(pts, -1, axis=0)
        r = 0.25 * pts + 0.75 * np.roll(pts, -1, axis=0)
        pts = np.empty((2 * len(q), 2))
        pts[0::2], pts[1::2] = q, r
    return [tuple(p) for p in pts]


def pottwal(k=4):
    """Sperm whale, head left: blunt box-shaped head, small hump, knuckled back."""
    body = [(0, 22), (3, 11), (18, 7), (80, 7), (96, 12), (125, 15), (143, 13), (150, 9),
            (157, 14), (167, 17), (177, 20), (187, 25), (198, 30), (208, 32), (228, 15),
            (220, 35), (229, 56), (206, 40), (190, 42), (170, 45), (140, 50), (110, 53),
            (90, 52), (70, 48), (30, 46), (14, 44), (4, 38), (0, 30)]
    fin = [(58, 47), (72, 47), (86, 63), (77, 64)]
    im = Image.new("L", (232 * k, 68 * k), 0)
    d = ImageDraw.Draw(im)
    for p in (body, fin):
        d.polygon([(x * k, y * k) for x, y in chaikin(p)], fill=255)
    m = np.asarray(im) > 127
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def upscale(m, f=UP):
    im = Image.fromarray((m * 255).astype(np.uint8))
    im = im.resize((im.width * f, im.height * f), Image.LANCZOS)
    im = im.filter(ImageFilter.GaussianBlur(f * 0.8))  # smooth the pixel steps
    return np.asarray(im) > 127


def tikz_path(m):
    """Trace mask m and return (TikZ path, width cm, height cm) fitted into the box."""
    h, w = m.shape
    s = min(BOX_W / w, BOX_H / h)
    plist = potrace.Bitmap(~m).trace(  # potracer: False = ink
                                   turdsize=16, alphamax=1.1, opticurve=True,
                                    opttolerance=0.8)

    def P(p):
        return f"({p.x * s:.2f},{(h - p.y) * s:.2f})"

    parts = []
    for curve in plist:
        seg = [P(curve.start_point)]
        for sg in curve:
            if sg.is_corner:
                seg.append(f"--{P(sg.c)}--{P(sg.end_point)}")
            else:
                seg.append(f"..controls{P(sg.c1)}and{P(sg.c2)}..{P(sg.end_point)}")
        parts.append("".join(seg) + "--cycle")
    return "\n    ".join(parts), w * s, h * s


src = Image.open(SRC).convert("RGB")
masks = {name: upscale(silhouette_mask(src, box)) for name, box in BOXES.items()}
masks["pottwal"] = pottwal()

lines = ["% Erzeugt von silhouetten.py aus Animal_Hearing_Ranges.png -- nicht von Hand ändern.",
         "\\tikzset{"]
widths = {}
for name, m in masks.items():
    path, w, h = tikz_path(m)
    widths[name] = w
    lines.append(f"  silh/{name}/.pic={{\\fill[even odd rule,pic actions]\n    {path};}},")
lines.append("}")
lines.append("\\begin{luacode*}")
lines.append("  silh_breite = {")
lines += [f"    {name} = {w:.3f}," for name, w in widths.items()]
lines.append("  }")
lines.append("\\end{luacode*}")
open(OUT, "w").write("\n".join(lines) + "\n")
print(OUT, sum(len(x) for x in lines), "bytes")

if SHEET:  # contact sheet of the masks, for checking
    tiles = [Image.fromarray((~m * 255).astype(np.uint8)).resize(
        (int(m.shape[1] * 120 / max(m.shape)), int(m.shape[0] * 120 / max(m.shape))))
        for m in masks.values()]
    sheet = Image.new("L", (130 * len(tiles), 130), 255)
    for i, t in enumerate(tiles):
        sheet.paste(t, (130 * i + 5, 5))
    sheet.save(SHEET)
