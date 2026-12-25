"""Ekor Vista'nın gezilen parçaları: TERAS, SALON, MUTFAK (servis yolu dahil). Ölçüler ekor_plan.py'de. Fotoğrafta görünmeyen tek yer mutfağın içidir, orası tahmindir."""
from ekor_kit import *
TUGLA, KIRIS, DIREKR = "f0eeea", "74391f", "3f241a"
DOGRAMA = "dcdcd9"


def dokme(o, A, B_, C, E, renk, desen, gen=.6, isik=0.0):
    """Köşeleri verilen (düzlem olması gerekmeyen) dörtgeni küçük parçalara böler."""
    A, B_, C, E = map(Vector, (A, B_, C, E)); m, n = max(1, round(max((B_ - A).length, (C - E).length) / gen)), max(1, round(max((E - A).length, (C - B_).length) / gen)); f = lambda u, v: (A * (1 - u) + B_ * u) * (1 - v) + (E * (1 - u) + C * u) * v
    for i in range(m):
        for j in range(n): q = [f(i / m, j / n), f((i + 1) / m, j / n), f((i + 1) / m, (j + 1) / n), f(i / m, (j + 1) / n)]; o.yuz([tuple(p) for p in q], renk, desen, [(p.x, p.y) for p in q], isik)


