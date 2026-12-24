"""Prime Living lobisi (zemin kat ortası). Bina ekseninde, z = 0 lobi döşemesi. Fotoğraflardaki düzen: krem mermer, döner kapı önünde yuvarlak desen,
ceviz kaplı sütunlar, siyah mermer süpürgelik kuşağı, basamaklı beyaz tavan, siyah tezgâhlı beyaz resepsiyon, mor oturma grubu, camlı etüt odası."""
import math
from bina_kit import kapi, pencere, Matrix
H = 2.92; CEVIZ, MOR, SIYAH, CER = "5a3a26", "5b3a86", "1b1b1e", "3a3c42"; YK, YG = 20.1, 6.92; DX, DY, DR = 4.85, 19.6, 1.25   # kuzey ve güney cam hattı, döner kapı
KAPILAR = []
def _cift(c, y, yazi, z=.62): KAPILAR.extend([dict(model="KANAT_CAM", x=c - .98, y=y, z=z, don=0, en=.98, boy=2.32, grup="sabit", oda=-1, yazi=yazi, es=1), dict(model="KANAT_CAM", x=c + .98, y=y, z=z, don=180, en=.98, boy=2.32, grup="sabit", oda=-1, yazi=yazi, es=-1)])
_cift(1.9, YK, "Cam kapı"); _cift(7.8, YK, "Cam kapı"); _cift(4.85, YG, "Cam kapı"); KAPILAR.append(dict(model="KANAT_CAM", x=-9.99, y=8.525, z=.62, don=0, en=.98, boy=2.32, grup="sabit", oda=-1, yazi="Etüt odası"))


def camhat(o, y, x0, x1, kapilar, h, bos=()):
    """y hattında yerden tavana cam cephe; kapilar: (başlangıç, bitiş) kapı boşlukları, bos: camsız aralıklar (döner kapı)."""
    xs = sorted({x0, x1} | {v for k in list(kapilar) + list(bos) for v in k}); o.kutu(((x0 + x1) / 2, y, h - .04), (x1 - x0, .09, .08), CER); o.kutu(((x0 + x1) / 2, y, 2.36), (x1 - x0, .08, .07), CER)
    for a, b in zip(xs, xs[1:]):
        acik = any(k[0] <= (a + b) / 2 <= k[1] for k in list(kapilar) + list(bos)); n = max(1, round((b - a) / 1.3)); [o.cam([(a + (b - a) * i / n, y, 2.4), (a + (b - a) * (i + 1) / n, y, 2.4), (a + (b - a) * (i + 1) / n, y, h - .08), (a + (b - a) * i / n, y, h - .08)]) or (i and o.kutu((a + (b - a) * i / n, y, (2.4 + h) / 2), (.05, .07, h - 2.4), CER)) for i in range(n)]
        if not acik: o.kutu(((a + b) / 2, y, .05), (b - a, .08, .1), CER); [o.cam([(a + (b - a) * i / n, y, .1), (a + (b - a) * (i + 1) / n, y, .1), (a + (b - a) * (i + 1) / n, y, 2.33), (a + (b - a) * i / n, y, 2.33)]) or (i and o.kutu((a + (b - a) * i / n, y, 1.2), (.05, .07, 2.3), CER)) for i in range(n)]; o.engel((a, y), (b, y), 0, h)
    for x in xs: o.kutu((x, y, h / 2), (.07, .09, h), CER, kati=True) if not any(k[0] < x < k[1] for k in bos) else None
    o.engel((x0, y), (x1, y), 2.36, h)


def disk(o, x, y, r0, r1, renk, z, n=48, desen="duz"):
    for i in range(n): a, b = math.tau * i / n, math.tau * (i + 1) / n; P = [(x + r0 * math.cos(a), y + r0 * math.sin(a), z), (x + r1 * math.cos(a), y + r1 * math.sin(a), z), (x + r1 * math.cos(b), y + r1 * math.sin(b), z), (x + r0 * math.cos(b), y + r0 * math.sin(b), z)]; P = P if r0 > .001 else P[1:3] + [(x, y, z)]; o.yuz(P, renk, desen, [(p[0], p[1]) for p in P])
