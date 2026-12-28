"""Finds a music track's tempo, drops and silences, so words and cuts can be placed on them.

usage: python3 scripts/analyze_track.py music.wav      (any audio or video file)
"""
import json
import sys

import numpy as np

from film_config import SR, decode

x = decode(sys.argv[1])
hop = 512
n = len(x) // hop
spec = np.abs(np.fft.rfft(x[: n * hop].reshape(n, hop) * np.hanning(hop), axis=1))
f = np.fft.rfftfreq(hop, 1 / SR)
step = hop / SR


def level(lo, hi):
    return 20 * np.log10(spec[:, (f >= lo) & (f < hi)].sum(1) + 1e-9)


bass, full = level(20, 160), level(20, 16000)
flux = np.maximum(0, np.diff(np.log1p(spec), axis=0)).sum(1)
flux = (flux - flux.mean()) / (flux.std() + 1e-9)
size = 2 ** int(np.ceil(np.log2(2 * len(flux))))
ac = np.fft.irfft(np.abs(np.fft.rfft(flux, size)) ** 2)[: len(flux)]
lags = np.arange(len(ac)) * step
ok = (lags > 0.3) & (lags < 1.0)
beat = float(lags[ok][np.argmax(ac[ok])])

k = max(1, int(0.1 / step))
b10 = bass[: len(bass) // k * k].reshape(-1, k).mean(1)
f10 = full[: len(full) // k * k].reshape(-1, k).mean(1)
loud = np.percentile(b10, 85)
drops = []
for i in range(3, len(b10)):
    if b10[i] > loud - 8 and b10[i - 3 : i].max() < b10[i] - 15 and (not drops or i * k * step - drops[-1] > 1):
        drops.append(round(i * k * step, 2))
quiet, start = [], None
for i, q in enumerate([*(f10 < np.median(f10) - 15), False]):
    if q and start is None:
        start = i
    if not q and start is not None:
        if (i - start) * k * step >= 0.3:
            quiet.append([round(start * k * step, 1), round(i * k * step, 1)])
        start = None
sec = int(1 / step)
print(json.dumps({"seconds": round(len(x) / SR, 2), "beat_s": round(beat, 4), "bpm (may be half or double)": round(60 / beat, 1), "drops_s": drops, "quiet_s": quiet,
                  "bass_db_each_second": [round(float(bass[i : i + sec].mean()), 1) for i in range(0, len(bass), sec)]}, indent=1))
