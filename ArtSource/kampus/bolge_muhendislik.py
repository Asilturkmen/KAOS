"""Mühendislik bölgesi: CMPE, IENG, EENG, CIVIL (aynı mimari aile) ve LAW. Kaynak: OSM planı, uydu, Street View, eski web fotoğrafları."""
from kampus_kit import *
import kampus_kit as K
import kampus_ince as I
from kampus_ince import *   # pencere, klima, yazi, cephe bundan sonra ince işçilikli olanlar
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../icler"))


# ================================================================ yardımcılar
class Hat:
    """A'dan B'ye duvar hattı. s: A'dan uzaklık, o: dışarı doğru uzaklık. dis: dışarının yaklaşık yönü (yerel eksende)."""
    def __init__(h, A, B, dis):
        h.A, h.L = A, math.dist(A, B); h.d = ((B[0] - A[0]) / h.L, (B[1] - A[1]) / h.L); n = (h.d[1], -h.d[0]); h.duz = n[0] * dis[0] + n[1] * dis[1] > 0; h.n = n if h.duz else (-n[0], -n[1])  # duz: dışarıdan bakınca A solda
        h.yon = math.degrees(math.atan2(h.n[1], h.n[0])); h.don = math.degrees(math.atan2(h.d[1], h.d[0]))
    def p(h, s, o=0): return (h.A[0] + h.d[0] * s + h.n[0] * o, h.A[1] + h.d[1] * s + h.n[1] * o)
    def kut(h, s0, s1, o0, o1): return K._ccw([h.p(s0, o0), h.p(s1, o0), h.p(s1, o1), h.p(s0, o1)])
    def uc(h, s0, s1, o=0): return (h.p(s0, o), h.p(s1, o)) if h.duz else (h.p(s1, o), h.p(s0, o))  # dışarıdan bakınca soldan sağa


def cam(P, tip, ku=(0, 1), kv=(0, 1), uzak=False):
    """Pencere dokusunun bir parçasını yüze basar (P: sol alt, sağ alt, sağ üst, sol üst)."""
    K._pencere(K._S["L1" if uzak else "L0"], tip, P, ku=ku, kv=kv)


def yuzey(hat, s0, s1, z0, z1, acik=(), o=0.0, cik=.18, renk="Beyaz", gir=.13, kapak=(1, 1, 1, 1), uzak=True):
    """hat üstünde s0..s1, z0..z1 arası, duvardan o + cik kadar önde duran delikli sıva katmanı.
    acik: (sol, sağ, alt, üst, tip[, ku, kv]) listesi; s0'dan ölçülür. tip None: içe çökük pano (arkadaki duvar görünür). kapak: sol, sağ, üst, alt kenar yüzleri."""
    a, b = hat.uc(s0, s1); a, b = np.array(K._g(a), float), np.array(K._g(b), float); L = float(np.linalg.norm(b - a)); d = (b - a) / L; n = np.array([d[1], -d[0]]); on = a + n * (o + cik); gir = min(gir, cik - .02); L0, L1 = K._S["L0"], K._S["L1"]; Z = K._z; KD = dict(L=L, z0=Z(0), H=12.0); q = lambda s, z, g=0.0: (*(on + d * s - n * g), Z(z))
    D = []
    for x in acik:
        x = tuple(x) + ((0, 1), (0, 1))[len(x) - 5:]
        if not hat.duz: x = (L - x[1], L - x[0]) + x[2:5] + ((1 - x[5][1], 1 - x[5][0]), x[6])
        D.append(x)
    kes = sorted({0.0, L} | {v for x in D for v in x[:2]}); par = []
    for u, w in zip(kes, kes[1:]):
        if w - u < 1e-4: continue
        h = sorted((x[2], x[3]) for x in D if x[0] <= u + 1e-5 and x[1] >= w - 1e-5); z = z0; pc = []
        for za, zb in h:
            if za > z + 1e-4: pc.append((z, za))
            z = max(z, zb)
        if z1 > z + 1e-4: pc.append((z, z1))
        if par and par[-1][2] == pc: par[-1][1] = w
        else: par.append([u, w, pc])
    A, B = on, on + d * L
    for u, w, pc in par:
        for za, zb in pc: K._duvar(L0, renk, A, B, Z(za), Z(zb), u, w, KD)
    if uzak: K._duvar(L1, renk, A, B, Z(z0), Z(z1), 0, L, KD)
    yan = [(.2, .4)] * 4; g0 = cik; m4 = [(0, 0)] * 4
    for x in D:
        x0, x1, za, zb, tip, ku, kv = x; g = gir if tip else g0; t = [(.2, .45)] * 4
        bit = lambda i, j: any(abs(y[i] - x[j]) < 1e-4 and y[2] == za for y in D)   # yanındaki parçayla bitişikse arada duvar yok
        if not bit(1, 0): K._dortgen(L0, renk, [q(x0, za), q(x0, za, g), q(x0, zb, g), q(x0, zb)], t, m4)
        if not bit(0, 1): K._dortgen(L0, renk, [q(x1, za, g), q(x1, za), q(x1, zb), q(x1, zb, g)], t, m4)
        if za > z0 + 1e-3: K._dortgen(L0, renk, [q(x0, za), q(x1, za), q(x1, za, g), q(x0, za, g)], [(.2, .85)] * 4, m4)
        if zb < z1 - 1e-3: K._dortgen(L0, renk, [q(x0, zb, g), q(x1, zb, g), q(x1, zb), q(x0, zb)], [(.2, .2)] * 4, m4)
        if tip:
            cam([q(x0, za, g), q(x1, za, g), q(x1, zb, g), q(x0, zb, g)], tip, ku, kv)
            if uzak: cam([q(x0, za, -.05), q(x1, za, -.05), q(x1, zb, -.05), q(x0, zb, -.05)], tip, ku, kv, True)
            if za - z0 > .3: p, r = on + d * (x0 - .06), on + d * (x1 + .06); K._prizma(L0, p, r, Z(za - .08), Z(za), .08, "BeyazKirli", n)
    if Z(z0) < .06 and z1 - z0 > 2:
        s = 0.0
        for x in sorted([x for x in D if x[2] < .45], key=lambda x: x[0]) + [(L, L)]:
            if x[0] - s > .1: K._prizma(L0, on + d * s, on + d * x[0], Z(0) - .05, Z(.34), .04, "BetonKoyu", n)
            s = x[1]
    if z1 > 9: K._prizma(L0, on, on + d * L, Z(z1 - .07), Z(z1 + .07), .06, "BeyazKirli", n)
    for M in ((L0, L1) if uzak else (L0,)):
        if kapak[0 if hat.duz else 1]: K._dortgen(M, renk, [q(0, z0, cik), q(0, z0), q(0, z1), q(0, z1, cik)], yan, m4)
        if kapak[1 if hat.duz else 0]: K._dortgen(M, renk, [q(L, z0), q(L, z0, cik), q(L, z1, cik), q(L, z1)], yan, m4)
        if kapak[2]: K._dortgen(M, renk, [q(0, z1), q(L, z1), q(L, z1, cik), q(0, z1, cik)], [(.5, .95)] * 4, m4)
        if kapak[3]: K._dortgen(M, renk, [q(0, z0, cik), q(L, z0, cik), q(L, z0), q(0, z0)], [(.5, .2)] * 4, m4)


def disler(hat, sler, z0, z1, der=.42, taban=.56, uc=.16, o=0.0, renk="Beyaz"):
    """Pencereler arasındaki sivrilen düşey dişler (üstten bakınca testere)."""
    Z = K._z
    for s in sler:
        a, b = hat.uc(s - taban / 2, s + taban / 2, o - .02); c, e = hat.uc(s - uc / 2, s + uc / 2, o + der); a, b, c, e = [K._g(p) for p in (a, b, c, e)]
        for M in (K._S["L0"], K._S["L1"]):
            for p, r, t in ((c, e, (.45, .7)), (a, c, (.35, .55)), (e, b, (.35, .55))): K._dortgen(M, renk, [(*p, Z(z0)), (*r, Z(z0)), (*r, Z(z1)), (*p, Z(z1))], [(.3, t[0]), (.36, t[0]), (.36, t[1]), (.3, t[1])], [(0, 0)] * 4)
            K._dortgen(M, renk, [(*a, Z(z1)), (*c, Z(z1)), (*e, Z(z1)), (*b, Z(z1))], [(.5, .95)] * 4, [(0, 0)] * 4)
            K._dortgen(M, renk, [(*b, Z(z0)), (*e, Z(z0)), (*c, Z(z0)), (*a, Z(z0))], [(.5, .2)] * 4, [(0, 0)] * 4)


YARIM = ((0, .5), (0, 1))   # ızgara dokusunun yarısı: 2 x 4 göz
IZ3 = ((0, 1), (.25, 1))    # ızgara: 4 x 3 göz
UST = 11.5                  # kutulu kanatların korkuluk üstü
BLOK = 12.0                 # dişli blokların korkuluk üstü


