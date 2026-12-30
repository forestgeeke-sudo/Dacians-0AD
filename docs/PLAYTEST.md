# First playtest

For a person with 0 A.D. **0.28.0** from Flatpak on Linux.

> **Played once so far** (22 December 2026): buildings and functions worked. The files pass our checks, but
> whether the civilization *plays* properly is unverified. That is what you are testing. Units, heroes, buildings, sounds and music are our own or licensed for the mod. The field and the relic cart use the game's shared look ([list](STANDINS.md)); the bolt shooter is the game's Greek machine with a Dacian crew.

## 1. Install

Close the game. In a terminal, in the project folder:

```bash
git lfs pull                                                  # fetches the showcase map
MODS=~/.var/app/com.play0ad.zeroad/data/0ad/mods
mkdir -p "$MODS" && cp -rT mods/dacians "$MODS/dacians"
```
Not on the owner's two computers: there the mod is part of the combined mod `ages_and_civs` and is already on (`HANDOFF.md`, "Two computers, one version"); skip steps 1 and 2.

Use a copy, not a link: the Flatpak game cannot follow links to other folders. No project folder yet? See *Install* in the [README](../README.md).

## 2. Switch it on

1. Start 0 A.D. and open **Settings > Mod Selection**.
2. In the list of available mods choose **Dacians (development)** and press **Enable**.
3. For the first test, disable other gameplay mods, so that any problem is ours.
4. Press **Save and Restart**.

If it is missing or greyed out, check that `mod.json` is directly inside `mods/dacians` and that the game is 0.28.0.

## 3. Look before you play (5 minutes)

- **Learn to Play > Structure Tree**, choose *Dacians*: do all buildings and units have a picture and a name? (An AI agent opened this page, the overview and the civilization list; no match was started.)
- **Scenario Editor > File > Open > `dacians_showcase`**: every original building and soldier on one map.

## 4. First match (20-30 minutes)

1. **Single-player > Matches**. Map type *Random*, map *Mainland*, size *Tiny* or *Small*, two players.
2. Your civilization: **Dacians**. Opponent: *Petra Bot*, difficulty **Sandbox** (it does not attack).
3. Tick the cheats option if you want to skip waiting; say so in your notes.
4. Play a normal opening: gather, build houses, train soldiers, advance a phase, build walls, attack something.

A second match as another civilization against a Dacian bot shows whether the computer player can use them.

## 5. What to look at

**Start**
- [ ] The match starts without red error text
- [ ] Civic centre, workers, foot soldiers and a rider appear, and all can be selected and moved

**Economy and building**
- [ ] Workers gather all four resources and deliver them at the storehouse and farmstead
- [ ] Workers can build every building in their list; foundations have the right size and nobody gets stuck
- [ ] Smoke, player colour, damage and collapse look right; nothing floats or sinks on a slope
- [ ] Advancing to the next phase works

**Defence**
- [ ] Walls join without gaps, soldiers can stand on them, and they stand *on* the walkway
- [ ] The gate opens, closes, locks and lets units through
- [ ] Towers shoot, and soldiers can enter and leave

**Soldiers**
- [ ] Swordsman, spearman, javelin thrower and bowman walk, fight, gather, build and die naturally; both riders fight and hunt (riders never build)
- [ ] Weapons and shields stay in the hands; cloak and tunic do not tear
- [ ] Common, advanced and elite ranks are easy to tell apart (nothing, cloak, cloak and cap)
- [ ] Falx warrior: swings the two-handed blade properly, is deadly in melee and falls quickly to arrows
- [ ] Noble guard, draco bearer, Roxolani lancer and the four heroes can be trained (barracks, fortress, stable)
- [ ] The six Dacian technologies can be researched and do what they say: ironworks 2, sanctuary 2, stronghold 2 ([list](DESIGN_DECISIONS.md))
- [ ] Woodland Hamlet: civilians (not soldiers) can build it from the start, also outside the border; it adds 5 population, takes wood and food, and keeps its owner in neutral land
- [ ] Messenger: after the technology the sanctuary trains one; his two buttons are easy to find and tell apart; after 3 seconds a fire burns in his place, soldiers or workers around it show an icon, and it goes out by itself after 45 or 90 seconds
- [ ] Messenger: easy to find in a crowd (bear hide, sun staff, torch)? Circle clear on grass, snow and sand, gone when the fire is out, no hindrance when selecting units inside it? Sounds: do you know without looking which plea it is and when it ends? (nobody has heard them yet)
- [ ] The barracks trains Draco Bearers from the town phase; after Foreign Engineers, a ram with one inside shows more crush damage and loses it again when he leaves
- [ ] A Tower House adds 3 population and workers bring wood to it, also without being told; after Draco Standards, soldiers near a draco bearer walk faster

**Feel**
- [ ] At normal distance you can tell the buildings apart, and Dacians from Gauls
- [ ] Nothing seems far too strong, weak, cheap or slow (the eight questions at the end of [BALANCE.md](BALANCE.md) are the ones that matter)
- [ ] The game stays smooth with many Dacian buildings on screen

## 6. Report

Write down what you did, what you expected and what happened. Useful extras:

- **Screenshots:** F2
- **Log:** `~/.var/app/com.play0ad.zeroad/.local/state/0ad/log/mainlog.html` and `interestinglog.html`. Copy them before you start the game again
- Project version: `git log -1 --oneline`

## 7. Update or remove

Update: `git pull`, delete the installed `dacians` folder, repeat step 1. Remove: disable it in *Mod Selection*, then delete that folder.
Saved games and replays made with the mod need the same version of it.

## Listen

- [ ] Seven music pieces fit the mood; note any that does not (titles in `docs/AUDIO.md`)
- [ ] The horn sounds when a hero arrives and when the civic centre raises the alarm
- [ ] The battle cry sounds when a draco trumpeter arrives or Draco Standards is finished, and never on ordinary attacks
- [ ] Unit grunts do not annoy after ten minutes; the single female reply may repeat too much
- [ ] House, ironworks and finished timber buildings have their own sounds, at the same level as the game's other sounds
