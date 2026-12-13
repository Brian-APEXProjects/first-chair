#!/usr/bin/env python3
"""Paints the app's header art: a ski mountain at first light, trails cut through the trees.
Drawn entirely in code (no photo, no outside artwork), so it is ours to ship.

  python3 tools/render_hero.py [out.jpg]
"""
import math, random, sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2400, 1500
rng = np.random.default_rng(7); random.seed(7)

def noise2(w, h, cell, seed):
    r = np.random.default_rng(seed)
    g = (r.random((max(2, h // cell + 2), max(2, w // cell + 2))) * 255).astype(np.uint8)
    return np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC), dtype=np.float32) / 255

def fbm(w, h, cell, seed, octaves=5):
    out, amp, tot = np.zeros((h, w), np.float32), 1.0, 0.0
    for o in range(octaves):
        out += amp * noise2(w, h, max(2, cell >> o), seed + o * 13); tot += amp; amp *= 0.5
    return out / tot

def ridge(seed, cell, octaves=5): return fbm(W, 4, cell, seed, octaves)[1]
def smooth(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[..., None] if isinstance(t, np.ndarray) and t.ndim == 2 else t)
def col(*c): return np.array(c, np.float32)

Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
HORIZON = 0.56 * H

# ---- sky
stops = [(0.0, col(.07, .11, .28)), (.35, col(.20, .22, .46)), (.62, col(.55, .36, .55)), (.80, col(.93, .52, .45)),
         (.93, col(1.0, .72, .46)), (1.0, col(1.0, .86, .62))]
t = np.clip(Y / HORIZON, 0, 1)
img = np.zeros((H, W, 3), np.float32)
for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
    m = (t >= t0) & (t <= t1)
    k = ((t - t0) / (t1 - t0))[..., None]
    img = np.where(m[..., None], c0 + (c1 - c0) * k, img)
SUNX, SUNY = 0.71 * W, HORIZON - 0.05 * H
d = np.hypot((X - SUNX) / 1.5, Y - SUNY)
img += np.exp(-(d / 420) ** 2)[..., None] * col(.55, .38, .16) + np.exp(-(d / 110) ** 2)[..., None] * col(.6, .5, .3)
# stars, fading toward the light
stars = (rng.random((H, W)) > 0.9994) * np.clip(1 - Y / (0.33 * H), 0, 1) * rng.random((H, W))
img += np.asarray(Image.fromarray((stars * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255 * 2.2
# clouds: long streaks lit from below
cl = np.asarray(Image.fromarray((fbm(W // 6, H // 2, 40, 21) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
band = np.exp(-((Y - 0.33 * H) / (0.13 * H)) ** 2)
cloud = smooth(cl * band, 0.36, 0.60) * 0.85
lit = smooth(Y, 0.15 * H, 0.50 * H)
img = mix(img, mix(col(.42, .30, .50), col(1.0, .62, .50), lit), cloud)

# ---- distant ranges, hazier with distance
for i, (base, amp, cell, c) in enumerate([(0.47, 0.10, 500, col(.62, .47, .62)), (0.51, 0.11, 380, col(.44, .37, .58)), (0.55, 0.10, 300, col(.29, .28, .48))]):
    top = (base - amp * ridge(40 + i * 9, cell)) * H
    m = smooth(Y - top[None, :], 0, 3)
    fade = np.clip((Y - top[None, :]) / (0.2 * H), 0, 1)
    img = mix(img, mix(c, c * 0.82 + col(.20, .12, .10), fade), m)

# ---- the mountain
PX, PY, BASE = 0.40 * W, 0.13 * H, 0.83 * H
jag = (ridge(77, 260, 6) - 0.5)
def flank(px, py, left, right):
    dx = X[0] - px
    return py + np.where(dx < 0, np.abs(dx) ** 0.93 * left, np.abs(dx) ** 0.93 * right)
top = np.minimum(flank(PX, PY, 0.74, 0.66), flank(0.80 * W, 0.33 * H, 0.60, 0.75))
top = top + jag * 150 * np.clip(np.abs(X[0] - PX) / (0.25 * W), 0.25, 1)
mount = smooth(Y - top[None, :], 0, 3)
alt = 1 - (Y - PY) / (BASE - PY)                     # 1 at the summit, 0 at the base
relief = fbm(W, H, 300, 5, 6)
light = np.clip(0.5 + (np.roll(relief, 14, 1) - np.roll(relief, -14, 1)) * 7 + (np.roll(relief, 10, 0) - relief) * 3, 0, 1)
light = np.asarray(Image.fromarray((light * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16)), np.float32) / 255
snowline = smooth(alt + (relief - 0.5) * 0.55 + (light - 0.5) * 0.10, 0.60, 0.76)
SNOW_LIT, SNOW_SHADE = col(1.0, .84, .76), col(.47, .52, .76)
WOOD_LIT, WOOD_SHADE = col(.12, .27, .27), col(.05, .11, .17)
snow = mix(SNOW_SHADE, SNOW_LIT, smooth(light + (X / W - 0.4) * 0.5, 0.25, 0.80))
wood = mix(WOOD_SHADE, WOOD_LIT, light) + (alt[..., None] * col(.10, .07, .12)) * 0.5
img = mix(img, mix(wood, snow, snowline), mount)

# ---- trails: white ribbons from the upper mountain to the base, widening as they come toward us
trail_mask = Image.new("L", (W, H), 0)
td = ImageDraw.Draw(trail_mask)
def ribbon(x0, a0, x1, a1, w0, w1, wig, freq, phase):
    pts_l, pts_r = [], []
    for i in range(61):
        s = i / 60
        a = a0 + (a1 - a0) * s
        y = PY + (1 - a) * (BASE - PY)
        x = (x0 + (x1 - x0) * (s ** 0.9)) * W + wig * W * math.sin(freq * s * math.tau + phase) * math.sin(s * math.pi) ** 0.7
        w = w0 + (w1 - w0) * s ** 1.5
        pts_l.append((x - w / 2, y)); pts_r.append((x + w / 2, y))
    td.polygon(pts_l + pts_r[::-1], fill=255)
TRAILS = [  # x at top, altitude at top, x at bottom, altitude at bottom, widths, wiggle
    (0.400, 0.93, 0.300, 0.02, 10, 120, 0.030, 1.3, 0.4),
    (0.405, 0.90, 0.470, 0.02, 9, 130, 0.022, 1.6, 2.2),
    (0.385, 0.86, 0.175, 0.05, 8, 95, 0.026, 1.2, 4.0),
    (0.425, 0.84, 0.610, 0.03, 8, 105, 0.030, 1.5, 1.0),
    (0.360, 0.72, 0.240, 0.20, 7, 48, 0.020, 1.0, 3.0),
    (0.455, 0.70, 0.540, 0.18, 7, 50, 0.018, 1.2, 5.0),
    (0.330, 0.60, 0.090, 0.08, 7, 80, 0.022, 1.1, 0.0),
    (0.790, 0.66, 0.740, 0.03, 8, 100, 0.024, 1.3, 2.6),
    (0.800, 0.62, 0.900, 0.05, 7, 85, 0.020, 1.4, 4.4),
    (0.560, 0.52, 0.700, 0.22, 6, 44, 0.016, 1.0, 1.7),
]
for tr in TRAILS: ribbon(*tr)
LIFT = [((0.385 * W, BASE - 0.02 * (BASE - PY)), (0.366 * W, PY + 0.36 * (BASE - PY))),
        ((0.705 * W, BASE - 0.03 * (BASE - PY)), (0.790 * W, PY + 0.40 * (BASE - PY)))]
for (bx, by), (tx, ty) in LIFT:                      # the cut under each lift line
    td.polygon([(bx - 16, by), (bx + 16, by), (tx + 3, ty), (tx - 3, ty)], fill=200)
td.ellipse([0.14 * W, BASE - 0.085 * H, 0.98 * W, BASE + 0.10 * H], fill=255)      # base area snowfield
edge = fbm(W, H, 40, 91, 3)
tm = np.asarray(trail_mask.filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
tm = smooth(tm + (edge - 0.5) * 0.5, 0.42, 0.58) * mount
groom = 0.5 + 0.5 * np.sin((X + Y * 0.35) / 5.5)      # faint corduroy
tsnow = mix(col(.60, .65, .86), col(1.0, .91, .85), smooth(light + (X / W - 0.4) * 0.4, 0.15, 0.85)) * (0.97 + 0.03 * groom[..., None])
img = mix(img, tsnow, tm * (1 - snowline * 0.6))

canvas = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
dr = ImageDraw.Draw(canvas)

# ---- forest: tens of thousands of small conifers, bigger as they come toward us
open_ground = np.maximum(tm, snowline)
def tree(d, x, y, h, dark, lit, snowy=0.0):
    w = h * 0.42
    d.polygon([(x - w / 2, y), (x, y - h), (x, y)], fill=dark)
    d.polygon([(x, y), (x, y - h), (x + w / 2, y)], fill=lit)
    if snowy > 0:
        d.polygon([(x - w * 0.16, y - h * 0.62), (x, y - h), (x + w * 0.20, y - h * 0.58), (x, y - h * 0.70)], fill=(236, 226, 232))
pts = []
for _ in range(90000):
    x, y = random.uniform(0, W - 1), random.uniform(PY, BASE + 8)
    if y < top[int(x)] + 4 or open_ground[int(y), int(x)] > 0.35: continue
    pts.append((y, x))
pts.sort()
for y, x in pts:
    a = 1 - (y - PY) / (BASE - PY)
    h = 7 + 34 * (1 - a) ** 1.6 * random.uniform(0.75, 1.25)
    l = float(light[int(y), int(x)])
    g = random.uniform(0.85, 1.15)
    dark = (int(10 * g + 30 * a), int(26 * g + 22 * a), int(34 * g + 40 * a))
    lit = (int((22 + 70 * l) * g + 30 * a), int((52 + 50 * l) * g + 14 * a), int((50 + 26 * l) * g + 30 * a))
    tree(dr, x, y, h, dark, lit, snowy=1.0 if random.random() < max(0.0, (a - 0.12)) * 1.1 else 0.0)

# ---- lifts: towers, cable, chairs
for (bx, by), (tx, ty) in LIFT:
    n = 9
    P = [(bx + (tx - bx) * (i / n), by + (ty - by) * (i / n), 1 - i / n) for i in range(n + 1)]
    for x, y, s in P:
        hgt = 14 + 46 * s
        dr.line([(x, y), (x, y - hgt)], fill=(44, 46, 62), width=max(1, int(1 + 3 * s)))
        dr.line([(x - 3 - 8 * s, y - hgt), (x + 3 + 8 * s, y - hgt)], fill=(30, 32, 44), width=max(2, int(1 + 3 * s)))
    dr.line([(x, y - (14 + 46 * s)) for x, y, s in P], fill=(40, 42, 56), width=2)
    for i in range(n * 2):
        f = (i + 0.5) / (n * 2)
        x, y, s = bx + (tx - bx) * f, by + (ty - by) * f, 1 - f
        yy = y - (14 + 46 * s)
        dr.line([(x, yy), (x, yy + 6 + 12 * s)], fill=(40, 42, 56), width=1)
        dr.rectangle([x - 1 - 4 * s, yy + 6 + 12 * s, x + 1 + 4 * s, yy + 8 + 15 * s], fill=(150, 58, 56))

# ---- base lodge with its lights on
lx, ly = 0.455 * W, BASE - 0.012 * H
dr.polygon([(lx - 78, ly), (lx - 78, ly - 30), (lx - 20, ly - 62), (lx + 40, ly - 30), (lx + 110, ly - 30), (lx + 110, ly)], fill=(52, 34, 40))
dr.polygon([(lx - 88, ly - 28), (lx - 20, ly - 68), (lx + 48, ly - 30), (lx + 118, ly - 32), (lx + 118, ly - 24), (lx + 44, ly - 22), (lx - 20, ly - 56), (lx - 88, ly - 20)], fill=(238, 228, 236))
glow = Image.new("RGB", (W, H), 0); gd = ImageDraw.Draw(glow)
for i in range(7):
    wx = lx - 62 + i * 24
    if 3 <= i <= 3: continue
    dr.rectangle([wx, ly - 20, wx + 11, ly - 8], fill=(255, 214, 130))
    gd.ellipse([wx - 22, ly - 40, wx + 34, ly + 14], fill=(120, 80, 30))
canvas = Image.fromarray(np.clip(np.asarray(canvas, np.float32) + np.asarray(glow.filter(ImageFilter.GaussianBlur(22)), np.float32), 0, 255).astype(np.uint8))

# ---- foreground: a snowy knoll and big pines framing the view
arr = np.asarray(canvas, np.float32) / 255
fg_top = (0.90 + 0.05 * (ridge(123, 900, 3) - 0.5) + 0.035 * ((X[0] / W - 0.5) * 2) ** 2) * H
fgm = smooth(Y - fg_top[None, :], 0, 4)
drift = fbm(W, H, 260, 55, 4)
fsnow = mix(col(.50, .56, .82), col(.99, .90, .86), smooth(drift + (0.5 - (Y - fg_top[None, :]) / (0.25 * H)) * 0.25, 0.35, 0.70))
arr = mix(arr, fsnow, fgm)
canvas = Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)); dr = ImageDraw.Draw(canvas)

def pine(x, y, h):
    tiers = 9
    dr.rectangle([x - h * 0.012, y - h * 0.10, x + h * 0.012, y], fill=(28, 20, 24))
    for i in range(tiers):
        f = i / (tiers - 1)
        ty0 = y - h * 0.06 - f * h * 0.80; th = h * (0.24 - 0.10 * f); tw = h * (0.21 - 0.17 * f)
        sway = random.uniform(-0.04, 0.04) * tw
        dr.polygon([(x - tw + sway, ty0), (x, ty0 - th), (x, ty0 - th * 0.12)], fill=(8, 24, 30))
        dr.polygon([(x, ty0 - th * 0.12), (x, ty0 - th), (x + tw + sway, ty0)], fill=(20, 52, 50))
        dr.polygon([(x + tw * 0.15, ty0 - th * 0.78), (x, ty0 - th), (x - tw * 0.25, ty0 - th * 0.66), (x - tw * 0.72 + sway, ty0 - th * 0.08),
                    (x - tw * 0.30, ty0 - th * 0.34), (x + tw * 0.10, ty0 - th * 0.46), (x + tw * 0.70 + sway, ty0 - th * 0.10)], fill=(244, 232, 236))
        dr.polygon([(x - tw * 0.72 + sway, ty0 - th * 0.08), (x - tw * 0.30, ty0 - th * 0.34), (x - tw * 0.25, ty0 - th * 0.66), (x - tw * 0.05, ty0 - th * 0.5)], fill=(168, 176, 214))
for x, y, h in sorted([(0.035, 0.99, 760), (0.115, 1.00, 560), (0.185, 0.985, 380), (0.975, 1.0, 820), (0.905, 0.99, 520), (0.845, 0.985, 330), (0.255, 0.975, 230), (0.785, 0.975, 210)], key=lambda p: p[2]):
    pine(x * W, y * H, h)

# ---- finish: soften slightly, add grain, gentle vignette
out = np.asarray(canvas.filter(ImageFilter.GaussianBlur(0.9)), np.float32) / 255
out += (rng.random((H, W, 1)).astype(np.float32) - 0.5) * 0.025
v = 1 - 0.22 * (((X / W - 0.5) * 2) ** 2 + ((Y / H - 0.45) * 2) ** 2) / 2
out = np.clip(out * v[..., None], 0, 1)
dest = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "ios/Resources/Assets.xcassets/Hero.imageset/hero.jpg")
dest.parent.mkdir(parents=True, exist_ok=True)
Image.fromarray((out * 255).astype(np.uint8)).resize((1800, 1125), Image.LANCZOS).save(dest, quality=88)
print("wrote", dest)