def madalyon(o, x, y, R=2.5):
    disk(o, x, y, R - .32, R, "4a2c1c", .004, desen="bmermer"); disk(o, x, y, R - .42, R - .32, "c9a56a", .004); disk(o, x, y, 0, R - .42, "f3ebdb", .004, desen="bmermer"); r = R - .46
    for i in range(16):   # iç içe iki yıldız: yarısı koyu, yarısı açık üçgenler
        a = math.tau * i / 16; u = r if i % 2 == 0 else r * .62; k = r * .30; m = math.tau / 32; uc = (x + u * math.cos(a), y + u * math.sin(a), .007)
        for t, c in ((1, "6b3a25"), (-1, "d8b98a")): q = (x + k * math.cos(a + t * m * 1.9), y + k * math.sin(a + t * m * 1.9), .007); P = [(x, y, .007), uc, q] if t > 0 else [(x, y, .007), q, uc]; o.yuz(P, c, "bmermer", [(p[0], p[1]) for p in P])
    disk(o, x, y, 0, r * .16, "4a2c1c", .009, 24, "bmermer")


def sutun(o, x, y, b=.72):
    o.kutukati((x, y, H / 2), (b, b, H)); o.kutu((x, y, .09), (b + .06, b + .06, .18), SIYAH, "smermer", yuz="xXyYZ"); o.kutu((x, y, 1.27), (b, b, 2.18), CEVIZ, "ahsap", yuz="xXyY"); o.kutu((x, y, 2.4), (b + .05, b + .05, .08), CEVIZ, "ahsap", yuz="xXyYzZ"); o.kutu((x, y, 2.68), (b - .06, b - .06, .5), "f2f0ea", yuz="xXyY")
    for d in range(4):   # beyaz zikzak kuşak
        with o.yer(x, y, 0, 90 * d):
            n = 6; w = b / n
            for i in range(n): u = -b / 2 + w * i; z0, z1 = (1.42, 1.56) if i % 2 == 0 else (1.56, 1.42); o.yuz([(b / 2 + .004, u, z0), (b / 2 + .004, u + w, z1), (b / 2 + .004, u + w, z1 + .12), (b / 2 + .004, u, z0 + .12)], "f4f1ea"); o.yuz([(b / 2 + .004, u, z0 - .22), (b / 2 + .004, u + w, z1 - .22), (b / 2 + .004, u + w, z1 - .17), (b / 2 + .004, u, z0 - .17)], "f4f1ea")


def resepsiyon(o, x, y, L):
    """Lobiye (-x) bakan tezgâh: beyaz gövde, eğik ceviz çıtalar, siyah mermer üst; arkasında ceviz latalı duvar ve yazı."""
    o.kutu((x, y, .55), (.62, L, 1.1), "f6f5f2", kati=True); o.kutu((x - .06, y, 1.13), (.86, L + .1, .06), SIYAH, "smermer"); o.kutu((x + .55, y, .75), (.6, L, .04), CEVIZ, "ahsap"); o.kutu((x - .32, y, .07), (.02, L, .14), SIYAH, "smermer", yuz="x")
    for i in range(int(L / .42)):   # eğik ceviz lata
        a = y - L / 2 + .2 + .42 * i; P = [(x - .318, a + .1, .16), (x - .318, a, .16), (x - .318, a + .2, 1.05), (x - .318, a + .3, 1.05)]; o.yuz(P, CEVIZ, "ahsap") if a + .3 < y + L / 2 else None
    o.kutu((x - .325, y, 1.02), (.012, L - .1, .03), (1, .9, .7), "isik", isik=1.6, yuz="xzZ"); o.lamba(x - .5, y, .95, 9 * L, (1, .9, .7), .1, "AREA", (-.4, 0, -1), L)
    for s in (-1, 1): o.kutu((x - .05, y + s * (L / 2 + .22), .62), (.75, .4, 1.24), SIYAH, "smermer", kati=True)
    for a in (-1.3, .6): o.kasa(x + .5, y + a, .78, 0); o.doner(x + 1.15, y + a, 180, SIYAH)
    o.silindir(x - .1, y + 2.1, 1.16, 1.36, .07, "f4f4f2", n=12); [o.yapraklar(Vec(x - .1, y + 2.1, 1.34), Vec(math.cos(k) * .4, math.sin(k) * .4, .9).normalized(), .34, .07, "yaprak2") for k in range(7)]; o.kutu((x - .12, y - 2.0, 1.17), (.22, .3, .02), "f1efe9"); o.kutu((x - .2, y - .3, 1.24), (.03, .34, .16), CEVIZ, "ahsap"); o.yazi("RESEPSİYON", x - .217, y - .3, 1.24, .045, "f3efe6", don=180, kalin=.002)
from mathutils import Vector
def Vec(*a): return Vector(a)


