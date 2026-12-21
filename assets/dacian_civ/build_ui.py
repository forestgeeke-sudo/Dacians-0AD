# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Civilization emblem and rally banner, drawn procedurally (images: CC BY-SA 3.0).
The emblem follows the round iron ornaments with raised bosses and rosettes found nailed to timber doors at the Orastie sites; the exact pattern is ours."""
import pathlib
import numpy as np
from PIL import Image, ImageFilter
M = pathlib.Path(__file__).resolve().parents[2] / "mods/dacians/art/textures"; rng = np.random.default_rng(3)


def light(h, col, spec=.5, k=9.0):
    gy, gx = np.gradient(h * k); n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); L = np.array([-.5, -.62, .6]); L /= np.linalg.norm(L); d = np.clip(n @ L, 0, 1); s = np.clip(2 * d * n[..., 2] - L[2], 0, 1) ** 14
    return np.clip(col * (.28 + .95 * d)[..., None] + 255 * spec * s[..., None], 0, 255)


def emblem(S=1024):
    y, x = np.mgrid[0:S, 0:S]; X, Y = (x - S / 2 + .5) / (S * .485), (y - S / 2 + .5) / (S * .485); r = np.hypot(X, Y); a = np.arctan2(X, -Y); dome = lambda d, w: np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)); W = S / 1024 * 60
    h = .25 * np.sqrt(np.clip(1 - (r * .8) ** 2, 0, 1)) + .16 * dome(r - .93, .07) + .07 * dome(r - .60, .028) + .07 * dome(r - .245, .025) + .30 * dome(r, .19)
    for i in range(16): t = 2 * np.pi * i / 16; h = np.maximum(h, .20 + .15 * dome(np.hypot(X - .765 * np.sin(t), Y + .765 * np.cos(t)), .062))
    pet = 6; q = (a / (2 * np.pi) * pet) % 1 - .5; u = (r - .275) / .30; wid = .46 * np.sin(np.clip(u, 0, 1) * np.pi) ** .7; leaf = np.clip(1 - np.abs(q) / np.maximum(wid, 1e-3), 0, 1) * (u > 0) * (u < 1); h += .11 * np.sqrt(leaf)
    g = rng.standard_normal((S, S)); g = np.asarray(Image.fromarray(((g - g.min()) / np.ptp(g) * 255).astype("u1")).filter(ImageFilter.GaussianBlur(5)), float); g = (g - g.mean()) / g.std()
    raised = (leaf > .04) | ((r > .86) & (r < 1)) | (r < .19); base = np.where(raised[..., None], np.array([196, 138, 66.]), np.array([92, 88, 86.])) * (1 + .07 * g)[..., None]; boss = np.zeros((S, S), bool)
    for i in range(16): t = 2 * np.pi * i / 16; boss |= np.hypot(X - .765 * np.sin(t), Y + .765 * np.cos(t)) < .062
    base[boss] = np.array([206, 160, 92]) * (1 + .05 * g[boss])[:, None]; c = light(h + .0018 * g, base, .55, W); al = np.clip((1 - r) * S * .3, 0, 1) * 255
    im = Image.fromarray(np.dstack([c, al]).astype("u1")).resize((128, 128), Image.LANCZOS); p = M / "ui/session/portraits/emblems/emblem_dacians.png"; p.parent.mkdir(parents=True, exist_ok=True); im.save(p); return im


def banner(em, S=512):
    """Same layout as the shipped rally banners: cloth top left, pole wood on the right and at the bottom."""
    y, x = np.mgrid[0:S, 0:S]; w, b = int(.84 * S), int(.88 * S); f = np.asarray(Image.fromarray((rng.random((S, S)) * 255).astype("u1")).filter(ImageFilter.GaussianBlur(9)), float); f = (f - f.mean()) / f.std(); fold = 1 + .10 * np.sin((x + y * .25) * 2 * np.pi / 74) + .05 * f
    c = np.array([118, 40, 30.]) * fold[..., None]; al = np.full((S, S), 255.); cream = np.array([214, 196, 158.])
    for y0, d in ((26, 1), (b - 96, -1)): z = np.abs(x % 36 - 18) / 18; t = (y - y0) if d > 0 else (y0 + 34 - y); m = ((t > 0) & (t < 34 * (1 - z))) | (np.abs(y - (y0 - 7)) < 3) | (np.abs(y - (y0 + 41)) < 3); c[m] = cream * fold[m][:, None]
    e = np.asarray(em.resize((236, 236), Image.LANCZOS), float); ex, ey = (w - 236) // 2, 88; k = e[..., 3:] / 255; c[ey:ey + 236, ex:ex + 236] = c[ey:ey + 236, ex:ex + 236] * (1 - k) + e[..., :3] * k
    fr = (y > b - 40) & (y < b) & (x < w); al[fr & ((x // 7) % 2 == 0)] = 0; al[fr & (y > b - 6)] = 0; wood = (x >= w) | (y >= b); g = np.where(x >= w, np.sin(x * .7 + f * 2), np.sin(y * .7 + f * 2)); c[wood] = (np.array([128, 96, 66.]) * (1 + .16 * g)[..., None])[wood]
    p = M / "skins/props/banner_dacian.png"; p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(np.dstack([c, al]).clip(0, 255).astype("u1")).resize((256, 256), Image.LANCZOS).save(p)


def portrait(render, name):
    """Transparent render of a unit -> 128 px portrait: bust crop on a dark vignette, like the shipped portraits."""
    im = Image.open(render).convert("RGBA"); a = np.asarray(im)[..., 3]; ys, xs = np.nonzero(a > 128); col = np.asarray(im)[ys.min():, :, 3]; H = ys.max() - ys.min(); s = int(H * .52)
    head = [i for i in range(ys.min(), ys.max()) if (a[i] > 128).sum() > .055 * H][0]; cx = int(np.median(np.nonzero(a[head + int(.30 * H)] > 128)[0])); im = im.crop((cx - s // 2, head - int(.05 * H), cx + s - s // 2, head - int(.05 * H) + s)).resize((256, 256), Image.LANCZOS)
    y, x = np.mgrid[0:256, 0:256]; d = np.hypot(x - 128, y - 110) / 180; bg = np.array([96, 84, 66.]) * np.clip(1.05 - d, .12, 1)[..., None]; o = Image.fromarray(np.dstack([bg, np.full((256, 256), 255)]).astype("u1")); o.alpha_composite(im); p = M / f"ui/session/portraits/units/dac/{name}.png"; p.parent.mkdir(parents=True, exist_ok=True); o.convert("RGB").resize((128, 128), Image.LANCZOS).save(p)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1: [portrait(a, pathlib.Path(a).name.split("_three")[0]) for a in sys.argv[1:]]
    else: banner(emblem())
