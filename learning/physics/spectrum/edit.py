"""Remove the remote-control icon from the EM spectrum poster and translate it to German."""
import sys
import time

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from exemplar import inpaint

SRC, OUT = sys.argv[1], sys.argv[2]

img = cv2.imread(SRC)
orig = img.copy()
H, W = img.shape[:2]
lum = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(int)

FONTS = {
    "narrow_bold": "/usr/share/fonts/opentype/urw-base35/NimbusSansNarrow-Bold.otf",
    "sans": "/usr/share/fonts/opentype/urw-base35/NimbusSans-Regular.otf",
    "title": "/usr/share/fonts/opentype/inter/Inter-Medium.otf",
    "vis": "/usr/share/fonts/truetype/roboto/unhinted/RobotoTTF/Roboto-Medium.ttf",
}


def font_for_cap(name, cap):
    """Return a font whose capital height is `cap` pixels."""
    ref = ImageFont.truetype(FONTS[name], 200)
    b = ref.getbbox("H", anchor="ls")
    ratio = (b[3] - b[1]) / 200
    return ImageFont.truetype(FONTS[name], round(cap / ratio))


def disk(cx, cy, r):
    m = np.zeros((H, W), np.uint8)
    cv2.circle(m, (cx, cy), r, 255, -1)
    return m > 0


def ell(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)


# ---------------------------------------------------------------------------
# Text items: (key, line boxes, predicate, dilation)
# ---------------------------------------------------------------------------
def bright(t):
    return lambda s: s > t


def dark(d):
    return lambda s: s < np.median(s) - d


def text_mask(box, pred):
    x0, y0, x1, y1 = box
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = pred(lum[y0:y1, x0:x1])
    return m


def geom(m):
    ys, xs = np.nonzero(m)
    return (xs.min() + xs.max()) / 2, ys.min()


ICON_CENTERS = [(162, 1066), (410, 1066), (600, 1066), (795, 1066), (1106, 1066),
                (1630, 1066), (1818, 1066), (2040, 1066), (2310, 1066)]

# Remote control icon and its dotted connector
remote = disk(1438, 1068, 92)
poly = np.zeros((H, W), np.uint8)
cv2.fillPoly(poly, [np.array([(1478, 1050), (1545, 1086), (1546, 1150), (1498, 1152),
                              (1460, 1112)])], 255)
remote |= poly > 0
remote &= ~disk(1630, 1066, 90)
conn = np.zeros((H, W), np.uint8)
cv2.rectangle(conn, (1406, 822), (1420, 960), 255, -1)
cv2.rectangle(conn, (1406, 945), (1449, 960), 255, -1)
cv2.rectangle(conn, (1434, 945), (1449, 985), 255, -1)
remote |= conn > 0

jobs = []  # (name, fill mask, wx, wy, half, extra source restriction)

# Title
m = text_mask((110, 105, 850, 245), bright(175))
jobs.append(("title", cv2.dilate(m.astype(np.uint8), ell(8)) > 0, 300, 20, 4, None))
# Atmosphere opaque x3
for cx in (177, 1088, 1989):
    m = text_mask((cx - 95, 378, cx + 95, 432), dark(18))
    jobs.append(("atm", cv2.dilate(m.astype(np.uint8), ell(4)) > 0, 120, 30, 4, None))
for box, d, wx in [((355, 358, 525, 392), 35, 120), ((1305, 350, 1408, 416), 35, 120),
                   ((164, 772, 256, 808), 50, 0)]:
    m = text_mask(box, dark(d))
    jobs.append(("dark", cv2.dilate(m.astype(np.uint8), ell(4)) > 0, wx, 30, 4, None))
label_boxes = [
    (112, 1172, 212, 1204), (356, 1172, 456, 1204), (545, 1172, 655, 1226),
    (718, 1172, 880, 1204), (1035, 1172, 1180, 1226), (1385, 1172, 1490, 1204),
    (1568, 1172, 1696, 1204), (1771, 1172, 1865, 1204), (1967, 1172, 2118, 1204),
    (2242, 1172, 2390, 1204),
]
for b in label_boxes:
    m = text_mask(b, bright(185))
    jobs.append(("label", cv2.dilate(m.astype(np.uint8), ell(7)) > 0, 250, 8, 5, None))
