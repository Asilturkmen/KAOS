"""Yurtlar bölgesi (kuzey): Alfam, Longson, DAÜ 2-6, Uğursal, Marmara, Kamacıoğlu, Akdeniz, misafirhaneler, Prime Living, Ramen, Gold Home, kilise ve aradaki dükkanlar."""
import math, random
from contextlib import contextmanager
import numpy as np
import kampus_kit as K
from kampus_kit import *

# ================================================================ bölgenin ortak yardımcıları
@contextmanager
def eksen(kod, sira=0):
    """Yerel eksen: köken OSM köşelerinin ortalaması (kapanış noktası iki kez sayılır), x ekseni en uzun kenara paralel (0-90 derece)."""
    osm(kod, sira); P = [b for b in K._osm if kod in (b["kod"], b["osm"])][sira]["dis"]; x, y = np.mean(P, 0); L = [(round(math.dist(a, b), 2), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) for a, b in zip(P, P[1:])]
    with yerel(x, y, max(L)[1] % 90): yield


def pencere(x, y, z, en, boy, tip="ikili", yon=270, cerceve="Beyaz", cik=.06):
    """Kitteki pencere, pencere eklerinin üstünde kalsın diye 5 cm önde."""
    a = math.radians(yon); K.pencere(x + math.cos(a) * .05, y + math.sin(a) * .05, z, en, boy, tip, yon, cerceve, cik)


def govde(plan, pervaz=None, balkon=None, klima=0, panjur=None, **kw):
    """kutle + ucuz pencere ekleri. pervaz=(en, renk) düz çerçeve; klima: 0..1 oran; panjur=(boy, renk) pencere altı ızgara;
    balkon=dict(kenar=küme, der, en, renk, tip="cam|demir|dolu", ilk=1, son=None)."""
    r = kutle(plan, **kw); K._S["kutle"][-1]["ek"] = dict(pervaz=pervaz, balkon=balkon, klima=klima, panjur=panjur); return r


def _levha(M, a, b, z0, z1, renk):
    """İki yüzü de görünen dik levha."""
    st = [(.3, .55), (.5, .55), (.5, .75), (.3, .75)]; K._dortgen(M, renk, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], st); K._dortgen(M, renk, [(*b, z0), (*a, z0), (*a, z1), (*b, z1)], st)


def _balkon(a, b, z, der, renk, tip, n, h=.95):
    """a-b duvar hattında, z döşeme üstü. tip: cam (camlı), demir (çubuklu), dolu (sıvalı), delik (delikli beton)."""
    L0, L1 = K._S["L0"], K._S["L1"]; K._prizma(L0, a, b, z - .14, z + .02, der, renk, n); c, d = b + n * (der - .04), a + n * (der - .04)
    if tip == "demir":
        for y in (.28, .6, .92): [_levha(L0, p, q, z + y - .025, z + y + .025, "GriAcik") for p, q in ((d, c), (a, d), (c, b))]
    else:
        r2 = dict(cam="GriAcik", dolu=renk, delik="GriAcik")[tip]
        u = (b - a) / np.linalg.norm(b - a) * .07  # yanlar döşeme ucundan 7 cm içeride, üst üste binmesin
        for p, q in ((d, c),) + (((a + u, d + u), (c - u, b - u)) if tip != "delik" else ()): _levha(L0, p, q, z + (.1 if tip == "cam" else .02), z + h, r2)
        if tip == "delik": u = (b - a) / np.linalg.norm(b - a); [K._dortgen(L0, "Gri", [(*(d + u * .12 + n * .02), z + y0), (*(c - u * .12 + n * .02), z + y0), (*(c - u * .12 + n * .02), z + y1), (*(d + u * .12 + n * .02), z + y1)]) for y0, y1 in ((.14, .42), (.52, .8))]
    K._prizma(L1, a, b, z - .14, z + h * (.75 if tip != "demir" else .1), der, r2 if tip != "demir" else renk, n)


def _ekler(rnd):
    S = K._S; hepsi = S["kutle"]; L0 = S["L0"]
    for k in hepsi:
        ek = k.get("ek")
        if not ek or not any(ek.values()): continue
        oteki = [o for o in hepsi if o is not k]; no = 0; bl = ek["balkon"]
        gizli = lambda p, z: any(o["z0"] - .01 <= z <= o["z1"] + .01 and K._icinde(p[0], p[1], o["P"]) and not any(K._icinde(p[0], p[1], h) for h in o["IC"]) for o in oteki)
        for halka in [k["P"]] + k["IC"]:
            for i, (a, b) in enumerate(zip(halka, halka[1:] + halka[:1])):
                A, B = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(B - A)); e = no; no += 1
                if L < .05: continue
                d = (B - A) / L; n = np.array([d[1], -d[0]]); z = k["z0"]; ozel = k["kenar"].get(e, "yok")
                for kt in range(k["kat"]):
                    h = k["zh"] if kt == 0 else k["kat_h"]; c = k["zemin"] if kt == 0 else k["cephe"]
                    if ozel != "yok": c = ozel[min(kt, len(ozel) - 1)] if isinstance(ozel, list) else ozel
                    if c:
                        kn = L - 2 * c["bos"]; say = c["say"] or int((kn - c["en"]) / c["ara"] + 1.001 if kn >= c["en"] else 0); bas = L / 2 - (say - 1) * c["ara"] / 2; en = c["en"]
                        for j in range(say):
                            s = bas + j * c["ara"]; m = A + d * s + n * .25; za = z + c["den"]; zb = za + c["boy"]; zz = (za + zb) / 2
                            if s - en / 2 < .04 or s + en / 2 > L - .04 or gizli(m, zz) or gizli(m - d * en * .5, zz) or gizli(m + d * en * .5, zz): continue
                            q = lambda x0, x1, y0, y1, renk, o=.035: K._dortgen(L0, renk, [(*(A + d * x0 + n * o), y0), (*(A + d * x1 + n * o), y0), (*(A + d * x1 + n * o), y1), (*(A + d * x0 + n * o), y1)], [(.4, .6), (.5, .6), (.5, .7), (.4, .7)])
                            x0, x1 = s - en / 2, s + en / 2
                            if ek["pervaz"]:
                                w, r = ek["pervaz"]; q(x0 - w, x1 + w, zb, zb + w, r); q(x0 - w, x1 + w, za - w, za, r); q(x0 - w, x0, za, zb, r); q(x1, x1 + w, za, zb, r)
                            if ek["panjur"]: w, r = ek["panjur"]; q(x0, x1, za - w, za - .03, r); q(x0 + .06, x1 - .06, za - w * .62, za - w * .5, "Gri", .045); q(x0 + .06, x1 - .06, za - w * .3, za - w * .18, "Gri", .045)
                            if ek["klima"] and c["p"] not in ("vitrin", "camduvar", "camkapi") and (say < 2 or c["ara"] - en > 1.1) and rnd.random() < ek["klima"] and x1 + 1.15 < L: y = za + .15; K._prizma(L0, A + d * (x1 + .3), A + d * (x1 + 1.05), y, y + .55, .32, "BeyazKirli", n); q(x1 + .38, x1 + .8, y + .08, y + .47, "Gri", .335)
                            if bl and e in bl["kenar"] and bl.get("ilk", 1) <= kt <= bl.get("son", 99): _balkon(A + d * (s - bl["en"] / 2), A + d * (s + bl["en"] / 2), z, bl["der"], bl["renk"], bl["tip"], n)
                    z += h


def yurt(ad):
    def sar(f):
        def g(): f(); _ekler(random.Random(ad))
        BINALAR[ad] = g; return f
    return sar


def serit(p, q, z0, z1, renk, cik=.05, uzak=True):
    """p'den q'ya giden duvarın (dışı sağda) önüne düz şerit veya boya."""
    a, b = np.array(K._g(p)), np.array(K._g(q)); d = (b - a) / np.linalg.norm(b - a); n = np.array([d[1], -d[0]])
    for M in K._hedef(uzak): K._prizma(M, a, b, K._z(z0), K._z(z1), cik, renk, n)


def kusak(plan, z0, z1, renk, cik=.05, uzak=True):
    for p, q in zip(plan, plan[1:] + plan[:1]): serit(p, q, z0, z1, renk, cik, uzak)


def ara_nokta(p, q, s): L = math.dist(p, q); return (p[0] + (q[0] - p[0]) * s / L, p[1] + (q[1] - p[1]) * s / L)
def dik_yon(p, q): return math.degrees(math.atan2(-(q[0] - p[0]), q[1] - p[1]))  # p->q duvarının baktığı yön


def otele(p, q, d):
    """p-q hattını dışa (sağa) d kadar taşır."""
    L = math.dist(p, q); n = ((q[1] - p[1]) / L * d, -(q[0] - p[0]) / L * d); return (p[0] + n[0], p[1] + n[1]), (q[0] + n[0], q[1] + n[1])


def dikme(p, q, s, en, der, z0, z1, renk): serit(ara_nokta(p, q, s - en / 2), ara_nokta(p, q, s + en / 2), z0, z1, renk, der)


def tabela(p, q, s, z, en, boy, renk, metin, yazi_renk="Beyaz", harf=None, cik=.18):
    """Duvar hattında s metresinde tabela kutusu ve yazısı."""
    serit(ara_nokta(p, q, s - en / 2), ara_nokta(p, q, s + en / 2), z - boy / 2, z + boy / 2, renk, cik); (a, _) = otele(ara_nokta(p, q, s), q, cik)
    if metin: yazi(metin, *a, z, harf or boy * .55, yazi_renk, yon=dik_yon(p, q), kalin=.02)


def yuvarlak(p, q, s, z, r, renk="Siyah", cik=.03, n=10):
    a, b = np.array(K._g(p)), np.array(K._g(q)); d = (b - a) / np.linalg.norm(b - a); m = np.array([d[1], -d[0]]); c = a + d * s + m * cik
    K._dortgen(K._S["L0"], renk, [(*(c + d * r * math.cos(2 * math.pi * i / n)), K._z(z) + r * math.sin(2 * math.pi * i / n)) for i in range(n)], [(.5, .5)] * n)


def gunesler(x0, x1, y, say, z, don=0):
    """Çatıda sıra sıra güneş enerjisi (panel + depo)."""
    for i in range(say):
        with yerel(x0 + (x1 - x0) * (i + .5) / say, y, don, z): kutu((0, 0, .55), (1.7, 1.2, .05), "Lacivert", egim=38, uzak=False); kutu((0, .7, 1.1), (1.5, .45, .45), "GriAcik", uzak=False)


def panjurlu(p, q, z0, z1, n=6):
    """Koyu boşluk önünde yatay lamel ızgara."""
    serit(p, q, z0, z1, "Siyah", .03); a, b = np.array(K._g(otele(p, q, .06)[0])), np.array(K._g(otele(p, q, .06)[1])); d = (b - a) / np.linalg.norm(b - a); m = np.array([d[1], -d[0]]) * .1; z0, z1 = K._z(z0), K._z(z1); h = (z1 - z0) / n
    for i in range(n): K._dortgen(K._S["L0"], "GriKoyu", [(*(a + m), z0 + h * (i + .12)), (*(b + m), z0 + h * (i + .12)), (*b, z0 + h * (i + .7)), (*a, z0 + h * (i + .7))])


# ================================================================ Alfam
_alfam = cephe("ikili", ara=3.15, en=1.5, boy=1.15, den=1.0, denizlik=False)


