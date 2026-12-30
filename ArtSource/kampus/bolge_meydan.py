"""CL Meydanı çevresi: CL, MUSIC, MECH, SCT1-3, LIBRARY, FBE, RD, FBENEW, DAUKOOP. Kaynak: 2017 hava fotoğrafı, 2019 Street View, 2026 uydu."""
from kampus_kit import *
import kampus_kit as K
from kampus_ince import *   # pencere, klima, yazi, cephe bundan sonra ince işçilikli olanlar


# ---------------------------------------------------------------- bölge yardımcıları
def govde(P, **kw):
    """kutle, ama her köşe kendi kenarının düzenini taşır: (x, y[, düzen[, parça]]). Parça > 1 ise kenar eşit bölünür ve her parça düzeni ayrı ortalar (ikişerli pencere gibi)."""
    plan, ken, n = [], {}, len(P)
    for i, q in enumerate(P):
        x, y = q[:2]; c = q[2] if len(q) > 2 else None; k = q[3] if len(q) > 3 else 1; x2, y2 = P[(i + 1) % n][:2]
        for j in range(k): ken[len(plan)] = c; plan.append((x + (x2 - x) * j / k, y + (y2 - y) * j / k))
    kw.setdefault("cephe", None); return kutle(plan, kenar=ken, **kw)


def halka(plan, z0, z1, cik, renk="Krem"): plaka(genislet(plan, cik), z0, z1, renk, ic=[plan])


def kusak(yol, z0, z1, cik, renk, ic=.05):
    """Açık yol boyunca dışa taşan şerit. Yol binanın saat yönünün tersine gittiği sırada verilir (dışarısı sağda)."""
    for (x0, y0), (x1, y1) in zip(yol, yol[1:]):
        L = math.dist((x0, y0), (x1, y1)); a = math.degrees(math.atan2(y1 - y0, x1 - x0))
        with yerel(x0, y0, a): kutu((L / 2, -(cik - ic) / 2, (z0 + z1) / 2), (L + 2 * cik - .002, cik + ic, z1 - z0), renk)


def egik(plan, z0, ust, duvar="Beyaz", cati="BeyazKirli", tavan=False, kati=True):
    """Üst köşelerinin her biri ayrı yükseklikte olan gövde. İlk nokta kırımın başladığı köşedir (çatı ondan yelpaze gibi açılır)."""
    P = [K._g(p) for p in plan]; z0 = K._z(z0); U = [K._z(z) for z in ust]; n = len(P); q = lambda i: (*P[i], U[i]); K._S["plan"].append((P, [], z0, max(U)))
    for M in (K._S["L0"], K._S["L1"]):
        for i in range(n):
            j = (i + 1) % n; L = math.dist(P[i], P[j]); s = min(L / 24, 1)
            K._dortgen(M, duvar, [(*P[i], z0), (*P[j], z0), q(j), q(i)], [(0, 0), (s, 0), (s, .95), (0, .95)], [(0, z0), (L, z0), (L, U[j]), (0, U[i])])
        for i in range(1, n - 1): T = [q(0), q(i), q(i + 1)]; K._dortgen(M, cati, T, [(.5, .9)] * 3, [t[:2] for t in T])
        if tavan: K._kapak(M, "BeyazKirli", P, z0, (), True)
    if kati:
        for i in range(n): j = (i + 1) % n; K._S["C"].yuz([(*P[i], z0), (*P[j], z0), q(j), q(i)], "c", None)
        for i in range(1, n - 1): K._S["C"].yuz([q(0), q(i), q(i + 1)], "c", None)
        if tavan: K._cap_c(P, z0)


def kolon(x, y, z0, z1, en=.55, alt=None, alt_h=1.2):
    kolonlar([(x, y)], z0, z1, en)
    if alt: kutu((x, y, z0 + alt_h / 2), (en + .05, en + .05, alt_h), alt)


def yarik(x, y, en, zler, yon, z0, z1, cik=.55, kal=.18, koyu="GriAcik"):
    """CL kulelerindeki gölgeli düşey girinti: koyu şerit ve kat hizalarında dışarı taşan küçük tablalar."""
    with yerel(x, y, yon):
        with yerel(don=90):
            cita(-en / 2, en / 2, z0, z1, .025, koyu, uzak=True, yuz="o")
            for z in zler: cita(-en / 2 - .15, en / 2 + .15, z - kal / 2, z + kal / 2, cik, "Beyaz", uzak=True)


def uzak_alin(plan4, z, yuk, mahya, sacak, renk, kal):
    """besik() saçak bordürünü yalnızca yakın modele çizer; SCT'nin mavi bordürü uzaktan da görünsün diye uzak modele de ekler."""
    (x0, y0), (x1, y1) = plan4[0], plan4[2]; L, W = (x1 - x0, y1 - y0)[::1 if not mahya else -1]; za = z - yuk / (W / 2) * sacak; h = W / 2 + sacak
    with yerel((x0 + x1) / 2, (y0 + y1) / 2, 90 * mahya):
        u = L / 2 + sacak; q = lambda x, y, t: (*K._g((x, y)), K._z(t)); zr = z + yuk
        for a, b, ta, tb in (((-u, -h), (u, -h), za, za), ((u, h), (-u, h), za, za), ((u, -h), (u, 0), za, zr), ((u, 0), (u, h), zr, za), ((-u, h), (-u, 0), za, zr), ((-u, 0), (-u, -h), zr, za)): K._dortgen(K._S["L1"], renk, [q(*a, ta - kal), q(*b, tb - kal), q(*b, tb), q(*a, ta)], [(.3, .5), (.7, .5), (.7, .6), (.3, .6)])


def catili(plan4, kat, z, yuk, mahya, sacak=.6, renk="Kiremit", kal=.26, cplan=None, inis=(-1, 1), **kw):
    """Beşik çatılı gövde. Duvar çatının 14 cm altında biter, araya düz bir kuşak girer; böylece dikey nervürler saçaktan dışarı çıkmaz."""
    kutle(plan4, kat=kat, kat_h=(z - .14) / kat, parapet=0, cati=None, esya=False, **{"cephe": None, **kw}); a, b = ((0, .05), (.05, 0))[mahya]; (x0, y0), (x1, y1) = plan4[0], plan4[2]; plaka(dik(x0 + a, y0 + b, x1 - a, y1 - b), z - .14, z - .004, "Beyaz"); besik(cplan or plan4, z, yuk, mahya=mahya, sacak=sacak, kenar_renk=renk, kal=kal)
    if renk == "MaviOkul": uzak_alin(cplan or plan4, z, yuk, mahya, sacak, renk, kal)
    cati_oluk(cplan or plan4, z, yuk, mahya, sacak, inis)


def masa(x, y, z=0, don=0, renk="Kahve"):
    with yerel(x, y, don, z):
        kutu((0, 0, .72), (1.7, .75, .07), renk, uzak=False); kutu((0, 0, .36), (.12, .5, .68), "Antrasit", uzak=False)
        for s in (-1, 1): kutu((0, s * .72, .43), (1.7, .32, .06), renk, uzak=False); kutu((0, s * .72, .2), (.1, .24, .4), "Antrasit", uzak=False)


def canak(x, y, z, r=1.2, direk=1.5, renk="Beyaz"): silindir(x, y, z, z + direk - .25, .08, "Metal", n=6, uzak=False); silindir(x, y, z + direk - .25, z + direk, .08, "Metal", n=12, r2=r * .25, uzak=False); silindir(x, y, z + direk, z + direk + r * .55, r * .25, renk, n=12, r2=r, ust=True)


