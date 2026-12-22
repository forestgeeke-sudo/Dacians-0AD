# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Fetches the sources named in audio.json, cuts and levels them, and writes sounds, sound groups and music into mods/dacians/audio.   build_audio.py [--sounds]
Needs ffmpeg and numpy (sounds under "made" come from made_sounds.py). Downloads are kept in ~/.cache/dacians-0ad/audio; sources.sha256 pins them, so a source that changes stops the build."""
import hashlib, json, pathlib, re, subprocess, sys, urllib.parse, urllib.request, wave
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; MOD = HERE.parents[1] / "mods/dacians"; OUT = MOD / "audio"; CACHE = pathlib.Path.home() / ".cache/dacians-0ad/audio"; J = json.loads((HERE / "audio.json").read_text())
PIN = HERE / "sources.sha256"; pins = dict(reversed(l.split("  ")) for l in PIN.read_text().splitlines()) if PIN.exists() else {}


def fetch(name, url):
    p = CACHE / name
    if not p.exists(): CACHE.mkdir(parents=True, exist_ok=True); p.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=90).read())
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    if pins.setdefault(name, h) != h: raise SystemExit(f"{name} is not the file that was reviewed; look at it before changing sources.sha256")
    return p


def ff(*a): return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-y", *map(str, a)], capture_output=True, text=True, check=True).stderr
def ogg(chain, inputs, out, peak=None, lufs=None, ch=1, q=5):
    """Two passes: measure, then one fixed gain. Nothing is compressed or limited."""
    pre = [x for i in inputs for x in ("-i", i)]
    if peak is not None: gain = peak - float(re.search(r"max_volume: (-?[\d.]+)", ff(*pre, "-filter_complex", chain + ",volumedetect[o]", "-map", "[o]", "-f", "null", "-"))[1])
    else:
        t = ff(*pre, "-filter_complex", chain + ",ebur128=peak=true[o]", "-map", "[o]", "-f", "null", "-"); gain = min(lufs - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", t)[-1]), -.5 - float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", t)[-1]))
    out.parent.mkdir(parents=True, exist_ok=True); ff(*pre, "-filter_complex", f"{chain},volume={gain:.2f}dB[o]", "-map", "[o]", "-map_metadata", -1, "-ac", ch, "-ar", 44100, "-c:a", "libvorbis", "-q:a", q, "-fflags", "+bitexact", "-flags:a", "+bitexact", "-serial_offset", 1, out)


def made(name):
    import made_sounds
    CACHE.mkdir(parents=True, exist_ok=True)
    with wave.open(str(CACHE / f"made_{name}.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(made_sounds.SR); w.writeframes(made_sounds.make(name).tobytes())


def clip(item):
    name, parts = item; src = sorted({p[0] for p in parts}); lanes = []
    for i, (s, start, dur, at, vol, fade) in enumerate(parts): lanes.append(f"[{src.index(s)}:a]atrim={start}:{start + dur},asetpts=PTS-STARTPTS,aformat=channel_layouts=mono:sample_rates=44100,highpass=f=55,afade=t=in:d=0.008,afade=t=out:st={dur - fade}:d={fade},volume={vol},adelay={round(at * 1000)}[p{i}]")
    if len(parts) == 1: chain = lanes[0].rsplit("[", 1)[0]
    else: chain = ";".join(lanes) + ";" + "".join(f"[p{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)}:duration=longest:normalize=0"
    peak = next(v for k, v in J["peaks_db"].items() if name.startswith(k)); ogg(chain, [CACHE / (f"made_{s}.wav" if s in J["made"] else f"freesound_{J['freesound'][s]['id']}.mp3") for s in src], OUT / f"dacian/{name}.ogg", peak=peak)


KIND = {"world": dict(Gain=1, Priority=90), "select": dict(Distanceless=1, Gain=1, Priority=70), "complete": dict(Distanceless=1, HeardBy="owner", Gain=1, Priority=30), "alarm": dict(Omnipresent=1, HeardBy="owner", Gain=1, Priority=100), "voice": dict(Distanceless=1, Gain=.8, Priority=100)}
def group(path, kind, clips, gain=None):
    # with RandGain the engine ignores Gain and draws from GainLower to GainUpper, 0.8 to 1 unless given (SoundGroup.cpp)
    f = dict(KIND[kind]); f.update(Gain=gain or f["Gain"]); f.update(ConeGain=1, Looping=0, RandOrder=1, RandGain=1, GainUpper=f["Gain"], GainLower=round(.9 * f["Gain"], 2), RandPitch=1); f.update(dict(PitchUpper=1.08, PitchLower=.92) if kind == "voice" else dict(PitchUpper=1.03, PitchLower=.97)); f.update(Threshold=1, Path="audio/dacian/")
    p = OUT / f"{path}.xml"; p.parent.mkdir(parents=True, exist_ok=True); p.write_text('<?xml version="1.0" encoding="utf-8" standalone="no" ?>\n<SoundGroup>\n' + "".join(f"\t<{k}>{v}</{k}>\n" for k, v in f.items()) + "".join(f"\t<Sound>{c}.ogg</Sound>\n" for c in clips) + "</SoundGroup>\n")


def track(t): ogg("[0:a]anull", [fetch(t["file"][:-4] + ".mp3", "https://incompetech.com/music/royalty-free/mp3-royaltyfree/" + urllib.parse.quote(t["title"] + ".mp3"))], OUT / "music" / t["file"], lufs=J["music"]["lufs"], ch=2, q=4.5)


if __name__ == "__main__":
    for s in J["freesound"].values(): fetch(f"freesound_{s['id']}.mp3", f"https://cdn.freesound.org/previews/{s['preview']}-hq.mp3")
    for n in J["made"]: made(n)
    for k, g in J["groups"].items(): group(k, g["like"], g["clips"], g.get("gain"))
    for who, acts in J["voices"].items(): [group(f"voice/dacian/civ/civ_{who}_{a}", "voice", c) for a, c in acts.items()]
    with ThreadPoolExecutor(4) as x: list(x.map(clip, J["clips"].items())); list(x.map(track, [] if "--sounds" in sys.argv else J["music"]["tracks"]))
    PIN.write_text("".join(f"{h}  {n}\n" for n, h in sorted(pins.items()))); print(len(J["clips"]), "sounds;", len(list((OUT / "music").glob("*.ogg"))), "music tracks")
