"""Uzaktan gelen tek sesler (kuş, gece, böcek, yaprak, köpek) ve arayüz tıkları. Kuşların arka planı atılır, hepsi aynı uzaklıktaymış gibi aynı renge ve düzeye çekilir."""
from cik import *
from isabet import an, karis
T, U = ORT + "Tek/", ORT + "Arayuz/"
def parca(no, a, b, alt_kes, ek=None, guc=2., bas=25, son=120, tem=True):
    x = ust(oku(no, max(0, a - .5), b + .5), alt_kes, 3); x = temizle(x, guc, 24, 15) if tem else x; o = int(min(a, .5) * H); x = x[o:o + int((b - a) * H)]; x = egri(x, ek) if ek else x; return bas_son(x, bas, son)
def uzak(x, sn=.5, g=.16):
    """Açık havadaki uzaklık: üst uç hafif kapanır, ağaç ve yapılardan dönen seyrek yansımalar."""
    r = np.random.default_rng(3); y = np.concatenate([x, np.zeros(int(sn * H))]); k = np.zeros(int(sn * H)); i = r.integers(int(.018 * H), len(k), 26); k[i] = r.standard_normal(26) * np.exp(-i / H * 9); from scipy.signal import fftconvolve
    z = fftconvolve(y, k)[:len(y)]; z = alt(z, 4200, 1); return bas_son(y + g * z * np.abs(y).max() / (np.abs(z).max() + 1e-9), 5, 200)
def yaz1(ad, x, kay, gur, tp=-3, U=T): return cik(U + ad + ".wav", x, kay, gur=gur, tp=tp, bas=3, son=30)
def kuslar():
    KU = [(200, -40), (900, -6), (1500, 0), (5000, 0), (9000, -3), (14000, -9)]
    # kara tavuk (3), serçe (2), ispinoz, büyük baştankara, kumru, leş kargası: hepsi Kıbrıs'ta da duyulan türler
    L = [("kus_1", 195908, .35, 3.3, 700), ("kus_2", 195908, 13.75, 16.8, 700), ("kus_3", 195908, 29.9, 33.4, 700), ("kus_4", 404663, 1.35, 3.0, 1500), ("kus_5", 404663, 27.9, 29.9, 1500), ("kus_6", 423701, 9.3, 11.3, 1200), ("kus_7", 607242, 0, 1.95, 1500), ("kus_8", 607243, 0, 1.55, 250), ("kus_9", 122618, 2.55, 3.7, 1500), ("kus_10", 404687, 4.1, 7.0, 500)]
    for ad, n, a, b, hp in L: yaz1(ad, uzak(parca(n, a, b, hp, KU if hp > 600 else [(200, -3), (500, 0), (5000, 0), (14000, -8)])), [n], -11)
def gece():
    for i, (n, a, b, hp) in enumerate(((626809, 2.2, 3.5, 600), (626809, 14.15, 15.5, 600), (626809, 29.1, 30.5, 600))):   # ishak kuşu: tek ıslık
        x = parca(n, a, b, hp, [(600, -12), (1000, 0), (4000, 0), (8000, -10), (14000, -20)], 1.6, 40, 400); yaz1(f"gece_{i + 1}", bas_son(x, 30, 400), [n], -12)
    x = parca(575800, 4.0, 7.2, 2000, [(2000, -3), (4000, 0), (9000, -4), (14000, -10)], 1.5, 40, 250); yaz1("gece_4", uzak(x, .3, .1), [575800], -14); x = parca(573827, 4.0, 7.4, 1800, [(2000, -3), (4000, 0), (9000, -4), (14000, -10)], 1.5, 60, 300); yaz1("gece_5", uzak(x, .3, .1), [573827], -14)
    # ağustos böceği: kabarıp söner
    for i, (n, a, b) in enumerate(((616613, 6., 12.), (616601, 4., 10.), (616601, 8.5, 14.8))):
        x = egri(ust(oku(n, a, b), 1800, 3), [(1800, -6), (4000, 0), (8000, -2), (14000, -8)]); u = np.linspace(0, 1, len(x)); x = x * np.sin(np.pi * u ** (.8, 1., 1.2)[i]) ** .8; yaz1(f"bocek_{i + 1}", bas_son(x, 60, 200), [n], -14)
