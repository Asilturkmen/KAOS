"""Prime Living yurdunun içi: lobi ve güney geçidi, 9 katın koridorları, odalar, ortak mutfaklar, çamaşırhaneler, merdivenler, asansörler, cam köprüler.
Kat planı Eslamnoor 2018 tezindeki plandan (blok başına kat başına 29 çift + 1 tek oda, iki 1+1 daire, bir mutfak; tezde 28 çift, kuzeyde fotoğraftaki altıncı pencere yüzünden bir fazla),
oda içleri yurdun resmî oda planından ve fotoğraflarından. Ölçüler prime_olcu.py'de; dış cephe de oradan okur. Yerel eksen: x uzun kenar, y kuzey, z = 0 yer.
Bütün katlar aynı yükseklikte olduğu için tek kat üretilir; oyunda oyuncunun bulunduğu kata taşınır (Kaos.BinaIci.Bina)."""
import math, json, os
import prime_olcu as PO
import prime_kit as Q
from prime_kit import yk, yumusak, yastik, duvar, kapak, priz, kulp, duz, karoyer, ledpanel, MESE, BEYAZ, KROM, CAM_GOBEGI, KARO
from bina_kit import kapi, pencere, kanat, camkanat, Matrix, Vector
D = os.path.dirname(os.path.abspath(__file__))
F0, KH, KAT = PO.F0, PO.KH, PO.KAT; KY = 2.72              # lobi döşemesi, kat yüksekliği, kat sayısı, tavan
DU, KZ = Q.DUVAR, "d3d4d4"                                  # oda duvarı, koridor döşemesi
KDU = "f2f0ea"                                              # koridor duvarı
CEVIZ, KASA = "5a3a26", Q.KAPI_M
NIS, L = 1.0, 6.9                                           # oda kapısının koridordan içeri çekilmesi, oda derinliği (resmî planda çift 6,28, tek 6,84)
W, WD, WT, WS = 1.785, 1.695, 1.51, 3.47                    # yarım genişlik: çift, dar modüldeki çift, tek, 1+1 daire
PEN = PO.PEN_IC
PARCA = {}; ISIK_ONAR = .05                               # uret.onar: eşyanın arkasında kalan köşenin ışığı komşusundan alınır
def parca(kod, **kw):
    def sar(f): PARCA[kod] = (f, kw); return f
    return sar


def aynala(o):
    """Bitmiş parçayı x = 0'a göre aynalar (yüz yönleri, çarpışma, lamba ve oturma yerleri dahil). Yazı içeren parçada kullanma."""
    S = Matrix.Diagonal((-1, 1, 1, 1)); m = lambda p: (-p[0], p[1], p[2])
    o.v = [m(p) for p in o.v]; o.f = [q[::-1] for q in o.f]; o.n = [[m(p) for p in q][::-1] for q in o.n]; o.uv = [list(u)[::-1] for u in o.uv]; o.cv = [m(p) for p in o.cv]; o.kyuz = [[m(p) for p in q][::-1] for q in o.kyuz]
    o.kati = [(S @ M @ S, m(c), b) for M, c, b in o.kati]; o.otur = [(S @ M @ S, m(c), b, 180 - y) for M, c, b, y in o.otur]
    for q in o.isiklar: q["yer"], q["yon"] = m(q["yer"]), m(q["yon"])


# ================================================================ odalar: kapı duvarı y = 0'da, pencere y = L'de
def kabuk(o, P, delik, acik=(), renk=DU, tavan=KY, sup=()):
    """Oda duvarları, gri karo süpürgelik. delik: {kenar: [...]}. Giriş kapısının kasası koridor duvarıyla yarı yarıya paylaşılır (0,15 m), iki parça üst üste binmez."""
    delik = {i: [{"der": .075, **k} if k["tip"] == "kapi" else k for k in L_] for i, L_ in delik.items()}
    o.cevre(P, [(0, KY, renk, "duz")], delik, acik, der=.15, pervaz=None); P2 = P + P[:1]
    Q.supurge(o, P2, acik=[(i, k["s0"], k["s1"]) for i, L_ in delik.items() for k in L_ if k["z0"] < .05] + [(i, 0, 99) for i in acik] + [(i, a, b) for i, a, b in sup])


def kapi_kasa(o, x, en=.94, boy=2.12):
    """Oda kapısının iç kasası ve koyu mermer eşiği (Y = 0 duvarında)."""
    for a in (-1, 1): yk(o, (x + a * (en / 2 + .045), .012, boy / 2 + .02), (.09, .024, boy + .04), KASA, "ahsap", .006, "xXYZ", dik=True)
    yk(o, (x, .012, boy + .045), (en + .18, .026, .09), KASA, "ahsap", .006, "xXYzZ"); o.kutu((x, -.06, .004), (en, .18, .008), "2b2a2c", "smermer", yuz="yYZ")


def giris_pano(o, x):
    """Kapının yanı: sigorta kutusu, anahtar ve priz dizisi, yerden ısıtma termostatı (tez fotoğrafı)."""
    yk(o, (x, .035, 1.72), (.34, .07, .24), "f2f2f0", r=.012, yuz="xXYzZ"); duz(o, (x + .15, .0715, 1.64), (-.3, 0, 0), (0, 0, .12), "dcdedf", gen=1); priz(o, x + .1, 1.38, "t"); priz(o, x, 1.38, "a"); priz(o, x - .1, 1.38, "a")


def banyo(o, x0, y0, x1, y1, kap, h_ince=True, h=2.42):
    """Koyu antrasit taş görünümlü karo (yaklaşık 30 x 60, açık derz), tek açık şerit. Köşeler iç yüz. kap: (kenar no, s, en) kapı; kenarlar 0: x0, 1: y1, 2: x1, 3: y0 duvarı. Armatürleri çağıran koyar."""
    P = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]; dl = {kap[0]: [kapi(kap[1], kap[2], 2.05)]}; o.cevre(P, [(0, h, Q.TAS, "smermer")], dl, der=.045 if h_ince else .07, kal=.08, pervaz=None); o.tavan(x0, y0, x1, y1, h, "f4f3ef", kati=False)
    for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])):   # açık renk derz ve 1,6 m'deki ince şerit
        Lk = math.dist(p, q); d = ((q[0] - p[0]) / Lk, (q[1] - p[1]) / Lk); n = (d[1], -d[0]); g = [(kap[1] - kap[2] / 2, kap[1] + kap[2] / 2)] if i == kap[0] else []; f = lambda s, u=.002: (p[0] + d[0] * s + n[0] * u, p[1] + d[1] * s + n[1] * u)
        for k in range(1, 8):
            z = .3 * k; sr = [(0, Lk)] if not g or z > 2.05 else [(0, g[0][0]), (g[0][1], Lk)]; t, c = (.012, "cfcac2") if k == 5 else (.0035, "a29c94")
            for a, b in sr: b - a > .02 and o.duzlem((*f(a), z), (d[0] * (b - a), d[1] * (b - a), 0), (0, 0, t), c, gen=.6)
        for k in range(1, int(Lk / .6) + 1): g and g[0][0] < .6 * k < g[0][1] or o.duzlem((*f(.6 * k), 0), (d[0] * .0035, d[1] * .0035, 0), (0, 0, h), "a29c94", gen=.6)
    karoyer(o, x0, y0, x1, y1, "6f6b66", .001, False, (.3, .3))


def klozet(o, x, y, don):
    with o.yer(x, y, 0, don):   # sırtı Y = 0, yüzü +Y
        yk(o, (0, .1, .60), (.38, .18, .38), "f6f6f4", r=.03); o.silindir(0, .1, .79, .8, .03, KROM, "metal", 10); Q.torna(o, 0, .44, [(.12, 0), (.13, .1), (.17, .28), (.2, .38), (.2, .4)], "f6f6f4", n=16); yumusak(o, (0, .43, .425), (.39, .46, .05), "fbfbf9", "duz", .024, .004, 1); yk(o, (0, .24, .22), (.26, .3, .36), "f6f6f4", r=.04, yuz="xXyY"); o.kutukati((0, .33, .35), (.36, .62, .7))
        o.boru((.3, .02, .7), (.3, .05, .7), .02, KROM, "metal", 6); o.yol([(.3, .05, .68), (.33, .06, .45), (.31, .05, .25)], .008, KROM, "metal", 5); o.boru((-.32, .0, .78), (-.32, .07, .78), .012, KROM, "metal", 5); o.boru((-.39, .07, .78), (-.25, .07, .78), .05, "f4f2ec", n=10)


def lavabo(o, x, y, don, en=.72):
    """Seramik etajerli lavabo, altında gri bej 2 kapaklı dolap, üstünde aynalı dolap."""
    with o.yer(x, y, 0, don):
        yk(o, (0, .2, .56), (en - .04, .4, .46), "9d968b", r=.008); o.kutukati((0, .17, .5), (en - .04, .34, 1.0)); [kapak(o, a, a + (en - .06) / 2, .36, .78, .4, "a8a196", k=("yatay", a + (en - .06) / 4, .72, .2)) for a in (-(en - .06) / 2, 0)]
        yk(o, (0, .215, .84), (en, .43, .07), "fafaf8", r=.018); Q.torna(o, 0, .24, [(.0, .80), (.12, .815), (.2, .872), (.215, .878)], "e9ecec", n=16); o.boru((0, .07, .87), (0, .07, 1.0), .016, KROM, "metal", 8); o.boru((0, .07, .99), (0, .2, .97), .012, KROM, "metal", 6)
        yk(o, (0, .07, 1.62), (en, .14, .66), "f3f2ee", r=.006); Q.aynacam(o, en / 2 - .02 - en * .62, en / 2 - .02, 1.31, 1.93, .142); [o.kutu((-en * .31, .142, z), (en * .3, .004, .004), "c9c7c1", yuz="Y") for z in (1.52, 1.72)]; yk(o, (0, .1, 1.985), (en * .8, .05, .04), (1, .97, .9), "isik", .006, isik=1.3); o.lamba(0, .22, 1.96, 14, (1, .95, .88), .3)
        Q.sise(o, en * .36, .12, .875, "4f9ec0", .19); Q.torna(o, -en * .36, .12, [(0, .875), (.035, .877), (.038, .97), (.034, .97)], "e9e4da", n=9); o.boru((-en * .36, .12, .9), (-en * .34, .11, 1.05), .004, "2f9aa0", n=4)


def dus(o, x0, y0, x1, y1, cam, bas):
    """Cam duşakabin: tekne, cam çizgisi (nokta listesi), tepe duşu ve masaj paneli. bas: (x, y, yön derecesi) paneli taşıyan duvar noktası."""
    yk(o, ((x0 + x1) / 2, (y0 + y1) / 2, .045), (x1 - x0, y1 - y0, .09), "f1f1ef", r=.012, kati=True)
    for p, q in zip(cam, cam[1:]): o.cam([(*p, .09), (*q, .09), (*q, 1.95), (*p, 1.95)], .04); [o.boru((*p, z), (*q, z), .014, KROM, "metal", 5) for z in (.1, 1.95)]
    [o.boru((*p, .09), (*p, 1.95), .013, KROM, "metal", 5) for p in cam]
    with o.yer(bas[0], bas[1], 0, bas[2]): yk(o, (0, .03, 1.35), (.16, .05, 1.1), "c9cdd0", "metal", .015); [o.silindir(0, .055, z, z + .001, .001, KROM) or yk(o, (0, .06, z), (.06, .012, .06), "8e9299", "metal", .004) for z in (1.05, 1.25, 1.45)]; o.boru((0, .05, 1.95), (0, .3, 2.0), .012, KROM, "metal", 6); o.silindir(0, .3, 1.965, 1.985, .11, KROM, "metal", 16, alt=True); o.boru((.05, .06, 1.2), (.05, .1, .75), .008, KROM, "metal", 5)


def kapi_leaf(o, x, y, don, en=.84, boy=2.03):
    """Banyoların sürme kapısı: açık durur, duvar boyunca yaslı."""
    with o.yer(x, y, 0, don): yk(o, (en / 2, .022, boy / 2 + .01), (en, .036, boy), "e6ddcb", "ahsap", .005, dik=True); [o.kutu((en * t, .042, 1.02), (.03, .008, .2), KROM, "metal") for t in (.1,)]; yk(o, (en * .2, .02, boy + .04), (en * 2.1, .05, .05), "c9cdd0", "metal", .006)


def dolap_dizisi(o, x0, tohum=0):
    """Resmî planda 3,14 m: 2 beyaz kapak, 2 aynalı kapak, içinde iki kapılı buzdolabı olan bölme. X = x0'dan pencereye doğru."""
    h, d = 2.45, .57; m = [(x0, .58, 0), (x0 + .58, .58, 0), (x0 + 1.16, .58, 1), (x0 + 1.74, .58, 1)]; b = x0 + 2.32
    yk(o, (x0 + 1.16, d / 2, h / 2 + .04), (2.32, d - .02, h - .08), MESE, "ahsap", .004, "xXYZ", dik=True); yk(o, (x0 + 1.57, .27, .04), (3.12, .5, .08), "e4e2dc", r=0, yuz="Y"); o.kutukati((x0 + 1.57, d / 2, h / 2), (3.14, d, h))
    for a, w, ay in m: k = a + (w - .06 if (a - x0) / .58 % 2 < .5 else .06); kapak(o, a, a + w, .09, h - .01, d - .01, BEYAZ, k=None if ay else ("dik", k, 1.1, .3), ayna=bool(ay))
    [yk(o, (x, d / 2, h / 2), (.03, d + .01, h), BEYAZ, r=.004, yuz="xXYZ") for x in (b + .015, b + .805)]; yk(o, (b + .41, d / 2, h - .015), (.79, d, .03), BEYAZ, r=.004); duz(o, (b + .79, .012, .0), (-.76, 0, 0), (0, 0, h), "b9a98f", "ahsap", dik=True); yk(o, (b + .41, .28, 1.74), (.76, .54, .025), MESE, "ahsap", .004); kapak(o, b + .03, b + .79, 2.02, h - .03, d - .01, BEYAZ, k=("yatay", b + .41, 2.08, .22))
    yk(o, (b + .41, .28, 2.0), (.76, .54, .025), MESE, "ahsap", .004); Q.buzdolabi(o, b + .41, .03, 1.60, .60, .5); r = o.r
    [yk(o, (b + .18 + .17 * i, .3, 1.755 + z / 2), (.13, .16, z), c, r=.01) for i, (z, c) in enumerate(((.17, "d9a24a"), (.12, "b5352c"), (.19, "7a9a5a")))]


