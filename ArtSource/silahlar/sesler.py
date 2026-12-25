"""Yeni silahların sesleri: patlama basıncı, gövde, kuyruk ve mekanik tıkırtılar kodla üretilir. python sesler.py <Audio klasörü>"""
import sys, wave, numpy as np
H = 44100; rg = np.random.default_rng(7); D = sys.argv[1]
def t(s): return np.arange(int(H * s)) / H
def suz(x, lo=0, hi=1e9, k=1.0):
    f = np.fft.rfftfreq(len(x), 1 / H); g = 1 / np.sqrt(1 + (f / hi) ** (4 * k)) * (1 if lo == 0 else 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** (4 * k))); return np.fft.irfft(np.fft.rfft(x) * g, len(x))
def gur(s, lo=0, hi=1e9): return suz(rg.standard_normal(int(H * s)), lo, hi)
def koy(a, b, sn, g=1.0):
    i = int(sn * H); n = min(len(b), len(a) - i); a[i:i + n] += g * b[:n]; return a
def norm(x): return x / max(1e-9, np.abs(x).max())
def yanki(x, sure, parlak, oran):
    """Açık alan yankısı: seyrek ilk yansımalar + kararan kuyruk."""
    k = gur(sure, 60, parlak) * np.exp(-t(sure) * 5.5 / sure); k[:int(.012 * H)] = 0
    for d in rg.uniform(.03, .35 * sure, 9): k[int(d * H)] += rg.uniform(6, 16) * np.exp(-d * 4 / sure)
    n = len(x) + len(k); y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(k, n), n); z = np.zeros(n); z[:len(x)] = x; return z + oran * norm(y) * np.abs(x).max()
def atis(sert, govde, sure, parlak, ykuyruk, oran):
    q = t(sure); x = np.zeros(len(q)); s = t(.0032); koy(x, np.sin(np.pi * s / .0016) * np.exp(-s * 500), 0, sert)              # şok dalgası
    x += norm(gur(sure, 700, parlak)) * np.exp(-q * 48) * .9; x += norm(gur(sure, 90, 900)) * np.exp(-q * 17) * .8
    f = govde * (1 + 1.8 * np.exp(-q * 38)); x += np.sin(2 * np.pi * np.cumsum(f) / H) * np.exp(-q * 13) * 1.1
    return norm(np.tanh(yanki(np.tanh(x * 1.7), ykuyruk, parlak * .35, oran) * 1.3))
def tik(fr, sonme, g=1.0, s=.12):
    q = t(s); x = sum(a * np.sin(2 * np.pi * f * q + rg.uniform(0, 6)) * np.exp(-q * sonme * (1 + i * .35)) for i, (f, a) in enumerate(fr)); return g * (x + norm(gur(s, 1500, 9000)) * np.exp(-q * 260) * 1.2)
