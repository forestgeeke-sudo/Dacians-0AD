# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Procedural trim sheet shared by every Dacian building. No photographic or third-party input. The images it writes are CC BY-SA 3.0.
python build_textures.py [out_dir]  ->  dac_trim.png (alpha 0 = player colour), dac_trim_norm.png (alpha = height), dac_trim_spec.png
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


def iso(h, w, beta=2.0, sx=1.0, sy=1.0, lo=0): return noise(h, w, beta, sx, sy * w / h, lo)   # round grain on long strips


def norm(n): m, s = n.mean(), n.std(); return np.clip((n - m) / (3 * s) * .5 + .5, 0, 1)
def ramp(t, *cols): c = np.array(cols, float); x = np.clip(t, 0, 1) * (len(c) - 1); i = np.minimum(x.astype(int), len(c) - 2); f = (x - i)[..., None]; return c[i] * (1 - f) + c[i + 1] * f


rgb, hgt, spec = np.zeros((N, N, 3)), np.full((N, N), .5), np.full((N, N), .06); alpha = np.ones((N, N))
def put(y0, x0, c, h, s=.06): a, b = h.shape; rgb[y0:y0 + a, x0:x0 + b] = c; hgt[y0:y0 + a, x0:x0 + b] = h; spec[y0:y0 + a, x0:x0 + b] = s
def cuts(total, mean, jit, minw=12):
    w = []
    while sum(w) < total: w.append(max(minw, rng.normal(mean, jit)))
    return np.round(np.cumsum(np.array(w) * total / sum(w))).astype(int)
def band(k): b = L["bands"][k]; return b["y0"], (b["y1"] - b["y0"]) // b["rows"], b["rows"]
def wood(h, w, tint, knots=0, stretch=26):
    g = norm(noise(h, w, 1.5, stretch, 1)) * .55 + norm(noise(h, w, 1.1, stretch * 2.2, .55)) * .45; y, x = np.mgrid[0:h, 0:w]; hh = g.copy()
    for _ in range(knots):
        cy, cx, r = rng.uniform(.25 * h, .75 * h), rng.uniform(40, w - 40), rng.uniform(3, 6); d = np.hypot((y - cy) * 1.25, (x - cx) * .7) / r
        g = np.where(d < 3, g * .5 + .5 * (.5 + .5 * np.sin(d * 7)) * np.clip(1.4 - d * .4, 0, 1), g); g = np.where(d < 1, g * .35, g); hh = np.where(d < 1, hh * .5, hh)
    crack = norm(noise(h, w, 1.0, stretch * 3, .4)) < .16; return ramp(g, *tint) * np.where(crack, .62, 1)[..., None], np.where(crack, hh * .45, hh)


GREY = [(62, 51, 41), (108, 92, 75), (143, 126, 105), (172, 157, 135)]      # weathered fir
BROWN = [(52, 38, 27), (95, 72, 52), (129, 102, 76), (156, 130, 101)]       # barked, smoke-darkened spruce
HONEY = [(70, 50, 32), (122, 92, 62), (158, 125, 88), (184, 153, 113)]      # newer hewn oak
DARK = [(46, 37, 30), (84, 68, 53), (112, 93, 74), (138, 118, 96)]
LIME = [(126, 118, 101), (170, 162, 143), (199, 192, 173), (217, 211, 195)]
# ---------- shingles: three lapped courses per row ----------
y0, rh, n = band("shingle"); co = rh // 3; rem = rh - 3 * co
for r in range(n):
    c, h = np.zeros((rh, N, 3)), np.zeros((rh, N)); moss = norm(noise(rh, N, 2.2, 1.6, 1))
    for k in range(3):
        a, b = k * co + (rem if k else 0), (k + 1) * co + rem; ch = b - a; x0 = 0; off = rng.integers(0, 30)
        for x1 in cuts(N, 33, 8, 18):
            w = x1 - x0; t = GREY if rng.random() < .8 else DARK if rng.random() < .75 else HONEY; big = np.swapaxes(wood(w, ch, t, 0, 7)[0], 0, 1); k_ = rng.uniform(.74, 1.16); end = ch - int(rng.uniform(0, 5)); y, x = np.arange(ch)[:, None], np.arange(w)[None]
            edge = np.clip(np.minimum(x, w - 1 - x) / 1.6, 0, 1); low = np.clip((end - y) / 2, 0, 1); shade = (.5 + .5 * np.clip(y / 13, 0, 1)) * (.45 + .55 * edge) * (.38 + .62 * low)
            c[a:b, x0:x1] = big * k_ * shade[..., None] * np.array([1, rng.uniform(.96, 1.01), rng.uniform(.9, 1.0)]); h[a:b, x0:x1] = (.32 + rng.uniform(-.1, .1) + .5 * y / ch) * edge * low; x0 = x1
    m = np.clip((moss - .68) * 4, 0, 1)[..., None] * .5; c = c * (1 - m) + (c.mean(-1, keepdims=True) * np.array([.86, 1.02, .5])) * m; put(y0 + r * rh, 0, c, h, .07)
