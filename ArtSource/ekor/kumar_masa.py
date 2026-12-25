"""Kumarhanenin masaları ve VIP odası. Masa ekseni: krupiye +x'te durur, oyuncular -x'ten +x'e bakar.
Kumaşın ölçüleri Unity'de de var (Features/Kumarhane/Scripts/MasaYeri.cs): bakılan yerin hangi bahis olduğu oradan bulunur, ikisi birlikte değişmeli.
ESYA: ışığı pişmeyen, oyunda hareket eden parçalar (rulet çarkı, çipler, gizli kapı)."""
from ekor_kit import *
import contextlib
KIR, KOYU, ALT, KREM, GECE, PET = "7a1420", "3c0c14", "c08a35", "ead9b4", "10202c", "0f4a48"
AMP = (1, .8, .48); CUHA, CEVIZ, DERI = "17633f", "4a2416", "1f1614"; YF = "GOTHICB.TTF"
CARK = (0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26); KIRMIZI = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
MH = .92                                                       # masa üstü
YER21 = [(.35 + 1.42 * math.cos(math.radians(a)), 1.42 * math.sin(math.radians(a)), a + 180) for a in (118, 160, 200, 242)]
YERRULET = [(-1.0, y, 0) for y in (.55, -.05, -.65, -1.25)]
POK = dict(a=1.42, b=.78)                                       # oval masa: y ve x yarı ekseni
YERPOKER = [(.98, .92, 218), (.12, 1.88, 274), (-1.2, .66, -12), (-1.2, -.66, 12), (.12, -1.88, 86), (.98, -.92, 142)]
RK = dict(a=.118, b=.135, x0=.37, y0=.42, duz=.12, dis=.17, yc=.98)  # rulet kumaşı


@contextlib.contextmanager
def yatik(o, x, y, z, don=0):
    """İçine yazılan yazı masaya yatar; -x'teki oyuncu düz okur."""
    with o.yer(x, y, z, don): o.y.append(o.y[-1] @ Matrix(((0, 0, 1, 0), (0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))); yield; o.y.pop()


def tabure(o, x, y, don, h=.66):
    with o.yer(x, y, 0, don):
        o.silindir(0, 0, 0, .03, .21, ALT, "metal", 14); o.silindir(0, 0, .03, h - .08, .03, ALT, "metal", 8, ust=False); o.sd(.15, 0, 360, .25, .27, ALT, "metal", False, .2); o.silindir(0, 0, h - .09, h - .06, .18, ALT, "metal", 16, alt=True); o.silindir(0, 0, h - .06, h, .2, KIR, "duz", 16, .185)
        o.kutu((-.2, 0, h + .2), (.05, .34, .26), KIR, "kapitone", gen=.4); [o.boru((-.15, t * .12, h - .07), (-.2, t * .12, h + .1), .012, ALT, "metal", 4) for t in (-1, 1)]; o.kati.append((o.y[-1].copy(), (0, 0, h / 2), (.34, .34, h)))
    o.otur.append((o.y[-1] @ Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(don), 4, "Z"), (0, 0, h), (.5, .5, .5), 0))


