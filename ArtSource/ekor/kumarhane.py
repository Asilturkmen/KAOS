"""Ekor'un altı: bodrum merdiveni, kemerli tünel, fuaye ve yuvarlak kumarhane salonu.
Üslup: 1950'ler çöl kenti kumarhanesi (art deco + atom çağı). Tasarım özgündür; Fallout'tan model, logo ya da doku alınmadı.
Oyun masaları ve VIP odası kumar_masa.py'de."""
from ekor_kit import *
import kumar_masa as KM
KIR, KOYU, ALT, KREM, GECE, PET = "7a1420", "3c0c14", "c08a35", "ead9b4", "10202c", "0f4a48"
AMP = (1, .8, .48)


def bak(o, P_, hedef, renk, desen="duz", uv=None, isik=0.0):
    """Yüzü hedef noktaya baktırır."""
    V = [Vector(p) for p in P_]; n = (V[1] - V[0]).cross(V[2] - V[0]); m = sum(V, Vector()) / len(V)
    if n.dot(Vector(hedef) - m) < 0: P_ = P_[::-1]; uv = uv[::-1] if uv else None
    o.yuz(P_, renk, desen, uv, isik)


def tz(y): return MER["z"] + (TUN["z1"] - MER["z"]) * (y - TUN["y0"]) / (TUN["y1"] - TUN["y0"])


def tunel(o):
    X, a, b = TUN["x"], MER["y0"], MER["y1"]; g = (MER["x1"] - MER["x0"]) / 2; u = 1.4; mz = lambda y: MER["z"] * (y - a) / (b - a); R = TUN["en"] / 2; D = 1.7
    with o.yer(X, 0, KOT):
        # merdiven kovası
        with o.yer(0, b, MER["z"], -90): o.merdiven(0, b - a, -g, g, 0, -MER["z"], "6d6a66", "duz", 30)
        ust = lambda y: 0 if y <= u + 1e-6 else -.6 + (y - u) / (b - u) * (MER["z"] + 2.7 + .6); n = 18; ys = sorted({a + (b - a) * i / n for i in range(n + 1)} | {u, u + .001})
        for y0, y1 in zip(ys, ys[1:]):
            for t in (-1, 1):
                m = 4; Z = lambda y, k: (mz(y) - .3) * (1 - k / m) + ust(y) * k / m
                for k in range(m): q = [(t * g, y0, Z(y0, k)), (t * g, y1, Z(y1, k)), (t * g, y1, Z(y1, k + 1)), (t * g, y0, Z(y0, k + 1))]; bak(o, q, (0, (y0 + y1) / 2, q[0][2]), "8f8a80", "duz", [(p[1], p[2]) for p in q])
            if y0 > u: q = [(-g, y0, ust(y0)), (g, y0, ust(y0)), (g, y1, ust(y1)), (-g, y1, ust(y1))]; bak(o, q, (0, y0, -9), "5a554e")
        bak(o, [(-g, u, -.6), (g, u, -.6), (g, u, 0), (-g, u, 0)], (0, u - 3, -.3), "5a554e"); [o.engel((t * (g + .1), a), (t * (g + .1), b), MER["z"] - .5, 0, .2) for t in (-1, 1)]
        for y in (-1.2, 2.6): o.kutu((-g + .05, y, mz(y) + 2.2), (.1, .16, .24), "2a2c30", gen=2); o.kutu((-g + .11, y, mz(y) + 2.2), (.03, .1, .16), (1, .62, .3), "isik", isik=2.2, gen=2); o.lamba(-g + .3, y, mz(y) + 2.2, 34, (1, .62, .32), .12)
        # tünel: ilk 7 m eski fayans, sonra bordo lake ve altın kemerler
        P_ = [(-R, 0), (-R, .85), (-R, D)] + [(-R * math.cos(math.pi * i / 10), D + R * math.sin(math.pi * i / 10)) for i in range(1, 10)] + [(R, D), (R, .85), (R, 0)]; S = [0]
        for p, q in zip(P_, P_[1:]): S.append(S[-1] + math.dist(p, q))
        y0, y1 = TUN["y0"], TUN["y1"]; N = 34; Y = [y0 + (y1 - y0) * i / N for i in range(N + 1)]; gec = 12.4
        for ya, yb in zip(Y, Y[1:]):
            eski = yb < gec
            for i in range(len(P_) - 1):
                (x0, h0), (x1, h1) = P_[i], P_[i + 1]; alt = i in (0, len(P_) - 2); q = [(x0, ya, tz(ya) + h0), (x0, yb, tz(yb) + h0), (x1, yb, tz(yb) + h1), (x1, ya, tz(ya) + h1)]; bak(o, q, (0, (ya + yb) / 2, tz(ya) + 1.4), "b9b39f" if eski else (KOYU if alt else KIR), "metro" if eski else "lake", [(ya, S[i]), (yb, S[i]), (yb, S[i + 1]), (ya, S[i + 1])])
            for x0, x1, c, d in ((-R, -.95, "4a4744" if eski else "17171a", "karo" if eski else "smermer"), (-.95, 0, "4a4744" if eski else KIR, "karo" if eski else "casino"), (0, .95, "4a4744" if eski else KIR, "karo" if eski else "casino"), (.95, R, "4a4744" if eski else "17171a", "karo" if eski else "smermer")): q = [(x0, ya, tz(ya)), (x1, ya, tz(ya)), (x1, yb, tz(yb)), (x0, yb, tz(yb))]; bak(o, q, (0, ya, 9), c, d, [(p[0], p[1]) for p in q])
        o.kyuz.append([tuple(o.y[-1] @ Vector(p)) for p in ((-R - .1, y0 - .05, tz(y0)), (R + .1, y0 - .05, tz(y0)), (R + .1, y1 + .05, tz(y1)), (-R - .1, y1 + .05, tz(y1)))]); [o.engel((t * (R + .1), y0), (t * (R + .1), y1), tz(y1) - .3, tz(y0) + 3.4, .2) for t in (-1, 1)]
        for (xa, ha), (xb, hb) in list(zip(P_, P_[1:]))[2:-2]: o.kyuz.append([tuple(o.y[-1] @ Vector(p)) for p in ((xa, y0, tz(y0) + ha), (xa, y1, tz(y1) + ha), (xb, y1, tz(y1) + hb), (xb, y0, tz(y0) + hb))][::-1])   # tavan: kamera dışarı çıkmasın
        o.kyuz.append([tuple(o.y[-1] @ Vector(p)) for p in ((-g, u, -.6), (-g, b, MER["z"] + 2.7), (g, b, MER["z"] + 2.7), (g, u, -.6))])
        def kemer(y, w, k, renk, desen, isik=0.0):
            I_ = [((x if abs(x) < R - 1e-6 else math.copysign(R, x)) * (1 - k / R), D + (h - D) * (1 - k / R) if h > D else h) for x, h in P_]; z = tz(y)
            for (x0, h0), (x1, h1), (c0, e0), (c1, e1) in zip(I_, I_[1:], P_, P_[1:]):
                bak(o, [(x0, y - w, z + h0), (x0, y + w, z + h0), (x1, y + w, z + h1), (x1, y - w, z + h1)], (0, y, z + 1.4), renk, desen, None, isik)
                for t in (-1, 1): bak(o, [(x0, y + t * w, z + h0), (x1, y + t * w, z + h1), (c1, y + t * w, z + e1), (c0, y + t * w, z + e0)], (0, y + t * 9, z + 1), ALT, "metal")
        [kemer(y, .09, .05, "5a554e", "duz") for y in (7.2, 9.8)]; y = gec + .15
        while y < y1 - .3: kemer(y, .16, .1, ALT, "metal"); kemer(y + .001, .045, .115, AMP, "isik", 2.3); o.lamba(0, y, tz(y) + 2.8, 60, (1, .74, .42), .8); y += 2.9
        for y in (6.4, 9.0, 11.4): o.boru((0, y, tz(y) + 3.2), (0, y, tz(y) + 2.85), .01, "1b1b1e", n=4); o.kutu((0, y, tz(y) + 2.8), (.09, .09, .12), (1, .72, .4), "isik", isik=2.6, gen=2); o.lamba(0, y, tz(y) + 2.65, 38, (1, .7, .4), .15)
        o.boru((R - .08, y0, tz(y0) + 2.0), (R - .08, gec, tz(gec) + 2.0), .05, "6a4a34", "metal", 8); o.boru((R - .07, y0, tz(y0) + 1.8), (R - .07, gec, tz(gec) + 1.8), .03, "3a3c42", n=6)
        # merdivenin indiği uç
        with o.yer(0, 0, MER["z"]): o.dv((R, y0), (-R, y0), [(0, 3.2, "b9b39f", "metro")], [dict(s0=R - g, s1=R + g, z0=0, z1=2.7, tip="kapi", der=0)], pervaz=None, kati=False); [o.engel((t * g, y0 - .1), (t * (R + .1), y0 - .1), 0, 3.2, .2) for t in (-1, 1)]
        # iniş yönünü gösteren neon
        with o.yer(-R + .02, 11.2, tz(11.2) + 1.65): o.neon("KUMARHANE", 0, 0, .16, .2, (1, .25, .15), 0, 3.0, guc=8); [o.boru((.04, .55 + .02, -.1), (.04, -.55, -.1), .012, (1, .75, .3), "isik", 5, 2.6)]
        o.yildiz(-R + .03, 15.4, tz(15.4) + 1.6, .42, 0); o.yildiz(R - .03, 18.3, tz(18.3) + 1.6, .42, 180); o.yildiz(-R + .03, 21.2, tz(21.2) + 1.6, .42, 0); o.yildiz(R - .03, 24.1, tz(24.1) + 1.6, .42, 180)