# "visible light": copy only from the same columns of the rainbow bar
m = text_mask((1428, 128, 1490, 378), bright(205))
bar = np.zeros((H, W), bool)
bar[0:470, 1414:1509] = True
jobs.append(("vis", cv2.dilate(m.astype(np.uint8), ell(3)) > 0, 1, 160, 4, bar))
jobs.append(("remote", remote, 300, 10, 6, None))

allfill = np.zeros((H, W), bool)
for j in jobs:
    allfill |= j[1]
excluded = allfill.copy()
for cx, cy in ICON_CENTERS:
    excluded |= disk(cx, cy, 96)
# other dotted connectors near the remote
for x0, y0, x1, y1 in [(1455, 900, 1640, 990), (1095, 880, 1295, 990)]:
    excluded[y0:y1, x0:x1] = True
source_ok = ~excluded

for name, fm, wx, wy, half, restrict in jobs:
    t = time.time()
    so = source_ok & restrict if restrict is not None else source_ok
    if wx == 0:
        img[:] = cv2.inpaint(img, fm.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)
    else:
        inpaint(img, fm, so, half=half, wx=wx, wy=wy)
    print(f"{name}: {fm.sum()} px in {time.time() - t:.1f}s", flush=True)

# Black band: blank the band names
for x0, x1 in [(272, 432), (805, 958), (1275, 1384), (1522, 1658), (1920, 2012),
               (2264, 2448)]:
    img[723:750, x0:x1] = 0

# ---------------------------------------------------------------------------
# Move the eye icon directly under the visible-light bar (no kink in its line)
# ---------------------------------------------------------------------------
EYE_OLD, EYE_NEW, EYE_R = (1630, 1066), (1462, 1066), 85
# 1. erase the old horizontal segment and the old vertical drop to the eye
line = np.zeros((H, W), np.uint8)
cv2.rectangle(line, (1467, 947), (1636, 958), 255, -1)
cv2.rectangle(line, (1624, 947), (1636, 990), 255, -1)
img = cv2.inpaint(img, line, 5, cv2.INPAINT_TELEA)
# 2. fill the old eye position with surrounding landscape
old_eye = disk(*EYE_OLD, 91)
excl = old_eye.copy()
for cx, cy in ICON_CENTERS:
    if (cx, cy) != EYE_OLD:
        excl |= disk(cx, cy, 96)
for x0, y0, x1, y1 in [(1808, 860, 1828, 990), (1095, 880, 1295, 990)]:
    excl[y0:y1, x0:x1] = True
