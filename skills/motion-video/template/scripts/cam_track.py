"""Measures the camera's real pan and zoom in every frame and counts sudden jumps (judder).

Repeated-frame checks miss judder: a camera that moves 1,1,1,2 steps repeats nothing, but looks broken. This matches 24 patches
between frames, fits one pan + zoom, and flags frames whose motion differs from their neighbours'. It also exits 1 when it could
not follow the picture: no measurement is not a pass.
usage: python3 scripts/cam_track.py film.mp4 <start_s> <end_s> [v] [--max=5]      (`v` lists every jump; exits 1 if there are more than --max)
A smooth push-in shows 0 to 5. Jumps at cuts and clicks are normal, and so are false ones where a pointer or typing crosses a nearly empty, still screen: measure
between the cuts, and look before you raise --max. Keep it to about 20 s a run.
"""
import sys

import numpy as np

from probe import gray, info

args = [v for v in sys.argv[1:] if not v.startswith("--")]
if len(args) < 3:
    sys.exit(__doc__)
most = next((int(v.split("=")[1]) for v in sys.argv if v.startswith("--max=")), 5)
path, a, b = args[0], float(args[1]), float(args[2])
vw, vh, fps, dur = info(path)
W, H = (960, 540) if vw >= vh else (540, 960)
fr = gray(path, W, H, a, b - a).astype(np.float32)
if len(fr) < 3:
    sys.exit(f"nothing to measure from {a:g} to {b:g} s: the film is {dur:.2f} s long")
P = 96
nx, ny = (6, 4) if W > H else (4, 6)
grid = np.array([((gx + 0.5) * W / nx, (gy + 0.5) * H / ny) for gy in range(ny) for gx in range(nx)]).astype(int)
fine = np.array([(x, y) for y in range(P // 2, H - P // 2 + 1, P // 3) for x in range(P // 2, W - P // 2 + 1, P // 3)])
win = np.outer(np.hanning(P), np.hanning(P)).astype(np.float32)


def cut(f, cent):
    return np.stack([f[y - P // 2 : y + P // 2, x - P // 2 : x + P // 2] for x, y in cent])


def spots(f):
    """where to look: an even grid, or, when only a title or a logo is there, the places that show it"""
    if (cut(f, grid).std((1, 2)) > 6).sum() >= 12:
        return grid
    return fine[np.argsort(-cut(f, fine).std((1, 2)), kind="stable")[: len(grid)]]


def patches(f, cent):
    p = cut(f, cent)
    return np.fft.fft2((p - p.mean((1, 2), keepdims=True)) * win), p.std((1, 2))


def subpixel(row, i):
    l, c, r = row[(i - 1) % P], row[i], row[(i + 1) % P]
    d = l - 2 * c + r
    s = i + (0.5 * (l - r) / d if abs(d) > 1e-9 else 0)
    return s - P if s > P / 2 else s


motion, valid = [], []
for before, f in zip(fr, fr[1:]):
    cent = spots(before)
    prev, cur = patches(before, cent), patches(f, cent)
    R = cur[0] * np.conj(prev[0])
    corr = np.fft.ifft2(R / (np.abs(R) + 1e-3)).real
    rows = []
    for k, (x, y) in enumerate(cent):
        iy, ix = np.unravel_index(np.argmax(corr[k]), (P, P))
        if corr[k, iy, ix] > 0.15 and cur[1][k] > 6:
            rows.append((x - W / 2, y - H / 2, subpixel(corr[k, iy], ix), subpixel(corr[k, :, ix], iy)))
    if len(rows) < 6:
        motion.append((0, 0, 0)), valid.append(False)
        continue
    r = np.array(rows)
    for _ in range(3):  # least squares, dropping patches where the UI moved by itself
        one, nil = np.ones(len(r)), np.zeros(len(r))
        X = np.concatenate([np.c_[one, nil, r[:, 0]], np.c_[nil, one, r[:, 1]]])
        y = np.concatenate([r[:, 2], r[:, 3]])
        sol = np.linalg.lstsq(X, y, rcond=None)[0]
        res = np.abs(X @ sol - y).reshape(2, -1).max(0)
        keep = res < max(0.75, np.median(res) * 2.5)
        if keep.all() or keep.sum() < 6:
            break
        r = r[keep]
    motion.append((sol[0], sol[1], sol[2] * 100)), valid.append(True)

m, ok = np.array(motion), np.array(valid)
dev = np.abs(m[1:-1] - (m[:-2] + m[2:]) / 2)
seen = ok[:-2] & ok[1:-1] & ok[2:]
jumps = np.flatnonzero(seen & ((dev[:, 0] > 1.2) | (dev[:, 1] > 1.2) | (dev[:, 2] > 0.25))) + 1
moving = int((ok & ((np.abs(m[:, :2]) > 0.3).any(1) | (np.abs(m[:, 2]) > 0.03))).sum())
print(f"{len(m)} frames, camera moving in {moving}, jumps {len(jumps)}")
per = {}
for i in jumps:
    s = int(a + (i + 1) / fps)
    per[s] = per.get(s, 0) + 1
print("jumps in each second:", per)
if len(args) > 3:
    for i in jumps:
        print(f"{a + (i + 1) / fps:.3f} s  pan x, pan y, zoom % before / at / after:", np.round(m[i - 1 : i + 2], 2).tolist())
if ok.mean() < 0.5:
    sys.exit(f"PROBLEM: the picture could be followed in only {ok.mean():.0%} of the frames, so this says nothing about the camera. Choose a stretch with more on screen")
if len(jumps) > most:
    sys.exit(f"PROBLEM: {len(jumps)} jumps, wanted {most} or fewer")
print("no problems found")
