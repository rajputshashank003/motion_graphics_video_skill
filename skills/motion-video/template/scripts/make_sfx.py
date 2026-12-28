"""Synthesises the film's sound effects to public/sfx/*.wav. No samples, so nothing to license.

Every sound starts on its transient, so placing a file at time t makes it heard at time t.
usage: python3 scripts/make_sfx.py
"""
import numpy as np

from film_config import ROOT, SR, band, write_wav

rng = np.random.default_rng(7)
OUT = ROOT / "public" / "sfx"


def T(d):
    return np.arange(int(d * SR)) / SR


def sweep(f0, f1, d):
    return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, int(d * SR))) / SR)


def noise(d, low=None, high=None):
    return band(rng.standard_normal(int(d * SR)), low, high)


def save(name, x, peak=0.89):
    x = x / (np.abs(x).max() + 1e-9) * peak
    k = min(len(x) // 4, int(0.004 * SR))
    x[-k:] *= np.linspace(1, 0, k)
    write_wav(OUT / f"{name}.wav", np.stack([x, x], 1))


def bells(notes, gap, decay, d, partial=2.76):
    x = np.zeros(int(d * SR))
    for k, f in enumerate(notes):
        i = int(k * gap * SR)
        t = T(d)[: len(x) - i]
        x[i:] += (np.sin(2 * np.pi * f * t) + 0.28 * np.sin(2 * np.pi * f * partial * t)) * np.exp(-t * decay) * 0.85**k
    return x


# keys: a click, a short body and a softer bottom-out; five variants so repeats never sound machine-made
for n in range(5):
    v = 1 + (n - 2) * 0.05
    t = T(0.09)
    x = noise(0.09, 1800 * v, 7000) * np.exp(-t * 420) + 0.5 * sweep(420 * v, 210 * v, 0.09) * np.exp(-t * 120)
    i = int(0.012 * SR)
    x[i:] += 0.35 * (noise(0.09, 700, 2600) * np.exp(-t * 260))[: len(x) - i]
    save(f"key_{n + 1}", x)
t = T(0.13)
save("space", noise(0.13, 500, 3200) * np.exp(-t * 200) + 0.8 * sweep(240, 120, 0.13) * np.exp(-t * 60))
save("enter", noise(0.16, 400, 3600) * np.exp(-T(0.16) * 160) + sweep(200, 85, 0.16) * np.exp(-T(0.16) * 42))

t = T(0.06)
save("click", noise(0.06, 2500, 9000) * np.exp(-t * 700) + 0.5 * sweep(1500, 700, 0.06) * np.exp(-t * 180))
save("tap", sweep(1900, 900, 0.09) * np.exp(-T(0.09) * 80))
save("pop", (sweep(380, 980, 0.16) + 0.3 * sweep(760, 1960, 0.16)) * np.minimum(1, T(0.16) / 0.002) * np.exp(-T(0.16) * 28))
t = T(0.3)
save("send", (sweep(520, 1500, 0.3) + 0.5 * noise(0.3, 1500, 6000)) * np.exp(-t * 15))
t = T(1.2)
save("hit", sweep(110, 38, 1.2) * np.exp(-t * 3) + 0.5 * noise(1.2, None, 2200) * np.exp(-t * 90))
save("sparkle", bells([1568, 2093, 2637, 3136, 4186], 0.045, 7, 1.0))
save("chime", bells([1318.5, 1975.5], 0.09, 3.4, 1.6, 3.0))
save("notify", bells([987.8, 1318.5, 1760], 0.07, 9, 0.8, 2.0))
t = T(0.7)
save("swoosh", noise(0.7, 500, 3500) * np.sin(np.pi * t / 0.7) ** 2)  # soft air; many people dislike it on cuts
t = T(2.0)
save("riser", noise(2.0, 1200, 7000) * (t / 2) ** 2.4 + 0.3 * sweep(200, 1200, 2.0) * (t / 2) ** 3)
print("wrote", len(list(OUT.glob("*.wav"))), "effects to", OUT.relative_to(ROOT))
