"""Katana sesleri: gerçek katana savurması, çelik çarpması, kın ve kesim foley kayıtlarından. Tek vuruşların başında boşluk yok (5 ms altı)."""
from cik import *
from isabet import an, karis, dib
KT = "Features/Silahlar/Resources/KaosKatana/"
def sav(no, t, uz, k=1., ek=None, bas=-16, sonra=.65, alt_kes=140):
    """Savurma: tepe noktasının 'bas' dB altından başlar, uz saniyede söner. k: perde."""
    x = ust(oku(no, max(0, t - .35), t + .5), alt_kes); x = perde(x, k); x = egri(x, ek) if ek else x; z = zarf(x, 8); o = int((min(t, .35) + .16) / k * H); m = int(np.argmax(z[:o])); i = m
    while i > 0 and z[i] > z[m] * gen(bas): i -= 1
    i = max(i, m - int(uz * (1 - sonra) * H)); p = x[i:i + int(uz * H)]; p = np.pad(p, (0, int(uz * H) - len(p))); q = np.arange(len(p)) / H; d = (m - i) / H; p = p * np.exp(-np.maximum(0, q - d) * 2.2 / uz); return bas_son(p, 2.5, uz * 350) / np.abs(p).max()
def yaz1(ad, x, kay, gur, tp=-2.5, son=20): return cik(KT + ad + ".wav", x, kay, gur=gur, tp=tp, bas=.6, son=son)
SAV = [(60, -20), (250, -2), (700, 1), (2500, 3), (6000, 3), (10000, -1), (14000, -4)]
def savurma():
    # ince ıslık: bambu olta savurması; gövde: mikrofon dibinde gerçek katana
    for i, (a, b, uz, k) in enumerate(((.55, .3, .21, 1.), (4.3, .78, .195, 1.07), (5.6, 2.8, .18, 1.15), (13.35, 4.15, .165, 1.24), (15.12, 14.88, .15, 1.34))):
        g, s = sav(403235, a, uz, k, SAV), sav(371313, b, uz, k * .9, [(60, -30), (600, -6), (2000, 0), (14000, 0)]); yaz1(f"savur_{i + 1}", np.tanh(karis(uz, (g, 0, 1), (s, 0, .45)) * 1.3), [403235, 371313], -17)
    AG = [(60, -6), (150, 0), (500, 1), (2500, 1), (7000, 3), (14000, 0)]
    for i, (a, b, c) in enumerate(((2.65, 5.4, 5.05), (5.6, 2.8, 1.15))):
        g, s, d = sav(403235, a, .35, (.8, .74)[i], AG, -22, .6, 60), sav(371313, b, .3, .8, [(60, -30), (600, -6), (14000, 0)]), sav(380488, c, .33, .9, [(60, 0), (400, 0), (3000, -4), (14000, -10)], -20, .6, 50)
        r = an(342390 if i else 342388, 1.33, .33, [(60, -40), (1500, -14), (4000, 0), (14000, 0)], on=.0, son=200); yaz1(f"agir_{i + 1}", np.tanh(karis(.35, (g, 0, 1), (s, .01, .4), (d, 0, .6), (r[int(.03 * H):], .05, .1)) * 1.4), [403235, 371313, 380488, (342388, 342390)[i]], -14.5, son=60)
