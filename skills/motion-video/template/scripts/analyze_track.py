"""Describes a music track in numbers and small pictures, because an agent can't listen: tempo, key, energy, rhythm, tone, drops, silences.

Use it on a track you may use, to place words and cuts, and on an example, to learn its qualities. Reading the result, and
turning it into new music without copying: references/music.md.
usage: python3 scripts/analyze_track.py music.wav [--json]     (any audio or video file)
"""
import json
import sys

import numpy as np

from film_config import SR, decode

HOP = 512
STEP = HOP / SR
NAMES = "C C# D D# E F F# G G# A A# B".split()
# how much each note belongs to a major and a minor key (Krumhansl and Kessler's listening tests)
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
db = lambda v: 10 * np.log10(np.asarray(v) + 1e-12)


def spectrum(x, size=2048, hop=HOP):
    n = max(1, (len(x) - size) // hop + 1)
    x = np.pad(x, (0, max(0, size - len(x))))
    frames = np.lib.stride_tricks.sliding_window_view(x, size)[::hop][:n]
    return np.abs(np.fft.rfft(frames * np.hanning(size), axis=1)) ** 2, np.fft.rfftfreq(size, 1 / SR)


def onsets(spec, f, lo, hi):
    """how strongly something starts in each frame, inside one band"""
    e = np.log1p(spec[:, (f >= lo) & (f < hi)] * 3000 / (spec.max() + 1e-12))
    return np.r_[0, np.maximum(0, np.diff(e, axis=0)).mean(1)]


def tempo(strength):
    """beat length and the time of the first beat: a comb of beats is laid over the onsets, the best fit wins"""
    s = np.maximum(0, strength - np.median(strength))
    t = np.arange(len(s)) * STEP

    def fit(beat):
        phase = np.exp(-2j * np.pi * t / beat)
        return abs((s * phase).sum()) + 0.5 * abs((s * phase**2).sum())

    prefer = lambda beat: np.exp(-0.5 * (np.log2(0.5 / beat) / 0.7) ** 2)  # people tap near 120
    rough = np.geomspace(0.3, 1.1, 1200)
    beat = rough[np.argmax([fit(b) * prefer(b) for b in rough])]
    fine = np.linspace(beat * 0.996, beat * 1.004, 161)
    beat = float(fine[np.argmax([fit(b) for b in fine])])
    first = float((-np.angle((s * np.exp(-2j * np.pi * t / beat)).sum()) / (2 * np.pi) * beat) % beat)
    return beat, first


def key(x):
    spec, f = spectrum(x, 8192, 4096)
    ok = (f > 60) & (f < 2000)
    note = np.round(12 * np.log2(f[ok] / 440) + 69).astype(int) % 12
    loud = np.sqrt(spec[:, ok])
    chroma = np.array([loud[:, note == n].sum() for n in range(12)])
    fits = [(np.corrcoef(np.roll(shape, n), chroma)[0, 1], f"{NAMES[n]} {word}") for n in range(12) for shape, word in ((MAJOR, "major"), (MINOR, "minor"))]
    return sorted(fits, reverse=True)


def analyze(x):
    spec, f = spectrum(x)
    power = lambda lo, hi: spec[:, (f >= lo) & (f < hi)].sum(1)
    beat, first = tempo(onsets(spec, f, 30, 12000))
    full, low = db(power(20, 16000)), db(power(20, 160))
    k = max(1, int(0.1 / STEP))
    tenth = lambda v: v[: len(v) // k * k].reshape(-1, k).mean(1)
    b10, f10 = tenth(low), tenth(full)

    drops = []
    for i in range(3, len(b10)):
        if b10[i] > np.percentile(b10, 85) - 8 and b10[i - 3 : i].max() < b10[i] - 15 and (not drops or i * k * STEP - drops[-1] > 1):
            drops.append(round(i * k * STEP, 2))
    quiet, start = [], None
    for i, q in enumerate([*(f10 < np.median(f10) - 15), False]):
        if q and start is None:
            start = i
        if not q and start is not None:
            if (i - start) * k * STEP >= 0.3:
                quiet.append([round(start * k * STEP, 1), round(i * k * STEP, 1)])
            start = None

    # one bar of rhythm: every bar's onsets folded onto sixteen steps, for three ranges of pitch
    rhythm, busy = {}, {}
    t = np.arange(len(spec)) * STEP + 1024 / SR  # the middle of each window
    step16 = np.round((np.arange(len(spec)) * STEP - first) / (beat / 4)).astype(int) % 16
    bass_starts = onsets(spec, f, 30, 160)
    downbeat = int(np.argmax([bass_starts[(step16 - 4 * b) % 16 == 0].mean() for b in range(4)]))  # a guess: bass likes beat one
    step16 = (step16 - 4 * downbeat) % 16
    for name, lo, hi in (("low", 30, 160), ("mid", 160, 2000), ("high", 5000, 14000)):
        s = onsets(spec, f, lo, hi)
        fold = np.array([s[step16 == i].mean() if (step16 == i).any() else 0 for i in range(16)])
        fold = (fold - fold.min()) / (np.ptp(fold) + 1e-9)
        rhythm[name] = "".join("X" if v > 0.6 else "x" if v > 0.25 else "." for v in fold)
        peaks = (s[1:-1] > s[:-2]) & (s[1:-1] >= s[2:]) & (s[1:-1] > s.mean() + s.std())
        busy[name] = round(float(peaks.sum() / (len(s) * STEP / beat)), 2)

    bars = max(1, int(np.ceil(len(x) / SR / (4 * beat))))
    index = np.minimum(bars - 1, (t / (4 * beat)).astype(int))
    linear = spec[:, (f >= 20) & (f < 16000)].sum(1)
    energy = [round(float(db(linear[index == b].mean())) if (index == b).any() else -120, 1) for b in range(bars)]
    top = max(energy)
    total = power(20, 16000).sum() + 1e-12
    share = {n: round(100 * float(power(lo, hi).sum() / total)) for n, lo, hi in (("bass under 160 Hz", 20, 160), ("body 160-500", 160, 500), ("voice range 500-4000", 500, 4000), ("air over 4000", 4000, 16000))}
    keys = key(x)
    return {
        "seconds": round(len(x) / SR, 2),
        "bpm (may be half or double)": round(60 / beat, 1),
        "beat_s": round(beat, 4),
        "first_beat_s": round((first + 1024 / SR) % beat, 3),  # a sound is noticed when it reaches the middle of a window
        "key": keys[0][1],
        "key_if_wrong": keys[1][1],
        "drops_s": drops,
        "quiet_s": quiet,
        "energy_each_bar_db_below_loudest": [round(max(-60, e - top), 1) for e in energy],
        "one_bar_in_16_steps": rhythm,
        "new_sounds_per_beat": busy,
        "tone_percent": share,
    }


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    r = analyze(decode(args[0]))
    if "--json" in sys.argv:
        print(json.dumps(r, indent=1))
        sys.exit()
    for name, v in r.items():
        if name == "energy_each_bar_db_below_loudest":
            print("energy, one mark a bar:", "".join("▁▂▃▄▅▆▇█"[int(np.clip((e + 24) / 24 * 7.99, 0, 7))] for e in v), "(each step is 3 dB)")
        elif name == "one_bar_in_16_steps":
            for band_name, line in v.items():
                print(f"rhythm {band_name:>4}: |{'|'.join(line[i : i + 4] for i in range(0, 16, 4))}|")
        else:
            print(f"{name}: {v}")
