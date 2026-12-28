"""Is this computer ready to make a film? Run it before promising anything. Changes nothing; exits 1 if something is missing.

usage: python3 scripts/doctor.py
"""
import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

from check_config import problems

ROOT = pathlib.Path(__file__).resolve().parent.parent
missing, notes = [], []


def out(*cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return r.stdout + r.stderr
    except (OSError, subprocess.TimeoutExpired):
        return ""


node = re.search(r"v(\d+)", out("node", "--version"))
if not node or int(node[1]) < 20:
    missing.append("Node 20 or newer: https://nodejs.org")
if sys.version_info < (3, 10):
    missing.append(f"Python 3.10 or newer (this is {sys.version.split()[0]})")
if not importlib.util.find_spec("numpy"):
    missing.append("numpy: python3 -m venv .venv && source .venv/bin/activate && pip install numpy")
if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
    missing.append("ffmpeg and ffprobe: brew install ffmpeg, or apt install ffmpeg")
else:
    if "libx264" not in out("ffmpeg", "-hide_banner", "-encoders"):
        missing.append("an ffmpeg with libx264")
    filters = out("ffmpeg", "-hide_banner", "-filters")
    missing += [f"an ffmpeg with the {f} filter" for f in ("ebur128", "alimiter", "tile") if f" {f} " not in filters]
if not (ROOT / "node_modules" / "remotion").exists():
    missing.append("the packages: npm install")

film = json.loads((ROOT / "film.json").read_text())
wrong = problems(film)
free = shutil.disk_usage(ROOT).free / 1e9
if free < 10:
    notes.append(f"only {free:.0f} GB free: 4K renders and recordings take several GB")
chrome = [os.environ.get("CHROME_PATH", ""), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("google-chrome") or "", shutil.which("chrome") or ""]
if not any(c and pathlib.Path(c).exists() for c in chrome):
    notes.append("no Google Chrome found: only needed to film a real app (or use PW_CHANNEL=chromium)")
if not (ROOT / "public" / "sfx" / "click.wav").exists() or not (ROOT / "public" / "music.wav").exists():
    notes.append("no sound yet: npm run audio")
env = ROOT / ".env"
has_key = os.environ.get("ELEVENLABS_API_KEY") or (env.exists() and re.search(r"^ELEVENLABS_API_KEY=\S", env.read_text(), re.M))
notes.append("ElevenLabs key found" if has_key else "no ElevenLabs key: fine, unless you want a generated voice")
if has_key and not film.get("voice", {}).get("voice_id"):
    notes.append("no voice chosen yet: python3 scripts/voice.py voices")

for m in missing:
    print("MISSING:", m)
for w in wrong:
    print("PROBLEM in film.json:", w)
for n in notes:
    print("note:", n)
print("not ready" if missing or wrong else "ready")
sys.exit(bool(missing or wrong))
