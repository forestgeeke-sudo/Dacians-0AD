# Rendering the game on the graphics card, off screen

Our checks open the scenario editor (Atlas) on a virtual screen (Xvfb). By default the processor draws the picture. `ZEROAD_GPU=1` makes the graphics card do it,
**without changing any driver** and without a visible window. Measured on one computer only: NVIDIA GeForce RTX 3050 OEM, driver 580.173.02, Flatpak 0 A.D. 0.28.0.

## Use

```bash
ZEROAD_GPU=1 python tools/engine/atlas_session.py --display 120 --mods public,dacians,view --mod dacians=mods/dacians --mod view=/tmp/view shot:/tmp/shot.png
```
`/tmp/view` comes from `make_overlay.py` ([PRODUCTION.md](PRODUCTION.md), step 5). The same variable works with `tools/engine/run-isolated.sh`. Without it you get software rendering,
which works everywhere.

**Check that it worked.** If zink cannot use the card it may quietly use the processor. The engine writes what it used to
`~/.cache/dacians-0ad/profile-120/state/0ad/log/userreport_hwdetect.txt` (the number is the display):

```bash
grep GL_RENDERER ~/.cache/dacians-0ad/profile-120/state/0ad/log/userreport_hwdetect.txt      # must name the card, not llvmpipe
```

## How it works

NVIDIA's own OpenGL needs NVIDIA's part of a real X server, which Xvfb lacks. Mesa's **zink** (which translates OpenGL into Vulkan) does: it runs on the NVIDIA Vulkan driver and copies finished
frames to the virtual screen. `run-isolated.sh` sets, inside the game's sandbox only:

| Variable | Effect |
|---|---|
| `__GLX_VENDOR_LIBRARY_NAME=mesa` | use Mesa's OpenGL instead of NVIDIA's |
| `GALLIUM_DRIVER=zink`, `MESA_LOADER_DRIVER_OVERRIDE=zink` | choose zink inside Mesa |
| `LIBGL_KOPPER_DRI2=true` | hand frames over in the way that works on Xvfb; replaced by `ZEROAD_GPU_ENV` if you set that |

## Measurements

"First" = by the session that developed this. "Repeat" = a second session, 2026-12-21, on the showcase map. "Ready" = until the picture is stable, measured by `atlas_session.py`.

| What | First | Repeat |
|---|---|---|
| Renderer reported by the game | `zink Vulkan 1.4(NVIDIA GeForce RTX 3050 OEM (NVIDIA_PROPRIETARY))` | same |
| OpenGL and Mesa | 4.6, Mesa 26.2.8 | same |
| Map ready on the card | 5-7 s | 7 s and 6 s |
| Map ready in software | 11 s | 12 s |
| Nine close views, three sessions side by side | 42 s | not repeated |
| `LIBGL_KOPPER_DISABLE=true` | black map view | same; the renderer line still names the card |
| `LIBGL_ALWAYS_SOFTWARE=true` with zink | falls back to llvmpipe, the software renderer | same; map ready in 7 s, picture correct |

The repeat runs shared the computer with other work, so treat the times as rough. The picture on the card also had cast shadows that were missing from the plain software
picture, so use the card to judge light. The black-view case shows why **a renderer line is not enough: look at the screenshot.**

## Limits

- Untested on AMD, Intel, other NVIDIA drivers, native (non-Flatpak) installs and macOS.
- These are loading times. Frame rate was not measured, and nothing here says how fast a match runs.
- Every session needs its own free display number.
