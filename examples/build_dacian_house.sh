#!/usr/bin/env bash
# Rebuilds the Dacian house from scratch: textures -> Blender model -> dev mod files -> validation.  (--convert-only skips the first two)
set -euo pipefail; cd "$(dirname "$0")/.."; A=assets/dacian_house; PY="${ZEROAD_PYTHON:-}"; for p in "$PY" .venv/bin/python "$HOME/Projects/0ad-dev/.venv/bin/python" python3; do command -v "$p" >/dev/null 2>&1 && PY="$p" && break; done
if [ "${1:-}" != --convert-only ]; then
  BL="${BLENDER:-$(PYTHONPATH=tools "$PY" -c 'from zeroad.convert import find_blender as f; print(f())')}"
  "$PY" $A/build_textures.py; "$BL" -b --factory-startup -P $A/build_model.py -- --detail game | grep -E "TRIS|Saved|Error" || true
fi
./zeroad convert $A/model/dac_house.glb dac_house --mod mods/dacians_dev --template structures/dac/house --civ gaul --generic-name "Dacian House" --specific-name "Dava" \
  --history "Timber house on a limestone footing, with a clay-plastered room and a shingle roof, after the terrace houses excavated at Sarmizegetusa Regia." \
  --spec $A/textures/dac_house_spec.png --prop smoke=particle/smoke_small_light.xml --actor-dir structures/dacians --buildable-by units/gaul/support_civilian
./zeroad validate mods/dacians_dev