# ---------- fired pan and cover tiles (three courses) ----------
y0, rh, n = band("tile"); co = rh // 3; c, h = np.zeros((rh, N, 3)), np.zeros((rh, N)); tw = 64; big = norm(iso(rh, N, 1.9)); fine = norm(iso(rh, N, .9)); soot = norm(iso(rh, N, 2.2, 1, 1))
for k in range(3):
    for i in range(N // tw):
        s = (slice(k * co, (k + 1) * co), slice(i * tw, (i + 1) * tw)); y, x = np.mgrid[0:co, 0:tw]; end = co - rng.integers(0, 4); cov = np.abs(x - 11) < 11; prof = np.where(cov, .55 + .45 * np.sqrt(np.clip(1 - ((x - 11) / 11.) ** 2, 0, 1)), .3 + .06 * np.clip((tw - 3 - x) / 4, 0, 1) + .1 * (x > tw - 5)); tone = rng.uniform(1.0, 1.18), rng.uniform(.66, .84)
        col = ramp(big[s] * .6 + fine[s] * .4, (86, 62, 47), (118, 87, 67), (140, 107, 83), (164, 133, 108)) * (1 if rng.random() > .14 else np.array([.92, 1.02, 1.08])); sh = np.where(cov, .62 + .38 * np.sqrt(np.clip(1 - ((x - 9) / 13.) ** 2, 0, 1)), .74 + .2 * np.clip((x - 22) / 12, 0, 1)); low = np.clip((end - y) / 2, 0, 1); top = .55 + .45 * np.clip(y / 10, 0, 1)
        c[s] = col * (np.where(cov, tone[0], tone[1]) * sh * low.clip(.35) * top)[..., None]; h[s] = prof * (.7 + .3 * y / co) * low
m = np.clip((soot - .52) * 3, 0, 1)[..., None] * .55; put(y0, 0, c * (1 - m) + c.mean(-1, keepdims=True) * np.array([.9, .92, .7]) * m, h, .1)
# ---------- reed thatch: one deep layer, frayed lower edge ----------
y0, rh, n = band("thatch"); s1, s2 = norm(iso(rh, N, .9, 1, 16)), norm(iso(rh, N, 1.3, 1, 9)); y = np.arange(rh)[:, None] / rh; fr = norm(noise(1, N, .6))[0]; g = s1 * .6 + s2 * .4
c = ramp(g, (72, 58, 37), (128, 106, 68), (165, 141, 95), (194, 172, 124)); c = c * (.6 + .4 * np.clip(y / .15, 0, 1))[..., None] * (1 - .4 * norm(iso(rh, N, 2.2)) [..., None] * .8) * 1.12; e = np.clip((1 - .08 * fr - y) / .03, 0, 1); put(y0, 0, c * (.55 + .45 * e)[..., None], (.25 + .45 * y + .3 * g) * e, .03)
# ---------- limestone ashlar: four regular courses, drafted edges, dry joints; row 1 carries the swallow-tail beam sockets ----------
def stones(rh, mean, jit, minw, wobble, rnd, joint, light, seams=True):
    c, h = np.zeros((rh, N, 3)), np.zeros((rh, N)); big, fine, li = norm(iso(rh, N, 1.9)), norm(iso(rh, N, .9)), norm(iso(rh, N, 1.8, 1, 1, 6)); wob = norm(iso(rh, N, 1.6)) * wobble; xs = cuts(N, mean, jit, minw); x0 = 0; strata = norm(iso(rh, N, 1.4, 5, 1))
    for x1 in xs:
        w = x1 - x0; y, x = np.mgrid[0:rh, 0:w]; ex, ey = np.minimum(x, w - 1 - x), np.minimum(y, rh - 1 - y); d = np.minimum(ex, ey) - wob[:, x0:x1]; d = np.minimum(d, np.hypot(ex, ey) - rnd); q = np.clip(d / joint, 0, 1); t = big[:, x0:x1] * .45 + fine[:, x0:x1] * .3 + strata[:, x0:x1] * .25
        col = ramp(t, *LIME) * rng.uniform(*light) * np.array([1, rng.uniform(.975, 1), rng.uniform(.93, 1)]); l_ = np.clip((li[:, x0:x1] - .64) * 5, 0, 1)[..., None] * .35; col = col * (1 - l_) + np.array([120, 119, 90]) * l_; edge = np.clip(d / (joint * 2.6), 0, 1)
        c[:, x0:x1] = col * (.72 + .2 * q + .08 * edge)[..., None] * q[..., None] ** .5 + np.array([80, 68, 52]) * (1 - q[..., None] ** .5); h[:, x0:x1] = q * (.6 + .25 * t + .1 * edge + rng.uniform(-.05, .05)) + (1 - q) * .15; x0 = x1
    return c, h, xs
y0, rh, n = band("ashlar")
for r in range(n):
    c, h, xs = stones(rh, 150, 28, 96, 1.6, 2.5, 2.6, (.9, 1.06))
    if r == 1:                                                            # tie-beam heads: charred oak in a trapezoidal socket cut through the block's upper face
        wd, wh = wood(rh, N, DARK, 0, 6)
        for i, x1 in enumerate(xs[:-1]):
            if i % 2: continue
            cx = int(x1 - 55); y, x = np.mgrid[0:rh, 0:N]; half = 10 + 7 * (1 - y / 40); m = (y < 40) & (np.abs(x - cx) < half); rim = (y < 43) & (np.abs(x - cx) < half + 3) & ~m; c[m] = wd[m] * .8; h[m] = .3 + .25 * wh[m]; c[rim] *= .55; h[rim] = .25
    put(y0 + r * rh, 0, c, h, .1)
y0, rh, n = band("rubble"); hh = [44, 38, 46]; yy = y0
for q in hh: c, h, _ = stones(q, 72, 24, 30, 6, 6, 4, (.8, 1.05)); put(yy, 0, c * np.array([.97, .96, .92]), h, .08); yy += q
# ---------- poorly fired bricks in clay ----------
y0, rh, n = band("brick"); k = 6; ry = np.linspace(0, rh, k + 1).round().astype(int); big, fine = norm(iso(rh, N, 1.9)), norm(iso(rh, N, .9)); c, h = np.zeros((rh, N, 3)), np.zeros((rh, N))
for i in range(k):
    a, b = ry[i], ry[i + 1]; bw = N // 28; xs = np.concatenate([[0], np.arange(bw // 2 if i % 2 else bw, N, bw), [N]])
    for x0, x1 in zip(xs, xs[1:]):
        if x1 <= x0: continue
        y, x = np.mgrid[0:b - a, 0:x1 - x0]; d = np.minimum(np.minimum(x, x1 - x0 - 1 - x), np.minimum(y, b - a - 1 - y)) + big[a:b, x0:x1] * 2 - 1; q = np.clip(d / 2, 0, 1); t = big[a:b, x0:x1] * .5 + fine[a:b, x0:x1] * .5
        col = ramp(t, (122, 78, 52), (160, 112, 76), (182, 138, 98), (198, 160, 120)) * rng.uniform(.82, 1.08); c[a:b, x0:x1] = col * q[..., None] + np.array([150, 126, 96]) * (1 - q[..., None]) * .85; h[a:b, x0:x1] = q * (.55 + .2 * t) + (1 - q) * .25
pl = np.clip((norm(iso(rh, N, 2.2, 1, 1)) - .55) * 9, 0, 1); pc = ramp(fine, (176, 152, 118), (206, 186, 154), (220, 203, 176)); c = c * (1 - pl[..., None]) + pc * pl[..., None]; h = h * (1 - pl) + (.78 + .08 * fine) * pl; put(y0, 0, c, h, .05)
# ---------- clay daub with chaff ----------
y0, h0, _ = band("daub"); a, f, st = norm(iso(h0, N, 2.1, 1, 1.6)), norm(iso(h0, N, 1.0)), norm(iso(h0, N, 1.7, 5, 1))
c = ramp(a * .65 + f * .35, (164, 138, 105), (193, 169, 134), (212, 191, 158), (226, 208, 180)); h = .55 + .25 * a + .12 * f + .1 * st; ch = np.zeros((h0, N))
for _ in range(4600):
    x, y, L0, t = rng.integers(N), rng.integers(h0), rng.integers(3, 8), rng.uniform(0, np.pi); s = np.arange(L0); ch[np.clip((y + s * np.sin(t)).astype(int), 0, h0 - 1), ((x + s * np.cos(t)).astype(int)) % N] = rng.uniform(.4, 1)
c = c * (1 - .2 * ch[..., None]) + np.array([222, 199, 140]) * .2 * ch[..., None]; ck = np.abs(norm(iso(h0, N, 1.9, 1, 1, 6)) - .5); ck2 = np.clip(1 - ck / .0075, 0, 1) * (norm(iso(h0, N, 2)) > .52); c *= (1 - .4 * ck2)[..., None]; h -= .3 * ck2
y = np.linspace(0, 1, h0)[:, None]; dirt = np.clip((y - .7) * 2.6 + (a - .5) * .7, 0, 1)[..., None] * .5; put(y0, 0, c * (1 - dirt) + np.array([116, 92, 64]) * dirt, h, .04)
# ---------- logs with clay chinking, hewn planks ----------
y0, rh, n = band("log")
for r in range(n):
    c, h = wood(rh, N, (BROWN, [(60, 45, 32), (105, 82, 59), (138, 112, 84), (163, 137, 107)], GREY)[r], 6, 24); y = np.arange(rh)[:, None]; e = np.clip(np.minimum(y, rh - 1 - y) / 6, 0, 1); nn = norm(noise(rh, N, 1.7)); q = np.clip(e + (nn - .5) * .6, 0, 1)[..., None]; put(y0 + r * rh, 0, c * q + ramp(nn, (124, 99, 69), (174, 144, 105)) * (1 - q) * .8, h * .5 + .3 * e, .07)
y0, rh, n = band("plank")
for r in range(n):
    c, h = wood(rh, N, (BROWN, GREY, HONEY)[r], 4, 20); y = np.arange(rh)[:, None]; e = np.clip(np.minimum(y, rh - 1 - y) / 2, 0, 1); ad = .5 + .5 * np.sin(np.arange(N)[None] * 2 * np.pi * 64 / N + norm(noise(rh, N, 2)) * 5); put(y0 + r * rh, 0, c * (.45 + .55 * e)[..., None] * (.93 + .1 * ad)[..., None], (h * .5 + .35 + ad * .1) * e, .07)
rgb[1854:1856], hgt[1854:1856] = rgb[1853], hgt[1853]                   # 128 rows / 3 leaves two spare lines


# ---------- cells ----------
def cell(k): x0, y0, x1, y1 = L["cells"][k]; h, w = y1 - y0, x1 - x0; y, x = np.mgrid[0:h, 0:w]; return y0, x0, h, w, y, x
for k in ("logend_a", "logend_b"):
    y0, x0, h, w, y, x = cell(k); cx, cy = rng.uniform(.44, .56, 2); d = np.hypot((x - cx * w), (y - cy * h) * w / h) + norm(noise(h, w, 2.2)) * 10; an = np.arctan2((y - cy * h) * w / h, x - cx * w); ring = .5 + .5 * np.sin(d * .8); cr = np.clip(1 - np.abs(np.sin(an * 2.5 + rng.uniform(0, 6))) * d / 5, 0, 1) * (d > 4)
    put(y0, x0, ramp(ring * .5 + norm(noise(h, w, 1.2)) * .5, (98, 73, 49), (150, 119, 84), (184, 153, 114)) * (1 - .6 * cr)[..., None] * np.clip(1.25 - d / w * .7, .5, 1)[..., None], .6 - .3 * cr + .1 * ring, .05)
wool = lambda h, w: ramp(norm(noise(h, w, 1.3)), (186, 170, 138), (222, 210, 182))
def weave(k, mask):
    y0, x0, h, w, y, x = cell(k); wv = .84 + .16 * (np.sin(x * 1.6) * np.sin(y * 1.6)); m = mask(y / h, x, h, w); put(y0, x0, np.where(m[..., None], wool(h, w), 205) * wv[..., None], .5 + .1 * wv, .02); alpha[y0:y0 + h, x0:x0 + w] = np.where(m, 1, .06)
def zig(v, x, p, a, b): z = np.abs(x % p - p / 2) / (p / 2); return (v > a) & (v < a + (b - a) * (.15 + .85 * z))
weave("cloth", lambda v, x, h, w: zig(v, x, 32, .06, .26) | zig(1 - v, x, 32, .06, .26) | ((np.abs(x % 64 - 32) / 30 + np.abs(v - .5) / .13 < 1) & (np.abs(x % 64 - 32) / 30 + np.abs(v - .5) / .13 > .5)) | ((v > .02) & (v < .045)) | ((v > .955) & (v < .98)) | ((v > .3) & (v < .32)) | ((v > .68) & (v < .7)))
# banner: motifs of the painted pottery from Fetele Albe (friezes of sharp triangles, circles with an inscribed cross); the banner itself is interpretation
def motif(v, x, h, w):
    u = (x - w / 2) / (w / 2); y = (v - .5) * 2 * h / w; R, T = np.hypot(u, y), np.arctan2(y, u); ring = (np.abs(R - .5) < .05) | (np.abs(R - .4) < .02); cross = (R < .36) & ((np.abs(u) < .035 + .28 * np.abs(y)) & (np.abs(y) > .05) | (np.abs(y) < .035 + .28 * np.abs(u)) & (np.abs(u) > .05)); tri = zig(v, x, w / 7, .06, .2) | zig(1 - v, x, w / 7, .06, .2); dots = (np.hypot((x % (w / 7)) - w / 14, (np.minimum(v, 1 - v) - .235) * h) < 2.6)
    return ring | cross | tri | dots | (v < .045) | (v > .955)
weave("banner", motif)
# oval shield: vegetal scroll as on the Dacian shields of Trajan's Column pedestal; field takes the player colour
y0, x0, h, w, y, x = cell("shield"); u, v = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2); R, T = np.hypot(u, v), np.arctan2(v, u); rim, boss = R > .87, R < .2; pet = (np.abs(R - .5 - .13 * np.cos(6 * T)) < .04) | ((np.abs(np.sin(3 * T)) < .13) & (R > .2) & (R < .62)) | (np.abs(R - .77) < .025)
c = np.where(pet[..., None], np.array([214, 188, 120.]), 208.) * (.85 + .15 * norm(noise(h, w, 1.2)))[..., None]; c = np.where((rim | boss)[..., None], ramp(norm(noise(h, w, 1.4)), (74, 68, 62), (132, 122, 108)), c); put(y0, x0, c, .45 + .25 * boss * np.cos(R * 7) + .12 * rim + .06 * pet, .15); spec[y0:y0 + h, x0:x0 + w][rim | boss] = .55; alpha[y0:y0 + h, x0:x0 + w] = np.where(pet | rim | boss, 1, .06)
y0, x0, h, w, y, x = cell("wattle"); row = y // 8; ph = np.sin(x * 2 * np.pi / 42 + (row % 2) * np.pi); g = norm(noise(h, w, 1.3, 10, 1)); s = np.sin((y % 8) / 8 * np.pi); put(y0, x0, ramp(g, (80, 58, 38), (140, 110, 74), (172, 143, 103)) * (.35 + .65 * s * (.72 + .28 * ph))[..., None], .2 + .6 * s * (.6 + .4 * ph))
y0, x0, h, w, y, x = cell("clayfloor"); g = norm(noise(h, w, 1.8)); put(y0, x0, ramp(g, (104, 86, 63), (139, 117, 88), (163, 142, 111)), .4 + .2 * g, .03)
y0, x0, h, w, y, x = cell("pottery"); g = norm(noise(h, w, 1.5, .5, 3)); bd = (np.abs(y - .3 * h) < 4) | (np.abs(y - .36 * h) < 2) | (np.abs(y - .45 * h - 5 * np.sin(x * 2 * np.pi / 16)) < 2.5); c = ramp(g, (118, 76, 50), (163, 108, 71), (188, 133, 91)); put(y0, x0, np.where(bd[..., None], c * .5, c), .5 - .15 * bd, .12)
y0, x0, h, w, y, x = cell("iron"); g = norm(noise(h, w, 1.4)); put(y0, x0, ramp(g, (48, 44, 42), (84, 76, 70), (122, 94, 72)), .5 + .15 * g, .5)
y0, x0, h, w, y, x = cell("dark"); put(y0, x0, np.full((h, w, 3), (22., 17, 14)), np.full((h, w), .5), 0)
y0, x0, h, w, y, x = cell("rope"); s = .5 + .5 * np.sin((x + y) * .5); put(y0, x0, ramp(s, (88, 70, 46), (172, 146, 102)), s)
# embossed iron disc of the kind nailed to temple doors (concentric circles, petals)
y0, x0, h, w, y, x = cell("disc"); u, v = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2); R, T = np.hypot(u, v), np.arctan2(v, u); em = .5 + .22 * np.cos(R * 26) * (R > .55) + .3 * ((R < .52) & (np.abs(np.sin(3 * T)) < 1 - R * 1.7)) + .3 * (R < .1); g = norm(noise(h, w, 1.4)); c = ramp(np.clip(em * .8 + g * .25, 0, 1), (44, 40, 38), (92, 82, 72), (150, 132, 108)); put(y0, x0, c, em * .8, .5)
# plank door leaf with strap hinges and nail heads
y0, x0, h, w, y, x = cell("door"); c, g = np.zeros((h, w, 3)), np.zeros((h, w))
for i in range(4): a, b = i * w // 4, (i + 1) * w // 4; q, r_ = wood(b - a, h, HONEY if i % 2 else BROWN, 1, 14); e = np.clip(np.minimum(np.arange(b - a), b - a - 1 - np.arange(b - a)) / 2, 0, 1)[None]; c[:, a:b] = np.swapaxes(q, 0, 1) * (.4 + .6 * e)[..., None] * rng.uniform(.9, 1.05); g[:, a:b] = (np.swapaxes(r_, 0, 1) * .4 + .4) * e
sm = np.zeros((h, w), bool)
for v0 in (.18, .8): sm |= (np.abs(y - v0 * h) < 7 - 3 * x / w) & (x < w * .92)
nail = (np.hypot((x % 24) - 12, np.abs(y - .5 * h) - 4) < 3.2) & (np.abs(y - .5 * h) < 9); ir = ramp(norm(noise(h, w, 1.4)), (50, 46, 44), (92, 82, 74)); c = np.where((sm | nail)[..., None], ir, c); put(y0, x0, c, np.where(sm | nail, .85, g), .07); spec[y0:y0 + h, x0:x0 + w][sm | nail] = .5

gy, gx = np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0), np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1); n = np.dstack([-gx * 3.0, -gy * 3.0, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
u8 = lambda a: np.clip(a, 0, 255).astype("u1"); out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else H / "textures"; out.mkdir(parents=True, exist_ok=True)
Image.fromarray(np.dstack([u8(rgb), u8(alpha * 255)])).save(out / "dac_trim.png", optimize=True); Image.fromarray(np.dstack([u8(n * 127.5 + 127.5), u8(hgt * 255)])).save(out / "dac_trim_norm.png", optimize=True)
Image.fromarray(u8(np.dstack([spec, spec, spec * .95]) * 255)).resize((N // 2, N // 2), Image.BOX).save(out / "dac_trim_spec.png", optimize=True)
