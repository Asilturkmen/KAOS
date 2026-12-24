"""Prime Living yurdunun içi: lobi, 9 katın koridorları, odalar, merdivenler, asansörler, cam köprüler.
Ölçüler ArtSource/kampus/bolge_yurtlar.py içindeki PRIME ve bina planıyla aynıdır (yerel eksen: x uzun kenar, y kuzey, z = 0 yer).
Bütün katlar aynı yükseklikte olduğu için tek kat üretilir; oyunda oyuncunun bulunduğu kata taşınır (Kaos.BinaIci.Bina)."""
import math, json, os
from bina_kit import kapi, pencere, kanat, camkanat, Matrix, Vector
D = os.path.dirname(os.path.abspath(__file__))
F0, KH, KAT = .62, 3.05, 9; KY = 2.72                      # lobi döşemesi, kat yüksekliği, kat sayısı, tavan
DU, DZ, KZ = "f2f0ea", "dcdcda", "d3d4d4"                   # duvar, oda döşemesi, koridor döşemesi
MOR, CEVIZ, MESE = "5b3a86", "5a3a26", "d9bd92"
W, L = 1.725, 7.9; PEN = dict(en=1.9, z0=.725, z1=2.475)
KATMAN = [(0, KY, DU, "duz")]
PARCA = {}
def parca(kod, **kw):
    def sar(f): PARCA[kod] = (f, kw); return f
    return sar


# ================================================================ odalar: kapı y = 0'da, pencere y = L'de
def oda_kabuk(o, duvar=DU):
    k = [(0, KY, duvar, "duz")]; P = [(-W, 0), (-W, L), (W, L), (W, 2.2), (-.35, 2.2), (-.35, 0)]
    o.cevre(P, k, {1: [dict(pencere(W, **PEN), yanak="f4f3ef")], 5: [kapi(-.35 + 1.0)]}, acik=(4,), der=.15, supurge="c9b48f"); o.dv((-.35, 2.2), (-.35, 0), k, [kapi(.72, .92, 2.05)], der=.05, supurge="c9b48f")
    o.zemin(-W, 0, W, L, DZ); o.tavan(-W, 0, -.35, 2.2, 2.42); o.duzlem((-.35, 2.2, 2.42), (-W + .35, 0, 0), (0, 0, KY - 2.42), DU); o.kademe(-W, 2.2, W, L, KY, .38, .13, guc=7); o.spot2(-1.05, 1.1, 2.42, 34)
    [o.spot2(x, y, KY, 12) for x in (-.75, .75) for y in (3.7, 6.2)]; o.dograma(0, L + .1, PEN["z0"], PEN["en"], PEN["z1"] - PEN["z0"], alt=.3); o.kutu((0, L + .05, PEN["z0"] - .015), (PEN["en"] + .12, .3, .03), "ebe9e4", "bmermer"); o.lamba(0, L - .02, 1.6, 70, (.9, .95, 1), 1.7, "AREA", (0, -1, -.15), 1.85)
    o.banyo(-.25, 0, W, 2.1, dus="sag", kapi_y=.72 if False else 1.48)
    with o.yer(-W + .012, 1.75, 1.15): o.kutu((0, 0, 0), (.02, .09, .09), "f7f7f5")
    o.silindir(-1.05, 1.5, 2.36, 2.42, .05, "f7f7f5", n=10, alt=True)


def cift(o, ortu, daginik, pano="35b3b8"):
    oda_kabuk(o); o.gardirop(-W, 3.05, 1.55, don=90); o.tvmasa(-W, 5.35, 2.75, 90, pano=pano, sandalye=2, tohum=daginik)
    o.yatak(W, 3.0, -90, ortu=ortu); o.yatak(W, 5.35, -90, ortu=ortu); o.komodin(W, 4.17, -90); o.klima2(W, 4.2, 2.35, 180); o.tul(0, L - .1, .02, 2.5, 2.56, 0, fon="b5a793")
    o.cop(-W + .25, 7.1); o.cerceve(W - .005, 3.0, 1.6, .5, .36, 180); o.cerceve(W - .005, 5.35, 1.6, .5, .36, 180); o.kutu((.05, 4.2, .006), (1.1, 1.7, .012), "7c7f88", "hali")
    if daginik: o.kutu((.9, 6.75, .2), (.62, .4, .4), "26424f", kati=True); o.kutu((-.9, 7.35, .22), (.4, .25, .44), "b5352c"); [o.kutu((-W + .25 + .02 * i, 2.45, .05), (.1, .27, .1), c) for i, c in enumerate(("f1efe9", "2b2b2b"))]
    else: o.berjer(.95, 6.95, -150, MOR)
@parca("CIFT_A")
def _(o): cift(o, "8d9096", 0)
@parca("CIFT_B")
def _(o): cift(o, "5f6f86", 1)


@parca("TEK_A")
def _(o):
    oda_kabuk(o); o.gardirop(-W, 3.1, 1.55, don=90); o.tvmasa(-W, 5.2, 2.2, 90, sandalye=0)
    with o.yer(W - .48, 5.95, 0, 180): o.yatak(0, 0, 0, .95, 2.0, "8d9096"); o.kutukati((0, 0, .5), (.95, .1, 1.0))
    o.komodin(W, 6.35, -90); o.kutu((W - .3, 7.25, .74), (.6, 1.25, .035), "f3f2ee"); o.kutu((.55, L - .32, .74), (1.15, .6, .035), "f3f2ee"); [o.kutu((x, y, .36), (.05, .05, .72), "b9bcc0", "metal") for x, y in ((.05, 7.35), (.05, 7.85), (W - .05, 6.7))]; o.kutukati((W - .3, 7.25, .38), (.6, 1.25, .76)); o.doner(.45, 6.95, 80)
    o.kutu((W - .32, 7.1, .78), (.24, .34, .02), "3a3c42"); o.silindir(.9, 7.6, .757, .87, .04, "f1efe9", n=9); o.klima2(W, 4.9, 2.35, 180); o.tul(0, L - .1, .82, 2.5, 2.56, 0, fon="b5a793"); o.cerceve(W - .005, 4.9, 1.6, .6, .42, 180); o.berjer(1.2, 3.0, 160, MOR); o.kutu((-.1, 4.4, .006), (1.1, 1.6, .012), "7c7f88", "hali"); o.cop(-W + .25, 6.7)


