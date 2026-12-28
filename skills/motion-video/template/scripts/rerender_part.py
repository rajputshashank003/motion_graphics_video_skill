"""Renders only the seconds you changed and puts them into a copy of the film. The sound is copied untouched.

For review rounds: a two second fix takes seconds, not a full render. If the change moves a sound or the film's length,
render the whole film instead. Each part re-encodes the picture, so make the final master with render_film.sh.
usage: python3 scripts/rerender_part.py <CompositionId> <film.mp4> <new.mp4> <from_s> <to_s> [--scale=2]
"""
import pathlib
import subprocess
import sys
import tempfile

from probe import info

ROOT = pathlib.Path(__file__).resolve().parent.parent
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if len(args) != 5:
    sys.exit(__doc__)
comp, film, new = args[0], pathlib.Path(args[1]).resolve(), pathlib.Path(args[2]).resolve()
if film == new:
    sys.exit("give the new film another name: the old one is what you compare with")
scale = next((a.split("=")[1] for a in sys.argv if a.startswith("--scale=")), "1")
w, h, fps, _ = info(film)
count = int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(film)],
                           capture_output=True, text=True, check=True).stdout.strip().strip(","))
a, b = max(0, round(float(args[3]) * fps)), min(count, round(float(args[4]) * fps))  # b is not included
if a >= b:
    sys.exit(f"nothing to render: the film has {count / fps:.2f} s")
with tempfile.TemporaryDirectory() as d:
    part, out = f"{d}/part.mp4", f"{d}/out.mp4"
    subprocess.run(["npx", "remotion", "render", comp, part, f"--frames={a}-{b - 1}", f"--scale={scale}", "--crf=8", "--muted", "--log=error"], cwd=ROOT, check=True)
    if info(part)[:2] != (w, h):
        sys.exit(f"the film is {w}x{h} but the new part is {info(part)[0]}x{info(part)[1]}: set --scale")
    pieces = [f"[0:v]trim=end_frame={a},setpts=PTS-STARTPTS[a]"] if a else []
    pieces.append("[1:v]setpts=PTS-STARTPTS[m]")
    pieces += [f"[0:v]trim=start_frame={b},setpts=PTS-STARTPTS[b]"] if b < count else []
    names = ("[a]" if a else "") + "[m]" + ("[b]" if b < count else "")
    graph = ";".join(pieces) + f";{names}concat=n={len(pieces)}:v=1:a=0,fps={fps:g}[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(film), "-i", part, "-filter_complex", graph, "-map", "[v]", "-map", "0:a?",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    new.write_bytes(pathlib.Path(out).read_bytes())
print(f"wrote {new.name}: {a / fps:.2f}-{b / fps:.2f} s is new ({b - a} frames); run check_film.py on it")
