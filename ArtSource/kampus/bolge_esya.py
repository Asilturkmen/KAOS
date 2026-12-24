"""Kampüste çok kez tekrarlanan eşyalar. Her biri başlangıç noktasında, +x yönüne bakar (araba burnu, bankın önü, durağın yola bakan yüzü)."""
from kampus_kit import *
import kampus_kit as K
from kampus_kit import _dortgen, _cubuk, _S, _g, _z
def kabuk(kesit, renk, uzak=True):
    """x boyunca kesitlerden gövde. kesit: [(x, [(y, z) alttan üste yarım profil])], renk(i, j) -> palet adı."""
    for M in ((_S["L0"], _S["L1"]) if uzak else (_S["L0"],)):
        for i, ((x0, a), (x1, b)) in enumerate(zip(kesit, kesit[1:])):
            for j in range(len(a) - 1):
                for s in (1, -1):
                    P = [(*_g((x0, a[j][0] * s)), _z(a[j][1])), (*_g((x1, b[j][0] * s)), _z(b[j][1])), (*_g((x1, b[j + 1][0] * s)), _z(b[j + 1][1])), (*_g((x0, a[j + 1][0] * s)), _z(a[j + 1][1]))]; _dortgen(M, renk(i, j), P if s < 0 else P[::-1], [(.4, .62)] * 4)
        for (x, p), yon in ((kesit[0], -1), (kesit[-1], 1)):
            h = [(*_g((x, y)), _z(z)) for y, z in p] + [(*_g((x, -y)), _z(z)) for y, z in p[::-1]]; h = [q for k, q in enumerate(h) if q != h[k - 1]]; _dortgen(M, renk(-1 if yon < 0 else len(kesit), 0), h if yon > 0 else h[::-1], [(.4, .55)] * len(h))
def yatay(x, y, z, r, w, renk, n=14, uzak=True):
    """y ekseninde yatan silindir (teker)."""
    for M in ((_S["L0"], _S["L1"]) if uzak else (_S["L0"],)):
        c = [(x + math.cos(t) * r, z + math.sin(t) * r) for t in [i / n * math.tau for i in range(n)]]; q = lambda p, yy: (*_g((p[0], yy)), _z(p[1]))
        for a, b in zip(c, c[1:] + c[:1]): _dortgen(M, renk, [q(a, y + w / 2), q(b, y + w / 2), q(b, y - w / 2), q(a, y - w / 2)])
        _dortgen(M, renk, [q(a, y - w / 2) for a in c]); _dortgen(M, renk, [q(a, y + w / 2) for a in c[::-1]])
def tekerler(xs, w, r=.32, kal=.2):
    for x in xs:
        for s in (-1, 1): yatay(x, s * (w - kal / 2 + .02), r, r, kal, "Siyah", 16); yatay(x, s * (w + .03), r, r * .58, .02, "GriAcik", 10, False)
