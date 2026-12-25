"""BMW'lerin içinden gelen müzik: üç özgün döngü, hepsi bu betikte üretilir (örnek, kayıt ya da hazır ezgi yok). Yalnız numpy.
    python ArtSource/bmw/muzik.py     Assets/KAOS/Features/Bmw/Audio/Muzik{1,2,3}.wav
Bas küçük hoparlörde de duyulsun diye doyurulur (üst harmonikler), uzaktan boğuk duyulması oyunda süzgeçle yapılır."""
import os, wave
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); CIK = os.path.join(D, "../../Assets/KAOS/Features/Bmw/Audio"); SR = 32000
rnd = np.random.default_rng(7)
nota = lambda n: 440.0 * 2 ** ((n - 69) / 12)   # MIDI numarası -> Hz
def t(s): return np.arange(int(s * SR)) / SR
def zarf(n, atak=.003, dus=None):
    e = np.ones(n); a = max(1, int(atak * SR)); e[:a] *= np.linspace(0, 1, a); b = min(n, int(.006 * SR)); e[-b:] *= np.linspace(1, 0, b)
    return e * np.exp(-np.arange(n) / (dus * SR)) if dus else e
def suz(x, alt=None, ust=None):
    """Keskin olmayan, frekans uzayında süzgeç."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    if ust: X *= 1 / np.sqrt(1 + (f / ust) ** 4)
    if alt: X *= 1 - 1 / np.sqrt(1 + (f / alt) ** 4)
    return np.fft.irfft(X, len(x))
def gurultu(s): return rnd.uniform(-1, 1, int(s * SR))

def davul(s=.34):
    x = t(s); f = 48 + 120 * np.exp(-x * 38); v = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 8)
    v[:160] += gurultu(.005) * .5; return np.tanh(v * 2.2) * zarf(len(x), .001)
def alkis():
    n = gurultu(.22); e = np.zeros(len(n))
    for gec in (0, .011, .023): k = int(gec * SR); e[k:] += np.exp(-np.arange(len(n) - k) / (.012 * SR))
    e += .5 * np.exp(-np.arange(len(n)) / (.07 * SR)); return suz(n * e, 900, 6500) * .9
def zil(dus=.025, s=.09): return suz(gurultu(s), 6500) * zarf(int(s * SR), .001, dus)
def bas(n, s, kay=None):
    """808: kayan perdeli, doyurulmuş sinüs."""
    x = t(s); f = np.full(len(x), nota(n))
    if kay is not None: f = nota(n) * (nota(kay) / nota(n)) ** np.clip((x - s * .55) / (s * .35), 0, 1)
    ph = 2 * np.pi * np.cumsum(f) / SR; v = np.sin(ph) + .18 * np.sin(2 * ph)
    return np.tanh(v * np.exp(-x * 1.6) * 3.2) * zarf(len(x), .004)
def kare(f, x): return np.sign(np.sin(2 * np.pi * f * x))
def cingirak(n, s=.22):
    x = t(s); v = kare(nota(n), x) + .8 * kare(nota(n) * 1.48, x); return suz(v, 500, 5500) * zarf(len(x), .001, .07) * .5
def testere(n, s, titre=0.0, acik=3500):
    x = t(s); f = nota(n) * (1 + titre * np.sin(2 * np.pi * 5.5 * x) * np.clip(x * 5, 0, 1)); ph = np.cumsum(f) / SR
    v = sum(2 * ((ph * k + o) % 1) - 1 for k, o in ((1, 0), (1.006, .3), (.994, .6))) / 3; return suz(v, 180, acik) * zarf(len(x), .012)
def dum(): x = t(.28); return np.sin(2 * np.pi * np.cumsum(95 + 70 * np.exp(-x * 30)) / SR) * np.exp(-x * 11) * zarf(len(x), .001) + suz(gurultu(.28), 100, 700) * zarf(len(x), .001, .03)
def tek(g=1.0): x = t(.12); return (np.sin(2 * np.pi * 640 * x) * .4 + suz(gurultu(.12), 2200, 7000)) * zarf(len(x), .001, .022) * g

class Parca:
    def __init__(s, bpm, olcu):
        s.vurus = 60 / bpm; s.n = int(round(olcu * 4 * s.vurus * SR)); s.olcu = olcu; s.kanal = {}
    def koy(s, ad, v, vurus, g=1.0):
        """vurus: baştan kaçıncı vuruşta. Döngünün sonundan taşan kuyruk başa sarılır."""
        k = s.kanal.setdefault(ad, np.zeros(s.n)); i = int(round(vurus * s.vurus * SR)) % s.n; m = min(len(v), s.n - i)
        k[i:i + m] += v[:m] * g
        if m < len(v): k[:len(v) - m] += v[m:] * g
    def yaz(s, ad, duzey, kis=("bas", "ezgi", "vurgu")):
        # davul vurunca ötekiler çekilir (pompalama)
        d = s.kanal.get("davul", np.zeros(s.n)); e = np.abs(d)
        for i in range(1, 4): e = np.maximum(e, np.roll(np.abs(d), i * 320) * (1 - i * .25))
        pompa = 1 - .55 * np.clip(np.convolve(e, np.ones(800) / 800, "same") * 3, 0, 1)
        x = sum(v * duzey[k] * (pompa if k in kis else 1) for k, v in s.kanal.items())
        x = np.tanh(x / np.percentile(np.abs(x), 99.5) * .95); x /= np.abs(x).max() / .95
        os.makedirs(CIK, exist_ok=True)
        with wave.open(os.path.join(CIK, ad), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
        print(ad, f"{s.n / SR:.1f} s, rms {20 * np.log10(np.sqrt((x * x).mean())):.1f} dB")

# 1) sürüş fonkı: 130 bpm, çıngırak ezgisi, kayan 808 (fa diyez minör)
p = Parca(130, 16); K, C = davul(), alkis()
ezgi = [(0, 78), (.75, 78), (1.5, 81), (2, 78), (2.75, 76), (3.5, 73), (4, 78), (4.75, 78), (5.5, 83), (6, 81), (6.75, 76), (7.5, 73)]
kok = [30, 30, 26, 28]
for o in range(p.olcu):
    b = o * 4; dolu = o >= 2
    for v in (0, 1.75, 2.5): p.koy("davul", K, b + v)
    p.koy("vurgu", C, b + 1); p.koy("vurgu", C, b + 3)
    for i in range(8): p.koy("zil", zil(), b + i * .5, .5 + .5 * (i % 2))
    if o % 4 == 3:
        for i in range(6): p.koy("zil", zil(.012, .05), b + 3 + i / 6, .7)
    r = kok[o % 4]
    for v, s, k in ((0, 1.6, None), (1.75, .7, None), (2.5, 1.4, r + 12 if o % 4 == 3 else None)): p.koy("bas", bas(r, s * p.vurus, k), b + v)
    if o % 2 == 0:
        for v, n in ezgi:
            if dolu or v < 4: p.koy("ezgi", cingirak(n - (2 if o % 8 >= 6 and v >= 4 else 0)), b + v)
p.yaz("Muzik1.wav", dict(davul=.9, vurgu=.55, zil=.22, bas=.72, ezgi=.36))

# 2) oryantal bas: 100 bpm, maksum darbuka, hicaz (re) ezgisi, ağır 808
p = Parca(100, 12); K = davul(.4)
HICAZ = [62, 63, 66, 67, 69, 70, 72, 74, 75, 78]
cumle = [[(0, 4, .75), (.75, 5, .25), (1, 4, .5), (1.5, 3, .5), (2, 2, 1), (3, 1, .5), (3.5, 2, .5)], [(0, 3, .5), (.5, 4, .5), (1, 3, .5), (1.5, 2, .5), (2, 1, .5), (2.5, 0, 1.5)],
         [(0, 7, .75), (.75, 8, .25), (1, 7, .5), (1.5, 6, .5), (2, 5, .5), (2.5, 4, .5), (3, 5, 1)], [(0, 4, .25), (.25, 5, .25), (.5, 4, .25), (.75, 3, .25), (1, 2, .5), (1.5, 1, .5), (2, 0, 2)]]
for o in range(p.olcu):
    b = o * 4
    for v in (0, 2): p.koy("davul", K, b + v)
    if o >= 4: p.koy("davul", K, b + 2.75, .7)
    for v, tur in ((0, "D"), (.5, "T"), (1.5, "T"), (2, "D"), (3, "T")): p.koy("darbuka", dum() if tur == "D" else tek(), b + v, 1.0)
    for v in (.25, .75, 1, 1.25, 1.75, 2.25, 2.5, 2.75, 3.25, 3.5, 3.75): p.koy("darbuka", tek(.35), b + v)
    p.koy("vurgu", alkis(), b + 1, .7); p.koy("vurgu", alkis(), b + 3)
    for v, s, n in ((0, 1.5, 26), (1.5, .5, 26), (2, 1.25, 26), (3.25, .75, 27 if o % 4 == 3 else 31 if o % 4 == 1 else 26)): p.koy("bas", bas(n, s * p.vurus), b + v)
    if o >= 2:
        for v, n, s in cumle[o % 4]: p.koy("ezgi", testere(HICAZ[n] + (12 if o >= 8 and o % 4 < 2 else 0), s * p.vurus * .96, .012, 4200), b + v)
p.yaz("Muzik2.wav", dict(davul=.85, darbuka=.55, vurgu=.3, bas=.7, ezgi=.4))

# 3) kulüp: 126 bpm dört dörtlük, ters vuruşta bas, kısa akorlar (la minör)
p = Parca(126, 16); K = davul(.3)
akor = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]; kok = [33, 29, 36, 31]
for o in range(p.olcu):
    b = o * 4; i = (o // 2) % 4
    for v in range(4):
        p.koy("davul", K, b + v); p.koy("bas", bas(kok[i], .42 * p.vurus), b + v + .5)
        p.koy("zil", zil(.07, .2), b + v + .5, .8)
        for q in (.25, .75): p.koy("zil", zil(.015, .05), b + v + q, .45)
    p.koy("vurgu", alkis(), b + 1); p.koy("vurgu", alkis(), b + 3)
    for v in (.75, 1.5, 2.75, 3.5):
        for n in akor[i]: p.koy("ezgi", testere(n + 12, .2, 0, 2600) * zarf(int(.2 * SR), .002, .09), b + v, .5)
    if o % 8 >= 4:
        for j, v in enumerate((0, .5, 1.25, 2, 2.75, 3.25)): p.koy("ezgi", testere(akor[i][(j * 2) % 3] + 24, .16, 0, 5200) * zarf(int(.16 * SR), .002, .06), b + v, .55)
p.yaz("Muzik3.wav", dict(davul=.95, vurgu=.45, zil=.2, bas=.7, ezgi=.55))
