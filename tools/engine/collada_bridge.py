# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Runs the engine's own COLLADA converter (libCollada) outside the game. Started by zeroad.engine inside the game's runtime.
argv: LIB SKELETONS_XML_OR_- IN.dae OUT.pmd|OUT.psa [IN OUT ...]   Prints one JSON line per file."""
import ctypes, json, sys
L = ctypes.CDLL(sys.argv[1]); LOG = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.c_int, ctypes.c_char_p); OUT = ctypes.CFUNCTYPE(None, ctypes.c_void_p, ctypes.POINTER(ctypes.c_char), ctypes.c_uint)
msgs, buf = [], bytearray(); lg = LOG(lambda _, s, t: msgs.append((("info", "warning", "error")[s], t.decode("utf-8", "replace")))); wr = OUT(lambda _, d, n: buf.extend(ctypes.string_at(d, n)))
L.set_logger(lg, None)
if sys.argv[2] != "-": [L.set_skeleton_definitions(s, len(s)) for s in open(sys.argv[2], "rb").read().split(b"\n<!-- next file -->\n")]
for i in range(3, len(sys.argv), 2):
    msgs.clear(); buf.clear(); f = L.convert_dae_to_psa if sys.argv[i + 1].endswith(".psa") else L.convert_dae_to_pmd; r = f(open(sys.argv[i], "rb").read() + b"\0", wr, None)
    if buf: open(sys.argv[i + 1], "wb").write(buf)
    print(json.dumps(dict(file=sys.argv[i], result=r, bytes=len(buf), messages=msgs)))
