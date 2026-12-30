"""Adım sesleri: tek kişinin aynı ayakkabıyla farklı zeminlerde kaydı (sturmankin) ile dağ botu serisi (Nox_Sound) ve metal döşeme (alec_mackay).
Her adım ayrı kesilir, oda gürültüsü atılır, en birbirine benzeyen altısı seçilir, gürlük bütün zeminlerde eşitlenir."""
from cik import *
def adaylar(no, a=0, b=None, sessiz=None, ara=.45, uz=.34, ek=None, guc=1.5, on=.17, sol=.1, kes=.5):
    """Kayıttaki adımlar: zarfın tepeleri 'ara' saniyeden sık olamaz; adım, tepeden önceki ilk güçlü vuruşta (topuk) başlar, 'sol' saniyeden sonra doğal biçimde söner."""
    from scipy.signal import find_peaks
    x = ust(oku(no, a, b), 45); x = temizle(x, guc, 20, gur=ust(oku(sessiz, 20, 40), 45) if sessiz else None); x = egri(x, ek) if ek else x
    z = zarf(ust(x, 90), 7); L = 20 * np.log10(z + 1e-7); T = find_peaks(L, distance=int(ara * H), prominence=10)[0]; T = T[L[T] > np.percentile(L[T], 90) - 14]; r = []
    for t in T:
        w = max(0, t - int(on * H)); i = w + int(np.argmax(z[w:t + 1] > z[t] * .22)); k = i
        while k > max(0, i - int(.02 * H)) and L[k] > L[t] - 30: k -= 1
        p = x[max(0, k - 40):k + int(uz * H)]
        if len(p) < uz * H: continue
        q = np.arange(len(p)) / H; p = p * np.exp(-np.maximum(0, q - sol) * kes * 12); r.append((bas_son(p, 1.5, 90), float(L[t]), no))
    return r
def sec(A, n, uz=(.13, .46)):
    A = [q for q in A if uz[0] * H <= len(q[0]) <= uz[1] * H]; G = np.array([gurluk(q[0]) for q in A]); B = np.array([bantlar(q[0]) for q in A]); m = np.median(B, 0)
    f = np.abs(np.clip(B, -45, 0) - np.clip(m, -45, 0)).mean(1) + .35 * np.maximum(0, np.abs(G - np.median(G)) - 1.5); i = np.argsort(f)[:n]; return [A[j] for j in sorted(i)]
def yazdir(ad, L, gur, kay=()):
    for i, q in enumerate(L): cik(f"{ORT}Adim/{ad}_{i + 1}.wav", q[0], [q[2], *kay], gur=gur, tp=-3, son=12)
YUR, KOS, INI = -20.5, -19.2, -18.2
S = {"hali": 271928, "karo": 272149, "beton": 272317, "parke": 273135, "ahsap": 273410, "toprak": 278940}
def nox(no, a, b, n, uz=.42, ek=None, ara=.6, sol=.2): return sec(adaylar(no, a, b, None, ara, uz, ek, .5, .3 if ara > .5 else .1, sol, .5), n)
def govde(L, alt_db, f=170):
    """Aynı bedenin ağırlığı: her adıma, kendi alt frekansından alınan aynı renkte bir taban vuruşu biraz eklenir."""
    return [(p + gen(alt_db) * alt(p, f, 2), l, n) for p, l, n in L]
def cift(p, q, sn, g=.8):
    """İniş: iki ayak arka arkaya değer."""
    r = np.zeros(max(len(p), len(q) + int(sn * H)) + 1); koy(r, p, 0); koy(r, q, sn, g * np.abs(p).max() / np.abs(q).max()); return r
