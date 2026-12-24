"""Asansör sesleri, kodla üretilir; kapı sesleri Fakulte'ninkilerle aynıdır. python ArtSource/icler/sesler.py Assets/KAOS/Features/BinaIci/Audio"""
import sys, wave, numpy as np
out = sys.argv[1]; R = 32000; rng = np.random.default_rng(5); T = lambda d: np.arange(int(R * d)) / R; S = lambda f, t: np.sin(2 * np.pi * f * t)
def band(x, lo, hi): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(f / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4), len(x))
def save(n, x, tepe):
    x = x / np.abs(x).max() * tepe; k = 300; x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(f"{out}/{n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes())
t = T(1.3); u = np.maximum(t - .28, 0); save("Zil", (S(988, t) + .3 * S(1976, t)) * np.exp(-t * 5) + (t > .28) * (S(784, u) + .3 * S(1568, u)) * np.exp(-u * 4), .45)
t = T(.95); z = np.clip(t / .1, 0, 1) * np.clip((.9 - t) / .12, 0, 1); save("AsansorKapi", .6 * band(rng.uniform(-1, 1, len(t)), 180, 900) * z + .15 * S(92, t) * z + 1.2 * band(rng.uniform(-1, 1, len(t)), 90, 500) * np.exp(-((t - .86) / .02) ** 2), .4)
t = T(7.5); z = np.clip(t / .5, 0, 1); save("AsansorMotor", (.5 * S(58, t) + .25 * S(116, t) + .12 * S(174, t) + .25 * band(rng.uniform(-1, 1, len(t)), 60, 400)) * z * (1 + .1 * S(3, t)), .35)
