"""Soygun sesleri, hepsi hesapla üretilir. python sesler.py <klasör>"""
import sys, wave, numpy as np
K, F = sys.argv[1], 32000; r = np.random.default_rng(3); t_ = lambda s: np.arange(int(s * F)) / F
def yaz(ad, a, g=.8):
    a = a / np.abs(a).max() * g; w = wave.open(f"{K}/{ad}.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes((a * 32767).astype("<i2").tobytes()); w.close()
def suz(a, lo, hi): A = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / F); A[(f < lo) | (f > hi)] = 0; return np.fft.irfft(A, len(a))
def tik(s, f, son, sert=1): t = t_(s); return (np.sin(6.2832 * f * t) * .6 + suz(r.normal(size=len(t)), f * .6, f * 3) * sert) * np.exp(-t / son)
def diz(sure, L): a = np.zeros(int(sure * F)); [a.__setitem__(slice(int(b * F), int(b * F) + len(x)), a[int(b * F):int(b * F) + len(x)] + x[:len(a) - int(b * F)] * g) for b, x, g in L]; return a
t = t_(2.0); f = np.where((t % 1) < .5, 860, 640); faz = np.cumsum(f) / F * 6.2832; yaz("Alarm", np.tanh(np.sin(faz) * 2.5) + .3 * np.sin(faz * 3), .6)
t = t_(.7); d = (np.sin(6.2832 * 24 * t) > .2) * 1.0; yaz("Sok", suz(r.normal(size=len(t)), 1500, 9000) * d * np.exp(-t / .35) + .5 * np.sign(np.sin(6.2832 * 110 * t)) * d * np.exp(-t / .3))
t = t_(2.0); m = np.sin(6.2832 * 92 * t) + .7 * np.sign(np.sin(6.2832 * 184 * t)) + .4 * np.sin(6.2832 * 1240 * t + 3 * np.sin(6.2832 * 23 * t)); yaz("Matkap", m * (.85 + .15 * np.sin(6.2832 * 3 * t)) + suz(r.normal(size=len(t)), 1800, 7000) * .8, .55)
yaz("Maymuncuk", diz(1.0, [(b, tik(.05, q, .008), g) for b, q, g in ((.05, 3100, .7), (.21, 2600, .5), (.38, 3400, .8), (.52, 2900, .5), (.7, 2500, 1), (.86, 3300, .6))]), .5)
yaz("KilitAc", diz(.5, [(.0, tik(.09, 1300, .02), .7), (.12, tik(.25, 420, .05), 1)])); yaz("Kilitle", diz(.5, [(.0, tik(.2, 380, .05), 1), (.1, tik(.09, 1500, .02), .6)]))
yaz("Kelepce", diz(.7, [(.05 * i, tik(.04, 2800 + 90 * i, .007), .5 + .05 * i) for i in range(8)] + [(.45, tik(.2, 1500, .04), 1.3)]))
yaz("Para", diz(.9, [(b, np.sin(6.2832 * q * t_(.6)) * np.exp(-t_(.6) / .16) + .5 * np.sin(6.2832 * q * 2.76 * t_(.6)) * np.exp(-t_(.6) / .07), 1) for b, q in ((0, 1568), (.09, 2093), (.18, 2637))]))
yaz("Birak", diz(.4, [(0, tik(.3, 95, .06, .8), 1), (.05, tik(.1, 300, .02), .4)])); yaz("Kirilma", diz(.9, [(r.random() * .35, tik(.25, r.uniform(2200, 6000), .03 + r.random() * .05, .3), r.random()) for _ in range(34)]))
yaz("Lastik", diz(1.1, [(0, tik(.2, 130, .04, 2), 1.4), (.04, suz(r.normal(size=int(F * 1.0)), 900, 6000) * np.exp(-t_(1.0) / .3), .35)])); yaz("Fark", diz(.45, [(0, np.sin(6.2832 * 740 * t_(.12)) * np.hanning(len(t_(.12))), 1), (.13, np.sin(6.2832 * 1110 * t_(.2)) * np.hanning(len(t_(.2))), 1)]), .5)
yaz("Telsiz", diz(.8, [(0, suz(r.normal(size=int(F * .6)), 500, 2600) * (np.repeat(r.random(30), int(F * .02))[:int(F * .6)] > .35), .5), (.62, np.sin(6.2832 * 1400 * t_(.1)), .5)]), .5)