def tabla(o, P, z, ust, kenar, kal=.07, govde=None):
    """Dış hattı P (saat yönünün tersine) olan masa üstü: çuha, yastıklı kenar, etek."""
    c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); ic = [(c[0] + (x - c[0]) * .9, c[1] + (y - c[1]) * .92) for x, y in P]; n = len(P)
    for i in range(n):
        a, b, u, w = P[i], P[(i + 1) % n], ic[i], ic[(i + 1) % n]
        for k in range(3): f = lambda p, t: (c[0] + (p[0] - c[0]) * t, c[1] + (p[1] - c[1]) * t, z); q = [f(u, k / 3), f(u, (k + 1) / 3), f(w, (k + 1) / 3), f(w, k / 3)]; q = q[1:] if k == 0 else q; o.yuz(q, ust, "hali", [(p[0], p[1]) for p in q])
        m = lambda p, q_, h: ((p[0] + q_[0]) / 2, (p[1] + q_[1]) / 2, h); o.yuz([(*u, z), m(a, u, z + .028), m(b, w, z + .028), (*w, z)][::1], kenar, "lake"); o.yuz([m(a, u, z + .028), (*a, z), (*b, z), m(b, w, z + .028)], kenar, "lake"); o.yuz([(*a, z - kal), (*b, z - kal), (*b, z), (*a, z)], kenar, "lake")
        if govde: e = lambda p, h, t: (c[0] + (p[0] - c[0]) * t, c[1] + (p[1] - c[1]) * t, h); o.yuz([e(a, z - kal - .16, .93), e(b, z - kal - .16, .93), (*b, z - kal), (*a, z - kal)], govde, "lambri"); o.yuz([e(a, z - kal - .16, .93), e(b, z - kal - .16, .93), e(b, z - kal - .16, .3), e(a, z - kal - .16, .3)][::-1], "1a1212")


def cizgi(o, x0, y0, x1, y1, z, w=.006, renk="f0e6c8"):
    L = math.dist((x0, y0), (x1, y1)); nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2; o.yuz([(x0 - nx, y0 - ny, z), (x1 - nx, y1 - ny, z), (x1 + nx, y1 + ny, z), (x0 + nx, y0 + ny, z)], renk)


