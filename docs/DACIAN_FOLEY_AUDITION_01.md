# Recorded Foley audition 01 — December 21, 2026

> **Record of an audition.** Outcome: the owner approved 02 (smithy), 04 (door), 06 (timber) and 10 (pipe horn). These four are in the mod ([AUDIO.md](AUDIO.md)); the others are not used.
> The mod still uses clips cut from the Freesound *preview* files, because downloading the originals needs an account.

User liked the prior procedural blacksmith selection, but was unsure about the others. This round tests recorded sound and acoustic Foley instead. Run `python tools/audio/foley_audition.py` from repo root with Python, numpy, scipy and ffmpeg. Outputs public-preview-derived WAV/OGG clips and a 23-second MP3 montage. All source pages identified CC0. The preview files were actually downloaded; these are compressed audition cuts, not lossless production masters. Before final integration acquire original files through normal Freesound download and reconfirm licenses. No base-game audio copied. No engine audition or subjective listening test by author; cuts selected from waveform transients and documented source content.

| Clip | Montage time | Source/character |
|---|---:|---|
| 01 | 0.00 | two real hammer strikes |
| 02 | 2.13 | actual smithy work |
| 03 | 4.55 | single anvil hit |
| 04 | 6.34 | creaky wooden door |
| 05 | 8.74 | wood and anvil layer, shield proxy |
| 06 | 10.24 | two plank-drop impacts, timber placement proxy |
| 07 | 12.18 | sword-like whoosh; recording method not stated |
| 08 | 13.57 | leather jacket rustle, gear proxy |
| 09 | 15.49 | ram's horn excerpt; acoustic proxy, not claimed Dacian |
| 10 | 18.74 | plastic-pipe horn performance with reverb |

## Source credits (all CC0)
- anvil_a: https://freesound.org/people/SamsterBirdies/sounds/363169/ — public preview https://cdn.freesound.org/previews/363/363169_5487341-hq.mp3
- anvil_b: https://freesound.org/people/michorvath/sounds/270588/ — public preview https://cdn.freesound.org/previews/270/270588_3094998-hq.mp3
- smithy: https://freesound.org/people/LarsErikErtzgaardRingen/sounds/609757/ — public preview https://cdn.freesound.org/previews/609/609757_11576705-hq.mp3
- door: https://freesound.org/people/HowardV/sounds/393800/ — public preview https://cdn.freesound.org/previews/393/393800_1654262-hq.mp3
- horn: https://freesound.org/people/Sauron974/sounds/223368/ — public preview https://cdn.freesound.org/previews/223/223368_152878-hq.mp3
- war_pipe: https://freesound.org/people/adharca/sounds/539956/ — public preview https://cdn.freesound.org/previews/539/539956_4366671-hq.mp3
- wood: https://freesound.org/people/Abacagi/sounds/494476/ — public preview https://cdn.freesound.org/previews/494/494476_7667195-hq.mp3
- plank: https://freesound.org/people/unfa/sounds/857862/ — public preview https://cdn.freesound.org/previews/857/857862_1038806-hq.mp3
- leather: https://freesound.org/people/jfreem3/sounds/108533/ — public preview https://cdn.freesound.org/previews/108/108533_1795554-hq.mp3
- swing: https://freesound.org/people/velcronator/sounds/733888/ — public preview https://cdn.freesound.org/previews/733/733888_6703998-hq.mp3

Keep attribution as provenance even where not required. Next round: refine candidates chosen by owner, acquire full-resolution sources and integrate only after comparison with game mix.