t = time.time()
shifted = img.copy()
ys_, xs_ = np.nonzero(cv2.dilate(old_eye.astype(np.uint8), ell(4)))
shifted[ys_, xs_] = img[ys_, xs_ - 340]
cm = cv2.dilate(old_eye.astype(np.uint8) * 255, ell(2))
bx, by, bw, bh = cv2.boundingRect(cm)
img = cv2.seamlessClone(shifted, img, cm, (bx + bw // 2, by + bh // 2), cv2.NORMAL_CLONE)
print(f"old eye: {old_eye.sum()} px in {time.time() - t:.1f}s", flush=True)
# 3. extend the straight dotted line with copies of an existing dot
dot = orig[939:949, 1457:1468].astype(np.float32)
bg = (orig[939:949, 1451:1455].astype(np.float32).mean(axis=1, keepdims=True)
      + orig[939:949, 1470:1474].astype(np.float32).mean(axis=1, keepdims=True)) / 2
ratio = np.clip(dot / bg, 0, 1)
for dy in (20, 30):
    tgt = img[939 + dy:949 + dy, 1457:1468].astype(np.float32)
    img[939 + dy:949 + dy, 1457:1468] = np.clip(tgt * ratio, 0, 255).astype(np.uint8)
# 4. paste the eye sprite (soft edge) at its new position
yy, xx = np.mgrid[-95:96, -95:96]
alpha = np.clip((EYE_R + 1.5 - np.sqrt(xx ** 2 + yy ** 2)) / 1.5, 0, 1)[..., None]
ox, oy = EYE_OLD
nx, ny = EYE_NEW
sprite = orig[oy - 95:oy + 96, ox - 95:ox + 96].astype(np.float32)
dst = img[ny - 95:ny + 96, nx - 95:nx + 96].astype(np.float32)
img[ny - 95:ny + 96, nx - 95:nx + 96] = (sprite * alpha + dst * (1 - alpha)).astype(np.uint8)

cv2.imwrite(OUT.replace(".png", "_clean.png"), img)

# ---------------------------------------------------------------------------
# Draw German text
# ---------------------------------------------------------------------------
pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert("RGBA")


def draw(text, cx, base, fnt, fill, shadow=False, tracking=0, align="c"):
    global pil
    layer = Image.new("RGBA", pil.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if tracking:
        widths = [fnt.getlength(ch) for ch in text]
        total = sum(widths) + tracking * (len(text) - 1)
        x = cx - total / 2 if align == "c" else cx
        for ch, w in zip(text, widths):
            d.text((x, base), ch, font=fnt, fill=fill, anchor="ls")
            x += w + tracking
    else:
        d.text((cx, base), text, font=fnt, fill=fill, anchor={"c": "ms", "l": "ls", "r": "rs"}[align])
    if shadow:
        a = layer.split()[3]
        sh = Image.new("RGBA", pil.size, (0, 0, 0, 0))
        sh.putalpha(a.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(3))
                    .point(lambda v: min(255, int(v * 1.1))))
        sh = Image.composite(Image.new("RGBA", pil.size, (10, 20, 10, 255)),
                             Image.new("RGBA", pil.size, (0, 0, 0, 0)), sh.split()[3])
        pil = Image.alpha_composite(pil, sh)
    pil = Image.alpha_composite(pil, layer)


# Title: original cap height 40, left edge 121, baselines 162 / 227
ft = font_for_cap("title", 40)
for line, base in [("DAS ELEKTROMAGNETISCHE", 162), ("SPEKTRUM", 227)]:
    draw(line, 120, base, ft, (247, 254, 255), tracking=5, align="l")

# Atmosphere opaque panels
fa = font_for_cap("narrow_bold", 14)
for cx in (177, 1088, 1989):
    draw("Atmosphäre undurchlässig", cx, 399, fa, (140, 166, 182))
    draw("für diese Wellenlängen", cx, 422, fa, (140, 166, 182))

fw = font_for_cap("narrow_bold", 20)
draw("Radiofenster", 440, 383, fw, (39, 95, 118))
draw("Optisches", 1356, 377, fw, (50, 100, 127))
draw("Fenster", 1356, 409, fw, (50, 100, 127))

fm_ = font_for_cap("vis", 17)
draw("(Meter)", 165, 799, fm_, (28, 33, 37), align="l")

# Band names on the black bar
fb = font_for_cap("narrow_bold", 20)
for text, cx in [("Radiowellen", 353), ("Mikrowellen", 881), ("Infrarot", 1329),
                 ("Ultraviolett", 1590), ("Röntgenstrahlen", 1966),
                 ("Gammastrahlen", 2357)]:
    draw(text, cx, 745, fb, (250, 250, 250))

# Icon labels
fl = font_for_cap("narrow_bold", 15)
WHITE = (248, 252, 240)
labels = [
    (["Mittelwellenradio"], 160),
    (["UKW-Radio"], 406),
    (["Handy", "und WLAN"], 600),
    (["Mikrowellenherd"], 799),
    (["Menschliche Körper", "strahlen Wärme ab"], 1107),
    (["Sichtbares Licht"], 1462),
    (["Sonnenbrand"], 1818),
    (["Medizinisches Röntgen"], 2043),
    (["Kernkraft"], 2316),
]
for lines, cx in labels:
    for i, line in enumerate(lines):
        draw(line, cx, 1194 + 24 * i, fl, WHITE, shadow=True)

# Source credit, bottom right
fc = font_for_cap("narrow_bold", 11)
draw("Bildquelle: https://mynasadata.larc.nasa.gov/sites/default/files/2025-09/EMS_Diagram2.jpg",
     2482, 1388, fc, WHITE, shadow=True, align="r")

# "sichtbares Licht" rotated in the rainbow bar
fv = ImageFont.truetype(FONTS["vis"], 36)
txt = "sichtbares Licht"
tw = fv.getlength(txt)
lay = Image.new("RGBA", (int(tw) + 20, 60), (0, 0, 0, 0))
ImageDraw.Draw(lay).text((10, 45), txt, font=fv, fill=(235, 254, 245), anchor="ls")
lay = lay.rotate(90, expand=True)
# baseline of rotated text should sit at x ~ 1474 (original), text ends at y 374
lx = 1474 - 45
ly = 380 - lay.size[1] + 10
full = Image.new("RGBA", pil.size, (0, 0, 0, 0))
full.paste(lay, (lx, ly))
pil = Image.alpha_composite(pil, full)
print("vis text spans y", ly + 10, "to", ly + lay.size[1] - 10)

pil.convert("RGB").save(OUT)
