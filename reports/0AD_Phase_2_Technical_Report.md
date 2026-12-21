# 0 A.D. Phase 2 Technical Report

**First playable Dacian civilization.** 21 December 2026. Repository: <https://github.com/forestgeeke-sudo/Dacians-0AD>, branch `phase-2-civilization`.

## 1. Executive summary

The Dacians can be selected in the game's normal match setup. They have their own buildings, soldiers, champions, heroes, bonuses, technologies, icons and emblem. The mod installs by copying one folder and changes no other civilization.

**What is proven:** the files load in 0 A.D. 0.28.0 without errors, the civilization appears in the setup list, overview and structure tree, and every original building and unit was looked at in the scenario editor on the graphics card.
**What is not:** nobody has played a match. Behaviour in play, balance and speed with large armies are unknown until the owner's first test ([instructions](../docs/PLAYTEST.md)).

| Objective | Status |
|---|---|
| 1. Selectable civilization | **Done**, seen in the real menus |
| 2. Research and art direction | **Done**; not reviewed by a specialist |
| 3. Core building set | **Done**, 17 original models |
| 4. Pipeline improved by real use | **Done** |
| 5. Original infantry test case | **Done**, extended to a full roster at the owner's request |
| 6. Minimal playable mod | **Built**; play itself is untested |
| 7. Testing, performance, graphics card | **Done**; frame rate not measured |
| 8. Command-line tools | **Done**; Phase 3 list in section 9 |

![Fortified settlement in Atlas, drawn by the graphics card](../docs/images/settlement_atlas.jpg)

**Terms.** *Atlas*: the game's scenario editor. *Template*: file with a unit's behaviour and numbers. *Actor*: file with its look. *Stand-in*: a template that borrows from a shipped civilization until we make our own. *Rig*: the skeleton that animations move.

## 2. The civilization

![Civilization overview in the game](../docs/images/ui/civ_overview.jpg)

![Structure tree in the game](../docs/images/ui/structure_tree.jpg)

- **Economy:** +10% wood gathering. **Defence:** walls and stone towers +20% health. **Allies:** towers, fortresses and walls cost 15% less stone.
- **Drawback:** structures +10% capture points, but warships and cavalry train 15% slower.
- **Eight technologies and four specific buildings**, chosen from the owner's list of ideas: [what went in, what did not, and why](../docs/DESIGN_DECISIONS.md).
- **Heroes:** Decebalus (attack and speed nearby, stronger defences), Burebista (cheaper, faster training), Deceneus (healing, gathering), Dromichaetes (resistance, territory).

The Phase 1 workaround that made Gauls build the Dacian house is gone.

**17 templates are still stand-ins** with Gallic models or numbers: market, arsenal, stable, dock, corral, outposts, ships, ram and trader. The [list](../docs/STANDINS.md) is generated, and each file says "TEMPORARY stand-in".

## 3. Buildings

![Original building set](../docs/images/building_set.jpg)

All buildings share one texture sheet that our own scripts compute. The designs follow the excavation catalogue of the Orăștie Mountains; a [table](../docs/ART_DIRECTION.md) compares each building with it, page by page. That review found real mistakes, now corrected: the farmstead had thatch and a small porch where the excavated round house had shingle and a circular porch, houses had hipped roofs instead of gables, and texts claimed brick towers at Blidaru, where only stone bases survive.

**Weight compared with the 15 shipped civilizations** (triangles in the main model, without attached parts):

| Building | Ours | Shipped, median | Shipped, largest |
|---|---|---|---|
| House | 1,554 | 1,173 | 2,950 |
| Civic centre | 3,551 | 5,587 | 10,928 |
| Storehouse | 1,716 | 1,833 | 5,170 |
| Farmstead | 2,469 | 2,131 | 5,816 |
| Barracks | 3,402 | 2,677 | 11,900 |
| Tower | 1,532 | 1,225 | 2,500 |
| Long wall | 1,682 | 1,196 | 5,060 |
| Wall tower | 862 | 876 | 2,882 |
| Gate | 2,728 | 1,538 | 6,880 |

The sanctuary has 2,900, the ironworks 2,200, the round sanctuary 5,800 and the stronghold 9,200 triangles.

They are in the usual range, so no special speed problem is expected. This is an inference from model size, not a measurement.

## 4. Units

![Falx warrior](../docs/images/units/falx_warrior.jpg)

![Noble guard](../docs/images/units/noble_guard.jpg)

![Draco bearer](../docs/images/units/draco_bearer.jpg)

![Sica swordsman in three ranks](../docs/images/units/sica_swordsman.jpg)

![Spearman and javelineer](../docs/images/units/spearman_javelineer.jpg)

![Bowman](../docs/images/units/bowman.jpg)

![Roxolani lancers in Atlas](../docs/images/units/roxolani_lancer.jpg)

![Heroes in Atlas: Deceneus, Decebalus, Burebista, Dromichaetes](../docs/images/units/heroes.jpg)

![Nine face and beard looks](../docs/images/units/faces.jpg)

- **Original:** four bodies, sica, falx, shield, felt cap, helmet, headscarf, draco, and all cloth. **From the game, by reference:** skeletons and animations, heads, horses, spears, bows.
- Bodies have 888 to 1,228 triangles. The game's converter accepted all of them; positions differ from ours by less than 0.000001.
- Rank shows in dress: bareheaded, then a cloak, then the felt cap of the nobles.

## 5. Balance

