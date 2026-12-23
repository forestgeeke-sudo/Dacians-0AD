# Design decisions: which ideas went in, and why

The owner's list of gameplay ideas (21 December 2026) was a pool to choose from, with a target of 6–8 unique technologies. Each idea was checked for evidence, for overlap with the 15 shipped civilizations and with our own bonuses, and for what the game can do without new code. The target gave way on the same day to a better rule: a few choices that change how you play, instead of many small percentages. Everything chosen uses the engine's own mechanics, so the mod stays compatible with standard 0 A.D. **None of it has been played.**

## Technologies: six in the game

| Technology | Where, when, cost | Effect | Evidence | Comparable to |
|---|---|---|---|---|
| **Messenger to Zalmoxis** | sanctuary, town, 200 food 100 metal, 40 s | unlocks the Messenger: 150 food, 90 s, one at a time. Where he stands he can become a fire: **Plea for Victory** (soldiers within 40 m +2 resistance, 45 s) or **Plea for Harvest** (workers within 40 m +25% gathering, 90 s) | Herodotus 4.94: a messenger chosen by lot, three spears, requests to the god | the Iberian monument is permanent and fixed; no shipped unit is used up for a blessing |
| Sacred Mountain *(new)* | sanctuary, town, 200 food 200 stone, 40 s | healers +20% base healing (the fixed gains from ranks are not multiplied), +10% speed | Strabo 7.3.5, Cogaeonum | shared healing technology, −20% time |
| Foreign Engineers | ironworks, city, 100 food 100 metal, 30 s | a Draco Bearer garrisoned in a battering ram: +40% crush damage | Dio 67.7, 68.9 for the engineers; the standard bearer at the ram is ours | Romans and others speed up rams with garrisoned infantry, nobody strengthens the blow |
| Curved Iron | ironworks, town, 200 food 100 metal, 40 s | swordsmen +15% damage | curved blades (p. 131–135) | Iberian and Mauryan variant, a further +20% for swordsmen |
| Draco Standards *(new)* | stronghold, city, 200 wood 300 metal, 40 s | draco bearers gain a second aura: soldiers within 30 m +8% speed | Trajan's Column | unlocked aura, like the Germanic Grove of Fetters |
| Mountain Cisterns *(new)* | stronghold, city, 200 wood 300 stone, 40 s | garrisons in fortresses, stone towers and civic centres heal 3 more per second and hold against capture 25% better | three cisterns, the most elaborate at Blidaru (p. 186) | shared garrison healing, +1 |

## Ideas not used, or used differently

| Idea | Decision |
|---|---|
| Murus Dacicus | Already the civilization's wall bonus (+20% health). A second wall technology on top would make sieges dull |
| Royal Foundries | Became the ironworks **building**: its technologies cost 10% less metal |
| Iron Agricultural Implements | Left out. The same +10% grain is already the Gauls' own technology, and we want distance from them |
| Mountain Aqueducts | House population is already a shared technology (+20%, twice). The evidence for water works went into Mountain Cisterns |
| Warrior Aristocracy | Was in as Cap-Wearers (champions train faster, citizens slower); removed, a percentage nobody would notice |
| Terraced building | Was in as Carpathian Terraces (faster, tougher buildings); removed, the Woodland Hamlet does more for the early game |
| Tribal Confederation | Left out. The Dacians have no mercenary units. Revisit if Bastarnae or Sarmatians are added |
| Draco Standards +20% radius | The game does not let technologies change an aura's radius. An unlocked second aura does the same job |
| Oath of Zalmoxis | Left out. A second Zalmoxis technology, and Burebista already lowers required experience by 20% |
| War-horn and battle-cry cue | Done with owner-approved recordings, but only at rare moments: a hero arrives, the settlement alarm, draco trumpeters arrive, Draco Standards researched. Not on every attack |

## Mountain Kingdom

Structures +10% capture points. Until 22 December 2026 warships and cavalry also trained 15% slower; that was dropped, because Greek civilizations get the same and 10% health without a price. The weaknesses on horseback and at sea remain in the unit list. Celtic buildings work the other way: faster to build, weaker, easier to capture.

## Buildings

| Building | Replaces | What is special |
|---|---|---|
| Royal Ironworks | forge | technologies −10% metal; costs and builds like every forge |
| Great Sanctuary | temple | two religious technologies; 100 wood and 200 stone instead of 300 stone |
| Mountain Stronghold | fortress | garrison 25 instead of 20, 12 arrows instead of 10; costs 50 stone more, builds slower; two technologies |
| Tower House | stone tower | +3 population: these towers were homes; takes wood deliveries (a game idea, not evidence); costs 50 wood more |
| **Woodland Hamlet** | nothing, it is an extra building | village phase, 100 wood, 45 s, civilians only: +5 population **and** a dropsite for wood and food, in own or **neutral** territory, 50 m apart. 400 health, no garrison, 200 capture points |
| Great Round Sanctuary | wonder | standard numbers, original model at real size (29.4 m) |

