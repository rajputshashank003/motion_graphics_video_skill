"""film.json as film seconds: the same maths as src/timeline.ts, for the Python side."""
import json
import pathlib
import subprocess

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILM = json.loads((ROOT / "film.json").read_text())
BEAT = 60 / FILM["bpm"]
SR = 48000


def scenes():
    out, beat = {}, 0
    for s in FILM["scenes"]:
        out[s["id"]] = (beat * BEAT, (beat + s["beats"]) * BEAT)
        beat += s["beats"]
    return out


SCENES = scenes()
DURATION = max(end for _, end in SCENES.values())


def write_wav(path, x):
    """float array, mono (n,) or stereo (n, 2), to a 16-bit WAV"""
    import wave

    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1 if x.ndim == 1 else x.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def decode(path):
    """any audio or video file to mono float at 48 kHz"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def band(x, low=None, high=None):
    """keep low..high Hz with soft edges (FFT, so it is fast on long signals)"""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    gain = np.ones_like(f)
    if high:
        gain /= np.sqrt(1 + (f / high) ** 4)
    if low:
        gain *= (f / low) ** 2 / np.sqrt(1 + (f / low) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * gain, len(x))