def paye(o, p, don, h, en=.5):
    """Duvarda basamaklı altın-krem ayak ve üstünde yelpaze aplik (yüzü +x)."""
    with o.yer(*p, 0, don):
        o.kutu((.05, 0, h / 2), (.1, en, h), KREM, "lake", gen=.8, yuz="XyY"); [o.kutu((.12, t * en * .25, h / 2), (.05, .06, h), ALT, "metal", gen=.9, yuz="XyY") for t in (-1, 0, 1)]; o.kutu((.09, 0, .15), (.18, en + .08, .3), "17171a", "smermer", gen=.8); o.kutu((.1, 0, h - .12), (.2, en + .1, .24), ALT, "metal", gen=.8)
        for i in range(7): a = math.radians(-60 + 20 * i); o.yuz([(.2, 0, 2.0), (.24, .34 * math.sin(a - .16), 2.0 + .42 * math.cos(a - .16)), (.24, .34 * math.sin(a + .16), 2.0 + .42 * math.cos(a + .16))][::-1], AMP, "isik", None, 1.7 if i % 2 else 2.4)
        o.lamba(.42, 0, 2.3, 16, (1, .76, .44), .25)


def ip(o, A, renk="7a1420"):
    """Altın dikmeler arasında kadife ip."""
    for x, y in A: o.silindir(x, y, 0, .03, .17, ALT, "metal", 12); o.silindir(x, y, .03, .95, .025, ALT, "metal", 7); o.silindir(x, y, .95, 1.03, .05, ALT, "metal", 9, .02)
    for (x0, y0), (x1, y1) in zip(A, A[1:]): o.yol([(x0 + (x1 - x0) * i / 6, y0 + (y1 - y0) * i / 6, .88 - .9 * (i / 6) * (1 - i / 6)) for i in range(7)], .025, renk, n=5)