CAMK = "Antrasit"
def araba(renk, tip):
    w, R = .86, .60; p = lambda x, zb, zm, bel, ust, wu=R, wb=w: (x, [(0, zb), (wb * .92, zb), (wb, zm), (wb * .97, bel), (wu, ust), (0, ust + .03)])
    if tip == "sedan": k = [p(-2.15, .34, .5, .72, .76, .70, .74), p(-2.05, .24, .5, .92, .95, .72), p(-1.45, .2, .5, .95, .98, .74), p(-.82, .2, .5, .95, 1.38), p(-.70, .2, .5, .95, 1.42), p(-.16, .2, .5, .94, 1.44), p(-.08, .2, .5, .94, 1.44), p(.38, .2, .5, .93, 1.40), p(.46, .2, .5, .93, 1.36), p(1.08, .2, .5, .90, .93, .72), p(1.80, .22, .5, .78, .82, .70), p(2.12, .3, .48, .62, .66, .66, .76)]; cam = {2, 3, 4, 6, 8}; tavan = {3, 4, 5, 6, 7}
    else: k = [p(-1.88, .32, .5, .78, .84, .70, .78), p(-1.80, .22, .5, .96, 1.02, .70), p(-1.52, .2, .5, .97, 1.40, .62), p(-1.40, .2, .5, .97, 1.46), p(-.86, .2, .5, .96, 1.50), p(-.78, .2, .5, .96, 1.50), p(-.02, .2, .5, .95, 1.50), p(.06, .2, .5, .95, 1.50), p(.56, .2, .5, .94, 1.45), p(1.22, .2, .5, .92, .96, .72), p(1.72, .24, .5, .78, .82, .70), p(1.94, .3, .48, .62, .66, .66, .76)]; cam = {1, 3, 5, 7, 8}; tavan = {2, 3, 4, 5, 6, 7}
    def r(i, j):
        if j in (0,) or i in (-1, len(k)) and False: return "Siyah"
        if j == 1: return "Antrasit" if i < 0 else renk
        if j == 3 and i in cam | {2}: return CAMK
        if j == 4 and i not in tavan and (1 if tip != "sedan" else 2) <= i <= 8: return CAMK
        return renk
    kabuk(k, r); on, ar = k[-1][0], k[0][0]; tekerler((ar + .82, on - .86), w)
    for s in (-1, 1): kutu((on - .10, s * .56, .60), (.14, .34, .13), "BeyazKirli", uzak=False); kutu((ar + .05, s * .60, .74), (.10, .26, .15), "Kirmizi", uzak=False); kutu((on - 1.28, s * .96, .98), (.10, .18, .12), renk, uzak=False)
    kutu((on + .0, 0, .46), (.05, .52, .11), "BeyazKirli", uzak=False); kutu((ar - .01, 0, .60), (.05, .52, .11), "SariAcik", uzak=False); kutu((on - .01, 0, .36), (.06, 1.2, .10), "Siyah", uzak=False); carpisma_kutu((0, 0, .5), (on - ar, 1.74, .95)); carpisma_kutu((-.3, 0, 1.15), (1.7, 1.3, .55))
for i, (re_, t) in enumerate((("Beyaz", "sedan"), ("Gri", "hatch"), ("Kirmizi", "hatch"), ("MaviKoyu", "sedan"), ("Antrasit", "sedan"), ("GriAcik", "sedan"), ("Beyaz", "hatch"), ("Mavi", "hatch"))): K.BINALAR[f"araba{i}"] = (lambda re_=re_, t=t: araba(re_, t))
def otobus(renk, serit):
    w = 1.24; p = lambda x, zb=.34, ust=3.0, ic=0: (x, [(0, zb), (w - ic, zb), (w - ic, 1.05), (w - ic, 1.35), (w - ic - .03, 2.42), (w - .10 - ic, ust - .1), (0, ust)]); xs = [-5.4, -5.3] + [-4.2 + i * 1.35 for i in range(7)] + [4.9, 5.3, 5.42]; k = []
    for i, x in enumerate(xs):
        k.append(p(x, ic=.08 if i in (0, len(xs) - 1) else 0))
    kabuk(k, lambda i, j: "Siyah" if j == 0 else CAMK if j == 3 else serit if j == 2 else renk); tekerler((-3.0, 3.5), w, .48, .3)
    for x in xs[2:-3]: [kutu((x, s * (w + .0), 1.88), (.09, .04, 1.08), renk, uzak=False) for s in (-1, 1)]
    kutu((5.42, 0, 1.95), (.06, 2.1, 1.2), CAMK); kutu((-5.41, 0, 2.0), (.06, 1.7, .8), CAMK); kutu((5.44, 0, 2.72), (.06, 1.5, .24), "Siyah", uzak=False); yazi("DAÜ RING", 5.475, 0, 2.72, .15, "Hardal", 0, .005); kutu((0, 0, 3.05), (2.2, 1.4, .18), "GriAcik")
    for s in (-1, 1): kutu((5.42, s * .85, .72), (.06, .36, .2), "BeyazKirli", uzak=False); kutu((-5.41, s * 1.0, 1.0), (.06, .18, .4), "Kirmizi", uzak=False); kutu((5.5, s * 1.36, 2.2), (.1, .2, .42), "Siyah", uzak=False)
    kutu((4.55, -w - .01, 1.4), (.85, .03, 1.95), CAMK, uzak=False); yazi("DOĞU AKDENİZ ÜNİVERSİTESİ", 0, -w - .01, .8, .22, "MaviKoyu", 270, .005); yazi("DOĞU AKDENİZ ÜNİVERSİTESİ", 0, w + .01, .8, .22, "MaviKoyu", 90, .005); carpisma_kutu((0, 0, 1.65), (10.9, 2.5, 2.8))