def izgara(orta, z, nx, ny, goz=.55):
    """nx x ny gözlü geniş pencere: yuzey için açıklık listesi."""
    s = orta - nx * goz / 2; D = []
    for k, ku in ([(nx, (0, nx / 4))] if nx < 5 else [(nx // 2, (0, nx // 2 / 4)), (nx - nx // 2, (1 - (nx - nx // 2) / 4, 1))]): D.append((s, s + k * goz, z, z + ny * goz, "izgara", ku, (1 - ny / 4, 1))); s += k * goz
    return D


def govde_duvar(plan, alt, ust, duvarlar, cati="DuzCati", par=.6, tavan=True):
    """Çokgen kütle; duvarlar: {kenar: açıklık listesi (sol ölçülü)}: o kenarlara gömme pencereli sıva katmanı gelir. Plan saat yönünün tersine."""
    m = K._ccw(plan); assert m[0] == tuple(plan[0]), "plan ters"; kutle(genislet(m, -.18), taban=alt, kat=1, kat_h=ust - par - alt, cephe=None, parapet=par, tavan=tavan, esya=False, cati=cati)
    for i, D in duvarlar.items():
        a, b = m[i], m[(i + 1) % len(m)]; H = Hat(a, b, (b[1] - a[1], a[0] - b[0])); yuzey(H, 0, H.L, alt, ust + .02, [x if x[0] >= 0 else (x[0] + H.L, x[1] + H.L) + tuple(x[2:]) for x in D], o=-.18, gir=.15)
    return m


# ================================================================ mühendislik ailesinin ortak parçaları
def blok(u0, v0, u1, v1, disli, sayi=8, en=1.42, tip="dortlu", zemin_tip="dortlu", boy=1.75, zboy=1.75, ku=(0, 1)):
    """3 katlı dişli blok. disli: {kenar: (baştan, sondan) boş pay}: dişli pencereli kenarlar (0 güney, 1 doğu, 2 kuzey, 3 batı). Öteki kenarlar düz duvar, panosu ayrıca (panolu)."""
    P = dik(u0, v0, u1, v1); g, q = .34, .24; ic = lambda k, d: d if k in disli else 0; gov = lambda d: dik(u0 + ic(3, d), v0 + ic(0, d), u1 - ic(1, d), v1 - ic(2, d))
    kutle(gov(q), taban=3.6, kat=2, kat_h=3.75, cephe=None, parapet=BLOK - 11.1, tavan=True)
    kutle(gov(g + q), kat=1, kat_h=3.6, cephe=None, parapet=0, cati=None, esya=False)
    for k, (a, b) in disli.items():
        A, B = P[k], P[(k + 1) % 4]; L = math.dist(A, B); H = Hat(A, B, [(0, -1), (1, 0), (0, 1), (-1, 0)][k]); n = max(1, round((L - a - b) * sayi / 16.7)); ar = (L - a - b) / n
        w = [a + ar * (i + .5) for i in range(n)]
        yuzey(H, 0, L, 3.6, BLOK + .02, [(s - en / 2, s + en / 2, z, z + boy, tip if (i * 7 + int(z)) % 5 else "ikili_perde", ku) for i, s in enumerate(w) for z in (4.65, 8.4)], o=-q, cik=q, gir=.2)
        yuzey(H, 0, L, 0, 3.6, [(s - en / 2, s + en / 2, 1.0, 1.0 + zboy, zemin_tip, ku) for s in w], o=-g - q, cik=q, gir=.18, kapak=(1, 1, 0, 0))
        disler(H, [a + ar * i for i in range(n + 1)], 3.6, BLOK + .03); disler(H, [a + ar * i for i in range(1, n)], 0, 3.6, der=.2, taban=.4, uc=.2, o=-g)
        for s0, s1 in ((-.12, .3), (L - .3, L + .12)): plaka(H.kut(s0, s1, -.7, -.01), 0, 3.61, "Beyaz", kati=True)   # köşe ayağı: zemin girintisini komşu kütleye kapatır


def panolu(A, B, dis, sutun, pencere_kat, alt=0.0):
    """Blokların uç duvarı: katlar boyunca içe çökük dikdörtgen panolar ve ortada ızgara pencere sütunu. sutun: (s0, s1, 'p' veya 'c')."""
    H = Hat(A, B, dis); D = []
    for s0, s1, t in sutun:
        for kt, (za, zb) in enumerate(((.45, 3.0), (4.15, 7.05), (7.85, 10.75))):
            if t == "p": D.append((s0, s1, za, zb, None))
            else:
                x = pencere_kat[kt]
                if x: D.append((s0 + x[0], s0 + x[1], x[2], x[3], x[4], (0, 1), (0, 1)))
    yuzey(H, 0, H.L, alt, BLOK + .02, D, cik=.16); return H


def kutulu(A, B, dis, kose=6.8, kutu_say=5, kutu_en=3.3, genis=3.0, der=1.0, sutunlar=True, klima_say=2):
    """Uzun cephe: üst iki katta öne çıkan sağır kutular, aralarında ikişer dar pencere; altı kolonlu açık galeri. A köşe tarafı, hat pencere düzleminde."""
    H = Hat(A, B, dis); L = H.L; k = kutu_say; cf = (L - kose - genis - k * kutu_en) / max(k - 1, 1); s = kose; KA = ((4.35, 6.6), (8.05, 10.3)); r = random.Random(int(L * 100)); orta = []
    def ara(w, cift):
        c = w / 2; D = []
        for za, zb in KA:
            if cift: D += [(c - 1.02, c - .14, za, zb, "izgara", *YARIM), (c + .14, c + 1.02, za, zb, "izgara", *YARIM)]
            else: D.append((c - 1.32, c + 1.32, za, zb, "izgara"))
        yuzey(H, s, s + w, 2.95, UST, D, cik=.16, kapak=(0, 0, 1, 1))
    ara(genis, False); s += genis
    for i in range(k):
        plaka(H.kut(s, s + kutu_en, -.25, der), 3.62, UST + .03, "Beyaz", kati=True); plaka(H.kut(s - .06, s + kutu_en + .06, -.25, der + .06), UST - .04, UST + .09, "BeyazKirli", uzak=False); [plaka(H.kut(s - .012, s + kutu_en + .012, -.02, der + .012), z, z + .03, "Gri", uzak=False) for z in (6.15, 8.65)]; yuzey(H, s, s + kutu_en, 2.95, 3.62, cik=.16, kapak=(0, 0, 0, 1)); orta.append(s + kutu_en / 2); s += kutu_en
        if i < k - 1: ara(cf, True); s += cf
    plaka(H.kut(kose - .4, L, -.5, 0), 2.95, 3.25, "Beyaz")
    if sutunlar:
        for s in orta: plaka(H.kut(s - .55, s + .55, -.55, .1), 0, 3.0, "Beyaz", kati=True)
        for i, s in enumerate(orta):   # galeri tavanı: kolondan iç duvara kiriş, aralarda floresan
            p = H.p(s, -2.05); kutu((*p, 3.07), (.3, 3.0, .26), "Beyaz", don=H.don, uzak=False); i and isik(*H.p((s + orta[i - 1]) / 2, -1.9), 3.2, 1.4, H.don)
    for _ in range(klima_say):
        i = r.randrange(k); p = H.p(kose + genis + i * (kutu_en + cf) + kutu_en * .5, der); klima(*p, r.choice((4.3, 7.9)), H.yon)
    return H


def kose_blok(x, y, b=6.8, der=1.0, sx=1, sy=1):
    """Köşede kolonlar üstünde duran üst iki kat; iki dış yüzde kat başına bir uzun pencere. (x, y): pencere düzlemlerinin kesiştiği köşe; b: kanat boyunca uzunluk."""
    d = der; u = lambda a, c: (x + a * sx, y + c * sy); P = K._ccw([u(-d, -d), u(b, -d), u(b, b), u(-d, b)]); kutle(P, taban=2.9, kat=1, kat_h=UST - .45 - 2.9, cephe=None, parapet=.5, tavan=True, esya=False)
    for A, B, dis in ((u(-d, -d), u(b, -d), (0, -sy)), (u(-d, -d), u(-d, b), (-sx, 0))):
        H = Hat(A, B, dis); m = H.L * .5; yuzey(H, 0, H.L, 2.9, UST + .02, [(m - .68, m + .68, z, z + 2.75, "izgara", *YARIM) for z in (4.05, 7.75)], cik=.16)
    for a, c in ((-d + .5, -d + .5), (b - .5, -d + .5), (-d + .5, b - .5)): p = u(a, c); kutu((*p, 1.5), (1.0, 1.0, 3.0), "Beyaz", kati=True)
    cevre(P, 2.9, 3.05, .24); isik(*u(b * .4, b * .15), 2.9, 1.4); isik(*u(b * .15, b * .5), 2.9, 1.4, 90)


def yarik(H, h):
    """Merdiven kulesinin ortasında kat kat uzun, dar, beş gözlü pencere."""
    m = H.L / 2; yuzey(H, 0, H.L, .02, h + .02, [(m - .42, m + .42, z, z + 2.35, "izgara", (0, .25), (0, 1)) for z in (1.1, 4.8, 8.5)], cik=.16)


def boru(*noktalar, z1=11.4, renk="BeyazKirli"):
    for x, y in noktalar: silindir(x, y, .1, z1, .055, renk, n=6, kati=False)


def kule(P, kenar, dis, h=12.35, pencereler=True):
    """Kutulu kanatla blok arasındaki merdiven kulesi."""
    kutle(P, kat=1, kat_h=h - .5, cephe=None, parapet=.5, esya=False)
    if pencereler:
        P = K._ccw(P); H = Hat(P[kenar], P[(kenar + 1) % len(P)], dis); m = H.L / 2; yarik(H, h)
    Q = K._ccw(P)
    with cep(Q[kenar], Q[(kenar + 1) % len(Q)]) as L:   # kulenin yüzü: kat fugaları, iniş borusu, lamba; penceresizse panjurlar
        o = 0. if not pencereler else .16
        with yerel(0, -o): derz(L, (3.6, 7.35)); oluk(.4, h - .4); lamba(L - .8, 2.5); [menfez(L / 2, z, 1.2, .7) for z in (6.4, 10.2) if not pencereler]


def giris(P4, P3, P2, P1, ic, alt, ust, katlar, boy=2.05, en=1.2, kolon=(.75, 1.35, 5.0), yan=((3, 2.35), (3, 2.35)), cati="DuzCati", goz=YARIM):
    """Sekizgen giriş kütlesi. P4-P3 ve P2-P1 yan yüzler (yan: pencere sayısı, aralık), P3-P2 45 derecelik sağır ön yüz. alt: ön duvarın alt kotu, ic: arkada kalan plan noktaları, kolon: köşe eni, ara eni, orta açıklık."""
    pl = K._ccw([P4, P3, P2, P1] + list(ic)); m = (sum(p[0] for p in pl) / len(pl), sum(p[1] for p in pl) / len(pl))
    kutle(genislet(pl, -.18), taban=alt, kat=1, kat_h=ust - .7 - alt, cephe=None, parapet=.7, tavan=True, esya=False, cati=cati)
    hat = lambda a, b: Hat(a, b, ((a[0] + b[0]) / 2 - m[0], (a[1] + b[1]) / 2 - m[1]))
    for (a, b), (n, ar) in (((P4, P3), yan[0]), ((P2, P1), yan[1])):
        H = hat(a, b); yuzey(H, 0, H.L, alt, ust + .02, [(H.L / 2 + (i - (n - 1) / 2) * ar - en / 2, H.L / 2 + (i - (n - 1) / 2) * ar + en / 2, z, z + boy, "izgara", *goz) for i in range(n) for z in katlar], o=-.18, gir=.15)
        for a, b in ((0, .7), (H.L - .7, H.L)): plaka(H.kut(a, b, -.9, 0), 0, alt + .02, "Beyaz", kati=True)
    H = hat(P3, P2); L = H.L; [isik(*H.p(L * t, -2.1), alt, 1.5, H.don) for t in (.2, .5, .8)]; [projektor(*H.p(L * t, -.1), ust, H.yon) for t in (.16, .84)]
    yuzey(H, 0, L, alt, ust + .02, o=-.18); [K._prizma(K._S["L0"], *(np.array(K._g(p)) for p in H.uc(0, L, .0)), K._z(z), K._z(z + .025), .006, "Gri", np.array(K._yon(H.yon))) for z in (alt + 1.7, alt + 4.4, ust - 1.3)]; [K._prizma(K._S["L0"], *(np.array(K._g(p)) for p in H.uc(L * t - .012, L * t + .012, .0)), K._z(alt + 1.7), K._z(ust - .1), .006, "Gri", np.array(K._yon(H.yon))) for t in (.25, .5, .75)]; kk, ka, ac = kolon; o = (L - ac) / 2
    for a, b in ((0, kk), (o - ka, o), (L - o, L - o + ka), (L - kk, L)): plaka(H.kut(a, b, -.9, 0), 0, alt + .02, "Beyaz", kati=True)
    return H


def ahsap_kapi(H, L, z, h=2.75, o=0.0):
    """Kahverengi ahşap camlı giriş: ortada çift kanat, yanlar kırıklı camekan. H: arka duvar hattı."""
    m = L / 2; n = lambda s, oo: H.p(s, o + oo); pts = [n(m - 3.1, .03), n(m - 2.1, 1.1), n(m + 2.1, 1.1), n(m + 3.1, .03)]; pts = pts if H.duz else pts[::-1]
    camcephe(pts, z, z + h, "koyu", modul=1.05, kat_h=h); plaka([n(m - 3.2, 0), n(m - 2.15, 1.2), n(m + 2.15, 1.2), n(m + 3.2, 0)], z + h, z + h + .16, "Kahve")
    D = Hat(n(m - 2.1, 1.1), n(m + 2.1, 1.1), H.n)
    for i in range(4): a, b = D.uc(.06 + i * 1.05, .99 + i * 1.05, .02); K._prizma(K._S["L0"], K._g(a), K._g(b), K._z(z + .05), K._z(z + 1.05), .05, "Ahsap", np.array(K._yon(H.yon)))
    for s in (0, 1.05, 2.1, 3.15, 4.2): p = D.p(s, .05); kutu((*p, z + h / 2), (.1, .1, h), "Kahve", don=H.don, uzak=False)
    for a, b in ((.4, m - 3.4), (m + 3.4, L - .4)):
        if b - a > .8: q0, q1 = H.uc(a, b, o + .04); camcephe([q0, q1], z, z + h, "koyu", modul=1.1, kat_h=h)


def korkuluk_duvar(Q, kal=.16, renk="Beyaz"):
    """Yerel x-z düzleminde dörtgen (merdiven küpeştesi), y yönünde kal kadar kalın."""
    Z = K._z
    for M in (K._S["L0"], K._S["L1"]):
        o, a = [[(*K._g((x, y)), Z(z)) for x, z in Q] for y in (0, kal)]
        for P in (o, a[::-1], *[(o[i], a[i], a[(i + 1) % 4], o[(i + 1) % 4]) for i in range(4)]): K._dortgen(M, renk, list(P), [(.3, .5)] * 4, [(0, 0)] * 4)
    K._S["C"].yuz(o, "c", None)


def klimalar(noktalar, z, don=0):
    if not I.ICLI:
        for i, (x, y) in enumerate(noktalar): cati_klima(x, y, z, don + (i % 3) * 3, 1.2, .8, 1.0)
        return
    for i, (x, y) in enumerate(noktalar): kutu((x, y, z + .55), (1.1, .5, .9), "BeyazKirli", don=don + (i % 3) * 3, uzak=False); kutu((x, y, z + .06), (1.3, .8, .12), "GriAcik", don=don, uzak=False)


# ================================================================ CMPE ve EENG'in ortak gövdesi (EENG 180 derece dönük eşi)
AVLU = [(13, 18.5), (16.6, 12.5), (30, 12.5), (30, 19.5), (25.6, 21.8), (23.6, 25.6), (23.6, 30.4), (13, 30.4)]
P1, P2, P3, P4 = (26.8, 44.7), (35.5, 44.65), (44.35, 35.9), (44.35, 27.9)
GOL = dict(den=.95, bos=.8)


def ruzgarlik(H, L, z, h=2.75, on=False):
    """CMPE girişi: ahsap_kapi ile aynı görünüm, ama ortadaki iki kanat oyunda açılır (BinaIci özelliği koyar). on: öne çıkan ahşap kısım; kabuk açıldıktan sonra eklenir ki kesilmesin (_cmpe_ac). Yoksa yalnızca iki yandaki camlar."""
    if not on:
        for a, b in ((.4, L / 2 - 3.4), (L / 2 + 3.4, L - .4)): q0, q1 = H.uc(a, b, .04); camcephe([q0, q1], z, z + h, "koyu", modul=1.1, kat_h=h)
        return
    m = L / 2; n = lambda s, oo: H.p(s, oo); pts = [n(m - 3.1, .03), n(m - 2.1, 1.1), n(m + 2.1, 1.1), n(m + 3.1, .03)]; pts = pts if H.duz else pts[::-1]; camcephe(pts[:2], z, z + h, "koyu", modul=1.5, kat_h=h); camcephe(pts[2:], z, z + h, "koyu", modul=1.5, kat_h=h)
    plaka([n(m - 3.2, 0), n(m - 2.15, 1.2), n(m + 2.15, 1.2), n(m + 3.2, 0)], z + h, z + h + .16, "Kahve"); D = Hat(n(m - 2.1, 1.1), n(m + 2.1, 1.1), H.n)
    for i in (0, 3): a, b = D.uc(.06 + i * 1.05, .99 + i * 1.05, .02); camcephe([a, b], z, z + h, "koyu", modul=1.05, kat_h=h); K._prizma(K._S["L0"], K._g(a), K._g(b), K._z(z + .05), K._z(z + 1.05), .05, "Ahsap", np.array(K._yon(H.yon)))
    a, b = D.uc(1.05, 3.15, .02); camcephe([a, b], z + 2.36, z + h, "koyu", modul=2.1, kat_h=h - 2.36); p = D.p(2.1, .02); kutu((*p, z + 2.33), (2.1, .08, .07), "Kahve", don=H.don, uzak=False)
    a, b = D.uc(0, 4.2, .02); K._pencere(K._S["L1"], "koyu", [(*K._g(a), K._z(z)), (*K._g(b), K._z(z)), (*K._g(b), K._z(z + h)), (*K._g(a), K._z(z + h))])
    for s in (0, 1.05, 3.15, 4.2): p = D.p(s, .05); kutu((*p, z + h / 2), (.1, .1, h), "Kahve", don=H.don, uzak=False)


def govde(taraca, zemin_tip="dortlu", avlu_tip="dortlu", kapi=ahsap_kapi, merdiven=False):
    """merdiven: avlunun pahlı köşesindeki ana merdivenin ayağı zeminde de kapalı, pencereleri sahanlıklarda (içi gezilen CMPE)."""
    kutle([(.9, .9), (44.3, .9), (44.3, 27.8), (44.0, 28.2), (44.0, 35.6), (35.2, 44.3), (.9, 44.3)], taban=3.2, kat=2, kat_h=3.7, zemin_h=4.1, parapet=UST - 11.0, tavan=True, ic=[AVLU], cephe=None,
          kenar={7 + i: [cephe("dortlu", ara=a, en=1.5, boy=1.65, den=1.35, bos=.5), cephe("dortlu", ara=a, en=1.5, boy=1.65, den=.95, bos=.5)] for i, a in [q for q in ((1, 3.0), (2, 3.0), (6, 3.0), (7, 3.0)) if not (merdiven and q[0] == 6)]} | {7 + i: [cephe("izgara", say=1, en=2.3, boy=2.1, den=d, bos=.3) for d in (1.2, .8)] for i in (0, 3, 4, 5)})
    zem = [(19.5, 4.5), (44.3, 4.5), (44.3, 28), (43.1, 28), (43.1, 33.3), (41.3, 33.3), (32.9, 41.7), (32.9, 43.4), (26.8, 43.4), (26.8, 44.3), (4.5, 44.3), (4.5, 24), (13, 24), (13, 30.4), (23.6, 30.4), (23.6, 25.6), (25.6, 21.8), (30, 19.5), (30, 12.5), (19.5, 12.5)]
    av = cephe(avlu_tip, ara=3.0, en=1.6, boy=1.6, den=1.0); gal = cephe("izgara", ara=5.6, en=2.3, boy=2.0, den=.75, denizlik=False)
    kutle(zem, kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={0: gal, 10: gal, 13: av, 14: av, 16: None, 17: av, 18: av})
    gz = cephe("izgara", say=1, ara=4, en=2.6, boy=2.1, den=.6)
    if merdiven:
        kutle([(4.5, 7.2), (7.2, 7.2), (7.2, 4.5), (13, 4.5), (13, 10.35), (16.6, 12.5), (13, 18.5), (4.5, 18.5)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={2: gz, 7: gz})
        for z, b in ((2.5, 1.5), (5.95, 1.6), (8.9, 1.6)): pencere(14.8, 15.5, z, 2.8, b, "izgara", 30.96)
    else: kutle([(4.5, 7.2), (7.2, 7.2), (7.2, 4.5), (13, 4.5), (13, 18.3), (4.5, 18.3)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={2: gz, 5: gz})
    pencere(5.85, 7.2, .15, 1.9, 2.5, "camkapi", 270); pencere(7.2, 5.85, .15, 1.5, 2.2, "izgara", 180); pencere(13, 9, .15, 1.6, 2.3, "kapi", 0); pencere(27.5, 4.5, .15, 2.6, 2.6, "camkapi", 270); pencere(4.5, 31, .15, 2.6, 2.6, "camkapi", 180); pencere(19.5, 8.3, .15, 1.6, 2.3, "kapi", 180); pencere(24.6, 23.7, .05, 1.8, 2.4, "camkapi", 208)
    plaka([(.5, .5), (37, .5), (37, 4.6), (19.6, 4.6), (19.6, 12.6), (12.9, 12.6), (12.9, 4.6), (7.3, 4.6), (7.3, 7.3), (4.6, 7.3), (4.6, 18.2), (13.1, 18.2), (13.1, 24.1), (4.6, 24.1), (4.6, 37.4), (.5, 37.4)], 0, .15, "BejTas", kati=True)
    kutulu((.9, .9), (37.0, .9), (0, -1)); kutulu((.9, .9), (.9, 37.2), (-1, 0)); kose_blok(.9, .9)
    # giriş taraçası ve arka duvardaki ahşap kapı
    plaka([(26.8, 43.5), (32.8, 43.5), (32.8, 41.8), (41.4, 33.2), (43.2, 33.2), (43.2, 27.9), (44.6, 27.9), (44.6, 36.05), (35.6, 44.95), (26.8, 44.95)], 0, taraca, "BejTas", kati=True)
    kapi(Hat((41.3, 33.3), (32.9, 41.7), (1, 1)), 11.88, taraca)
    for a, b, y in (((26.8, 43.4), (32.9, 43.4), 1), ((43.1, 28), (43.1, 33.3), 0)): H = Hat(a, b, (1 - y, y)); q = H.uc(.15, H.L - .12, .05); camcephe(q, taraca + .03, 3.15, "koyu", modul=1.45, kat_h=1.4); [K._prizma(M, *(np.array(K._g(p)) for p in q), K._z(3.1), K._z(3.74), .1, "Beyaz", np.array(K._yon(H.yon))) for M in (K._S["L0"], K._S["L1"])]


@bina("CMPE")
def cmpe():
    I.ICLI = True   # _cmpe_ac bitince kapanır
    with yerel(-69.1, 61.5, 21.4):
        govde(.32, kapi=ruzgarlik, merdiven=True); plaka([(24.0, 24.75), (23.1, 24.3), (24.05, 22.25), (25.1, 22.75)], 0, .16, "BejTas", kati=True)   # avlu kapısının basamağı
        blok(0, 44.3, 26.8, 61.4, {3: (.3, .3), 1: (.3, .3)})
        blok(44.3, 0, 60.8, 27.9, {0: (.3, .3), 2: (.3, .3)})
        kule(dik(-1.7, 38.2, 5, 44.3), 3, (-1, 0)); kule(dik(37.0, -1.7, 44.3, 5), 0, (0, -1))
        # kuzey ucu: 2 pano, pencere sütunu, 2 pano
        pn = ((.9, 5.5, "p"), (6.4, 11.0, "p"), (11.7, 15.1, "c"), (15.8, 20.4, "p"), (21.3, 25.9, "p"))
        panolu((26.8, 61.4), (0, 61.4), (0, 1), pn, ((.1, 3.3, 1.0, 2.6, "parmaklik"), (.1, 3.3, 4.6, 6.9, "izgara"), (.1, 3.3, 8.3, 10.6, "izgara"))); plaka(dik(11.6, 61.4, 15.2, 62.2), 3.2, 3.95, "Beyaz")
        # yola bakan doğu ucu: tabela, kutu saçaklı yan kapı
        pd = ((.9, 5.8, "p"), (6.8, 11.7, "p"), (12.3, 15.6, "c"), (16.2, 21.1, "p"), (22.1, 27.0, "p"))
        H = panolu((60.8, 0), (60.8, 27.9), (1, 0), pd, ((.05, 3.25, .05, 2.85, "camduvar"), (.05, 3.25, 4.75, 7.05, "izgara"), (.05, 3.25, 8.4, 10.7, "izgara")))
        plaka(dik(60.9, 11.4, 61.75, 16.2), 3.0, 4.0, "Beyaz"); plaka(dik(60.9, 12.0, 62.6, 15.9), 0, .16, "Beton", kati=True); pencere(61.0, 14.9, .16, 1.0, 2.3, "kapi", 0, cerceve=None, cik=.02)
        yazi("DEPARTMENT OF COMPUTER ENGINEERING", 60.97, 6.2, 3.58, .34, "Siyah", 0, kalin=.03)
        # sekizgen giriş kütlesi
        giris(P4, P3, P2, P1, [(27.2, 36.4), (30.4, 29.0), (36, 28.0)], 3.7, 12.05, (4.75, 8.55)); boru((26.95, 44.85), (44.5, 28.05), (0.1, 44.15), (44.15, -.12))
        yazi("DEPARTMENT OF COMPUTER ENGINEERING", (P2[0] + P3[0]) / 2 + .02, (P2[1] + P3[1]) / 2 + .02, 4.5, .27, "Siyah", 45, kalin=.03)
        klimalar([(30 + 2.1 * (i % 6), 31 + 2.0 * (i // 6)) for i in range(30) if (30 + 2.1 * (i % 6)) + (31 + 2.0 * (i // 6)) < 77 and i % 2 == 0], 11.35)
        kutle([(30.5, 29.4), (35.6, 28.4), (43.2, 28.4), (43.2, 35.4), (35, 43.6), (28.0, 43.6), (28.0, 36.6)], taban=11.36, kat=1, kat_h=.02, cephe=None, parapet=0, cati="DuzCati", esya=False)
        # taraça basamakları, beyaz çiçeklik duvarları, engelli rampası
        H = Hat(P3, P2, (1, 1)); plaka(H.kut(.4, H.L - .4, .2, 3.6), 0, .305, "BejTas", kati=True); plaka(H.kut(.4, H.L - .4, 3.6, 4.0), 0, .16, "BejTas", kati=True)
        saksi(H.kut(H.L * .5 - 2.2, H.L * .5 + 2.2, 4.6, 6.4), .45); saksi([(45.0, 29.2), (47.3, 29.2), (47.3, 34.2), (45.0, 36.4)], .5); saksi([(28.0, 45.6), (34.6, 45.6), (32.6, 47.6), (28.0, 47.6)], .5)
        # çatı: merdiven evi, avlu tarafında yükselen parçalar
        kutle([(8, 6), (14.5, 5.6), (17.2, 8.2), (17.2, 12.3), (14.4, 15.2), (8, 15.2)], taban=10.9, kat=1, kat_h=3.1, cephe=None, parapet=.45, esya=False); pencere(17.2, 10.2, 11.6, 1.2, 1.2, "dortlu", 0)
        kutle(dik(2.6, 37.0, 6.4, 38.1), taban=10.9, kat=1, kat_h=1.4, cephe=None, parapet=.1, cati="Beyaz", esya=False); kutle(dik(10.6, 30.4, 12.4, 38), taban=10.9, kat=1, kat_h=1.1, cephe=None, parapet=.1, cati="Beyaz", esya=False)
        plaka(dik(30.5, 12.6, 37.0, 13.2), 11.0, 12.2, "Beyaz")
        klima(26.8 + .02, 50.2, 7.7, 0); klima(52, 27.95, 7.7, 90)
        # ön bahçe (CMPE_01 ve CMPE_02 fotoğrafları): latalı kavisli taş oturaklar, yuvarlak taş çiçeklikler
        tas_oturak(57.8, 44.4, 6.4, 58, 122, ara=.24); tas_oturak(58.4, 45.2, 3.2, 200, 300, ara=.24); [tas_saksi(x, y, .85, .3, 11) for x, y in ((54.6, 46.9), (58.0, 48.0), (61.3, 46.9))]
        # bölüm tabelası: taş kaide üstünde lacivert levha
        # 2022 yürüyüş turu 20:14. Yön levhası kaldırımın bahçe tarafında.
        with yerel(69.397, 37.032, 0):
            kutu((0, 0, .22), (.5, 3.0, .44), "TasKaplama", kati=True); kutu((0, 0, .47), (.58, 3.08, .06), "Beton", uzak=False); kutu((0, 0, 1.1), (.12, 2.7, 1.2), "Lacivert", kati=True); kutu((0, 0, 1.73), (.16, 2.76, .06), "Altin", uzak=False)
            for s, yn in ((1, 0), (-1, 180)): yazi("DAÜ", .063 * s, 0, 1.47, .26, "Altin", yn, kalin=.004); yazi("BİLGİSAYAR MÜHENDİSLİĞİ", .063 * s, 0, 1.12, .135, "Beyaz", yn, kalin=.004); yazi("YAZILIM MÜHENDİSLİĞİ", .063 * s, 0, .88, .135, "Beyaz", yn, kalin=.004); yazi("DEPARTMENT OF COMPUTER ENGINEERING", .063 * s, 0, .67, .07, "GriAcik", yn, kalin=.004)
        # girişin iki yanında duvar lambası
        for s in (.375, H.L - .375): p = H.p(s, .12); silindir(*p, 2.3, 2.62, .1, "SariAcik", n=8, uzak=False); silindir(*p, 2.62, 2.68, .13, "Antrasit", n=8, uzak=False); silindir(*p, 2.25, 2.3, .13, "Antrasit", n=8, uzak=False)
        # avlu: taş göbek, ortada yuvarlak çiçeklik, kapıya giden taş yol
        plaka(cokgen(18.8, 20.6, 3.4, 24), -.05, .05, "TasDoseme"); plaka([(21.6, 22.2), (22.2, 21.0), (24.2, 22.0), (23.4, 23.6)], -.05, .049, "TasDoseme"); tas_saksi(18.8, 20.6, 1.15, .45, 12)
        tas_oturak(18.8, 20.6, 3.4, 150, 215, ara=.24); tas_oturak(18.8, 20.6, 3.4, 250, 315, ara=.24)


def _cmpe_ac():
    import cmpe_kabuk; cmpe_kabuk.ayikla(K)
    with yerel(-69.1, 61.5, 21.4):   # kesimden sonra: ahşap giriş; camların üstüyle saçak arasını kapatan bant
        for a, b, y in (((26.8, 43.4), (32.9, 43.4), (0, 1)), ((43.1, 28), (43.1, 33.3), (1, 0)), ((41.3, 33.3), (32.9, 41.7), (1, 1))): H = Hat(a, b, y); K._prizma(K._S["L0"], *(np.array(K._g(p)) for p in H.uc(0, H.L, .02)), K._z(3.12), K._z(3.74), .1, "Beyaz", np.array(K._yon(H.yon)))
        ruzgarlik(Hat((41.3, 33.3), (32.9, 41.7), (1, 1)), 11.88, .32, on=True)
    with yerel(-69.1, 61.5, 21.4):   # yalnız dışarıda kalan galeri, köşe ve giriş sundurması: tavanları alttan da katı (içerideki odalara taşmaz)
        for z, Q in ((3.19, dik(.9, .9, 37, 4.45)), (3.19, dik(.9, 4.45, 4.45, 37.2)), (3.19, dik(13.05, 4.45, 19.45, 12.4)), (3.19, dik(4.45, 18.55, 12.95, 23.95)), (2.89, dik(-.1, -.1, 7.1, 4.4)), (2.89, dik(-.1, 4.4, 4.4, 7.7)), (2.89, dik(4.4, 4.4, 7.1, 7.1)), (3.61, dik(7.7, -.1, 37, .9)), (3.61, dik(-.1, 7.7, .9, 37.2)),
                     (3.19, [(35.2, 44.3), (32.9, 43.45), (32.9, 41.75), (41.35, 33.35), (43.15, 33.35), (44.0, 35.6)]), (3.19, dik(26.8, 43.45, 35.2, 44.3)), (3.19, dik(43.15, 28.2, 44.0, 35.6))): K._S["C"].yuz([(*K._g(p), K._z(z)) for p in K._ccw(Q)[::-1]], "c", None)
    I.ICLI = False
K.SONRA["CMPE"] = _cmpe_ac


@bina("EENG")
def eeng():
    with yerel(-107.6, -23.7, 201.4):
        govde(.9, avlu_tip="parmaklik")
        blok(0, 44.3, 26.9, 61.4, {3: (.3, .3), 1: (.3, .3)}, zemin_tip="parmaklik")
        blok(44.3, 0, 61.5, 27.3, {0: (.3, .3), 2: (.3, .3)}, zemin_tip="parmaklik")
        # doğudaki altıgen merdiven kulesi, kuzeydeki sağır kule
        kutle([(5, 38.0), (5, 44.3), (-.4, 44.3), (-2.4, 41.2), (-.9, 38.0)], kat=1, kat_h=11.6, cephe=None, parapet=.7, esya=False)
        for a, b in (((-.4, 44.3), (-2.4, 41.2)), ((-2.4, 41.2), (-.9, 38.0))): yarik(Hat(a, b, (-1, 0)), 12.3)
        kule(dik(37.0, -1.3, 44.3, 5), 0, (0, -1), h=11.75, pencereler=False)
        pn = ((.9, 5.5, "p"), (6.4, 11.0, "p"), (11.7, 15.2, "c"), (15.9, 20.5, "p"), (21.4, 26.0, "p"))
        panolu((26.9, 61.4), (0, 61.4), (0, 1), pn, ((.15, 3.35, 1.0, 2.8, "parmaklik"), (.15, 3.35, 4.6, 6.9, "izgara"), (.15, 3.35, 8.3, 10.6, "izgara")))
        pd = ((.8, 5.2, "p"), (6.0, 10.4, "p"), (11.0, 16.3, "c"), (16.9, 21.3, "p"), (22.1, 26.5, "p"))
        panolu((61.5, 0), (61.5, 27.3), (1, 0), pd, ((.1, 5.2, 1.0, 2.8, "parmaklik"), (.1, 5.2, 4.6, 6.9, "izgara"), (.1, 5.2, 8.3, 10.6, "izgara")))
        giris(P4, P3, P2, P1, [(27.2, 36.4), (30.4, 29.0), (36, 28.0)], 3.9, 12.1, (5.0, 8.7)); boru((27.05, 44.85), (44.5, 27.45), (-.12, 44.45), (44.45, -.12)); boru((35.75, 44.6), (44.4, 35.75), z1=9)
        H = Hat(P3, P2, (1, 1)); c = H.p(H.L / 2, .02)
        for i, m in enumerate(("DEPARTMENT", "OF", "ELECTRICAL & ELECTRONIC ENGINEERING")): yazi(m, *c, 5.1 - i * .4, .26, "Siyah", 45, kalin=.03)
        # geniş taraça: iki yanda altışar basamak, ortada begonvil çiçekliği
        L = H.L; T = [H.p(.2, .2), H.p(.2, 2.4), H.p(3.6, 4.6), H.p(L - 3.4, 4.6), H.p(L - .2, 2.2), H.p(L - .2, .2)]; plaka(T, 0, .885, "Beyaz", ust="BejTas", kati=True)
        a = Hat(H.p(.2, 2.4), H.p(3.6, 4.6), H.n); b = Hat(H.p(L - 3.4, 4.6), H.p(L - .2, 2.2), H.n)
        for h in (a, b): p = h.p(h.L / 2, 0); merdiven(*p, h.L, 6, h.yon, yuk=.15, der=.34, renk="BejTas")
        saksi(H.kut(4.1, L - 3.9, 4.65, 6.7), 1.05); plaka([(45.0, 28.2), (46.2, 28.2), (46.2, 34.6), (45.0, 36.0)], 0, .7, "Beyaz", kati=True)
        rampa(27.6, 46.0, 34.2, 46.0, 1.3, 0.05, .9, "Beton"); plaka(dik(27.6, 46.7, 34.4, 46.9), 0, 1.2, "Beyaz", kati=True)
        # çatı: ortadaki yükseltilmiş sekizgen, klimalar, merdiven evi, kiremit şapkalı havalandırma
        kutle([(23.7, 24.6), (25.7, 22.0), (30, 20.0), (34.6, 20.6), (38.0, 24.0), (38.0, 28.0), (31.2, 29.0), (27.4, 32.0), (23.7, 30.3)], taban=10.9, kat=1, kat_h=2.5, cephe=None, parapet=.5, esya=False); kutle(dik(25.2, 26.5, 31.5, 32.0), taban=10.9, kat=1, kat_h=3.9, cephe=None, kenar={1: cephe("ikili", say=1, en=2.6, boy=1.5, den=1.8)}, parapet=.4, esya=False)
        klimalar([(31 + 2.2 * (i % 5), 31.5 + 2.1 * (i // 5)) for i in range(25) if (31 + 2.2 * (i % 5)) + (31.5 + 2.1 * (i // 5)) < 76 and i % 4], 11.4)
        kutle([(5, 14.4), (9, 10), (15, 10.4), (15, 13.4), (12.6, 17.4), (5, 17.4)], taban=10.9, kat=1, kat_h=3.2, cephe=None, parapet=.45, esya=False)
        kutu((40, 16, 11.7), (1.8, 1.4, 1.4), "Kahve"); kirma(dik(39, 15.2, 41, 16.8), 12.4, .5, "KoyuKiremit_Cati", .25); silindir(37.2, 16, 10.9, 11.4, .3, "Gri", n=10, uzak=False)
        # avludaki piramit anıt ve kavisli banklar
        plaka(cokgen(20.5, 22.5, 4.9, 16), 0, .06, "Beton", ust="Parke")
        with yerel(20.5, 22.5, 23.6):   # toplam 225 derece: silindir köşeleri dünya eksenine kilitli, taban onlarla hizalı
            plaka(dik(-1.9, -1.9, 1.9, 1.9), 0, .35, "Beyaz", kati=True)
            for z0, z1, r0, r1, rk in ((.35, 1.95, 2.45, 1.4, "BejTas"), (1.95, 2.75, 1.38, .85, "SariAcik"), (2.75, 4.0, .85, .02, "MaviAcik")): silindir(0, 0, z0, z1, r0, rk, n=4, r2=r1, kati=z0 < 1)
            for a in range(4): q = math.radians(90 * a + 45); K._cubuk(K._g((1.35 * math.cos(q), 1.35 * math.sin(q))), K._g((.005 * math.cos(q), .005 * math.sin(q))), 1.97, .045, "Beyaz", 4.0)   # köşe çıtaları
            plaka(dik(-1.06, -1.06, 1.06, 1.06), 1.88, 2.0, "Beyaz", uzak=False)   # taş ile cam arasındaki beyaz kuşak
            for a in range(4):
                with yerel(don=90 * a + 45): kutu((2.35, 0, .3), (.55, .45, .6), "Beyaz", uzak=False)
        for c0 in (60, 200):
            q = yay(20.5, 22.5, 4.2, c0, c0 + 75, 6)
            for a, b in zip(q, q[1:]): h = Hat(a, b, (a[0] - 20.5, a[1] - 22.5)); plaka(h.kut(0, h.L, -.25, .25), .42, .5, "GriAcik", uzak=False); kutu((*a, .21), (.08, .4, .42), "Antrasit", don=h.don, uzak=False)
        klima(26.9, 48, 7.7, 0); klima(57, 27.35, 7.7, 90)
        for a, b, lam in (((26.9, 61.4), (0, 61.4), (11.35, 15.55)), ((61.5, 0), (61.5, 27.3), (10.7, 16.6))):
            with cep(a, b) as L, yerel(0, -.16): oluk(.3, 11.7); oluk(L - .3, 11.7); [lamba(s, 2.7) for s in lam]
        kanal([(20, 6), (31, 6), (31, 10)], 10.9, .6)


@bina("IENG")
def ieng():
    with yerel(-131.7, 35.2, 111.6):   # u kuzeye, v batıya bakar: giriş kuzeybatıda
        P1, P2, P3, P4 = (26.5, 45.8), (35.1, 45.4), (43.7, 36.9), (43.6, 29.4)
        A = [cephe("dortlu", ara=3.0, en=1.5, boy=1.65, den=1.35, bos=.5), cephe("dortlu", ara=3.0, en=1.5, boy=1.65, den=.95, bos=.5)]
        kutle([(.4, .9), (41.9, .9), (41.9, 29.2), (37.2, 29.6), (35.2, 25.2), (35.2, 12), (12, 12), (12, 28), (24.2, 28), (24.6, 35), (28.5, 38), (26.4, 41.9), (.4, 41.9)], taban=3.2, kat=2, kat_h=3.7, zemin_h=4.1, parapet=UST - 11.0, tavan=True, cephe=None, kenar={5: A, 6: A, 7: A})
        kutle([(28.4, 12), (35.2, 12), (35.2, 25.2), (28.4, 25.2)], kat=2, kat_h=3.5, cephe=None, kenar={3: cephe("dortlu", ara=3.0, en=1.5, boy=1.65, den=1.0)}, parapet=.5, esya=False)   # avluya bakan alçak kol
        gal = cephe("izgara", ara=5.6, en=2.3, boy=2.0, den=.75, denizlik=False); av = cephe("dortlu", ara=3.0, en=1.6, boy=1.6, den=1.0)
        kutle([(19.5, 4.7), (41.9, 4.7), (41.9, 12), (19.5, 12)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={0: gal, 2: av})
        kutle([(4.4, 23.5), (12, 23.5), (12, 28), (24.2, 28), (24.6, 35), (28.5, 38), (26.4, 41.4), (26.4, 41.9), (4.4, 41.9)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={2: av, 8: gal})
        kutle([(4.4, 7.2), (7.2, 7.2), (7.2, 4.7), (13, 4.7), (13, 12), (12, 12), (12, 18), (4.4, 18)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={2: cephe("izgara", say=1, en=2.6, boy=2.1, den=.6), 7: cephe("izgara", say=1, en=2.6, boy=2.1, den=.6), 5: cephe("dortlu", say=1, en=1.6, boy=1.6, den=1.0)})
        pencere(5.8, 7.2, .3, 1.9, 2.3, "camkapi", 270); pencere(7.2, 5.95, .3, 1.5, 2.2, "izgara", 180); pencere(13, 8.4, .15, 1.6, 2.3, "kapi", 0); pencere(27.2, 4.7, .15, 2.4, 2.5, "camkapi", 270); pencere(4.4, 31.2, .15, 2.4, 2.5, "camkapi", 180); pencere(19.5, 8.4, .15, 1.6, 2.3, "kapi", 180); pencere(12, 25.7, .15, 1.8, 2.4, "camkapi", 0)
        plaka([(0, .5), (35, .5), (35, 4.8), (19.6, 4.8), (19.6, 12.1), (12.9, 12.1), (12.9, 4.8), (7.3, 4.8), (7.3, 7.3), (4.5, 7.3), (4.5, 17.9), (12.1, 17.9), (12.1, 23.6), (4.5, 23.6), (4.5, 36), (0, 36)], 0, .15, "BejTas", kati=True)
        kutulu((.4, .9), (35.0, .9), (0, -1), kutu_say=5, kutu_en=3.1, genis=2.9); kutulu((.4, .9), (.4, 36.0), (-1, 0), kutu_say=5, kutu_en=3.2, genis=2.9); kose_blok(.4, .9, b=6.4)
        # doğu ve güney merdiven kuleleri, uç bloklar
        kule(dik(35.0, -3.6, 41.9, 5), 0, (0, -1), h=12.5); kule(dik(-4.4, 36.0, 5.5, 41.9), 3, (-1, 0), h=12.5); silindir(38.2, 1.2, 12.0, 12.9, .75, "Beyaz", n=10, kati=False); silindir(38.2, 1.2, 12.9, 13.2, .75, "Beyaz", n=10, r2=.2, kati=False)
        blok(41.9, 0, 52.2, 29.4, {0: (.3, .3), 2: (.3, .3)}); blok(-2.0, 41.9, 26.5, 53.8, {1: (.3, .3), 3: (.3, .3)})
        kutle([(35.0, 11.4), (41.9, 11.4), (41.9, 29.2), (37.3, 29.2), (35.4, 25.4), (35.0, 25.2)], taban=10.9, kat=1, kat_h=.72, cephe=None, parapet=.5, esya=False); kutle(dik(11, 28.2, 20, 41.9), taban=10.9, kat=1, kat_h=.72, cephe=None, parapet=.5, esya=False)
        panolu((52.2, 0), (52.2, 29.4), (1, 0), ((.8, 5.6, "p"), (6.5, 11.3, "p"), (12.4, 17.0, "c"), (18.1, 22.9, "p"), (23.8, 28.6, "p")), (None, (.2, 4.4, 4.6, 6.9, "izgara"), (.2, 4.4, 8.3, 10.6, "izgara")))
        for a, b, lam, orta in (((52.2, 0), (52.2, 29.4), (11.85, 17.55), 1), ((26.5, 53.8), (-2.0, 53.8), (11.25, 16.45), 0)):   # panoların arasındaki dolu şeritlere denk gelsin
            with cep(a, b) as L, yerel(0, -.16): oluk(.35, 11.7); oluk(L - .35, 11.7); [lamba(s, 2.6) for s in lam]; orta and (menfez(13.6, 2.2, 1.2, .5), klima(15.8, 0, 1.9))
        H = panolu((26.5, 53.8), (-2.0, 53.8), (0, 1), ((.8, 5.3, "p"), (6.1, 10.8, "p"), (11.7, 15.9, "c"), (17.0, 21.9, "p"), (22.8, 27.6, "p")), ((.4, 3.8, 1.0, 2.8, "izgara"), None, None)); plaka(H.kut(0, H.L, .1, .24), 3.42, 3.56, "Bej")
        # beyaz çatılı, alçak sekizgen giriş kütlesi: tek yüksek kat, altı derin açık sundurma
        G = [(26.45, 41.9), (28.5, 38), (24.6, 35), (24.2, 28), (25, 25.2), (35.2, 25.2), (37.2, 29.4)]
        H = giris(P4, P3, P2, P1, G, 4.6, 9.7, (5.95,), boy=2.1, en=1.5, kolon=(.8, .95, 5.2), yan=((3, 2.2), (3, 2.4)), cati="Beyaz", goz=((0, .75), (.25, 1))); L = H.L
        kutle([(24.4, 28.2), (25.2, 25.4), (35, 25.4), (37, 29.4), (39.2, 29.4), (39.2, 32.0), (29.8, 41.4), (26.5, 41.4), (28.6, 38), (24.8, 34.9)], kat=1, kat_h=4.6, cephe=None, cati=None, parapet=0, esya=False, kenar={0: cephe("izgara", say=1, en=1.6, boy=2.0, den=1), 1: cephe("izgara", ara=2.6, en=1.7, boy=2.0, den=1.0)})
        kutle(dik(29.6, 29.8, 31.6, 31.8), taban=9.0, kat=1, kat_h=.7, cephe=None, parapet=.1, cati="GriAcik", esya=False)
        for i, m in enumerate(("DEPARTMENT OF", "INDUSTRIAL ENGINEERING")): yazi(m, *H.p(L / 2, .02), 8.1 - i * .62, .42, "Siyah", 45, kalin=.03)
        plaka([(26.5, 41.3), (29.8, 41.3), (39.1, 32.0), (39.1, 29.4), (43.8, 29.4), (43.9, 37.0), (45.4, 38.6), (36.8, 47.2), (35.2, 45.6), (26.5, 46.0)], 0, .75, "BejTas", kati=True)
        ahsap_kapi(Hat((39.2, 32.0), (29.8, 41.4), (1, 1)), math.hypot(9.4, 9.4), .75, h=2.8)
        c0 = Hat((45.4, 38.6), (36.8, 47.2), (1, 1)); merdiven(*c0.p(c0.L / 2), 5.0, 5, 45, yuk=.15, der=.34, renk="BejTas")
        saksi(c0.kut(.1, 3.4, .02, 1.7), .85); saksi(c0.kut(c0.L - 3.4, c0.L - .1, .02, 1.7), .85); saksi([(44.0, 30.4), (46.4, 30.4), (46.4, 37.3), (45.5, 38.3), (44.0, 36.8)], .7)
        a, b = (28.0, 51.4), (28.0, 46.2); rampa(*a, *b, 1.4, .03, .75, "Beton"); korkuluk([(28.75, 51.4), (28.75, 46.2)], .4, .95, "Beyaz"); korkuluk([(27.25, 51.4), (27.25, 46.2)], .4, .95, "Beyaz"); saksi(dik(29.2, 46.4, 34.4, 48.0), .6)
        boru((26.6, 45.9), (43.75, 29.3), (41.8, -.12), (-.1, 41.8)); boru((43.85, 36.95), z1=9)
        # çatı evi ve klimalar
        kutle([(5.5, 5.5), (10.6, 5.5), (13.4, 8.4), (13.4, 13.4), (5.5, 13.4)], taban=10.9, kat=1, kat_h=3.0, cephe=None, parapet=.45, esya=False); pencere(9.5, 13.4, 11.6, 1.2, 1.2, "dortlu", 90)
        klimalar([(44.0, 6 + 1.9 * i) for i in range(4)] + [(46.0, 7 + 2.2 * i) for i in range(2)] , 11.1, 8); klimalar([(33, 6 + 2 * i) for i in range(2)], 11.0); klima(45.4, -.02, 4.0, 270); klima(31, 1.05, 7.7, 270)


@bina("CIVIL")
def civil():
    with yerel(-45.7, .1, 20.5):
        # üç katlı kanatlar: kuzey ve batıda kutulu açık galeri, doğuda dişli blok
        iz = lambda n=None, ara=4.6: cephe("izgara", ara=ara, en=2.3, boy=2.15, den=.75, say=n, bos=.6)
        kutle([(.9, -41.4), (12.8, -41.4), (12.8, -18), (17.3, -17), (17.3, -12.6), (30, -12.6), (30, -19.2), (34.3, -19.8), (37, -23), (37, -27.2), (44.6, -27.2), (44.6, -.9), (.9, -.9)], taban=3.2, kat=2, kat_h=3.7, zemin_h=4.1, parapet=UST - 11.0, tavan=True, cephe=None, kenar={1: iz(), 4: iz(), 5: iz(1), 6: iz(1), 7: iz(1), 8: [None, iz(1)], 0: [None, iz(2)]})
        gal = cephe("izgara", ara=5.8, en=2.3, boy=2.0, den=.75, denizlik=False); av = cephe("uclu", ara=4.8, en=3.0, boy=1.7, den=.9)
        kutle([(19.5, -12.6), (30, -12.6), (30, -19.2), (34.3, -19.8), (37, -23), (37, -27.2), (44.6, -27.2), (44.6, -4.8), (19.5, -4.8)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={0: av, 1: cephe("uclu", say=1, en=3.0, boy=1.7, den=.9), 7: gal})
        kutle([(4.8, -41.4), (12.8, -41.4), (12.8, -24), (4.8, -24)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={1: av, 3: gal})
        kutle([(4.8, -18), (12.8, -18), (13.4, -17.5), (13.4, -4.8), (7.4, -4.8), (7.4, -7.4), (4.8, -7.4)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={3: cephe("izgara", say=1, en=2.3, boy=2.0, den=.75), 6: cephe("izgara", say=1, en=2.3, boy=2.0, den=.75)})
        pencere(6.1, -7.4, .15, 1.9, 2.4, "camkapi", 90); pencere(7.4, -6.1, .15, 1.5, 2.2, "izgara", 180); pencere(13.4, -9.5, .15, 1.6, 2.3, "kapi", 0); pencere(27.5, -4.8, .15, 2.4, 2.5, "camkapi", 90); pencere(4.8, -30.5, .15, 2.4, 2.5, "camkapi", 180); pencere(19.5, -9.5, .15, 1.6, 2.3, "kapi", 180); pencere(37, -25.1, .15, 1.8, 2.4, "camkapi", 180)
        plaka([(.4, -.5), (.4, -41.4), (4.9, -41.4), (4.9, -23.9), (12.9, -23.9), (12.9, -18.1), (4.9, -18.1), (4.9, -7.5), (7.5, -7.5), (7.5, -4.9), (13.3, -4.9), (13.3, -12.7), (19.6, -12.7), (19.6, -4.9), (36.9, -4.9), (36.9, -.5)], 0, .15, "BejTas", kati=True)
        kutulu((.9, -.9), (36.9, -.9), (0, 1)); kutulu((.9, -.9), (.9, -41.34), (-1, 0), kutu_say=6, kutu_en=3.2); kose_blok(.9, -.9, sy=-1)
        kule(dik(36.9, -5, 44.6, .9), 2, (0, 1), h=12.3)
        blok(44.6, -27.4, 61.4, 0, {0: (.3, .3), 2: (.3, .3)}, sayi=10, en=.98, tip="dar", zemin_tip="dar", boy=1.8, zboy=1.9)
        pn = ((.8, 5.6, "p"), (6.6, 11.3, "p"), (12.0, 15.4, "c"), (16.1, 20.8, "p"), (21.8, 26.6, "p"))
        H = panolu((61.4, -27.4), (61.4, 0), (1, 0), pn, ((-.1, 3.5, .95, 2.75, "izgara"), (.3, 3.1, 4.7, 6.9, "izgara", (0, .75), (.25, 1)), (.3, 3.1, 8.4, 10.6, "izgara", (0, .75), (.25, 1))))
        for i, m in enumerate(("DEPARTMENT OF", "CIVIL ENGINEERING")): yazi(m, *H.p(1.35, .02), 5.35 - i * .56, .4, "Siyah", 0, kalin=.03, ortala=False)
        kutle(dik(2.6, -46.3, 14.0, -41.4), kat=2, kat_h=3.6, cephe=None, kenar={3: cephe("dortlu", say=1, en=1.5, boy=1.5, den=1.1), 0: None}, parapet=.4, esya=False)
        # iki katlı güney bağlantısı: avluya bakan altı revaklı
        govde_duvar([(12.8, -41.4), (28.6, -41.4), (28.6, -35.9), (23.2, -35.5), (18.8, -29.2), (12.8, -29.0)], 3.2, 7.7, {2: izgara(2.7, 4.5, 6, 3), 3: izgara(3.85, 4.4, 4, 4), 4: izgara(3.0, 4.5, 6, 3)}, par=.45)
        kutle([(12.8, -41.4), (28.6, -41.4), (28.6, -38.6), (21.6, -38.6), (16.6, -32.2), (12.8, -32.2)], kat=1, kat_h=3.2, cephe=None, cati=None, parapet=0, esya=False, kenar={2: cephe("izgara", say=1, en=2.3, boy=2.0, den=.7), 3: cephe("uclu", say=1, en=3.0, boy=1.7, den=.9)}); pencere(27.5, -38.6, .15, 1.8, 2.4, "camkapi", 90)
        plaka([(12.9, -32.3), (16.6, -32.3), (21.6, -38.7), (28.7, -38.7), (28.7, -35.9), (23.2, -35.5), (18.8, -29.2), (12.9, -29.0)], 0, .15, "BejTas", kati=True); kolonlar([(23.4, -36.1), (28.1, -36.4), (18.6, -29.9), (13.4, -29.6)], 0, 3.25, .55)
        # çokgen giriş kütlesi: üst katı kolonlar üstünde, altından avluya geçilir
        O = [(28.6, -43.4), (33.2, -44.9), (38.4, -48.3), (48.8, -42.2), (49.7, -35.8), (44.8, -31.9), (44.8, -27.2), (31, -27.2), (28.6, -30.8)]
        govde_duvar(O, 3.3, 7.9, {0: izgara(2.4, 4.6, 4, 3), 1: izgara(2.8, 4.6, 4, 3), 2: [], 3: izgara(1.95, 4.6, 4, 3, .58) + izgara(4.75, 4.6, 4, 3, .58), 4: izgara(3.6, 4.6, 4, 3, .58), 5: izgara(2.45, 4.6, 5, 3, .6), 6: izgara(10.8, 4.5, 6, 3), 7: izgara(2.16, 4.4, 4, 4), 8: izgara(2.5, 4.4, 4, 4)}, par=.5)
        with yerel(39.9, -39.3, 40): kutle(dik(-5.6, -3.7, 5.6, 3.7), taban=7.3, kat=1, kat_h=1.35, cephe=None, parapet=.35, esya=False)
        kutle([(28.6, -43.2), (33.0, -44.6), (37.4, -48.0), (39.6, -47.2), (39.6, -43.4), (35.4, -38.0), (28.6, -38.0)], kat=1, kat_h=3.3, cephe=None, cati=None, parapet=0, esya=False, kenar={0: cephe("izgara", say=1, en=2.2, boy=1.8, den=.8), 1: cephe("izgara", say=1, en=2.2, boy=1.8, den=.8), 5: cephe("izgara", say=2, ara=3.2, en=2.0, boy=2.0, den=.7)})
        kutle([(37.0, -27.2), (37.0, -32.6), (41.6, -32.6), (44.6, -30.0), (44.6, -27.2)], kat=1, kat_h=3.3, cephe=None, cati=None, parapet=0, esya=False)
        plaka([(28.7, -37.9), (35.5, -37.9), (39.7, -43.3), (39.7, -47.5), (41.0, -46.9), (48.9, -42.3), (49.9, -35.7), (45.0, -31.7), (45.0, -30.0), (44.5, -29.9), (41.6, -32.5), (36.9, -32.5), (36.9, -27.0), (31, -27.0), (28.7, -30.8)], 0, .16, "BejTas", kati=True)
        camcephe([(44.64, -29.85), (44.64, -27.5)], .2, 3.0, "koyu", modul=1.2, kat_h=2.8); camcephe([(41.74, -32.53), (44.51, -30.13)], .2, 3.0, "koyu", modul=1.3, kat_h=2.8); ahsap_kapi(Hat((39.6, -43.4), (35.4, -38.0), (1, 1)), 6.84, .16, h=2.7); pencere(40.0, -32.6, .16, 1.9, 2.5, "camkapi", 270)
        kolonlar([(48.9, -36.0), (48.1, -41.8)], 0, 3.35, .8, don=10); kolonlar([(48.65, -38.9), (44.6, -43.9), (46.3, -42.9), (44.3, -32.4), (31.6, -27.8), (29.2, -31.2)], 0, 3.35, .6, don=22)
        saksi([(45.6, -30.6), (48.8, -33.4), (50.0, -31.9), (47.6, -29.6), (45.6, -29.4)], .5, renk="TasKaplama"); saksi([(49.4, -41.6), (50.0, -37.4), (51.5, -37.6), (50.9, -42.0)], .5, renk="TasKaplama")
        # laboratuvar kanadı: iki katlı, sık dişli, beyaz beşik çatılı
        T = dik(15.4, -71.6, 28.8, -41.4); kutle(T, kat=2, kat_h=3.6, cephe=None, cati=None, parapet=0, esya=False, kenar={0: [cephe("kapi", say=1, en=1.7, boy=2.3, den=.05, denizlik=False), cephe("dortlu", say=2, ara=5, en=1.4, boy=1.3, den=1.3)]})
        E = Hat(T[1], T[2], (1, 0)); b = E.L / 12; o = [b * (i + .5) for i in range(12)]
        yuzey(E, 0, E.L, 0, 7.2, [(s - .88, s + .88, 4.75, 6.1, "dortlu") for s in o] + [(s - .5, s + .5, 1.75, 2.2, "dar", (0, 1), (0, .6)) for s in o[:3]] + [(o[3] + .1, o[4] + .1, .05, 2.75, "camkapi")] + [(s - .75, s + .75, 1.1, 2.5, "parmaklik" if i % 3 else "dortlu") for i, s in enumerate(o[5:])], cik=.16, kapak=(1, 1, 0, 0)); disler(E, [b * i for i in range(1, 12)], 0, 7.2, der=.12, taban=.26, uc=.22, o=.16); besik(T, 7.2, 1.15, "Beyaz", sacak=.35, mahya=1)
        for s, z in ((3.7, 3.9), (8.8, 3.9), (13.8, 3.2), (16.3, 3.9), (16.3, 3.1), (21.3, 3.9), (26.3, 3.2)): klima(*E.p(s, .16), z, 0)
        # dört büyük salon: eğimi az beyaz çatılar, iki sıra bant pencere, ince payeler
        for u0, v0, u1, v1, yuk, cam_, kap in ((-33.2, -57.2, -13.2, -47.0, 1.2, (2,), 3), (-33.2, -79.6, -13.2, -59.6, 2.1, (0, 2), 3), (-6.6, -56.6, 13.6, -46.4, 1.2, (), 0), (-6.6, -79.6, 13.6, -59.4, 2.1, (0,), 0)):
            S = dik(u0, v0, u1, v1); kutle(S, kat=1, kat_h=7.4, cephe=None, cati=None, parapet=0, esya=False); besik(S, 7.4, yuk, "Beyaz", sacak=.3, mahya=0)
            for k in cam_:
                H = Hat(S[k], S[(k + 1) % 4], (0, -1) if k == 0 else (0, 1)); b = H.L / 4
                yuzey(H, 0, H.L, 0, 7.36, [(b * i + s, b * i + s + 1.85, z, z + .75, "izgara", (0, 1), (.75, 1)) for i in range(4) for s in (.45, 2.7) for z in (2.55, 6.15)], cik=.16)
                for i in range(5): plaka(H.kut(min(max(b * i - .17, 0), H.L - .34), min(max(b * i - .17, 0), H.L - .34) + .34, .1, .36), 0, 7.36, "Beyaz")
                plaka(H.kut(0, H.L, .1, .22), 3.55, 3.7, "Beyaz", uzak=False)
        for x, v0, v1 in ((-33.2, -57.2, -47.0), (-33.2, -79.6, -59.6)): H = Hat((x, v0), (x, v1), (-1, 0)); plaka(H.kut(0, H.L, 0, .08), 3.55, 3.68, "BeyazKirli", uzak=False)
        # hollerin sağır yüzleri: çatı oluğu, köşe ayakları, saçak silmesi, mahya altında panjur, çelik kapılar (yerleri uydudan ve CIVIL_91a'dan, sayıları tahmin)
        for S, yuk, uc in ((dik(-33.2, -57.2, -13.2, -47.0), 1.2, (-1, )), (dik(-33.2, -79.6, -13.2, -59.6), 2.1, (-1, )), (dik(-6.6, -56.6, 13.6, -46.4), 1.2, ()), (dik(-6.6, -79.6, 13.6, -59.4), 2.1, (1, ))): cati_oluk(S, 7.4, yuk, 0, .3, uc, "BeyazKirli")
        cati_oluk(T, 7.2, 1.15, 1, .35, (), "BeyazKirli")
        for v1, v0, yuk, kapilar in ((-47.0, -57.2, 1.2, ((5.2, 1), )), (-59.6, -79.6, 2.1, ((18, 0), (6.4, 1)))):
            with cep((-33.2, v1), (-33.2, v0)) as L:
                n = round(L / 5); cita(0, L, 7.1, 7.32, .12, yuz="oud"); menfez(L / 2, 7.4 + yuk * .5, 1.5, .7)
                for i in range(n + 1): s = .17 + (L - .34) * i / n; cita(s - .17, s + .17, 3.72 if any(b and abs(s - k) < 2 for k, b in kapilar) else .1, 7.1, .3, "Beyaz", yuz="oyd")
                for s, b in kapilar: sundurma_kapi(s, 3.0, 3.1) if b else servis_kapi(s, 1.3, 2.3)
                for i in range(n):
                    s = .17 + (L - .34) * (i + .5) / n; ham_pencere(s, 0, 6.15, 1.85, .75, "serit", 270, None); cita(s - 1.05, s + 1.05, 6.04, 6.14, .18)
        with cep((13.6, -46.4), (-6.6, -46.4)) as L:   # kuzey hol, avluya bakan yüz
            cita(0, L, 3.55, 3.7, .2, "Beyaz", yuz="oud")
            for i in range(5): s = .17 + (L - .34) * i / 4; cita(s - .17, s + .17, .1, 7.3, .34, "Beyaz", yuz="oy")
            for i in range(4): s = L * (i + .5) / 4; ham_pencere(s, 0, 6.15, 3.2, .75, "serit", 270, None); cita(s - 1.7, s + 1.7, 6.04, 6.14, .18); klima(s, 0, 4.4)
            servis_kapi(7.6, 1.6, 2.3)
        kutle(dik(-13.2, -79.2, -6.6, -48.2), kat=1, kat_h=4.6, cephe=None, parapet=.35, esya=False); kutle(dik(-6.6, -59.4, 13.6, -56.6), kat=1, kat_h=4.4, cephe=None, parapet=.3, esya=False); kutle(dik(13.6, -73, 15.4, -46.3), kat=1, kat_h=6.2, cephe=None, parapet=.3, esya=False)
        with cep((-13.2, -79.2), (-6.6, -79.2)) as L: sundurma_kapi(L / 2, 3.4, 3.1)
        with cep((-6.6, -48.2), (-13.2, -48.2)) as L: sundurma_kapi(L / 2, 2.2, 2.5); klima(5.6, 0, 3.4)
        kanal([(-9.9, -74), (-9.9, -56)], 4.6, .7); [cati_klima(-11.6, v, 4.6) for v in (-68, -65.6)]
        # güneydoğu köşesindeki dış beton merdiven
        plaka(dik(13.6, -79.3, 18.6, -75.6), 0, 3.5, "BeyazKirli", kati=True); plaka(dik(13.6, -79.45, 18.75, -75.45), 3.5, 3.68, "Beton", kati=True); pencere(16.2, -79.3, 0, 1.2, 2.1, "kapi", 270, cerceve="GriAcik"); pencere(13.6, -77.4, 3.7, 1.2, 2.2, "kapi", 0, cerceve=None)
        plaka(dik(13.6, -79.45, 18.75, -79.25), 3.68, 4.7, "Beyaz", kati=True); plaka(dik(18.55, -79.45, 18.75, -77.1), 3.68, 4.7, "Beyaz", kati=True); plaka(dik(13.6, -75.65, 18.75, -75.45), 3.68, 4.7, "Beyaz", kati=True)
        merdiven(18.75, -76.3, 1.5, 23, 0, yuk=.16, der=.27, renk="Beton")
        for v in (-77.1, -75.5):
            with yerel(18.75, v): Q = [(0, 3.1), (6.3, -.05), (6.3, 1.0), (0, 4.7)]; korkuluk_duvar(Q)
        # çatı: kırmızı kiremitli küçük kule, beyaz kutu, klimalar
        kutle([(7.6, -16.8), (16.8, -16.8), (16.8, -9.6), (13.6, -6.2), (7.6, -6.2)], taban=10.9, kat=1, kat_h=2.0, cephe=None, parapet=.45, esya=False)
        with yerel(10.4, -9.8, 42): kutle(dik(-2.4, -2.4, 2.4, 2.4), taban=12.9, kat=1, kat_h=1.5, cephe=None, cati=None, parapet=0, esya=False); kirma(dik(-2.4, -2.4, 2.4, 2.4), 14.4, 1.1, "Kiremit_Cati", .4)
        kutle(dik(37.4, -15.6, 41.6, -10.2), taban=10.9, kat=1, kat_h=2.1, cephe=None, parapet=.2, cati="Beyaz", esya=False); plaka(dik(1.2, -18.4, 7.6, -17.2), 11.0, 12.1, "Beyaz")
        klimalar([(46.8, -11.5), (47.0, -20.5), (52, -6), (55, -15), (52, -21)], 11.1); klimalar([(24, -4.5), (27, -7), (33, -5), (6, -26), (8, -31)], 11.0)
        boru((44.72, -27.55), (30.9, -12.75), (12.95, -18.4), (61.3, .12), (61.3, -27.52))


# ================================================================ LAW: üç amfi, kavisli turuncu giriş, sonradan bir kat yükseltilmiş doğu kolu
TUR = "TuruncuAcik" if "TuruncuAcik" in K.RENK else "Somon"   # gerçek boya (225, 165, 110); ortak palette yoksa en yakını Somon


def yay_yazi(metin, cx, cy, r, aci, z, boy, renk="Siyah"):
    """Kavisli duvara kelime kelime oturan yazı."""
    import bpy, glob, os
    if K._font is None: K._font = bpy.data.fonts.load(glob.glob(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Inter.woff2"))[0])
    def gen(m): cu = bpy.data.curves.new("g", "FONT"); cu.body = m; cu.font = K._font or cu.font; cu.size = boy * 1.37; o = bpy.data.objects.new("g", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); w = o.dimensions.x; bpy.data.objects.remove(o); return w
    W = [(m, gen(m)) for m in metin.split()]; bos = boy * .55; s = -(sum(w for _, w in W) + bos * (len(W) - 1)) / 2
    for m, w in W: a = aci + math.degrees((s + w / 2) / r); yazi(m, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), z, boy, renk, a, kalin=.04); s += w + bos


def cam_piramit(x, y, y2, z0, z1):
    """Kare tabanlı cam ışıklık."""
    k = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; Z = K._z
    for a, b in zip(k, k[1:] + k[:1]):
        f = lambda p, s, z: (*K._g((x + p[0] * y2 * s, y + p[1] * y2 * s)), Z(z))
        for uz in (False, True): cam([f(a, 1, z0), f(b, 1, z0), f(b, .03, z1), f(a, .03, z1)], "izgara", uzak=uz)


@bina("LAW")
def law():
    D, T3, T4 = "Bej", 11.65, 15.1
    kucuk = lambda say, ara=1.95, den=1.35: cephe("dar", ara=ara, say=say, en=1.0, boy=1.2, den=den)
    buyuk = lambda say, ara=3.9: cephe("uclu", ara=ara, say=say, en=2.9, boy=2.35, den=.85)
    with yerel(-17.3, -148.2, 22):
        # güney kolu, orta kütle, dört katlı ana kol
        kutle(dik(27.2, -16.2, 38.1, 3.0), kat=3, kat_h=3.4, zemin_h=4.25, duvar=D, parapet=T3 - 11.05, cephe=None, kenar={1: [cephe("uclu", ara=3.9, say=4, en=2.9, boy=2.35, den=.85, bos=.4), kucuk(8), kucuk(8)], 3: [None, kucuk(4, 3.6), kucuk(4, 3.6)]})
        kutle([(25, 3.0), (38.1, 3.0), (38.1, 9.1), (48.2, 9.1), (48.2, 16), (25, 16)], kat=3, kat_h=3.4, zemin_h=4.25, duvar=D, parapet=T3 - 11.05, cephe=None, kenar={5: [buyuk(2, 5), kucuk(4, 2.8), kucuk(4, 2.8)]}, esya=False)
        A = [(27, 16), (48.2, 16), (48.2, 9.3), (64.3, 9.3), (64.3, 20), (53.5, 20), (53.5, 23), (29, 23), (27, 20.6)]
        kutle(A, kat=3, kat_h=3.4, zemin_h=4.25, duvar=D, parapet=0, cati=None, cephe=None, kenar={2: [buyuk(4), kucuk(8, 1.9), kucuk(8, 1.9)], 6: [cephe("uclu", ara=4.6, say=5, en=2.6, boy=1.6, den=1.4), kucuk(11, 2.1), kucuk(11, 2.1)]}, esya=False)
        buy4 = lambda say, ara: cephe("ikili", ara=ara, say=say, en=1.95, boy=1.55, den=1.0)
        kutle(A, taban=11.05, kat=1, kat_h=3.4, duvar="BeyazKirli", parapet=.55, cephe=None, kenar={0: buy4(5, 4), 1: buy4(1, 4), 2: buy4(5, 3.05), 4: buy4(1, 3), 6: buy4(7, 3.4)}); plaka(genislet(A, .09), 11.0, 11.12, "BeyazKirli", uzak=False); pencere(64.3, 11.6, 12.05, 1.8, 1.55, "ikili", 0)
        plaka(genislet(A, .16), T4 - .22, T4, "Beyaz", ic=[genislet(A, -.32)])
        # kolların sağır uçları: kat silmeleri, ortada ikişer küçük pencere, köşede yağmur inişi (pencereler tahmin)
        for a, b, us, cx in (((27.2, -16.2), (38.1, -16.2), T3, 1), ((64.3, 9.3), (64.3, 20), 11.0, 0)):
            with cep(a, b) as L:
                for z in (4.15, 7.55): cita(0, L, z - .09, z + .09, .1, D, yuz="oud")
                cita(0, .35, .3, us - .1, .12, D, yuz="oy"); cita(L - .35, L, .3, us - .1, .12, D, yuz="oy"); oluk(.6, us - .1)
                for z in (4.25, 7.65):
                    for s in (L / 2 - 1.95, L / 2, L / 2 + 1.95) if cx else (L / 2, ): pencere(s, 0, z + 1.35, 1.0, 1.2, "dar")
                cx and klima(L / 2 + 3.6, 0, 8.4); klima(L / 2 + 3.6, 0, 5.0); lamba(L / 2, 2.6) if not cx else servis_kapi(L / 2, 1.4, 2.3)
        cevre(dik(57, 19.9, 62.7, 30.5), 15.75, 16.0, .14, D); cevre(dik(53.5, 20, 57.2, 28), 13.4, 13.62, .12, D, atla=(1, ))
        with cep((62.7, 19.9), (62.7, 30.5)) as L: derz(L, (3.7, 7.1, 10.5, 13.9), (), renk="BejTas"); oluk(L - .4, 15.6); [pencere(6.2, 0, z, .95, 1.35, "ikili") for z in (5.2, 8.6, 12.0)]
        # zemin katın pencere aralarındaki ince payeler ve subasman
        for a, b, d, n in (((38.1, -16.2), (38.1, -.9), (1, 0), 4), ((48.4, 9.3), (64.3, 9.3), (0, -1), 4)):
            H = Hat(a, b, d); q = H.L / n if d == (0, -1) else 3.9
            for i in range(n + 1): s = min(max(q * i + (.35 if d == (1, 0) else 0), .22), H.L - .22); plaka(H.kut(s - .2, s + .2, 0, .14), 0, 3.95, D, uzak=False)
            plaka(H.kut(0, H.L, 0, .16), 3.95, 4.12, D, uzak=False); plaka(H.kut(0, H.L, 0, .06), 0, .48, "BejTas", uzak=False)
        # batı eki, kuzeydoğu merdiven kulesi ve bağlantısı
        kutle([(16.9, -13.6), (24.3, -13.6), (24.3, -7.9), (27.2, -7.9), (27.2, 0), (19.2, 0), (19.2, -5.6), (16.9, -5.6)], kat=2, kat_h=3.5, duvar=D, parapet=.55, cephe=None, kenar={0: kucuk(3, 2.2), 7: kucuk(3, 2.4), 1: kucuk(2, 2.4)}); pencere(16.9, -11.2, 0, 1.6, 2.3, "kapi", 180)
        kutle(dik(53.5, 20, 57.2, 28), kat=1, kat_h=13.6, duvar=D, parapet=.5, cephe=None, esya=False); kutle(dik(57, 19.9, 62.7, 30.5), kat=1, kat_h=16.0, duvar=D, parapet=.55, cephe=None, esya=False)
        for u in (58.9, 61.1):
            for z, h, tp in ((3.9, 2.3, "ikili"), (8.6, 1.35, "ikili"), (12.0, 1.35, "ikili")): pencere(u, 30.5, z, .95, h, tp, 90)
        for z in (6.2, 7.0, 7.8, 10.4, 11.2): pencere(55.4, 28, z, .5, .5, "koyu", 90, cerceve=D)
        pencere(55.4, 28, 0, 1.2, 2.2, "kapi", 90); pencere(62.7, 25, 0, 1.5, 2.3, "kapi", 0); plaka(dik(62.7, 23.9, 63.9, 26.1), 2.6, 2.75, "Beyaz"); plaka(dik(62.7, 23.8, 64.1, 26.2), 0, .15, "Beton", kati=True)
        # turuncu silindir kule
        for z in (4.15, 7.55, 10.95, 14.4): silindir(26.6, 23.1, z, z + .16, 2.83, "Bej", n=18, uzak=False)
        silindir(26.6, 23.1, 0, 15.9, 2.75, TUR, n=18, kati=True); silindir(26.6, 23.1, 15.9, 16.05, 2.9, "Beyaz", n=18, ust=True)
        for z in (5.2, 8.6, 12.0): pencere(26.6 - 2.72 * math.cos(math.radians(30)), 23.1 + 2.72 * math.sin(math.radians(30)), z, .8, 1.5, "dar", 150)
        # kavisli giriş: dilim planlar
        c, dl = (38.3, 9.1), lambda r, n=16: [(38.0, 9.2)] + yay(38.3, 9.1, r, -91.5, 1.5, n)
        kutle(dl(5.6, 8), kat=1, kat_h=4.0, taban=0, duvar=D, cephe=None, cati=None, parapet=0, esya=False); q = yay(*c, 5.64, -88, -2, 8); camcephe(q, .95, 3.75, "camduvar", modul=2.0, kat_h=2.8)
        g = yay(*c, 5.75, -53, -37, 1); camcephe(g, .95, 3.55, "camkapi", modul=1.7, kat_h=2.7)
        kutle(dl(8.5), taban=3.95, kat=1, kat_h=3.45, duvar=D, cephe=None, cati=None, parapet=0, tavan=True, esya=False); camcephe(yay(*c, 8.53, -91.5, 1.5, 16)[1:-1], 4.6, 7.0, "izgara", modul=1.4, kat_h=2.4)
        for i in range(1, 16, 2): a = -91.5 + 93 / 16 * i; kutu((c[0] + 8.5 * math.cos(math.radians(a)), c[1] + 8.5 * math.sin(math.radians(a)), 5.8), (.2, .24, 2.44), D, don=a, uzak=False)
        kutle(dl(9.5), taban=7.35, kat=1, kat_h=3.65, duvar=D, cephe=None, parapet=0, tavan=True, esya=False); camcephe(yay(*c, 9.54, -91.5, 1.5, 16), 8.75, 10.3, "dortlu", modul=1.0, kat_h=1.6)
        plaka(dl(9.8), 7.3, 8.75, TUR); plaka(dl(9.8), 10.3, T3 + .07, TUR, ic=[genislet(dl(9.8), -.35)])
        for a in (-80, -58, -33, -11): silindir(c[0] + 9.0 * math.cos(math.radians(a)), c[1] + 9.0 * math.sin(math.radians(a)), .85, 7.32, .43, TUR, n=12, kati=True)
        for a in (-80, -58, -33, -11):   # kolon başlık ve pabuçları, saçak altı armatürleri
            x, y = c[0] + 9.0 * math.cos(math.radians(a)), c[1] + 9.0 * math.sin(math.radians(a)); silindir(x, y, .88, 1.12, .52, TUR, n=12, uzak=False); silindir(x, y, 7.08, 7.31, .52, TUR, n=12, uzak=False)
        for a in (-69, -45, -22): isik(c[0] + 7.1 * math.cos(math.radians(a)), c[1] + 7.1 * math.sin(math.radians(a)), 3.95, 1.4, a + 90)
        yay_yazi("HUKUK FAKÜLTESİ", *c, 9.8, -45, 8.32, .38); yay_yazi("AHMET NECDET SEZER BİNASI", *c, 9.8, -45, 7.75, .34)
        # geniş çokgen taraça ve yeşilimsi basamaklar
        B = [(37.9, 9.3), (37.9, -4.4), (43.4, -4.4), (51.8, 4.0), (51.8, 9.5), (48.0, 9.5)]
        for i in range(6): plaka(K._ccw([(37.9, 9.3), (37.9, -4.4 - .36 * i), (43.4 + .15 * i, -4.4 - .36 * i), (51.8 + .36 * i, 4.0 - .15 * i), (51.8 + .36 * i, 9.4), (48.0, 9.4)]), 0, .9 - .15 * i, "GriKoyu", ust="BejTas" if i == 0 else "GriKoyu", kati=True)
        plaka([(38.12, -7.9), (39.5, -7.9), (39.5, -6.5), (38.12, -6.5)], 0, .55, D, kati=True)
        # üç amfi: alçak sağır kütleler, koyu membran kırma çatı
        for P, kr in (([(0, 0), (19.2, 0), (22, 0), (22, 15.8), (17.6, 20.3), (0, 20.3)], dik(1.6, 1.6, 17.6, 18.7)), (dik(3.3, 27.7, 21.8, 46.3), dik(4.4, 28.8, 20.7, 45.2)), (dik(29.7, 28.9, 50.2, 47.9), dik(30.8, 30, 49.1, 46.8))):
            kutle(P, kat=1, kat_h=5.5, duvar=D, cephe=None, parapet=.55, esya=False); kirma(kr, 5.55, 2.2, "BetonKoyu", 0); (a0, b0), _, (a1, b1), _ = kr; w = min(a1 - a0, b1 - b0) / 2; R = [(a0 + w, b0 + w), (a1 - w, b0 + w), (a1 - w, b1 - w), (a0 + w, b1 - w)]
            for q, s in zip(kr, R): K._cubuk(K._g(q), K._g(s), K._z(5.6), .11, "GriAcik", K._z(7.77))
        for x, y, yon in ((50.2, 33.2, 0), (50.2, 44.6, 0), (3.3, 41, 180), (0, 4.5, 180), (36.5, 47.9, 90), (12, 46.3, 90)): pencere(x, y, 0, 1.7, 2.4, "kapi", yon, cerceve="BejTas")
        for H, ss in ((Hat((50.2, 28.9), (50.2, 47.9), (1, 0)), (.2, 7.6, 18.8)), (Hat((0, 0), (0, 20.3), (-1, 0)), (.2, 6.8, 13.5, 20.1)), (Hat((3.3, 27.7), (3.3, 46.3), (-1, 0)), (.2, 9.3, 18.4)), (Hat((29.7, 47.9), (50.2, 47.9), (0, 1)), (.2, 10.2, 20.3))):
            for s in ss: plaka(H.kut(s - .2, s + .2, 0, .28), 0, 5.3, D, uzak=False)
        for x, y, yon in ((0, 10.2, 180), (0, 16.8, 180), (8, 0, 270), (13, 0, 270), (43.5, 47.9, 90), (3.3, 32, 180), (8, 46.3, 90), (17, 46.3, 90)): pencere(x, y, 3.3, 2.2, .8, "serit", yon)
        # amfi duvarları: orta fuga, saçak silmesi, panjurlar, kapı üstü saçakları, klima ve inişler (panjur ve klima yerleri tahmin)
        for a, b, kp, mz, ks in (((0, 20.3), (0, 0), 15.8, (5.4, 11.9), 8.2), ((0, 0), (22, 0), None, (3, 18.5), 5.4), ((3.3, 46.3), (3.3, 27.7), 5.3, (7.4, 16.6), 11), ((21.8, 46.3), (3.3, 46.3), 9.8, (2.1, 16.6), 7.4), ((50.2, 47.9), (29.7, 47.9), 13.7, (3, 17.6), 9), ((50.2, 28.9), (50.2, 47.9), (4.3, 15.7), (9.3, 13), 11.4)):
            with cep(a, b) as L:
                cita(0, L, 5.28, 5.5, .32, D, yuz="oud"); derz(L, (2.75, ), renk="BejTas"); [menfez(s, 4.5, 1.2, .6) for s in mz]
                for s in (kp if isinstance(kp, tuple) else (kp, ) if kp else ()): cita(s - 1.4, s + 1.4, 2.75, 2.93, 1.2, "Beyaz"); lamba(s + 1.2, 2.2); cita(s - 1.2, s + 1.2, -.05, .06, 1.1, "Beton")
                klima(ks, 0, 3.4); oluk(.55, 5.3); oluk(L - .55, 5.3)
        for x, y, a in ((27.8, 34.2, 90), (23.4, 37, 90), (14.6, 24, 0)): isik(x, y, 3.17, 1.4, a)
        silindir(34.2, 34.8, 6.4, 7.6, 1.5, "Beyaz", n=10, kati=False); kutu((46.2, 38, 6.5), (1.8, 1.2, 1.1), "BeyazKirli")
        # amfiler arasındaki kirişli ışık avluları ve arka geçit
        plaka([(22, 0.1), (24.9, .1), (24.9, 16.1), (26.9, 16.1), (26.9, 23.1), (53.4, 23.1), (53.4, 28.8), (29.6, 28.8), (29.6, 40.3), (21.9, 40.3), (21.9, 27.6), (8.9, 27.6), (8.9, 20.4), (17.7, 20.4), (22.1, 15.9)], 0, .12, "Beton", kati=True)
        for i in range(6): kutu((25.75, 30.2 + 1.9 * i, 3.75), (7.9, .28, .5), D)
        for u in (23.4, 27.8): kutu((u, 34.6, 3.35), (.28, 11.4, .4), D)
        for i in range(6): kutu((10.6 + 2.0 * i, 24.0, 3.75), (.28, 7.4, .5), D)
        kutu((15.4, 24.0, 3.35), (12.8, .28, .4), D); kolonlar([(23.4, 40.0), (27.8, 40.0), (9.2, 24.0), (21.6, 24.0)], .1, 3.2, .4, D)
        plaka(dik(8.9, 27.5, 9.15, 27.75), 0, 4, D)
        # çatı: iki cam piramit, klimalar, çanak anten
        for x, y in ((35.4, 6.6), (39.8, 13.0)): kutu((x, y, 11.3), (4.4, 4.4, .6), "BeyazKirli"); cam_piramit(x, y, 2.1, 11.6, 13.7)
        klimalar([(41, 6.2), (42.6, 7.4), (30, 9), (31.8, 11), (30, -9), (33, -12)], 11.05); klimalar([(52, 13), (55, 16.5), (60, 12.5), (35, 19.5), (44, 20)], 14.45)
        klima(27.2, -13.2, 7.6, 180); klima(40, 23, 8.2, 90); klima(47, 23, 4.7, 90); klima(64.3, 14, 8.4, 0); boru((38.22, -16.05), (64.42, 9.5), (64.42, 19.8), z1=11.0, renk="Beyaz")
