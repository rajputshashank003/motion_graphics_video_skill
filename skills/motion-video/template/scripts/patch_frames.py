"""Re-renders the glitched frames of a film as stills and splices them in. The sound is copied untouched.

Chrome sometimes drops part of a frame in long 4K renders (large blurs make it likelier); a still of the same frame is clean.
usage: python3 scripts/patch_frames.py <CompositionId> <film.mp4> <frame> [frame ...] [--scale=2]
"""
import pathlib
import subprocess
import sys
import tempfile

from probe import info, matrix

ROOT = pathlib.Path(__file__).resolve().parent.parent
flags = [a for a in sys.argv[1:] if a.startswith("--")]
comp, film, *frames = [a for a in sys.argv[1:] if not a.startswith("--")]
if not frames:
    sys.exit(__doc__)
film = pathlib.Path(film).resolve()
w, h, *_ = info(film)
colours = "bt709" if matrix(film) == "bt709" else "bt601"  # the still gets the film's own, or it flashes in another tint
scale = next((a.split("=")[1] for a in flags if a.startswith("--scale=")), "1")
with tempfile.TemporaryDirectory() as d:
    inputs, chain, last = [], [], "[0:v]"
    for i, n in enumerate(int(x) for x in frames):
        png = f"{d}/{n}.png"
        subprocess.run(["npx", "remotion", "still", comp, png, f"--frame={n}", f"--scale={scale}", "--log=error"], cwd=ROOT, check=True)
        inputs += ["-i", png]
        chain.append(f"[{i + 1}:v]scale={w}:{h}:flags=lanczos:out_color_matrix={colours}:out_range=tv,format=yuv420p[p{i}];{last}[p{i}]overlay=enable=eq(n\\,{n})[v{i}]")
        last = f"[v{i}]"
    out = f"{d}/patched.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(film), *inputs, "-filter_complex", ";".join(chain), "-map", last, "-map", "0:a?",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    film.write_bytes(pathlib.Path(out).read_bytes())
print(f"patched {len(frames)} frame(s); run check_film.py again")