def alfam_ab():
    """A ve B blok: T planlı, 3 kat, gri kat kuşakları. İki blok birbirinin 180 derece dönmüşü."""
    P = [(-27.3, 1), (-7.3, 1), (-7.3, -18.2), (2.2, -18.2), (2.2, 1), (21.6, 1), (21.6, 10.7), (-27.3, 10.7)]; uc = cephe("ikili", ara=4, en=1.5, boy=1.15, den=1.0, say=1)
    z = govde(P, klima=.45, kat=3, kat_h=3.05, duvar="BeyazKirli", cephe=_alfam, kenar={2: uc, 5: uc, 7: uc}, silme=("Gri", .6, .06), bant=("Gri", .95, .1), esya=False)
    kusak(P, 0, .35, "Gri", .06); gunesler(-14, 9, 6.6, 12, z); gunesler(-14, 9, 3.6, 10, z)
    with yerel(-2.6, -8, 90): gunesler(-8, 6, 1.6, 6, 0); 
    for i in range(6):
        with yerel(-2.6, -15.5 + i * 2.6, 0, z): kutu((0, 0, .5), (7, 1.4, .05), "Lacivert", egim=30, uzak=False)
    kutle(dik(-6, -17.9, -1.5, -14), 1, 2.6, taban=z, cephe=None, duvar="BeyazKirli", parapet=.2, esya=False)
    pencere(-2.6, 10.7, .3, 2.6, 2.3, "camkapi", 90); sacak(dik(-5.2, 10.7, 0, 13.2), 2.9, .2, "Gri"); kolonlar([(-4.9, 12.9), (-.3, 12.9)], 0, 2.9, .25, "Gri"); plaka(dik(-5.2, 10.7, 0, 13.4), 0, .3, "Beton", kati=True); merdiven(-2.6, 13.4, 4, 2, 90)


@yurt("ALFAMDORMA")
def _():
    with eksen("ALFAMDORMA"): alfam_ab()


@yurt("ALFAMDORMB")
def _():
    with eksen("ALFAMDORMB"):
        with yerel(0, 0, 180): alfam_ab()


@yurt("ALFAMDORMC")
def _():
    with eksen("ALFAMDORMC"):
        P = [(6.5, -41.4), (6.5, -22), (26.1, -22), (26.1, -11.7), (6.5, -11.6), (6.5, 12.8), (26.1, 12.7), (26.1, 23.1), (6.5, 23.2), (6.5, 42.4), (-4.4, 42.4), (-4.4, 23.3), (-24.2, 23.3), (-24.2, 12.9), (-4.4, 12.8), (-4.4, -11.6), (-24.2, -11.5), (-24.2, -21.9), (-4.4, -21.9), (-4.4, -41.3)]
        z = govde(P, klima=.45, kat=3, kat_h=3.05, duvar="BeyazKirli", cephe=_alfam, kenar={i: None for i in (2, 6, 9, 12, 16, 19)}, silme=("Gri", .6, .06), bant=("Gri", .95, .1), esya=False); kusak(P, 0, .35, "Gri", .06)
        for y in (-16.8, 18): gunesler(-3, 5, y + 3.4, 4, z); gunesler(-3, 5, y + .8, 4, z); gunesler(-3, 5, y - 1.8, 4, z); gunesler(-3, 5, y - 4.4, 4, z)
        kutle(dik(-9.3, -2, -4.2, 7), 1, 3.2, duvar="BeyazKirli", cephe=cephe("camduvar", ara=2.8, en=2.4, boy=2.5, den=.2), parapet=.4, esya=False, bant=("Gri", .5, .08)); sacak(dik(-12, .5, -9.3, 4.5), 2.9, .2, "Gri"); kolonlar([(-11.7, .8), (-11.7, 4.2)], 0, 2.9, .25, "Gri"); pencere(-9.42, 2.5, .05, 2.4, 2.4, "camkapi", 180)


@yurt("ALFAMDORM4")
def _():  # Alfam Vista: Y planlı, zemin dükkan, üstü balkonlu
    ZH, KH, IC = 5.0, 3.05, 1.2
    def kanat(A, B, C, D, ust, uc_renk):
        a, b = otele(A, B, -IC); c, d = otele(C, D, -IC); a, d = ara_nokta(a, b, 2.8), ara_nokta(d, c, 2.8); L1_, L2_ = math.dist(a, b), math.dist(c, d); H = ZH + ust * KH
        pc = lambda L: cephe("balkon", ara=L / 6, en=1.9, boy=2.15, den=.08, say=6, bos=.2, denizlik=False); dk = lambda L: cephe("camduvar", ara=L / 6, en=L / 6 - .5, boy=4.3, den=.15, say=6, bos=.1, denizlik=False)
        govde([a, b, c, d], kat=ust + 1, kat_h=KH, zemin_h=ZH, cephe=None, kenar={0: [dk(L1_), pc(L1_)], 1: None, 2: [dk(L2_), pc(L2_)], 3: None}, parapet=.8, balkon=dict(kenar={0, 2}, der=IC, en=2.7, renk="Beyaz", tip="cam", ilk=2))
        for p, q, L in ((a, b, L1_), (c, d, L2_)):
            for i in (1, 3, 5): dikme(p, q, L * i / 6, 1.75, IC + .15, ZH, H + 1.7, "GriKoyu"); dikme(p, q, L * i / 6, .5, .5, 0, ZH, "GriKoyu")
            for i in range(6): dikme(p, q, L * (i + .5) / 6, 2.9, IC, H - .05, H + .15, "Beyaz")
            o0, o1 = otele(p, q, IC + .9); sacak([p, o0, o1, q], ZH - .2, .28); e0, e1 = otele(p, q, IC + .85)
            for u, v in ((e0, e1), (p, e0), (e1, q)):
                for M in K._hedef(True): _levha(M, np.array(K._g(u)), np.array(K._g(v)), K._z(ZH + .1), K._z(ZH + 1.05), "GriAcik")
            for i in (2, 4): s = L * i / 6; r0, r1 = ara_nokta(p, q, s - 1.4), ara_nokta(p, q, s + 1.4); f0, f1 = otele(r0, r1, IC + .86); serit(f0, f1, ZH + .08, ZH + 1.05, "GriKoyu", .05)
        serit(b, c, 0, H + .8, uc_renk, .06); W = math.dist(b, c); t = otele(b, c, .07)
        for kt in range(ust): pencere(*ara_nokta(*t, W - 2.6), ZH + kt * KH + 1, 1.5, 1.3, "ikili", dik_yon(b, c))
        pencere(*ara_nokta(*t, W - 2.6), 1.2, 1.5, 1.3, "ikili", dik_yon(b, c)); kutle([ara_nokta(b, c, .4), ara_nokta(b, c, 5.5), tuple(np.add(ara_nokta(b, c, 5.5), np.subtract(d, c) / L2_ * 5)), tuple(np.add(ara_nokta(b, c, .4), np.subtract(d, c) / L2_ * 5))], 1, 2.6, taban=H, cephe=None, duvar="GriAcik", parapet=.2, esya=False)
        return a, b, c, d, t, H
    with eksen("ALFAMDORM4"):
        N = kanat((9.6, -4), (25.8, 20.1), (9.8, 31), (-5.5, 8.3), 5, "Gri"); D = kanat((-4.9, -11.9), (7.9, -39), (22.8, -32), (9.6, -4), 5, "Gri"); G = kanat((-5.5, 8.3), (-38, 8.3), (-37.2, -11.9), (-4.9, -11.9), 6, "GriAcik")
        cek = [N[0], N[3], G[0], G[3], D[0], D[3]]; H = ZH + 5 * KH; koyu = cephe("koyu", ara=2.35, en=2.3, boy=3.0, den=.02, bos=.02, gir=.03, denizlik=False)
        govde(cek, kat=6, kat_h=KH, zemin_h=ZH, duvar="Lacivert", cephe=koyu, zemin=cephe("camkapi", ara=3, en=2.6, boy=3, den=.1, bos=.1), kenar={0: None, 2: None, 4: None}, parapet=.3); kutle(cokgen(-.5, -2.5, 4.4, 4, 45), 1, 4, taban=H, cephe=None, parapet=.3, esya=False)
        a, b, c, d, t, _h = D; W = math.dist(b, c)  # doğu kanadın ucu: dikey ALFAM VISTA yazısı
        for i, h in enumerate("ALFAM VISTA"):
            if h != " ": yazi(h, *ara_nokta(*t, 4.6), 19.6 - i * 1.32, 1.2 if h != "M" else 1.4, "Beyaz" if h == "M" else "Kirmizi", yon=dik_yon(b, c), kalin=.12)
        yazi("Dormitories", *ara_nokta(*t, 5.6), 4.6, .8, "Beyaz", yon=dik_yon(b, c), kalin=.08); [K._cubuk(K._g(ara_nokta(*otele(*t, .06), 4.6)), K._g(ara_nokta(*otele(*t, .06), 4.6 + dx)), K._z(20.3), .06, "Beyaz", K._z(20.3 + dz)) for dx, dz in ((-1, .5), (-.6, 1), (.05, 1.2), (.6, 1), (1, .5))]
        p, q = G[2], G[3]; L = math.dist(p, q)  # güney avlu, spor salonu
        serit(p, q, 2.9, 3.5, "Siyah", .12); o = otele(p, q, .13)
        for i, m in enumerate(("AEROBICS", "INSANITY", "SPINNING", "BODY", "TRX", "PILATES")): yazi(m, *ara_nokta(*o, L * (i + .5) / 6), 3.2, .4, "Sari", yon=dik_yon(p, q), kalin=.02)
        for (p, q), ad in (((N[0], N[1]), ("COPY CENTER", "MARKET", "KIRTASİYE", "ECZANE", "CAFE", "BERBER")), ((D[2], D[3]), ("KAHVE", "CAFE", "BURGER", "FAST FOOD", "TELEFON", "KUAFÖR"))):
            L = math.dist(p, q)
            for i, m in enumerate(ad): tabela(p, q, L * (i + .5) / 6, 3.15, L / 6 - 1, .6, ("Beyaz", "Kirmizi", "Turuncu", "Siyah", "Mavi", "Mor")[(i + len(ad[0])) % 6], m, "Siyah" if (i + len(ad[0])) % 6 == 0 else "Beyaz", .32)
        m0, m1 = N[3], G[0]
        # doğu kanadın kuzeyindeki kahve bahçesi
        p, q = D[2], D[3]; o = otele(p, q, 2.6); u0, u1 = ara_nokta(*o, .5), ara_nokta(*o, 15); v0, v1 = (ara_nokta(*otele(p, q, 9), .5), ara_nokta(*otele(p, q, 9), 15)); plaka([u0, v0, v1, u1], 3.0, 3.35, "Yesil"); kolonlar([v0, v1, ara_nokta(v0, v1, 5), ara_nokta(v0, v1, 10), u0, u1], 0, 3, .3, "KahveKoyu"); camcephe([v0, v1], 0, 2.7, "vitrin", 2.6, 3); camcephe([u0, v0], 0, 2.7, "vitrin", 2.6, 3); camcephe([v1, u1], 0, 2.7, "vitrin", 2.6, 3); yazi("YEMEN KAHVESİ", *ara_nokta(*otele(v0, v1, .05), 7), 3.8, .8, "Yesil", yon=dik_yon(v0, v1), kalin=.05)


