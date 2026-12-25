"""618'deki kadının sesi: hazır kayıt yok, tamamen kodla (kaynak-süzgeç, formant) üretilir; telifi yoktur.
Çalıştır: <blender python> ArtSource/oda618/ses.py <çıktı klasörü>. Yanına ağız açıklığı da basar (saniyede 25 değer, 0-9)."""
import sys, os, wave, math, numpy as np
R = 44100; r = np.random.default_rng(7)
# ses: F1, F2, F3, sesli şiddeti, gürültü (alt, üst, şiddet), ağız açıklığı
S = {"a": (850, 1350, 2800, 1.0, None, 9), "e": (600, 2100, 2850, .95, None, 7), "i": (320, 2650, 3200, .80, None, 3), "ı": (430, 1550, 2700, .80, None, 3),
     "m": (290, 1200, 2450, .42, None, 0), "n": (290, 1650, 2650, .42, None, 2), "l": (380, 1300, 2900, .55, None, 4), "y": (300, 2500, 3100, .60, None, 3), "d": (300, 1700, 2650, .12, None, 2),
     "r": (450, 1550, 2400, .65, None, 4), "t": (400, 1800, 2800, 0, None, 2), "T": (400, 1800, 2800, 0, (3200, 8500, .30), 3), "k": (350, 1900, 2600, 0, None, 2), "K": (350, 1900, 2600, 0, (1500, 3600, .34), 3),
     "ş": (320, 1900, 2600, 0, (2300, 6500, .30), 3), "-": (500, 1500, 2600, 0, None, 1)}
def pasbant(x, lo, hi):
    f = np.fft.rfft(x); q = np.maximum(np.fft.rfftfreq(len(x), 1 / R), 1); return np.fft.irfft(f / np.sqrt(1 + (lo / q) ** 4) / np.sqrt(1 + (q / hi) ** 4), len(x))
def soyle(sesler, perde):
    """sesler: (harf, süre sn). perde: (zaman sn, Hz) kırık çizgisi."""
    n = int(R * sum(d for _, d in sesler)); T = np.arange(n) / R
    F = np.zeros((3, n)); A = np.zeros(n); G = np.zeros(n); agiz = np.zeros(n); i = 0
    for h, d in sesler:
        m = int(R * d); j = min(n, i + m); s = S[h]; F[:, i:j] = np.array(s[:3], float)[:, None]; A[i:j] = s[3]; agiz[i:j] = s[5]
        if s[4]: G[i:j] += pasbant(r.normal(size=m), *s[4][:2])[:j - i] * s[4][2] * np.hanning(m)[:j - i] ** .5
        if h == "r": A[i:j] *= 1 - .75 * np.maximum(0, np.sin(math.tau * 26 * T[:j - i]))                            # titrek r
        i = j
    yumusat = lambda x, ms: np.convolve(x, np.hanning(int(R * ms)) / np.hanning(int(R * ms)).sum(), "same")
    F = np.stack([yumusat(np.pad(x, 2000, "edge"), .045)[2000:-2000] for x in F]); A = yumusat(A, .018)
    f0 = np.interp(T, *zip(*perde)) * (1 + .020 * np.sin(math.tau * 5.6 * T) * np.clip((T - .35) * 3, 0, 1) + .006 * np.interp(T, np.arange(0, T[-1] + .03, .025), r.normal(size=len(np.arange(0, T[-1] + .03, .025)))))
    faz = np.cumsum(f0) / R % 1
    # gırtlak darbesi (açılma, kapanma) ve soluk
    ac, kp = .42, .20
    g = np.where(faz < ac, .5 - .5 * np.cos(math.pi * faz / ac), np.where(faz < ac + kp, np.cos(math.pi / 2 * (faz - ac) / kp), 0))
    k = np.diff(g, prepend=0) * R / f0 / 4; k += pasbant(r.normal(size=n), 1500, 6000) * (.045 + .05 * g)
    x = k * A
    for no, (bw, sabit) in enumerate(((80, None), (110, None), (170, None), (260, 3900), (350, 4900))):      # art arda rezonans süzgeçleri
        y = np.zeros(n); y1 = y2 = 0.0
        fr = F[no] if sabit is None else np.full(n, float(sabit))
        C = -math.exp(-math.tau * bw / R); B = 2 * math.exp(-math.pi * bw / R) * np.cos(math.tau * fr / R); Aa = 1 - B - C
        xl, al, bl = x.tolist(), Aa.tolist(), B.tolist()
        for t in range(n): y1, y2 = al[t] * xl[t] + bl[t] * y1 + C * y2, y1; y[t] = y1
        x = y
    x = x / np.abs(x).max() + G * .55
    return x, agiz
def oda_yankisi(x):
    y = np.pad(x, (0, int(R * .25)))
    for gec, k in ((.017, .16), (.031, .11), (.047, .08), (.071, .05), (.103, .03)): d = int(R * gec); y[d:] += pasbant(y, 300, 4000)[:-d] * k
    return y
# "Meeerrtiiim!" uzun ve cilveli; ardından "Nerede kaldın yakışıklı?"
mert, a1 = soyle([("-", .03), ("m", .11), ("e", .52), ("r", .14), ("t", .05), ("T", .035), ("i", .80), ("m", .26), ("-", .06)],
                 [(0, 245), (.14, 262), (.45, 335), (.66, 300), (.90, 290), (1.05, 385), (1.45, 330), (1.80, 270), (2.0, 235)])
soru, a2 = soyle([("n", .07), ("e", .13), ("r", .05), ("e", .10), ("d", .05), ("e", .13), ("k", .045), ("K", .03), ("a", .15), ("l", .07), ("d", .045), ("ı", .10), ("n", .10), ("-", .14),
                  ("y", .08), ("a", .17), ("k", .045), ("K", .025), ("ı", .09), ("ş", .12), ("ı", .10), ("k", .045), ("K", .02), ("l", .08), ("ı", .42), ("-", .05)],
                 [(0, 285), (.15, 330), (.45, 270), (.75, 300), (1.05, 225), (1.20, 265), (1.40, 300), (1.75, 250), (2.0, 255), (2.2, 345), (2.5, 290)])
bosluk = int(R * .28)
x = oda_yankisi(np.concatenate([mert, np.zeros(bosluk), soru * .85])); a = np.concatenate([a1, np.zeros(bosluk), a2])
x = x / np.abs(x).max() * .89
with wave.open(os.path.join(sys.argv[1], "Mertim.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype(np.int16).tobytes())
print("AGIZ", "".join(str(int(round(a[i:i + R // 25].mean()))) for i in range(0, len(a), R // 25)))
print("SURE", len(x) / R, "soru baslar", (len(mert) + bosluk) / R)
