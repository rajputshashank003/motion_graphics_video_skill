"""Composes an original score on film.json's beat grid and writes public/music.wav.

`music.style` in film.json picks one: upbeat, playful, calm or dramatic. `own` means the user's track: it is never overwritten. Whatever the style, the shape is the film's: a quiet
bed until `groove_from`, a dead stop before each scene in `stop_before`, a thin passage in `quiet` scenes, a fuller one in
`full` scenes, and one long chord at `resolve_at`. `chords` is optional: bars as MIDI notes, the root first, then the chord.
How to choose, change and check the music: references/music.md.
usage: python3 scripts/compose_music.py [style]
"""
import sys

import numpy as np

from film_config import BEAT, DURATION, FILM, ROOT, SCENES, SR, band, write_wav
from instruments import T, bass, bell, clap, drone, hat, kick, low_hit, marimba, pad, piano, pluck, shaker, snap, strings

M = FILM["music"]
N = int(DURATION * SR)
rng = np.random.default_rng(11)
mix = np.zeros((N, 2))
BAR = 4 * BEAT


def add(x, at, pan=0.0, gain=1.0):
    i = int(round(at * SR))
    if i < 0 or i >= N:
        return
    x = x[: N - i] * gain
    mix[i : i + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4)
    mix[i : i + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4)


# ---------- the styles: one function plays one bar. level 0 = bed under the hook, 1 = thin, 2 = normal, 3 = full
def upbeat(bar, t0, root, tones, level):
    ladder = tones + [n + 12 for n in tones]
    if level == 0:
        add(pad(tones, BAR, 0.018), t0)
        add(bass(root, 1.6), t0, gain=0.6)
        return
    add(pad(tones, BAR), t0)
    for b in (0, 0.75, 1.5, 2, 2.5, 3.25):
        if t0 + b * BEAT < end:
            add(bass(root + (12 if b == 2.5 else 0), BEAT), t0 + b * BEAT)
    if level == 1:
        return
    for b in range(4):
        at = t0 + b * BEAT
        if at >= end:
            break
        add(KICK if b % 2 == 0 else CLAP, at)
        for s in range(4):
            add(SHAKE, at + s * BEAT / 4, 0.4, 1.0 if s == 2 else 0.6)
        for e in range(2):
            step = b * 2 + e
            if not (bar % 2 and step in (5, 7)):
                add(marimba(ladder[(0, 2, 1, 3, 2, 4, 3, 1)[step] % len(ladder)] + 12), at + e * BEAT / 2, -0.3 + 0.6 * e)
        if level == 3:
            add(HAT, at + BEAT / 2, -0.4)
            add(marimba(ladder[(b + bar) % len(ladder)] + 24, 0.4), at + 0.75 * BEAT, 0.5, 0.5)


def playful(bar, t0, root, tones, level):
    """tiptoe: short plucks with a swing, snaps on 2 and 4, a cheeky gap at the end of every second bar"""
    ladder = tones + [n + 12 for n in tones]
    swing = 0.62  # where the off-beat falls: 0.5 is straight
    if level == 0:
        add(pluck(root, 0.5), t0, -0.2)
        add(pluck(tones[1], 0.4), t0 + 2 * BEAT, 0.2, 0.7)
        return
    for b, n in ((0, root), (1, tones[1] - 12), (2, root + 7 if root + 7 < 55 else root - 5), (3, tones[1] - 12)):
        add(pluck(n, 0.45, 0.3), t0 + b * BEAT, -0.15, 1.1)
    if level == 1:
        return
    phrase = ((0, None, 2, 3), (4, 3, 2, None), (0, None, 2, 5), (4, 2, None, None))[bar % 4]
    for b, k in enumerate(phrase):
        if k is not None:
            add(pluck(ladder[k % len(ladder)] + 12, 0.4, 0.8), t0 + b * BEAT, 0.25, 0.8)
            add(marimba(ladder[(k + 1) % len(ladder)] + 12, 0.4), t0 + (b + swing) * BEAT, 0.35, 0.8)
        if b % 2:
            add(SNAP, t0 + b * BEAT, 0.1)
        elif not (bar % 2 and b == 2):
            add(KICK, t0 + b * BEAT, 0, 0.55)
        add(SHAKE, t0 + (b + swing) * BEAT, -0.4)
    if level == 3:
        add(pad(tones, BAR, 0.02), t0)
        for b in range(4):
            add(bell(ladder[(b * 2 + bar) % len(ladder)] + 12, 1.0), t0 + (b + swing) * BEAT, -0.5, 0.45)