@yurt("SIMITSARAYI")
def _():  # Alfam ofisi / Ekor Vista: gri gövde, kırmızı çerçeve, geri çekilmiş çatı katı
    with eksen("SIMITSARAYI"):
        P = dik(-.5, -14.6, 23.6, 9.7); z = govde(P, klima=.2, kat=2, kat_h=3.8, duvar="BetonKoyu", cephe=cephe("ikili", ara=4.2, en=2.0, boy=1.5, den=1.1), kenar={3: [cephe("camduvar", ara=4.4, en=4, boy=3.0, den=.15), cephe("dortlu", ara=4.4, en=2.6, boy=1.7, den=1)], 0: [cephe("camduvar", ara=4.4, en=3.8, boy=3.0, den=.15), cephe("dortlu", ara=4.4, en=2.6, boy=1.7, den=1)]}, parapet=1.0, esya=False)
        kutle(dik(3.5, -11, 20, 4.5), 1, 2.7, taban=z, duvar="Bej", cephe=cephe("dar", ara=2.6, en=1.6, boy=1.2, den=.7), cati=None, parapet=0); besik(dik(3.5, -11, 20, 4.5), z + 2.7, 1.7, "Pembe", .7)
        for p, q in (((-.5, 9.7), (-.5, -14.6)), ((-.5, -14.6), (23.6, -14.6))): serit(p, q, z + .1, z + 1.2, "Kirmizi", .7)
        serit((-.5, 9.7), (-.5, 8.6), 0, z + 1.2, "Kirmizi", .7); serit((22.4, -14.6), (23.6, -14.6), 0, z + 1.2, "Kirmizi", .7); kutu((-.85, -14.95, z / 2 + .05), (.7, .7, z + .1), "Kirmizi")
        tabela((-.5, 9.7), (-.5, -14.6), 12, 3.75, 9, .8, "Kirmizi", "ALFAM MAIN OFFICE", "Beyaz", .45, .3); tabela((23.6, 9.7), (-.5, 9.7), 18, 6.6, 5, 1.1, "Kirmizi", "ALFAM", "Beyaz", .7, .15)
        plaka([(-14.5, 3.3), (-13.9, -14.6), (-.5, -14.6), (-.5, 3.3)], 0, .5, "Kahve", ust="Ahsap", kati=True); korkuluk([(-.6, 3.2), (-14.3, 3.2), (-13.8, -14.5), (-.6, -14.5)], .5, .95, "KahveKoyu", 2, 3); merdiven(-14.3, -4, 3, 3, 180)
        kutu((-8, -9, 1.7), (3.4, 2.4, 2.4), "Ahsap", kati=True); sacak(dik(-10.2, -10.6, -5.8, -7.4), 2.9, .12, "KahveKoyu");
        with yerel(0, 0, 0):  # kuzeybatıdaki beyaz dış merdiven
            for i in range(20): kutu((3 + i * .5, 11.2, .1 + i * .19), (.5, 1.3, .16), "Beyaz", uzak=i % 3 == 0)
            plaka(dik(12.9, 9.7, 17.5, 11.9), 3.65, 3.85, "Beyaz"); korkuluk([(2.8, 11.85), (12.9, 11.85)], 2.2, 1, "Beyaz", 2.5, 2); rampa(2.8, 11.2, 12.9, 11.2, 1.2, 0, 3.7, "Beyaz")
        sacak(dik(6, 13.5, 19, 17.5), 2.6, .2, "Kirmizi"); kolonlar([(6.3, 13.8), (12.5, 13.8), (18.7, 13.8), (6.3, 17.2), (12.5, 17.2), (18.7, 17.2)], 0, 2.6, .16, "GriKoyu"); kutu((14, 2, z + 3.4), (.8, .8, 3), "BeyazKirli"); kutu((9, -9, z + 3), (.6, .6, 3), "Metal")


@yurt("ALFAMSTUDIOS")
def _():  # tek kat, beyaz, kiremit çatı
    with eksen("ALFAMSTUDIOS"):
        P = dik(-8.7, -19.6, 8.7, 16.05); govde(P, kat=1, kat_h=3.3, duvar="Beyaz", cephe=cephe("ikili", ara=4.3, en=1.5, boy=1.2, den=1.1), parapet=0, cati=None); kirma(P, 3.3, 2.6, "Kiremit_Cati", .7)
        for y in (-10.4, 6.8): pencere(8.7, y, .1, 1.1, 2.2, "kapi", 0); pencere(-8.7, y, .1, 1.1, 2.2, "kapi", 180); klima(8.7, y + 3.9, 2.4, 0); klima(-8.7, y + 3.9, 2.4, 180)
        plaka(dik(8.7, -6, 11, 2), 0, .2, "Beton"); sacak(dik(8.7, -5, 11, 1), 2.6, .15, "BeyazKirli"); kolonlar([(10.8, -4.8), (10.8, .8)], 0, 2.6, .2); pencere(8.7, -1.78, .2, 1.9, 2.2, "camkapi", 0)


# ================================================================ Longson
def longson(P, catilar, kenar=None):
    """Alt iki kat turuncu, üst kat beyaz kaplama, geniş saçaklı koyu kırma çatı, pencere altında panjur."""
    c = cephe("ikili", ara=3.35, en=1.3, boy=1.45, den=.95, denizlik=False); e = dict(cephe=c, kenar=kenar or {}, parapet=0, cati=None, kat_h=3.0, panjur=(.42, "Beyaz"))
    govde(P, kat=2, duvar="Turuncu", **e); govde(P, kat=1, taban=6, duvar="Beyaz", **e); kusak(P, 5.96, 6.1, "BeyazKirli", .06); kusak(P, 0, .25, "GriKoyu", .04)
    for i, q in enumerate(catilar): kirma(q, 9.0 + (.35 if i == 0 else 0), 2.4, "KoyuKiremit_Cati", .9)
    for i, q in enumerate(catilar): x, y = np.mean(q, 0); kutu((x + 2.5, y + 1, 11.1), (1.1, 1.1, 1), "GriKoyu", uzak=False)


def cadir(x0, y0, x1, y1, ad=None):
    """Kafe önündeki camlı, beyaz örtülü teras."""
    plaka(dik(x0, y0, x1, y1), 2.7, 2.95, "Beyaz"); kirma(dik(x0 + .4, y0 + .4, x1 - .4, y1 - .4), 3.06, 1.0, "Beyaz", .3); camcephe(dik(x0, y0, x1, y1), 0, 2.7, "camduvar", 2.4, 3, acik=False)
    if ad: tabela((x0, y1), (x0, y0), (y1 - y0) / 2, 3.2, 5, .9, "Bordo", ad, "Beyaz", .5, .25)


@yurt("LONGSONDORM1")
def _():
    with eksen("LONGSONDORM", 0):
        P = [(2.6, -32.8), (20.3, -32.9), (20.3, 33.4), (-24.2, 33.5), (-24.2, 15.8), (2.6, 15.8)]; longson(P, [dik(2.6, 15.8, 20.3, 33.4), dik(2.6, -32.8, 20.3, 15.6), dik(-24.2, 15.8, 2.4, 33.4)], {3: cephe("ikili", ara=5, en=1.3, boy=1.45, den=.95, say=2)})
        pencere(-8, 15.8, .1, 2, 2.3, "camkapi", 270); sacak(dik(-10, 13.4, -6, 15.8), 2.7, .2, "Beyaz"); pencere(2.6, -10, .1, 2, 2.3, "camkapi", 180); sacak(dik(.2, -12, 2.6, -8), 2.7, .2, "Beyaz"); cadir(-35.5, 14, -24.9, 33, "HUNTERS")


@yurt("LONGSONDORM3")
def _():
    with eksen("LONGSONDORM", 2):
        P = [(-26.2, -26.1), (17.3, -26.2), (17.3, 45.4), (.2, 45.5), (.2, -6.3), (-26.2, -6.2)]; longson(P, [dik(.2, -26.2, 17.3, -6.3), dik(.2, -6.1, 17.3, 45.4), dik(-26.2, -26.1, 0, -6.2)], {5: cephe("ikili", ara=5, en=1.3, boy=1.45, den=.95, say=2)})
        pencere(-8, -6.2, .1, 2, 2.3, "camkapi", 90); sacak(dik(-10, -6.2, -6, -3.8), 2.7, .2, "Beyaz"); pencere(.2, 20, .1, 2, 2.3, "camkapi", 180); sacak(dik(-2.2, 18, .2, 22), 2.7, .2, "Beyaz"); cadir(-35, -24, -26.9, -9)


@yurt("LONGSONDORM2")
def _():  # orta bina: kolonlu giriş saçağı
    with eksen("LONGSONDORM", 1):
        P = dik(-7.1, -9.2, 31.4, 7.2); c = cephe("ikili", ara=4.2, en=1.3, boy=1.5, den=1, denizlik=False); govde(P, kat=1, kat_h=5.8, duvar="Turuncu", cephe=c, kenar={3: None}, parapet=0, cati=None, panjur=(.42, "Beyaz")); kutle(P, 1, 2.6, taban=5.8, duvar="Beyaz", cephe=cephe("kucuk", ara=4.2, en=1.1, boy=1.0, den=.8, denizlik=False), kenar={3: None}, parapet=0, cati=None)
        kusak(P, 5.72, 5.9, "BeyazKirli", .06); kirma(P, 8.4, 2.4, "KoyuKiremit_Cati", 1.0)
        plaka(dik(-14.6, -6.6, -7.1, 5), 0, .48, "BejTas", kati=True); merdiven(-14.6, -.8, 9, 3, 180, renk="BejTas"); kutle(dik(-9.6, -5, -7, 3.4), 1, 7.4, duvar="Turuncu", cephe=None, parapet=0, cati=None)
        k = [(-13.2, -5.2), (-13.2, 3.6)]; kolonlar(k, .48, 4.6, 1.15, "Turuncu"); kolonlar([(-10.2, -5.4), (-10.2, 3.8)], .48, 4.6, .9, "Turuncu"); kolonlar(k, 4.6, 7.4, .8, "Beyaz"); kolonlar(k, 4.55, 4.75, 1.3, "Beyaz")
        with yerel(-13.2, 0, 0):  # kemerli alın
            for i in range(8): t = math.pi * (i + .5) / 8; kutu((0, -.8 + 3.9 * math.cos(t), 6.6 - .6 * (1 - math.sin(t))), (.5, 1.62, 1.7 + 1.2 * (1 - math.sin(t))), "Beyaz")
        for y, s in ((-5.2, -1), (3.6, 1)): K._cubuk(K._g((-13.2, y)), K._g((-13.2, y + s * 1.5)), 5.6, .14, "Beyaz", 7.2); K._cubuk(K._g((-13.2, y)), K._g((-14.7, y)), 5.6, .14, "Beyaz", 7.2)
        kirma(dik(-14.2, -6.8, -6, 5.2), 7.6, 1.3, "KoyuKiremit_Cati", 1.1); tabela((-13.46, 3), (-13.46, -4.6), 3.8, 6.45, 3.6, 1.3, "BeyazKirli", None); yazi("LONGSON", -13.68, -.8, 6.65, .6, "Yesil", 180); yazi("ENTERPRISES LTD", -13.68, -.8, 6.05, .24, "Gri", 180)
        pencere(-9.6, -.8, .48, 2.2, 2.7, "camkapi", 180, "Beyaz", .15); yuvarlak((-13.78, 4.2), (-13.78, 3), .6, 3, .28, "MaviAcik", .02)


@yurt("DORMSHOPS")
def _():  # Longson'un güney ucundaki tek katlı dükkan sırası
    with eksen("w977424041"):
        P = osm("w977424041")
        with yerel(*np.mean(P, 0)): dukkan_sirasi()


def dukkan_sirasi():
        govde(dik(-21.1, -4.88, 8, 4.88), klima=.3, kat=1, kat_h=3.3, duvar="Turuncu", cephe=cephe("vitrin", ara=3.6, en=3.0, boy=2.3, den=.25), kenar={2: None}, parapet=0, cati=None); govde(dik(8, -4.88, 21.1, 4.88), kat=1, kat_h=3.1, duvar="Beyaz", cephe=cephe("ikili", ara=3.2, en=1.6, boy=1.4, den=.9), parapet=0, cati=None)
        kirma(dik(-21.1, -4.88, 8, 4.88), 3.3, 1.5, "KoyuKiremit_Cati", .8); besik(dik(8.1, -4.88, 21.1, 4.88), 3.1, 1.3, "Kiremit_Cati", .5); [tabela((-21.1, -5.7), (8, -5.7), s, 3.2, 4.6, .7, r, m) for s, r, m in ((5.2, "Kirmizi", "MARKET"), (14.5, "Mavi", "KUAFÖR"), (23.8, "Siyah", "CAFE"))]


