"""The narration: generate it, or take a recording, and put it on the film's clock.

  python3 scripts/voice.py voices                 list the account's voices
  python3 scripts/voice.py credits                show the credits left
  python3 scripts/voice.py estimate               characters the script needs (free, offline)
  python3 scripts/voice.py generate [id ...]      make public/vo/<id>.mp3 for each line in film.json; never remakes a file
  python3 scripts/voice.py place                  put the lines at their `at` times -> voiceover-master.wav + src/voice.json
  python3 scripts/voice.py take <audio> [at]      use one recorded take, starting at film second `at` (default 0.5)
  python3 scripts/voice.py verify <film.mp4> [--need=95]      transcribe the finished mix; exits 1 if fewer words match the script

Without a key `place` and `take` still work: word times are then spread evenly over each spoken stretch, which is good enough
for ducking the music but not for word-by-word text. The key is read from ELEVENLABS_API_KEY or .env and never printed.
"""
import difflib
import http.client
import json
import os
import pathlib
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.request
import uuid

import numpy as np

from film_config import DURATION, FILM, ROOT, SR, decode, write_wav

API = os.environ.get("ELEVENLABS_API_BASE", "https://api.elevenlabs.io/v1")
VOICE = FILM["voice"]
VO = ROOT / "public" / "vo"
MASTER = "voiceover-master.wav"


def key():
    k = os.environ.get("ELEVENLABS_API_KEY", "")
    env = ROOT / ".env"
    if not k and env.exists():
        k = next((l.split("=", 1)[1].strip().strip("\"'") for l in env.read_text().splitlines() if l.startswith("ELEVENLABS_API_KEY=")), "")
    return k


def tls():
    ctx = ssl.create_default_context()
    if not ctx.get_ca_certs() and pathlib.Path("/etc/ssl/cert.pem").exists():
        ctx.load_verify_locations("/etc/ssl/cert.pem")  # python.org builds on macOS ship without root certificates
    return ctx


def call(path, data=None, content_type="application/json", paid=False):
    if not key():
        sys.exit("No ElevenLabs key: put ELEVENLABS_API_KEY=... in .env (see .env.example).")
    for attempt in range(5):
        req = urllib.request.Request(API + path, data=data, headers={"xi-api-key": key(), "Content-Type": content_type})
        try:
            with urllib.request.urlopen(req, context=tls() if API.startswith("https") else None, timeout=180) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in ((429, 503) if paid else (408, 429, 500, 502, 503, 504)):
                sys.exit(f"ElevenLabs said {e.code}: {e.read().decode(errors='replace')[:400]}")
            why = f"HTTP {e.code}"
        except (OSError, http.client.HTTPException) as e:  # URLError and timeouts are OSErrors
            never_sent = isinstance(getattr(e, "reason", None), (ConnectionRefusedError, socket.gaierror))
            if paid and not never_sent:  # it may have been made and charged already
                sys.exit(f"The connection broke ({e}). Look at the history on the ElevenLabs website before generating this line again, so it isn't paid for twice.")
            why = str(e)
        print(f"  {why}, trying again")
        time.sleep(2 * (attempt + 1))
    sys.exit("gave up after 5 tries")


def norm(word):
    """only its letters, vowel signs and digits, in any language: "Don’t…" and "don't" are the same word"""
    return "".join(c for c in unicodedata.normalize("NFKC", word).lower() if unicodedata.category(c)[0] in "LMN")


def transcribe(path):
    """word timings from ElevenLabs speech-to-text"""
    with tempfile.TemporaryDirectory() as d:
        mp3 = pathlib.Path(d) / "a.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vn", "-ac", "1", "-ar", "44100", str(mp3)], check=True)
        audio = mp3.read_bytes()
    b = uuid.uuid4().hex
    field = lambda n, v: f'--{b}\r\nContent-Disposition: form-data; name="{n}"\r\n\r\n{v}\r\n'.encode()
    body = field("model_id", "scribe_v1") + field("timestamps_granularity", "word")
    body += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="a.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n'.encode() + audio + f"\r\n--{b}--\r\n".encode()
    r = json.loads(call("/speech-to-text", body, f"multipart/form-data; boundary={b}"))
    return [{"text": w["text"], "start": w["start"], "end": w["end"]} for w in r["words"] if w.get("type", "word") == "word"]


def speech(x, gap=0.35):
    """[start, end] seconds of each spoken stretch"""
    hop = SR // 100
    n = len(x) // hop
    level = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1))
    loud = np.flatnonzero(level > max(level.max() * 0.04, 1e-4))
    out = []
    for i in loud:
        if out and i / 100 - out[-1][1] < gap:
            out[-1][1] = (i + 1) / 100
        else:
            out.append([i / 100, (i + 1) / 100])
    return out


def spread(text, spans):
    """no transcript: share the words over the spoken stretches by length"""
    words, total, out = text.split(), sum(b - a for a, b in spans), []
    chars, seen = sum(len(w) for w in words) or 1, 0

    def at(s):
        for a, b in spans:
            if s <= b - a:
                return a + s
            s -= b - a
        return spans[-1][1]

    for w in words:
        out.append({"text": w, "start": at(total * seen / chars), "end": at(total * (seen + len(w)) / chars)})
        seen += len(w)
    return out


