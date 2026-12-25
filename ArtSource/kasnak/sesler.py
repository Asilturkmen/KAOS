"""Kasnak Takımı sesleri: python sesler.py <Audio>"""
import sys, numpy as np, wave
from scipy.signal import butter, sosfilt
R = 44100; r = np.random.default_rng(7); t = lambda s: np.arange(int(R * s)) / R
def gur(s, a, b): return sosfilt(butter(3, [a, b], "band", fs=R, output="sos"), r.standard_normal(int(R * s)))
def nor(x): return x / (np.abs(x).max() + 1e-9)
def yaz(ad, x, g):
    w = wave.open(f"{sys.argv[1]}/{ad}.wav", "wb"); w.setparams((1, 2, R, 0, "NONE", "")); w.writeframes((nor(x) * g * 32767).astype("<i2").tobytes()); w.close()
def dongu(x, g=.12): n = int(R * g); k = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(k) + x[-n:] * np.sqrt(1 - k); return y
q = t(.42); yaz("Firlat", nor(gur(.42, 700, 7000)) * np.exp(-q * 16) + nor(gur(.42, 90, 400)) * np.exp(-q * 34) * .9 + .22 * np.sin(2 * np.pi * (2300 * q + 1500 * q ** 2)) * np.exp(-q * 9) * np.clip(q * 30, 0, 1), .8)
q = t(.38); yaz("Saplan", nor(gur(.38, 1500, 9000)) * np.exp(-q * 60) + nor(gur(.38, 120, 700)) * np.exp(-q * 38) + sum(a * np.sin(2 * np.pi * f * q) for f, a in ((1870, .3), (2930, .2), (4710, .1))) * np.exp(-q * 18), .8)
q = t(.24); yaz("Birak", nor(gur(.24, 1200, 6000)) * np.exp(-q * 40) + .4 * np.sin(2 * np.pi * (900 - 1400 * q) * q) * np.exp(-q * 26), .5)
x = nor(gur(1.32, 900, 9500)) + .7 * nor(gur(1.32, 160, 700)); yaz("Gaz", dongu(x * (1 + .10 * np.sin(2 * np.pi * 15 * t(1.32)))), .6)
q = t(1.12); f = 190; x = nor(gur(1.12, 1100, 5200)) * (.35 + .65 * np.maximum(0, np.sin(2 * np.pi * 45 * q)) ** 3) + .35 * np.sin(2 * np.pi * f * q) + .2 * np.sin(2 * np.pi * 2 * f * q + .4); yaz("Makara", dongu(x), .5)
x = nor(gur(1.9, 220, 1500)) * (1 + .3 * np.sin(2 * np.pi * 1.25 * t(1.9))); yaz("Ruzgar", dongu(x, .3), .6)
q = t(.75); x = np.zeros_like(q)
for a, g in ((.02, .7), (.17, .5), (.34, 1.), (.52, .8)): k = q - a; m = k > 0; x[m] += g * (nor(gur(.75, 900, 6500))[m] * np.exp(-k[m] * 55) + .5 * np.sin(2 * np.pi * 1450 * k[m]) * np.exp(-k[m] * 45))
yaz("Giy", x + .12 * nor(gur(.75, 300, 2500)) * np.exp(-((q - .3) / .2) ** 2), .7); print("ses tamam")
