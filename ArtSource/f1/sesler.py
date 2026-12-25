"""ESKİ: oyundaki F1 sesi artık kayıttan gelir (ArtSource/arac/motor_kayit.py), bunu çalıştırırsan üstüne yazar.
F1 motor sesi, tamamı kodla üretilir (V6 turbo). Yöntem ArtSource/arac/sesler.py ile aynı.
Çalıştır: python ArtSource/f1/sesler.py Assets/KAOS/Features/F1/Audio"""
import sys, os, wave, numpy as np
out = sys.argv[1]; os.makedirs(out, exist_ok=True); R = 32000; rng = np.random.default_rng(3)
def suz(x, g): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(f * g(q), len(x))
band = lambda x, lo, hi, w=1.5: suz(x, lambda q: 1 / (1 + (lo / np.maximum(q, 1)) ** (2 * w)) / (1 + (q / hi) ** (2 * w)))
tin = lambda x, fs: suz(x, lambda q: sum(a / (1 + ((q - c) / b) ** 2) for c, b, a in fs))
DEVIR, SIL, SURE = 6000, 6, 2.0
cev = DEVIR / 120; n = round(SURE * cev); L = int(R * n / cev); x = np.zeros(L); w = rng.uniform(.88, 1.08, SIL); ofs = [i / SIL + (.012 if i % 2 else 0) for i in range(SIL)]
for c in range(n):   # her çevrimde altı ateşleme, tam çevrim sayısı kadar: dikişsiz döner
    for i, o in enumerate(ofs):
        k = int((c + o) / cev * R + rng.normal(0, 1.5)); m = int(R * .006); t = np.arange(m) / R
        p = np.exp(-t * 900) * (1 - np.exp(-t * 14000)) * w[i] * rng.uniform(.94, 1.05) + .10 * rng.uniform(-1, 1, m) * np.exp(-t * 1100); np.add.at(x, (k + np.arange(m)) % L, p)
x -= x.mean(); y = tin(x, [(150, 60, .5), (300, 90, 1), (600, 150, .9), (900, 200, .6), (1500, 450, .5), (2700, 700, .28), (4600, 1400, .12)]); y = np.tanh(y / np.abs(y).max() * 3.6)
t = np.arange(L) / R; tam = lambda f: round(f * L / R) * R / L   # döngüye tam sığan frekans
y += .05 * np.sin(2 * np.pi * tam(3100) * t) + .035 * np.sin(2 * np.pi * tam(4650) * t) + .05 * band(rng.uniform(-1, 1, L), 1800, 6500)   # turbo ıslığı
y = band(y, 90, 9000, 1); y = y / np.abs(y).max() * .7
with wave.open(os.path.join(out, "MotorF1.wav"), "wb") as f: f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((y * 32767).astype("<i2").tobytes())
s = np.abs(np.fft.rfft(y)); q = np.fft.rfftfreq(L, 1 / R); print("MotorF1", round(L / R, 2), "sn, en güçlü frekanslar", q[np.argsort(s)[-6:]].round(), "rms", round(float(np.sqrt((y ** 2).mean())), 3), "dikiş", round(float(abs(y[0] - y[-1])), 3))