def pulluk(o, x, y, z, en=.62):
    """Krupiyenin önündeki çip rafı."""
    o.kutu((x, y, z + .008), (.17, en, .016), "17171a", "lake", gen=.5); n = 8
    for i in range(n): c = ("e8e2d2", "b3221f", "20242c", "7a2f8a")[i * 4 // n]; yb = y - en / 2 + en * (i + .5) / n; o.boru((x - .07, yb, z + .03), (x + .07, yb, z + .03), .026, c, n=8); [o.boru((x - .07 + .035 * k, yb, z + .03), (x - .064 + .035 * k, yb, z + .03), .0268, ALT, n=8) for k in (0, 1, 2, 3, 4)]


def ayak(o, y, r=.3):
    with o.yer(0, y): o.silindir(0, 0, 0, .06, r, ALT, "metal", 18); o.silindir(0, 0, .06, .72, .15, KOYU, "lake", 14, .11, ust=False); [o.silindir(0, 0, z, z + .03, .15, ALT, "metal", 14, alt=True) for z in (.12, .62)]


def masa21(o):
    c = .35; P = [(c + .22, -1.06), (c + .22, 1.06)] + [(c + 1.06 * math.cos(math.radians(a)), 1.06 * math.sin(math.radians(a))) for a in range(90, 271, 12)]; tabla(o, P, MH, CUHA, CEVIZ, govde=KOYU); ayak(o, 0); [o.engel(p, q, 0, MH + .02, .08, .04) for p, q in zip(P[1::3], P[4::3] + [P[0]])]; o.kati.append((o.y[-1].copy(), (.2, 0, MH / 2), (.7, 1.5, MH)))
    z = MH + .002; o.kutu((c + .1, .74, MH + .07), (.18, .2, .14), "17171a", "lake", gen=.5); o.kutu((c + .02, .74, MH + .05), (.05, .11, .06), "f4f2ec", gen=1); pulluk(o, c + .1, -.18, MH, .78)
    with yatik(o, c - .33, 0, z): o.yazi("21  ÜÇE İKİ ÖDER", 0, 0, 0, .075, "e9c76a", 0, .001, 0, 1.15, font=I.font(YF))
    with yatik(o, c - .43, 0, z): o.yazi("Krupiye 17'de durur", 0, 0, 0, .04, "f0e6c8", 0, .001, 0, 1.1, font=I.font(YF))
    for x, y, d in YER21:
        a = math.degrees(math.atan2(y, x - c)); p = (c + .74 * math.cos(math.radians(a)), .74 * math.sin(math.radians(a)))
        with o.yer(*p): o.hk(.062, .07, 0, 360, z, None, "e9c76a", gen=.05, bol=20)
        tabure(o, x, y, d)


def rulet(o):
    x0, a, b = RK["x0"], RK["a"], RK["b"]; ys, yc = RK["y0"], RK["yc"]; P = [(.56, -1.42), (.56, 1.3), (.42, 1.5), (-.42, 1.5), (-.56, 1.3), (-.56, -1.42)]; tabla(o, P, MH, CUHA, CEVIZ, govde=KOYU); [ayak(o, y, .26) for y in (-.85, .85)]; o.kati.append((o.y[-1].copy(), (0, .04, MH / 2), (1.12, 2.92, MH)))
    z = MH + .002; X = lambda r: x0 - b * r; Y = lambda k: ys - a * k   # r: krupiyeden oyuncuya, k: sıfırdan uzağa
    def goz(xa, xb, ya, yb, renk, metin, boy, don=0):
        if renk: o.duzlem((xb + .004, yb + .004, z), (xa - xb - .008, 0, 0), (0, ya - yb - .008, 0), renk, gen=.4)
        with yatik(o, (xa + xb) / 2, (ya + yb) / 2, z + .002, don): o.yazi(metin, 0, 0, 0, boy, "f6efdc", 0, .001, 0, 1, font=I.font(YF))
    goz(X(0), X(3), Y(0), Y(1), "128a4a", "0", .08)
    for n in range(1, 37): k, r = (n - 1) // 3 + 1, 2 - (n - 1) % 3; goz(X(r), X(r + 1), Y(k), Y(k + 1), "b3161c" if n in KIRMIZI else "15151a", str(n), .058)
    for s_ in range(3): r = 2 - s_; goz(X(r), X(r + 1), Y(13), Y(14), None, "2:1", .04)
    d0, d1 = X(3), X(3) - RK["duz"]; e1 = d1 - RK["dis"]
    for i, m in enumerate(("1 - 12", "13 - 24", "25 - 36")): goz(d0, d1, Y(1 + 4 * i), Y(5 + 4 * i), None, m, .05)
    for k0, k1, c, m, by in ((1, 2, None, "1-18", .032), (2, 3, None, "ÇİFT", .034), (3, 7, "b3161c", "KIRMIZI", .075), (7, 11, "15151a", "SİYAH", .075), (11, 12, None, "TEK", .034), (12, 13, None, "19-36", .03)): goz(d1, e1, Y(k0), Y(k1), c, m, by)
    Z = z + .0015; [cizgi(o, X(r), Y(0 if r in (0, 3) else 1), X(r), Y(14), Z) for r in range(4)]; [cizgi(o, X(0), Y(k), X(3), Y(k), Z) for k in (0, 1, *range(2, 15))]; cizgi(o, d1, Y(1), d1, Y(13), Z); cizgi(o, e1, Y(1), e1, Y(13), Z); [cizgi(o, d0, Y(k), d1, Y(k), Z) for k in (1, 5, 9, 13)]; [cizgi(o, d1, Y(k), e1, Y(k), Z) for k in (1, 2, 3, 7, 11, 12, 13)]
    pulluk(o, .455, -.35, MH, .0 + .5)
    with o.yer(0, yc, MH):   # çarkın durduğu ahşap çanak
        o.sd(.475, 0, 360, 0, .1, CEVIZ, "lake", False, .2); o.hk(.44, .475, 0, 360, .1, None, ALT, "metal", gen=.1); o.hk(.372, .44, 0, 360, .035, .1, "6b3418", "lake", gen=.1); o.hk(0, .372, 0, 360, .006, None, "17171a", gen=.3)
        for i in range(8):
            with o.yer(.408 * math.cos(math.tau * i / 8), .408 * math.sin(math.tau * i / 8), .07, 45 * i): o.kutu((0, 0, 0), (.012, .04, .008), ALT, "metal", gen=1)
        o.kutu((0, 0, .05), (.01, .01, .01), "17171a"); o.kutukati((0, 0, .06), (.8, .8, .12))
    for x, y, d in YERRULET: tabure(o, x, y, d)


def poker(o):
    A, B_ = POK["a"], POK["b"]; P = [(B_ * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), A * math.copysign(abs(math.sin(t)) ** .8, math.sin(t))) for t in (math.tau * i / 36 for i in range(36))]; h = .76; tabla(o, P, h, "6d1220", DERI, .08, CEVIZ); [ayak(o, y, .3) for y in (-.6, .6)]; o.kati.append((o.y[-1].copy(), (0, 0, h / 2), (1.2, 2.5, h))); z = h + .002
    for i in range(36): p, q = [(x * .74, y * .8) for x, y in (P[i], P[(i + 1) % 36])]; cizgi(o, *p, *q, z, .008, "e9c76a")
    [cizgi(o, *a, *b, z + .001, .004, "e9c76a") for j in range(5) for xa, xb, ya, yb in ((-.075, .075, -.33 + .132 * j + .012, -.33 + .132 * (j + 1) - .012),) for a, b in (((xa, ya), (xb, ya)), ((xb, ya), (xb, yb)), ((xb, yb), (xa, yb)), ((xa, yb), (xa, ya)))]
    with yatik(o, -.27, 0, z): o.yaz("VISTA", 0, 0, 0, .1, "e9c76a", 0, 0, .001, BROAD, 1.3)
    pulluk(o, .6, 0, h, .5)
    for x, y, d in YERPOKER: o.koltuk4(x, y, d)