def camkoy(o, w, acik, h=2.85, ust=2.32):
    """Alüminyum doğramalı cam bölme; +x boyunca, dışarısı -y. acik: ortadaki iki kanat yana sürülmüş."""
    k = .06; n = 4; b = lambda x0, x1, z0, z1, y=.08, d=.1: o.kutu(((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, d, z1 - z0), DOGRAMA, gen=1.2)
    b(0, k, 0, h); b(w - k, w, 0, h); b(k, w - k, h - k, h); b(k, w - k, ust, ust + .11, d=.14); [b(w * i / n - k / 2, w * i / n + k / 2, ust + .11, h - k) for i in range(1, n)]; o.cam([(k, .08, ust + .11), (w - k, .08, ust + .11), (w - k, .08, h - k), (k, .08, h - k)])
    e = (w - 2 * k) / n
    def kanat(x, y):
        b(x, x + k, 0, ust, y, .045); b(x + e - k, x + e, 0, ust, y, .045); b(x + k, x + e - k, 0, .09, y, .045); b(x + k, x + e - k, ust - k, ust, y, .045); o.cam([(x + k, y, .09), (x + e - k, y, .09), (x + e - k, y, ust - k), (x + k, y, ust - k)])
        for t in (-1, 1):   # buzlu şeritler: altta geniş, üstte üç ince
            for z0, z1 in ((.12, .5), (.56, .62), (.68, .73), (.79, .82), (.88, .9)): q = [(x + k, y + t * .004, z0), (x + e - k, y + t * .004, z0), (x + e - k, y + t * .004, z1), (x + k, y + t * .004, z1)]; o.yuz(q if t < 0 else q[::-1], "dfe5e4")
    kanat(k, .05); kanat(w - k - e, .05)
    if acik: kanat(k + .1, .12); kanat(w - k - e - .1, .12); b(k, w - k, 0, .015, .08, .16)
    else: kanat(k + e, .12); kanat(k + 2 * e, .12); o.engel((k, .08), (w - k, .08), 0, ust, .08)
    [o.engel((x, .08), (x + e + .1, .08), 0, ust, .1) for x in (0, w - e - .1)]


def korkuluk(o, a, b):
    """Terasın kenarındaki buzlu cam korkuluk; dışarısı p->q'nun solunda."""
    L = math.dist(a, b); n = max(1, round(L / 1.7))
    with o.yer(*a, 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        for i in range(n):
            x0, x1 = L * i / n + .05, L * (i + 1) / n - .05
            for t in (-1, 1): q = [(x0, t * .008, .1), (x1, t * .008, .1), (x1, t * .008, .74), (x0, t * .008, .74)]; o.yuz(q if t < 0 else q[::-1], "7f9492")
            o.cam([(x0, 0, .74), (x1, 0, .74), (x1, 0, .98), (x0, 0, .98)])
            if i % 3 == 1: o.yaz("EKOR", (x0 + x1) / 2, -.012, .44, .16, "eef5f3", -90, kalin=.004); o.kutu(((x0 + x1) / 2, -.012, .58), (.34, .004, .012), "eef5f3", gen=2, yuz="yzZ"); o.kutu(((x0 + x1) / 2, -.012, .31), (.34, .004, .012), "eef5f3", gen=2, yuz="yzZ")
        [o.kutu((L * i / n, 0, .5), (.06, .06, 1.0), DIREKR, gen=2, yuz="xXyYZ") for i in range(n + 1)]; o.kutu((L / 2, 0, 1.02), (L, .1, .05), "ece9e2", gen=1.2); o.kutu((L / 2, 0, .06), (L, .05, .05), DIREKR, gen=2)
    o.engel(a, b, 0, 1.1, .1)


def teras(o):
    T = TERAS; hi, hd = CATI["ic"] - KOT, CATI["dis"] - KOT; cx, cy, x0, x1, y0, y1 = T["cx"], T["cy"], G["x0"], T["x1"], G["y0"], T["y1"]; ht = TENTE - KOT
    with o.yer(0, 0, KOT):
        o.zemin(T["x0"], T["y0"], x1, y0, "8a6b55", "baliksirti", .006, False, .8); o.zemin(T["x0"], y0, x0, y1, "8a6b55", "baliksirti", .006, False, .8)
        # beyaz tuğla duvarlar: yola bakan ve çadıra bakan
        d1 = [dict(s0=a - x0, s1=b - x0, z0=0, z1=2.85, tip="kapi") for a, b in KOY] + [dict(s0=18.0 - x0, s1=20.4 - x0, z0=1.35, z1=2.25, tip="pencere", der=.12)]; o.dv((x0, y0), (G["x1"], y0), [(0, hi, TUGLA, "btugla")], d1, der=.3, kal=.28, pervaz=None)
        d2 = [dict(s0=y1 - b, s1=y1 - a, z0=0, z1=2.85, tip="kapi") for a, b in KOY_B]; o.dv((x0, y1), (x0, y0), [(0, hi, TUGLA, "btugla")], d2, der=.3, kal=.28, pervaz=None)
        o.duzlem((18.0, y0 + .12, 1.35), (2.4, 0, 0), (0, 0, .9), "cfd9da", gen=.6)
        for (a, b), ac in zip(KOY, (False, True, True)):
            with o.yer(a, y0, 0): camkoy(o, b - a, ac)
            [o.kutu((a + .13 + .26 * i, y0 - .035, 2.98), (.225, .07, .2), TUGLA, "btugla", gen=1, yuz="xXyzZ") for i in range(int((b - a) / .26))]
        for (a, b), ac in zip(KOY_B, (True, False)):
            with o.yer(x0, b, 0, -90): camkoy(o, b - a, ac)
            [o.kutu((x0 - .035, a + .13 + .26 * i, 2.98), (.07, .225, .2), TUGLA, "btugla", gen=1, yuz="xyYzZ") for i in range(int((b - a) / .26))]
        [o.kutu((*p, hi / 2), (*b, hi), TUGLA, "btugla", True, gen=.5, yuz="xXyY") for p, b in (((x0 - .06, y0 - .06), (.5, .5)), ((5.95, y0 - .06), (.5, .13)), ((11.5, y0 - .06), (.5, .13)), ((17.4, y0 - .06), (.5, .13)))]
        o.logo(x0 - .01, -.02, 1.8, 180, .82); o.logo(17.4, y0 - .13, 1.95, -90, .4)
        # ısıtıcı ve hoparlör
        for p, d in (((x0 - .16, -3.0, 2.62), 180), ((8.75, y0 - .16, 2.62), -90), ((14.5, y0 - .16, 2.62), -90)):
            with o.yer(*p, d): o.kutu((0, 0, 0), (.16, 1.1, .13), "17181a", gen=1); o.kutu((.085, 0, -.01), (.01, .9, .07), "4a3a32", "metal", yuz="X", gen=2)
        [o.kutu(p, (.18, .22, .3), "e9e7e1", gen=2) for p in ((x0 - .12, y0 + .35, 2.75), (12.0, y0 - .12, 2.75))]
        # ahşap kirişli çatı: yonga levha, her 90 cm'de bir kiriş, dışta kalın kiriş ve direkler
        dokme(o, (x1, y0, hi), (x1, cy, hd), (cx, cy, hd), (x0, y0, hi), "6e4a30", "osb"); dokme(o, (cx, cy, hd), (cx, y1, hd), (x0, y1, hi), (x0, y0, hi), "6e4a30", "osb"); eg = (hi - hd) / (y0 - cy)
        def kiris(a, b):
            a, b = Vector(a), Vector(b); d = (b - a).normalized(); n = Vector((-d.y, d.x, 0)).normalized() * .045; u = Vector((0, 0, -.19)); q = [a + n, a - n, b - n, b + n]
            for i, j in ((0, 3), (2, 1)): dokme(o, q[i] + u, q[j] + u, q[j], q[i], KIRIS, "ahsap", 1.4)
            dokme(o, q[0] + u, q[1] + u, q[2] + u, q[3] + u, KIRIS, "ahsap", 1.4); o.yuz([tuple(q[3] + u), tuple(q[2] + u), tuple(q[2]), tuple(q[3])], KIRIS, "ahsap")
        x = cx + .45
        while x < x1: yb = y0 if x > x0 else y0 + (x - x0); kiris((x, yb, hi - eg * (y0 - yb)), (x, cy, hd)); x += .9
        y = cy + .45
        while y < y1: xb = x0 if y > y0 else x0 + (y - y0); kiris((xb, y, hi - eg * (x0 - xb)), (cx, y, hd)); y += .9
        kiris((x0, y0, hi - .02), (cx, cy, hd - .02)); o.kutu(((cx + x1) / 2, cy, hd - .17), (x1 - cx + .2, .16, .36), DIREKR, "ahsap", gen=.9); o.kutu((cx, (cy + y1) / 2, hd - .17), (.16, y1 - cy, .36), DIREKR, "ahsap", gen=.9)
        for p in [(x, cy) for x in DIREK] + [(cx, y) for y in DIREK_B]: o.kutu((*p, hd / 2 - .1), (.24, .24, hd - .2), DIREKR, "ahsap", True, gen=.5, yuz="xXyY")
        # krem tentenin altı ve kolları; çadırın altı ve direkleri
        dokme(o, (cx, cy, hd - .01), (x1, cy, hd - .01), (x1, T["tente"], ht - .02), (cx, T["tente"], ht - .02), "c4b498", "duz", .7)
        [o.boru((x + .8, cy, hd - .35), (x + 1.0, T["tente"] + .1, ht - .08), .03, "8a5a3c", n=5) for x in DIREK[:-1]]; [o.boru((x, T["y0"] + .06, 0), (x, T["y0"] + .06, ht + .02), .035, DIREKR, n=6) for x in DIREK if abs(x - T["basamak"]) > 1.7]; o.boru((cx, T["tente"] + .03, ht - .05), (x1, T["tente"] + .03, ht - .05), .03, "c9c4b8", n=5)
        N, M_ = 26, 12; xs = [T["cadir"] + (cx - T["cadir"]) * i / M_ for i in range(M_ + 1)]; ys = [T["tente"] + (y1 + .3 - T["tente"]) * j / N for j in range(N + 1)]; f = lambda i, j: (xs[i], ys[j], cadir(xs[i], ys[j]) - KOT - .03)
        for i in range(M_):
            for j in range(N): o.yuz([f(i, j), f(i, j + 1), f(i + 1, j + 1)], "bdb8ab"); o.yuz([f(i, j), f(i + 1, j + 1), f(i + 1, j)], "bdb8ab")
        for py in (-10.4, -1.7): o.silindir(-10.1, py, 0, cadir(-10.1, py) - KOT - .05, .06, "e4e2dc", n=10, kati=True); o.silindir(-10.1, py, 0, .03, .2, "8e9299", n=12)
        [o.boru((T["x0"] + .08, y, 0), (T["x0"] - .1, y, cadir(T["cadir"] + .2, y) - KOT), .035, "e4e2dc", n=7) for y in (-14.6, -10.2, -5.8, -1.4, 3.0)]
        # korkuluklar (basamak ve rampa açık)
        b = T["basamak"]; r = T["rampa"]; korkuluk(o, (b - 1.5, T["y0"] + .06), (T["x0"] + .06, T["y0"] + .06)); korkuluk(o, (x1 - .06, T["y0"] + .06), (b + 1.5, T["y0"] + .06)); korkuluk(o, (T["x0"] + .06, T["y0"] + .06), (T["x0"] + .06, y1 - .06)); korkuluk(o, (T["x0"] + .06, y1 - .06), (r - 1.3, y1 - .06)); korkuluk(o, (x1 - .06, y0), (x1 - .06, T["y0"] + .06))
        # masalar: duvar dibi, orta, korkuluk kenarı; kapı ve basamak önü boş
        bos = lambda x, y: (7.0 < x < 10.4 and y > -12.0) or (13.2 < x < 15.8 and y > -9.0) or (10.2 < x < 13.6 and y < -10.0) or (22.0 < x)
        for y, xs_ in ((-8.05, (1.2, 4.0, 6.7, 11.6, 17.0, 20.2)), (-10.7, (-3.6, -.4, 2.6, 5.6, 8.6, 11.9, 14.6, 18.2, 21.0)), (-13.55, (-4.4, -1.4, 1.6, 4.6, 7.6, 15.6, 18.6, 21.4))): [o.takim(x, y, 0, "rattan", 1.25, .75) for x in xs_ if not bos(x, y)]
        for x, ys_ in ((-2.9, (-6.0, .6)), (-5.2, (-8.2, -4.2, -1.4)), (-8.3, (-12.6, -9.4, -6.2, -3.0, .4)), (-11.8, (-13.0, -9.9, -6.8, -3.7, -.6, 1.9))): [o.takim(x, y, 90 if x < -5 else 0, "rattan", 1.25, .75) for y in ys_]
        o.servisdolap(-.85, -5.75, 180, .9); o.servisdolap(17.4, y0 - .42, -90, 1.4)
        for p in ((-1.3, 2.7), (5.95, y0 - .5), (22.7, -8.0), (-13.3, 2.7), (22.7, -14.2)): o.bitki(*p, 0, 1.5, "8a5a3c", yay=.55)
        for x, y in ((2.2, -9.0), (8.2, -9.9), (14.2, -9.0), (20.0, -9.9), (-3.2, -4.0), (-3.2, 1.2)): o.tavanpervane(x, y, 2.45, x * 37 % 120)
        for x, y, d in ((5.2, -9.6, 90), (11.4, -9.6, 90), (17.4, -9.6, 90), (-3.4, -8.6, 45), (-3.4, -1.2, 0)): o.floresan(x, y, 2.62, d)
        # gün ışığı: yoldan ve çadır tarafından gelen gök, tente ve çadırdan süzülen güneş
        o.lamba(4.7, T["y0"] - 1.6, 1.7, 3600, (1, .97, .92), 3.2, "AREA", (0, 1, .12), 38); o.lamba(T["x0"] - 1.6, -5.8, 1.7, 1500, (1, .97, .92), 3.2, "AREA", (1, 0, .12), 19); o.lamba(-7.5, y1 + 2.0, 1.7, 1100, (.94, .97, 1), 3.0, "AREA", (0, -1, .1), 12); o.lamba(x1 + 1.6, -10.6, 1.7, 1100, (.94, .97, 1), 3.0, "AREA", (-1, 0, .1), 8.4)
        o.lamba(8.4, -13.7, ht - .1, 550, (1, .93, .8), 2.6, "AREA", (0, 0, -1), 28); o.lamba(-10.1, -6.0, 2.2, 700, (1, .98, .94), 6.5, "AREA", (0, 0, -1), 17); o.lamba(-10.1, -6.0, .3, 500, (1, .97, .9), 6.5, "AREA", (0, 0, 1), 17); o.lamba(8.4, -13.7, .3, 500, (1, .95, .85), 2.6, "AREA", (0, 0, 1), 28)


def salon(o):
    X0, X1, Y0, Y1, h = IC["x0"], IC["x1"], IC["y0"], IC["y1"], IC["h"]; FY = "f1f0ec"
    with o.yer(0, 0, KOT):
        o.zemin(X0, Y0, X1, Y1, "9c958a", "karo", gen=.55); o.tavan(X0, Y0, X1, Y1, h, "bfa988", "lake", gen=.7)
        o.dv((X1, Y0), (X0, Y0), [(0, h, TUGLA, "btugla")], [dict(s0=X1 - b, s1=X1 - a, z0=0, z1=2.85, tip="kapi", der=0) for a, b in KOY], der=0, pervaz=None, kati=False)
        o.dv((X0, Y0), (X0, Y1), [(0, h, TUGLA, "btugla")], [dict(s0=a - Y0, s1=min(b, Y1) - Y0, z0=0, z1=2.85, tip="kapi", der=0) for a, b in KOY_B], der=0, pervaz=None, kati=False)
        o.dv((X0, Y1), (12.6, Y1), [(0, h, TUGLA, "btugla")]); o.dv((12.6, Y1), (X1, Y1), [(0, h, FY, "karo")]); o.dv((X1, Y1), (X1, Y0), [(0, h, FY, "karo")], [dict(s0=Y1 - MUT["kapi"] - .55, s1=Y1 - MUT["kapi"] + .55, z0=0, z1=2.2, tip="kapi")], der=.2, pervaz="dcdcd9", kal=.1)
        # beyaz tuğla kolonlar; duvardaki çıkıntı; fayanslı ayaklar
        for x, y in ((5.95, -1.75), (12.0, -1.95)): o.kutu((x, y, h / 2), (.56, .56, h), TUGLA, "btugla", True, gen=.4, yuz="xXyY")
        o.kutu((6.3, Y1 - .12, h / 2), (.9, .24, h), TUGLA, "btugla", gen=.4, yuz="xXy"); [o.kutu((X1 - .22, y, h / 2), (.44, .5, h), FY, "karo", True, gen=.4, yuz="xyY") for y in (-.95, -2.95)]
        # EKOR VISTA duvarı
        o.yaz("EKOR VISTA", 3.45, Y1 - .04, 2.36, .46, "1a1a1c", -90, kalin=.07, aralik=1.06); [o.cerceve(x, y, z, en, b, -90, "2a2320", tip=t) for x, y, z, en, b, t in ((6.1, Y1 - .245, 2.62, .28, .34, "afis"), (6.1, Y1 - .245, 2.2, .3, .3, "portre"), (6.5, Y1 - .245, 2.35, .24, .32, "manzara"), (6.05, Y1 - .245, 1.85, .2, .24, "afis"), (7.15, Y1 - .005, 2.45, .24, .34, "afis"), (7.15, Y1 - .005, 1.95, .2, .3, "manzara"), (8.75, Y1 - .005, 2.35, .24, .34, "afis"))]
        with o.yer(7.95, Y1 - .01, 2.3, -90, 90): o.silindir(0, 0, 0, .05, .36, "5a3420", "ahsap", 20); o.silindir(0, 0, .05, .056, .3, "c08a4e", "ahsap", 20); o.silindir(0, 0, .056, .06, .07, "5a3420", n=12)
        o.kutu((8.65, Y1 - .02, 1.75), (.42, .03, .5), "f6f4ee", gen=1); o.klima(10.6, Y1 - .005, 2.62, -90); o.kutu((10.6, Y1 - .235, 2.5), (.8, .01, .05), (.45, .3, 1), "isik", isik=1.6, yuz="yz", gen=2); o.lamba(10.6, Y1 - .5, 2.45, 7, (.45, .3, 1), .3)
        # L vitrin, siyah taş içecek tezgâhı, arada kasa
        o.tezgah(6.65, 1.35, 12.1, -90, uc=(1, 0)); o.tezgah(13.2, -.02, 3.74, 180, "firin", uc=(1, 1)); o.kutu((13.2, 1.37, .68), (1.0, .96, 1.36), "1b1b1e", yuz="XYZ")
        y0, y1 = -4.5, -1.92; o.kutu((13.2, (y0 + y1) / 2, .52), (.9, y1 - y0, 1.04), "141416", "lake", True, gen=.5); o.kutu((12.74, (y0 + y1) / 2, .25), (.03, y1 - y0, .26), "9a6328", "ahsap", yuz="xzZ"); o.kutu((13.2, (y0 + y1) / 2, 1.07), (1.02, y1 - y0 + .06, .05), "17171a", "smermer", gen=.5); o.kasa(13.3, -2.35, 1.1, 180)
        o.kutu((13.15, -4.05, 1.12), (.5, .5, .03), "7a4a2a", "ahsap", gen=1); [o.silindir(13.0 + .11 * i, -4.2 + .11 * j, 1.135, 1.24, .035, "dfe8ea", "cam", 8, .04) for i in range(4) for j in range(4)]; [o.silindir(12.95, -3.35 - .16 * i, 1.095, 1.19, .025, "4a1510", "cam", 9, .035) for i in range(2)]; o.kutu((12.95, -2.7, 1.13), (.22, .3, .07), "f1efe9", gen=1); [o.boru((12.95, -2.8 + .05 * i, 1.15), (12.9, -2.8 + .05 * i, 1.34), .008, "c9a35a", n=3) for i in range(5)]
        for a, b, c, e in ((.2, -.02, 12.35, .84), (12.32, -4.6, 12.7, -.02)): o.zemin(a, b + (.44 if c - a > 1 else 0), c, e, "6b5230", "smermer", .004, False, .5)   # tezgâhın dibindeki ışıklı mermer bordür
        o.lamba(6.4, .75, .1, 70, (1, .8, .3), .1, "AREA", (0, -1, -.25), 11.6); o.lamba(12.6, -2.0, .1, 26, (1, .8, .3), .1, "AREA", (-1, 0, -.25), 4.6); o.kutu((6.65, .86, .125), (12.0, .012, .02), (1, .82, .35), "isik", isik=2.0, yuz="yz", gen=2); o.kutu((12.71, -1.6, .125), (.012, 5.0, .02), (1, .82, .35), "isik", isik=2.0, yuz="xz", gen=2)
        [o.kutu(c, b, "b3221f", gen=2, yuz="Z") for c, b in (((8.6, -.35, .006), (1.6, .05, .004)), ((4.2, -.35, .006), (1.6, .05, .004)))]; o.ekmekstand(10.9, -.75)
        # arka duvar: çelik dolap, kabartma dolabı, döner fırın, içecek dolapları, kahve tezgâhı
        o.celikdolap(X1 - .4, 2.45, 180, .85); o.celikdolap(X1 - .4, 1.5, 180, .85, 2.15); o.firin(X1 - .5, .3, 180); o.dolap2(X1 - .34, -1.6, 180); o.dolap2(X1 - .34, -2.32, 180); o.dolap2(11.5, Y0 + .34, 90, "1f4fa8")
        o.kutu((X1 - .32, -3.72, .45), (.62, 1.0, .9), "5a3420", "lambri", True, gen=.5); o.kutu((X1 - .32, -3.72, .92), (.66, 1.04, .04), "17171a", "smermer", gen=.5); o.kahvemak(X1 - .34, -3.62, .94, 180, "a8683a"); o.kutu((X1 - .3, -4.1, 1.12), (.3, .22, .36), "26282c", gen=1); o.kutu((X1 - .1, -3.6, 1.78), (.26, 1.1, .03), "8d9296", "metal", gen=1); [o.silindir(X1 - .14, -4.05 + .13 * i, 1.8, 1.9, .035, "f1efe9", n=8) for i in range(8)]
        # masalar
        [o.takim(x, y, 0, "deri", 1.45, .78) for x, y in ((2.7, -4.75), (5.0, -4.75), (2.7, -2.0), (4.35, -2.0), (7.65, -2.55), (10.3, -2.75), (10.4, -4.9))]
        # tavan: spotlar, kaset klimalar
        for i in range(8):
            for j in range(4): x, y = 1.0 + 2.15 * i, -5.2 + 2.25 * j + (.5 if i % 2 else 0); o.spot(x, min(y, 2.3), h, 12, (1, .85, .64), "e9e6df", .075)
        [o.kasetklima(*p, h) for p in ((3.6, -1.0), (9.6, -3.9))]
        for a, b in KOY: o.lamba((a + b) / 2, Y0 + .1, 1.5, 38 * (b - a), (.93, .97, 1), 2.6, "AREA", (0, 1, -.1), b - a)
        for a, b in KOY_B: o.lamba(X0 + .1, (a + b) / 2, 1.5, 36 * (b - a), (.93, .97, 1), 2.6, "AREA", (1, 0, -.1), b - a)


def mutfak(o):
    """Mutfak kapısının arkası. Servis yolu sağda biter ve dibinden bodruma iner. İçerisi fotoğraflarda yok, sıradan bir fırın mutfağı gibi kuruldu."""
    X0, X1, Y0, K, h = MUT["x0"], MUT["x1"], IC["y0"], KOR, 3.0; W = [(0, h, "e6e9e8", "metro")]; Z = "6e5a50"; M0, MX = MER["x0"], 20.65
    with o.yer(0, 0, KOT):
        o.zemin(X0, Y0, X1, K, Z, "karo", gen=.45); o.tavan(X0, Y0, X1, K, h, "e4e2dc")
        o.dv((X0, Y0), (X0, K), W, [dict(s0=MUT["kapi"] - Y0 - .55, s1=MUT["kapi"] - Y0 + .55, z0=0, z1=2.2, tip="kapi", der=0)], pervaz="dcdcd9", kal=.1, kati=False); o.engel((X0 - .1, Y0), (X0 - .1, MUT["kapi"] - .55), 0, h, .2); o.engel((X0 - .1, MUT["kapi"] + .55), (X0 - .1, 3), 0, h, .2)
        o.dv((X0, K), (X1, K), W, [dict(s0=.5, s1=1.9, z0=0, z1=2.35, tip="kapi", der=.1), dict(s0=M0 - X0, s1=X1 - X0, z0=0, z1=2.62, tip="kapi", der=0, pervaz=None)], pervaz="b9bcc0", kal=.1); o.dv((X1, K), (X1, Y0), W); o.dv((X1, Y0), (X0, Y0), W, [dict(s0=X1 - 20.4, s1=X1 - 18.0, z0=1.35, z1=2.25, tip="pencere", der=.05)], pervaz=None); o.duzlem((20.4, Y0 - .05, 1.35), (-2.4, 0, 0), (0, 0, .9), (.8, .92, 1), "isik", 1, 1.1); o.lamba(19.2, Y0 + .12, 1.8, 60, (.85, .94, 1), .9, "AREA", (0, 1, -.1), 2.4)
        o.panel(18.9, (Y0 + K) / 2, 36, 1.1, .3, (.9, .97, 1), h); o.panel(21.6, (Y0 + K) / 2, 9, 1.1, .3, (1, .85, .65), h)
        # servis yolu: önlükler, kasalar, un çuvalları
        [o.kutu((X1 - .3, Y0 + .3, .16 + .3 * i), (.5, .4, .28), c, gen=1, kati=i < 1) for i, c in enumerate(("1f4fa8", "b3221f", "1f4fa8", "8a8d90"))]; o.kutu((20.1, K - .015, 1.75), (.9, .03, .07), "5a3420", gen=1); [o.kutu((19.8 + .2 * i, K - .06, 1.36), (.17, .05, .7), c, "perde", gen=1) for i, c in enumerate(("7a1f2e", "f1efe9", "7a1f2e", "26282c"))]
        # bodruma inen ağız: demir çerçeve, solgun DEPO levhası, yanında küçük altın yıldız
        for x in (M0 + .03, X1 - .03): o.kutu((x, K - .02, 1.31), (.06, .1, 2.62), "3a3c42", "metal", gen=.6)
        o.kutu((21.72, K - .02, 2.65), (1.76, .1, .08), "3a3c42", "metal", gen=.6); o.kutu((21.72, K - .03, 2.83), (.8, .02, .2), "c9b98a", gen=1); o.yaz("DEPO", 21.72, K - .045, 2.83, .12, "6b1a1a", -90, kalin=.006, font="ROCKB.TTF"); o.yildiz(20.55, K - .01, 2.0, .16, -90, 8, (1, .72, .3), 1.9)
        # mutfak odası
        a, b, c, e = X0, K + .1, MX, 3.0; o.zemin(a, b, c, e, Z, "karo", gen=.45); o.tavan(a, b, c, e, h, "e4e2dc"); o.dv((a, b), (a, e), W, kati=False); o.dv((a, e), (c, e), W); o.dv((c, e), (c, b), W, kal=.08); o.dv((c, b), (a, b), W, [dict(s0=c - (X0 + 1.9), s1=c - (X0 + .5), z0=0, z1=2.35, tip="kapi", der=0)], pervaz="b9bcc0", kati=False)
        def cmasa(x, y, en, boy):
            o.kutu((x, y, .88), (en, boy, .04), "b9bcc0", "metal", gen=.5); o.kutu((x, y, .3), (en - .1, boy - .1, .03), "9ba0a4", "metal", gen=.8); [o.kutu((x + p * (en / 2 - .04), y + q * (boy / 2 - .04), .43), (.04, .04, .86), "9ba0a4", "metal", gen=2, yuz="xXyY") for p in (-1, 1) for q in (-1, 1)]; o.kutukati((x, y, .45), (en, boy, .9))
        cmasa(19.1, -.4, .85, 2.0); [o.tepsi(19.1, -1.05 + .42 * i, .9, .55, .36, ("e6cf9c", .04)) for i in range(4)]; cmasa(a + .36, -1.9, .66, 1.9); o.kutu((a + .33, -2.2, 1.12), (.45, .5, .44), "c9cccf", "metal", gen=1)
        o.kutu((c - .42, -1.7, .45), (.82, 1.5, .9), "9ba0a4", "metal", True, gen=.5); [o.silindir(c - .42 + p * .2, -1.7 + q * .45, .9, .93, .15, "1b1b1e", n=12) for p in (-1, 1) for q in (-1, 0, 1)]; [o.silindir(c - .62, -2.15 + .9 * i, .93, 1.2, .16, "b9bcc0", "metal", 14) for i in range(2)]; o.kutu((c - .42, -1.7, 2.2), (.9, 1.7, .3), "b9bcc0", "metal", gen=.6); o.kutu((c - .3, -1.7, 2.65), (.4, .5, .7), "9ba0a4", "metal", gen=.6); o.kutu((c - .42, -1.7, 2.045), (.5, .9, .01), (1, .95, .85), "isik", isik=1.4, yuz="z", gen=1); o.lamba(c - .45, -1.7, 2.0, 30, (1, .93, .82), .4)
        o.firin(c - .5, .4, 180); o.celikdolap(c - .4, 1.6, 180, .9); o.celikdolap(c - .4, 2.52, 180, .8)
        for j in range(2):   # tepsi arabaları
            x, y = a + .45, .3 + 1.0 * j; [o.kutu((x + p * .27, y + q * .3, .9), (.03, .03, 1.7), "b9bcc0", "metal", gen=2, yuz="xXyY") for p in (-1, 1) for q in (-1, 1)]; o.kutukati((x, y, .9), (.6, .65, 1.8)); [o.kutu((x, y, .25 + .24 * i), (.54, .6, .012), "9ba0a4", "metal", gen=1) or o.pogaca(x, y, .257 + .24 * i, .5, 5) for i in range(7)]
        o.silindir(a + .4, 2.55, 0, .85, .28, "2456a0", n=16, kati=True); [o.kutu((18.7 + (i % 2) * .62, 2.68, .12 + .2 * (i // 2)), (.58, .4, .19), "e4dcc6", "hali", gen=1, kati=i < 2) for i in range(5)]
        with o.yer(19.6, 2.1, 0): o.silindir(0, 0, 0, .1, .3, "c9cccf", "metal", 14); o.kutu((-.2, 0, .6), (.16, .3, 1.1), "c9cccf", "metal", True); o.kutu((.06, 0, 1.15), (.6, .28, .26), "c9cccf", "metal"); o.silindir(.12, 0, .45, .85, .2, "b9bcc0", "metal", 14, .26)
        [o.panel(19.1, y, 62, 1.2, .3, (.92, .97, 1), h) for y in (-2.2, 1.0)]
        # merdiven boşluğunun döşeme üstünde kalan duvarları
        u = 1.4; [o.duvar(p, q, 0, h, "8f8a80", "duz") for p, q in (((M0, K), (M0, u)), ((M0, u), (X1, u)), ((X1, u), (X1, K)))]; o.tavan(M0, K, X1, u, h, "5a554e"); o.dv((X1, K + .1), (M0, K + .1), [(2.62, h, "8f8a80", "duz")], kati=False)
        o.lamba(21.7, -.6, -.6, 22, (1, .35, .18), .4)


from kumarhane import tunel, fuaye, kumar, KM
PARCA = dict(TERAS=(teras, {}), SALON=(salon, dict(h=3.0)), MUTFAK=(mutfak, dict(h=3.0)), TUNEL=(tunel, {}), FUAYE=(fuaye, {}), KUMAR=(kumar, {}), VIP=(KM.vip, {}), **KM.ESYA)
