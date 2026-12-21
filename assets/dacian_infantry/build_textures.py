# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Procedural 1024 px sheet for the Dacian infantry (body, cloak, shield, sica, cap). The images are CC BY-SA 3.0.
Layout (pixels, y down) must match UV in build.py:  python build_textures.py"""
import pathlib
import numpy as np
from PIL import Image
H = pathlib.Path(__file__).parent; N = 1024; rng = np.random.default_rng(87)
rgb, hgt, spec, alpha = np.zeros((N, N, 3)), np.full((N, N), .5), np.full((N, N), .03), np.ones((N, N))


def noise(h, w, b=2.0, sx=1.0, sy=1.0):
    fy, fx = np.fft.fftfreq(h)[:, None] * h * sy, np.fft.rfftfreq(w)[None] * w * sx; f = np.hypot(fy, fx); f[0, 0] = 1; a = f ** (-b / 2); a[0, 0] = 0
    n = np.fft.irfft2(a * np.exp(2j * np.pi * rng.random(f.shape)), (h, w)); return np.clip((n - n.mean()) / (6 * n.std()) + .5, 0, 1)
def area(x0, y0, x1, y1): h, w = y1 - y0, x1 - x0; y, x = np.mgrid[0:h, 0:w]; return slice(y0, y1), slice(x0, x1), h, w, y, x
def cloth(h, w, col, y, x, fold=1.0, sx=1.0, sy=8.0):
    weave = .5 + .25 * np.sin(x * np.pi / 1.5) + .25 * np.sin(y * np.pi / 1.5); f = noise(h, w, 2.6, .7 / sx, sy * .55); g = noise(h, w, 1.1)
    s = 1 + fold * (f - .5) * .95 + (g - .5) * .22 + (weave - .5) * .10; return np.array(col, float) * s[..., None], .5 + (f - .5) * .8 + (weave - .5) * .12
def zig(v, x, p, a, b): z = np.abs(x % p - p / 2) / (p / 2); return (v > a) & (v < a + (b - a) * (.1 + .9 * z))


# --- tunic 0..512 x 0..512 : v runs from the collar (top) to the hem (bottom); u = around, seam at the back, front centre at 256
ys, xs, h, w, y, x = area(0, 0, 512, 512); c, k = cloth(h, w, (186, 168, 134), y, x, 1.0); belt = (y > 278) & (y < 306)
sh = np.ones((h, w)); sh *= 1 - .38 * np.exp(-((y - 318) / 16.) ** 2) - .22 * np.exp(-((y - 268) / 14.) ** 2) - .25 * np.clip((y - 490) / 40, 0, 1); side = np.abs(((x + 128) % 256) - 128) / 128.; sh *= .86 + .14 * np.minimum(1, side * 2.2)
gather = (y > 306); c *= np.where(gather, 1 + .17 * np.sin(x * 2 * np.pi / 37 + 5 * noise(h, w, 2.8, 1, 5)) * np.clip((y - 306) / 40, 0, 1), 1)[..., None]; c *= sh[..., None]
trim = (y > 474) & (y < 504); c[trim] = np.array([196, 190, 178]) * (.85 + .3 * noise(h, w, 1.2)[trim])[:, None]; a = np.ones((h, w)); a[trim] = 0; z = zig(y, x, 32, 480, 499) & trim; a[z] = 1; c[z] = np.array([206, 192, 160]) * .95
nk = (y < 12); a[nk] = 0; c[nk] = (180, 175, 165); slit = (np.abs(x - 256) < 3) & (y < 74); c[slit] *= .45
c[belt] = np.array([78, 50, 30]) * (.75 + .5 * noise(h, w, 1.4)[belt])[:, None]; ed = belt & ((y < 281) | (y > 302)); c[ed] *= .55; st = belt & (np.hypot((x % 26) - 13, y - 292) < 3.6); c[st] = (150, 146, 140); bk = belt & (np.abs(x - 256) < 17); c[bk] = np.array([148, 140, 126]) * (.8 + .4 * noise(h, w, 1.0)[bk])[:, None]
rgb[ys, xs], alpha[ys, xs], hgt[ys, xs] = c, a, np.where(belt, .75, k); spec[ys, xs] = np.where(bk | st, .5, np.where(belt, .12, .02))
# --- sleeve 512..768 x 0..512 : shoulder at the top, cuff at the bottom
ys, xs, h, w, y, x = area(512, 0, 768, 512); c, k = cloth(h, w, (182, 164, 130), y, x, 1.1, 1.4, 5); c *= (1 - .3 * np.exp(-((y - 270) / 26.) ** 2) - .3 * np.clip((60 - y) / 60, 0, 1))[..., None]; a = np.ones((h, w)); cu = (y > 462) & (y < 500); a[cu] = 0; c[cu] = (190, 184, 172); z = zig(y, x, 32, 468, 494) & cu; a[z] = 1; c[z] = (200, 186, 154)
rgb[ys, xs], alpha[ys, xs], hgt[ys, xs] = c, a, k
# --- trousers 768..1024 x 0..512 : brown wool, gathered and tied at the ankle
ys, xs, h, w, y, x = area(768, 0, 1024, 512); c, k = cloth(h, w, (112, 86, 62), y, x, 1.35, 1.2, 6); c *= (.62 + .38 * np.clip(y / 150, 0, 1) - .22 * np.exp(-((y - 272) / 24.) ** 2))[..., None]; g = y > 420; c *= np.where(g, 1 + .22 * np.sin(x * 2 * np.pi / 21), 1)[..., None]; t = (y > 472) & (((y + x // 5) // 7) % 2 == 0); c[y > 472] *= .7; c[t] = (134, 104, 70)
rgb[ys, xs], hgt[ys, xs] = c, k
# --- cloak 0..512 x 512..1024 : heavy wool, player colour, plain woven border, fringe
ys, xs, h, w, y, x = area(0, 512, 512, 1024); c, k = cloth(h, w, (205, 200, 192), y, x, 1.25, .8, 9); c *= (.72 + .28 * np.clip(y / 90, 0, 1))[..., None]; a = np.zeros((h, w)); bd = (y > 452) & (y < 482); a[bd] = 1; c[bd] = np.array([176, 154, 116]) * (.8 + .4 * noise(h, w, 1.2)[bd])[:, None]; z = zig(y, x, 34, 456, 478); a[z] = 0; c[z] = (190, 186, 178)
fr = y > 490; a[fr] = 1; c[fr] = np.array([150, 130, 98]) * np.where((x[fr] // 4) % 2, 1.1, .5)[:, None]; rgb[ys, xs], alpha[ys, xs], hgt[ys, xs] = c, a, k
# --- shield front 512..768 x 512..1024 : painted planks inside an iron-bound rim (planar projection of an oval)
ys, xs, h, w, y, x = area(512, 512, 768, 1024); u, v = (x + .5 - 128) / 124., (y + .5 - 256) / 250.; r = np.hypot(u, v); th = np.arctan2(v * 250, u * 124); g = noise(h, w, 1.5, 1, 14 / 1.0); wear = noise(h, w, 1.3); base = np.array([198, 192, 182.]) * (.72 + .5 * g)[..., None]; base[(x % 43) < 2] *= .55; a = np.zeros((h, w)); cream = np.array([232, 214, 172.])
ring = lambda q, e: np.abs(r - q) < e; pts = np.abs(((th / (2 * np.pi) * 28) % 1) - .5) * 2; m = ring(.79, .02) | ((r > .80) & (r < .80 + .10 * (1 - pts))); X, Y = x - 128, y - 256
for sy in (-1, 1): d = np.hypot(X, Y - sy * 142); m |= (np.abs(d - 29) < 4.5) | ((d < 25) & ((np.abs(X) < 4) | (np.abs(Y - sy * 142) < 4))); 
for s in (-1, 1):
    d1, d2 = np.hypot(X - s * 62, Y), np.hypot(X - s * 73, Y); m |= (d1 < 28) & (d2 > 25)
a[m] = 1; base[m] = (cream * (.72 + .5 * g)[..., None])[m]; chip = (wear > .74) & (r < .9); a[chip] = 1; base[chip] = np.array([126, 94, 62]) * (.7 + .6 * g)[chip][:, None]; rim = r > .925; a[rim] = 1; base[rim] = np.array([92, 86, 80]) * (.7 + .6 * wear)[rim][:, None]; s = np.where(rim, .4, .05)
rgb[ys, xs], alpha[ys, xs], hgt[ys, xs], spec[ys, xs] = base, a, np.where(rim, .8, .5 + (g - .5) * .3), s
# --- 128 px cells at 768..1024 x 512..1024
def cell(i, j): return area(768 + 128 * i, 512 + 128 * j, 896 + 128 * i, 640 + 128 * j)
def fill(i, j, col, n=.4, sp=.03, sx=1, sy=1, beta=1.5):
    ys, xs, h, w, y, x = cell(i, j); q = noise(h, w, beta, sx, sy); rgb[ys, xs] = np.array(col, float) * (1 + n * 2 * (q - .5))[..., None]; hgt[ys, xs] = .5 + (q - .5) * .5; spec[ys, xs] = sp; return ys, xs, h, w, y, x, q
fill(0, 0, (188, 138, 104), .16, .06, beta=2.2); ys, xs, h, w, y, x, q = fill(1, 0, (92, 62, 40), .5, .07); rgb[ys, xs] *= np.where((np.abs(x - 64) < 3) | ((y % 22) < 3), .55, 1)[..., None]                       # skin, shoe
fill(0, 1, (142, 122, 96), .35, .02, beta=1.2); ys, xs, h, w, y, x, q = fill(1, 1, (118, 88, 58), .5, .04, 1, 12); rgb[ys, xs] *= np.where((x % 32) < 2, .5, 1)[..., None]                                   # felt cap, shield back
ys, xs, h, w, y, x, q = fill(0, 2, (150, 150, 152), .3, .75, 1, 9); rgb[ys, xs] = np.where((x < 34)[..., None], rgb[ys, xs] * 1.28, np.where((np.abs(x - 84) < 5)[..., None], rgb[ys, xs] * .72, rgb[ys, xs])); fill(1, 2, (104, 70, 42), .5, .06, 1, 10)      # blade (edge at low u), grip wood
fill(0, 3, (112, 106, 100), .5, .55, beta=1.7); fill(1, 3, (170, 122, 62), .3, .7)                                                                                                                      # iron boss, bronze
rgb = np.clip(rgb, 0, 255); gy, gx = np.gradient(hgt * 5); n = np.dstack([-gx, gy, np.ones_like(hgt)]); n /= np.linalg.norm(n, axis=2, keepdims=True); out = H / "textures"; out.mkdir(exist_ok=True)
Image.fromarray(np.dstack([rgb, alpha * 255]).astype("u1")).save(out / "dac_infantry.png", optimize=True)
Image.fromarray(np.dstack([n * 127.5 + 127.5, hgt * 255]).clip(0, 255).astype("u1")).resize((512, 512), Image.LANCZOS).save(out / "dac_infantry_norm.png", optimize=True)
Image.fromarray((np.repeat(spec[..., None], 3, 2) * 255).astype("u1")).resize((512, 512), Image.LANCZOS).save(out / "dac_infantry_spec.png", optimize=True)
# second colourway: walnut-dyed tunic, undyed trousers (same sheet otherwise)
b = rgb.copy(); cl = alpha > .5; t = np.zeros((N, N), bool); t[12:474, :512] = True; t[278:306, :512] = False; t[:462, 512:768] = True; b[t & cl] *= np.array([.66, .56, .50]); q = np.zeros((N, N), bool); q[:472, 768:] = True; b[q] = np.clip(b[q] * np.array([1.42, 1.62, 1.85]), 0, 255)
Image.fromarray(np.dstack([b, alpha * 255]).clip(0, 255).astype("u1")).save(out / "dac_infantry_b.png", optimize=True)
