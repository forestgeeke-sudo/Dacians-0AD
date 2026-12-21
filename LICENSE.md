# Licence

Copyright holder text: **Dacians for 0 A.D. contributors**. The licences below are granted **where the contributors hold the necessary rights**.
Nobody claims exclusive copyright over material whose ownership is uncertain ([docs/LICENSING.md](docs/LICENSING.md)).

- **Original code, tools and gameplay templates: GPL-2.0-or-later.** Text: [LICENSES/GPL-2.0-or-later.txt](LICENSES/GPL-2.0-or-later.txt)
- **Original artwork, models, textures and other artistic assets: CC BY-SA 3.0** (Unported). Text:
  [LICENSES/CC-BY-SA-3.0.txt](LICENSES/CC-BY-SA-3.0.txt), <https://creativecommons.org/licenses/by-sa/3.0/>
- **Material from 0 A.D.** keeps the licence and credit of its authors: [CREDITS.md](CREDITS.md)

These are the licences 0 A.D. itself uses for code and data, and for art. There is no warranty; see the licence texts.

## Folder by folder

The longest matching path applies. A licence line inside a file wins over this table. "WFG" means the file contains or adapts work by Wildfire
Games, which must be credited.

| Path | Licence | Origin |
|---|---|---|
| `zeroad`, `tools/`, `tests/`, `examples/` | GPL-2.0-or-later | original |
| `assets/**/*.py`, `assets/**/*.json` | GPL-2.0-or-later | original |
| `assets/dacian_house/{model,textures}/`, `assets/dacian_set/{models,textures}/`, `assets/dacian_infantry/{models,textures}/` | CC BY-SA 3.0 | original |
| `assets/dacian_infantry/rig/` | CC BY-SA 3.0 | **WFG**, unmodified copies |
| `mods/dacians/art/` | CC BY-SA 3.0 | original, except the next three rows |
| bodies in `mods/dacians/art/meshes/skeletal/dac/` (`dac_body*`, `dac_robe*`, `dac_dress*`) | CC BY-SA 3.0 | original mesh bound to a **WFG** skeleton |
| `mods/dacians/art/textures/ui/session/portraits/units/` | CC BY-SA 3.0 | pictures of original bodies with **WFG** heads and weapons |
| `mods/dacians/art/actors/props/units/heads/dac_head*.xml` | CC BY-SA 3.0 | original files that combine **WFG** heads and faces by reference |
| `mods/dacians/simulation/` | GPL-2.0-or-later | original buildings, units, heroes, bonuses and technologies; stand-ins and `data/civs/dac.json` are adapted from **WFG** |
| `mods/dacians/maps/` | GPL-2.0-or-later | original showcase map (see "To confirm") |
| `mods/dacians_dev/maps/` | GPL-2.0-or-later | **WFG** map "Miletus", edited (see "To confirm") |
| `mods/*/mod.json` | GPL-2.0-or-later | original |
| `catalog/`, `logs/` | GPL-2.0-or-later | names, numbers and measurements taken from **WFG** data |
| `docs/images/house/` | CC BY-SA 3.0 | original renders |
| `docs/images/` (all others), pictures in `reports/` | CC BY-SA 3.0 | show **WFG** art |
| Text in `*.md`, `docs/`, `reports/` | **not decided** | original |

## To confirm

The owner's decision names code, tools, gameplay templates and art. Two things fall outside it:

1. **Documentation text.** No licence is granted yet. Suggestion: GPL-2.0-or-later, like the tools it describes.
2. **Maps.** Treated here as gameplay data, so GPL-2.0-or-later, because 0 A.D. licenses `binaries/data/` that way unless a folder says otherwise. Its
   licence file points to a `LICENSE.txt` in the map folders, but version 0.28.0 has one only for random maps.
