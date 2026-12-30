"""Prime Living'in zemin katı: kuzey lobi ve bacakların arasından güney girişine uzanan geçit. Bina ekseninde, z = 0 lobi döşemesi.
Fotoğraflardan [F] ve tez planından [P]: krem parlak karo, kapının önünde yuvarlak desen [F]; ceviz kolonda geniş beyaz zikzak bant [F]; iç içe basamaklı beyaz tavan, basamak dibinde koyu bant [F];
geçidin üstünde ışıklık [F]; güney kapısından girince sağda ceviz resepsiyon, arkasında camlı ofis [F]; kuzeydoğuda bilardo, hava hokeyi, oyuncak kapma makinesi [F]; kuzeybatıda televizyon salonu, koyu deri kanepeler [F]; doğu bacağında etüt odası [P].
Referansta görülmeyip önceki modelden kalanlar: taş çeşme, basamaklı oturma, kupa dolabı, posta kutuları, etüt odasının düzeni."""
import math
from bina_kit import kapi, pencere, Matrix, Vector as v3
import prime_olcu as PO
import prime_kit as Q
from prime_kit import yk, yumusak, duz, karoyer, KROM
H = 2.92; CEVIZ, KOYU, DOG, BYZ, KR = "5d4536", "3a2c22", "ac9d86", "f3f1ec", "d6cfc0"; YK, YG = 20.1, -13.8; DX, DR = 4.85, 1.25   # kuzey ve güney cam hattı, döner kapı
DONER = [(DX, YK - .5), (DX, YG + .5)]; XC, YE = 8.03, (-.2, 8.45)     # XC: geçidin doğusundaki cam duvar; YE: etüt odası
KAPILAR = []
def _kc(x, y, don, yazi, es=0): KAPILAR.append(dict(model="KANAT_CAM", x=x, y=y, z=PO.F0, don=don, en=.98, boy=2.32, grup="sabit", oda=-1, yazi=yazi, **({"es": es} if es else {})))
for c_ in (1.9, 7.8): _kc(c_ - .98, YK, 0, "Cam kapı", 1); _kc(c_ + .98, YK, 180, "Cam kapı", -1)
_kc(2.12, YG, 0, "Cam kapı"); _kc(7.58, YG, 180, "Cam kapı"); _kc(XC, 5.52, 90, "Etüt odası")


def camhat(o, y, x0, x1, kapilar, h, bos=(), ust=2.36, gen=1.3, renk=DOG):
    """y hattında yerden tavana cam cephe, şampanya çerçeve; kapilar: (başlangıç, bitiş) kapı boşlukları, bos: camsız aralıklar (döner kapı)."""
    xs = sorted({x0, x1} | {v for k in list(kapilar) + list(bos) for v in k}); yk(o, ((x0 + x1) / 2, y, h - .05), (x1 - x0, .1, .1), renk, "metal", .008, "yYzZ"); yk(o, ((x0 + x1) / 2, y, ust), (x1 - x0, .09, .08), renk, "metal", .008, "yYzZ")
    for a, b in zip(xs, xs[1:]):
        acik = any(k[0] <= (a + b) / 2 <= k[1] for k in list(kapilar) + list(bos)); n = max(1, round((b - a) / gen))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; o.cam([(p, y, ust + .04), (q, y, ust + .04), (q, y, h - .1), (p, y, h - .1)])
            if i: o.kutu((p, y, (ust + h) / 2), (.05, .07, h - ust), renk, "metal", yuz="xXyY")
            if acik: continue
            o.cam([(p, y, .12), (q, y, .12), (q, y, ust - .04), (p, y, ust - .04)])
            if i: yk(o, (p, y, ust / 2), (.055, .08, ust), renk, "metal", .008, "xXyY")
        if not acik: yk(o, ((a + b) / 2, y, .06), (b - a, .09, .12), renk, "metal", .008, "yYZ"); o.engel((a, y), (b, y), 0, h)
    for x in xs:
        if not any(k[0] < x < k[1] for k in bos): yk(o, (x, y, h / 2), (.08, .1, h), renk, "metal", .01, "xXyY", kati=True)
    o.engel((x0, y), (x1, y), ust, h)


def davul(o, x, y):
    """Döner kapının camlı davulu; kanatları oyunda döner."""
    o.silindir(x, y, 2.34, 2.66, DR + .07, DOG, "metal", n=40, alt=True); o.silindir(x, y, .001, .008, DR, "2b2d32", "hali", n=40); o.silindir(x, y, .0, 2.34, .05, DOG, "metal", n=12); o.kutukati((x, y, 1.2), (.2, .2, 2.4)); o.kutukati((x, y, 2.5), (2.4, 2.4, .3))
    for bas in (-46, 134):
        n = 8; q = [(x + DR * math.cos(math.radians(bas + 92 * i / n)), y + DR * math.sin(math.radians(bas + 92 * i / n))) for i in range(n + 1)]
        for a, b in zip(q, q[1:]): o.cam([(*a, .08), (*b, .08), (*b, 2.34), (*a, 2.34)], .06); o.boru((*a, .04), (*b, .04), .045, DOG, "metal", n=6); o.boru((*a, 1.05), (*b, 1.05), .02, DOG, "metal", n=6)
        [yk(o, (*q[i], 1.17), (.08, .08, 2.34), DOG, "metal", .012, "xXyY") for i in (0, n)]


def disk(o, x, y, r0, r1, renk, z, n=48, desen="duz"):
    for i in range(n): a, b = math.tau * i / n, math.tau * (i + 1) / n; P = [(x + r0 * math.cos(a), y + r0 * math.sin(a), z), (x + r1 * math.cos(a), y + r1 * math.sin(a), z), (x + r1 * math.cos(b), y + r1 * math.sin(b), z), (x + r0 * math.cos(b), y + r0 * math.sin(b), z)]; P = P if r0 > .001 else P[1:3] + [(x, y, z)]; o.yuz(P, renk, desen, [(p[0], p[1]) for p in P])
