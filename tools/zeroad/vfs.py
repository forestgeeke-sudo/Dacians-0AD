# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Read-only view of the game's layered mod file system (zip archives and loose folders).

Later mounts win, as in the engine. Packed mods store compiled files next to the source name:
    foo.dae -> foo.dae.cached.pmd     foo.png -> foo.png.cached.dds
so `mesh()` and `texture()` try the compiled name, then the plain compiled file, then the source.
"""
from __future__ import annotations
import os, subprocess, zipfile
from pathlib import Path, PurePosixPath

FLATPAK_ID = "com.play0ad.zeroad"


def find_game_data() -> Path:
    """Directory that contains `mods/`. Override with ZEROAD_DATA."""
    cands = []
    if os.environ.get("ZEROAD_DATA"):
        cands.append(Path(os.environ["ZEROAD_DATA"]))
    try:
        loc = subprocess.run(["flatpak", "info", "-l", FLATPAK_ID], capture_output=True, text=True).stdout.strip()
        if loc:
            cands.append(Path(loc) / "files/share/games/0ad")
    except FileNotFoundError:
        pass
    cands += [Path(p) for p in ("/usr/share/0ad/data", "/usr/share/games/0ad", "/usr/local/share/0ad/data",
                                "/Applications/0ad.app/Contents/Resources/data")]
    for c in cands:
        if (c / "mods").is_dir():
            return c
    raise SystemExit("0 A.D. data not found; set ZEROAD_DATA to the folder that contains mods/")


def user_mod_dirs() -> list[Path]:
    h = Path.home()
    return [p for p in (h / f".var/app/{FLATPAK_ID}/data/0ad/parts", h / ".local/share/0ad/parts",
                        h / "Library/Application Support/0ad/parts") if p.is_dir()]


class _Zip:
    def __init__(self, path):
        self.path, self.z = Path(path), zipfile.ZipFile(path)
        self.names = {n.lower(): n for n in self.z.namelist() if not n.endswith("/")}

    def read(self, n):
        return self.z.read(self.names[n])

    def stamp(self, n):
        i = self.z.getinfo(self.names[n])
        return f"{i.CRC:08x}-{i.file_size}"


class _Dir:
    def __init__(self, path):
        self.path = Path(path)
        self.names = {}
        for r, _, fs in os.walk(path, followlinks=True):
            for f in fs:
                p = Path(r, f)
                self.names[p.relative_to(path).as_posix().lower()] = p

    def read(self, n):
        return self.names[n].read_bytes()

    def stamp(self, n):
        s = self.names[n].stat()
        return f"{s.st_mtime_ns:x}-{s.st_size}"


class VFS:
    def __init__(self, mods=("mod", "public"), extra_dirs=()):
        """mods: names (searched in game data, then user mods) or paths, lowest priority first."""
        self.layers: list[tuple[str, object]] = []
        roots = [find_game_data() / "mods", *user_mod_dirs(), *map(Path, extra_dirs)]
        for m in mods:
            p = Path(m)
            if not (p.is_dir() or p.is_file()) or os.sep not in str(m):
                p = next((r / m for r in roots if (r / m).exists()), None)
                if p is None:
                    raise FileNotFoundError(f"mod '{m}' not found in {[str(r) for r in roots]}")
            name = p.stem if p.is_file() else p.name
            if p.is_file():
                self.layers.append((name, _Zip(p)))
            else:
                # archives first, loose files override them
                for z in sorted(p.glob("*.zip")):
                    self.layers.append((name, _Zip(z)))
                self.layers.append((name, _Dir(p)))

    def which(self, path):
        k = str(PurePosixPath(path)).lower()
        for name, l in reversed(self.layers):
            if k in l.names:
                return name, l, k
        return None

    def exists(self, path):
        return self.which(path) is not None

    def owner(self, path):
        w = self.which(path)
        return w and w[0]

    def read(self, path) -> bytes:
        w = self.which(path)
        if not w:
            raise FileNotFoundError(path)
        return w[1].read(w[2])

    def stamp(self, path):
        w = self.which(path)
        return w and f"{w[0]}:{w[1].stamp(w[2])}"

    def list(self, prefix="", suffix=""):
        out = {}
        for name, l in self.layers:
            for k in l.names:
                if k.startswith(prefix.lower()) and k.endswith(suffix.lower()):
                    out[k] = name
        # original case matters for identifiers
        res = {}
        for name, l in self.layers:
            for k, v in l.names.items():
                if k in out:
                    res[k] = v if isinstance(v, str) else v.relative_to(l.path).as_posix()
        return sorted(res.values())

    def _best(self, cands):
        """Highest-priority mod wins; inside a mod the earlier candidate wins."""
        best = None
        for i, c in enumerate(cands):
            k = c.lower()
            for li in range(len(self.layers) - 1, -1, -1):
                if k in self.layers[li][1].names:
                    if best is None or li > best[0]:
                        best = (li, c)
                    break
        return best and best[1]

    def mesh(self, rel, ext="pmd", root="art/meshes/"):
        """Resolve an actor's <mesh>/<animation> reference to a file that exists."""
        stem = str(PurePosixPath(root + rel).with_suffix(""))
        return self._best([f"{stem}.dae.cached.{ext}", f"{stem}.{ext}", f"{stem}.dae"])

    def texture(self, path):
        stem = str(PurePosixPath(path).with_suffix(""))
        cands = [path + ".cached.dds", path]
        for e in (".png", ".dds"):
            cands += [stem + e + ".cached.dds", stem + e]
        return self._best(cands)