def words_of(path, x, text):
    cache = VO / f"{pathlib.Path(path).stem}.words.json"  # never beside the user's own file
    if cache.exists() and cache.stat().st_mtime >= pathlib.Path(path).stat().st_mtime:
        return json.loads(cache.read_text())
    if not key():
        spans = speech(x)
        return spread(text, spans) if text and spans else []
    w = transcribe(path)
    VO.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(w, ensure_ascii=False, indent=1))
    return w


def master(x):
    """gentle 3:1 compression, make-up gain and a soft limit, so the voice sits clearly on top"""
    k = int(0.015 * SR)
    level = 20 * np.log10(np.sqrt(np.convolve(x**2, np.ones(k) / k, "same")) + 1e-9)
    cut = np.convolve(-np.maximum(0, level + 24) * (1 - 1 / 3), np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
    y = x * 10 ** (cut / 20)
    active = np.abs(y) > 0.02
    y *= 0.16 / (np.sqrt((y[active] ** 2).mean()) + 1e-9) if active.any() else 1
    return np.tanh(y / 0.89) * 0.89


def finish(track, words):
    write_wav(ROOT / "public" / MASTER, master(track))
    spans = [[round(a, 3), round(b, 3)] for a, b in speech(track)]
    words = [{"text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in words]
    (ROOT / "src" / "voice.json").write_text(json.dumps({"file": MASTER, "words": words, "spans": spans}, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote public/{MASTER} and src/voice.json ({len(words)} words)")
    print(" ".join(f"{w['text']}@{w['start']:.2f}" for w in words))


def put(track, x, at):
    i = int(at * SR)
    if i + len(x) > len(track):
        lost = (i + len(x) - len(track)) / SR
        if speech(x) and speech(x)[-1][1] > len(x) / SR - lost:
            print(f"WARNING: the voice runs past the end of the film by up to {lost:.2f} s")
        x = x[: max(0, len(track) - i)]
    track[i : i + len(x)] += x


def main():
    cmd, args = (sys.argv[1] if len(sys.argv) > 1 else ""), [a for a in sys.argv[2:] if not a.startswith("--")]
    lines = VOICE["lines"]
    if cmd == "voices":
        for v in json.loads(call("/voices"))["voices"]:
            print(v["voice_id"], "|", v["name"], "|", " ".join(str(x) for x in (v.get("labels") or {}).values()))
    elif cmd == "credits":
        s = json.loads(call("/user/subscription"))
        print(f"{s.get('tier')}: {s.get('character_count')} of {s.get('character_limit')} used")
    elif cmd == "estimate":
        todo = [l for l in lines if not (VO / f"{l['id']}.mp3").exists()]
        print(f"{sum(len(l['text']) for l in todo)} characters in {len(todo)} lines still to generate")
    elif cmd == "generate":
        if not VOICE["voice_id"]:
            sys.exit("Set voice.voice_id in film.json first (see: voice.py voices).")
        VO.mkdir(parents=True, exist_ok=True)
        for i, l in enumerate(lines):
            path = VO / f"{l['id']}.mp3"
            if path.exists() or (args and l["id"] not in args):
                continue
            body = {"text": l["text"], "model_id": VOICE["model_id"], "voice_settings": VOICE["settings"]}
            context = "v3" not in VOICE["model_id"]  # the v3 models refuse the lines around it
            if context and i:
                body["previous_text"] = lines[i - 1]["text"]
            if context and i + 1 < len(lines):
                body["next_text"] = lines[i + 1]["text"]
            path.write_bytes(call(f"/text-to-speech/{VOICE['voice_id']}?output_format=mp3_44100_128", json.dumps(body).encode(), paid=True))
            print("wrote", path.relative_to(ROOT))
    elif cmd == "place":
        track, words, last = np.zeros(int(DURATION * SR)), [], None
        for l in lines:
            path = VO / f"{l['id']}.mp3"
            if not path.exists():
                sys.exit(f"missing {path.relative_to(ROOT)}: run generate, or drop a recording there")
            x = decode(path)
            if last and l["at"] < last:
                print(f"WARNING: {l['id']} starts at {l['at']} s, before the line above it ends ({last:.2f} s)")
            put(track, x, l["at"])
            words += [{**w, "start": w["start"] + l["at"], "end": w["end"] + l["at"]} for w in words_of(path, x, l["text"])]
            last = l["at"] + (speech(x)[-1][1] if speech(x) else 0)
        finish(track, words)
    elif cmd == "take" and args:
        at, x, track = float(args[1]) if len(args) > 1 else 0.5, decode(args[0]), np.zeros(int(DURATION * SR))
        put(track, x, at)
        words = words_of(args[0], x, " ".join(l["text"] for l in lines))
        finish(track, [{**w, "start": w["start"] + at, "end": w["end"] + at} for w in words])
    elif cmd == "verify" and args:
        need = next((float(a.split("=")[1]) for a in sys.argv if a.startswith("--need=")), 95) / 100
        want = [norm(w) for l in lines for w in l["text"].split() if norm(w)]
        heard = [norm(w["text"]) for w in transcribe(args[0]) if norm(w["text"])]
        m = difflib.SequenceMatcher(a=want, b=heard)
        print(f"{len(want)} words in the script, {len(heard)} heard, match {m.ratio():.0%}")
        for op, a, b, c, d in m.get_opcodes():
            if op != "equal":
                print(f"  {op}: {want[a:b]} -> {heard[c:d]}")
        if m.ratio() < need:
            sys.exit(f"PROBLEM: {m.ratio():.0%} of the words match, wanted {need:.0%}: listen to the places above, then make those lines again or pass --need")
        print("no problems found")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
