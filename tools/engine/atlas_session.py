# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Drive Atlas on its own virtual display: open a map, take screenshots, optionally click/type. Never touches the real desktop.

  atlas_session.py --display 101 --mods public,dacians_dev,view --mod dacians_dev=DIR --mod view=DIR  shot:OUT.png  [click:X,Y] [move:X,Y] [type:TEXT] [key:Return] [zoom:N] [wait:S] [stable:S] [win]

Actions run in order after the map has rendered. Uses Xvfb, ImageMagick `import`, libX11 and libXtst. Everything it starts is stopped at the end."""
import argparse, ctypes, os, pathlib, signal, subprocess, sys, time, hashlib
a = argparse.ArgumentParser(); a.add_argument("--game", action="store_true", help="open the main menu instead of Atlas (menus only: never start a match)"); a.add_argument("--display", type=int, default=101); a.add_argument("--mods", default="public"); a.add_argument("--mod", action="append", default=[]); a.add_argument("--profile"); a.add_argument("--size", default="1600x1000"); a.add_argument("--timeout", type=int, default=80); a.add_argument("actions", nargs="*"); o = a.parse_args()
H = pathlib.Path(__file__).resolve().parent; D = f":{o.display}"; W, Hh = map(int, o.size.split("x")); prof = pathlib.Path(o.profile or pathlib.Path.home() / f".cache/dacians-0ad/profile-{o.display}")
if pathlib.Path(f"/tmp/.X{o.display}-lock").exists(): sys.exit(f"display {D} is in use; choose another with --display")
xv = subprocess.Popen(["Xvfb", D, "-screen", "0", o.size + "x24", "+extension", "GLX", "-nolisten", "tcp"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(.7)
log = open(prof.with_suffix(".out"), "w"); cmd = [str(H / "run-isolated.sh"), "--display", D] + [x for m in o.mod for x in ("--mod", m)] + ["--"] + ([] if o.game else ["-editor"]) + ["-mod=mod"] + ["-mod=" + m for m in o.mods.split(",")]
g = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env={**os.environ, "ZEROAD_PROFILE": str(prof)}, start_new_session=True)
X = ctypes.CDLL("libX11.so.6"); T = ctypes.CDLL("libXtst.so.6"); X.XOpenDisplay.restype = ctypes.c_void_p; UL = ctypes.c_ulong; d = ctypes.c_void_p(X.XOpenDisplay(D.encode())); X.XDefaultRootWindow.restype = UL; root = UL(X.XDefaultRootWindow(d)); X.XStringToKeysym.restype = UL;
HND = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)(lambda *_: 0); X.XSetErrorHandler(HND)
class A(ctypes.Structure): _fields_ = [("x", ctypes.c_int), ("y", ctypes.c_int), ("w", ctypes.c_int), ("h", ctypes.c_int), ("bw", ctypes.c_int), ("depth", ctypes.c_int), ("visual", ctypes.c_void_p), ("root", UL), ("cls", ctypes.c_int), ("bg", ctypes.c_int), ("wg", ctypes.c_int), ("bs", ctypes.c_int), ("bp", UL), ("bpx", UL), ("su", ctypes.c_int), ("cm", UL), ("mi", ctypes.c_int), ("map_state", ctypes.c_int), ("pad", ctypes.c_long * 8)]
def windows():
    r, p, c, n = UL(), UL(), ctypes.POINTER(UL)(), ctypes.c_uint(); X.XQueryTree(d, root, ctypes.byref(r), ctypes.byref(p), ctypes.byref(c), ctypes.byref(n)); out = []
    for i in range(n.value):
        w = c[i]; t = A(); nm = ctypes.c_char_p()
        if X.XGetWindowAttributes(d, UL(w), ctypes.byref(t)) and t.map_state == 2 and t.w > 60: X.XFetchName(d, UL(w), ctypes.byref(nm)); out.append((w, t.x, t.y, t.w, t.h, (nm.value or b"").decode("utf8", "replace")))
    return out
def shot(f): subprocess.run(["import", "-display", D, "-window", "root", f], check=True)
def key(ks, shift=False):
    k = X.XKeysymToKeycode(d, UL(ks)); s = X.XKeysymToKeycode(d, UL(0xffe1))
    if shift: T.XTestFakeKeyEvent(d, s, 1, 0)
    T.XTestFakeKeyEvent(d, k, 1, 0); T.XTestFakeKeyEvent(d, k, 0, 0)
    if shift: T.XTestFakeKeyEvent(d, s, 0, 0)
    X.XSync(d, 0); time.sleep(.03)
def focus():
    w = windows()
    if w: X.XSetInputFocus(d, UL(w[-1][0]), 1, 0); X.XSync(d, 0)
def stable(limit):
    tmp = str(prof.with_suffix(".tmp.png")); last = None; t = time.time(); same = 0
    while time.time() - t < limit:
        subprocess.run(["import", "-display", D, "-window", "root", "-crop", f"{W - 320}x{Hh - 100}+310+90", "-resize", "20%", "-depth", "5", tmp], check=True); im = subprocess.run(["convert", tmp, "-colors", "64", "rgb:-"], capture_output=True).stdout; u = len(set(im[i:i + 3] for i in range(0, len(im), 3))); h = hashlib.md5(im).hexdigest(); same = same + 1 if u > 12 else 0
        if same >= 4: return True
        time.sleep(.8)
    return False
ok = False
try:
    t0 = time.time(); main = None
    while time.time() - t0 < o.timeout and g.poll() is None:
        w = [x for x in windows() if x[3] > 600]
        if w: main = w[0]; break
        time.sleep(.4)
    if not main: sys.exit("Atlas window did not appear; see " + log.name)
    X.XMoveResizeWindow(d, UL(main[0]), 0, 0, W, Hh); X.XSync(d, 0); ok = stable(o.timeout); print(f"rendered={ok} after {time.time() - t0:.0f}s"); time.sleep(2)
    for act in o.actions:
        k, _, v = act.partition(":")
        if k == "shot": shot(v)
        elif k == "wait": time.sleep(float(v))
        elif k == "stable": time.sleep(float(v or 3)); print("stable", stable(60))
        elif k == "win": print(windows())
        elif k in ("click", "dbl"):
            x, y = map(int, v.split(",")); T.XTestFakeMotionEvent(d, -1, x, y, 0)
            for _ in range(2 if k == "dbl" else 1): T.XTestFakeButtonEvent(d, 1, 1, 50); T.XTestFakeButtonEvent(d, 1, 0, 50)
            X.XSync(d, 0); time.sleep(.6)
        elif k == "zoom":                                                  # +N in, -N out (16 m per step)
            T.XTestFakeMotionEvent(d, -1, W // 2 + 150, Hh // 2, 0); X.XSync(d, 0); time.sleep(.4)
            for _ in range(abs(int(v))): b = 4 if int(v) > 0 else 5; T.XTestFakeButtonEvent(d, b, 1, 0); T.XTestFakeButtonEvent(d, b, 0, 0); X.XSync(d, 0); time.sleep(.15)
            time.sleep(2.5)
        elif k == "move":
            x, y = map(int, v.split(","))
            for i in range(6): T.XTestFakeMotionEvent(d, -1, x - 5 + i, y, 0); X.XSync(d, 0); time.sleep(.15)
            time.sleep(1.5)
        elif k == "key": focus(); key(X.XStringToKeysym(v.encode())); time.sleep(.3)
        elif k == "type":
            focus()
            for c in v: key(X.XStringToKeysym({"_": b"underscore", "-": b"minus", "/": b"slash", ".": b"period"}.get(c, c.encode())), c == "_" or c.isupper())
        else: sys.exit("unknown action " + act)
finally:
    for q in pathlib.Path("/proc").glob("[0-9]*"):                       # the sandboxed game outlives the wrapper: find it by our private profile path
        try:
            if (q / "comm").read_text().strip() == "pyrogenesis" and f"P={prof}".encode() in (q / "environ").read_bytes().split(b"\0"): os.kill(int(q.name), signal.SIGTERM)
        except OSError: pass
    try: os.killpg(g.pid, signal.SIGTERM)
    except ProcessLookupError: pass
    try: g.wait(8)
    except subprocess.TimeoutExpired: os.killpg(g.pid, signal.SIGKILL)
    xv.terminate(); xv.wait()
print("log:", prof / "state/0ad/log/mainlog.html"); sys.exit(0 if ok else 1)