def surtme(s, lo, hi, g): q = t(s) / s; return g * norm(gur(s, lo, hi)) * np.sin(np.pi * q) ** .7 * (1 + .35 * np.sin(2 * np.pi * 34 * t(s)))
CELIK = [(1850, .5), (2930, .4), (4400, .3), (6100, .2)]; AGIR = [(620, .7), (1240, .5), (2210, .35), (3700, .2)]
def yaz(ad, x, tepe=.92):
    if ad in ("Nisanci", "Cifte", "Mekanizma", "NisanciDoldur", "CifteDoldur", "BombaPatla"): return   # bunlar gerçek kayıttan: gercek_sesler.py
    x = norm(x) * tepe; k = int(.012 * H); x[-k:] *= np.linspace(1, 0, k)
    with wave.open(f"{D}/{ad}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(H); w.writeframes((x * 32767).astype("<i2").tobytes())
    print(ad, round(len(x) / H, 2), "sn")
yaz("Nisanci", atis(2.6, 62, .5, 9500, 2.4, .62)); yaz("Cifte", atis(1.7, 46, .55, 6000, 1.7, .55))
m = np.zeros(int(.86 * H)); koy(m, tik(CELIK, 60, .7), .02); koy(m, surtme(.13, 900, 6000, .30), .08); koy(m, tik(AGIR, 46, .9), .22); koy(m, surtme(.14, 900, 6000, .30), .42); koy(m, tik(AGIR, 55, .8), .56); koy(m, tik(CELIK, 70, .9), .68); yaz("Mekanizma", m, .7)
m = np.zeros(int(1.75 * H)); koy(m, tik(CELIK, 60, .7), .02); koy(m, surtme(.13, 900, 6000, .3), .08); koy(m, tik(AGIR, 46, .8), .22)
for i in range(5): koy(m, tik([(2400, .5), (3900, .4), (5300, .3)], 75, .55 + .08 * (i % 2)), .42 + i * .17); koy(m, surtme(.06, 1500, 7000, .14), .37 + i * .17)
koy(m, surtme(.13, 900, 6000, .3), 1.34); koy(m, tik(AGIR, 55, .8), 1.47); koy(m, tik(CELIK, 70, .9), 1.58); yaz("NisanciDoldur", m, .7)
m = np.zeros(int(1.6 * H)); koy(m, tik(AGIR, 40, .9), .04); koy(m, surtme(.10, 500, 3500, .2), .08); koy(m, tik([(3300, .5), (5200, .5), (7400, .3)], 24, .35, .4), .42); koy(m, tik([(3600, .5), (5600, .5), (7900, .3)], 24, .3, .4), .50)
koy(m, tik([(900, .5), (1900, .4)], 80, .6), .78); koy(m, tik([(980, .5), (2050, .4)], 80, .6), .98); koy(m, tik(AGIR, 36, 1.3, .2), 1.32); koy(m, norm(gur(.08, 80, 500)) * np.exp(-t(.08) * 60) * .8, 1.32); yaz("CifteDoldur", m, .75)
def savur(s, lo, hi, tepe=.45, g=1.0):
    q = t(s) / s; z = np.exp(-((q - tepe) / .17) ** 2); a = norm(gur(s, lo, hi)); b = norm(gur(s, lo * 2, hi * 1.8)); return g * (a * z * (1 - z * .4) + b * z ** 3 * .8)
x = savur(.34, 900, 4200); q = t(.34); x += np.sin(2 * np.pi * (3100 + 500 * q) * q) * np.exp(-((q / .34 - .5) / .16) ** 2) * .07; yaz("KatanaSavur", x, .55); yaz("BalyozSavur", savur(.6, 110, 900, .5), .7)
q = t(.55); x = norm(gur(.55, 1400, 9000)) * np.exp(-q * 45) + norm(gur(.55, 120, 700)) * np.exp(-q * 30) * .9 + sum(a * np.sin(2 * np.pi * f * q) for f, a in ((2760, .16), (4130, .12), (6650, .07))) * np.exp(-q * 9); yaz("KatanaVurus", x, .8)
q = t(.9); f = 48 * (1 + 2.2 * np.exp(-q * 45)); x = np.sin(2 * np.pi * np.cumsum(f) / H) * np.exp(-q * 9) * 1.3 + norm(gur(.9, 200, 2600)) * np.exp(-q * 38) + sum(a * np.sin(2 * np.pi * f * q) for f, a in ((410, .3), (893, .2), (1570, .12))) * np.exp(-q * 14); yaz("BalyozVurus", np.tanh(x * 1.5), .92)
m = np.zeros(int(.42 * H)); koy(m, tik([(2900, .6), (4700, .5), (6900, .3)], 50, .7), .01); koy(m, surtme(.12, 1200, 7000, .3), .08); koy(m, savur(.22, 500, 2600), .18, .6); yaz("BombaAt", m, .6)
q = t(.16); yaz("BombaSek", np.sin(2 * np.pi * 390 * q) * np.exp(-q * 50) + tik([(780, .6), (1430, .4), (2600, .3)], 42, .7, .16), .6)
def pat():
    q = t(.9); x = np.zeros(len(q)); s = t(.004); koy(x, np.sin(np.pi * s / .002) * np.exp(-s * 380), 0, 2.6); x += norm(gur(.9, 250, 5200)) * np.exp(-q * 20); x += norm(gur(.9, 40, 420)) * np.exp(-q * 7) * 1.2; f = 34 * (1 + 2.4 * np.exp(-q * 22)); x += np.sin(2 * np.pi * np.cumsum(f) / H) * np.exp(-q * 5.5) * 1.5; return norm(np.tanh(yanki(np.tanh(x * 1.8), 3.0, 1500, .5) * 1.4))
yaz("BombaPatla", pat(), .95)