def masa_unite(o, x0, tohum=0, dolu=True, Lm=2.55):
    """Turkuaz panolu çalışma duvarı: 2,4 m masa, ortada 2 x 3 çekmece, televizyon, üst dolaplar, pencere köşesinde yuvarlak hatlı raflar. X = x0 kapı tarafı."""
    d, x1 = .66, x0 + Lm; m = (x0 + x1) / 2; ux = m - .55, m + .55; r = o.r
    # arka panel: beyaz, ortası turkuaz ve masada aynı renkte devam eder
    duz(o, (x1, .012, .77), (-(x1 - ux[1]), 0, 0), (0, 0, 1.73), "f3f1ec", gen=.6); duz(o, (ux[0], .012, .77), (-(ux[0] - x0), 0, 0), (0, 0, 1.73), "f3f1ec", gen=.6); duz(o, (ux[1], .014, .77), (-1.1, 0, 0), (0, 0, 1.55), CAM_GOBEGI, gen=.4); yk(o, (m, .13, 2.33), (1.1, .26, .025), CAM_GOBEGI, r=.004)
    for a, b, c in ((x0, m - .42, BEYAZ), (m - .42, m + .42, CAM_GOBEGI), (m + .42, x1, BEYAZ)): yk(o, ((a + b) / 2, d / 2, .75), (b - a - .003, d, .04), c, r=.012)
    [yk(o, (x + s * .02, d / 2 - .02, .365), (.036, d - .06, .73), BEYAZ, r=.006) for x, s in ((x0, 1), (x1, -1))]; yk(o, (m, d / 2 - .03, .365), (1.02, d - .1, .71), MESE, "ahsap", .004, "xXY")
    for i in range(3):
        for a in (-1, 1): kapak(o, m + (a - 1) * .25 - .0 + .005, m + (a + 1) * .25 - .005, .06 + .225 * i, .255 + .225 * i, d - .08, BEYAZ)
    o.kutukati((m, d / 2, .38), (Lm, d, .76)); Q.televizyon(o, m, 1.62, .98)
    # üst dolaplar: kapı yanında beyaz kapak + meşe kutu, pencere yanında beyaz açık göz + meşe kapak
    def kutu_raf(a, b, z0, z1, c, ds, dr=.32): [yk(o, (x, dr / 2, (z0 + z1) / 2), (.02, dr, z1 - z0), c, ds, .003, "xXYzZ", dik=True) for x in (a + .01, b - .01)]; [yk(o, ((a + b) / 2, dr / 2, z), (b - a, dr, .02), c, ds, .003) for z in (z0 + .01, z1 - .01)]; duz(o, (b - .02, .014, z0 + .02), (a - b + .04, 0, 0), (0, 0, z1 - z0 - .04), c, ds)
    a, b = x0, ux[0] - .04; kutu_raf(a, b, 1.42, 1.84, MESE, "ahsap"); yk(o, ((a + b) / 2, .18, 2.17), (b - a, .36, .62), BEYAZ, r=.006, yuz="xXyzZ"); kapak(o, a, b, 1.86, 2.48, .345, BEYAZ, k=("yatay", (a + b) / 2, 1.94, .26))
    a, b = ux[1] + .04, x1; kutu_raf(a, b, 1.84, 2.3, BEYAZ, "duz", .28); yk(o, ((a + b) / 2, .15, 1.62), (b - a, .3, .42), MESE, "ahsap", .004, "xXyzZ"); kapak(o, a, b, 1.41, 1.83, .295, MESE, "ahsap", k=("yatay", (a + b) / 2, 1.47, .2))
    for z, c, dr in ((.75, BEYAZ, .42), (1.22, BEYAZ, .26), (1.5, MESE, .26), (1.78, BEYAZ, .26)):   # köşe rafları: ucu yuvarlak
        n = 6; E = .72; P = [(x1, 0), (x1 + E, 0), (x1 + E, dr * .45)] + [(x1 + E - (E * .62) * i / n, dr * .45 + (dr * .55) * (math.sin(math.pi * (i / n - .5)) + 1) / 2) for i in range(1, n + 1)] + [(x1, dr)]
        for i in range(1, len(P) - 1): o.yuz([(*P[0], z + .012), (*P[i], z + .012), (*P[i + 1], z + .012)], c, "duz"); o.yuz([(*P[0], z - .012), (*P[i + 1], z - .012), (*P[i], z - .012)], c, "duz")
        for p, q in zip(P[1:], P[2:]): o.yuz([(*p, z - .012), (*q, z - .012), (*q, z + .012), (*p, z + .012)], c, "duz")
    yk(o, (x1 + .36, .012, 1.3), (.72, .024, 1.08), "f3f1ec", r=.004, yuz="XYZz"); [priz(o, x, .98, t) for x, t in ((x0 + .3, "u"), (x1 - .35, "u"), (x1 - .62, "k"), (m - .7, "a"))]
    if dolu:
        Q.dizustu(o, x0 + .42, .33, .77, 180 + 12); Q.masalamba(o, x1 - .15, .16, .77, -100); Q.kitaplar(o, x0 + .62, .16, 1.44, 5, r, 180); Q.kitaplar(o, x1 + .5, .12, 1.51, 6, r, 180); Q.kitaplar(o, m + .2, .3, .77, 3, r, 200, True); Q.kupa(o, m - .25, .42, .77, r.choice(("f1efe9", "b5352c", "26424f"))); Q.sise(o, x0 + .75, .2, .77)
        yk(o, (x1 - .55, .36, .776), (.21, .29, .012), "f4f1e8", r=.002); yk(o, (x1 - .54, .37, .784), (.15, .21, .006), "e0a83c", r=.002); Q.torna(o, m + .45, .15, [(0, .77), (.035, .772), (.04, .87), (.036, .87)], "26424f", n=10); [o.boru((m + .45 + .01 * i, .15, .8), (m + .43 + .02 * i, .13 + .01 * i, .96), .004, c, n=4) for i, c in enumerate(("e0a83c", "b5352c", "2f5d50", "17171a"))]
        yk(o, (x1 - .4, .14, 1.86), (.2, .14, .02), "f1efe9", r=.003); Q.torna(o, x1 + .22, .13, [(0, .762), (.05, .764), (.06, .84), (.052, .845)], "f1efe9", n=10); [o.yapraklar(Vector((x1 + .22, .13, .83)), Vector((math.cos(k * 1.1) * .5, math.sin(k * 1.1) * .5, .85)).normalized(), .2, .055, "yaprak2") for k in range(6)]


def cift(o, w, ortu=("8b8781", "8b8781"), tohum=0, daginik=False):
    """Standart çift kişilik oda. Kapıdan bakınca: sağda boydan boya mobilya, solda banyo, sonra başları sol duvarda iki yatak."""
    xh, yb = w - 1.63, 2.2; dx = w - 1.17; P = [(xh, 0), (xh, yb), (-w, yb), (-w, L), (w, L), (w, 0)]; BK = 1.15
    kabuk(o, P, {0: [dict(kapi(BK, .9, 2.05), der=.045)], 3: [dict(pencere(w, **PEN), yanak="e9e6e0")], 5: [kapi(w - dx)]}); kapi_kasa(o, dx); karoyer(o, -w, 0, w, L); o.tavan(-w, yb, w, L, KY, "f6f5f2"); o.tavan(xh, 0, w, yb, 2.5, "f6f5f2"); o.duzlem((w, yb, 2.5), (xh - w, 0, 0), (0, 0, KY - 2.5), "f1efea"); o.kati.append((o.y[-1].copy(), (0, L / 2, KY + .07), (2 * w, L, .14)))
    # banyo
    bx0, bx1, by1 = -w, xh - .09, yb - .1; banyo(o, bx0, 0, bx1, by1, (2, by1 - BK, .9)); klozet(o, bx1 - .52, 0, 0); lavabo(o, bx1 - .52, by1, 180, .74); c = .8; dus(o, bx0, .62, bx0 + c, by1, [(bx0 + c, by1), (bx0 + c, 1.0), (bx0 + c - .1, .62)], (bx0, 1.35, -90)); yk(o, (bx0 + c / 2 - .05, .31, 1.21), (c - .1, .62, 2.42), Q.TAS, "smermer", 0, "XY", kati=True); Q.spot(o, bx1 - .55, 1.1, 2.42, 75, (1, .97, .92)); Q.spot(o, bx0 + .4, 1.3, 2.42, 45, (1, .97, .92))
    kapi_leaf(o, bx1 + .045, BK - .46, -90, .66); yk(o, (bx1 + .045, BK - .465, 1.03), (.11, .03, 2.06), "e6ddcb", "ahsap", .004); yk(o, (bx1 + .045, BK + .465, 1.03), (.11, .03, 2.06), "e6ddcb", "ahsap", .004); o.kutu((bx1 - .03, 1.86, 1.35), (.02, .3, .02), KROM, "metal"); yk(o, (bx1 - .045, 1.86, 1.1), (.03, .26, .5), "e9e4da", "hali", .01)
    # mobilya duvarı
    with duvar(o, "sag", 0, w): dolap_dizisi(o, .02, tohum); masa_unite(o, 3.22, tohum, True)
    for y, a in ((3.75, 172), (5.2, 195)): Q.kabuk_sandalye(o, w - .92, y, a - 180 + (tohum * 9) % 20)
    # yataklar ve baş duvarı paneli: beyaz ve meşe düşey bölmeler
    with duvar(o, "sol", 0, w):
        ys = (3.0, 5.28)   # sol duvarda X kapıya doğru artar: X = -y
        for i, (a, b) in enumerate(((yb + .02, 2.34), (2.34, 3.66), (3.66, 4.62), (4.62, 5.94), (5.94, L - .3))): yk(o, (-(a + b) / 2, .016, .54), (b - a - .006, .03, 1.0), (MESE, BEYAZ)[i % 2], ("ahsap", "duz")[i % 2], .005, "xXYZ", dik=True)
        for i, y in enumerate(ys): Q.yatak(o, -y, .032, 1.28, 1.91 if w > 1.75 else 1.82, ortu[i], tohum + i * 3, daginik=daginik and i == 0)
        Q.komodin(o, -4.14); [priz(o, -y, .82, "k", .032) for y in (3.86, 4.42)]; Q.cerceve(o, -3.0, 1.62, .62, .42, tip="manzara"); Q.cerceve(o, -5.28, 1.62, .42, .56, tip="afis")
    Q.pencere_ic(o, 0, L, PEN["en"], PEN["z0"], PEN["z1"], guc=80); Q.perde(o, 0, L - .12, PEN["en"] + .16, KY, korunis=2 * w - .3); o.tavan(-w, L, w, L + .02, KY, kati=False)
    ledpanel(o, -.05, 3.2, KY, 55); ledpanel(o, -.05, 5.4, KY, 55); Q.spot(o, (xh + w - .57) / 2, .9, 2.5, 40, (1, .96, .9)); Q.spot(o, (xh + w - .57) / 2, 1.8, 2.5, 26, (1, .96, .9)); Q.duman(o, -.9, 4.3, KY); giris_pano(o, xh + .27) if xh + .45 < dx - .55 else None
    with duvar(o, "kapi"): [o.boru((xh + .16 + .09 * i, 0, 1.75), (xh + .16 + .09 * i, .05, 1.77), .008, KROM, "metal", 5) for i in range(0)]
    if daginik: Q.canta(o, -.25, 6.35, 30, "26424f"); Q.terlik(o, .35, 3.1, 80); Q.cop(o, .42, 5.95); yk(o, (-1.3, 6.4, .2), (.6, .38, .38), "b5352c", r=.05, kati=True); Q.kulp(o, -1.3, .28, 6.59, .2)
    else: Q.berjer(o, -1.15, 6.32, -35); Q.cop(o, .42, 5.95); Q.terlik(o, .3, 5.0, 95)


@parca("CIFT_A")
def _(o): cift(o, W, ("8b8781", "8b8781"), 0)
@parca("CIFT_B")
def _(o): cift(o, W, ("5f6f86", "8a7f8c"), 1, True)
@parca("CIFT_C")
def _(o): cift(o, WD, ("8b8781", "8b8781"), 2)
@parca("CIFT_D")
def _(o): cift(o, WD, ("7d8a80", "8b8781"), 3, True); aynala(o)


@parca("TEK")
def _(o):
    """Tek kişilik oda, resmî plan: sağda banyo, dolap, komodin, duvara dik yatak, komodin, köşede dolap; karşı duvarda televizyon, pencere köşesinde masa."""
    w, xh, yb = WT, 0.0, 2.34; dx = -w + .82; BK = 1.02; P = [(-w, 0), (-w, L), (w, L), (w, yb), (xh, yb), (xh, 0)]
    kabuk(o, P, {1: [dict(pencere(w, **{**PEN, "en": PO.EN_DAR}), yanak="e9e6e0")], 4: [dict(kapi(yb - BK, .9, 2.05), der=.045)], 5: [kapi(-dx)]}); kapi_kasa(o, dx); karoyer(o, -w, 0, w, L); o.tavan(-w, yb, w, L, KY, "f6f5f2"); o.tavan(-w, 0, xh, yb, 2.5, "f6f5f2"); o.duzlem((xh, yb, 2.5), (-w - xh, 0, 0), (0, 0, KY - 2.5), "f1efea"); o.kati.append((o.y[-1].copy(), (0, L / 2, KY + .07), (2 * w, L, .14)))
    bx0, by1 = xh + .09, yb - .1; banyo(o, bx0, 0, w, by1, (0, BK, .9)); lavabo(o, bx0 + .42, 0, 0, .62); klozet(o, w, 1.02, 90); dus(o, bx0, by1 - .78, w, by1, [(bx0, by1 - .78), (w, by1 - .78)][::-1][:1] + [(bx0 + .62, by1 - .78)], (w, by1 - .36, 90)); yk(o, (w - .28, .3, 1.21), (.56, .6, 2.42), Q.TAS, "smermer", 0, "xY", kati=True); Q.spot(o, .7, .8, 2.42, 75, (1, .97, .92)); Q.spot(o, .8, 1.85, 2.42, 40, (1, .97, .92)); kapi_leaf(o, bx0 - .045 - .05, BK + .46, 90, .7)
    with duvar(o, "sag", 0, w):
        kapak_y = .6; yk(o, (2.68, .3, 1.225), (.62, .58, 2.45), BEYAZ, r=.006, kati=True); kapak(o, 2.38, 2.68, .09, 2.43, .59, BEYAZ, k=("dik", 2.64, 1.1, .3)); kapak(o, 2.68, 2.98, .09, 2.43, .59, BEYAZ, k=("dik", 2.72, 1.1, .3))
        yk(o, (6.2, .3, 1.225), (1.05, .58, 2.45), BEYAZ, r=.006, kati=True); kapak(o, 5.68, 6.2, .09, 2.43, .59, BEYAZ, k=("dik", 6.14, 1.1, .3)); kapak(o, 6.2, 6.72, .09, 2.43, .59, BEYAZ, ayna=True)
        for i, (a, b) in enumerate(((3.0, 3.66), (3.66, 4.98), (4.98, 5.66))): yk(o, ((a + b) / 2, .016, .54), (b - a - .006, .03, 1.0), (MESE, BEYAZ)[i % 2], ("ahsap", "duz")[i % 2], .005, "xXYZ", dik=True)
        Q.komodin(o, 3.32); Q.komodin(o, 5.32, lamba=False); Q.kitaplar(o, 5.32, .22, .5, 3, o.r, 10, True); Q.yatak(o, 4.32, .032, 1.29, 2.0, "8b8781", 5); Q.cerceve(o, 4.32, 1.65, .8, .5, tip="manzara"); [priz(o, x, .82, "k", .032) for x in (3.5, 5.14)]
    with duvar(o, "sol", 0, w):   # X = -y
        Q.televizyon(o, -4.32, 1.42, 1.05); [priz(o, -x, z, t) for x, z, t in ((3.75, .42, "u"), (3.55, .42, "a"), (5.62, 1.06, "u"), (5.62, 1.32, "a"))]; yk(o, (-6.15, .27, .735), (1.25, .54, .04), BEYAZ, r=.014); yk(o, (-5.545, .25, .36), (.036, .5, .71), BEYAZ, r=.006); yk(o, (-6.755, .25, .36), (.036, .5, .71), BEYAZ, r=.006); o.kutukati((-6.15, .27, .38), (1.25, .54, .76))
        yk(o, (-5.85, .17, 2.05), (.62, .34, .62), BEYAZ, r=.006); kapak(o, -6.16, -5.54, 1.75, 2.35, .34, BEYAZ, k=("yatay", -5.85, 1.82, .2)); [yk(o, (x, .15, 1.65), (.02, .3, .4), MESE, "ahsap", .003, dik=True) for x in (-6.75, -6.17)]; [yk(o, (-6.46, .15, z), (.6, .3, .02), MESE, "ahsap", .003) for z in (1.45, 1.85)]; duz(o, (-6.18, .012, 1.46), (-.56, 0, 0), (0, 0, .38), MESE, "ahsap"); yk(o, (-6.46, .13, 2.12), (.6, .26, .025), BEYAZ, r=.004)
        Q.kitaplar(o, -6.3, .14, 1.46, 7, o.r, 180); Q.dizustu(o, -6.15, .3, .755, 180); Q.masalamba(o, -6.62, .15, .755, 60); Q.kupa(o, -5.75, .3, .755, "26424f"); Q.kitaplar(o, -5.72, .14, .755, 2, o.r, 190, True)
    Q.kabuk_sandalye(o, -w + .95, 6.05, 170); Q.canta(o, -w + .2, 2.75, 80, "5a3a2a"); Q.cop(o, -w + .2, 5.3); Q.terlik(o, -.75, 4.9, 80)
    Q.pencere_ic(o, 0, L, PO.EN_DAR, PEN["z0"], PEN["z1"], guc=80); Q.perde(o, 0, L - .12, PO.EN_DAR + .2, KY, korunis=2 * w - .1, fon_en=.44); ledpanel(o, -.3, 3.4, KY, 55); ledpanel(o, -.3, 5.4, KY, 50); Q.spot(o, -.75, .7, 2.5, 34, (1, .96, .9)); Q.spot(o, -.75, 1.7, 2.5, 28, (1, .96, .9)); Q.duman(o, -.7, 4.4, KY); giris_pano(o, -.19)


