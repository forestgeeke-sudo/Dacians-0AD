# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Ground-contact box of a building, used for obstruction and footprint sizes. numpy only (also imported inside Blender)."""
import numpy as np
_W = np.array([[i, j, 12 - i - j] for i in range(13) for j in range(13 - i)]) / 12


def solid_box(t, lo_z=.3, hi_z=1.6, c=.25):
    """t: (n,3,3) triangles, Z up. Samples geometry between lo_z and hi_z above ground on a grid, closes small gaps and returns
    [x0, y0, x1, y1] of the largest connected blob, so loose items near the building do not count. None if nothing is there."""
    t = t[(t[:, :, 2].max(1) > lo_z) & (t[:, :, 2].min(1) < hi_z)]
    if not len(t): return None
    w = _W
    big = np.linalg.norm(t.max(1) - t.min(1), axis=1) > 12 * c * 1.5              # subdivide very large triangles so that sampling has no holes
    for _ in range(4):
        if not big.any(): break
        b = t[big]; m = (b + np.roll(b, -1, 1)) / 2; t = np.concatenate([t[~big], np.stack([b[:, 0], m[:, 0], m[:, 2]], 1), np.stack([m[:, 0], b[:, 1], m[:, 1]], 1), np.stack([m[:, 2], m[:, 1], b[:, 2]], 1), m]); big = np.linalg.norm(t.max(1) - t.min(1), axis=1) > 12 * c * 1.5
    p = np.einsum("kv,nvd->nkd", w, t).reshape(-1, 3); p = p[(p[:, 2] > lo_z) & (p[:, 2] < hi_z)]
    if not len(p): return None
    q = np.floor(p[:, :2] / c).astype(int); lo = q.min(0); g = np.zeros(q.max(0) - lo + 5, bool); g[tuple((q - lo + 2).T)] = True
    g |= np.roll(g, 1, 0) | np.roll(g, -1, 0) | np.roll(g, 1, 1) | np.roll(g, -1, 1)
    lab = np.arange(1, g.size + 1).reshape(g.shape) * g
    while True:
        n = np.maximum.reduce([lab, np.roll(lab, 1, 0), np.roll(lab, -1, 0), np.roll(lab, 1, 1), np.roll(lab, -1, 1)]) * g
        if (n == lab).all(): break
        lab = n
    ids, cn = np.unique(lab[lab > 0], return_counts=True); i = np.argwhere(lab == ids[cn.argmax()]); a, b = (i.min(0) + 1 + lo - 2) * c, (i.max(0) - 1 + 1 + lo - 2) * c
    return [float(x) for x in (*a, *b)]
