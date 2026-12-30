"""Yurtlar bölgesi (kuzey): Alfam, Longson, DAÜ 2-6, Uğursal, Marmara, Kamacıoğlu, Akdeniz, misafirhaneler, Prime Living, Ramen, Gold Home, kilise ve aradaki dükkanlar."""
import math, random
from contextlib import contextmanager
import numpy as np
import kampus_kit as K
from kampus_kit import *
from mathutils import Vector as V3

# ================================================================ bölgenin ortak yardımcıları
@contextmanager
def eksen(kod, sira=0):
    """Yerel eksen: köken OSM köşelerinin ortalaması (kapanış noktası iki kez sayılır), x ekseni en uzun kenara paralel (0-90 derece)."""
    osm(kod, sira); P = [b for b in K._osm if kod in (b["kod"], b["osm"])][sira]["dis"]; x, y = np.mean(P, 0); L = [(round(math.dist(a, b), 2), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) for a, b in zip(P, P[1:])]
    with yerel(x, y, max(L)[1] % 90): yield


def pencere(x, y, z, en, boy, tip="ikili", yon=270, cerceve="Beyaz", cik=.06):
    """Kitteki pencere, pencere eklerinin üstünde kalsın diye 5 cm önde."""
    a = math.radians(yon); K.pencere(x + math.cos(a) * .05, y + math.sin(a) * .05, z, en, boy, tip, yon, cerceve, cik)


def govde(plan, pervaz=None, balkon=None, klima=0, panjur=None, yer="sag", boru=None, banyo=None, **kw):
    """kutle + ucuz pencere ekleri. pervaz=(en, renk) düz çerçeve; klima: 0..1 oran, yer: "sag" (sağ alt) ya da "sol" (sol üst köşe); boru: klima sıralarının yanından inen borunun rengi;
    panjur=(boy, renk[, dilim]) pencere altı ızgara; banyo=(en, boy, [kaymalar]) pencerelerin yanındaki küçük pencereler; balkon=dict(kenar=küme, der, en, renk, tip="cam|demir|dolu", ilk=1, son=None)."""
    r = kutle(plan, **kw); K._S["kutle"][-1]["ek"] = dict(pervaz=pervaz, balkon=balkon, klima=klima, panjur=panjur, banyo=banyo); K._S["kutle"][-1].update(ek_yer=yer, ek_boru=boru); return r


def _levha(M, a, b, z0, z1, renk):
    """İki yüzü de görünen dik levha."""
    st = [(.3, .55), (.5, .55), (.5, .75), (.3, .75)]; K._dortgen(M, renk, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], st); K._dortgen(M, renk, [(*b, z0), (*a, z0), (*a, z1), (*b, z1)], st)


def _balkon(a, b, z, der, renk, tip, n, h=.95):
    """a-b duvar hattında, z döşeme üstü. tip: cam (camlı), demir (çubuklu), dolu (sıvalı), delik (delikli beton)."""
    L0, L1 = K._S["L0"], K._S["L1"]; K._prizma(L0, a, b, z - .14, z + .02, der, renk, n); c, d = b + n * (der - .04), a + n * (der - .04)
    if tip == "demir":
        for y in (.28, .6, .92): [_levha(L0, p, q, z + y - .025, z + y + .025, "GriAcik") for p, q in ((d, c), (a, d), (c, b))]
    else:
        r2 = dict(cam="MaviSoluk", dolu=renk, delik="GriAcik")[tip]
        u = (b - a) / np.linalg.norm(b - a) * .07  # yanlar döşeme ucundan 7 cm içeride, üst üste binmesin
        for p, q in ((d, c),) + (((a + u, d + u), (c - u, b - u)) if tip != "delik" else ()): _levha(L0, p, q, z + (.1 if tip == "cam" else .02), z + h, r2)
        if tip == "cam": [_levha(L0, p, q, z + h, z + h + .06, "GriOrta") for p, q in ((d, c), (a + u, d + u), (c - u, b - u))]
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
                            if ek["panjur"]:
                                w, r, *dl = ek["panjur"]; dl = dl[0] if dl else 0
                                if dl: q(x0, x1, za - w, za, r); dh = (w - .12) / dl; [q(x0 + .07, x1 - .07, za - w + .07 + dh * (t + .12), za - w + .07 + dh * (t + .72), "GriKoyu", .045) for t in range(dl)]
                                else: q(x0, x1, za - w, za - .03, r); q(x0 + .06, x1 - .06, za - w * .62, za - w * .5, "Gri", .045); q(x0 + .06, x1 - .06, za - w * .3, za - w * .18, "Gri", .045)
                            if ek["banyo"]:
                                be, bb, kay = ek["banyo"]
                                for t in kay:
                                    if be < s + t < L - be and not gizli(A + d * (s + t) + n * .25, zb - bb / 2): P0, P1 = A + d * (s + t - be / 2) + n * .02, A + d * (s + t + be / 2) + n * .02; K._pencere(L0, "kucuk", [(*P0, zb - bb), (*P1, zb - bb), (*P1, zb), (*P0, zb)])
                            if ek["klima"] and k["ek_yer"] == "sol":   # dış ünite pencerenin sol üst köşesinde
                                if k["ek_boru"] and kt == k["kat"] - 1 and x0 > 1.2: q(x0 - 1.13, x0 - 1.07, k["z0"] + (k["zh"] if k["kat"] > 1 else 0), zb, k["ek_boru"], .05)
                                if c["p"] not in ("vitrin", "camduvar", "camkapi") and x0 > 1.05 and rnd.random() < ek["klima"]:
                                    y = zb - .38; o0 = A + d * (x0 - .98); K._prizma(L0, o0, A + d * (x0 - .2), y, y + .56, .34, "BeyazKirli", n)
                                    for r, renk, o in ((.235, "Gri", .345), (.18, "GriKoyu", .35)): mr = o0 + d * .3 + n * o; K._dortgen(L0, renk, [(*(mr + d * r * math.cos(math.tau * t / 8)), y + .28 + r * math.sin(math.tau * t / 8)) for t in range(8)], [(.5, .6)] * 8)
                            elif ek["klima"] and c["p"] not in ("vitrin", "camduvar", "camkapi") and (say < 2 or c["ara"] - en > 1.1) and rnd.random() < ek["klima"] and x1 + 1.15 < L: y = za + .15; K._prizma(L0, A + d * (x1 + .3), A + d * (x1 + 1.05), y, y + .55, .32, "BeyazKirli", n); q(x1 + .38, x1 + .8, y + .08, y + .47, "Gri", .335)
                            if bl and e in bl["kenar"] and bl.get("ilk", 1) <= kt <= bl.get("son", 99): _balkon(A + d * (s - bl["en"] / 2), A + d * (s + bl["en"] / 2), z, bl["der"], bl["renk"], bl["tip"], n)
                    z += h


def yurt(ad, duvar_klima=True):
    """duvar_klima=False: kitin pencere altlarına rastgele astığı dış üniteler bu binada yok."""
    def sar(f):
        def g():
            f(); _ekler(random.Random(ad))
            if not duvar_klima: eski = K.klima; K.klima = lambda *a, **k: None; K.SONRA[ad] = lambda: setattr(K, "klima", eski)
        BINALAR[ad] = g; return f
    return sar


def yuzey(P, renk, kati=False, uzak=True, cift=False):
    """Yerel eksende 3B çokgen (dışarıdan bakınca saat yönünün tersine). Eğik duvar, eğik çatı için."""
    W = [np.array((*K._g(p[:2]), K._z(p[2]))) for p in P]; e = W[1] - W[0]; e = e / (np.linalg.norm(e) or 1); n = np.zeros(3)
    for a, b in zip(W, W[1:] + W[:1]): n += np.cross(a - W[0], b - W[0])
    n /= np.linalg.norm(n) or 1; f = np.cross(n, e); m = [((w - W[0]) @ e, (w - W[0]) @ f) for w in W]; t0 = .93 if n[2] > .8 else .3 if n[2] < -.8 else None
    st = [(min(.9, .1 + abs(q[0]) / 24), t0 or min(.9, max(.25, w[2] / 14))) for q, w in zip(m, W)]
    T = [(0, 1, 2)] if len(W) == 3 else tessellate_polygon([[V3(tuple(w)) for w in W]]) if len(W) > 4 else [(0, 1, 2, 3)]
    for t in T:
        t = list(t)
        if len(t) == 3 and np.cross(W[t[1]] - W[t[0]], W[t[2]] - W[t[0]]) @ n < 0: t = t[::-1]
        for M in K._hedef(uzak):
            K._dortgen(M, renk, [tuple(W[i]) for i in t], [st[i] for i in t], [m[i] for i in t])
            if cift: K._dortgen(M, renk, [tuple(W[i] - n * .015) for i in t[::-1]], [st[i] for i in t[::-1]], [m[i] for i in t[::-1]])
        if kati: K._S["C"].yuz([tuple(W[i]) for i in t], "c", None)


def cubuk(a, b, r, renk): K._cubuk(K._g(a[:2]), K._g(b[:2]), K._z(a[2]), r, renk, K._z(b[2]))  # eğik çubuk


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


def yalniz_uzak(f):
    """f'nin çizdiklerini yalnızca uzak modele koyar (yakındaki yuvarlak kolonun uzaktaki kutusu gibi)."""
    a = K._S["L0"]; K._S["L0"] = K._M()
    try: f()
    finally: K._S["L0"] = a


def yalniz_yakin(f):
    """f'nin çizdiklerini uzak modele koymaz."""
    a = K._S["L1"]; K._S["L1"] = K._M()
    try: f()
    finally: K._S["L1"] = a


_CIZGI = dict(R=((0, 0, 0, 1), (0, .92, .7, .92), (.68, 1, .68, .45), (0, .5, .7, .5), (.25, .5, .75, 0)), A=((0, 0, .4, 1), (.4, 1, .8, 0), (.15, .33, .65, .33)), M=((0, 0, 0, 1), (0, 1, .45, .3), (.45, .3, .9, 1), (.9, 1, .9, 0)), E=((0, 0, 0, 1), (0, .92, .65, .92), (0, .5, .6, .5), (0, .08, .65, .08)), N=((0, 0, 0, 1), (0, 1, .72, 0), (.72, 0, .72, 1)))


def uzak_harf(metin, x, y, z, boy, renk, yon):
    """Uzak modeldeki tabela harfleri: her çizgi tek dörtgen (harf başına 6-10 üçgen). (x, y, z) yazının ortası."""
    n = np.array(K._yon(yon)); d = np.array([-n[1], n[0]]); c = np.array(K._g((x, y))); en = 1.15; s0 = -((len(metin) - 1) * en + .8) / 2; w = .11
    for i, h in enumerate(metin):
        for a, b, e, f in _CIZGI[h]:
            u = np.array([e - a, f - b]); u = u / np.hypot(*u); v = np.array([-u[1], u[0]]) * w; T = lambda q: (*(c + d * (s0 + i * en + q[0]) * boy), K._z(z) + (q[1] - .5) * boy); p, q = np.array([a, b]), np.array([e, f]); K._dortgen(K._S["L1"], renk, [T(p - v), T(q - v), T(q + v), T(p + v)], [(.5, .7)] * 4)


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
_alfam = cephe("ikili", ara=4.75, en=1.5, boy=1.2, den=1.0, denizlik=True, bos=.6)
_alfam_ek = dict(klima=.92, yer="sol", boru="BeyazKirli", banyo=(.5, .55, (1.55, 2.3)), pervaz=(.05, "Beyaz"))   # fotoğraftaki düzen: dış ünite, geniş pencere, iki dar banyo penceresi


def alfam_portal(p, q, harf, en=5.8, der=1.9, h=4.0):
    """p-q duvarının ortasında antrasit giriş portalı: beyaz ALFAM, kırmızı blok panosu, camlı kapı."""
    L = math.dist(p, q); m = ara_nokta(p, q, L / 2); yn = dik_yon(p, q)
    with yerel(*m, yn):
        [kutu((der / 2, s * (en / 2 - .24), h / 2), (der, .48, h), "Antrasit", kati=True) for s in (-1, 1)]; kutu((der / 2, 0, h - .62), (der, en - .96, 1.24), "Antrasit"); plaka(dik(0, -en / 2 + .48, der - .2, en / 2 - .48), h - 1.3, h - 1.24, "BeyazKirli", uzak=False)
        kutu((der + .03, .62, h - .62), (.08, 1.45, 1.24), "Kirmizi"); yazi(f"{harf}-Blok", der + .08, .62, h - .62, .34, "Beyaz", 0, .02); yazi("ALFAM", der + .01, -1.15, h - .6, .5, "Beyaz", 0, .05); [kutu((der + .03, -2.5 + .16 * i, h - .72), (.05, .07, .42 + .12 * (i == 1)), "Beyaz", uzak=False) for i in range(3)]; [yazi(t, der + .01, 2.05, h - z, b, "BeyazKirli", 0, .03) for t, z, b in (("Student", .52, .17), ("Dormitories", .78, .17))]
        kutle(dik(-.05, -en / 2 + .3, .55, en / 2 - .3), 1, h - 1.3, duvar="Antrasit", cephe=None, parapet=0, cati="Antrasit", esya=False); pencere(.56, 0, .3, 2.6, 2.3, "camkapi", 0, "Antrasit"); [pencere(.56, s * 1.85, .3, .9, 2.3, "vitrin", 0, None) for s in (-1, 1)]; plaka(dik(0, -en / 2, der + .7, en / 2), 0, .3, "Beton", kati=True); merdiven(der + .7, 0, 4.4, 2, 0)


def alfam_ab(harf):
    """A ve B blok: T planlı, 3 kat, koyu gri kat kuşakları. İki blok birbirinin 180 derece dönmüşü."""
    P = [(-27.3, 1), (-7.3, 1), (-7.3, -18.2), (2.2, -18.2), (2.2, 1), (21.6, 1), (21.6, 10.7), (-27.3, 10.7)]; uc = cephe("ikili", ara=4.4, en=1.5, boy=1.2, den=1.0, say=2, bos=.3)
    z = govde(P, kat=3, kat_h=3.05, duvar="Krem", cephe=_alfam, kenar={2: uc, 5: uc, 7: uc}, silme=("GriOrta", .72, .09), bant=("GriOrta", 1.0, .12), esya=False, **_alfam_ek)
    kusak(P, 0, .35, "GriOrta", .06); gunesler(-14, 9, 6.6, 12, z); gunesler(-14, 9, 3.6, 10, z)
    for i in range(6):
        with yerel(-2.6, -15.5 + i * 2.6, 0, z): kutu((0, 0, .5), (7, 1.4, .05), "Lacivert", egim=30, uzak=False)
    kutle(dik(-6, -17.9, -1.5, -14), 1, 2.6, taban=z, cephe=None, duvar="Krem", parapet=.2, esya=False)
    alfam_portal((1.3, 10.7), (-6.5, 10.7), harf)
    [boru_inis(a, b, s, z + .5) for a, b, s in ((P[0], P[1], 9.9), (P[4], P[5], 9.6), (P[6], P[7], 7.0), (P[6], P[7], 41.0))]


@yurt("ALFAMDORMA", duvar_klima=False)
def _():
    with eksen("ALFAMDORMA"): alfam_ab("A")


@yurt("ALFAMDORMB", duvar_klima=False)
def _():
    with eksen("ALFAMDORMB"):
        with yerel(0, 0, 180): alfam_ab("B")


@yurt("ALFAMDORMC", duvar_klima=False)
def _():
    with eksen("ALFAMDORMC"):
        P = [(6.5, -41.4), (6.5, -22), (26.1, -22), (26.1, -11.7), (6.5, -11.6), (6.5, 12.8), (26.1, 12.7), (26.1, 23.1), (6.5, 23.2), (6.5, 42.4), (-4.4, 42.4), (-4.4, 23.3), (-24.2, 23.3), (-24.2, 12.9), (-4.4, 12.8), (-4.4, -11.6), (-24.2, -11.5), (-24.2, -21.9), (-4.4, -21.9), (-4.4, -41.3)]; uc = cephe("ikili", ara=4.6, en=1.5, boy=1.2, den=1.0, say=2, bos=.3)
        z = govde(P, kat=3, kat_h=3.05, duvar="Krem", cephe=_alfam, kenar={i: uc for i in (2, 6, 9, 12, 16, 19)}, silme=("GriOrta", .72, .09), bant=("GriOrta", 1.0, .12), esya=False, **_alfam_ek); kusak(P, 0, .35, "GriOrta", .06, False)
        for y in (-16.8, 18): gunesler(-3, 5, y + 3.4, 4, z); gunesler(-3, 5, y + .8, 4, z); gunesler(-3, 5, y - 1.8, 4, z); gunesler(-3, 5, y - 4.4, 4, z)
        kutle(dik(-9.3, -2, -4.2, 7), 1, 3.2, duvar="Krem", cephe=cephe("camduvar", ara=2.8, en=2.4, boy=2.5, den=.2), parapet=.4, esya=False, bant=("GriOrta", .5, .08)); alfam_portal((-9.3, 6.4), (-9.3, -1.4), "C")


@yurt("ALFAMDORM4")
def _():  # Alfam Vista: Y planlı, zemin dükkan, üstü balkonlu
    ZH, KH, IC = 5.0, 3.05, 1.2; PANO = (("GriAcik",), ("BeyazKirli", "MaviSoluk", "MaviGri", "BeyazKirli"), ("Bej",), ("GriOrta", "Kirmizi", "BeyazKirli"), ("BeyazKirli", "GriKoyu", "GriAcik", "GriKoyu", "GriAcik"), ("MaviSoluk",))
    def kanat(A, B, C, D, ust, uc_renk):
        a, b = otele(A, B, -IC); c, d = otele(C, D, -IC); a, d = ara_nokta(a, b, 2.8), ara_nokta(d, c, 2.8); L1_, L2_ = math.dist(a, b), math.dist(c, d); H = ZH + ust * KH
        pc = lambda L: cephe("balkon", ara=L / 6, en=1.9, boy=2.15, den=.08, say=6, bos=.2, denizlik=False); dk = lambda L: cephe("camduvar", ara=L / 6, en=L / 6 - .5, boy=2.72, den=.12, say=6, bos=.1, denizlik=False)
        govde([a, b, c, d], kat=ust + 1, kat_h=KH, zemin_h=ZH, duvar="BeyazKirli", cephe=None, kenar={0: [dk(L1_), pc(L1_)], 1: None, 2: [dk(L2_), pc(L2_)], 3: None}, parapet=.8, balkon=dict(kenar={0, 2}, der=IC, en=2.7, renk="Beyaz", tip="cam", ilk=2))
        for p, q, L in ((a, b, L1_), (c, d, L2_)):
            for i in (1, 3, 5): dikme(p, q, L * i / 6, 1.75, IC + .15, ZH, H + 1.7, "GriKoyu"); dikme(p, q, L * i / 6, .5, .5, 0, ZH, "GriKoyu")
            for i in range(6): serit(ara_nokta(p, q, L * (i + .5) / 6 - 1.45), ara_nokta(p, q, L * (i + .5) / 6 + 1.45), H - .05, H + .15, "Beyaz", IC, False)
            for i in (0, 2, 4, 6): u = min(max(L * i / 6, .25), L - .25); serit(ara_nokta(p, q, u - .25), ara_nokta(p, q, u + .25), 0, ZH - .2, "BeyazKirli", .5, False)
            serit(p, q, 2.9, 3.56, "GriAcik", .1); serit(p, q, 3.56, 3.64, "GriKoyu", .16, False)   # dükkan tabela bandı, üstünde açık renkli cam ve pano sırası
            for i in range(6):
                u, w = L * (i + .5) / 6, L / 6 - .6; r0, r1 = ara_nokta(p, q, u - w / 2), ara_nokta(p, q, u + w / 2); rk = PANO[(i * 5 + int(abs(p[0]) * 3) + int(abs(q[1]))) % len(PANO)]; serit(r0, r1, 3.72, 4.62, rk[0], .07, False)
                if len(rk) > 1: o0, o1 = otele(r0, r1, .08); m = len(rk) - 1; [serit(ara_nokta(o0, o1, w * (k + .12) / m), ara_nokta(o0, o1, w * (k + .88) / m), 3.84, 4.5, rk[k + 1], .02, False) for k in range(m)]
                else: [serit(ara_nokta(*otele(r0, r1, .07), w * k / 3 - .03), ara_nokta(*otele(r0, r1, .07), w * k / 3 + .03), 3.72, 4.62, "Gri", .04, False) for k in (1, 2)]
            o0, o1 = otele(p, q, IC + .9); sacak([p, o0, o1, q], ZH - .2, .28); e0, e1 = otele(p, q, IC + .85)
            for u, v in ((e0, e1), (p, e0), (e1, q)):
                for M in K._hedef(True): _levha(M, np.array(K._g(u)), np.array(K._g(v)), K._z(ZH + .1), K._z(ZH + 1.05), "GriAcik")
            for i in (2, 4): s = L * i / 6; r0, r1 = ara_nokta(p, q, s - 1.4), ara_nokta(p, q, s + 1.4); f0, f1 = otele(r0, r1, IC + .86); serit(f0, f1, ZH + .08, ZH + 1.05, "GriKoyu", .05)
        serit(b, c, 0, H + .8, uc_renk, .06); W = math.dist(b, c); t = otele(b, c, .07)
        for kt in range(ust): pencere(*ara_nokta(*t, W - 2.6), ZH + kt * KH + 1, 1.5, 1.3, "ikili", dik_yon(b, c))
        pencere(*ara_nokta(*t, W - 2.6), 1.2, 1.5, 1.3, "ikili", dik_yon(b, c)); kutle([ara_nokta(b, c, .4), ara_nokta(b, c, 5.5), tuple(np.add(ara_nokta(b, c, 5.5), np.subtract(d, c) / L2_ * 5)), tuple(np.add(ara_nokta(b, c, .4), np.subtract(d, c) / L2_ * 5))], 1, 2.6, taban=H, cephe=None, duvar="GriAcik", parapet=.2, esya=False)
        return a, b, c, d, t, H
    with eksen("ALFAMDORM4"):
        N = kanat((9.6, -4), (25.8, 20.1), (9.8, 31), (-5.5, 8.3), 5, "GriMavi"); D = kanat((-4.9, -11.9), (7.9, -39), (22.8, -32), (9.6, -4), 5, "GriMavi"); G = kanat((-5.5, 8.3), (-38, 8.3), (-37.2, -11.9), (-4.9, -11.9), 6, "GriMavi")
        cek = [N[0], N[3], G[0], G[3], D[0], D[3]]; H = ZH + 5 * KH; koyu = cephe("koyu", ara=2.35, en=2.3, boy=3.0, den=.02, bos=.02, gir=.03, denizlik=False)
        govde(cek, kat=6, kat_h=KH, zemin_h=ZH, duvar="Lacivert", cephe=koyu, zemin=cephe("camkapi", ara=3, en=2.6, boy=3, den=.1, bos=.1), kenar={0: None, 2: None, 4: None}, parapet=.3); kutle(cokgen(-.5, -2.5, 4.4, 4, 45), 1, 4, taban=H, cephe=None, parapet=.3, esya=False)
        a, b, c, d, t, _h = D; W = math.dist(b, c)  # doğu kanadın ucu: dikey ALFAM VISTA yazısı
        for i, h in enumerate("ALFAM VISTA"):
            if h != " ": yazi(h, *ara_nokta(*t, 4.6), 19.6 - i * 1.32, 1.2 if h != "M" else 1.4, "Beyaz" if h == "M" else "Kirmizi", yon=dik_yon(b, c), kalin=.12)
        yazi("Dormitories", *ara_nokta(*t, 5.6), 4.6, .8, "Beyaz", yon=dik_yon(b, c), kalin=.08); [K._cubuk(K._g(ara_nokta(*otele(*t, .06), 4.6)), K._g(ara_nokta(*otele(*t, .06), 4.6 + dx)), K._z(20.3), .06, "Beyaz", K._z(20.3 + dz)) for dx, dz in ((-1, .5), (-.6, 1), (.05, 1.2), (.6, 1), (1, .5))]
        p, q = G[2], G[3]; L = math.dist(p, q)  # güney avlu, spor salonu
        serit(p, q, 2.9, 3.5, "Siyah", .12); o = otele(p, q, .13)
        for i, m in enumerate(("AEROBICS", "INSANITY", "SPINNING", "BODY", "TRX", "PILATES")): yazi(m, *ara_nokta(*o, L * (i + .5) / 6), 3.2, .4, "Sari", yon=dik_yon(p, q), kalin=.02)
        for (p, q), ad in (((N[0], N[1]), ("CAMPUS COPY CENTER", "MARKET", "KIRTASİYE", "ECZANE", "CAFE", "BERBER")), ((D[2], D[3]), ("GUTEN KEBAP 24", "CAFE", "BURGER", "FAST FOOD", "TELEFON", "KUAFÖR"))):
            L = math.dist(p, q)
            for i, m in enumerate(ad): tabela(p, q, L * (i + .5) / 6, 3.23, L / 6 - .7, .58, ("Beyaz", "Kirmizi", "Turuncu", "Siyah", "Mavi", "Mor")[(i + len(ad[0])) % 6], m, "Siyah" if (i + len(ad[0])) % 6 == 0 else "Beyaz", min(.34, (L / 6 - 1) / len(m) * 1.4), .2)
        # yola bakan taş meydandaki "I (kalp) EMU" harfleri
        with yerel(24.4, -2.6, 4):
            kutu((0, 0, -.15), (1.0, 6.6, .7), "BeyazKirli", kati=True, uzak=False); [kutu_harf(m, .22, y, .95, 1.5, "Beyaz", "GriAcik", 0, .16, .02, font="arialbd.ttf") for m, y in (("I", -3.0), ("EMU", 1.3))]; [kutu_harf(m, -.22, y, .95, 1.5, "Beyaz", "GriAcik", 180, .16, .02, font="arialbd.ttf") for m, y in (("I", -3.0), ("EMU", 1.3))]; carpisma_kutu((0, 0, .85), (.5, 6.2, 1.5))
            kl = [(16 * math.sin(t) ** 3 / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17) for t in np.linspace(0, math.tau, 24, endpoint=False)][::-1]; kl = [(-1.85 + a * .72, 1.0 + b * .74) for a, b in kl]
            yuzey([(.32, *q) for q in kl], "Kirmizi", uzak=False); yuzey([(-.32, *q) for q in kl[::-1]], "Kirmizi", uzak=False); [yuzey([(.32, *q), (-.32, *q), (-.32, *w), (.32, *w)], "Bordo", uzak=False) for q, w in zip(kl, kl[1:] + kl[:1])]
        # doğu kanadın ucundaki Yemen Kahvesi: yola bakan camlı, yeşil tenteli kahve bahçesi
        p, q = D[1], D[2]; L = math.dist(p, q); u0, u1 = ara_nokta(p, q, -1.2), ara_nokta(p, q, L + 2.2); v0, v1 = (ara_nokta(*otele(p, q, 8.4), s) for s in (-1.2, L + 2.2)); plaka([u0, v0, v1, u1], 3.0, 3.3, "KahveKoyu"); kolonlar([v0, v1, ara_nokta(v0, v1, 5), ara_nokta(v0, v1, 10), u0, u1], 0, 3, .3, "KahveKoyu")
        # alçak ahşap duvar, üstü cam, dışarı sarkan yeşil tenteler; köşede kapı ve beyaz harfler
        L = math.dist(v0, v1); kp = ara_nokta(v0, v1, L - 3.6)
        for a_, b_ in ((v0, kp), (u0, v0), (v1, u1)):
            serit(a_, b_, 0, .85, "Ahsap", .14); camcephe([a_, b_], .85, 2.7, "vitrin", 2.2, 3); t0, t1 = otele(a_, b_, .12), otele(a_, b_, 1.35); yuzey([(*t0[0], 3.2), (*t0[1], 3.2), (*t1[1], 2.55), (*t1[0], 2.55)], "YesilKoyu", cift=True); yuzey([(*t1[0], 2.55), (*t1[1], 2.55), (*t1[1], 2.3), (*t1[0], 2.3)], "YesilKoyu", cift=True)
        camcephe([kp, v1], 0, 2.7, "camkapi", 1.8, 3); serit(kp, v1, 2.7, 3.55, "KahveKoyu", .5); o = otele(kp, v1, .56); yazi("COFFEE & RESTAURANT", *ara_nokta(*o, 1.8), 3.05, .27, "Beyaz", yon=dik_yon(v0, v1), kalin=.03); yazi("YEMEN KAHVESİ", *ara_nokta(*o, 1.4), 3.98, .74, "Beyaz", yon=dik_yon(v0, v1), kalin=.08); [silindir(*ara_nokta(*otele(kp, v1, 1.1), s), 0, 1.1, .34, "Siyah", n=10) for s in (.2, 3.4)]