K.BINALAR["otobus0"] = lambda: otobus("Hardal", "Beyaz"); K.BINALAR["otobus1"] = lambda: otobus("Beyaz", "Mavi")

@bina("lamba")
def _():
    silindir(0, 0, 0, .5, .11, "Metal", 10); silindir(0, 0, .5, 7.2, .075, "Metal", 8, .05); on = (0, 7.2)
    for i in range(1, 7): a = i / 6 * math.pi / 2 * .92; q = (math.sin(a) * 1.7, 7.2 + (1 - math.cos(a)) * 1.0) if False else (1.7 * (1 - math.cos(a)), 7.2 + 1.0 * math.sin(a)); _cubuk((on[0], 0), (q[0], 0), on[1], .04, "Metal", q[1], True); on = q
    kutu((on[0] + .28, 0, on[1]), (.7, .26, .12), "GriAcik"); kutu((on[0] + .32, 0, on[1] - .065), (.45, .2, .02), "SariAcik"); carpisma_kutu((0, 0, 2), (.2, .2, 4))
@bina("direk")
def _():
    silindir(0, 0, 0, .12, .14, "Siyah", 10); silindir(0, 0, .12, 3.3, .05, "Siyah", 8, .04); silindir(0, 0, 3.3, 3.5, .06, "Siyah", 8, .10); silindir(0, 0, 3.5, 3.78, .10, "SariAcik", 10, .15); silindir(0, 0, 3.78, 3.82, .40, "Siyah", 14, .40); silindir(0, 0, 3.82, 3.98, .40, "Antrasit", 14, .05); silindir(0, 0, 3.98, 4.08, .04, "Siyah", 6, .02); carpisma_kutu((0, 0, 1.8), (.16, .16, 3.6))
def bank_(tahta, ayak, sirt):
    for y in (-.78, .78):
        kutu((0, y, .22), (.42, .06, .44), ayak) if False else [kutu((x, y, .22), (.06, .06, .44), ayak) for x in (-.2, .2)]; kutu((0, y, .43), (.5, .06, .05), ayak); kutu((0, y, .64), (.46, .07, .04), ayak); kutu((.2, y, .54), (.05, .06, .2), ayak)
        if sirt: kutu((-.27, y, .68), (.05, .06, .5), ayak, egim=0)
    for i in range(4): kutu((-.19 + i * .125, 0, .475), (.105, 1.8, .04), tahta)
    if sirt: [kutu((-.29 - i * .012, 0, .66 + i * .14), (.035, 1.8, .11), tahta) for i in range(2)]
    carpisma_kutu((-.02, 0, .25), (.5, 1.8, .5))
K.BINALAR["bank"] = lambda: bank_("KahveKoyu", "Siyah", False); K.BINALAR["bankmavi"] = lambda: bank_("MaviKoyu", "Siyah", True)
@bina("cop")
def _():
    [kutu((0, y, .42), (.05, .05, .84), "Siyah") for y in (-.26, .26)]; silindir(0, 0, .22, .88, .20, "Mavi", 12, .22); silindir(0, 0, .88, 1.0, .23, "MaviKoyu", 12, .12); kutu((.2, 0, .80), (.06, .26, .10), "Siyah", uzak=False); carpisma_kutu((0, 0, .5), (.42, .5, 1))
@bina("piknik")
def _():
    for i in range(5): kutu((-.32 + i * .16, 0, .75), (.145, 1.9, .045), "KahveKoyu")
    for s in (-1, 1):
        for i in range(2): kutu((s * (.72 + i * .14), 0, .45), (.13, 1.9, .045), "KahveKoyu")
        kutu((0, s * .68, .42), (1.7, .09, .1), "Siyah"); [K.kutu((x, s * .68, .36), (.09, .09, .74), "Siyah") for x in (-.42, .42)]
    carpisma_kutu((0, 0, .38), (.8, 1.9, .76)); [carpisma_kutu((s * .79, 0, .23), (.28, 1.9, .46)) for s in (-1, 1)]
