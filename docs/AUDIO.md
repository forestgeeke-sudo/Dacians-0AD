# Sound and music

Source of truth: `assets/dacian_audio/audio.json`. Build: `python3 assets/dacian_audio/build_audio.py` (`--sounds` skips the music; about 45 seconds in all).
Downloads are pinned by checksum in `sources.sha256`. Authors and licences: [CREDITS.md](../CREDITS.md).

## Music

Seven pieces by Kevin MacLeod, 26 minutes in all; the shipped civilizations have 2 to 8 pieces and 6 to 28 minutes. Flutes, low strings, choir, frame-like
drums, harp and mandolin; nothing electronic. **They were chosen from the composer's descriptions, instruments and measurements. Nobody has judged them by
ear for this mod yet.** This is mood, not reconstruction: no Dacian music survives.

The level is set to -14.5 LUFS (a loudness measure); shipped tracks we measured lie at -13 to -16. To swap a piece, change its entry in `audio.json`, run the
build, and copy the file list to `Music` in `dac.json` (a test compares them).

## Sounds

Recorded sounds were approved by the owner by ear; rejected and undecided candidates are not used. Records of the auditions: [first ideas](DACIAN_AUDIO_DESIGN.md),
[recorded sounds](DACIAN_FOLEY_AUDITION_01.md), [voices](DACIAN_VOICE_AND_AUDIO_AUDIT.md); their scripts are in `tools/audio/` and are not part of the build.

| Sound | Heard when |
|---|---|
| Smithy | Royal Ironworks selected |
| Wooden door | house selected |
| Timber placed | house, woodland hamlet, storehouse, farmstead, barracks, ironworks or sanctuary finished |
| War horn | a hero arrives; the civic centre raises the alarm |
| Group battle cry | a draco trumpeter arrives; Draco Standards researched |
| Male grunts and effort, one female effort | unit answers to orders |
| Two drum strokes and a bell | the Messenger to Zalmoxis is ready |
| Drum tap with jingles | the Messenger is selected or ordered |
| Quickening drums / rising pipe | he pleads for Victory / for Harvest (heard by anyone looking there) |
| Fire flares up with horn and shouts / with bells | the fire of Victory / of Harvest is lit |
| Hiss, low drum, deep bell | one of the fires has gone out |

The Messenger's drums, bells, pipe, jingles and fire are computed by `made_sounds.py` (list `made` in `audio.json`), not recorded; horn and shouts are the
approved clips. **Nobody has judged these eight by ear yet**; they were checked for level, length and pitch range only.

Unit answers are wordless on purpose: Dacian is almost unrecorded, and modern Romanian would be false. Before this, units answered in Greek, the game's
default when a template names no language. The female voice has a single approved clip, so it repeats; more short ones like it are wanted.

**Loudness:** in a sound group, `RandGain` makes the engine ignore `Gain`. Our horn, battle cry and voices were therefore louder than set until
2026-12-21; the build now writes a range around the wanted level instead.

Everything else (weapons, footsteps, alarms, other buildings) stays the game's. No shared sound is replaced, so other civilizations sound as before.

## Checks

- `./zeroad validate` reports sound groups, clips, unit voices and music that point to missing files.
- `tests/test_audio.py` checks groups against the game's own grammar, the music length, the credits and that build input and mod agree.
- On 2026-12-21 all clips and tracks were loaded by the game itself with a silent sound driver (`ALSOFT_DRIVERS=null` in `run-isolated.sh`); three
  deliberately broken files were reported, so the check can fail. That shows they play, not how they sound in a match.