@parca("DAIRE")
def _(o):
    """1+1: solda mutfaklı oturma odası, sağda iki yataklı oda, girişte banyo. İki pencere aralığı genişliğinde."""
    w = 3.6; k = KATMAN; pc = lambda s: dict(pencere(s, **PEN), yanak="f4f3ef")
    o.cevre([(-w, 0), (-w, L), (0, L), (0, 0)], k, {1: [pc(w - 1.875)], 2: [kapi(L - 3.0, .94, 2.08), kapi(L - 1.3, .92, 2.05)], 3: [kapi(1.0)]}, der=.06, supurge="c9b48f")
    o.cevre([(.12, 2.2), (.12, L), (w, L), (w, 0), (2.4, 0), (2.4, 2.2)], k, {0: [kapi(.8, .94, 2.08)], 1: [pc(1.755)]}, der=.06, supurge="c9b48f")
    for x in (-1.875, 1.875):
        for a, b in ((-PEN["en"] / 2, 0),): o.dograma(x, L + .1, PEN["z0"], PEN["en"], PEN["z1"] - PEN["z0"], alt=.3)
        o.kutu((x, L + .05, PEN["z0"] - .015), (PEN["en"] + .12, .3, .03), "ebe9e4", "bmermer"); o.lamba(x, L - .02, 1.6, 70, (.9, .95, 1), 1.7, "AREA", (0, -1, -.15), 1.85); o.tul(x, L - .1, .02, 2.5, 2.56, 0, fon="b5a793")
        z0, z1, a = PEN["z0"], PEN["z1"], PEN["en"] / 2   # pencere yanağının kalanı
        for P in ([(x - a, L, z0), (x - a, L + .15, z0), (x - a, L + .15, z1), (x - a, L, z1)], [(x + a, L + .15, z0), (x + a, L, z0), (x + a, L, z1), (x + a, L + .15, z1)], [(x - a, L, z1), (x - a, L + .15, z1), (x + a, L + .15, z1), (x + a, L, z1)]): o.yuz(P, "f4f3ef")
    o.zemin(-w, 0, w, L, DZ); o.kademe(-w, 0, 0, L, KY, .4, .13, guc=6); o.kademe(.12, 2.2, w, L, KY, .38, .13, guc=6); o.tavan(2.4, 0, w, 2.2, 2.45); o.duzlem((w, 2.2, 2.45), (-1.2, 0, 0), (0, 0, .27), DU); [o.spot2(x, y, KY, 13) for x, y in ((-2.7, 1.3), (-1.0, 1.3), (-2.7, 3.9), (-1.0, 3.9), (-2.7, 6.5), (-1.0, 6.5), (1.2, 3.6), (2.6, 3.6), (1.2, 6.3), (2.6, 6.3))]; o.spot2(3.0, 1.1, 2.45, 16)
    o.banyo(.12, 0, 2.3, 2.1, kapi_y=1.3)
    # mutfak: sol duvarda beyaz dolap, siyah tezgâh, buzdolabı
    with o.yer(-w, 1.55, 0, 90):
        o.kutu((0, -.3, .42), (2.1, .58, .84), "f3f2ee", kati=True); o.kutu((0, -.31, .87), (2.14, .62, .05), "1b1b1e", "smermer"); [o.kutu((-.8 + .525 * i, -.6, .44), (.5, .015, .76), "f8f7f4", yuz="xXyzZ") or o.kutu((-.8 + .525 * i, -.615, .76), (.16, .014, .014), "b9bcc0", "metal") for i in range(4)]
        o.kutu((0, -.17, 1.85), (2.1, .33, .7), MESE, "ahsap"); [o.kutu((-.8 + .525 * i, -.34, 1.85), (.5, .015, .66), "f8f7f4", yuz="xXyzZ") for i in range(4)]; o.duzlem((1.05, -.004, .9), (-2.1, 0, 0), (0, 0, .6), "35b3b8", "metro"); o.kutu((-.45, -.33, .897), (.5, .38, .006), "c3c7cb", "metal"); o.boru((-.45, -.12, .9), (-.45, -.12, 1.12), .012, "c3c7cb", "metal", 5); o.boru((-.45, -.12, 1.12), (-.45, -.3, 1.08), .011, "c3c7cb", "metal", 5); o.kutu((.5, -.32, .9), (.56, .48, .012), "1b1b1e"); [o.silindir(.38 + .24 * i, -.22 - .2 * j, .906, .91, .08, "4c4f55", n=12) for i in range(2) for j in range(2)]
        o.kutu((1.4, -.32, .85), (.58, .6, 1.7), "e9eaec", kati=True); o.kutu((1.4, -.625, 1.22), (.56, .012, .01), "9a9da1"); [o.boru((1.17, -.66, a), (1.17, -.66, b), .012, "9a9da1", "metal", 5) for a, b in ((.75, 1.15), (1.28, 1.55))]
    o.yuvarlak(-1.8, 3.25, .45, ust="f3f2ee", ayak="b9bcc0"); [o.sandalye(-1.8 + .72 * math.cos(math.radians(a)), 3.25 + .72 * math.sin(math.radians(a)), a + 180, MOR, "b9bcc0") for a in (95, 185, 275)]; o.fincan(-1.9, 3.3, .74); o.fincan(-1.65, 3.15, .74)
    # L koltuk, sehpa, televizyon, çalışma masası
    o.koltuk(-w + .42, 6.3, 2.3, 0, MOR, "duz", .78); o.koltuk(-w + 1.55, L - .55, 1.4, -90, MOR, "duz", .78, False); o.kutu((-2.2, 6.1, .2), (.55, .95, .4), "f3f2ee", kati=True); o.kutu((-2.2, 6.1, .41), (.6, 1.0, .03), "1b1b1e", "smermer"); [o.kutu((-w + .32, y, .55), (.16, .4, .36), c) for y, c in ((5.5, "e0d6ea"), (7.0, "c9b8dc"))]
    o.tvmasa(0, 5.6, 2.7, -90, sandalye=2, tohum=3); o.kutu((-2.0, 6.0, .006), (1.9, 2.6, .012), "8a8494", "hali"); o.klima2(-w, 4.4, 2.35, 0)
    o.yatak(w, 3.75, -90); o.yatak(w, 5.85, -90); o.komodin(w, 4.8, -90); o.gardirop(3.0, 0, 1.15, don=180, der=.55); o.kutu((1.6, 4.8, .006), (1.1, 1.9, .012), "7c7f88", "hali"); o.klima2(w, 4.8, 2.35, 180); o.cerceve(.13, 5.4, 1.6, .7, .5, 0); o.bitki(-.35, 7.45, 0, 1.3, "f1efe9")