def bilardolambasi(o, z=1.72, ust=3.3):
    """Masanın üstüne sarkan üç yeşil camlı uzun lamba."""
    o.boru((0, -.95, z + .3), (0, .95, z + .3), .022, ALT, "metal", 8); [o.silindir(0, t * .95, z + .27, z + .33, .035, ALT, "metal", 10, alt=True) for t in (-1, 1)]; [o.boru((0, t * .5, z + .32), (0, t * .5, ust), .008, ALT, "metal", 4) for t in (-1, 1)]; o.silindir(0, 0, ust - .04, ust, .12, ALT, "metal", 14, alt=True)
    for y in (-.66, 0, .66):
        with o.yer(0, y, z): o.silindir(0, 0, .2, .3, .05, ALT, "metal", 12); o.sd(.25, 0, 360, 0, .2, "0d5a34", "lake", False, .12, r2=.06); o.sd(.245, 0, 360, 0, .2, (1, .93, .72), "isik", True, .12, isik=1.3, r2=.055); o.kusak(.25, 0, 360, -.012, .006, .006, ALT, ice=False, gen=.12); o.silindir(0, 0, .03, .12, .045, (1, .92, .7), "isik", 10, .03, isik=3.4, alt=True); o.lamba(0, 0, .0, 105, (1, .84, .56), .12, "SPOT", (0, 0, -1), aci=128)


def gizlikapi(o, R, kh):
    """Salon tarafı: duvarla aynı renkte pervaz, üstünde küçük altın yıldız. Kapının kendisi KAPI parçası."""
    with o.kutupta(R, VIP["aci"], 0, 180):
        w = VIP["kapi"]; [o.kutu((.0, t * (w + .04), kh / 2), (.1, .08, kh), KOYU, "lake", gen=.8) for t in (-1, 1)]; o.kutu((0, 0, kh + .04), (.1, 2 * w + .16, .08), KOYU, "lake", gen=.8); o.yildiz(.06, 0, kh + .42, .2, 0); o.lamba(.35, 0, kh + .4, 9, (1, .75, .42), .1)


