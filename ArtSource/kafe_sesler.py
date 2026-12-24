"""Kafenin sesleri ve radyo müziği, tamamı kodla üretilir. Çalıştır: python ArtSource/kafe_sesler.py Assets/KAOS/Features/Kafe/Audio"""
import sys, wave, numpy as np
out = sys.argv[1]; R = 32000; rng = np.random.default_rng(3); T = lambda d: np.arange(int(R * d)) / R; N = lambda n: rng.uniform(-1, 1, n)
def band(x, lo, hi, w=1.5): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); g = 1 / (1 + (lo / np.maximum(q, 1)) ** (2 * w)) / (1 + (q / hi) ** (2 * w)); return np.fft.irfft(f * g, len(x))
def save(n, x, peak=.7, fade=.01, loop=False):
    x = x / np.abs(x).max() * peak
    if not loop: k = int(R * fade); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(f"{out}/{n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes())
def drops(d, rate, f0, f1, dec): 
    x = np.zeros(int(R * d))
    for _ in range(int(d * rate)): i = rng.integers(0, len(x)); t = T(.06); f = rng.uniform(f0, f1); v = np.sin(2 * np.pi * (f * t + f * 4 * t * t)) * np.exp(-t * dec) * rng.uniform(.3, 1); idx = (i + np.arange(len(v))) % len(x); x[idx] += v
    return x
# fft süzgeci dairesel olduğundan döngü sesleri dikişsizdir
d = 2.0; t = T(d); save("Degirmen", band(N(len(t)), 300, 4200) * (1 + .5 * np.sin(2 * np.pi * 50 * t)) + .5 * np.sign(np.sin(2 * np.pi * 100 * t)) * .3 + .35 * band(N(len(t)) * (rng.random(len(t)) > .995) * 9, 700, 6000), .6, loop=True)
t = T(d); save("Pompa", .8 * np.sin(2 * np.pi * 50 * t) + .4 * np.sin(2 * np.pi * 100 * t) + .25 * np.sin(2 * np.pi * 150 * t) + .5 * band(N(len(t)), 200, 900) + .25 * drops(d, 60, 500, 1100, 70), .5, loop=True)
t = T(d); save("Buhar", band(N(len(t)), 1800, 9000) * (1 + .25 * band(N(len(t)), 4, 14) * 20) + .5 * band(N(len(t)), 250, 700), .5, loop=True)
t = T(1.6); save("Dokme", drops(1.6, 110, 350, 900, 55) + .35 * band(N(len(t)), 500, 2600), .5, loop=True)
save("Fokur", drops(2.0, 34, 130, 330, 42) + .05 * band(N(int(R * 2)), 100, 500), .55, loop=True)
t = T(.35); save("Koy", sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in ((2350, 1, 26), (3710, .6, 34), (5230, .35, 48), (420, .7, 60))) + .5 * band(N(len(t)), 300, 2500) * np.exp(-t * 90), .5)
t = T(.5); save("Yudum", band(N(len(t)), 500, 2600) * np.exp(-((t - .13) / .07) ** 2) + .9 * np.sin(2 * np.pi * (150 * t + 60 * t * t)) * np.exp(-((t - .37) / .035) ** 2), .6)
t = T(.28); save("Isir", band(N(len(t)) * (rng.random(len(t)) > .93), 700, 5500) * np.exp(-t * 13), .6)
t = T(1.2); save("Zil", sum(a * np.sin(2 * np.pi * f * np.maximum(t - o, 0)) * np.exp(-np.maximum(t - o, 0) * 5) * (t > o) for o, m in ((0, 1318.5), (.11, 1760)) for f, a in ((m, 1), (m * 2.76, .3), (m * 5.4, .12))), .5)
t = T(.18); save("Tik", (np.sin(2 * np.pi * 900 * t) + .6 * band(N(len(t)), 900, 5000)) * np.exp(-t * 70), .4)
# Radyo: 8 ölçü sakin lo-fi, 76 bpm
b = 60 / 76; L = int(R * b * 32); m = np.zeros(L); hz = lambda n: 440 * 2 ** ((n - 69) / 12)
def put(x, at, g=1.0): i = int(at * b * R); idx = (i + np.arange(len(x))) % L; np.add.at(m, idx, x * g)
def ep(n, d, v=1): t = T(d); w = 1 + .004 * np.sin(2 * np.pi * 4.5 * t); return v * (np.sin(2 * np.pi * hz(n) * t * 1.0 + .9 * np.exp(-t * 4) * np.sin(2 * np.pi * hz(n) * 2 * t)) * w) * np.exp(-t * 1.3) * np.minimum(1, t / .008) * np.minimum(1, (d - t) / .08)
def bass(n, d): t = T(d); return np.tanh(1.6 * np.sin(2 * np.pi * hz(n) * t)) * np.exp(-t * 1.6) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .05)
kick = (lambda t: np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-t * 32)))) * np.exp(-t * 11))(T(.35)); sn = (lambda t: band(N(len(t)), 700, 4200) * np.exp(-t * 17) * 2.2 + .3 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 22))(T(.26)); hat = (lambda t: band(N(len(t)), 5000, 12000) * np.exp(-t * 60) * 2)(T(.09))
ch = [((57, 60, 64, 67), 45), ((55, 59, 62, 66), 40), ((53, 57, 60, 64), 41), ((52, 55, 59, 62), 40), ((50, 53, 57, 60), 38), ((55, 59, 62, 65), 43), ((52, 55, 60, 64), 48), ((56, 59, 62, 64), 40)]
mel = [(0, 76, 1), (1.5, 74, .5), (2, 72, 1.5), (5, 71, .5), (5.5, 74, .5), (6, 76, 2), (8.5, 72, .5), (9, 69, 2), (12, 67, .5), (12.5, 71, 1), (14, 74, 1.5), (17, 77, .5), (17.5, 76, .5), (18, 74, 1.5), (20.5, 71, .5), (21, 74, 2), (24, 72, 1), (25.5, 76, .5), (26, 79, 2), (28.5, 76, .5), (29, 74, 1), (30.5, 71, 1.2)]
for i, (c, r) in enumerate(ch):
    q = i * 4
    for a, g in ((0, 1), (1.62, .55), (2.62, .7)): [put(ep(n, b * 2.2), q + a + k * .025, .17 * g) for k, n in enumerate(c)]
    for a, l in ((0, 1.4), (1.62, .6), (2.5, 1.2)): put(bass(r, b * l), q + a, .34)
    for a in (0, 1.62, 2.5): put(kick, q + a, .75)
    for a in (1, 3): put(sn, q + a + .02, .33)
    for k in range(8): put(hat, q + k * .5 + (.12 if k % 2 else 0), .10 if k % 2 else .16)
for a, n, l in mel: put(ep(n, b * l * 1.5), a + .03, .20)
m = band(m, 45, 5200, 1) + .006 * band(N(L) * (rng.random(L) > .9995) * 40, 800, 6000); save("Muzik", np.tanh(m * 1.3), .7, loop=True)
