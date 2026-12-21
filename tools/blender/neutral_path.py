# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Blender writes the full path of a file into the file. neutral(folder) gives another name for a folder, without the user name, to load from and save to."""
import atexit, os, pathlib, shutil, tempfile


def neutral(folder):
    t = pathlib.Path(tempfile.mkdtemp(prefix="dacians-", dir="/var/tmp" if os.path.isdir("/var/tmp") else None)); os.symlink(pathlib.Path(folder).resolve(), t / "work", target_is_directory=True)
    def clean(): (t / "work").unlink(missing_ok=True); shutil.rmtree(t, ignore_errors=True)      # unlink first: only the link goes, never the folder behind it
    atexit.register(clean); return t / "work"