def tabela(o, R, h):
    """Sahnenin üstünden sarkan "günün zengini" panosu; ad ve çip sayısı oyunda yazılır."""
    with o.kutupta(18.55, 90, h, 180):
        z, w, b = 4.12, 5.0, 2.0; o.kutu((0, 0, z), (.12, w, b), "14090c", "lake", gen=.6); [o.kutu((.04, 0, z + t * b / 2), (.18, w + .12, .07), ALT, "metal", gen=.8) for t in (-1, 1)]; [o.kutu((.04, t * w / 2, z), (.18, .07, b + .12), ALT, "metal", gen=.8) for t in (-1, 1)]; [o.boru((0, t * 1.9, z + b / 2), (0, t * 1.9, 6.0), .015, ALT, "metal", 4) for t in (-1, 1)]
        o.yaz("GÜNÜN ZENGİNİ", .075, 0, z + .62, .34, AMP, 0, 2.4, .03, YF, 1.12); [o.yildiz(.07, t * 2.05, z + .62, .26, 0) for t in (-1, 1)]; o.kutu((.07, 0, z + .3), (.02, 4.2, .02), ALT, "metal", gen=1); o.ampuller([(.14, -w / 2 + w * i / 20, z + t * b / 2) for i in range(21) for t in (-1, 1)]); o.lamba(.9, 0, z, 40, (1, .78, .46), .5)


def vip(o):
    V = VIP; w, h, x0, x1, k = V["w"], V["h"], V["kor"], V["x1"], V["kapi"]; ky = 2.3
    with o.yer(SAL["x"], SAL["y"], KOT + SAL["alt"]), o.yer(0, 0, 0, V["aci"]), o.yer(SAL["r"]):
        duv = [(0, 1.0, CEVIZ, "lambri"), (1.0, 1.06, ALT, "metal"), (1.06, h, "12201f", "lake")]
        o.zemin(-.02, -k, x0, k, KIR, "casino", 0, True, .4); o.tavan(0, -k, x0, k, ky, KOYU, "lake"); o.dv((0, k), (x0, k), [(0, ky, KOYU, "lake")]); o.dv((x0, -k), (0, -k), [(0, ky, KOYU, "lake")]); [o.kutu((x, 0, ky - .02), (.06, 2 * k - .3, .02), AMP, "isik", isik=1.5, gen=2, yuz="xXz") for x in (.7, 1.6)]; [o.lamba(x, 0, ky - .12, 5, (1, .7, .4), .3) for x in (.7, 1.6)]
        o.cevre([(x0, -w), (x0, w), (x1, w), (x1, -w)], duv, {0: [dict(s0=w - k, s1=w + k, z0=0, z1=ky, tip="kapi", der=0)]}, pervaz=None); o.zemin(x0, -w, x1, w, "3a0f16", "casino", 0, True, .5); o.tavan(x0, -w, x1, w, h, "17120f", "lake")
        [o.kutu(((x0 + x1) / 2, t * (w - .05), h - .06), (x1 - x0, .1, .12), ALT, "metal", gen=.9) for t in (-1, 1)]; [o.kutu((x, 0, h - .06), (.1, 2 * w, .12), ALT, "metal", gen=.9) for x in (x0 + .05, x1 - .05)]
        with o.yer(V["masa"], 0): poker(o); bilardolambasi(o, ust=h)
        # arka duvarda loş ışıklı içki rafı, köşelerde deri koltuklar
        with o.yer(x1 - .02, 0, 0, 180):
            o.kutu((.25, 0, .5), (.5, 3.4, 1.0), CEVIZ, "lambri", True, gen=.6); o.kutu((.26, 0, 1.02), (.56, 3.5, .05), "17171a", "smermer", gen=.6); o.kutu((.02, 0, 1.95), (.04, 3.4, 1.7), "0c1413", "lake", gen=.7, yuz="XyYZ")
            for z in (1.35, 1.75, 2.15):
                o.kutu((.17, 0, z), (.28, 3.2, .025), ALT, "metal", gen=.8); o.kutu((.05, 0, z + .03), (.02, 3.1, .02), (1, .62, .28), "isik", isik=1.5, gen=2)
                for i in range(22): c = o.r.choice(("2f6e45", "7a3b16", "b3221f", "e3b04a", "cfe0e6", "26282c", "5e1620")); y = -1.5 + 3.0 * i / 21; o.silindir(.19, y, z + .013, z + .2, .035, c, n=6, ust=False); o.silindir(.19, y, z + .2, z + .3, .035, c, n=6, r2=.012)
            o.lamba(.6, 0, 2.0, 55, (1, .62, .3), .8)
        for t in (-1, 1):
            o.koltuk((x0 + x1) / 2 + .4, t * (w - .55), 2.6, -90 * t, "bordo"); o.bitki(x1 - .7, t * (w - .7), 0, 1.7, "c79a45", yay=.5); o.bitki(x0 + .6, t * (w - .6), 0, 1.7, "c79a45", yay=.45)
            for x in (x0 + 1.7, x1 - 1.6):   # duvar aplikleri kısık: odanın ışığı masada toplansın
                with o.yer(x, t * w, 1.85, -90 * t): [o.yuz([(.03, 0, 0), (.09, .2 * math.sin(a - .16), .26 * math.cos(a - .16)), (.09, .2 * math.sin(a + .16), .26 * math.cos(a + .16))][::-1], AMP, "isik", None, 1.0) for a in (math.radians(-60 + 20 * i) for i in range(7))]; o.lamba(.35, 0, .2, 38, (1, .66, .34), .15)
        with o.yer(x0 + .02, 0, ky + .45, 0): o.yaz("VIP", .04, 0, 0, .3, AMP, 0, 1.8, .03, BROAD, 1.2)


