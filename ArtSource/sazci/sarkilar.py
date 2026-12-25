"""Sahnenin şarkıları: söz, ezgi ve çalgılar burada yazılır, ses tamamen kodla üretilir (hazır kayıt yoktur, telif yoktur).
Çalıştır: <blender python> ArtSource/sazci/sarkilar.py <çıktı klasörü> [yalnız bu numaralar, virgülle]
Her şarkı 120 vuruş, 44 ölçü, tam 88 saniyedir: dansın 8 saniyelik döngüsüne oturur. Yanına ağız açıklığı da yazılır (saniyede 25 değer, 0-9)."""
import sys, os, wave, math, numpy as np
out = sys.argv[1]; R = 44100; S8 = .25; N = 88 * R; os.makedirs(out, exist_ok=True)

MAKAM = {"hicaz": (0, 1, 4, 5, 7, 8, 10), "huseyni": (0, 1.6, 3, 5, 7, 8.6, 10), "kurdi": (0, 1, 3, 5, 7, 8, 10), "nihavent": (0, 2, 3, 5, 7, 8, 10), "karcigar": (0, 1.6, 3, 5, 6, 9, 10)}
# ad, makam, karar sesi (Hz), söz ritmi (8 hece, sekizlik; toplam 16), nakarat ritmi, darbuka kalıbı, ara saz (iki ölçülük iki cümle), kıta ezgisi (4 dize), nakarat ezgisi, sözler (kıta, nakarat, kıta)
SARKI = [
 ("Vista Işıkları", "hicaz", 196.0, (1, 1, 2, 1, 1, 2, 2, 6), (2, 1, 1, 2, 2, 2, 2, 4), 0,
  ("4 4 5 4 3 4 2 3 4 3 2 1 2 1 0 0", "7 7 6 5 4 5 4 3 2 3 2 1 0 1 0 0"), ("0 2 3 4 4 5 4 4", "4 5 4 3 4 3 2 2", "2 3 4 3 2 3 2 1", "2 2 1 1 0 1 0 0"), ("7 7 7 6 5 6 5 4", "4 5 6 5 4 5 4 3", "4 4 3 2 3 4 3 2", "2 3 2 1 2 1 0 0"),
  "akşam oldu ışık yandı/saz çalındı gönül kandı/masa masa gezdi gözüm/ben oturdum dünya döndü", "döndür sazım döndür beni/sabaha dek güldür beni/vista altı dolup taşar/bu gecede öldür beni", "perde indi kadeh doldu/yarın dedik sabah oldu/cebimdeki son çip bile/senin için çiçek oldu"),
 ("Dört Kangal", "huseyni", 220.0, (2, 1, 1, 2, 2, 1, 1, 6), (1, 1, 1, 1, 2, 2, 2, 6), 1,
  ("4 4 4 5 6 5 4 4 3 4 5 4 3 2 1 0", "0 1 2 3 4 3 2 3 4 4 3 2 1 2 1 0"), ("4 4 5 4 3 4 3 2", "2 3 4 3 2 3 2 1", "4 4 5 4 3 4 3 2", "1 2 3 2 1 1 0 0"), ("7 7 6 6 5 6 5 4", "4 5 6 5 4 4 3 4", "7 7 6 6 5 6 5 4", "3 4 3 2 1 2 1 0"),
  "ekor önü dört kangal var/dördü birden beni kovar/koştum koştum yetişemem/arabama bineyim yar", "havla kangal havla dursun/yar kapıyı bana kursun/kaçtım geldim masa başı/sazcı bize hava vursun", "tasması var dikenlidir/bakışları yeminlidir/dişi keskin yüreği mert/sivas eli kökenlidir"),
 ("Kırmızıya Bastım", "kurdi", 207.65, (1, 1, 2, 2, 1, 1, 2, 6), (1, 1, 2, 1, 1, 2, 2, 6), 0,
  ("4 3 4 5 4 3 2 3 4 4 3 2 1 2 1 0", "7 6 5 6 5 4 5 4 3 4 3 2 1 2 1 0"), ("2 2 3 4 4 3 4 4", "4 5 4 3 4 3 2 2", "2 2 3 4 5 4 3 3", "3 2 1 2 1 1 0 0"), ("4 5 6 7 7 6 7 7", "7 6 5 6 5 4 5 4", "4 4 5 6 5 4 5 4", "3 4 3 2 1 2 1 0"),
  "kırmızıya bastım pulu/siyah geldi çıktı yolu/krupiyenin yüzü gülmez/benim cebim zaten dulu", "dön be rulet dön be güzel/şansım bana olsun özel/bir el daha bir el daha/bu masada herkes ezel", "sıfır dedim otuz geldi/kara bahtım yüzü deldi/tahsildarlar kapımdadır/param gitti neşem geldi"),
 ("Altın Araba", "nihavent", 196.0, (2, 2, 1, 1, 2, 2, 2, 4), (2, 1, 1, 2, 1, 1, 2, 6), 2,
  ("0 2 4 4 5 4 3 2 3 3 4 3 2 1 0 0", "7 7 6 5 4 4 5 4 3 4 3 2 1 2 1 0"), ("0 1 2 4 4 3 2 2", "3 3 4 5 4 3 2 2", "4 4 5 6 5 4 3 3", "3 4 3 2 1 2 1 0"), ("7 7 8 7 6 5 6 6", "5 5 6 5 4 3 4 4", "4 4 5 4 3 2 3 3", "2 3 2 1 2 1 0 0"),
  "altın araba parlıyor/şehir bizi alkışlıyor/direksiyonda ben varım yar/yan koltukta kim oturur", "bas gazına bas gazına/dayanamam ben nazına/sabah güneş doğmadan yar/yetişelim son sazına", "farlar yandı yollar bizim/bu gecede yıllar bizim/kemerini bağla güzel/ankaraya selam bizim"),
 ("Salamis Yolu", "karcigar", 220.0, (1, 1, 2, 1, 1, 2, 2, 6), (2, 2, 2, 1, 1, 2, 2, 4), 1,
  ("4 4 3 4 5 4 3 2 3 4 3 2 1 2 1 0", "2 3 4 5 6 5 4 3 4 3 2 1 2 1 0 0"), ("2 3 4 4 3 4 3 2", "3 4 3 2 3 2 1 1", "2 3 4 5 4 3 4 3", "2 3 2 1 1 1 0 0"), ("4 5 6 7 6 5 6 5", "4 5 4 3 4 3 2 3", "4 5 6 5 4 3 4 3", "2 3 2 1 2 1 0 0"),
  "salamisin yolu uzun/denizine vurdu gözüm/yar sahilde beni bekler/gelmez isem kırılsın dizim", "yol ver bana yol ver deniz/bu sevdada kalmaz bir iz/ay doğunca kumsal üstü/oynayalım ikimiz biz", "palmiyeler sıra sıra/düştüm yine ben yollara/bir su verin yanıyorum/derdim çoktur bin bir yara"),
 ("Vur Tezeneyi", "huseyni", 196.0, (1, 1, 1, 1, 2, 2, 2, 6), (1, 1, 2, 1, 1, 2, 2, 6), 2,
  ("7 7 6 7 6 5 4 5 6 5 4 3 4 3 2 1", "0 0 2 3 4 4 3 2 3 4 3 2 1 2 1 0"), ("4 4 4 5 6 5 4 4", "4 4 3 4 5 4 3 3", "3 3 2 3 4 3 2 2", "2 3 2 1 0 1 0 0"), ("7 8 7 6 5 6 7 7", "6 7 6 5 4 5 4 4", "5 6 5 4 3 4 3 3", "2 3 2 1 2 1 0 0"),
  "vur tezene inlesin saz/bu gecede olmasın naz/mikrofonu bana verin/söylüyorum az oluyor az", "vur ha sazcı vur ha vur ha/oynasınlar dura dura/tel kopmadan el yorulmaz/selam olsun ankaraya", "yedi telin yedi derdi/her birini bana verdi/ben çalarım o oynuyor/sahne bize yuva derdi"),
 ("Savur Eteğini", "hicaz", 220.0, (1, 1, 1, 1, 2, 2, 2, 6), (2, 1, 1, 2, 2, 2, 2, 4), 1,
  ("0 2 3 4 5 4 3 4 5 5 4 3 2 3 2 1", "4 5 4 3 2 3 2 1 2 3 2 1 0 1 0 0"), ("4 4 3 4 5 4 3 4", "3 3 2 3 4 3 2 2", "4 4 3 4 5 4 3 4", "2 3 2 1 0 1 0 0"), ("7 7 6 5 6 7 6 5", "5 6 5 4 5 4 3 4", "7 7 6 5 6 7 6 5", "3 4 3 2 1 1 0 0"),
  "kırmızıdır eteğinin/pulu parlar göbeğinin/salon durdu sana baktı/sonu yoktur hünerinin", "savur savur eteğini/duyur bize yüreğini/bir sağından bir solundan/çevir hadi bileğini", "altın dolmuş pullarına/alkış yağsın kollarına/oyna bize sabaha dek/gül dökelim yollarına"),
]
UNLU = "aeıioöuü"
FORMANT = dict(a=(730, 1230, 2550), e=(520, 1720, 2520), ı=(390, 1330, 2350), i=(300, 2120, 2850), o=(480, 860, 2450), ö=(440, 1420, 2300), u=(330, 800, 2350), ü=(310, 1680, 2250))
ACIK = dict(a=9, e=7, ı=4, i=3, o=7, ö=6, u=3, ü=3)
def hecele(dize):
    """Türkçe hece bölme: her hecede bir ünlü, ünlüden hemen önceki ünsüz onunla gider."""
    s = []
    for k in dize.split():
        yer = [i for i, c in enumerate(k) if c in UNLU]; bas = [0] + [y - 1 if k[y - 1] not in UNLU else y for y in yer[1:]] + [len(k)]; s += [k[a:b] for a, b in zip(bas[:-1], bas[1:])]
    return s