@bina("durak")
def _():
    B = "Mavi"
    for x in (-.62, .62):
        for y in (-1.9, 0, 1.9):
            if x < 0 or y: silindir(x, y, 0, 2.35, .04, B, 8, kati=True)
    n = 8
    for M in (_S["L0"], _S["L1"]):
        for i in range(n):
            f = lambda t: (-.95 + 1.9 * t, 2.34 + .26 * math.sin(math.pi * (t * .85 + .1))); a, b = f(i / n), f((i + 1) / n)
            for d, ters in ((0, False), (-.05, True)): P = [(*_g((a[0], -2.15)), a[1] + d), (*_g((b[0], -2.15)), b[1] + d), (*_g((b[0], 2.15)), b[1] + d), (*_g((a[0], 2.15)), a[1] + d)]; _dortgen(M, "MaviAcik", P[::-1] if ters else P)
    for y in (-2.15, 2.15): kutu((0, y, 2.42), (1.8, .05, .07), B)
    for y in (-.95, .95): kutu((-.64, y, 1.25), (.03, 1.78, 1.5), "GriAcik"); [kutu((-.64, y, z), (.05, 1.86, .06), B) for z in (.48, 2.02)]
    kutu((0, 1.92, 1.25), (1.1, .05, 1.5), "Turkuaz"); kutu((0, 1.95, 1.3), (.95, .03, 1.2), "Beyaz", uzak=False); yazi("KAMPÜS RİNG", 0, 1.965, 1.55, .13, "MaviKoyu", 90, .008); yazi("DAÜ", 0, 1.965, 1.15, .3, "Turuncu", 90, .008); kutu((-.38, -.1, .46), (.38, 3.2, .05), "Ahsap", kati=True); [kutu((-.38, y, .22), (.3, .05, .44), B) for y in (-1.5, 1.3)]
    silindir(.75, -2.6, 0, 2.6, .035, "Siyah", 8); kutu((.75, -2.6, 2.35), (.05, .55, .62), "Turuncu"); yazi("OTOBÜS", .778, -2.6, 2.46, .09, "Beyaz", 0, .006); yazi("DURAĞI", .778, -2.6, 2.32, .09, "Beyaz", 0, .006); carpisma_kutu((-.64, 0, 1.2), (.06, 3.8, 1.9)); carpisma_kutu((0, 1.92, 1.2), (1.2, .06, 2))
@bina("bisiklet")
def _():
    [silindir(-.9, y, 0, 2.3, .05, "Turuncu", 8, kati=True) for y in (-2.4, 0, 2.4)]
    for y in (-2.4, 0, 2.4): on = (-.9, 2.3); [(_cubuk((on[0], 0) if False else (on[0], y), (x, y), on[1], .035, "Turuncu", z), globals().update(_on=(x, z))) for x, z in ()]
    n = 7
    for M in (_S["L0"], _S["L1"]):
        for i in range(n):
            f = lambda t: (-1.05 + 2.5 * t, 2.30 + .42 * math.sin(math.pi * t * .8)); a, b = f(i / n), f((i + 1) / n)
            for d, ters in ((0, False), (-.04, True)): P = [(*_g((a[0], -2.7)), a[1] + d), (*_g((b[0], -2.7)), b[1] + d), (*_g((b[0], 2.7)), b[1] + d), (*_g((a[0], 2.7)), a[1] + d)]; _dortgen(M, "Kiremit" if ters else "BeyazKirli", P[::-1] if ters else P)
    for i in range(9):
        y = -2.2 + i * .55
        for M in (_S["L0"],): _cubuk((-.3, y), (.45, y), .06, .018, "Sari", .75); _cubuk((.45, y), (.9, y), .75, .018, "Sari", .06)
    for i, y in enumerate((-1.65, -.55, 1.1)):
        re_ = ("Kirmizi", "Mavi", "Siyah")[i]
        for x in (-.05, 1.0):
            for t in range(12): a, b = t / 12 * math.tau, (t + 1) / 12 * math.tau; _cubuk((x + .32 * math.cos(a), y + .12), (x + .32 * math.cos(b), y + .12), .34 + .32 * math.sin(a), .018, "Siyah", .34 + .32 * math.sin(b))
        for a, b in (((-.05, .34), (.22, .78)), ((.22, .78), (.80, .78)), ((.40, .34), (.80, .78)), ((.40, .34), (.22, .82)), ((-.05, .34), (.40, .34)), ((1.0, .34), (.82, .95)), ((.40, .34), (.18, .70))): _cubuk((a[0], y + .12), (b[0], y + .12), a[1], .018, re_, b[1])
        kutu((.20, y + .12, .86), (.24, .13, .05), "Siyah", uzak=False); kutu((.80, y + .12, .98), (.05, .5, .035), "Siyah", uzak=False)
