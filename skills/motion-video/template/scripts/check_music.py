"""Finds what is wrong with a score, for someone who can't hear it. Exits 1 if there is a problem.

Measures the stops, tempo, clipping, balance, mono, contrast, repetition, the ending, and whether the voice stays on top.
It can't tell whether the music is beautiful: ask the user to listen as well.
usage: python3 scripts/check_music.py [public/music.wav]
"""
import json
import subprocess
import sys

import numpy as np

from analyze_track import analyze, db, spectrum
from film_config import BEAT, DURATION, FILM, ROOT, SCENES, SR, band, decode

path = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "public" / "music.wav")
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
both = np.frombuffer(raw, np.float32).astype(float).reshape(-1, 2)
x = both.mean(1)
M = FILM["music"]
r = analyze(x)
bad, note = [], []
rms = lambda v: float(db((v**2).mean())) if len(v) else -120.0
cut = lambda v, a, b: v[max(0, int(a * SR)) : int(b * SR)]

if abs(len(x) / SR - DURATION) > 0.1:
    bad.append(f"the music is {len(x) / SR:.2f} s but the film is {DURATION:.2f} s: compose or cut it again")
bpm = r["bpm (may be half or double)"]
ratio = bpm / FILM["bpm"]
if min(abs(ratio / k - 1) for k in (0.5, 2 / 3, 1, 4 / 3, 1.5, 2)) > 0.02:
    bad.append(f"it measures {bpm} bpm but film.json says {FILM['bpm']}: cuts will miss the beat")
flat = (np.abs(both) > 0.999).sum()
if flat > 20:
    bad.append(f"{flat} samples are clipped: lower the level")
for s in M["stop_before"]:
    b = SCENES[s][0]
    a = b - M["stop_beats"] * BEAT
    hole, around = rms(cut(x, a + 0.05, b - 0.02)), rms(cut(x, a - 2 * BEAT, a))
    if hole > around - 25:
        bad.append(f"no real stop before `{s}` ({a:.2f}-{b:.2f} s should be silent)")
stereo = db((both**2).mean()) - db((x**2).mean())
if stereo > 3:
    bad.append(f"{stereo:.1f} dB disappears on a phone speaker (mono): something is out of phase")

tone = r["tone_percent"]
if tone["body 160-500"] > 65:
    bad.append(f"muddy: {tone['body 160-500']}% of the sound is at 160-500 Hz. Thin the pad or move a part up an octave")
if tone["voice range 500-4000"] + tone["air over 4000"] < 1.5:
    note.append("hardly anything above 500 Hz: a phone speaker will play very little of it")
start, end = SCENES[M["groove_from"]][0], SCENES[M["resolve_at"]][0]
levels = np.array([rms(cut(x, a, a + 4 * BEAT)) for a in np.arange(0, end - 4 * BEAT + 0.01, 4 * BEAT)])
if len(levels) > 3 and np.ptp(levels) < 3:
    bad.append(f"flat: every bar is within {np.ptp(levels):.1f} dB. Use `quiet` and `full`, or a thinner opening")
if rms(x[-int(0.05 * SR) :]) > -50:
    bad.append("it is cut off at the end instead of fading out")

# repetition: bars that sound the same as the bar before, compared as small spectrograms
spec, f = spectrum(x)
rows = np.stack([np.log10(spec[:, (f >= a) & (f < b)].sum(1) + 1e-6) for a, b in zip(np.geomspace(60, 9000, 25)[:-1], np.geomspace(60, 9000, 25)[1:])], 1)
per = 4 * BEAT * SR / 512
at = np.arange(int(np.ceil(start / (4 * BEAT))), int(end / (4 * BEAT)))
pics = [rows[int(b * per) : int(b * per) + int(per) - 4] for b in at]
run = worst = 1
for p, q in zip(pics, pics[1:]):
    n = min(len(p), len(q))
    same = n > 10 and np.abs(p[:n] - q[:n]).mean() < 0.12
    run = run + 1 if same else 1
    worst = max(worst, run)
if worst > 4:
    bad.append(f"{worst} bars in a row are the same: change the chord, the phrase or the instruments every 2 to 4 bars")

# the voice, at the levels Sound.tsx plays them: music at 0.34 under speech
voice = json.loads((ROOT / "src" / "voice.json").read_text())
if voice.get("file"):
    v, mid = decode(ROOT / "public" / voice["file"]), lambda y: band(y, 300, 4000)
    v, m = mid(v), mid(x) * 0.34
    for a, b in voice["spans"]:
        over = rms(cut(v, a, b)) - rms(cut(m, a, b))
        if over < 8:
            bad.append(f"the voice at {a:.1f}-{b:.1f} s is only {over:.0f} dB over the music: put that scene in `quiet` or lower the music in Sound.tsx")

print(f"{path.split('/')[-1]}: {len(x) / SR:.2f} s, {bpm} bpm, {r['key']}, loudness steps {np.ptp(levels) if len(levels) else 0:.1f} dB, tone {tone}")
for n in note:
    print("note:", n)
for b in bad:
    print("PROBLEM:", b)
print(f"{len(bad)} problem(s)" if bad else "no problems found")
sys.exit(bool(bad))