def yaprak():
    for i, (n, a, b) in enumerate(((59315, 1.0, 2.7), (59315, 2.3, 4.2), (635053, 2.35, 3.9), (635053, 3.7, 5.2))):
        x = egri(ust(oku(n, a, b), 250), [(200, -14), (800, 0), (4000, 0), (9000, -4), (14000, -9)]); u = np.linspace(0, 1, len(x)); yaz1(f"yaprak_{i + 1}", bas_son(x * np.sin(np.pi * u ** .8) ** .9, 150, 450), [n], -14)
def kopek():
    UZ = [(80, -12), (300, 0), (1200, 0), (3000, -6), (7000, -18), (14000, -30)]
    for i, (n, a, b) in enumerate(((166489, 2.2, 4.4), (166489, 6.05, 7.4), (166489, 13.95, 15.6))): x = parca(n, a, b, 120, UZ, 1.3, 15, 350); yaz1(f"kopek_{i + 1}", x, [n], -11)
def arayuz():
    # aynı masada kaydedilmiş parmak ve tahta sesleri: bip yok
    W = [(60, -14), (180, 0), (600, 2), (2500, 1), (7000, -5), (14000, -14)]; t = lambda s, uz=.12, k=1.: perde(an(452621, s, uz + .08, W, son=60), k)[:int(uz * H)]
    y = lambda ad, x, kay, tp: cik(U + ad + ".wav", x, kay, tp=tp, bas=.6, son=25)
    y("ustune", alt(t(9.85, .06, 1.5), 3500, 1), [452621], -15); y("tik", karis(.13, (t(16.0, .12, 1.0), 0, 1), (t(9.85, .06, 1.7), .001, .35)), [452621], -9); y("geri", karis(.16, (t(14.8, .13, .76), 0, 1), (t(9.85, .06, 1.2), .04, .3)), [452621], -9.5)
    k = egri(ust(oku(366513, .2, .75), 200), [(200, -4), (800, 1), (2500, -3), (6000, -12), (14000, -22)]); k = bas_son(k, 60, 200); k = k / np.abs(k).max(); y("ac", karis(.42, (k, 0, .32), (t(16.0, .12, .94), .0, .7), (t(17.1, .13, 1.12), .11, 1)), [366513, 452621], -9)
    # bildirim: iki kalimba notası (do, sol), tahta gövdesiyle
    n = ust(oku(536550), 120); a, b = bas_son(n[:int(.55 * H)], .8, 400), bas_son(perde(n, 1.5)[:int(.75 * H)], .8, 600); a, b = a / np.abs(a).max(), b / np.abs(b).max(); y("bildirim", karis(.92, (alt(a, 2600, 1), 0, .75), (alt(b, 2600, 1), .13, 1), (t(16.0, .1, 1.1), 0, .25)), [536550, 452621], -9)
def dinle():
    for ad, L in (("kus", [f"Tek/kus_{i}" for i in range(1, 11)]), ("gece", [f"Tek/gece_{i}" for i in range(1, 6)] + [f"Tek/kopek_{i}" for i in (1, 2, 3)]), ("bocek", [f"Tek/bocek_{i}" for i in (1, 2, 3)] + [f"Tek/yaprak_{i}" for i in range(1, 5)]), ("arayuz", ["Arayuz/" + a for a in ("ustune", "tik", "geri", "ac", "bildirim")] * 2)):
        r = []
        for a in L: p = oku(f"{TAS}/{ORT}{a}.wav"); r += [p, np.zeros(int(.7 * H))]; print(a, f"{len(p)/H:.2f}sn tepe {tepe(p):.1f} gur {gurluk(p):.1f}", end="; ")
        yaz(f"{TAS}/_dinle/t_{ad}.wav", np.concatenate(r))
if __name__ == "__main__":
    for f in sys.argv[1:] or ("kuslar", "gece", "yaprak", "kopek", "arayuz"): globals()[f]()
    dinle()
