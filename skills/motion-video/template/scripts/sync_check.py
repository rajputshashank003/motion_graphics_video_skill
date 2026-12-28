"""Do the key sounds land with the letters? Compares sharp sound onsets with changes in one part of the picture.

usage: python3 scripts/sync_check.py film.mp4 <start_s> <end_s> <x> <y> <w> <h> [--need=95]     (the text's box, in film px)
Each sound is paired with one letter, so a missing or doubled sound counts against it. Exits 1 if fewer than 95% are within 25 ms.
Measure the box on a still of your own film. Choose a stretch where only the typing happens: loud music adds false sounds, and a
blinking caret adds false letters.
"""
import subprocess
import sys

import numpy as np

from probe import gray, info

args = [v for v in sys.argv[1:] if not v.startswith("--")]
if len(args) != 7:
    sys.exit(__doc__)
need = next((float(v.split("=")[1]) for v in sys.argv if v.startswith("--need=")), 95) / 100
path, a, b = args[0], float(args[1]), float(args[2])
x, y, w, h = map(int, args[3:7])
fps = info(path)[2]
SR = 48000
seek = ["-ss", str(a)] if a > 0 else []  # with "-ss 0" ffmpeg drops the first 21 ms of AAC sound, and everything looks early
raw = subprocess.run(["ffmpeg", "-v", "error", *seek, "-t", str(b - a), "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=3500,highpass=f=3500", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
s = np.frombuffer(raw, np.float32)
hop = 240
env = np.sqrt((s[: len(s) // hop * hop].reshape(-1, hop) ** 2).mean(1))
rise = np.maximum(0, np.diff(env, prepend=env[0]))
top = [i for i in range(1, len(rise) - 1) if rise[i] > 1e-4 and rise[i] >= rise[i - 1] and rise[i] >= rise[i + 1]]
floor = 0.15 * np.percentile(np.sort(rise[top])[-40:], 75) if top else 0  # low enough for the softer space bar
# loudest first, so the faint start or tail of a key is not taken for the key
hits = []
for i in sorted(top, key=lambda k: -rise[k]):
    if rise[i] > floor and all(abs(i - k) * hop / SR > 0.03 for k in hits):
        hits.append(i)
sounds = [a + i * hop / SR for i in sorted(hits)]

small = (max(8, w // 4), max(8, h // 4))
f = gray(path, *small, a, b - a, f"{w}:{h}:{x}:{y}").astype(int)
changed = (np.abs(np.diff(f, axis=0)) > 40).sum((1, 2)) >= 4
letters = []
for i in np.flatnonzero(changed):
    t = a + (i + 1) / fps
    if not letters or t - letters[-1] > 1.5 / fps:
        letters.append(t)
print(f"{len(sounds)} key sounds, {len(letters)} picture changes")
if not sounds or not letters:
    sys.exit("nothing to compare: check the times and the box")


def pair(xs, ys, reach=0.15, skip=1.0):
    """match sounds and letters one to one and in order, with the least total error; what is too far apart stays alone"""
    cost = np.zeros((len(xs) + 1, len(ys) + 1))
    cost[:, 0], cost[0, :] = np.arange(len(xs) + 1) * skip, np.arange(len(ys) + 1) * skip
    step = np.zeros(cost.shape, int)
    step[:, 0], step[0, :] = 1, 2
    for i in range(1, len(xs) + 1):
        for j in range(1, len(ys) + 1):
            d = abs(xs[i - 1] - ys[j - 1])
            totals = (cost[i - 1, j - 1] + (d / reach if d <= reach else np.inf), cost[i - 1, j] + skip, cost[i, j - 1] + skip)
            step[i, j] = int(np.argmin(totals))
            cost[i, j] = totals[step[i, j]]
    pairs, i, j = [], len(xs), len(ys)
    while i or j:
        k = step[i, j]
        if k == 0:
            pairs.append((xs[i - 1], ys[j - 1]))
        i, j = i - (k != 2), j - (k != 1)
    return pairs[::-1]


pairs = pair(sounds, letters)
err = np.array([1000 * (s - l) for s, l in pairs]) if pairs else np.array([np.inf])
good = int((np.abs(err) <= 25).sum()) / max(len(sounds), len(letters))
print(f"{len(pairs)} pairs, {len(sounds) - len(pairs)} sounds without a letter, {len(letters) - len(pairs)} letters without a sound")
print(f"sound minus picture: median {np.median(err):.0f} ms, worst {err[np.argmax(np.abs(err))]:.0f} ms; in time {good:.0%}")
if good < need:
    sys.exit(f"PROBLEM: {good:.0%} of the keys are within 25 ms of their letter, wanted {need:.0%}")
if pairs[0] != (sounds[0], letters[0]):  # in even typing, everything one key late looks in time again
    sys.exit("PROBLEM: the first letter and the first sound don't belong together: all may be one key late. Start just before the typing")
print("no problems found")