def daire(o, ters):
    """1+1 köşe daire, resmî plan: sağda oturma odası (iki cepheli), solda iki yataklı oda; banyoya yatak odasından girilir."""
    w = WS; m = .06; yb = 2.38; DX = w - 1.13; BD = -.62; KB = -2.42; xm = -1.55   # xm: mutfak ile banyo arasındaki duvar
    KT = [(0, KY, Q.DUVAR_S, "duz")]; pc = lambda s: dict(pencere(s, **PEN), yanak="e9e6e0"); xw = w / 2 + .02
    # oturma odası + mutfak girintisi (saat yönünde)
    P = [(xm, 0), (xm, yb), (m, yb), (m, L), (w, L), (w, 0)]; yan = L - 1.35; dl = {1: [dict(kapi(BD - xm, .9, 2.08), der=.06)], 3: [pc(xw - m)], 4: [pc(L - yan)], 5: [kapi(w - DX)]}
    kabuk(o, P, dl, renk=Q.DUVAR_S); kapi_kasa(o, DX); karoyer(o, xm, 0, w, yb, ebat=(.6, 1.2)); karoyer(o, m, yb, w, L, ebat=(.6, 1.2)); karoyer(o, -w, yb + .12, -m, L, ebat=(.6, 1.2)); o.kati.append((o.y[-1].copy(), (0, L / 2, KY + .07), (2 * w, L, .14)))
    B = [(-w, yb + .12), (-w, L), (-m, L), (-m, yb + .12)]; kabuk(o, B, {1: [pc(-xw + w)], 3: [dict(kapi(-m - BD, .9, 2.08), der=.06), dict(kapi(-m - KB, .88, 2.05), der=.07)]}, renk=Q.DUVAR_S)
    # tavan: çevrede alçak çerçeve, ortada haç biçimli ada, kenarından amber gizli ışık
    def suit_tavan(x0, y0, x1, y1):
        p, d = .34, .16; o.tavan(x0, y0, x1, y1, KY, "efedea", kati=False); z = KY - d; [o.tavan(*q, z, "f8f7f4", kati=False) for q in ((x0, y0, x1, y0 + p), (x0, y1 - p, x1, y1), (x0, y0 + p, x0 + p, y1 - p), (x1 - p, y0 + p, x1, y1 - p))]; a, b, c, e = x0 + p, y0 + p, x1 - p, y1 - p
        for q0, q1 in (((a, b), (a, e)), ((a, e), (c, e)), ((c, e), (c, b)), ((c, b), (a, b))): o.duzlem((*q0, z), (q1[0] - q0[0], q1[1] - q0[1], 0), (0, 0, d), "f1efea", gen=.8)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2; hx, hy = min((x1 - x0) * .27, .95), min((y1 - y0) * .24, 1.0); z2 = KY - .13
        for cx, cy, sx, sy in ((mx, my, 2 * hx, 2 * hy), (mx, (b + my - hy) / 2, hx * .8, my - hy - b), (mx, (e + my + hy) / 2, hx * .8, e - my - hy)): o.kutu((cx, cy, z2 + .03), (sx, sy, .06), "f8f7f4", yuz="xXyYz")
        AM = (1, .62, .2)
        for s in (-1, 1): o.kutu((mx + s * (hx - .02), my, z2 + .075), (.03, 2 * hy - .1, .03), AM, "isik", isik=1.25); o.lamba(mx + s * (hx + .04), my, KY - .05, 6, AM, .06, "AREA", (s, 0, .6), 2 * hy)
        [Q.spot(o, mx + t * hx * .5, my + u * hy * .55, z2, 60, (1, .96, .9), .055) for t, u in ((-1, -1), (1, 1), (1, -1), (-1, 1))]
    suit_tavan(m, yb, w, L); suit_tavan(-w, yb + .12, -m, L); o.tavan(xm, 0, w, yb, 2.55, "f6f5f2", kati=False); o.duzlem((w, yb, 2.55), (m - w, 0, 0), (0, 0, KY - 2.55), "f1efea"); [Q.spot(o, x, y, 2.55, 62, (1, .96, .9)) for x, y in ((-.7, .8), (-.7, 1.75), (1.0, 1.2), (2.4, 1.2))]
    # giriş: köşede mor minderli ayakkabılık ve askı, sonra buzdolabı nişi, ocak, köşeyi dönen tezgâh
    with duvar(o, "kapi"):
        yk(o, (w - .3, .2, .21), (.58, .38, .4), "8b7f72", "ahsap", .008, kati=True, dik=True); yumusak(o, (w - .3, .2, .46), (.58, .4, .1), Q.MURDUM, r=.04, kabar=.02); [(o.boru((w - .5 + .2 * i, 0, 1.7), (w - .5 + .2 * i, .06, 1.72), .009, KROM, "metal", 5), o.boru((w - .5 + .2 * i, .06, 1.66), (w - .5 + .2 * i, .06, 1.75), .009, KROM, "metal", 5)) for i in range(3)]; duz(o, (w - .02, .012, .42), (-.56, 0, 0), (0, 0, 1.6), "8b7f72", "ahsap", dik=True); yk(o, (w - .32, .12, 1.36), (.34, .12, .62), "26424f", "hali", .05)
        a = DX - .62; b = a - .74   # buzdolabı bölmesi: gri meşe gövde
        [yk(o, (x, .3, 1.15), (.03, .6, 2.3), "8b7f72", "ahsap", .004, dik=True) for x in (a - .015, b + .015)]; yk(o, ((a + b) / 2, .3, 2.12), (.74, .6, .36), "8b7f72", "ahsap", .004); kapak(o, b + .02, a - .02, 1.95, 2.28, .6, "8b7f72", "ahsap", k=("yatay", (a + b) / 2, 2.0, .2)); Q.buzdolabi(o, (a + b) / 2, .02, 1.72, .62, .56); duz(o, (a, .012, 0), (b - a, 0, 0), (0, 0, 2.3), "6f655b", "ahsap", dik=True)
        c0, c1 = xm + .6, b; o.kutukati(((c0 + c1) / 2 - .3, .3, .45), (c1 - c0 + .6, .6, .9))
        yk(o, ((xm + c1) / 2, .3, .885), (c1 - xm, .62, .04), "f7f6f3", r=.008); yk(o, ((c0 + c1) / 2, .28, .47), (c1 - c0, .55, .76), Q.KAPUCINO, r=.004, yuz="xXY"); o.kutu(((c0 + c1) / 2, .26, .05), (c1 - c0, .5, .1), "6f6558", yuz="Y")
        n = max(2, round((c1 - c0) / .45)); k = (c1 - c0) / n
        for i in range(n):
            if i == n - 1: [kapak(o, c0 + k * i, c1, .12 + .25 * j, .36 + .25 * j, .555, Q.KAPUCINO, k=("yatay", c0 + k * (i + .5), .33 + .25 * j, .22)) for j in range(3)]
            else: kapak(o, c0 + k * i, c0 + k * (i + 1), .12, .86, .555, Q.KAPUCINO, k=("yatay", c0 + k * (i + .5), .82, .22))
        yk(o, (c1 - .36, .3, .911), (.5, .46, .012), "17171a", r=.004); [o.silindir(c1 - .36 + t * .12, .3 + t * .08, .9175, .9185, .085, "3a3c42", n=16) for t in (-1, 1)]
        yk(o, ((xm + c1) / 2, .165, 1.87), (c1 - xm, .33, .72), "f7f7f5", r=.004, yuz="xXyzZ"); n = 3; k = (c1 - xm) / n
        for i in range(n): (kapak(o, xm + k * i, xm + k * (i + 1), 1.52, 2.22, .33, "fbfbf9", k=("yatay", xm + k * (i + .5), 1.56, .2)) if i != 1 else [kapak(o, xm + k, xm + 2 * k, z, z + .345, .33, "fbfbf9", k=("yatay", xm + 1.5 * k, z + .04, .2)) for z in (1.52, 1.873)])
        duz(o, (c1, .012, .905), (xm - c1, 0, 0), (0, 0, .61), "f4f3f0", gen=.5); priz(o, c0 + .1, 1.18, "u", .012); priz(o, c0 + .42, 1.18, "k", .012); o.kutu(((xm + c1) / 2, .2, 1.505), (c1 - xm - .2, .03, .014), (1, .95, .85), "isik", isik=1.3, yuz="z"); o.lamba((xm + c1) / 2, .25, 1.48, 16, (1, .95, .85), .1, "AREA", (0, .2, -1), 1.2)
        Q.kupa(o, c0 + .1, .2, .905); Q.kupa(o, c0 + .22, .16, .905, "b5352c"); Q.torna(o, c0 + .55, .2, [(0, .905), (.07, .907), (.08, 1.0), (.06, 1.09), (.02, 1.1)], "c9cdd0", "metal", 14); o.yol([(c0 + .62, .2, 1.07), (c0 + .69, .2, 1.04), (c0 + .68, .2, .95)], .009, "17171a", n=5)
    with duvar(o, "sol", 0, -xm):   # banyo duvarındaki kol: evye. X = -y
        s0, s1 = -yb + .5, -.6; yk(o, ((s0 + s1) / 2, .3, .885), (s1 - s0, .6, .04), "f7f6f3", r=.008); yk(o, ((s0 + s1) / 2, .28, .47), (s1 - s0, .55, .76), Q.KAPUCINO, r=.004, yuz="xXY"); o.kutukati(((s0 + s1) / 2, .29, .45), (s1 - s0, .58, .9)); [kapak(o, s0 + (s1 - s0) * i / 2 + .02 * (i == 0), s0 + (s1 - s0) * (i + 1) / 2, .12, .86, .555, Q.KAPUCINO, k=("yatay", s0 + (s1 - s0) * (i + .5) / 2, .82, .22)) for i in range(2)]
        c = (s0 + s1) / 2; yk(o, (c, .3, .908), (.86, .44, .01), "c3c7cb", "metal", .004); [o.duzlem((c + a, .14 + t, .9075), (b_ - a, 0, 0), (0, .004, 0), "8e9299", gen=1) for t in ((.06 * i) for i in range(6)) for a, b_ in ((.08, .38),)]; Q.torna(o, c - .2, .3, [(.0, .80), (.12, .80), (.15, .9), (.155, .914)], "a9adb1", "metal", 16); o.boru((c + .02, .08, .91), (c + .02, .08, 1.18), .013, KROM, "metal", 7); o.yol([(c + .02, .08, 1.18), (c + .0, .14, 1.24), (c - .03, .22, 1.2)], .012, KROM, "metal", 6); duz(o, (s1, .012, .905), (s0 - s1, 0, 0), (0, 0, .61), "f4f3f0", gen=.5); Q.sise(o, s1 - .12, .12, .905, "e0a83c", .22)
    # yemek masası: ara duvara dayalı, ucu yuvarlak meşe
    ty, tl, tw = 3.0, 1.35, .8; x0 = m; n = 8; o.kutukati((x0 + tl / 2, ty, .37), (tl, tw - .06, .74)); K_ = [(x0, ty - tw / 2), (x0 + tl - .3, ty - tw / 2)] + [(x0 + tl - .3 + .3 * math.sin(math.pi * i / (2 * n) * 2 * .5 * 2) if False else x0 + tl - .3 + .3 * math.cos(-math.pi / 2 + math.pi * i / n), ty + tw / 2 * math.sin(-math.pi / 2 + math.pi * i / n)) for i in range(n + 1)] + [(x0, ty + tw / 2)]
    for z, r_ in ((.75, False), (.715, True)): F = [(p[0], p[1], z) for p in K_]; [o.yuz([F[0], F[i], F[i + 1]][::-1 if r_ else 1], MESE, "ahsap", [(p[0], p[1]) for p in ([F[0], F[i], F[i + 1]][::-1 if r_ else 1])]) for i in range(1, len(F) - 1)]
    [o.yuz([(*p, .715), (*q, .715), (*q, .75), (*p, .75)], "b59f86", "ahsap") for p, q in zip(K_, K_[1:])]; o.silindir(x0 + tl - .35, ty, .02, .715, .035, KROM, "metal", 10); o.silindir(x0 + tl - .35, ty, 0, .02, .2, KROM, "metal", 16); yk(o, (x0 + .02, ty, 1.35), (.03, 1.0, 1.2), "b59f86", "ahsap", .004, "XyYzZ", dik=True)
    [Q.sandalye(o, x, y, a, Q.ANTRASIT) for x, y, a in ((x0 + .5, ty - .62, 90), (x0 + .5, ty + .62, -90), (x0 + tl + .22, ty, 180))]; Q.kupa(o, x0 + .55, ty - .15, .75); [Q.torna(o, x0 + .35 + .3 * i, ty + .1, [(0, .75), (.035, .752), (.012, .80), (.02, .86), (.034, .9), (.028, .95)], "5a2a1c", "cam", 10) for i in range(2)]
    # uzun duvar: çalışma masası, devamında alçak televizyon bankı (pencerelerin altından geçer)
    with duvar(o, "sag", 0, w):
        yk(o, (1.75, .3, .735), (2.0, .58, .04), "8b8478", r=.01); [yk(o, (x, .28, .36), (.036, .54, .71), "8b8478", r=.006) for x in (.77, 2.73)]; yk(o, (1.75, .28, .36), (.42, .5, .7), "a39c90", r=.006, yuz="xXY"); [kapak(o, 1.55, 1.95, .04 + .225 * j, .25 + .225 * j, .53, "a39c90", k=("yatay", 1.75, .21 + .225 * j, .16)) for j in range(3)]; o.kutukati((1.75, .29, .38), (2.0, .58, .76)); [yk(o, (1.75, .14, z), (1.9, .26, .03), "8b8478", r=.004) for z in (1.5, 1.85)]
        Q.kitaplar(o, 1.5, .14, 1.515, 9, o.r, 180); Q.kitaplar(o, 2.55, .14, 1.865, 6, o.r, 180); Q.kitaplar(o, 1.2, .14, 1.865, 3, o.r, 185, True); Q.monitor(o, 1.2, .2, .755, .5, 180); Q.klavye(o, 1.2, .4, .755, 180); Q.dizustu(o, 2.3, .3, .755, 175); Q.kupa(o, 1.65, .36, .755, "26424f"); priz(o, 1.75, 1.05, "u")
        x0b, x1b = 2.95, L - .16; yk(o, ((x0b + x1b) / 2, .28, .3), (x1b - x0b, .54, .04), "8b8478", r=.01); yk(o, ((x0b + x1b) / 2, .26, .15), (x1b - x0b, .5, .28), "8b8478", r=.004, yuz="xXY"); o.kutukati(((x0b + x1b) / 2, .28, .3), (x1b - x0b, .56, .62)); k = (x1b - x0b) / 4; [kapak(o, x0b + k * i, x0b + k * (i + 1), .03, .275, .51, "948d81") for i in range(4)]
        with o.yer(x1b - .75, .3, .32, 0): yk(o, (0, .0, .29), (.84, .04, .48), "121214", r=.008); duz(o, (.4, .0215, .07), (-.8, 0, 0), (0, 0, .44), "24405e", "ekran", 2, isik=.7); [o.boru((a * .3, 0, .06), (a * .34, .09, .005), .012, "2d2f34", n=5) for a in (-1, 1)]; o.lamba(0, .3, .3, 5, (.6, .75, 1), .4, "AREA", (0, 1, 0), .8)
        Q.kitaplar(o, x0b + .3, .24, .32, 4, o.r, 185, True); Q.torna(o, x0b + .75, .22, [(0, .32), (.06, .322), (.085, .4), (.05, .5), (.03, .56), (.035, .58)], Q.MURDUM_A, n=14)
    [Q.kabuk_sandalye(o, w - .98, y, a) for y, a in ((1.25, 10), (2.3, -12))]
    # mürdüm kadife L koltuk: sırtı ara duvara, kısa kolu pencere önünde
    V, VA = Q.MURDUM, Q.MURDUM_A; y0s, y1s = 4.02, L - .34; d = .92
    yk(o, (m + d / 2 + .02, (y0s + y1s) / 2, .15), (d, y1s - y0s, .2), V, "hali", .02); Q.kapitone(o, (m + .22 + (d - .2) / 2, (y0s + y1s) / 2 - .05, .33), (d - .2, y1s - y0s - .12, .2), 2, 5, VA); yk(o, (m + .14, (y0s + y1s) / 2, .43), (.22, y1s - y0s, .72), V, "hali", .05); yk(o, (m + d / 2 + .02, y0s + .09, .38), (d, .18, .5), V, "hali", .05)
    kx0, kx1, ky0 = m + d - .02, m + 2.02, L - 1.26; yk(o, ((kx0 + kx1) / 2, (ky0 + y1s) / 2, .15), (kx1 - kx0, y1s - ky0, .2), V, "hali", .02); Q.kapitone(o, ((kx0 + kx1) / 2, (ky0 + y1s) / 2, .33), (kx1 - kx0, y1s - ky0, .2), 2, 2, VA); yk(o, (m + .7, y1s - .06, .43), (1.0, .18, .7), V, "hali", .05)
    [yk(o, (x, y, .025), (.06, .06, .05), "17171a", r=0) for x, y in ((m + .1, y0s + .1), (m + d - .08, y0s + .1), (kx1 - .08, ky0 + .08), (kx1 - .08, y1s - .08), (m + .1, y1s - .1))]; o.kutukati((m + d / 2, (y0s + y1s) / 2, .22), (d, y1s - y0s, .44)); o.kutukati((m + .14, (y0s + y1s) / 2, .4), (.24, y1s - y0s, .8)); o.kutukati(((kx0 + kx1) / 2, (ky0 + y1s) / 2, .22), (kx1 - kx0, y1s - ky0, .44))
    for y, e in ((4.55, -18), (5.2, -16), (5.85, -20)):
        with o.yer(m + .35, y, .64, 90): yastik(o, 0, 0, 0, .58, .42, .16, Q.GRIYASTIK, "kapitone", 0, 90 + e)
    for y in (4.5, 5.2, 5.75): o.otur.append((Matrix.Translation((0, 0, 0)), (m + .62, y, .47), (.6, .6, .3), 0))
    px, py = m + 1.62, 4.72; yk(o, (px, py, .2), (.62, .62, .34), V, "hali", .03, "xXyY", kati=True); [Q.kapitone(o, (px + a * .155, py, .38), (.31, .62, .1), 1, 2, c) for a, c in ((1, "8e8982"), (-1, VA))]; [yk(o, (px + a * .25, py + b * .25, .018), (.05, .05, .036), "17171a", r=0) for a in (-1, 1) for b in (-1, 1)]
    with duvar(o, "sol", 0, -m):   # koltuğun üstünde sisli ormanda kırmızı tramvay
        with o.yer(-5.2, 0, 1.55, 0):
            yk(o, (0, .015, 0), (1.05, .03, .66), "17171a", r=.004)
            def f(x, z, bx, bz, c, k):   # (x, z) sol üst köşe; çerçevenin içinde kırpılır
                x0, x1, z0, z1 = max(x, -.51), min(x + bx, .51), max(z - bz, -.315), min(z, .315); x1 > x0 and z1 > z0 and o.duzlem((x1, .0305 + .0006 * k, z0), (x0 - x1, 0, 0), (0, 0, z1 - z0), c, gen=1)
            f(-.6, .4, 1.2, .8, "b4b6b5", 0); f(-.6, -.14, 1.2, .3, "4d4e4e", 1); f(-.6, -.08, 1.2, .06, "8a8c8b", 1)
            for i in range(15): x = -.5 + .072 * i + .02 * math.sin(i * 5); g = abs(x + .1); f(x, .4, .012 + .03 * g, .5 + .03 * math.sin(i), "4a4b4a" if g > .3 else "8f9190", 2); f(x - .05, .4, .13, .2 + .1 * math.sin(i * 3), "5d5f5d" if g > .3 else "9b9d9c", 1.5)
            f(-.12, -.0, .15, .2, "8e2320", 4); f(-.11, -.03, .13, .07, "d9d2bd", 5); f(-.1, -.035, .11, .05, "2a2d30", 6); f(-.12, -.19, .15, .03, "17171a", 5); f(-.1, .015, .11, .02, "5a1a18", 5); f(-.05, .12, .004, .12, "3a3b3b", 5); [f(-.09 + .1 * t, -.21, .008, .2, "9a9c9b", 3) for t in (0, 1)]
    # pencereler, tül ve fon
    Q.pencere_ic(o, xw, L, PEN["en"], PEN["z0"], PEN["z1"], guc=125); Q.pencere_ic(o, -xw, L, PEN["en"], PEN["z0"], PEN["z1"], guc=140); Q.perde(o, xw, L - .12, PEN["en"] + .2, KY - .15, korunis=w - m - .3, sag=False); Q.perde(o, -xw, L - .12, PEN["en"] + .2, KY - .15, korunis=w - m - .5)
    with o.yer(w, yan, 0, -90): Q.pencere_ic(o, 0, 0, PEN["en"], PEN["z0"], PEN["z1"], guc=110); Q.perde(o, 0, -.12, PEN["en"] + .1, KY - .15, korunis=PEN["en"] + .3, sol=False, z0=.34)
    # yatak odası: başları dış duvarda iki yatak, kahve süet kapitone başlık, antrasit düşey panel; karşıda keten dolap, televizyon nişi, antrasit çekmece
    with duvar(o, "sol", 0, w):   # X = -y
        ys = (4.0, 5.85)   # plandakinden 40 cm pencereye yakın: banyo kapısının önünde oyuncu (0,8 m) geçebilsin
        for y in ys:
            Q.yatak(o, -y, .07, 1.3, 1.92, "8b8781", int(y * 7)); [yk(o, (-y + s * .80, .04, .72), (.26, .075, 1.42), Q.ANTRASIT, "ahsap", .008, dik=True) for s in (-1, 1)]; [priz(o, -y + s * .80, .72, "k", .078) for s in (-1, 1)]; [o.boru((-y + s * .8, .08, 1.12), (-y + s * .8, .16, 1.14), .008, KROM, "metal", 5) or o.silindir(-y + s * .8, .16, 1.08, 1.2, .035, (1, .88, .68), "isik", 10, .035, isik=.8) for s in (-1, 1)]; o.lamba(-y, .3, 1.15, 5, (1, .85, .62), .4)
            with o.yer(-y, .03, .95, 0): o.y[-1] = o.y[-1] @ Matrix.Rotation(math.radians(-90), 4, "X"); Q.kapitone(o, (0, 0, .03), (1.32, 1.02, .06), 3, 3, Q.SUET, kabar=.022)
        Q.komodin(o, -4.925, .42, .4, .46, False); Q.kitaplar(o, -4.925, .2, .46, 2, o.r, 20, True); Q.cerceve(o, -4.0, 1.85, .5, .36, tip="soyut")
    with duvar(o, "sag", 0, -m):   # X = y
        a0 = yb + 1.15; h, dd = 2.5, .58; B1, B2, B3, B4 = a0, a0 + 1.0, a0 + 1.95, L - .28
        for a, b in ((B1, B2), (B3, B4)): yk(o, ((a + b) / 2, dd / 2, h / 2), (b - a, dd - .02, h), Q.KETEN, r=.005, yuz="xXYZ"); [kapak(o, a + (b - a) * i / 2, a + (b - a) * (i + 1) / 2, .08, h - .02, dd - .01, "c4bdae", k=("dik", (a + b) / 2 + (.045 if i else -.045), 1.15, .62)) for i in range(2)]; o.kutukati(((a + b) / 2, dd / 2, h / 2), (b - a, dd, h))
        c = (B2 + B3) / 2; e = B3 - B2; yk(o, (c, dd / 2, h - .1), (e, dd, .2), Q.KETEN, r=.004, yuz="Yz"); duz(o, (B3, .012, 1.12), (-e, 0, 0), (0, 0, h - 1.32), "a9a294", gen=.5); [yk(o, (c, dd / 2 - .02, z), (e, dd - .04, .025), Q.KETEN, r=.004) for z in (1.1, .88)]; yk(o, (c, dd / 2 - .02, .99), (.025, dd - .04, .2), Q.KETEN, r=.003); duz(o, (B3, .012, .88), (-e, 0, 0), (0, 0, .22), "8f887a", gen=.5); yk(o, (c, dd / 2 - .03, .47), (e, dd - .06, .8), Q.ANTRASIT, r=.004, yuz="Y")
        [kapak(o, B2, B3, .08 + .198 * i, .272 + .198 * i, dd - .06, Q.ANTRASIT, k=("yatay", c, .235 + .198 * i, .42)) for i in range(4)]; o.kutukati((c, dd / 2, .55), (e, dd, 1.1)); Q.televizyon(o, c, 1.62, .86); Q.kitaplar(o, c + .35, .3, .895, 3, o.r, 180, True); Q.torna(o, c - .25, .3, [(0, 1.115), (.05, 1.117), (.07, 1.18), (.03, 1.26), (.034, 1.28)], "c9cdd0", "metal", 12)
    # banyo: lavabo solda, klozet karşıda, dipte duş
    by1 = yb - .02; bx1 = xm - .09; banyo(o, -w, 0, bx1, by1, (1, KB + w, .88), False); lavabo(o, bx1, 1.32, 90, .72); klozet(o, -w, 1.34, -90); dus(o, -w, 0, bx1 - .62, .82, [(-w, .82), (bx1 - .62, .82)][1:] + [(bx1 - .62 - .55, .82)], (-w, .42, -90)); yk(o, (bx1 - .31, .3, 1.21), (.62, .6, 2.42), Q.TAS, "smermer", 0, "xY", kati=True); Q.spot(o, KB, 1.5, 2.42, 75, (1, .97, .92)); Q.spot(o, -2.9, .5, 2.42, 45, (1, .97, .92)); kapi_leaf(o, KB - .46, yb + .12, 0, .62)
    for x, y0_ in ((BD, yb), (BD, yb + .12)): [yk(o, (x + s * .49, y0_ + (-.008 if y0_ == yb else .008), 1.06), (.08, .02, 2.12), KASA, "ahsap", .004, dik=True) for s in (-1, 1)]; yk(o, (x, y0_ + (-.008 if y0_ == yb else .008), 2.16), (1.06, .02, .08), KASA, "ahsap", .004)
    giris_pano(o, DX - .72 + .02) if False else None; Q.canta(o, -1.2, L - .55, 160, "3a2a22"); Q.terlik(o, -1.3, 3.2, 90); Q.cop(o, w - .3, .62)
    if ters: aynala(o)
