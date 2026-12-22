# Dacian audio design — prototype 01
> **Kept as a record of the first sketches.** What the mod really contains is in [AUDIO.md](AUDIO.md). None of the synthesized sketches below is used: the owner chose recorded
> sounds instead (audition 01 and the voice audition). The three planned original pieces of music were not composed; the mod has seven licensed pieces by Kevin MacLeod.

Status: experimental, December 21, 2026. Target: 0 A.D. 0.28.0.

## Direction
Earthy, restrained, tactile. Use wood, leather, iron, breath, skin drums, dry room/field acoustics; avoid trailer booms, electronic UI chirps, constant cinematic crescendos or exaggerated gore. A civilization's identity should come from selective distinctive cues, not replacing every shared sound. This is a creative interpretation, not a claim to know actual Dacian musical practice.

## First six original procedural sketches
| ID | Event | Length | Treatment |
|---|---|---|---|
| war_horn | custom military alert/ceremonial cue (hook TBD) | 2.05 s | two breathy horn calls |
| falx_swing | attack_melee candidate | 0.48 s | curved blade air movement, faint metallic edge |
| shield_impact | impact candidate, verify actual engine event and target type | 0.49 s | wood body and muted iron rattle |
| smithy_select | select on smithy | 1.35 s | two iron strikes and bench knock |
| house_complete | constructed | 1.35 s | wooden knock, hide drum, small horn flourish |
| civic_centre_select | select | 1.10 s | low hide drum and restrained horn |
Three seeded variants per event. These are synthesized placeholders, not field recordings; audition, replace or refine with original Foley as appropriate. No samples from the base game or copyrighted libraries. Original work remains subject to the project's owner-approved licensing decision; see docs/LICENSING.md.

## Reproduce
From repo root: install numpy and scipy in a Python environment, ensure ffmpeg with libvorbis/libmp3lame is on PATH, then run:
```sh
python tools/audio/generate_sfx.py --out audio_sketches
```
Outputs 18 WAV masters (16-bit PCM, 44.1 kHz mono), 18 Ogg Vorbis assets, and a montage MP3. All 18 Ogg files generated and ffprobe confirmed Vorbis/44100/mono in author environment. No 0 A.D. runtime testing yet. The montage uses variant 1 for each event in table order with 1-second gaps. Sound group gain must be tuned in engine; peak targets in code are not loudness targets.

## Integration handoff
- Inspect installed 0.28.0 public audio group XML and relevant template/actor event definitions, plus the current dac civ JSON. Use actual local schema, not guessed fields.
- Place approved Ogg files and sound group XML in mod audio/dacians/ subdirectories; override only the selected template sound groups. Use random variant selection if verified by engine schema. Avoid base-game file edits.
- Start with house constructed and civic centre/blacksmith select; test in actual match, not only Atlas. Check one-shot timing, spatial attenuation, relative levels, simultaneous events and 20+ repeated triggers. Confirm falx attack timing against reused animation and avoid double triggering; keep shared generic impact if weapon-specific hookup is not supported.
- Keep generic footsteps, livestock, stone mining, wood gathering, fire and other existing sounds initially; maintain existing sonic consistency. Additional original Foley: timber doors, palisade assembly, loom, potter, tack, shield and armor rustle, sanctuary low percussion. Never assume a new event exists; document any custom JS/actor hook separately.
- Voices: ancient Dacian is too poorly attested to provide confident translated command phrases. Start matched male/female nonlexical acknowledgements and exertions or temporarily inherited voice groups; for full lines seek linguistic advice, document every reconstruction as speculative. Do not present modern Romanian as ancient Dacian or use invented lines as authentic.
- Music (plan, replaced by the licensed pieces): civ-specific peace tracks through the civ JSON Music array; confirm supported battle states in installed version. Sketch three original instrumental pieces: 'Mist over the Carpathians' (slow flute/reed, plucked strings, drone), 'The Stone Terraces' (light drums, warm strings, rhythmic plucks), 'Under the Draco' (low horns, skin drums, tense pulse). Working titles and instrumentation are artistic choices, not documented reconstructions. No borrowed melodies. Target 2–4 min tracks, subtle mix with gameplay, stereo Ogg, clean transitions. 

## References
- https://docs.wildfiregames.com/entity-docs/r28/components/sound/ (engine sound group binding)
- https://github.com/0ad/0ad/blob/master/binaries/data/mods/public/simulation/templates/template_unit_infantry.xml (older mirror example of commands/activities)
- https://github.com/0ad/0ad/blob/master/binaries/data/mods/public/simulation/data/civs/gaul.json (older mirror example of civilization music mapping)
- https://en.wikipedia.org/wiki/Dacian_language (initial background; seek academic sources before language decisions)
