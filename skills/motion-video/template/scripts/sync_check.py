"""Do the key sounds land with the letters? Compares sharp sound onsets with changes in one part of the picture.

usage: python3 scripts/sync_check.py film.mp4 <start_s> <end_s> <x> <y> <w> <h>     (the text's box, in film px)
Choose a stretch where only the typing happens. Aim for 95% within 25 ms. Loud music in the same stretch adds false onsets.
"""
import subprocess
import sys

import numpy as np

from probe import gray, info

path, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
x, y, w, h = map(int, sys.argv[4:8])
fps = info(path)[2]
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=3500,highpass=f=3500", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
s = np.frombuffer(raw, np.float32)
hop = 240
env = np.sqrt((s[: len(s) // hop * hop].reshape(-1, hop) ** 2).mean(1))
rise = np.maximum(0, np.diff(env, prepend=env[0]))
floor = rise.mean() + 1.5 * rise.std()
sounds = []
for i in range(1, len(rise) - 1):
    if rise[i] > floor and rise[i] >= rise[i - 1] and rise[i] >= rise[i + 1] and (not sounds or a + i * hop / SR - sounds[-1] > 0.03):
        sounds.append(a + i * hop / SR)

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
err = np.array([1000 * (o - min(letters, key=lambda t: abs(t - o))) for o in sounds])
print(f"sound minus picture: median {np.median(err):.0f} ms, within 25 ms {np.mean(np.abs(err) <= 25):.0%}, worst {err[np.argmax(np.abs(err))]:.0f} ms")
