# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""PMP terrain codec (version 7). Verified against CMapReader::UnpackTerrain / CMapWriter::PackTerrain.

Arrays are exposed as [row z][column x] over the whole map; on disk tiles are grouped in 16x16 patches.
Heights are u16; metres = value / 92. A tile is 4 m wide.
"""
from __future__ import annotations
import struct
from dataclasses import dataclass
import numpy as np

PATCH = 16
TILE = 4.0
HEIGHT_PER_M = 92.0
_TILE = np.dtype([("t1", "<u2"), ("t2", "<u2"), ("prio", "<u4")])


@dataclass
class PMP:
    heights: np.ndarray    # (P*16+1, P*16+1) u16
    textures: list         # terrain texture tags (names from art/terrains)
    tex1: np.ndarray       # (P*16, P*16) u16 index into textures
    tex2: np.ndarray       # same; 0xFFFF = none (the engine ignores it but it is preserved)
    priority: np.ndarray   # (P*16, P*16) u32 blend priority
    version: int = 7
    trailing: bytes = b""  # unknown data after the known fields, kept verbatim

    @property
    def patches(self):
        return self.tex1.shape[0] // PATCH

    @property
    def size_m(self):
        return self.tex1.shape[0] * TILE

    def height_m(self):
        return self.heights / HEIGHT_PER_M

    def sample(self, x, z):
        """Bilinear ground height in metres."""
        h, n = self.heights, self.heights.shape[0] - 1
        fx, fz = np.clip(x / TILE, 0, n - 1e-6), np.clip(z / TILE, 0, n - 1e-6)
        i, j = int(fx), int(fz); u, v = fx - i, fz - j
        return ((h[j, i] * (1 - u) + h[j, i + 1] * u) * (1 - v) + (h[j + 1, i] * (1 - u) + h[j + 1, i + 1] * u) * v) / HEIGHT_PER_M

    def texture_index(self, name):
        if name not in self.textures:
            self.textures.append(name)
        return self.textures.index(name)


def _to_grid(a, p):
    return a.reshape(p, p, PATCH, PATCH).transpose(0, 2, 1, 3).reshape(p * PATCH, p * PATCH)


def _to_patches(a, p):
    return a.reshape(p, PATCH, p, PATCH).transpose(0, 2, 1, 3).reshape(-1)


def read_pmp(data: bytes) -> PMP:
    if data[:4] != b"PSMP":
        raise ValueError("not a PMP file")
    ver, _size = struct.unpack_from("<II", data, 4)
    if ver != 7:
        raise ValueError(f"unsupported PMP version {ver} (the 0.28 engine reads only 7)")
    p, = struct.unpack_from("<I", data, 12)
    o = 16; n = p * PATCH + 1
    h = np.frombuffer(data, "<u2", n * n, o).reshape(n, n).copy(); o += n * n * 2
    nt, = struct.unpack_from("<I", data, o); o += 4
    names = []
    for _ in range(nt):
        ln, = struct.unpack_from("<I", data, o); o += 4
        names.append(data[o:o + ln].decode("latin-1")); o += ln
    c = (p * PATCH) ** 2
    t = np.frombuffer(data, _TILE, c, o); o += c * _TILE.itemsize
    return PMP(h, names, *(_to_grid(t[k], p).copy() for k in ("t1", "t2", "prio")), ver, data[o:])


def write_pmp(m: PMP) -> bytes:
    p = m.patches
    if m.tex1.max() >= len(m.textures):
        raise ValueError("tile refers to a texture that is not in the list")
    t = np.zeros((p * PATCH) ** 2, _TILE)
    for k, a in (("t1", m.tex1), ("t2", m.tex2), ("prio", m.priority)):
        t[k] = _to_patches(a, p)
    body = [struct.pack("<I", p), m.heights.astype("<u2").tobytes(), struct.pack("<I", len(m.textures))]
    for s in m.textures:
        b = s.encode("latin-1"); body.append(struct.pack("<I", len(b)) + b)
    body += [t.tobytes(), m.trailing]
    body = b"".join(body)
    return b"PSMP" + struct.pack("<II", m.version, len(body)) + body
