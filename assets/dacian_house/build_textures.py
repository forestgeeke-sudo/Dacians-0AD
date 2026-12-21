# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Original procedural trim sheet for the Dacian house. No photographic or third-party input.
python build_textures.py [out_dir]  ->  base (alpha = 0 where player colour shows), normal (alpha = height), spec
"""
import json, sys, pathlib
import numpy as np
from PIL import Image
H = pathlib.Path(__file__).parent; L = json.loads((H / "trim_layout.json").read_text()); N = L["size"]
rng = np.random.default_rng(106)   # AD 106: fall of Sarmizegetusa


def noise(h, w, beta=2.0, sx=1.0, sy=1.0, lo=0):
    """Tileable fractal noise in 0..1; sx/sy > 1 stretch along an axis; lo = lowest frequency kept."""
    fy, fx = np.fft.fftfreq(h)[:, None] * h * sy, np.fft.rfftfreq(w)[None] * w * sx
    f = np.hypot(fy, fx); f[0, 0] = 1; a = f ** (-beta / 2); a[f < lo] = 0; a[0, 0] = 0
    n = np.fft.irfft2(a * np.exp(2j * np.pi * rng.random(f.shape)), (h, w)); n -= n.min(); return n / n.max()


def norm(n): 
    m, s = n.mean(), n.std(); return np.clip((n - m) / (3 * s) * .5 + .5, 0, 1)


def ramp(t, *cols):
    c = np.array(cols, float); x = np.clip(t, 0, 1) * (len(c) - 1); i = np.minimum(x.astype(int), len(c) - 2); f = (x - i)[..., None]
    return c[i] * (1 - f) + c[i + 1] * f


rgb, hgt, spec = np.zeros((N, N, 3)), np.full((N, N), .5), np.full((N, N), .06); alpha = np.ones((N, N))


def put(y0, x0, c, h, s=.06):
    a, b = h.shape; rgb[y0:y0 + a, x0:x0 + b] = c; hgt[y0:y0 + a, x0:x0 + b] = h; spec[y0:y0 + a, x0:x0 + b] = s


def cuts(total, mean, jit, minw=20):
    w = [];
    while sum(w) < total: w.append(max(minw, rng.normal(mean, jit)))
    return np.round(np.cumsum(np.array(w) * total / sum(w))).astype(int)


def wood(h, w, tint, knots=0, stretch=26):
    g = norm(noise(h, w, 1.5, stretch, 1)) * .55 + norm(noise(h, w, 1.1, stretch * 2.2, .55)) * .45
    y, x = np.mgrid[0:h, 0:w]; hh = g.copy()
    for _ in range(knots):
        cy, cx, r = rng.uniform(.25 * h, .75 * h), rng.uniform(40, w - 40), rng.uniform(5, 11)
        d = np.hypot((y - cy) * 1.25, (x - cx) * .7) / r
        g = np.where(d < 3, g * .5 + .5 * (.5 + .5 * np.sin(d * 7)) * np.clip(1.4 - d * .4, 0, 1), g); g = np.where(d < 1, g * .35, g); hh = np.where(d < 1, hh * .5, hh)
    crack = norm(noise(h, w, 1.0, stretch * 3, .4)) < .17
    return ramp(g, *tint) * np.where(crack, .62, 1)[..., None], np.where(crack, hh * .45, hh)


GREY = [(58, 47, 38), (104, 88, 72), (139, 122, 102), (168, 153, 132)]      # weathered fir
BROWN = [(48, 36, 27), (89, 69, 51), (122, 98, 74), (149, 124, 97)]         # barked, smoke-darkened spruce
DARK = [(44, 35, 28), (80, 65, 51), (108, 90, 72), (134, 115, 94)]            # newer or damp shingles
# ---------- shingles: split fir, rows darken under the course above ----------
b = L["bands"]["shingle"]; rh = (b["y1"] - b["y0"]) // b["rows"]
for r in range(b["rows"]):
    c = np.zeros((rh, N, 3)); h = np.zeros((rh, N)); x0 = 0
    moss = norm(noise(rh, N, 2.2, 1.6, 1))
    for x1 in cuts(N, 62, 15, 34):
        w = x1 - x0
        t = GREY if rng.random() < .84 else DARK
        big = np.swapaxes(wood(w, rh, t, 0, 9)[0], 0, 1)
        k = rng.uniform(.74, 1.14); end = rh - int(rng.uniform(0, 7)); y = np.arange(rh)[:, None]; x = np.arange(w)[None]
        edge = np.clip(np.minimum(x, w - 1 - x) / 2.5, 0, 1); low = np.clip((end - y) / 3, 0, 1)
        lvl = .42 + rng.uniform(-.1, .1) + .33 * y / rh + (big.mean(-1) / 255 - .4) * .35
        shade = (.55 + .45 * np.clip(y / 26, 0, 1)) * (.45 + .55 * edge) * (.4 + .6 * low)
        c[:, x0:x1] = big * k * shade[..., None] * np.array([1, rng.uniform(.96, 1.01), rng.uniform(.9, 1.0)]); h[:, x0:x1] = lvl * edge * low; x0 = x1
    m = np.clip((moss - .66) * 4, 0, 1)[..., None] * .55
    c = c * (1 - m) + (c.mean(-1, keepdims=True) * np.array([.86, 1.02, .5])) * m
    put(b["y0"] + r * rh, 0, c, h, .07)
# ---------- limestone: roughly squared pale blocks with earth/clay joints ----------
b = L["bands"]["stone"]; rh = (b["y1"] - b["y0"]) // b["rows"]; big = norm(noise(384, N, 1.9, 1, 1)); fine = norm(noise(384, N, .9, 1, 1)); lich = norm(noise(384, N, 1.8, 1, 1, 4))
for r in range(b["rows"]):
    x0 = 0; xs = cuts(N, 235, 60, 110); off = rng.integers(0, 100)
    c, h = np.zeros((rh, N, 3)), np.zeros((rh, N)); wob = norm(noise(rh, N, 1.6, 1, 1)) * 9
    for x1 in xs:
        w = x1 - x0; y, x = np.mgrid[0:rh, 0:w]
        d = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, rh - 1 - y)) - wob[:, x0:x1] * .75
        cor = np.hypot(np.minimum(x, w - 1 - x), np.minimum(y, rh - 1 - y)) - 9; d = np.minimum(d, cor)
        s = slice(r * rh, r * rh + rh); q = np.clip(d / 6, 0, 1); t = big[s, x0:x1] * .6 + fine[s, x0:x1] * .4
        col = ramp(t, (126, 118, 101), (170, 162, 143), (199, 192, 173), (217, 211, 195)) * rng.uniform(.88, 1.06)
        li = np.clip((lich[s, x0:x1] - .63) * 5, 0, 1)[..., None] * .4; col = col * (1 - li) + np.array([118, 117, 88]) * li
        c[:, x0:x1] = col * (.62 + .38 * q[..., None]) * q[..., None] ** .5 + np.array([92, 78, 60]) * (1 - q[..., None] ** .5)
        h[:, x0:x1] = q * (.62 + .3 * t + rng.uniform(-.05, .05)) + (1 - q) * .15; x0 = x1
    put(b["y0"] + r * rh, 0, c, h, .1)
# ---------- clay daub with chaff ----------
b = L["bands"]["daub"]; h0 = b["y1"] - b["y0"]; a, f = norm(noise(h0, N, 2.1, 1, 1.6)), norm(noise(h0, N, 1.0, 1, 1)); st = norm(noise(h0, N, 1.7, 5, 1))
c = ramp(a * .65 + f * .35, (158, 132, 100), (187, 163, 129), (207, 185, 152), (221, 202, 173)); h = .55 + .25 * a + .12 * f + .1 * st
ch = np.zeros((h0, N))
for _ in range(5200):
    x, y, L0, t = rng.integers(N), rng.integers(h0), rng.integers(4, 13), rng.uniform(0, np.pi)
    s = np.arange(L0); ch[np.clip((y + s * np.sin(t)).astype(int), 0, h0 - 1), ((x + s * np.cos(t)).astype(int)) % N] = rng.uniform(.4, 1)
c = c * (1 - .22 * ch[..., None]) + np.array([222, 199, 140]) * .22 * ch[..., None]
ck = np.abs(norm(noise(h0, N, 1.9, 1, 1, 5)) - .5); ck2 = np.clip(1 - ck / .0075, 0, 1) * (norm(noise(h0, N, 2, 1, 1)) > .5)
c *= (1 - .42 * ck2)[..., None]; h -= .3 * ck2
y = np.linspace(0, 1, h0)[:, None]; dirt = np.clip((y - .68) * 2.6 + (a - .5) * .7, 0, 1)[..., None] * .5; c = c * (1 - dirt) + np.array([112, 88, 60]) * dirt
put(b["y0"], 0, c, h, .04)
# ---------- logs: round shading comes from geometry; clay chinking at both edges ----------
b = L["bands"]["log"]; rh = (b["y1"] - b["y0"]) // b["rows"]
for r in range(b["rows"]):
    c, h = wood(rh, N, BROWN if r % 2 else [(56, 42, 30), (99, 77, 56), (131, 106, 80), (156, 131, 102)], 4, 30)
    y = np.arange(rh)[:, None]; e = np.clip(np.minimum(y, rh - 1 - y) / 9, 0, 1); n = norm(noise(rh, N, 1.7, 1, 1)); q = np.clip(e + (n - .5) * .7, 0, 1)[..., None]
    c = c * q + ramp(n, (120, 95, 66), (171, 141, 102)) * (1 - q) * .8; put(b["y0"] + r * rh, 0, c, h * .5 + .3 * e, .07)
# ---------- hewn planks ----------
b = L["bands"]["plank"]; rh = (b["y1"] - b["y0"]) // b["rows"]
for r in range(b["rows"]):
    c, h = wood(rh, N, GREY if r else BROWN, 3, 24); y = np.arange(rh)[:, None]; e = np.clip(np.minimum(y, rh - 1 - y) / 3, 0, 1)
    adze = .5 + .5 * np.sin(np.arange(N)[None] * 2 * np.pi * 32 / N + norm(noise(rh, N, 2)) * 5)
    put(b["y0"] + r * rh, 0, c * (.45 + .55 * e)[..., None] * (.93 + .1 * adze)[..., None], (h * .5 + .35 + adze * .1) * e, .07)


# ---------- cells ----------
def cell(k): x0, y0, x1, y1 = L["cells"][k]; return y0, x0, y1 - y0, x1 - x0
for k in ("logend_a", "logend_b"):
    y0, x0, h, w = cell(k); y, x = np.mgrid[0:h, 0:w]; cx, cy = rng.uniform(.42, .58, 2); d = np.hypot(x - cx * w, y - cy * h) + norm(noise(h, w, 2.2)) * 16
    an = np.arctan2(y - cy * h, x - cx * w); ring = .5 + .5 * np.sin(d * .62); cr = np.clip(1 - np.abs(np.sin(an * 2.5 + rng.uniform(0, 6))) * d / 7, 0, 1) * (d > 5)
    c = ramp(ring * .5 + norm(noise(h, w, 1.2)) * .5, (92, 68, 46), (142, 112, 79), (176, 146, 108)) * (1 - .6 * cr)[..., None] * np.clip(1.25 - d / w * .7, .5, 1)[..., None]; put(y0, x0, c, .6 - .3 * cr + .1 * ring, .05)
# woven wool hanging: wolf-tooth zigzag and lozenge borders in undyed wool, field takes the player colour
y0, x0, h, w = cell("cloth"); y, x = np.mgrid[0:h, 0:w]; wv = .86 + .14 * (np.sin(x * 1.6) * np.sin(y * 1.6)); wool = ramp(norm(noise(h, w, 1.3)), (186, 170, 138), (222, 210, 182))
zz = np.abs((x % 32) - 16); band = lambda t: (y > t) & (y < t + 34); pat = (band(12) & (y - 12 < 4 + zz * 1.6)) | (band(h - 46) & (h - 12 - y < 4 + zz * 1.6)); loz = (np.abs((x % 64) - 32) + np.abs(y - h / 2) < 25) & (np.abs((x % 64) - 32) + np.abs(y - h / 2) > 13)
bars = ((y > 4) & (y < 9)) | ((y > h - 9) & (y < h - 4)) | ((y > 50) & (y < 54)) | ((y > h - 54) & (y < h - 50)); m = pat | loz | bars
put(y0, x0, np.where(m[..., None], wool, 200) * wv[..., None], .5 + .1 * wv, .02); alpha[y0:y0 + h, x0:x0 + w] = np.where(m, 1, .06)
# oval shield face: vegetal scroll as on the Dacian shields of Trajan's Column pedestal; field takes the player colour
y0, x0, h, w = cell("shield"); y, x = np.mgrid[0:h, 0:w]; u, v = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2); R = np.hypot(u, v); T = np.arctan2(v, u)
rim = R > .86; boss = R < .2; pet = (np.abs(R - .5 - .13 * np.cos(6 * T)) < .035) | ((np.abs(np.sin(3 * T)) < .12) & (R > .2) & (R < .62)) | (np.abs(R - .76) < .022)
c = np.where(pet[..., None], np.array([214, 188, 120.]), 205.) * (.85 + .15 * norm(noise(h, w, 1.2)))[..., None]; c = np.where((rim | boss)[..., None], ramp(norm(noise(h, w, 1.4)), (70, 64, 58), (128, 118, 104)), c)
put(y0, x0, c, .45 + .25 * boss * np.cos(R * 7) + .12 * rim + .06 * pet, .15); spec[y0:y0 + h, x0:x0 + w][rim | boss] = .55; alpha[y0:y0 + h, x0:x0 + w] = np.where(pet | rim | boss, 1, .06)
y0, x0, h, w = cell("wattle"); y, x = np.mgrid[0:h, 0:w]; row = y // 12; ph = np.sin(x * 2 * np.pi / 64 + (row % 2) * np.pi); g = norm(noise(h, w, 1.3, 14, 1)); s = np.sin((y % 12) / 12 * np.pi)
put(y0, x0, ramp(g, (74, 53, 35), (133, 103, 70), (165, 136, 98)) * (.35 + .65 * s * (.72 + .28 * ph))[..., None], .2 + .6 * s * (.6 + .4 * ph))
y0, x0, h, w = cell("clayfloor"); n = norm(noise(h, w, 1.8)); put(y0, x0, ramp(n, (96, 78, 56), (133, 111, 82), (158, 137, 106)), .4 + .2 * n, .03)
y0, x0, h, w = cell("pottery"); y, x = np.mgrid[0:h, 0:w]; n = norm(noise(h, w, 1.5, .5, 3)); c = ramp(n, (112, 72, 47), (158, 104, 68), (184, 129, 88)); bnd = (np.abs(y - .3 * h) < 5) | (np.abs(y - .36 * h) < 2) | ((np.abs(y - .45 * h - 5 * np.sin(x * 2 * np.pi / 24)) < 2.5)); put(y0, x0, np.where(bnd[..., None], c * .5, c), .5 - .15 * bnd, .12)
y0, x0, h, w = cell("iron"); n = norm(noise(h, w, 1.4)); put(y0, x0, ramp(n, (42, 38, 36), (76, 68, 63), (112, 84, 64)), .5 + .15 * n, .5)
y0, x0, h, w = cell("dark"); put(y0, x0, np.full((h, w, 3), (20., 15, 12)), np.full((h, w), .5), 0)
y0, x0, h, w = cell("rope"); y, x = np.mgrid[0:h, 0:w]; s = .5 + .5 * np.sin((x + y) * .5); put(y0, x0, ramp(s, (88, 70, 46), (172, 146, 102)), s)

gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)); gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)); n = np.dstack([-gx * 3.2, gy * 3.2, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
u8 = lambda a: np.clip(a, 0, 255).astype("u1"); out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else H / "textures"; out.mkdir(exist_ok=True)
Image.fromarray(np.dstack([u8(rgb), u8(alpha * 255)])).save(out / "dac_house_base.png", optimize=True)
Image.fromarray(np.dstack([u8(n * 127.5 + 127.5), u8(hgt * 255)])).save(out / "dac_house_norm.png", optimize=True)
Image.fromarray(u8(np.dstack([spec, spec, spec * .95]) * 255)).save(out / "dac_house_spec.png", optimize=True)