def celik():
    # duvara, taşa, araca: ucun değmesi, taşta sürtme, çeliğin kısa tınısı
    TA = [(60, -6), (300, 1), (2000, 1), (6000, -2), (14000, -7)]
    for i, (a, n, b, c, k) in enumerate(((3.6, 434338, 5.0, .1, 1.), (6.8, 434338, 7.85, .55, 1.06), (9.65, 434338, 14.9, 1.0, .93), (16.75, 434338, 25.4, 1.86, 1.12))):
        v, s, t = an(n, a, .4, TA, son=250), an(n, b, .42, [(60, -16), (500, 0), (3000, 0), (7000, -4), (14000, -8)], on=.0, son=240), an(321488, c, .4, [(60, -3), (400, 2), (3000, 0), (14000, -5)], on=0, son=260)
        yaz1(f"metal_{i + 1}", np.tanh(karis(.5, (perde(v, k), 0, .8), (perde(s, k), .008, .6), (perde(t, k), .004, 1.), (dib(.1, i, 400), 0, .45)) * 1.6), [434338, 321488, 473805], -14, son=60)
    PA = [(60, -18), (400, -4), (1500, 0), (4000, 2), (9000, 1), (14000, -2)]
    for i, (n, k) in enumerate(((342388, 1.), (342390, 1.05), (342396, .97))):
        x = perde(an(n, 1.33, .75, PA, son=420), k)[:int(.72 * H)]; q = np.arange(len(x)) / H; x = x * np.exp(np.minimum(q, .35) * 5.5); v = an(364529 if i % 2 else 364530, .03, .2, PA, on=.02, son=140)
        yaz1(f"savustur_{i + 1}", np.tanh(karis(.68, (x / np.abs(x).max(), 0, 1), (v, 0, .5)) * 1.5), [n, 364529 if i % 2 else 364530], -13, son=330)
    for i, (n, t) in enumerate(((364531, .03), (467131, 10.63))):
        x = an(n, t, .34, [(60, 0), (250, 3), (900, 2), (2200, -2), (5000, -11), (14000, -22)], on=.03, son=240); yaz1(f"blok_{i + 1}", np.tanh(karis(.34, (x, 0, 1), (dib(.16, i, 260), 0, .7)) * 1.6), [n, 473805], -14, son=120)
def kin():
    KI = [(60, -14), (300, -3), (1200, 0), (4000, 3), (9000, 2), (14000, 0)]
    a = an(593484, 1.3, .1, KI, son=60); b = oku(481960, 3.95, 4.95); b = egri(ust(b, 200), KI); m = int(np.argmax(zarf(b, 20))); b = b[max(0, m - int(.2 * H)):m + int(.32 * H)]; b = bas_son(b, 25, 260) / np.abs(b).max(); r = an(342396, 1.36, .5, [(60, -40), (1500, -16), (4000, 0), (14000, 2)], on=0, son=350)
    yaz1("cek", np.tanh(karis(.72, (a, 0, .55), (b, .03, 1), (r, .22, .14)) * 1.3), [593484, 481960, 342396], -15.5, son=180)
    s = egri(ust(oku(395371, .35, 1.6), 200), KI); s = perde(s, 1.7); s = s[-int(.46 * H):] if len(s) > .46 * H else s; s = bas_son(s, 30, 30); s = s / np.abs(s).max(); t = an(593485, 5.95, .2, [(60, 0), (300, 3), (1500, 2), (14000, -2)], son=130)
    yaz1("kin", np.tanh(karis(.62, (s * np.linspace(.45, 1, len(s)), 0, .55), (t, len(s) / H - .035, 1), (dib(.1, 1, 300), len(s) / H - .035, .35)) * 1.3), [395371, 593485, 473805], -16, son=60)
    # iaido hazırlığı: yaylı zilin tiz bölümü yükselerek açılır, kılıcın kında kayması eşlik eder
    z = egri(oku(215568, .05, 2.5), [(60, -60), (700, -20), (1500, 0), (3000, 0), (6000, -5), (14000, -12)]); n = int(.62 * H); u = np.linspace(0, 1, n); p = np.cumsum(.95 + .35 * u ** 1.6) + .25 * H; k = p.astype(int); z = (z[k] * (1 - (p - k)) + z[k + 1] * (p - k)); z = z / (zarf(z, 60) + 1e-3 * np.abs(z).max()); z = z * u ** 1.7; z = z / np.abs(z).max(); f = oku(593484, 2.0, 2.7); f = egri(ust(f, 400), [(60, -30), (1500, -4), (14000, 2)])[:n]; f = f / np.abs(f).max() * u ** 1.2
    yaz1("gerilim", z + .8 * f, [215568, 593484], -20, son=22)