rng = np.random.default_rng(3)
def yumusak(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def suz(x, lo=0, hi=0, w=2):
    f = np.fft.rfft(x); q = np.maximum(np.fft.rfftfreq(len(x), 1 / R), 1); g = 1.0
    if lo: g = g / np.sqrt(1 + (lo / q) ** (2 * w))
    if hi: g = g / np.sqrt(1 + (q / hi) ** (2 * w))
    return np.fft.irfft(f * g, len(x))
def koy(b, i, x, k=1.0):
    i = int(i); a = max(0, -i); n = min(len(x), len(b) - i)
    if n > a: b[i + a:i + n] += x[a:n] * k

# ---------------------------------------------------------------- çalgılar
_tel = {}
def tel(f, sure, parlak=1.0):
    """Çift telli elektro bağlama: tezene sesi, hızlı sönen üst sesler, iki tel arasında küçük fark."""
    a = (round(f, 1), round(sure, 2), parlak)
    if a not in _tel:
        n = int(R * (sure + .12)); t = np.arange(n) / R; x = np.zeros(n)
        for d in (-1.6, 1.8):
            g = f * 2 ** (d / 1200)
            for k in range(1, min(34, int(9500 / g))): x += np.sin(math.tau * g * k * math.sqrt(1 + 3e-5 * k * k) * t + k * 1.7) * abs(math.sin(math.pi * k * .115)) / k ** .82 * np.exp(-t * (2.1 + .34 * k / parlak))
        v = suz(rng.normal(size=int(R * .012)), 1800, 6500); x[:len(v)] += v * 1.1 * np.linspace(1, 0, len(v)); x *= np.minimum(1, t / .0015) * yumusak(sure + .12, sure, t); _tel[a] = x
    return _tel[a]
def zurna(f, sure):
    """Org'un zurna sesi: ara sazda sazla atışır."""
    n = int(R * sure); t = np.arange(n) / R; h = f * (1 + .007 * np.sin(math.tau * 5.6 * t) * yumusak(.12, .3, t) - .03 * np.exp(-t / .025)); p = np.cumsum(h) * math.tau / R; x = 0
    for k in range(1, 22): q = f * k; x = x + np.sin(p * k) * (1 / (1 + ((q - 1150) / 420) ** 2) + .55 / (1 + ((q - 2900) / 700) ** 2) + .12) / k ** .25
    return x * np.minimum(1, t / .012) * yumusak(sure, sure - .04, t)
def _dum(): n = int(R * .34); t = np.arange(n) / R; return np.sin(math.tau * (78 * t + 58 * .035 * (1 - np.exp(-t / .035)))) * np.exp(-t / .095) + .25 * suz(rng.normal(size=n), 300, 1600) * np.exp(-t / .008)
def _tek(f=1900, s=.030): n = int(R * .16); t = np.arange(n) / R; return .8 * suz(rng.normal(size=n), 1500, 7500) * np.exp(-t / s) + .6 * np.sin(math.tau * f * t) * np.exp(-t / .020) + .35 * np.sin(math.tau * f * 1.59 * t) * np.exp(-t / .014)
def _alkis():
    n = int(R * .16); t = np.arange(n) / R; x = np.zeros(n)
    for d in (0, .009, .017, .026): x += np.where(t >= d, np.exp(-np.maximum(t - d, 0) / .018), 0) * rng.normal(size=n)
    return suz(x, 800, 3800) * .5
def _zil(): n = int(R * .09); t = np.arange(n) / R; return suz(rng.normal(size=n), 6500) * np.exp(-t / .022)
DUM, TEK, KA, ALKIS, ZIL = _dum(), _tek(), _tek(2500, .016) * .6, _alkis(), _zil()
# on altılık: D düm, T tek, k ka
DARBUKA = ("D.kkT.k.D.kkT.kk", "D.T.k.T.D.kkT.kk", "DkkTk.T.D.D.T.kk")
def bas(f, sure): n = int(R * sure); t = np.arange(n) / R; return np.tanh(1.7 * (np.sin(math.tau * f * t) + .35 * np.sin(math.tau * 2 * f * t) + .15 * np.sin(math.tau * 3 * f * t))) * np.minimum(1, t / .006) * np.exp(-t / .5) * yumusak(sure, sure - .02, t)

def soyle(notalar, kaydir=0.0, tohum=1):
    """Şarkıcı: gırtlak sesi ağız boşluğunun tepe noktalarından geçer. notalar: (başlangıç sn, süre, Hz, hece, önceki Hz)."""
    r = np.random.default_rng(tohum); hedef = np.zeros(N); guc = np.zeros(N); F = np.zeros((3, N)); hisirti = np.zeros(N); ses = np.zeros(N); T = np.arange(N) / R; agiz = np.zeros(88 * 25)
    for bas_, sure, f, hece, once in notalar:
        v = next(i for i, c in enumerate(hece) if c in UNLU); on, un, son = hece[:v], hece[v], hece[v + 1:]; a, b = int(bas_ * R), int((bas_ + sure) * R); t = np.arange(b - a) / R; n = b - a
        h = np.full(n, f) * (1 + (once / f - 1) * np.exp(-t / .028))
        if sure > .45: h = h * (1 + .058 * np.exp(-((t - .15) / .030) ** 2) - .045 * np.exp(-((t - .215) / .028) ** 2))                               # gırtlak nağmesi
        h = h * (1 + .0125 * np.sin(math.tau * 5.7 * t) * yumusak(.22, .5, t)) * 2 ** (kaydir / 1200); hedef[a:b] = h; e = np.ones(n) * (.86 + .14 * yumusak(0, .2, t)); fo = np.array(FORMANT[un], float)[:, None] * np.ones(n)
        k_on = min(.075, sure * .3); k_son = min(.07, sure * .25)
        def gecit(c, w):
            """Ünsüzün sesi kısması ve ağzın yerini değiştirmesi. w: 0..1 ünsüzün ağırlığı."""
            nonlocal e, fo
            if c in "mn": e = e * (1 - .55 * w); fo = fo * (1 - w) + np.array((260, 1150, 2300), float)[:, None] * w
            elif c in "lryvğ": e = e * (1 - (.35 if c in "lyğ" else .5) * w); fo = fo * (1 - .7 * w) + np.array((350, 1500 if c != "v" else 900, 2500), float)[:, None] * .7 * w
            elif c in "bdgcz": e = e * (1 - .85 * w)
            else: e = e * (1 - .97 * w)
        if on: gecit(on[-1], yumusak(k_on, k_on * .35, t))
        else: e = e * yumusak(0, .03, t)
        if son: gecit(son[0], yumusak(sure - k_son, sure - k_son * .4, t))
        if sure > .9: e = e * yumusak(sure, sure - .28, t)
        guc[a:b] = e; F[:, a:b] = fo
        for c, yer in ([(on[-1], a)] if on else []) + ([(son[0], b - int(k_son * R))] if son else []):
            if c in "sşzçcfhtkpj": lo, hi, d, g = {"s": (4500, 9500, .075, .30), "z": (4200, 9000, .06, .16), "ş": (2200, 6000, .08, .34), "ç": (2300, 6500, .06, .36), "c": (2000, 5500, .045, .22), "j": (2000, 5500, .06, .2), "f": (1500, 8000, .06, .10), "h": (600, 3000, .06, .12), "t": (3000, 8000, .022, .34), "k": (1300, 3600, .026, .34), "p": (500, 2500, .018, .28)}[c]; m = int(R * d); koy(hisirti, yer, suz(r.normal(size=m), lo, hi) * np.hanning(m), g)
        q = np.arange(88 * 25) / 25; i = (q >= bas_ - .02) & (q < bas_ + sure); s_ = (q[i] - bas_) / sure; agiz[i] = ACIK[un] * (.45 + .55 * np.sin(np.clip(s_ * 1.15 + .12, 0, 1) * math.pi) ** .6) * (1 if sure < .9 else np.clip((1 - s_) * 3.5, .25, 1)); 
        if on and on[-1] in "mbp": agiz[np.clip(int(bas_ * 25), 0, len(agiz) - 1)] = 0
    var = guc > 0; idx = np.maximum.accumulate(np.where(var, np.arange(N), 0)); hedef = np.where(hedef > 0, hedef, hedef[idx]); hedef[hedef <= 0] = 200; k = int(R * .012); pen = np.hanning(k); pen /= pen.sum(); C = lambda x: np.convolve(x, pen, "same"); guc = C(guc); F = np.stack([C(np.where(var, x, x[idx])) for x in F]); F[F < 150] = 400
    hedef = hedef * (1 + .0035 * np.interp(T, np.arange(0, 89, .03), r.normal(size=len(np.arange(0, 89, .03))))); faz = np.cumsum(hedef) * math.tau / R
    for k in range(1, 30):
        q = hedef * k; g = 1.0 / (1 + ((q - F[0]) / (85 + F[0] * .06)) ** 2) + .62 / (1 + ((q - F[1]) / 115) ** 2) + .42 / (1 + ((q - F[2]) / 170) ** 2) + .30 / (1 + ((q - 3150) / 260) ** 2) + .02; ses += np.sin(faz * k + .6 * k * k * .02) * g * guc / k ** .55 * (q < 7000)
    soluk = suz(r.normal(size=N), 1200, 5000) * guc * .035; return ses * .30 + hisirti + soluk, agiz

def yanki(x, sn=1.5, kuru=1.0, islak=.2, gec=0.0, tohum=5):
    r = np.random.default_rng(tohum); n = int(R * sn); t = np.arange(n) / R; h = suz(r.normal(size=n), 250, 4500) * np.exp(-t * 5.2 / sn); h /= np.sqrt((h * h).sum()); M = 1 << int(np.ceil(np.log2(len(x) + n))); y = np.fft.irfft(np.fft.rfft(x, M) * np.fft.rfft(h, M), M)[:len(x)]; o = x * kuru + y * islak
    if gec:
        for i, g in enumerate((.26, .12, .05)): d = int(R * gec * (i + 1)); o[d:] += suz(x, 400, 3200)[:-d] * g
    return o

def yap(no):
    ad, makam, karar, ritim, nritim, kalip, ara, kita, nakarat, s1, sn, s2 = SARKI[no]; D = MAKAM[makam]; hz = lambda d: karar * 2 ** ((D[d % 7] + 12 * (d // 7)) / 12); L = lambda s: [int(x) for x in s.split()]
    assert sum(ritim) == 16 and sum(nritim) == 16, ad
    saz, org, alt, vur, kor = (np.zeros(N) for _ in range(5)); vok = []; once = karar
    # bölümler: ara saz 8, kıta 8, nakarat 8, ara saz 4, kıta 8, nakarat 8 ölçü
    def arasaz(b0, olcu, atisma):
        for c in range(olcu // 2):
            n = L(ara[c % 2]); t0 = (b0 + c * 2) * 2.0
            for i, d in enumerate(n):
                t = t0 + i * S8; u = .95 if i % 4 == 0 else .75
                if i % 8 == 7 or (i % 4 == 2 and c % 2): koy(saz, t * R, tel(hz(d + 7), .13), u); koy(saz, (t + .125) * R, tel(hz(d + 7), .13), u * .7)                     # taramalı tezene
                else: koy(saz, t * R, tel(hz(d + 7), .27), u)
                if i % 4 == 0: koy(saz, (t - .035) * R, tel(hz(d + 8), .05), .35)                                                                                       # çarpma
                if atisma and c % 4 >= 2: koy(org, t * R, zurna(hz(d + 7), S8 * .96), .5)
    def kisim(b0, dizeler, ezgi, r_, kalin):
        nonlocal once
        for j, dize in enumerate(dizeler.split("/")):
            h = hecele(dize); n = L(ezgi[j]); t = (b0 + j * 2) * 2.0; ds = list(r_)
            if len(h) == 9: k = max(range(7), key=lambda i: ds[i]); ds[k:k + 1] = [ds[k] / 2] * 2; n[k:k + 1] = [n[k]] * 2
            if len(h) != len(n): raise SystemExit(f"{ad}: '{dize}' {len(h)} hece: {h}")
            for i, (x, d, u) in enumerate(zip(h, n, ds)):
                sure = u * S8 * (.80 if i == len(h) - 1 else 1.0); vok.append((t, sure, hz(d), x, once)); once = hz(d)
                if kalin: kor_nota.append((t, sure, hz(d), x, once))
                koy(saz, t * R, tel(hz(d + 7), min(u * S8, .5)), .42); t += u * S8
            for i, d in enumerate((n[-1] + 1, n[-1], n[-1] + 2, n[-1] + 1)[:4]): koy(saz, ((b0 + j * 2) * 2.0 + 3.0 + i * S8) * R, tel(hz(d + 7), .24), .62)                             # dize sonunda saz cevabı
    kor_nota = []
    arasaz(0, 8, True); kisim(8, s1, kita, ritim, False); kisim(16, sn, nakarat, nritim, True); arasaz(24, 4, True); kisim(28, s2, kita, ritim, False); kisim(36, sn, nakarat, nritim, True)
    for b in range(44):                                                                                                                                                      # ritim ve bas
        sus = b in (7, 23, 27); don = b % 4 == 3; dolu = b < 8 or 16 <= b < 28 or b >= 36
        for i, c in enumerate(DARBUKA[kalip]):
            t = (b * 2.0 + i * .125 + rng.normal() * .0015) * R; c = "T" if don and i in (13, 14, 15) else c
            if c == "D": koy(vur, t, DUM, 1.0)
            elif c == "T": koy(vur, t, TEK, .62 + .1 * rng.random())
            elif c == "k": koy(vur, t, KA, .5 + .2 * rng.random())
            if dolu and i % 2 == 0: koy(vur, t, ZIL, .22 if i % 4 else .34)
        if dolu: [koy(vur, (b * 2.0 + q * .5) * R, ALKIS, .75) for q in (1, 3)]
        kok = karar / 4 if karar > 210 else karar / 2; y = (0, 0, 3, 0)[b % 4] if b < 42 else 0; f = kok * 2 ** (D[y] / 12); f = f * 2 if f < 48 else f
        for q, u, w in ((0, .42, 1), (.75, .2, .7), (1.0, .42, .9), (1.5, .4, .75)): koy(alt, (b * 2.0 + q) * R, bas(f * (1 if q != 1.5 else 1.4983), u), w)
        for q in (.25, .75, 1.25, 1.75): koy(saz, (b * 2.0 + q) * R, tel(karar, .10, .6), .20); koy(saz, (b * 2.0 + q) * R, tel(karar * 1.4983, .10, .6), .14)                       # dem teli
    son = int(86.0 * R)                                                                                                                                                      # bitiş vuruşu
    for x in (saz, org, alt, vur): x[son:] = 0
    koy(saz, son, tel(karar, 1.5), 1); koy(saz, son, tel(karar * 2, 1.5), .9); koy(vur, son, DUM, 1.2); koy(vur, son, ALKIS, 1); koy(alt, son, bas(karar / 2, 1.2), 1)
    v, agiz = soyle(vok, 0, 1); k1, _ = soyle(kor_nota, 14, 2); k2, _ = soyle(kor_nota, -13, 3)
    olc = lambda x: x / (np.sqrt((x[np.abs(x) > 1e-4] ** 2).mean()) + 1e-9) if np.abs(x).max() > 1e-3 else x
    saz = suz(np.tanh(olc(saz) * .95), 170, 5200, 1); saz = saz + .30 * np.interp(np.arange(N) - R * (.013 + .0022 * np.sin(math.tau * .8 * np.arange(N) / R)), np.arange(N), saz)
    v = np.tanh(olc(v) * .55) * 1.6; ko = olc(k1 + k2)
    mix = yanki(saz, 1.1, 1, .16) * .66 + yanki(suz(olc(org), 300, 6000), 1.2, 1, .2) * .24 + suz(olc(alt), 35, 1500) * .30 + yanki(olc(vur), .7, 1, .10, 0, 8) * .40 + yanki(suz(v, 130, 9000), 1.7, 1, .22, .375) * .62 + yanki(suz(ko, 180, 6000), 1.7, .8, .3) * .22
    t = np.arange(N) / R; mix = np.tanh(mix * .42) * yumusak(88, 87.4, t); mix = mix / np.abs(mix).max() * .89
    dosya = f"{out}/Sarki{no + 1}"; w = wave.open(dosya + ".wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((mix * 32767).astype("<i2").tobytes()); w.close()
    q = np.clip(np.round(agiz), 0, 9).astype(int); open(dosya + ".txt", "w", encoding="utf8").write(ad + "\n" + "".join(map(str, q)) + "\n"); print(no + 1, ad, "rms %.3f" % np.sqrt((mix ** 2).mean()), "agiz acik %%%d" % (100 * (q > 0).mean()), flush=True)
    return dict(vok=vok, v=v)
if __name__ == "__main__":
    for i in ([int(x) - 1 for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(len(SARKI))): yap(i)
