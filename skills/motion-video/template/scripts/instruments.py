"""Instruments made from maths: no samples, so nothing to license. compose_music.py plays them.

Every function returns a mono array that starts on its attack. Notes are MIDI numbers (60 = middle C, 12 = an octave),
lengths are seconds. How each one works, and how to build another: references/music.md.
"""
import numpy as np

from film_config import SR, band


def T(d):
    return np.arange(int(d * SR)) / SR


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def soft_ends(x, a, b):
    """fades the first `a` and the last `b` seconds, so nothing clicks"""
    t, d = np.arange(len(x)) / SR, len(x) / SR
    return x * np.minimum(1, t / a) * np.minimum(1, (d - t) / b)


# ---------- tuned, struck or plucked
def bass(n, d):
    """plucked synth bass: a sine for weight, a filtered saw for the finger, a small pitch drop for the pluck"""
    t = T(d)
    ph = np.cumsum(hz(n) * (1 + 0.06 * np.exp(-t * 30))) / SR
    return (0.65 * np.sin(2 * np.pi * ph) + 0.35 * band(2 * (ph % 1) - 1, None, 900)) * np.exp(-t * 6) * (1 - np.exp(-t * 400)) * 0.5


def marimba(n, d=0.6):
    """wooden bar: the note plus an overtone near 4x that dies at once"""
    t, f = T(d), hz(n)
    return (np.sin(2 * np.pi * f * t) + 0.32 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30)) * np.exp(-t * 8) * (1 - np.exp(-t * 900)) * 0.2


def piano(n, d=3.0, touch=0.6):
    """soft piano: slightly stretched overtones, the high ones fading first; `touch` 0..1 is how hard the key is hit"""
    t, f = T(d), hz(n)
    x = np.zeros(len(t))
    for k in range(1, 11):
        fk = f * k * np.sqrt(1 + 0.0004 * k * k)
        if fk > 9000:
            break
        level = np.exp(-(k - 1) * (1.15 - 0.75 * touch)) / k**0.3
        x += level * np.sin(2 * np.pi * fk * t + k) * (0.7 * np.exp(-t * (1.6 + 0.7 * k)) + 0.3 * np.exp(-t * (0.5 + 0.15 * k)))
    return soft_ends(x, 0.004, 0.05) * 0.16


def pluck(n, d=0.5, bright=0.5):
    """short plucked string (pizzicato, nylon guitar): higher overtones ring for less time"""
    t, f = T(d), hz(n)
    x = np.zeros(len(t))
    for k in range(1, 16):
        if f * k > 10000:
            break
        x += np.sin(np.pi * k * 0.23) / k * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (5 + (6 - 4 * bright) * k))
    return soft_ends(x, 0.002, 0.03) * 0.3


def bell(n, d=3.0):
    """metal: overtones that are not whole multiples of the note"""
    t, f = T(d), hz(n)
    parts = ((1, 1, 1.1), (2.0, 0.5, 1.6), (2.76, 0.35, 2.4), (5.4, 0.16, 4.5), (8.93, 0.07, 8))
    return soft_ends(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in parts if f * r < 12000), 0.002, 0.05) * 0.12


# ---------- sustained
def pad(notes, d, level=0.03):
    """two detuned sines a note: soft air behind everything"""
    t = T(d)
    x = sum(np.sin(2 * np.pi * hz(n) * (1 + e) * t) for n in notes for e in (-0.003, 0.003))
    return x * np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.4) * level


def strings(notes, d, level=0.03, bright=1800):
    """a section: four detuned saws a note with slow vibrato, filtered, swelling in"""
    t = T(d)
    x = np.zeros(len(t))
    for i, n in enumerate(notes):
        for j, cents in enumerate((-9, -3, 4, 10)):
            wobble = 1 + 0.0025 * np.sin(2 * np.pi * (4.6 + 0.3 * j) * t + i + 2 * j) * np.minimum(1, t / 0.6)
            ph = np.cumsum(hz(n) * 2 ** (cents / 1200) * wobble) / SR + 0.37 * i + 0.21 * j
            x += 2 * (ph % 1) - 1
    return soft_ends(band(x, 120, bright), min(0.6, d / 3), min(0.7, d / 3)) * level


def drone(n, d, level=0.1):
    """a dark held note that slowly breathes"""
    t = T(d)
    x = sum(2 * ((hz(n + o) * (1 + e) * t) % 1) - 1 for o, e in ((0, 0), (0, 0.004), (12, -0.003)))
    return soft_ends(band(x, 35, 320) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.17 * t)), min(0.8, d / 3), min(0.8, d / 3)) * level


# ---------- drums (pass the score's own seeded generator, so every run gives the same file)
def kick():
    return np.sin(2 * np.pi * np.cumsum(46 + 95 * np.exp(-T(0.3) * 28)) / SR) * np.exp(-T(0.3) * 10) * 0.8


def clap(rng):
    return band(rng.standard_normal(int(0.2 * SR)), 900, 4200) * np.exp(-T(0.2) * 26) * 0.4


def shaker(rng):
    return band(rng.standard_normal(int(0.06 * SR)), 5000) * np.sin(np.pi * T(0.06) / 0.06) ** 2 * 0.05


def hat(rng):
    return band(rng.standard_normal(int(0.05 * SR)), 7000) * np.exp(-T(0.05) * 90) * 0.12


def snap(rng):
    return band(rng.standard_normal(int(0.09 * SR)), 1400, 3200) * np.exp(-T(0.09) * 60) * 0.45


def low_hit(rng, d=1.8):
    """a big soft drum: a falling sine with a little skin noise"""
    t = T(d)
    body = np.sin(2 * np.pi * np.cumsum(38 + 50 * np.exp(-t * 14)) / SR) * np.exp(-t * 2.6)
    return soft_ends(body + 0.25 * band(rng.standard_normal(len(t)), 60, 500) * np.exp(-t * 9), 0.002, 0.1) * 0.75
