# Project status

Updated 2026-12-22. Branch `phase-2-civilization`. **Phase 2 is built and has had its first match; Phase 3 work on looks, sound and music has started.** Phase 1 is complete (`reports/0AD_Phase_1_Technical_Report.md`).

| Phase 2 objective | State |
|---|---|
| Selectable civilization `dac` | **Done.** Seen in the civilization list, overview and structure tree of the real game |
| Art direction and research | **Done** for buildings and people. No specialist review |
| Core buildings | **Done:** 27 original models; every building except the field. Five boats besides |
| Original infantry | **Done, and more:** 4 citizen foot soldiers in 3 ranks, falx warrior, noble guard, draco bearer, 2 riders, Roxolani lancer, villagers, priest, 4 heroes |
| Bonuses and balance | **Done on paper:** 3 bonuses, 6 technologies, 5 specific buildings (one of them extra: the Woodland Hamlet) (`docs/BALANCE.md`, `docs/DESIGN_DECISIONS.md`). Reviewed with group fights and economy timing after the first match; more matches needed |
| Atlas demonstration map | **Done:** `dacians_showcase` |
| Sound and music | **Done, not yet judged in play:** 7 pieces (26 minutes), 21 sounds (8 for the Messenger, unheard), wordless unit replies (`docs/AUDIO.md`) |
| Graphics-card rendering | **Done** without touching drivers (`docs/GPU_RENDERING.md`) |
| Production automations | **Done:** preview under the game's rules, pictures from one manifest, a table of who wears what, numbers beside the shipped civilizations, evidence for each asset, a first Asset Studio page (`docs/PRODUCTION.md`) |
| Licences | **Applied.** Two questions open, see below |
| Match test | **First match played by the owner on 22 December 2026** (lost to the Hard computer; buildings and functions fine). Only the owner may play: `docs/PLAYTEST.md` |

## Checks
`./zeroad validate mods/dacians`: 0 errors, 0 warnings. `pytest -q tests`: 97 pass. Every original building and unit was looked at in Atlas on the graphics card.

## Look-over of 2026-12-21
Every building, boat, unit, portrait, icon and the emblem was compared with the shipped civilizations. Changed: own battering ram, 11 technology and bonus icons, wolf-headed emblem, larger wolf standards (also on tower roofs), riveted helmet for the Roxolani, sun-disc saddle cloth, browner roof tiles. No balance number changed then; the two rules reviews of the same day did change some ([list](docs/DESIGN_DECISIONS.md#review-of-21-december-2026)).
Six buildings have had construction sites of their own since 2026-12-22, looked at in Atlas but not yet in a match. Not looked at: damage stages.

## Still borrowed
The field ([list](docs/STANDINS.md)) and the model of the relic cart are the game's shared ones. Many civilizations share the field and all share the cart, so they stay.
The bolt shooter's machine and cart are the game's Greek ones; its crew is Dacian. Heads, horses, spears, bows, animations and combat sounds are the game's own, used by reference. Music, unit replies, horn, battle cry, smithy, door and timber sounds are ours to ship (docs/AUDIO.md).

No source is noted yet for traders, or the market, stable and corral ([evidence](docs/EVIDENCE.md)).

## Open, for the owner
1. Play against Medium or a person and report; `docs/BALANCE.md` says which numbers to go back to.
2. Licence of documentation text and maps (`LICENSE.md`, "To confirm"). Suggested: GPL-2.0-or-later.
3. Older commits contain Blender files with the computer's account name in them, and commits show the author address; one commit (`206818f`) has menu pictures with the account name as player name. Current files are clean. Removing it from history would need a forced rewrite of the published branches.
4. Ask the 0 A.D. team about AI-assisted work before offering anything to them.