Except for the hamlet they replace the standard types, so nothing extra has to be built to keep up, and the computer player can use them. The computer player does not know the hamlet and will not build it.

## Review of 21 December 2026

A second AI model read all rules and numbers against the 15 shipped civilizations. Its proposals were checked in the game's files; the first two groups below were applied.

- **Mistakes corrected:** the dock sold two technologies for ships the Dacians do not have; Foreign Engineers was a town technology in a city building; the relic of *Capture the Relic* still gave Gallic bonuses (now: workers carry 5 more wood and stone).
- **A more Dacian economy:** Tower Houses take wood; the wood bonus belongs to civilians only; Terraces moved to the storehouse, where it competes with other gathering technologies; Foreign Engineers cheaper.
- **Waiting for the first match:** Burebista for citizen soldiers only, Mountain Cisterns healing 2 instead of 3, team discount for walls only.
- **Second round, after the owner found the civilization too plain:** the numbers in a fight are average to good, but before the city phase there was little to *do* that others cannot, and every shipped civilization has at least one building type of its own. Hence:
  - the **Woodland Hamlet**, a reason to leave the walls early, with its own risk;
  - the **Draco Bearer from the town phase** at the barracks (the Gallic trumpeter needs the city phase), same numbers and price;
  - a **siege role** for the Draco Bearer: after Foreign Engineers, one inside a battering ram gives +40% crush damage, and the army outside loses its standard meanwhile;
  - bolt shooters without a technology, as other civilizations have them;
  - Decebalus only attacks (his building health is gone); Terraces and Cap-Wearers removed.
- **The Deathless replaced (22 December 2026, chosen by the owner from five options):** +5% infantry health was dull. The Messenger is a decision (economy or battle, now or later) and a moment both players see. The enemy can kill him on the way or during the 3 seconds, wound him (the fire starts with his share of health), destroy the fire (450 health) or step back.
- **Icons (22 December 2026, asked for by the owner):** buildings use the icons all 15 shipped civilizations share, so the build menu reads as usual; only the Woodland Hamlet and the two fires have their own (`own_icons` in `set.json`). Riders, Burebista and the trader are shown with their animals, as elsewhere.
- **Circle and signals of the rites (22 December 2026, asked for by the owner):** while he pleads and as long as the fire burns, a circle on the ground marks the 40 m exactly: orange-red with wolf's teeth for Victory, pale blue with ears of grain for Harvest. Shape and brightness differ too, for eyes that confuse colours, and both differ from the plain bands of territory borders. Both sides see it. Each plea has its own three seconds of sound (quickening drums; a pipe), its own lighting (horn and shouts; bells), and the fire hisses when it ends. One limit of the game: ordered while walking, he glides on in the praying pose, and on arriving the circle hides until the fire is lit.
  - Not chosen: heroes who return once from the sanctuary; an oath button (stronger, but bleeding to death); enemies shaken by a fallen Dacian; wounded soldiers who hit harder (the game cannot do that without a script of our own).
  - He cannot be garrisoned, because a rite inside a building would have no place to burn. So he cannot cross water either.
- **Advised against:** new units, a stone thrower, a stronger falx, speed for all infantry, forest or height bonuses.

## Heroes

**Dromichaetes was added.** Strabo (7.3.8, 7.3.14) tells how he captured Lysimachus, one of Alexander's successors, treated him as a guest and made peace. He is also the only one of the four who lived well inside the game's usual period (about 290 BC). Soldiers near him +1.5 capture attack, for the king he took alive and let go; structures +10% territory and capture points. Until 22 December 2026 his soldiers had +1 resistance, the same mechanic as shipped heroes.
**Not added:** Cotiso, Scorilo and Comosicus. Too little is known to base abilities on, and four heroes is already one more than most civilizations have. They remain names of computer players.

## Combinations to watch

After the balance review of 22 December 2026 (`BALANCE.md`, "Group fights and economy").

- **Falx warrior with everything:** Curved Iron 1.15 × draco bearer 1.10 × Decebalus 1.15 = **1.45 times** the damage, and 1.19 times the speed with Draco Standards. It takes two technologies, a champion and a hero in one place, but this is the first thing to weaken if attacks feel unstoppable.
- **Defence:** wall bonus 1.20 plus cisterns. Siege engines should still settle it; if not, lower the healing of the cisterns first.
- **Plea for Victory:** in a simple calculation 20 swordsmen then beat 22 equal ones three times out of four, and lose to 24. Dromichaetes no longer adds to it. If fights feel decided by it: first 30 instead of 45 seconds, then +1.
- **Hamlet:** house (75 wood) and dropsite (100 wood) in one for 100. If players build only hamlets, first raise it to 125 wood and 65 m distance.
- **Ram with a Draco Bearer:** 150 → 210 crush damage a blow. If fortresses fall too fast, lower it to +25%.
- **Tower houses as housing:** 3 population for 250 resources is a poor price beside a house (5 for 75), so it should not replace houses.
