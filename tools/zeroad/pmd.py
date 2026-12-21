# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""PMD (static/skinned mesh) and PSA (animation) codecs. Layout verified against
source/graphics/ModelDef.cpp, SkeletonAnimDef.cpp and source/collada/PMDConvert.cpp (v0.28.0).

Game space: left-handed, X right, Y up, Z forward, 1 unit = 1 metre.
"""
from __future__ import annotations
import struct
from dataclasses import dataclass, field
import numpy as np

NO_BONE = 0xFF


@dataclass
class PropPoint:
    name: str
    pos: tuple
    rot: tuple = (0.0, 0.0, 0.0, 1.0)  # x y z w
    bone: int = NO_BONE


@dataclass
class PMD:
    pos: np.ndarray            # (n,3) f32
    normal: np.ndarray         # (n,3) f32
    uvs: np.ndarray            # (n,sets,2) f32
    faces: np.ndarray          # (m,3) u16
    bone_idx: np.ndarray = None    # (n,4) u8
    bone_wgt: np.ndarray = None    # (n,4) f32
    bones: np.ndarray = None       # (b,7) f32: translation, quaternion xyzw
    props: list = field(default_factory=lambda: [PropPoint("root", (0.0, 0.0, 0.0))])
    version: int = 4

    @property
    def skinned(self):
        return self.bones is not None and len(self.bones) > 0

    def bounds(self):
        return self.pos.min(0), self.pos.max(0)


def _vdtype(sets):
    return np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("uv", "<f4", (sets, 2)), ("bi", "u1", 4), ("bw", "<f4", 4)])


def read_pmd(data: bytes) -> PMD:
    if data[:4] != b"PSMD":
        raise ValueError("not a PMD file")
    ver, _size = struct.unpack_from("<II", data, 4)
    o = 12
    n, = struct.unpack_from("<I", data, o); o += 4
    sets = 1
    if ver >= 4:
        sets, = struct.unpack_from("<I", data, o); o += 4
    dt = _vdtype(sets)
    v = np.frombuffer(data, dt, n, o); o += dt.itemsize * n
    nf, = struct.unpack_from("<I", data, o); o += 4
    f = np.frombuffer(data, "<u2", nf * 3, o).reshape(-1, 3); o += nf * 6
    nb, = struct.unpack_from("<I", data, o); o += 4
    b = np.frombuffer(data, "<f4", nb * 7, o).reshape(-1, 7); o += nb * 28
    props = []
    if ver >= 2:
        np_, = struct.unpack_from("<I", data, o); o += 4
        for _ in range(np_):
            ln, = struct.unpack_from("<I", data, o); o += 4
            nm = data[o:o + ln].decode("utf-8"); o += ln
            vals = struct.unpack_from("<7fB", data, o); o += 29
            props.append(PropPoint(nm, vals[:3], vals[3:7], vals[7]))
    if ver <= 2:
        props.append(PropPoint("root", (0.0, 0.0, 0.0)))
    if o != len(data):
        raise ValueError(f"PMD: {len(data) - o} trailing bytes")
    m = PMD(v["p"].copy(), v["n"].copy(), v["uv"].copy(), f.copy(), v["bi"].copy(), v["bw"].copy(), b.copy(), props, ver)
    if ver <= 2 and nb:  # old files store vertices relative to the bind pose
        m.pos, m.normal = _skin_rest(m)
    return m


def write_pmd(m: PMD) -> bytes:
    n, sets = len(m.pos), m.uvs.shape[1]
    if n > 65535:
        raise ValueError(f"PMD uses 16-bit indices; {n} vertices is too many")
    v = np.zeros(n, _vdtype(sets))
    v["p"], v["n"], v["uv"] = m.pos, m.normal, m.uvs
    v["bi"] = 0xFF if m.bone_idx is None else m.bone_idx
    if m.bone_wgt is not None:
        v["bw"] = m.bone_wgt
    out = [struct.pack("<II", n, sets), v.tobytes(), struct.pack("<I", len(m.faces)), m.faces.astype("<u2").tobytes()]
    b = np.zeros((0, 7), "<f4") if m.bones is None else m.bones
    out += [struct.pack("<I", len(b)), b.astype("<f4").tobytes(), struct.pack("<I", len(m.props))]
    for p in m.props:
        nm = p.name.encode()
        out.append(struct.pack("<I", len(nm)) + nm + struct.pack("<7fB", *p.pos, *p.rot, p.bone))
    body = b"".join(out)
    return b"PSMD" + struct.pack("<II", 4, len(body)) + body


def quat_mat(q):
    """(...,4) xyzw -> (...,3,3), the standard formula used by CQuaternion::ToMatrix."""
    q = np.asarray(q, float)
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1),
                     np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1),
                     np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)


def _skin_rest(m):
    R, t = quat_mat(m.bones[:, 3:]), m.bones[:, :3]
    P, N = np.zeros_like(m.pos), np.zeros_like(m.normal)
    for k in range(4):
        i = m.bone_idx[:, k]; ok = i < len(m.bones); w = m.bone_wgt[ok, k][:, None]; j = i[ok]
        P[ok] += w * (np.einsum("nij,nj->ni", R[j], m.pos[ok]) + t[j])
        N[ok] += w * np.einsum("nij,nj->ni", R[j], m.normal[ok])
    return P.astype("f4"), N.astype("f4")


@dataclass
class PSA:
    name: str
    frame_time: float          # milliseconds
    keys: np.ndarray           # (frames, bones, 7): translation, quaternion xyzw


def read_psa(data: bytes) -> PSA:
    if data[:4] != b"PSSA":
        raise ValueError("not a PSA file")
    o = 12
    ln, = struct.unpack_from("<I", data, o); o += 4
    name = data[o:o + ln].decode("utf-8", "replace"); o += ln
    ft, nk, nf = struct.unpack_from("<fII", data, o); o += 12
    k = np.frombuffer(data, "<f4", nk * nf * 7, o).reshape(nf, nk, 7)
    return PSA(name, ft, k.copy())
