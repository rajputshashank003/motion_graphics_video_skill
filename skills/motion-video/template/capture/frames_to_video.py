"""Turns recorded frames (out/motion/<clip>/) into public/motion/<clip>.mp4 and <clip>.json (pointer, keys, clicks, marks).

Each frame of an exact 120 fps clock shows the newest screenshot taken at or before it. Nothing is blended: blending leaves
ghost copies of text in a drag. A concat list is not used either: it rounds 8 ms durations and drops frames unevenly.
`changes` in the json lists the moments the picture changed a lot, e.g. when an answer landed.
usage: python3 capture/frames_to_video.py [clip ...]
"""
import json
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "out" / "motion", ROOT / "public" / "motion"
FPS = 120
DST.mkdir(parents=True, exist_ok=True)
for name in sys.argv[1:] or sorted(p.parent.name for p in SRC.glob("*/timeline.json")):
    log = json.loads((SRC / name / "timeline.json").read_text())
    ts = log.pop("frames")
    out = DST / f"{name}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                            "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-g", "30",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    j, shown, data = 0, -1, b""
    ticks = int(ts[-1] * FPS) + 1
    for tick in range(ticks):
        while j + 1 < len(ts) and ts[j + 1] <= tick / FPS:
            j += 1
        if j != shown:
            data, shown = (SRC / name / f"{j:05d}.jpg").read_bytes(), j
        enc.stdin.write(data)
    enc.stdin.close()
    if enc.wait():
        sys.exit(f"ffmpeg failed on {name}")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out), "-vf", "scale=96:96,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    px = np.frombuffer(raw, np.uint8).reshape(-1, 96 * 96).astype(np.int16)
    changes = np.flatnonzero(np.abs(np.diff(px, axis=0)).mean(1) > 0.1) + 1
    log.update(duration=round(ticks / FPS, 3), changes=[round(int(i) / FPS, 4) for i in changes][:2000])
    (DST / f"{name}.json").write_text(json.dumps(log))
    print(f"{name}: {len(ts)} pictures ({len(ts) / ts[-1]:.0f} a second) -> {out.relative_to(ROOT)}, {ticks / FPS:.1f} s")
