# Design decisions: which ideas went in, and why

The owner's list of gameplay ideas (21 December 2026) was a pool to choose from, with a target of 6–8 unique technologies. Each idea was checked for evidence, for overlap with the 15 shipped civilizations and with our own bonuses, and for what the game can do without new code. Everything chosen uses the engine's own mechanics, so the mod stays compatible with standard 0 A.D. **None of it has been played.**

## Technologies: eight in the game

| Technology | Where, when, cost | Effect | Evidence | Comparable to |
|---|---|---|---|---|
| Carpathian Terraces *(new)* | storehouse, village, 200 wood 100 stone, 40 s | houses, storehouses, farmsteads, fields −20% build time, +10% health | artificial terraces, walls up to 12 m (catalogue p. 168, 197) | Carthage's Colonization, −25% time and cost |
| The Deathless | sanctuary, town, 400 food 200 metal | infantry +5% health | Herodotus 4.94 | Athenian and Spartan hoplites +10% |
| Sacred Mountain *(new)* | sanctuary, town, 200 food 200 stone, 40 s | healers +20% base healing (the fixed gains from ranks are not multiplied), +10% speed | Strabo 7.3.5, Cogaeonum | shared healing technology, −20% time |
| Foreign Engineers | ironworks, town, 200 food 200 metal | unlocks bolt shooters | Dio 67.7, 68.9 | others have them without a technology |
| Curved Iron | ironworks, city, 400 food 400 metal | swordsmen +15% damage | curved blades (p. 131–135) | Iberian and Mauryan variant, a further +20% for swordsmen |
| Cap-Wearers *(new)* | stronghold, city, 500 food 300 metal, 50 s | champion infantry −20% training time, **but** citizen infantry +10% | Dio 68.9, Jordanes: the *pileati* | Seleucid Parade of Daphne, −20% without a drawback |
| Draco Standards *(new)* | stronghold, city, 200 wood 300 metal, 40 s | draco bearers gain a second aura: soldiers within 30 m +8% speed | Trajan's Column | unlocked aura, like the Germanic Grove of Fetters |
| Mountain Cisterns *(new)* | stronghold, city, 200 wood 300 stone, 40 s | garrisons in fortresses, stone towers and civic centres heal 3 more per second and hold against capture 25% better | three cisterns, the most elaborate at Blidaru (p. 186) | shared garrison healing, +1 |

## Ideas not used, or used differently

| Idea | Decision |
|---|---|
| Murus Dacicus | Already the civilization's wall bonus (+20% health). A second wall technology on top would make sieges dull |
| Royal Foundries | Became the ironworks **building**: its technologies cost 10% less metal, the building 100 stone more |
| Iron Agricultural Implements | Left out. The same +10% grain is already the Gauls' own technology, and we want distance from them |
| Mountain Aqueducts | House population is already a shared technology (+20%, twice). The evidence for water works went into Mountain Cisterns |
| Warrior Aristocracy | Used, as Cap-Wearers, with a drawback |
| Tribal Confederation | Left out. The Dacians have no mercenary units. Revisit if Bastarnae or Sarmatians are added |
| Draco Standards +20% radius | The game does not let technologies change an aura's radius. An unlocked second aura does the same job |
| Oath of Zalmoxis | Left out. A second Zalmoxis technology, and Burebista already lowers required experience by 20% |
| War-horn and battle-cry cue | Done with owner-approved recordings, but only at rare moments: a hero arrives, the settlement alarm, draco trumpeters arrive, Draco Standards researched. Not on every attack |

## Trade-off built into the civilization

**Mountain Kingdom:** structures +10% capture points, but warships and all cavalry except heroes train 15% slower. It states the intended weaknesses (few horsemen, weak at sea) in the overview instead of leaving them to be discovered. Celtic buildings work the other way: faster to build, weaker, easier to capture.

## Buildings

| Building | Replaces | What is special |
|---|---|---|
| Royal Ironworks | forge | technologies −10% metal; costs 100 stone more, 25% longer to build |
| Great Sanctuary | temple | two religious technologies; 100 wood and 200 stone instead of 300 stone |
| Mountain Stronghold | fortress | garrison 25 instead of 20, 12 arrows instead of 10; costs 50 stone more, builds slower; three technologies |
| Tower House | stone tower | +3 population: these towers were homes; takes wood deliveries (a game idea, not evidence); costs 50 wood more |
| Great Round Sanctuary | wonder | standard numbers, original model at real size (29.4 m) |

They replace the standard types instead of adding new ones, so nothing extra has to be built to keep up, and the computer player can use them. In the overview the first four appear as specific structures.

## Review of 21 December 2026

A second AI model read all rules and numbers against the 15 shipped civilizations. Its proposals were checked in the game's files; the first two groups below were applied.

- **Mistakes corrected:** the dock sold two technologies for ships the Dacians do not have; Foreign Engineers was a town technology in a city building; the relic of *Capture the Relic* still gave Gallic bonuses (now: workers carry 5 more wood and stone).
- **A more Dacian economy:** Tower Houses take wood; the wood bonus belongs to civilians only; Terraces moved to the storehouse, where it competes with other gathering technologies; Foreign Engineers cheaper.
- **Waiting for the first match:** Decebalus as an attacking hero only (capture instead of building health), Burebista for citizen soldiers only, Mountain Cisterns healing 2 instead of 3, team discount for walls only.
- **Advised against:** new units, a stone thrower, a stronger falx, speed for all infantry, forest or height bonuses.

## Heroes

**Dromichaetes was added.** Strabo (7.3.8, 7.3.14) tells how he captured Lysimachus, one of Alexander's successors, treated him as a guest and made peace. He is also the only one of the four who lived well inside the game's usual period (about 290 BC). Soldiers near him +1 resistance; structures +10% territory and capture points.
**Not added:** Cotiso, Scorilo and Comosicus. Too little is known to base abilities on, and four heroes is already one more than most civilizations have. They remain names of computer players.

## Combinations to watch

- **Falx warrior with everything:** Curved Iron 1.15 × draco bearer 1.10 × Decebalus 1.10 = **1.39 times** the damage, and 1.19 times the speed with Draco Standards. It takes two technologies, a champion and a hero in one place, but this is the first thing to weaken if attacks feel unstoppable.
- **Defence:** wall bonus 1.20 × Decebalus 1.15 = 1.38 times wall and tower health, plus cisterns. Siege engines should still settle it; if not, lower Decebalus first.
- **Tower houses as housing:** 3 population for 250 resources is a poor price beside a house (5 for 75), so it should not replace houses.