def capraz_cit(a, b, z, h, ara=1.7):
    """Çapraz çubuklu ahşap çit: dikmeler arasında X, üstünde küpeşte."""
    L = math.dist(a, b); n = max(1, round(L / ara)); P = [ara_nokta(a, b, L * i / n) for i in range(n + 1)]; [kutu((*p, z + h / 2 + .04), (.11, .11, h + .08), "Kahve", don=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) for p in P]
    cubuk((*a, z + h), (*b, z + h), .055, "Kahve"); cubuk((*a, z + .14), (*b, z + .14), .045, "Kahve"); [(cubuk((*p, z + .16), (*q, z + h - .03), .035, "Kahve"), cubuk((*q, z + .16), (*p, z + h - .03), .035, "Kahve")) for p, q in zip(P, P[1:])]
    with yerel(*ara_nokta(a, b, L / 2), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))): carpisma_kutu((0, 0, z + h / 2), (L, .12, h))


@yurt("SIMITSARAYI")
def _():  # Alfam ofisi / Ekor Vista: gri gövde, kırmızı çerçeve, geri çekilmiş çatı katı
    with eksen("SIMITSARAYI"):
        P = dik(-.5, -14.6, 23.6, 9.7); z = govde(P, klima=.2, kat=2, kat_h=3.8, duvar="BetonKoyu", cephe=cephe("ikili", ara=4.2, en=2.0, boy=1.5, den=1.1), kenar={3: [cephe("camduvar", ara=4.4, en=4, boy=3.0, den=.15), cephe("dortlu", ara=4.4, en=2.6, boy=1.7, den=1)], 0: [cephe("camduvar", ara=4.4, en=3.8, boy=3.0, den=.15), cephe("dortlu", ara=4.4, en=2.6, boy=1.7, den=1)]}, parapet=1.0, esya=False)
        kutle(dik(3.5, -11, 20, 4.5), 1, 2.7, taban=z, duvar="Bej", cephe=cephe("dar", ara=2.6, en=1.6, boy=1.2, den=.7), cati=None, parapet=0); besik(dik(3.5, -11, 20, 4.5), z + 2.7, 1.7, "Pembe", .7)
        for p, q in (((-.5, 9.7), (-.5, -14.6)), ((-.5, -14.6), (23.6, -14.6))): serit(p, q, z + .1, z + 1.2, "Kirmizi", .7)
        serit((-.5, 9.7), (-.5, 8.6), 0, z + 1.2, "Kirmizi", .7); serit((22.4, -14.6), (23.6, -14.6), 0, z + 1.2, "Kirmizi", .7); kutu((-.85, -14.95, z / 2 + .05), (.7, .7, z + .1), "Kirmizi")
        tabela((-.5, 9.7), (-.5, -14.6), 12, 3.75, 9, .8, "Siyah", "EKOR VISTA", "Beyaz", .56, .3); tabela((23.6, 9.7), (-.5, 9.7), 18, 6.6, 5, 1.1, "Kirmizi", "ALFAM", "Beyaz", .7, .15)
        plaka([(-14.5, 3.3), (-13.9, -14.6), (-.5, -14.6), (-.5, 3.3)], 0, .5, "Kahve", ust="Ahsap", kati=True); [capraz_cit(a, b, .5, 1.0) for a, b in (((-.6, 3.2), (-14.3, 3.2)), ((-14.28, 3.2), (-14.15, -2.4)), ((-14.08, -5.6), (-13.8, -14.5)), ((-13.8, -14.5), (-.6, -14.5)))]; merdiven(-14.3, -4, 3, 3, 180)
        # tomruktan büfe: yatay kütükler, beşik çatı, öne bakan servis penceresi
        kutu((-8, -9, 1.6), (3.5, 2.5, 2.2), "Kahve", kati=True)
        for i in range(9):
            z_ = .62 + i * .245
            for s in (-1, 1): cubuk((-9.95, -9 + s * 1.27, z_), (-6.05, -9 + s * 1.27, z_), .13, "AhsapAcik"); (not 2 < i < 7) and cubuk((-8 + s * 1.77, -10.45, z_ + .12), (-8 + s * 1.77, -7.55, z_ + .12), .13, "AhsapAcik")
        for s in (-1, 1): kutu((-8 + s * 1.78, -9, 1.95), (.06, 1.5, .95), "KahveKoyu"); [cubuk((-8 + s * 1.77, -9 + k * 1.1, 1.3), (-8 + s * 1.77, -9 + k * 1.1, 2.5), .16, "AhsapAcik") for k in (-1, 1)]
        kutu((-10.1, -9, 1.42), (.5, 1.7, .07), "Ahsap"); besik(dik(-9.9, -10.4, -6.1, -7.6), 2.72, .95, "KoyuKiremit_Cati", .45, kenar_renk="KahveKoyu", kal=.12)
        with yerel(0, 0, 0):  # kuzeybatıdaki beyaz dış merdiven
            for i in range(20): kutu((3 + i * .5, 11.2, .1 + i * .19), (.5, 1.3, .16), "Beyaz", uzak=i % 3 == 0)
            plaka(dik(12.9, 9.7, 17.5, 11.9), 3.65, 3.85, "Beyaz"); korkuluk([(2.8, 11.85), (12.9, 11.85)], 2.2, 1, "Beyaz", 2.5, 2); rampa(2.8, 11.2, 12.9, 11.2, 1.2, 0, 3.7, "Beyaz")
        # yol kenarındaki kule tabela: gri iki kanat, arasında kırmızı levhalar
        with yerel(-16.6, -17.4, 180):
            for y, h in ((-.95, 5.6), (.95, 6.4)): kutu((0, y, h / 2), (.45, .5, h), "GriKoyu", kati=True)
            kutu((0, 0, 5.4), (.3, 1.5, 1.3), "Antrasit"); [cubuk((.17, -.35 * s, 5.0), (.17, .35 * s, 5.85), .035, "BeyazKirli") for s in (-1, 1)]
            for i, m in enumerate(("ALFAM", "MAIN OFFICE", "ALFAM VISTA", "A BLOCK", "B BLOCK", "C BLOCK", "STUDIOS")): z = 4.3 - i * .56; h = .8 if not i else .46; kutu((.04, 0, z), (.3, 1.42, h), "Kirmizi"); [yazi(m, .04 + s * .16, 0, z, .36 if not i else .17, "Beyaz", 0 if s > 0 else 180, .02) for s in (-1, 1)]
        sacak(dik(6, 13.5, 19, 17.5), 2.6, .2, "Kirmizi"); kolonlar([(6.3, 13.8), (12.5, 13.8), (18.7, 13.8), (6.3, 17.2), (12.5, 17.2), (18.7, 17.2)], 0, 2.6, .16, "GriKoyu"); kutu((14, 2, z + 3.4), (.8, .8, 3), "BeyazKirli"); kutu((9, -9, z + 3), (.6, .6, 3), "Metal")


@bina("ALFAMTAS")
def _():  # kavşağın kuzeyindeki alçak taş tabela
    with yerel(-64.5, 216.5, -52): kutu((0, 0, .75), (.35, 3.6, 1.1), "Antrasit", kati=True); kutu((0, 0, .12), (.6, 4, .24), "Beton"); yazi("ALFAM", .2, .35, .92, .55, "Beyaz", 0, .04); yazi("Dormitories", .2, .35, .48, .26, "Beyaz", 0, .03); [cubuk((.2, -1.25, .5), (.2, -1.25 + .34 * math.cos(q), .82 + .3 * math.sin(q)), .025, "Beyaz") for q in (.2, .9, 1.57, 2.25, 2.95)]


@yurt("ALFAMSTUDIOS")
def _():  # tek kat, beyaz, kiremit çatı
    with eksen("ALFAMSTUDIOS"):
        P = dik(-8.7, -19.6, 8.7, 16.05); govde(P, kat=1, kat_h=3.3, duvar="Beyaz", cephe=cephe("ikili", ara=4.3, en=1.5, boy=1.2, den=1.1), parapet=0, cati=None); kirma(P, 3.3, 2.6, "Kiremit_Cati", .7)
        for y in (-10.4, 6.8): pencere(8.7, y, .1, 1.1, 2.2, "kapi", 0); pencere(-8.7, y, .1, 1.1, 2.2, "kapi", 180); klima(8.7, y + 3.9, 2.4, 0); klima(-8.7, y + 3.9, 2.4, 180)
        plaka(dik(8.7, -6, 11, 2), 0, .2, "Beton"); sacak(dik(8.7, -5, 11, 1), 2.6, .15, "BeyazKirli"); kolonlar([(10.8, -4.8), (10.8, .8)], 0, 2.6, .2); pencere(8.7, -1.78, .2, 1.9, 2.2, "camkapi", 0)


# ================================================================ Longson
def lambri(p, q, c, z, h, renk="GriAcik", ara=.3, kal=.035):
    """Yatay lambri derzleri: c düzenindeki pencerelerin arasında ince çizgiler."""
    Y = _Yuz(p, q); kn = Y.L - 2 * c["bos"]; say = c["say"] or int((kn - c["en"]) / c["ara"] + 1.001 if kn >= c["en"] else 0); bas = Y.L / 2 - (say - 1) * c["ara"] / 2; za, zb = z + c["den"] - .6, z + c["den"] + c["boy"]
    for i in range(1, int(h / ara)):
        y = z + i * ara; t = 0.0
        if za < y < zb:
            for j in range(say): a = bas + j * c["ara"] - c["en"] / 2; Y.dort(K._S["L0"], renk, t, a, y, y + kal, .012); t = a + c["en"]
        Y.dort(K._S["L0"], renk, t, Y.L, y, y + kal, .012)


def longson(P, catilar, kenar=None):
    """Alt iki kat canlı turuncu, üst kat beyaz yatay lambri, geniş saçaklı koyu kırma çatı; pencere altında aynı çerçevede koyu dilimli panjur. Cephede dış ünite yok."""
    c = cephe("ikili", ara=3.35, en=1.3, boy=1.35, den=1.05, denizlik=False); e = dict(cephe=c, kenar=kenar or {}, parapet=0, cati=None, kat_h=3.0, panjur=(.6, "Beyaz", 6), pervaz=(.06, "Beyaz"))
    govde(P, kat=2, duvar="TuruncuKil", **e); govde(P, kat=1, taban=6, duvar="Beyaz", **e); kusak(P, 5.93, 6.1, "Gri", .06); kusak(P, 0, .25, "GriKoyu", .04)
    C = list(zip(P, P[1:] + P[:1])); [lambri(a, b, (kenar or {}).get(i, c), 6, 3.0) for i, (a, b) in enumerate(C)]
    for a, b in C:   # oluk ve inişleri
        L = math.dist(a, b); [boru_inis(a, b, s, 8.95, .1) for s in ([1.0, L - 1.0] if L > 24 else [1.0] if L > 12 else [])]
    for i, q in enumerate(catilar): kirma(q, 9.0 + (.35 if i == 0 else 0), 2.4, "KoyuKiremit_Cati", .9)
    for i, q in enumerate(catilar): x, y = np.mean(q, 0); kutu((x + 2.5, y + 1, 11.1), (1.1, 1.1, 1), "GriKoyu", uzak=False)


def cadir(x0, y0, x1, y1, ad=None):
    """Kafe önündeki camlı, beyaz örtülü teras."""
    plaka(dik(x0, y0, x1, y1), 2.7, 2.95, "Beyaz"); kirma(dik(x0 + .4, y0 + .4, x1 - .4, y1 - .4), 3.06, 1.0, "Beyaz", .3); camcephe(dik(x0, y0, x1, y1), 0, 2.7, "camduvar", 2.4, 3, acik=False)
    if ad: tabela((x0, y1), (x0, y0), (y1 - y0) / 2, 3.2, 5, .9, "Bordo", ad, "Beyaz", .5, .25)


@yurt("LONGSONDORM1", duvar_klima=False)
def _():
    with eksen("LONGSONDORM", 0):
        P = [(2.6, -32.8), (20.3, -32.9), (20.3, 33.4), (-24.2, 33.5), (-24.2, 15.8), (2.6, 15.8)]; longson(P, [dik(2.6, 15.8, 20.3, 33.4), dik(2.6, -32.8, 20.3, 15.6), dik(-24.2, 15.8, 2.4, 33.4)], {3: cephe("ikili", ara=5, en=1.3, boy=1.35, den=1.05, say=2, denizlik=False)})
        pencere(-8, 15.8, .1, 2, 2.3, "camkapi", 270); sacak(dik(-10, 13.4, -6, 15.8), 2.7, .2, "Beyaz"); pencere(2.6, -10, .1, 2, 2.3, "camkapi", 180); sacak(dik(.2, -12, 2.6, -8), 2.7, .2, "Beyaz"); cadir(-35.5, 14, -24.9, 33, "STERK CAFE")


@yurt("LONGSONDORM3", duvar_klima=False)
def _():
    with eksen("LONGSONDORM", 2):
        P = [(-26.2, -26.1), (17.3, -26.2), (17.3, 45.4), (.2, 45.5), (.2, -6.3), (-26.2, -6.2)]; longson(P, [dik(.2, -26.2, 17.3, -6.3), dik(.2, -6.1, 17.3, 45.4), dik(-26.2, -26.1, 0, -6.2)], {5: cephe("ikili", ara=5, en=1.3, boy=1.35, den=1.05, say=2, denizlik=False)})
        pencere(-8, -6.2, .1, 2, 2.3, "camkapi", 90); sacak(dik(-10, -6.2, -6, -3.8), 2.7, .2, "Beyaz"); pencere(.2, 20, .1, 2, 2.3, "camkapi", 180); sacak(dik(-2.2, 18, .2, 22), 2.7, .2, "Beyaz"); cadir(-35, -24, -26.9, -9)


def kemer(x, y0, y1, z0, yuk, ust, der, renk, n=12, uzak_n=4):
    """x düzleminde (dışı -x) y0..y1 arası yay kemerli alın: z0 üzengi, yuk yay yüksekliği, ust düz üst kot, der kalınlık."""
    for M, m in ((K._S["L0"], n), (K._S["L1"], uzak_n)):
        w = (y1 - y0) / 2; R = (w * w + yuk * yuk) / (2 * yuk); Z = lambda y: z0 + yuk - R + math.sqrt(max(R * R - (y - y0 - w) ** 2, 0)); g = lambda a, y, z: (*K._g((a, y)), K._z(z)); s = [(.4, .7)] * 4
        for i in range(m):
            a, b = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m; za, zb = Z(a), Z(b)
            K._dortgen(M, renk, [g(x, b, zb), g(x, a, za), g(x, a, ust), g(x, b, ust)], s); K._dortgen(M, renk, [g(x + der, a, za), g(x + der, b, zb), g(x + der, b, ust), g(x + der, a, ust)], s)
            K._dortgen(M, renk, [g(x, a, za), g(x, b, zb), g(x + der, b, zb), g(x + der, a, za)], [(.4, .3)] * 4)


def kemer(x, y0, y1, z0, yuk, ust, der, renk, n=12, uzak_n=4):
    """x düzleminde (dışı -x) y0..y1 arası yay kemerli alın: z0 üzengi, yuk yay yüksekliği, ust düz üst kot, der kalınlık."""
    for M, m in ((K._S["L0"], n), (K._S["L1"], uzak_n)):
        w = (y1 - y0) / 2; R = (w * w + yuk * yuk) / (2 * yuk); Z = lambda y: z0 + yuk - R + math.sqrt(max(R * R - (y - y0 - w) ** 2, 0)); g = lambda a, y, z: (*K._g((a, y)), K._z(z)); s = [(.4, .7)] * 4
        for i in range(m):
            a, b = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m; za, zb = Z(a), Z(b)
            K._dortgen(M, renk, [g(x, b, zb), g(x, a, za), g(x, a, ust), g(x, b, ust)], s); K._dortgen(M, renk, [g(x + der, a, za), g(x + der, b, zb), g(x + der, b, ust), g(x + der, a, ust)], s)
            K._dortgen(M, renk, [g(x, a, za), g(x, b, zb), g(x + der, b, zb), g(x + der, a, za)], [(.4, .3)] * 4)


def kemer(x, y0, y1, z0, yuk, ust, der, renk, n=12, uzak_n=4):
    """x düzleminde (dışı -x) y0..y1 arası yay kemerli alın: z0 üzengi, yuk yay yüksekliği, ust düz üst kot, der kalınlık."""
    for M, m in ((K._S["L0"], n), (K._S["L1"], uzak_n)):
        w = (y1 - y0) / 2; R = (w * w + yuk * yuk) / (2 * yuk); Z = lambda y: z0 + yuk - R + math.sqrt(max(R * R - (y - y0 - w) ** 2, 0)); g = lambda a, y, z: (*K._g((a, y)), K._z(z)); s = [(.4, .7)] * 4
        for i in range(m):
            a, b = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m; za, zb = Z(a), Z(b)
            K._dortgen(M, renk, [g(x, b, zb), g(x, a, za), g(x, a, ust), g(x, b, ust)], s); K._dortgen(M, renk, [g(x + der, a, za), g(x + der, b, zb), g(x + der, b, ust), g(x + der, a, ust)], s)
            K._dortgen(M, renk, [g(x, a, za), g(x, b, zb), g(x + der, b, zb), g(x + der, a, za)], [(.4, .3)] * 4)


def kemer(x, y0, y1, z0, yuk, ust, der, renk, n=12, uzak_n=4):
    """x düzleminde (dışı -x) y0..y1 arası yay kemerli alın: z0 üzengi, yuk yay yüksekliği, ust düz üst kot, der kalınlık."""
    for M, m in ((K._S["L0"], n), (K._S["L1"], uzak_n)):
        w = (y1 - y0) / 2; R = (w * w + yuk * yuk) / (2 * yuk); Z = lambda y: z0 + yuk - R + math.sqrt(max(R * R - (y - y0 - w) ** 2, 0)); g = lambda a, y, z: (*K._g((a, y)), K._z(z)); s = [(.4, .7)] * 4
        for i in range(m):
            a, b = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m; za, zb = Z(a), Z(b)
            K._dortgen(M, renk, [g(x, b, zb), g(x, a, za), g(x, a, ust), g(x, b, ust)], s); K._dortgen(M, renk, [g(x + der, a, za), g(x + der, b, zb), g(x + der, b, ust), g(x + der, a, ust)], s)
            K._dortgen(M, renk, [g(x, a, za), g(x, b, zb), g(x + der, b, zb), g(x + der, a, za)], [(.4, .3)] * 4)