@parca("CAMASIR")
def _(o):
    """Penceresiz ortak çamaşırhane ve ütü odası (7,9 x 7,9 m)."""
    w = 3.95; k = [(0, 1.5, "dfe6e8", "metro"), (1.5, KY, DU, "duz")]; o.cevre([(-w, 0), (-w, L), (w, L), (w, 0)], k, {3: [kapi(w + 2.0)]}); o.zemin(-w, 0, w, L, "b9bdbf"); o.tavan(-w, 0, w, L, KY); [o.panel(x, y, 26, 1.2, .3, z=KY) for x in (-2.2, 0, 2.2) for y in (2, 4.2, 6.4)]
    for i in range(7):
        x = -3.1 + i * .86
        for z in (0, .9):
            o.kutu((x, L - .34, z + .44), (.6, .62, .86), "eef0f1" if z == 0 else "e3e6e8", kati=True); o.kutu((x, L - .655, z + .78), (.58, .012, .12), "3a3c42", yuz="xXyzZ")
            with o.yer(x, L - .655, z + .4, 0, 0): n = 16; P = [(.2 * math.cos(math.tau * j / n), -.02, .2 * math.sin(math.tau * j / n)) for j in range(n + 1)]; o.yol(P, .022, "c3c7cb", "metal", 4); [o.yuz([(0, -.012, 0), P[j], P[j + 1]], "2a333a") for j in range(n)]
    o.masa(.2, 3.2, 2.6, .95, .9, "f3f2ee", "9a9da1", "duz", tip="dort"); [o.kutu((-.6 + .5 * i, 3.2, .98), (.34, .3, .14), c, "hali") for i, c in enumerate(("7fb7c9", "f1efe9", "5b3a86", "e0a83c"))]; [o.sandalye(-w + .4, 2.2 + i * .62, 0, MOR, "b9bcc0") for i in range(4)]; o.panooglan(-w, 5.4, 1.6, 1.3, .9); o.kutu((3.55, 4.6, .45), (.5, 1.2, .9), "f3f2ee", kati=True); [o.silindir(3.55, 4.2 + .28 * i, .9, 1.15, .07, c, n=10) for i, c in enumerate(("2563b8", "f1efe9", "e0a83c"))]; o.saat = None


# ================================================================ koridorlar (bina ekseninde, z = 0 kat döşemesi)
DADO = [(0, .06, "1b1b1e", "smermer"), (.06, 1.02, "b4b6b8", "bmermer"), (1.02, 1.09, "1b1b1e", "smermer"), (1.09, KY, DU, "duz")]
MASAP = "d9bd92"
def serit_yer(o, P):
    """Döşeme kenarında siyah mermer bordür: duvar dibinden 15 cm (açık hat; oda sağda)."""
    for a, b in zip(P, P[1:]): Lk = math.dist(a, b); d = ((b[0] - a[0]) / Lk, (b[1] - a[1]) / Lk); n = (d[1], -d[0]); o.duzlem((a[0] + n[0] * .16, a[1] + n[1] * .16, .004), (d[0] * Lk, d[1] * Lk, 0), (-n[0] * .13, -n[1] * .13, 0), "1b1b1e", "smermer", 1.2)
def kor_tavan(o, x0, y0, x1, y1, ara=2.4, guc=200, uzun="x"):
    o.tavan(x0, y0, x1, y1, KY, "e6e7e8", "karo"); a, b, c0, c1 = (x0, x1, y0, y1) if uzun == "x" else (y0, y1, x0, x1); n = max(1, round((b - a) / ara)); m = max(1, round((c1 - c0) / 2.0))
    for i in range(n):
        for j in range(m): t, u = a + (b - a) * (i + .5) / n, c0 + (c1 - c0) * (j + .5) / m; o.spot2(*((t, u) if uzun == "x" else (u, t)), KY, guc / m ** .5, (1, .95, .87), .075)
def duvarlar(o, P, delik, acik=()): o.cevre(P, DADO, delik, acik, der=.16, pervaz=MASAP)
def oda_kapisi(x): return kapi(x)
def levha(o, x, y, don, z=1.62):
    """Kapı yanındaki numara levhası: 'A' ya da 'B' ve son iki hane; kat hanesi ayrı parçadır (KAT_k)."""
    with o.yer(x, y, z, don): o.kutu((.006, 0, 0), (.012, .24, .13), CEVIZ, "ahsap", yuz="XyYzZ")
NUMARA = []                                                  # (x, y, don, "03", blok) : levhaların yeri; KAT_k bunlardan üretilir
def kapi_isle(blok, liste):
    """liste: (kapı x, y, koridora bakan yön). Levha kapının sağında."""
    for x, y, don in liste:
        a = math.radians(don); sx, sy = -math.sin(a), math.cos(a); NUMARA.append((x + sx * .72, y + sy * .72, don, blok))

# blok planı: (oda parçası, köken x, y, dönüş); kapı yeri parçanın x = -1'inde
def oda_plani(blok):
    r = []
    if blok == "B":
        r += [("DAIRE", -53.925, 8.45, 180)] + [(("CIFT_A", "TEK_A", "CIFT_B")[i % 3], -48.3 + 3.75 * i, 8.45, 180) for i in range(7)] + [("DAIRE", -20.175, 8.45, 180)]
        r += [(("CIFT_B", "CIFT_A", "TEK_A")[i % 3], x, 10.55, 0) for i, x in enumerate((-56.15, -52.15, -48.15, -44.15, -40.15, -33.95, -29.95, -25.95, -21.95, -17.95))]
        r += [(("TEK_A", "CIFT_A", "CIFT_B")[i % 3], x, 12.05, 0, "ust") for i, x in enumerate((-8.15, -3.85, .45))] + [(("CIFT_A", "TEK_A", "CIFT_B")[i % 3], -7.55, y, 90) for i, y in enumerate((-5.05, -8.8, -12.55))]
    else:
        r += [("DAIRE", 28.05, 8.45, 180)] + [(("TEK_A", "CIFT_A", "CIFT_B")[i % 3], 33.675 + 3.75 * i, 8.45, 180) for i in range(8)] + [("DAIRE", 65.55, 8.45, 180)]
        r += [(("CIFT_A", "CIFT_B", "TEK_A")[i % 3], x, 10.55, 0) for i, x in enumerate((26, 29.6, 33.2, 36.8, 40.4, 44, 49.65, 53.25, 56.85, 60.45, 64.05, 67.65))]
        r += [(("CIFT_B", "TEK_A", "CIFT_A")[i % 3], x, 12.05, 0, "ust") for i, x in enumerate((8.85, 12.85, 16.85))] + [(("TEK_A", "CIFT_B", "CIFT_A")[i % 3], 15.85, y, -90) for i, y in enumerate((-4.9, -8.65, -12.4))]
    return [q if len(q) == 5 else (*q, "kat") for q in r]