@parca("DAIRE")
def _(o): daire(o, False)
@parca("DAIRE_A")
def _(o): daire(o, True)


# ================================================================ her katta ortak mutfak (kuzey kanatta, kulenin yanındaki modül)
@parca("MUTFAK")
def _(o):
    """Yazılı kaynaktaki donanım: tezgâh, öğrenciye ayrılmış dolaplar, elektrikli ocak, fırın, bulaşık makinesi, mikrodalga, tost makinesi, su ısıtıcısı. Düzeni ve renkleri tahmin (suit mutfağının renkleri)."""
    w = WD; P = [(-w, 0), (-w, L), (w, L), (w, 0)]; dx = -.35; kabuk(o, P, {1: [dict(pencere(w, **PEN), yanak="e9e6e0")], 3: [kapi(w - dx)]}); kapi_kasa(o, dx); karoyer(o, -w, 0, w, L); o.tavan(-w, 0, w, L, KY, "f6f5f2"); [ledpanel(o, .1, y, KY, 34, .6, .6) for y in (1.3, 3.4, 5.5)]; Q.duman(o, -.6, 2.4, KY)
    A, UST = Q.KAPUCINO, "fbfbf9"
    with duvar(o, "sag", 0, w):
        x0, x1 = .75, 5.55; yk(o, ((x0 + x1) / 2, .3, .885), (x1 - x0, .62, .04), "f7f6f3", r=.008); yk(o, ((x0 + x1) / 2, .28, .47), (x1 - x0, .55, .76), A, r=.004, yuz="xXY"); o.kutu(((x0 + x1) / 2, .26, .05), (x1 - x0, .5, .1), "6f6558", yuz="Y"); o.kutukati(((x0 + x1) / 2, .3, .45), (x1 - x0, .6, .9)); duz(o, (x1, .012, .905), (x0 - x1, 0, 0), (0, 0, .61), "f4f3f0", "karo", .5, olcek=(3, 6))
        n = 8; k = (x1 - x0) / n
        for i in range(n):
            a, b = x0 + k * i, x0 + k * (i + 1); m = (a + b) / 2
            if i in (2, 6):   # fırın
                yk(o, (m, .565, .49), (k - .01, .03, .72), "c9cdd0", "metal", .008); duz(o, (b - .07, .581, .2), (-k + .14, 0, 0), (0, 0, .4), "141417", "cam", 1); kulp(o, m, .68, .58, k - .16); [o.boru((m + t * .1, .58, .79), (m + t * .1, .6, .79), .018, "2d2f34", n=8) for t in (-2, -1, 1, 2)]; yk(o, (m, .3, .911), (k - .04, .5, .012), "17171a", r=.004); [o.silindir(m + s * .13, .3 + t * .12, .9175, .9185, .075, "3a3c42", n=14) for s in (-1, 1) for t in (-1, 1)]; yk(o, (m, .2, 1.56), (k - .02, .4, .06), "c9cdd0", "metal", .01); yk(o, (m, .14, 1.86), (.26, .26, .6), "c9cdd0", "metal", .01)
            elif i == 4: yk(o, (m, .565, .49), (k - .01, .03, .74), "d5d7d8", "metal", .008); kulp(o, m, .8, .58, k - .2); yk(o, (m, .582, .74), (k - .1, .006, .05), "2d2f34", r=.002)   # bulaşık makinesi
            else: kapak(o, a, b, .12, .86, .555, A, k=("yatay", m, .82, .22))
            if i not in (2, 6): yk(o, (m, .165, 1.87), (k, .33, .72), UST, r=.004, yuz="xXyzZ"); kapak(o, a, b, 1.52, 2.22, .33, UST, k=("yatay", m, 1.56, .2))
        for i in (0, 3, 5):   # evye ve musluk
            m = x0 + k * (i + .5)
            if i == 3: continue
            yk(o, (m, .3, .908), (.52, .44, .01), "c3c7cb", "metal", .004); Q.torna(o, m, .3, [(0, .80), (.14, .80), (.17, .9), (.175, .914)], "a9adb1", "metal", 16); o.boru((m, .08, .91), (m, .08, 1.18), .013, KROM, "metal", 7); o.yol([(m, .08, 1.18), (m, .14, 1.24), (m, .22, 1.2)], .012, KROM, "metal", 6)
        Q.sise(o, x0 + k * 1.1, .12, .905, "7ea65e", .22); Q.sise(o, x0 + k * 5.95, .12, .905, "e0a83c", .22); m = x0 + k * 3.5; [yk(o, (m - .16 + .05 * i, .3, 1.0), (.008, .22, .2), "f4f4f2", r=.003) for i in range(6)]; yk(o, (m, .3, .915), (.42, .3, .02), KROM, "metal", .004); [priz(o, x0 + k * t, 1.18, "u", .014) for t in (1.35, 4.4, 7.45)]; o.kutu(((x0 + x1) / 2, .2, 1.505), (x1 - x0 - .3, .03, .014), (1, .95, .85), "isik", isik=1.2, yuz="z"); o.lamba((x0 + x1) / 2, .25, 1.48, 14, (1, .95, .85), .1, "AREA", (0, .2, -1), 4)
        # tezgâhın ucunda mikrodalga, su ısıtıcısı, tost makinesi
        m = x0 + k * 7.45; yk(o, (m, .24, 1.06), (.5, .36, .29), "2d2f34", r=.012); duz(o, (m + .23, .421, .95), (-.34, 0, 0), (0, 0, .22), "0d0f12", "cam", 1); [o.kutu((m - .19, .421, .98 + .05 * i), (.06, .004, .03), "8e9299", yuz="Y") for i in range(4)]; m = x0 + k * 1.75; Q.torna(o, m, .2, [(0, .905), (.075, .907), (.085, 1.0), (.065, 1.1), (.02, 1.115)], "c9cdd0", "metal", 14); m = x0 + k * 4.6; yk(o, (m, .24, .99), (.3, .24, .16), "17171a", r=.03); yk(o, (m, .24, 1.075), (.28, .22, .012), "8e9299", "metal", .004)
    with duvar(o, "sol", 0, w):   # X = -y: öğrenci dolapları (numaralı küçük kapaklar), iki buzdolabı
        a0, a1 = -4.35, -1.9; h, d, nx, nz = 2.2, .42, 5, 5; yk(o, ((a0 + a1) / 2, d / 2, h / 2 + .05), (a1 - a0, d - .02, h - .1), MESE, "ahsap", .004, "xXYZ"); o.kutukati(((a0 + a1) / 2, d / 2, h / 2), (a1 - a0, d, h)); k, kz = (a1 - a0) / nx, (h - .14) / nz
        for i in range(nx):
            for j in range(nz): x, z = a0 + k * i, .1 + kz * j; kapak(o, x, x + k, z, z + kz, d - .01, ("f1f0ec", "f1f0ec", MESE)[(i + j) % 3], ("duz", "duz", "ahsap")[(i + j) % 3]); o.silindir(0, 0, 0, 0, 0, "gri") if False else yk(o, (x + k - .05, d + .014, z + kz / 2), (.022, .014, .03), "8e9299", "metal", .003); o.kutu((x + .07, d + .0105, z + kz - .05), (.06, .003, .035), "5a3a26", yuz="Y")
        for x in (-1.5, -.86): Q.buzdolabi(o, x, .02, 1.78, .6, .6)
        Q.cerceve(o, -5.5, 1.62, .9, .6, tip="afis"); yk(o, (-4.7, .012, 1.5), (.45, .024, .62), "f6f4ee", r=.003); [o.kutu((-4.7, .0255, 1.72 - .07 * i), (.34 - .05 * (i % 3), .002, .018), "3a3c42" if i else "b5352c", yuz="Y") for i in range(7)]
    # pencere önünde yemek masası
    yk(o, (-.75, 5.75, .735), (1.5, .8, .04), MESE, "ahsap", .012); [o.boru((-.75 + a * .62, 5.75 + b * .3, 0), (-.75 + a * .58, 5.75 + b * .28, .72), .018, "3a3c42", "metal", 6) for a in (-1, 1) for b in (-1, 1)]; o.kutukati((-.75, 5.75, .37), (1.4, .72, .74)); [Q.sandalye(o, x, y, a, c) for x, y, a, c in ((-1.1, 5.12, 90, Q.MURDUM), (-.4, 5.12, 90, "f1efe9"), (-1.1, 6.38, -90, "f1efe9"), (-.4, 6.38, -90, Q.MURDUM))]; Q.kupa(o, -.95, 5.65, .755); Q.kupa(o, -.45, 5.85, .755, "26424f"); Q.torna(o, -.7, 5.75, [(0, .765), (.1, .762), (.15, .82), (.142, .822), (.09, .77)], "e9e4da", n=16); [Q.torna(o, -.7 + .05 * math.cos(t), 5.75 + .05 * math.sin(t), [(0, .78), (.034, .8), (.036, .82), (.02, .85), (0, .855)], c, n=9) for t, c in ((0, "b3221f"), (2.1, "d9a24a"), (4.2, "7ea65e"))]
    Q.pencere_ic(o, 0, L, PEN["en"], PEN["z0"], PEN["z1"], guc=50); Q.perde(o, 0, L - .12, PEN["en"] + .16, KY, korunis=2 * w - .1, sol=False, sag=False); Q.cop(o, 1.1, 5.95, "2f5d50", .16, .45); Q.cop(o, 1.45, 5.95, "2563b8", .16, .45); Q.cop(o, 1.1, .35, "3a3c42", .16, .5); giris_pano(o, .55)