def egik_canak(x, y, z, r, yon, egim=35, renk="Beyaz", n=16):
    """Büyük uydu çanağı: yon yönüne ve egim derece yukarı bakar."""
    d = np.array(K._yon(yon)); c, s = math.cos(math.radians(egim)), math.sin(math.radians(egim)); f = np.array([d[0] * c, d[1] * c, s]); a = np.array([-d[1], d[0], 0]); b = np.cross(f, a); o = np.array([*K._g((x, y)), K._z(z)]); silindir(x, y, z - r - 1.3, z, .12, "Metal", n=8)
    h = [o + f * r * .32 + r * (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) for i in range(n)]; u = o + f * r * .95
    for M in (K._S["L0"], K._S["L1"]):
        for i in range(n): p, q = h[i], h[(i + 1) % n]; K._dortgen(M, renk, [tuple(p), tuple(q), tuple(o)], [(.3, .55), (.7, .55), (.5, .8)]); K._dortgen(M, renk, [tuple(q), tuple(p), tuple(o - f * .03)], [(.5, .4)] * 3)
    for i in (0, n // 3, 2 * n // 3): K._cubuk(h[i][:2], u[:2], h[i][2], .03, "Metal", u[2])


# ================================================================ CL, Merkezi Derslikler
CL_PEN = cephe("dortlu", ara=2.25, en=1.5, boy=2.25, den=.95, denizlik=False, gir=.32)
CL_DEN = (4.4 + .95, 8.4 + .95)


def _cl_bant(plan, ust, kalin=.95):
    """Turuncu somon saçak bandı ve üstündeki ince krem dudak."""
    halka(plan, ust - kalin, ust, .14, "Somon"); halka(plan, ust, ust + .2, .32, "Krem")


@bina("CL")
def cl():
    ZH, KH = 4.4, 4.0; UST = ZH + 2 * KH
    with yerel(109.12, -294.23, 37.5):
        # ---------------- güney (batı) kolu
        P = dik(4.3, -84, 32.3, -57); S = {**CL_PEN, "say": 12}
        kutle(P, kat=2, kat_h=KH, taban=ZH, cephe=None, kenar={1: S, 3: S}, tavan=True, esya=False); _cl_bant(P, UST + .72)
        for k in (1, 3): nervurler(P[k], P[(k + 1) % 4], 12, 2.25, ZH, UST - .2, denizlik=CL_DEN)
        plaka(P, 0, .45, "BejTas", "Krem", kati=True); cevre(P, ZH, ZH + .22, .08, atla=(0, 2))
        for y in (-83.2, -76.7, -70.2): kutu((18.3, y, ZH - .2), (27, .42, .4), "Beyaz", uzak=False)   # revak tavanının kirişleri ve armatürleri (CL_05 fotoğrafı)
        for x in (4.95, 14, 23, 31.65): kutu((x, -73.6 if 5 < x < 31 else -70.5, ZH - .2), (.42, 20 if 5 < x < 31 else 26.6, .4), "Beyaz", uzak=False)
        for x in (9.5, 18.5, 27.3):
            for y in (-79.9, -73.4, -67): isik(x, y, ZH)
        for x in (4.95, 14, 23, 31.65):
            for y in (-83.2, -76.7, -70.2, -63.7, -57.5):
                kafe_kolonu = y == -63.7 and x in (14, 23)
                kolon(x, y, .45, ZH, .62, None if kafe_kolonu else "Somon")
        merdiven(4.3, -72.5, 12, 3, 180, .15, .34, "Krem"); merdiven(32.3, -79.9, 5.4, 3, 0, .15, .34, "Krem"); merdiven(32.3, -60.6, 5, 3, 0, .15, .34, "Krem")
        for a, b in (((32.1, -73.4), (32.1, -63.9)),): kutu(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .75), (.25, abs(a[1] - b[1]), .6), "Beyaz", kati=True); korkuluk([a, b], 1.05, .5, "Kirmizi", 1.9, 2)
        kutu((4.5, -61, .75), (.25, 6.2, .6), "Beyaz", kati=True); korkuluk([(4.5, -64), (4.5, -57.9)], 1.05, .5, "Kirmizi", 2, 2); korkuluk([(4.5, -83), (4.5, -78.6)], .45, 1, "Kirmizi", 2, 2)
        kutle(dik(9, -62.5, 27.5, -57.1), kat=1, kat_h=ZH - .02, cati=None, parapet=0, cephe=None)
        # DAÜ'nün 2026 etkinlik fotoğrafı: iki sıra açık yazı, mavi pano, somon alın ve metal üst kenar.
        # Saçak mevcut iki kolonun üzerinde, vitrinin üstünden başlar.
        kutu((18.5, -62.61, 3.78), (7.6, .24, .98), "MaviKoyu")
        yazi("MERKEZİ DERSLİKLER", 18.5, -62.73, 3.99, .29, "Krem", 270)
        yazi("KAFETERYASI", 18.5, -62.73, 3.56, .29, "Krem", 270)
        kutu((18.5, -63.33, 4.34), (10.2, 1.72, .16), "BeyazKirli")
        kutu((18.5, -64.18, 4.16), (10.2, .18, .39), "Somon")
        kutu((18.5, -64.21, 4.36), (10.25, .17, .07), "Metal", uzak=False)
        for x in (14, 23): kutu((x, -63.82, 3.95), (.72, .91, .32), "Somon", uzak=False)
        # Aynı cephedeki ahşap kayıtlar, armatürler ve kırmızı servis vitrini.
        # Fotoğraftaki geçici etkinlik masası ve afişler sabit modele girmez.
        for x in (15.3, 18.5, 21.7):
            silindir(x, -63.29, 4.19, 4.27, .145, "Metal", 8, uzak=False)
        # Cam yüzeyleri gerçek kasalara oturt. Geniş alüminyum denizlikle ahşap doğrama
        # arka duvardan dışarı taşar. Üst bandın derzi ve dükkân eşiği ayrı.
        pencere(11.38, -62.56, .74, 4.14, 2.49, "petrol", 270, "PanelKahve")
        for i in range(4):
            x = 15.725 + 1.85 * i
            pencere(x, -62.61, 1.09, 1.74, 2.14, "petrol", 270, "PanelKahve")
            kutu((x, -62.59, .78), (1.84, .16, .63), "Kahve", uzak=False)
            kutu((x, -62.68, .79), (1.65, .04, .42), "PanelKahve", uzak=False)
        kutu((18.5, -62.84, 1.11), (7.56, .78, .10), "KahveKoyu", uzak=False)
        kutu((18.5, -62.84, 1.17), (7.56, .79, .03), "Metal", uzak=False)
        kutu((18.5, -62.82, 3.29), (7.68, .13, .05), "Metal", uzak=False)
        for x in (14.8, 16.65, 18.5, 20.35, 22.2):
            with yerel(x, -62.62): cita(-.05, .05, 1.1, 3.29, .18, "Kahve", yuz="oy"); cita(-.035, .035, .79, 1.07, .54, "Antrasit", yuz="oyd")
        kutu((25.35, -62.68, 2.39), (4.05, .36, 3.90), "Kirmizi", kati=True)
        kutu((25.35, -62.865, .55), (4.08, .12, .2), "Antrasit")
        pencere(26.0, -62.88, .68, 2.42, 2.46, "petrol", 270, "Antrasit")
        kutu((26, -62.965, .76), (2.46, .10, .15), "Antrasit", uzak=False)
        kutu((26, -62.98, 1.9), (.05, .10, 2.36), "Metal", uzak=False)
        for x in (25.89, 26.11):
            silindir(x, -63.06, 1.29, 1.77, .024, "Metal", 8, uzak=False)
            for z in (1.32, 1.74): kutu((x, -62.99, z), (.04, .14, .04), "Metal", uzak=False)
        yazi("Telsim", 24.62, -62.885, 3.68, .39, "Beyaz", 270, .018)
        kutu((25.35, -62.89, 3.25), (4.07, .12, .055), "Bordo", uzak=False)
        kutu((25.35, -63.06, 4.32), (4.21, .96, .12), "BeyazKirli")
        for x in (9.5, 18.5, 27.5):
            for y in (-80, -73.3, -67):
                # Saçak altı oturma grupları. Tablalar, kayıtlar, çift ayaklar ve pabuçlar.
                with yerel(x, y, 90, .45):
                    for d, h, en, n in ((0, .72, .74, 2), (-.72, .43, .32, 1), (.72, .43, .32, 1)):
                        for j in range(n):
                            kutu((0, d + en * ((j + .5) / n - .5), h), (1.7, en / n - .009, .053), "Bordo", uzak=False)
                    for t in (-.57, .57): kutu((t, 0, .35), (.07, .1, .7), "Antrasit", uzak=False); kutu((t, 0, .37), (.06, 1.66, .07), "Antrasit", uzak=False)
        # güney ucu kulesi
        A = [(7.1, -91.7), (22.2, -91.7), (22.2, -91.2), (30.4, -91.2), (30.4, -84), (7.1, -84)]; kutle(A, kat=3, zemin_h=ZH, kat_h=KH, cephe=None, esya=False); halka(A, UST + .72, UST + .84, .12, "Krem")
        for k, z in enumerate((.95, 5.3, 9.3)):
            pencere(17.3, -91.7, z, 4.2, 2.9, "izgara", 270); pencere(7.1, -88.6, z, 2.2, 2.9, "izgara", 180); pencere(7.1, -84.9, z + .3, .8, 2.4, "dar_uzun", 180); pencere(30.4, -87.3, z, 1.8, 2.7, "izgara", 0); pencere(30.4, -89.7, z, .8, 2.7, "dar", 0)
        kutu((13.6, -91.9, 7.7), (.45, .4, 9.6), "Metal"); yarik(30.4, -84.6, .5, (), 0, .6, 12); yarik(22.8, -91.2, .5, (4.3, 8.3, 12.3), 270, .4, 12.6, .7); yarik(7.1, -91.2, .7, (4.3, 8.3, 12.3), 180, .4, 12.6, .9)
        # kolun kökündeki yüksek merdiven bloğu
        B = dik(6.5, -57.2, 29.7, -48); BU = kutle(B, kat=4, zemin_h=ZH, kat_h=KH, cephe=None, esya=False); _cl_bant(B, BU + .72)
        for z in (5.3, 9.3, 13.2): pencere(29.7, -54.6, z, 1.7, 2.3, "izgara", 0); pencere(6.5, -55.9, z - .2, .85, 2.5, "dar_uzun", 180)
        pencere(29.7, -54.6, 1, 1.7, 2, "parmaklik", 0); pencere(6.5, -55.9, 1.1, .85, 2.4, "dar_uzun", 180); pencere(20.5, -57.2, 13.9, 4.6, 1.3, "izgara", 270); pencere(12.2, -57.2, 13.9, .7, 1.4, "dar", 270)
        yarik(29.7, -50.6, 2.2, (4.3, 8.3, 12.3), 0, .3, 15.6); yarik(6.5, -49.2, 1.4, (4.3, 8.3, 12.3), 180, .3, 15.6); kutu((29.95, -48.4, 8.2), (.7, .8, 16.4), "Beyaz"); depo(11, -52, BU); depo(11, -53.6, BU); canak(24, -51, BU, .9)
        # iki katlı bağlantı
        kutle(dik(6.5, -48, 29.6, -41), kat=2, zemin_h=ZH, kat_h=KH, cephe=None); pencere(29.6, -46, 5.5, 2.4, 1.4, "ikili", 0); pencere(29.6, -46, 1.1, 2.6, 1.8, "parmaklik", 0); klima(29.62, -44.2, 5.4, 0); klima(29.62, -47.2, 4.9, 0); klima(29.62, -43.4, 5.2, 0)
        kutle(dik(28.2, -43.2, 31, -41.1), kat=1, kat_h=6.9, duvar="GriAcik", cephe=None, parapet=.1, esya=False)
        for z in (1.4, 2.8, 4.2, 5.6): kutu((29.6, -43.215, z), (2.8, .02, .03), "Gri", uzak=False)
        # ---------------- orta: alçak gövde, dört altıgen amfi, tepe ışıklığı
        kutle([(1.5, -39.5), (32, -39.5), (32, -36.2), (37.6, -30.6), (41, -30.6), (41, -4.2), (10, -4.2), (10, -9), (1.5, -9)], kat=1, kat_h=8.4, cephe=None, parapet=.4, esya=False)
        def amfi(pl, z0=0, **k): X, Y = pl[0]; egik(pl, z0, [13.1 - .24 * min(abs(x - X), abs(y - Y)) for x, y in pl], cati="GriAcik", **k)
        W = [(0, 0), (0, -22), (10, -22), (15.5, -16.8), (18.6, -12.6), (24.4, -9), (24.4, 0)]; amfi(W, 4.2, tavan=True)
        egik([(0, -8), (0, -22), (10, -22), (15.5, -16.8), (18.6, -12.6), (24.4, -9), (24.4, 0), (9, 0), (9, -8)], 0, [4.2] * 9)
        amfi([(0, -41.6), (18.6, -41.6), (18.6, -29), (12.6, -23.6), (0, -23.6)]); amfi([(41.9, -2.7), (25.4, -2.7), (25.4, -11), (30.6, -16.4), (41.9, -16.4)])
        O = [(42, -40.8), (42, -24.9), (38.4, -22.6), (31, -22.6), (25.4, -29), (25.4, -40.8)]; amfi(O, 3.7, tavan=True)
        # meydan girişi: köşesi havada, altında geri çekilmiş camlı üç yüz
        egik([(33, -40.8), (33, -36.6), (38, -31.6), (42, -31.6), (42, -24.9), (38.4, -22.6), (31, -22.6), (25.4, -29), (25.4, -40.8)], 0, [3.7] * 9)
        for i, k in ((1, 0), (2, .35)): plaka([(32.6, -40.8 - k), (42 + k, -40.8 - k), (42 + k, -31.2), (38, -31.6), (33, -36.6)], 0, .32 - .16 * (i - 1), "Bej", kati=True)
        kusak([(29.9, -40.8), (42, -40.8), (42, -29)], 3.7, 5.05, .07, "Somon")
        yazi("MERKEZİ DERSLİKLER", 36, -40.85, 4.68, .4, "Bordo", 270); yazi("CENTRAL LECTURE HALLS (CL)", 36, -40.85, 4.1, .4, "Bordo", 270); yazi("CENTRAL LECTURE HALLS (CL)", 42.05, -35.2, 4.38, .38, "Bordo", 0)
        for x, y in ((36.6, -39.6), (40.8, -35.4)): silindir(x, y, .32, 3.7, .42, "Somon", n=14, kati=True)
        camcephe([(33.03, -36.62), (33.03, -40.6)][::-1], .32, 3.3, "camduvar", 1.4); camcephe([(33.13, -36.53), (37.93, -31.73)], .32, 3.3, "camkapi", 1.7); camcephe([(38.1, -31.63), (41.9, -31.63)], .32, 3.3, "camduvar", 1.4)
        pencere(35.2, -40.8, 7.5, .85, 2, "dar", 270); pencere(42, -33.6, 7.5, .85, 2, "dar", 0)
        # dört amfinin sağır duvarları: harpuşta, kat fugaları, subasman, yağmur inişleri, panjurlar, kaçış kapıları (kapı ve panjur yerleri tahmin)
        for a, b, zem in (((0, 0), (0, -22), 0), ((24.4, 0), (0, 0), 0), ((0, -23.6), (0, -41.6), 1), ((0, -41.6), (18.6, -41.6), 1), ((41.9, -2.7), (25.4, -2.7), 1), ((25.4, -40.8), (42, -40.8), 0), ((42, -40.8), (42, -24.9), 0)):
            with cep(a, b) as L:
                cita(-.1, L + .1, 12.98, 13.24, .1); alt = .4 if zem else 5.6; n = max(2, round(L / 5.6)); derz(L, (5.8, 9.4), [L * i / n for i in range(1, n)], alt, 12.98)
                if zem: cita(0, L, -.05, .34, .05, "BetonKoyu")
                for s in (.3, L - .3): oluk(s, 12.6, .12 if zem else 5.7)
                for i in range(1, n, 2): menfez(L * (i + .5) / n, 11.4, 1.5, .7)
        with cep((0, 0), (0, -22)) as L: cita(9.5, L, -.05, .34, .05, "BetonKoyu"); servis_kapi(17.2, 1.7, 2.3); menfez(12.6, 2.9); projektor(3, .2, 13.1, 270)
        with cep((24.4, 0), (0, 0)) as L: cita(0, 14.6, -.05, .34, .05, "BetonKoyu"); servis_kapi(5.2, 1.7, 2.3); menfez(10.4, 2.9, 1.4); projektor(L - 3, .2, 13.1, 270)
        with cep((0, -23.6), (0, -41.6)): servis_kapi(6.2, 1.7, 2.3); klima(10.2, 0, 3.1); klima(11.6, 0, 3.1)
        with cep((0, -41.6), (18.6, -41.6)): servis_kapi(4.2, 1.7, 2.3); menfez(1.8, 2.9)
        with cep((41.9, -2.7), (25.4, -2.7)): menfez(4.2, 2.9, 1.4); menfez(6.4, 2.9, 1.4)
        # yol köşesi girişi (batı)
        for i in range(4): plaka(dik(-.36 * i, -8, 9, .36 * i), 0, .64 - .16 * i, "Bej", kati=True)
        kusak([(10.4, 0), (0, 0), (0, -9.4)], 4.2, 5.5, .07, "Somon")
        for x, y, a in ((4.9, .05, 90), (-.05, -4.7, 180)): yazi("MERKEZİ DERSLİKLER", x, y, 5.13, .38, "Bordo", a); yazi("CENTRAL LECTURE HALLS (CL)", x, y, 4.57, .38, "Bordo", a)
        for x, y in ((1, -1), (5.4, -1), (1, -5.6)): silindir(x, y, .64, 4.2, .4, "Somon", n=14, kati=True)
        camcephe([(8.97, -.3), (8.97, -7.8)], .64, 3.9, "camduvar", 1.9); camcephe([(8.8, -7.97), (2.8, -7.97)], .64, 3.6, "camkapi", 2)
        for z in (3.2, 7.6): pencere(0, -39.6, z, .9, 1.7, "parmaklik", 180); pencere(31.6, -2.7, z, .9, 1.7, "parmaklik", 90)
        # tepe ışıklığı ve havalandırma
        silindir(20.6, -19.6, 8.4, 9.5, 7.4, "Beyaz", n=12); D = [(20.6 + 7.7 * math.cos(math.radians(30 * i)), -19.6 + 7.7 * math.sin(math.radians(30 * i))) for i in range(12)]
        for M in (K._S["L0"], K._S["L1"]):
            for i in range(12):
                a, b = K._g(D[i]), K._g(D[(i + 1) % 12]); t = K._g((20.6, -19.6)); K._dortgen(M, "BetonKoyu" if i % 2 else "BejTas", [(*a, 9.5), (*b, 9.5), (*t, 12.7)], [(.2, .3), (.8, .3), (.5, .8)])
        for i in range(12): K._cubuk(K._g(D[i]), K._g((20.6, -19.6)), 9.56, .07, "Beyaz", 12.78)
        silindir(20.6, -19.6, 12.6, 13, .35, "Beyaz", n=10)
        for x, y, a, l in ((10, -26, 40, 6), (27.6, -8.5, 95, 5), (24, -34, 90, 7), (22, -37, 0, 6), (29.5, -19.5, 0, 7), (36, -19.6, 0, 6)):
            with yerel(x, y, a): kutu((0, 0, 9.5), (l, .8, .8), "Metal"); kutu((l / 2, 0, 9), (.9, .9, 1.4), "Metal"); kutu((-l / 2 - .6, 0, 9.3), (1.6, 1.6, 1.8), "GriAcik")
        # ---------------- kuzey (doğu) kolu
        C4 = dik(41.9, -24.8, 48.95, -2.6); CU = kutle(C4, kat=4, zemin_h=ZH, kat_h=KH, cephe=None, esya=False); _cl_bant(C4, CU + .72)
        for z in (1.1, 5.4, 9.4, 13.3):
            pencere(44.7, -24.8, z, 1.05, 1.6, "ikili", 270); pencere(47.2, -24.8, z, 1.6, 1.9, "dortlu", 270)
            if z > 2: pencere(44.4, -2.6, z, 1, 1.6, "ikili", 90); pencere(46.6, -2.6, z, 1, 1.6, "ikili", 90)
        for z in (7.6, 11.6): klima(44.4, -2.58, z, 90)
        yarik(42.8, -24.8, 1.1, (4.3, 8.3, 12.3), 270, .3, 15.6); yarik(42.7, -2.6, .9, (4.3, 8.3, 12.3), 90, .3, 15.6); yarik(48.3, -2.6, .9, (4.3, 8.3, 12.3), 90, .3, 15.6)
        sacak(dik(41.6, -2.6, 49.4, 1.2), 3.55, .2); kusak([(49.4, -2.5), (49.4, 1.2), (41.6, 1.2), (41.6, -2.5)], 3.4, 4.1, .1, "Somon"); kolonlar([(42.1, .7), (48.9, .7)], 0, 3.55, .4); pencere(45.5, -2.6, 0, 3, 2.7, "camkapi", 90)
        silindir(45.5, -9, CU, CU + 1.2, 1.35, "BeyazKirli", n=14); silindir(45.5, -9, CU + 1.2, CU + 2.1, 1.35, "Beyaz", n=14, r2=.75); silindir(45.5, -9, CU + 2.1, CU + 2.4, .75, "Beyaz", n=14, r2=0); canak(44, -13, CU, .9)
        for y, w, h in ((-19.6, 4.6, 2.2), (-13.6, 4.6, 2.2), (-6.2, 3.6, 2.2)):  # yüksek bloğun kol çatısına bakan yüzündeki panolar, kapı ve çatı merdiveni
            with yerel(48.95, y, 90):
                for z0, z1 in ((14.35 - h / 2, 14.47 - h / 2), (14.23 + h / 2, 14.35 + h / 2)): cita(-w / 2, w / 2, z0, z1, .1, "GriAcik", yuz="oud")
                for s in (-w / 2, w / 2 - .12): cita(s, s + .12, 14.35 - h / 2, 14.35 + h / 2, .1, "GriAcik", yuz="oy")
        pencere(48.95, -10, UST + .1, .9, 2, "kapi", 0); kutu((50.3, -8.6, 14.6), (.5, .12, 5.2), "BejTas", 0, 0); kutu((50.3, -8.1, 14.6), (.5, .12, 5.2), "BejTas", 0, 0); [K._cubuk(K._g((50.3, -8.6)), K._g((50.3, -8.1)), 12.6 + .45 * i, .03, "BejTas") for i in range(10)]
        for x0, x1, y0, y1, c in ((48.9, 68.9, -28, -1.1, {**CL_PEN, "say": 8}), (68.9, 74.3, -26.7, -2.4, cephe("izgara", ara=2.3, en=2.25, boy=3.2, den=.45, denizlik=False)), (74.3, 101.5, -28, -1.1, {**CL_PEN, "say": 12})):
            P = dik(x0, y0, x1, y1); kutle(P, kat=2, kat_h=KH, taban=ZH, cephe=None, kenar={0: c, 2: c}, tavan=True, cati="BeyazKirli", esya=False); _cl_bant(P, UST + .72)
            for k in (0, 2) if c["say"] else (): nervurler(P[k], P[(k + 1) % 4], c["say"], 2.25, ZH, UST - .2, denizlik=CL_DEN)
        for x in range(53, 101, 4): kutu((x, -14.5, UST + .06), (.12, 25, .12), "GriAcik", uzak=False)
        plaka(dik(48.95, -28, 101.5, -1.1), 0, .06, "Krem", kati=True)
        for x in (54.5, 61.2, 67.9, 75.2, 81.9, 88.6, 95.3):
            for y in (-27.4, -19.2, -9.9, -1.7): kolon(x, y, .06, ZH, .6, "Somon")
            if 61 < x < 90: kutu((x, -14.55, ZH - .22), (.44, 25.3, .44), "Beyaz", uzak=False)   # açık geçidin kirişleri
        for y in (-19.2, -9.9): kutu((76.3, y, ZH - .17), (31.2, .4, .34), "Beyaz", uzak=False)
        for x in (64.5, 71.5, 78.5, 85.2):
            for y in (-20.8, -8.2): isik(x, y, ZH, 1.5)
        for a, b in (((48.95, -28), (101.5, -28)), ((101.5, -1.1), (48.95, -1.1))):
            with cep(a, b) as L: cita(0, L, ZH, ZH + .22, .08)
        V = cephe("vitrin", ara=3.3, en=3, boy=2.6, den=.45, denizlik=False)
        kutle(dik(48.9, -25.6, 60.6, -3.4), kat=1, kat_h=ZH - .02, cati=None, parapet=0, cephe=None, kenar={0: V, 1: {**V, "den": .95, "boy": 2.3}, 2: cephe("dar", ara=2.6, en=1.2, boy=.8, den=2.4)})
        for k in range(5): kutu((60.6 + .17 * (5 - k), -14.5, .06 + .075 * (k + 1)), (.34 * (5 - k), 17.5, .15 * (k + 1)), "Bej", kati=True)
        yazi("COPY CENTER", 60.66, -19.5, 3.75, .42, "Kirmizi", 0); yazi("DENİZ KIRTASİYE", 60.66, -9.5, 3.75, .42, "MaviKoyu", 0); yazi("DENİZ PLAZA", 57.9, -25.67, 3.75, .45, "MaviKoyu", 270)
        kutle(dik(92, -25.6, 101.55, -4.2), kat=1, kat_h=ZH - .02, cati=None, parapet=0, cephe=None, kenar={0: V, 2: V, 3: V})
        yazi("KANTİN", 91.94, -14.8, 3.75, .5, "Kirmizi", 180); yazi("CAFE", 96.8, -25.67, 3.75, .5, "Bordo", 270); yazi("BOOKSTORE", 97, -4.13, 3.75, .42, "MaviKoyu", 90)
        kutu((71.6, .9, 3.3), (6.4, 4, .12), "Yesil"); kusak([(74.8, -1), (74.8, 2.9), (68.4, 2.9), (68.4, -1)], 3, 3.6, .06, "Yesil"); kolonlar([(68.8, 2.6), (74.4, 2.6)], 0, 3.25, .12, "Antrasit")
        for x, y in ((71, -22), (78.5, -23.3), (85.2, -23.3), (78.5, -14.5), (85.2, -14.5), (78.5, -5.6), (85.2, -5.6)): masa(x, y, .06, 0, "Yesil")
        # doğu ucu kulesi, beş sıra
        D5 = dik(101.5, -26.2, 108.3, -4.5); DU = kutle(D5, kat=5, kat_h=3.32, cephe=None, esya=False); _cl_bant(D5, DU + .72, 1.05); L5 = [3.32 * k for k in range(5)]
        for k, z in enumerate(L5):
            pencere(103.6, -26.2, z + .85, 1.3, 1.8, "izgara", 270); pencere(107.2, -26.2, z + .85, .45, 1.9, "dar_uzun", 270); [pencere(108.3, y, z + .55, 2.65, 2.5, "izgara", 0) for y in (-13.55, -10.85)]
            for y, w in ((-20.6, 5.2), (-7, 3.8)): kutu((108.3, y, z + 1.75), (.12, w, 2.75), "BeyazKirli"); kutu((104.9, -4.5, z + 1.75), (4.4, .12, 2.75), "BeyazKirli")
        pencere(105.4, -26.2, L5[4] + 1.6, 1.5, 1, "ikili", 270)
        yarik(108.3, -24.6, 1.8, [z for z in L5[1:]], 0, .3, 15.8); yarik(108.3, -16.7, 1.7, [z for z in L5[1:]], 0, .3, 15.8); yarik(108.3, -4.75, .5, [z for z in L5[1:]], 0, .3, 15.8, .9); yarik(102.1, -4.5, .8, L5[1:], 90, .3, 15.8); yarik(101.9, -26.2, .6, L5[1:], 270, .3, 15.8)
        sacak(dik(96.5, -1, 104.4, 2.6), 3.5, .2); kusak([(104.4, -4.4), (104.4, 2.6), (96.5, 2.6), (96.5, -1)], 3.35, 4.05, .1, "Somon"); kolonlar([(97, 2.1), (103.9, 2.1)], 0, 3.5, .4); pencere(104.9, -4.44, .06, 2.4, 2.6, "camkapi", 90, cik=.12)
        # çatı: soğutma grupları, kanal, projektörler
        for x in (60, 82, 84.2): cati_klima(x, -8.6, UST)
        kanal([(58.5, -14.5), (66.5, -14.5)], UST, .6); kanal([(78.5, -14.5), (94, -14.5), (94, -20)], UST, .6)
        for x in (10.5, 12.7, 14.9): cati_klima(x, -61.5, UST)
        for x, y, a in ((52, -28, 270), (98, -28, 270), (32.3, -80, 0), (32.3, -60, 0)): projektor(x, y, UST + .9, a)
        egik_canak(103.6, -23.4, DU + 3.6, 2.2, 285); [kutu((105 + i * 1.3, -8, DU + .6), (1.1, .8, 1), "GriAcik", uzak=False) for i in range(3)]