@bina("konteyner")
def _():
    kutu((0, 0, .72), (.95, 1.3, .95), "Yesil"); kutu((.0, 0, 1.24), (1.02, 1.36, .10), "Yesil"); [yatay(x, y, .1, .1, .06, "Siyah", 8) for x in (-.38, .38) for y in (-.55, .55)]; [kutu((0, y, .95), (1.0, .05, .08), "Antrasit") for y in (-.67, .67)]; carpisma_kutu((0, 0, .65), (1, 1.36, 1.3))
@bina("projektor")
def _():
    silindir(0, 0, 0, .4, .5, "Beton", 12); silindir(0, 0, .4, 21, .26, "GriAcik", 10, .13); silindir(0, 0, 20.6, 20.7, 1.1, "Metal", 16)
    for i in range(10):
        with yerel(0, 0, i * 36): kutu((1.15, 0, 21.0), (.25, .5, .42), "GriAcik", egim=0); kutu((1.285, 0, 20.98), (.03, .42, .34), "SariAcik")
    for i in range(44): kutu((.42, 0, 1 + i * .44), (.03, .34, .03), "Metal", uzak=False)
    [kutu((.42, s * .18, 10.6), (.03, .03, 19.8), "Metal", uzak=False) for s in (-1, 1)]; carpisma_kutu((0, 0, 3), (.6, .6, 6))

# ---------------------------------------------------------------- spor
def ag(y0, y1, h, z0=.06, renk="Beyaz", koyu="Antrasit", ara=.35):
    n = int((y1 - y0) / ara)
    for i in range(1, n): y = y0 + (y1 - y0) * i / n; _cubuk((0, y), (0, y), (z0 + h) / 2, .001, koyu) if False else kutu((0, y, (z0 + h) / 2), (.008, .012, h - z0), koyu, uzak=False)
    for i in range(int((h - z0) / ara) + 1): kutu((0, (y0 + y1) / 2, z0 + i * ara), (.008, y1 - y0, .012), koyu, uzak=False)
    kutu((0, (y0 + y1) / 2, h), (.03, y1 - y0, .07), renk)
@bina("tenis")
def _():
    [silindir(0, y, 0, 1.12, .05, "Yesil", 8, kati=True) for y in (-6.2, 6.2)]; ag(-6.2, 6.2, 1.0); kutu((0, 0, .5), (.02, .06, 1), "Beyaz"); kutu((0, 0, .52), (.012, 12.3, .9), "Antrasit") if False else None; carpisma_kutu((0, 0, .5), (.06, 12.4, 1)); silindir(0, 7.3, 0, .1, .3, "GriKoyu", 8); [kutu((x, 7.3, .9), (.05, .05, 1.8), "Yesil") for x in (-.3, .3)]; kutu((0, 7.3, 1.8), (.7, .55, .06), "Yesil")