# ================================================================ zemin katta iki çamaşırhane (biri kız, biri erkek blok için: tahmin)
@parca("CAMASIR")
def _(o):
    w, d = 2.9, 5.3; k = [(0, 1.5, "dfe6e8", "metro"), (1.5, KY, KDU, "duz")]; dx = -1.6; o.cevre([(-w, 0), (-w, d), (w, d), (w, 0)], k, {3: [kapi(w - dx)]}, der=.15, pervaz=KASA); karoyer(o, -w, 0, w, d, "b3b0ab"); o.tavan(-w, 0, w, d, KY, "f6f5f2"); [ledpanel(o, x, y, KY, 28) for x in (-1.4, 1.4) for y in (1.4, 3.7)]; r = o.r
    with duvar(o, "pencere", 0, None, d):   # dip duvar: altta çamaşır, üstte kurutma
        n = 8; en = .66
        for i in range(n):
            x = -w + .32 + en * (i + .5)
            for j, z in enumerate((.06, .94)):
                g = "f3f4f4" if j == 0 else "dfe3e5"; yk(o, (x, .33, z + .42), (en - .03, .62, .84), g, r=.02, kati=True, yuz="xXYZ"); yk(o, (x, .645, z + .76), (en - .07, .012, .1), "3a3c42", r=.004, yuz="xXYzZ"); o.silindir(0, 0, 0, 0, 0, g) if False else None; yk(o, (x - .16, .652, z + .76), (.1, .006, .05), "7fb7c9", r=.002); [o.kutu((x + .06 + .05 * t, .654, z + .76), (.025, .006, .025), c, yuz="Y") for t, c in enumerate(("c9cdd0", "c9cdd0", "2f9a5a"))]
                with o.yer(x, .645, z + .38): o.y[-1] = o.y[-1] @ Matrix.Rotation(math.radians(-90), 4, "X"); Q.torna(o, 0, 0, [(.225, 0), (.225, .025), (.2, .045), (.175, .045), (.165, .02)], "c9cdd0", "metal", 20); Q.torna(o, 0, 0, [(.165, .02), (.1, .04), (0, .045)], "2a333a", "cam", 20)
        yk(o, (0, .33, 1.86), (n * en, .64, .03), "f1f0ec", r=.006); [Q.sise(o, -1.9 + .16 * i, .3, 1.875, c, .27) for i, c in enumerate(("2563b8", "f1efe9", "e0a83c", "2563b8", "7ea65e"))]
    m = MASAY = 2.35; yk(o, (.35, m, .88), (2.4, .85, .04), "f4f2ee", r=.012); [o.boru((.35 + a * 1.1, m + b * .36, 0), (.35 + a * 1.1, m + b * .36, .87), .02, "9a9da1", "metal", 7) for a in (-1, 1) for b in (-1, 1)]; o.kutukati((.35, m, .45), (2.35, .8, .9)); yk(o, (.35, m, .3), (2.2, .7, .025), "9a9da1", "metal", .004)
    [yumusak(o, (-.45 + .42 * i, m + .05, .955 + .02 * (i % 2)), (.34, .28, .11 + .04 * (i % 2)), c, "hali", .035, .012, 1) for i, c in enumerate(("7fb7c9", "f1efe9", Q.MURDUM, "e0a83c"))]
    for x, y in ((-2.45, 3.2), (2.3, .95)):   # çamaşır sepeti
        Q.torna(o, x, y, [(.2, 0), (.25, .5), (.235, .5), (.19, .03), (0, .03)], "e9e4da", "tel" if False else "hali", 14); yumusak(o, (x, y, .47), (.34, .34, .16), r.choice(("5f6f86", "b5352c", "7d8a80")), r=.07, kabar=.03)
    with duvar(o, "sol", 0, w): [Q.sandalye(o, -1.35 - .6 * i, .32, 90, Q.MURDUM) for i in range(3)]; yk(o, (-3.4, .012, 1.55), (.9, .024, .62), "f6f4ee", r=.003); [o.kutu((-3.4, .0255, 1.78 - .065 * i), (.7 - .1 * (i % 3), .002, .018), "3a3c42" if i else "2563b8", yuz="Y") for i in range(8)]
    with duvar(o, "sag", 0, w): yk(o, (3.3, .16, 1.0), (.95, .03, .3), "c3c7cb", "metal", .006); yk(o, (3.2, .5, .93), (1.25, .36, .035), "c9d6dd", "hali", .015); [o.boru((2.75 + .9 * a, .5, 0), (3.65 - .9 * a, .5, .92), .012, "8e9299", "metal", 6) for a in (0, 1)]; Q.torna(o, 2.8, .5, [(0, .95), (.05, .95), (.06, 1.0), (.03, 1.06), (0, 1.07)], "2563b8", n=10); priz(o, 2.5, 1.1, "u"); o.kutukati((3.2, .45, .5), (1.3, .5, 1.0))
    giris_pano(o, .1); Q.cop(o, 2.55, .35, "3a3c42", .16, .5)


# ================================================================ koridorlar (bina ekseninde, z = 0 kat döşemesi)
DADO = [(0, .06, "1b1b1e", "smermer"), (.06, 1.02, "b4b6b8", "bmermer"), (1.02, 1.09, "1b1b1e", "smermer"), (1.09, KY, KDU, "duz")]   # referansta karşılığı görülmedi, önceki modelden kaldı
BK = dict(B=(-7.4, -5.6), D=(15.25, 16.85))                 # bacak koridoru (doğu bacağı 1,3 m dar: koridor 1,6 m)
ASANSOR = dict(B=[(-14.35, 18.35, 180), (-12.35, 18.35, 180), (-9.0, 8.6, 0)], D=[(21.0, 18.35, 180), (23.0, 18.35, 180), (18.05, 8.6, 0)])   # x, duvar hattı, kapının baktığı yön: 0 kuzey, 180 güney. Camlı kulede ikişer, çekirdekte birer
CEKIRDEK = dict(B=-13.3, D=21.6)                            # çekirdek merdiveni (kapısı y = 8.6'da, kuzeye bakar)
SERIT_X = {b: PO.KUZEY[b][PO.SERIT[b]] for b in "BD"}       # kanat merdiveni (cam şeridin arkası, kapısı y = 10.4'te)
YARIM = dict(CIFT_A=W, CIFT_B=W, CIFT_C=WD, CIFT_D=WD, TEK=WT, DAIRE=WS, DAIRE_A=WS, MUTFAK=WD)
KAPI_X = dict(CIFT_A=W - 1.17, CIFT_B=W - 1.17, CIFT_C=WD - 1.17, CIFT_D=1.17 - WD, TEK=-WT + .82, DAIRE=WS - 1.13, DAIRE_A=1.13 - WS, MUTFAK=-.35)


