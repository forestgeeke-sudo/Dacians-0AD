# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Procedural 1024 px sheet for the Dacian infantry and people (body, cloak, shield, weapons, cap); four sheets share one layout. The images are CC BY-SA 3.0.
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
def bronze():
    """Dark cast bronze: tufts of fur or scales in the upper part, an engraved band with triangles, plain metal with a worn edge below."""
    ys, xs, h, w, y, x, q = fill(1, 3, (132, 96, 54), .30, .55, beta=2.0); rh, sw = 13, 16; r = y // rh; fx = ((x + (r % 2) * sw / 2) % sw) / sw - .5; fy = (y % rh) / rh; tuft = y < 78; e = fy - .95 + 1.5 * np.abs(fx)
    k = np.where(e > 0, .30, .72 + .5 * fy) * np.where(np.abs(fx) < .06, .8, 1); t = np.where(tuft, k, 1.0); hh = np.where(tuft, np.where(e > 0, .2, .45 + .4 * fy), .6)
    band = (y >= 80) & (y < 98); z = zig(y, x, 16, 83, 95); t = np.where(band, np.where(z, .50, 1.22), t); hh = np.where(band, np.where(z, .3, .75), hh); ln = np.isin(y, (79, 80, 97, 98)); t = np.where(ln, .38, t); t = np.where(y > 121, 1.35, t)
    c = rgb[ys, xs] * t[..., None]; low = np.clip(.62 - t, 0, 1)[..., None] * 1.3; rgb[ys, xs] = c * (1 - low) + np.array([58, 74, 60]) * low; hgt[ys, xs] = hh; spec[ys, xs] = np.where(t < .6, .15, .6)
fill(0, 0, (188, 138, 104), .16, .06, beta=2.2); ys, xs, h, w, y, x, q = fill(1, 0, (92, 62, 40), .5, .07); rgb[ys, xs] *= np.where((np.abs(x - 64) < 3) | ((y % 22) < 3), .55, 1)[..., None]                       # skin, shoe
fill(0, 1, (150, 130, 102), .22, .02, beta=2.6); ys, xs, h, w, y, x, q = fill(1, 1, (118, 88, 58), .5, .04, 1, 12); rgb[ys, xs] *= np.where((x % 32) < 2, .5, 1)[..., None]                                   # felt cap, shield back
ys, xs, h, w, y, x, q = fill(0, 2, (150, 150, 152), .3, .75, 1, 9); rgb[ys, xs] = np.where((x < 34)[..., None], rgb[ys, xs] * 1.28, np.where((np.abs(x - 84) < 5)[..., None], rgb[ys, xs] * .72, rgb[ys, xs])); fill(1, 2, (104, 70, 42), .5, .06, 1, 10)      # blade (edge at low u), grip wood
fill(0, 3, (112, 106, 100), .5, .55, beta=1.7); bronze()                                                                                                                      # iron boss, bronze
rgb = np.clip(rgb, 0, 255); gy, gx = np.gradient(hgt * 5); n = np.dstack([-gx, -gy, np.ones_like(hgt)]); n /= np.linalg.norm(n, axis=2, keepdims=True); out = H / "textures"; out.mkdir(exist_ok=True)
Image.fromarray(np.dstack([rgb, alpha * 255]).astype("u1")).save(out / "dac_infantry.png", optimize=True)
Image.fromarray(np.dstack([n * 127.5 + 127.5, hgt * 255]).clip(0, 255).astype("u1")).resize((512, 512), Image.LANCZOS).save(out / "dac_infantry_norm.png", optimize=True)
Image.fromarray((np.repeat(spec[..., None], 3, 2) * 255).astype("u1")).resize((512, 512), Image.LANCZOS).save(out / "dac_infantry_spec.png", optimize=True)
# second colourway: walnut-dyed tunic, undyed trousers (same sheet otherwise)
b = rgb.copy(); cl = alpha > .5; t = np.zeros((N, N), bool); t[12:474, :512] = True; t[278:306, :512] = False; t[:462, 512:768] = True; b[t & cl] *= np.array([.66, .56, .50]); q = np.zeros((N, N), bool); q[:472, 768:] = True; b[q] = np.clip(b[q] * np.array([1.42, 1.62, 1.85]), 0, 255)
Image.fromarray(np.dstack([b, alpha * 255]).clip(0, 255).astype("u1")).save(out / "dac_infantry_b.png", optimize=True)


