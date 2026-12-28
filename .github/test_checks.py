"""Do the checks in the starter catch what they are for? Makes good clips and clips broken on purpose, and runs the checks on them.

usage: python3 .github/test_checks.py       (needs ffmpeg and numpy; takes well under a minute)
"""
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np

SCRIPTS = pathlib.Path(__file__).resolve().parent.parent / "skills/motion-video/template/scripts"
W, H, FPS, SR, SECONDS = 960, 540, 60, 48000, 4
N = FPS * SECONDS
rng = np.random.default_rng(7)
out = pathlib.Path(tempfile.mkdtemp())


def texture(w, h):
    """soft random blocks: enough detail for the camera tracker, like a busy interface"""
    small = rng.integers(20, 235, (h // 12 + 1, w // 12 + 1)).astype(np.uint8)
    return np.kron(small, np.ones((12, 12), np.uint8))[:h, :w]


def loudness(path):
    log = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])


def clip(name, frames, sound=None, level=-14):
    """gray frames and mono sound to a film; the sound is brought to `level` LUFS (None leaves it alone)"""
    path, wav = str(out / f"{name}.mp4"), str(out / f"{name}.wav")
    audio = []
    if sound is not None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_f32le", wav], input=sound.astype(np.float32).tobytes(), check=True)
        audio = ["-i", wav, "-af", f"volume={0 if level is None else level - loudness(wav)}dB", "-c:a", "aac", "-b:a", "256k"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *audio,
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p", path], input=np.ascontiguousarray(frames).tobytes(), check=True)
    return path


def pan(steps):
    wide = texture(W + int(sum(steps)) + 8, H)
    x = np.concatenate([[0], np.cumsum(steps)]).astype(int)
    return np.stack([wide[:, i : i + W] for i in x[:N]])


def bed():
    return rng.normal(0, 0.1, SR * SECONDS)


TIMES = 0.5 + np.cumsum(rng.integers(6, 11, 22)) / FPS  # 22 letters, uneven like a hand


def typed(times):
    f = np.full((N, H, W), 20, np.uint8)
    for i, t in enumerate(times):
        f[round(t * FPS) :, 200:240, 100 + 30 * i : 120 + 30 * i] = 230
    return f


def keys(times):
    s = np.zeros(SR * SECONDS)
    hit = rng.normal(0, 0.5, 1200) * np.exp(-np.arange(1200) / 200)
    for t in times:
        s[round(t * SR) : round(t * SR) + 1200] += hit
    return s


def run(script, *args, cwd=None):
    r = subprocess.run([sys.executable, str((cwd or SCRIPTS) / script), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def film(name, frames, sound=bed, args=(), level=-14):
    return run("check_film.py", clip(name, frames, sound() if sound else None, level), *args)


def camera(name, steps, args=()):
    return run("cam_track.py", clip(name, pan(steps)), 0, SECONDS, *args)


def sync(name, seen, heard):
    return run("sync_check.py", clip(name, typed(seen), keys(heard), None), 0, SECONDS, 90, 190, 700, 60)


def config(change):
    """a copy of film.json with one thing broken"""
    d = pathlib.Path(tempfile.mkdtemp(dir=out))
    (d / "scripts").mkdir()
    (d / "scripts/check_config.py").write_text((SCRIPTS / "check_config.py").read_text())
    f = json.loads((SCRIPTS.parent / "film.json").read_text())
    change(f)
    (d / "film.json").write_text(json.dumps(f))
    return run("check_config.py", cwd=d / "scripts")


smooth, judder = [2] * N, [2, 2, 2, 5] * (N // 4)
good = pan(smooth)
gap, drop, card = good.copy(), good.copy(), good.copy()
gap[100:130] = 0
drop[100] = 0
card[180:] = 90
one_late = TIMES + 0.1
even = 0.5 + np.arange(40) * 4 / FPS  # a machine's typing: one key late lines up again
few = np.delete(TIMES, [4, 9, 15])

# name, should it pass, words its message must contain, how to run it
CASES = [
    ("a healthy film", True, "no problems", lambda: film("good", good)),
    ("half a second of nothing", False, "empty picture", lambda: film("gap", gap)),
    ("one lost frame", False, "glitched frame 100", lambda: film("drop", drop)),
    ("no sound", False, "no sound", lambda: film("mute", good, None)),
    ("no sound, on purpose", True, "no problems", lambda: film("mute2", good, None, ["--silent"])),
    ("a plain card, not announced", False, "empty picture", lambda: film("card", card)),
    ("a plain card, on purpose", True, "no problems", lambda: film("card2", card, bed, ["--plain=3-4"])),
    ("the plain card allowed at the wrong time", False, "empty picture", lambda: film("card3", card, bed, ["--plain=0-1"])),
    ("far too quiet", False, "loudness", lambda: film("quiet", good, bed, level=-30)),
    ("a smooth camera", True, "jumps 0", lambda: camera("smooth", smooth)),
    ("a camera that stutters", False, "PROBLEM", lambda: camera("judder", judder)),
    ("the same, with a higher limit", True, "", lambda: camera("judder2", judder, ["--max=500"])),
    ("keys on their letters", True, "", lambda: sync("keys", TIMES, TIMES)),
    ("keys 100 ms late", False, "PROBLEM", lambda: sync("late", TIMES, one_late)),
    ("even typing, one key late", False, "first", lambda: sync("even", even[:22], even[1:23])),
    ("three keys without a sound", False, "PROBLEM", lambda: sync("few", TIMES, few)),
    ("three sounds without a letter", False, "PROBLEM", lambda: sync("extra", few, TIMES)),
    ("film.json as it ships", True, "", lambda: config(lambda f: None)),
    ("a scene twice", False, "twice", lambda: config(lambda f: f["scenes"].append(dict(f["scenes"][0])))),
    ("a scene without length", False, "beats", lambda: config(lambda f: f["scenes"][1].update(beats=0))),
    ("no tempo", False, "bpm", lambda: config(lambda f: f.update(bpm=0))),
    ("a trailer of a scene that isn't there", False, "gone", lambda: config(lambda f: f["trailer"][0].update(scene="gone"))),
    ("a trailer cut past its scene", False, "ends after", lambda: config(lambda f: f["trailer"][0].update(beat=7))),
    ("a trailer of 10 seconds", False, "3 to 5", lambda: config(lambda f: f.update(trailer=[{"scene": "demo", "beat": 0, "beats": 14}, {"scene": "hook", "beat": 0, "beats": 6}]))),
    ("music that stops at an unknown scene", False, "gone", lambda: config(lambda f: f["music"].update(stop_before=["gone"]))),
    ("a voice line after the end", False, "l04", lambda: config(lambda f: f["voice"]["lines"][3].update(at=99))),
    ("an unknown shape", False, "shape", lambda: config(lambda f: f.update(shape="round"))),
]


def judge(case):
    name, passes, words, go = case
    try:
        code, text = go()
    except Exception as e:  # noqa: BLE001 - a broken test is a failed test
        code, text = -1, repr(e)
    ok = (code == 0) == passes and words in text and "Traceback" not in text
    return ok, f"{'ok  ' if ok else 'FAIL'} {name}: exit {code}, wanted {'0' if passes else 'not 0'}" + ("" if ok else "\n     " + text.strip().replace("\n", "\n     ")[-500:])


with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
    results = list(pool.map(judge, CASES))
print("\n".join(line for _, line in results))
failed = sum(not ok for ok, _ in results)
print(f"{len(results) - failed} of {len(results)} as they should be")
sys.exit(bool(failed))