def calm(bar, t0, root, tones, level):
    """one hand of slow piano over air; no drums. Every fourth bar leaves room"""
    ladder = tones + [n + 12 for n in tones]
    add(pad(tones, BAR + 0.4, 0.010 if level == 0 else 0.014), t0)
    add(piano(root, 3.5, 0.3), t0, -0.15, 0.7)
    add(bass(root - 12 if root > 40 else root, 1.8), t0, 0, 0.5)
    if level == 0:
        add(piano(ladder[2] + 12, 3.0, 0.3), t0 + 2 * BEAT, 0.2, 0.6)
        return
    steps = ((0, 1, 2, 4, 3, 2), (0, 2, 3, 5, 4, 2), (1, 2, 4, 3, 2, 1), (0, 2, 4))[bar % 4]
    for i, k in enumerate(steps[:3] if level == 1 else steps):
        human = rng.uniform(0, 0.012)  # a machine lands exactly on the beat, a hand does not
        add(piano(ladder[k % len(ladder)] + 12, 3.0, 0.45), t0 + (i * 0.5 + 0.5) * BEAT + human, -0.1 + 0.08 * i, rng.uniform(0.6, 0.8))
    if level == 3:
        add(strings(tones, BAR + 0.5, 0.012, 1400), t0)
        add(piano(ladder[4 % len(ladder)] + 24, 3.0, 0.5), t0 + 3 * BEAT, 0.3, 0.45)


def dramatic(bar, t0, root, tones, level):
    """a held low note, strings that lean in, hits that are rare enough to matter"""
    low = root - 12 if root > 40 else root
    add(drone(low, BAR + 0.5, 0.09), t0)
    if level == 0:
        if bar % 2 == 0:
            add(HIT, t0, 0, 0.5)
        return
    add(strings(tones, BAR + 0.5, 0.011 if level == 1 else 0.018, 1100 + 350 * level), t0)
    if level == 1:
        return
    add(HIT, t0)
    if bar % 2:
        add(HIT, t0 + 3.5 * BEAT, 0, 0.5)
    for e in range(8):  # an insistent low pulse
        add(pluck(root, 0.3, 0.2), t0 + e * BEAT / 2, 0.2 if e % 2 else -0.2, 1.0 if e in (0, 3, 6) else 0.55)
    if bar % 4 == 3:
        add(bell(tones[-1] + 12, 3.0), t0 + 2 * BEAT, 0.3, 0.6)
    if level == 3:
        add(strings([n + 12 for n in tones], BAR + 0.5, 0.009, 2600), t0)
        for b in range(4):
            add(KICK, t0 + b * BEAT, 0, 0.7)


# name: (bar player, instrument of the last chord, room size in s, wet share, seconds of rising air into a stop in beats, chords)
STYLES = {
    "upbeat": (upbeat, marimba, 1.2, 0.16, 2, [[48, 60, 64, 67, 71], [45, 57, 60, 64, 67], [41, 57, 60, 65, 69], [43, 55, 59, 62, 67]]),
    "playful": (playful, pluck, 0.7, 0.12, 0, [[48, 60, 64, 67, 69], [50, 57, 62, 65, 69], [43, 59, 62, 65, 67], [48, 60, 64, 67, 72]]),
    "calm": (calm, piano, 2.4, 0.30, 0, [[41, 57, 60, 64, 67], [48, 55, 60, 64, 67], [45, 57, 60, 64, 67], [43, 55, 59, 62, 69]]),
    "dramatic": (dramatic, bell, 3.0, 0.32, 3, [[38, 57, 62, 65, 69], [46, 58, 62, 65, 70], [41, 57, 60, 65, 69], [45, 57, 61, 64, 69]]),
}
name = M.get("style", "upbeat")
if len(sys.argv) > 1 and name != "own":
    name = sys.argv[1]