def kemer(x, y0, y1, z0, yuk, ust, der, renk, n=12, uzak_n=4):
    """x düzleminde (dışı -x) y0..y1 arası yay kemerli alın: z0 üzengi, yuk yay yüksekliği, ust düz üst kot, der kalınlık."""
    for M, m in ((K._S["L0"], n), (K._S["L1"], uzak_n)):
        w = (y1 - y0) / 2; R = (w * w + yuk * yuk) / (2 * yuk); Z = lambda y: z0 + yuk - R + math.sqrt(max(R * R - (y - y0 - w) ** 2, 0)); g = lambda a, y, z: (*K._g((a, y)), K._z(z)); s = [(.4, .7)] * 4
        for i in range(m):
            a, b = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m; za, zb = Z(a), Z(b)
            K._dortgen(M, renk, [g(x, b, zb), g(x, a, za), g(x, a, ust), g(x, b, ust)], s); K._dortgen(M, renk, [g(x + der, a, za), g(x + der, b, zb), g(x + der, b, ust), g(x + der, a, ust)], s)
            K._dortgen(M, renk, [g(x, a, za), g(x, b, zb), g(x + der, b, zb), g(x + der, a, za)], [(.4, .3)] * 4)


def kemer(x, y0, y1, z0, yuk, ust, der, renk, n=12, uzak_n=4):
    """x düzleminde (dışı -x) y0..y1 arası yay kemerli alın: z0 üzengi, yuk yay yüksekliği, ust düz üst kot, der kalınlık."""
    for M, m in ((K._S["L0"], n), (K._S["L1"], uzak_n)):
        w = (y1 - y0) / 2; R = (w * w + yuk * yuk) / (2 * yuk); Z = lambda y: z0 + yuk - R + math.sqrt(max(R * R - (y - y0 - w) ** 2, 0)); g = lambda a, y, z: (*K._g((a, y)), K._z(z)); s = [(.4, .7)] * 4
        for i in range(m):
            a, b = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m; za, zb = Z(a), Z(b)
            K._dortgen(M, renk, [g(x, b, zb), g(x, a, za), g(x, a, ust), g(x, b, ust)], s); K._dortgen(M, renk, [g(x + der, a, za), g(x + der, b, zb), g(x + der, b, ust), g(x + der, a, ust)], s)
            K._dortgen(M, renk, [g(x, a, za), g(x, b, zb), g(x + der, b, zb), g(x + der, a, za)], [(.4, .3)] * 4)


@yurt("LONGSONDORM2", duvar_klima=False)
def _():  # orta bina: iki kat yüksekliğinde, önünde kemerli ve kolonlu giriş saçağı
    with eksen("LONGSONDORM", 1):
        r = "TuruncuKil"; P = dik(-7.1, -9.2, 31.4, 7.2); c = cephe("ikili", ara=4.2, en=1.3, boy=1.45, den=1.05, denizlik=False); u = cephe("kucuk", ara=4.2, en=1.1, boy=1.0, den=.8, denizlik=False); govde(P, kat=2, kat_h=2.9, duvar=r, cephe=c, kenar={3: None}, parapet=0, cati=None, panjur=(.6, "Beyaz", 6), pervaz=(.06, "Beyaz")); kutle(P, 1, 2.6, taban=5.8, duvar="Beyaz", cephe=u, kenar={3: None}, parapet=0, cati=None)
        kusak(P, 5.7, 5.9, "Gri", .06, False); kirma(P, 8.4, 2.4, "KoyuKiremit_Cati", 1.0); kusak(P, 0, .3, "GriKoyu", .05, False); C = list(zip(P, P[1:] + P[:1])); [lambri(a, b, dict(u, den=1.4, say=0) if i == 3 else dict(u, den=1.4), 5.8, 2.6) for i, (a, b) in enumerate(C)]; [boru_inis((-7.1, 7.2), (-7.1, -9.2), s, 8.3) for s in (.4, 16.0)]
        plaka(dik(-14.6, -6.6, -7.1, 5), 0, .48, "BejTas", kati=True); merdiven(-14.6, -.8, 11.6, 3, 180, renk="BejTas"); kutle(dik(-9.6, -5, -7, 3.4), 1, 7.4, duvar=r, cephe=None, parapet=0, cati=None)
        # kolonlar: derzli turuncu gövde, beyaz başlık, saçağa uzanan çapraz destekler
        on, ar = [(-13.2, -5.2), (-13.2, 3.6)], [(-10.2, -5.4), (-10.2, 3.8)]
        for (x, y), w in [(q, 1.15) for q in on] + [(q, .9) for q in ar]:
            kolonlar([(x, y)], .48, 4.6, w, r); kutu((x, y, 4.66), (w + .16, w + .16, .13), "Beyaz", uzak=w > 1); [kutu((x, y, z), (w + .012, w + .012, .035), "TuruncuKoyu", uzak=False) for z in (np.arange(1.15, 4.4, .68) if w > 1 else ())]
        kolonlar(on, 4.6, 7.4, .85, "Beyaz"); [kutu((x, y, 6), (.6, .6, 2.8), "Beyaz", uzak=False) for x, y in ar]
        kemer(-13.45, -4.8, 3.2, 4.72, 1.05, 7.5, .5, "Beyaz")
        for s, y in ((-1, -5.2), (1, 3.6)):   # yan kemerler ve destekler
            with yerel(-11.7, y, 90 if s < 0 else -90): kemer(-.22, -1.15, 1.15, 4.72, .5, 7.5, .4, "Beyaz", 6, 1)
            for a, b in (((-13.2, y, 5.5), (-13.2, y + s * 1.7, 7.2)), ((-13.4, y, 5.5), (-14.9, y, 7.2)), ((-10.2, y, 5.5), (-10.2, y + s * 1.7, 7.2))): cubuk(a, b, .13, "Beyaz")
        kirma(dik(-14.2, -6.8, -6, 5.2), 7.6, 1.3, "KoyuKiremit_Cati", 1.1, kenar_renk="Krem"); S_ = genislet(dik(-14.2, -6.8, -6, 5.2), 1.1); [serit(S_[i], S_[(i + 1) % 4], 6.98, 7.42, "KahveKoyu", .05) for i in (3, 0, 2)]; [K._dortgen(K._S["L0"], "BejTas", [(*K._g((x_, y_)), K._z(z_)) for x_, y_, z_ in ((-15.25, y + .03, 7.0), (-13.3, y + .03, 7.0), (-13.3, y, 7.0), (-15.25, y, 7.0))], [(.5, .5)] * 4) for y in np.arange(-7.4, 6, .5)]
        tabela((-13.46, 3), (-13.46, -4.6), 3.8, 6.28, 4.0, 1.3, "BeyazKirli", None, cik=.12); yazi("LONGSON", -13.6, -.55, 6.62, .54, "Turkuaz", 180, .03); yazi("(EU)", -13.6, -2.25, 6.65, .22, "Turkuaz", 180, .03); yazi("2005", -13.6, -.8, 6.2, .16, "GriOrta", 180, .03); yazi("ENTERPRISES LTD", -13.6, -.8, 5.88, .28, "Gri", 180, .03)
        # beyaz yay çerçeveli kapı, iki yanında fener; kolonda "B" rozeti
        pencere(-9.6, -.8, .48, 2.4, 2.6, "camkapi", 180, None); [kutu((-9.72, -.8 + s * 1.38, 1.85), (.26, .3, 2.75), "Beyaz", uzak=False) for s in (-1, 1)]; [kutu((-9.68, -.8 + s * 1.78, 1.85), (.18, .14, 2.75), "Beyaz", uzak=False) for s in (-1, 1)]; kemer(-9.86, -2.33, .73, 3.05, .42, 3.72, .28, "Beyaz", 8, 1); kutu((-9.7, -.8, 3.74), (.36, 3.4, .1), "Beyaz", uzak=False)
        [(kutu((-9.75, -.8 + s * 2.6, 3.1), (.2, .2, .42), "KahveKoyu", uzak=False), kutu((-9.78, -.8 + s * 2.6, 3.08), (.2, .12, .26), "SariAcik", uzak=False)) for s in (-1, 1)]
        yuvarlak((-13.78, 4.2), (-13.78, 3), .6, 3.2, .36, "Beyaz", .02, 14); yazi("B", -13.8, 3.6, 3.2, .34, "Turkuaz", 180, .02)


@bina("LONGSONHAVUZ")
def _():  # Longson'un önündeki kademeli fıskiye: pembe granit gövde, siyah granit kenar, turkuaz mozaik
    with yerel(-337.6, 225.6, 0):
        def tekne(P, I, h, su):
            g = K._g
            for M in (K._S["L0"], K._S["L1"]):
                n = len(P)
                for i in range(n):
                    a, b, c, d = P[i], P[(i + 1) % n], I[i], I[(i + 1) % n]
                    K._dortgen(M, "PanelKahve", [(*g(a), 0), (*g(b), 0), (*g(b), h), (*g(a), h)]); K._dortgen(M, "Siyah", [(*g(a), h), (*g(b), h), (*g(d), h), (*g(c), h)], [(.5, .9)] * 4)
                    if M is K._S["L0"]: K._dortgen(M, "MaviAcik", [(*g(d), su - .1), (*g(c), su - .1), (*g(c), h), (*g(d), h)])
                K._kapak(M, "Su", [g(p) for p in I], su)
        tekne(cokgen(0, 0, 1.95, 18), cokgen(0, 0, 1.6, 18), 1.0, .88)
        for a0, a1, r, h in ((150, 330, 3.1, .72), (-15, 60, 2.95, .58)):   # ortadaki yüksek havuza yaslanan iki alçak kademe
            n = 9 if a1 - a0 > 100 else 5; D_, E_ = yay(0, 0, r, a0, a1, n), yay(0, 0, 1.9, a1, a0, n); tekne(D_ + E_, yay(0, 0, r - .3, a0 + 7, a1 - 7, n) + yay(0, 0, 1.96, a1 - 7, a0 + 7, n), h, h - .14)
        carpisma_kutu((0, 0, .36), (4.4, 4.4, .72)); carpisma_kutu((0, 0, .36), (4.4, 4.4, .72), 45)
        silindir(0, 0, .85, 1.5, .05, "BeyazKirli", n=6); silindir(0, 0, 1.5, 1.56, .11, "BeyazKirli", n=6)
        for t, r in [(40 * i, 1.0) for i in range(9)] + [(180 + 30 * i, 2.45) for i in range(5)]: x, y = r * math.cos(math.radians(t)), r * math.sin(math.radians(t)); silindir(x, y, .55 if r > 2 else .85, .82 if r > 2 else 1.08, .035, "BeyazKirli", n=5, uzak=False)


@yurt("DORMSHOPS")
def _():  # Longson'un güney ucundaki tek katlı dükkan sırası
    with eksen("w977424041"):
        P = osm("w977424041")
        with yerel(*np.mean(P, 0)): dukkan_sirasi()


def dukkan_sirasi():
        govde(dik(-21.1, -4.88, 8, 4.88), klima=.3, kat=1, kat_h=3.3, duvar="Kil", cephe=cephe("vitrin", ara=3.6, en=3.0, boy=2.3, den=.25), kenar={2: None}, parapet=0, cati=None); govde(dik(8, -4.88, 21.1, 4.88), kat=1, kat_h=3.1, duvar="Beyaz", cephe=cephe("ikili", ara=3.2, en=1.6, boy=1.4, den=.9), parapet=0, cati=None)
        kirma(dik(-21.1, -4.88, 8, 4.88), 3.3, 1.5, "KoyuKiremit_Cati", .8); besik(dik(8.1, -4.88, 21.1, 4.88), 3.1, 1.3, "Kiremit_Cati", .5); [tabela((-21.1, -5.7), (8, -5.7), s, 3.2, 4.6, .7, r, m) for s, r, m in ((5.2, "Siyah", "ESPRESSO"), (14.5, "Kiremit", "PANELLA FOOD & CAFE"))]


def takim_masa(x, y, renk, don=0):
    """Oturağı ayağına bağlı beyaz masa, renkli demir ayak."""
    with yerel(x, y, don):
        kutu((0, 0, .74), (1.25, .75, .05), "Beyaz"); [kutu((s * .4, 0, .37), (.07, .07, .72), renk, uzak=False) for s in (-1, 1)]; kutu((0, 0, .3), (1.5, .06, .06), renk, uzak=False)
        for a in (-1, 1):
            for b in (-1, 1): kutu((a * .42, b * .72, .44), (.36, .34, .05), "Beyaz"); kutu((a * .42, b * .92, .7), (.36, .04, .3), "Beyaz", uzak=False); kutu((a * .42, b * .5, .25), (.05, .6, .05), renk, uzak=False)
        carpisma_kutu((0, 0, .4), (1.3, .8, .8))


@yurt("FANATIC")
def _():  # Tria Sport Cafe: boydan boya kırmızı tabela, önü açık camlı büfe, basamaklı ahşap sundurma, yanında beyaz soğuk hava kasası
    with eksen("FANATIC"):
        on = cephe("vitrin", ara=2.7, en=2.5, boy=2.35, den=.12, bos=.1, denizlik=False); govde(dik(-2, -6.2, 19.2, 4.1), klima=.3, kat=1, kat_h=3.1, duvar="BeyazKirli", cephe=cephe("dar", ara=4.2, en=2.2, boy=1.1, den=1.2), kenar={0: on}, parapet=0, cati=None); kutle(dik(-12.8, -6.2, -2, 4.1), 1, 3.1, duvar="KahveKoyu", cephe=on, parapet=0, cati=None)
        besik(dik(-12.8, -6.2, 19.2, 4.1), 3.1, 1.0, "Antrasit", .5, kenar_renk="GriKoyu", kal=.3); plaka(dik(-12.8, -10.2, 9.6, -6.2), 0, .5, "Kahve", ust="Ahsap", kati=True); kolonlar([(x, -9.8) for x in (-12.4, -7, -1.6, 3.8, 9.2)], .5, 3.1, .16, "KahveKoyu"); plaka(dik(-13, -10.4, 9.8, -6), 3.1, 3.25, "GriKoyu")
        tabela((-13, -10.4), (9.8, -10.4), 11.4, 3.55, 22.8, 1.2, "Kirmizi", "TRIA SPORT CAFE", "Beyaz", .8, .16); [tabela((-13, -10.58), (9.8, -10.58), s, 3.55, 2.7, .9, "Beyaz", "TRIA", "Kirmizi", .5, .05) for s in (3.0, 20.6)]
        korkuluk([(-12.6, -10.0), (-1.2, -10.0)], .5, .9, "KahveKoyu", 1.6, 4); korkuluk([(-12.6, -10.0), (-12.6, -6.4)], .5, .9, "KahveKoyu", 1.6, 4); merdiven(4.2, -10.2, 10, 3, 270, yuk=.165, renk="Kahve")
        for x in (-10.5, -7.6, -4.4): silindir(x, -8.2, .5, 1.22, .42, "KahveKoyu", n=10); [kutu((x + .75 * math.cos(q), -8.2 + .75 * math.sin(q), .95), (.38, .38, .06), "GriKoyu", uzak=False) for q in (.5, 2.4, 4.2)]
        kutu((12.6, -8.6, 1.4), (4.6, 2.3, 2.8), "Beyaz", kati=True); kutu((12.6, -9.77, 2.45), (4.4, .04, .5), "MaviAcik"); yazi("TRIA SPORT CAFE", 12.6, -9.8, 2.45, .28, "Lacivert", 270); kutu((9.9, -9.9, 4.6), (.35, .2, .3), "Metal")
        for i, (x, y) in enumerate(((-11, -14), (-7, -15), (-3, -13.8), (-9, -18), (-4.6, -18.4), (.2, -17))): takim_masa(x, y, ("Mavi", "Kirmizi", "Sari")[i % 3], (8, -14, 20, 0, 12, -8)[i])