def pota():
    silindir(0, 0, 0, 3.6, .11, "Beyaz", 10, .09, kati=True); _cubuk((0, 0), (1.15, 0), 3.5, .05, "Beyaz", 3.45, True); _cubuk((0, 0), (1.15, 0), 2.7, .05, "Beyaz", 3.1, True); kutu((1.2, 0, 3.42), (.05, 1.8, 1.05), "BeyazKirli", kati=True)
    for a, b, s in ((0, 3.93, (1.8, .05)), (0, 2.91, (1.8, .05)), (-.88, 3.42, (.05, 1.05)), (.88, 3.42, (.05, 1.05)), (0, 3.55, (.6, .04)), (0, 3.12, (.6, .04)), (-.3, 3.33, (.04, .45)), (.3, 3.33, (.04, .45))): kutu((1.232, a, b), (.012, *s), "Kirmizi", uzak=False)
    for t in range(16): a, b = t / 16 * math.tau, (t + 1) / 16 * math.tau; f = lambda q, r=.23: (1.5 + r * math.cos(q), r * math.sin(q)); _cubuk(f(a), f(b), 3.05, .012, "Turuncu"); _cubuk(f(a), f(b, .14), 3.05, .006, "Beyaz", 2.62); _cubuk(f(b), f(a, .14), 3.05, .006, "Beyaz", 2.62)
K.BINALAR["pota"] = pota
@bina("kale")
def _():
    [silindir(0, y, 0, 2.44, .055, "Beyaz", 8, kati=True) for y in (-3.66, 3.66)]; kutu((0, 0, 2.44), (.11, 7.43, .11), "Beyaz", kati=True); [(_cubuk((0, y), (-1.0, y), 2.44, .025, "Beyaz", 2.35), _cubuk((-1.0, y), (-1.9, y), 2.35, .025, "Beyaz", .03)) for y in (-3.66, 3.66)]
    for i in range(1, 25): y = -3.66 + 7.32 * i / 25; _cubuk((0, y), (-1.0, y), 2.44, .006, "BeyazKirli", 2.35); _cubuk((-1.0, y), (-1.9, y), 2.35, .006, "BeyazKirli", .03)
    for i in range(1, 9): t = i / 9; kutu((-1.0 - .9 * t, 0, 2.35 - 2.32 * t), (.012, 7.32, .012), "BeyazKirli", uzak=False)
@bina("kalekucuk")
def _():
    [silindir(0, y, 0, 2, .045, "Beyaz", 8, kati=True) for y in (-1.8, 1.8)]; kutu((0, 0, 2), (.09, 3.7, .09), "Beyaz", kati=True); [_cubuk((0, y), (-1.2, y), 2, .02, "Beyaz", .03) for y in (-1.8, 1.8)]
    for i in range(1, 15): y = -1.8 + 3.6 * i / 15; _cubuk((0, y), (-1.2, y), 2, .006, "BeyazKirli", .03)
    for i in range(1, 8): t = i / 8; kutu((-1.2 * t, 0, 2 - 1.97 * t), (.012, 3.6, .012), "BeyazKirli", uzak=False)
@bina("voleybol")
def _():
    [silindir(0, y, 0, 2.55, .06, "Mavi", 8, kati=True) for y in (-4.6, 4.6)]
    for i in range(1, 30): kutu((0, -4.6 + 9.2 * i / 30, 1.95), (.008, .012, .95), "Antrasit", uzak=False)
    for z in (1.48, 1.7, 1.95, 2.2): kutu((0, 0, z), (.01, 9.2, .012), "Antrasit", uzak=False)
    kutu((0, 0, 2.43), (.03, 9.2, .07), "Sari")
@bina("cit3")
def _():
    """3 m'lik kort çiti: direk, tel hissi veren ince çubuklar, altında lacivert bez. x boyunca uzanır."""
    silindir(0, 0, 0, 3.6, .04, "Yesil", 6); kutu((1.5, 0, .95), (3, .02, 1.7), "Lacivert"); [kutu((1.5, 0, z), (3, .04, .04), "Yesil") for z in (.08, 1.82, 3.56)]
    for i in range(1, 12): kutu((i * .25, 0, 2.7), (.012, .012, 1.7), "Yesil", uzak=False)
    for i in range(1, 7): kutu((1.5, 0, 1.82 + i * .25), (3, .012, .012), "Yesil", uzak=False)
    carpisma_kutu((1.5, 0, 1.8), (3, .08, 3.6))