def oda_plani(blok):
    """(parça, x, y, dönüş, grup, niş): köken oda kapısının iç yüzü. Sıra kapı numarasıdır; "ust" olanlar (zeminde lobi ve servis var) en sonda. A618, Features/Oda618'in aradığı 'Oda B18'."""
    N, G, D_, I_, O_ = PO.KUZEY[blok], PO.GUNEY[blok], PO.BACAK_DIS[blok], PO.BACAK_IC[blok], PO.ORTA[blok]; t = .15 + NIS; r = []; b = blok == "B"; kx = BK[blok]
    guney = [("DAIRE" if b else "DAIRE_A", (G[9] + G[10]) / 2)] + [(("CIFT_A", "CIFT_B")[i % 2] if i != PO.TEK else "TEK", G[i]) for i in range(8, -1, -1)]; guney = guney if b else guney[::-1]
    r += [(p, x, 8.6 - t, 180, "kat", NIS) for p, x in guney]; cd = ("CIFT_C", "CIFT_D") if b else ("CIFT_A", "CIFT_B")
    kuzey = [("DAIRE_A", (N[0] + N[1]) / 2)] + [(cd[i % 2], N[i]) for i in (2, 3, 4, 5, 7, 8, 9, 10)] if b else [(cd[i % 2], N[i]) for i in (1, 2, 3, 4, 6, 7, 8, 9)] + [("DAIRE", (N[10] + N[11]) / 2)]
    if b: kuzey[7] = ("CIFT_C", N[9])
    r += [(p, x, 10.4 + t, 0, "kat", NIS) for p, x in kuzey]
    r += [(("CIFT_A", "CIFT_B")[i % 2], kx[0] - t if b else kx[1] + .15, y, 90 if b else -90, "kat", NIS if b else 0) for i, y in enumerate(D_)]
    r += [(("CIFT_B", "CIFT_A")[i % 2], kx[1] + .15 if b else kx[0] - .15, y, -90 if b else 90, "ust", 0) for i, y in enumerate(I_)]
    return r + [(("CIFT_A", "CIFT_B", "CIFT_A")[i], x, 11.9 + t, 0, "ust", NIS) for i, x in enumerate(O_)]
def mutfak_yeri(blok): return ("MUTFAK", PO.KUZEY[blok][11 if blok == "B" else 0], 10.4 + .15 + NIS, 0, "kat", NIS)
def don2(don): a = math.radians(don); return round(math.cos(a)), round(math.sin(a))
def yerel_nokta(x, y, don, u, v): c, s = don2(don); return x + u * c - v * s, y + u * s + v * c
def kapi_hatti(q):
    """Kapının koridor duvar hattındaki yeri, niş derinliği."""
    p, x, y, don, _, nis = q; return (*yerel_nokta(x, y, don, KAPI_X[p], -.15 - nis), nis)


NW = 1.3                                                    # niş genişliği
def nisli(P, oda, acik=(), delik=()):
    """Koridor çevresine kapı nişlerini işler. oda: kapi_hatti listesi, delik: (x, y, en, boy) doğrudan duvardaki kapılar. Döndürür: yeni P, {kenar: delikler}, açık kenarlar, niş dikdörtgenleri."""
    YP, dl, ac, ns = [], {}, [], []
    for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])):
        Lk = math.dist(p, q); d = ((q[0] - p[0]) / Lk, (q[1] - p[1]) / Lk); dis = (-d[1], d[0]); es = lambda k: ((k[0] - p[0]) * d[0] + (k[1] - p[1]) * d[1], abs((k[0] - p[0]) * d[1] - (k[1] - p[1]) * d[0])); f = lambda s, o=0.0: (round(p[0] + d[0] * s + dis[0] * o, 4), round(p[1] + d[1] * s + dis[1] * o, 4))
        if i in acik: ac.append(len(YP)); YP.append(p); continue
        olay = sorted([(es(k)[0], k[2], kapi) for k in oda if es(k)[1] < .05 and -.01 < es(k)[0] < Lk + .01] + [(es(k)[0], -1, k[2:]) for k in delik if es(k)[1] < .05 and -.01 < es(k)[0] < Lk + .01], key=lambda t: t[0]); bas = 0.0; YP.append(p); dl[len(YP) - 1] = []
        for s, nis, k in olay:
            if nis > 0:
                YP += [f(s - NW / 2), f(s - NW / 2, nis), f(s + NW / 2, nis), f(s + NW / 2)]; dl[len(YP) - 3] = [dict(kapi(NW / 2), der=.08)]; bas = s + NW / 2; dl[len(YP) - 1] = []; a, b = f(s - NW / 2), f(s + NW / 2, nis); ns.append((min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]), f(s, nis * .5)))
            else: dl[len(YP) - 1].append(dict(kapi(s - bas, *(k if nis < 0 else ())), **({"der": .08} if nis == 0 or k[0] == .94 else {})))
    return YP, {i: v for i, v in dl.items() if v}, ac, ns
def serit_yer(o, P):
    """Döşeme kenarında siyah mermer bordür: duvar dibinden 15 cm (açık hat; oda sağda)."""
    for a, b in zip(P, P[1:]): Lk = math.dist(a, b); d = ((b[0] - a[0]) / Lk, (b[1] - a[1]) / Lk); n = (d[1], -d[0]); Lk > .5 and o.duzlem((a[0] + n[0] * .16, a[1] + n[1] * .16, .004), (d[0] * Lk, d[1] * Lk, 0), (-n[0] * .13, -n[1] * .13, 0), "1b1b1e", "smermer", 1.2)
def kor_tavan(o, x0, y0, x1, y1, ara=2.4, guc=200, uzun="x"):
    o.tavan(x0, y0, x1, y1, KY, "e6e7e8", "karo"); a, b, c0, c1 = (x0, x1, y0, y1) if uzun == "x" else (y0, y1, x0, x1); n = max(1, round((b - a) / ara)); m = max(1, round((c1 - c0) / 2.0))
    for i in range(n):
        for j in range(m): t, u = a + (b - a) * (i + .5) / n, c0 + (c1 - c0) * (j + .5) / m; Q.spot(o, *((t, u) if uzun == "x" else (u, t)), KY, guc / m ** .5, (1, .96, .9), .075)
def koridor(o, P, oda, acik=(), delik=(), alan=(), guc=200):
    """Duvar, niş, döşeme, tavan. alan: [(x0, y0, x1, y1, "x"|"y")]."""
    P2, dl, ac, ns = nisli(P, oda, acik, delik); o.cevre(P2, DADO, dl, ac, der=.16, pervaz=None)
    for i, L_ in dl.items():   # meşe kasa
        p, q = P2[i], P2[(i + 1) % len(P2)]; a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        for k in L_:
            if k["s1"] - k["s0"] > .98: continue
            with o.yer(*p, 0, a):
                for s0, s1, z0, z1 in ((k["s0"] - .09, k["s0"], 0, k["z1"] + .09), (k["s1"], k["s1"] + .09, 0, k["z1"] + .09), (k["s0"], k["s1"], k["z1"], k["z1"] + .09)): yk(o, ((s0 + s1) / 2, -.013, (z0 + z1) / 2), (s1 - s0, .026, z1 - z0), KASA, "ahsap", .006, "xXyzZ", dik=z1 - z0 > .5)
    for x0, y0, x1, y1, uz in alan: karoyer(o, x0, y0, x1, y1, "b9b9b8"); kor_tavan(o, x0, y0, x1, y1, uzun=uz, guc=guc)
    for x0, y0, x1, y1, m in ns: karoyer(o, x0, y0, x1, y1, "b9b9b8"); o.tavan(x0, y0, x1, y1, 2.42, "f4f3ef"); Q.spot(o, *m, 2.42, 48, (1, .93, .82), .055); yk(o, (*m, .008), (.72 if x1 - x0 > y1 - y0 else .45, .45 if x1 - x0 > y1 - y0 else .72, .016), "4c4a4a", "hali", .006)
    for x0, y0, x1, y1, m in ns:   # nişin üstündeki alın
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]
            for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))):
                kn = lambda t: abs((t[0] - p[0]) * (q[1] - p[1]) - (t[1] - p[1]) * (q[0] - p[0])) / math.dist(p, q) < .02
                if kn(a) and kn(b): d = 1 if (b[0] - a[0]) * (q[0] - p[0]) + (b[1] - a[1]) * (q[1] - p[1]) > 0 else -1; a_, b_ = (a, b) if d > 0 else (b, a); o.duzlem((*a_, 2.42), (b_[0] - a_[0], b_[1] - a_[1], 0), (0, 0, KY - 2.42), KDU)
    for i in range(len(P2)):
        if i in ac: continue
        p, q = P2[i], P2[(i + 1) % len(P2)]; math.dist(p, q) > 1.4 and not dl.get(i) and serit_yer(o, [p, q])
    return P2, dl, ns


NUMARA = []                                                  # (x, y, yön, blok): levha yerleri; KAT_k rakamları bunlardan üretir
def levha_yeri(q):
    """Oda numarası koridor duvarında, nişin (nişsizse kapının) sağında durur; döndürür x, y, koridora bakan yön."""
    p, x, y, don, _, nis = q; hx, hy, _ = kapi_hatti(q); pay = NW / 2 + .2 if nis else .74; c, s = don2(don); return hx - pay * c, hy - pay * s, don - 90
def servis_kapisi(o, x, y, don, ad):
    """Kilitli servis kapısı (düz yüz); yüzü yerel +x."""
    with o.yer(x, y, 0, don):
        for a, b, c in (((.013, 0, 2.15), (.026, 1.1, .1), 0), ((.013, -.5, 1.05), (.026, .1, 2.1), 1), ((.013, .5, 1.05), (.026, .1, 2.1), 1)): yk(o, a, b, KASA, "ahsap", .006, "XyYZz", dik=bool(c))
        yk(o, (.01, 0, 1.05), (.03, .9, 2.08), "e6e4df", r=.004, yuz="X"); [o.kutu((.0255, 0, z), (.002, .78, .006), "c9c6bf", yuz="X") for z in (.5, 1.0, 1.5)]; yk(o, (.035, .36, 1.02), (.012, .05, .2), KROM, "metal", .004); o.boru((.04, .36, 1.05), (.07, .36, 1.05), .01, KROM, "metal", 6); o.boru((.07, .36, 1.05), (.07, .24, 1.05), .01, KROM, "metal", 6); yk(o, (.03, 0, 1.68), (.012, .4, .1), CEVIZ, "ahsap", .003, "XyYzZ"); Q.yazi(o, ad, .0365, 0, 1.68, .042, "f3efe6")
def yangin_dolabi(o, x, y, don):
    with o.yer(x, y, 0, don): yk(o, (.05, 0, 1.12), (.1, .62, .78), "c4201c", r=.012, yuz="XyYzZ"); o.kutu((.102, 0, 1.12), (.004, .5, .66), "d8302a", yuz="X"); o.duzlem((.105, -.18, 1.0), (0, .36, 0), (0, 0, .3), "2a333a", "cam", 1); Q.yazi(o, "YANGIN DOLABI", .106, 0, .87, .036, "f6f5f2"); yk(o, (.11, .22, 1.12), (.014, .02, .1), KROM, "metal", .003)
def yangin_kapisi(o, x, y, don):
    """Koridor sonu: camlı çift kanatlı yangın çıkışı; arkası panjurlu merdiven, gün ışığı vurur (koridor fotoğrafının ucu aydınlık)."""
    with o.yer(x, y, 0, don):
        [yk(o, (.02, s * .72, 1.08), (.05, .08, 2.2), "8e9299", "metal", .006, "XyYZ") for s in (-1, 1)]; yk(o, (.02, 0, 2.14), (.05, 1.52, .08), "8e9299", "metal", .006, "XyYzZ")
        for s in (-1, 1): yk(o, (.012, s * .345, 1.05), (.03, .66, 2.08), "9aa0a5", "duz", .004, "X"); o.duzlem((.0285, s * .345 - .2, 1.12), (0, .4, 0), (0, 0, .8), (.86, .93, 1), "isik", 1, 1.05); [o.kutu((.03, s * .345 + a * .21, 1.52), (.012, .02, .84), "6f757a", yuz="XyY") for a in (-1, 1)]; yk(o, (.075, s * .345, 1.0), (.035, .56, .05), "c4201c", r=.012)
        o.lamba(.15, 0, 1.5, 34, (.86, .93, 1), 1.0, "AREA", (1, 0, -.15), 1.2); Q.cikis(o, .3, 0, 2.42, 0)


def kanat_koridoru(o, b):
    x0, x1 = (-58.1, -15.7) if b == "B" else (24.0, 69.35); P = [(x0, 8.6), (x0, 10.4), (x1, 10.4), (x1, 8.6)]; oda = [kapi_hatti(q) for q in oda_plani(b) + [mutfak_yeri(b)] if q[3] in (0, 180) and q[4] == "kat"]
    koridor(o, P, oda, (0,) if b == "D" else (2,), [(SERIT_X[b], 10.4, .96, 2.12)], [(x0, 8.6, x1, 10.4, "x")]); u, dn = (x0, 0) if b == "B" else (x1, 180); yangin_kapisi(o, u, 9.5, dn); o.yangintupu(u + (.18 if b == "B" else -.18), 8.8)
    for i in range(3): X = x0 + (x1 - x0) * (i + .7) / 3.4; Q.cikis(o, X, 9.5, 2.46, 0)
    sx = SERIT_X[b]; yk(o, (sx, 10.385, 2.36), (.5, .03, .14), "0f8a4a", r=.004); Q.yazi(o, "MERDİVEN", sx, 10.368, 2.36, .06, "f6f5f2", don=-90); o.yangintupu(sx + .75, 10.28); yangin_dolabi(o, sx + 1.25, 10.4, -90); m = mutfak_yeri(b); hx, hy, _ = kapi_hatti(m); yk(o, (hx + NW / 2 + .24, hy - .012, 1.62), (.34, .024, .15), CEVIZ, "ahsap", .004); Q.yazi(o, "MUTFAK", hx + NW / 2 + .24, hy - .026, 1.62, .055, "f6f1e6", don=-90)


def bacak_koridoru(o, b, zemin):
    """Bacak koridoru. zemin: iç yanda oda yerine servis kapıları (yönetim, depo) ve doğu bacağında iki çamaşırhane kapısı var."""
    x0, x1 = BK[b]; y0, y1 = -17.6, .3; P = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]; oda = [kapi_hatti(q) for q in oda_plani(b) if q[3] in (90, -90) and (q[4] == "kat" or not zemin)]; oda = [k for k in oda if k[1] < 0]
    delik = [(15.25, y + dx, .94, 2.12) for y, dx in CAMASIR_Y] if zemin and b == "D" else []; koridor(o, P, oda, (1,), delik, [(x0, y0, x1, y1, "y")], guc=85); yangin_kapisi(o, (x0 + x1) / 2, y0, 90); ic, dn = (x1, 180) if b == "B" else (x0, 0); o.yangintupu(x0 + .2, y0 + .25)
    if zemin:
        for y, ad in (((-2.2, "YÖNETİM"), (-6.0, "KIRTASİYE"), (-9.8, "DEPO"), (-13.6, "TEKNİK ODA")) if b == "B" else ((-14.3, "TEMİZLİK"),)): servis_kapisi(o, ic, y, dn, ad)
        for y, dx in CAMASIR_Y if b == "D" else (): yk(o, (x0 + .012, y + dx - .76, 1.62), (.024, .4, .15), CEVIZ, "ahsap", .004); Q.yazi(o, "ÇAMAŞIRHANE", x0 + .026, y + dx - .76, 1.62, .036, "f6f1e6")
    Q.cikis(o, (x0 + x1) / 2, -8.5, 2.46, 90)