Shipped civilizations are more alike than they look: 100 of 104 basic soldiers have exactly the numbers of the shared template, and 46 of 69 champions do. Bonuses are usually one or two of 5 to 20%. The Dacians stay inside those ranges ([reasoning](../docs/BALANCE.md), [data](../docs/BALANCE_DATA.md)).

Their one unusual unit is the falx warrior. On paper it narrowly beats a standard sword champion of the same price, loses to the strongest Roman and Spartan champions, and falls about a quarter sooner to arrows. **"Strong but fair" is a calculation, not a result of play.** No current public ranking of civilizations was found to compare with.

## 6. Verification

| Check | Result |
|---|---|
| Validator on the mod | 0 errors, 0 warnings, about 6 s |
| Automated tests | 41 pass, about 22 s in three parallel parts |
| Complete rebuild from scripts | about 36 s, clean afterwards |
| Civilization list, overview, structure tree | opened in the real game with a private profile; the only warning in the log was the missing sound device |
| Appearance, player colour, light, orientation, riders, ranks | inspected in Atlas |
| Collision and footprints | placed in Atlas; defined in every template |
| Match | **not run** |

**Mistakes that passing checks had hidden.** All are fixed; the first, second and fourth also have an automatic check now:

- Shields faced backwards in the game although Blender showed them correctly, because Blender draws both sides of a surface.
- The +20% tower bonus named a class no building has. It would have done nothing, silently. The validator did not read technologies at all; now it does.
- Riders and villagers could start in a random pose.
- Two texture stretches passed because the game clamps textures and the preview repeats them.

## 7. Graphics card

The RTX 3050 now draws Atlas on a virtual screen, **with no driver change**: Mesa's zink translates the game's OpenGL into Vulkan inside the game's sandbox. A map is ready in 5 to 7 s instead of 11 to 12 s, with proper shadows. If it fails it can fall back to the processor without saying so; [the guide](../docs/GPU_RENDERING.md) shows how to tell. Measured on one computer. **Frame rate was not measured.**

## 8. Limits and open historical questions

- No play test, so no knowledge of pathfinding around these buildings, training flow, computer opponents using the civilization, or speed in large battles.
- Construction and damage use the game's shared stages, not our own.
- Stone parts of walls and towers are higher than the evidence, on purpose, to read from the game camera.
- Unresolved: what stood on the stone walls; the falx's length and whether its bearers were a separate body; real colours; women's and priests' dress; whether Dacians used bolt shooters. Details in [ART_DIRECTION](../docs/ART_DIRECTION.md) and [HISTORICAL_SOURCES](../docs/HISTORICAL_SOURCES.md).
- Unit names are Latin or Greek terms, not reconstructed Dacian.

**Licences.** Code and templates GPL-2.0-or-later, art CC BY-SA 3.0, with [credits](../CREDITS.md) to Wildfire Games. Open: a licence for documentation text and maps, how far copyright covers AI-assisted work, and whether 0 A.D. accepts such work.

## 9. What Phase 3 should automate

Counted from this phase, most time-consuming first:

1. **Look, change, look again.** Each round meant render, crop, combine and open pictures by hand. A live view with the game's own rules (one-sided surfaces, clamped textures, player colour) would have prevented three of the four mistakes above.
2. **Pictures of units.** Portraits, comparison boards and pose sheets came from throwaway scripts. They should be one command.
3. **Actor variants.** Which body, cap, face and weapon go together, with how often each appears, is a table and should be edited as one.
4. **Numbers beside their neighbours.** `zeroad balance` compares after the fact; an editor could show the shared template and other civilizations while a number is typed.
5. **Evidence beside the asset.** Texts drifted from the sources until a second reader compared them. Each asset should carry its sources.

**Recommendation:** playtest first, then replace the visible stand-ins, beginning with market, stable and arsenal. Start the Asset Studio with items 1 and 2.

## 10. Artifacts

| What | Where |
|---|---|
| The mod | [mods/dacians](../mods/dacians) |
| First playtest | [docs/PLAYTEST.md](../docs/PLAYTEST.md) |
| Building sources and models | [assets/dacian_set](../assets/dacian_set) |
| People sources and models | [assets/dacian_infantry](../assets/dacian_infantry) |
| Civilization data, icons, demonstration map | [assets/dacian_civ](../assets/dacian_civ), [showcase map](../mods/dacians/maps/scenarios) |
| Rebuild everything | [examples/build_dacian_set.sh](../examples/build_dacian_set.sh) |
| Production guide | [docs/PRODUCTION.md](../docs/PRODUCTION.md) |
| Research and art direction | [ART_DIRECTION](../docs/ART_DIRECTION.md), [HISTORICAL_SOURCES](../docs/HISTORICAL_SOURCES.md) |
| Balance | [DESIGN_DECISIONS](../docs/DESIGN_DECISIONS.md), [BALANCE](../docs/BALANCE.md), [BALANCE_DATA](../docs/BALANCE_DATA.md) |
| Pictures | [buildings](../docs/images/buildings), [units](../docs/images/units), [menus](../docs/images/ui) |
| Tools and tests | [tools](../tools), [tests](../tests) |
| Licences and credits | [LICENSE](../LICENSE.md), [CREDITS](../CREDITS.md), [notes](../docs/LICENSING.md) |
| State and next step | [PROJECT_STATUS](../PROJECT_STATUS.md), [ROADMAP](../ROADMAP.md), [HANDOFF](../HANDOFF.md) |
