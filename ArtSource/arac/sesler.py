"""Korna, kapı, cam gibi araç sesleri, kodla üretilir. Çalıştır: python ArtSource/arac/sesler.py Assets/KAOS/Features/Araclar/Audio
Motor, fren, marş ve çarpma sesleri artık gerçek kayıttan gelir (motor_kayit.py); buradaki eskileri yazılmaz."""
KAYITTAN = {"Motor", "MotorSpor", "Dizel", "Kayma", "Mars", "Carpma1", "Carpma2", "Carpma3"}
import sys, wave, os, numpy as np
out = sys.argv[1]; os.makedirs(out, exist_ok=True); R = 32000; rng = np.random.default_rng(5); T = lambda d: np.arange(int(R * d)) / R; N = lambda n: rng.uniform(-1, 1, n); S = lambda f, t: np.sin(2 * np.pi * f * t)
def band(x, lo, hi, w=1.5): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); g = 1 / (1 + (lo / np.maximum(q, 1)) ** (2 * w)) / (1 + (q / hi) ** (2 * w)); return np.fft.irfft(f * g, len(x))
def tin(x, fs): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); g = sum(a / (1 + ((q - c) / b) ** 2) for c, b, a in fs); return np.fft.irfft(f * g, len(x))
def save(n, x, peak=.7, fade=.006, loop=False):
    if n in KAYITTAN: return
    x = x / np.abs(x).max() * peak
    if not loop: k = int(R * fade); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(f"{out}/{n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes())
def motor(ad, sil, dev, tins, ofs=None, guru=.25, sert=2.0, sure=2.0, tik=0., tepe=.7):
    """sil silindirli motor dev d/dk'da dönerken: ateşleme darbeleri + egzoz tınısı. Tam çevrim sayısı kadar, dikişsiz."""
    cev = dev / 120; n = round(sure * cev); L = int(R * n / cev); x = np.zeros(L); w = rng.uniform(.82, 1.12, sil); ofs = ofs or [i / sil for i in range(sil)]
    for c in range(n):
        for i, o in enumerate(ofs):
            k = int((c + o) / cev * R + rng.normal(0, R * .00018)); m = int(R * .016); t = np.arange(m) / R; p = np.exp(-t * 330) * (1 - np.exp(-t * 5000)) * w[i] * rng.uniform(.9, 1.08); p += .22 * N(m) * np.exp(-t * 420); np.add.at(x, (k + np.arange(m)) % L, p)
            if tik: q = int(R * .004); np.add.at(x, (k + int(R * .003) + np.arange(q)) % L, tik * N(q) * np.exp(-np.arange(q) / R * 1400))
    x -= x.mean(); y = tin(x, tins); y /= np.abs(y).max(); y = np.tanh(y * sert) + guru * band(N(L), 60, 900, 1); save(ad, band(y, 35, 7000, 1), tepe, loop=True)
motor("Motor", 4, 1800, [(95, 45, 1), (190, 60, .8), (420, 130, .45), (1100, 500, .16), (2600, 1200, .05)], guru=.08)
motor("MotorSpor", 8, 2400, [(120, 60, 1), (260, 80, 1.0), (640, 200, .55), (1500, 600, .28), (3400, 1500, .10)], ofs=[0, .115, .25, .385, .5, .615, .75, .885], guru=.07, sert=3.2)
motor("Dizel", 6, 900, [(55, 30, 1.2), (110, 40, 1), (260, 90, .55), (900, 400, .25), (2300, 900, .16)], guru=.14, sert=1.8, tik=.55)
t = T(2.0); save("Elektrik", .5 * S(420, t) + .35 * S(840, t) + .25 * S(1263, t) * (1 + .3 * S(6, t)) + .12 * S(3360, t) + .25 * band(N(len(t)), 300, 2600), .4, loop=True)
save("Lastik", band(N(R * 2), 60, 700, 1) + .25 * band(N(R * 2), 700, 3000, 1), .6, loop=True)   # yol uğultusu
t = T(2.0); f = 930 + 22 * S(3.5, t) + 9 * S(11, t); fa = 2 * np.pi * np.cumsum(f - (f.mean() - 930)) / R; x = np.tanh(2.2 * (np.sin(fa) + .55 * np.sin(1.52 * fa) + .35 * np.sin(2.03 * fa))) * (1 + .35 * band(N(len(t)), 15, 60) * 8) + .6 * band(N(len(t)), 700, 3800); k = 1600; x[:k] = x[:k] * np.linspace(0, 1, k) + x[-k:] * np.linspace(1, 0, k); save("Kayma", x[:-k], .5, loop=True)
def korna(fs, d): t = T(d); return np.tanh(1.8 * sum(np.sign(S(f, t)) * .35 + S(f, t) * .5 + .3 * S(3 * f, t) for f in fs)) * np.minimum(1, t / .015)
x = korna((400, 500), 1.0); save("Korna", band(x, 250, 4500), .6, loop=True); x = korna((275, 330, 415), 1.0); save("KornaOtobus", band(x, 150, 3500), .7, loop=True); x = korna((760, 950), .5); save("KornaKucuk", band(x, 500, 5000), .5, loop=True)
def metal(d, fs, k): t = T(d); return sum(a * S(f, t) * np.exp(-t * k * (1 + f / 2500)) for f, a in fs)
for i in range(3): t = T(.9); save(f"Carpma{i + 1}", 1.6 * band(N(len(t)), 60, 420) * np.exp(-t * 14) * 3 + band(N(len(t)), 500, 5000) * np.exp(-t * 17) + .55 * metal(.9, [(rng.uniform(180, 2600), rng.uniform(.3, 1)) for _ in range(11)], 9) / 4 + .5 * band(N(len(t)) * (rng.random(len(t)) > .992), 1800, 9000) * np.exp(-np.maximum(t - .05, 0) * 7) * 5, .85)
t = T(.42); save("Kapi", 2.4 * band(N(len(t)), 60, 260) * np.exp(-t * 32) * 4 + metal(.42, [(240, .5), (610, .25), (1450, .15)], 26) + .8 * band(N(len(t)), 900, 4500) * (np.exp(-t * 130) + .5 * np.exp(-np.maximum(t - .045, 0) * 130) * (t > .045)), .7)
t = T(.3); save("KapiAc", band(N(len(t)), 900, 5000) * np.exp(-t * 90) + .7 * band(N(len(t)), 300, 1600) * np.exp(-((t - .1) / .05) ** 2) * .5 + .5 * S(320, t) * np.exp(-t * 60), .45)
t = T(1.1); g = np.minimum(1, t / .04) * (1 - np.clip((t - .75) / .3, 0, 1)); save("HavaliKapi", band(N(len(t)), 1500, 9000) * g * (.6 + .4 * np.exp(-t * 4)) + 1.2 * band(N(len(t)), 80, 400) * (np.exp(-t * 40) + np.exp(-np.maximum(t - .8, 0) * 40) * (t > .8)) * 2, .55)
t = T(.95); d = np.abs(S(5.2, t)) ** .6; save("Mars", (np.tanh(2 * (S(118, t) + .6 * S(236, t) + .4 * S(590, t))) * .6 + band(N(len(t)), 300, 2500)) * (.45 + .55 * d) * np.minimum(1, (0.95 - t) / .06), .5)
t = T(1.0); x = np.where((t * 2) % 1 < .5, S(1250, t), S(1650, t)); save("Alarm", np.tanh(2.5 * x) + .3 * np.sin(2 * np.pi * 3300 * t), .5, loop=True)
t = T(2.6); save("Patlama", np.tanh(3.0 * (band(N(len(t)), 25, 180) * np.exp(-t * 2.6) * 6 + band(N(len(t)), 180, 2500) * np.exp(-t * 6) * 1.5 + 1.2 * np.sin(2 * np.pi * (38 * t + 9 * (1 - np.exp(-t * 12)))) * np.exp(-t * 4))) + .35 * band(N(len(t)) * (rng.random(len(t)) > .997), 600, 6000) * np.exp(-t * 1.6) * 6, .95)
save("Cam", (lambda t: sum(rng.uniform(.3, 1) * S(rng.uniform(2200, 8200), np.maximum(t - o, 0)) * np.exp(-np.maximum(t - o, 0) * rng.uniform(18, 60)) * (t > o) for o in rng.uniform(0, .25, 26)) + 2.5 * band(N(len(t)), 2500, 11000) * np.exp(-t * 26))(T(.7)), .6)
print("sesler", len(os.listdir(out)))
