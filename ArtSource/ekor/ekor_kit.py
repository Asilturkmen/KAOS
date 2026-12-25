"""Ekor'un eşyaları ve yuvarlak salon için kutupsal parçalar. ArtSource/icler/bina_kit.py üstüne kuruludur."""
import math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.join(D, "..", "icler")]
import bina_kit as B
from ekor_plan import *
I = B.I; Vector, Matrix = B.Vector, B.Matrix
I.DESEN.update(btugla=27, baliksirti=28, osb=29, casino=30, lake=31)
COOPER, ROCK, BROAD, SCRIPT = "COOPBL.TTF", "ROCKEB.TTF", "BROADW.TTF", "BRUSHSCI.TTF"
WENGE, BORDO, ALTIN, PIRINC = "4a3024", "7a1f2e", "b8863a", "a8823e"


class P(B.Parca):
    # ------------------------------------------------ Ekor eşyaları
    def yaz(s, metin, x, y, z, boy, renk, don=0, isik=0.0, kalin=.03, font=COOPER, aralik=1.0): s.yazi(metin, x, y, z, boy, renk, isik, kalin, don, aralik, font=I.font(font))
    def cam4(s, a, b, z0, z1, kati=.05): s.cam([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], kati)
    def oturak(s, x, y, z=.46, don=0):
        with s.yer(x, y, 0, don): s.otur.append((s.y[-1].copy(), (0, 0, z), (.5, .5, .5), 0))
    def masaustu(s, x, y, don=0, h=.75):
        """Peçetelik (siyah kutu), tuzluk, kürdan / şeker bardağı."""
        with s.yer(x, y, h, don):
            s.kutu((0, 0, .075), (.1, .17, .15), "1b1a1c", gen=1, yuz="xXyYZ"); s.kutu((0, 0, .165), (.03, .13, .04), "f4f2ec", gen=1, yuz="xXyYZ"); s.silindir(.02, .15, 0, .09, .022, "f4f2ec", n=7); s.silindir(-.03, .2, 0, .09, .022, "f4f2ec", n=7); s.silindir(.0, -.16, 0, .08, .042, "f1efe9", n=9, ust=False); [s.boru((.0 + .02 * math.cos(q), -.16 + .02 * math.sin(q), .02), (.03 * math.cos(q), -.16 + .03 * math.sin(q), .14), .006, "c9a35a", n=3) for q in (0, 1.6, 3.1, 4.7)]
    def koltuk4(s, x, y, don=0, otur=True):
        """Salondaki koyu kahve deri, tel ayaklı kolçaklı koltuk; yüzü +x."""
        c = "3a2a24"
        with s.yer(x, y, 0, don):
            s.kutu((.0, 0, .41), (.5, .5, .1), c, "duz", gen=1); K = [(.24, .27), (-.12, .29), (-.25, .2), (-.28, 0), (-.25, -.2), (-.12, -.29), (.24, -.27)]; H = [.6, .66, .78, .8, .78, .66, .6]; f = lambda i, o, z: (K[i][0] * (1 - o), K[i][1] * (1 - o), z)
            for i in range(6):
                s.yuz([f(i, 0, .34), f(i + 1, 0, .34), f(i + 1, 0, H[i + 1]), f(i, 0, H[i])][::-1], c); s.yuz([f(i, .2, .44), f(i + 1, .2, .44), f(i + 1, .16, H[i + 1]), f(i, .16, H[i])], c); s.yuz([f(i, 0, H[i]), f(i + 1, 0, H[i + 1]), f(i + 1, .16, H[i + 1]), f(i, .16, H[i])][::-1], c)
            for b in (-1, 1): s.yuz([(.24, b * .27, .34), (.24, b * .22, .34), (.24, b * .22, .6), (.24, b * .27, .6)][::-b], c); s.boru((.2, b * .2, .36), (.26, b * .24, .01), .009, "2a2a2c", n=4); s.boru((-.2, b * .2, .36), (-.26, b * .22, .01), .009, "2a2a2c", n=4); s.boru((.26, b * .24, .012), (-.26, b * .22, .012), .009, "2a2a2c", n=4)
        if otur: s.oturak(x, y, .46, don)
    def rattan(s, x, y, don=0, minder="a5552c", otur=True):
        """Terastaki koyu örgü sandalye; yüzü +x."""
        c = "3d3431"
        with s.yer(x, y, 0, don):
            [s.boru((a * .21, b * .22, 0), (a * .19, b * .21, .44), .019, c, n=4) for a in (-1, 1) for b in (-1, 1)]; s.kutu((0, 0, .425), (.46, .46, .05), c, "hali", gen=1); s.kutu((.01, 0, .475), (.42, .42, .055), minder, gen=1)
            for t in (0, 1):   # örgü arkalık: iki yüz
                q = [(-.2, -.22, .46), (-.2, .22, .46), (-.27, .21, .86), (-.27, -.21, .86)]; q = q if t == 0 else [(p[0] - .012, p[1], p[2]) for p in q][::-1]; s.yuz(q, c, "hali", [(0, 0), (.44, 0), (.44, .4), (0, .4)] if t == 0 else [(0, .4), (.44, .4), (.44, 0), (0, 0)])
            s.yol([(-.19, -.23, .44), (-.28, -.225, .86), (-.285, 0, .895), (-.28, .225, .86), (-.19, .23, .44)], .018, c, n=4); [s.yol([(-.23, b * .235, .66), (.17, b * .25, .655), (.2, b * .22, .44)], .02, c, n=4) for b in (-1, 1)]
        if otur: s.oturak(x, y, .5, don)
    def takim(s, x, y, don=0, tur="deri", en=1.3, der=.75, n=4, otur=(0, 3)):
        """Masa ve sandalyeleri. en: yerel x boyunca. n: 2 ya da 4 kişi."""
        with s.yer(x, y, 0, don):
            s.masa(0, 0, en, der, .75, WENGE, "232326", tip="x"); s.masaustu(0, 0, 90)
            yer = [(-en / 4 - .02, -der / 2 - .2, 90), (en / 4 + .02, -der / 2 - .2, 90), (-en / 4 - .02, der / 2 + .2, -90), (en / 4 + .02, der / 2 + .2, -90)] if n == 4 else [(0, -der / 2 - .2, 90), (0, der / 2 + .2, -90)]
            for i, (a, b, d) in enumerate(yer): j = s.r.uniform(-7, 7); (s.koltuk4 if tur == "deri" else s.rattan)(a, b, d + j, otur=i in otur, **({} if tur == "deri" else dict(minder=s.r.choice(("a5552c", "a5552c", "8f1f24")))))
    def pasta(s, x, y, z, r=.12, h=.1):
        c, u = s.r.choice((("4a2414", "2c140b"), ("f3e6cf", "f8f3e6"), ("8c1f22", "f3e6cf"), ("c98a3a", "7a4a22"), ("3a1c12", "c98a3a"), ("e9c9a8", "9c4a1f"), ("f5f0e6", "8c1f22"), ("6b3a1e", "f3e6cf"))); s.silindir(x, y, z, z + .008, r + .025, "c9a35a", n=10); s.silindir(x, y, z + .008, z + h, r, c, n=11, ust=False); s.silindir(x, y, z + h - .004, z + h, r, u, n=11); s.silindir(x, y, z + .01, z + .03, r + .006, u, n=11, ust=False)
        for i in range(5): a = math.tau * i / 5 + x * 9; s.kutu((x + r * .68 * math.cos(a), y + r * .68 * math.sin(a), z + h + .014), (.028, .028, .028), s.r.choice(("f8f3e6", "8c1f22", "2c140b")), gen=1, yuz="xXyYZ")
    def tepsi(s, x, y, z, en, boy, tur=None):
        """Baklava, ekler, kurabiye ya da böğürtlenli kare tepsisi. en: x, boy: y."""
        s.kutu((x, y, z + .008), (en, boy, .016), "b9bcc0", "metal", gen=1, yuz="xXyYZ"); c, h = tur or s.r.choice((("b9892f", .035), ("6f7f2a", .035), ("a8641f", .04), ("d9b04a", .035), ("4a2414", .04), ("e6cf9c", .04), ("7a1f22", .045), ("8f5a2a", .045))); a, b = max(2, int(en / .075)), max(2, int(boy / .075))
        for i in range(a):
            for j in range(b): s.kutu((x - en / 2 + en * (i + .5) / a, y - boy / 2 + boy * (j + .5) / b, z + .016 + h / 2), (en / a - .012, boy / b - .012, h), c, "duz", gen=1, yuz="xXyYZ")
    def pogaca(s, x, y, z, en, n=7, c=None):
        for i in range(n): q = c or s.r.choice(("b9742a", "a8621f", "c98a3f", "95541c")); a, b = x + s.r.uniform(-.13, .13), y - en / 2 + en * (i + .5) / n; h = s.r.uniform(.045, .07); s.silindir(a, b, z, z + h * .6, .05, q, n=7, r2=.055, ust=False); s.silindir(a, b, z + h * .6, z + h, .055, q, n=7, r2=.022)
    def tezgah(s, x, y, L, don=0, tur="pasta", der=1.0, h=1.36, uc=(1, 1)):
        """Ekor'un vitrini: altta teak şerit ve siyah parlak pano, üstte öne eğik cam, içeride ışıklı raflar. y boyunca uzanır, müşteri +x."""
        with s.yer(x, y, 0, don):
            f = der / 2; s.kutu((f - .06, 0, .06), (.04, L, .12), "2a2c30", yuz="X"); s.duzlem((f - .03, -L / 2, .12), (0, L, 0), (0, 0, .26), "9a6328", "ahsap", .5); s.duzlem((f, -L / 2, .38), (0, L, 0), (0, 0, .4), "121214", "lake", .5); s.kutu((f - .015, 0, .38), (.03, L, .012), "121214", yuz="xz", gen=2); s.kutu((f - .02, 0, .79), (.06, L, .02), "b5b8bc", "metal", yuz="XZz", gen=1)
            s.duzlem((-f, L / 2, 0), (0, -L, 0), (0, 0, h), "26282c", "metal", .8); s.kutu((0, 0, .77), (der, L, .02), "1b1b1e", yuz="Z", gen=.5); s.kati.append((s.y[-1].copy(), (0, 0, h / 2), (der, L, h)))
            for t in (-1, 1):
                if uc[(t + 1) // 2]: q = [(-f, t * L / 2, 0), (f, t * L / 2, 0), (f, t * L / 2, .79), (-f, t * L / 2, .79)]; s.yuz(q if t < 0 else q[::-1], "1b1b1e"); s.cam([(-f, t * L / 2, .79), (f, t * L / 2, .79), (f - .32, t * L / 2, h), (-f, t * L / 2, h)])
            s.kutu((-f + .34, 0, h), (.68, L, .02), "8d9296", "metal", gen=.6); s.kutu((f - .33, 0, h - .012), (.05, L, .035), "b5b8bc", "metal", gen=1); s.kutu((f - .4, 0, h - .03), (.03, L - .06, .015), (1, .93, .8), "isik", isik=2.4, yuz="zx", gen=3); s.kutu((-f + .62, 0, 1.09), (.02, L - .06, .012), (1, .93, .8), "isik", isik=2.0, yuz="zX", gen=3)
            nk = max(1, round(L / 1.55))
            for i in range(nk): y0, y1 = -L / 2 + L * i / nk, -L / 2 + L * (i + 1) / nk; s.cam([(f - .01, y0, .8), (f - .01, y1, .8), (f - .33, y1, h - .01), (f - .33, y0, h - .01)]); s.lamba(f - .38, (y0 + y1) / 2, h - .05, 17, (1, .9, .74), .12, "AREA", (-.2, 0, -1), y1 - y0)
            for i in range(nk + 1): y0 = -L / 2 + L * i / nk; y0 = min(max(y0, -L / 2 + .012), L / 2 - .012); s.boru((f - .01, y0, .79), (f - .33, y0, h - .01), .014, "a9adb1", "metal", 4)
            raf = [(.785, -.02, der - .12)] + ([(1.08, -f + .32, .58), (1.24, -f + .24, .42)] if tur == "firin" else [(1.08, -f + .32, .58)])
            for z, cx, w in raf[1:]: s.kutu((cx, 0, z), (w, L - .04, .012), "9fa6ab", "metal", gen=.8)
            y0 = -L / 2 + .14
            while y0 < L / 2 - .12:
                if tur == "firin": [s.pogaca(cx, y0 + .02, z + .006, .3, 5) for z, cx, w in raf]; y0 += .31; continue
                k = s.r.random(); en = .3
                [s.tepsi(cx, y0 + .02, .787, .34, .26) for cx in (.22, -.17)]
                if k < .8: s.pasta(raf[1][1] + .06, y0 + .02, 1.088, .115, s.r.uniform(.08, .12))
                else: s.tepsi(raf[1][1] + .02, y0 + .02, 1.088, .4, .25, ("e6cf9c", .05))
                y0 += en
    def ekmekstand(s, x, y):
        """Dört katlı yuvarlak ahşap ekmek standı."""
        a = "9a6328"; s.kutu((x, y, .95), (.2, .2, 1.5), a, "ahsap", gen=.4, yuz="xXyYZ"); s.kati.append((s.y[-1].copy(), (x, y, .8), (1.0, 1.0, 1.6)))
        for z, r in ((.2, .74), (.68, .54), (1.1, .42), (1.55, .27)):
            s.silindir(x, y, z, z + .1 if z < .3 else z + .02, r * .93, a, "ahsap", 18, r, ust=True, alt=True); s.silindir(x, y, z + (.1 if z < .3 else .02), z + (.17 if z < .3 else .07), r, "ece7dc", n=18, ust=False); zt = z + (.105 if z < .3 else .025); s.silindir(x, y, zt - .003, zt, r - .02, "e4ddcf", n=18); k = int(r * 13)
            for i in range(k):
                q = math.tau * i / k; c = s.r.choice(("8c1f1c", "9c6a34", "b07a3c", "7a4a22", "a3252a", "c79a5a")) if z < 1.2 else "8a6236"
                with s.yer(x + (r - .15) * math.cos(q), y + (r - .15) * math.sin(q), zt, math.degrees(q) + 90 + s.r.uniform(-12, 12)): w, h = (.27, .12) if z < 1.2 else (.1, .19); K = [(.07 * math.cos(math.pi * (e / 5)) , h * (.25 + .75 * math.sin(math.pi * e / 5)) if 0 < e < 5 else 0) for e in range(6)]; [s.yuz([(-w / 2, a[0], a[1]), (-w / 2, b_[0], b_[1]), (w / 2, b_[0], b_[1]), (w / 2, a[0], a[1])], c) for a, b_ in zip(K, K[1:])]; [s.yuz([(e * w / 2, K[t][0], K[t][1]) for t in u][::e], c) for e in (1, -1) for u in ((0, 1, 4, 5), (1, 2, 3, 4))]; s.kutu((0, -.067, h * .42), (w * .5, .012, h * .4), "efe6d2", gen=1, yuz="y")
        for i in range(4): q = math.tau * i / 4 + .4; s.silindir(x + .5 * math.cos(q), y + .5 * math.sin(q), 0, .1, .035, "2a2c30", n=8)
        s.silindir(x, y, .1, .2, .5, a, "ahsap", 8, .66, ust=False)
    def logo(s, x, y, z, don=0, b=1.0, renk=(BORDO, "b8924a")):
        """Duvardaki EKOR arması: altın zemin üstünde bordo kemer, fırıncı, buğday başağı, üç yıldız, kurdele."""
        r0, r1 = renk
        with s.yer(x, y, z, don):
            def lv(P, c, o): k = .012 + .006 * o; P = [(k, u * b, v * b) for u, v in P]; [s.yuz([P[0], P[i], P[i + 1]], c, "metal" if c == r1 else "duz") for i in range(1, len(P) - 1)]
            yay = lambda r, a0, a1, n=18, cy=.12: [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
            lv(yay(.47, 0, 360, 28), r1, 0); lv([(-.55, -.46), (.55, -.46), (.55, -.12), (-.55, -.12)], r1, 0.5)
            D_, E_ = yay(.44, 0, 180), yay(.33, 0, 180); [lv([D_[i], D_[i + 1], E_[i + 1], E_[i]], r0, 1) for i in range(18)]; lv([(.12, .06), (.44, .06), (.44, .13), (.12, .13)], r0, 1); lv([(-.44, .0), (-.33, .02), (-.33, .13), (-.44, .13)], r0, 1)
            lv([(-.17, -.08), (.03, -.08), (.05, .14), (-.03, .22), (-.12, .22), (-.2, .12)], "8a6a30", 1.5); lv(yay(.055, 0, 360, 10, .27), "e2c48a", 2); lv([(-.06, .3), (.06, .3), (.09, .37), (.03, .41), (-.05, .41), (-.09, .37)], "e8d9b4", 2); lv([(-.24, .04), (.26, .0), (.26, .025), (-.24, .07)], r0, 2); lv([(.08, .06), (.22, .06), (.22, .22), (.08, .22)], "8a6a30", 1.2)
            for u, v0, h in ((.47, -.02, .36), (.55, -.04, .26)):   # başaklar
                for i in range(6):
                    for t in (-1, 1): c_, d_ = u + t * .028, v0 + h * i / 6; lv([(c_ - t * .02, d_), (c_ + t * .03, d_ + .035), (c_ + t * .012, d_ + .085), (c_ - t * .016, d_ + .05)], r1 if t > 0 else "8a6a30", 1.4)
            for u, v, q in ((-.24, .68, .3), (0, .73, 0), (.24, .68, -.3)):   # yıldızlar
                for rr, c, o in ((.085, r1, 1), (.062, r0, 2)): W = [(u + (rr if i % 2 == 0 else rr * .42) * math.cos(math.pi / 2 + q + math.pi * i / 5), v + (rr if i % 2 == 0 else rr * .42) * math.sin(math.pi / 2 + q + math.pi * i / 5)) for i in range(10)]; [lv([(u, v), W[i], W[(i + 1) % 10]], c, o) for i in range(10)]
            lv([(-.62, -.47), (.62, -.47), (.7, -.4), (.62, -.33), (-.62, -.33), (-.7, -.4)], r0, 2); s.yaz("EKOR", .024 + .006 * 1, 0, -.2 * b, .2 * b, r0, kalin=.012, aralik=1.0); s.yaz("Bir Lezzet", .034, 0, -.4 * b, .07 * b, "e8d9b4", kalin=.006, font="ROCKBI.TTF")
    def kasetklima(s, x, y, z):
        s.kutu((x, y, z - .025), (.95, .95, .05), "f1efe9", gen=2, yuz="xXyYz"); s.kutu((x, y, z - .055), (.5, .5, .012), "dcdad4", gen=2, yuz="xXyYz"); [s.kutu((x + a * .36, y + b * .36, z - .052), (.09 if a else .5, .09 if b else .5, .006), "2a2c30", gen=2, yuz="z") for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    def dolap2(s, x, y, don=0, renk="b3221f", en=.68, h=1.98, led=(1, 1, 1)):
        """Cam kapılı içecek dolabı; raflarda gerçek şişeler."""
        with s.yer(x, y, 0, don):
            f = .31; s.kati.append((s.y[-1].copy(), (0, 0, h / 2), (.62, en, h))); s.kutu((0, 0, h / 2), (.62, en, h), "26282c", yuz="xyYZ", gen=1); s.duzlem((f, -en / 2, h - .3), (0, en, 0), (0, 0, .3), renk, "isik", 1, .75); s.duzlem((f, -en / 2, 0), (0, en, 0), (0, 0, .22), "1b1b1e", gen=1); s.duzlem((-.2, -en / 2 + .03, .22), (0, en - .06, 0), (0, 0, h - .52), "dfe6ea", gen=.6, isik=0)
            [s.kutu((f - .01, b * (en / 2 - .02), h / 2 - .04), (.03, .04, h - .52), "1b1b1e", gen=2) for b in (-1, 1)]; s.cam([(f, -en / 2 + .04, .22), (f, en / 2 - .04, .22), (f, en / 2 - .04, h - .3), (f, -en / 2 + .04, h - .3)]); s.lamba(.2, 0, h - .34, 12, (.92, .97, 1), .1, "AREA", (-.3, 0, -1), en - .1)
            for i in range(5):
                z = .24 + (h - .56) * i / 5; s.kutu((.04, 0, z), (.46, en - .06, .012), "aeb4b8", yuz="XZ", gen=2); n = 7
                for j in range(n): c = s.r.choice(("7a1512", "2b1510", "1f6b3a", "d9791f", "2456a0", "dfe6ea", "c9b23a")) ; yb = -en / 2 + .08 + (en - .16) * j / (n - 1); s.silindir(.18, yb, z + .006, z + .15, .031, c, n=7, ust=False); s.silindir(.18, yb, z + .15, z + .2, .031, c, n=7, r2=.012); s.silindir(.18, yb, z + .2, z + .222, .014, "f1efe9", n=5)
    def firin(s, x, y, don=0):
        """Paslanmaz döner fırın: camlı kapak, üstünde davlumbaz."""
        with s.yer(x, y, 0, don):
            s.kutu((0, 0, 1.05), (.9, 1.15, 2.1), "b9bcc0", "metal", True, gen=.6); s.kutu((.47, 0, 2.02), (.06, 1.19, .3), "9ba0a4", "metal", gen=1); s.kutu((.462, 0, 1.18), (.02, .62, 1.15), "17181a", yuz="X", gen=.5); s.kutu((.475, 0, 1.18), (.01, .5, .98), "5a3512", "isik", isik=.6, yuz="X", gen=.5); [s.kutu((.485, 0, .78 + .2 * i), (.01, .5, .015), "2a2c30", yuz="X", gen=1) for i in range(5)]; s.boru((.52, .38, .7), (.52, .38, 1.6), .018, "d4d7da", "metal", 6); s.kutu((.47, -.45, 1.45), (.02, .16, .5), "26282c", yuz="X", gen=1); s.kutu((.485, -.45, 1.6), (.01, .1, .06), (.9, .2, .1), "isik", isik=1.4, yuz="X", gen=1)
            for i in range(3): s.pogaca(.4, 0, .8 + .4 * i, .4, 4)
    def celikdolap(s, x, y, don=0, en=.75, h=1.95):
        with s.yer(x, y, 0, don): s.kutu((0, 0, h / 2 + .05), (.72, en, h - .1), "b9bcc0", "metal", True, gen=.6); s.kutu((.365, 0, h * .55), (.01, en - .06, h - .5), "c9cccf", "metal", yuz="X", gen=.6); s.boru((.41, -en / 2 + .1, .8), (.41, -en / 2 + .1, 1.35), .015, "8d9296", "metal", 5); s.kutu((.368, 0, h - .1), (.012, .24, .07), "17181a", yuz="X", gen=1)
    def tavanpervane(s, x, y, z, a=20):
        s.silindir(x, y, z, z + .35, .018, "ece7dc", n=6); s.silindir(x, y, z + .28, z + .36, .06, "ece7dc", n=10); s.silindir(x, y, z - .07, z + .05, .13, "ece7dc", n=14, alt=True); s.silindir(x, y, z - .12, z - .07, .07, "ece7dc", n=12, r2=.12, alt=True)
        for i in range(3):
            q = math.radians(a + 120 * i); d, n = Vector((math.cos(q), math.sin(q), 0)), Vector((-math.sin(q), math.cos(q), .12)); c = Vector((x, y, z - .03)); W = [c + d * .16 - n * .05, c + d * .78 - n * .075, c + d * .78 + n * .075, c + d * .16 + n * .05]; s.yuz([tuple(v) for v in W], "ece7dc"); s.yuz([tuple(v) for v in W[::-1]], "ece7dc")
    def floresan(s, x, y, z, don=0, L=1.25, guc=26):
        with s.yer(x, y, z, don): s.kutu((0, 0, 0), (.12, L, .05), "d9d6cc", gen=2); s.kutu((0, 0, -.035), (.07, L - .06, .03), (1, .97, .9), "isik", isik=1.5, gen=2, yuz="xXz"); s.lamba(0, 0, -.08, guc, (1, .95, .86), .1, "AREA", (0, 0, -1), L)
    def servisdolap(s, x, y, don=0, L=1.4):
        """Terastaki ceviz servis dolabı: çekmeceler, üstünde su, bardak, sos."""
        with s.yer(x, y, 0, don):
            s.kutu((0, 0, .48), (.5, L, .96), WENGE, "ahsap", True, gen=.5); s.kutu((0, 0, .975), (.54, L + .04, .03), "3a2418", "ahsap", gen=.6)
            for i in range(2): yb = (i - .5) * L / 2; [s.kutu((.255, yb, z), (.012, L / 2 - .03, h), "553526", "ahsap", gen=1) or s.boru((.28, yb - .12, z + dz), (.28, yb + .12, z + dz), .009, "c3c7cb", "metal", 5) for z, h, dz in ((.86, .15, 0), (.69, .15, 0), (.32, .54, .18))]
            for i in range(9): c = s.r.choice(("cfe0e6", "cfe0e6", "5a6b1f", "b07a3c", "f1efe9")); a, b = s.r.uniform(-.16, .16), -L / 2 + .12 + (L - .24) * i / 8; s.silindir(a, b, .99, 1.14, .032, c, n=8, ust=False); s.silindir(a, b, 1.14, 1.22, .032, c, n=8, r2=.012)
    # ------------------------------------------------ kutupsal parçalar (yuvarlak salon). a: derece
    def hk(s, r0, r1, a0, a1, z0, z1=None, renk="krem", desen="duz", tavan=False, gen=.7, kati=False, isik=0.0, uv="duz", bol=0):
        """Halka dilimi: r0'da z0, r1'de z1. tavan: aşağı bakar. uv: duz (metre) ya da yay (açı, yarıçap)."""
        z1 = z0 if z1 is None else z1; n = bol or max(2, round(math.radians(a1 - a0) * r1 / gen)); m = max(1, round((r1 - r0) / gen)); X = lambda r, a, z: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
        for j in range(m):
            ra, rb = r0 + (r1 - r0) * j / m, r0 + (r1 - r0) * (j + 1) / m; za, zb = z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m
            for i in range(n):
                b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; q = [X(ra, b0, za), X(rb, b0, zb), X(rb, b1, zb), X(ra, b1, za)]; u = [(p[0], p[1]) for p in q] if uv == "duz" else [(math.radians(b0) * r1, ra), (math.radians(b0) * r1, rb), (math.radians(b1) * r1, rb), (math.radians(b1) * r1, ra)]
                if ra < 1e-3: q, u = q[1:], u[1:]; q[2] = (0, 0, za); u[2] = (0, 0)
                if tavan: q, u = q[::-1], u[::-1]
                s.yuz(q, renk, desen, u, isik)
        if kati:
            n = max(3, round((a1 - a0) / 9))
            for i in range(n): b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; q = [X(max(r0, .01), b0, z0), X(r1, b0, z1), X(r1, b1, z1), X(max(r0, .01), b1, z0)]; s.kyuz.append([tuple(s.y[-1] @ Vector(p)) for p in (q[::-1] if tavan else q)])
    def sd(s, r, a0, a1, z0, z1, renk, desen="duz", ice=True, gen=.7, kati=0, isik=0.0, r2=None):
        """Silindir duvar; ice: merkeze bakar. kati: çarpışma kalınlığı. r2: üst yarıçap."""
        r2 = r if r2 is None else r2; n = max(1, round(math.radians(a1 - a0) * r / gen)); m = max(1, round((z1 - z0) / gen)); C = lambda a: (math.cos(math.radians(a)), math.sin(math.radians(a)))
        for i in range(n):
            b0, b1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; c0, c1 = C(b0), C(b1); u0, u1 = math.radians(b0) * r, math.radians(b1) * r
            for j in range(m):
                ra, rb = r + (r2 - r) * j / m, r + (r2 - r) * (j + 1) / m; za, zb = z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m; q = [(c0[0] * ra, c0[1] * ra, za), (c1[0] * ra, c1[1] * ra, za), (c1[0] * rb, c1[1] * rb, zb), (c0[0] * rb, c0[1] * rb, zb)]; u = [(u0, za), (u1, za), (u1, zb), (u0, zb)]; N = [(*c0, 0), (*c1, 0), (*c1, 0), (*c0, 0)]
                if ice: q, u, N = q[::-1], u[::-1], [(-x, -y, z) for x, y, z in N]
                s.yuz(q, renk, desen, u, isik, N)
        if kati:
            n = max(1, round((a1 - a0) / 9)); d = kati / 2 * (1 if ice else -1)
            for i in range(n): c0, c1 = C(a0 + (a1 - a0) * i / n), C(a0 + (a1 - a0) * (i + 1) / n); s.engel((c0[0] * (r + d), c0[1] * (r + d)), (c1[0] * (r + d), c1[1] * (r + d)), z0, z1, kati)
    def kusak(s, r, a0, a1, z0, z1, cik, renk, desen="metal", ice=True, gen=1.2, isik=0.0):
        """Duvardan çıkan silme halkası."""
        d = -cik if ice else cik; s.sd(r + d, a0, a1, z0, z1, renk, desen, ice, gen, isik=isik); lo, hi = sorted((r, r + d)); s.hk(lo, hi, a0, a1, z1, None, renk, desen, gen=gen); s.hk(lo, hi, a0, a1, z0, None, renk, desen, tavan=True, gen=gen)
    def kutupta(s, r, a, z=0, don=0): x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a)); return s.yer(x, y, z, a + don)
    def yildiz(s, x, y, z, r, don=0, n=8, renk=(1, .78, .4), isik=2.6, orta="b3221f", kal=.03):
        """Atom çağı yıldızı: uzun ve kısa sivri kollar (yüzü +x)."""
        with s.yer(x, y, z, don):
            for i in range(n * 2):
                a = math.pi * i / n; R_ = r if i % 2 == 0 else r * .55; w = r * .055; c, d = math.cos(a), math.sin(a); s.yuz([(kal, -d * w, c * w), (kal, d * w, -c * w), (kal * .5, c * R_, d * R_)], renk, "isik" if isik else "metal", None, isik)
            k = 14; s_ = [(kal + .02, r * .14 * math.cos(math.tau * i / k), r * .14 * math.sin(math.tau * i / k)) for i in range(k)]; [s.yuz([(kal + .03, 0, 0), s_[i], s_[(i + 1) % k]], orta, "isik", None, 1.2) for i in range(k)]
    def ampuller(s, P, r=.035, renk=(1, .82, .5), isik=3.0):
        """Tabela kenarındaki ampuller: P noktaları."""
        for x, y, z in P: s.kutu((x, y, z), (r * 1.6, r * 1.6, r * 1.6), renk, "isik", isik=isik, gen=9)