# ------------------------------------------------ hareketli parçalar
def cark(o):
    """Dönen göbek: i. göz 360 * i / 37 derecede (saat yönünün tersine)."""
    n = 37; d = 360 / n
    for i, s_ in enumerate(CARK):
        c = "128a4a" if s_ == 0 else "b3161c" if s_ in KIRMIZI else "15151a"; a0, a1 = d * (i - .5), d * (i + .5); o.hk(.3, .368, a0, a1, .042, .05, c, bol=2, gen=.2); o.hk(.232, .3, a0, a1, .02, None, c, bol=2, gen=.2); q = math.radians(a0); C = lambda r, z: (r * math.cos(q), r * math.sin(q), z)
        o.boru(C(.232, .036), C(.3, .042), .0025, ALT, "metal", 4); o.boru(C(.3, .046), C(.368, .052), .0015, ALT, "metal", 3)
        with o.yer(0, 0, 0, d * i), o.yer(.334, 0, .048): o.y.append(o.y[-1] @ Matrix(((0, 0, 1, 0), (0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))); o.yazi(str(s_), 0, 0, 0, .034, "f6efdc", 0, .001, 0, 1, font=I.font(YF)); o.y.pop()
    o.sd(.3, 0, 360, .02, .042, "5a2a14", "lake", True, .1); o.kusak(.3, 0, 360, .042, .046, .003, ALT, gen=.1); o.hk(.0, .232, 0, 360, .085, .024, "6b3418", "lake", gen=.1); o.kusak(.232, 0, 360, .02, .03, .004, ALT, gen=.1); o.silindir(0, 0, .08, .15, .03, ALT, "metal", 14, .018); o.silindir(0, 0, .15, .185, .03, ALT, "metal", 12, .01, alt=True)
    for i in range(4): q = math.radians(90 * i); o.boru((0, 0, .125), (.1 * math.cos(q), .1 * math.sin(q), .115), .008, ALT, "metal", 6); o.silindir(.1 * math.cos(q), .1 * math.sin(q), .1, .13, .014, ALT, "metal", 8, alt=True)


def pul(renk, seri):
    def f(o):
        r, h, n = .03, .0095, 18; o.silindir(0, 0, h - .001, h, r * .62, seri, n=n, ust=True); q = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n + 1)]
        for i in range(n):
            a, b = q[i], q[i + 1]; c = seri if i % 3 == 0 else renk; o.yuz([(a[0] * r, a[1] * r, 0), (b[0] * r, b[1] * r, 0), (b[0] * r, b[1] * r, h), (a[0] * r, a[1] * r, h)], c, "duz", None, 0, [(*a, 0), (*b, 0), (*b, 0), (*a, 0)]); k = r * .62; o.yuz([(a[0] * k, a[1] * k, h), (a[0] * r, a[1] * r, h), (b[0] * r, b[1] * r, h), (b[0] * k, b[1] * k, h)], c); o.yuz([(0, 0, h + .0004), (a[0] * r * .5, a[1] * r * .5, h + .0004), (b[0] * r * .5, b[1] * r * .5, h + .0004)], renk)
    return f


