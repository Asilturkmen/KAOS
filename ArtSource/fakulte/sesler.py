"""Fakülte sesleri, kodla üretilir. Çalıştır: python ArtSource/fakulte/sesler.py Assets/KAOS/Features/Fakulte/Audio"""
import sys, wave, os, numpy as np
out = sys.argv[1]; os.makedirs(out, exist_ok=True); R = 32000; rng = np.random.default_rng(7); T = lambda d: np.arange(int(R * d)) / R; N = lambda n: rng.uniform(-1, 1, n); S = lambda f, t: np.sin(2 * np.pi * f * t)
def band(x, lo, hi, w=1.5): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(f / (1 + (lo / np.maximum(q, 1)) ** (2 * w)) / (1 + (q / hi) ** (2 * w)), len(x))
def save(n, x, tepe):
    x = x / np.abs(x).max() * tepe; k = 100; x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(f"{out}/{n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes())
t = T(.7); g = np.clip(t / .1, 0, 1) * np.clip((.62 - t) / .2, 0, 1); f = 310 + 90 * t + 18 * S(7, t); gic = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / R)) * (.5 + .5 * np.sign(S(38, t) - .2))   # kol + hafif gıcırtı
save("KapiAc", 2.2 * band(N(len(t)), 700, 4200) * np.exp(-t * 60) + 1.0 * band(N(len(t)), 500, 2600) * np.exp(-((t - .07) / .018) ** 2) + .16 * band(gic, 300, 2200) * g + .25 * band(N(len(t)), 200, 900) * g, .5)
t = T(.6); u = np.maximum(t - .26, 0); v = t > .26; save("KapiKapat", .22 * band(N(len(t)), 200, 900) * np.clip(t / .1, 0, 1) * (t < .26) + v * (3.2 * band(N(len(t)), 60, 260) * np.exp(-u * 26) * 2 + 1.4 * band(N(len(t)), 700, 3800) * np.exp(-u * 70) + .5 * S(140, u) * np.exp(-u * 24)), .6)
x = np.zeros(int(R * 2.4)); a = .02
while a < 2.3: n = int(R * .05); q = np.arange(n) / R; i = int(a * R); x[i:i + n] += (band(N(n), 1200, 6500) * np.exp(-q * 190) + .5 * band(N(n), 250, 900) * np.exp(-q * 120)) * rng.uniform(.5, 1); a += rng.choice([.07, .09, .11, .15, .24])
save("Klavye", x, .45)
