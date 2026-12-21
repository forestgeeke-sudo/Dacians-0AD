#!/usr/bin/env bash
# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
# Run the installed 0 A.D. (Flatpak or native) with a private profile and, by default, on a
# private virtual display. The user's real configuration, mods, saves and desktop are untouched.
#
#   run-isolated.sh [--display :N] [--mod NAME=DIR]... -- <pyrogenesis arguments>
#
# Environment: ZEROAD_PROFILE (profile dir, default ~/.cache/dacians-0ad/profile)
# Safety: refuses -autostart*, -replay* and -rl-interface. This project never starts matches.
set -euo pipefail
PROFILE="${ZEROAD_PROFILE:-$HOME/.cache/dacians-0ad/profile}"
DISP=""; MODS=()
while [ $# -gt 0 ]; do
  case "$1" in
    --display) DISP="$2"; shift 2;;
    --mod) MODS+=("$2"); shift 2;;
    --) shift; break;;
    *) echo "unknown option $1" >&2; exit 2;;
  esac
done
for a in "$@"; do
  case "$a" in -autostart*|--autostart*|-replay*|--replay*|-rl-interface*|--rl-interface*)
    echo "refused: $a would start or replay a match" >&2; exit 3;; esac
done
mkdir -p "$PROFILE"/{data/0ad/mods,config/0ad/config,cache/0ad,state}
PROFILE="$(cd "$PROFILE" && pwd)"
for m in ${MODS[@]+"${MODS[@]}"}; do
  # copied, not linked: the engine must see a normal mod folder
  n="${m%%=*}"; d="${m#*=}"
  mkdir -p "$PROFILE/data/0ad/mods/$n"
  rsync -a --delete "$d"/ "$PROFILE/data/0ad/mods/$n"/
done
[ -f "$PROFILE/config/0ad/config/user.cfg" ] || cat > "$PROFILE/config/0ad/config/user.cfg" <<CFG
gui.splashscreen.enable = "false"
userreport.enabledversion = "0"
windowed = "true"
sound.mastergain = "0"
CFG
XVFB=""
if [ -z "$DISP" ]; then
  DISP=:97
  Xvfb $DISP -screen 0 1600x1000x24 +extension GLX -nolisten tcp >/dev/null 2>&1 & XVFB=$!
  trap 'kill $XVFB 2>/dev/null || true' EXIT
  sleep 1
fi
# ZEROAD_GPU=1: OpenGL through Mesa's zink on the graphics card's Vulkan driver, frames copied back to the virtual display (see docs/GPU_RENDERING.md)
if [ "${ZEROAD_GPU:-0}" = 1 ]; then GLENV="__GLX_VENDOR_LIBRARY_NAME=mesa GALLIUM_DRIVER=zink MESA_LOADER_DRIVER_OVERRIDE=zink ${ZEROAD_GPU_ENV:-LIBGL_KOPPER_DRI2=true}"; else GLENV="LIBGL_ALWAYS_SOFTWARE=1"; fi
INNER='export XDG_DATA_HOME="$P/data" XDG_CONFIG_HOME="$P/config" XDG_CACHE_HOME="$P/cache" XDG_STATE_HOME="$P/state" GDK_BACKEND=x11 ALSOFT_DRIVERS=null XDG_SESSION_TYPE=x11 $GLENV; unset WAYLAND_DISPLAY; exec pyrogenesis "$@"'
if command -v flatpak >/dev/null && flatpak info com.play0ad.zeroad >/dev/null 2>&1; then
  DISPLAY=$DISP flatpak run --nosocket=wayland --nosocket=pulseaudio --socket=x11 --unshare=network \
    --filesystem="$PROFILE" --env=P="$PROFILE" --env=GLENV="$GLENV" --command=sh com.play0ad.zeroad -c "$INNER" sh "$@"
else
  DISPLAY=$DISP P="$PROFILE" GLENV="$GLENV" sh -c "$INNER" sh "$@"
fi
