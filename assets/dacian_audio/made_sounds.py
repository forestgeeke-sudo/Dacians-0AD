# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Sounds computed from formulas, no recording involved: frame drum, bronze bell, flute, rattle, flaring and hissing fire. They are our own work (CC BY-SA 3.0).
Used by build_audio.py for the clips that audio.json builds from "made" layers. The same numbers come out on every run."""
import numpy as np
SR = 44100


def t_(sec): return np.arange(int(sec * SR)) / SR
def noise(sec, lo, hi, seed):
    """noise between two pitches, soft edges"""
    n = int(sec * SR); f = np.fft.rfftfreq(n, 1 / SR); r = np.random.default_rng(seed); g = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); x = np.fft.irfft((r.normal(size=f.size) + 1j * r.normal(size=f.size)) * g, n); return x / np.abs(x).max()
def put(out, x, at, vol=1.0): i = int(at * SR); n = min(len(x), len(out) - i); out[i:i + n] += vol * x[:n]
def drum(sec=.9, pitch=104, seed=1, hard=1.0):
    """frame drum: a skin whose pitch drops as it settles, two overtones, the slap of the hand; the overtones carry it on small speakers"""
    t = t_(sec); ph = 2 * np.pi * np.cumsum(pitch * (1 + .55 * np.exp(-t / .035))) / SR; x = np.sin(ph) * np.exp(-t / .26) + .60 * np.sin(1.59 * ph) * np.exp(-t / .16) + .42 * np.sin(2.31 * ph) * np.exp(-t / .11) + .25 * np.sin(3.6 * ph) * np.exp(-t / .06); return x + hard * .8 * noise(sec, 250, 2600, seed) * np.exp(-t / .018)
def bell(pitch, sec=2.2, seed=2):
    """small cast bell: partials that do not fit one scale, each fading at its own speed"""
    t = t_(sec); return sum(a * np.sin(2 * np.pi * pitch * k * t + i) * np.exp(-t / d) for i, (k, a, d) in enumerate(((.5, .35, 1.1), (1, 1, .8), (1.19, .5, .6), (1.5, .3, .5), (2.0, .55, .42), (2.74, .25, .22), (3.76, .16, .12)))) * np.minimum(1, t / .002)
def flute(notes, seed=3):
    """bone or reed pipe: [(start, length, pitch)], breath, slow vibrato, a small slide into each note"""
    end = max(a + d for a, d, _ in notes) + .3; out = np.zeros(int(end * SR))
    for i, (a, d, p) in enumerate(notes):
        t = t_(d + .12); env = np.minimum(1, t / .05) * np.clip((d + .12 - t) / .14, 0, 1); f = p * (1 - .035 * np.exp(-t / .03)) * (1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .3)); ph = 2 * np.pi * np.cumsum(f) / SR
        put(out, env * (np.sin(ph) + .30 * np.sin(2 * ph) + .10 * np.sin(3 * ph) + .22 * noise(d + .12, p * .8, p * 3.2, seed + i)), a)
    return out
def rattle(sec, rate, seed=4, swell=True):
    """bronze jingles shaken `rate` times a second"""
    t = t_(sec); x = np.zeros(len(t)); r = np.random.default_rng(seed)
    for i in range(int(sec * rate)): k = t_(.09); put(x, sum(np.sin(2 * np.pi * p * k + r.random() * 6) for p in r.uniform(3300, 7200, 5)) * np.exp(-k / .022), i / rate + r.uniform(0, .012), r.uniform(.5, 1))
    return x * (np.minimum(1, .25 + t / sec) if swell else 1) / 4
def flare(sec=2.2, seed=5):
    """fire catching at once: a rush of air that brightens, then falls into crackling"""
    t = t_(sec); w = np.clip(t / .28, 0, 1) ** 2 * np.exp(-np.maximum(0, t - .28) / .45); x = noise(sec, 60, 420, seed) * w + .55 * noise(sec, 500, 3200, seed + 1) * w ** 1.6 + .10 * noise(sec, 90, 700, seed + 2) * np.exp(-t / 1.2); r = np.random.default_rng(seed)
    for a in np.sort(r.uniform(.3, sec - .1, 34)): k = t_(.03); put(x, noise(.03, 1200, 7000, int(a * 1e4)) * np.exp(-k / .004), a, r.uniform(.08, .35))
    return x
def hiss(sec=2.0, seed=6):
    """embers going out under water"""
    t = t_(sec); return noise(sec, 1800, 9000, seed) * np.minimum(1, t / .05) * np.exp(-t / .55) * (.8 + .2 * np.sin(2 * np.pi * 11 * t + 3 * np.sin(5 * t)))


D, E, F, A, Bb = 293.66, 329.63, 349.23, 440.0, 466.16
def beats(times, **k): return [(drum(seed=i, **k), a, v) for i, (a, v) in enumerate(times)]
MADE = {                                                                     # name: (seconds, [(sound, start, loudness)])
    # he sets out: two slow drum strokes and a bell
    "messenger_ready": lambda: (2.9, [*beats([(0, .9), (.42, .9)]), (bell(D), .84, .55), (bell(A, 2.0), .86, .25), (drum(pitch=84), .84, 1)]),
    # answers when chosen or ordered: one short drum tap with jingles, two pitches
    "messenger_tap_1": lambda: (.75, [(drum(.6, 92, 1, .7), 0, .9), (rattle(.35, 14, 1, False), .05, .5)]),
    "messenger_tap_2": lambda: (.75, [(drum(.5, 104, 2, .7), 0, .7), (drum(.6, 82, 3, .7), .14, .9), (rattle(.3, 14, 2, False), .18, .45)]),
    # the plea for victory: drums that quicken for the three seconds of the rite
    "plea_victory": lambda: (3.05, [*beats([(a, .45 + .55 * a / 2.9) for a in (0, .52, .96, 1.32, 1.62, 1.87, 2.08, 2.25, 2.40, 2.53, 2.65, 2.76, 2.86)], sec=.5, pitch=118), (rattle(2.9, 11, 3), 0, .5)]),
    # the plea for harvest: a pipe climbs over a calm beat
    "plea_harvest": lambda: (3.05, [(flute([(0, .42, D), (.46, .22, F), (.70, .45, A), (1.2, .24, 2 * D * .8909), (1.46, .5, A), (2.0, .95, 2 * D)]), 0, .55), *[(drum(.6, 98, 5, .4), a, .6) for a in (0, .7, 1.46, 2.0)]]),
    "fire_flare": lambda: (2.2, [(flare(), 0, 1)]),
    # over the flare of the harvest fire: falling bells
    "harvest_bells": lambda: (3.0, [(bell(p, 2.2), .12 * i, .5) for i, p in enumerate((4 * D, 2 * A, 2 * F, 2 * D))]),
    "low_drum": lambda: (1.2, [(drum(1.2, 80, 9, 1), 0, 1)]),
    # the fire dies: hiss, one low stroke, one deep bell
    "fire_out": lambda: (2.8, [(hiss(), 0, 1), (drum(1.0, 78, 7, .4), .10, .8), (bell(D / 2, 2.4), .12, .7)]),
}


def make(name):
    sec, parts = MADE[name](); out = np.zeros(int(sec * SR))
    for x, at, vol in parts: put(out, x, at, vol)
    n = int(.03 * SR); out[-n:] *= np.linspace(1, 0, n); return (out / np.abs(out).max() * .9 * 32767).astype("<i2")
