"""F-16 sesleri, tamamı kodla. python sesler.py <Assets/KAOS/Features/F16/Audio>. Döngüler dikişsizdir (gürültü frekans uzayında üretilir)."""
import sys, os, wave, numpy as np
C = sys.argv[1]; os.makedirs(C, exist_ok=True); R = 32000; r = np.random.default_rng(16)
def gur(n, g): q = np.fft.rfftfreq(n, 1 / R); return np.fft.irfft(g(np.maximum(q, 1)) * np.exp(2j * np.pi * r.random(len(q))), n)
band = lambda lo, hi, w=1.: lambda q: 1 / (1 + (lo / q) ** (2 * w)) / (1 + (q / hi) ** (2 * w))
nor = lambda x, k=.8: x / np.abs(x).max() * k
def yaz(ad, x):
    with wave.open(os.path.join(C, ad + ".wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
n = R * 3; t = np.arange(n) / R; tam = lambda f: round(f * 3) / 3
islik = sum(a * np.sin(2 * np.pi * tam(f) * t + .6 * np.sin(2 * np.pi * tam(k) * t)) for f, a, k in ((1870, .5, 1), (2790, .35, 1.33), (3740, .22, .67), (5200, .12, 1.67)))
yaz("Rolanti", nor(.5 * nor(islik) + nor(gur(n, band(300, 5000))) * .7, .6))
yaz("Kukreme", nor(np.tanh(1.8 * nor(gur(n, lambda q: band(70, 900, .8)(q) + .25 * band(900, 6000)(q)))) + .12 * nor(islik), .85))
g = gur(n, lambda q: band(35, 260, 1.2)(q) + .30 * band(260, 3500, .7)(q)); cat = np.repeat(r.random(n // 160) ** 3, 160); cat = np.pad(cat, (0, n - len(cat)), "wrap"); yaz("ArtYakici", nor(np.tanh(2.6 * nor(g)) * .8 + nor(gur(n, band(500, 4000))) * cat * .45, .9))
n = R; t = np.arange(n) / R; x = np.zeros(n)   # M61: saniyede 100 atım
for i in range(100): k = int(i * R / 100 + r.integers(-12, 12)); m = np.arange(700); np.add.at(x, (k + m) % n, (np.sin(2 * np.pi * 95 * m / R) * np.exp(-m / 210) + r.normal(0, .55, 700) * np.exp(-m / 90)) * r.uniform(.85, 1.1))
yaz("Top", nor(np.tanh(nor(x) * 2.4), .9))
n = int(R * 1.9); t = np.arange(n) / R; z = (1 - np.exp(-t * 60)) * (.25 + .75 * np.exp(-t * 2.2)) * np.clip((1.9 - t) / .5, 0, 1); yaz("Fuze", nor(np.tanh(2 * nor(gur(n, band(120, 3800, .8)))) * z + .5 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 9), .9))
n = int(R * .09); t = np.arange(n) / R; yaz("Kilit", .35 * np.sin(2 * np.pi * 1250 * t) * np.clip(np.minimum(t, .09 - t) / .006, 0, 1))
n = int(R * 2.6); t = np.arange(n) / R; yaz("Patlama", nor(np.tanh(3 * nor(gur(n, band(25, 420, .9)))) * np.exp(-t * 1.9) + nor(gur(n, band(300, 5000, .6))) * np.exp(-t * 9) * .9, .95))
print("ses tamam")