# ================================================================ MUSIC, Güzel Sanatlar
def testere(x0, y0, x1, y1, z, yuk, n, renk="Kiremit_Cati"):
    """Testere dişi çatı: dişler y boyunca dizilir, eğim güneyden kuzeye yükselir, dik camlı yüz +y yönüne bakar."""
    d = (y1 - y0) / n; o = .05
    for i in range(n):
        a, b = y0 + d * i, y0 + d * (i + 1); q = lambda x, y, h: (*K._g((x, y)), K._z(h)); A, B, E, F = q(x0 - o, a, z), q(x1 + o, a, z), q(x1 + o, b + .12, z + yuk), q(x0 - o, b + .12, z + yuk); e = math.hypot(d, yuk); L = x1 - x0 + 2 * o
        for M in (K._S["L0"], K._S["L1"]):
            K._dortgen(M, renk, [A, B, E, F], None, [(0, 0), (L, 0), (L, e), (0, e)])
            K._dortgen(M, "Beyaz", [q(x1, b, z), q(x0, b, z), q(x0, b, z + yuk - .03), q(x1, b, z + yuk - .03)], [(.2, .5), (.8, .5), (.8, .7), (.2, .7)])
            K._dortgen(M, "Beyaz", [q(x1, a, z), q(x1, b, z), q(x1, b, z + yuk - .03)], [(.3, .6)] * 3); K._dortgen(M, "Beyaz", [q(x0, b, z), q(x0, a, z), q(x0, b, z + yuk - .03)], [(.3, .6)] * 3)
        K._S["C"].yuz([A, B, E, F], "c", None); K._dortgen(K._S["L0"], "BeyazKirli", [F, E, q(x1 + o, b + .12, z + yuk - .16), q(x0 - o, b + .12, z + yuk - .16)][::-1], [(.5, .6)] * 4)
        K._dortgen(K._S["L0"], "BeyazKirli", [A, F, E, B], [(.4, .3)] * 4)
        w = (x1 - x0) / 5
        for k in range(5): pencere(x0 + w * (k + .5), b, z + .45, w - .5, yuk - .75, "serit", 90, None)


