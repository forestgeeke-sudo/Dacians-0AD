# Balance: what the Dacians get, and why

Numbers come from the templates of 0 A.D. 0.28.0. The full tables are in [BALANCE_DATA.md](BALANCE_DATA.md), written by `./zeroad --mods mods/dacians balance dac --out docs/BALANCE_DATA.md`.

**What this is not.** No match was played, by a person or by the computer. The figures compare units on paper: one against one, standing still, without technologies unless stated. They say nothing about micromanagement, economy timing, maps or numbers of troops. No current public ranking of the civilizations was found, so "among the best" is judged only against the units of the other civilizations. Personal play has to confirm it.

## How the shipped civilizations are balanced

- **Citizen soldiers are standardized.** 100 of 104 basic soldiers have exactly the combat numbers and cost of the shared template. Civilizations differ in *which* types they have.
- **Champions vary, within limits.** 46 of 69 are identical to the shared template. The others trade one strength for one weakness, or a price.
- **Civilization bonuses are small and narrow**: one or two, usually 5–20% on one kind of thing. Larger figures (up to +200%) apply to one building type and raise its cost as well.
- **Team bonuses** give 10–50% on one narrow thing.
- **Unique technologies** cost 300–1800 resources for 5–25%.
- **Heroes** give about 10–20% within 60 metres, or a similar economy effect everywhere.

## The Dacian plan: hold the mountains, then strike hard

The evidence points at strong walls and towers, forests, curved blades, and allies and engineers from outside. The army had few horsemen of its own. The bonuses follow that and stay inside the ranges above.

| Element | Effect | Comparable to |
|---|---|---|
| Timber (civilization bonus) | civilians +10% wood gathering (0.77 a second; soldiers stay at 0.75) | Gallic harvester, +10% grain (paid technology) |
| Mountain strongholds (civilization bonus) | city walls and stone towers +20% health | Han walls +50% health; Greek buildings +10% |
| Mountain Kingdom (civilization bonus) | structures +10% capture points; warships and cavalry train 15% slower | Greek buildings +10% health and capture points, no drawback |
| Team bonus | towers, fortresses, walls −15% stone | other team bonuses, 10–50% |
| Curved Iron (ironworks, city phase, 400 food 400 metal, 360 after the discount) | swordsmen +15% melee damage | Iberian/Mauryan sword technology, +20% |
| Messenger to Zalmoxis (temple, town phase, 300 food 200 metal; each messenger 150 food, 120 s, one at a time) | soldiers within 40 m +2 resistance (19% less damage) for 45 s, **or** workers within 40 m +25% gathering for 90 s | Iberian monument, +20% attack within 50 m, permanent but fixed; heroes +1 resistance |
| Tower House | also accepts wood, so a defended settlement can follow the forest | no shipped tower takes resources |
| Foreign Engineers (ironworks, city phase, 100 food 100 metal, 90 after the discount) | one Draco Bearer inside a battering ram: +40% crush damage | garrisoned infantry speeds up every civilization's rams; no other bonus on the blow |
| Woodland Hamlet (village phase, 100 wood) | +5 population and a dropsite for wood and food, also in neutral territory; weak and cannot be garrisoned | house 75 wood, storehouse or farmstead 100 wood each, all bound to own territory |
| Four more technologies, five special buildings | see [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md) | listed there |
| Draco Bearer (champion, 300 resources, from the town phase at the barracks) | soldiers within 20 m +10% damage | Gallic trumpeter, city phase, enemy soldiers within 20 m −10% damage |
| Decebalus | soldiers within 60 m +10% damage and speed | Alexander, +10% damage +15% speed |
| Burebista | soldiers −10% cost, −20% training time and promotion experience | Indibil, −15% cost −20% time |
| Dromichaetes | soldiers within 60 m +1 resistance; structures +10% territory and capture points | Caros of Iberia, +1 resistance within 50 m |
| Deceneus | healing within 35 m, workers +10% gathering | Viridomarus, +15% gathering |