def kapi_yeri(q): p, x, y, don, _ = q; a = math.radians(don); return x - math.cos(a), y - math.sin(a)
def delikler(P, kapilar):
    """Koridor çevresinin kenarlarına düşen kapıları kenar numarasına göre dağıtır. kapilar: (x, y[, en, boy])"""
    r = {}
    for k in kapilar:
        x, y = k[:2]; en = None
        for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])):
            Lk = math.dist(p, q); d = ((q[0] - p[0]) / Lk, (q[1] - p[1]) / Lk); s = (x - p[0]) * d[0] + (y - p[1]) * d[1]; u = abs((x - p[0]) * d[1] - (y - p[1]) * d[0])
            if u < .3 and -.1 < s < Lk + .1 and (en is None or u < en[0]): en = (u, i, s)
        assert en, k; r.setdefault(en[1], []).append(kapi(en[2], *k[2:]))
    return r
def oda_kapilari(blok, kosul): return [kapi_yeri(q) for q in oda_plani(blok) if kosul(q)]

def kanat_koridoru(o, blok):
    x0, x1, n0, n1 = (-58.1, -15.7, -38.05, -36.05) if blok == "B" else (24.0, 69.35, 45.9, 47.8)
    P = [(x0, 8.6), (x0, 10.4), (n0, 10.4), (n0, 18.5), (n1, 18.5), (n1, 10.4), (x1, 10.4), (x1, 8.6)]; dl = delikler(P, oda_kapilari(blok, lambda q: q[3] in (0, 180) and q[4] == "kat")); cx = (n0 + n1) / 2 if blok == "D" else -37.05
    dl[3] = [dict(pencere(cx - n0, 1.6, .02, 2.62), yanak="f4f3ef")]; acik = (0,) if blok == "D" else (6,); duvarlar(o, P, dl, acik)
    o.zemin(x0, 8.6, x1, 10.4, KZ); o.zemin(n0, 10.4, n1, 18.5, KZ); kor_tavan(o, x0, 8.6, x1, 10.4); kor_tavan(o, n0, 10.4, n1, 18.5, 2.7, 150, "y"); serit_yer(o, P if blok == "B" and False else P[1:7] if blok == "B" else P[1:7]); serit_yer(o, [(x1, 8.6), (x0, 8.6)])
    # koridor sonu: yangın çıkışı; niş: pencere önünde oturma
    u, dn = (x0, 0) if blok == "B" else (x1, 180); y = 9.5
    with o.yer(u, y, 0, dn): o.kutu((.03, 0, 1.04), (.06, .98, 2.08), "8e9299", yuz="XyYZ"); o.kutu((.065, 0, 1.0), (.03, .74, .05), "c4201c"); o.cikis(.25, 0, 2.42, 0); o.yangintupu(.14, .72)
    o.dograma(cx, 18.6, .02, 1.6, 2.6, bol=2, alt=.38); o.lamba(cx, 18.45, 1.4, 70, (.9, .95, 1), 2.4, "AREA", (0, -1, -.1), 1.5); o.engel((n0, 18.55), (n1, 18.55), 0, KY)
    with o.yer(cx, 17.2, 0, 0): o.koltuk(-.62, 0, 1.5, 0, MOR, "duz", .76); o.otur.append((o.y[-1].copy(), (-.55, 0, .46), (.6, 1.3, .3), 0)); o.bitki(.68, .9, 0, 1.5, "f1efe9", kap=.42)
    for i in range(3): X = x0 + (x1 - x0) * (i + .7) / 3.4; o.cikis(X, 9.5, 2.46, 0)
    o.panooglan(cx + (2.4 if blok == "B" else -2.6), 8.6, 1.62, .9, .6, 90) if False else None


def bacak_koridoru(o, blok):
    x0, x1, xs = (-7.4, -5.6, 0) if blok == "B" else (13.9, 15.7, 1); y0, y1 = -17.6, .3; P = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]; dl = delikler(P, oda_kapilari(blok, lambda q: q[3] in (90, -90))); duvarlar(o, P, dl, (1,))
    o.zemin(x0, y0, x1, y1, KZ); kor_tavan(o, x0, y0, x1, y1, uzun="y"); serit_yer(o, [(x0, y0), (x0, y1)]); serit_yer(o, [(x1, y1), (x1, y0), (x0, y0)])
    for y, ad in ((-3.2, "DEPO"), (-8.4, "TEKNİK ODA"), (-13.2, "TEMİZLİK")):   # penceresiz yan: kilitli servis kapıları
        with o.yer(x1 if xs == 0 else x0, y, 0, 180 if xs == 0 else 0): o.kutu((.02, 0, 1.06), (.04, 1.04, 2.14), MASAP, "ahsap", yuz="XyYZ"); o.kutu((.035, 0, 1.03), (.04, .9, 2.06), "c9ccd0", yuz="X"); o.kutu((.07, .36, 1.02), (.03, .12, .02), "8e9299", "metal"); o.kutu((.045, 0, 1.62), (.02, .34, .12), CEVIZ, "ahsap", yuz="XyYzZ"); o.yazi(ad, .057, 0, 1.62, .045, "f3efe6", kalin=.002)
    with o.yer((x0 + x1) / 2, y0, 0, 90): o.kutu((.03, 0, 1.04), (.06, .98, 2.08), "8e9299", yuz="XyYZ"); o.kutu((.065, 0, 1.0), (.03, .74, .05), "c4201c"); o.cikis(.25, 0, 2.42, 0); o.yangintupu(.14, .7)
for b_ in "BD": PARCA["KOR_" + b_] = ((lambda b: lambda o: kanat_koridoru(o, b))(b_), {}); PARCA["BACAK_" + b_] = ((lambda b: lambda o: bacak_koridoru(o, b))(b_), {})