CAMASIR_Y = [(-3.35, -1.6), (-9.35, -1.6)]                  # doğu bacağının zemininde iki çamaşırhanenin ekseni; kapı parçada x = -1.6, dönüş 90
for b_ in "BD": PARCA["KOR_" + b_] = ((lambda b: lambda o: kanat_koridoru(o, b))(b_), {}); PARCA["BACAK_" + b_] = ((lambda b: lambda o: bacak_koridoru(o, b, False))(b_), {}); PARCA["BACAK0_" + b_] = ((lambda b: lambda o: bacak_koridoru(o, b, True))(b_), {})


def as_on(o, blok):
    """Asansör önü: paslanmaz kasa, çağırma düğmesi kutusu, kat göstergesi (rakamlar oyunda yazılır)."""
    for x, y, don in ASANSOR[blok]:
        with o.yer(x, y, 0, 90 + don):
            [yk(o, (.018, a * .59, 1.1), (.036, .16, 2.24), "c3c7cb", "metal", .008, "XyYZ") for a in (-1, 1)]; yk(o, (.018, 0, 2.2), (.036, 1.34, .16), "c3c7cb", "metal", .008, "XyYzZ"); yk(o, (.02, 0, 2.42), (.04, .36, .16), "141417", r=.008, yuz="XyYzZ"); yk(o, (.01, -.86, 1.15), (.02, .11, .22), "c3c7cb", "metal", .006, "XyYzZ"); o.kutu((-.06, 0, .004), (.2, 1.02, .008), "8e9299", "metal", yuz="Z")


def cekirdek(o, b):
    """Üst katlarda asansör holü, çekirdek merdiveni, köprü kapısı ve bacak koridorunun başı."""
    oda = [kapi_hatti(q) for q in oda_plani(b) if q[4] == "ust"]; oda = [k for k in oda if k[1] > .7]; as_ = [(x, y, 1.02, 2.12) for x, y, _ in ASANSOR[b]]; mx = CEKIRDEK[b]; c0, c1 = BK[b]
    if b == "B":
        P = [(-15.7, 8.6), (-15.7, 10.4), (-15.45, 10.4), (-15.45, 18.35), (-11.35, 18.35), (-11.35, 11.9), (3.3, 11.9), (3.3, 8.6), (c1, 8.6), (c1, .3), (c0, .3), (c0, 8.6)]; acik, kop = (0, 9), (3.3, 10.25, 2.5, 2.4); R = [(-15.7, 8.6, 3.3, 10.4, "x"), (-11.35, 10.4, 3.3, 11.9, "x"), (-15.45, 10.4, -11.35, 18.35, "y"), (c0, .3, c1, 8.6, "y")]; hx, sag = -15.1, 0; sv = [(-3.6, "ELEKTRİK"), (-1.4, "SU"), (1.2, "ARŞİV")]; px = (-6.6 + 3.3) / 2
    else:
        P = [(6.5, 8.6), (6.5, 11.9), (19.75, 11.9), (19.75, 18.35), (23.9, 18.35), (23.9, 10.4), (24, 10.4), (24, 8.6), (c1, 8.6), (c1, .3), (c0, .3), (c0, 8.6)]; acik, kop = (6, 9), (6.5, 10.25, 2.5, 2.4); R = [(6.5, 8.6, 24, 10.4, "x"), (6.5, 10.4, 19.75, 11.9, "x"), (19.75, 10.4, 23.9, 18.35, "y"), (c0, .3, c1, 8.6, "y")]; hx, sag = 23.5, 1; sv = [(13.6, "ELEKTRİK"), (11.4, "SU"), (8.6, "ARŞİV")]
    koridor(o, P, oda, acik, as_ + [(mx, 8.6, .96, 2.12), kop], R); as_on(o, b); [servis_kapisi(o, x, 8.6, 90, ad) for x, ad in sv]
    for y in (13.2, 15.6):   # asansör holünde oturma
        Q.koltuk(o, hx + (.12 if not sag else -.12), y, 1.7, 180 if sag else 0, Q.MURDUM, "hali", 2, h=.76, der=.78)
    d = -1 if sag else 1; xs = hx + d * 1.35; yk(o, (xs, 14.4, .4), (.55, .9, .035), MESE, "ahsap", .01); [o.boru((xs + a * .2, 14.4 + c * .36, 0), (xs + a * .18, 14.4 + c * .33, .39), .014, "3a3c42", "metal", 6) for a in (-1, 1) for c in (-1, 1)]; o.kutukati((xs, 14.4, .2), (.5, .85, .42)); Q.kitaplar(o, xs - .05, 14.3, .418, 3, o.r, 30, True)
    with o.yer(hx + d * -.35, 14.4, 0, 180 if sag else 0): o.cerceve(0, 0, 1.6, 1.1, .75, 0, tip="manzara"); 
    o.bitki(hx + d * .1, 11.4, 0, 1.6, "f1efe9", kap=.42); o.bitki(hx + d * .1, 17.5, 0, 1.9, "f1efe9", kap=.42); o.bitki(2.6 if b == "B" else 7.2, 11.3, 0, 1.5, "f1efe9", kap=.42)
    Q.cikis(o, mx, 8.85, 2.46, 90); o.yangintupu(mx + .78, 8.78); yk(o, (mx, 8.612, 2.34), (.5, .024, .14), "0f8a4a", r=.004); Q.yazi(o, "MERDİVEN", mx, 8.626, 2.34, .06, "f6f5f2", don=90); yangin_dolabi(o, mx + (1.4 if b == "D" else -1.35), 8.6, 90); o.panooglan(-1.75 if b == "B" else 10.85, 11.9, 1.6, 1.3, .85, -90)
for b_ in "BD": PARCA["CEK_" + b_] = ((lambda b: lambda o: cekirdek(o, b))(b_), {})


@parca("TIPA")
def _(o):
    """Köprü olmayan katlarda köprü boşluğunu kapatan duvar (yüzü +x, köken boşluğun ortası)."""
    o.dv((0, -1.29), (0, 1.29), [(0, .06, "1b1b1e", "smermer"), (.06, 1.02, "b4b6b8", "bmermer"), (1.02, 1.09, "1b1b1e", "smermer"), (1.09, 2.5, KDU, "duz")], der=0); o.cerceve(.0, 0, 1.6, 1.5, .8, 0, "kahve"); o.lamba(1.2, 0, 2.5, 40, (1, .95, .87), .4)


@parca("KOPRU")
def _(o):
    """İki blok arasındaki cam köprü (bina ekseninde)."""
    x0, x1, y0, y1 = 3.3, 6.5, 8.75, 12.85; h = 2.72; karoyer(o, x0, y0, x1, y1, "b9b9b8"); o.tavan(x0, y0, x1, y1, h); [Q.spot(o, 4.9, y, h, 26) for y in (9.8, 11.8)]
    for y, yn in ((y0, 0), (y1, 180)):
        with o.yer(4.9, y, 0, yn): [yk(o, (x, 0, h / 2), (.06, .1, h), "3a3c42", r=.008) for x in (-1.53, -.53, .53, 1.53)]; [yk(o, (0, 0, z), (3.1, .1, .06), "3a3c42", r=.008) for z in (.04, 1.35, h - .03)]; o.boru((-1.5, .16, 1.0), (1.5, .16, 1.0), .025, "c3c7cb", "metal", 8); [o.boru((x, .02, 1.0), (x, .16, 1.0), .012, "c3c7cb", "metal", 5) for x in (-1.06, 0, 1.06)]; o.engel((-1.6, 0), (1.6, 0), 0, h, .2)
        o.lamba(4.9, y + (.1 if yn == 0 else -.1), 1.4, 60, (.9, .95, 1), 2.4, "AREA", (0, 1 if yn == 0 else -1, -.1), 3.0)
    for x, yn in ((x0 + .1, 1), (x1 - .1, -1)):   # duvarların köprüye bakan yanı: ortası geçit
        P = ((x, 8.6), (x, 13.0)) if yn > 0 else ((x, 13.0), (x, 8.6)); o.dv(*P, [(0, h, "e9e8e4", "duz")], [kapi(1.65 if yn > 0 else 2.75, 2.5, 2.4)], der=.2, pervaz=None)


# ================================================================ merdiven evleri: kapı y = 0'da
MB = 9                                                       # kol başına basamak
def merdiven_kat(o, tip, w, d, MY0, cam):
    """w yarım genişlik, d derinlik, MY0 ilk basamak, cam: dipte dışarıya bakan cam şerit (kanat merdiveni); yoksa kapalı çekirdek merdiveni."""
    h = KH; MY1 = MY0 + 2.7; k = [(0, 1.0, "d5d2ca", "duz"), (1.0, h, "eceae4", "duz")]; ust = tip == "son"; g = .43 if w > 1.9 else .16; kg = w - g
    o.cevre([(-w, 0), (-w, d), (w, d), (w, 0)], k, {1: [dict(pencere(w, 1.7, 0, h))] if cam else [], 3: [kapi(w, .96, 2.12)]}, der=.05, pervaz=None)
    if cam:
        with o.yer(0, d + .06): [yk(o, (x, 0, h / 2), (.06, .08, h), "3a3c42", r=.008, yuz="xXyY") for x in (-.85, 0, .85)]; [yk(o, (0, 0, z), (1.7, .08, .06), "3a3c42", r=.008) for z in (.03, 1.02, 1.55)]
        o.engel((-.9, d + .05), (.9, d + .05), 0, h); o.lamba(0, d - .05, 1.5, 80, (.9, .95, 1), 2.6, "AREA", (0, -1, -.15), 1.7); o.boru((-.85, d - .06, 1.0), (.85, d - .06, 1.0), .02, "c3c7cb", "metal", 8)
    karoyer(o, -w, -.15, w, MY0, "a9a8a5", kati=False); o.kutukati((0, (MY0 - .16) / 2, -.09), (2 * w, MY0 + .16, .18)); o.kutu((0, MY0 - .01, -.1), (2 * w, .02, .2), "a5a7aa", yuz="Y"); o.tavan(-w, -.15, w, MY0, h - .2, "eceae4", kati=False) if not ust else o.tavan(-w, 0, w, d, h - .25, "eceae4")
    if not ust:
        r = h / 2 / MB; t = (MY1 - MY0) / MB
        for x0, x1, ters in ((g - .03, w, False), (-w, .03 - g, True)):
            for i in range(MB):
                y = MY0 + t * (i + .5) if not ters else MY1 - t * (i + .5); z = r * (i + 1) + (h / 2 if ters else 0); s_ = -1 if not ters else 1; yk(o, ((x0 + x1) / 2, y + s_ * .012, z - .018), (x1 - x0, t + .03, .036), "c4c3c0", "bmermer", .008, "xXyYz" if False else "xXyYzZ", .9); o.kutu(((x0 + x1) / 2, y + s_ * (t / 2 - .02), z + .001), (x1 - x0 - .06, .028, .004), "3a3c42", yuz="Z")   # basamak burnunda kaydırmaz şerit
                yy = y + s_ * t / 2; o.duzlem((x0, yy, z - r), (x1 - x0, 0, 0), (0, 0, r - .04), "a5a7aa", gen=.9) if s_ < 0 else o.duzlem((x1, yy, z - r), (x0 - x1, 0, 0), (0, 0, r - .04), "a5a7aa", gen=.9)
            a, b = (MY0, MY1) if not ters else (MY1, MY0); z0, z1 = (0, h / 2) if not ters else (h / 2, h); al = [(x0, a, z0 - .16), (x1, a, z0 - .16), (x1, b, z1 - .16), (x0, b, z1 - .16)]; o.yuz(al if ters else al[::-1], "e4e2dc")
            for X, yn in ((x0, -1), (x1, 1)): q = [(X, a, z0 - .16), (X, b, z1 - .16), (X, b, z1), (X, a, z0 + r)]; o.yuz(q if (yn > 0) == (b > a) else q[::-1], "d6d4ce")
            Lk = math.hypot(b - a, z1 - z0); e = math.atan2(z1 - z0, abs(b - a)); o.kati.append((Matrix.Translation(((x0 + x1) / 2, (a + b) / 2, (z0 + z1) / 2 + .02)) @ Matrix.Rotation(e if b > a else -e, 4, "X"), (0, 0, -.08), (x1 - x0, Lk + .1, .16)))
            X = g if not ters else -g   # orta boşluk korkuluğu
            o.boru((X, a, z0 + 1.0), (X, b, z1 + 1.0), .026, "8a5a34", "ahsap", 8); [o.boru((X, a + (b - a) * j / 9, z0 + (z1 - z0) * j / 9 + .05), (X, a + (b - a) * j / 9, z0 + (z1 - z0) * j / 9 + 1.0), .011, "c3c7cb", "metal", 5) for j in range(10)]; XD = w - .06 if not ters else .06 - w; o.boru((XD, a, z0 + .95), (XD, b, z1 + .95), .02, "8a5a34", "ahsap", 7)
            o.kati.append((Matrix.Translation((X, (a + b) / 2, (z0 + z1) / 2 + .55)) @ Matrix.Rotation(e if b > a else -e, 4, "X"), (0, 0, 0), (.05, Lk, .95)))
        karoyer(o, -w, MY1, w, d, "a9a8a5", h / 2, False); o.kutukati((0, (MY1 + d) / 2, h / 2 - .09), (2 * w, d - MY1, .18)); o.tavan(-w, MY1, w, d, h / 2 - .18, "e4e2dc", kati=False); o.kutu((0, MY1 + .01, h / 2 - .09), (2 * w, .02, .18), "a5a7aa", yuz="y"); o.boru((-g, MY1 + .02, h / 2 + 1.0), (g, MY1 + .02, h / 2 + 1.0), .026, "8a5a34", "ahsap", 8); n = max(1, round(g / .15)); [o.boru((-g + 2 * g * i / (2 * n), MY1 + .02, h / 2), (-g + 2 * g * i / (2 * n), MY1 + .02, h / 2 + 1.0), .011, "c3c7cb", "metal", 5) for i in range(1, 2 * n)]; o.engel((-g, MY1 + .02), (g, MY1 + .02), h / 2, h / 2 + 1.05, .06)
    if ust: o.boru((g, MY0, 1.0), (w, MY0, 1.0), .026, "8a5a34", "ahsap", 8); [o.boru((g + kg * i / 8, MY0, 0), (g + kg * i / 8, MY0, 1.0), .011, "c3c7cb", "metal", 5) for i in range(9)]; o.engel((g, MY0), (w, MY0), 0, 1.1, .06)
    o.boru((-g, MY0, 1.0), (g, MY0, 1.0), .026, "8a5a34", "ahsap", 8); o.engel((-g, MY0), (g, MY0), 0, 1.05, .06); zt = h - .2 if not ust else h - .25
    ledpanel(o, 0, .75, zt, 34, .9, .22); o.lamba(0, d - 1.0, h / 2 - .3 if not ust else h - .4, 50, (1, .96, .9), .6); not ust and o.lamba(0, d - .9, h - .15, 55, (1, .96, .9), .7)
    [yk(o, (s * .53, .014, 1.08), (.1, .028, 2.2), "8e9299", "metal", .006, "xXYz") for s in (-1, 1)]; yk(o, (0, .014, 2.17), (1.16, .028, .1), "8e9299", "metal", .006, "xXYzZ"); not ust and yk(o, (0, MY1 + 1.0, h / 2 - .2), (.9, .22, .04), (1, .985, .95), "isik", .004, "z", isik=1.2); Q.cikis(o, 0, .06, 2.4, 90) if zt > 2.5 else None; yk(o, (-w + .012, .75, 1.4), (.024, .3, .42), "f6f4ee", r=.003)
