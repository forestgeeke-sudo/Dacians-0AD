# Licensing notes

Not legal advice. The licences and the folder map are in [LICENSE.md](../LICENSE.md), attributions in [CREDITS.md](../CREDITS.md). This page explains
what is original, what is not, and what is uncertain.

## The owner's decision

> Original code, tools and gameplay templates: GPL-2.0-or-later.
> Original artwork, models, textures and other artistic assets: CC BY-SA 3.0.
> Apply these licenses where I have the necessary rights to do so. Preserve all upstream and third-party licenses, credits and attribution
> requirements. Do not claim exclusive copyright over material where copyright ownership is uncertain.

## What is what

- **Original:** all tools and tests; every building model and texture; the battering ram with its movements; the soldiers' bodies, cloak, sica, shield, cap, riveted helmet and draco; the saddle cloth's picture; the emblem and banner; the
  building and swordsman templates; the showcase map. Textures are computed by scripts in this repository, with no photographs or third-party images.
- **Derived from 0 A.D.:** the skinned bodies (its skeleton), unit portraits (its heads and weapons), stand-in templates, `dac.json`, the edited Miletus maps,
  the catalog sample, and pictures that show the game.
- **Third-party, unmodified:** the files in `assets/dacian_infantry/rig/`. They are byte for byte the shipped ones, so they hold Wildfire Games' meshes too.
- **Music (CC BY 4.0) and thirteen sounds (CC0):** made by others, included with their own licences; authors and links in [CREDITS.md](../CREDITS.md). CC BY 4.0 allows use inside this mod, but the 0 A.D. team should be asked before
  offering the music upstream, since their art is CC BY-SA 3.0.
- **Referenced only:** heads, weapons, animations, most sounds and the models behind the stand-ins. They stay in the installed game.

## What is uncertain

1. **AI-assisted work.** AI assistants wrote much of the code, art scripts and text under the owner's direction. Whether such work is protected by
   copyright, and who would own it, differs by country and is unsettled. So the licences cover whatever rights the contributors have, and nothing
   here claims more. Anyone may rely on the licence; nobody should rely on an exclusive right behind it.
2. **Closeness to the engine.** `tools/zeroad/templates.py`, `pmd.py`, `pmp.py` and others reproduce behaviour learned from the engine's GPL source. If any
   part counts as derived, the licence is the same: GPL-2.0-or-later.
3. **Upstream scenario maps.** Version 0.28.0 has no licence file for `maps/scenarios`. We follow its general rule for `binaries/data/`: GPL version 2 or later.
4. **Reference drawings.** The buildings follow published facts and measurements. Facts are free to use, but the catalogue's reconstruction pictures are not
   ours: do not trace or copy them.
5. **Documentation text and maps** need the owner's confirmation (end of `LICENSE.md`).

## When you add a file

- **Code:** put these two lines at the top (after `#!` if there is one).
  ```
  # SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
  # SPDX-License-Identifier: GPL-2.0-or-later
  ```
- **Art:** save it in a folder that `LICENSE.md` lists as CC BY-SA 3.0. Keep the editable source.
- **Anything from elsewhere:** check that its licence allows this use, add it to `CREDITS.md` with author, link, licence and changes, and to the map in
  `LICENSE.md`. CC BY-NC, CC BY-ND, "free for personal use" and unknown licences are not acceptable. CC BY-SA **4.0** art cannot be relicensed as 3.0.
- **Anything exported from the game** (`export-actor`, `catalog --glb`) is Wildfire Games' art. Keep it in the local cache, out of the repository.

## Giving someone the mod alone

`mods/dacians` contains work derived from Wildfire Games. Copies must carry the credit and both licences, so pack `LICENSE.md`, `CREDITS.md` and `LICENSES/`
with it.

## Contributing to 0 A.D.

The licences match what 0 A.D. uses. Before offering anything:

- **Ask the team about AI-assisted work first.** We found no published 0 A.D. rule (searched 2026-12-21), but some open-source games refuse it, for example
  [Widelands](https://www.gamingonlinux.com/2026/02/widelands-the-open-source-settlers-like-devs-plan-to-ban-all-ai-generated-contributions/). Say openly how the
  work was made.
- Replace the stand-ins, which only make sense in a mod.
- Offer editable sources (`.blend`, scripts) with the game files.
- Have the history checked by a specialist; see the open questions in [ART_DIRECTION.md](ART_DIRECTION.md).