def madalyon(o, x, y, R=2.3):
    """Koyu kahve halka ve ışınsal bantlar."""
    disk(o, x, y, R - .26, R, "4a2c1c", .004, desen="bmermer"); disk(o, x, y, 0, R - .26, "e6decd", .003, desen="bmermer"); disk(o, x, y, R - .62, R - .54, "8d6a48", .004); disk(o, x, y, 0, .34, "4a2c1c", .009, 24, "bmermer")
    for i in range(8):
        a, m, r0, r1 = math.tau * i / 8, .085, .3, R - .24; P = [(x + r * math.cos(a + t), y + r * math.sin(a + t), .006) for r, t in ((r0, -m * 1.6), (r1, -m), (r1, m), (r0, m * 1.6))]; o.yuz(P, "7a4c30" if i % 2 else "4a2c1c", "bmermer", [(p[0], p[1]) for p in P])


def sutun(o, x, y, b=.9):
    """Ceviz kaplı kare kolon; ortasında 0,7 m'lik beyaz kırık bant köşelerden zikzak döner."""
    o.kutukati((x, y, H / 2), (b, b, H)); yk(o, (x, y, .06), (b + .03, b + .03, .12), KOYU, r=.006, yuz="xXyYZ"); h = b / 2; e, bt = .012, .72
    for d in range(4):
        with o.yer(x, y, 0, 90 * d):
            a, c = (.95, 1.45) if d % 2 == 0 else (1.45, .95); X = h + e
            for u0, u1, v0, v1, renk, ds, xx, t in ((.12, .12, a, c, CEVIZ, "ahsap", h, 0), (a, c, a + bt, c + bt, BYZ, "duz", X, e), (a + bt, c + bt, H, H, CEVIZ, "ahsap", h, 0)):
                P = [v3((xx, -h - t, u0)), v3((xx, h + t, u1)), v3((xx, h + t, v1)), v3((xx, -h - t, v0))]; k = 3
                for i in range(k): S = [tuple(P[0].lerp(P[3], i / k)), tuple(P[1].lerp(P[2], i / k)), tuple(P[1].lerp(P[2], (i + 1) / k)), tuple(P[0].lerp(P[3], (i + 1) / k))]; o.yuz(S, renk, ds, [(p[2], p[1] + d) for p in S])
            o.yuz([(X, -h, a), (X, h, c), (h, h, c), (h, -h, a)][::-1], "d2cfc8"); o.yuz([(X, -h, a + bt), (X, h, c + bt), (h, h, c + bt), (h, -h, a + bt)], "e2dfd8")


def kademeli(o, x0, y0, x1, y1, pay=.7, delik=None):
    """İç içe iki basamaklı alçıpan tavan; basamak dibinde koyu gri ince bant. delik: ortadaki ışıklık boşluğu."""
    kare = [(x0, y0, x1, y1, H - .2), (x0 + pay, y0 + pay, x1 - pay, y1 - pay, H - .1), (x0 + pay * 1.75, y0 + pay * 1.75, x1 - pay * 1.75, y1 - pay * 1.75, H)]; c = "f6f5f2"
    for i, (a, b, c1, d1, z) in enumerate(kare):
        ic = kare[i + 1][:4] if i < 2 else delik
        if not ic: o.tavan(a, b, c1, d1, z, c, kati=False); continue
        u, v, w, t = ic; [o.tavan(*q, z, c, kati=False) for q in ((a, b, c1, v), (a, t, c1, d1), (a, v, u, t), (w, v, c1, t)) if q[2] - q[0] > .01 and q[3] - q[1] > .01]
        if i == 2: continue
        for p, q in (((u, v), (u, t)), ((u, t), (w, t)), ((w, t), (w, v)), ((w, v), (u, v))): L = math.dist(p, q); n = ((q[1] - p[1]) / L, -(q[0] - p[0]) / L); o.duzlem((*p, z), (q[0] - p[0], q[1] - p[1], 0), (0, 0, .1), "f1efea", gen=.9); o.duzlem((p[0] + n[0] * .004, p[1] + n[1] * .004, z + .074), (q[0] - p[0], q[1] - p[1], 0), (0, 0, .026), "55565a", gen=2)
    for p, q in (((x0, y1), (x0, y0)), ((x1, y1), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y0), (x1, y0))): o.duzlem((*p, H - .2), (q[0] - p[0], q[1] - p[1], 0), (0, 0, .2), "f1efea", gen=1.2)   # düz tavana komşu dış alın
    if not delik: o.kati.append((o.y[-1].copy(), ((x0 + x1) / 2, (y0 + y1) / 2, H + .07), (x1 - x0, y1 - y0, .14)))


def resepsiyon(o, x, y, L):
    """Geçide (-x) bakan düşey ceviz kaplı tezgâh, köşeleri pahlı."""
    d, h, p = .72, 1.1, .22; P = [(x - d / 2 + p, y - L / 2), (x - d / 2, y - L / 2 + p), (x - d / 2, y + L / 2 - p), (x - d / 2 + p, y + L / 2), (x + d / 2, y + L / 2), (x + d / 2, y - L / 2)]; o.kutukati((x, y, h / 2), (d, L, h))
    # P saat yönünde: dış yüz b'den a'ya giderken sağda kalır
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])): u = (a[0] - b[0], a[1] - b[1], 0); duz(o, (*b, .1), u, (0, 0, h - .1), CEVIZ, "ahsap", .6, (0, i), True); duz(o, (*b, 0), u, (0, 0, .1), "17171a")
    n = round(L / .42); [o.kutu((x - d / 2 - .001, y - L / 2 + p + (L - 2 * p) * i / n, .6), (.004, .006, .98), "3a2416", yuz="x") for i in range(1, n)]
    U = [(px + (.045 if px > x else -.045), py + (.045 if py > y else -.045)) for px, py in P]
    for i in range(1, 5): F = [U[0], U[i], U[i + 1]]; o.yuz([(*q, h + .045) for q in F[::-1]], "4a3020", "ahsap", [(q[1], q[0]) for q in F[::-1]]); o.yuz([(*q, h) for q in F], "4a3020", "ahsap")
    [o.yuz([(*b, h), (*a, h), (*a, h + .045), (*b, h + .045)], "4a3020", "ahsap") for a, b in zip(U, U[1:] + U[:1])]; o.lamba(x - .7, y, 2.6, 30, (1, .93, .82), .3, "AREA", (.2, 0, -1), L)
    yk(o, (x + .55, y, .74), (.5, L - .3, .035), "e6e4df", r=.008)
    for a in (-1.1, .7): Q.monitor(o, x + .52, y + a, .76, .5, 90); Q.klavye(o, x + .66, y + a, .76, 90); Q.kabuk_sandalye(o, x + 1.12, y + a, 180)
    yk(o, (x - .2, y + .2, h + .13), (.03, .62, .16), "4a3020", "ahsap", .004); Q.yazi(o, "RESEPSİYON", x - .2165, y + .2, h + .13, .062, "f3efe6", don=180); Q.torna(o, x - .1, y - 1.5, [(.05, h + .045), (.045, h + .075), (.012, h + .1), (0, h + .102)], "c79a45", "metal", 14); [yk(o, (x - .12, y + 1.2 + .14 * i, h + .06), (.21, .1, .03), c, r=.002) for i, c in enumerate(("f1efe9", "86cbd7", "4a2a3c"))]
    Q.torna(o, x + .02, y + 1.85, [(.07, h + .045), (.09, h + .2), (.075, h + .22), (0, h + .21)], "f4f4f2", n=14); [o.yapraklar(v3((x + .02, y + 1.85, h + .2)), v3((math.cos(k) * .4, math.sin(k) * .4, .9)).normalized(), .38, .08, "yaprak2") for k in range(9)]


