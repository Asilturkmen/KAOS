"""Ekor Vista'nın dış kabuğu: Alfam ofisinin gövdesi, teras döşemesi, ahşap çatı, krem tente ve iki direkli çadır.
  blender -b --factory-startup -P ../kampus/kampus_uret.py -- ../ekor/ekor_dis.py --bina EKOR --fbx <mutlak yol>/Assets/KAOS/Features/Ekor/Models/EkorDis.fbx
Yerel eksen (ekor_plan): x yol boyunca kuzeydoğuya, y yoldan içeri kuzeybatıya. Zemin kattaki kafenin duvarları burada yoktur, ekor.py yapar."""
import math, os, sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kampus"), os.path.dirname(os.path.abspath(__file__))]
import kampus_kit as K
_eski = dict(K.BINALAR)
import bolge_yurtlar as Y
K.BINALAR.clear(); K.BINALAR.update(_eski)
from kampus_kit import *
from bolge_yurtlar import serit, tabela, cubuk, yuzey, pencere, ara_nokta
from ekor_plan import *


@contextmanager
def yalniz_uzak():
    """İçindekiler yalnızca uzak modele girer (yakında yerlerini ekor.py'nin parçaları alır)."""
    a = K._S["L0"]; K._S["L0"] = K._M()
    try: yield
    finally: K._S["L0"] = a


@contextmanager
def yalniz_yakin():
    a = K._S["L1"]; K._S["L1"] = K._M()
    try: yield
    finally: K._S["L1"] = a