ASANSOR = dict(B=(-4.1, -1.9), D=(10.2, 12.4))
MERDIVEN = dict(B=-13.5, D=21.85)                             # merdiven evi ekseni (kapısı y = 15.25'te)
def as_on(o, blok):
    """Asansör önü: paslanmaz kasa, çağırma düğmesi kutusu, kat göstergesi (rakamlar oyunda yazılır)."""
    for x in ASANSOR[blok]:
        with o.yer(x, 8.6, 0, 90):
            [o.kutu((.015, a * .58, 1.1), (.03, .14, 2.24), "c3c7cb", "metal", yuz="XyYZ") for a in (-1, 1)]; o.kutu((.015, 0, 2.19), (.03, 1.3, .14), "c3c7cb", "metal", yuz="XyYzZ"); o.kutu((.02, 0, 2.42), (.04, .34, .15), "141417", yuz="XyYzZ"); o.kutu((.01, -.86, 1.15), (.02, .1, .2), "c3c7cb", "metal", yuz="XyYzZ")
def servis_kapisi(o, x, y, don, ad):
    with o.yer(x, y, 0, don): o.kutu((.02, 0, 1.06), (.04, 1.04, 2.14), MASAP, "ahsap", yuz="XyYZ"); o.kutu((.035, 0, 1.03), (.04, .9, 2.06), "f1efe9", yuz="X"); o.kutu((.07, .36, 1.02), (.03, .12, .02), "8e9299", "metal"); o.kutu((.045, 0, 1.62), (.02, .4, .12), CEVIZ, "ahsap", yuz="XyYzZ"); o.yazi(ad, .057, 0, 1.62, .045, "f3efe6", kalin=.002)


def cekirdek(o, blok):
    """Üst katlarda asansör ve merdiven önü, köprü kapısı, çamaşırhane kapısı."""
    oda = oda_kapilari(blok, lambda q: q[4] == "ust"); asn = [(x, 8.6, 1.02, 2.12) for x in ASANSOR[blok]]; mx = MERDIVEN[blok]
    if blok == "B":
        P = [(-15.7, 8.6), (-15.7, 10.4), (-15.45, 10.4), (-15.45, 15.25), (-11.35, 15.25), (-11.35, 11.9), (3.3, 11.9), (3.3, 8.6), (-5.6, 8.6), (-5.6, .3), (-7.4, .3), (-7.4, 8.6)]
        dl = delikler(P, oda + asn + [(mx, 15.25), (-9.5, 8.6), (3.3, 10.25, 2.5, 2.4)]); duvarlar(o, P, dl, (0, 9)); R = [(-15.7, 8.6, 3.3, 10.4), (-11.35, 10.4, 3.3, 11.9), (-15.45, 10.4, -11.35, 15.25), (-7.4, .3, -5.6, 8.6)]
        serit_yer(o, P[1:9]); serit_yer(o, [(-7.4, 8.6), (-15.7, 8.6)]); hx = -14.7; servis_kapisi(o, 1.4, 8.6, 90, "ELEKTRİK"); px = -.2
    else:
        P = [(6.5, 8.6), (6.5, 11.9), (19.75, 11.9), (19.75, 15.25), (23.9, 15.25), (23.9, 10.4), (24, 10.4), (24, 8.6), (15.7, 8.6), (15.7, .3), (13.9, .3), (13.9, 8.6)]
        dl = delikler(P, oda + asn + [(mx, 15.25), (21.8, 8.6), (6.5, 10.25, 2.5, 2.4)]); duvarlar(o, P, dl, (6, 9)); R = [(6.5, 8.6, 24, 10.4), (6.5, 10.4, 19.75, 11.9), (19.75, 10.4, 23.9, 15.25), (13.9, .3, 15.7, 8.6)]
        serit_yer(o, P[:6]); serit_yer(o, [(24, 8.6), (15.7, 8.6), (15.7, .3)]); serit_yer(o, [(13.9, 8.6), (6.5, 8.6)]); hx = 23.1; servis_kapisi(o, 8.1, 8.6, 90, "ELEKTRİK"); px = 14.4
    for i, r in enumerate(R): o.zemin(*r, KZ); kor_tavan(o, *r, uzun="y" if r[3] - r[1] > r[2] - r[0] else "x")
    as_on(o, blok); o.panooglan(px, 11.9, 1.65, 1.3, .85, -90); sag = blok == "D"
    with o.yer(hx, 12.6, 0, 180 if sag else 0): o.koltuk(-.35, 0, 1.9, 0, MOR, "duz", .78); o.otur.append((o.y[-1].copy(), (-.3, 0, .46), (.6, 1.6, .3), 0)); o.cerceve(-.74, 0, 1.6, 1.0, .7, 0)
    o.bitki(hx + (.35 if sag else -.35), 14.6, 0, 1.6, "f1efe9", kap=.42); o.kutu((hx + (-1.35 if sag else 1.35), 12.6, .2), (.5, .9, .4), "f3f2ee", kati=True); o.cikis(mx, 15.05, 2.44, 90); o.yangintupu(mx + .75, 15.1)
for b_ in "BD": PARCA["CEK_" + b_] = ((lambda b: lambda o: cekirdek(o, b))(b_), {})


@parca("TIPA")
def _(o):
    """Köprü olmayan katlarda köprü boşluğunu kapatan duvar (yüzü +x, köken boşluğun ortası)."""
    o.duvar = None; o.dv((0, 1.29), (0, -1.29), [(0, .06, "1b1b1e", "smermer"), (.06, 1.02, "b4b6b8", "bmermer"), (1.02, 1.09, "1b1b1e", "smermer"), (1.09, 2.5, DU, "duz")], der=0) if False else o.dv((0, -1.29), (0, 1.29), [(0, .06, "1b1b1e", "smermer"), (.06, 1.02, "b4b6b8", "bmermer"), (1.02, 1.09, "1b1b1e", "smermer"), (1.09, 2.5, DU, "duz")], der=0)
    o.cerceve(.0, 0, 1.6, 1.5, .8, 0, "kahve"); o.lamba(1.2, 0, 2.5, 40, (1, .95, .87), .4)


