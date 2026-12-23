#!/usr/bin/env bash
# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
# Rebuilds the Dacian buildings and infantry pieces from their masters into mods/dacians, then validates the mod.
#   examples/build_dacian_set.sh                  everything: textures -> Blender models -> game files
#   examples/build_dacian_set.sh --convert-only   keep the existing textures and models, only make the game files again
# Steps that do not depend on each other run side by side. Logs: $LOGS (default ~/.cache/dacians-0ad/build-logs).
set -euo pipefail; cd "$(dirname "$0")/.."
S=assets/dacian_set; I=assets/dacian_infantry; LOGS="${LOGS:-$HOME/.cache/dacians-0ad/build-logs}"; mkdir -p "$LOGS"
PY="${ZEROAD_PYTHON:-}"; for p in "$PY" .venv/bin/python "$HOME/Projects/0ad-dev/.venv/bin/python" python3; do command -v "$p" >/dev/null 2>&1 && PY="$p" && break; done
BL="${BLENDER:-$(PYTHONPATH=tools "$PY" -c 'from zeroad.convert import find_blender as f; print(f())')}"
mkdir -p "$HOME/.cache/dacians-0ad"; exec 9>"$HOME/.cache/dacians-0ad/build.lock"; flock -n 9 || { echo "waiting for another build to finish"; flock 9; }      # one build at a time on this computer
PIDS=(); NAMES=()
start() { local n="$1"; shift; echo "  $n"; "$@" >"$LOGS/$n.log" 2>&1 9>&- & PIDS+=($!); NAMES+=("$n"); }
finish() {                                          # wait for every started step; stop with the log of the first that failed
  local bad=0 i; for i in "${!PIDS[@]}"; do wait "${PIDS[$i]}" || { echo "FAILED: ${NAMES[$i]}" >&2; tail -n 20 "$LOGS/${NAMES[$i]}.log" >&2; bad=1; }; done
  PIDS=(); NAMES=(); [ $bad = 0 ] || exit 1; }
# Blender reports success even when a script inside it fails, unless told otherwise
# and it writes the home folder into every .blend, so it gets a neutral one
BH="$(mktemp -d /var/tmp/dacians-home.XXXX)"; trap 'rm -rf "$BH"' EXIT
blend() { HOME="$BH" "$BL" -b --factory-startup --python-exit-code 1 -P "$@"; }

if [ "${1:-}" != --convert-only ]; then
  echo "Textures"; start building-textures "$PY" $S/build_textures.py; start infantry-textures "$PY" $I/build_textures.py; finish
  echo "Models"
  start models-1 blend $S/buildings.py -- civil_centre storehouse farmstead woodland_hamlet house_a house_b
  start models-2 blend $S/buildings.py -- barracks defense_tower wall_tower wall_gate_leaf
  start models-3 blend $S/buildings.py -- wall_gate wall_long wall_medium wall_short
  start models-4 blend $S/buildings.py -- temple wonder forge fortress
  start models-5 blend $S/buildings.py -- market stable arsenal corral outpost sentry_tower dock rite_victory rite_harvest
  start models-sites blend $S/building_site.py
  start models-ships blend $S/ships.py
  start models-machines blend $S/machines.py
  start infantry-models blend $I/build.py; finish
fi
echo "Game files"; start buildings ./zeroad batch $S/set.json; finish
start infantry-pieces ./zeroad batch $I/set.json; finish
skins() { local rig="$1" n f=(); shift; for n in "$@"; do [ -f "$I/models/$n.blend" ] && f+=("$I/models/$n.blend"); done      # bodies that exist, one rig each
  [ ${#f[@]} = 0 ] || start "bodies-$rig" ./zeroad skin "${f[@]}" --rig "$I/rig/$rig.dae" --mod mods/dacians --group skeletal/dac; }
skins m_armor_pants_tunic_long dac_body dac_body_cloak dac_robe dac_robe_hide
skins f_dress dac_dress
start machines ./zeroad machine $S/models/siege_ram.blend --mod mods/dacians --group structural/dac
start infantry-actors "$PY" $I/build_actors.py; finish
cp $I/textures/*.png mods/dacians/art/textures/skins/skeletal/dac/          # all colour variants; batch copies only the first sheet
mkdir -p mods/dacians/LICENSES; cp LICENSE.md CREDITS.md mods/dacians/; cp LICENSES/* mods/dacians/LICENSES/      # the mod must carry them when it is given out alone
echo "Check"; ./zeroad validate mods/dacians | grep -v '^INFO'