# ================================================================ DAÜ 2
def testere(a, b, n, der):
    """a'dan b'ye testere dişi hat (dışı sağda): eğik pencereli yüz + kısa dönüş."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / n; u = d / np.linalg.norm(d); m = np.array([-u[1], u[0]]) * der; r = []
    for i in range(n): r += [tuple(a + d * i), tuple(a + d * (i + 1) + m)]
    return r + [tuple(b)]


@yurt("DAU2", duvar_klima=False)
def _():  # 4 kat, üçgen plan; ortası makaslı yeşil sac örtülü avlu. Dayanak: DAÜ yurtlar sayfası, 2023-24 broşürü, Şubat 2021 master planı
    with eksen("DAU2"):
        KH = 3.25; z = 4 * KH; ust = z + .8; D = testere((15.9, -35.5), (49, 21.7), 14, 1.9); U = testere((45.8, 27.2), (-35.9, 27.2), 17, 1.9); A0, A1, C0, C1, C2, C3, B0, B1 = [(-47.7, 15.5), (-12.9, 15.5), (-7.6, 6.2), (-7.7, -1.2), (-3.9, -7.8), (2.5, -11.5), (9.6, -23.9), (.5, -39.6)]; avlu = [(-4, 17.5), (15, -18.5), (36, 17.5)]
        # ön cephe A1'den B0'a tek doğru; ortasında 10,6 m geniş, 4 m derin giriş girintisi
        s0, s1 = 15.6, 26.2; R0, R3 = ara_nokta(A1, B0, s0), ara_nokta(A1, B0, s1); R1, R2 = otele(R0, R3, -4.0); P = D + U + [A0, A1, R0, R1, R2, R3, B0, B1]; n0 = len(D) + len(U); mv = "BuzMavi"
        c = cephe("ikili", ara=2.7, en=1.3, boy=1.25, den=1.0, denizlik=False); cam = cephe("dortlu", ara=1.47, en=1.45, boy=2.05, den=.6, say=7, bos=.1, gir=.1, denizlik=False)
        govde(P, klima=.22, kat=4, kat_h=KH, duvar="Krem", cephe=c, kenar={n0 + 2: None, n0 + 4: None, n0 + 3: [None, cam], len(D) - 1: None, n0 - 1: cephe("ikili", ara=4, en=1.3, boy=1.25, den=1)}, silme=("Beyaz", 1.25, .07), bant=("Beyaz", 1.45, .09), parapet=.8, esya=False)
        # öne çıkan beyaz bantlar: üst kat tümüyle önde, altta iki parapet kuşağı; pencereler gölgede geride kalır
        der = .5
        for p, q in ((A0, A1), (A1, R0), (R3, B0), (B0, B1)):
            p1, q1 = otele(p, q, der); govde([p, p1, q1, q], kat=1, kat_h=KH + .3, taban=3 * KH - .3, duvar="Beyaz", cephe=dict(c, den=1.3), kenar={0: None, 2: None, 3: None}, parapet=.8, tavan=True, esya=False)
            serit(p, q, 2 * KH - .4, 2 * KH + .82, "Beyaz", der); serit(p, q, KH - .35, KH + .6, "Beyaz", der); serit(p, q, 3 * KH - .42, 3 * KH - .3, "BeyazKirli", der + .06, False)
        for a, b in ((R0, R1), (R2, R3)): serit(a, b, 0, ust, "Beyaz", .03)
        serit(R1, R2, 3.3, KH + .5, "Beyaz", .05); [serit(R1, R2, k * KH - .5, k * KH + .5, "Beyaz", .12) for k in (2, 3)]
        def kolon(p, q, s, zu=ust, dis=.42, r=.48): m = ara_nokta(*otele(p, q, dis), s); silindir(*m, 0, zu, r, mv, n=14, kati=True, uzak=False); yalniz_uzak(lambda: kutu((*m, zu / 2), (r * 1.7, r * 1.7, zu), mv, don=dik_yon(p, q)))
        kolon(A1, B0, .25, dis=.5); kolon(A1, B0, 9.15); kolon(A1, B0, s0 - .1, ust + .15, .5, .56); kolon(A1, B0, s1 + .1, ust + .15, .5, .56); kolon(A1, B0, s1 + 8.25); kolon(A1, B0, 45.2, dis=.5); [kolon(A0, A1, s) for s in (2.55, 18.75, 26.85)]; kolon(B0, B1, 9.07)
        for p, q, s in ((A1, R0, 2.4), (A1, R0, 7.8), (R3, B0, 4.2), (R3, B0, 12.3), (A0, A1, 22.8)): K_ = ara_nokta(*otele(p, q, der), s); klima(*K_, 2 * KH + .2, dik_yon(p, q))
        g0, g1 = B1, D[0]; L = math.dist(g0, g1); [serit(ara_nokta(g0, g1, s - .03), ara_nokta(g0, g1, s + .03), 0, ust, "GriAcik", .02, False) for s in np.arange(2.6, L - 1, 2.6)]; yuvarlak(g0, g1, L * .3, z - 1.2, .7, "GriAcik", .11, 14)
        # giriş: buz mavisi alçak kütle, kavisli geniş saçak, beyaz kabartma harfler
        p, q = C1, C2; L = math.dist(p, q); yn = dik_yon(p, q); kutle([C0, C1, C2, C3, *(ara_nokta(*otele(A1, B0, -.3), s) for s in (31.1, 10.7))], 1, 3.3, duvar=mv, cephe=None, parapet=0, cati="DuzCati", esya=False)
        with yerel(*ara_nokta(p, q, L / 2), yn):
            pl = [(-3.75, -10), (-1.5, -9.9), (1.4, -8.7), (3.6, -6.5), (5.2, -3.5), (5.9, 0), (5.2, 3.5), (3.6, 6.5), (1.4, 8.7), (-1.5, 9.9), (-3.75, 10)]; plaka(pl, 3.2, 4.4, mv, ust="BeyazKirli"); plaka(genislet(pl, .07), 4.28, 4.42, "BeyazKirli", uzak=False); plaka([(0, -11), (5, -10), (8.5, -6), (9.8, 0), (8.5, 6), (5, 10), (0, 11)], 0, .16, "Beton", ust="BejTas", kati=True); plaka([(0, -10), (4.6, -9.2), (7.9, -5.5), (9.1, 0), (7.9, 5.5), (4.6, 9.2), (0, 10)], .16, .32, "Beton", ust="BejTas", kati=True)
            kolonlar([(4.6, -4.2), (4.6, 4.2), (1.0, -8.3), (1.0, 8.3)], .32, 3.2, .85, mv, yuvarlak=True); kutu((.35, -1.65, 1.9), (.7, .5, 2.6), mv, uzak=False); kutu((.35, 1.65, 1.9), (.7, .5, 2.6), mv, uzak=False)
            for y in (-3.1, 3.1): pencere(.02, y, .35, 1.7, 2.3, "dortlu", 0)
            pencere(.02, 0, .32, 2.4, 2.6, "camkapi", 0); [(silindir(1.1, y, .32, .62, .16, "Kiremit", n=8, r2=.22, uzak=False), kutu((1.1, y, .86), (.3, .3, .5), "YesilAcik", don=30, uzak=False)) for y in (-2, 2, -4.6, 4.6)]
            M_ = "DAÜ ÖĞRENCİ YURDU 2"; a = -4.4
            for h in M_:   # harfler saçağın kavisini izler
                b = .78 if h in "DAÜ2" and (a < -2.4 or h == "2") else .56
                if h != " ": j = next(k for k in range(len(pl) - 1) if pl[k][1] <= a <= pl[k + 1][1] and pl[k][0] > -2); (u0, v0), (u1, v1) = pl[j], pl[j + 1]; t = (a - v0) / (v1 - v0); kutu_harf(h, u0 + (u1 - u0) * t, a, 3.8 + (.06 if h in "ÖĞÜİ" else 0), b * (1.2 if h in "ÖĞÜİ" else 1), "Beyaz", "GriOrta", dik_yon((u0, v0), (u1, v1)), .16, .018, font="arialbd.ttf")
                a += .72 if b > .6 else .53 if h != " " else .5
            x_, y_ = 4.15, -5.45; al = dik_yon(pl[3], pl[4])
            with yerel(x_ + .02, y_, al): [yuvarlak((0, -1), (0, 1), 1, 3.8, r, rk, o, 6) for r, rk, o in ((.5, "GriKoyu", .06), (.36, "BeyazKirli", .075), (.2, "GriKoyu", .09))]
        # avlunun üstündeki yeşil oluklu sac örtü: altında kırmızı makaslar
        Q = genislet(avlu, 1.8); a, b, d = Q; w = [ara_nokta(*otele(R1, R2, .3), s) for s in (.15, 10.45)]; u = np.subtract(b, a) / math.dist(a, b); iz = lambda p: tuple(np.array(a) + u * ((np.array(p) - a) @ u)); O = [a, iz(w[0]), w[0], w[1], iz(w[1]), b, d]; zb = z + 1.5; zt = z + 2.75; plaka(O, zb, zt, "CatiYesil", kati=True); tp = tuple(np.mean(avlu, 0)); n_ = len(O)
        for i in range(n_): yuzey([(*O[i], zt), (*O[(i + 1) % n_], zt), (*tp, zt + 1.5)], "CatiYesil")
        for i in (1, 2, 3, 0, 4, 5, 6):
            p, q = O[i], O[(i + 1) % n_]; L = math.dist(p, q); on = i in (0, 1, 2, 3, 4); m = max(1, round(L / 1.25)); [serit(ara_nokta(p, q, s), ara_nokta(p, q, s + .09), zb, zt, "Yesil", .02, False) for s in np.arange(.2, L - .2, .5 if on else 1.4)]; p_, q_ = otele(p, q, -.12)
            serit(p, q, zt - .02, zt + .1, "TuruncuKoyu", .05, False); cubuk((*p_, zb - .06), (*q_, zb - .06), .07, "TuruncuKoyu"); cubuk((*p_, z + .92), (*q_, z + .92), .06, "TuruncuKoyu")
            for j in range(m): e0, e1 = ara_nokta(p_, q_, L * j / m + .01), ara_nokta(p_, q_, L * (j + 1) / m - .01); cubuk((*e0, z + .92 if j % 2 else zb - .06), (*e1, zb - .06 if j % 2 else z + .92), .045, "TuruncuKoyu")
        [cubuk((*ara_nokta(a, d, s), zt + .06), (*tp, zt + 1.53), .05, "Yesil") for s in np.arange(2, math.dist(a, d), 4)]
        with yerel(*np.add(tp, (0, 4)), 0, zt + .9): kutu((0, 0, .6), (4.5, 2.6, 1.6), "BeyazKirli"); [silindir(x, 0, 1.4, 2.7, .55, "Beyaz", n=10, uzak=False) for x in (-1.2, 1.2)]
        [gunesler(*xs, y, m, z) for xs, y, m in (((-44, -10), 24.2, 9), ((-44, -16), 19.2, 8))]
        # güneybatı kanadının ucundaki açık beton çerçeve
        p, q = B0, B1; L = math.dist(p, q); o = otele(p, q, 4.2); A, B, c0, c1 = ara_nokta(*o, L - .5), ara_nokta(*o, L - 6.2), ara_nokta(p, q, L - .5), ara_nokta(p, q, L - 6.2); kolonlar([A, B], 0, z + .7, .8, mv, yuvarlak=True)
        def kiris(a, b, h, w=.3, t_=.75): a_, b_ = otele(a, b, w / 2); c_, d_ = otele(a, b, -w / 2); plaka([a_, b_, d_, c_], h - t_, h, "BeyazKirli")
        for h in (KH, 2 * KH + .4, z + .4): kiris(A, c0, h); kiris(B, c1, h); kiris(A, B, h)
        kiris(A, c1, z + .38, .26, .6); kiris(B, c0, 2 * KH + .38, .26, .6)
        dau2_kule(KH, z)


def dau2_kule(KH, z):
    """Kuzey kanadın önündeki açık merdiven kulesi: buz mavisi iki beton ayak, arasında beyaz merdiven kolları, eğimli tepe, yuvarlak amblem."""
    x0, x1, y0, y1 = -38, -32.4, 10.7, 15.4; mv = "BuzMavi"; a, b = x0 + 1.15, x1 - 1.75; h0, h1 = z + 2.2, z + 3.7
    kutu(((x0 + a) / 2, y0 + .2, h0 / 2 - .2), (a - x0, .4, h0 + .4), mv, kati=True); kutu(((b + x1) / 2, y0 + .2, h1 / 2 - .2), (x1 - b, .4, h1 + .4), mv, kati=True); plaka(dik(x0 - .25, y0 - .1, a, y0 + .4), h0 - .55, h0, mv, uzak=False)
    kutu(((a + b) / 2, y0 + .2, 1.15), (b - a, .36, 3.1), mv, kati=True); [kutu(((a + b) / 2, y0 + .02, 2.25), (b - a - .3, .06, .3), "GriKoyu", uzak=False)]
    w = b - a; q = [(a, y0, h0 - .55), (b, y0, h1 - .75), (b, y0, h1), (a, y0, h0)]; yuzey(q, mv); yuzey([(x, y + .4, zz) for x, y, zz in q[::-1]], mv, uzak=False); yuzey([(a, y0, h0), (b, y0, h1), (b, y0 + .4, h1), (a, y0 + .4, h0)], mv); yuzey([(b, y0, h1 - .75), (a, y0, h0 - .55), (a, y0 + .4, h0 - .55), (b, y0 + .4, h1 - .75)], mv, uzak=False)
    yuzey([(a, y0 + .4, h0 - .1), (b, y0 + .4, h1 - .1), (b, y1 + 1, h1 - .1), (a, y1 + 1, h0 - .1)], "BeyazKirli", cift=True); plaka(dik(b, y0 + .4, x1, y1 + 1), h1 - .3, h1, mv)
    with yerel((b + x1) / 2, y0): [yuvarlak((-1, 0), (1, 0), 1, h1 - .72, r, rk, o, 16) for r, rk, o in ((.62, "MaviOkul", .03), (.52, "Beyaz", .045), (.2, "MaviOkul", .06))]
    kutu((x1 - .15, y1 + .3, h1 / 2), (.3, .6, h1), mv); kutu((x0 + .15, y1 + .3, h0 / 2), (.3, .6, h0), mv)
    for k in range(1, 5):   # kat döşemeleri, yan parapetler, öndeki kirişler, iki kollu merdiven
        zk = k * KH; plaka(dik(x1 - 1.1, y0 + .4, x1 - .02, y1 + .1), zk - .2, zk, "BeyazKirli", uzak=False); plaka(dik(x0 + .02, y0 + .4, x0 + .95, y1 + .1), zk - KH / 2 - .2, zk - KH / 2, "BeyazKirli", uzak=False)
        kutu((x1 - .12, (y0 + y1) / 2 + .2, zk + .3), (.24, y1 - y0 - .4, 1.15), "BeyazKirli", uzak=k % 2 > 0); kutu((x0 + .12, (y0 + y1) / 2 + .2, zk - KH / 2 + .3), (.24, y1 - y0 - .4, 1.15), "BeyazKirli", uzak=False)
        if k < 4: kutu(((a + b) / 2, y0 + .2, zk + .15), (w, .36, .62), mv)
        u0, u1 = x0 + .95, x1 - 1.1; e = math.degrees(math.atan2(KH / 2, u1 - u0)); lk = math.hypot(KH / 2, u1 - u0)
        for y, za, s in ((y0 + 1.15, zk - 3 * KH / 4, -1), (y0 + 3.1, zk - KH / 4, 1)):   # önce sahanlığa, sonra kata çıkar
            with yerel((u0 + u1) / 2, y, 90): kutu((0, 0, za - .1), (1.25, lk, .2), "BeyazKirli", egim=e if s < 0 else -e, uzak=False)
            zl, zr = (za + KH / 4, za - KH / 4) if s < 0 else (za - KH / 4, za + KH / 4); [cubuk((u0, y - .6, zl + t), (u1, y - .6, zr + t), .025, "GriKoyu") for t in (.5, .95)]
    carpisma_kutu(((x0 + x1) / 2, (y0 + y1) / 2, 2.5), (x1 - x0, y1 - y0, 5))


# ================================================================ Uğursal (Sanel), Marmara, Kamacıoğlu
@yurt("SANELDORM")
def _():
    with eksen("SANELDORM"):
        P = [(10.5, -37.1), (12.4, -37.1), (12.4, -40), (27, -40), (27, 24), (10.3, 24), (10.3, 14.3), (-25.1, 14.4), (-25.1, -1.7), (10.5, -1.8)]; KH = 3.1; c = cephe("ikili", ara=4.55, en=1.8, boy=1.25, den=1.0, nervur=(.38, .28, "Beton")); uc = cephe("ikili", ara=5, en=1.8, boy=1.25, den=1.0)
        z = govde(P, klima=.4, kat=3, kat_h=KH, duvar="BeyazKirli", cephe=c, kenar={2: uc, 7: None}, bant=("Beton", .75, .32)); govde(dik(10.3, 24, 27, 33.8), kat=4, kat_h=KH, duvar="BeyazKirli", cephe=uc, kenar={1: cephe("ikili", ara=4.4, en=1.9, boy=1.3, den=1, say=2)}, bant=("Beton", .3, .1)); kutle(dik(-28.7, 1.3, -24.9, 7.5), 3, KH, duvar="BeyazKirli", cephe=None, kenar={3: cephe("dar", ara=3, en=1.2, boy=1.2)}, esya=False)
        gunesler(12, 25, 10, 6, z); gunesler(12, 25, 13.5, 6, z); gunesler(12, 25, 17, 6, z)
        # ön cephe (doğu) dükkanları ve giriş
        kutle(dik(26.9, 3, 30.6, 23.6), 1, 2.9, duvar="KahveKoyu", cephe=cephe("vitrin", ara=2.8, en=2.6, boy=2.4, den=.15, bos=.1), parapet=.1, esya=False); sacak(dik(27, 2.6, 32.6, 24), 2.95, .18, "BeyazKirli"); kolonlar([(32.3, y) for y in (3, 8, 13, 18, 23.6)], 0, 2.95, .18, "KahveKoyu")
        for s, e, r, m, y in ((3, 5, "BeyazKirli", "Market", "Kirmizi"), (9, 5.4, "Mavi", "EXPRESS", "Beyaz"), (15.5, 5, "BeyazKirli", "SANAT KAHVALTI EVİ", "Kirmizi")): tabela((32.6, 2.6), (32.6, 24), s + 1.5, 3.7, e, 1.0, r, m, y, min(.6, e / len(m) * 1.45), .12)
        serit((27, 24.8), (27, 33.2), .1, 2.7, "Krem", .06); camcephe([(27.12, 25), (27.12, 33)], .15, 2.6, "vitrin", 2, 3); sacak(dik(27, 24.2, 28.6, 33.8), 2.9, .3, "BetonKoyu")
        y0 = -5.2; pencere(27.02, y0, .12, 2.6, 2.4, "camkapi", 0); sacak(dik(27, y0 - 3, 29.4, y0 + 3), 2.75, .3, "BetonKoyu"); [kutu_harf(m, 27.03, -5.72, z_, .43, "GriKoyu", "GriKoyu", 0, .1, .012, font="arialbd.ttf", aralik=1.0) for m, z_ in (("UĞURSAL", 6.42), ("DORMITORY", 5.8))]
        for s, m in ((-36.5, "SALON BAY SUAT"), (-12, "KURU TEMİZLEME")): serit((27, s - 2.4), (27, s + 2.4), .1, 2.5, "Siyah", .3); camcephe([(27.34, s - 2.3), (27.34, s + 2.3)], .15, 2.4, "vitrin", 2.3, 3); tabela((27, s - 2.6), (27, s + 2.6), 2.6, 2.8, 5.2, .6, "MaviKoyu", m, "Beyaz", .34, .35)
        plaka(dik(27, -40, 30, 34), 0, .1, "BejTas", kati=True)


@yurt("MARMARADORM", duvar_klima=False)
def _():  # 4 kat (4. kat sonradan eklendi, altında kahverengi kuşak var)
    with eksen("MARMARADORM"):
        KH = 3.15; r = "SeftaliSoluk"; c = cephe("ikili", ara=3.7, en=1.75, boy=1.35, den=.95); G = dik(-23.5, -30.2, 23.2, -14.5); N = dik(-23.6, 18.4, 23.1, 34.2); B = [(-4.5, -14.6), (7.6, -14.6), (7.6, 18.5), (-4.5, 18.5), (-4.5, 14.7), (-9.4, 14.7), (-9.4, -11.5), (-4.5, -11.5)]; e = dict(klima=.55, kat=4, kat_h=KH, duvar=r, cephe=c, pervaz=(.07, "Beyaz")); uc = cephe("ikili", ara=4.6, en=1.75, boy=1.35, den=.95); tek = cephe("izgara", ara=5, en=1.6, boy=2.3, den=.5, say=1, denizlik=False)
        govde(G, kenar={1: cephe("dar", ara=5, en=.9, boy=1.35, den=.95, say=1), 3: uc}, **e); z = govde(N, kenar={1: tek, 3: uc}, **e); govde(B, kenar={1: [cephe("camduvar", ara=3.8, en=3.2, boy=2.4, den=.2), c]}, **e)
        for P, dis in ((G, (0, 1, 2, 3)), (N, (0, 1, 2, 3)), (B, (1, 5))):
            for i in dis: a, b = P[i], P[(i + 1) % len(P)]; serit(a, b, 3 * KH - .45, 3 * KH + .38, "Bakir", .16); serit(a, b, 3 * KH + .38, 3 * KH + .5, "BejTas", .22, False); serit(a, b, z + .52, z + .76, "Bakir", .08, False)
        for p, q, s in (((7.6, -14.6), (7.6, 18.5), 1.1), ((7.6, -14.6), (7.6, 18.5), 32.0)): [pencere(*ara_nokta(p, q, s), kt * KH + .5, 1.3, 2.5, "izgara", 0) for kt in range(1, 4)]   # iç köşelerde boydan merdiven camı
        [klima(x, y, z + .28, yn) for x, y, yn in [(-14 + i * 7.4, -14.5, 90) for i in range(4)] + [(11.5 + i * 3.7, 18.4, 270) for i in range(3)] + [(7.6, -6 + i * 7.4, 0) for i in range(3)]]   # üst katın üniteleri parapetin hemen altında
        # güney blok ucundaki kafe terası ve avludaki havuz
        plaka(dik(23.3, -31, 31, -13.5), 0, .3, "BejTas", kati=True); plaka(dik(23.3, -31, 31, -13.5), 2.9, 3.15, "BordoCati"); kirma(dik(23.6, -30.6, 30.7, -13.9), 3.16, 1.2, "BordoCati", .2); kolonlar([(30.7, y) for y in (-30.7, -26.5, -22.3, -18, -13.8)], .3, 2.9, .25, "KahveKoyu"); plaka(dik(30.6, -30.8, 30.9, -13.7), .3, 1.2, "BeyazKirli", kati=True); tabela((31, -31), (31, -13.5), 11, 3.3, 5, .9, "Siyah", "ASOF", "Altin", .55, .12)
        camcephe([(23.6, -13.75), (30.5, -13.75)], 1.2, 2.9, "vitrin", 2.2, 3); serit((30.6, -13.72), (23.4, -13.72), .3, 1.2, "KahveKoyu", .1)
        # uzun havuz: açık mavi kenar, şeftali dış yüz, ortada fıskiye
        H0, H1 = dik(14, 5.5, 30, 10.5), dik(14.55, 6.05, 29.45, 9.95); plaka(H0, 0, .68, r, kati=True); plaka(genislet(H0, .08), .68, .8, "MaviAcik", ic=[H1]); plaka(H1, .69, .72, "Su", uzak=False); yalniz_uzak(lambda: plaka(H1, .69, .72, "MaviAcik")); silindir(22, 8, .72, 1.05, .28, "MaviAcik", n=10, r2=.16, uzak=False); [cubuk((22, 8, 1.0), (22 + .55 * math.cos(t), 8 + .55 * math.sin(t), 1.55), .02, "Beyaz") for t in (0, 1.57, 3.14, 4.71)]
        pencere(7.62, 3, .1, 2.6, 2.5, "camkapi", 0); sacak(dik(7.6, .2, 11, 5.8), 2.9, .3, r); plaka(dik(7.6, .1, 11.1, 5.9), 3.2, 3.3, "Bakir", uzak=False); kolonlar([(10.7, .6), (10.7, 5.4)], 0, 2.9, .4, r); yazi("MARMARA DORMITORY", 11.02, 3, 3.05, .24, "MaviKoyu", 0, .02); [silindir(26 + i * 1.6, 1.5, 0, 8, .05, "Beyaz", n=6) for i in range(3)]
        # yol kenarındaki lacivert totem: kalın ayak, iki dilimli pano
        with yerel(34.0, 5.9, 8):
            kutu((0, 0, 1.8), (.42, .62, 5.2), "MaviKoyu", kati=True); kutu((0, 0, 5.55), (.5, 3.3, 2.5), "MaviKoyu"); kutu((0, 0, 5.55), (.42, 3.44, 2.64), "BeyazKirli", uzak=False)
            for s in (0, 180):
                with yerel(0, 0, s): uzak_harf("MARMARA", .3, 0, 6.12, .36, "MaviKoyu", 0); kutu((.26, 0, 6.12), (.03, 3.1, 1.1), "Beyaz"); yazi("MARMARA", .29, 0, 6.12, .55, "MaviKoyu", 0, .01); yazi("DORMITORY", .26, 0, 4.95, .5, "Beyaz", 0, .02)


def kamaci_balkon(m, d, n, z, en, der, ters):
    """Duvardan çıkan dolu gri beton tekne: bir yanağı eğik kesik, üstünde kahverengi boru korkuluk. m: duvardaki orta nokta, d: duvar yönü, n: dışa."""
    L0, L1 = K._S["L0"], K._S["L1"]; r = "KoyuArduvaz"; a, b = m - d * en / 2, m + d * en / 2; c, e = b + n * der, a + n * der; K._prizma(L0, a, b, z - .2, z + .02, der, r, n)
    s = [(.4, .6)] * 4; f = lambda P: (K._dortgen(L0, r, P, s[:len(P)]), K._dortgen(L0, r, P[::-1], [(.4, .45)] * len(P))); f([(*e, z), (*c, z), (*c, z + .48), (*e, z + .48)])
    g, h = (a, e) if ters else (b, c); f([(*g, z), (*h, z), (*h, z + .48), (*g, z + 1.02)]); g2, h2 = (b, c) if ters else (a, e); f([(*g2, z), (*h2, z), (*h2, z + .48), (*g2, z + .48)])
    ic = n * -.04; [(K._cubuk(e + ic, c + ic, z + y, .024, "TuruncuKoyu"), K._cubuk(g2, h2 + ic, z + y, .024, "TuruncuKoyu")) for y in (.72, .98)]; K._cubuk(g, h + ic, z + 1.02, .024, "TuruncuKoyu", z + .98); K._prizma(L1, a, b, z - .2, z + .55, der, r, n)


def kamaci(L, W, egik=True, sol=9, sag=0, hol=6.0, uc=6.8):
    """6 kat, kirli beyaz duvar, mavi gri kuşaklar. -x ucunda dış merdiven kutusu, sonra balkonlu odalar (sol), geri çekilmiş mavi gri merdiven holü, ardından
    ya eğik yüzlü bantlı uç (A blok, egik) ya da yine balkonlu odalar (B blok, sag). Dayanak: Eslamnoor 2018 planları, Şubat 2021 master planı."""
    KH = 3.05; gri = "KoyuArduvaz"; x0, x1, y0, y1 = -L / 2, L / 2, -W / 2, W / 2; mer = 4.1; xg = x0 + mer; eg = 2.7; kap = cephe("balkon", ara=3.6, en=1.5, boy=2.1, den=.06, say=1, denizlik=False)
    ar = (L - mer - hol - (uc if egik else 0)) / (sol + sag); xh0 = xg + ar * sol; xh1 = xh0 + hol; e = dict(kat=6, kat_h=KH, duvar="BeyazKirli", cephe=None, parapet=.9, bant=(gri, 1.0, .07), esya=False); H = 6 * KH + .75
    def oda(a, b, n, uclar):
        z = kutle(dik(a, y0, b, y1), kenar={0: dict(kap, ara=ar, say=n, bos=.05), 2: dict(kap, ara=ar, say=n, bos=.05), **uclar}, **e)
        for s in (-1, 1):
            d = np.array(K._yon(0 if s < 0 else 180)); nn = np.array(K._yon(90 * s))
            for i in range(n):
                m = np.array(K._g((a + ar * (i + .5), s * W / 2))); [kamaci_balkon(m, d, nn, K._z(k * KH), 2.15, 1.05, s > 0) for k in range(1, 6)]
        for s in (-1, 1): [kutu((a + ar * i, s * (W / 2 + .05), H / 2 + .6), (.09, .1, H - .6), "GriKoyu", uzak=False) for i in range(2, n, 2)]   # iniş boruları
        return z
    z = oda(xg, xh0, sol, {})
    # dış merdiven kutusu: dar pencereli, tepesi gri
    ky = dict(cephe=None, duvar="BeyazKirli", parapet=.5, esya=False, bant=(gri, .9, .06)); dr = cephe("dar", ara=3, en=.8, boy=1.0, den=1.3, say=1); kutle(dik(x0, -1.9, xg + .1, 1.9), 7 if egik else 6, KH, kenar={0: dr, 2: dr, 3: cephe("dar", ara=2, en=.7, boy=.9, den=1.3, say=1)}, **ky); pencere(x0 - .01, 0, .05, 1.1, 2.1, "kapi", 180)
    # merdiven holü: bir metre içeride, baştan aşağı mavi gri, her katta kapı, demir korkuluk ve dış ünite
    ho = cephe("balkon", ara=2.4, en=1.5, boy=2.1, den=.06, say=2, denizlik=False); kutle(dik(xh0, y0 + 1, xh1, y1 - 1), 6, KH, duvar=gri, cephe=None, kenar={0: [cephe("camkapi", ara=3, en=3.6, boy=2.5, den=.05, say=1), ho], 2: ho}, parapet=.9, esya=False)
    for s in (-1, 1):
        for k in range(1, 6):
            for u in (-1.2, 1.2):
                x = (xh0 + xh1) / 2 + u; p, q = K._g((x - .85, s * (W / 2 - .82))), K._g((x + .85, s * (W / 2 - .82))); [K._cubuk(p, q, K._z(k * KH + h), .022, "GriKoyu") for h in (.35, .65, .95)]
            klima((xh0 + xh1) / 2, s * (W / 2 - 1), k * KH + 2.45, 90 * s)
        kutu((xh0, s * (W / 2 - .3), (H + .5) / 2), (.7, 1.5, H + .5), gri, uzak=s < 0); kutu((xh1 - .1, s * (W / 2 - .3), (H + .5) / 2), (.5, 1.5, H + .5), gri, uzak=False)
        sacak(dik(xh0 + .4, min(s * (W / 2 - 1), s * (W / 2 + .9)), xh1 - .4, max(s * (W / 2 - 1), s * (W / 2 + .9))), 2.75, .3, gri, uzak=False)
    kutle(dik(xh0 - 2.5, -4.6, xh1 + .5, 4.6), 1, 3.2, taban=z, cephe=None, duvar=gri, parapet=.3, esya=False); kutu(((xh0 + xh1) / 2, 0, z + 4.4), (2.6, 2.2, 2.2), "Beyaz", uzak=False); gunesler(xg + 2, xh0 - 4, -2.4, 7, z); gunesler(xg + 2, xh0 - 4, 2.4, 7, z)
    if not egik: oda(xh1, x1, sag, {1: cephe("dar", ara=3, en=.9, boy=1.3, den=.95, say=1)}); return
    # eğik uç: içte bir sıra oda, önünde aşağı doğru genişleyen bantlı balkonlar; ara bölmeler kiremit
    xb = x1 - eg - 1.7; xe = lambda h: x1 - eg * h / H; kutle(dik(xh1, y0, xb, y1), 6, KH, cephe=None, kenar={1: cephe("balkon", ara=W / 3, en=2.6, boy=2.2, den=.06, say=3, denizlik=False)}, duvar="BeyazKirli", parapet=.9, esya=False)
    for y in (y0, y1, -W / 6, W / 6):  # yan duvarlar ve bölmeler: eğik kenarlı
        ic = abs(y) < W / 3; r = "Kiremit" if ic else "BeyazKirli"
        for o in ((-.12, .12) if ic else (0, .24 if y < 0 else -.24)):
            q = [(xb, y + o, 0), (xe(0) - .05, y + o, 0), (xe(H) - .05, y + o, H - .1), (xb, y + o, H - .1)]; yuzey(q if (o < 0 if ic else (o == 0) == (y < 0)) else q[::-1], r, kati=not ic and o == 0, uzak=ic or o == 0)
        a = -.12 if ic else min(0, .24 if y < 0 else -.24); g = .24; yuzey([(xe(0) - .05, y + a, 0), (xe(0) - .05, y + a + g, 0), (xe(H) - .05, y + a + g, H - .1), (xe(H) - .05, y + a, H - .1)], r)
    for k in range(7):
        h = k * KH; h0, h1 = max(h - .35, 0), min(h + .75, H)
        if k: plaka(dik(xb, y0 + .1, xe(h0) - .06, y1 - .1), h - .2, h, "BeyazKirli", ust="Beton", kati=k == 6)
        yuzey([(xe(h0), y0 - .07, h0), (xe(h0), y1 + .07, h0), (xe(h1), y1 + .07, h1), (xe(h1), y0 - .07, h1)], gri, kati=True); yuzey([(xe(h1) - .14, y1, h1), (xe(h1) - .14, y0, h1), (xe(h0) - .14, y0, h0), (xe(h0) - .14, y1, h0)][::-1], gri, uzak=False); yuzey([(xe(h1) - .14, y0, h1), (xe(h1), y0 - .07, h1), (xe(h1), y1 + .07, h1), (xe(h1) - .14, y1, h1)], gri)
        for s, y in ((-1, y0 - .07), (1, y1 + .07)): q = [(xh1, y, h0), (xe(h0), y, h0), (xe(h1), y, h1), (xh1, y, h1)]; yuzey(q if s < 0 else q[::-1], gri)
        if k < 6:
            [cubuk((xe(h1 + o) - .1, y0 + .2, h1 + o), (xe(h1 + o) - .1, y1 - .2, h1 + o), .03, "TuruncuKoyu") for o in (.22, .45)]
            for s in (-1, 1): pencere(xh1 + .75, s * (W / 2 + .01), h + 1.55, .65, .75, "kucuk", 90 * s); [serit(*(((xd, y0 - .02), (xd + .03, y0 - .02)) if s < 0 else ((xd + .03, y1 + .02), (xd, y1 + .02))), h1, h + KH - .35, "BejTas", .015, False) for xd in (xh1 + 1.7, xh1 + 3.4)]


@yurt("KAMACIDORM1", duvar_klima=False)
def _():  # B blok: iki ucu düz çubuk, merdiven kutusu güneyde
    with eksen("KAMACIDORM", 0):
        with yerel(1.45, -4.95, 90): kamaci(49.5, 14.7, False, 7, 4, 5.2)


@yurt("KAMACIDORM2", duvar_klima=False)
def _():  # A blok: doğu ucu eğik; bugün devlet yurdu (Necmettin Erbakan), köşesinde bekçi binası
    with eksen("KAMACIDORM", 1):
        with yerel(-5.5, -1.45): kamaci(55.2, 14.7)
        # yol kapısı: geriye yatan dört beyaz ayak, gri lamelli kiriş
        AY = (9.4, 12.9, 16.4, 19.8)
        for x in AY: yan = [(-15.22, -.4), (-13.97, -.4), (-13.0, 5.4), (-13.5, 5.4)]; [yuzey([(x + s * .19, y, z) for y, z in (yan if s > 0 else yan[::-1])], "BeyazKirli") for s in (-1, 1)]; [yuzey([(x - s_ * .19, a[0], a[1]), (x - s_ * .19, b[0], b[1]), (x + s_ * .19, b[0], b[1]), (x + s_ * .19, a[0], a[1])], "BeyazKirli") for (a, b), s_ in zip(((yan[3], yan[0]), (yan[1], yan[2]), (yan[2], yan[3])), (1, 1, 1))]; carpisma_kutu((x, -14.2, 1.6), (.4, 1.2, 3.2))
        kutu((14.6, -13.45, 4.25), (11.4, .3, 1.2), "GriOrta"); [kutu((14.6, -13.62, 3.78 + i * .24), (11.5, .12, .13), "Gri", uzak=False) for i in range(5)]
        G = dik(20.6, -17.4, 29.6, -12.6); kutle(G, 1, 3.0, duvar="Bej", cephe=None, kenar={0: cephe("vitrin", ara=4, en=3.1, boy=1.6, den=1.0, say=2, denizlik=False), 1: cephe("vitrin", ara=3, en=2.2, boy=1.6, den=1.0, say=1, denizlik=False), 3: cephe("vitrin", ara=3, en=2.2, boy=1.6, den=1.0, say=1, denizlik=False)}, parapet=0, cati=None, esya=False); plaka(dik(20, -18.2, 30.4, -12.2), 3.0, 3.35, "GriOrta")
        p, q = (20.6, -17.4), (29.6, -17.4); tabela(p, q, 2.2, 3.35, 4.2, 1.15, "MaviOkul", None, cik=.9); tabela(p, q, 6.7, 3.35, 4.7, 1.0, "BeyazKirli", None, cik=.88)
        for m, x, z, b, r in (("T.C. GENÇLİK VE", 23.1, 3.55, .3, "Beyaz"), ("SPOR BAKANLIĞI", 23.1, 3.12, .3, "Beyaz"), ("KKTC - GAZİMAĞUSA", 27.3, 3.6, .22, "Siyah"), ("NECMETTİN ERBAKAN YURDU", 27.3, 3.18, .27, "Siyah")): yazi(m, x, -18.32, z, b, r, 270, .03)


@yurt("BASKETMARKET")
def _():
    with eksen("BASKETMARKET"):
        P = dik(-32.7, -6.3, 21.8, 9.5); govde(P, klima=.2, kat=1, kat_h=5.6, duvar="BeyazKirli", cephe=cephe("dar", ara=5.2, en=2.2, boy=1.1, den=3.4), kenar={1: cephe("camduvar", ara=3.8, en=3.5, boy=3.1, den=.1, say=4)}, parapet=0, cati=None); besik(P, 5.6, 2.8, "Antrasit", .5, alin="Beyaz", kenar_renk="Beyaz")
        for x in (-29, -26): silindir(x, 1.6, 7, 10.5, .28, "Metal", n=10); kutu((x, 1.6, 7.6), (1, 1, 1), "Beyaz")
        plaka(dik(21.8, -7, 29.5, 10), 0, .3, "BejTas", kati=True); plaka(dik(21.7, -7, 29.8, 10), 3.5, 4.5, "Antrasit"); kolonlar([(29.3, y) for y in (-6.5, -2.4, 1.6, 5.6, 9.5)], .3, 3.5, .35, "KahveKoyu"); tabela((29.8, -7), (29.8, 10), 8.5, 4, 7, .8, "Bordo", "basket market", "Beyaz", .5, .1); korkuluk([(29.2, 2), (29.2, 9.5), (22, 9.5)], .3, .9, "KahveKoyu", 2, 3); merdiven(29.5, -4, 5, 2, 0); kutu((29.5, -6.4, 3.4), (.5, .9, 6), "KahveKoyu", kati=True); yazi("basket", 29.8, -6.4, 3.9, .3, "Beyaz", 0)
        kutle(dik(-40, -5, -32.7, 3), 1, 3.2, duvar="BeyazKirli", cephe=None, parapet=.3, esya=False)


# ================================================================ Akdeniz
def dolgu(p, q, c, z, z0, z1, renk, s0=0, s1=None, cik=.03):
    """p-q duvarının s0..s1 arasını pencereleri açıkta bırakarak boyar. c: o katın pencere düzeni, z: kat tabanı, z0..z1 boyanan yükseklik."""
    Y = _Yuz(p, q); s1 = Y.L if s1 is None else s1; kn = Y.L - 2 * c["bos"]; say = c["say"] or int((kn - c["en"]) / c["ara"] + 1.001 if kn >= c["en"] else 0); bas = Y.L / 2 - (say - 1) * c["ara"] / 2; za, zb = z + c["den"], z + c["den"] + c["boy"]; M = K._S["L0"]; f = lambda a, b, h0, h1: b - a > .02 and h1 - h0 > .02 and Y.dort(M, renk, a, b, h0, h1, cik)
    f(s0, s1, z0, max(z0, min(za, z1))); f(s0, s1, min(z1, max(zb, z0)), z1); t = s0
    for j in range(say):
        a, b = bas + j * c["ara"] - c["en"] / 2, bas + j * c["ara"] + c["en"] / 2
        if b > s0 and a < s1: f(t, a, max(z0, za), min(z1, zb)); t = b
    f(t, s1, max(z0, za), min(z1, zb))


def akdeniz(i, duvar, sacak_renk, cati, yon, giris_x):
    """3 kat, taraklı uzun plan (doğrudan OSM), beyaz pervazlı pencereler, avluda uzun renkli giriş saçağı. yon: avlunun yönü (+1 kuzey, -1 güney)."""
    with eksen("AKDENIZDORM", i):
        P = osm("AKDENIZDORM", i); KH = 3.2; H = 3 * KH; bati = min(p[0] for p in P); C = list(zip(P, P[1:] + P[:1])); ucta = [k for k, (a, b) in enumerate(C) if abs(a[0] - bati) < 1 and abs(b[0] - bati) < 1]; c = cephe("ikili", ara=3.75, en=1.3, boy=1.35, den=.95, bos=.8, denizlik=False)
        z = govde(P, pervaz=(.19, "Beyaz"), kat=3, kat_h=KH, duvar=duvar, cephe=c, kenar={k: None for k in ucta}, parapet=.9, cati=cati); [serit(a, b, z + .74, z + .98, "Beyaz", .07, math.dist(a, b) > 3.6) for a, b in C]
        a, b = P[ucta[0]], P[(ucta[0] + 1) % len(P)]; L = math.dist(a, b)  # yola bakan uçta dikey merdiven penceresi
        for kt in range(3): pencere(*ara_nokta(a, b, L / 2), kt * KH + .7, .9, 2.2, "dar_uzun", dik_yon(a, b))
        [serit(ara_nokta(a, b, L / 2 + s - .09), ara_nokta(a, b, L / 2 + s + .09), .7, H - .2, "Beyaz", .06, False) for s in (-.65, .65)]
        y = 23.9 * yon; o = lambda t: y + yon * t; x0, x1 = giris_x - 14, giris_x + 14; Y = lambda a, b: (min(a, b), max(a, b)); q0, q1 = Y(o(-4.2), o(4)); plaka(dik(x0, Y(o(-.2), o(4))[0], x1, Y(o(-.2), o(4))[1]), 3.0, 4.35, sacak_renk, ust="BeyazKirli"); plaka(dik(giris_x - 3.4, Y(o(-4), o(-.2))[0], giris_x + 3.4, Y(o(-4), o(-.2))[1]), 3.0, 4.0, sacak_renk)
        plaka(dik(x0 - .08, Y(o(-.1), o(4.08))[0], x1 + .08, Y(o(-.1), o(4.08))[1]), 4.27, 4.41, "Beyaz", uzak=False); plaka(dik(x0 + .3, Y(o(-.1), o(3.7))[0], x1 - .3, Y(o(-.1), o(3.7))[1]), 2.95, 3.0, "BeyazKirli", uzak=False)
        kolonlar([(x0 + .5 + k * 5.4, o(3.5)) for k in range(6)], .32, 3.0, .5, "BeyazKirli", yuvarlak=True); plaka(dik(x0, Y(o(-.1), o(4))[0], x1, Y(o(-.1), o(4))[1]), 0, .32, "Kiremit", ust="BejTas", kati=True); merdiven(giris_x, o(4), 7, 2, 90 * yon, renk="BejTas")
        serit(*(((giris_x + 3.3, o(-3.98)), (giris_x - 3.3, o(-3.98))) if yon > 0 else ((giris_x - 3.3, o(-3.98)), (giris_x + 3.3, o(-3.98)))), .1, 2.98, sacak_renk, .1); pencere(giris_x, o(-3.88), .15, 4.4, 2.5, "camkapi", 90 * yon)
        for a, b in C:   # saçağın altındaki duvarlar da saçak renginde
            if (a[0] - b[0]) * yon > 0 and abs(a[1] - y) < .3 and abs(b[1] - y) < .3 and min(a[0], b[0]) < x1 and max(a[0], b[0]) > x0: L = math.dist(a, b); s = lambda x: abs(x - a[0]); u = sorted((min(L, max(0, s(max(min(x, max(a[0], b[0])), min(a[0], b[0]))))) for x in (x0, x1))); dolgu(a, b, c, 0, .32, 2.98, sacak_renk, *u)
        # giriş girintisinin tepesinde beyaz kenarlı üçgen alınlık
        gx0, gx1 = giris_x - 3.35, giris_x + 3.35; gy = o(-4.0); T = z + .95; A = [(gx0, gy, T), (gx1, gy, T), ((gx0 + gx1) / 2, gy, T + 1.35)]; yuzey(A if yon < 0 else A[::-1][1:] + A[::-1][:1], duvar); B = [(x, gy - yon * 5, zz) for x, _, zz in A]; [yuzey(q if yon < 0 else q[::-1], cati) for q in ([A[0], A[2], B[2], B[0]], [A[2], A[1], B[1], B[2]])]
        [cubuk((x, gy + yon * .06, T + .06), ((gx0 + gx1) / 2, gy + yon * .06, T + 1.42), .11, "Beyaz") for x in (gx0 - .1, gx1 + .1)]; yuvarlak(*(((gx1, gy), (gx0, gy)) if yon > 0 else ((gx0, gy), (gx1, gy))), 3.35, T + .55, .3, "Beyaz", .05, 12)


@yurt("AKDENIZDORM1", duvar_klima=False)
def _():
    akdeniz(0, "YesilBej", "ZeytinYesil", "Trapez", 1, -2.2)
    with eksen("AKDENIZDORM", 0):  # yol kenarındaki tabela: eğik beton ayak üstünde yatay levha
        with yerel(-51.5, 52.6, 196):
            for y in (-.3, .3): P = [(0, -.2, 0), (0, 1.5, 0), (0, .5, 3.4), (0, -.7, 3.4)]; yuzey([(y, *p[1:]) for p in (P if y > 0 else P[::-1])], "PanelKahve")
            yuzey([(-.3, 1.5, 0), (-.3, .5, 3.4), (.3, .5, 3.4), (.3, 1.5, 0)][::-1], "PanelKahve"); yuzey([(-.3, -.2, 0), (-.3, -.7, 3.4), (.3, -.7, 3.4), (.3, -.2, 0)], "PanelKahve"); kutu((0, .4, 1.6), (.5, 1.2, 3.2), "PanelKahve", kati=True, uzak=False)
            kutu((0, .1, 3.75), (.34, 5.4, 1.5), "BeyazKirli"); [yazi(m, .19, .1, z, b, "GriKoyu", 0, .04) for m, z, b in (("AKDENİZ", 4.08, .46), ("ÖĞRENCİ KOMPLEKSİ", 3.48, .44))]


@yurt("AKDENIZDORM2", duvar_klima=False)
def _(): akdeniz(1, "YesilBej", "ZeytinYesil", "DuzCati", -1, 2)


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
    with eksen("KYKDORM"):
        plaka([(6.2, 16.5), (6.45, 16.45), (10.5, 32), (10.2, 32.1)], 0, 1.9, "GriAcik", kati=True)
        for i in range(5):
            u = 1.8 + i * 1.75; x, y = 6.3 + u * .25 + .95, 16.5 + u * .97
            with yerel(x, y, -14.5): kutu((0, 0, .72), (1.0, 1.5, 1.05), "YesilKoyu", kati=True); kutu((.05, 0, 1.3), (1.1, 1.55, .12), "Siyah", egim=8); [silindir(a, b, 0, .2, .09, "Siyah", n=6, uzak=False) for a in (-.35, .35) for b in (-.55, .55)]


@yurt("DAU6")
def _():
    for x, y, don, kule in ((-405.65, 593.2, .8, 1), (-371.75, 594.65, 181.3, -1)):
        with yerel(x, y, don): kyk_blok(28.3, 16, kule)
    with yerel(-388.85, 593.9, 1):  # giriş kuzeyde
        kutle(dik(-2.9, -7, 2.9, 6.2), 1, 3.6, duvar="Beyaz", cephe=None, kenar={2: cephe("camkapi", ara=2, en=3.6, boy=2.9, den=.1, say=1), 0: cephe("camduvar", ara=2, en=3.6, boy=2.9, den=.1, say=1)}, parapet=.4, esya=False); plaka(dik(-3.6, 6.1, 3.6, 9.6), 3.3, 4.5, "Kahve"); kolonlar([(-3.1, 9.2), (3.1, 9.2)], 0, 3.3, .42, yuvarlak=True); yazi("DAÜ 6 KYK YURDU", 0, 9.6, 3.9, .42, "Beyaz", 90)


import sys as _sys, os as _os
_sys.path.append(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "..", "icler"))
import prime_olcu as PO   # iç mekân (ArtSource/icler/prime.py) aynı ölçüleri okur; dayanakları orada yazılı
PRIME = dict(KH=PO.KH, zh=PO.ZH, kt=PO.KAT, zem=.6)


class _Yuz:
    """p'den q'ya giden duvar hattı (dışı sağda). q(s, z, o): hattaki s metre, z kot, o dışa doğru uzaklık."""
    def __init__(s, p, q): s.A, s.B = np.array(K._g(p), float), np.array(K._g(q), float); s.L = float(np.linalg.norm(s.B - s.A)); s.d = (s.B - s.A) / s.L; s.n = np.array([s.d[1], -s.d[0]])
    def __call__(s, t, z, o=0.0): c = s.A + s.d * t + s.n * o; return (float(c[0]), float(c[1]), K._z(z))
    def dort(s, M, renk, t0, t1, z0, z1, o=0.0, st=(.4, .65)): K._dortgen(M, renk, [s(t0, z0, o), s(t1, z0, o), s(t1, z1, o), s(t0, z1, o)], [st] * 4, [(t0, z0), (t1, z0), (t1, z1), (t0, z1)])
    def cita(s, M, renk, t0, t1, z0, z1, o0, o1, yuz="on sol sag ust alt"):
        """Duvardan o0'dan o1'e çıkan çıta; yalnızca sayılan yüzleri çizilir."""
        f = lambda P, st: K._dortgen(M, renk, P, [st] * 4, [(0, 0), (.1, 0), (.1, .1), (0, .1)])
        if "on" in yuz: s.dort(M, renk, t0, t1, z0, z1, o1, (.4, .8))
        if "sol" in yuz: f([s(t0, z0, o0), s(t0, z0, o1), s(t0, z1, o1), s(t0, z1, o0)], (.4, .5))
        if "sag" in yuz: f([s(t1, z0, o1), s(t1, z0, o0), s(t1, z1, o0), s(t1, z1, o1)], (.4, .5))
        if "ust" in yuz: f([s(t0, z1, o1), s(t1, z1, o1), s(t1, z1, o0), s(t0, z1, o0)], (.4, .93))
        if "alt" in yuz: f([s(t0, z0, o0), s(t1, z0, o0), s(t1, z0, o1), s(t0, z0, o1)], (.4, .25))


def _oda_no(rnd, grup):
    """KampusCam.shader odanın perdesini numaradan çıkarır (Zar). grup: kumas (bej fon perde), acik, jaluzi. Fotoğraflarda pencerelerin çoğu perdeli."""
    z = lambda s, k: math.sin(s * 91.7 + k * 17.3) * 43.758 % 1; a, b = dict(kumas=(.72, .855), acik=(.36, .70), jaluzi=(.02, .32))[grup]; return rnd.choice([i / 255 for i in range(3, 253) if a < z(i / 255, 8) < b])


def _cift_levha(P, ust, alt):
    """Dışa açılan kanat / küçük saçak: üstü ve altı ayrı renk. Alt yüz 2 cm aşağıda, yoksa köşeler birleşince biri kaybolur."""
    K._dortgen(K._S["L0"], ust, P[::-1], [(.5, .9)] * 4); K._dortgen(K._S["L0"], alt, [(x, y, z - .02) for x, y, z in P], [(.5, .5)] * 4)


def _oyuk(Y, h, duvar, g, alt=True):
    """Deliğin yanakları (içe g kadar)."""
    M = K._S["L0"]; a, b, z0, z1 = h["s"] - h["en"] / 2, h["s"] + h["en"] / 2, h["z0"], h["z1"]; f = lambda P, st: K._dortgen(M, duvar, P, [st] * 4)
    f([Y(a, z0), Y(a, z0, -g), Y(a, z1, -g), Y(a, z1)], (.2, .45)); f([Y(b, z0, -g), Y(b, z0), Y(b, z1), Y(b, z1, -g)], (.2, .45)); f([Y(a, z1, -g), Y(b, z1, -g), Y(b, z1), Y(a, z1)], (.2, .25))
    if alt: f([Y(a, z0), Y(b, z0), Y(b, z0, -g), Y(a, z0, -g)], (.3, .8))


def _prime_pencere(Y, h, duvar, rnd):
    """Şampanya alüminyum sürme pencere: iki kanat, altta tam genişlikte sabit bölme (zeminde yok), derin oyuk, iki yana taşan mermer denizlik."""
    L0, L1 = K._S["L0"], K._S["L1"]; a, b, z0, z1 = h["s"] - h["en"] / 2, h["s"] + h["en"] / 2, h["z0"], h["z1"]; g, k, r = .24, .085, "BetonKoyu"; _oyuk(Y, h, duvar, g, False)
    for t0, t1, o0, o1 in ((a, b, -g, 0), (a - .07, b + .07, 0, .07)): K._dortgen(L0, "BeyazKirli", [Y(t0, z0, o1), Y(t1, z0, o1), Y(t1, z0, o0), Y(t0, z0, o0)], [(.4, .93)] * 4)
    K._dortgen(L0, "BeyazKirli", [Y(a - .07, z0 - .06), Y(b + .07, z0 - .06), Y(b + .07, z0, .07), Y(a - .07, z0, .07)], [(.4, .7)] * 4); [K._dortgen(L0, "BeyazKirli", [Y(t, z0, .07), Y(t, z0), Y(t, z0 - .06)][::y], [(.4, .5)] * 3) for t, y in ((a - .07, -1), (b + .07, 1))]   # alt yüzü pahlı: az üçgen, aşağıdan bakınca boşluk görünmez
    i = K.PENCERE.index("ikili"); c, q = i % 4, i // 4; e = .004; u0, u1, v0, v1 = c / 4 + e, (c + 1) / 4 - e, 1 - (q + 1) / 4 + e, 1 - q / 4 - e; ayna = rnd.random() < .5; oda = _oda_no(rnd, rnd.choices(("kumas", "acik", "jaluzi"), (.66, .26, .08))[0])
    for M, o in ((L0, -g), (L1, .04)): M.yuz([Y(a, z0, o), Y(b, z0, o), Y(b, z1, o), Y(a, z1, o)], "Pencere", [(u1, v0), (u0, v0), (u0, v1), (u1, v1)] if ayna else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (h["en"] / 16, (z1 - z0) / 16, oda, float(ayna)))
    o = -g + .05; m = h["s"]; Y.cita(L0, r, a, a + k, z0, z1, -g, o, "on sag"); Y.cita(L0, r, b - k, b, z0, z1, -g, o, "on sol"); Y.cita(L0, r, a + k, b - k, z1 - k, z1, -g, o, "on alt"); Y.cita(L0, r, a + k, b - k, z0, z0 + k, -g, o, "on ust"); Y.cita(L0, r, m - .045, m + .045, z0 + k, z1 - k, -g, o + .02, "on sol sag")
    if h.get("alt"): zk = z0 + (z1 - z0) * .31; Y.cita(L0, r, a + k, b - k, zk - .035, zk + .035, -g, o, "on ust alt")


def _panjur(Y, h, duvar):
    """Panjurlu yangın merdiveni boşluğu: beyaz kiriş ve kolon arasında yatay lameller."""
    L0, L1 = K._S["L0"], K._S["L1"]; a, b, z0, z1 = h["s"] - h["en"] / 2, h["s"] + h["en"] / 2, h["z0"], h["z1"]; g = .3; _oyuk(Y, h, duvar, g); Y.dort(L0, "Siyah", a, b, z0, z1, -g); Y.dort(L1, "GriKoyu", a, b, z0, z1, .03); n = 7; d = (z1 - z0) / n
    for i in range(n): z = z0 + d * i; K._dortgen(L0, "GriKoyu", [Y(a, z + d * .08, -.05), Y(b, z + d * .08, -.05), Y(b, z + d * .74, -.24), Y(a, z + d * .74, -.24)], [(.4, .75)] * 4)


def _bosluk(Y, h, duvar):
    """Camsız açıklık: derin, içi karanlık."""
    _oyuk(Y, h, duvar, .5); [Y.dort(M, "Siyah" if M is K._S["L0"] else "Antrasit", h["s"] - h["en"] / 2, h["s"] + h["en"] / 2, h["z0"], h["z1"], o) for M, o in ((K._S["L0"], -.5), (K._S["L1"], .03))]


def _camekan(Y, h, duvar):
    """Zeminden başlayan koyu camekan; kitteki camın aynısı."""
    a, b = h["s"] - h["en"] / 2, h["s"] + h["en"] / 2; _oyuk(Y, h, duvar, .15); [K._pencere(M, h.get("cam", "vitrin"), [Y(a, h["z0"], o), Y(b, h["z0"], o), Y(b, h["z1"], o), Y(a, h["z1"], o)]) for M, o in ((K._S["L0"], -.15), (K._S["L1"], .04))]


def delikli_yuz(p, q, z0, ust, delik, duvar="Beyaz", rnd=None, zemin=False, l1=0.0, harpusta=True):
    """Tek parça cephe duvarı: delik = [dict(s, en, z0, z1, tip="pencere|panjur|bosluk|camekan")]. Duvar deliklerin çevresinde en az parçaya bölünür, katlar arasında ek yeri kalmaz.
    Kütlede bu kenar "acik" bırakılır. l1: uzak modelde bu kottan yukarısı da çizilir (kütle parapeti çizmez)."""
    Y = _Yuz(p, q); L0, L1, C = K._S["L0"], K._S["L1"], K._S["C"]; kd = dict(L=Y.L, z0=K._z(z0), H=ust - z0); zs = sorted({z0, ust} | {round(h[a], 4) for h in delik for a in ("z0", "z1")})
    for a, b in zip(zs, zs[1:]):
        s = 0.0
        for h in sorted((h for h in delik if h["z0"] <= a + 1e-3 and h["z1"] >= b - 1e-3), key=lambda h: h["s"]): K._duvar(L0, duvar, Y.A, Y.B, K._z(a), K._z(b), s, h["s"] - h["en"] / 2, kd); s = h["s"] + h["en"] / 2
        K._duvar(L0, duvar, Y.A, Y.B, K._z(a), K._z(b), s, Y.L, kd)
    C.yuz([Y(0, z0), Y(Y.L, z0), Y(Y.L, ust), Y(0, ust)], "c", None)
    if l1: K._duvar(L1, duvar, Y.A, Y.B, K._z(l1), K._z(ust), 0, Y.L, kd)
    if harpusta: Y.cita(L0, "BeyazKirli", -.06, Y.L + .06, ust - .05, ust + .07, 0, .06)
    if zemin: Y.cita(L0, "BetonKoyu", -.035, Y.L + .035, -.05, .32, 0, .035, "on ust")
    for h in delik: dict(pencere=lambda: _prime_pencere(Y, h, duvar, rnd), panjur=lambda: _panjur(Y, h, duvar), bosluk=lambda: _bosluk(Y, h, duvar), camekan=lambda: _camekan(Y, h, duvar))[h.get("tip", "pencere")]()
    return Y


def prime_yuz(p, q, pen=(), panjur=(), k0=0, rnd=None, **kw):
    """Prime Living cephesi. pen: [(s, en)] her katta pencere; panjur: [(s, en)] her katta panjurlu boşluk; k0: ilk kat (0 zemin)."""
    kot = lambda k: 0 if k == 0 else PO.ZH + (k - 1) * PO.KH; D = []; H = kot(PO.KAT)
    for k in range(k0, PO.KAT):
        z = PO.DEN0 if k == 0 else kot(k) + PO.DEN; D += [dict(s=s, en=en, z0=z, z1=z + PO.BOY, alt=k > 0) for s, en in pen]; D += [dict(s=s, en=en, z0=kot(k) + .5, z1=kot(k + 1) - .32, tip="panjur") for s, en in panjur]
    return delikli_yuz(p, q, kot(k0), H + 1.0, D, rnd=rnd, zemin=k0 == 0, l1=H, **kw)


def boru_inis(p, q, s, ust, alt=.1):
    """Beyaz yağmur borusu: huni, kelepçeler, altta dirsek."""
    Y = _Yuz(p, q); M = K._S["L0"]; Y.cita(M, "BeyazKirli", s - .055, s + .055, alt + .1, ust - .3, .03, .13, "on sol sag"); Y.cita(M, "BeyazKirli", s - .13, s + .13, ust - .45, ust - .2, 0, .2); Y.cita(M, "BeyazKirli", s - .06, s + .06, alt, alt + .14, .03, .3)
    for z in np.arange(1.4, ust - 1, 3.05): Y.cita(M, "Gri", s - .08, s + .08, z, z + .05, 0, .145, "on sol sag")


def _halka(P, d):
    """Kapalı hattı d kadar dışa öteler (köşelerde en çok 1,8 kat)."""
    n = len(P); r = []
    for i in range(n):
        a, b, c = (np.array(P[(i + k) % n], float) for k in (-1, 0, 1)); u, v = b - a, c - b; u /= np.linalg.norm(u) or 1; v /= np.linalg.norm(v) or 1; m = np.array([u[1] + v[1], -u[0] - v[0]]); L = np.linalg.norm(m); m = m / L if L > .05 else np.array([u[1], -u[0]]); r.append(tuple(b + m * d / max(m @ np.array([u[1], -u[0]]), .55)))
    return r


def _duz_hat(P, e=1e-4):
    r = []
    for p in P:
        if not r or math.dist(p, r[-1]) > e: r.append(p)
    return r[:-1] if math.dist(r[0], r[-1]) < e else r


def kutu_harf(metin, x, y, z, boy, yuz_renk, kenar_renk, yon, cik=.14, kenar=.035, aralik=1.1, font="cambriab.ttf", uzak=False):
    """Kutu harf: önde renkli yüz, çevresinde beyaz kenar, yanlarda beyaz gövde. (x, y, z) yazının ortası, boy büyük harf yüksekliği."""
    f = "C:/Windows/Fonts/" + font; cu = bpy.data.curves.new("y", "FONT"); cu.body = metin
    if _os.path.exists(f): cu.font = bpy.data.fonts.load(f, check_existing=True)
    cu.size = boy * 1.5; cu.resolution_u = 2; cu.space_character = aralik; cu.align_x = "CENTER"; o = bpy.data.objects.new("y", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); V = [v.co.copy() for v in me.vertices]; yk = max(v.y for v in V); k = boy / yk; n = np.array(K._yon(yon)); d = np.array([-n[1], n[0]]); c = np.array(K._g((x, y))); z = K._z(z) - boy / 2; T = lambda u, v, w: (*(c + d * u + n * w), z + v)
    kn = {}
    for p in me.polygons:
        Q = [(V[i].x * k, V[i].y * k) for i in p.vertices]; Q = Q if p.normal.z > 0 else Q[::-1]; I = list(p.vertices) if p.normal.z > 0 else list(p.vertices)[::-1]; K._dortgen(K._S["L0"], yuz_renk, [T(*q, cik) for q in Q], [(.5, .7)] * len(Q))
        for a, b in zip(I, I[1:] + I[:1]): kn[(a, b)] = 1
    bpy.data.objects.remove(o); sinir = {a: b for a, b in kn if (b, a) not in kn}
    # aynı yerdeki köşeler ayrı numaralı olabilir: konumla eşle
    ko = lambda i: (round(V[i].x, 4), round(V[i].y, 4)); say = {}
    for a, b in kn: say[(ko(a), ko(b))] = 1
    son = {a: b for a, b in say if (b, a) not in say and a != b}
    while son:
        a = next(iter(son)); hat = [a]; b = son.pop(a)
        while b in son and b != hat[0]: hat.append(b); b = son.pop(b)
        hat = _duz_hat([(p[0] * k, p[1] * k) for p in hat])
        if len(hat) < 3: continue
        dis = _halka(hat, kenar)
        for i in range(len(hat)):
            j = (i + 1) % len(hat); K._dortgen(K._S["L0"], kenar_renk, [T(*dis[i], cik - .004), T(*dis[j], cik - .004), T(*hat[j], cik - .004), T(*hat[i], cik - .004)], [(.5, .85)] * 4); K._dortgen(K._S["L0"], kenar_renk, [T(*dis[i], 0), T(*dis[j], 0), T(*dis[j], cik - .004), T(*dis[i], cik - .004)], [(.5, .5)] * 4)


# Aslan arması: yurdun logosundan elle çizilmiş çokgenler (yükseklik 100, sağa bakar)
ASLAN = [(0, 0), (0, 32.5), (13, 48), (5, 56), (5, 64.5), (17.7, 64.5), (17.7, 47.3), (3.7, 31), (3.7, 4), (5.5, 4), (8.8, 7.8), (7.3, 9.3), (7.3, 22.8), (29, 49), (21.9, 55.5), (21.9, 74.3), (30.5, 82.7), (30.5, 100), (34.8, 100), (36, 95.2), (39.3, 93.3), (42.6, 95.2), (43.8, 100), (48.7, 100), (49.9, 95.2), (52.9, 93.2), (56.2, 95.2), (57.6, 100), (62.2, 100), (62.2, 83.2), (73.3, 76.3), (73.3, 72.8), (80.5, 69.8), (80.5, 63.3), (79, 60.7), (73.5, 60), (71, 59), (73, 57.6), (77.3, 57.2), (77.3, 51.2), (72.8, 47.8), (66, 47.8), (72.6, 41.2), (72.6, 14.5), (76.7, 14.5), (81, 9.6), (81, 0), (19, 0), (11.7, 5.5), (7.5, 0)]
ASLAN_IC = [[(26.4, 57.8), (26.4, 72.8), (33.3, 79.5), (52.3, 79.5), (47.5, 74), (47.5, 60), (68.6, 39.6), (68.6, 17.2)], [(51.8, 61.8), (51.8, 72.4), (59.5, 79.4), (68.6, 73.9), (68.6, 70), (76.1, 66.9), (76.1, 64.3), (69.9, 64.3), (65.3, 59.7), (68.6, 53.7), (73, 53.7), (71.3, 52.2), (61.7, 52.2)], [(34.8, 83.8), (34.8, 91), (39.5, 89.3), (46.3, 92.3), (53, 89.4), (58.1, 91.2), (58.1, 83.8)],
            [(11.5, 12), (11.5, 22), (32, 46), (43.6, 35.2), (43.6, 17.9), (58, 4), (48.8, 4), (48.8, 9.8), (43.6, 14.7), (37.6, 14.7), (37.6, 29.4), (26.4, 29.4)], [(14.8, 8.7), (28, 25), (33.2, 25), (33.2, 10.1), (42, 10.1), (44.3, 7.8), (44.3, 4), (20.7, 4)], [(47.5, 19.6), (47.5, 31), (69.4, 9.9), (74.7, 9.9), (77, 7.6), (77, 4), (64, 4)], [(9.3, 60.6), (13.7, 60.6), (13.7, 53.4), (9.3, 57.8)]]
ASLAN_GOZ = [(58.1, 72.9), (60.7, 69.8), (65.7, 69.8), (65.7, 72.9)]


def aslan(x, y, z, boy, yon):
    """Saçağın üstündeki taçlı oturan aslan: turkuaz dolgu, lacivert kontur, beyaz dış çizgi. Karşıdan bakana göre sağa döner."""
    n = np.array(K._yon(yon)); d = np.array([-n[1], n[0]]); c = np.array(K._g((x, y))); k = boy / 100; z = K._z(z); T = lambda q, o: (*(c + d * (q[0] - 40) * k + n * o), z + q[1] * k); S = ASLAN if K._alan(ASLAN) > 0 else ASLAN[::-1]
    def kapa(P, renk, o, M=K._S["L0"], ters=False):
        for t in tessellate_polygon([[V3((*p, 0)) for p in P]]):
            q = [P[i] for i in t]; q = q if (K._alan(q) > 0) != ters else q[::-1]; K._dortgen(M, renk, [T(p, o) for p in q], [(.5, .7)] * 3)
    dis = _halka(S, 2.2); kapa(dis, "Beyaz", .05); kapa(dis, "Beyaz", -.05, ters=True); kapa(S, "MaviKoyu", .062); kapa([(0, 0), (0, 32), (7, 23), (29, 49), (22, 55), (22, 74), (30, 83), (30, 100), (62, 100), (62, 83), (80, 70), (73, 48), (66, 48), (73, 41), (73, 14), (81, 0)][::-1], "Turkuaz", .02, K._S["L1"])
    for P in ASLAN_IC: kapa(P, "Turkuaz", .07)
    kapa(ASLAN_GOZ, "MaviKoyu", .076)
    for a, b in zip(dis, dis[1:] + dis[:1]): K._dortgen(K._S["L0"], "Beyaz", [T(a, -.05), T(b, -.05), T(b, .05), T(a, .05)], [(.5, .5)] * 4)


def bisiklet(x, y, don, renk):
    """Duvara dayalı duran bisiklet (yalnızca yakından çizilir)."""
    with yerel(x, y, don):
        for c in (-.52, .52):
            P = [(c + .33 * math.cos(i * math.pi / 5), 0, .35 + .33 * math.sin(i * math.pi / 5)) for i in range(10)]; [cubuk(p, q, .018, "Siyah") for p, q in zip(P, P[1:] + P[:1])]
        for a, b in (((-.52, .35), (-.2, .82)), ((-.52, .35), (-.08, .34)), ((-.08, .34), (-.2, .92)), ((-.2, .8), (.36, .84)), ((-.08, .34), (.38, .78)), ((.52, .35), (.33, .98))): cubuk((a[0], 0, a[1]), (b[0], 0, b[1]), .02, renk)
        kutu((-.21, 0, .95), (.24, .13, .05), "Siyah", uzak=False); cubuk((.33, -.26, .99), (.33, .26, .99), .016, "Siyah")


def bayraklar(xs, y, z, h=2.0):
    B = [("Kirmizi",), ("Yesil", "Beyaz", "Kirmizi"), ("Siyah", "Beyaz", "Yesil"), ("MaviAcik", "Sari"), ("Beyaz", "Kirmizi"), ("Kirmizi", "Siyah"), ("Mavi", "Kirmizi", "Yesil"), ("Siyah", "Kirmizi", "Yesil"), ("Beyaz", "Mavi"), ("Yesil", "Sari")]
    for i, x in enumerate(xs):
        silindir(x, y, z, z + h, .025, "GriAcik", n=6, uzak=False); silindir(x, y, z + h, z + h + .06, .045, "Altin", n=6, uzak=False); r = B[i % len(B)]; b = .66 / len(r); [kutu((x - .5, y, z + h - .02 - b * (j + .5)), (.95, .03, b), c, uzak=False) for j, c in enumerate(r)]


def kapi_uzak(p, q, z0, z1):
    """Yakında içi görünen girişin uzaktaki koyu camı (yakındaki cam ve kapılar iç mekanın parçasıdır)."""
    a, b = K._g(p), K._g(q); K._pencere(K._S["L1"], "camkapi", [(*a, K._z(z0)), (*b, K._z(z0)), (*b, K._z(z1)), (*a, K._z(z1))])


def saha_kusak(x0, y0, x1, y1, z0, z1, renk, derz="KahveKoyu", ara=1.0, ust=None):
    """Taş / panel kaplı saçak kuşağı; dikey derzler ara metrede bir. Alt ve üst yüzü kapalı."""
    plaka(dik(x0, y0, x1, y1), z0, z1, renk, ust=ust); P = dik(x0, y0, x1, y1)
    for p, q in zip(P, P[1:] + P[:1]): Y = _Yuz(p, q); n = max(1, round(Y.L / ara)); [Y.dort(K._S["L0"], derz, Y.L * i / n - .011, Y.L * i / n + .011, z0, z1, .006) for i in range(1, n)]


def tas_ayak(x, y, en, z0, z1, renk="PanelKahve"):
    kutu((x, y, (z0 + z1) / 2), (en, en, z1 - z0), renk, kati=True); P = dik(x - en / 2, y - en / 2, x + en / 2, y + en / 2)
    for p, q in zip(P, P[1:] + P[:1]): Y = _Yuz(p, q); [Y.dort(K._S["L0"], "KahveKoyu", 0, Y.L, z0 + (z1 - z0) * t - .01, z0 + (z1 - z0) * t + .01, .006) for t in (.34, .67)]


def cati_sogutma(x, y, z, don=0):
    """Çatıdaki merkezî soğutma grubu: panjurlu gövde, iki fan, borular (tez: soğutma çatıdaki tek merkezden)."""
    with yerel(x, y, don, z):
        kutu((0, 0, .95), (3.4, 1.5, 1.5), "BeyazKirli", kati=True); [kutu((a * 1.45, 0, .1), (.18, 1.5, .2), "GriKoyu", uzak=False) for a in (-1, 1)]
        for s in (-1, 1): Y = _Yuz((-1.6 * s, s * .75), (1.6 * s, s * .75)) if s > 0 else _Yuz((-1.6, -.75), (1.6, -.75)); Y = _Yuz((1.6, .75), (-1.6, .75)) if s > 0 else Y; [Y.dort(K._S["L0"], "GriKoyu", .1, 3.1, .45 + .17 * i, .53 + .17 * i, .01) for i in range(6)]
        for a in (-.8, .8): silindir(a, 0, 1.7, 1.86, .56, "Gri", n=12, uzak=False, ust=False); silindir(a, 0, 1.7, 1.72, .5, "Siyah", n=12, uzak=False); [kutu((a, 0, 1.8), (1.0, .07, .02), "GriKoyu", don=t, uzak=False) for t in (0, 60, 120)]
        [kutu((2.6, s * .3, .35), (1.8, .14, .14), "GriAcik", uzak=False) for s in (-1, 1)]


# ================================================================ Prime Living, Ramen, Gold Home
@yurt("PRIMELIVINGDORM")
def _():
    with eksen("PRIMELIVINGDORM"):
        KH, zh, kt, zp = PRIME["KH"], PRIME["zh"], PRIME["kt"], PRIME["zem"]; H = zh + (kt - 1) * KH; rnd = random.Random(33); L0 = K._S["L0"]; EN = PO.EN
        # ---- üst katlar: aralarında 2,7 m'lik yarık kalan iki ayrı gövde (yarık güneyde 6,5 m'ye açılır). "acik" kenarların duvarını aşağıda prime_yuz çizer
        BP = [(-58.4, .3), (-15.7, .3), (-15.7, -17.9), (1.6, -17.9), (1.6, 6.8), (3.5, 6.8), (3.5, 20.2), (-11.2, 20.2), (-15.7, 20.2), (-15.7, 18.7), (-58.4, 18.7)]
        DP = [(8.1, -17.6), (24, -17.6), (24, .3), (69.6, .3), (69.6, 18.7), (24, 18.7), (24, 20.2), (19.5, 20.2), (6.2, 20.2), (6.2, 6.8), (8.1, 6.8)]
        kp = {k - 1: 1 for k in PO.KOPRU}; BK = {i: "acik" for i in (0, 1, 2, 3, 6, 7, 8, 9, 10)} | {4: None, 5: dict(delik={k: (2.2, 4.7, 2.42) for k in kp})}; DK = {i: "acik" for i in (0, 1, 2, 3, 4, 5, 6, 7, 10)} | {8: dict(delik={k: (8.7, 11.2, 2.42) for k in kp}), 9: None}   # delik: köprü kapıları
        for P, KN in ((BP, BK), (DP, DK)): kutle(P, kt - 1, KH, taban=zh, cephe=None, kenar=KN, parapet=1.0)
        # ---- zemin: iki uzun kanat ve iki güney bacağı; ortada içi gezilen giriş holü ve bacakların arasını güney girişine kadar kaplayan geçit
        ac = {i: "acik" for i in range(4)}; [kutle(q, 1, zh, cephe=None, kenar=ac | KN, parapet=0, cati=None) for q, KN in ((dik(-58.4, .3, -15.7, 18.7), {}), (dik(-15.7, -17.9, 1.6, .3), {1: None}), (dik(8.1, -17.6, 24, .3), {3: None}), (dik(24, .3, 69.6, 18.7), {}))]
        gx0, gy0, gx1, gy1 = PO.GECIT; LB = [(-15.7, .3), (gx0, .3), (gx0, gy0), (gx1, gy0), (gx1, .3), (24, .3), (24, 20.2), (19.5, 20.2), (9.4, 20.2), (.3, 20.2), (-11.2, 20.2), (-15.7, 20.2)]; gr = cephe("vitrin", ara=3.35, en=2.6, boy=2.45, den=.72, say=3, gir=.15, denizlik=False)
        kutle(LB, 1, zh, cephe=None, kenar={7: gr, 9: gr} | {i: "acik" for i in (0, 1, 2, 3, 4, 5, 6, 8, 10, 11)}, parapet=0, cati="DuzCati", esya=False)
        # ---- cepheler. s: duvar boyunca metre (dışarıdan bakınca soldan sağa)
        dogu = lambda b: b == "D"; u = 14.9 / 5
        for b in "BD":
            x0, x1 = (-58.4, -15.7) if b == "B" else (24, 69.6); N, G = PO.KUZEY[b], PO.GUNEY[b]; sg = PO.SON / 2 - .1; ek = lambda i: PO.EN_DAR if i == PO.TEK else EN
            Yk = prime_yuz((x1, 18.7), (x0, 18.7), [(x1 - x, EN) for i, x in enumerate(N) if i != PO.SERIT[b]], rnd=rnd)
            prime_yuz((x0, .3), (x1, .3), sorted((x - x0, ek(i)) for i, x in enumerate(G)), [(sg if b == "B" else x1 - x0 - sg, 1.15)], rnd=rnd)
            uc = [(9.75, 2.7), (13.05, 2.9), (16.65, 3.1)]   # kanat ucu: kuzeyde dairenin ikinci penceresi, güney yarısında panjurlu merdiven
            if b == "B": prime_yuz((x0, 18.7), (x0, .3), [(18.7 - PO.YAN, EN)], uc, rnd=rnd)
            else: prime_yuz((x1, .3), (x1, 18.7), [(PO.YAN - .3, EN)], [(18.4 - s, e) for s, e in uc], rnd=rnd)
            # bacak: dış yüzde 4 pencere ve güney ucunda köşeyi dönen panjur, uçta merdiven boşluğu, iç yüzde (yalnız üst katlar) 6 pencere
            yb = -17.9 if b == "B" else -17.6; D = PO.BACAK_DIS[b]; I = PO.BACAK_IC[b]
            if b == "B": prime_yuz((-15.7, .3), (-15.7, yb), [(.3 - y, EN) for y in D], [(.3 - yb - sg, 1.15)], rnd=rnd); prime_yuz((-15.7, yb), (1.6, yb), (), [(1.7, 2.5), (4.75, 2.8), (8.0, 2.8)]); prime_yuz((1.6, yb), (1.6, 6.8), [(y - yb, EN) for y in I], k0=1, rnd=rnd)
            else: prime_yuz((24, yb), (24, .3), [(y - yb, EN) for y in D], [(sg, 1.15)], rnd=rnd); prime_yuz((8.1, yb), (24, yb), (), [(15.9 - s, e) for s, e in ((1.7, 2.5), (4.75, 2.8), (8.0, 2.8))]); prime_yuz((8.1, 6.8), (8.1, yb), [(6.8 - y, EN) for y in I], k0=1, rnd=rnd)
            # girişin iki yanındaki kütleler (zemini camekan, LB çizer)
            a, c = (3.5, -11.2) if b == "B" else (19.5, 6.2); prime_yuz((a, 20.2), (c, 20.2), [(a - x, EN) for x in PO.ORTA[b]], k0=1, rnd=rnd)
            # yağmur boruları: fotoğrafta kulenin yanındaki ilk pencereden sonra, merdiven camının yanında, uca doğru üçüncü pencereden sonra ve yarığa bakan yan duvarda; güney ve bacaklar tahmin
            nk = lambda i, j: (x1 - (N[i] + N[j]) / 2); sr = PO.SERIT[b]; dd = 1 if b == "D" else -1
            for s in (nk(0, 1) if b == "D" else nk(10, 11), x1 - (N[sr] - dd * 1.55), nk(8, 9) if b == "D" else nk(2, 3)): boru_inis((x1, 18.7), (x0, 18.7), s, H + .9)
            for i, j in ((1, 2), (5, 6), (8, 9)): boru_inis((x0, .3), (x1, .3), (G[i] + G[j]) / 2 - x0, H + .9)
            bp = ((-15.7, .3), (-15.7, yb), .3 - (D[1] + D[2]) / 2) if b == "B" else ((24, yb), (24, .3), (D[1] + D[2]) / 2 - yb); boru_inis(*bp, H + .9)
            ip = ((1.6, yb), (1.6, 6.8), (I[2] + I[3]) / 2 - yb) if b == "B" else ((8.1, 6.8), (8.1, yb), 6.8 - (I[2] + I[3]) / 2); boru_inis(*ip, H + .9, zh + .05)
        boru_inis((3.5, 6.8), (3.5, 20.2), 12.6, H + .9, zh + .05); boru_inis((6.2, 20.2), (6.2, 6.8), .8, H + .9, zh + .05)
        # ---- yarık: 2. kat köprüsü (eski modelden), en üst kattaki beyaz köprü ve altında çatıya kadar çıkan cam şaft
        kutle(dik(3.45, 8.6, 6.25, 13), 1, KH, taban=zh, kenar={1: "acik", 3: "acik"}, cephe=cephe("petrol", ara=1.35, en=1.33, boy=KH - .1, den=.04, bos=.02, gir=.02, denizlik=False), parapet=.12, cati="DuzCati", esya=False)
        ks = cephe("koyu", say=1, ara=1, en=2.3, boy=1.75, den=.72, bos=.02, gir=.07, denizlik=False); kutle(dik(3.45, 8.6, 6.25, 13), 1, KH, taban=zh + (PO.KOPRU[1] - 1) * KH, kenar={0: ks, 1: "acik", 2: ks, 3: "acik"}, cephe=None, parapet=1.0, tavan=True, esya=False)
        cam = lambda L, h=KH, pay=.62: cephe("petrol", ara=1, en=L - pay, boy=h - .06, den=.03, bos=.01, gir=.04, denizlik=False, say=1)
        sf = dik(3.45, 9.35, 5.05, 12.35); kutle(sf, 6, KH, taban=zh + KH, duvar="GriAcik", cephe=None, kenar={0: cam(1.6, pay=.42), 1: cam(3.0, pay=.42), 2: cam(1.6, pay=.42), 3: "acik"}, parapet=0, cati=None, esya=False)
        for p, q in ((sf[0], sf[1]), (sf[1], sf[2]), (sf[2], sf[3])): Y = _Yuz(p, q); [Y.dort(L0, "GriKoyu", 0, Y.L, zh + KH * (1 + i / 2) - .012, zh + KH * (1 + i / 2) + .012, .012) for i in range(1, 12)]
        # ---- kuzeydeki iki cam asansör kulesi: her yüzde iki bölme, kat başına iki sıra; köşeler açık gri kompozit, tepede alın ve silme
        for x0, x1 in ((-16.1, -11.2), (19.5, 24.4)):
            b = x0 < 0; T = [(x0, 18.5), (x1, 18.5), (x1, 20.2), (x1, 22.1), (x0, 22.1)] if b else [(x0, 18.5), (x1, 18.5), (x1, 22.1), (x0, 22.1), (x0, 20.2)]   # girişten yana olan yüzün yarısı kütlenin içinde
            yz = ((2, 1.9), (3, 4.9), (4, 3.6)) if b else ((1, 3.6), (2, 4.9), (3, 1.9)); kutle(T, kt, KH, zemin_h=zh, duvar="GriAcik", cephe=None, kenar={0: "acik", 1 if b else 4: "acik"} | {i: [cam(L, zh, .4 if L < 2 else .62), cam(L, KH, .4 if L < 2 else .62)] for i, L in yz}, parapet=.4, esya=False)
            for p, q in ((T[i], T[(i + 1) % 5]) for i, _ in yz): Y = _Yuz(p, q); [Y.dort(L0, "GriKoyu", 0, Y.L, z - .012, z + .012, .012) for k in range(kt) for z in ((zh + k * KH, zh + (k + .5) * KH) if k < kt - 1 else (zh / 2,))]
            plaka(dik(x0 - .05, 18.45, x1 + .05, 22.15), H + .32, H + 1.1, "GriAcik"); plaka(dik(x0 - .32, 18.2, x1 + .32, 22.42), H + 1.1, H + 1.28, "BeyazKirli")
        # ---- uzun kanatların merdiven camı: iki yanda beyaz kanatçık, her katta dışa açılan bir kanat, çatıda beyaz kutu, zeminde küçük saçaklı gri servis kapısı
        for b, dd in (("B", 1), ("D", -1)):
            x = PO.KUZEY[b][PO.SERIT[b]]; Y = _Yuz((x + 1.2, 18.7), (x - 1.2, 18.7))
            for s in (.17, 2.23): Y.cita(L0, "Beyaz", s - .17, s + .17, 0, H + 2.5, 0, .45); Y.dort(K._S["L1"], "Beyaz", s - .17, s + .17, 0, H + 2.5, .4)
            for k in range(kt): z0 = 2.75 if k == 0 else zh + (k - 1) * KH + .02; z1 = zh if k == 0 else zh + k * KH; pencere(x, 18.7, z0, 1.7, z1 - z0 - .02, "petrol", 90, None); z = z1 - .08; k and [_cift_levha([Y(.42, z, .08), Y(1.98, z, .08), Y(1.98, z - .42, .72), Y(.42, z - .42, .72)], "GriAcik", "MaviSoluk")]
            pencere(x, 18.7, H, 1.7, 2.3, "petrol", 90, None); Y.cita(L0, "Beyaz", 0, 2.4, H + 2.3, H + 2.5, 0, .45); xa, xb = sorted((x - dd * 1.2, x + dd * 3.4)); kutle(dik(xa, 13.4, xb, 18.68), 1, 2.4, taban=H, cephe=None, parapet=.12, esya=False)
            Y.cita(L0, "Gri", .36, 2.04, .06, 2.25, .0, .05); [Y.cita(L0, "GriKoyu", s - .03, s + .03, .12, 2.2, .05, .065, "on") for s in (1.2,)]; Y.cita(L0, "Metal", 1.3, 1.36, .95, 1.25, .05, .12); _cift_levha([Y(.3, 2.72, .06), Y(2.1, 2.72, .06), Y(2.1, 2.42, .85), Y(.3, 2.42, .85)], "Metal", "GriKoyu")
        # ---- kuzeydeki ana giriş: basamaklar, iki yanda rampa, taş kaplı saçak (dik alın, altında içerlek bant), kutu harf yazı, arma, bayraklar
        x0, x1 = .3, 9.4; plaka(dik(x0, 20.2, x1, 23.95), 0, zp, "BetonKoyu", ust="GriKoyu", kati=True); merdiven((x0 + x1) / 2, 23.95, x1 - x0, 4, 90, zp / 4, .34, "GriOrta")
        saha_kusak(x0 + .28, 20.2, x1 - .28, 24.0, 3.3, 3.8, "PanelKahve", ara=.91); saha_kusak(x0, 20.2, x1, 24.28, 3.8, 5.4, "PanelKahve", ara=.91); plaka(dik(x0 - .05, 20.2, x1 + .05, 24.33), 5.4, 5.47, "PanelKahve", ust="BeyazKirli", uzak=False)
        [tas_ayak(x, 23.58, .75, zp, 3.3) for x in (x0 + .72, 3.35, x1 - .72)]; [silindir(x, y, 3.27, 3.31, .13, "SariAcik", n=8, uzak=False) or kutu((x, y, 3.285), (.34, .34, .02), "GriKoyu", uzak=False) for x in (1.3, 3.1, 4.85, 6.6, 8.4) for y in (21.1, 22.6)]
        kutu_harf("PRIME LIVING", 4.85, 24.3, 4.62, .76, "MorMavi", "Beyaz", 90, .15, .028, 1.16); aslan(4.45, 24.0, 5.47, 1.75, 90); bayraklar([.5, 1.3, 2.1, 2.9, 6.4, 7.3, 8.2, 9.1], 21.6, 5.47)
        for s in (-1, 1): a = x0 if s < 0 else x1; rampa(a, 21.4, a + s * 5.2, 21.4, 1.5, zp, .02, "Beton"); korkuluk([(a, 22.2), (a + s * 2.6, 22.2)], zp * .75, .95, "GriAcik", 1.3, 2); korkuluk([(a + s * 2.6, 22.2), (a + s * 5.2, 22.2)], zp * .25, .95, "GriAcik", 1.3, 2)
        for i, x in enumerate([-10.4, -9.7, -9.1, -8.2, -7.6, -6.9, -6.3, 15.4, 16.1, 16.8, 17.4, 18.3, 18.9]): bisiklet(x, 21.35 if i % 3 else 21.5, 82 + (i * 37) % 17, ("Kirmizi", "Siyah", "Mavi", "GriAcik", "Yesil", "Turuncu")[i % 6])
        kapi_uzak((9.38, 20.24), (.32, 20.24), zp, 3.3)
        # ---- güney girişi: bacakların arasında, sade gri panel saçak, üstünde cam korkuluklu teras; geçidin çatısında ışıklık
        plaka(dik(gx0 + .05, -16.9, gx1 - .05, gy0), 0, zp, "BetonKoyu", ust="GriKoyu", kati=True); merdiven(4.85, -16.9, 6.4, 4, 270, zp / 4, .34, "GriOrta"); saha_kusak(gx0 + .1, -17.35, gx1 - .1, gy0, 3.2, 4.25, "Gri", "GriKoyu", 1.05, ust="Beton"); K._cap_c([K._g(p) for p in dik(gx0 + .1, -17.35, gx1 - .1, gy0)], K._z(4.25))
        [kutu((x, -17.1, (zp + 3.2) / 2), (.3, .3, 3.2 - zp), "Gri", kati=True) for x in (gx0 + .4, gx1 - .4)]; [kutu((x, y, 3.185), (.34, .34, .03), "SariAcik", uzak=False) for x in (2.6, 4.85, 7.1) for y in (-16.4, -14.9)]; kapi_uzak((gx0 + .1, gy0 - .04), (gx1 - .1, gy0 - .04), zp, 3.2)
        korkuluk([(gx0 + .15, gy0), (gx0 + .15, -17.25), (gx1 - .15, -17.25), (gx1 - .15, gy0)], 4.25, 1.0, "GriAcik", 1.6, 1); [_levha(L0, K._g(p), K._g(q), K._z(4.32), K._z(5.12), "MaviSoluk") for p, q in (((gx0 + .15, -17.25), (gx1 - .15, -17.25)),)]
        ix0, iy0, ix1, iy1 = PO.ISIKLIK; plaka(dik(ix0 - .25, iy0 - .25, ix1 + .25, iy1 + .25), zh - .02, zh + .75, "Beyaz", ust="Beyaz", ic=[dik(ix0, iy0, ix1, iy1)], kati=True); K._cap_c([K._g(p) for p in dik(ix0, iy0, ix1, iy1)], K._z(zh + .75))
        [K._dortgen(M, "MaviGri", [(*K._g(p), K._z(zh + .7)) for p in dik(ix0, iy0, ix1, iy1)], [(.5, .7)] * 4) for M in (L0, K._S["L1"])]; [kutu(((ix0 + ix1) / 2, iy0 + (iy1 - iy0) * i / 6, zh + .77), (ix1 - ix0, .06, .06), "GriAcik", uzak=False) for i in range(1, 6)]; kutu(((ix0 + ix1) / 2, (iy0 + iy1) / 2, zh + .775), (.06, iy1 - iy0, .06), "GriAcik", uzak=False)
        # ---- çatı: iç köşelerde merdiven ve makine odası, merkezî soğutma, güneş enerjisi, kuzey kenarda ince korkuluk
        for q in (dik(-15.6, .5, -7.6, 8.5), dik(15.8, .5, 23.8, 8.5)): kutle(q, 1, 2.9, taban=H, cephe=None, parapet=.3, esya=False)
        for x, y, d in ((-26, 4.2, 0), (-21, 4.2, 0), (-2.2, 4, 90), (33, 4.2, 0), (38, 4.2, 0), (11.5, 4, 90)): cati_sogutma(x, y, H, d)
        [korkuluk([(a, 18.55), (b_, 18.55)], H + 1.05, .45, "GriAcik", 3.2, 1) for a, b_ in ((-58, -38.2), (48.4, 69.2))]
        gunesler(-56, -34, 12, 9, H); gunesler(-56, -34, 7, 9, H); gunesler(50, 66, 10, 7, H); gunesler(9.5, 22.5, -8, 5, H); gunesler(-14, 0, -11, 5, H)
        # ---- batıda bitmemiş iki katlı blok: üst bandı koyu gri kaplı, boşlukları camsız
        x0, y0, x1, y1 = -54, -33, -20, -2.2; ks = [(x0 + .4 + i * (x1 - x0 - .8) / 4, y0 + .4 + j * (y1 - y0 - .8) / 3) for i in range(5) for j in range(4)]; kolonlar(ks, 0, 7.6, .6, "BeyazKirli"); plaka(dik(x0, y0, x1, y1), 3.75, 4.6, "Beyaz", ust="Beton", kati=True); plaka(dik(x0, y0, x1, y1), 7.6, 8.9, "Antrasit", ust="DuzCati", kati=True); P = dik(x0, y0, x1, y1)
        for p, q in zip(P, P[1:] + P[:1]): Y = _Yuz(p, q); n = round(Y.L / 2.4); [Y.dort(L0, "Siyah", Y.L * i / n - .012, Y.L * i / n + .012, 7.6, 8.9, .008) for i in range(1, n)]; Y.dort(L0, "GriKoyu", 0, Y.L, 4.16, 4.19, .008)
        kutle(dik(x0 + 9, y0 + 8, x1 - 5, y1 - 4), 2, 3.75, duvar="Beton", cephe=cephe("koyu", ara=4.6, en=3.2, boy=2.4, den=.6, denizlik=False), cati=None, parapet=0, esya=False)
        for x, y, h, r in ((x0 + 4, y0 + 3, .9, "Tugla"), (x0 + 5.6, y0 + 3.2, .55, "Tugla"), (x1 - 3, y0 + 4, .7, "Beton")): kutu((x, y, h / 2 + .1), (1.2, .9, h), r, don=12, kati=True); kutu((x, y, .05), (1.25, .95, .1), "Ahsap", don=12, uzak=False)
        merdiven(x1 - 2.2, y1 + .02, 2.6, 3, 90, .16, .3, "Beton")
        # ---- doğuda iki katlı market ve lokanta: çatıda kahverengi bant, güneyi çizgili beyaz panel, üstü camsız açıklık, caddeye bakan yüzü camlı
        M = dik(29, -23.5, 57, -.5); kutle(M, 2, 3.9, cephe=None, kenar={0: "acik", 1: "acik", 2: None, 3: "acik"}, parapet=.6, bant=("Kahve", .9, .12)); G = lambda s, en, a, b_, t, **k: dict(s=s, en=en, z0=a, z1=b_, tip=t, **k); us = 8.4
        Y = delikli_yuz((29, -23.5), (57, -23.5), 0, us, [G(5.2, 8.4, 4.9, 7.1, "bosluk"), G(14.6, 8.4, 4.9, 7.1, "bosluk"), G(23.4, 6.6, 4.9, 7.1, "bosluk"), G(17.2, 1.9, .1, 2.5, "camekan", cam="camkapi")], zemin=True, harpusta=False)
        [Y.dort(L0, "Siyah", a, b_, .75 + .62 * i, .79 + .62 * i, .012) for i in range(5) for a, b_ in (((0.3, 15.9), (18.5, 27.7)) if .75 + .62 * i < 2.6 else ((.3, 27.7),))]; [Y.dort(L0, "GriOrta", s - .012, s + .012, .4, 3.4, .013) for s in (4, 8, 12, 20.5, 24)]
        Y = delikli_yuz((57, -23.5), (57, -.5), 0, us, [G(3.4, 5.4, .25, 3.1, "camekan"), G(9.2, 5.0, .25, 3.1, "camekan"), G(14.6, 4.6, .12, 3.1, "camekan", cam="camkapi"), G(19.8, 4.4, .25, 3.1, "camekan")] + [G(s, e, 4.7, 7.1, "camekan", cam="koyu") for s, e in ((3.2, 4.4), (9.3, 6.2), (16.0, 5.6), (20.9, 3.0))], zemin=True, harpusta=False)
        [_cift_levha([Y(a, 6.95, .06), Y(a + 1.3, 6.95, .06), Y(a + 1.3, 6.15, .55), Y(a, 6.15, .55)], "MaviGri", "GriKoyu") for a in (7.0, 14.2)]; delikli_yuz((29, -.5), (29, -23.5), 0, us, [G(6, 7, 4.9, 7.1, "bosluk"), G(16, 8, 4.9, 7.1, "bosluk"), G(12, 1.2, .1, 2.3, "camekan", cam="kapi")], zemin=True, harpusta=False)
        tabela((57, -23.5), (57, -.5), 6.4, 3.62, 7.2, .75, "Yesil", "MOLTO SUPERMARKET", "Beyaz", .42); tabela((57, -23.5), (57, -.5), 17, 3.62, 7.2, .75, "Kirmizi", "MIAMI RESTORAN", "Beyaz", .42); tabela((29, -23.5), (57, -23.5), 23.4, 4.25, 7.5, .7, "Kirmizi", "MIAMI CATERING", "Beyaz", .4)
        for y in (-13.5, -9.6, -5.7): kutu((60.3, y, 1.5), (.12, .12, 3.0), "Siyah", kati=True)   # siyah pergola
        [kutu((58.75, y, 3.06), (3.4, .1, .12), "Siyah", uzak=False) for y in np.arange(-13.5, -5.6, .78)]; [kutu((x, -9.6, 3.0), (.12, 8.1, .16), "Siyah") for x in (57.3, 60.3)]
        [klima(29 + s, -.5, z, 90) for s, z in ((3, 2.6), (4.4, 2.6), (3, 1.7), (20, 5.4), (21.6, 5.4))]; [cati_sogutma(x, -8, 7.8, 0) for x in (36, 44)]
        silindir(59.4, -25.2, 0, 5.2, .1, "BeyazKirli", n=8, kati=True)   # direkteki market tabelası
        with yerel(59.4, -25.2, -38, 0): kutu((0, 0, 6.35), (4.3, .22, 2.3), "Yesil"); [yazi("Molto", 0, s * .115, 6.4, 1.05, "Beyaz", 90 * s, .01) for s in (-1, 1)]


def yangin(p, q, s, z0, z1): serit(ara_nokta(p, q, s - .5), ara_nokta(p, q, s + .5), z0, z1, "Metal", .8)


@yurt("RAMENDORM", duvar_klima=False)
def _():  # bugünkü boyası (Gold Home'un Nisan 2026 fotoğrafının solunda): beyaz yazı duvarı, yanda koyu ve beyaz dilimler
    with yerel(-444.6, 683.0, 17.2):
        KH, kt = 3.0, 7; H = kt * KH; koyu, cer = "KoyuArduvaz", "MaviGri"; pen = lambda n, ara=3.8: cephe("ikili", ara=ara, en=1.5, boy=1.2, den=.95, say=n, bos=.2, denizlik=False); ky = dict(klima=.97, yer="sol", boru="Gri", kat=kt, kat_h=KH, parapet=.7, esya=False)
        # güney blok: önünde balkon ızgarası, güneydoğu köşesi içeri çekik
        y0, yb, xk, xn = -9.8, -8.4, 17.6, 23.5; n = 9; x0 = -17.9; ar = (xk - x0 - .5) / n; kutle(dik(x0, yb, xk, 4), kt, KH, duvar="BeyazKirli", cephe=None, kenar={0: cephe("balkon", ara=ar, en=2.0, boy=2.2, den=.06, say=n, bos=.05, denizlik=False)}, parapet=.7, esya=False); govde(dik(-18, yb + .1, -10, 4), duvar=koyu, cephe=None, kenar={3: pen(3, 4.0)}, **ky)
        for i in range(n + 1): kutu((x0 + .25 + ar * i, y0 + .16, H / 2 + .35), (.5, .32, H + .7), cer); kutu((x0 + .25 + ar * i, (y0 + yb) / 2 + .15, H / 2), (.16, yb - y0 - .3, H), "BeyazKirli", uzak=False)
        for i in range(1, n, 2): kutu((x0 + .25 + ar * i, y0 - .06, H / 2 + 1.5), (.1, .1, H - 3), "GriKoyu", uzak=False)   # yağmur boruları
        for k in range(1, kt + 1):
            z = k * KH; plaka(dik(x0, y0 + .3, xk, yb), z - .16, z + .06, "BeyazKirli", uzak=False); a, b = (z - .4, z + .14) if k < kt else (z - .35, z + .7); kutu(((x0 + xk) / 2, y0 + .16, (a + b) / 2), (xk - x0, .29, b - a), cer)
            if k < kt:
                for y in (.32, .5, .68, .86, 1.04): K._cubuk(K._g((x0, y0 + .12)), K._g((xk, y0 + .12)), K._z(z + y), .022, "GriAcik")
        serit((xk, y0), (xk, -3.6), 0, H + .7, "Beyaz", .06); serit((xk, -3.6), (xn, -3.6), 0, H + .7, "Beyaz", .06); serit((x0, yb), (x0, y0), 0, H + .7, cer, .0601)
        # yazı duvarı: kırmızı harfler, siyaha yakın alt satırlar, beyaz kenarlı kutu harf
        t = xk + .06; [kutu_harf(h, t, -6.55, 20.1 - i * 1.42, 1.7 if not i else 1.08, "Kirmizi", "BeyazKirli", 0, .16, .06, font="segoescb.ttf" if not i else "arialbd.ttf", uzak=False) for i, h in enumerate("RAMEN")]; [kutu_harf(h, t, -6.65, 12.95 - i * 1.08, .74 if i < 2 else .66, "Siyah", "BeyazKirli", 0, .16, .05, font="arialbd.ttf", aralik=(1.12, 1.16, 1.0)[i]) for i, h in enumerate(("ÖĞRENCİ", "YURDU", "DORMITORY"))]
        [uzak_harf(h, xk + .12, -6.55, 20.1 - i * 1.42, 1.5 if not i else 1.1, "Kirmizi", 0) for i, h in enumerate("RAMEN")]; yalniz_uzak(lambda: [serit((xk + .06, -6.6 - w), (xk + .06, -6.6 + w), 12.7 - i * 1.08, 13.2 - i * 1.08, "Siyah", .03) for i, w in enumerate((2.3, 1.9, 2.4))])
        # iki kanat: köşeden arkaya 1 koyu, 2 beyaz, 3 koyu, 2 beyaz, 1 koyu pencere sırası; her pencerenin sol üstünde dış ünite
        dg = ((-3.6, .2, 1), (.2, 7.8, 2), (7.8, 19.2, 3), (19.2, 26.8, 2), (26.8, 30.7, 1)); bt = ((4, 11.6, 2), (11.6, 23, 3), (23, 32, 2))
        for i, (a, b, m) in enumerate(dg): govde(dik(8.3 if i else xk - .1, a, xn, b), duvar="Beyaz" if i % 2 else koyu, cephe=None, kenar={1: pen(m), 3: pen(m) if i else None, 2: pen(3, 4.6) if i == 4 else None}, **ky)
        for i, (a, b, m) in enumerate(bt): govde(dik(-18, a, -1.5, b), duvar=koyu if i % 2 else "Beyaz", cephe=None, kenar={1: pen(m), 3: pen(m), 2: pen(3, 4.8) if i == 2 else None}, **ky)
        [gunesler(xa + 1.5, xb - 1.5, 9 + j * 3.6, 4, H) for xa, xb in ((8.3, 23.5), (-18, -1.5)) for j in range(6)]; kutle(dik(-10, -3, -3, 3), 1, 2.8, taban=H, cephe=None, duvar="Beyaz", parapet=.3, esya=False)
        # zemin: girişin iki yanında basamak, lacivert çerçeveli dükkanlar
        plaka(dik(-18, -13.4, 21, -9.85), 0, .45, "Beton", kati=True); korkuluk([(21, -9.9), (21, -13.3), (8, -13.3)], .45, .95, "GriAcik", 2, 3); korkuluk([(3, -13.3), (-4.6, -13.3)], .45, .95, "GriAcik", 2, 3); yalniz_yakin(lambda: [merdiven(5.5, -13.4, 4, 3, 270), merdiven(-8.2, -13.4, 6.4, 3, 270)])
        kutle(dik(10.5, -12.2, 21.6, -3.7), 1, 3.1, taban=.45, duvar=koyu, cephe=cephe("vitrin", ara=2.7, en=2.4, boy=2.3, den=.15), parapet=.5, esya=False); tabela((21.6, -12.2), (21.6, -3.7), 4.25, 3.55, 8.3, .86, "Lacivert", "AKTAŞ MARKET", "Bej", .52); tabela((10.5, -12.2), (21.6, -12.2), 5.5, 3.55, 10.9, .86, "Lacivert", "AKTAŞ MARKET", "Bej", .52)
        kutle(dik(-15.5, -9.9, 10.4, -8.6), 1, 2.75, taban=.45, duvar="MaviKoyu", cephe=cephe("vitrin", ara=2.8, en=2.45, boy=2.2, den=.12), parapet=0, cati=None, esya=False); serit((-17.6, -9.9), (10.5, -9.9), 2.72, 3.3, "MaviKoyu", .16); [yazi(m, x, -10.08, 3.0, .32, "Beyaz") for m, x in (("RAMEN", -8.2), ("FOTOKOPİ KIRTASİYE", 1.2), ("KUAFÖR", 7.4))]; pencere(-8.2, -9.92, .47, 2.6, 2.2, "camkapi", 270, "Kirmizi", .1)
        # kısa, kemerli beyaz giriş saçağı; saçağı delip geçen eğik kırmızı ayaklar
        tonoz(dik(-13, -14.6, -3.4, -10.05), 3.4, .75, "Beyaz", 6, mahya=1); plaka(dik(-13, -14.6, -3.4, -10.05), 3.24, 3.4, "Beyaz")
        for s, x in ((-1, -13.15), (1, -3.25)):
            for y in (-14.1, -12.3, -10.6):
                with yerel(x, y, 90): kutu((0, 0, 2.35), (.3, .3, 4.7), "Kirmizi", egim=s * 6, kati=True, uzak=False)
        # soldaki camlı kafe terası: krem kaburgalı eğik örtü
        with yerel(-15.7, -11.8): camcephe([(-2.1, 1.7), (-2.1, -1.5), (1.9, -1.5)], .47, 2.6, "camduvar", 1.6, 3); yuzey([(-2.3, -1.8, 2.7), (2.1, -1.8, 2.7), (2.1, 1.95, 3.35), (-2.3, 1.95, 3.35)], "SariAcik", cift=True); [cubuk((x, -1.8, 2.74), (x, 1.95, 3.39), .05, "Bej") for x in (-2.25, -1.15, -.05, 1.05, 2.05)]; kutu((-.1, -1.82, 2.66), (4.5, .1, .16), "KahveKoyu", uzak=False)
        # market çatısındaki sarı çerçeveli reklam panosu
        with yerel(18.7, -6.9):
            [kutu((-.1, y, 4.6), (.14, .14, 1.6), "GriKoyu", uzak=False) for y in (-2.4, 0, 2.4)]; kutu((0, 0, 7.1), (.24, 6.3, 4.5), "Hardal"); kutu((.13, 0, 7.15), (.06, 5.9, 3.9), "BeyazKirli"); kutu((.17, 0, 8.78), (.04, 5.9, .64), "Kirmizi", uzak=False); yazi("Service is Our Business", .2, 0, 8.78, .3, "Beyaz", 0, .01); kutu((.17, 0, 5.32), (.04, 5.9, .5), "Sari", uzak=False); yazi("RAMEN", .2, -1.7, 5.32, .3, "Kirmizi", 0, .01); yazi("ÖĞRENCİ YURDU", .2, 1.0, 5.32, .24, "Siyah", 0, .01)
            [kutu((.17, -1.95, 7.75 - i * .72), (.05, 1.5, .5), r, uzak=False) for i, r in enumerate(("TuruncuKoyu", "MaviKoyu", "Kirmizi"))]
            for i, (r, tn, sc) in enumerate((("BeyazKirli", "Bakir", "KahveKoyu"), ("Mavi", "Bakir", "Siyah"), ("GriKoyu", "Kahve", "Siyah"), ("Pembe", "SeftaliSoluk", "KahveKoyu"), ("Kirmizi", "Bakir", "Siyah"))):   # panodaki beş öğrenci
                y = -.75 + i * .76; h = .1 * (i % 2); [kutu((.17, y, z), (o, en, by), c, uzak=False) for z, by, en, o, c in ((5.9, .7, .4, .03, "MaviKoyu" if i % 2 else "Siyah"), (6.6 + h / 2, .76 + h, .56, .05, r), (7.02 + h, .2, .2, .04, tn))]; yuvarlak((.17, y - .3), (.17, y + .3), .3, 7.27 + h, .24, sc, .03, 8); yuvarlak((.17, y - .3), (.17, y + .3), .3, 7.21 + h, .17, tn, .045, 8)


@yurt("HOMEDORM", duvar_klima=False)
def _():  # Nisan 2026 fotoğrafı: gövde 7 kat, geri çekilmiş 2 kat, köşede 9 pencereli merdiven kulesi
    with eksen("HOMEDORM"):
        KH, kt = 3.0, 7; H = kt * KH; UH = 3.1; T = H + 2 * UH; r = "Bej"; pen = lambda n, ara: cephe("ikili", ara=ara, en=1.3, boy=1.3, den=.95, say=n, bos=.3, denizlik=False); wc = cephe("kucuk", ara=3, en=.7, boy=.75, den=1.45, say=1, denizlik=False)
        P = [(-14.7, -16.7), (-14.6, -25.1), (18.2, -25.1), (18.2, -16.5), (25.4, -16.5), (25.4, 14.1), (19.6, 14.1), (19.6, 22.2), (-13.5, 22.2), (-13.4, 14.6), (-23.4, 14.6), (-23.4, -16.7)]
        govde(P, pervaz=(.1, "Beyaz"), klima=.96, yer="sol", boru="BejTas", kat=kt, kat_h=KH, duvar=r, cephe=None, kenar={0: wc, 1: pen(8, 4.05), 4: pen(8, 3.75), 5: wc, 6: wc, 7: pen(8, 4.05), 8: wc, 9: pen(2, 4.2), 10: pen(8, 3.8), 11: pen(2, 4.0)}, parapet=.6, esya=False)
        # geri çekilmiş iki kat: aralarda parapeti aşan dikmeler
        U = [(-17.5, -14.5), (-13.6, -14.5), (-13.6, -20.4), (17.9, -20.4), (17.9, -14), (21.4, -14), (21.4, 12.5), (17.6, 12.5), (17.6, 18.4), (-11.8, 18.4), (-11.8, 13), (-17.5, 13)]; uz = {2: 9, 5: 7, 8: 8, 11: 7}
        govde(U, pervaz=(.1, "Beyaz"), kat=2, kat_h=UH, taban=H, duvar=r, cephe=None, kenar={i: pen(m, math.dist(U[i], U[(i + 1) % 12]) / m) for i, m in uz.items()}, parapet=.6, esya=False)
        for i, m in uz.items(): p, q = U[i], U[(i + 1) % 12]; L = math.dist(p, q); [dikme(p, q, min(max(L * j / m, .3), L - .3), .5, .34, H, T + 1.0, r) for j in range(m + 1)]
        # merdiven kulesi: üst üste dikey, üç bölmeli pencereler
        kutle(dik(15.4, -19.8, 20.8, -14.6), 1, T + 2.7, duvar=r, cephe=None, parapet=.5, esya=False); [pencere(18.95, -19.82, 1.0 + k * KH, .85, 1.75, "dar_uzun", 270) for k in range(1, 9)]; pencere(18.95, -19.82, T - .4, .85, 1.75, "dar_uzun", 270); [pencere(20.82, -18.1, H + .9 + k * UH, .85, 1.3, "ikili", 0) for k in range(2)]; dikme((20.8, -19.8), (20.8, -16.5), .25, .5, .25, 0, T + 3.2, r)
        plaka(dik(-9, -10, 11, 9), T, T + 1.3, "Beyaz", ust="Trapez"); [gunesler(-16.5, -10, y, 3, T) for y in (-12, -7, -2, 3, 8)]; [gunesler(-10, 14, y, 6, H) for y in (-22.6,)]
        # güney dükkanları: her biri kendi tabelası ve gölgeliğiyle
        kutle(dik(-14.4, -31.6, 18, -25), 1, 3.0, duvar="KahveKoyu", cephe=cephe("vitrin", ara=3.2, en=2.9, boy=2.4, den=.2), parapet=.15, esya=False); D0, D1 = (-14.8, -32.6), (18.4, -32.6); sacak(dik(-14.8, -32.6, 18.4, -25.1), 3.1, .16, "BeyazKirli")
        yuzey([(-14.8, -34.4, 2.45), (-8.2, -34.4, 2.45), (-8.2, -31.7, 3.3), (-14.8, -31.7, 3.3)], "Hardal", cift=True); [kutu((-14.6 + i * .42, -34.42, 2.33), (.34, .05, .34 + .1 * (i % 2)), "AhsapAcik" if i % 3 else "Hardal", uzak=False) for i in range(16)]; kolonlar([(-14.6, -34.3), (-8.4, -34.3)], 0, 2.5, .14, "Kahve"); kutu((-11.5, -34.5, 3.0), (3.4, .22, 1.15), "TuruncuKoyu"); yazi("BÜFE", -11.5, -34.62, 3.0, .62, "Beyaz")   # hasır saçaklı büfe
        tabela(D0, D1, 12.6, 3.9, 11, 1.35, "Siyah", None, cik=.3); yazi("GOLD HOME", -2.2, -32.93, 4.08, .55, "Altin"); yazi("FITNESS CENTER", -2.2, -32.93, 3.5, .24, "Altin"); [yuvarlak(D0, D1, s, 3.95, .36, "Altin", .32, 10) for s in (8.1, 17.1)]
        yuzey([(-7.9, -34, 2.55), (3.4, -34, 2.55), (3.4, -32.5, 3.2), (-7.9, -32.5, 3.2)], "Bordo", cift=True)
        [cubuk((a, -32.5, z), (18.3, -32.5, z), .025, "Siyah") for a in (3.8,) for z in (3.75, 4.15)]; [kutu((x, -32.5, 3.75), (.05, .05, 1.0), "Siyah", uzak=False) for x in np.arange(3.8, 18.4, 1.8)]; kutu_harf("SANAT", 7, -32.55, 3.98, .85, "Kirmizi", "Bordo", 270, .16, .03, font="arialbd.ttf"); [yuvarlak(D0, D1, s, 3.95, .34, c, .1, 10) for s, c in ((25.2, "Beyaz"), (26.7, "Kirmizi"), (28.2, "Hardal"), (29.7, "Kirmizi"), (31.2, "Beyaz"))]
        yuzey([(10.6, -34.6, 2.5), (18.4, -34.6, 2.5), (18.4, -32.5, 3.1), (10.6, -32.5, 3.1)], "MaviGri", cift=True); kolonlar([(10.8, -34.5), (14.5, -34.5), (18.2, -34.5)], 0, 2.5, .09, "MaviKoyu")
        for x in (1.2, 6.8): silindir(x, -34.6, 0, 2.6, .04, "GriAcik", n=6, uzak=False); kirma(dik(x - 1.3, -35.9, x + 1.3, -33.3), 2.35, .5, "Beyaz", .1, kal=.16)   # beyaz şemsiyeler
        # köşede iki ayaklı büyük tabela, önünde bej trafo binası, arkasında yeşil paravan
        kolonlar([(33.4, -21), (39.4, -21)], 0, 10.9, .6, "BeyazKirli", yuvarlak=True); kutu((36.6, -21.5, 8.7), (10.8, .4, 3.4), "BeyazKirli"); [kutu((36.6, -21.5, 8.7 + s * 1.72), (11, .46, .12), "Antrasit") for s in (-1, 1)]
        for y, yn, s in ((-21.72, 270, 1), (-21.28, 90, -1)):
            yazi("GOLD HOME", 36.6 + 1.2 * s, y, 8.7, 1.3, "Altin", yn, .05); [yuzey([(36.6 + s * (u - 3.9), y - s * .03, 8.0 + v) for u, v in P], "Altin", cift=True) for P in ([(-.9, 0), (-.5, 0), (-.5, .7), (-.9, .5)], [(-.35, 0), (.35, 0), (.35, 1.1), (0, 1.5), (-.35, 1.1)], [(.5, 0), (.9, 0), (.9, .5), (.5, .7)])]
        kutu((36.4, -21, 5.6), (2.9, .16, 2.2), "Siyah"); yazi("KIZ - ERKEK YURDU", 36.4, -21.1, 6.1, .26, "Altin"); yazi("GOLD HOME", 36.4, -21.1, 5.4, .34, "Beyaz")
        T_ = dik(24, -24.2, 30, -19.2); kutle(T_, 1, 3.0, duvar="Bej", cephe=None, parapet=0, cati=None, esya=False); plaka(dik(23.7, -24.5, 30.3, -18.9), 3.0, 3.25, "BeyazKirli"); serit((30, -23), (30, -20.6), .1, 2.3, "Yesil", .06); [serit((x, -24.2), (x + 1.1, -24.2), z, z + .45, "Yesil", .05) for x in (24.8, 27.6) for z in (.5, 2.0)]
        plaka([(31, -17.2), (47, -15.2), (47, -15.0), (31, -17.0)], 0, .7, "BeyazKirli", kati=True); plaka([(31, -17.2), (47, -15.2), (47, -15.05), (31, -17.05)], .7, 2.6, "Yesil", kati=True); kutle(dik(25.2, -14, 30, 12), 1, 3.2, duvar="BeyazKirli", cephe=cephe("vitrin", ara=3.6, en=3, boy=2.4, den=.2), parapet=.4, esya=False, bant=("Kiremit", .5, .1)); tabela((30, -14), (30, 12), 6, 3.55, 6, .8, "Siyah", "BERBER", "Beyaz", .4, .2); tabela((30, -14), (30, 12), 18, 3.55, 7, .8, "Yesil", "KAHVE EVİ", "Beyaz", .4, .2)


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


# ================================================================ yurtların çevresindeki küçük yapılar (kampüs metresi)
@yurt("KRESBAHCE")
def _():  # DAÜ 3'ün yola bakan köşesi: kahverengi ahşap büfe, kırmızı çitli çocuk parkı
    with yerel(-467.5, 385.5, 22):
        kutle(dik(-2.6, -2, 2.6, 2), 1, 2.6, duvar="Bordo", cephe=None, kenar={0: cephe("vitrin", ara=2.4, en=2.0, boy=1.2, den=1.1)}, parapet=0, cati=None, esya=False); kirma([(-2.6, -2), (2.6, -2), (2.6, 2), (-2.6, 2)], 2.6, 1.0, "KoyuKiremit_Cati", .7)
        plaka(dik(-2.6, -4.6, 2.6, -2), 0, .14, "Ahsap", kati=True); kolonlar([(-2.5, -4.5), (2.5, -4.5)], 0, 2.5, .12, "Kahve"); sacak(dik(-2.8, -4.8, 2.8, -2), 2.5, .1, "Kahve"); pencere(1.4, -2, .14, .9, 2.0, "kapi", 270)
        o = [(-3.2, -4.6), (-11.5, -4.6), (-11.5, 3), (-3.2, 3)]
        for a, b in zip(o, o[1:]):
            L = math.dist(a, b); n = round(L / 1.1); y = dik_yon(a, b); [kutu((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, .5), (.09, .09, 1.0), "Kirmizi", uzak=False) for i in range(n + 1)]
            for z in (.4, .85): kutu(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), (.05, L, .1), "Kirmizi", don=y, kati=z > .8)
        for x, y in ((-9.6, -.4), (-8.2, -.4), (-9.6, 1), (-8.2, 1)): kutu((x, y, 1.3), (.1, .1, 2.6), "Mavi", kati=True)   # kaydırak
        plaka(dik(-9.65, -.45, -8.15, 1.05), 1.25, 1.33, "SariAcik", kati=True); besik(dik(-9.6, -.4, -8.2, 1), 2.55, .5, "Kirmizi", .15); kutu((-8.9, -1.6, .72), (.6, 2.7, .06), "Mavi", egim=0); kutu((-8.9, 1.5, .6), (.6, .1, 1.3), "Metal", uzak=False)
        for x in (-6.2, -4.2): cubuk((x, 1.4, 0), (x, .5, 2.1), .04, "Turuncu"); cubuk((x, -.4, 0), (x, .5, 2.1), .04, "Turuncu")
        cubuk((-6.2, .5, 2.1), (-4.2, .5, 2.1), .04, "Turuncu")
        for x in (-5.6, -4.8): kutu((x, .5, .5), (.4, .2, .04), "Siyah", uzak=False); [cubuk((x + s, .5, .5), (x + s, .5, 2.1), .01, "Metal") for s in (-.18, .18)]


@yurt("BEKCIKONUK")
def _():  # misafirhanelerin önündeki geçidin yanında beyaz bekçi kulübesi
    with yerel(-328.6, 447.2, 62):
        kutle(dik(-1.6, -1.2, 1.6, 1.2), 1, 2.45, cephe=cephe("ikili", ara=1.5, en=1.3, boy=1.05, den=1.0, denizlik=False), kenar={2: None}, parapet=0, cati=None, esya=False); plaka(dik(-2, -1.6, 2, 1.6), 2.45, 2.65, "BeyazKirli"); pencere(.6, 1.2, .05, .85, 2.05, "kapi", 90)


@yurt("ALFAMTOTEM")
def _():  # Alfam Vista'nın kavşak ucundaki reklam direği, B blok önündeki taş duvar
    with yerel(-54.3, 183, -18):
        kutu((0, 0, 2.9), (.45, 1.7, 5.8), "GriOrta", kati=True); kutu((0, 0, .15), (.9, 2.2, .3), "Beton", kati=True)
        for s in (0, 180):
            with yerel(0, 0, s): [kutu((.24, 0, z), (.05, 1.45, .8), c) for z, c in ((5.1, "Beyaz"), (4.1, "Kirmizi"), (3.1, "Beyaz"), (2.1, "Kirmizi"))]; yazi("ALFAM", .28, 0, 5.2, .32, "Kirmizi", yon=0); yazi("VISTA", .28, 0, 4.85, .2, "GriKoyu", yon=0)


@yurt("ALFAMDUVAR")
def _():
    P = [(-120.5, 238.4), (-127, 239.6), (-135, 238.2)]
    for a, b in zip(P, P[1:]): L = math.dist(a, b); kutu(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .5), (.35, L + .1, 1.0), "TasKaplama", don=dik_yon(a, b), kati=True); kutu(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.03), (.45, L + .15, .08), "Beton", don=dik_yon(a, b))