@yurt("FANATIC")
def _():  # tek katlı kafe, batısında ahşap tabelalı teras
    with eksen("FANATIC"):
        govde(dik(-2, -6.2, 19.2, 4.1), klima=.3, kat=1, kat_h=3.1, duvar="Beyaz", cephe=cephe("dar", ara=4.2, en=2.2, boy=1.1, den=1.2), parapet=0, cati=None); kutle(dik(-12.8, -2.2, -2, 4.1), 1, 3.1, duvar="KahveKoyu", cephe=cephe("vitrin", ara=2.6, en=2.3, boy=2.3, den=.2), parapet=0, cati=None)
        besik(dik(-2, -6.2, 19.2, 4.1), 3.1, 1.2, "Antrasit", .6, kenar_renk="Bordo", kal=.35); plaka(dik(-13, -6.4, -2, 4.3), 3.1, 3.35, "GriKoyu", ust="GriAcik"); plaka(dik(-12.8, -7.6, -2, -2.2), 0, .35, "Turuncu", ust="Ahsap", kati=True); kolonlar([(x, -7.3) for x in (-12.5, -9, -5.6, -2.3)], .35, 3, .22, "Ahsap")
        sacak(dik(-13, -7.8, -1.6, -6.2), 3.0, .15, "Bordo"); tabela((-13, -7.8), (-1.6, -7.8), 5.7, 3.5, 11, .9, "Turuncu", "FANATIC GLOBAL", "Beyaz", .52, .12); korkuluk([(-12.6, -7.5), (-8.6, -7.5)], .35, .8, "Ahsap", 1.5, 3); korkuluk([(-6, -7.5), (-2.2, -7.5)], .35, .8, "Ahsap", 1.5, 3); merdiven(-7.3, -7.6, 2.4, 2, 270); pencere(6, -6.2, .1, 1.1, 2.1, "kapi", 270); sacak(dik(-14.5, 0, -12.8, 4.1), 2.9, .15, "Beyaz")


