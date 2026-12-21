# Voice audition and inherited audio audit — 2026-12-21

## Owner-approved Foley from audition 01
#2 real working blacksmith, #4 wooden door, #6 timber placement, #10 final pipe-based war horn. Retain acoustic identity; acquire original masters through normal download before release. Intended mappings: smithy select, house select, construction completion/activity, military alarm (Dacian-only hook if supported). These are optional overrides of shared base building/alert sounds; do not replace base-game audio globally.

## Voice audition
Run python tools/audio/voice_audition.py from repo root (numpy, scipy, ffmpeg). 14 mono WAV/Ogg cuts and 29.75-second MP3 montage generated from public compressed CC0 previews. Cuts picked from waveform and source description; no subjective author audition or speech/language verification; check for intelligible modern or Norse words before using. Group cry is excerpted/faded; use sparingly and not for every soldier. The individual cries are from one performer/source pack, so add diverse performers if approved. The grunt candidates are optional generic human exertion and not prerequisites for civ identity.
- 0.00, 4.54, 9.43: solo battle cries
- 14.64: group cry
- 18.44, 19.45, 20.47: fight grunts
- 21.57, 22.76: attack grunts
- 23.94, 25.05: male lifting
- 26.24, 27.27, 28.52: female lifting

## Audio inheritance audit (older official GitHub archive + r28 Sound component docs; verify exact installed 0.28.0 files before merge)
- Generic infantry, cavalry and support templates map select/order_walk/order_attack/order_gather/order_garrison/order_build/order_repair (as appropriate for unit role) to voice/{lang}/civ/civ_{phenotype}_*.xml. Thus language-specific, not necessarily unique per civ or unit. Rome spearman sets Lang=latin; Gaul and Briton spearmen inherit same base spear template. Dacian voices must avoid false claims of linguistic authenticity. Reuse voice actor sets by role/gender; no need for separate voices per unit model.
- Human footsteps, running, mounted movement, horse death, human death (phenotype-specific), woodcutting, mining stone/ore, farming, foraging, meat gathering, construction, knife slaughter, bows, arrow impact, spear/pike/sword weapon groups, unit trained alarms and invalid-placement cues are generic or class-specific rather than civ-specific in inspected templates.
- Default structure select/constructed/collapse/attacked alarms are generic; civic centre and house use structure class select/complete cues, civic centre alerts and bow attacks likewise shared. Retain these by default except approved optional Dacian substitutions.
- Unit combat hit/exertion sounds and battle group atmospheres: check actual r28 actor and soundgroup hooks; no separate generic grunt hook established in the reviewed infantry template. If adding custom effort clips, layer into appropriate weapon sound groups or use verified actor event/cooldowns, never double-trigger or shout on every attack.
- Other fauna, weather/water ambience, siege impacts, UI, tech/phase/economy alarms: retain defaults pending any exception; not audited exhaustively. Music is a civ-defined playlist; create Dacian musical identity. Optional falx sound and horn, if appropriate, distinguish signature assets.
- Goal: focus on civilization-specific language/order responses, music, approved signature sounds, optional battle cry. Everything else inherit by default.
- References: https://docs.wildfiregames.com/entity-docs/r28/components/sound/ ; https://github.com/0ad/0ad/tree/master/binaries/data/mods/public/simulation/templates ; https://github.com/0ad/0ad/blob/master/binaries/data/mods/public/simulation/data/civs/gaul.json

## Source credits (CC0)
- cry1: https://freesound.org/people/WelvynZPorterSamples/sounds/621342/
- cry2: https://freesound.org/people/WelvynZPorterSamples/sounds/621343/
- cry6: https://freesound.org/people/WelvynZPorterSamples/sounds/621336/
- group: https://freesound.org/people/WelvynZPorterSamples/sounds/621371/
- male_fight: https://freesound.org/people/ale-batec/sounds/511023/
- male_labor: https://freesound.org/people/takareads/sounds/841313/
- male_attack: https://freesound.org/people/mf_gloom/sounds/517858/
- female_labor: https://freesound.org/people/Keskaowl/sounds/507730/
- female_labor2: https://freesound.org/people/DarkAliceNite/sounds/188363/