# --- further sheets with the same layout ---
def save(name, c, a, k, sp):
    c = np.clip(c, 0, 255); gy, gx = np.gradient(k * 5); n = np.dstack([-gx, -gy, np.ones_like(k)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(np.dstack([c, a * 255]).astype("u1")).save(out / f"{name}.png", optimize=True)
    if name.endswith(("_b", "_c")): return      # colourways share the relief and shine maps
    Image.fromarray(np.dstack([n * 127.5 + 127.5, k * 255]).clip(0, 255).astype("u1")).resize((512, 512), Image.LANCZOS).save(out / f"{name}_norm.png", optimize=True)
    Image.fromarray((np.repeat(sp[..., None], 3, 2) * 255).astype("u1")).resize((512, 512), Image.LANCZOS).save(out / f"{name}_spec.png", optimize=True)
def scales(h, w, y, x, metal, rh=13, sw=16):
    """overlapping round-ended scales; returns colour, height"""
    row = y // rh; X = x + (row % 2) * sw / 2; fx = (X % sw) / sw - .5; fy = (y % rh) / rh; edge = fy - .55 - .45 * np.sqrt(np.clip(1 - (fx * 2) ** 2, 0, 1)); tone = np.random.default_rng(5).random((h // rh + 2, w // sw + 3))[row, (X // sw).astype(int)]
    d = np.where(edge > 0, .30, .62 + .55 * fy) * np.where(np.abs(fx) > .46, .5, 1) * (.78 + .44 * tone); c = np.array(metal, float) * d[..., None]; hole = np.hypot(fx * sw, (fy - .25) * rh) < 1.3; c[hole] *= .4; return c * (.86 + .28 * noise(h, w, 1.6))[..., None], np.where(edge > 0, .15, .35 + .5 * fy)
def border(c, a, y, x, y0, y1, ground, mark, p=30): m = (y > y0) & (y < y1); a[m] = 1; c[m] = ground; z = zig(y, x, p, y0 + 3, y1 - 3) & m; a[z] = 0; c[z] = (205, 200, 190); e = m & ((y < y0 + 3) | (y > y1 - 3)); a[e] = 1; c[e] = mark
def cloths(c, k, a, sp, box, col, **kw): ys, xs, h, w, y, x = area(*box); q, kk = cloth(h, w, col, y, x, **kw); return ys, xs, h, w, y, x, q, kk, np.ones((h, w)), np.full((h, w), .02)
BASE = (rgb.copy(), alpha.copy(), hgt.copy(), spec.copy())
# noble: iron and bronze scale corselet over a madder-dyed tunic, short scale sleeves, bordered cloak, gilded shield
for name, metal, dye in (("dac_noble", (150, 148, 144), (128, 58, 44)), ("dac_noble_b", (176, 134, 78), (74, 78, 66))):
    c0, a0, k0, s0 = (q.copy() for q in BASE)
    ys, xs, h, w, y, x, c, k, a, sp = cloths(c0, k0, a0, s0, (0, 0, 512, 512), dye, fold=1.1); c *= (1 - .3 * np.exp(-((y - 372) / 14.) ** 2) - .25 * np.clip((y - 490) / 40, 0, 1))[..., None]; c *= np.where(y > 360, 1 + .17 * np.sin(x * 2 * np.pi / 37), 1)[..., None]
    q, kq = scales(h, w, y, x, metal); side = np.abs(((x + 128) % 256) - 128) / 128.; q *= (.82 + .22 * np.minimum(1, side * 2))[..., None]; q *= (1 - .3 * np.exp(-((y - 318) / 12.) ** 2) - .2 * np.exp(-((y - 266) / 10.) ** 2))[..., None]; m = y < 352; c[m], k[m], sp[m] = q[m], kq[m], .55
    lace = (y >= 352) & (y < 362); c[lace] = (70, 44, 28); nk = y < 14; c[nk] = (84, 54, 34); sp[nk] = .1; border(c, a, y, x, 462, 502, np.array(dye) * 1.5, (196, 158, 84))
    belt = (y > 276) & (y < 308); c[belt] = np.array([72, 44, 28]) * (.75 + .5 * noise(h, w, 1.4)[belt])[:, None]; ed = belt & ((y < 280) | (y > 303)); c[ed] = (168, 128, 62); st = belt & (np.hypot((x % 32) - 16, y - 292) < 7); c[st] = (190, 146, 72); st2 = belt & (np.hypot((x % 32) - 16, y - 292) < 3); c[st2] = (110, 74, 34); sp[belt] = .2; sp[st | ed] = .65; bk = belt & (np.abs(x - 256) < 24); c[bk] = np.array([206, 164, 86]) * (.8 + .4 * noise(h, w, 1.)[bk])[:, None]; sp[bk] = .7; bk2 = bk & (np.hypot(x - 256, y - 292) < 8); c[bk2] = (120, 80, 36); k[belt] = .8
    c0[ys, xs], a0[ys, xs], k0[ys, xs], s0[ys, xs] = c, a, k, sp
    ys, xs, h, w, y, x, c, k, a, sp = cloths(c0, k0, a0, s0, (512, 0, 768, 512), dye, fold=1.1, sx=1.4, sy=5); q, kq = scales(h, w, y, x, metal); m = y < 205; c[m], k[m], sp[m] = q[m], kq[m], .55; l = (y >= 205) & (y < 214); c[l] = (70, 44, 28); c *= (1 - .3 * np.exp(-((y - 224) / 12.) ** 2) - .25 * np.exp(-((y - 285) / 24.) ** 2))[..., None]; border(c, a, y, x, 456, 502, np.array(dye) * 1.5, (196, 158, 84)); c0[ys, xs], a0[ys, xs], k0[ys, xs], s0[ys, xs] = c, a, k, sp
    ys, xs, h, w, y, x, c, k, a, sp = cloths(c0, k0, a0, s0, (768, 0, 1024, 512), (150, 128, 96), fold=1.2, sx=1.2, sy=6); c *= (.62 + .38 * np.clip(y / 150, 0, 1) - .2 * np.exp(-((y - 272) / 24.) ** 2))[..., None]; g = y > 420; c *= np.where(g, 1 + .2 * np.sin(x * 2 * np.pi / 21), 1)[..., None]; t = (y > 466) & (((y + x // 5) // 7) % 2 == 0); c[y > 466] *= .55; c[t] = (112, 66, 44); c0[ys, xs], k0[ys, xs] = c, k
    ys, xs, h, w, y, x = area(0, 512, 512, 1024); c, a = c0[ys, xs], a0[ys, xs]; m = y > 396; c[m] = c[60:60 + h - 397, :][:m[:, 0].sum()].reshape(-1, 3) * .9; a[m] = 0; border(c, a, y, x, 404, 440, (150, 104, 56), (208, 170, 92), 34); border(c, a, y, x, 450, 486, (150, 104, 56), (208, 170, 92), 34); fr = y > 492; a[fr] = 1; c[fr] = np.array([190, 160, 104]) * np.where((x[fr] // 4) % 2, 1.1, .5)[:, None]; c0[ys, xs], a0[ys, xs] = c, a
    ys, xs, h, w, y, x = area(512, 512, 768, 1024); u, v = (x + .5 - 128) / 124., (y + .5 - 256) / 250.; r = np.hypot(u, v); g = noise(h, w, 1.4); c = np.array([196, 188, 176.]) * (.8 + .4 * g)[..., None]; a = np.zeros((h, w)); sp = np.full((h, w), .06); X, Y = x - 128, y - 256; gold = np.array([204, 160, 84.])
    rim = r > .90; b1 = np.abs(r - .72) < .022; th = np.arctan2(v, u); dots = (np.abs(r - .81) < .045) & (np.abs(((th / (2 * np.pi) * 36) % 1) - .5) < .26); m = rim | b1 | dots
    for sy in (-1, 1): d = np.hypot(X, Y - sy * 118); an = np.arctan2(Y - sy * 118, X); m |= (np.abs(d - 34) < 3) | (d < 8) | ((d < 29) & (d > 11) & (np.abs(((an / (2 * np.pi) * 8) % 1) - .5) < .27))
    for s in (-1, 1): d = np.hypot(X - s * 58, Y); m |= (np.abs(d - 17) < 3) | (d < 6)
    a[m] = 1; c[m] = (gold * (.7 + .6 * g)[..., None])[m]; sp[m] = .55; c0[ys, xs], a0[ys, xs], s0[ys, xs] = c, a, sp; k0[ys, xs] = np.where(m, .75, .5)
    save(name, c0, a0, k0, s0)
# robe (priest): undyed wool to the ankle, player-colour bands; dress (women): dyed wool, apron pleats
for name, col, clo in (("dac_robe", (204, 192, 164), (222, 214, 196)), ("dac_dress", (158, 104, 74), None), ("dac_dress_b", (178, 160, 124), None), ("dac_dress_c", (104, 110, 92), None)):
    c0, a0, k0, s0 = (q.copy() for q in BASE); W = name != "dac_robe"; by = 178 if not W else 173
    ys, xs, h, w, y, x, c, k, a, sp = cloths(c0, k0, a0, s0, (0, 0, 512, 512), col, fold=1.0, sy=10); c *= (1 - .32 * np.exp(-((y - by - 18) / 9.) ** 2) - .2 * np.exp(-((y - by + 12) / 8.) ** 2) - .3 * np.clip((y - 478) / 40, 0, 1))[..., None]; pl = np.sin(x * 2 * np.pi / 32 + 3 * noise(h, w, 2.8, 1, 5)); c *= np.where(y > by, 1 + .20 * pl * np.clip((y - by) / 60, 0, 1), 1)[..., None]; k += np.where(y > by, .12 * pl, 0)
    nk = y < 10; a[nk] = 0; c[nk] = (190, 184, 172); b = (y > by - 6) & (y < by + 8); c[b] = np.array([112, 62, 42] if W else [84, 54, 34]) * (.8 + .4 * noise(h, w, 1.3)[b])[:, None]
    for y0, y1 in (((452, 484),) if W else ((432, 452), (460, 490))): m = (y > y0) & (y < y1); a[m] = 0; c[m] = np.array([200, 194, 182]) * (.85 + .3 * noise(h, w, 1.2)[m])[:, None]; z = zig(y, x, 32, y0 + 4, y1 - 4) & m; a[z] = 1; c[z] = (214, 196, 158)
    if W:      # apron in front, checked weave
        ap = (np.abs(x - 256) < 74) & (y > by + 6) & (y < 420); q = np.array(col, float) * .62 + 30; ck = (x % 24) < 3; c[ap] = (q * (.95 - .18 * ck + .5 * (noise(h, w, 2.) - .5))[..., None])[ap]; e = ap & ((np.abs(np.abs(x - 256) - 71) < 3) | (y > 412)); a[e] = 0; c[e] = (200, 194, 182)
    c0[ys, xs], a0[ys, xs], k0[ys, xs], s0[ys, xs] = c, a, k, sp
    ys, xs, h, w, y, x, c, k, a, sp = cloths(c0, k0, a0, s0, (512, 0, 768, 512), col if not W else np.array(col) * .55 + np.array([112, 104, 86]), fold=1.1, sx=1.4, sy=5); c *= (1 - .3 * np.exp(-((y - 270) / 26.) ** 2))[..., None]; cu = (y > 468) & (y < 498); a[cu] = 0; c[cu] = (196, 190, 178); c0[ys, xs], a0[ys, xs], k0[ys, xs] = c, a, k
    ys, xs, h, w, y, x = area(0, 512, 512, 1024)
    if clo: c, k = cloth(h, w, clo, y, x, 1.1, .8, 9); a = np.ones((h, w)); border(c, a, y, x, 440, 484, (112, 62, 42), (206, 180, 130), 34); a[(y > 418) & (y < 434)] = 0; c0[ys, xs], a0[ys, xs], k0[ys, xs] = c, a, k
    else: c, k = cloth(h, w, (214, 204, 184), y, x, .7, .8, 6); a = np.ones((h, w)); m = np.abs((y % 128) - 96) < 7; a[m] = 0; c0[ys, xs], a0[ys, xs], k0[ys, xs] = c, a, k
    save(name, c0, a0, k0, s0)
# Messenger to Zalmoxis: bleached robe, bear pelt for a cloak, gilded sun disc and ribbon where the shield would be, gold for the bronze cell
keep, rng = rng, np.random.default_rng(414); im = Image.open(out / "dac_robe.png"); q = np.asarray(im).astype(float); c0, a0 = q[..., :3].copy(), q[..., 3] / 255; k0, s0 = BASE[2].copy(), BASE[3].copy(); m = np.zeros((N, N), bool); m[:512, :768] = True; c0[m] = np.clip(c0[m] * np.array([1.10, 1.12, 1.18]) + 8, 0, 246)
def fur(h, w, y, x, dark, tip, lock=9):
    """locks of hair falling down the sheet: fine strands, darker roots, lighter tips in uneven rows"""
    warp = (noise(h, w, 2.4, 1, 1) - .5) * 60; row = (y + warp + 14 * np.sin(x * 2 * np.pi / 23) + 9 * np.sin(x * 2 * np.pi / 61 + 1)) / 44 % 1; st = noise(h, w, .9, 1, 9); big = noise(h, w, 2.6, 1, 1.6); t = np.clip(.16 + .52 * row ** 1.5 + .75 * (st - .5) + .55 * (big - .5), 0, 1)
    return np.array(dark, float) * (1 - t[..., None]) + np.array(tip, float) * t[..., None], .2 + .6 * t
ys, xs, h, w, y, x = area(0, 512, 512, 1024); c, k = fur(h, w, y, x, (30, 19, 12), (146, 100, 58)); mid = np.exp(-((x - 256) / 60.) ** 2); c *= (1 - .28 * mid)[..., None]; c *= (.80 + .20 * np.clip(y / 60, 0, 1))[..., None]; c0[ys, xs], a0[ys, xs], k0[ys, xs], s0[ys, xs] = c, 1, k, .05
ys, xs, h, w, y, x = area(512, 512, 768, 768); X, Y = x - 127.5, y - 127.5; r = np.hypot(X, Y) / 120; th = np.arctan2(X, -Y); g = noise(h, w, 1.8); gold = np.array([226, 172, 72.]) * (.78 + .5 * g)[..., None]; dk = np.array([104, 62, 22.])
ray = np.abs(((th / (2 * np.pi) * 10) % 1) - .5) * 2; m = (np.abs(r - .93) < .018) | (np.abs(r - .30) < .025) | ((r > .30) & (r < .93) & (ray < .10)) | (np.abs(r - .62) < .012); gold[m] = dk; b = np.hypot(np.abs(((th / (2 * np.pi) * 40) % 1) - .5) * .13, r - .78) < .028; gold[b] = (255, 226, 150); c0[ys, xs], a0[ys, xs], s0[ys, xs] = gold, 1, .7; k0[ys, xs] = np.where(m, .25, np.where(b, .8, .55))
ys, xs, h, w, y, x = area(512, 768, 768, 1024); c, k = cloth(h, w, (208, 202, 192), y, x, .6, 1, 6); a = np.zeros((h, w)); e = np.abs(x - 127.5) > 104; a[e] = 1; c[e] = np.array([222, 176, 88]) * (.8 + .4 * noise(h, w, 1.2)[e])[:, None]; f = y > 226; a[f] = 1; c[f] = np.array([222, 176, 88]) * np.where((x[f] // 12) % 2, 1.1, .45)[:, None]; c0[ys, xs], a0[ys, xs], k0[ys, xs], s0[ys, xs] = c, a, k, .03
ys, xs, h, w, y, x = cell(1, 3); q = noise(h, w, 1.8); c0[ys, xs] = np.array([232, 178, 74.]) * (.7 + .6 * q)[..., None]; k0[ys, xs] = .5 + (q - .5) * .3; s0[ys, xs] = .7; ys, xs, h, w, y, x = cell(0, 1); c0[ys, xs] = np.array([222, 208, 172.]) * (.75 + .5 * noise(h, w, 1.5))[..., None]
save("dac_messenger", c0, a0, k0, s0); rng = keep                          # the sheets below keep their noise
# saddle cloth of the king's horse, for the blanket mesh of the game: its middle column lies on the back, the left and right edge hang down
h = w = 512; y, x = np.mgrid[0:h, 0:w]; c, k = cloth(h, w, (126, 52, 40), y, x, .5, 3, 3); a = np.ones((h, w)); e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); side = np.minimum(x, w - 1 - x); weave = .85 + .3 * noise(h, w, 1.1)
m = (e > 14) & (e < 62); a[m] = 0; c[m] = (np.array([206, 198, 184]) * weave[..., None])[m]; t = np.where(side < np.minimum(y, h - 1 - y), y, x); z = m & (np.abs((t % 36) / 18. - 1) * 34 > e - 20) & (e > 20) & (e < 54); a[z] = 1; c[z] = (np.array([222, 206, 170]) * weave[..., None])[z]
for lo, hi, col in ((62, 68, (200, 158, 84)), (10, 14, (200, 158, 84)), (0, 10, (74, 44, 32))): m = (e >= lo) & (e < hi); c[m] = np.array(col) * weave[m][:, None]
for cx in (128, 384):                                                      # sun discs of the painted pottery on both flanks
    for cy in (150, 256, 362): d = np.hypot(x - cx, y - cy); an = np.arctan2(y - cy, x - cx); m = (np.abs(d - 38) < 4) | (d < 8) | ((d < 33) & (d > 13) & (np.abs(((an / (2 * np.pi) * 6) % 1) - .5) < .16)); c[m] = (np.array([222, 206, 170]) * weave[..., None])[m]
Image.fromarray(np.dstack([c, a * 255]).clip(0, 255).astype("u1")).save(out / "dac_saddle_cloth.png", optimize=True)