# ================================================================ DAÜ 2
def testere(a, b, n, der):
    """a'dan b'ye testere dişi hat (dışı sağda): eğik pencereli yüz + kısa dönüş."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / n; u = d / np.linalg.norm(d); m = np.array([-u[1], u[0]]) * der; r = []
    for i in range(n): r += [tuple(a + d * i), tuple(a + d * (i + 1) + m)]
    return r + [tuple(b)]


@yurt("DAU2")
def _():
    with eksen("DAU2"):
        KH = 3.25; D = testere((15.9, -35.5), (49, 21.7), 14, 1.9); U = testere((45.8, 27.2), (-35.9, 27.2), 17, 1.9); bati = [(-47.7, 15.5), (-12.9, 15.5), (-7.6, 6.2), (-7.7, -1.2), (-3.9, -7.8), (2.5, -11.5), (9.6, -23.9), (.5, -39.6)]; P = D + U + bati; n0 = len(D) + len(U); avlu = [(-4, 17.5), (36, 17.5), (15, -18.5)]
        c = cephe("ikili", ara=2.7, en=1.35, boy=1.3, den=1.0, denizlik=False); bos = {n0 + 3: None, len(D) - 1: None, n0 - 1: cephe("ikili", ara=4, en=1.35, boy=1.3, den=1)}
        z = govde(P, klima=.18, kat=4, kat_h=KH, cephe=c, ic=[avlu], kenar=bos, silme=("BeyazKirli", .22, .08), parapet=.8)
        # giriş: girinti, bantlı camlar, yeşil üst, kavisli saçak
        p, q = bati[3], bati[4]; L = math.dist(p, q); yn = dik_yon(p, q)
        for kt in (1, 2, 3): serit(ara_nokta(p, q, .7), ara_nokta(p, q, L - .7), kt * KH + .55, kt * KH + 2.5, "GriKoyu", .06); camcephe([ara_nokta(*otele(p, q, .09), .8), ara_nokta(*otele(p, q, .09), L - .8)], kt * KH + .65, kt * KH + 2.4, "serit", 2, 3)
        serit(p, q, z - .1, z + 1.6, "Yesil", .25); serit(p, q, z - .2, z - .02, "Kiremit", .35)
        with yerel(*ara_nokta(p, q, L / 2), yn):
            pl = [(0, -7.2), (3.2, -6.4), (5.2, -3.6), (5.9, 0), (5.2, 3.6), (3.2, 6.4), (0, 7.2)]; plaka(pl, 3.2, 4.3, "Krem", ust="BeyazKirli"); plaka([(0, -11), (5, -10), (8.5, -6), (9.8, 0), (8.5, 6), (5, 10), (0, 11)], 0, .16, "Beton", ust="BejTas", kati=True); plaka([(0, -10), (4.6, -9.2), (7.9, -5.5), (9.1, 0), (7.9, 5.5), (4.6, 9.2), (0, 10)], .16, .32, "Beton", ust="BejTas", kati=True)
            kolonlar([(4.5, -3.6), (5.1, 0 - 1.6), (5.1, 1.6), (4.5, 3.6), (2.4, -6), (2.4, 6)], .32, 3.2, .55, "Bej", yuvarlak=True)
            for y in (-3.1, 3.1): pencere(.02, y, .35, 2.2, 2.4, "dortlu", 0)
            pencere(.02, 0, .32, 2.4, 2.6, "camkapi", 0)
            for i, h in enumerate("DAÜ ÖĞRENCİ YURDU 2"):  # harfler saçağın kavisini izler
                if h == " ": continue
                a = -4.7 + i * .52; j = next(k for k in range(len(pl) - 1) if pl[k][1] <= a <= pl[k + 1][1]); (x0, y0), (x1, y1) = pl[j], pl[j + 1]; t = (a - y0) / (y1 - y0); yazi(h, x0 + (x1 - x0) * t, a, 3.75, .5, "Mavi", yon=dik_yon((x0, y0), (x1, y1)), kalin=.05)
        # yuvarlak kolon sıraları ve üst kirişler
        def sira(p, q, say, dis=1.1, uzat=0):
            L = math.dist(p, q); o = otele(p, q, dis); kolonlar([ara_nokta(*o, L * (i + .5) / say) for i in range(say)], 0, z + .8, .85, "Bej", yuvarlak=True)
            for i in range(say):
                for h in (z + .35, 2 * KH): serit(ara_nokta(p, q, L * (i + .5) / say - .15), ara_nokta(p, q, L * (i + .5) / say + .15), h - .25, h + .25, "Beyaz", dis)
        sira(bati[0], bati[1], 5); sira(bati[6], bati[7], 2); [silindir(*ara_nokta(*otele(a, b, .1), s), 0, z + 1.1, .5, "Bej", n=12, kati=True) for a, b, s in ((p, q, 0), (p, q, L))]
        o = otele(bati[6], bati[7], 1.1); kolonlar([ara_nokta(*o, 23.5)], 0, z + .5, .85, "Bej", yuvarlak=True); serit(ara_nokta(*o, 17), ara_nokta(*o, 23.6), z - .1, z + .5, "Beyaz", .35); serit(ara_nokta(*o, 17), ara_nokta(*o, 23.6), KH * 2 - .3, KH * 2 + .3, "Beyaz", .35)
        plaka(avlu, 0, .06, "YesilAcik")


# ================================================================ Uğursal (Sanel), Marmara, Kamacıoğlu
@yurt("SANELDORM")
def _():
    with eksen("SANELDORM"):
        P = [(10.5, -37.1), (12.4, -37.1), (12.4, -40), (27, -40), (27, 24), (10.3, 24), (10.3, 14.3), (-25.1, 14.4), (-25.1, -1.7), (10.5, -1.8)]; KH = 3.1; c = cephe("ikili", ara=4.55, en=1.8, boy=1.25, den=1.0, nervur=(.38, .28, "BetonKoyu")); uc = cephe("ikili", ara=5, en=1.8, boy=1.25, den=1.0)
        z = govde(P, klima=.4, kat=3, kat_h=KH, duvar="BeyazKirli", cephe=c, kenar={2: uc, 7: None}, bant=("BetonKoyu", .75, .32)); govde(dik(10.3, 24, 27, 33.8), kat=4, kat_h=KH, duvar="BeyazKirli", cephe=uc, kenar={1: cephe("ikili", ara=4.4, en=1.9, boy=1.3, den=1, say=2)}, bant=("BetonKoyu", .3, .1)); kutle(dik(-28.7, 1.3, -24.9, 7.5), 3, KH, duvar="BeyazKirli", cephe=None, kenar={3: cephe("dar", ara=3, en=1.2, boy=1.2)}, esya=False)
        gunesler(12, 25, 10, 6, z); gunesler(12, 25, 13.5, 6, z); gunesler(12, 25, 17, 6, z)
        # ön cephe (doğu) dükkanları ve giriş
        kutle(dik(26.9, 3, 30.6, 23.6), 1, 2.9, duvar="KahveKoyu", cephe=cephe("vitrin", ara=2.8, en=2.6, boy=2.4, den=.15, bos=.1), parapet=.1, esya=False); sacak(dik(27, 2.6, 32.6, 24), 2.95, .18, "BeyazKirli"); kolonlar([(32.3, y) for y in (3, 8, 13, 18, 23.6)], 0, 2.95, .18, "KahveKoyu")
        for s, e, r, m, y in ((3, 5, "BeyazKirli", "Market", "Kirmizi"), (9, 5.4, "Mavi", "EXPRESS", "Beyaz"), (15.5, 5, "BeyazKirli", "Cafe", "Kirmizi")): tabela((32.6, 2.6), (32.6, 24), s + 1.5, 3.7, e, 1.0, r, m, y, .6, .12)
        serit((27, 24.8), (27, 33.2), .1, 2.7, "Krem", .06); camcephe([(27.12, 25), (27.12, 33)], .15, 2.6, "vitrin", 2, 3); sacak(dik(27, 24.2, 28.6, 33.8), 2.9, .3, "BetonKoyu")
        y0 = -5.2; pencere(27.02, y0, .12, 2.6, 2.4, "camkapi", 0); sacak(dik(27, y0 - 3, 29.4, y0 + 3), 2.75, .3, "BetonKoyu"); yazi("UĞURSAL", 27.36, y0 - 2.3, 6.35, .5, "GriKoyu", 0, .1); yazi("DORMITORY", 27.36, y0 - 2.3, 5.7, .5, "GriKoyu", 0, .1)
        for s, m in ((-36.5, "KUAFÖR"), (-12, "KURU TEMİZLEME")): serit((27, s - 2.4), (27, s + 2.4), .1, 2.5, "Siyah", .3); camcephe([(27.34, s - 2.3), (27.34, s + 2.3)], .15, 2.4, "vitrin", 2.3, 3); tabela((27, s - 2.6), (27, s + 2.6), 2.6, 2.8, 5.2, .6, "MaviKoyu", m, "Beyaz", .34, .35)
        plaka(dik(27, -40, 30, 34), 0, .1, "BejTas", kati=True)


@yurt("MARMARADORM")
def _():
    with eksen("MARMARADORM"):
        KH = 3.15; c = cephe("ikili", ara=3.7, en=1.75, boy=1.35, den=.95); G = dik(-23.5, -30.2, 23.2, -14.5); N = dik(-23.6, 18.4, 23.1, 34.2); B = [(-4.5, -14.6), (7.6, -14.6), (7.6, 18.5), (-4.5, 18.5), (-4.5, 14.7), (-9.4, 14.7), (-9.4, -11.5), (-4.5, -11.5)]; e = dict(klima=.5, kat=4, kat_h=KH, duvar="Seftali", cephe=c); uc = cephe("ikili", ara=4.6, en=1.75, boy=1.35, den=.95)
        govde(G, kenar={1: None, 3: uc}, **e); z = govde(N, kenar={1: uc, 3: uc}, **e); govde(B, kenar={1: [cephe("camduvar", ara=3.8, en=3.2, boy=2.4, den=.2), c]}, **e)
        for P in (G, N, B): kusak(P, 3 * KH - .12, 3 * KH + .28, "Kiremit", .1); kusak(P, z + .5, z + .75, "Bordo", .06)
        serit((23.2, -30.2), (23.2, -14.5), 0, 3 * KH - .12, "Kiremit", .04); [serit((x, 18.4), (x - .3, 18.4), z - .7, z - .35, "Kiremit", .25, False) for x in range(9, 23, 2)]
        # güney blok ucundaki kafe terası ve avludaki havuz
        plaka(dik(23.3, -31, 31, -13.5), 0, .3, "Kiremit", kati=True); plaka(dik(23.3, -31, 31, -13.5), 2.9, 3.15, "Bordo"); kirma(dik(23.6, -30.6, 30.7, -13.9), 3.16, 1.2, "Bordo", .2); kolonlar([(30.7, y) for y in (-30.7, -26.5, -22.3, -18, -13.8)], .3, 2.9, .25, "KahveKoyu"); plaka(dik(30.6, -30.8, 30.9, -13.7), .3, 1.2, "BeyazKirli", kati=True); tabela((31, -31), (31, -13.5), 11, 3.3, 5, .9, "Siyah", "ASOF", "Altin", .55, .12)
        plaka(dik(14, 5.5, 30, 10.5), 0, .75, "Beyaz", kati=True); plaka(dik(14.5, 6, 29.5, 10), .75, .78, "MaviAcik"); pencere(7.62, 3, .1, 2.6, 2.5, "camkapi", 0); sacak(dik(7.6, .5, 10.4, 5.5), 2.9, .25, "Kiremit"); kolonlar([(10.1, .8), (10.1, 5.2)], 0, 2.9, .3, "Seftali"); [silindir(26 + i * 1.6, 1.5, 0, 8, .05, "Beyaz", n=6) for i in range(3)]


def kamaci(L, W):
    """6 kat, beyaz, her odada küçük balkon; +x ucunda mavi-gri bantlı açık balkonlar ve kiremit renkli iç duvar."""
    KH = 3.05; x0, x1, y0, y1 = -L / 2, L / 2, -W / 2, W / 2; xb = x1 - 2.6; n = 12; ara = (xb - 4 - x0) / n; c = cephe("balkon", ara=ara, en=1.6, boy=2.1, den=.08, say=n, denizlik=False); P = dik(x0, y0, xb - 4, y1)
    z = govde(P, kat=6, kat_h=KH, cephe=c, kenar={3: cephe("ikili", ara=4.5, en=1.4, boy=1.3, den=.95), 1: None}, balkon=dict(kenar={0, 2}, der=1.1, en=2.1, renk="Beyaz", tip="demir", ilk=1), klima=.5, parapet=.9); kutle(dik(xb - 4, y0, xb, y1), 6, KH, cephe=None, kenar={0: cephe("ikili", ara=3, en=1.2, boy=1.2, say=1), 2: cephe("ikili", ara=3, en=1.2, boy=1.2, say=1), 1: cephe("balkon", ara=W / 3, en=2.4, boy=2.2, den=.06, say=3, denizlik=False)}, duvar="Beyaz", parapet=.9, esya=False)
    serit((xb, y0), (xb, y1), 0, z, "Kiremit", .012); kutu(((xb + x1) / 2, 0, z / 2), (x1 - xb - .1, .25, z), "Kiremit"); [kutu(((xb + x1) / 2, s * (W / 2 - .15), z / 2), (x1 - xb, .3, z), "Beyaz", kati=True) for s in (-1, 1)]
    for k in range(7):
        h = k * KH
        if k: plaka(dik(xb, y0 + .3, x1 - .02, -.125), h - .18, h, "BeyazKirli"); plaka(dik(xb, .125, x1 - .02, y1 - .3), h - .18, h, "BeyazKirli")
        serit((x1, y0 - .06), (x1, y1 + .06), max(h - .35, 0) if k else 0, h + (.75 if k else .5), "MaviGri", .1); [serit(p, q, h - .35, h + .75, "MaviGri", .06) for p, q in (((xb - 4, y0), (x1, y0)), ((x1, y1), (xb - 4, y1))) if k]
    kutle(dik(xb - 8, y0 + 5, xb - 2.5, y1 - 2.5), 1, 2.8, taban=z, cephe=None, duvar="GriAcik", parapet=.2, esya=False); gunesler(x0 + 3, xb - 12, 0, 10, z)


@yurt("KAMACIDORM1")
def _():
    with eksen("KAMACIDORM", 0):
        with yerel(1.45, -4.95, 90): kamaci(49.5, 14.7)


@yurt("KAMACIDORM2")
def _():
    with eksen("KAMACIDORM", 1):
        with yerel(-5.5, -1.45): kamaci(55.2, 14.7)
        for x in (15.5, 18.5, 21.5): kutu((x, -12.6, 2.6), (.6, 3.2, 5.4), "Beyaz", egim=0, kati=True); kutu((x, -14.6, 1.6), (.6, 1.6, 3.4), "Beyaz", egim=-20)
        lamel(14, -14.3, 23, -14.3, 3.6, 5.2, 4, .3, "Beyaz"); tabela((15, -14.62), (24, -14.62), 5, 4.4, 6.4, 1.0, "Beyaz", "KAMACIOĞLU", "Mor", .6, .1)


@yurt("BASKETMARKET")
def _():
    with eksen("BASKETMARKET"):
        P = dik(-32.7, -6.3, 21.8, 9.5); govde(P, klima=.2, kat=1, kat_h=5.6, duvar="BeyazKirli", cephe=cephe("dar", ara=5.2, en=2.2, boy=1.1, den=3.4), kenar={1: cephe("camduvar", ara=3.8, en=3.5, boy=3.1, den=.1, say=4)}, parapet=0, cati=None); besik(P, 5.6, 2.8, "Antrasit", .5, alin="Beyaz", kenar_renk="Beyaz")
        for x in (-29, -26): silindir(x, 1.6, 7, 10.5, .28, "Metal", n=10); kutu((x, 1.6, 7.6), (1, 1, 1), "Beyaz")
        plaka(dik(21.8, -7, 29.5, 10), 0, .3, "BejTas", kati=True); plaka(dik(21.7, -7, 29.8, 10), 3.5, 4.5, "Antrasit"); kolonlar([(29.3, y) for y in (-6.5, -2.4, 1.6, 5.6, 9.5)], .3, 3.5, .35, "KahveKoyu"); tabela((29.8, -7), (29.8, 10), 8.5, 4, 7, .8, "Bordo", "basket market", "Beyaz", .5, .1); korkuluk([(29.2, 2), (29.2, 9.5), (22, 9.5)], .3, .9, "KahveKoyu", 2, 3); merdiven(29.5, -4, 5, 2, 0); kutu((29.5, -6.4, 3.4), (.5, .9, 6), "KahveKoyu", kati=True); yazi("basket", 29.8, -6.4, 3.9, .3, "Beyaz", 0)
        kutle(dik(-40, -5, -32.7, 3), 1, 3.2, duvar="BeyazKirli", cephe=None, parapet=.3, esya=False)


# ================================================================ Akdeniz
def akdeniz(i, duvar, sacak_renk, cati, yon, giris_x):
    """3 kat, taraklı uzun plan (doğrudan OSM), beyaz pervazlı pencereler, avluda uzun renkli giriş saçağı. yon: avlunun yönü (+1 kuzey, -1 güney)."""
    with eksen("AKDENIZDORM", i):
        P = osm("AKDENIZDORM", i); KH = 3.2; bati = min(p[0] for p in P); ucta = [k for k, (a, b) in enumerate(zip(P, P[1:] + P[:1])) if abs(a[0] - bati) < 1 and abs(b[0] - bati) < 1]
        z = govde(P, pervaz=(.17, "Beyaz"), kat=3, kat_h=KH, duvar=duvar, cephe=cephe("ikili", ara=3.75, en=1.3, boy=1.35, den=.95, bos=.8, denizlik=False), kenar={k: None for k in ucta}, parapet=.9, cati=cati); kusak(P, z + .86, z + .98, "BeyazKirli", .05)
        a, b = P[ucta[0]], P[(ucta[0] + 1) % len(P)]; L = math.dist(a, b)  # yola bakan uçta dikey merdiven penceresi
        for kt in range(3): pencere(*ara_nokta(a, b, L / 2), kt * KH + .7, .9, 2.2, "dar_uzun", dik_yon(a, b))
        y = 23.9 * yon; o = lambda t: y + yon * t; x0, x1 = giris_x - 14, giris_x + 14; Y = lambda a, b: (min(a, b), max(a, b)); q0, q1 = Y(o(-4.2), o(4)); plaka(dik(x0, Y(o(-.2), o(4))[0], x1, Y(o(-.2), o(4))[1]), 3.0, 4.35, sacak_renk, ust="BeyazKirli"); plaka(dik(giris_x - 3.4, Y(o(-4), o(-.2))[0], giris_x + 3.4, Y(o(-4), o(-.2))[1]), 3.0, 4.0, sacak_renk)
        kolonlar([(x0 + .5 + k * 5.4, o(3.5)) for k in range(6)], .32, 3.0, .5, "BeyazKirli", yuvarlak=True); plaka(dik(x0, Y(o(-.1), o(4))[0], x1, Y(o(-.1), o(4))[1]), 0, .32, "Kiremit", ust="BejTas", kati=True); merdiven(giris_x, o(4), 7, 2, 90 * yon, renk="BejTas")
        serit(*(((giris_x + 3.3, o(-3.98)), (giris_x - 3.3, o(-3.98))) if yon > 0 else ((giris_x - 3.3, o(-3.98)), (giris_x + 3.3, o(-3.98)))), .1, 2.98, sacak_renk, .1); pencere(giris_x, o(-3.88), .15, 4.4, 2.5, "camkapi", 90 * yon)


@yurt("AKDENIZDORM1")
def _(): akdeniz(0, "SariYesil", "ZeytinYesil", "Trapez", 1, -2.2)


@yurt("AKDENIZDORM2")
def _(): akdeniz(1, "Krem", "Kiremit", "DuzCati", -1, 2)


# ================================================================ Misafirhaneler
def misafirhane():
    """Tek kat + çatı katı, krem kaplama, köşe taşları, dik koyu çatı, girişte kolonlu saçak. Giriş -y tarafında, 16 x 16.8 m."""
    x0, x1, y0, y1 = -8, 8, -8.4, 8.4; E = 3.5; T = 6.3; P = dik(x0, y0, x1, y1); govde(P, pervaz=(.14, "Beyaz"), kat=1, kat_h=E, duvar="Krem", cephe=cephe("ikili", ara=11.4, en=1.3, boy=1.5, den=.8, say=2), kenar={0: cephe("parmaklik", ara=3.3, en=1.25, boy=1.5, den=.8, say=5), 2: cephe("ikili", ara=3.3, en=1.25, boy=1.5, den=.8, say=5)}, parapet=0, cati=None)
    besik(P, E, T, "KoyuKiremit_Cati", .7, alin="Krem", mahya=1)
    for s, yn in ((y0 - .02, 270), (y1 + .02, 90)):
        for x in (-3.3, 0, 3.3): pencere(x, s, E + .7, 1.2, 1.35, "ikili", yn, "Beyaz", .08)
        for x in (-1.5, 1.5): pencere(x, s, E + 3.4, 1.0, 1.0, "ikili", yn)
        for x in (-4.9, 4.9): klima(x, s, E + 1.6 if abs(x) < 4 else 1.7, yn)
        [klima(x, s, E + 2.1, yn) for x in (-1.75, 1.75)]
    for sx in (-1, 1):  # yan cephelerde kalkan duvarlı cumba
        with yerel(sx * 8, 0, 0 if sx > 0 else 180): kutle(dik(-3, -2.8, .02, 2.8), 1, E + 2.6, duvar="Krem", cephe=None, parapet=0, cati=None, esya=False); besik(dik(-5.5, -2.8, .02, 2.8), E + 2.6, 2.2, "KoyuKiremit_Cati", .4, alin="Krem", mahya=0); pencere(.04, 0, E + .9, 1.5, 1.3, "ikili", 0); pencere(.04, 0, .9, 1.5, 1.4, "ikili", 0)
    for x in (x0, x1):
        for y in (y0, y1):
            for i in range(7): g = .55 if i % 2 else .38; kutu((x - math.copysign(g / 2 - .05, x), y - math.copysign(g / 2 - .05, y), .24 + i * .49), (g, g, .45), "BejTas", uzak=False)
    plaka(dik(-3, y0 - 3.2, 3, y0), 0, .3, "BejTas", kati=True); merdiven(0, y0 - 3.2, 4, 2, 270, renk="BejTas"); kolonlar([(-2.3, y0 - 2.7), (2.3, y0 - 2.7)], .3, 3.2, .42, "BejTas"); plaka(dik(-2.7, y0 - 3.1, 2.7, y0), 3.2, 4.3, "BejTas"); pencere(0, y0 - .02, .3, 1.7, 2.4, "camkapi", 270, "BejTas", .2); yazi("EMU GUEST HOUSE", 0, y0 - 3.1, 3.98, .34, "Siyah"); yazi("DAÜ MİSAFİRHANESİ", 0, y0 - 3.1, 3.5, .34, "Siyah")


@yurt("GUESTHOUSEHALIDE")
def _():
    with eksen("GUESTHOUSEHALIDE"):
        with yerel(-1.65, -1.6, 90): misafirhane()


@yurt("GUESTHOUSENAMIK")
def _():
    with eksen("GUESTHOUSENAMIK"):
        with yerel(-1.65, -1.6, 270): misafirhane()


# ================================================================ DAÜ 3 (8 blok) ve DAÜ 4
def dau3(L, W, harf, cati):
    """2 katlı prefabrik blok. x uzun kenar (L), giriş -y tarafında: iki kalkan duvar arasında girinti ve küçük çatılı kapı; iki kısa uçta kalkanlı çıkıntı ve klima bacası."""
    KH = 2.8; H = 2 * KH; h, w = L / 2 - .5, W / 2; c = cephe("parmaklik", ara=3.6, en=1.05, boy=1.5, den=.85, denizlik=False); u = cephe("ikili", ara=3.6, en=1.05, boy=1.4, den=.9, denizlik=False); k = 8.4; y0 = -w; P = [(-h, y0), (-h + k, y0), (-h + k, y0 + 2.2), (h - k, y0 + 2.2), (h - k, y0), (h, y0), (h, w), (-h, w)]
    govde(P, pervaz=(.12, "Beyaz"), kat=2, kat_h=KH, duvar="Krem", cephe=u, zemin=c, kenar={1: None, 3: None, 5: None, 7: None, 2: [None, cephe("ikili", ara=2.2, en=1, boy=1.2, den=1, say=3)]}, parapet=0, cati=None)
    besik(dik(-h, y0 + .6, h, w), H, 2.3, cati, .55, alin="Krem", kenar_renk="Beyaz", kal=.25, mahya=0)
    for s in (-1, 1): besik(dik(min(s * (h - k), s * (h - .55)), y0, max(s * (h - k), s * (h - .55)), 0), H, 2.1, cati, .5, alin="Krem", kenar_renk="Beyaz", kal=.25, mahya=1)
    # kapı saçağı
    plaka(dik(-h + k, y0 - 1.4, h - k, y0 + 2.2), 0, .15, "Beton", kati=True); a = h - k; besik(dik(-a + .25, y0 - 1.2, a - .25, y0 + 2.2), 2.75, .95, "Kiremit_Cati" if cati == "Kiremit_Cati" else "Kahve", .25, alin="Bej", kenar_renk="Bej", mahya=1); kolonlar([(-a + .5, y0 - .9), (a - .5, y0 - .9)], .15, 2.75, .4, "Bej"); yazi(harf, 0, y0 - 1.22, 3.05, .35, "Siyah")
    pencere(-a + 1.0, y0 + 2.18, .15, 1.0, 2.1, "kapi", 270, "Beyaz"); pencere(a - 1.0, y0 + 2.18, .15, 1.0, 2.1, "koyu", 270, "Beyaz")
    def cumba(x, y, yn, en, der):  # kalkanlı çıkıntı + ortasında klima bacası
        with yerel(x, y, yn): kutle(dik(-.3, -en / 2, der, en / 2), 2, KH, duvar="Krem", cephe=None, parapet=0, cati=None); besik(dik(-2, -en / 2, der, en / 2), H, 1.35, cati, .4, alin="Krem", kenar_renk="Beyaz", kal=.25, mahya=0); [pencere(der, s * en * .3, z, 1.0, 1.45, t, 0, "Beyaz", .08) for s in (-1, 1) for z, t in ((.85, "parmaklik"), (KH + .9, "ikili"))]; kutu((der + .15, -.42, H / 2), (.3, .06, H), "Beyaz"); kutu((der + .15, .42, H / 2), (.3, .06, H), "Beyaz"); [(kutu((der + .2, 0, .7 + i * .95), (.32, .74, .55), "BeyazKirli", uzak=False), kutu((der + .37, 0, .7 + i * .95), (.02, .42, .42), "Gri", uzak=False)) for i in range(5)]
    for s in (-1, 1): cumba(s * h, 0, 0 if s > 0 else 180, 5.4, .9); [pencere(s * h, q, z, .95, 1.45, t, 0 if s > 0 else 180, "Beyaz", .08) for q in (-3.45, 3.45) for z, t in ((.85, "parmaklik"), (KH + .9, "ikili"))]
    with yerel(5.4, w + .9):  # yangın merdiveni kafesi
        silindir(0, .1, 0, 5.2, .07, "Metal", n=6); [kutu((.5 * math.cos(t * .7), .1 + .5 * math.sin(t * .7), .2 + t * .22), (.8, .28, .04), "Metal", don=math.degrees(t * .7), uzak=False) for t in range(20)]; [silindir(.95 * math.cos(q * 1.047), .1 + .95 * math.sin(q * 1.047), 0, 6, .025, "Metal", n=4, uzak=False) for q in range(6)]


_d3 = [("A", 1, 0), ("B", 1, 1), ("C", 1, 1), ("D", 1, 0), ("E", 0, 0), ("F", 0, 0), ("G", 0, 0), ("H", 0, 0)]  # harf, doğu sırası mı, kırmızı çatı mı


def _dau3_kur(i):
    harf, dogu, kir = _d3[i]
    def f():
        with eksen("DAU3", i):
            P = osm("DAU3", i); xs, ys = [p[0] for p in P], [p[1] for p in P]
            with yerel((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, -90 if dogu else 90): dau3(max(ys) - min(ys), max(xs) - min(xs), harf, "Kiremit_Cati" if kir else "KoyuKiremit_Cati")  # girişler ortadaki yaya yoluna bakar
    yurt(f"DAU3{i + 1}")(f)


for _i in range(8): _dau3_kur(_i)


@yurt("DAU4")
def _():  # pembe, 3 kat, alçak eğimli çatı
    with eksen("DAU4"):
        P = dik(-9, -28.45, 9, 38.55); KH = 2.95; H = 3 * KH; govde(P, kat=3, kat_h=KH, duvar="Pembe", cephe=cephe("ikili", ara=4.2, en=1.7, boy=1.3, den=1.0, denizlik=False), zemin=cephe("parmaklik", ara=4.2, en=1.7, boy=1.3, den=1.0, denizlik=False), kenar={0: cephe("ikili", ara=9, en=1.6, boy=1.2, den=1), 2: cephe("ikili", ara=9, en=1.6, boy=1.2, den=1)}, parapet=0, cati=None); besik(P, H, 2.1, "KoyuKiremit_Cati", .6, alin="Pembe", kenar_renk="Bej", kal=.25)
        for s in (-1, 1):
            for y in (-20, -7.5, 5.05, 17.6, 30.2):  # klima bacaları
                x = s * 9; [kutu((x + s * .16, y + q, H / 2 - .2), (.32, .08, H - .4), "Beyaz") for q in (-.55, .55)]; [kutu((x + s * .22, y, 1.2 + i * 1.4), (.34, .85, .6), "BeyazKirli", uzak=False) for i in range(6)]
        for s in (-1, 1): silindir(s * 6.5, 40.4, 0, H, .07, "Metal", n=6) if s > 0 else None
        [kutu((6.5 + .6 * math.cos(t * .6), 40.4 + .6 * math.sin(t * .6), .2 + t * .2), (.95, .3, .04), "Metal", don=math.degrees(t * .6), uzak=False) for t in range(36)]; [silindir(6.5 + 1.1 * math.cos(q * .785), 40.4 + 1.1 * math.sin(q * .785), 0, H + .8, .03, "Metal", n=4) for q in range(8)]
        pencere(9, 5.05 + 4.2 + 2.1, .1, 2, 2.3, "camkapi", 0); besik(dik(9, 9, 11.6, 13.7), 2.8, .9, "Kiremit_Cati", .3, alin="Pembe", mahya=0); kolonlar([(11.3, 9.3), (11.3, 13.4)], 0, 2.8, .3, "Bej")


# ================================================================ KYK (DAÜ 5 ve DAÜ 6)
def kyk_blok(L, W, kule):
    """8 kat. -x ucu bantlı sağır duvar, iki uzun cephede ayaklar arası delikli balkonlar. kule: çatıda yükselen köşenin y yönü."""
    KH, kt = 3.1, 8; H = kt * KH; h, w = L / 2, W / 2; u = 4.4; g = .95; fr = cephe("ikili", ara=3, en=1.75, boy=2.0, den=.35, say=1, denizlik=False)
    kutle(dik(-h, -w, -h + u, w), kt, KH, cephe=fr, kenar={1: None, 3: None}, parapet=.8, esya=False); kutle(dik(h - u, -w, h, w), kt, KH, cephe=fr, kenar={3: None, 1: None}, parapet=.8, esya=False); a = -h + u; b = h - u; n = 4; ar = (b - a) / n; c = cephe("ikili", ara=ar, en=1.8, boy=1.95, den=.4, say=n, bos=.1, denizlik=False)
    kutle(dik(a, -w + g, b, w - g), kt, KH, cephe=c, kenar={1: None, 3: None}, parapet=.8)
    for s in (-1, 1):
        for i in range(n + 1): kutu((a + ar * i + (.25 if i == 0 else -.25 if i == n else 0), s * (w - g / 2 + .06), H / 2), (.55, g + .16, H), "Beyaz")
        for k in range(kt):
            for i in range(n):
                p, q = ((a + ar * i + .27, -w + g), (a + ar * (i + 1) - .27, -w + g)) if s < 0 else ((a + ar * (i + 1) - .27, w - g), (a + ar * i + .27, w - g)); A, B = np.array(K._g(p)), np.array(K._g(q)); d = (B - A) / np.linalg.norm(B - A); _balkon(A, B, K._z(k * KH + .02 * (k == 0) + .12 * (k == 0)), g - .08, "Beyaz", "delik", np.array([d[1], -d[0]]), .8)
        for x in (-h + u / 2, h - u / 2):  # fransız balkon korkulukları
            for k in range(kt):
                for y in (.45, .75, 1.05): p, q = (x - .95, s * (w + .1)), (x + .95, s * (w + .1)); _levha(K._S["L0"], K._g(p), K._g(q), K._z(k * KH + y), K._z(k * KH + y + .05), "Gri")
    for k in range(1, kt + 1): serit((-h, w), (-h, -w), k * KH - .5, k * KH - .15, "BetonKoyu", .04)
    for k in range(1, kt): yuvarlak((-h, w), (-h, -w), W * .5, k * KH + 1.6, .32)
    y0, y1 = (w - 5, w + .03) if kule > 0 else (-w - .03, -w + 5); kutu((-h + 2.2, (y0 + y1) / 2, H + 1.75), (4.46, y1 - y0, 3.5), "Beyaz"); kutu((h - 2.2, -(y0 + y1) / 2 * .4, H + 1.3), (4.2, 5, 2.6), "BeyazKirli"); pencere(-h - .02, -kule * (w - 2), .05, 1.1, 2.1, "kapi", 180)
    return H


@yurt("KYKDORM")
def _():
    kose = [(-358.7, 563.0), (-357.7, 534.8), (-373.7, 534.2), (-374.8, 562.4)], [(-372.1, 504.1), (-373.4, 532.4), (-357.4, 533.1), (-356.1, 504.9)]; t = 1.5
    for i, Q in enumerate(kose):
        x, y = np.mean(Q, 0); don = (-88 if i == 0 else 92.6)
        with yerel(x, y, don):
            with yerel(-t / 2, 0): H = kyk_blok(28.25 - t, 16, -1 if i == 0 else 1)
            if i == 0: o = 8.06; [plaka(dik(-4.4, o - .16, 9.8, o - .04), H + zz - .05, H + zz + .05, "GriAcik") for zz in (1.8, 3.0, 4.3)]; [kutu((xx, o - .22, H + 2.7), (.12, .12, 4.6), "GriAcik") for xx in (-4, -.6, 2.7, 6, 9.4)]; [yazi(m, 2.7, o, H + zz, .85 if j else 1.0, "Kirmizi", 90) for j, (m, zz) in enumerate((("YÜKSEK ÖĞRENİM", 4.3), ("KREDİ VE YURTLAR KURUMU", 3.0), ("NECMETTİN ERBAKAN YURDU", 1.8)))]
    with yerel(-365.6, 533.75, 92):  # iki blok arasındaki giriş (doğuda)
        kutle(dik(-2.2, -7.5, 2.2, 6.6), 1, 3.6, duvar="Beyaz", cephe=None, kenar={0: cephe("camkapi", ara=2, en=3.4, boy=2.9, den=.1, say=1)}, parapet=.4, esya=False); plaka(dik(-2.9, -10.4, 2.9, -7.4), 3.3, 3.55, "Beyaz"); kolonlar([(-2.5, -10), (2.5, -10)], 0, 3.3, .42, yuvarlak=True); tabela((-3, -10.4), (3, -10.4), 3, 4.15, 6, 1.3, "Bordo", None); yazi("YÜKSEK ÖĞRENİM KREDİ VE", 0, -10.58, 4.4, .3, "Beyaz", 270); yazi("YURTLAR KURUMU", 0, -10.58, 3.95, .3, "Beyaz", 270)


@yurt("DAU6")
def _():
    for x, y, don, kule in ((-405.65, 593.2, .8, 1), (-371.75, 594.65, 181.3, -1)):
        with yerel(x, y, don): kyk_blok(28.3, 16, kule)
    with yerel(-388.85, 593.9, 1):  # giriş kuzeyde
        kutle(dik(-2.9, -7, 2.9, 6.2), 1, 3.6, duvar="Beyaz", cephe=None, kenar={2: cephe("camkapi", ara=2, en=3.6, boy=2.9, den=.1, say=1), 0: cephe("camduvar", ara=2, en=3.6, boy=2.9, den=.1, say=1)}, parapet=.4, esya=False); plaka(dik(-3.6, 6.1, 3.6, 9.6), 3.3, 4.5, "Kahve"); kolonlar([(-3.1, 9.2), (3.1, 9.2)], 0, 3.3, .42, yuvarlak=True); yazi("DAÜ 6 KYK YURDU", 0, 9.6, 3.9, .42, "Beyaz", 90)


# ================================================================ Prime Living, Ramen, Gold Home
@yurt("PRIMELIVINGDORM")
def _():
    with eksen("PRIMELIVINGDORM"):
        KH, kt = 3.05, 9; H = kt * KH; P = [(-58.4, .3), (-15.7, .3), (-15.7, -17.9), (1.6, -17.9), (1.6, 6.8), (8.1, 6.8), (8.1, -17.6), (24, -17.6), (24, .3), (69.6, .3), (69.6, 18.7), (-58.4, 18.7)]; c = cephe("ikili", ara=3.75, en=1.55, boy=1.55, den=.9, bos=1.0, denizlik=False)
        govde(P, kat=kt, kat_h=KH, cephe=c, kenar={2: cephe("ikili", ara=3.4, en=1.55, boy=1.55, den=.9, say=2), 6: cephe("ikili", ara=3.4, en=1.55, boy=1.55, den=.9, say=2), 9: None, 11: None}, parapet=1.0)
        for p, q, ss in (((-58.4, 18.7), (-58.4, .3), ((3.4, 5.4), (9.6, 4.2), (14.6, 3.4))), ((69.6, .3), (69.6, 18.7), ((3.4, 5.4), (9.6, 4.2), (14.6, 3.4))), ((-15.7, -17.9), (1.6, -17.9), ((3.1, 4.6),)), ((8.1, -17.6), (24, -17.6), ((13.2, 4),))):  # panjurlu uç balkonları
            for k in range(kt):
                for s, e in ss: panjurlu(ara_nokta(p, q, s - e / 2), ara_nokta(p, q, s + e / 2), k * KH + .35, k * KH + 2.75, 5)
        for x in (-8, 26.5): kutle(dik(x - 3, 18.6, x + 3, 20.3), kt, KH, duvar="Lacivert", cephe=cephe("koyu", ara=1.95, en=1.9, boy=2.95, den=.04, bos=.02, gir=.03, denizlik=False), parapet=2.4, esya=False)  # koyu mavi cam kuleler
        for q in (dik(-30, 9, -24, 15), dik(12, 4, 20, 12), dik(-12, -4, -4, 6), dik(38, 10, 46, 17)): kutle(q, 1, 2.9, taban=H, cephe=None, parapet=.3, esya=False)
        gunesler(-56, -34, 12, 9, H); gunesler(-56, -34, 7, 9, H); gunesler(50, 66, 10, 7, H); gunesler(9.5, 22.5, -8, 5, H); gunesler(-14, 0, -11, 5, H)
        # batıda çıplak betonarme iki katlı blok
        x0, y0, x1, y1 = -54, -33, -20, -2.2; ks = [(x0 + .4 + i * (x1 - x0 - .8) / 4, y0 + .4 + j * (y1 - y0 - .8) / 3) for i in range(5) for j in range(4) if i in (0, 4) or j in (0, 3)]; kolonlar(ks, 0, 7.6, .7); plaka(dik(x0, y0, x1, y1), 3.7, 4.6, "Beyaz", ust="Beton", kati=True); plaka(dik(x0, y0, x1, y1), 7.6, 9, "Beyaz", ust="Beton", kati=True); kutle(dik(x0 + 9, y0 + 8, x1 - 5, y1 - 4), 1, 3.7, duvar="BeyazKirli", cephe=cephe("vitrin", ara=4, en=3.4, boy=2.6, den=.2), cati=None, parapet=0)
        # doğuda market: iki kat, camlı, kahverengi saçak bandı
        M = dik(29, -23.5, 57, -.5); kutle(M, 2, 3.9, cephe=cephe("koyu", ara=5.4, en=4.4, boy=2.6, den=.6), zemin=cephe("vitrin", ara=5.4, en=4.8, boy=3.0, den=.15), kenar={2: None}, parapet=.6, bant=("Kahve", .9, .12)); tabela((57, -23.5), (57, -.5), 12, 4, 6, .9, "Kirmizi", "MARKET", "Beyaz", .55); tabela((29, -23.5), (57, -23.5), 14, 4, 8, .9, "Kirmizi", "MARKET", "Beyaz", .55)
        sacak(dik(1.6, -20, 8.1, -14), 3.4, .3, "Beyaz"); pencere(4.85, 6.78, .1, 4, 2.7, "camkapi", 270); tabela((1.7, -20), (8, -20), 3.15, 4, 6.2, .8, "Lacivert", "PRIME LIVING", "Beyaz", .5, .1); kolonlar([(2, -19.6), (7.7, -19.6)], 0, 3.4, .4)


def yangin(p, q, s, z0, z1): serit(ara_nokta(p, q, s - .5), ara_nokta(p, q, s + .5), z0, z1, "Metal", .8)


@yurt("RAMENDORM")
def _():
    with yerel(-444.6, 683.0, 17.2):
        KH, kt = 3.0, 7; H = kt * KH; c = cephe("ikili", ara=3.35, en=1.5, boy=1.2, den=.95, denizlik=False); ic_ = cephe("ikili", ara=3.35, en=1.4, boy=1.2, den=.95, denizlik=False)
        # güney blok: önünde balkon ızgarası, güneydoğu köşesi içeri çekik
        y0, yb, xk, xn = -9.8, -8.4, 17.6, 23.5; n = 9; x0 = -17.9; ar = (xk - x0 - .4) / n; kutle(dik(x0, yb, xk, 4), kt, KH, duvar="BeyazKirli", cephe=None, kenar={0: cephe("balkon", ara=ar, en=2.3, boy=2.2, den=.06, say=n, bos=.05, denizlik=False)}, parapet=.7); kutle(dik(xk - .1, -3.6, xn, 4), kt, KH, duvar="GriKoyu", cephe=None, parapet=.7, kenar={1: c})
        for i in range(n + 1): kutu((x0 + .2 + ar * i, (y0 + yb) / 2, H / 2 + .35), (.38, yb - y0, H + .7), "GriKoyu")
        for k in range(kt + 1):
            z = k * KH; plaka(dik(x0, y0 + .03, xk, yb), z - .22 if k else 0, z + .08 if k < kt else z + .7, "GriKoyu")
            if 0 < k < kt:
                for y in (.35, .65, .98): K._cubuk(K._g((x0, y0 + .12)), K._g((xk, y0 + .12)), K._z(z + y), .025, "GriAcik")
        serit((xk, y0), (xk, -3.6), 0, H + .7, "GriKoyu", .06); serit((xk, -3.6), (xn, -3.6), 0, H + .7, "GriKoyu", .06); serit((x0, yb), (x0, y0), 0, H + .7, "GriKoyu", .0601)
        t = xk + .08
        for i, h in enumerate("RAMEN"): yazi(h, t, -5.2, H - .8 - i * 1.55, 1.15 if i else 1.5, "Beyaz" if i else "Kirmizi", 0, .15)
        for i, h in enumerate(("ÖĞRENCİ", "YURDU", "DORMITORY")): yazi(h, t, -6.4, 11.3 - i * 1.2, .8, "Beyaz", 0, .12)
        # iki kuzey kanat, yan cephelerde gri-beyaz dikey dilimler ve klimalar
        for xa, xb, ye, dis in ((8.3, 23.5, 30.7, 1), (-18, -1.5, 32, 3)):
            m = 4; dy = (ye - 4) / m
            for i in range(m): q = dik(xa, 4 + dy * i, xb, 4 + dy * (i + 1)); govde(q, klima=.8, kat=kt, kat_h=KH, duvar="Beyaz" if i % 2 == 0 else "GriKoyu", cephe=ic_, kenar={0: None, 2: None if i < m - 1 else cephe("ikili", ara=5, en=1.4, boy=1.2, den=.95), 1: c, 3: c}, parapet=.7, esya=False)
            [gunesler(xa + 1.5, xb - 1.5, 7 + j * 3.6, 5, H) for j in range(6)]
        kutle(dik(-10, -3, -3, 3), 1, 2.8, taban=H, cephe=None, duvar="GriAcik", parapet=.3, esya=False)
        # zemin: lacivert çerçeveli market, kırmızı ayaklı beyaz sundurma
        plaka(dik(-18, -13.4, 21, -9.85), 0, .45, "Beton", kati=True); korkuluk([(21, -9.9), (21, -13.3), (8, -13.3)], .45, .95, "GriAcik", 2, 3); korkuluk([(3, -13.3), (-10, -13.3)], .45, .95, "GriAcik", 2, 3); merdiven(5.5, -13.4, 4, 3, 270)
        kutle(dik(10.5, -12.2, 21.6, -3.7), 1, 3.1, taban=.45, duvar="MaviKoyu", cephe=cephe("vitrin", ara=2.7, en=2.4, boy=2.3, den=.15), parapet=.5, esya=False); tabela((21.6, -12.2), (21.6, -3.7), 4.2, 3.5, 4.6, .8, "Beyaz", "MARKET", "Mavi", .55); tabela((10.5, -12.2), (21.6, -12.2), 5.5, 3.5, 5, .8, "Beyaz", "MARKET", "Mavi", .55); serit((-17.6, -9.85), (10.5, -9.85), 2.75, 3.25, "MaviKoyu", .12)
        plaka([(-16, -14), (6, -14), (6, -10), (-16, -10)], 3.35, 3.55, "Beyaz"); [kutu((x, -13.2, 1.9), (.28, .28, 3.2), "Kirmizi", egim=-10, kati=True) for x in (-15, -12, -9, -6, -3, 0, 3, 5.5)]; kutle(dik(-15.5, -9.9, 2, -8.6), 1, 2.7, taban=.45, duvar="KahveKoyu", cephe=cephe("vitrin", ara=2.8, en=2.5, boy=2.2, den=.15), parapet=0, cati=None, esya=False)


@yurt("HOMEDORM")
def _():
    with eksen("HOMEDORM"):
        KH, kt = 3.0, 8; H = kt * KH; r = "Bej"; c = cephe("ikili", ara=3.3, en=1.35, boy=1.25, den=1.0, denizlik=False); k_ = cephe("ikili", ara=3.0, en=1.35, boy=1.25, den=1.0, denizlik=False)
        P = [(-14.7, -16.7), (-14.6, -25.1), (18.2, -25.1), (18.2, -16.5), (25.4, -16.5), (25.4, 14.1), (19.6, 14.1), (19.6, 22.2), (-13.5, 22.2), (-13.4, 14.6), (-23.4, 14.6), (-23.4, -16.7)]
        govde(P, klima=.85, kat=kt, kat_h=KH, duvar=r, cephe=c, kenar={0: None, 2: None, 3: None, 6: None, 8: None}, parapet=.6, esya=False)
        ust = dik(-17.5, -19.5, 19.6, 17); kutle(ust, 1, 3.2, taban=H, duvar=r, cephe=cephe("ikili", ara=3.3, en=1.3, boy=1.2, den=1.0, nervur=(.5, .3, r), denizlik=False), parapet=.6, esya=False); [kutu((x, y, H + 4.1), (.55, .5, .9), r, uzak=False) for y in (-19.6, 17.1) for x in np.arange(-16, 19, 3.3)]
        kutle(dik(15.4, -19.8, 20.8, -14.6), 1, H + 6.4, duvar=r, cephe=None, parapet=.5, esya=False); [pencere(18.2 + 1.3, -19.82, 1.2 + k * KH, 1.1, 1.0, "kucuk", 270) for k in range(1, 10)]; [pencere(20.82, -18.2, 1.2 + k * KH, 1.1, 1.0, "kucuk", 0) for k in range(1, 10)]
        plaka(dik(-9, -10, 11, 9), H + 3.2, H + 4.6, "Beyaz", ust="Trapez"); [gunesler(-15, -10, y, 2, H + 3.2) for y in (-12, -7, -2, 3, 8)]
        # zemin dükkanları (güney ve doğu)
        kutle(dik(-14.4, -31.6, 18, -25), 1, 3.0, duvar="KahveKoyu", cephe=cephe("vitrin", ara=3.2, en=2.9, boy=2.4, den=.2), parapet=.15, esya=False); sacak(dik(-14.8, -33, 18.4, -25.1), 3.2, .15, "BeyazKirli")
        for s, m, t, y in ((5, "GOLD HOME", "Siyah", "Altin"), (14, "CAFE", "Kirmizi", "Beyaz"), (23, "LOKANTA", "Siyah", "Beyaz"), (30.5, "BÜFE", "Turuncu", "Beyaz")): tabela((-14.8, -33), (18.4, -33), s, 3.75, 7 if len(m) > 5 else 4.4, .8, t, m, y, .5, .12)
        kolonlar([(23.4, -21.5), (27.6, -21.5)], 0, 10.5, .55, "BeyazKirli", yuvarlak=True); kutu((25.5, -22, 8.6), (9.5, .4, 3.2), "BeyazKirli", kati=True); yazi("GOLD HOME", 25.5, -22.2, 8.6, 1.15, "Altin"); yazi("GOLD HOME", 25.5, -21.8, 8.6, 1.15, "Altin", 90); kutle(dik(25.2, -14, 30, 12), 1, 3.2, duvar="BeyazKirli", cephe=cephe("vitrin", ara=3.6, en=3, boy=2.4, den=.2), parapet=.4, esya=False, bant=("Kiremit", .5, .1))


# ================================================================ Kilise ve doğu sınırı
@yurt("CHURCH")
def _():  # küçük beyaz şapel: çokgen apsis, kiremit çatı, sarımsı çan duvarı
    with eksen("CHURCH"):
        P = [(-2.8, -1.2), (-1.4, -3.5), (2.8, -3.5), (4.2, -1.2), (4.2, 5.3), (-2.8, 5.3)]; kutle(P, 1, 4.6, duvar="Beyaz", cephe=None, parapet=0, cati="BeyazKirli", esya=False); besik(dik(-2.8, -1.2, 4.2, 5.3), 4.6, 1.7, "Kiremit_Cati", .25, mahya=1)
        ap = [(-2.9, -1.2), (-1.5, -3.6), (2.9, -3.6), (4.3, -1.2)]
        for a, b in zip(ap, ap[1:]):  # apsis üstü eğik kiremit
            for M in K._hedef(True): K._dortgen(M, "Kiremit_Cati", [(*K._g(a), 4.6), (*K._g(b), 4.6), (*K._g((.7, -1.0)), 5.9)], None, [(0, 0), (math.dist(a, b), 0), (math.dist(a, b) / 2, 2.6)])
            serit(a, b, 4.42, 4.62, "BeyazKirli", .15)
        pencere(-2.1, -2.35, 1.3, .9, 1.3, "parmaklik", dik_yon(P[0], P[1])); pencere(4.2, 2, 1.5, .9, 1.5, "dar_uzun", 0); pencere(.7, 5.3, .1, 1.5, 2.4, "kapi", 90); kutu((.7, -3.55, 2.9), (.08, .1, .9), "BeyazKirli", uzak=False); kutu((.7, -3.55, 3.05), (.5, .1, .08), "BeyazKirli", uzak=False)
        kutu((-3.4, .4, 3.4), (1.2, 1.5, 6.8), "Krem", kati=True); kutu((-3.4, .4, 6.85), (1.3, 1.6, .15), "BeyazKirli")
        besik(dik(-6.6, .2, -3, 4.8), 2.6, .8, "Kiremit_Cati", .3, mahya=1); kolonlar([(-6.4, .4), (-6.4, 4.6), (-3.2, 4.6)], 0, 2.6, .18, "KahveKoyu")


@yurt("CHURCH2")
def _():
    with eksen("w977424015"):
        P = osm("w977424015"); xs, ys = [p[0] for p in P], [p[1] for p in P]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); uz = x1 - x0 > y1 - y0
        with yerel((x0 + x1) / 2, (y0 + y1) / 2, 0 if uz else 90):
            a, b = max(x1 - x0, y1 - y0) / 2, min(x1 - x0, y1 - y0) / 2; q = dik(-a, -b + 1.6, a, b); govde(q, kat=1, kat_h=2.9, duvar="Beyaz", cephe=cephe("ikili", ara=3.8, en=1.2, boy=1.1, den=1.1), parapet=0, cati=None); besik(q, 2.9, 1.5, "Kiremit_Cati", .45)
            plaka([(-a, -b), (a, -b), (a, -b + 1.7), (-a, -b + 1.7)], 2.42, 2.55, "Kiremit"); kolonlar([(-a + .2 + i * (2 * a - .4) / 5, -b + .2) for i in range(6)], 0, 2.42, .16, "KahveKoyu"); pencere(2, -b + 1.58, .05, 1, 2.1, "kapi", 270)


@yurt("EK5")
def _():  # Salamis yolundaki apartman, zemininde market
    with eksen("w1413105388"):
        P = osm("w1413105388"); KH, kt = 3.0, 7; H = 3.8 + (kt - 1) * KH; c = cephe("balkon", ara=4.4, en=2.0, boy=2.1, den=.08, denizlik=False); n = len(P); uzun = {i for i in range(n) if math.dist(P[i], P[(i + 1) % n]) > 9}
        govde(P, klima=.4, kat=kt, kat_h=KH, zemin_h=3.8, duvar="Beyaz", cephe=c, zemin=cephe("vitrin", ara=4.4, en=3.8, boy=2.9, den=.15), balkon=dict(kenar=uzun, der=1.2, en=3.2, renk="Beyaz", tip="dolu"), parapet=.9)
        for i in uzun: p, q = P[i], P[(i + 1) % n]; L = math.dist(p, q); [dikme(p, q, s, 1.3, .12, 3.8, H + 1.1, "Kiremit") for s in (.7, L - .7)]
        x, y = np.mean(P, 0); kutle(dik(x - 3, y - 3, x + 3, y + 3), 1, 2.8, taban=H, cephe=None, duvar="Kiremit", parapet=.3, esya=False)
        i = max(uzun, key=lambda i: K._g(P[i])[0] + K._g(P[(i + 1) % n])[0] - (K._g(P[i])[1] + K._g(P[(i + 1) % n])[1]) * .2); p, q = P[i], P[(i + 1) % n]; L = math.dist(p, q); sacak([p, otele(p, q, 3)[0], otele(p, q, 3)[1], q], 3.5, .3, "Beyaz"); o = otele(p, q, 3); kolonlar([ara_nokta(*otele(p, q, 2.7), s) for s in (.4, L / 2, L - .4)], 0, 3.5, .3); tabela(*o, L / 2, 4, min(8, L - 1), .9, "Yesil", "MARKET", "Beyaz", .55, .1)