def inis(ad, L, kay): [cik(f"{ORT}Adim/{ad}_inis_{i + 1}.wav", p, kay, gur=INI, tp=-3, son=15) for i, p in enumerate(L)]
if __name__ == "__main__":
    # H2 kayıtları boğuk, NTG4 kayıtları parlak: iki takım ortak renge çekilir
    H2 = [(60, 0), (150, 0), (300, -1.5), (900, 0), (2500, 2.5), (6000, 4), (12000, 3)]
    for ad, y, k, s, ek in (("karo", 272143, 272102, "karo", H2), ("asfalt", 272250, 272300, "beton", [(60, 0), (200, 0), (900, .5), (2500, 3), (6000, 4), (12000, 1)]), ("parke", 273077, 273115, "parke", H2),
                            ("ahsap", 273366, 273406, "ahsap", [(60, -2), (200, -1), (900, 1.5), (3000, 5), (8000, 6)]), ("hali", 271906, 271880, "hali", [(60, 5), (200, 4), (700, 0), (1500, -6), (4000, -13), (12000, -22)])):
        yazdir(ad + "_yuru", sec(adaylar(y, sessiz=S[s], ek=ek, guc=2.), 6), YUR); yazdir(ad + "_kos", sec(adaylar(k, sessiz=S[s], ara=.26, uz=.27, ek=ek, guc=2., on=.1, sol=.08, kes=.7), 6), KOS)
    N = [(60, 2), (200, 1), (1000, 0), (4000, -1), (12000, -3)]
    yazdir("cim_yuru", govde(nox(556042, 0, 20, 6, ek=N), 2), YUR); yazdir("cim_kos", govde(nox(556042, 20.8, 30.5, 6, .30, N, .28, .1), 4), KOS)
    KU = [(60, 4), (200, 3), (800, 0), (2500, -4), (6000, -9), (12000, -14)]   # kuma gömülen ayak: hışırtı kısılır, ağırlık kalır
    agir = lambda L, d: [(koy(p.copy(), d, .012, .55 * zarf(p, 30).max() / zarf(d, 30).max()), l, n) for p, l, n in L]; dip = alt(sec(adaylar(558812, 0, 18.6, None, .6, .3), 1)[0][0], 140, 3)
    yazdir("kum_yuru", agir(nox(564893, 0, 26.2, 6, .44, KU, sol=.1), dip), YUR, [558812]); yazdir("kum_kos", agir(nox(564893, 27.3, 34.9, 6, .32, KU, .28, .08), dip), KOS, [558812])
    # metal: döşemeye basan bot + aynı kayıt oturumundan metal basamağın tınısı
    M = [(60, -1), (300, 0), (900, 0), (2500, 2), (12000, 2)]
    # tını: metal merdivene basan bot, gövde: aynı bot ve oturumdan döşeme kaydı
    def bul(no, t, uz=.47, ek=None):
        x = ust(oku(no, t - .1, t + uz + .1), 60); z = zarf(x, 4); i = int(np.argmax(z > z.max() * .15)); p = x[max(0, i - 60):i + int(uz * H)]; return egri(p, ek) if ek else p
    CE = [(60, 0), (250, 1), (700, 0), (1500, -3), (4000, -7), (12000, -10)]; cin = [bul(463649, t, ek=CE) for t in (12.27, 16.05, 19.45, 22.77, 30.88, 32.85, 34.22, 39.38, 48.3, 54.2, 55.9, 58.35)]; bot = sec(adaylar(463666, 6.5, 27, None, .5, .45, M, 1.2, .1, .3), 12)
    mer = adaylar(480641, .3, 7.35, None, .4, .46, [(60, -4), (200, 0), (900, 1), (3000, 2), (8000, 2)], 2.4, .08, .2, .45)   # metal merdivende yürüyen adam: asıl ses; çınlama ve gövde üstüne eklenir
    def met(i, j, k, g):
        p = np.pad(perde(mer[i % len(mer)][0], k), (0, int(.05 * H))); m = zarf(p, 30).max(); c = ust(cin[j % 12], 500); d = alt(bot[j % 12][0], 400, 2); return (bas_son(koy(koy(p.copy(), d, .001, g * m / zarf(d, 30).max()), c, .001, .8 * m / zarf(c, 30).max())[:int(.45 * H)], 1.5, 130), 0, 480641)
    yazdir("metal_yuru", [met(i, i, .97, .7) for i in range(6)], YUR, [463666, 463649]); yazdir("metal_kos", [met(i, 6 + i % 6, k, .9) for i, k in ((6, 1.03), (7, 1.03), (8, 1.03), (9, 1.03), (2, 1.09), (4, 1.07))], KOS, [463666, 463649])
    # toprak: kuru toprağa basan spor ayakkabı, üstüne ince toprak ezilmesi
    TO = [(60, 2), (200, 2), (900, 0), (2500, -5), (6000, -8), (12000, -12)]; ez = nox(564893, 0, 26.2, 8, .36, [(60, -8), (300, -3), (1500, 0), (5000, -3), (12000, -8)], sol=.08) + nox(556042, 0, 20, 4, .36, [(60, -8), (300, -3), (12000, -3)], sol=.08)
    ezik = lambda L, g: [(koy(p.copy(), ez[i][0], .006, g * zarf(p, 40).max() / zarf(ez[i][0], 40).max()), l, n) for i, (p, l, n) in enumerate(L)]
    yazdir("toprak_yuru", ezik(sec(adaylar(278910, sessiz=S["toprak"], ek=TO, guc=2.), 6), .75), YUR, [564893, 556042]); yazdir("toprak_kos", ezik(sec(adaylar(278925, sessiz=S["toprak"], ara=.26, uz=.27, ek=TO, guc=2., on=.1, sol=.08, kes=.7), 6), .65), KOS, [564893, 556042])
    # inişler
    Y = lambda no, t, uz, ek=N: egri(ust(oku(no, t, t + uz), 40), ek)
    def tepe_bul(no, a, b, uz=.42, ek=N):
        x = oku(no, a, b); i = int(np.argmax(zarf(ust(x, 100), 10))); z = zarf(ust(x, 100), 6); k = i
        while k > 1 and z[k] > z[i] * .08 and i - k < .05 * H: k -= 1
        return bas_son(Y(no, a + k / H, uz, ek), 3, 40)
    inis("cim", [tepe_bul(556042, 34.8, 36), tepe_bul(556042, 36.2, 37.5)], [556042]); inis("kum", [koy(p, dip, .01, .7 * zarf(p, 30).max() / zarf(dip, 30).max()) for p in (tepe_bul(564893, 36.8, 37.6, ek=KU), tepe_bul(564893, 41.9, 42.8, ek=KU))], [564893, 558812]); inis("karo", [p + 1.1 * alt(p, 190) for p in (tepe_bul(555868, 18.4, 19.9), tepe_bul(555868, 20.2, 21.6))], [555868])
    tas = [tepe_bul(558812, 72.2, 73.3), tepe_bul(558812, 75.2, 76.2)]; tas = [p + 1.1 * alt(p, 190) for p in tas]; inis("parke", tas, [558812])
    kir = [ust(tepe_bul(556002, 48.4, 49.2, .3), 1500), ust(tepe_bul(556002, 50.7, 51.4, .3), 1500)]; inis("asfalt", [p + 0 for p in [koy(t.copy(), k, .004, .35 * np.abs(t).max() / np.abs(k).max()) for t, k in zip(tas[::-1], kir)]], [558812, 556002])
    A = adaylar(463664, 11, 25, None, 2., .45, None, 1., .15, .2); A = sorted(A, key=lambda q: -gurluk(q[0]))[:2]; inis("ahsap", [q[0] for q in A], [463664])
    inis("metal", [cift(met(a, c, .9, 1.4)[0], met(b, d, .94, 1.2)[0], t) for a, b, c, d, t in ((0, 2, 0, 1, .03), (4, 5, 2, 3, .038))], [480641, 463649, 463666])
    T = sec(adaylar(278925, sessiz=S["toprak"], ara=.26, uz=.3, guc=2., ek=TO), 6); T = ezik(T, .8); inis("toprak", [cift(T[0][0] + 1.2 * alt(T[0][0], 200), T[1][0], .03), cift(T[2][0] + 1.2 * alt(T[2][0], 200), T[3][0], .038)], [278925, 564893])
    T = sec(adaylar(271880, sessiz=S["hali"], ara=.26, uz=.3, guc=2., ek=[(60, 7), (200, 5), (700, 0), (1500, -6), (4000, -13), (12000, -22)]), 6); inis("hali", [cift(T[0][0], T[1][0], .03), cift(T[2][0], T[3][0], .037)], [271880])
    # yerde kayma: kumaş ve ayakkabı sürtmesi (çim, kum, taş sürtmeleri üst üste)
    for i, (a, b, c) in enumerate(((48.75, 57.35, 63.0), (51.05, 59.4, 64.85), (54.65, 60.5, 66.55))):
        r = np.zeros(int(.72 * H)); p = perde(Y(556042, a, .62), .86); koy(r, bas_son(p, 25, 160), 0, 1 / zarf(p, 50).max()); p = Y(564893, b, .6); koy(r, bas_son(p, 60, 200), .05, .7 / zarf(p, 50).max()); p = Y(558812, c, .5); koy(r, bas_son(p, 40, 150), .02, .28 / zarf(p, 50).max())
        cik(f"{ORT}Adim/kay_{i + 1}.wav", egri(r, [(60, 2), (200, 1), (3000, -1), (10000, -4)]), [556042, 564893, 558812], gur=-20, tp=-4, bas=12, son=140)
    # dinleme şeridi
    os.makedirs(f"{TAS}/_dinle", exist_ok=True)
    for ad in ("cim", "toprak", "parke", "asfalt", "kum", "ahsap", "karo", "metal", "hali"):
        r = []
        for t, n, ar in (("yuru", 6, .55), ("kos", 6, .36), ("inis", 2, .8)):
            for i in range(n): p = oku(f"{TAS}/{ORT}Adim/{ad}_{t}_{i + 1}.wav"); s = np.zeros(max(int(ar * H), len(p) + 10)); s[:len(p)] = p; r.append(s)
            r.append(np.zeros(int(.6 * H)))
        yaz(f"{TAS}/_dinle/{ad}.wav", np.concatenate(r))
    r = np.concatenate([np.concatenate([oku(f"{TAS}/{ORT}Adim/kay_{i}.wav"), np.zeros(H // 2)]) for i in (1, 2, 3)]); yaz(f"{TAS}/_dinle/kay.wav", r)