@bina("parmaklik3")
def _():
    """3 m'lik sınır çiti: alçak beton duvar üstünde beyaz parmaklık. x boyunca."""
    kutu((1.5, 0, .3), (3, .22, .6), "BeyazKirli", kati=True); kutu((0, 0, .95), (.3, .3, 1.9), "BeyazKirli", kati=True); kutu((0, 0, 1.94), (.38, .38, .08), "Beyaz")
    [kutu((1.5, 0, z), (2.7, .04, .05), "Beyaz") for z in (.75, 1.65)]
    for i in range(1, 15): kutu((.15 + i * .18, 0, 1.2), (.03, .03, 1.15), "Beyaz", uzak=False)
    carpisma_kutu((1.5, 0, 1.0), (3, .1, 2))

# ---------------------------------------------------------------- bayraklar
def hilal(M_y, y, z, r, renk, isaret):
    """Bez üstünde ay yıldız: (y, z) merkez, bez dalgasını izler."""
    n = 20; dis = [(y + r * math.cos(t), z + r * math.sin(t)) for t in [math.radians(40 + 280 * i / n) for i in range(n + 1)]]; ic = [(y + r * .25 + r * .8 * math.cos(t), z + r * .8 * math.sin(t)) for t in [math.radians(52 + 256 * i / n) for i in range(n + 1)]]; q = lambda p: M_y(p[0], p[1], isaret * .012)
    for i in range(n): P = [q(dis[i]), q(dis[i + 1]), q(ic[i + 1]), q(ic[i])]; _dortgen(_S["L0"], renk, P if isaret > 0 else P[::-1])
    s = [(y + r * 1.12 + (r * .5 if k % 2 == 0 else r * .2) * math.cos(math.pi + k * math.pi / 5), z + (r * .5 if k % 2 == 0 else r * .2) * math.sin(math.pi + k * math.pi / 5)) for k in range(10)]
    for i in range(10): P = [q((y + r * 1.12, z)), q(s[i]), q(s[(i + 1) % 10])]; _dortgen(_S["L0"], renk, P if isaret > 0 else P[::-1])
def bayrak(tur):
    silindir(0, 0, 0, .3, .16, "Beton", 10); silindir(0, 0, .3, 9.0, .055, "Beyaz", 8, .035); silindir(0, 0, 9.0, 9.1, .06, "Altin", 8, .02); W, H, z0 = 2.4, 1.6, 7.25; N = 12
    def q(y, z, d=0): t = y / W; return (*_g((math.sin(t * 7.5) * .16 * t ** .6 + d, y + .05)), z0 + z - .22 * t * t - math.sin(t * 5) * .04)
    for M in (_S["L0"], _S["L1"]):
        for i in range(N):
            a, b = W * i / N, W * (i + 1) / N
            for z, zz, re_ in (((0, .27, "Beyaz"), (.27, .48, "Kirmizi"), (.48, 1.12, "Beyaz"), (1.12, 1.33, "Kirmizi"), (1.33, H, "Beyaz")) if tur == "kktc" else ((0, H, "Kirmizi" if tur == "tc" else "Beyaz"),)): P = [q(a, z), q(b, z), q(b, zz), q(a, zz)]; _dortgen(M, re_, P); _dortgen(M, re_, [q(a, z, -.004), q(a, zz, -.004), q(b, zz, -.004), q(b, z, -.004)])
    for s in (1, -1):
        if tur == "tc": hilal(q, .85, .8, .42, "Beyaz", s)
        elif tur == "kktc": hilal(q, .9, .8, .25, "Kirmizi", s)
        else:
            for r, re_, d in ((.52, "MaviKoyu", .03), (.42, "Beyaz", .05), (.34, "Hardal", .07)):
                c = [(1.2 + r * math.cos(i / 20 * math.tau), .8 + r * math.sin(i / 20 * math.tau)) for i in range(20)]
                for a, b in zip(c, c[1:] + c[:1]): P = [q(1.2, .8, s * d), q(*a, s * d), q(*b, s * d)]; _dortgen(_S["L0"], re_, P if s > 0 else P[::-1])
    carpisma_kutu((0, 0, 1.5), (.2, .2, 3))
for t in ("tc", "kktc", "dau"): K.BINALAR["bayrak_" + t] = (lambda t=t: bayrak(t))