def bilardo(o, x, y, don=0):
    with o.yer(x, y, 0, don):
        L, B = 2.5, 1.4; yk(o, (0, 0, .62), (L, B, .3), "232226", r=.03); yk(o, (0, 0, .76), (L + .06, B + .06, .08), "2f2a28", "ahsap", .025); o.kutukati((0, 0, .42), (L, B, .84)); o.duzlem((-L / 2 + .13, -B / 2 + .13, .803), (L - .26, 0, 0), (0, B - .26, 0), "1d7a52", "hali", .5)
        for s in (-1, 1): yk(o, (0, s * (B / 2 - .1), .815), (L - .34, .07, .04), "17633f", "hali", .012); yk(o, (s * (L / 2 - .1), 0, .815), (.07, B - .34, .04), "17633f", "hali", .012); yk(o, (s * (L / 2 + .031), 0, .6), (.004, .5, .09), "8e9299", "metal", .001, "xX")
        for a in (-1, 0, 1):
            for b in (-1, 1):
                o.silindir(a * (L / 2 - .1), b * (B / 2 - .1), .803, .806, .055, "0d0d0e", n=14)
                if a: yk(o, (a * (L / 2 - .28), b * (B / 2 - .22), .25), (.16, .16, .5), "232226", r=.03, yuz="xXyY")
        for u, v, c in ((-.6, .05, "f6f4ee"), (.45, 0, "e8b62c"), (.51, .035, "2563b8"), (.51, -.035, "b3221f"), (.57, .07, "17171a"), (.57, 0, "4a2a3c"), (.57, -.07, "d9702a"), (-.2, .32, "2f6e45"), (.85, -.38, "e8b62c")): Q.torna(o, u, v, [(0, .804), (.02, .809), (.028, .832), (.02, .855), (0, .86)], c, n=8)
        o.boru((-1.0, -.12, .845), (-.68, .03, .835), .008, "e9d9bb", n=5); o.boru((-1.9, -.55, .85), (-1.0, -.12, .845), .012, "6a3a22", "ahsap", 6)
    o.lamba(x, y, 2.6, 40, (1, .96, .88), .5, "AREA")


def havahokeyi(o, x, y, don=0):
    with o.yer(x, y, 0, don):
        yk(o, (0, 0, .68), (2.1, 1.1, .2), "1b2a52", r=.03); o.kutukati((0, 0, .4), (2.1, 1.1, .8)); o.duzlem((-.97, -.47, .783), (1.94, 0, 0), (0, .94, 0), "e9eef2", gen=.5); [yk(o, (0, s * .51, .8), (2.12, .07, .07), "17171a", r=.015) for s in (-1, 1)]; [yk(o, (s * 1.02, t * .33, .8), (.07, .42, .07), "17171a", r=.015) for s in (-1, 1) for t in (-1, 1)]
        o.duzlem((-.012, -.47, .785), (.024, 0, 0), (0, .94, 0), "b3221f"); [disk(o, a, 0, .16, .18, c, .786, 24) for a, c in ((0, "b3221f"), (-.6, "2563b8"), (.6, "2563b8"))]; [Q.torna(o, a, b, [(.07, .787), (.068, .82), (.03, .83), (.028, .87), (0, .875)], c, n=14) for a, b, c in ((-.62, .12, "b3221f"), (.7, -.1, "2563b8"))]; o.silindir(.2, .2, .786, .794, .035, "e8b62c", n=12)
        for s in (-1, 1): n = 8; o.yol([(s * 1.06, .5 * math.cos(math.pi * i / n), .84 + .26 * math.sin(math.pi * i / n)) for i in range(n + 1)], .03, "17171a", n=6); [yk(o, (s * .85, t * .4, .3), (.14, .14, .6), "1b2a52", r=.02, yuz="xXyY") for t in (-1, 1)]


