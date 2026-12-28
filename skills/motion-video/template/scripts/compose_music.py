"""Composes an original score on film.json's beat grid and writes public/music.wav.

Plucked bass, marimba, claps, shaker and a pad. It builds a quiet bed until `groove_from`, stops dead before each reveal in
`stop_before`, thins out in `quiet` scenes and resolves to one long chord at `resolve_at`.
For another mood change the bpm, the chords (MIDI notes: the root, then the chord) and the instruments below.
usage: python3 scripts/compose_music.py
"""
import numpy as np

from film_config import BEAT, DURATION, FILM, ROOT, SCENES, SR, band, write_wav

M = FILM["music"]
N = int(DURATION * SR)
rng = np.random.default_rng(11)
mix = np.zeros((N, 2))


def T(d):
    return np.arange(int(d * SR)) / SR


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def add(x, at, pan=0.0, gain=1.0):
    i = int(round(at * SR))
    if i < 0 or i >= N:
        return
    x = x[: N - i] * gain
    mix[i : i + len(x), 0] += x * np.cos((pan + 1) * np.pi / 4)
    mix[i : i + len(x), 1] += x * np.sin((pan + 1) * np.pi / 4)


def bass(n, d):
    t = T(d)
    ph = np.cumsum(hz(n) * (1 + 0.06 * np.exp(-t * 30))) / SR
    return (0.65 * np.sin(2 * np.pi * ph) + 0.35 * band(2 * (ph % 1) - 1, None, 900)) * np.exp(-t * 6) * (1 - np.exp(-t * 400)) * 0.5


def marimba(n, d=0.6):
    t, f = T(d), hz(n)
    return (np.sin(2 * np.pi * f * t) + 0.32 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30)) * np.exp(-t * 8) * (1 - np.exp(-t * 900)) * 0.2


def pad(notes, d, level=0.03):
    t = T(d)
    x = sum(np.sin(2 * np.pi * hz(n) * (1 + e) * t) for n in notes for e in (-0.003, 0.003))
    return x * np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.4) * level


KICK = np.sin(2 * np.pi * np.cumsum(46 + 95 * np.exp(-T(0.3) * 28)) / SR) * np.exp(-T(0.3) * 10) * 0.8
CLAP = band(rng.standard_normal(int(0.2 * SR)), 900, 4200) * np.exp(-T(0.2) * 26) * 0.4
SHAKE = band(rng.standard_normal(int(0.06 * SR)), 5000) * np.sin(np.pi * T(0.06) / 0.06) ** 2 * 0.05

groove = SCENES[M["groove_from"]][0]
end = SCENES[M["resolve_at"]][0]
stops = [(SCENES[s][0] - M["stop_beats"] * BEAT, SCENES[s][0]) for s in M["stop_before"]]
quiet = [SCENES[s] for s in M["quiet"]]
inside = lambda t, spans: any(a - 1e-6 <= t < b - 1e-6 for a, b in spans)

chords = M["chords"]
for bar in range(int(np.ceil(end / (4 * BEAT)))):
    t0 = bar * 4 * BEAT
    root, *tones = chords[bar % len(chords)]
    ladder = tones + [n + 12 for n in tones]
    if t0 < groove:  # the bed under the hook: air and one low note a bar
        add(pad(tones, 4 * BEAT, 0.018), t0)
        add(bass(root, 1.6), t0, gain=0.6)
        continue
    thin = inside(t0, quiet)
    add(pad(tones, 4 * BEAT), t0)
    for b in (0, 0.75, 1.5, 2, 2.5, 3.25):
        if t0 + b * BEAT < end:
            add(bass(root + (12 if b == 2.5 else 0), BEAT), t0 + b * BEAT)
    if thin:
        continue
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

for a, _ in stops:  # a breath of rising air into each stop
    d = min(2 * BEAT, a)
    if d > 0.1:
        t = T(d)
        add(band(rng.standard_normal(len(t)), 1500, 7000) * (t / d) ** 2.5 * 0.05, a - d)

gate = np.ones(N)
for a, b in stops:
    i, j, k = int(a * SR), int(b * SR), int(0.03 * SR)
    gate[i:j] = 0
    gate[i : i + k] = np.linspace(1, 0, k)
mix[int(end * SR) :] = 0
room = band(rng.standard_normal(int(1.2 * SR)), 200, 5000) * np.exp(-T(1.2) * 5)
room /= np.sqrt((room**2).sum())
size = 2 ** int(np.ceil(np.log2(N + len(room))))
wet = np.stack([np.fft.irfft(np.fft.rfft(mix[:, c], size) * np.fft.rfft(np.roll(room, c * 311), size), size)[:N] for c in (0, 1)], 1)
mix = (mix + 0.16 * wet) * gate[:, None]

root, *tones = chords[0]
tail = DURATION - end
add(pad([root, *tones, tones[0] + 12], tail, 0.06), end)
add(bass(root - 12, min(2.5, tail)), end)
for k, n in enumerate(tones):
    add(marimba(n + 12, 1.6), end + k * BEAT / 4, -0.3 + 0.2 * k)

mix = np.tanh(mix / (np.abs(mix).max() + 1e-9) * 1.3)
mix *= 0.8 / np.abs(mix).max()
fade = int(min(1.0, tail / 2) * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
write_wav(ROOT / "public" / "music.wav", mix)
print(f"wrote public/music.wav: {DURATION:.2f} s at {FILM['bpm']} bpm, stops at {[round(a, 2) for a, _ in stops]}")