@bina("MUSIC")
def music():
    GP = cephe("dar", ara=2.6, en=2.05, boy=1.45, den=1.0, perde=.2)
    with yerel(239.91, -258.22, 40):
        # atölyeler: üç sıra testere dişi
        AT = cephe("ikili", ara=3.2, en=2.1, boy=1.7, den=1.15, nervur=(.3, .18, "Beyaz")); GR = cephe("parmaklik", ara=3.2, en=2.1, boy=1.7, den=1.15, nervur=(.3, .18, "Beyaz"))
        for x0, y0, x1, y1, n, k1, k3 in ((-8.2, 12, 7, 37.6, 8, GR, AT), (21.5, 8, 33.2, 38.2, 10, cephe("serit", ara=3, en=2.2, boy=.7, den=3.0, bos=.3), AT), (36.6, 3.9, 50.3, 42.8, 13, GR, None)):
            kutle(dik(x0, y0, x1, y1), kat=1, kat_h=4.0, cephe=None, kenar={1: k1, 3: k3, 2: cephe("ikili", ara=4.5, en=2.4, boy=1.7, den=1.15)}, parapet=0, cati=None); testere(x0, y0, x1, y1, 4.0, 1.55, n)
            for a, b in (((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):   # vadi suyunu toplayan yatay oluk ve inişler
                with cep(a, b) as L:
                    cita(.05, L, 3.84, 4.02, .2)
                    say = int((L - 3.1) / 3.2 + 1.001)
                    for i in range(1, say, 3): s = L / 2 + (i - say / 2) * 3.2 + .22; cita(s - .05, s + .05, .1, 3.86, .29, yuz="oy")   # nervürün yanında, pencerelerin arasında
        # batı atölyesinin avluya bakan sundurması
        for M in (K._S["L0"], K._S["L1"]): q = lambda x, y, h: (*K._g((x, y)), h); K._dortgen(M, "Kiremit_Cati", [q(10.4, 13, 2.95), q(10.4, 36.5, 2.95), q(7, 36.5, 3.75), q(7, 13, 3.75)], None, [(0, 0), (23.5, 0), (23.5, 3.5), (0, 3.5)]); K._dortgen(M, "BeyazKirli", [q(7, 13, 3.73), q(7, 36.5, 3.73), q(10.4, 36.5, 2.93), q(10.4, 13, 2.93)], [(.4, .3)] * 4)
        kutu((10.35, 24.75, 2.85), (.12, 23.6, .24), "BeyazKirli"); kolonlar([(10.2, 13.3 + 3.27 * i) for i in range(8)], 0, 2.9, .22)
        # meydana bakan üç katlı ofis bloğu
        kutle(dik(-8.2, 0, .2, 12), kat=3, kat_h=3.4, cephe=None, kenar={0: GP, 3: [cephe("parmaklik", ara=4.6, en=3, boy=1.5, den=1), cephe("ikili", ara=4.6, en=3, boy=1.5, den=1), None], 2: cephe("ikili", ara=3, en=1.6, boy=1.3, den=1.1)}, silme=("Beyaz", .22, .08)); klima(-3.5, -.02, 4.1, 270); klima(-1, -.02, 7.4, 270)
        kutle(dik(0, -5.7, 6, 8.5), kat=3, kat_h=3.55, cephe=None, esya=False); depo(2, 5.5, 10.65, 2)
        # merdiven kulesi: kat silmeleri, öne taşan çatı tablası, giriş lambaları; hepsi MUSIC_01 hava fotoğrafından
        cevre(dik(0, -5.7, 6, 8.5), 10.5, 10.78, .22, "Beyaz")
        with cep((0, -5.7), (6, -5.7)) as L: derz(L, (3.55, 7.1), (L / 2, ), 3.55, 10.5); oluk(.3, 10.2); lamba(1.9, 2.3); lamba(4.7, 2.3); menfez(1.6, 9.3, .9, .6); menfez(4.4, 9.3, .9, .6)
        for z in (.9, 4.5, 8.1): pencere(0, -2.6, z, 1, 1.4, "ikili", 180); pencere(6, -3.2, z + .1, 1.5, 1.4, "ikili", 0); z > 1 and pencere(6, 2.6, z + .1, 1.8, 1.4, "ikili", 0)
        pencere(3.3, -5.7, 0, 1.9, 2.5, "camkapi", 270); sacak(dik(1.8, -7.1, 4.8, -5.7), 2.75, .16)
        # iki katlı alçak bloklar
        kutle(dik(6, -5.8, 16.7, .4), kat=2, kat_h=3.4, cephe=None, kenar={0: [cephe("serit", ara=2.4, en=1.9, boy=.55, den=1.9), cephe("ikili", ara=3.2, en=2.6, boy=1.6, den=.95)], 1: cephe("ikili", ara=2.6, en=1.9, boy=1.4)})
        kutle(dik(6, .3, 21.5, 4.25), kat=2, kat_h=3.4, cephe=None, kenar={0: cephe("ikili", ara=2.6, en=2.2, boy=1.5), 2: cephe("ikili", ara=3.4, en=2, boy=1.4)}); kutle(dik(18, -.05, 20.6, .4), kat=1, kat_h=2.7, cephe=None, parapet=0, esya=False); pencere(19.3, -.05, 0, 1.8, 2.4, "kapi", 270)
        kutle(dik(21.5, .2, 35, 8.2), kat=2, kat_h=3.4, cephe=None, kenar={0: cephe("ikili", ara=3.1, en=2.5, boy=1.6), 3: cephe("ikili", ara=3, en=1.8, boy=1.4)})
        kutle([(34.9, -4.3), (47.1, -4.3), (47.1, 3.9), (34.9, 3.9)], kat=2, kat_h=3.75, cephe=None, kenar={0: None, 1: cephe("ikili", ara=2.55, en=1.7, boy=2.1, den=.8), 3: cephe("ikili", ara=2.4, en=1.6, boy=1.4)}); canak(38, -2, 7.5, .7); canak(12, -3, 6.8, .7)
        with cep((34.9, -4.3), (47.1, -4.3)) as L: pano(L, (3.75, 7.3), 7.3, 4)
        with cep((47.1, -4.3), (47.1, 3.9)) as L: cita(0, L, 3.65, 3.85, .12, "Beyaz", yuz="oud")
        for a, b, z in (((6, -5.8), (16.7, -5.8), 3.4), ((21.5, .2), (35, .2), 3.4), ((-8.2, 12), (-8.2, 0), 6.8)):
            with cep(a, b) as L: z < 5 and cita(0, L, z - .1, z + .1, .09, "Beyaz", yuz="oud")
        with cep((-8.2, 12), (-8.2, 0)): _ = [pencere(s, 0, 7.8, 3, 1.5, "ikili", 270) for s in (3.7, 8.3)]   # üst katın iki penceresi tahmin
        # çatılar: soğutma grupları, kanal, çanaklar; avlu ve otopark kapılarının üstünde saçak
        for x, y, z in ((9, -3.4, 6.8), (24, 5.6, 6.8), (26.2, 5.6, 6.8), (28.4, 5.6, 6.8), (43.5, 1.6, 7.5), (-5.6, 8.4, 10.2), (-3.4, 8.4, 10.2)): cati_klima(x, y, z)
        kanal([(23, 3), (32.5, 3)], 6.8, .5); kutu((14.2, 2.2, 7.1), (1.3, 1.3, .6), "GriAcik", uzak=False)
        with cep((6, .3), (21.5, .3)): cita(11.9, 14.7, 2.7, 2.86, 1.3, "Beyaz"); lamba(11.5, 2.2)
        with cep((36.7, 38.2), (33.1, 38.2)): cita(.8, 2.8, 2.5, 2.66, .9, "Beyaz"); lamba(3.1, 2.1)
        kutle(dik(33.1, 8.1, 36.7, 38.2), kat=1, kat_h=2.75, cephe=None, cati="BeyazKirli", parapet=0, esya=False); pencere(34.9, 38.2, 0, 1.6, 2.3, "kapi", 90, cik=.1)
        for y0, y1, x, z in ((10.4, 15.2, 56, 2.75), (17, 21.6, 55, 3.05)): sacak(dik(50.25, y0, x, y1), z, .3); cevre(dik(50.25, y0, x, y1), z + .22, z + .34, .08); isik(52.4, (y0 + y1) / 2, z, 1.2, 90); isik(54, (y0 + y1) / 2, z, 1.2, 90); kolonlar([(x - .4, y0 + .4), (x - .4, y1 - .4), (53, y0 + .4)], 0, z, .3)  # kuzeydoğu yüzündeki düz beyaz sundurmalar
        [(kutle(dik(50.2, y - 1.7, 50.8, y + 1.7), kat=1, kat_h=2.72, cephe=None, parapet=0, esya=False), pencere(50.8, y, .1, 2.2, 2.4, "camkapi", 0)) for y in (13, 19.2)]; plaka(dik(50.25, 9.8, 56.4, 22), 0, .1, "Beton", "BejTas", kati=True)
        kutle(dik(10, 15.2, 16.6, 21), kat=1, kat_h=2.9, cephe=None, kenar={0: cephe("ikili", ara=3, en=1.6, boy=1.2)}, cati="BeyazKirli", parapet=.15); pencere(13.3, 21, 0, 1.6, 2.2, "kapi", 90, cik=.1)  # avludaki tek katlı beyaz ek (uyduda var, OSM'de yok)


# ================================================================ MECH, Makine Mühendisliği
@bina("MECH")
def mech():
    with yerel(339.85, -273.21, 130.3):  # x: atölyelerin arkasına (kuzeybatı), y: meydana (güneybatı)
        BT = cephe("serit", ara=2.9, en=2.35, boy=.75, den=2.72, bos=.4, denizlik=False, nervur=(.3, .24, "Beyaz"))
        for y0, y1, son, kollar in ((.3, 17, .3, ((11.9, 19), (22.5, 34.6), (38.1, 50.1), (53.8, 66))), (25, 42, 42, ((12.1, 24.1), (27.4, 39.8), (43.2, 55.5), (59, 71.1)))):
            for x0, x1 in kollar:
                k = x1 - x0 < 9; z = 3.7 if k else 3.9; catili(dik(x0, y0, x1, y1), 1, z, 1.15 if k else 1.65, 1, .5, "BeyazKirli", kenar={1: BT, 3: BT})
                # alın duvarı: saçak hizasında silme, köşe ayakları, mahya altında panjur; meydan tarafında çelik atölye kapısı, yol tarafında bant pencere ve kaçış kapısı (yol yüzü tahmin)
                with cep((x0, son), (x1, son)) if son < 1 else cep((x1, son), (x0, son)) as L:
                    cita(0, L, z - .3, z - .1, .09); menfez(L / 2, z + (.55 if k else .85), .9, .55)
                    for s in (.18, L - .18): cita(s - .18, s + .18, 0, z - .3, .09, "Beyaz", yuz="oy")
                    if son > 1: sundurma_kapi(L / 2 - 1.9); cita(L / 2 + 1.4, L / 2 + 1.75, 1.2, 1.9, .16, "Gri"); klima(L / 2 + 3.6, 0, 2.9)
                    elif k: klima(L / 2 - 1.5, 0, 2.9); servis_kapi(L / 2 + 1.2)
                    else:
                        for s in (L / 2 - 3, L / 2 + 3): ham_pencere(s, 0, 2.5, 2.2, .7, "serit", 270, None); cita(s - 1.25, s + 1.25, 2.38, 2.49, .2)
                        servis_kapi(L / 2); klima(L / 2 - 1.4, 0, 2.9)
                silindir((x0 + x1) / 2 + 1.6, y0 + (y1 - y0) * .35, z + .4, z + 2, .24, "Metal", n=8, uzak=False); silindir((x0 + x1) / 2 + 1.6, y0 + (y1 - y0) * .35, z + 2, z + 2.3, .36, "GriAcik", n=8, r2=.12, uzak=False)   # döner çatı feneri
        OM = cephe("ikili", ara=3.0, en=2.2, boy=1.35, den=3.75, bos=.6)
        catili(dik(7.7, 15.6, 71.1, 26.5), 1, 5.9, 1.55, 0, .75, "BeyazKirli", kenar={0: OM, 2: OM, 1: cephe("ikili", ara=3, en=2.2, boy=1.6, den=1.2)}, cplan=dik(7.9, 15.6, 71.1, 26.5))
        for x in (20.7, 36.4, 52): klima(x, 15.6, 3.2, 270); klima(x + 4.9, 26.5, 3.1, 90)
        silindir(26, 24.4, 6.2, 7.3, .05, "Metal", n=6, uzak=False); silindir(26, 24.4, 7.3, 7.75, .1, "Beyaz", n=10, r2=.55)
        # meydan tarafındaki iki katlı ofis bloğu, ön yüzü güneydoğuya (x = 0)
        OP = cephe("ikili", ara=3.05, en=2.1, boy=1.15, den=.95, perde=.2)
        kutle(dik(0, 0, 7.8, 30.8), kat=2, kat_h=4.0, cephe=None, kenar={1: cephe("ikili", ara=3.05, en=1.9, boy=1.2, den=1.3)}, parapet=.6)
        for k in range(5):
            y = 3.2 + 3.05 * k
            for z in (0, 4) if k != 2 else (4,): pencere(0, y, z + (1.0 if z else .95), 2.05, 1.15, "ikili", 180, "BeyazKirli"); pencere(0, y, z + 2.55, 2.05, .42, "serit", 180, None)
            kutu((-.1, y - 1.52, 4.3), (.34, .32, 8.6), "Beyaz")
        kutu((-.1, 3.2 + 3.05 * 4 + 1.53, 4.3), (.34, .32, 8.6), "Beyaz")
        with cep((0, 30.8), (0, 0)) as L: cita(13.8, L, 3.85, 4.05, .1, "Beyaz"); projektor(L - 3, 0, 8.6, 270); projektor(4, 0, 8.6, 270)
        # yan alınlar: fuga, bant pencere, klima ve boru takımı (MECH_03 fotoğrafı)
        with cep((0, 0), (7.8, 0)) as L: derz(L, (4, )); oluk(L - .35, 8.2); lamba(1.2, 2.6); menfez(5.6, 6.6, 1.1, .6); klima(2.2, 0, 6.3); cita(1.72, 1.78, .3, 6.1, .06, "GriAcik", yuz="oy")
        with cep((7.8, 30.8), (0, 30.8)) as L: derz(L, (4, )); klima(1.4, 0, 3.2); klima(6.3, 0, 3.2); cita(6.76, 6.82, .3, 7.9, .06, "GriAcik", yuz="oy"); cita(1.86, 1.92, .3, 7.9, .06, "GriAcik", yuz="oy")
        cati_klima(3.4, 6, 8); cati_klima(3.4, 7.8, 8); kanal([(3.4, 9.4), (3.4, 16.5), (5.8, 16.5)], 8, .5); kutu((5.4, 24, 8.35), (1.3, 1.3, .7), "GriAcik", uzak=False); kutu((5.4, 24, 8.74), (1.45, 1.45, .08), "Metal", uzak=False)
        for y in (18.2, 19.2): pencere(0, y, 5, .5, 1.6, "dar", 180); pencere(0, y, 1, .5, 1.6, "dar", 180)
        for y in (6.3, 12.3, 15.4): klima(-.02, y + 1.15, 4.7, 180); klima(-.02, y - .9, .72, 180)
        kutle(dik(-1.2, 20.6, .05, 26.6), kat=1, kat_h=4.9, taban=3.6, cephe=None, parapet=.1, tavan=True, esya=False)  # kutu cumba
        for y in (22.2, 25): pencere(-1.2, y, 4.75, 2.6, 2.1, "dortlu", 180)
        pencere(-.6, 20.6, 4.8, 1, 1.9, "dar", 270); pencere(-.6, 26.6, 4.8, 1, 1.9, "dar", 90); pencere(0, 28.8, 4.8, 2.6, 1.7, "dortlu", 180)
        yazi("DEPARTMENT OF", -1.21, 23.6, 7.95, .3, "Siyah", 180); yazi("MECHANICAL ENGINEERING", -1.21, 23.6, 7.45, .3, "Siyah", 180)
        pencere(0, 25, .1, 1.8, 2.4, "parmaklik", 180); pencere(0, 22.2, .1, 1.8, 2.4, "camkapi", 180); plaka(dik(-1.6, 20.4, 0, 26.8), 0, .1, "Beton")
        sacak(dik(-1.5, 7.6, 0, 11), 2.75, .18); isik(-.7, 9.3, 2.75, 1.2, 90); isik(-.6, 23.6, 3.6, 1.2, 90); pencere(0, 9.3, .02, 1.9, 2.4, "camkapi", 180, cik=.12); plaka(dik(-1.5, 7.8, 0, 10.8), 0, .12, "Beton"); klima(4, 0, 3.4, 270); pencere(4, 30.8, 4.9, 1.8, 1.4, "ikili", 90); pencere(4, 30.8, 1, 1.8, 1.4, "parmaklik", 90)


# ================================================================ SCT, Bilgisayar ve Teknoloji (üç kol)
SCT_E = (328.4, -375.48, -4)


def balkon_yolu(yol, z, der, dos=.18, h=1.0, renk="Beyaz"):
    """Yol boyunca konsol balkon döşemesi, dolu alt bant ve beyaz borulu korkuluk (dışarısı yolun sağında)."""
    for (x0, y0), (x1, y1) in zip(yol, yol[1:]):
        L = math.dist((x0, y0), (x1, y1))
        with yerel(x0, y0, math.degrees(math.atan2(y1 - y0, x1 - x0))): plaka(dik(0, -der, L, 0), z - dos, z, renk, kati=True); kutu((L / 2, -der + .05, z + .02), (L, .1, .42), renk); korkuluk([(0, -der + .06), (L, -der + .06)], z + .22, h - .22, "Beyaz", 2.6, 2)


@bina("SCT1")
def sct1():
    def yerel_panjur(a, b, z):
        with cep(a, b) as L: menfez(L / 2, z, 1.2, .7)
    KH, Z3 = 3.5, 10.5
    with yerel(*SCT_E):
        P4 = cephe("ikili", ara=3.05, en=2.3, boy=1.35, den=1.0, nervur=(.28, .3, "Beyaz"))
        # güney kanat
        catili(dik(0, 0, 37, 12.3), 3, Z3, 2.2, 0, 1.25, "MaviOkul", .6, cplan=dik(0, 0, 37.6, 12.3), kenar={0: P4, 2: P4, 3: cephe("ikili", ara=4, en=1.8, boy=1.3)})
        for k, z in enumerate((KH, 2 * KH)):  # doğu alın duvarı: ortada sağır pano, iki yanda koridor ağızları
            kutu((37.1, 6.15, z + 1.45), (.24, 8.6, 2.8), "Beyaz"); [kutu((37.03, y, z + 1.3), (.06, 1.35, 2.6), "GriKoyu") for y in (1.0, 11.3)]
            balkon_yolu([(37, -1.1), (37, 13.4)] if k else [(37, .4), (37, 11.9)], z, 1.5); balkon_yolu([(14, 0), (37, 0)], z, 1.15); balkon_yolu([(37, 12.3), (31.4, 12.3)], z, 1.15)
        kutu((37.03, 6.15, 10.36), (.08, 9.2, .16), "GriAcik"); yerel_panjur((37, 0), (37, 12.3), 11.5); klima(37.22, 5, 4.1, 0); klima(37.22, 7.6, 4.1, 0)
        # otopark yüzündeki tek katlı çıkıntı ve tabela bandı
        kutle(dik(36.9, 0, 47.3, 12.2), kat=1, kat_h=3.4, cephe=None, kenar={1: cephe("parmaklik", ara=3.8, en=3.1, boy=1.5, den=.85, bos=.3), 2: cephe("ikili", ara=3, en=2, boy=1.4)}, parapet=0, esya=False)
        kusak([(38, -.02), (47.3, -.02), (47.3, 12.25), (38, 12.25)], 2.95, 4.45, .55, "Beyaz"); korkuluk([(38, -.2), (47.5, -.2), (47.5, 12.4), (38, 12.4)], 3.4, 1.7, "Beyaz", 3, 2)
        yazi("BİLGİSAYAR VE TEKNOLOJİ YÜKSEK OKULU", 47.84, 6.1, 3.98, .36, "MaviKoyu", 0); yazi("SCHOOL OF COMPUTING AND TECHNOLOGY", 47.84, 6.1, 3.42, .36, "MaviKoyu", 0)
        # güney yanındaki kırmızı sundurma
        for M in (K._S["L0"], K._S["L1"]): q = lambda x, y, h: (*K._g((x, y)), h); K._dortgen(M, "Kiremit_Cati", [q(31.4, -3.4, 2.55), q(47.3, -3.4, 2.55), q(47.3, 0, 3.4), q(31.4, 0, 3.4)], None, [(0, 0), (15.9, 0), (15.9, 3.5), (0, 3.5)]); K._dortgen(M, "BeyazKirli", [q(31.4, 0, 3.37), q(47.3, 0, 3.37), q(47.3, -3.4, 2.52), q(31.4, -3.4, 2.52)], [(.4, .3)] * 4)
        kolonlar([(31.8 + 3 * i, -3.2) for i in range(6)], 0, 2.52, .16, "Metal")
        # kuzeye giden bağlantı kolu: zemin sağır, üstünde iki kat açık balkon koridor; ortadan basamakla çıkılır
        G = cephe("ikili", ara=2.75, en=2.35, boy=1.5, den=.95, nervur=(.26, .26, "Beyaz"), bos=.3)
        catili(dik(19.2, 12.2, 30.2, 31.2), 3, 10.4, 1.7, 1, .95, "MaviOkul", .34, cplan=dik(18.9, 11, 31.1, 32.5), kenar={1: [None, G, G], 3: P4})
        for z in (3.42, 6.84): balkon_yolu([(30.2, 13.4), (30.2, 28.6)], z, 1.3); balkon_yolu([(19.2, 31.2), (19.2, 13)], z, 1.15)
        kutle(dik(30.1, 28.4, 34, 32.6), kat=3, kat_h=3.2, cephe=None, kenar={1: cephe("ikili", ara=3, en=1.5, boy=1.0, den=1.2)}, parapet=.3, esya=False); canak(32.6, 30, 9.6, .8, 2)
        for a, b in (((30.6, 31), (31, 31.4)), ((31, 31.4), (30.6, 31.8)), ((30.6, 31.8), (30.6, 31))): silindir(*a, 9.6, 14.2, .035, "Metal", n=5, uzak=False); [K._cubuk(K._g(a), K._g(b), 11 + .8 * i, .02, "Metal") for i in range(4)]
        merdiven(31.5, 16.8, 3.2, 20, 0, 3.42 / 20, .28, "Bej"); egik_boru((31.5, 15.1), (37.1, 15.1), 3.42, .1); egik_boru((31.5, 18.5), (37.1, 18.5), 3.42, .1)
        # otoparka bakan mavi çatılı camlı kantin ve iki mavi şemsiye
        kutle(dik(33.2, 21, 40.4, 28), kat=1, kat_h=2.6, cephe=None, kenar={0: cephe("vitrin", ara=2.3, en=2.1, boy=1.6, den=.8), 1: cephe("vitrin", ara=3.3, en=3.05, boy=1.6, den=.8, say=2, bos=.1), 2: cephe("vitrin", ara=2.3, en=2.1, boy=1.6, den=.8)}, parapet=0, cati=None, esya=False)
        for M in (K._S["L0"], K._S["L1"]): K._dortgen(M, "MaviAcik", [q(32.6, 20.6, 3.1), q(41, 20.6, 2.72), q(41, 28.4, 2.72), q(32.6, 28.4, 3.1)], [(.4, .7)] * 4)
        kusak([(32.7, 20.7), (40.9, 20.7), (40.9, 28.3), (32.7, 28.3)], 2.42, 2.74, .1, "MaviOkul"); plaka(dik(33.1, 20.9, 40.5, 28.1), 0, .3, "Kahve"); yazi("KANTİN", 41.02, 24.5, 2.58, .24, "Beyaz", 0)
        for y in (14.6, 18.9): silindir(40.2, y, 0, 2.5, .05, "Metal", n=6, uzak=False); silindir(40.2, y, 2.25, 2.95, 2.25, "MaviOkul", n=8, r2=.02); masa(40.2, y, 0, 0, "Sari")


@bina("SCT2")
def sct2():
    KH, Z3 = 3.6, 10.8
    with yerel(*SCT_E):
        P = cephe(["ikili", "ikili", "uclu"], ara=3.45, en=2.0, boy=1.6, den=.95, nervur=(.34, .3, "Beyaz")); S = cephe("ikili", ara=3.45, en=1.7, boy=1.5, den=1, nervur=(.34, .3, "Beyaz"))
        catili(dik(1.5, 32.4, 43.9, 50.1), 3, Z3, 2.7, 0, 1.35, "MaviOkul", .62, cplan=dik(27.6, 32.2, 43.9, 50.3), inis=(1, ), kenar={0: S, 2: P, 3: cephe("ikili", ara=5, en=1.8, boy=1.4)}); besik(dik(1.5, 32.4, 28.2, 50.1), Z3 + .22, 2.75, mahya=0, sacak=1.1, kenar_renk="MaviOkul", kal=.5); cati_oluk(dik(1.5, 32.4, 28.2, 50.1), Z3 + .22, 2.75, 0, 1.1, (-1, )); uzak_alin(dik(1.5, 32.4, 28.2, 50.1), Z3 + .22, 2.75, 0, 1.1, "MaviOkul", .5)
        # doğu alın duvarı: iki kat dolu parapetli balkon, altı öne çıkan sağır zemin
        for z in (KH, 2 * KH): plaka(dik(43.9, 34.4, 45.5, 48.1), z - .2, z, "Beyaz", kati=True); [kutu(c, s, "Beyaz", kati=True) for c, s in (((45.45, 41.25, z + .4), (.14, 13.7, 1.25)), ((44.7, 34.45, z + .4), (1.6, .14, 1.25)), ((44.7, 48.05, z + .4), (1.6, .14, 1.25)))]
        kutle(dik(43.8, 34.4, 45.4, 48.1), kat=1, kat_h=KH - .2, cephe=None, parapet=0, esya=False)
        for z in (KH, 2 * KH): pencere(43.9, 36, z + .02, 1.7, 2.7, "camduvar", 0); pencere(43.9, 46.6, z + .02, 1.7, 2.7, "dortlu", 0); klima(43.9, 39.5, z + .5, 0); klima(43.9, 43.4, z + .5, 0)
        kutu((5, 35, Z3 + 1.35), (1.6, 1, .7), "Kiremit")
        with cep((43.9, 32.4), (43.9, 50.1)) as L: menfez(L / 2, 12.3, 1.3, .8); cita(0, L, 10.36, 10.56, .1)
        with cep((45.4, 34.4), (45.4, 48.1)) as L:   # sağır zemin: üst kenarda damlalık, fugalar, panjurlu depo (panjurlar tahmin)
            cita(0, L, 3.06, 3.2, .16); derz(L, (), [L * i / 4 for i in (1, 2, 3)], .34, 3.05); menfez(L * .125, 2.35, 1.2, .5); menfez(L * .875, 2.35, 1.2, .5); lamba(L / 2 + .4, 2.3)
        with cep((1.5, 50.1), (1.5, 32.4)) as L: menfez(L / 2, 12.4, 1.3, .8); cita(0, L, 10.42, 10.62, .1); derz(L, (KH, 2 * KH)); lamba(3, 2.6)
        kutle(dik(10.2, 50.0, 13.8, 50.6), kat=1, kat_h=2.88, cephe=None, parapet=0, esya=False); pencere(12, 50.6, 0, 2, 2.5, "camkapi", 90, cik=.1); [pencere(x, 50.6, .5, .5, 1.9, "dar_uzun", 90) for x in (10.6, 13.4)]; sacak(dik(10, 50.1, 14, 51.9), 2.9, .18); pencere(24.5, 32.4, 0, 2, 2.5, "camkapi", 270, cik=.1)


@bina("SCT3")
def sct3():
    KH, Z3 = 3.5, 10.5
    with yerel(311.83, -386.24, -1.74):
        G = cephe("ikili", ara=3.35, en=2.6, boy=1.0, den=.95, nervur=(.35, .3, "Beyaz"), say=3, bos=.1); P = cephe("ikili", ara=3.1, en=2.6, boy=1.45, den=.95, nervur=(.26, .28, "Beyaz")); ZB = cephe("serit", ara=3.6, en=2.4, boy=.6, den=2.2)
        # güneydeki alınlıklı baş: üç göz, her katta alt pencere ve üstte ince şerit
        catili(dik(0, 0, 11.9, 10.4), 3, Z3 + .15, 1.95, 0, 1.0, "MaviOkul", .55, cplan=dik(-.2, 0, 12.1, 10.4), kenar={0: cephe("ikili", ara=3.7, en=2, boy=1.3), 1: G, 3: G}, silme=("Beyaz", .3, .3))
        for z in (0, KH, 2 * KH):
            for k in range(3): pencere(11.9, 5.2 + 3.35 * (k - 1), z + 2.4, 2.6, .5, "serit", 0, None)
        with cep((11.9, 0), (11.9, 10.4)) as L: menfez(L / 2, 11.8, 1.0, .55)
        with cep((0, 32.6), (0, 10.3)) as L: servis_kapi(L - 3.95, .9, 2.0, False, 1.02, "MaviOkul"); lamba(L - 4.75, 2.75); derz(L, (), [L * i / 6 for i in range(1, 6)], .34, 3.2)
        egik_boru((-1.3, 13.05), (-3.1, 13.05), 1.02, .1); korkuluk([(-1.3, 13.05), (-.05, 13.05)], 1.02, .95, "Beyaz", 1.2, 2); korkuluk([(-1.3, 15.95), (-.05, 15.95)], 1.02, .95, "Beyaz", 1.2, 2); egik_boru((-1.3, 15.95), (-3.1, 15.95), 1.02, .1)
        with cep((11.4, 32.6), (0, 32.6)) as L: derz(L, (), (L / 3, 2 * L / 3), .34, 10.1); menfez(L / 2, 11.2, 1.0, .55); [ham_pencere(s, 0, z + 2.0, 1.6, .6, "serit", 270, None) for s in (2.2, L - 2.2) for z in (0, 3.45, 6.9)]   # kuzey alnındaki küçük bantlar tahmin
        klima(11.92, 3.4, 5, 0); klima(11.92, 6.9, 1.9, 0)
        # kuzeye uzanan kol: iki yanda balkon koridor
        catili(dik(0, 10.3, 11.4, 32.6), 3, 10.3, 1.9, 1, 1.0, "MaviOkul", .34, cplan=dik(-.1, 10.6, 11.5, 32.6), kenar={1: [ZB, P, P], 3: ZB})
        for z in (3.39, 6.78): balkon_yolu([(11.4, 10.8), (11.4, 32.4)], z, 1.3); balkon_yolu([(0, 32.4), (0, 10.8)], z, 1.3)
        kutu((5.7, 32.63, 3.5), (11.4, .08, .22), "BeyazKirli"); kutu((5.7, 32.63, 7), (11.4, .08, .22), "BeyazKirli"); pencere(11.4, 24, 0, 1.6, 2.3, "kapi", 0, cik=.1)
        merdiven(-1.3, 14.5, 2.2, 6, 180, .17, .3, "Beton"); plaka(dik(-1.3, 13, 0, 16), 0, 1.02, "Beton", kati=True)


def seritli_kirma(r, z, yuk, renkler, n=20, kal=.22):
    """Kare planlı kırma çatı; her yüzü saçaktan mahyaya inen kenet şeritlerinden oluşur (bakır/ahşap tonları)."""
    zi = K._z(z)
    for don in (0, 90, 180, 270):
        with yerel(0, 0, don):
            for i in range(n):
                a, b = -r + 2 * r * i / n, -r + 2 * r * (i + 1) / n; h = lambda x: r - abs(x); q = lambda x, t: (*K._g((x, -r + t)), zi + yuk * t / r); P = [q(a, 0), q(b, 0)] + ([q(b, h(b))] if h(b) > .01 else []) + ([q(a, h(a))] if h(a) > .01 else [])
                for M in (K._S["L0"], K._S["L1"]): K._dortgen(M, renkler[i % len(renkler)], P, [(.4, .5)] * len(P))
            kutu((0, -r + .02, z - kal / 2), (2 * r, .05, kal), "BetonKoyu"); K._S["C"].yuz([(*K._g((-r, -r)), zi), (*K._g((r, -r)), zi), (*K._g((0, 0)), zi + yuk)], "c", None)
    K._kapak(K._S["L0"], "BeyazKirli", [K._g(p) for p in dik(-r, -r, r, r)], zi - kal, (), True)


def egik_boru(a, b, z0, z1, h=.95, renk="Beyaz", adim=1.6):
    """Merdiven boyunca eğimli iki borulu korkuluk."""
    A, B = K._g(a), K._g(b); n = max(1, round(math.dist(a, b) / adim))
    for k in (h, h * .55): K._cubuk(A, B, K._z(z0 + k), .03, renk, K._z(z1 + k))
    for i in range(n + 1): t = i / n; kutu((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z0 + (z1 - z0) * t + h / 2), (.05, .05, h), renk, uzak=False)


# ================================================================ LIBRARY, Özay Oral Kütüphanesi
@bina("LIBRARY")
def library():
    Z1, Z2 = 4.0, 16.2; TH = 17.7; KZ = 3.6
    with yerel(255, -416.8, 32.5):
        # Sustainability 12 (2020), 2253, şekil 2–3: üst okuma katları 40.9 m kare.
        # Geri çekilmiş zemin ile dört giriş kulesinin mevcut merdiven aksları ayrı tutulur.
        yari = 40.9 / 2
        W, D = 20.4, 19.85
        ZC = cephe("koyu", ara=4.25, en=3.65, boy=1.95, den=1.25, denizlik=False, say=3, bos=.2); a, b = W - 2.2, D - 2.2
        govde([(-a, -b, ZC), (-5, -b), (5, -b, ZC), (a, -b, ZC), (a, -5), (a, 5, ZC), (a, b, ZC), (5, b), (-5, b, ZC), (-a, b, ZC), (-a, 5), (-a, -5, ZC)], kat=1, kat_h=Z1, cati=None, parapet=0)
        # Üst kütle iki kabuk: içte duvar, 55 cm önünde beyaz cephe. Cam bantlar aradaki boşlukta, dikey kanatlar cepheyle aynı hizada (LIBRARY_01, _07 fotoğrafları).
        GER = .55; ic_ = yari - GER; kutle(dik(-ic_, -ic_, ic_, ic_), kat=1, kat_h=Z2 - Z1, taban=Z1, cephe=None, tavan=True, parapet=.45, esya=False)
        plaka(dik(-yari, -yari, yari, yari), Z2 + .42, Z2 + .5, "BeyazKirli", ic=[dik(-ic_ + .25, -ic_ + .25, ic_ - .25, ic_ - .25)], kati=True); plaka(dik(-yari, -yari, yari, yari), Z1, Z1 + .02, "Beyaz", ic=[dik(-ic_, -ic_, ic_, ic_)], kati=True); cevre(dik(-yari, -yari, yari, yari), Z1, Z1 + .1, .05)
        for don, d, ust in ((0, D, False), (90, W, True), (180, D, True), (270, W, False)):
            with yerel(0, 0, don):
                f = d + 2.0  # kulenin ön yüzü
                kutle([(-5, -d + 7), (-5, -d), (-3.3, -f), (3.3, -f), (5, -d), (5, -d + 7), (3.8, -d + 8.2), (-3.8, -d + 8.2)], kat=1, kat_h=TH, cephe=None, parapet=.12, esya=False)
                pencere(0, -d + 8.2, Z2 + .35, 4.6, .75, "koyu", 90, None)
                K._S["C"].yuz([(*K._g(p), K._z(z)) for p, z in (((-yari, -yari), Z1), ((yari, -yari), Z1), ((yari, -yari), Z2 + .5), ((-yari, -yari), Z2 + .5))], "c", None)
                def yz(x0, x1, z0, z1, renk="Beyaz", o0=0., o1=0., uv=.5):   # cephe düzleminde (y = -yari) dörtgen; o0, o1: ilk ve son kenarın içeri payı
                    P = [(*K._g((x, -yari + o)), K._z(z)) for x, o, z in ((x0, o0, z0), (x1, o1, z0), (x1, o1, z1), (x0, o0, z1))]
                    for M in (K._S["L0"], K._S["L1"]): K._dortgen(M, renk, P, [(x / 48 + .5, uv + (z - Z1) / 30) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
                AG, U0, U1 = yari - 3.3, 5.86, 14.64
                yz(-yari, yari, Z1, U0, uv=.3); yz(-yari, yari, U1, Z2 + .44, uv=.3)
                for x0, x1 in ((-yari, -AG), (-5.45, 5.45), (AG, yari)): yz(x0, x1, U0, U1, uv=.3)
                for x0, x1 in ((-AG, -5.45), (5.45, AG)):   # boşluğun yanları, altı ve üstü
                    yz(x0, x0, U0, U1, "Beyaz", 0, GER, .1); yz(x1, x1, U0, U1, "Beyaz", GER, 0, .1)
                    for M in (K._S["L0"], K._S["L1"]):
                        q = lambda x, o, z: (*K._g((x, -yari + o)), K._z(z)); K._dortgen(M, "BeyazKirli", [q(x0, 0, U0), q(x1, 0, U0), q(x1, GER, U0), q(x0, GER, U0)], [(.5, .9)] * 4); K._dortgen(M, "Beyaz", [q(x0, GER, U1), q(x1, GER, U1), q(x1, 0, U1), q(x0, 0, U1)], [(.5, .2)] * 4)
                for s in (-1, 1):  # pencere grupları: altta küçük sıra, ortada gri pano, üstte iki katlık cam, önünde dikey kanatlar
                    a, b = sorted((s * 5.45, s * (yari - 3.3))); y = -ic_ - .03
                    for z0, z1, h in ((6.0, 7.45, 1.45), (9.55, 14.5, 2.5)): camcephe([(a, y), (b, y)], z0, z1, "koyu", 1.16, h)
                    kutu(((a + b) / 2, -ic_ - .06, 8.5), (b - a, .2, 1.95), "LeylakGri")
                    with yerel(a, -ic_): [cita(0, b - a, z - .06, z + .06, .16, "GriAcik", yuz="oud") for z in (7.5, 9.5)]
                    lamel(a, -ic_, b, -ic_, 5.9, 14.6, 11, GER + .1, "Metal", True, .09)
                for z in ((9.15, 12.35) if ust else (5.95, 9.15, 12.35)): camcephe([(-2.85, -f - .03), (2.85, -f - .03)], z, z + 1.4, "koyu", 1.14, 1.4); lamel(-2.85, -f, 2.85, -f, z - .05, z + 1.45, 6, .3, "BeyazKirli", True, .1)
                with yerel(0, -f): [cita(-3.1, 3.1, h - .12, h - .02, .22) for h in ((9.15, 12.35) if ust else (5.95, 9.15, 12.35))]; [lamba(s * 1.65, (KZ if ust else .12) + 2.1) for s in (-1, 1)]
                cevre([(-5, -d), (-3.3, -f), (3.3, -f), (5, -d), (5, -d + 7), (-5, -d + 7)], TH - .1, TH + .14, .1, atla=(3, 4, 5)); [projektor(s * 4.1, -d - .9, TH + .1, 270 + s * 30) for s in (-1, 1)]
                for s in (-1, 1):   # geri çekik zeminde klima, panjur ve lamba; üst kütlenin altında armatür
                    with yerel(0, -d + 2.2): klima(s * 15.7, 0, .45)
                    isik(s * 8.5, -d + 1.1, Z1, 1.5); isik(s * 14, -d + 1.1, Z1, 1.5)
                z = KZ if ust else .12; pencere(0, -f, z, 1.9, 2.5, "camkapi", 270, "Antrasit"); [pencere(x, -f, z + .45, .6, 1.95, "koyu", 270) for x in (-2.2, 2.2)]
                if ust:
                    plaka(dik(-4.2, -f - 2.4, 4.2, -f + .05), 0, KZ, "Beyaz", "Bej", kati=True); merdiven(0, -f - 2.4, 7.8, 22, 270, KZ / 22, .28, "Bej")
                    for x in (-4.05, 4.05):
                        if don == 90: rampa(x, -f - 2.4, x, -f - 8.7, .34, KZ + .75, .75, "Beyaz"); kutu((x, -f - 1.2, KZ + .37), (.34, 2.42, .76), "Beyaz", kati=True)
                        else: egik_boru((x, -f - 2.4), (x, -f - 8.5), KZ, .05); korkuluk([(x, -f - 2.4), (x, -f - .05)], KZ, .95, "Beyaz", 1.2, 2)
                else: plaka(dik(-3.2, -f - 1.8, 3.2, -f + .05), 0, .12, "Beton")
        with yerel(0, 0, 270): yazi("KÜTÜPHANE", 0, -W - 2.01, 4.95, .42, "Lacivert", 270); yazi("LIBRARY", 0, -W - 2.01, 4.3, .36, "Lacivert", 270)
        with yerel(0, 0, 180): yazi("ÖZAY ORAL KÜTÜPHANESİ", 0, -D - 2.01, 7.35, .42, "Lacivert", 270); yazi("LIBRARY", 0, -D - 2.01, 6.75, .36, "Lacivert", 270)
        # çatı: camlı kasnak üstünde bakır renkli alçak kırma çatı, tepesinde ışıklık panoları
        kutle(dik(-8.6, -8.6, 8.6, 8.6), kat=1, kat_h=1.15, taban=Z2, duvar="Gri", cephe=cephe("koyu", ara=1.7, en=1.5, boy=.75, den=.2, denizlik=False), cati=None, parapet=0); seritli_kirma(9.6, Z2 + 1.1, 2.45, ("BetonKoyu", "BejTas"), 44)
        # A-A kesitindeki yan yana üç kavisli ışıklık. En ve boy yaklaşık.
        z = Z2 + 3.6
        kutu((0, 0, z - .42), (6.96, 5.52, .84), "GriAcik")
        carpisma_kutu((0, 0, z - .22), (6.96, 5.52, 1.24))
        for y in (-1.8, 0, 1.8):
            for M, n in ((K._S["L0"], 8), (K._S["L1"], 4)):
                def kesit(j, x):
                    t = 2 * j / n - 1
                    return (*K._g((x, y + .9 * t)), K._z(z + .55 * (1 - t * t)))
                for j in range(n):
                    cam = [kesit(j, -3.4), kesit(j, 3.4), kesit(j + 1, 3.4), kesit(j + 1, -3.4)]
                    K._pencere(M, "petrol", cam, kv=(j / n, (j + 1) / n))
                    for x in (-3.4, 3.4):
                        uc = [kesit(0, x), kesit(j, x), kesit(j + 1, x)]
                        if 0 < j < n - 1: K._dortgen(M, "Antrasit", uc if x > 0 else uc[::-1])
                    if n == 8:
                        for x in (-3.4, -1.7, 0, 1.7, 3.4):
                            a, b = kesit(j, x), kesit(j + 1, x)
                            K._cubuk(a[:2], b[:2], a[2], .035, "GriAcik", b[2])
        for y in (-2.7, -.9, .9, 2.7):
            kutu((0, y, z + .02), (6.96, .09, .10), "Metal", uzak=False)
        # Bacanın bilezikleri, çatı kanalları ve ünite ızgaraları yalnızca yakından görülür.
        silindir(-5.2, .2, Z2 + 1.90, Z2 + 3.25, .73, "BeyazKirli", n=16)
        for h in (2.43, 3.25):
            silindir(-5.2, .2, Z2 + h, Z2 + h + .07, .78, "Metal", n=16, uzak=False)
        silindir(-5.2, .2, Z2 + 3.32, Z2 + 3.34, .63, "Antrasit", n=16, uzak=False)
        for don in (0, 90, 180, 270):
            with yerel(0, 0, don):
                kutu((0, 11.2, Z2 + .5), (21.58, .82, .55), "Metal")
                for x in (-10.7, -7.2, -3.6, 0, 3.6, 7.2, 10.7):
                    kutu((x, 11.2, Z2 + .5), (.06, .90, .62), "GriAcik", uzak=False)
                    kutu((x, 11.2, Z2 + .13), (.24, .69, .26), "Gri", uzak=False)
        for x, y in ((-15.4, -14.8), (15.4, -14.8), (-15.4, 14.8), (15.4, 14.8)):
            kutu((x, y, Z2 + .2), (6.4, 6, .35), "GriAcik")
            for off in (-2.8, -1.4, 0, 1.4, 2.8):
                kutu((x, y + off, Z2 + .39), (6.4, .06, .04), "Metal", uzak=False)
            with yerel(x + 2.2, y + 1.6, 0, Z2 + .38):
                kutu((0, 0, .4), (1.1, .9, .8), "BeyazKirli", uzak=False)
                kutu((0, 0, .8), (1.14, .95, .055), "Metal", uzak=False)
                silindir(0, 0, .825, .84, .388, "Antrasit", n=16, uzak=False)
                for i in range(-4, 5):
                    kutu((0, i * .08, .852), (2 * math.sqrt(.39 ** 2 - (i * .08) ** 2), .021, .022), "Metal", uzak=False)
                for d in (-.452, .452):
                    kutu((0, d, .4), (.92, .025, .6), "GriKoyu", uzak=False)
                    for k in range(5): kutu((0, d, .16 + k * .12), (.94, .055, .045), "Metal", uzak=False)
        for s in (-1, 1): silindir(s * 9.8, 17.6, Z2, Z2 + 2.6, .06, "Metal", n=6, uzak=False); silindir(17.6, s * 9.8, Z2, Z2 + 2.6, .06, "Metal", n=6, uzak=False)


# ================================================================ FBE, İşletme ve Ekonomi (köşesinde yuvarlak cam burun)
@bina("FBE")
def fbe():
    Z0, KH = 3.9, 3.6; Z2 = Z0 + KH; UST = Z2 + KH
    with yerel(139.46, -376.49, 125.2):  # x: yol boyunca kuzeybatıya, y: güneybatıya; yol cephesi y = 0
        CI = cephe("dar", ara=1.35, en=.78, boy=1.95, den=.95, say=2, bos=.1); TEK = cephe("dar", ara=1.68, en=.72, boy=1.95, den=.95, say=8, bos=.5)
        # iki üst kat; doğu köşesinde orta kat geri çekik
        orta = [(14.5, 0), (18.6, 0, CI, 8), (43.5, 0), (43.5, 15.3, CI, 7), (20.6, 15.2), (12.4, 23.3, CI, 5), (12.4, 40), (0, 40.2, CI, 7), (0, 17), (0, 14.5), (8, 14.5), (14.5, 8)]
        govde(orta, kat=1, kat_h=KH, taban=Z0, tavan=True, cati=None, parapet=0)
        govde([(0, 0, TEK), (14.5, 0), (18.6, 0, CI, 8), (43.5, 0), (43.5, 15.3, CI, 7), (20.6, 15.2), (12.4, 23.3, CI, 5), (12.4, 40), (0, 40.2, CI, 7), (0, 17), (0, 14.5, TEK)], kat=1, kat_h=KH, taban=Z2, tavan=True, parapet=.55)
        ZP = cephe("dortlu", ara=3.1, en=2.0, boy=1.75, den=1.1)
        govde([(14.5, 0), (18.6, 0), (18.6, 1.6, ZP), (40, 1.6), (40, 0), (43.5, 0), (43.5, 15.3, ZP), (20.6, 15.2, cephe("camkapi", ara=3, en=2, boy=2.6, den=.05, say=1, denizlik=False)), (12.4, 23.3, ZP), (12.4, 40), (0, 40.2), (0, 37), (1.4, 37, ZP), (1.4, 18.5), (0, 18.5), (0, 14.5), (8, 14.5), (14.5, 8)], kat=1, kat_h=Z0, cati=None, parapet=0)
        pencere(16.5, 0, 4.9, 1.6, 4.6, "izgara", 270); pencere(16.5, 0, 1.0, 1.6, 2, "izgara", 270)
        yazi("FACULTY OF", 23.2, 0, 7.75, .42, "Lacivert", 270); yazi("BUSINESS AND ECONOMICS", 23.2, 0, 7.12, .42, "Lacivert", 270)
        # yuvarlak cam burun: iki kat boyunca mavi yansımalı cam, altında kavisli beyaz teras
        yy = yay(8, 8, 6.5, 90, 360, 28); T = 1.15; tr = yay(8, 8, 8.35, 111, 339, 22)
        plaka(tr + [(15.8, 4.99), (14.6, 7.9), (7.9, 14.6), (4.99, 15.8)][1:3], 0, T, "Beyaz", "Bej", kati=True); korkuluk(tr[1:-1], T, 1.0, "GriAcik", 2, 3)
        plaka(yay(8, 8, 6.46, 0, 360, 24)[:-1], T, T + .75, "Beyaz"); camcephe(yy[::2], T + .75, Z2 - .55, "petrol", 1.2, 1.55); plaka(yay(8, 8, 6.56, 0, 360, 24)[:-1], Z2 - .56, Z2 + .02, "Beyaz")
        # camın önünde beyaz dikey kayıtlar ve kat hizasında kuşak; teras duvarına harpuşta (FBE_05 fotoğrafı)
        for i in range(0, 29, 2): x, y = yay(8, 8, 6.62, 90 + 270 * i / 28, 90 + 270 * i / 28, 1)[0]; kutu((x, y, (T + .75 + Z2 - .55) / 2), (.3, .13, Z2 - .55 - T - .75), "Beyaz", don=90 + 270 * i / 28, uzak=False)
        for p, q in zip(yy[::2], yy[2::2]):
            with cep(p, q) as L: cita(0, L, T + 2.42, T + 2.62, .16, "Beyaz", yuz="oud"); cita(0, L, T + .66, T + .8, .3, yuz="oud")
        for p, q in zip(tr[1:-1], tr[2:-1]):
            with cep(p, q) as L: cita(-.02, L + .02, T - .12, T + .03, .09, yuz="oud")
        for a in (171, 198, 225, 252, 279): x, y = yay(8, 8, 7.4, a, a, 1)[0]; isik(x, y, Z2, .7, a)
        for a in (171, 225, 279): x, y = yay(8, 8, 6.55, a, a, 1)[0]; silindir(x, y, T, Z2, .24, "Beyaz", n=10)
        merdiven(2.6, 15.0, 2.2, 7, 180, T / 7, .32, "Beton"); plaka(dik(2.6, 13.9, 5.2, 16.1), 0, T, "Beyaz", "Bej", kati=True); merdiven(15.3, 3.1, 2.2, 7, 270, T / 7, .32, "Beton"); plaka(dik(14.2, 3.1, 16.4, 5.4), 0, T, "Beyaz", "Bej", kati=True)
        # kuzeybatı ucu kulesi: uçta üç katlı ızgara camlar ve camlı kapı
        kutle([(43.4, 3.3), (51.2, 3.3), (51.2, 12.1), (43.4, 12.1)], kat=1, kat_h=UST + .75, cephe=None, parapet=.55, esya=False)
        for z in (.05, 4.75, 8.45): pencere(51.2, 6.9, z, 2.9, 2.6 if z > 1 else 3.6, "izgara", 0); pencere(46.9, 3.3, z + (.9 if z < 1 else 0), 1.0, 2.8, "izgara", 270); pencere(43.5, 1.9, z + (.9 if z < 1 else 0), .75, 2.8, "izgara", 0); pencere(47.4, 12.1, z + (.9 if z < 1 else 0), 1.8, 2.2, "izgara", 90)
        pencere(51.26, 6.9, .05, 1.7, 2.3, "camkapi", 0); sacak(dik(51.2, 5.2, 52.6, 8.6), 3.75, .16, "MaviOkul"); plaka(dik(51.2, 5, 53, 8.8), 0, .05, "Beton")
        pencere(22, 1.6, .05, 2.2, 2.6, "camkapi", 270, cik=.12); sacak(dik(20.4, -.6, 23.6, 1.7), 3.2, .16)
        # avluya bakan pahlı duvarda merdiven penceresi, saçak ve lambalar; güneybatı ucundaki sağır alın (ikisi de tahmin)
        with cep((20.6, 15.2), (12.4, 23.3)) as L:
            [pencere(L / 2, 0, z, 3.2, 2.5, "izgara") for z in (4.75, 8.4)]; cita(L / 2 - 1.9, L / 2 + 1.9, 2.85, 3.05, 1.5, "Beyaz"); [lamba(L / 2 + s * 1.7, 2.2) for s in (-1, 1)]; [cita(s - .18, s + .18, .32, UST + .5, .2, "Beyaz", yuz="oy") for s in (L / 2 - 2.6, L / 2 + 2.6)]; oluk(.4, UST); cita(L / 2 - 1.8, L / 2 + 1.8, -.05, .05, 1.5, "Beton")
        with cep((12.4, 40), (0, 40.2)) as L:
            derz(L, (Z0, Z2)); [cita(s - .2, s + .2, .32, UST + .5, .16, "Beyaz", yuz="oy") for s in (.2, L / 2 - 2, L / 2 + 2, L - .2)]; [pencere(L / 2 + s, 0, z, .72, 1.95, "dar") for s in (-.7, .7) for z in (Z0 + .95, Z2 + .95)]; servis_kapi(L / 2, 1.4, 2.3); klima(2.2, 0, 4.9); klima(L - 2.4, 0, 8.5)
        for a, b in (((18.6, 0), (43.5, 0)), ((43.5, 15.3), (20.6, 15.2)), ((12.4, 23.3), (12.4, 40)), ((0, 40.2), (0, 17))):   # orta katın altındaki damlalık, inişler
            with cep(a, b) as L: cita(0, L, Z0, Z0 + .16, .08, yuz="oud"); oluk(.35, UST, Z0 if b[0] == 43.5 else .12); oluk(L - .35, UST, Z0 if a[0] == 18.6 else .12)
        for x in (21, 25.5, 30, 34.5, 39): isik(x, .8, Z0, 1.2)
        with cep((51.2, 3.3), (51.2, 12.1)) as L: derz(L, (4.45, 8.05), (1.4, ), .34, UST + .7); lamba(1.75, 2.3); projektor(1.2, 0, UST + 1.3, 270)
        for x, y in ((24, 6), (26.2, 6), (28.4, 6), (30.6, 6), (5.6, 20.4), (5.6, 22.4)): cati_klima(x, y, UST)
        kanal([(23, 9.4), (34, 9.4), (34, 5)], UST, .55)
        kutle(dik(13.4, 6, 17.6, 10), kat=1, kat_h=2.1, taban=UST, duvar="KahveKoyu", cephe=cephe("koyu", ara=1.4, en=1.2, boy=1.1, den=.5, denizlik=False), parapet=.1, esya=False); kutu((15.5, 11.6, UST + .6), (2.6, 1.6, 1.1), "GriAcik"); canak(6, 30, UST, .8)


# ================================================================ RD, Raif R. Denktaş Derslikleri
@bina("RD")
def rd():
    KH = 3.7; UST = 3 * KH
    with yerel(160.97, -407.61, 33.7):  # yol ucu x = 0 (kuzeydoğu), bina -x yönüne uzar
        kutle(dik(-33.4, 0, 0, 22.9), kat=3, kat_h=KH, cephe=None, kenar={2: cephe("ikili", ara=3.1, en=2.3, boy=1.5, den=1)}, parapet=.6)
        # yol ucundaki sağır merdiven bloğu
        kutle(dik(-4.6, -.35, .35, 8.4), kat=1, kat_h=UST + 1.1, cephe=None, parapet=.45, esya=False)
        with cep((.35, -.35), (.35, 8.4)) as L: derz(L, (3.7, 7.4), (2.75, 5.55), .34, UST + 1.0); oluk(L - .3, UST + .9); projektor(1.4, .1, UST + 1.55, 270); lamba(7.4, 2.6)
        cevre(dik(-4.6, -.35, .35, 8.4), UST + .95, UST + 1.15, .12, "Beyaz")
        for z in (1.2, 4.9, 8.6): pencere(-2.2, -.35, z, 1.1, 1.7, "ikili", 270)
        # güneydoğu yüzü: 8 göz, her katta alt pencere, çıkma raf ve ince üst pencere
        for k in range(3):
            z = KH * k
            for i in range(8): x = -6.2 - 2.92 * i; pencere(x, 0, z + .85, 2.2, 1.05, "ikili", 270); pencere(x, 0, z + 2.55, 2.2, .5, "serit", 270, None)
            kutu((-16.4, -.42, z + 2.28), (23.6, .86, .16), "Beyaz"); [kutu((-4.8 - 2.92 * i, -.4, z + 1.75), (.18, .8, 1.9), "Beyaz") for i in range(9)]
        kutle(dik(-33.4, -.5, -28.9, .1), kat=1, kat_h=UST + .3, cephe=None, parapet=.3, esya=False)
        for k in range(3): [pencere(x, -.5, KH * k + .7, .95, 2.5, "izgara", 270) for x in (-32.4, -31.1, -29.8)]
        plaka(dik(-28.8, -.12, -4.6, .02), 0, .6, "TasKaplama")
        # kuzeydoğu yüzü: iki katta büyük pencere, yanında kısa ve uzun yatay yarıklar
        for k in (1, 2): z = KH * k; pencere(0, 10.3, z + .75, 2.5, 2.1, "dortlu", 0); pencere(0, 13.6, z + 2.05, 1.6, .5, "serit", 0); pencere(0, 18.6, z + 2.05, 4.6, .5, "serit", 0)
        with cep((0, 8.4), (0, 22.9)) as L: derz(L, (KH, 2 * KH), (6.9, ), 4.0, UST); oluk(L - .4, UST + .3); [cita(s - w / 2 - .1, s + w / 2 + .1, z + 2.62, z + 2.72, .4, "Beyaz") for z in (KH, 2 * KH) for s, w in ((5.2, 1.6), (10.2, 4.6))]
        # kuzeybatı yüzü: kat silmeleri, üç gözde bir ayak, klimalar, servis kapısı (tahmin)
        with cep((0, 22.9), (-33.4, 22.9)) as L:
            for z in (KH, 2 * KH): cita(0, L, z - .12, z + .12, .1, "Beyaz", yuz="oud")
            for i in range(11): s = L / 2 + (i - 5) * 3.1; cita(s - .16, s + .16, .3, UST + .5, .22, "Beyaz", yuz="oy")
            for s, z in ((5.85, 4.2), (12.05, 7.9), (15.15, .55), (21.35, 4.2), (24.45, 7.9), (30.65, 4.2)): klima(s, 0, z)
            for s in (10.8, 23.2): oluk(s, UST + .2)
        # mavi alınlıklı giriş saçağı ve tabelası
        SP = [(-.05, 8.4), (3.2, 8.4), (4.4, 9.6), (4.4, 20.4), (3.2, 21.6), (-.05, 21.6)]; plaka(SP, 3.05, 3.3, "Beyaz"); kusak(SP, 3.0, 3.95, .06, "MaviOkul", .2)
        yazi("RAİF R. DENKTAŞ DERSLİKLERİ", 4.46, 15, 3.48, .5, "Beyaz", 0)
        for y in (10.6, 19.4): kutu((3.5, y, 1.5), (.75, .95, 3.05), "TasKaplama", kati=True); kutu((3.5, y, .28), (.95, 1.15, .26), "Beton", uzak=False); kutu((3.5, y, 2.94), (.95, 1.15, .14), "Beyaz", uzak=False)
        for y in (11.5, 15, 18.5): isik(1.9, y, 3.05, 1.2, 90)
        kutu((3.5, 15, 2.92), (.4, 8, .26), "Beyaz", uzak=False); cevre(SP, 3.9, 4.02, .1, "BeyazKirli", atla=(5, ))
        plaka([(0, 8.6), (3.4, 8.6), (4.6, 9.8), (4.6, 20.2), (3.4, 21.4), (0, 21.4)], 0, .15, "Beton", "Bej", kati=True)
        camcephe([(.05, 9.2), (.05, 17)], .15, 3, "camduvar", 1.95); pencere(.06, 14.1, .15, 1.9, 2.4, "camkapi", 0); pencere(0, 19.4, 1.7, 2.4, .7, "serit", 0)
        for a, b, c, e in ((6.6, 9.3, 7.0, 17.6), (4.7, 17.2, 7.0, 17.6)): plaka(dik(a, b, c, e), 0, .7, "TasKaplama", "Beton", kati=True)
        for x, y in ((-8, 14), (-10.4, 14), (-12.8, 14), (-15.2, 14)): cati_klima(x, y, UST)
        kanal([(-7, 11.6), (-20.6, 11.6), (-20.6, 14)], UST, .55)
        # çatı arkası teknik oda
        kutle(dik(-33.2, 10, -22.5, 19), kat=1, kat_h=2.1, taban=UST, cephe=cephe("serit", ara=3.4, en=2, boy=.6, den=.9), parapet=.35, esya=False)
        # arka bağlantı ve kanatlar
        IK = cephe("ikili", ara=3.3, en=1.9, boy=1.6, den=1.0); Z = 3.9
        kutle([(-52.5, 0), (-43.6, 0), (-33.35, 0), (-33.35, 12.5), (-52.5, 12.5)], kat=2, kat_h=Z, cephe=None, kenar={1: IK, 3: IK}, parapet=.5)
        govde([(-52.4, -19.9, IK), (-40.3, -19.85), (-37.9, -17.4, IK), (-37.9, -1.4), (-43.6, -1.4), (-43.6, .1), (-52.4, .1, IK)], kat=2, kat_h=Z, parapet=.6)
        kutle(dik(-58.3, 12.45, -43.7, 24.3), kat=2, kat_h=Z, cephe=None, kenar={1: IK, 2: IK, 3: IK}, parapet=.6)
        for Q, atla in (([(-52.4, -19.9), (-40.3, -19.85), (-37.9, -17.4), (-37.9, -1.4), (-43.6, -1.4), (-43.6, .1), (-52.4, .1)], (3, 4, 5)), (dik(-58.3, 12.45, -43.7, 24.3), (0, ))): cevre(Q, Z - .12, Z + .12, .1, "Beyaz", atla)
        with cep((-52.4, -19.9), (-40.3, -19.85)) as L: oluk(.35, 7.9); klima(8.2, 0, 4.3); klima(4, 0, .5)
        with cep((-37.9, -17.4), (-37.9, -1.4)) as L: oluk(L - .5, 7.9); klima(5.2, 0, 4.3); klima(11.8, 0, 4.3)
        with cep((-43.6, .1), (-33.35, .1)): servis_kapi(4.4, 1.7, 2.3); derz(10.2, (Z, ))
        with cep((-33.35, 12.5), (-43.6, 12.5)): servis_kapi(8.6, 1.4, 2.3); klima(2, 0, 4.3)
        with cep((-33.4, 22.9), (-33.4, 12.5)) as L: derz(L, (KH, 2 * KH), (L / 2, ), .34, UST); klima(3, 0, 4.4); klima(3, 0, 8.1); oluk(L - .5, UST)
        # altıgen Mavi Salon, dilimli açık gri çatı
        H = [(-71.6, -.5), (-67, -6.8), (-57, -6.8), (-52.5, -.5), (-52.5, 6.2), (-57, 12.5), (-67, 12.5), (-71.5, 6.2)]; kutle(H, kat=1, kat_h=5.6, cephe=None, kenar={0: cephe("dar", ara=2, en=.9, boy=1.8, den=1.6), 6: cephe("dar", ara=2, en=.9, boy=1.8, den=1.6)}, parapet=0, cati=None); HS = genislet(H, .5)
        for M in (K._S["L0"], K._S["L1"]):
            for i in range(8):
                a, b, c = K._g(HS[i]), K._g(HS[(i + 1) % 8]), K._g((-62, 2.9)); K._dortgen(M, "GriAcik" if i % 2 else "Metal", [(*a, 5.55), (*b, 5.55), (*c, 7.9)], [(.2, .5), (.8, .5), (.5, .8)])
        for i in range(8): K._cubuk(K._g(HS[i]), K._g((-62, 2.9)), 5.6, .07, "BeyazKirli", 7.95)
        silindir(-62, 2.9, 7.7, 8.5, .55, "BeyazKirli", n=8, uzak=False); silindir(-62, 2.9, 8.5, 8.85, .75, "Metal", n=8, r2=.1, uzak=False)
        for i, (a, b) in enumerate(zip(H, H[1:] + H[:1])):   # köşe ayakları, oluk, yüksek panjurlar
            with cep(a, b) as L:
                cita(0, .3, 0, 5.26, .14, "Beyaz", yuz="oy"); cita(L - .3, L, 0, 5.26, .14, "Beyaz", yuz="oy"); cita(-.2, L + .2, 5.38, 5.54, .62); i not in (0, 1, 6) and menfez(L / 2, 4.4, 1.6, .7)
                if i == 1: cita(L / 2 - 1.9, L / 2 + 1.9, 2.85, 3.05, 1.5, "Beyaz"); lamba(L / 2 - 1.6, 2.3); lamba(L / 2 + 1.6, 2.3); cita(L / 2 - 1.7, L / 2 + 1.7, -.05, .05, 1.4, "Beton")
        halka(H, 5.25, 5.56, .5, "BeyazKirli"); pencere(-62, -6.8, .05, 2.2, 2.5, "camkapi", 270); canak(-48, -8, 2 * Z, .9); [silindir(-50 + i * 1.6, -13, 2 * Z, 2 * Z + 3.2, .04, "Metal", n=5, uzak=False) for i in range(4)]


# ================================================================ FBENEW, İşletme ve Ekonomi ek binası
@bina("FBENEW")
def fbenew():
    KH = 3.65; H5 = 5 * KH; D = "BeyazKirli"; SL = ("Gri", .12, .03); KZ = [KH * k for k in range(1, 5)]
    with yerel(109.72, -483.71, -54.3):  # x: güneydoğuya, y: kuzeydoğuya. Taban uydudan; OSM dikdörtgeni aynı merkezli ama kısa çizilmiş
        P = cephe("ikili", ara=3.4, en=2.0, boy=1.7, den=.9); DU = cephe("dar_uzun", ara=2.3, en=.75, boy=2.3, den=.75); FR = cephe("balkon", ara=3.6, en=2.2, boy=2.45, den=.08, denizlik=False)
        o = dict(kat=5, kat_h=KH, duvar=D, cephe=None, silme=SL, parapet=.75, cati="BeyazKirli")
        kutle(dik(-5.5, .2, 6, 21.6), kenar={0: P, 2: FR, 3: P}, **o)
        kutle([(6, -.8), (14.9, -.8), (14.9, 7.8), (21.5, 7.8), (21.5, 18.9), (6, 18.9)], kenar={0: P, 1: DU, 2: DU}, **o)
        kutle([(21.5, -2), (45.6, -2), (45.6, 9.7), (36.8, 9.7), (36.8, 26.4), (28.8, 26.4), (28.8, 20.7), (24, 20.7), (24, 9.7), (21.5, 9.7)], kenar={0: P, 2: P, 3: DU, 4: cephe("ikili", ara=3, en=2.2, boy=1.9, den=.8, say=1), 9: DU}, **o)
        kutle([(45.5, -3.8), (60.4, -3.8), (60.4, 15.8), (59.6, 15.8), (59.6, 27.6), (45.5, 27.6)], kenar={0: P, 1: P, 3: P, 4: {**FR, "say": 1}, 5: DU}, **o)
        # kuzeydoğu: koyu, cam ızgaralı merdiven kulesi ve bej panolar
        kutle(dik(21.4, 18.4, 24.4, 22.6), kat=1, kat_h=H5 + 1.6, duvar="Antrasit", cephe=None, parapet=.2, esya=False); camcephe([(24.0, 22.63), (21.8, 22.63)], .3, H5 + .9, "izgara", 2.3, 3.6)
        for z in [0] + KZ: kutu((26.5, 20.74, z + 1.85), (3.2, .1, 1.7), "Bej")
        # her katta koyu kenarlı balkonlar, zeminde geniş basamaklı ana giriş
        for z in KZ:
            for a, b, y, d in ((6.5, 13.4, 18.9, 1.9), (-4.6, 5.2, 21.6, 1.7), (50, 56, 27.6, 1.3)): plaka(dik(a, y, b, y + d), z - .22, z, "Antrasit", "BejTas", kati=True); korkuluk([(b, y), (b, y + d - .05), (a, y + d - .05), (a, y)], z, 1.05, "Antrasit", 1.8, 4)
            for x in (8.3, 11.6): pencere(x, 18.9, z + .05, 2.4, 2.5, "balkon", 90)
            # güneydoğu yüzünde yatay güneş kırıcılı kademeli balkonlar
            plaka(dik(60.4, 4.2, 61.9, 9.8), z - .2, z, D, "BejTas", kati=True); korkuluk([(60.4, 4.25), (61.85, 4.25), (61.85, 9.75), (60.4, 9.75)], z, 1.05, "Antrasit", 1.8, 4)
            for x in (16.4, 18.2, 20): kutu((x, 19.05, z + 1.8), (.14, .3, 3.3), "Beyaz", uzak=False)
        pencere(9.9, 18.9, .75, 5.6, 2.7, "camduvar", 90); pencere(9.9, 18.96, .75, 2, 2.4, "camkapi", 90); plaka(dik(6.4, 18.9, 13.6, 21.4), 0, .75, "Beton", "BejTas", kati=True); merdiven(10, 21.4, 7.2, 5, 90, .15, .34, "BejTas"); kolonlar([(6.7, 20.6), (13.3, 20.6)], .75, KH - .22, .3, "Antrasit")
        kutle(dik(61.0, 9.9, 64.2, 15.6), kat=1, kat_h=H5 + 1.2, duvar=D, cephe=None, parapet=.3, esya=False); kutle(dik(60.3, 11, 61.1, 14.6), kat=1, kat_h=H5, duvar="Antrasit", cephe=None, parapet=0, esya=False); camcephe([(64.23, 11.6), (64.23, 13.9)], 1, H5, "izgara", 2.4, 3.6)
        kutle(dik(51.2, 27.5, 54.8, 28.0), kat=1, kat_h=2.86, duvar=D, cephe=None, parapet=0, esya=False); pencere(53, 28.0, .05, 2, 2.5, "camkapi", 90); [pencere(x, 28.0, .5, .5, 1.95, "dar_uzun", 90) for x in (51.65, 54.35)]; sacak(dik(51, 27.6, 55, 29.4), 2.85, .16, "Antrasit"); plaka(dik(51, 27.6, 55, 29.4), 0, .05, "Beton"); kutu((59.75, 27.7, H5 / 2), (.5, .4, H5 + .7), "Antrasit"); kutle(dik(31, -2.4, 35, -1.9), kat=1, kat_h=2.86, duvar=D, cephe=None, parapet=0, esya=False); pencere(33, -2.4, .05, 2.2, 2.5, "camkapi", 270); [pencere(x, -2.4, .5, .5, 1.95, "dar_uzun", 270) for x in (31.45, 34.55)]; sacak(dik(30.8, -3.8, 35.2, -2), 2.85, .16, "Antrasit"); plaka(dik(30.8, -3.8, 35.2, -2), 0, .05, "Beton")
        # sağır yüzler: girişin yanındaki dikmeli bölüm ve kuzeydoğu alnı pencereyle bölünür, doğu kulesi fugalı (yerleri tahmin)
        for z in [0] + KZ: pencere(17.3, 18.9, z + .9, 1.1, 1.9, "dar", 90); pencere(19.1, 18.9, z + .9, 1.1, 1.9, "dar", 90); [pencere(x, 27.6, z + .75, .75, 2.3, "dar_uzun", 90) for x in (47.6, 58)]
        with cep((61, 9.9), (64.2, 9.9)) as L: derz(L, KZ)
        with cep((64.2, 15.6), (61, 15.6)) as L: derz(L, KZ); oluk(.5, H5 + .9)
        with cep((64.2, 9.9), (64.2, 15.6)) as L: derz(L, (), (1.3, L - 1.3), .34, H5 + 1.4); menfez(L / 2, H5 + .75, 1.4, .6)
        for x in (8.4, 11.6): isik(x, 20.2, KH - .22, 1.2)
        for z in KZ: isik(.4, 22.5, z - .22, 1.2); isik(9.9, 19.9, z - .22, 1.2)
        # çatılar: soğutma grupları, güneş enerjisi, kanal, bakım kapağı
        for x in (8.6, 10.7, 12.8, 49, 51.3, 53.6, 55.9): cati_klima(x, 3, H5)
        kanal([(48, 6), (57, 6), (57, 14)], H5, .6); kanal([(30, 6), (41, 6)], H5, .6)
        for x, y in ((-2, 6), (.4, 6), (2.8, 6), (31, 18), (33.4, 18)):
            gunes_isi(x, y, H5, 54.3)
        for i in range(5): kutu((30 + i * 2.6, 3, H5 + .7), (1.7, 1.1, 1.2), "GriAcik", uzak=False)


# ================================================================ DAUKOOP, tek katlı kooperatif marketi
@bina("DAUKOOP")
def daukoop():
    ZH = 3.0
    with yerel(84.77, -515.18, -60):  # x: güneydoğuya, y: kuzeydoğuya; vitrin yüzü güneybatı (-y)
        PB = cephe("parmaklik", ara=2.9, en=1.3, boy=1.25, den=1.0, sove=(.12, .06, "Beyaz")); PK = cephe("ikili", ara=3.2, en=1.4, boy=1.1, den=1.15)
        for x0, x1, y0 in ((0, 21.25, -5.5), (21.2, 35.8, -7)):
            on = [(0, PB), (2.6, None), (5.8, PB), (16.1, None)] if x0 < 1 else [(21.2, PB), (28.9, None), (32.3, PB)]
            govde([(x, y0, d) for x, d in on] + [(x1, y0, PK if x1 > 30 else None), (x1, 0, PK), (x0, 0, PK if x0 < 1 else None)], kat=1, kat_h=ZH, duvar="Krem", cati=None, parapet=0, esya=False); besik(dik(x0, y0, x1, 0), ZH, 1.05 if x0 < 1 else 1.25, "KoyuKiremit_Cati", .65, "Krem", "Beyaz", .28, 0)
            cati_oluk(dik(x0, y0, x1, 0), ZH, 1.05 if x0 < 1 else 1.25, 0, .65, (-1, 1) if x0 < 1 else (1, ), "KahveKoyu"); cevre(dik(x0, y0, x1, 0), -.05, .22, .06, "BetonKoyu", atla=(1, ) if x0 < 1 else ())
            for i in range(9): z = .3 + .32 * i; kutu(((x0 + x1) / 2, y0 - .005, z), (x1 - x0, .03, .025), "Bej", uzak=False); kutu(((x0 + x1) / 2, .005, z), (x1 - x0, .03, .025), "Bej", uzak=False)
        # beyaz direkli giriş sundurmaları
        for x, y0, w in ((4.2, -5.5, 3.2), (17.6, -5.5, 3.0), (30.6, -7, 3.4)):
            kutu((x, y0 - .02, 1.36), (w - .4, .12, 2.72), "Beyaz"); pencere(x, y0 - .08, .14, 2.0, 2.3, "camkapi", 270); plaka(dik(x - w / 2, y0 - 1.7, x + w / 2, y0), 0, .14, "Beton", "Krem", kati=True); kolonlar([(x - w / 2 + .15, y0 - 1.55), (x + w / 2 - .15, y0 - 1.55)], .14, 2.72, .16)
            besik([(x - w / 2, y0 - 1.6), (x + w / 2, y0 - 1.6), (x + w / 2, y0 + 1.5), (x - w / 2, y0 + 1.5)], 2.74, .72, "KoyuKiremit_Cati", .25, "Beyaz", "Beyaz", .2, 1)
        with yerel(10.9, -6.28, 0): kutu((0, 0, 3.12), (3.8, .12, .8), "MaviOkul"); yazi("DAÜ-KOOP", 0, -.06, 3.2, .38, "Sari", 270); yazi("MARKET", 0, -.06, 2.85, .16, "Beyaz", 270)
        plaka(dik(7.2, -7.6, 14.6, -6.6), 0, .5, "TasKaplama", "Yesil", kati=True); klima(13.82, 0, 2.1, 90); klima(28.5, 0, 2.1, 90); klima(20.2, -5.52, 2.3, 270); klima(7.42, 0, 2.1, 90)   # pencere aralarında
        with cep((35.8, 0), (21.2, 0)): servis_kapi(4.1, 1.0, 2.1, False); servis_kapi(10.5, 1.0, 2.1, False)
        with cep((21.25, 0), (0, 0)): servis_kapi(4.22, 1.5, 2.2, False); servis_kapi(17.02, 1.0, 2.1, False)
        for x, y0 in ((4.2, -5.5), (17.6, -5.5), (30.6, -7)):
            with yerel(x, y0): lamba(-1.55, 2.0); lamba(1.55, 2.0)
        for x in (3.2, 14, 26, 33): kutu((x, -2.7, ZH + 1.25), (.5, .5, .6), "BeyazKirli", uzak=False); kutu((x, -2.7, ZH + 1.6), (.66, .66, .08), "Gri", uzak=False)   # çatı havalandırmaları