@parca("KOPRU")
def _(o):
    """İki blok arasındaki cam köprü (bina ekseninde)."""
    x0, x1, y0, y1 = 3.3, 6.5, 8.75, 12.85; h = 2.72; o.zemin(x0, y0, x1, y1, KZ); o.tavan(x0, y0, x1, y1, h); [o.spot2(4.9, y, h, 26) for y in (9.8, 11.8)]
    for y, yn in ((y0, 0), (y1, 180)):
        with o.yer(4.9, y, 0, yn): [o.kutu((x, 0, h / 2), (.06, .1, h), "3a3c42") for x in (-1.53, -.53, .53, 1.53)]; [o.kutu((0, 0, z), (3.1, .1, .06), "3a3c42") for z in (.04, 1.35, h - .03)]; o.boru((-1.5, .16, 1.0), (1.5, .16, 1.0), .025, "c3c7cb", "metal", 8); [o.boru((x, .02, 1.0), (x, .16, 1.0), .012, "c3c7cb", "metal", 5) for x in (-1.06, 0, 1.06)]; o.engel((-1.6, 0), (1.6, 0), 0, h, .2)
        o.lamba(4.9, y + (.1 if yn == 0 else -.1), 1.4, 60, (.9, .95, 1), 2.4, "AREA", (0, 1 if yn == 0 else -1, -.1), 3.0)
    for x, yn in ((x0 + .1, 1), (x1 - .1, -1)):   # duvarların köprüye bakan yanı: ortası geçit
        P = ((x, 13.0), (x, 8.6)) if yn > 0 else ((x, 8.6), (x, 13.0)); P = P[::-1] if yn > 0 else P[::-1]; o.dv(*P, [(0, h, "e9e8e4", "duz")], [kapi(2.75 if P[0][1] > 10 else 1.65, 2.5, 2.4)], der=.2, pervaz=None)


# ================================================================ merdiven evi: 4,2 x 6,4 m, kapı y = 0'da, sahanlık camlı kulede
MB, MY0, MY1 = 9, 1.5, 4.2                                     # kol başına basamak, kolun başı ve sonu
def merdiven_kat(o, tip):
    w, d, h = 2.1, 6.4, KH; k = [(0, h, "eceae4", "duz")]; ust = tip == "son"
    o.cevre([(-w, 0), (-w, 4.75), (-w, d), (w, d), (w, 4.75), (w, 0)], k, {1: [dict(pencere(.825, 1.55, 0, h))], 2: [dict(pencere(w, 4.1, 0, h))], 3: [dict(pencere(.825, 1.55, 0, h))], 5: [kapi(w, .96, 2.12)]}, der=.05, pervaz=None)
    for x, y, don, en, n in ((0, d + .06, 0, 4.1, 3), (-w - .06, 5.575, 90, 1.55, 1), (w + .06, 5.575, -90, 1.55, 1)):
        with o.yer(x, y, 0, don): [o.kutu((-en / 2 + en * i / n, 0, h / 2), (.06, .08, h), "3a3c42", gen=3) for i in range(n + 1)]; [o.kutu((0, 0, z), (en, .08, .06), "3a3c42", gen=3) for z in (.03, 1.02)]
    o.lamba(0, d - .05, 1.5, 90, (.9, .95, 1), 2.6, "AREA", (0, -1, -.15), 4.0)
    o.zemin(-w, -.15, w, MY0, "b9bbbd", kati=False); o.kutukati((0, .67, -.09), (2 * w, 1.66, .18)); o.kutu((0, MY0 - .01, -.1), (2 * w, .02, .2), "a5a7aa", yuz="Y"); o.tavan(-w, -.15, w, MY0, h - .2, "eceae4", kati=False) if not ust else o.tavan(-w, 0, w, d, h - .25, "eceae4")
    if not ust:
        r = h / 2 / MB; t = (MY1 - MY0) / MB
        for x0, x1, ters in ((.4, w, False), (-w, -.4, True)):
            for i in range(MB):
                y = MY0 + t * (i + .5) if not ters else MY1 - t * (i + .5); z = r * (i + 1) + (h / 2 if ters else 0); s_ = -1 if not ters else 1
                o.kutu(((x0 + x1) / 2, y, z - .02), (x1 - x0, t + .02, .04), "c9cacb", "bmermer", yuz="xXyYzZ", gen=.9); yy = y + s_ * t / 2; o.duzlem((x0, yy, z - r), (x1 - x0, 0, 0), (0, 0, r - .04), "a5a7aa", gen=.9) if s_ < 0 else o.duzlem((x1, yy, z - r), (x0 - x1, 0, 0), (0, 0, r - .04), "a5a7aa", gen=.9)
            a, b = (MY0, MY1) if not ters else (MY1, MY0); z0, z1 = (0, h / 2) if not ters else (h / 2, h); al = [(x0, a, z0 - .16), (x1, a, z0 - .16), (x1, b, z1 - .16), (x0, b, z1 - .16)]; o.yuz(al if ters else al[::-1], "e4e2dc")
            for X, yn in ((x0, -1), (x1, 1)): q = [(X, a, z0 - .16), (X, b, z1 - .16), (X, b, z1), (X, a, z0 + r)]; o.yuz(q if (yn > 0) == (b > a) else q[::-1], "d6d4ce")
            Lk = math.hypot(b - a, z1 - z0); e = math.atan2(z1 - z0, abs(b - a)); o.kati.append((Matrix.Translation(((x0 + x1) / 2, (a + b) / 2, (z0 + z1) / 2 + .02)) @ Matrix.Rotation(e if b > a else -e, 4, "X"), (0, 0, -.08), (x1 - x0, Lk + .1, .16)))
            X = .43 if not ters else -.43   # orta boşluk korkuluğu
            o.boru((X, a, z0 + 1.0), (X, b, z1 + 1.0), .028, "c3c7cb", "metal", 8); [o.boru((X, a + (b - a) * j / 9, z0 + (z1 - z0) * j / 9 + .05), (X, a + (b - a) * j / 9, z0 + (z1 - z0) * j / 9 + 1.0), .011, "c3c7cb", "metal", 5) for j in range(10)]
            o.kati.append((Matrix.Translation((X, (a + b) / 2, (z0 + z1) / 2 + .55)) @ Matrix.Rotation(e if b > a else -e, 4, "X"), (0, 0, 0), (.05, Lk, .95)))
        o.zemin(-w, MY1, w, d, "b9bbbd", z=h / 2, kati=False); o.kutukati((0, (MY1 + d) / 2, h / 2 - .09), (2 * w, d - MY1, .18)); o.tavan(-w, MY1, w, d, h / 2 - .18, "e4e2dc", kati=False); o.kutu((0, MY1 + .01, h / 2 - .09), (2 * w, .02, .18), "a5a7aa", yuz="y")
        o.boru((-.43, MY1 + .02, h / 2 + 1.0), (.43, MY1 + .02, h / 2 + 1.0), .028, "c3c7cb", "metal", 8); [o.boru((x, MY1 + .02, h / 2), (x, MY1 + .02, h / 2 + 1.0), .011, "c3c7cb", "metal", 5) for x in (-.29, -.14, 0, .14, .29)]; o.engel((-.43, MY1 + .02), (.43, MY1 + .02), h / 2, h / 2 + 1.05, .06)
    if ust: o.boru((.43, MY0, 1.0), (w, MY0, 1.0), .028, "c3c7cb", "metal", 8); [o.boru((.43 + 1.67 * i / 8, MY0, 0), (.43 + 1.67 * i / 8, MY0, 1.0), .011, "c3c7cb", "metal", 5) for i in range(9)]; o.engel((.43, MY0), (w, MY0), 0, 1.1, .06)
    o.boru((-.43, MY0, 1.0), (.43, MY0, 1.0), .028, "c3c7cb", "metal", 8); [o.boru((x, MY0, 0), (x, MY0, 1.0), .011, "c3c7cb", "metal", 5) for x in (-.29, -.14, 0, .14, .29)]; o.engel((-.43, MY0), (.43, MY0), 0, 1.05, .06)
    o.kutu((0, .35, h - .23 if not ust else h - .28), (1.2, .16, .05), (1, .97, .92), "isik", isik=1.5); o.lamba(0, .5, h - .32, 85, (1, .96, .9), .6); o.lamba(0, 5.4, h / 2 - .3 if not ust else h - .4, 60, (1, .96, .9), .6); o.cikis(0, .06, 2.4, 90)