MERD = dict(MERD=("ara", 2.1, 6.4, 1.5, False), MERD_SON=("son", 2.1, 6.4, 1.5, False), MERD_K=("ara", 1.63, 7.9, 2.0, True), MERD_K_SON=("son", 1.63, 7.9, 2.0, True))
for k_, v_ in MERD.items(): PARCA[k_] = ((lambda v: lambda o: merdiven_kat(o, *v))(v_), {})


# ================================================================ asansör kabini: ağzı +y'de, köken eşiğin ortası (duvar hattı y = 0)
@parca("KABIN")
def _(o):
    """Panoramik kabin: arka duvarı koyu renkli cam, iki yanı paslanmaz; kapılar kapalıyken dışarısı görünmediği için cam saydam değil."""
    w, d, h = .8, 1.75, 2.35; k = [(0, .1, "3a3c42", "duz"), (.1, h, "c3c7cb", "metal")]; o.dv((-w, -d), (-w, -.12), k, der=0, pervaz=None); o.dv((w, -d), (-w, -d), [(0, .1, "3a3c42", "duz"), (.1, h, "2f4f5e", "cam")], der=0, pervaz=None); o.dv((w, -.12), (w, -d), k, der=0, pervaz=None)
    o.dv((-w, -.12), (w, -.12), [(0, h, "b9bcc0", "metal")], [kapi(w, 1.0, 2.1)], der=.12, pervaz=None); o.zemin(-w, -d, w, .16, "4c4f55", "smermer"); o.tavan(-w, -d, w, 0, h, "e9eaec"); yk(o, (0, -d / 2 - .05, h - .02), (1.1, 1.1, .03), "f6f6f4", r=.008, yuz="xXyYz"); o.duzlem((-.5, .45 - d / 2 - .0, h - .037), (1.0, 0, 0), (0, -1.0, 0), (1, .97, .92), "isik", 1, 1.3); o.lamba(0, -d / 2, h - .1, 38, (1, .97, .92), .9, "AREA")
    [yk(o, (x, -d + .02, h / 2), (.05, .04, h), "8e9299", "metal", .008, "xXY") for x in (-w + .025, 0, w - .025)]; yk(o, (0, -d + .02, 1.15), (2 * w, .035, .05), "8e9299", "metal", .008, "YzZ")
    for x in (-w, w): o.boru((x * .92, -d + .12, .92), (x * .92, -.35, .92), .019, "c3c7cb", "metal", 8); [o.boru((x, y, .92), (x * .92, y, .92), .01, "8e9299", "metal", 5) for y in (-d + .3, -.5)]
    o.boru((-w + .1, -d + .07, .92), (w - .1, -d + .07, .92), .019, "c3c7cb", "metal", 8)
    with o.yer(w, -.52, 1.25, 180): yk(o, (.01, 0, 0), (.02, .26, .74), "d5d8da", "metal", .006, "XyYzZ"); o.kutu((.022, 0, .29), (.006, .18, .1), "141417", yuz="X")
@parca("AS_KANAT", sabit=.55)
def _(o): yk(o, (.28, 0, 1.095), (.56, .035, 2.19), "c3c7cb", "metal", .006, gen=1); [o.kutu((.28, s * .018, 1.095), (.004, .002, 2.1), "8e9299", yuz="yY", gen=3) for s in (-1, 1)]
@parca("DUGME", sabit=.9)
def _(o): o.silindir(0, 0, 0, .012, .026, "eceef0", n=16)     # yüzü +z; oyunda döndürülür


@parca("KANAT", sabit=.7)
def _(o):
    """Oda kapısı: doğal meşe, kenarda iki dikey, ortada dört yatay derz, kart okuyuculu paslanmaz kol (tez ve oda fotoğrafları)."""
    en, h, kal = .93, 2.112, .045; yk(o, (en / 2, 0, h / 2 + .005), (en - .006, kal, h - .01), KASA, "ahsap", .004, gen=4, dik=True)
    for t in (-1, 1):
        y = t * kal / 2; [o.kutu((x, y + t * .0006, h / 2 + .005), (.005, .001, h - .02), "7d6a4b", yuz="yY", gen=4) for x in (.13, en - .17)]; [o.kutu(((.13 + en - .17) / 2, y + t * .0006, .42 * i + .02), (en - .30, .001, .005), "7d6a4b", yuz="yY", gen=4) for i in range(1, 5)]
        yk(o, (en - .075, y + t * .006, 1.04), (.066, .012, .25), "b9bcc0", "metal", .005, gen=4); o.boru((en - .075, y, 1.08), (en - .075, y + t * .055, 1.08), .011, KROM, "metal", 8); o.boru((en - .075, y + t * .055, 1.08), (en - .2, y + t * .055, 1.075), .0105, KROM, "metal", 8); o.silindir(0, 0, 0, 0, 0, KROM) if False else yk(o, (en - .075, y + t * .0125, .98), (.02, .004, .03), "2d2f34", r=.001, gen=4)
        yk(o, (en / 2, y + t * .001, 1.52), (.04, .008, .04), KROM, "metal", .004, gen=4)
@parca("KANAT_Y", sabit=.62)
def _(o): kanat(o, .95, 2.112, "9a9da1", "duz", .05, "yangin")
@parca("KANAT_CAM", sabit=.7)
def _(o): camkanat(o, .98, 2.32, "ac9d86", "metal")
@parca("DONER", sabit=.7)
def _(o):
    """Döner kapının dört kanadı (merkez z ekseni), şampanya alüminyum çerçeve."""
    for a in range(4):
        with o.yer(0, 0, 0, 90 * a): [o.kutu(c, b, "ac9d86", "metal", gen=4) for c, b in (((.62, 0, .06), (1.16, .05, .12)), ((.62, 0, 2.28), (1.16, .05, .08)), ((1.18, 0, 1.17), (.05, .05, 2.3)), ((.06, 0, 1.17), (.06, .06, 2.3)))]; o.cam([(.09, 0, .12), (1.155, 0, .12), (1.155, 0, 2.24), (.09, 0, 2.24)]); o.boru((.35, .06, 1.05), (1.0, .06, 1.05), .015, "c3c7cb", "metal", 6)


import prime_lobi; PARCA["LOBI"] = (prime_lobi.lobi, dict(h=prime_lobi.H))


# ---------------------------------------------------------------- kat rakamları: her kat için ayrı parça
def rakamlar(o, kat):
    for blok in "BD":
        for n, q in enumerate(oda_plani(blok), 1):
            if q[4] == "ust" and not kat: continue
            x, y, don = levha_yeri(q)
            with o.yer(x, y, 1.62, don): yk(o, (.008, 0, 0), (.016, .27, .14), CEVIZ, "ahsap", .004, "XyYzZ"); Q.yazi(o, f"{'A' if blok == 'B' else 'B'}{kat}{n:02d}", .0168, 0, 0, .062, "f6f1e6")
        a, b, c = ASANSOR[blok]
        for x, y, don in (((a[0] + b[0]) / 2, a[1], 270), (c[0] + 1.35 * (1 if blok == "B" else -1) * .72, 8.6, 90)):
            with o.yer(x, y, 0, don): yk(o, (.01, 0, 1.75), (.02, .3, .34), CEVIZ, "ahsap", .005, "XyYzZ"); Q.yazi(o, str(kat) if kat else "L", .021, 0, 1.75, .2, "f6f1e6")
for k_ in range(KAT): PARCA[f"KAT_{k_}"] = ((lambda k: lambda o: rakamlar(o, k))(k_), dict(sabit=.75))


# ================================================================ yerleşim (Unity okur): bina ekseninde metre ve derece
def bina_yeri(kod):
    """kampus: bolge_yurtlar.eksen ile aynı köken ve açı."""
    d = json.load(open(os.path.join(D, "..", "kampus", "kampus_binalar.json"), encoding="utf8")); d = d if isinstance(d, list) else d.get("binalar", list(d.values())); P = next(b for b in d if kod in (b["kod"], b["osm"]))["dis"]; n = len(P)
    x, y = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; a = max((round(math.dist(p, q), 2), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))) for p, q in zip(P, P[1:]))[1] % 90; return [x, y, a]


# yürüme denemesinin izlediği yol (parça ekseninde): oyuncu 0,8 m genişliğinde
_c = lambda w: [(w - 1.17, .7), (w - 1.1, 1.15), (w - 2.15, 1.15), (w - 1.1, 1.15), (w - 1.08, 2.0), (w - 1.1, 4.1), (w - 1.1, 6.2)]
YOL = dict(CIFT_A=_c(W), CIFT_C=_c(WD), TEK=[(-.69, .7), (-.72, 1.02), (.45, 1.02), (-.72, 1.02), (-.95, 2.4), (-1.0, 5.05)], DAIRE=[(2.34, .75), (1.95, 1.4), (-.55, 1.4), (-.58, 2.93), (-1.06, 2.95), (-1.06, 5.6), (-1.06, 2.93), (-2.42, 2.93), (-2.42, 1.9), (-2.4, 1.3), (-2.42, 1.9), (-2.42, 2.93), (-.58, 2.93), (-.55, 1.4), (1.95, 1.4), (2.0, 3.3), (2.45, 3.9), (2.495, 5.6)],
           MUTFAK=[(-.35, .7), (.15, 1.4), (.15, 4.6), (.75, 6.2)], CAMASIR=[(-1.6, .7), (-1.5, 3.9), (1.5, 3.9)])
YOL["CIFT_B"] = YOL["CIFT_A"]; YOL["CIFT_D"] = [(-x, y) for x, y in YOL["CIFT_C"]]; YOL["DAIRE_A"] = [(-x, y) for x, y in YOL["DAIRE"]]


def yerlesim():
    p, kp = [], []
    def ekle(ad, x=0, y=0, z=0, don=0, grup="kat", tur="koridor", alan=None, isim=None): p.append(dict(parca=ad, ad=isim or ad, x=x, y=y, z=z, don=don, grup=grup, tur=tur, alan=alan or [])); return len(p) - 1
    def oda_ekle(m, x, y, don, grup, isim, yazi, dx, w, der, z=0):
        C = [yerel_nokta(x, y, don, u, v) for u, v in ((-w - .1, -.16), (w + .1, der + .2))]; i = ekle(m, x, y, z, don, grup, "oda", [min(C[0][0], C[1][0]), min(C[0][1], C[1][1]), max(C[0][0], C[1][0]), max(C[0][1], C[1][1])], isim)
        kx, ky = yerel_nokta(x, y, don, dx - .465, -.075); kp.append(dict(model="KANAT", x=kx, y=ky, z=z, don=don, en=.93, boy=2.11, grup=grup, oda=i, yazi=yazi))
    ekle("LOBI", grup="sabit", tur="lobi", alan=[-15.7, -14.0, 24, 20.4], z=F0)
    for b, ko, ba in (("B", [-58.3, 7.4, -15.7, 18.7], [-7.5, -17.8, -5.5, .3]), ("D", [24, 7.4, 69.5, 18.7], [15.15, -17.8, 16.95, .3])):
        ekle("KOR_" + b, alan=ko); ekle("BACAK_" + b, grup="ust", alan=ba); ekle("BACAK0_" + b, z=F0, grup="sabit", alan=ba); ekle("CEK_" + b, grup="ust", alan=[-15.7, .3, 3.3, 18.5] if b == "B" else [6.5, .3, 24, 18.5])
        for n, (m, x, y, don, g, _) in enumerate(oda_plani(b), 1): oda_ekle(m, x, y, don, g, f"Oda {b}{n:02d}", "Oda kapısı", KAPI_X[m], YARIM[m], L)
        m, x, y, don, g, _ = mutfak_yeri(b); oda_ekle(m, x, y, don, g, "Mutfak " + b, "Ortak mutfak", KAPI_X[m], YARIM[m], L)
        for tip, mx, my, don, w, d in (("MERD", CEKIRDEK[b], 8.45, 180, 2.1, 6.4), ("MERD_K", SERIT_X[b], 10.55, 0, 1.63, 7.9)):
            C = [yerel_nokta(mx, my, don, u, v) for u, v in ((-w - .1, -.1), (w + .1, d + .1))]; alan = [min(C[0][0], C[1][0]), min(C[0][1], C[1][1]), max(C[0][0], C[1][0]), max(C[0][1], C[1][1])]; kx, ky = yerel_nokta(mx, my, don, -.475, -.07)
            for k in range(KAT): ekle(tip if k < KAT - 1 else tip + "_SON", mx, my, F0 + KH * k, don, "sabit", "merdiven", alan, f"Merdiven {b}{tip[5:]}{k}"); kp.append(dict(model="KANAT_Y", x=kx, y=ky, z=F0 + KH * k, don=don, en=.95, boy=2.11, grup="sabit", oda=-1, kat=k, yazi="Merdiven kapısı"))
    for i, (y, dx) in enumerate(CAMASIR_Y, 1): oda_ekle("CAMASIR", 15.1, y, 90, "sabit", f"Çamaşırhane {i}", "Çamaşırhane", dx, 2.9, 5.3, F0)
    for x, don, b in ((3.3, 180, "B"), (6.5, 0, "D")): ekle("TIPA", x, 10.25, 0, don, "tipa", "koridor", [-15.7, .3, 24, 15.3], "Tıpa " + b)
    for k in PO.KOPRU: ekle("KOPRU", 0, 0, F0 + KH * k, 0, "sabit", "kopru", [3.2, 8.6, 6.6, 13], f"Köprü {k}")
    for k in range(KAT): ekle(f"KAT_{k}", grup="rakam", tur="rakam", alan=[k])
    ass = [dict(x=x, y=y, blok=b, kat=0, don=don) for b in "BD" for x, y, don in ASANSOR[b]]; kp += prime_lobi.KAPILAR
    return dict(yol={k: [v for q in L_ for v in q] for k, L_ in YOL.items()}, ad="Prime Living", kod="PRIMELIVINGDORM", yer=bina_yeri("PRIMELIVINGDORM"), tasinir=True, f0=F0, kh=KH, kat=KAT, kopru=list(PO.KOPRU), alan=[-58.4, -17.9, 69.6, 22.1], parca=p, kapi=kp, asansor=ass, doner=[dict(x=x, y=y, z=F0, r=prime_lobi.DR) for x, y in prime_lobi.DONER])
