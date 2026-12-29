"""Do the checks in the starter catch what they are for? Makes good clips and clips broken on purpose, and runs the checks on them.

usage: python3 .github/test_checks.py       (needs ffmpeg and numpy; takes well under a minute)
"""
import http.server
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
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


def clip(name, frames, sound=None, level=-14, colours="bt709"):
    """gray frames and mono sound to a film; the sound is brought to `level` LUFS (None leaves it alone)"""
    path, wav = str(out / f"{name}.mp4"), str(out / f"{name}.wav")
    audio = []
    if sound is not None:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "pcm_f32le", wav], input=sound.astype(np.float32).tobytes(), check=True)
        audio = ["-i", wav, "-af", f"volume={0 if level is None else level - loudness(wav)}dB", "-c:a", "aac", "-b:a", "256k"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", *audio,
                    "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p", "-x264-params", f"colormatrix={colours}", path], input=np.ascontiguousarray(frames).tobytes(), check=True)
    return path


def pan(steps):
    wide = texture(W + int(sum(steps)) + 8, H)
    x = np.concatenate([[0], np.cumsum(steps)]).astype(int)
    return np.stack([wide[:, i : i + W] for i in x[:N]])


def title(steps):
    """a few words on a flat ground, sliding"""
    f, x = np.full((N, H, W), 12, np.uint8), 100 + np.cumsum(steps)[:N]
    for i in range(N):
        for k in range(12):
            f[i, 252:288, x[i] + 30 * k : x[i] + 30 * k + 16] = 235
    return f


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


def film(name, frames, sound=bed, args=(), level=-14, colours="bt709"):
    return run("check_film.py", clip(name, frames, sound() if sound else None, level, colours), *args)


def camera(name, frames, args=(), start=0):
    return run("cam_track.py", clip(name, frames), start, start + SECONDS, *args)


def sync(name, seen, heard):
    return run("sync_check.py", clip(name, typed(seen), keys(heard), None), 0, SECONDS, 90, 190, 700, 60)


def config(change):
    """a copy of film.json with one thing broken"""
    d = pathlib.Path(tempfile.mkdtemp(dir=out))
    (d / "scripts").mkdir()
    (d / "scripts/check_config.py").write_text((SCRIPTS / "check_config.py").read_text())
    f = json.loads((SCRIPTS.parent / "film.json").read_text())
    change(f)
    (d / "film.json").write_text(json.dumps(f) if f else "{ no comma }")
    return run("check_config.py", cwd=d / "scripts")


class Service(http.server.BaseHTTPRequestHandler):
    """stands in for the voice service, on this computer only: it "hears" the words in the address"""

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        body = json.dumps({"words": [{"text": w, "start": i, "end": i + 1} for i, w in enumerate(HEARD[self.path.split("/")[1]].split())]}).encode()
        self.send_response(200)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


HEARD = {"right": "Your work lives in twelve different tabs Meet Your Product Ask one question and get the answer with its sources Fast Private Yours",
         "wrong": "Your work lives in seven tabs Meet somebody else"}


def voice(heard):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Service)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env = {**os.environ, "ELEVENLABS_API_KEY": "made-up", "ELEVENLABS_API_BASE": f"http://127.0.0.1:{server.server_port}/{heard}"}
    r = subprocess.run([sys.executable, str(SCRIPTS / "voice.py"), "verify", clip(f"voice-{heard}", good[:60], bed())], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def sheet(turned):
    """a tall clip as phones store it: sideways, with a note to turn it. Says the size of its contact sheet"""
    flat, phone, d = clip("sideways", good[:60]), str(out / "phone.mp4"), out / "phone"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-display_rotation", "90"] if turned else []), "-i", flat, "-c", "copy", phone], check=True)
    subprocess.run(["bash", str(SCRIPTS.parents[2] / "video-review/scripts/frames.sh"), phone, str(d), "overview"], check=True, capture_output=True)
    size = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(d / "overview_01.png")], capture_output=True, text=True).stdout
    return 0, size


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
    ("a smooth camera", True, "jumps 0", lambda: camera("smooth", good)),
    ("a camera that stutters", False, "PROBLEM", lambda: camera("judder", pan(judder))),
    ("the same, with a higher limit", True, "", lambda: camera("judder2", pan(judder), ["--max=500"])),
    ("a title that slides smoothly", True, "jumps 0", lambda: camera("title", title(smooth))),
    ("a title that stutters", False, "PROBLEM", lambda: camera("title2", title([1, 1, 1, 3] * (N // 4)))),
    ("a picture with nothing to follow", False, "followed", lambda: camera("flat", np.full((N, H, W), 90, np.uint8))),
    ("a camera check after the end", False, "nothing to measure", lambda: camera("after", good, start=50)),
    ("SD colours in an HD film", False, "colours", lambda: film("sd", good, colours="smpte170m")),
    ("a film that doesn't name its colours", False, "colours", lambda: film("untagged", good, colours="undef")),
    ("a voice that says the script", True, "no problems", lambda: voice("right")),
    ("a voice that says something else", False, "PROBLEM", lambda: voice("wrong")),
    ("a phone clip stored sideways gets a tall sheet", True, "1900,", lambda: sheet(True)),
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
    ("a film.json with a typing mistake", False, "can't be read", lambda: config(lambda f: f.clear())),
    ("no trailer", False, "no trailer", lambda: config(lambda f: f.update(trailer=[]))),
    ("a scene without a name", False, "no id", lambda: config(lambda f: f["scenes"].append({"name": "x", "beats": 4}))),
    ("a stop before the first scene", False, "first scene", lambda: config(lambda f: f["music"].update(stop_before=["hook"]))),
    ("a stop of unknown length", False, "stop_beats", lambda: config(lambda f: f["music"].pop("stop_beats"))),
    ("chords as names", False, "MIDI", lambda: config(lambda f: f["music"].update(chords=["C", "Am"]))),
    ("a voice line at a time in quotes", False, "l01", lambda: config(lambda f: f["voice"]["lines"][0].update(at="0.6"))),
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