def oyuncak(o, x, y, don=0):
    """Oyuncak kapma makinesi: beyaz-pembe gövde, camlı üst; yüzü yerel +x."""
    with o.yer(x, y, 0, don):
        w, d = .92, .86; yk(o, (0, 0, .42), (d, w, .84), "f6f1ee", r=.03); yk(o, (0, 0, 1.86), (d, w, .24), "f6f1ee", r=.03); o.kutukati((0, 0, 1.0), (d, w, 2.0)); [yk(o, (a * (d / 2 - .03), b * (w / 2 - .03), 1.3), (.06, .06, .92), "f6f1ee", r=.01, yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]; a, b = d / 2 - .02, w / 2 - .02
        for p, q in (((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, -b), (a, -b))): o.cam([(*p, .84), (*q, .84), (*q, 1.74), (*p, 1.74)])
        o.duzlem((-a, b, .86), (0, -2 * b, 0), (0, 0, .88), "e9b9cc"); o.duzlem((d / 2 + .003, -.36, 1.77), (0, .72, 0), (0, 0, .17), "e58fb1"); Q.yazi(o, "TOY", d / 2 + .006, 0, 1.855, .12, "f6f5f2"); R = o.r
        for i in range(20):
            s = R.uniform(.13, .19)
            with o.yer(-.28 + .185 * (i % 4) + R.uniform(-.03, .03), -.32 + .16 * (i // 4), .9 + R.uniform(0, .07), R.uniform(0, 90)): yk(o, (0, 0, 0), (s, s * .8, s), R.choice(("f0c4cf", "e8b62c", "7fb7c9", "b3221f", "f6f4ee", "7ea65e", "c98a5a")), "hali", .05, "xXyYZ", 9)
        o.boru((0, 0, 1.74), (.02, .05, 1.42), .012, KROM, "metal", 5); [o.yol([(.02, .05, 1.42), (.02 + .08 * math.cos(t), .05 + .08 * math.sin(t), 1.34), (.02 + .04 * math.cos(t), .05 + .04 * math.sin(t), 1.24)], .008, KROM, "metal", 5) for t in (0, 2.1, 4.2)]
        yk(o, (d / 2 + .05, 0, .74), (.14, .6, .05), "e58fb1", r=.012); Q.torna(o, d / 2 + .06, .14, [(.02, .765), (.008, .77), (.008, .84), (.022, .85), (.02, .885), (0, .89)], "17171a", n=10); [o.silindir(d / 2 + .06, -.12 - .09 * i, .765, .78, .028, c, "isik", 12, isik=.9) for i, c in enumerate(((1, .2, .2), (.2, .9, .4)))]; yk(o, (d / 2 + .004, -.2, .32), (.012, .34, .3), "2d2f34", r=.005); yk(o, (d / 2 + .004, .24, .36), (.012, .14, .22), "c9cdd0", "metal", .005); o.lamba(.1, 0, 1.6, 8, (1, .9, .95), .4)


def arcade(o, x, y, don=0, renk="1b2a52"):
    """Jetonlu oyun makinesi; yüzü yerel +x."""
    with o.yer(x, y, 0, don):
        w = .66; pr = [(.3, 0), (.32, .86), (.44, .98), (.16, 1.14), (.02, 1.58), (.24, 1.66), (.24, 1.88)]; o.kutukati((0, 0, .95), (.7, w, 1.9))
        for s in (-1, 1): [o.yuz([(-.36, s * w / 2, za), (xa, s * w / 2, za), (xb, s * w / 2, zb), (-.36, s * w / 2, zb)][::-s], renk) for (xa, za), (xb, zb) in zip(pr, pr[1:])]
        for (xa, za), (xb, zb), c, ds, i in zip(pr, pr[1:], (renk, "17171a", "2d2f34", "24507a", "17171a", (.45, .75, 1)), ("duz", "duz", "duz", "ekran", "duz", "isik"), (0, 0, 0, .8, 0, .7)): o.yuz([(xa, -w / 2, za), (xa, w / 2, za), (xb, w / 2, zb), (xb, -w / 2, zb)], c, ds, None, i)
        o.yuz([(-.36, -w / 2, 1.88), (.24, -w / 2, 1.88), (.24, w / 2, 1.88), (-.36, w / 2, 1.88)], renk); Q.torna(o, .3, .14, [(.012, 1.06), (.008, 1.14), (.024, 1.15), (.02, 1.19), (0, 1.195)], "b3221f", n=9); [o.silindir(.3, -.04 - .08 * i, 1.055, 1.075, .024, c, n=10) for i, c in enumerate(("e8b62c", "2f9a5a", "b3221f"))]; [yk(o, (.312, a * .14, .5), (.012, .16, .24), "8e9299", "metal", .004, "XyYzZ") for a in (-1, 1)]; Q.yazi(o, "ARCADE", .243, 0, 1.77, .1, "17171a"); o.lamba(.5, 0, 1.4, 4, (.6, .75, 1), .4, "AREA", (1, 0, 0), .5)


def otomat(o, x, y, don, renk, yazi):
    """İçecek ve atıştırmalık otomatı; yüzü yerel +x."""
    with o.yer(x, y, 0, don):
        yk(o, (0, 0, .95), (.78, .96, 1.86), renk, r=.02, kati=True); o.duzlem((.392, -.44, .42), (0, .62, 0), (0, 0, 1.36), "141417", gen=.6); R = o.r
        for i in range(5):
            z = .5 + .26 * i; yk(o, (.4, -.13, z), (.03, .6, .012), "c9cdd0", "metal", .002, "XZz"); [o.kutu((.425, -.4 + .09 * k, z + .085), (.05, .062, .15), R.choice(("b3221f", "2563b8", "e8b62c", "2f6e45", "f1efe9", "d9702a")), "urun", yuz="XyYZ", gen=9) for k in range(7)]
        o.kutu((.395, -.13, 1.76), (.004, .6, .02), (1, .97, .9), "isik", isik=1.4, yuz="X"); o.lamba(.6, -.13, 1.2, 9, (1, .97, .9), .8, "AREA", (1, 0, 0), .6); yk(o, (.396, .33, 1.25), (.012, .2, .34), "2d2f34", r=.005); o.duzlem((.4035, .26, 1.32), (0, .14, 0), (0, 0, .07), "24507a", "ekran", 1, .7); [o.kutu((.403, .28 + .045 * a, 1.12 + .045 * b), (.004, .03, .03), "c9cdd0", yuz="X") for a in range(3) for b in range(4)]; yk(o, (.396, -.13, .24), (.012, .5, .18), "2d2f34", r=.005); Q.yazi(o, yazi, .3935, 0, .345, .055, "f6f5f2")


def lobi(o):
    import prime as P; o.h = H; b0, b1 = P.BK["B"]; d0, d1 = P.BK["D"]
    C = [(-15.7, 10.4), (-15.45, 10.4), (-15.45, 18.35), (-11.55, 18.35), (-11.55, 13.2), (-11.35, 13.2), (-11.35, 19.95), (.3, 19.95), (9.4, 19.95), (19.75, 19.95), (19.75, 13.2), (19.95, 13.2), (19.95, 18.35), (23.9, 18.35), (23.9, 10.4), (24, 10.4), (24, 8.6), (d1, 8.6), (d1, .3), (d0, .3), (d0, 8.6), (7.95, 8.6), (7.95, YG + .05), (1.75, YG + .05), (1.75, 8.6), (b1, 8.6), (b1, .3), (b0, .3), (b0, 8.6), (-15.7, 8.6)]
    kat = [(0, .12, KOYU, "duz"), (.12, 1.4, BYZ, "duz"), (1.4, H, BYZ, "duz")]; pc = lambda s: dict(pencere(s, 2.6, .10, 2.55), yanak="f4f3ef"); dl = {}
    def isle(e, x, *k): dl.setdefault(e, []).append(kapi(abs(x - C[e][0]), *k))
    for b, ek, ec in (("B", 2, 28), ("D", 12, 16)):   # kulede ikişer, çekirdekte birer asansör; çekirdek merdiveni
        for x, y, don in P.ASANSOR[b]: isle(ek if don else ec, x, 1.02, 2.12)
        isle(ec, P.CEKIRDEK[b], .96, 2.12)
    dl[6] = [pc(11.35 + x) for x in (-8.8, -5.45, -2.1)]; dl[8] = [pc(x - 9.4) for x in (11.1, 14.45, 17.8)]; o.cevre(C, kat, dl, (7, 15, 18, 21, 22, 26, 29), der=.16, pervaz=None)
    for i in (15, 18, 26, 29): a, b = C[i], C[(i + 1) % len(C)]; o.duzlem((*a, P.KY), (b[0] - a[0], b[1] - a[1], 0), (0, 0, H - P.KY), BYZ)
    for x in (-8.8, -5.45, -2.1, 11.1, 14.45, 17.8):
        with o.yer(x, 20.06, .10): [yk(o, (t, 0, 1.225), (.08, .09, 2.45), DOG, "metal", .01, "xXy") for t in (-1.26, -.42, .42, 1.26)]; [yk(o, (0, 0, z), (2.6, .085, .08), DOG, "metal", .01, "yzZ") for z in (.04, 2.0, 2.41)]
        yk(o, (x, 19.99, .085), (2.66, .3, .03), "eae7e0", "bmermer", .008); o.lamba(x, 19.9, 1.4, 130, (.9, .95, 1), 2.2, "AREA", (0, -1, -.15), 2.5)
    # döşeme: krem parlak karo
    g0 = 1.75
    for q in ((-15.7, 8.6, 24, 10.4), (-11.35, 10.4, 19.75, 19.95), (-15.45, 10.4, -11.35, 18.35), (19.75, 10.4, 23.9, 18.35), (b0, .3, b1, 8.6), (d0, .3, d1, 8.6), (g0, YG - .1, XC + .05, 8.6), (.3, 19.95, 9.4, 20.22)): karoyer(o, *q, KR, ebat=(.8, .8))
    madalyon(o, DX, 15.8)
    # tavan
    for x0, x1 in ((-11.35, -1.0), (-1.0, 10.7), (10.7, 19.75)): kademeli(o, x0, 10.4, x1, 19.95, .62); [Q.spot(o, x0 + (x1 - x0) * (i + .5) / 3, y, H, 30, (1, .95, .87), .075) for i in range(3) for y in (13.0, 15.2, 17.4)]; [Q.spot(o, x, y, H - .2, 16, (1, .95, .87), .06) for x in (x0 + .32, x1 - .32) for y in (12.4, 15.2, 18.0)]
    for x0, y0, x1, y1 in ((-15.7, 8.6, 24, 10.4), (-15.45, 10.4, -11.35, 18.35), (19.75, 10.4, 23.9, 18.35)): o.tavan(x0, y0, x1, y1, H, "f4f3ef"); n = max(1, round((x1 - x0) / 2.6)); m = max(1, round((y1 - y0) / 2.6)); [Q.spot(o, x0 + (x1 - x0) * (i + .5) / n, y0 + (y1 - y0) * (j + .5) / m, H, 58, (1, .95, .87), .075) for i in range(n) for j in range(m)]
    for x0, x1 in ((b0, b1), (d0, d1)): o.tavan(x0, .3, x1, 8.6, H, "f4f3ef"); [Q.spot(o, (x0 + x1) / 2, y, H, 28) for y in (1.6, 4.4, 7.2)]
    ix0, iy0, ix1, iy1 = PO.ISIKLIK; kademeli(o, g0, YG + .05, XC, 8.6, .42, (ix0, iy0, ix1, iy1)); [o.kati.append((o.y[-1].copy(), ((a + c) / 2, (b + d) / 2, H + .07), (c - a, d - b, .14))) for a, b, c, d in ((g0, YG, XC, iy0), (g0, iy1, XC, 8.6), (g0, iy0, ix0, iy1), (ix1, iy0, XC, iy1))]
    # ışıklık: beyaz yanlar, dibinde koyu bant, üstte ince kayıtlı cam
    zt = PO.ZH + .66 - PO.F0; K = [(ix0, iy0), (ix0, iy1), (ix1, iy1), (ix1, iy0)]
    for p, q in zip(K, K[1:] + K[:1]): L = math.dist(p, q); n = ((q[1] - p[1]) / L * .004, -(q[0] - p[0]) / L * .004); o.duzlem((*p, H), (q[0] - p[0], q[1] - p[1], 0), (0, 0, zt - H), "f8f7f4", gen=.8); o.duzlem((p[0] + n[0], p[1] + n[1], H + .02), (q[0] - p[0], q[1] - p[1], 0), (0, 0, .03), "55565a", gen=2)
    o.cam([(*p, zt) for p in K]); n = 6; [yk(o, ((ix0 + ix1) / 2, iy0 + (iy1 - iy0) * i / n, zt - .05), (ix1 - ix0, .05, .08), "e6e4df", r=.008, yuz="yYz") for i in range(n + 1)]; [yk(o, (ix0 + (ix1 - ix0) * t, (iy0 + iy1) / 2, zt - .05), (.05, iy1 - iy0, .08), "e6e4df", r=.008, yuz="xXz") for t in (.02, .5, .98)]
    o.lamba((ix0 + ix1) / 2, (iy0 + iy1) / 2, zt - .12, 420, (.93, .97, 1), ix1 - ix0 - .3, "AREA", (0, 0, -1), iy1 - iy0 - .4); [Q.spot(o, x, y, H, 30, (1, .95, .87), .075) for x in (2.9, 4.85, 6.8) for y in (-11.6, -9.0, -6.2, 6.6)]
    # kuzey ve güney cam cepheleri, döner kapılar
    o.tavan(.3, 19.95, 9.4, 20.22, 2.78, kati=False); o.duzlem((.3, 19.95, 2.78), (9.1, 0, 0), (0, 0, H - 2.78), BYZ); [o.dv(a, b, [(0, 2.78, BYZ, "duz")], der=0) for a, b in (((.3, 19.95), (.3, 20.22)), ((9.4, 20.22), (9.4, 19.95)))]
    camhat(o, YK, .3, 9.4, ((.92, 2.88), (6.82, 8.78)), 2.78, ((DX - DR, DX + DR),)); camhat(o, YG, g0, 7.95, ((2.12, 3.10), (6.60, 7.58)), H - .2, ((DX - DR, DX + DR),)); [davul(o, *q) for q in DONER]
    o.lamba(DX, 19.8, 1.5, 150, (.9, .95, 1), 2.4, "AREA", (0, -1, -.12), 8.6); o.lamba(DX, YG + .25, 1.5, 150, (.95, .97, 1), 2.4, "AREA", (0, 1, -.12), 5.8)
    [sutun(o, x, y) for x in (-1.0, 10.7) for y in (11.3, 16.6)]
    # ---- geçidin doğusu: etüt odasının ve arka ofisin camı; arada düz duvar
    y0, y1 = YE; ofis = (-11.3, -4.9)
    with o.yer(XC, 0, 0, 90): camhat(o, 0, y0, y1, ((5.52, 6.50),), H - .2, gen=1.5); camhat(o, 0, *ofis, (), H - .2, gen=1.6)
    for a, b in ((8.6, y1), (y0, ofis[1]), (ofis[0], YG + .05)): o.dv((XC, a), (XC, b), kat, der=0, pervaz=None)
    # etüt odası (tez planında doğu bacağının başında): camlı duvar, uzun masalar, bilgisayar sırası, kitaplık
    ex0, ex1 = XC + .08, d0 - .15; o.cevre([(ex0, y0), (ex0, y1), (ex1, y1), (ex1, y0)], kat, acik=(0,), der=0, pervaz=None); karoyer(o, ex0 - .1, y0, ex1, y1, "b3aca2", ebat=(.6, 1.2)); o.tavan(ex0 - .1, y0, ex1, y1, H - .1, "f4f3ef"); [Q.ledpanel(o, x, y, H - .1, 42, 1.2, .3) for x in (ex0 + 1.4, ex1 - 1.5) for y in (1.6, 4.1, 6.9)]
    for y in (2.75, 5.05):
        for x in (ex0 + 2.0, ex1 - 1.95):
            yk(o, (x, y, .735), (2.0, .95, .035), "d9c4a0", "ahsap", .012); o.kutukati((x, y, .37), (1.9, .85, .74)); [o.boru((x + a * .88, y + b * .36, 0), (x + a * .83, y + b * .33, .72), .018, "3a3c42", "metal", 6) for a in (-1, 1) for b in (-1, 1)]
            [Q.sandalye(o, x + a, y + s * .74, -90 * s, Q.MURDUM) for a in (-.62, 0, .62) for s in (-1, 1)]; Q.masalamba(o, x - .1, y, .755, 90); Q.dizustu(o, x - .6, y - .2, .755, 180); Q.kitaplar(o, x + .5, y + .2, .755, 3, o.r, 20, True); Q.kupa(o, x + .3, y - .25, .755)
    o.raf(ex1 - .19, 3.9, 4.4, 2.2, .34, 180, 5, "e9e0cf", "kitap"); o.panooglan(ex1 - 2.1, y1, 1.6, 2.2, 1.1, -90, n=11); o.bitki(ex0 + .5, .45, 0, 1.6, "f1efe9", kap=.42); o.bitki(ex1 - .45, 7.9, 0, 1.6, "f1efe9", kap=.42)
    for i in range(3): X = ex0 + 2.4 + 1.1 * i; yk(o, (X, y0 + .3, .735), (1.05, .6, .035), "d9c4a0", "ahsap", .01); yk(o, (X - .54, y0 + .3, .6), (.03, .6, 1.2), "e6e4df", r=.008); Q.monitor(o, X, y0 + .18, .755, .5, 180); Q.klavye(o, X, y0 + .4, .755, 180); Q.kabuk_sandalye(o, X, y0 + .95, -90 + 12 * i)
    o.kutukati((ex0 + 3.5, y0 + .3, .38), (3.3, .6, .76)); yk(o, (XC - .055, 4.0, 2.5), (.016, 2.0, .2), "4a3020", "ahsap", .004); Q.yazi(o, "ETÜT ODASI", XC - .068, 4.0, 2.5, .12, "f3efe6", don=180)
    # arka ofis: sığ, camın arkasında raf, dosya ve anahtar panosu
    oy0, oy1 = ofis; ox1 = 9.6; o.cevre([(ex0, oy0), (ex0, oy1), (ox1, oy1), (ox1, oy0)], kat, acik=(0,), der=0, pervaz=None); karoyer(o, ex0 - .1, oy0, ox1, oy1, "b3aca2"); o.tavan(ex0 - .1, oy0, ox1, oy1, H - .1, "f4f3ef"); [Q.ledpanel(o, 8.8, y, H - .1, 40, .3, 1.2) for y in (-9.8, -8.1, -6.4)]
    o.raf(ox1 - .19, -9.6, 2.6, 2.1, .34, 180, 5, "8a6a4e", "kitap"); yk(o, (ox1 - .3, -6.6, .735), (.6, 1.9, .035), "8a6a4e", "ahsap", .01); [Q.monitor(o, ox1 - .2, y, .755, .5, -90) for y in (-7.1, -6.1)]; Q.kabuk_sandalye(o, 8.7, -6.7, 10); yk(o, (ox1 - .02, -6.6, 1.6), (.03, 1.5, .7), "4a3020", "ahsap", .005); [o.boru((ox1 - .04, -7.2 + .1 * i, 1.75 - .16 * (i % 3)), (ox1 - .06, -7.2 + .1 * i, 1.66 - .16 * (i % 3)), .008, "c79a45", "metal", 4) for i in range(13)]; o.bitki(8.55, -5.4, 0, 1.5, "f1efe9", kap=.4)
    resepsiyon(o, 6.35, -8.2, 4.4); yk(o, (XC - .07, -8.1, 2.5), (.05, 5.0, .3), CEVIZ, "ahsap", .006); Q.yazi(o, "PRIME LIVING", XC - .1, -7.4, 2.5, .2, "f3efe6", don=180); Q.yazi(o, "LUXURY STUDENT HOUSING", XC - .1, -9.35, 2.5, .07, "f3efe6", don=180)
    # ---- geçidin batısı: yönetimin iç penceresi, siyah-beyaz çizgili pano, ahşap masa, büyük palmiyeler
    with o.yer(g0, 0, 0, 0):   # yüzü +x
        yk(o, (.02, -7.9, 1.62), (.05, 2.9, 1.5), DOG, "metal", .01, "XyYzZ"); o.duzlem((.047, -9.28, .94), (0, 2.76, 0), (0, 0, 1.36), "33434a", "cam", .7); [o.kutu((.05, -7.9 + a * .46, 1.62), (.01, .05, 1.36), DOG, "metal", yuz="XyY") for a in (-1, 1)]; [o.kutu((.049, -8.82 + .92 * k, 1.35 + .08 * i), (.003, .8, .05), "5d6d72", yuz="X") for k in (0, 2) for i in range(10)]
        [o.duzlem((.008, -5.3, .15 + .2 * i), (0, 2.0, 0), (0, 0, .1), "232226", gen=1) for i in range(12)]; o.ekran(.05, -4.3, 1.75, 1.25, 0, "24507a", .8); [P.servis_kapisi(o, 0, y, 0, ad) for y, ad in ((2.0, "YÖNETİM"), (5.4, "MUHASEBE"))]
    yk(o, (2.3, -10.4, .74), (.7, 1.7, .05), "8a5a34", "ahsap", .012); [yk(o, (2.3 + a * .29, -10.4 + b * .78, .36), (.07, .07, .72), "6a4428", "ahsap", .008, "xXyY") for a in (-1, 1) for b in (-1, 1)]; o.kutukati((2.3, -10.4, .38), (.65, 1.65, .76)); Q.kitaplar(o, 2.25, -10.0, .765, 4, o.r, 70, True); Q.torna(o, 2.3, -10.8, [(.08, .766), (.1, .9), (.06, 1.0), (.07, 1.02), (0, 1.0)], "f4f4f2", n=14); [o.yapraklar(v3((2.3, -10.8, 1.0)), v3((math.cos(k) * .5, math.sin(k) * .5, .8)).normalized(), .3, .07, "yaprak2") for k in range(7)]
    for x, y, h_ in ((2.35, 7.6, 2.3), (7.35, -.9, 2.3), (2.35, -.6, 2.3), (7.4, -3.7, 2.2), (2.35, 3.6, 2.2), (.0, 19.3, 2.3), (9.75, 19.35, 2.3)): o.bitki(x, y, 0, h_, "5a5f66", kap=.5, r=.24, yay=.62)
    # ---- asansör önleri, çıkış levhaları
    P.as_on(o, "B"); P.as_on(o, "D"); [Q.cikis(o, x, y, 2.55, 90) for x, y in ((DX, 9.0), (P.CEKIRDEK["B"], 8.85), (P.CEKIRDEK["D"], 8.85), (DX, -11.6))]; [P.yangin_dolabi(o, x, 8.6, 90) for x in (-11.0, 19.0)]
    # ---- televizyon salonu: koyu kahve deri ikili kanepeler, cam boyunca tekli koltuklar, alçak ahşap sehpa
    DERI = "3d2c23"; yk(o, (-11.325, 16.0, 1.7), (.05, 2.4, 1.35), CEVIZ, "ahsap", .008, "XyYzZ"); o.ekran(-11.27, 16.0, 1.7, 1.7, 0, "24507a", 1.1); [Q.koltuk(o, x, y, 1.75, 180, DERI, "duz", 2) for x in (-8.3, -6.4) for y in (14.98, 16.92)]; [Q.koltuk(o, x, 19.2, .86, -90, "4a4644", "duz", 1, h=.74, der=.78) for x in (-10.2, -8.7, -7.2, -5.7)]
    x, y = -9.6, 16.0; yk(o, (x, y, .36), (.6, 1.3, .05), "8a5a34", "ahsap", .012); yk(o, (x, y, .14), (.5, 1.15, .03), "8a5a34", "ahsap", .008); [yk(o, (x + a * .24, y + b * .56, .17), (.05, .05, .34), "6a4428", "ahsap", .006, "xXyY") for a in (-1, 1) for b in (-1, 1)]; o.kutukati((x, y, .2), (.55, 1.25, .4)); Q.kitaplar(o, x, y - .2, .385, 3, o.r, 80, True); Q.kupa(o, x + .1, y + .3, .385); yk(o, (-9.0, 16.0, .007), (3.4, 3.6, .014), "6e675f", "hali", .005)
    # basamaklı oturma (önceki modelden, rengi mürdüme çekildi); yüzü giriş geçidine, arkası televizyon salonuna
    for i, (h, dd) in enumerate(((.42, 0), (.8, .8), (1.18, 1.6))): yk(o, (-2.8 - dd, 13.6, h / 2), (.8, 3.0, h), (Q.MURDUM, Q.MURDUM_A)[i % 2], "hali", .03, kati=True); [yumusak(o, (-2.8 - dd, 12.6 + 1.0 * k, h + .04), (.74, .94, .08), (Q.MURDUM_A, "6d4a5e")[(i + k) % 2], "hali", .03, .012, 1) for k in range(3)]
    [o.otur.append((Matrix.Identity(4), (-2.75, y, .5), (.7, .9, .3), 0)) for y in (12.6, 13.6, 14.6)]; [Q.berjer(o, x, y, a, c) for x, y, a, c in ((-6.6, 12.0, 20, Q.MURDUM), (-6.7, 13.9, -20, "584e42"))]; Q.torna(o, -5.75, 12.95, [(.16, 0), (.16, .015), (.025, .03), (.025, .42), (.3, .43), (.3, .45), (0, .452)], "d9c4a0", "ahsap", 20)
    # taş çeşme (önceki modelden)
    cx, cy, T_ = -9.7, 11.9, "b7ab97"; Q.torna(o, cx, cy, [(.66, 0), (.7, .06), (.66, .1), (.62, .3), (.7, .36), (.7, .4), (.58, .4), (.56, .32)], T_, "bmermer", 26); o.silindir(cx, cy, .33, .345, .57, "8fc0cc", "cam", 26); Q.torna(o, cx, cy, [(.16, .3), (.12, .42), (.2, .5), (.36, .62), (.38, .66), (.3, .66), (.1, .62), (.09, .8), (.13, .86), (.23, .96), (.24, .99), (.16, .99), (.07, .96), (.06, 1.12), (.09, 1.2), (.06, 1.3), (0, 1.33)], T_, "bmermer", 20); o.kutukati((cx, cy, .35), (1.2, 1.2, .7)); [o.boru((cx + .33 * math.cos(t), cy + .33 * math.sin(t), .66), (cx + .42 * math.cos(t), cy + .42 * math.sin(t), .36), .008, "cfe6ec", "cam", 4) for t in (.4, 1.7, 2.9, 4.1, 5.3)]
    # ---- oyun köşesi: kuzeydoğu
    bilardo(o, 13.7, 16.9); havahokeyi(o, 17.4, 17.0, 90); oyuncak(o, 12.8, 19.35, -90); arcade(o, 19.35, 14.2, 180); arcade(o, 19.35, 15.0, 180, "4a2a3c"); otomat(o, 19.3, 18.9, 180, "b3221f", "SOĞUK İÇECEK"); otomat(o, 10.7, 12.2, 90, "1b2a52", "ATIŞTIRMALIK")
    [o.boru((16.0 + .12 * i, 19.85, .3), (16.0 + .12 * i, 19.9, 1.6), .012, "6a3a22", "ahsap", 6) for i in range(4)]; yk(o, (16.18, 19.9, 1.0), (.62, .06, .08), "4a3020", "ahsap", .01)
    # kupa dolabı, posta kutuları, duyuru panosu, tanıtım afişi, servis kapıları
    with o.yer(10.3, 8.6, 0, 90):
        o.kutu((.2, 0, 1.0), (.36, 2.2, 1.9), CEVIZ, "ahsap", yuz="yYZ"); o.kutu((.03, 0, 1.0), (.02, 2.2, 1.9), "efe6d4", yuz="X"); [yk(o, (.2, 0, z), (.34, 2.16, .025), "e9eaec", r=.004) for z in (.12, .6, 1.08, 1.56)]; o.kutukati((.2, 0, 1.0), (.4, 2.2, 2.0)); o.lamba(.5, 0, 2.2, 14, (1, .9, .7), .3); o.cam([(.4, -1.08, .1), (.4, 1.08, .1), (.4, 1.08, 1.92), (.4, -1.08, 1.92)])
        for z in (.62, 1.1, 1.58):
            for y, c in ((-.85, "c79a45"), (-.5, "c3c7cb"), (-.1, "c79a45"), (.35, "9c5a33"), (.8, "c79a45")): yk(o, (.2, y, z + .025), (.1, .1, .05), "17171a", r=.004); Q.torna(o, .2, y, [(.03, z + .05), (.012, z + .09), (.014, z + .16), (.05, z + .21), (.066, z + .3), (.058, z + .3)], c, "metal", 12)
    for i in range(5):
        for j in range(5): yk(o, (-3.4 + .3 * i, 8.69, .75 + .24 * j), (.285, .18, .225), "8e9299" if (i + j) % 2 else "9ba0a6", "metal", .004, "xXYzZ", 1); o.kutu((-3.4 + .3 * i, 8.7815, .8 + .24 * j), (.14, .004, .015), "17171a", yuz="Y", gen=1)
    [P.servis_kapisi(o, x, 8.6, 90, ad) for x, ad in ((-4.6, "MÜDÜR"), (-.9, "GÜVENLİK"))]; o.panooglan(13.2, 8.6, 1.65, 1.6, 1.0, 90, n=12); o.bitki(14.6, 8.95, 0, 1.6, "5a5f66", kap=.45); o.bitki(.9, 8.95, 0, 1.7, "5a5f66", kap=.45)
    with o.yer(8.9, 18.2, 0, 215): yk(o, (0, 0, .04), (.3, .9, .08), "b9bcc0", "metal", .01); yk(o, (0, 0, 1.08), (.016, .85, 2.0), "1d5f66", r=.003); Q.yazi(o, "PRIME LIVING", .0085, 0, 1.6, .1, "f6f5f2"); Q.yazi(o, "LUXURY STUDENT HOUSING", .0085, 0, 1.42, .042, "cfe6ec"); o.kutu((.009, 0, .7), (.003, .6, .8), "86cbd7", yuz="X"); o.kutukati((0, 0, 1.0), (.2, .8, 2.0))
    for x, y, d in ((-15.0, 13.0, 0), (23.4, 13.0, 180)): Q.koltuk(o, x, y, 1.8, d, Q.MURDUM, "hali", 2, h=.76, der=.78); o.bitki(x, y + 1.6, 0, 1.8, "f1efe9", kap=.42)
    o.cerceve(-15.44, 13.0, 1.65, 1.1, .7, 0); o.cerceve(23.89, 13.0, 1.65, 1.1, .7, 180)
