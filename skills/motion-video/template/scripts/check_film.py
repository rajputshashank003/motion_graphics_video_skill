"""Checks a rendered film: size, colours, black gaps, glitched frames, loudness and peak. Also writes contact sheets to look at.

usage: python3 scripts/check_film.py out/film.mp4 [--plain=12.5-13.2] [--silent]        (exits 1 if something is wrong)
--plain allows an empty picture you meant, such as a plain colour card (repeat it for more), and --silent a film without sound.
Numbers are not enough: open the contact sheets too, and run cam_track.py and sync_check.py on the moments that move or type.
"""
import pathlib
import re
import subprocess
import sys

import numpy as np

from probe import gray, info, matrix

args = [v for v in sys.argv[1:] if not v.startswith("--")]
if len(args) != 1:
    sys.exit(__doc__)
film = pathlib.Path(args[0])
plain = [tuple(map(float, v.split("=")[1].split("-"))) for v in sys.argv if v.startswith("--plain=")]
w, h, fps, dur = info(film)
bad = []
print(f"{film.name}: {w}x{h}, {fps:g} fps, {dur:.2f} s")
if matrix(film) != "bt709":  # players then guess, and a red of e5342b is shown as f34428
    bad.append(f"the film's colours are stored as \"{matrix(film)}\", wanted bt709: brand colours will look wrong. Set Config.setColorSpace('bt709') in remotion.config.ts and render again")

f = gray(film, 96, 96)
mean = f.mean(axis=(1, 2))


def spans(mask, shortest):
    out, start = [], None
    for i, v in enumerate([*mask, False]):
        if v and start is None:
            start = i
        if not v and start is not None:
            if i - start >= shortest:
                out.append((start / fps, i / fps))
            start = None
    return out


# a gap is a flat frame, not a dark one: a dark scene still has light text or glow somewhere
empty = spans(f.max(axis=(1, 2)).astype(int) - f.min(axis=(1, 2)) < 6, 0.1 * fps)
for a, b in empty:
    if any(p - 0.05 <= a and b <= q + 0.05 for p, q in plain):
        print(f"plain picture {a:.2f}-{b:.2f} s, as you said")
    else:
        bad.append(f"empty picture {a:.2f}-{b:.2f} s")

# single frames where the picture, or one quarter of it, drops out and comes back: Chrome lost a layer
parts = np.stack([mean, *(q.mean(axis=(1, 2)) for q in np.array_split(f, 4, axis=1))], 1)
low = np.minimum(parts[:-2], parts[2:])
glitch = np.flatnonzero(((parts[1:-1] < 0.6 * low) & (low > 8)).any(axis=1)) + 1
for i in glitch:
    bad.append(f"glitched frame {i} at {i / fps:.3f} s (fix: scripts/patch_frames.py)")

log = subprocess.run(["ffmpeg", "-nostats", "-i", str(film), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
tail = log[log.rfind("Summary:") :] if "Summary:" in log else ""
loud, peak = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", tail), re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tail)
if loud and peak:
    i, p = float(loud[1]), float(peak[1])
    print(f"loudness {i} LUFS, true peak {p} dBFS")
    if not -15.5 <= i <= -12.5:
        bad.append(f"loudness {i} LUFS, wanted about -14")
    if p > -0.9:
        bad.append(f"true peak {p} dBFS, wanted -1 or lower")
elif "--silent" not in sys.argv:
    bad.append("no sound (use --silent if that is meant)")

sheets = film.parent / f"{film.stem}-sheets"
sheets.mkdir(exist_ok=True)
for old in sheets.glob("sheet_*.png"):
    old.unlink()
rate = 2 if dur <= 90 else 1
tile = "4x6" if w > h else "8x3"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(film), "-vf", f"fps={rate},scale={480 if w > h else 240}:-2,tile={tile}", str(sheets / "sheet_%02d.png")], check=True)
print(f"contact sheets ({rate} frames a second, left to right): {sheets}")

print("\n".join(f"PROBLEM: {b}" for b in bad) or "no problems found")
sys.exit(bool(bad))