def top(o): [o.silindir(0, 0, z0, z1, a, "f4f2ec", n=10, r2=b, ust=False) for z0, z1, a, b in ((-.011, -.0078, .0001, .0078), (-.0078, 0, .0078, .011), (0, .0078, .011, .0078), (.0078, .011, .0078, .0001))]


def kapi(o):
    """Duvarın kopyası; menteşesi y = -kapi'de, içeri açılır."""
    w = VIP["kapi"] * 2 - .02; [o.kutu((.0, w / 2, (a + b) / 2), (.06, w, b - a), c, d, gen=.8) for a, b, c, d in ((.01, 1.0, KOYU, "lambri"), (1.0, 1.1, ALT, "metal"), (1.1, 2.29, KIR, "lake"))]; o.kutu((-.045, w - .1, 1.2), (.03, .03, .16), ALT, "metal", gen=1); o.kutu((.045, w - .1, 1.2), (.03, .03, .16), ALT, "metal", gen=1)


def dagitan(o): o.silindir(0, 0, 0, .012, .04, "f4f2ec", n=18); o.y.append(o.y[-1] @ Matrix.Translation((0, 0, .0125)) @ Matrix(((0, 0, 1, 0), (0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))); o.yazi("D", 0, 0, 0, .05, "15151a", 0, .001, 0, 1, font=I.font(YF)); o.y.pop()


MASA = {"21": masa21, "RULET": rulet}
ESYA = {"ES_CARK": (cark, {}), "ES_KAPI": (kapi, {}), "ES_TOP": (top, {}), "ES_DAGITAN": (dagitan, {}), "ES_PUL10": (pul("e8e2d2", "2456a0"), {}), "ES_PUL50": (pul("b3221f", "f4f2ec"), {}), "ES_PUL100": (pul("20242c", "e9c76a"), {}), "ES_PUL500": (pul("6a2a86", "f4f2ec"), {})}


def yerler():
    """Unity için: masaların yeri ve oturakları (Ekor ekseninde), VIP kapısı ve lambası."""
    def koy(tur, x, y, don, yer): c, s_ = math.cos(math.radians(don)), math.sin(math.radians(don)); return dict(tur=tur, yer=[round(v, 4) for v in (x, y, don)], otur=[round(v, 3) for a, b, d in yer for v in (x + a * c - b * s_, y + a * s_ + b * c, d + don)])
    X, Y = SAL["x"], SAL["y"]; M = [koy(t, X + MASA_R * math.cos(math.radians(a)), Y + MASA_R * math.sin(math.radians(a)), a, YER21 if t == "21" else YERRULET) for t, a in MASALAR]; r = SAL["r"] + VIP["masa"]; q = math.radians(VIP["aci"]); M.append(koy("POKER", X + r * math.cos(q), Y + r * math.sin(q), VIP["aci"], YERPOKER))
    return dict(masa=M, zemin=round(KOT + SAL["alt"], 3), fuaye=round(KOT + TUN["z1"], 3), kapi=[round(X + SAL["r"] * math.cos(q), 4), round(Y + SAL["r"] * math.sin(q), 4), VIP["aci"], VIP["kapi"]], merkez=[X, Y])