@parca("MERD")
def _(o): merdiven_kat(o, "ara")
@parca("MERD_SON")
def _(o): merdiven_kat(o, "son")


# ================================================================ asansör kabini: ağzı +y'de, köken eşiğin ortası (duvar hattı y = 0)
@parca("KABIN")
def _(o):
    w, d, h = .8, 1.75, 2.35; k = [(0, 1.0, "b9bcc0", "metal"), (1.0, 1.05, CEVIZ, "ahsap"), (1.05, h, "aeb9bf", "duz")]; o.dv((-w, -d), (-w, -.12), k, der=0, pervaz=None); o.dv((w, -d), (-w, -d), [(0, 1.0, "b9bcc0", "metal"), (1.0, 1.05, CEVIZ, "ahsap"), (1.05, 1.1, "b9bcc0", "metal"), (1.1, 2.1, "aebfc6", "duz"), (2.1, h, "b9bcc0", "metal")], der=0, pervaz=None); o.dv((w, -.12), (w, -d), k, der=0, pervaz=None)
    o.dv((-w, -.12), (w, -.12), [(0, h, "b9bcc0", "metal")], [kapi(w, 1.0, 2.1)], der=.12, pervaz=None); o.zemin(-w, -d, w, .16, "4c4f55", "smermer"); o.tavan(-w, -d, w, 0, h, "e9eaec"); [o.spot2(x, y, h, 38, (1, .97, .92), .05) for x in (-.45, .45) for y in (-.5, -1.35)]
    for x in (-w, w): o.boru((x * .93, -d + .15, .92), (x * .93, -.35, .92), .018, "c3c7cb", "metal", 8)
    with o.yer(w, -.52, 1.25, 180): o.kutu((.01, 0, 0), (.02, .26, .74), "c3c7cb", "metal", yuz="XyYzZ"); o.kutu((.022, 0, .29), (.006, .18, .1), "141417", yuz="X")
@parca("AS_KANAT", sabit=.55)
def _(o): o.kutu((.28, 0, 1.095), (.56, .035, 2.19), "c3c7cb", "metal", gen=1)
@parca("DUGME", sabit=.9)
def _(o): o.silindir(0, 0, 0, .012, .026, "eceef0", n=14)     # yüzü +z; oyunda döndürülür


@parca("KANAT", sabit=.62)
def _(o): kanat(o, .93, 2.112)
@parca("KANAT_Y", sabit=.62)
def _(o): kanat(o, .95, 2.112, "9a9da1", "duz", .05, "yangin")
@parca("KANAT_CAM", sabit=.7)
def _(o): camkanat(o, .98, 2.32, "3a3c42", "duz")
@parca("DONER", sabit=.7)
def _(o):
    """Döner kapının dört kanadı (merkez z ekseni)."""
    for a in range(4):
        with o.yer(0, 0, 0, 90 * a): [o.kutu(c, b, "3a3c42", gen=4) for c, b in (((.62, 0, .06), (1.16, .05, .12)), ((.62, 0, 2.28), (1.16, .05, .08)), ((1.18, 0, 1.17), (.05, .05, 2.3)), ((.06, 0, 1.17), (.06, .06, 2.3)))]; o.cam([(.09, 0, .12), (1.155, 0, .12), (1.155, 0, 2.24), (.09, 0, 2.24)]); o.boru((.35, .06, 1.05), (1.0, .06, 1.05), .015, "c3c7cb", "metal", 6)


import prime_lobi; PARCA["LOBI"] = (prime_lobi.lobi, dict(h=prime_lobi.H))


# ---------------------------------------------------------------- kat rakamları: her kat için ayrı parça
def rakamlar(o, kat):
    say = dict(B=0, D=0)
    for x, y, don, blok in NUMARA:
        say[blok] += 1
        with o.yer(x, y, 1.62, don): o.kutu((.006, 0, 0), (.012, .26, .13), CEVIZ, "ahsap", yuz="XyYzZ"); o.yazi(f"{'A' if blok == 'B' else 'B'}{kat}{say[blok]:02d}", .0125, 0, 0, .062, "f6f1e6", kalin=.002)
    for blok, xs in ASANSOR.items():
        with o.yer(sum(xs) / 2, 8.6, 0, 90): o.kutu((.01, 0, 1.75), (.02, .34, .34), CEVIZ, "ahsap", yuz="XyYzZ"); o.yazi(str(kat) if kat else "L", .021, 0, 1.75, .2, "f6f1e6", kalin=.002)