@bina("EKOR")
def _():
    with yerel(*YER):
        gri = "BetonKoyu"; X0, X1, Y0, Y1, YO = G["x0"], G["x1"], G["y0"], G["y1"], G["ofis"]
        # üst kat bütün, zeminde ofis (kuzeybatı şeridi) ve kafenin yalnızca kuzeydoğu duvarı
        z = kutle(dik(X0, Y0, X1, Y1), 1, 3.7, taban=3.9, duvar=gri, cephe=None, parapet=1.0, esya=False, tavan=True)
        kutle(dik(X0, YO, X1, Y1), 1, 3.9, duvar=gri, parapet=0, cati=None, cephe=cephe("dar", ara=3.4, en=.8, boy=1.3, den=1.5), kenar={0: "acik", 3: cephe("camduvar", ara=2.35, en=2.2, boy=3.0, den=.12, bos=.35, denizlik=False)})
        kutle(dik(X0, Y0, X1, YO), 1, 3.9, duvar=gri, parapet=0, cati=None, cephe=None, kenar={0: "acik", 2: "acik", 3: "acik", 1: cephe("dar", ara=4, en=1.2, boy=.8, den=2.4, say=1)})
        # üst kat pencereleri: güneydoğu (yol), güneybatı, kuzeybatı
        for x, w in ((5.6, 1.7), (8.0, 1.0), (12.6, .9), (15.1, 3.2), (19.3, 1.2)): pencere(x, Y0, 5.15, w, 1.35, "ikili", 270)
        for y, w in ((8.5, 1.9), (2.2, 1.8), (-.4, 1.8), (-4.0, 2.2)): pencere(X0, y, 5.15, w, 1.35, "ikili", 180)
        for x, w in ((2.2, 2.6), (7.6, 1.2), (11.2, 1.2), (19.5, 1.6)): pencere(x, Y1, 5.15, w, 1.35, "ikili", 90)
        # kırmızı çerçeve: iki yola bakan cephenin tepesi, batı köşesi ve kuzeydoğu ucu
        for p, q in (((X0, Y1), (X0, Y0)), ((X0, Y0), (X1, Y0))): serit(p, q, z + .1, z + 1.2, "Kirmizi", .7)
        kutu((X0 - .35, Y0 - .35, z + .65), (.7, .7, 1.1), "Kirmizi")
        serit((X0, Y1), (X0, Y1 - 1.1), 0, z + 1.2, "Kirmizi", .7); serit((X1 - 1.0, Y0), (X1, Y0), 3.95, z + 1.2, "Kirmizi", .7)
        tabela((X1, Y1), (X0, Y1), X1 - X0 - 4.2, 7.55, 5.2, 1.15, "Kirmizi", "ALFAM", "Beyaz", .74, .15); kutu((X0 + 7.5, Y1 + .1, 7.55), (1.1, .2, 1.15), "GriKoyu"); yazi("A", X0 + 7.5, Y1 + .22, 7.55, .6, "Beyaz", 90, .02)
        tabela((X0, YO), (X0, Y0), 5.2, 4.75, 5.2, .62, "Kirmizi", "EKOR VISTA", "Beyaz", .36, .16)
        # çatı: ortada oluklu sac beşik, kenarda teras
        kutle(dik(4.5, -2.2, 19.0, 8.4), 1, 1.2, taban=z, duvar="GriAcik", cephe=None, cati=None, parapet=0, esya=False); besik(dik(4.5, -2.2, 19.0, 8.4), z + 1.2, .9, "Trapez", .3)
        # kuzeybatıdaki beyaz dış merdiven ve bayrak direkleri
        with yerel(0, Y1 - 9.7):
            for i in range(20): kutu((3 + i * .5, 10.9, .1 + i * .19), (.5, 1.3, .16), "Beyaz", uzak=i % 3 == 0)
            plaka(dik(12.9, 9.7, 17.5, 11.6), 3.65, 3.85, "Beyaz"); korkuluk([(2.8, 11.55), (12.9, 11.55)], 2.2, 1, "Beyaz", 2.5, 2); rampa(2.8, 10.9, 12.9, 10.9, 1.2, 0, 3.7, "Beyaz")
        [silindir(-1.9 - .2 * i, Y1 + .4 + i * 1.3, 0, 7.5, .05, "Beyaz", n=8) for i in range(3)]
        # teras döşemesi (üstünü ekor.py kaplar), yola inen basamaklar, ofisin önündeki taş avludan rampa
        T = TERAS; plaka([(T["x0"], T["y0"]), (T["x1"], T["y0"]), (T["x1"], Y0), (X0, Y0), (X0, T["y1"]), (T["x0"], T["y1"])], 0, KOT, "GriKoyu", ust="KahveKoyu", kati=True)
        merdiven(T["basamak"], T["y0"], 3.0, 3, 270, .15, .34, "Beton"); rampa(T["rampa"], T["y1"] + 2.6, T["rampa"], T["y1"], 2.4, .02, KOT, "BejTas")
        with yalniz_yakin(): plaka([(-7.5, T["y1"]), (X0 - .7, T["y1"]), (X0 - .7, Y1), (-7.5, Y1)], 0, .03, "TasDoseme")
        # kahverengi çatı: duvardan dışa eğimli, güney köşesinde kırılır; önünde krem tente
        a, b = CATI["ic"], CATI["dis"]; k = .16; ex, ey, bx = T["cx"], T["cy"], T["x1"]
        for P in ([(X0, Y0, a), (ex, ey, b), (bx, ey, b), (bx, Y0, a)], [(X0, T["y1"], a), (ex, T["y1"], b), (ex, ey, b), (X0, Y0, a)]):
            P = [(x, y, h + k) for x, y, h in P]; yuzey(P, "GriOrta", kati=True)
            for p, q in zip(P, P[1:] + P[:1]): yuzey([(p[0], p[1], p[2] - k), (q[0], q[1], q[2] - k), q, p], "KahveKoyu", cift=True)
        yuzey([(ex, ey, b + .03), (ex, T["tente"], TENTE), (bx, T["tente"], TENTE), (bx, ey, b + .03)], "Krem")
        n = 14
        for i in range(n): x0, x1 = ex + (bx - ex) * i / n, ex + (bx - ex) * (i + 1) / n; yuzey([(x0, T["tente"], TENTE - .24), (x1, T["tente"], TENTE - .24), (x1, T["tente"], TENTE), (x0, T["tente"], TENTE)], "Krem", cift=True)
        # iki direkli beyaz gerdirme çadır
        N, M_ = 30, 14; xs = [T["cadir"] + (ex - T["cadir"]) * i / M_ for i in range(M_ + 1)]; ys = [T["tente"] + (T["y1"] + .3 - T["tente"]) * j / N for j in range(N + 1)]
        for i in range(M_):
            for j in range(N):
                q = [(xs[u], ys[v], cadir(xs[u], ys[v])) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; yuzey([q[0], q[1], q[2]], "Beyaz"); yuzey([q[0], q[2], q[3]], "Beyaz")
        # yol kenarındaki kule tabela
        with yerel(-16.6, -17.4, 180):
            for y, h in ((-.95, 5.6), (.95, 6.4)): kutu((0, y, h / 2), (.45, .5, h), "GriKoyu", kati=True)
            kutu((0, 0, 5.4), (.3, 1.5, 1.3), "Antrasit"); [cubuk((.17, -.35 * s, 5.0), (.17, .35 * s, 5.85), .035, "BeyazKirli") for s in (-1, 1)]
            for i, m in enumerate(("ALFAM", "MAIN OFFICE", "ALFAM VISTA", "A BLOCK", "B BLOCK", "C BLOCK", "STUDIOS")): zt = 4.3 - i * .56; h = .8 if not i else .46; kutu((.04, 0, zt), (.3, 1.42, h), "Kirmizi"); [yazi(m, .04 + s * .16, 0, zt, .36 if not i else .17, "Beyaz", 0 if s > 0 else 180, .02) for s in (-1, 1)]
        # arkadaki kırmızı sundurma
        sacak(dik(6, 13.5, 19, 17.5), 2.6, .2, "Kirmizi"); kolonlar([(x, y) for y in (13.8, 17.2) for x in (6.3, 12.5, 18.7)], 0, 2.6, .16, "GriKoyu")
        with yalniz_uzak():   # uzaktan: camlar ve koyu teras içi
            for x0, x1 in KOY: K.pencere((x0 + x1) / 2, Y0 - .02, KOT, x1 - x0, 2.8, "camduvar", 270, None)
            for y0, y1 in KOY_B: K.pencere(X0 - .02, (y0 + y1) / 2, KOT, y1 - y0, 2.8, "camduvar", 180, None)
            [kutu((x, ey, (KOT + b) / 2), (.26, .26, b - KOT), "KahveKoyu") for x in DIREK]
            serit((T["x0"], T["y0"]), (T["x1"], T["y0"]), KOT, KOT + 1.0, "GriAcik", .03)