def fuaye(o):
    W, h, y0, y1 = FUA["en"] / 2, FUA["h"], FUA["y0"], FUA["y1"]; R = TUN["en"] / 2; k = 2.5
    with o.yer(TUN["x"], 0, KOT + TUN["z1"]):
        o.zemin(-W, y0, W, y1, "17171a", "smermer", gen=.7); o.zemin(-2.0, y0, 2.0, y1, KIR, "casino", .008, False, .6); [o.kutu((t * 2.03, (y0 + y1) / 2, .006), (.06, y1 - y0, .012), ALT, "metal", gen=1, yuz="Z") for t in (-1, 1)]
        duv = [(0, 1.0, KOYU, "lambri"), (1.0, 1.08, ALT, "metal"), (1.08, h, KIR, "lake")]
        o.dv((W, y0), (-W, y0), duv, [dict(s0=W - R, s1=W + R, z0=0, z1=3.2, tip="kapi", der=0)], pervaz=None); o.dv((-W, y0), (-W, y1), duv); o.dv((-W, y1), (W, y1), duv, [dict(s0=W - k, s1=W + k, z0=0, z1=3.4, tip="kapi", der=0)], pervaz=None); o.dv((W, y1), (W, y0), duv)
        for i in range(10):   # tünel kemerinin köşe dolgusu ve altın çerçevesi
            a, b = math.pi * i / 10, math.pi * (i + 1) / 10; p, q = [(-R * math.cos(t), 1.7 + R * math.sin(t)) for t in (a, b)]; bak(o, [(p[0], y0 + .004, p[1]), (q[0], y0 + .004, q[1]), (q[0], y0 + .004, 3.21), (p[0], y0 + .004, 3.21)], (0, 99, 2), KIR, "lake"); o.boru((p[0], y0 + .05, p[1]), (q[0], y0 + .05, q[1]), .07, ALT, "metal", 6)
        [o.boru((t * R, y0 + .05, 0), (t * R, y0 + .05, 1.7), .07, ALT, "metal", 6) for t in (-1, 1)]
        # basamaklı tavan, ışıklı halkalar
        o.tavan(-W, y0, W, y1, h, KREM, "lake"); cy = (y0 + y1) / 2
        with o.yer(0, cy, 0):
            for r, z, c in ((4.6, h - .02, ALT), (4.3, h - .1, KIR), (3.1, h - .2, ALT), (2.9, h - .28, GECE)): o.hk(0, r, 0, 360, z, None, c, "lake" if c != ALT else "metal", True, .8); o.sd(r, 0, 360, z, h, ALT, "metal", False, .8)
            [o.hk(r, r + .07, 0, 360, z, None, AMP, "isik", True, .5, isik=2.5) for r, z in ((4.42, h - .125), (2.98, h - .225), (1.5, h - .3))]; o.sd(.5, 0, 360, h - .9, h - .28, AMP, "duz", False, .3, isik=1.6, r2=.75); o.hk(0, .5, 0, 360, h - .9, None, ALT, "metal", True, .3)
            for i in range(16): a = 22.5 * i; q = [(r * math.cos(math.radians(a + d)), r * math.sin(math.radians(a + d)), h - .3) for r, d in ((.8, -3), (2.7, -1.2), (2.7, 1.2), (.8, 3))]; bak(o, q, (0, 0, 0), ALT, "metal")
            for i in range(6): a = math.radians(60 * i); o.lamba(3.7 * math.cos(a), 3.7 * math.sin(a), h - .5, 100, (1, .78, .5), .6)
            o.lamba(0, 0, h - 1.1, 140, (1, .8, .52), .6)
        for t in (-1, 1): [paye(o, (t * W, y), 180 if t > 0 else 0, h) for y in (y0 + .4, y1 - .4)]; [paye(o, (t * x, y1), -90, h) for x in (3.1, 5.6)]; paye(o, (t * 4.6, y0), 90, h)
        # tabela: salona açılan ağzın üstünde
        o.kutu((0, y1 - .16, 3.98), (6.0, .32, 1.02), KOYU, "lake", gen=.8); [o.kutu((0, y1 - .2, z), (6.2, .4, .07), ALT, "metal", gen=1) for z in (3.46, 4.5)]; o.neon("VISTA CASINO", 0, y1 - .36, 3.98, .52, (1, .32, .16), -90, 3.2, guc=40, font=I.font(BROAD))
        o.ampuller([(-3.0 + 6.0 * i / 24, y1 - .4, z) for i in range(25) for z in (3.46, 4.5)]); [o.yildiz(t * 2.72, y1 - .34, 3.98, .34, -90) for t in (-1, 1)]
        for t in (-1, 1): o.kutu((t * (k + .09), y1 + .1, 1.7), (.18, .7, 3.4), ALT, "metal", True, gen=.8)
        o.kutu((0, y1 + .2, 3.45), (2 * k + .36, .5, .1), ALT, "metal", gen=.8); o.zemin(-k, y1, k, y1 + .5, KIR, "casino", -.004, True, .5)
        # solda kasa kafesi, sağda vestiyer: içleri niş gibi derin durur
        for t, ad, c in ((-1, "KASA", PET), (1, "GARDIROP", KOYU)):
            with o.yer(t * W, cy, 0, 0 if t < 0 else 180):
                o.kutu((.012, 0, 2.05), (.02, 5.0, 2.0), GECE, "lake", gen=.6, yuz="X"); o.kutu((.7, 0, .55), (.4, 5.4, 1.1), c, "lambri", True, gen=.6); o.kutu((.72, 0, 1.12), (.46, 5.5, .06), "17171a", "smermer", gen=.6); o.kutu((.45, 0, 3.15), (.9, 5.4, .5), ALT, "metal", gen=.7); [o.kutu((.45, s_ * 2.62, 2.1), (.9, .16, 1.9), ALT, "metal", gen=.7) for s_ in (-1, 1)]; o.engel((.8, -2.7), (.8, 2.7), 1.1, 3.4, .1)
                o.kutu((.915, 0, 3.15), (.02, 2.6, .4), KOYU, "lake", gen=1, yuz="X"); o.yaz(ad, .94, 0, 3.15, .3, AMP, 0, 2.4, .02, BROAD, 1.15); o.kutu((.3, 0, 2.88), (.3, 4.9, .03), (1, .85, .6), "isik", isik=1.6, yuz="z", gen=.8); o.lamba(.45, 0, 2.8, 42, (1, .82, .55), .3, "AREA", (0, 0, -1), 4.6)
                if t < 0:
                    [o.boru((.82, -2.5 + 5.0 * i / 40, 1.15), (.82, -2.5 + 5.0 * i / 40, 2.9), .011, ALT, "metal", 4) for i in range(41) if abs(abs(-2.5 + 5.0 * i / 40) - 1.25) > .3]; [o.yol([(.82, s_ * 1.25 - .32, 1.15), (.82, s_ * 1.25 - .32, 1.6), (.82, s_ * 1.25, 1.78), (.82, s_ * 1.25 + .32, 1.6), (.82, s_ * 1.25 + .32, 1.15)], .02, ALT, "metal") for s_ in (-1, 1)]; o.kasa(.66, .55, 1.15, 180)
                else:
                    o.boru((.3, -2.4, 2.55), (.3, 2.4, 2.55), .02, ALT, "metal", 6)
                    o.yaz("SİLAH · KIYAFET · ARABA", .905, 0, .72, .15, AMP, 0, 1.6, .012, "GOTHICB.TTF", 1.15)
                    for i in range(17):
                        y = -2.2 + .275 * i; c2 = o.r.choice(("26282c", "4a3a2a", "5e1620", "3a4a5a", "8a7a5a", "17171a"))
                        if abs(y) > .5: o.kutu((.3, y, 1.98), (.42, .1, .95), c2, "perde", gen=1); o.boru((.3, y, 2.45), (.3, y, 2.56), .008, "c3c7cb", n=3)
        for t in (-1, 1): ip(o, [(t * 2.35, y0 + 1.6 + 1.7 * i) for i in range(3)]); o.koltuk(t * 5.3, y0 + .75, 1.7, 90, "bordo"); o.bitki(t * 6.0, y1 - 1.1, 0, 1.9, "c79a45", yay=.55)
        o.cikis(0, y0 + .02, 3.75, 90)