def numaralari_kur():
    for blok in "BD":
        for q in oda_plani(blok): x, y = kapi_yeri(q); don = q[3]; yn = dict(((180, 90), (0, -90), (90, 0), (-90, 180)))[don]; a = math.radians(yn); ky = .15; NUMARA.append((x + math.cos(a) * ky - math.sin(a) * .74, y + math.sin(a) * ky + math.cos(a) * .74, yn, blok)) if q[4] == "kat" else UST.append((x + math.cos(a) * ky - math.sin(a) * .74, y + math.sin(a) * ky + math.cos(a) * .74, yn, blok))
UST = []; numaralari_kur(); TABAN = list(NUMARA)
def kat_parcasi(k):
    def f(o): NUMARA[:] = TABAN + (UST if k else []); rakamlar(o, k); NUMARA[:] = TABAN
    return f
for k_ in range(KAT): PARCA[f"KAT_{k_}"] = (kat_parcasi(k_), dict(sabit=.75))


# ================================================================ yerleşim (Unity okur): bina ekseninde metre ve derece
def bina_yeri(kod):
    """kampus: bolge_yurtlar.eksen ile aynı köken ve açı."""
    d = json.load(open(os.path.join(D, "..", "kampus", "kampus_binalar.json"), encoding="utf8")); d = d if isinstance(d, list) else d.get("binalar", list(d.values())); P = next(b for b in d if kod in (b["kod"], b["osm"]))["dis"]; n = len(P)
    x, y = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; a = max((round(math.dist(p, q), 2), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))) for p, q in zip(P, P[1:]))[1] % 90; return [x, y, a]


YOL = dict(CIFT_A=[(-1, .75), (-.85, 1.48), (.35, 1.35), (-.85, 1.48), (-.75, 2.5), (-.55, 6.6)], CAMASIR=[(-2, .75), (-2.6, 5.6), (2.6, 5.2)],
           DAIRE=[(-1, .75), (-.5, 1.3), (.75, 1.1), (-.5, 1.3), (-.5, 3), (.8, 3), (.85, 7), (.8, 3), (-.5, 3), (-1.0, 5.0)]); YOL["CIFT_B"] = YOL["TEK_A"] = YOL["CIFT_A"]   # yürüme denemesinin izlediği yol (parça ekseninde)


def yerlesim():
    p, kp = [], []; kutu = lambda x0, y0, x1, y1: [x0, y0, x1, y1]
    def ekle(ad, x=0, y=0, z=0, don=0, grup="kat", tur="koridor", alan=None, isim=None): p.append(dict(parca=ad, ad=isim or ad, x=x, y=y, z=z, don=don, grup=grup, tur=tur, alan=alan or [])); return len(p) - 1
    ekle("LOBI", grup="sabit", tur="lobi", alan=[-15.7, .3, 24, 20.4], z=F0)
    for b, ko, ba in (("B", [-58.3, 8.4, -15.7, 18.7], [-7.5, -17.8, -5.5, .3]), ("D", [24, 8.4, 69.5, 18.7], [13.8, -17.8, 15.8, .3])):
        ekle("KOR_" + b, alan=ko); ekle("BACAK_" + b, alan=ba); ekle("CEK_" + b, grup="ust", alan=[-15.7, .3, 3.3, 15.3] if b == "B" else [6.5, .3, 24, 15.3])
        n = 0
        for q in oda_plani(b):
            m, x, y, don, g = q; w = 3.6 if m == "DAIRE" else W; a = math.radians(don); co, si = round(math.cos(a)), round(math.sin(a)); C = [(x + u * co - v * si, y + u * si + v * co) for u, v in ((-w - .1, -.16), (w + .1, L + .2))]; n += 1
            i = ekle(m, x, y, 0, don, "ust" if g == "ust" else "kat", "oda", [min(C[0][0], C[1][0]), min(C[0][1], C[1][1]), max(C[0][0], C[1][0]), max(C[0][1], C[1][1])], f"Oda {b}{n:02d}")
            kp.append(dict(model="KANAT", x=x + (-1.0 - .465) * co - (-.075) * si, y=y + (-1.0 - .465) * si + (-.075) * co, z=0, don=don, en=.93, boy=2.11, grup="ust" if g == "ust" else "kat", oda=i, yazi="Oda kapısı"))
        cx, dx = (-11.5, -2.0) if b == "B" else (19.8, -2.0); i = ekle("CAMASIR", cx, 8.45, 0, 180, "ust", "oda", [cx - 4.05, .4, cx + 4.05, 8.62], "Çamaşırhane " + b); kp.append(dict(model="KANAT", x=cx + 2.465, y=8.525, z=0, don=180, en=.93, boy=2.11, grup="ust", oda=i, yazi="Çamaşırhane"))
        mx = MERDIVEN[b]; alan = [mx - 2.3, 15.3, mx + 2.3, 22.0]
        for k in range(KAT): ekle("MERD" if k < KAT - 1 else "MERD_SON", mx, 15.4, F0 + KH * k, 0, "sabit", "merdiven", alan, f"Merdiven {b}{k}"); kp.append(dict(model="KANAT_Y", x=mx - .475, y=15.33, z=F0 + KH * k, don=0, en=.95, boy=2.11, grup="sabit", oda=-1, kat=k, yazi="Merdiven kapısı"))
    for x, don, b in ((3.3, 180, "B"), (6.5, 0, "D")): ekle("TIPA", x, 10.25, 0, don, "tipa", "koridor", [-15.7, .3, 24, 15.3], "Tıpa " + b)
    for k in (1, 6): ekle("KOPRU", 0, 0, F0 + KH * k, 0, "sabit", "kopru", [3.2, 8.6, 6.6, 13], f"Köprü {k}")
    for k in range(KAT): ekle(f"KAT_{k}", grup="rakam", tur="rakam", alan=[k])
    ass = [dict(x=x, y=8.6, blok=b, kat=0) for b in "BD" for x in ASANSOR[b]]
    # lobi kapıları: iki yan cam kapı, güney kapısı (çift kanat), etüt odası
    kp += prime_lobi.KAPILAR
    return dict(yol={k: [v for q in L for v in q] for k, L in YOL.items()}, ad="Prime Living", kod="PRIMELIVINGDORM", yer=bina_yeri("PRIMELIVINGDORM"), tasinir=True, f0=F0, kh=KH, kat=KAT, kopru=[1, 6], alan=[-58.4, -17.9, 69.6, 22.1], parca=p, kapi=kp, asansor=ass, doner=[dict(x=prime_lobi.DX, y=prime_lobi.DY, z=F0, r=prime_lobi.DR)])