if name == "own":
    if not (ROOT / "public" / "music.wav").exists():
        sys.exit("music.style is `own`, but there is no public/music.wav: put the user's track there")
    print("music.style is `own`: left public/music.wav as it is")
    sys.exit()
if name not in STYLES:
    sys.exit(f"no style called {name}: use one of {', '.join(STYLES)}, or own")
play, last_note, room_s, wet_share, rise, default_chords = STYLES[name]
chords = M.get("chords") or default_chords

KICK, CLAP, SHAKE = kick(), clap(rng), shaker(rng)
kit = np.random.default_rng(12)
HAT, SNAP, HIT = hat(kit), snap(kit), low_hit(kit)

groove = SCENES[M["groove_from"]][0]
end = SCENES[M["resolve_at"]][0]
stops = [(SCENES[s][0] - M["stop_beats"] * BEAT, SCENES[s][0]) for s in M["stop_before"]]
quiet = [SCENES[s] for s in M.get("quiet", [])]
full = [SCENES[s] for s in M.get("full", [])]
inside = lambda t, spans: any(a - 1e-6 <= t < b - 1e-6 for a, b in spans)

for bar in range(int(np.ceil(end / BAR))):
    t0 = bar * BAR
    root, *tones = chords[bar % len(chords)]
    play(bar, t0, root, tones, 0 if t0 < groove else 1 if inside(t0, quiet) else 3 if inside(t0, full) else 2)

for a, _ in stops:  # a breath of rising air into each stop
    d = min(rise * BEAT, a)
    if d > 0.1:
        t = T(d)
        add(band(rng.standard_normal(len(t)), 1500, 7000) * (t / d) ** 2.5 * 0.05, a - d)

gate = np.ones(N)
for a, b in stops:
    i, j, k = int(a * SR), int(b * SR), int(0.03 * SR)
    gate[i:j] = 0
    gate[i : i + k] = np.linspace(1, 0, k)
mix[int(end * SR) :] = 0
room = band(rng.standard_normal(int(room_s * SR)), 200, 5000) * np.exp(-T(room_s) * 6 / room_s)
room /= np.sqrt((room**2).sum())


def in_room(x):
    """the same sound with the room around it, a little different left and right"""
    size = 2 ** int(np.ceil(np.log2(len(x) + len(room))))
    wet = [np.fft.irfft(np.fft.rfft(x[:, c], size) * np.fft.rfft(np.roll(room, c * 311), size), size)[: len(x)] for c in (0, 1)]
    return x + wet_share * np.stack(wet, 1)


mix = in_room(mix) * gate[:, None]

root, *tones = chords[0]
tail = DURATION - end
before = mix
mix = np.zeros((N, 2))
add(pad([root, *tones, tones[0] + 12], tail, 0.06), end)
add(bass(root - 12 if root > 40 else root, min(2.5, tail)), end)
for k, n in enumerate(tones):
    add(last_note(n + 12, 1.6), end + k * BEAT / 4, -0.3 + 0.2 * k)
mix = before + (mix if name == "upbeat" else in_room(mix))

mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.3)
mix *= 0.8 / np.abs(mix).max()
if name != "upbeat":  # held notes sound louder than plucks at the same peak: bring every style to the same level under a voice
    mix *= min(1, 0.07 / np.sqrt((band(mix[: int(end * SR)].mean(1), 300, 4000) ** 2).mean()))
fade = int(min(1.0, tail / 2) * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
write_wav(ROOT / "public" / "music.wav", mix)
print(f"wrote public/music.wav: {name}, {DURATION:.2f} s at {FILM['bpm']} bpm, stops at {[round(a, 2) for a, _ in stops]}")