def korkdilim(o, r, a0, a1, z0, z1=None, h=1.02):
    """Yay boyunca altın korkuluk; z0'dan z1'e eğimli olabilir."""
    z1 = z0 if z1 is None else z1; n = max(2, round(math.radians(abs(a1 - a0)) * r / .95)); C = lambda i, d=0: (r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z0 + (z1 - z0) * i / n + d)
    for i in range(n + 1): o.boru(C(i), C(i, h), .028, ALT, "metal", 6)
    for i in range(n):
        o.boru(C(i, h), C(i + 1, h), .045, "3a1a14", "ahsap", 6); [o.boru(C(i, d), C(i + 1, d), .016, ALT, "metal", 4) for d in (.12, .82)]; A, B_ = Vector(C(i, .12)), Vector(C(i + 1, .12)); u = Vector((0, 0, .7))
        for s_ in (.17, .5, .83): p = A.lerp(B_, s_); o.boru(tuple(p), tuple(p + u), .012, ALT, "metal", 4)
        o.boru(tuple(A.lerp(B_, .17) + u * .5), tuple(A.lerp(B_, .5) + u), .01, ALT, "metal", 3); o.boru(tuple(A.lerp(B_, .5) + u), tuple(A.lerp(B_, .83) + u * .5), .01, ALT, "metal", 3)
        p, q = C(i), C(i + 1); o.engel(p[:2], q[:2], min(p[2], q[2]), max(p[2], q[2]) + 1.15, .1)


