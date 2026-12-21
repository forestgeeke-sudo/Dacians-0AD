# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Game DDS/PNG -> Pillow images. The engine's cached DDS files are stored bottom row first."""
from __future__ import annotations
import io, struct
from PIL import Image


def load(vfs, path, max_size=None):
    real = vfs.texture(path)
    if real is None: return None
    d = vfs.read(real); im = Image.open(io.BytesIO(d))
    if real.lower().endswith(".dds"):
        # skip to a smaller mip when only a preview is wanted
        h, w = struct.unpack_from("<II", d, 12)
        im = im.convert("RGBA") if im.mode != "RGB" else im
    if max_size and max(im.size) > max_size: im.thumbnail((max_size, max_size), Image.BOX)
    return im