**Weaknesses, on purpose:** no slingers, no elephants, no champion archers; citizen archers and sword cavalry only from the town phase; Roxolani lancers are slow; no stone throwers and no siege ships; the falx warrior has no shield.

## Strong and weak, in one look

Judged on paper beside the 15 shipped civilizations, after the changes of 21 December 2026.

| | Before city phase | City phase |
|---|---|---|
| Economy | good: civilians on wood, hamlets at the forest | average to good |
| Open battle | average, better with a Draco Bearer | strong: falx, lancers, heroes |
| Siege | weak | average: rams led by a Draco Bearer, bolt shooters; no catapults |
| Defence | strong | strong |
| Sea | weak | weak |

## The falx warrior

Same price as a standard champion swordsman (220 resources, 80 metal) and the same health.

| | Standard sword champion (also Rome's) | Falx warrior | Rome's Praetorian Guard, scenario maps only |
|---|---|---|---|
| Damage per second | 21.3 hack | 26 hack | 33.3 hack |
| Resistance hack / pierce | 6 / 6 | 5 / 3 | 6 / 6 |
| Walking speed | 9.5 | 10.45 | 9.5 |
| Duel value (1.00 = even) | 1.43 | 1.52 | 2.01 |
| Survival under arrows (1.00 = average) | 1.15 | 0.84 | 1.03 |

It beats the standard sword champion narrowly (kills in 14.5 s, dies in 15.9 s), loses to the strongest Spartan champion, and falls about a quarter faster to arrows. With Curved Iron its duel value is about 1.75. The Praetorian Guard would beat it, but no building trains it and no trainable unit is promoted to it; in a match Rome has the standard champion.

## Against Rome and Carthage

Seconds until one kills the other, face to face, without technologies, counters included (`Bonuses` in the templates).

| Ours | Rome: champion foot | Rome: champion horse | Carthage: Sacred Band foot | Carthage: Sacred Band horse | Carthage: war elephant |
|---|---|---|---|---|---|
| Falx warrior: kills in / dies in | 14.5 / 15.9 | 18.8 / 14.1 | 14.5 / 16.5 | 16.9 / 17.4 | 58.6 / 14.4 |
| Noble guard | 20.3 / 17.6 | 10.1 / 15.7 | 20.3 / 20.3 | 10.0 / 21.4 | 90.3 / 15.6 |
| Roxolani lancer | 21.4 / 28.3 | 15.1 / 25.2 | 21.4 / 13.7 | 15.0 / 20.5 | 94.8 / 23.6 |

Citizen soldiers are equal in all three. Rome adds catapults, onagers and ram and siege ships; Carthage adds elephants, slingers, mercenaries, catapults and the same ships. The Dacians answer with champion foot, armoured lancers, a larger fortress and tougher walls.

An earlier version (20 hack + 6 crush) lost to the standard swordsman, because champions resist crushing damage strongly. It was replaced.

## Questions for playtesting

1. Do archers and slingers stop falx warriors easily enough, or too easily?
2. Is a Tower House at the forest worth it beside a storehouse, or is it always the right choice? Can wounded workers still enter it easily (garrison key), now that a right click delivers wood?
3. Do walls and towers make the Dacians dull to attack? Reduce the healing of the cisterns first.
4. Is a falx attack with Decebalus, a draco bearer and Curved Iron (1.39 times the damage) stoppable at equal cost?
5. Is Curved Iron always bought? If so, raise the cost before lowering the effect.
6. Do you still build houses and storehouses, or only hamlets? Can an enemy punish a hamlet outside the border?
7. Is a Draco Bearer worth 300 resources in the town phase, and is it worth taking him out of the army to lead the ram?
8. Is a messenger every two minutes an event or a chore? Do you use both pleas, and does the enemy ever stop one?