def kumar(o):
    R, G_, T_ = SAL["r"], SAL["ust"] - SAL["alt"], 8.0; ri = 14.4; ag = 7.2; S0, S1 = 62, 118; P0, P1 = 12.2, 14.4; aci = 36
    with o.yer(SAL["x"], SAL["y"], KOT + SAL["alt"]):
        # döşeme: ortada mermer, çevrede halı, galerinin altında mermer yol
        o.hk(0, 5.6, 0, 360, 0, None, "17171a", "smermer", gen=.8, kati=False, bol=96); o.hk(5.6, 5.72, 0, 360, .001, None, ALT, "metal", bol=96); o.hk(5.72, 11.6, 0, 360, 0, None, KIR, "casino", gen=.85, bol=96); o.hk(11.6, 11.72, 0, 360, .001, None, ALT, "metal", bol=96); o.hk(11.72, 14.9, 0, 360, 0, None, "1f1a1a", "smermer", gen=.85, bol=96); o.hk(14.9, R, 0, 360, 0, None, KIR, "casino", gen=.9, bol=96)
        o.kyuz += [[tuple(o.y[-1] @ Vector((x * 21, y * 21, 0))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]
        for i in range(16): a = 22.5 * i + 11.25; q = [(r * math.cos(math.radians(a + d)), r * math.sin(math.radians(a + d)), .002) for r, d in ((4.4, 0), (4.9, -3.4), (5.5, 0), (4.9, 3.4))]; bak(o, q, (0, 0, 9), ALT, "metal")
        # çevre duvarı
        L, L1 = -90 + ag, 270 - ag; kw = math.degrees(math.asin(VIP["kapi"] / R)); K0, K1 = VIP["aci"] - kw, VIP["aci"] + kw; kh = 2.3
        for a, b in ((L, K0), (K1, L1)): o.sd(R, a, b, 0, 1.0, KOYU, "lambri", gen=.9); o.sd(R, a, b, 1.0, T_, KIR, "lake", gen=.95)
        o.sd(R, K0, K1, kh, T_, KIR, "lake", gen=.95); o.sd(R, -90 - ag, L, 0, G_, KIR, "lake", gen=.9); o.sd(R, -90 - ag, L, G_ + 3.4, T_, KIR, "lake", gen=.9)
        for z0, z1, a, b in ((0, T_, L, K0), (0, T_, K1, L1), (kh, T_, K0, K1), (0, G_ - .05, -90 - ag, L)):
            n = max(2, round((b - a) / 8))
            for i in range(n): p, q = [((R + .15) * math.cos(math.radians(a + (b - a) * j / n)), (R + .15) * math.sin(math.radians(a + (b - a) * j / n))) for j in (i, i + 1)]; o.engel(p, q, z0, z1, .3)
        [o.kusak(R, a, b, z, z + .1, .06, ALT) for z, a, b in ((1.0, L, K0 - .25), (1.0, K1 + .25, L1), (G_ + 1.0, L, L1), (G_ + 3.55, L, L1))]; KM.gizlikapi(o, R, kh); o.kusak(R, L, L1, T_ - .18, T_, .18, ALT)
        # galeri (sahnenin önünde açık)
        ga, gb = S1 - 360, S0; o.hk(ri, R, ga, gb, G_, None, KIR, "casino", gen=.95, kati=True); o.hk(ri, ri + .5, ga, gb, G_ + .003, None, "17171a", "smermer", gen=.8); o.hk(ri, R, ga, gb, G_ - .36, None, KREM, "lake", True, .95, kati=True); o.sd(ri, ga, gb, G_ - .42, G_, ALT, "metal", True, .8); o.hk(ri, ri + .3, ga, gb, G_ - .42, None, ALT, "metal", True, .8); o.sd(ri + .3, ga, gb, G_ - .42, G_ - .36, ALT, "metal", False, .8)
        o.sd(ri - .012, ga, gb, G_ - .27, G_ - .2, AMP, "isik", True, .7, isik=2.4); o.hk(16.9, 17.0, ga, gb, G_ - .365, None, AMP, "isik", True, .7, isik=2.2)
        for a, t in ((ga, -1), (gb, 1)):
            C = lambda r, z, d=0: (r * math.cos(math.radians(a + d)), r * math.sin(math.radians(a + d)), z); bak(o, [C(ri, G_ - .42), C(R, G_ - .42), C(R, G_), C(ri, G_)], C(17, G_, t * 40), ALT, "metal")
            for i in range(6): p, q = C(ri + (R - ri) * i / 6, G_, -t * .2), C(ri + (R - ri) * (i + 1) / 6, G_, -t * .2); o.boru((*p[:2], G_ + 1.02), (*q[:2], G_ + 1.02), .045, "3a1a14", "ahsap", 6); [o.boru((*p[:2], G_ + d), (*q[:2], G_ + d), .016, ALT, "metal", 4) for d in (.12, .47, .82)]; o.boru((*p[:2], G_), (*p[:2], G_ + 1.02), .028, ALT, "metal", 6)
            o.engel(C(ri, 0)[:2], C(R, 0)[:2], G_, G_ + 1.15, .1)
        pa = 10; korkdilim(o, ri, -90 + pa, gb, G_); korkdilim(o, ri, ga, -90 - pa, G_)
        # sahanlık ve iki kavisli merdiven
        o.hk(P0, P1, -90 - pa, -90 + pa, G_, None, KIR, "casino", gen=.8, kati=True); o.sd(P0, -90 - pa, -90 + pa, 0, G_, KOYU, "lake", gen=.7); o.kusak(P0, -90 - pa, -90 + pa, G_ - .42, G_, .05, ALT); korkdilim(o, P0, -90 - pa, -90 + pa, G_); o.sd(P1, -90 - pa, -90 + pa, 0, G_ - .36, KOYU, "lake", False, .9); n = 24
        for t in (-1, 1):
            f = lambda i: -90 + t * (pa + aci * i / n); X = lambda r, a, z: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
            for i in range(n):
                z = G_ * (1 - (i + 1) / n); lo, hi = sorted((f(i), f(i + 1))); o.hk(P0, P0 + .3, lo, hi, z, None, "17171a", "smermer", gen=2); o.hk(P0 + .3, P1 - .3, lo, hi, z, None, KIR, "hali", gen=2); o.hk(P1 - .3, P1, lo, hi, z, None, "17171a", "smermer", gen=2); zu = z + G_ / n; q = [X(P0, f(i), z), X(P1, f(i), z), X(P1, f(i), zu), X(P0, f(i), zu)]; bak(o, q, X(13.3, f(i + 3), z), KOYU, "duz"); q = [X(P0, f(i) + t * .03, zu - .035), X(P1, f(i) + t * .03, zu - .035), X(P1, f(i) + t * .03, zu), X(P0, f(i) + t * .03, zu)]; bak(o, q, X(13.3, f(i + 3), z), ALT, "metal")
                if z > .02: o.sd(P0, lo, hi, 0, z, KOYU, "lake", True, .9); o.sd(P1, lo, hi, 0, z, KOYU, "lake", False, .9)
            m = 8; [o.kyuz.append([tuple(o.y[-1] @ Vector(p)) for p in (lambda a, b, za, zb: [X(P0 - .02, a, za), X(P1 + .02, a, za), X(P1 + .02, b, zb), X(P0 - .02, b, zb)][::t])(-90 + t * (pa + aci * i / m), -90 + t * (pa + aci * (i + 1) / m), G_ * (1 - i / m), G_ * (1 - (i + 1) / m))]) for i in range(m)]
            korkdilim(o, P0 + .05, -90 + t * pa, -90 + t * (pa + aci), G_, 0); korkdilim(o, P1 - .05, -90 + t * pa, -90 + t * (pa + aci), G_, 0)
            [o.engel(X(r, -90 + t * (pa + aci * i / 6), 0)[:2], X(r, -90 + t * (pa + aci * (i + 1) / 6), 0)[:2], 0, max(.1, G_ * (1 - (i + 1) / 6)), .1) for r in (P0, P1) for i in range(6)]
            with o.kutupta(P0 - .15, -90 + t * (pa + aci + 1.5)): o.silindir(0, 0, 0, 1.15, .13, "17171a", "smermer", 12); o.silindir(0, 0, 1.15, 1.5, .17, AMP, "duz", 14, .2, isik=1.8)
        with o.kutupta(P0 - .01, -90, 0, 180): o.yildiz(0, 0, 2.05, 1.25, 0, 12); o.yaz("VISTA", .06, 0, .62, .42, AMP, 0, 2.2, .04, BROAD, 1.2)
        # kolonlar: bordo gövde, altın yivler, yukarıda yelpaze başlık
        for i in range(12):
            a = 15 + 30 * i; sah = S0 < a % 360 < S1
            with o.kutupta(ri + .45 if not sah else ri + .2, a):
                o.silindir(0, 0, 0, .5, .46, "17171a", "smermer", 16, .42); o.silindir(0, 0, .5, T_ - 1.0, .32, KOYU, "lake", 16, ust=False, kati=True)
                for j in range(8): q = math.tau * j / 8; o.boru((.325 * math.cos(q), .325 * math.sin(q), .5), (.325 * math.cos(q), .325 * math.sin(q), T_ - 1.0), .03, ALT, "metal", 4)
                [o.silindir(0, 0, z, z + .1, .38, ALT, "metal", 16, alt=True) for z in (.5, G_ - .55, G_ + .02, T_ - 1.1)]; o.silindir(0, 0, T_ - 1.0, T_ - .02, .34, AMP, "duz", 16, .95, isik=.9, ust=False)
                for j in range(10): q = math.tau * j / 10; o.boru((.35 * math.cos(q), .35 * math.sin(q), T_ - 1.0), (.97 * math.cos(q), .97 * math.sin(q), T_ - .02), .03, ALT, "metal", 4)
            o.lamba((ri - .5) * math.cos(math.radians(a)), (ri - .5) * math.sin(math.radians(a)), T_ - 1.0, 130, (1, .74, .42), .5)
        # tavan halkası ve gece mavisi kubbe
        Rk = 13.2; o.hk(Rk, R, 0, 360, T_, None, KREM, "lake", True, .95, kati=True); o.kusak(Rk, 0, 360, T_ - .25, T_, .12, ALT, ice=False); prof = [(Rk, T_ + .35), (Rk * .97, T_ + .9), (Rk * .86, T_ + 1.65), (Rk * .68, T_ + 2.3), (Rk * .46, T_ + 2.7), (Rk * .22, T_ + 2.9), (0, T_ + 2.95)]; o.sd(Rk, 0, 360, T_ - .25, T_ + .35, ALT, "metal", True, .8)
        for (r1, z1), (r0, z0) in zip(prof, prof[1:]): o.hk(r0, r1, 0, 360, z0, z1, GECE, "lake", True, .95, kati=True, bol=96)
        o.hk(Rk - .4, Rk, 0, 360, T_ + .34, None, AMP, "isik", False, .7, isik=2.0)
        kz = lambda r: next(z0 + (z1 - z0) * (r - r0) / (r1 - r0) for (r1, z1), (r0, z0) in zip(prof, prof[1:]) if r0 <= r <= r1)
        for i in range(24):
            a = 15 * i; rr = [Rk * k / 8 for k in range(2, 9)] if i % 2 == 0 else [Rk * k / 8 for k in range(5, 9)]
            for r0, r1 in zip(rr, rr[1:]): w = .09; q = [(r * math.cos(math.radians(a)) - s_ * w * math.sin(math.radians(a)), r * math.sin(math.radians(a)) + s_ * w * math.cos(math.radians(a)), kz(r) - .05) for r, s_ in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]; bak(o, q, (0, 0, 0), ALT, "metal")
        for i in range(150): r, a = Rk * .95 * math.sqrt(o.r.uniform(.05, 1)), o.r.uniform(0, 360); b = o.r.uniform(.02, .045); o.kutu((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), kz(r) - .06), (b, b, .02), (1, .93, .78), "isik", isik=3, yuz="z", gen=9)
        for r, z in ((8.6, 7.6), (6.2, 8.4), (3.9, 9.2)):   # asılı ışık halkaları
            o.sd(r, 0, 360, z, z + .28, ALT, "metal", False, .7); o.sd(r - .32, 0, 360, z, z + .28, ALT, "metal", True, .7); o.hk(r - .32, r, 0, 360, z, None, AMP, "isik", True, .6, isik=2.3); o.hk(r - .32, r, 0, 360, z + .28, None, ALT, "metal", False, .7)
            for i in range(6): a = math.radians(60 * i + r * 20); p = ((r - .16) * math.cos(a), (r - .16) * math.sin(a)); o.boru((*p, z + .28), (*p, kz(r - .16)), .014, ALT, "metal", 4); o.lamba(*p, z - .25, 190, (1, .78, .5), .8)
        # orta bar: yuvarlak tezgâh, kule ve tepesinde atom yıldızı
        bo = 14; o.sd(3.1, 0, 360, .14, 1.08, KOYU, "kapitone", False, .5); o.sd(3.02, 0, 360, 0, .14, "17171a", "metal", False, .8); o.hk(2.45, 3.3, 0, 360, 1.13, None, "17171a", "smermer", gen=.5); o.sd(3.3, 0, 360, 1.07, 1.13, ALT, "metal", False, .5); o.hk(3.1, 3.3, 0, 360, 1.07, None, AMP, "isik", True, .5, isik=1.8); o.sd(2.5, 0, 360, 0, 1.12, "26282c", "duz", True, .6)
        for i in range(18): p, q = [(2.88 * math.cos(math.radians(20 * j)), 2.88 * math.sin(math.radians(20 * j))) for j in (i, i + 1)]; o.engel(p, q, 0, 1.13, .84)
        o.boru((0, 0, 0), (0, 0, .01), .01, ALT); o.silindir(0, 0, 0, 1.0, 1.15, KOYU, "lambri", 24, kati=True); [o.silindir(0, 0, z, z + .05, r, ALT, "metal", 24, alt=True) for z, r in ((1.0, 1.2), (1.5, 1.12), (2.0, 1.04), (2.5, .96))]; o.silindir(0, 0, 1.0, 2.55, .72, (1, .72, .36), "duz", 20, .6, isik=.8, ust=False)
        for z, r in ((1.05, 1.02), (1.55, .94), (2.05, .86)):
            for i in range(26): a = math.tau * i / 26; c = o.r.choice(("2f6e45", "7a3b16", "b3221f", "e3b04a", "cfe0e6", "26282c", "5e1620")); x, y = r * math.cos(a), r * math.sin(a); o.silindir(x, y, z, z + .2, .035, c, n=6, ust=False); o.silindir(x, y, z + .2, z + .31, .035, c, n=6, r2=.012)
        o.silindir(0, 0, 2.55, 7.9, .5, KIR, "lake", 20, .28, ust=False)
        for j in range(8): q = math.tau * j / 8; o.boru((.52 * math.cos(q), .52 * math.sin(q), 2.55), (.3 * math.cos(q), .3 * math.sin(q), 7.9), .035, ALT, "metal", 4)
        for z, r in ((3.3, 1.25), (4.1, 1.05), (4.9, .85), (5.7, .68)): o.silindir(0, 0, z, z + .1, r, ALT, "metal", 24, alt=True); o.sd(r + .004, 0, 360, z + .025, z + .075, AMP, "isik", False, .4, isik=2.6); o.lamba(r + .3, 0, z - .1, 22, (1, .75, .42), .3); o.lamba(-r - .3, 0, z - .1, 22, (1, .75, .42), .3)
        o.silindir(0, 0, 7.9, 8.5, .28, ALT, "metal", 16, .05)
        for i in range(20):   # atom yıldızı
            z = 1 - 2 * (i + .5) / 20; a = i * 2.39996; r = math.sqrt(1 - z * z); d = Vector((r * math.cos(a), r * math.sin(a), z)); c = Vector((0, 0, 8.9)); L_ = 1.15 if i % 2 else .8; o.boru(tuple(c), tuple(c + d * L_), .018, ALT, "metal", 4); p = c + d * L_; o.kutu(tuple(p), (.1, .1, .1), AMP if i % 3 else (1, .3, .2), "isik", isik=3, gen=9)
        for i in range(bo): a = 360 * i / bo; p = (3.75 * math.cos(math.radians(a)), 3.75 * math.sin(math.radians(a))); o.tabure(*p, "kirmizi", "altin", .76, a + 180)
        for i in range(8): a = math.radians(45 * i + 10); o.lamba(2.9 * math.cos(a), 2.9 * math.sin(a), 2.5, 16, (1, .8, .52), .25); o.bardak(2.75 * math.cos(a), 2.75 * math.sin(a), 1.13)
        # sahne
        h = .9; sr = 13.4; o.hk(sr, R - .2, S0 + 3, S1 - 3, h, None, "8a5a34", "parke", gen=.8, kati=True); o.sd(sr, S0 + 3, S1 - 3, 0, h, KOYU, "lake", gen=.7); o.sd(sr - .03, S0 + 3, S1 - 3, h - .1, h, ALT, "metal", gen=.7)
        [o.engel(*[(sr * math.cos(math.radians(S0 + 3 + 50 * j / 6)), sr * math.sin(math.radians(S0 + 3 + 50 * j / 6))) for j in (i, i + 1)], 0, h - .02, .1) for i in range(6)]
        for t, a in ((-1, S0 + 3), (1, S1 - 3)):
            C = lambda r, z, d=0: (r * math.cos(math.radians(a + d)), r * math.sin(math.radians(a + d)), z); bak(o, [C(sr, 0), C(R, 0), C(R, h), C(sr, h)], C(17, .4, t * 30), KOYU, "lake"); o.engel(C(sr + 2.2, 0)[:2], C(R, 0)[:2], 0, h - .02, .1)
            m = C(sr + 1.2, 0, t * .0); q = a + 90 * t   # yan rampa basamakları: sahneden dışa iner
            with o.yer(m[0] + 2.0 * math.cos(math.radians(q)), m[1] + 2.0 * math.sin(math.radians(q)), 0, q + 180): o.merdiven(0, 2.0, -.9, .9, 0, h, "3a1a14", "ahsap", 5)
        o.sd(R - .5, S0 + 5, S1 - 5, h, 6.9, "8c1626", "perde", gen=.6)
        for t, a in ((-1, S0 + 6), (1, S1 - 6)):
            with o.kutupta(R - .75, a, h, 180): o.perde(0, 0, 2.6, 6.0, 0, "5e1620"); o.kutu((.1, t * -1.5, 3.2), (.5, .4, 6.4), ALT, "metal", gen=.9)
        o.sd(R - .95, S0 + 5, S1 - 5, 6.6, 7.6, KOYU, "lake", gen=.7); [o.kusak(R - .95, S0 + 5, S1 - 5, z, z + .1, .06, ALT) for z in (6.55, 7.55)]; o.hk(R - .95, R, S0 + 5, S1 - 5, 6.6, None, KOYU, "duz", True, .9); o.ampuller([((R - 1.04) * math.cos(math.radians(S0 + 6 + 44 * i / 30)), (R - 1.04) * math.sin(math.radians(S0 + 6 + 44 * i / 30)), z) for i in range(31) for z in (6.6, 7.6)])
        with o.kutupta(R - 1.15, 90, 0, 180): o.neon("VISTA CASINO", 0, 0, 7.08, .66, (1, .32, .16), 0, 3.2, guc=60, font=I.font(BROAD))
        with o.kutupta(16.4, 90, h, 180): o.silindir(0, 0, 0, .02, 1.3, ALT, "metal", 24)
        with o.kutupta(17.6, 78, h, 180): o.hoparlor(0, 0)
        with o.kutupta(17.6, 102, h, 180): o.hoparlor(0, 0)
        for a in (72, 81, 90, 99, 108): x, y = 13.0 * math.cos(math.radians(a)), 13.0 * math.sin(math.radians(a)); o.lamba(x, y, 7.4, 240, (1, .85, .62), .4, "SPOT", (.35 * math.cos(math.radians(a)), .35 * math.sin(math.radians(a)), -1), aci=70)
        for i in range(4): a = S0 + 10 + 12 * i; o.lamba(14.0 * math.cos(math.radians(a)), 14.0 * math.sin(math.radians(a)), h + .15, 26, (1, .4, .3), .3)
        # localar (galerinin altında), duvar ayakları, galeride oturma köşeleri
        for a in range(-240, 61, 15):
            on = -90 - 52 < a < -90 + 52; ust_ok = abs(a + 90) > 14
            if a % 30 == 0 or not on:
                with o.kutupta(R - .02, a + 7.5 if a < 60 else a, 0, 180): paye(o, (0, 0), 0, G_ - .4)
            if abs(a + 7.5 + 90) > 12 and a < 60:
                with o.kutupta(R - .02, a + 7.5, G_, 180): paye(o, (0, 0), 0, 3.55)
            if a % 30 == 0 and a < 60 and abs(a + 90) > 8:
                with o.kutupta(18.0, a, 0, 180): o.loca(-1.25, 0, 2.6, 0, "bordo", 1.25); [o.loca(.05, t * 1.45, 1.5, -90 * t, "bordo", 1.25) for t in (-1, 1)]; o.masa(.1, 0, 1.1, .8, .75, "3a1a14", "altin"); o.silindir(.1, 0, .75, .95, .06, AMP, "duz", 10, .1, isik=1.8); o.lamba(.1, 0, 1.6, 22, (1, .72, .4), .2)
            if a % 30 == 0 and a < 60 and ust_ok:
                with o.kutupta(17.9, a, G_, 180): o.yuvarlak(0, 0, .4, .62, "17171a", ALT, "smermer"); [o.berjer(.95 * math.cos(math.radians(q)), .95 * math.sin(math.radians(q)), q + 180, "0f4a48") for q in (75, -75, 180)]; o.silindir(0, 0, .62, .78, .05, AMP, "duz", 10, .09, isik=1.8)
                o.lamba(17.6 * math.cos(math.radians(a)), 17.6 * math.sin(math.radians(a)), T_ - .5, 90, (1, .78, .5), .7); o.lamba(16.9 * math.cos(math.radians(a)), 16.9 * math.sin(math.radians(a)), G_ - .5, 75, (1, .76, .46), .6)
        o.hk(R - .4, R + .2, 0, 360, -.012, None, KOYU, gen=.9)   # duvarla zemin arasındaki kılcal boşluktan gökyüzü görünmesin
        # altı oyun yeri: altın halka, ip, sarkan lamba ve masası (0 derecedeki şimdilik boş)
        tur = dict((a, t) for t, a in MASALAR)
        for a in (0, 38, 142, 180, 218, 322):
            with o.kutupta(MASA_R, a):
                o.hk(1.72, 1.8, 0, 360, .003, None, ALT, "metal", gen=.4); o.hk(0, 1.72, 0, 360, .002, None, PET, "hali", gen=.6); y_ = (-.45, .75) if tur.get(a) == "RULET" else (0,)
                for y in y_: o.boru((0, y, 3.1), (0, y, 7.6), .012, ALT, "metal", 4)
                for y in y_:
                    with o.yer(0, y): o.sd(.34, 0, 360, 2.75, 3.1, PET, "lake", False, .3, r2=.1); o.hk(0, .33, 0, 360, 2.77, None, AMP, "isik", True, .4, isik=2.6); o.lamba(0, 0, 2.65, 95 if len(y_) == 1 else 60, (1, .84, .58), .25)
                ip(o, [(1.95 * math.cos(math.radians(q)), 1.95 * math.sin(math.radians(q))) for q in (-50, 0, 50)]); KM.MASA[tur[a]](o) if a in tur else None
        KM.tabela(o, R, h)
        for a in (-56, -124, 122):
            with o.kutupta(18.9 if a > 0 else 16.2, a): o.bitki(0, 0, 0, 2.2, "c79a45", yay=.6)
        with o.kutupta(R - .04, -90, 0, 180): o.yildiz(0, 0, 2.0, .7, 0)