def hareket():
    for i, (n, t, m, s) in enumerate(((391447, .55, 380488, 1.15), (391447, 5.05, 380488, 2.6))):
        k = sav(n, t, .34, 1.1, [(60, 0), (200, 1), (1500, 0), (8000, 0)], -24, .6, 45); w = sav(m, s, .36, 1.12, [(60, -4), (300, 0), (2500, 2), (9000, 2)], -24, .6, 60); yaz1(f"atil_{i + 1}", np.tanh(karis(.38, (w, 0, 1), (k, .015, .6)) * 1.2), [n, m], -16, son=90)
    A = f"{TAS}/{ORT}Adim/parke_"
    for i in range(4):
        a, b = oku(A + f"kos_{i + 1}.wav"), oku(A + f"inis_{i % 2 + 1}.wav"); a, b = a / np.abs(a).max(), b / np.abs(b).max(); k = sav((494791, 494795)[i % 2], (.31, .4)[i % 2], .3, (1., 1.05, 1.12, .94)[i], [(60, -2), (300, 0), (14000, 0)], -24, .6, 60); s = an(558812, (63.1, 64.1, 64.95, 66.6)[i], .16, [(60, -12), (400, 0), (14000, -2)], on=0, son=90)
        yaz1(f"duvar_{i + 1}", np.tanh(karis(.36, (perde(a, (1., 1.05, .96, 1.08)[i]), 0, .9), (perde(b, 1.12), 0, .6), (s, .01, .4), (k, .03, .55)) * 1.4), [273115, 558812, (494791, 494795)[i % 2]], -15, son=90)
    tas = an(354111, 45.6, .25, [(60, 4), (300, 3), (3000, 0), (14000, -2)], son=150); mol = an(554148, 8.0, .8, [(60, -6), (400, -2), (2000, 0), (14000, -3)], on=.02, son=500); cel = an(364530, .03, .8, [(60, -6), (400, 0), (3000, 1), (14000, -3)], on=.02, son=550); u = an(342388, 1.33, .9, [(60, -30), (1200, -8), (3000, 0), (14000, 0)], son=600); et = sav(391448, 8.3, .3, .9, None, -20, .6, 45)
    yaz1("sapla", np.tanh(karis(.95, (tas, 0, 1), (dib(.25, 0, 170), 0, 1.1), (cel, 0, 1.), (mol, .008, .55), (u, .004, .5), (et, 0, .3)) * 1.6), [354111, 473805, 364530, 554148, 342388, 391448], -11.5, son=350)
def et():
    KE = [(60, 1), (200, 3), (900, 1), (2500, 1), (7000, 1), (14000, -3)]; ISL = [(60, -20), (400, -4), (1500, 0), (6000, 0), (14000, -4)]
    kes = [an(259542, t, .3, KE, son=150) for t in (6.28, 1.5, 7.38, 4.0, 5.15)]; isl = [an(259541, t, .3, ISL, son=170) for t in (1.28, 2.55, 3.72, 4.93, 5.95)]; sap = [an(n, t, .22, KE, son=120) for n, t in ((540077, .2), (540077, .2), (542506, .66), (540077, .2), (542506, .66))]
    for i in range(5):
        c = sav(434338, (5.0, 7.85, 11.4, 14.9, 22.2)[i], .14, 1.3, [(60, -40), (2000, -8), (5000, 0), (14000, 2)], -18, .6, 800); yaz1(f"et_{i + 1}", np.tanh(karis(.3, (kes[i], 0, 1), (perde(sap[i], (1.1, .92, .8, .97, .78)[i]), .003, .7), (isl[i], .015, .65), (dib(.14, (2, 1, 0, 3, 1)[i], 260), 0, (.8, .6, .8, .6, .6)[i]), (c, 0, (.3, .2, .3, .12, .1)[i])) * 1.6), [259542, 259541, 542506, 540077, 542507, 434338, 473805], -13.5, son=70)
    KM = [(60, 2), (300, 2), (1500, 1), (5000, 0), (14000, -4)]; kir = [an(n, t, .35, KM, son=180) for n, t in ((542556, .73), (264480, 11.5), (264480, 19.2))]; lah = [an(607909, t, .5, ISL, on=0, son=320) for t in (13.0, 14.0, 15.6)]
    for i in range(3): yaz1(f"kopma_{i + 1}", np.tanh(karis(.6, (kes[i + 1], 0, .9), (perde(kir[i], (.85, .8, .8)[i]), .014, 1), (perde(sap[i], .8), .006, .8), (lah[i], .05, .5), (isl[i + 1], .07, .6), (dib(.24, i, 190), 0, 1.)) * 1.7), [259542, 542556, 264480, 542506, 540077, 607909, 259541, 473805], -11.5, son=200)