def lobi(o):
    import prime as P; o.h = H
    C = [(-15.7, 10.4), (-15.45, 10.4), (-15.45, 15.25), (-11.35, 15.25), (-11.35, 19.95), (.3, 19.95), (9.4, 19.95), (16.2, 19.95), (16.2, 10.4), (19.75, 10.4), (19.75, 15.25), (23.9, 15.25), (23.9, 10.4), (24, 10.4), (24, 8.6), (15.7, 8.6), (15.7, .3), (13.9, .3), (13.9, 8.6), (8.35, 8.6), (8.35, 7.05), (1.35, 7.05), (1.35, 8.6), (-5.6, 8.6), (-5.6, .3), (-7.4, .3), (-7.4, 8.6), (-15.7, 8.6)]
    kat = [(0, .96, SIYAH, "smermer"), (.96, 1.02, CEVIZ, "ahsap"), (1.02, H, "f4f1ea", "duz")]; pc = lambda s: dict(pencere(s, 2.55, .43, 2.38), yanak="f4f3ef")
    dl = P.delikler(C, [(x, 8.6, 1.02, 2.12) for b in "BD" for x in P.ASANSOR[b]] + [(P.MERDIVEN["B"], 15.25), (P.MERDIVEN["D"], 15.25)]); dl[4] = [pc(11.35 + x) for x in (-8.8, -5.45, -2.1)]; dl[6] = [pc(x - 9.4) for x in (11.1, 14.45)]
    o.cevre(C, kat, dl, (5, 13, 16, 20, 24, 26, 27), der=.18, pervaz=None)
    for i in (13, 16, 24, 27): a, b = C[i], C[(i + 1) % len(C)]; o.duzlem((*a, P.KY), (b[0] - a[0], b[1] - a[1], 0), (0, 0, H - P.KY), "f4f1ea")
    for x in (-8.8, -5.45, -2.1, 11.1, 14.45): o.dograma(x, 20.06, .43, 2.55, 1.95, bol=3); o.kutu((x, 19.98, .415), (2.65, .3, .03), SIYAH, "smermer"); o.lamba(x, 19.9, 1.4, 120, (.9, .95, 1), 1.8, "AREA", (0, -1, -.15), 2.4); o.tul(x, 19.86, .02, 2.75, 2.68, 0, renk=None, fon="b5a793", fon_en=.34)
    # döşeme
    KR = "efe6d4"
    for q in ((-15.7, 8.6, 24, 10.4), (-11.35, 10.4, 16.2, 19.95), (-15.45, 10.4, -11.35, 15.25), (19.75, 10.4, 23.9, 15.25), (-7.4, .3, -5.6, 8.6), (13.9, .3, 15.7, 8.6), (1.35, 6.75, 8.35, 8.6), (-15.45, .55, -7.55, 8.6), (.3, 19.95, 9.4, 20.22)): o.zemin(*q, KR if q[3] != 8.6 or q[0] == 1.35 else P.KZ, "karo", gen=.6)
    for R in ([(-11.35, 10.4), (-11.35, 19.95)], [(16.2, 19.95), (16.2, 10.4)]): P.serit_yer(o, R)
    madalyon(o, 4.85, 14.4)
    for x0, y0, x1, y1 in ((-10.4, 11.3, -2.1, 19.0),): [o.duzlem((a, b, .004), (c, 0, 0), (0, d, 0), "4a2c1c", "bmermer", 2) for a, b, c, d in ((x0, y0, x1 - x0, .14), (x0, y1 - .14, x1 - x0, .14), (x0, y0 + .14, .14, y1 - y0 - .28), (x1 - .14, y0 + .14, .14, y1 - y0 - .28))]
    # tavan: üç bölmeli basamaklı, geçişlerde düz ve spotlu
    for x0, x1 in ((-11.35, -1.0), (-1.0, 10.7), (10.7, 16.2)):
        o.kademe(x0, 10.4, x1, 19.95, H, 1.0 if x1 - x0 > 6 else .8, .16, guc=9); nx = 3 if x1 - x0 > 6 else 2; [o.spot2(x0 + (x1 - x0) * (i + .5) / nx, y, H, 24, (1, .93, .82), .08) for i in range(nx) for y in (12.6, 15.2, 17.8)]; o.panel((x0 + x1) / 2, 13.9, 0.1, .85, .85, (.92, .93, .94), H + .004) if x1 - x0 > 6 else None
    for q in ((-15.7, 8.6, 24, 10.4), (-15.45, 10.4, -11.35, 15.25), (19.75, 10.4, 23.9, 15.25), (1.35, 6.75, 8.35, 8.6)): o.tavan(*q, H, "f4f3ef"); n = max(1, round((q[2] - q[0]) / 2.6)); m = max(1, round((q[3] - q[1]) / 2.6)); [o.spot2(q[0] + (q[2] - q[0]) * (i + .5) / n, q[1] + (q[3] - q[1]) * (j + .5) / m, H, 30, (1, .94, .85), .08) for i in range(n) for j in range(m)]
    for q in ((-7.4, .3, -5.6, 8.6), (13.9, .3, 15.7, 8.6)): o.tavan(*q, H, "f4f3ef"); [o.spot2((q[0] + q[2]) / 2, y, H, 28) for y in (1.6, 4.4, 7.2)]
    o.tavan(.3, 19.95, 9.4, 20.22, 2.78, kati=False); o.duzlem((.3, 19.95, 2.78), (9.1, 0, 0), (0, 0, H - 2.78), "f4f1ea"); o.duzlem((8.35, 7.05, 2.78), (-7, 0, 0), (0, 0, H - 2.78), "f4f1ea")
    for x, y0, y1 in ((.3, 19.95, 20.22), (9.4, 19.95, 20.22)): s = x < 1; a, b = ((x, y0), (x, y1)) if s else ((x, y1), (x, y0)); o.dv(a, b, [(0, 2.78, "f4f1ea", "duz")], der=0)
    # cam cepheler
    camhat(o, YK, .3, 9.4, ((.92, 2.88), (6.82, 8.78)), 2.78, ((DX - DR, DX + DR),)); camhat(o, YG, 1.35, 8.35, ((3.87, 5.83),), 2.78)
    o.lamba(4.85, 19.8, 1.5, 150, (.9, .95, 1), 2.4, "AREA", (0, -1, -.12), 8.6); o.lamba(4.85, 7.15, 1.5, 90, (.92, .96, 1), 2.4, "AREA", (0, 1, -.12), 6.6)
    # döner kapının camlı davulu
    o.silindir(DX, DY, 2.34, 2.62, DR + .06, CER, n=40, alt=True); o.silindir(DX, DY, 0, .006, DR, "2b2d32", "hali", n=40); o.silindir(DX, DY, .0, 2.34, .05, CER, n=10); o.kutukati((DX, DY, 1.2), (.2, .2, 2.4)); o.kutukati((DX, DY, 2.5), (2.4, 2.4, .3))
    for bas in (-46, 134):
        n = 8; q = [(DX + DR * math.cos(math.radians(bas + 92 * i / n)), DY + DR * math.sin(math.radians(bas + 92 * i / n))) for i in range(n + 1)]
        for a, b in zip(q, q[1:]): o.cam([(*a, .08), (*b, .08), (*b, 2.34), (*a, 2.34)], .06); o.boru((*a, .04), (*b, .04), .04, CER, n=6)
        [o.kutu((*q[i], 1.17), (.07, .07, 2.34), CER) for i in (0, n)]
    [sutun(o, x, y) for x in (-1.0, 10.7) for y in (11.2, 16.4)]
    # resepsiyon ve arkası
    resepsiyon(o, 12.7, 15.0, 4.8)
    for i in range(26): o.kutu((16.16, 12.6 + .19 * i, H / 2 + .05), (.07, .1, H - .15), CEVIZ, "ahsap", yuz="xyY", gen=1.2)
    o.kutu((16.1, 15.0, 1.95), (.04, 3.9, .75), "f6f5f2", yuz="xyYzZ"); o.yazi("PRIME LIVING", 16.075, 15.0, 2.02, .36, MOR, don=180, kalin=.03); o.yazi("LUXURY STUDENT HOUSING", 16.075, 15.0, 1.7, .11, CEVIZ, don=180, kalin=.01); o.lamba(15.6, 15.0, 2.6, 30, (1, .92, .8), .2, "AREA", (.6, 0, -.6), 3.6)
    for y, ad in ((11.5, "MÜDÜR"), (18.6, "MUHASEBE")):
        with o.yer(16.2, y, 0, 180): o.kutu((.02, 0, 1.08), (.04, 1.1, 2.18), CEVIZ, "ahsap", yuz="XyYZ"); o.kutu((.035, 0, 1.03), (.04, .9, 2.06), "f8f7f4", yuz="X"); o.kutu((.07, -.36, 1.02), (.03, .12, .02), "c3c7cb", "metal"); o.kutu((.045, 0, 1.62), (.02, .34, .1), CEVIZ, "ahsap", yuz="XyYzZ"); o.yazi(ad, .057, 0, 1.62, .045, "f3efe6", kalin=.002)
    # asansör önleri, çağırma, yazılar
    P.as_on(o, "B"); P.as_on(o, "D"); [o.cikis(x, y, 2.6, d) for x, y, d in ((-13.4, 15.05, 90), (21.85, 15.05, 90), (4.85, 10.5, 90))]
    # oturma grubu: siyah deri takım, duvarda televizyon; ortada mor basamaklı modül
    S = lambda x, y, en, don, renk, ds="duz", h=.8: (o.koltuk(x, y, en, don, renk, ds, h), o.otur.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(don), 4, "Z"), (.05, 0, .47), (.6, en - .3, .3), 0)))
    o.ekran(-11.3, 17.3, 1.65, 1.6, 0, "24507a", .8); o.kutu((-11.33, 17.3, 1.65), (.02, 2.6, 1.5), CEVIZ, "ahsap", yuz="XyYzZ"); S(-7.4, 17.3, 2.2, 180, SIYAH); S(-9.1, 18.95, 1.6, -90, SIYAH); S(-9.1, 15.6, 1.6, 90, SIYAH); o.kutu((-9.1, 17.3, .2), (.7, 1.1, .36), CEVIZ, "ahsap", True); o.kutu((-9.1, 17.3, .4), (.8, 1.2, .04), SIYAH, "smermer"); o.kutu((-9.1, 17.3, .006), (2.3, 2.6, .012), "6a6570", "hali")
    for i, (h, d) in enumerate(((.42, 0), (.8, .8), (1.18, 1.6))): o.kutu((-4.6 + d, 13.6, h / 2), (.8, 3.2, h), MOR if i % 2 == 0 else "7a55a8", kati=True); o.kutu((-4.6 + d, 13.6, h + .025), (.78, 3.18, .05), "8d68bb" if i % 2 else "6d4a9c", "hali")
    o.otur.append((Matrix.Identity(4), (-4.7, 13.0, .46), (.7, .9, .3), 180)); o.otur.append((Matrix.Identity(4), (-4.7, 14.2, .46), (.7, .9, .3), 180))
    for x, y, d in ((-7.6, 12.3, 20), (-7.7, 14.0, -25), (-3.6, 18.2, -120), (-5.6, 18.4, -60)): o.berjer(x, y, d, MOR); o.otur.append((Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(d), 4, "Z"), (0, 0, .47), (.55, .55, .3), 0))
    o.yuvarlak(-6.7, 13.2, .35, .46, "f3f2ee", "b9bcc0"); o.yuvarlak(-4.6, 17.9, .35, .46, "f3f2ee", "b9bcc0")
    # taş çeşme
    o.silindir(-10.1, 12.3, 0, .34, .62, "b7ab97", "bmermer", 20, .66, kati=True); o.silindir(-10.1, 12.3, .34, .36, .56, "7fb0bf", n=20); [o.silindir(-10.1, 12.3, z, z + .2, r, "a89b86", "bmermer", 12, r * .86) for z, r in ((.36, .2), (.56, .32), (.76, .15), (.96, .22), (1.16, .1))]; o.silindir(-10.1, 12.3, 1.36, 1.5, .09, "a89b86", "bmermer", 12, .02)
    for x, y, h_ in ((-10.8, 19.4, 2.1), (.9 - 1.3, 19.4, 1.9), (10.0, 19.4, 2.1), (11.6, 11.0, 1.8), (-10.8, 14.6, 1.7), (15.6, 19.4, 1.9), (2.0, 11.2, 1.5), (7.7, 11.2, 1.5)): o.bitki(x, y, 0, h_, "f1efe9", kap=.45, r=.2)
    # otomatlar, posta kutuları, ilan panosu, kupa dolabı, tanıtım afişi
    for x, d, c in ((1.72, 0, "b3221f"), (7.98, 180, "1b2a52")): o.dolap(x, 7.95, .85, 1.85, d, c, .72)
    for i in range(5):
        for j in range(5): o.kutu((-.55 + .3 * i, 8.6 + .09, .75 + .24 * j), (.28, .18, .22), "8e9299" if (i + j) % 2 else "9ba0a6", "metal", yuz="xXYzZ", gen=1); o.kutu((-.55 + .3 * i, 8.785, .8 + .24 * j), (.14, .008, .02), SIYAH, yuz="Y", gen=1)
    o.panooglan(9.0, 8.6, 1.6, .9, 1.1, 90) if False else o.panooglan(16.95, 8.6, 1.65, 1.6, 1.0, 90, n=12)
    with o.yer(18.0, 10.4, 0, -90): o.kutu((.2, 0, 1.0), (.36, 2.2, 1.9), CEVIZ, "ahsap", yuz="yYZ"); o.kutu((.03, 0, 1.0), (.02, 2.2, 1.9), "efe6d4", yuz="X"); [o.kutu((.2, 0, z), (.34, 2.16, .025), "e9eaec") for z in (.12, .6, 1.08, 1.56)]; o.kutukati((.2, 0, 1.0), (.4, 2.2, 2.0)); [(o.silindir(.2, y, z, z + .06, .05, SIYAH, n=8), o.silindir(.2, y, z + .06, z + .2, .02, c, "metal", 8), o.silindir(.2, y, z + .18, z + .32, .035, c, "metal", 12, .075)) for z in (.62, 1.1, 1.58) for y, c in ((-.85, "altin"), (-.5, "c3c7cb"), (-.1, "altin"), (.35, "9c5a33"), (.8, "altin"))]; o.lamba(.5, 0, 2.2, 14, (1, .9, .7), .3); o.cam([(.4, -1.08, .1), (.4, 1.08, .1), (.4, 1.08, 1.92), (.4, -1.08, 1.92)])
    with o.yer(9.75, 18.6, 0, 215): o.kutu((0, 0, .04), (.3, .9, .08), "b9bcc0", "metal"); o.kutu((0, 0, 1.08), (.012, .85, 2.0), "f6f5f2", yuz="xXyYZ"); o.kutu((.008, 0, 1.75), (.004, .85, .5), MOR, yuz="X"); o.yazi("PRIME LIVING", .012, 0, 1.75, .1, "f6f5f2", kalin=.002); o.yazi("LUXURY", .012, 0, 1.25, .1, CEVIZ, kalin=.002); o.yazi("STUDENT HOUSING", .012, 0, 1.08, .062, CEVIZ, kalin=.002); o.kutu((.008, 0, .55), (.004, .7, .6), "c9b8dc", yuz="X"); o.kutukati((0, 0, 1.0), (.2, .8, 2.0))
    # merdiven önündeki küçük bekleme
    for x, d in ((-14.95, 0), (23.4, 180)): S(x, 12.8, 1.9, d, MOR); o.cerceve(x - .5 if d == 0 else x + .5, 12.8, 1.65, 1.1, .7, d)
    # etüt odası: camlı duvar, uzun masalar, kitaplık
    o.cevre([(-15.45, .55), (-15.45, 8.6), (-7.55, 8.6), (-7.55, .55)], [(0, H, "f4f1ea", "duz")], acik=(1,), supurge=CEVIZ); camhat(o, 8.525, -15.45, -7.55, ((-10.0, -9.0),), H); [o.dv(a, b, kat, der=0, pervaz=None) for a, b in (((-7.4, 8.6), (-7.55, 8.6)), ((-15.45, 8.6), (-15.7, 8.6)))]
    o.tavan(-15.45, .55, -7.55, 8.6, H, "f4f3ef"); [o.panel(x, y, 24, 1.2, .3, z=H) for x in (-13.8, -11.5, -9.2) for y in (2, 4.6, 7.2)]
    for x in (-13.6, -10.2):
        for y in (2.3, 4.9):
            o.masa(x, y, 2.2, 1.0, .75, "e9e0cf", "b9bcc0", "ahsap", tip="dort"); [(o.sandalye(x + a, y + s * .78, -90 * s, MOR, "b9bcc0"), o.otur.append((Matrix.Translation((x + a, y + s * .78, 0)) @ Matrix.Rotation(math.radians(-90 * s), 4, "Z"), (0, 0, .5), (.45, .45, .3), 0))) for a in (-.7, 0, .7) for s in (-1, 1)]; o.kutu((x - .5, y + .2, .765), (.21, .29, .03), "b5352c"); o.kutu((x + .4, y - .2, .76), (.3, .21, .02), "f1efe9")
    o.raf(-15.25, 4.4, 5.6, 2.2, .34, 0, 5, "e9e0cf", "kitap"); o.panooglan(-7.56, 4.0, 1.6, 2.2, 1.1, 180, n=11); o.bitki(-8.0, 7.6, 0, 1.6, "f1efe9", kap=.42); o.yazi("ETÜT ODASI", -9.5, 8.57, 2.56, .13, CEVIZ, don=90, kalin=.01)
