"""Small ffmpeg helpers shared by the checks."""
import subprocess

import numpy as np


def info(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                          "-of", "default=nw=1", str(path)], capture_output=True, text=True, check=True).stdout
    d = dict(l.split("=", 1) for l in out.splitlines() if "=" in l)
    num, den = d["r_frame_rate"].split("/")
    return int(d["width"]), int(d["height"]), float(num) / float(den), float(d["duration"])


def matrix(path):
    """the colour maths the film says it uses: bt709 for HD. "unknown" leaves every player to guess"""
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_space", "-of", "default=nw=1:nk=1", str(path)]
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip() or "unknown"


def gray(path, w, h, start=None, dur=None, crop=None):
    """the video as gray frames (n, h, w), optionally cut and cropped (w:h:x:y)"""
    cut = ([] if start is None else ["-ss", str(start)]) + ([] if dur is None else ["-t", str(dur)])
    vf = (f"crop={crop}," if crop else "") + f"scale={w}:{h},format=gray"
    raw = subprocess.run(["ffmpeg", "-v", "error", *cut, "-i", str(path), "-an", "-vf", vf, "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w)
