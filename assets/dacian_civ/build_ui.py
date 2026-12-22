# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Civilization emblem and rally banner, drawn procedurally (images: CC BY-SA 3.0).
The emblem is the wolf-headed draco of Trajan's Column in bronze on a dark green disc; the ring of bosses follows the round ornaments found nailed to
timber doors at the Orastie sites. The composition is ours."""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
M = pathlib.Path(__file__).resolve().parents[2] / "mods/dacians/art/textures"; rng = np.random.default_rng(3)


def light(h, col, spec=.5, k=9.0):
    gy, gx = np.gradient(h * k); n = np.dstack([-gx, -gy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); L = np.array([-.5, -.62, .6]); L /= np.linalg.norm(L); d = np.clip(n @ L, 0, 1); s = np.clip(2 * d * n[..., 2] - L[2], 0, 1) ** 14
    return np.clip(col * (.28 + .95 * d)[..., None] + 255 * spec * s[..., None], 0, 255)


def emblem(S=1024):
    y, x = np.mgrid[0:S, 0:S]; X, Y = (x - S / 2 + .5) / (S * .485), (y - S / 2 + .5) / (S * .485); r = np.hypot(X, Y); a = np.arctan2(X, -Y); dome = lambda d, w: np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)); W = S / 1024 * 60
    h = .25 * np.sqrt(np.clip(1 - (r * .8) ** 2, 0, 1)) + .16 * dome(r - .93, .07) + .05 * dome(r - .675, .014)
    for i in range(16): t = 2 * np.pi * i / 16; h = np.maximum(h, .20 + .15 * dome(np.hypot(X - .765 * np.sin(t), Y + .765 * np.cos(t)), .062))
    # the draco: a serpent's body along three quarters of a circle, growing into a wolf's neck; the head in profile with open jaws
    A = np.degrees(np.arctan2(Y - .05, X)) % 360; t = np.clip((A - 28) / 236, 0, 1); wid = .022 + .145 * t ** .9; d = np.abs(np.hypot(X, Y - .05) - (.44 - .03 * t)) / wid; body = (d < 1) & (A > 26) & (A < 292)
    def mask(*P): m = Image.new("L", (S, S)); [ImageDraw.Draw(m).polygon([(S / 2 + u * S * .485, S / 2 + v * S * .485) for u, v in p], fill=255) for p in P]; return m
    head = mask([(-.20, -.50), (-.30, -.70), (-.10, -.60), (-.04, -.55), (.10, -.545), (.19, -.51), (.27, -.43), (.45, -.415), (.545, -.385), (.555, -.32), (.48, -.295), (.34, -.285), (.20, -.255), (.31, -.17), (.44, -.115), (.46, -.07), (.37, -.035), (.20, -.06), (.05, -.12), (-.08, -.20), (-.16, -.26)],
        *[[(u - .028, -.30), (u + .028, -.30), (u + .008, -.21)] for u in (.49, .40, .32)], *[[(u - .025, -.115 - k), (u + .025, -.105 - k), (u + .012, -.195 - k)] for u, k in ((.415, .0), (.34, .025))], [(.0, -.56), (-.12, -.72), (.09, -.54)])
    f = np.asarray(head, float) / 255; H = sum(np.asarray(head.filter(ImageFilter.GaussianBlur(S * q)), float) / 255 for q in (.004, .012, .024)) / 3 * f; eye = np.hypot((X - .155) / .045, (Y + .425 - .25 * (X - .155)) / .024) < 1
    rib = .84 + .16 * np.cos(A * np.pi / 6 + 2.2 * d) * (t < .93); h = np.maximum(h, np.where(body, .17 + .15 * np.sqrt(np.clip(1 - d ** 2, 0, 1)) * rib, 0)); h = np.where(f > .5, np.maximum(h, .20 + .15 * H), h); h = np.where(eye, .16, h)
    g = rng.standard_normal((S, S)); g = np.asarray(Image.fromarray(((g - g.min()) / np.ptp(g) * 255).astype("u1")).filter(ImageFilter.GaussianBlur(5)), float); g = (g - g.mean()) / g.std()
    raised = (body | (f > .5) | ((r > .86) & (r < 1))) & ~eye; base = np.where(raised[..., None], np.array([204, 148, 74.]), np.array([44, 74, 58.])) * (1 + .07 * g)[..., None]; boss = np.zeros((S, S), bool)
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