def fiskir():
    su = lambda n, t: an(n, t, .5, [(60, -10), (250, 2), (1500, 0), (6000, -6), (14000, -14)], on=0, son=260)   # yere düşen damlalar
    F = [(60, -8), (250, 5), (900, 3), (2500, -4), (6000, -12), (14000, -20)]
    for i, (a, t, b) in enumerate(((1.52, .2, 9), (4.95, 8.38, 5.95))):
        x = bas_son(egri(ust(oku(654101, a, a + 1.25), 70), F), 2, 400); m = int(np.argmax(zarf(x, 10) > zarf(x, 10).max() * .25)); x = x[m:]; x = x / np.abs(x).max(); y = egri(ust(oku(345985, t, t + 1.2), 120), F); q = np.arange(len(y)) / H; y = y * np.exp(-q * 3.2) * (1 + .45 * np.sin(2 * np.pi * (3.1 + .7 * i) * q ** .9)); y = bas_son(y, 3, 500); y = y / np.abs(y).max()   # nabız gibi kabarıp söner
        yaz1(f"fiskir_{i + 1}", np.tanh(karis(1.25, (x, 0, 1), (y, .01, .45), (su(537901, (2.05, 2.36)[i]), .16, .4), (su(537919, (3.4, 3.75)[i]), .42, .35), (an(259541, 2.55, .3, F, son=170), .28, .25), (an(259541, 5.95, .3, F, son=170), .55, .18)) * 1.3), [654101, 345985, 259541, 537901, 537919], -16, son=350)
def dinle():
    S = {"savurma": [f"savur_{i}" for i in range(1, 6)] + ["agir_1", "agir_2", "atil_1", "atil_2"], "celik": [f"metal_{i}" for i in range(1, 5)] + [f"savustur_{i}" for i in range(1, 4)] + ["blok_1", "blok_2"], "kin": ["cek", "gerilim", "kin", "sapla"] + [f"duvar_{i}" for i in range(1, 5)], "et": [f"et_{i}" for i in range(1, 6)] + [f"kopma_{i}" for i in range(1, 4)] + ["fiskir_1", "fiskir_2"]}
    for k, L in S.items():
        r = []
        for a in L:
            f = f"{TAS}/{KT}{a}.wav"
            if os.path.exists(f): p = oku(f); i = int(np.argmax(np.abs(p) > np.abs(p).max() * .1)); print(a, f"{len(p)/H:.2f}sn tepe {tepe(p):.1f} gur {gurluk(p):.1f} gecikme {1000*i/H:.1f}ms merkez {merkez(p):.0f}"); r += [p, np.zeros(max(0, int(1.0 * H) - len(p)))]
        yaz(f"{TAS}/_dinle/k_{k}.wav", np.concatenate(r)) if r else 0
if __name__ == "__main__":
    import sys
    for f in sys.argv[1:] or ("savurma", "celik", "kin", "hareket", "et", "fiskir"): globals()[f]()
    dinle()
