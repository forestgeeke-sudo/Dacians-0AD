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
| Timber (civilization bonus) | +10% wood gathering | Gallic harvester, +10% grain (paid technology) |
| Mountain strongholds (civilization bonus) | city walls and stone towers +20% health | Han walls +50% health; Greek buildings +10% |
| Mountain Kingdom (civilization bonus) | structures +10% capture points; warships and cavalry train 15% slower | Greek buildings +10% health and capture points, no drawback |
| Team bonus | towers, fortresses, walls −15% stone | other team bonuses, 10–50% |
| Curved Iron (forge, city phase, 400 food 400 metal) | swordsmen +15% melee damage | Iberian/Mauryan sword technology, +20% |
| Deathless (temple, town phase, 400 food 200 metal) | infantry +5% health | Spartan and Athenian hoplite technology, +10% for hoplites |
| Foreign Engineers (arsenal, town phase, 300 food 300 metal) | unlocks bolt shooters, trained from the city phase | Athens, Carthage, Rome and Sparta have them in the city phase and Macedon in the town phase, all without a technology |
| Five more technologies, four special buildings | see [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md) | listed there |
| Draco Bearer (champion, 300 resources) | soldiers within 20 m +10% damage | Gallic trumpeter, enemy soldiers within 20 m −10% damage |
| Decebalus | soldiers within 60 m +10% damage and speed; towers, fortresses, walls +15% health | Alexander, +10% damage +15% speed |
| Burebista | soldiers −10% cost, −20% training time and promotion experience | Indibil, −15% cost −20% time |
| Dromichaetes | soldiers within 60 m +1 resistance; structures +10% territory and capture points | Caros of Iberia, +1 resistance within 50 m |
| Deceneus | healing within 35 m, workers +10% gathering | Viridomarus, +15% gathering |

**Weaknesses, on purpose:** no slingers, no elephants, no champion archers; citizen archers and sword cavalry only from the town phase; Roxolani lancers are slow; siege beyond the ram needs a technology; the falx warrior has no shield.

## The falx warrior

Same price as a standard champion swordsman (220 resources, 80 metal) and the same health.

| | Standard sword champion | Falx warrior | Strongest shipped sword champion (Rome) |
|---|---|---|---|
| Damage per second | 21.3 hack | 26 hack | 33.3 hack |
| Resistance hack / pierce | 6 / 6 | 5 / 3 | 6 / 6 |
| Walking speed | 9.5 | 10.4 | 9.5 |
| Duel value (1.00 = even) | 1.43 | 1.52 | 2.01 |
| Survival under arrows (1.00 = average) | 1.15 | 0.84 | 1.03 |

It beats the standard sword champion narrowly (kills in 14.5 s, dies in 15.9 s), loses to the strongest Roman and Spartan champions, and falls about a quarter faster to arrows. With Curved Iron its duel value is about 1.75, still below those two before *their* technologies.

An earlier version (20 hack + 6 crush) lost to the standard swordsman, because champions resist crushing damage strongly. It was replaced.

## Questions for playtesting

1. Do archers and slingers stop falx warriors easily enough, or too easily?
2. Is +10% wood from the first minute too strong together with cheap wooden buildings?
3. Do walls and towers make the Dacians dull to attack? Reduce Decebalus' second effect first.
4. Is a falx attack with Decebalus, a draco bearer and Curved Iron (1.39 times the damage) stoppable at equal cost?
5. Is Curved Iron always bought? If so, raise the cost before lowering the effect.
