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

# ================================================================ sokak eşyası: ince işçilik (30 Aralık 2026)
# Her eşya üç ayrı bölümden kurulur: carp() çarpışma (eski ölçülerin aynısı), yakin() yakından görünen model, uzakta() sade model.
# Çok kopyalı oldukları için bütçe sıkı: bank, çöp, lamba, direk yakında 1.200; çit ve parmaklık 350; durak 6.000 üçgen.
def _ince():
    """kampus_ince'nin az üçgenli yazısı, bu dosyaya özel kopyadan: o dosya kitin üç işlevini değiştirir, bu modülü çağıran binalar (bolge_orta) etkilenmesin diye geri alınır."""
    import importlib.util as iu
    eski = K.klima, K._cati_esya, K._cap_c; s = iu.spec_from_file_location("kampus_ince_esya", os.path.join(os.path.dirname(os.path.abspath(__file__)), "kampus_ince.py")); m = iu.module_from_spec(s); s.loader.exec_module(m); K.klima, K._cati_esya, K._cap_c = eski; return m
_I = _ince(); _ham_sade = _I._sade
def yaz(metin, x, y, z, boy, renk="Beyaz", yon=0, kalin=.0, sade=.45, **k):
    """Küçük tabela yazısı. sade: harf hattının sadeleştirme payı (küçüldükçe üçgen artar, Ü ve İ noktaları kalır)."""
    _I._sade = lambda h, e: _ham_sade(h, e * (sade if max(max(q) - min(q) for q in zip(*h)) > boy * .3 else .3)); _I.yazi(metin, x, y, z, boy, renk, yon, kalin, **k)
@contextmanager
def _yalniz(*kapali):
    eski = {k: _S[k] for k in kapali}
    for k in kapali: _S[k] = K._M()
    try: yield
    finally: _S.update(eski)
def yakin(): return _yalniz("L1")
def uzakta(): return _yalniz("L0")
def carp(): return _yalniz("L0", "L1")

def yz(P, renk, st=None, cift=False):
    """Yerel eksende 3B yüz (dışarıdan bakınca saat yönünün tersine). Üst yüz açık, alt yüz koyu tona oturur."""
    W = [(*_g(p[:2]), _z(p[2])) for p in P]; a = np.zeros(3)
    for p, q in zip(W, W[1:] + W[:1]): a += np.cross(np.subtract(p, W[0]), np.subtract(q, W[0]))
    a /= np.linalg.norm(a) or 1; nz = a[2]; t = .92 if nz > .7 else .2 if nz < -.7 else .58
    st = st or ([(.2, t - .06), (.75, t - .06), (.75, t + .06), (.2, t + .06)] if len(W) == 4 else [(.5, t)] * len(W))
    for M in (_S["L0"], _S["L1"]):
        _dortgen(M, renk, W, st)
        if cift: _dortgen(M, renk, [tuple(np.subtract(p, a * .0008)) for p in W[::-1]], st[::-1])   # aynı noktalara basan ters yüzü mesh birleştirme siliyor: 0,8 mm arkada
def lof(halka, renk, alt=False, ust=True):
    """Üst üste halkalar arasında kabuk. halka: [[(x, y, z)...]] saat yönünün tersine; tek noktalı halka uç demek. renk: ad ya da her kat için liste."""
    R = renk if isinstance(renk, list) else [renk] * len(halka)
    for a, b, r in zip(halka, halka[1:], R):
        n = max(len(a), len(b))
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1: yz([a[0], b[j], b[i]][::1], r)
            elif len(b) == 1: yz([a[i], a[j], b[0]], r)
            else: yz([a[i], a[j], b[j], b[i]], r)
    if alt and len(halka[0]) > 2: yz(halka[0][::-1], R[0])
    if ust and len(halka[-1]) > 2: yz(halka[-1], R[-1])
def torna(x, y, profil, renk, n=12, don=0, alt=False, ust=True, yiv=1.0):
    """Döndürme gövde. profil: [(yarıçap, z)...]; yiv < 1: bir atlayarak içeri çekilen köşeler (yivli döküm)."""
    c = [(math.cos(math.radians(don) + math.tau * i / n) * (yiv if i % 2 else 1), math.sin(math.radians(don) + math.tau * i / n) * (yiv if i % 2 else 1)) for i in range(n)]
    lof([[(x, y, z)] if r < 1e-5 else [(x + a * r, y + b * r, z) for a, b in c] for r, z in profil], renk, alt, ust)
def kare_k(a, b): return [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]
def boru_k(r, n=6, don=0): return [(r * math.cos(math.radians(don) + math.tau * i / n), r * math.sin(math.radians(don) + math.tau * i / n)) for i in range(n)]
def lata_k(a, b, p=.012):
    """Lata kesiti: a kalınlık (üst yüz +a), b genişlik, üst kenarları yuvarlatılmış."""
    q = p * .27; return [(-a / 2, -b / 2), (a / 2 - p, -b / 2), (a / 2 - q, -b / 2 + q), (a / 2, -b / 2 + p), (a / 2, b / 2 - p), (a / 2 - q, b / 2 - q), (a / 2 - p, b / 2), (-a / 2, b / 2)]
def supur(yol, kesit, renk, dik=(0, 1, 0), kapak=(True, True), olcek=None, uc=None, atla=()):
    """Kesiti yol boyunca gezdirir, köşeleri gönyeler. Kesitin birinci ekseni yön x dik, ikincisi dik tarafıdır. renk: ad ya da renk(kesit kenarı). uc: kapak rengi."""
    Y = [np.array(p, float) for p in yol]; n = len(Y); D = [(b - a) / np.linalg.norm(b - a) for a, b in zip(Y, Y[1:])]; H = []; rk = renk if callable(renk) else lambda j: renk
    for i in range(n):
        d0, d1 = D[max(i - 1, 0)], D[min(i, n - 2)]; m = d0 + d1; m = m / np.linalg.norm(m); s = np.cross(d0, dik); s = s / np.linalg.norm(s); u = np.cross(s, d0); k = olcek[i] if olcek else 1; h = []
        for a, b in kesit: o = s * a * k + u * b * k; h.append(tuple(Y[i] + o - d0 * ((o @ m) / (d0 @ m))))
        H.append(h)
    N = len(kesit)
    for i in range(n - 1):
        for j in range(N):
            if j in atla: continue
            q = (j + 1) % N; u0, u1 = .15 + .7 * i / (n - 1), .15 + .7 * (i + 1) / (n - 1); P = [H[i][q], H[i][j], H[i + 1][j], H[i + 1][q]]; W = [np.array(p) for p in P]; nz = np.cross(W[1] - W[0], W[2] - W[0]); nz = nz[2] / (np.linalg.norm(nz) or 1); t = .92 if nz > .7 else .2 if nz < -.7 else .58
            yz(P, rk(j), [(u0, t), (u0, t - .05), (u1, t - .05), (u1, t)])
    if kapak[0]: yz(H[0], uc or rk(0))
    if kapak[1]: yz(H[-1][::-1], uc or rk(0))
def _eksen(c, eksen):
    """Yassı parça için yerel eksen: (a, b) parçanın yüzünde, h yüzün baktığı yönde."""
    X, Y, Z = c; return {"z": lambda a, b, h: (X + a, Y + b, Z + h), "x": lambda a, b, h: (X + h, Y + a, Z + b), "-x": lambda a, b, h: (X - h, Y - a, Z + b), "y": lambda a, b, h: (X - a, Y + h, Z + b), "-y": lambda a, b, h: (X + a, Y - h, Z + b), "-z": lambda a, b, h: (X + a, Y - b, Z - h)}[eksen]
def pah(c, a, b, h, renk, eksen="z", p=.008, on=None, koseli=False):
    """Yüzü pahlı levha ya da kutu: c arka yüzün ortası, a x b yüz ölçüsü, h kalınlık. on: ön yüz rengi. koseli: dört köşesi de kırık."""
    E = _eksen(c, eksen); f = lambda a, b: [(-a, -b), (a, -b), (a, b), (-a, b)] if not koseli else [(-a + k, -b), (a - k, -b), (a, -b + k), (a, b - k), (a - k, b), (-a + k, b), (-a, b - k), (-a, -b + k)]; k = min(a, b) * .12 if koseli else 0; a, b = a / 2, b / 2
    H = [[E(u, v, w) for u, v in f(a - g, b - g)] for w, g in ((0, 0), (h - p, 0), (h, p))]; lof(H, renk, ust=False); yz(H[-1], on or renk)
def levha(c, a, b, renk, eksen="x", don=0):
    """Tek yüzlü düz parça (kâğıt, etiket, çizgi). don: kendi düzleminde döndürme."""
    E = _eksen(c, eksen); k, s = math.cos(math.radians(don)), math.sin(math.radians(don)); yz([E(u * k - v * s, u * s + v * k, 0) for u, v in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))], renk)
def pul(c, r, renk, eksen="x", n=10):
    E = _eksen(c, eksen); yz([E(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), 0) for i in range(n)], renk)
def civ(c, eksen="z", r=.012, h=.007, renk="Metal", n=6):
    """Cıvata ya da perçin başı: 6 üçgen."""
    E = _eksen(c, eksen); q = [E(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n), 0) for i in range(n)]
    for i in range(n): yz([q[i], q[(i + 1) % n], E(0, 0, h)], renk)
def ayak_plaka(x, y, en, boy, renk, z=0., kal=.012, civata="Metal", pay=.028, r=.012):
    """Yere oturan ayak plakası, dört dübel cıvatası."""
    pah((x, y, z), en, boy, kal, renk, p=.004); [civ((x + s * (en / 2 - pay), y + t * (boy / 2 - pay), z + kal), "z", r, r * .8, civata) for s in (-1, 1) for t in (-1, 1)]
def camlevha(y0, y1, z0, z1, x, kal=.012):
    """Çerçevesiz cam: iki yüzü göğü yansıtan cam malzemesi, kenarları yeşilimsi cam kalınlığı."""
    for M in (_S["L0"], _S["L1"]):
        for o, a, b in ((kal / 2, y0, y1), (-kal / 2, y1, y0)):
            u, v = lambda t: 2 / 4 + .012 + .1 * t, lambda t: 1 - 4 / 4 + .012 + .1 * t; M.yuz([(*_g((x + o, a)), _z(z0)), (*_g((x + o, b)), _z(z0)), (*_g((x + o, b)), _z(z1)), (*_g((x + o, a)), _z(z1))], "Pencere", [(u(0), v(0)), (u(1), v(0)), (u(1), v(1)), (u(0), v(1))], (abs(y1 - y0) / 16, (z1 - z0) / 16, (abs(y0) * 3.7 + .31) % 1, .25))
    k = kal / 2; a, b = min(y0, y1), max(y0, y1); yz([(x - k, a, z0), (x + k, a, z0), (x + k, a, z1), (x - k, a, z1)], "Turkuaz"); yz([(x + k, b, z0), (x - k, b, z0), (x - k, b, z1), (x + k, b, z1)], "Turkuaz"); yz([(x + k, a, z1), (x + k, b, z1), (x - k, b, z1), (x - k, a, z1)], "BuzMavi")

@bina("lamba")
def _():
    """8 m galvaniz sokak lambası. Işık (1.81, 0, 8.08) noktasından çıkar (GeceGunduz), armatürün camı orada."""
    with carp(): carpisma_kutu((0, 0, 2), (.2, .2, 4))
    kol = [(1.7 * (1 - math.cos(a)), 0, 7.2 + math.sin(a)) for a in [i / 8 * math.pi / 2 * .92 for i in range(9)]]
    with yakin():
        lof([[(s * .23, t * .23, z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0, .035)] + [[(s * .215, t * .215, .05) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], "Beton")
        pah((0, 0, .05), .34, .34, .02, "Metal", p=.006, koseli=True)
        for s in (-1, 1):
            for t in (-1, 1): x, y = s * .125, t * .125; torna(x, y, [(.022, .07), (.022, .088)], "GriAcik", 6); torna(x, y, [(.011, .088), (.011, .115)], "Kahve", 5)
        for a in range(0, 360, 90):   # gövdeyi tabana bağlayan dört berkitme
            with yerel(0, 0, a): T = [(.10, 0, .19), (.10, 0, .07), (.165, 0, .07)]; yz([(x, -.005, z) for x, _, z in T], "Metal"); yz([(x, .005, z) for x, _, z in T[::-1]], "Metal"); yz([(.165, -.005, .07), (.165, .005, .07), (.10, .005, .19), (.10, -.005, .19)], "Metal")
        torna(0, 0, [(.112, .07), (.106, .10), (.106, .50), (.098, .52), (.078, .535), (.076, 3.6), (.058, 7.1)], ["GriKoyu", "Metal", "Gri", "GriAcik", "Metal", "Metal"], 12, ust=False)
        torna(0, 0, [(.058, 7.08), (.072, 7.09), (.072, 7.24), (.05, 7.27), (0, 7.28)], "GriAcik", 10); civ((-.072, 0, 7.17), "-x", .014, .01, "GriKoyu")
        pah((-.074, 0, .92), .085, .34, .012, "Gri", "-x", .006, koseli=True); pul((-.0865, .0, 1.03), .012, "Siyah", "-x", 6); levha((-.087, 0, .80), .05, .004, "GriKoyu", "-x")   # bakım kapağı, kilidi
        E = _eksen((-.082, 0, 1.32), "-x"); yz([E(-.062, -.05, 0), E(.062, -.05, 0), E(0, .06, 0)], "Sari"); yz([E(-.012, .005, .001), E(.004, -.032, .001), E(.014, .0, .001)], "Siyah")   # elektrik uyarısı
        levha((.0, -.0755, 2.05), .10, .06, "Beyaz", "-y"); levha((0, -.0765, 2.05), .07, .018, "MaviKoyu", "-y")
        supur(kol, boru_k(.036, 6), "Metal", olcek=[1.25, 1.2, 1.15, 1.1, 1.05, 1, 1, .95, .95])
        # armatür: boğaz, yassı gövde, üstte soğutma kanatları, altta çerçeveli cam
        zc = lambda x: 8.192 + (x - 1.487) * .06; kes = [(1.40, .035, .035, .035), (1.50, .055, .045, .04), (1.60, .115, .05, .055), (1.68, .135, .045, .065), (2.03, .125, .045, .055), (2.10, .09, .03, .03)]
        lof_ = [[(x, -w * .82, zc(x) - a), (x, w * .82, zc(x) - a), (x, w, zc(x) + .01), (x, w * .72, zc(x) + u), (x, -w * .72, zc(x) + u), (x, -w, zc(x) + .01)][::-1] for x, w, a, u in kes]
        for H0, H1 in zip(lof_, lof_[1:]):
            for i in range(6): j = (i + 1) % 6; yz([H0[j], H0[i], H1[i], H1[j]], "GriAcik")
        yz(lof_[-1][::-1], "GriAcik"); yz(lof_[0], "GriAcik")
        for i in range(6): x = 1.70 + i * .055; z = zc(x) + .055; yz([(x, -.085, z), (x, .085, z), (x, .06, z + .028), (x, -.06, z + .028)], "Gri", cift=True)
        torna(1.62, 0, [(.026, zc(1.62) + .05), (.026, zc(1.62) + .10), (.012, zc(1.62) + .112)], "Antrasit", 6)   # fotosel
        zd = zc(1.86) - .046; pah((1.86, 0, zd), .34, .20, .012, "GriKoyu", "-z", .008); levha((1.86, 0, zd - .0125), .29, .155, "SariAcik", "-z")
    with uzakta():
        torna(0, 0, [(.11, 0), (.106, .5), (.076, .53), (.057, 7.2)], "Metal", 6, ust=False); supur(kol[::2], boru_k(.04, 3, 30), "Metal", kapak=(False, False)); lof([[(1.44, -.05, 8.16), (2.1, -.12, 8.19), (2.1, .12, 8.19), (1.44, .05, 8.16)], [(1.5, -.1, 8.26), (2.06, -.11, 8.28), (2.06, .11, 8.28), (1.5, .1, 8.26)]], "GriAcik", alt=False); levha((1.86, 0, 8.155), .4, .2, "SariAcik", "-z")

@bina("direk")
def _():
    """4 m döküm bahçe feneri. Işık (0, 0, 3.64)."""
    with carp(): carpisma_kutu((0, 0, 1.8), (.16, .16, 3.6))
    R = "Siyah"
    with yakin():
        torna(0, 0, [(.17, 0), (.17, .03), (.155, .045)], "Beton", 12)
        torna(0, 0, [(.145, .045), (.145, .10), (.118, .125), (.118, .15), (.098, .175)], [R, R, "Antrasit", R], 12, ust=False)
        torna(0, 0, [(.098, .175), (.066, .60)], R, 16, ust=False, yiv=.84)   # yivli kaide
        torna(0, 0, [(.074, .59), (.082, .605), (.082, .635), (.056, .66), (.050, .69), (.050, 1.9), (.058, 1.915), (.058, 1.945), (.046, 1.96), (.040, 3.20), (.056, 3.225), (.056, 3.27), (.046, 3.30), (.060, 3.36), (.105, 3.46), (.105, 3.49), (.085, 3.50)], ["Antrasit", R, R, R, R, "Antrasit", "Antrasit", R, R, "Antrasit", R, R, R, R, "Antrasit", R], 10)
        for a in range(4): t = math.radians(45 + 90 * a); civ((.128 * math.cos(t), .128 * math.sin(t), .112), "z", .013, .014, "Kahve")
        torna(0, 0, [(.088, 3.50), (.135, 3.77)], "SariAcik", 12, ust=False)
        for a in range(4):   # camı tutan dört ince çubuk
            with yerel(0, 0, 45 + 90 * a): supur([(.10, 0, 3.49), (.148, 0, 3.78)], kare_k(.010, .014), R, kapak=(False, False))
        torna(0, 0, [(.15, 3.765), (.395, 3.765), (.405, 3.785), (.395, 3.80), (.24, 3.875), (.11, 3.945), (.06, 3.965)], ["Beyaz", R, "Antrasit", R, R, R], 16, ust=False)   # altı beyaz yansıtıcılı şapka
        torna(0, 0, [(.060, 3.96), (.060, 3.985), (.022, 3.995), (.034, 4.03), (.022, 4.06), (0, 4.08)], ["Antrasit", R, R, R, R], 8)
        pah((-.062, 0, .37), .06, .14, .008, R, "-x", .004); pul((-.071, 0, .41), .007, "Metal", "-x", 5)
    with uzakta():
        torna(0, 0, [(.145, 0), (.115, .15), (.066, .62)], R, 6, ust=False); torna(0, 0, [(.050, .62), (.040, 3.3), (.10, 3.48)], R, 6, ust=False); torna(0, 0, [(.09, 3.48), (.135, 3.77)], "SariAcik", 6, ust=False)
        torna(0, 0, [(.14, 3.77), (.40, 3.775), (.40, 3.80), (.06, 3.965), (0, 4.08)], ["Beyaz", R, R, R], 10)

def bank_(tahta, ayak, sirt):
    """1,8 m park bankı: döküm ayak, kavisli kolçak, cıvatalı latalar. Oturma yüzü 49,5 cm (yayalar ve oyuncu buna göre oturur)."""
    with carp(): carpisma_kutu((-.02, 0, .25), (.5, 1.8, .5))
    asik = {"KahveKoyu": "Kahve", "MaviKoyu": "Mavi"}[tahta]; uc = {"KahveKoyu": "Kahve", "MaviKoyu": "MaviGri"}[tahta]
    on = [(.228, 0, .012), (.198, 0, .055), (.165, 0, .17), (.165, 0, .29), (.195, 0, .38), (.225, 0, .437)]; arka = [(-x, y, z) for x, y, z in on]
    if sirt: arka = [(-.232, 0, .012), (-.205, 0, .055), (-.178, 0, .17), (-.185, 0, .30), (-.222, 0, .44), (-.262, 0, .60), (-.318, 0, .925)]
    kol = [(.222, 0, .44), (.247, 0, .53), (.244, 0, .60), (.215, 0, .643), (.13, 0, .655)] + ([(-.10, 0, .648), (-.268, 0, .632)] if sirt else [(-.13, 0, .655), (-.215, 0, .643), (-.244, 0, .60), (-.247, 0, .53), (-.222, 0, .44)])
    lx = [-.195 + .0975 * i for i in range(5)]; geri = [(-.274 - .0172 * i * 1.0, .635 + .10 * i) for i in range(3)] if sirt else []
    with yakin():
        for y in (-.78, .78):
            with yerel(0, y):
                for b in (on, arka): supur(b, kare_k(.030, .046), ayak, olcek=[1.25, 1.1, .95, .95, 1.0, 1.1, 1][:len(b)])
                supur([(-.236, 0, .446), (.236, 0, .446)], kare_k(.028, .05), ayak); supur([(-.165, 0, .19), (-.09, 0, .245), (.09, 0, .245), (.165, 0, .19)], kare_k(.022, .034), ayak, kapak=(False, False))
                supur(kol, kare_k(.022, .052), lambda j: "Antrasit" if j == 1 else ayak, kapak=(False, False))   # elle tutulan üst yüzün boyası açılmış
                for x in (on[0][0], arka[0][0]): ayak_plaka(x, 0, .10, .085, ayak, kal=.014, civata="Kahve", pay=.018, r=.009) if x > 0 else pah((x, 0, 0), .10, .085, .014, ayak, p=.004)
        for x, s in ((.17, 1), (-.17, -1)): supur([(x + s * .045, 0, .006), (x, 0, .06), (x * .94, 0, .435)], kare_k(.024, .034), ayak, kapak=(False, False))
        supur([(-.225, 0, .447), (.225, 0, .447)], kare_k(.026, .04), ayak); supur([(0, .78, .425), (0, -.78, .425)], kare_k(.012, .05), ayak, dik=(1, 0, 0), kapak=(False, False), atla=())
        for i, x in enumerate(lx):   # oturma lataları: uçları açık ham ağaç, ön lataların kenarı aşınmış
            supur([(x, .9, .4775), (x, -.9, .4775)], lata_k(.035, .085), (lambda j: asik if j == 4 else tahta) if i == 4 and not sirt else tahta, dik=(1, 0, 0), uc=uc)
            for y in (-.78, 0, .78): civ((x, y, .4945), "z", .012, .004, "GriKoyu", 5)
        for x, z in geri:
            with yerel(x, 0, 0, z): supur([(.008, -.9, 0), (.008, .9, 0)], lata_k(.030, .085, .01), tahta, dik=(-.17, 0, 1), uc=uc); [civ((.0225, y, 0), "x", .012, .004, "GriKoyu", 5) for y in (-.78, .78)]
    with uzakta():
        for a, b, r in ((-.2375, .2375, tahta),): yz([(a, -.9, .495), (b, -.9, .495), (b, .9, .495), (a, .9, .495)], r); yz([(b, -.9, .455), (b, .9, .455), (b, .9, .495), (b, -.9, .495)], r if sirt else asik); yz([(a, .9, .455), (a, -.9, .455), (a, -.9, .495), (a, .9, .495)], r); yz([(a, -.9, .455), (b, -.9, .455), (b, -.9, .495), (a, -.9, .495)], uc); yz([(b, .9, .455), (a, .9, .455), (a, .9, .495), (b, .9, .495)], uc); yz([(a, .9, .455), (b, .9, .455), (b, -.9, .455), (a, -.9, .455)], r)
        for x in lx[:-1]: levha((x + .0488, 0, .4965), .016, 1.8, "Siyah", "z")
        for y in (-.78, .78):
            with yerel(0, y):
                for b in (on, arka): supur([b[0], b[2], b[5]] if b is on or not sirt else [b[0], b[2], b[4], b[-1]], kare_k(.034, .05), ayak, kapak=(False, False))
                supur([(.225, 0, .44), (.238, 0, .645), (-.268, 0, .632)] if sirt else [(.225, 0, .44), (.238, 0, .648), (-.238, 0, .648), (-.225, 0, .44)], kare_k(.024, .055), ayak, kapak=(False, False))
        for x, z in geri[::1]:
            for s in (1, -1): yz([(x + .012 * s + .009, -.9 * s, z - .043), (x + .012 * s + .009, .9 * s, z - .043), (x + .012 * s - .009, .9 * s, z + .043), (x + .012 * s - .009, -.9 * s, z + .043)], tahta)
K.BINALAR["bank"] = lambda: bank_("KahveKoyu", "Siyah", False); K.BINALAR["bankmavi"] = lambda: bank_("MaviKoyu", "Siyah", True)

@bina("cop")
def _():
    """İki direkli, dönen gövdeli çöp kutusu: dikey çelik lamalar, içte kova ve poşet, üstte kubbe kapak."""
    with carp(): carpisma_kutu((0, 0, .5), (.42, .5, 1))
    with yakin():
        for s in (-1, 1):
            y = s * .262; lof([[(a * .021, y + b * .021, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (.012, .925)] + [[(0, y, .945)]], "Siyah"); ayak_plaka(0, y, .15, .095, "Siyah", civata="Kahve", pay=.022, r=.011)
            pah((0, s * .242, .60), .06, .075, .036, "Antrasit", "-y" if s > 0 else "y", .006); civ((0, s * .283, .60), "y" if s > 0 else "-y", .017, .012, "Metal")
        n = 18
        for i in range(n):   # lamalar: üst uca doğru açılır
            with yerel(0, 0, 360 / n * (i + .5)): f = lambda r, y, z: (r, y, z); a, b = .195, .214; w0, w1 = .0275, .0300; yz([f(a, -w0, .245), f(a, w0, .245), f(b, w1, .775), f(b, -w1, .775)], "Mavi"); yz([f(a - .012, -w0, .245), f(a, -w0, .245), f(b, -w1, .775), f(b - .012, -w1, .775)], "MaviKoyu"); yz([f(a, w0, .245), f(a - .012, w0, .245), f(b - .012, w1, .775), f(b, w1, .775)], "MaviKoyu")
        torna(0, 0, [(.180, .235), (.198, .775)], "Siyah", 12, alt=True, ust=False)
        torna(0, 0, [(.178, .225), (.200, .225), (.203, .262), (.194, .266)], "MaviKoyu", 18, ust=False); torna(0, 0, [(.205, .758), (.219, .764), (.219, .788), (.212, .795), (.200, .790)], ["MaviKoyu", "MaviKoyu", "Mavi", "MaviKoyu"], 18, ust=False)
        # poşet ağzı, içi, kapağı taşıyan iki dikme
        q = lambda i, r, z, d=.006: ((r + d * math.sin(i * 2.4)) * math.cos(math.tau * i / 18), (r + d * math.sin(i * 2.4)) * math.sin(math.tau * i / 18), z + d * 1.4 * math.sin(i * 1.9 + 1)); lof([[q(i, *t) for i in range(18)] for t in ((.228, .766), (.231, .800), (.222, .820), (.190, .800))], "Siyah", ust=False)   # kenara kıvrılan poşet
        lof([[(.196 * math.cos(math.tau * i / 9), .196 * math.sin(math.tau * i / 9), .81) for i in range(9)], [(.182 * math.cos(math.tau * i / 9), .182 * math.sin(math.tau * i / 9), .69) for i in range(9)]], "Siyah"); pul((.02, .05, .72), .06, "Beton", "z", 5); levha((-.05, -.05, .715), .11, .07, "Turuncu", "z", 30)
        for s in (-1, 1): supur([(0, s * .205, .79), (0, s * .205, .925)], kare_k(.012, .05), "MaviKoyu", dik=(1, 0, 0), kapak=(False, False))
        torna(0, 0, [(.216, .900), (.232, .900), (.234, .932), (.205, .962), (.125, .989), (0, 1.0)], ["Antrasit", "MaviKoyu", "MaviKoyu", "MaviKoyu", "MaviKoyu"], 18); pul((0, 0, .902), .22, "Antrasit", "-z", 12)
        pah((.07, 0, .984), .085, .06, .010, "Metal", "z", .003); pul((.07, 0, .9945), .012, "Siyah", "z", 6)   # sigara söndürme sacı
        with yerel(0, 0, 0): pah((.2045, 0, .53), .118, .17, .010, "Beyaz", "x", .003); yaz("DAÜ", .2155, 0, .565, .042, "MaviKoyu"); [levha((.2155, 0, .515 - .024 * i), .074 - .018 * i, .009, "Turuncu" if i == 0 else "Gri", "x") for i in range(3)]
    with uzakta():
        for s in (-1, 1): y = s * .262; [yz(P, "Siyah") for P in ([(.02, y - .02, 0), (.02, y + .02, 0), (.02, y + .02, .93), (.02, y - .02, .93)], [(-.02, y + .02, 0), (-.02, y - .02, 0), (-.02, y - .02, .93), (-.02, y + .02, .93)], [(.02, y + s * .02, 0), (-.02, y + s * .02, 0), (-.02, y + s * .02, .93), (.02, y + s * .02, .93)][::s])]
        torna(0, 0, [(.197, .23), (.217, .77), (.231, .77), (.224, .815)], ["Mavi", "Siyah", "Siyah"], 8); torna(0, 0, [(.234, .90), (.225, .945), (0, 1.0)], "MaviKoyu", 8)
@bina("piknik")
def _():
    """Ahşap piknik masası: çapraz ayaklı iki makas, latalı tabla ve oturak."""
    with carp(): carpisma_kutu((0, 0, .38), (.8, 1.9, .76)); [carpisma_kutu((s * .79, 0, .23), (.28, 1.9, .46)) for s in (-1, 1)]
    T, A = "KahveKoyu", "Siyah"
    with yakin():
        for i in range(5): x = -.328 + i * .164; supur([(x, .95, .7515), (x, -.95, .7515)], lata_k(.041, .150), T if i != 3 else "Kahve", dik=(1, 0, 0), uc="Kahve"); [civ((x, y, .7715), "z", .012, .004, "GriKoyu", 5) for y in (-.62, .62)]
        for s in (-1, 1):
            for i in range(2): x = s * (.72 + i * .143); supur([(x, .95, .4515), (x, -.95, .4515)], lata_k(.041, .135), T, dik=(1, 0, 0), uc="Kahve"); [civ((x, y, .4715), "z", .012, .004, "GriKoyu", 5) for y in (-.62, .62)]
        for y in (-.62, .62):
            supur([(-.90, y, .405), (.90, y, .405)], kare_k(.05, .05), A); supur([(-.38, y, .706), (.38, y, .706)], kare_k(.05, .05), A)
            for s in (-1, 1): supur([(s * .60, y, .012), (s * .56, y, .05), (s * .27, y, .69)], kare_k(.045, .045), A); ayak_plaka(s * .60, y, .12, .10, A, kal=.012, civata="Kahve", pay=.022, r=.010); civ((s * .40, y + (.0255 if y > 0 else -.0255), .405), "y" if y > 0 else "-y", .014, .008, "Metal")
        supur([(0, -.62, .405), (0, .62, .405)], kare_k(.03, .05), A, dik=(-1, 0, 0), kapak=(False, False)); [supur([(0, t * .60, .40), (0, t * .22, .715)], kare_k(.022, .04), A, dik=(-1, 0, 0), kapak=(False, False)) for t in (-1, 1)]
    with uzakta():
        for x, w, z in ((0, .81, .772), (-.79, .28, .472), (.79, .28, .472)): lof([[(x - w / 2, -.95, z - .042), (x + w / 2, -.95, z - .042), (x + w / 2, .95, z - .042), (x - w / 2, .95, z - .042)], [(x - w / 2, -.95, z), (x + w / 2, -.95, z), (x + w / 2, .95, z), (x - w / 2, .95, z)]], T, alt=True)
        for y in (-.62, .62): [supur([(s * .60, y, 0), (s * .27, y, .73)], kare_k(.05, .05), A, kapak=(False, False)) for s in (-1, 1)]; supur([(-.90, y, .405), (.90, y, .405)], kare_k(.05, .05), A)

# ---------------------------------------------------------------- otobüs durağı
DURAK_HAT = ("STADYUM", "KÜTÜPHANE", "CL MEYDANI", "SAĞLIK MRK", "YURTLAR")
def otobus_simge(c, eksen, r, zem):
    """Beyaz otobüs işareti: gövde, camlar, tekerler."""
    E = _eksen(c, eksen); f = lambda a0, b0, a1, b1, renk, h: yz([E(a0 * r, b0 * r, h), E(a1 * r, b0 * r, h), E(a1 * r, b1 * r, h), E(a0 * r, b1 * r, h)], renk)
    q = [(-1, -.6), (1, -.6), (1, .5), (.86, .66), (-.86, .66), (-1, .5)]; yz([E(a * r, b * r, 0) for a, b in q], "Beyaz")
    for i in range(3): f(-.84 + i * .57, .02, -.36 + i * .57, .44, zem, .0012)
    f(-.9, -.30, .9, -.20, zem, .0012)
    for a in (-.55, .55): pul(E(a * r, -.6 * r, .0014), .2 * r, "Beyaz", eksen, 8); pul(E(a * r, -.6 * r, .0026), .1 * r, zem, eksen, 6)
@bina("durak")
def _():
    """Kampüs ring durağı: kavisli kenet çatı, çerçevesiz cam arka, latalı oturak, ışıklı ilan panosu, hat tabelası."""
    B, C = "Mavi", "MaviKoyu"; f = lambda t: (-.95 + 1.9 * t, 2.34 + .26 * math.sin(math.pi * (t * .85 + .1)))
    with carp():
        for x in (-.62, .62):
            for y in (-1.9, 0, 1.9):
                if x < 0 or y: silindir(x, y, 0, 2.35, .04, B, 8, kati=True)
        kutu((-.38, -.1, .46), (.38, 3.2, .05), "Ahsap", kati=True); carpisma_kutu((-.64, 0, 1.2), (.06, 3.8, 1.9)); carpisma_kutu((0, 1.92, 1.2), (1.2, .06, 2))
    with yakin():
        # direkler: köşesi kırık kutu profil, ayak plakası, kaburgaya kaynak
        K8 = [(a * .036, b * .036) for a, b in ((-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7), (-1, -.7))]
        for x in (-.62, .62):
            for y in (-1.9, 0, 1.9):
                if x > 0 and y == 0: continue
                zt = f((x + .95) / 1.9)[1] - .10; lof([[(x + a, y + b, z) for a, b in K8] for z in (.012, .10, zt)], [C, B, B], ust=False); ayak_plaka(x, y, .17, .15, C, kal=.014, civata="Metal", pay=.024, r=.013)
        # kaburgalar, aşıklar, çatı sacı
        n = 12; hat = [f(i / n) for i in range(n + 1)]
        for y in (-1.9, 0, 1.9): supur([(x, y, z - .075) for x, z in hat], kare_k(.07, .05), B)
        for x, z in (hat[1], hat[4], hat[8], hat[11]): supur([(x, 2.12, z - .025), (x, -2.12, z - .025)], kare_k(.035, .04), C, dik=(1, 0, 0))
        for (x0, z0), (x1, z1) in zip(hat, hat[1:]): yz([(x0, -2.15, z0), (x1, -2.15, z1), (x1, 2.15, z1), (x0, 2.15, z0)], "MaviAcik"); yz([(x0, 2.15, z0 - .008), (x1, 2.15, z1 - .008), (x1, -2.15, z1 - .008), (x0, -2.15, z0 - .008)], "BeyazKirli")
        for i in range(10):   # sacın dik kenetleri
            y = -2.02 + i * .449; supur([(x, y, z + .010) for x, z in hat[::2]], kare_k(.028, .016), "MaviGri", kapak=(True, True), atla=(3,))
        for y, s in ((-2.15, -1), (2.15, 1)): supur([(x, y + s * .012, z - .018) for x, z in hat], kare_k(.075, .024), C)
        supur([(-.955, 2.17, hat[0][1] - .03), (-.955, -2.17, hat[0][1] - .03)], [(.05, .05), (.05, .058), (-.05, .058), (-.05, -.05), (.05, -.05), (.05, -.042), (-.038, -.042), (-.038, .05)][::-1], "GriAcik", dik=(-1, 0, 0))   # arkada yağmur oluğu
        supur([(-.955, -1.98, hat[0][1] - .07), (-.955, -1.98, 2.16), (-.69, -1.955, 2.02), (-.69, -1.955, .14), (-.76, -1.955, .07)], boru_k(.024, 6), "GriAcik"); [pah((-.66, -1.955, z), .07, .02, .056, C, "-x", .002) for z in (.6, 1.7)]
        # öndeki alın: durağın adı
        xz = hat[-1][1]; pah((.935, 0, xz - .01), 4.28, .19, .035, C, "x", .008); yaz("DAÜ KAMPÜS RİNG", .971, -.62, xz - .008, .105, "Beyaz", 0, sade=.45); otobus_simge((.9712, .55, xz - .010), "x", .085, C); [levha((.971, 1.35, xz + .032 - .042 * i), .95 - .2 * i, .016, r, "x") for i, r in enumerate(("Turuncu", "MaviAcik", "Beyaz"))]
        # arka cam: dört pano, paslanmaz kelepçeler, buzlu şerit
        for y0, y1 in ((-1.84, -.98), (-.92, -.06), (.06, .92), (.98, 1.84)):
            camlevha(y0, y1, .50, 1.98, -.64)
            for z in (.50, 1.98):
                for y in (y0 + .16, y1 - .16): [pah((-.64 + s * .006, y, z + (.02 if z < 1 else -.02)), .05, .075, .014, "GriAcik", "x" if s > 0 else "-x", .004) for s in (1, -1)]
            for s in (1, -1):
                for k in range(7): levha((-.64 + s * .0068, y0 + .43 + (k - 3) * .118, 1.32), .066, .066, "BuzMavi", "x" if s > 0 else "-x", 45)
                levha((-.64 + s * .0068, (y0 + y1) / 2, 1.40), .80, .010, "BuzMavi", "x" if s > 0 else "-x"); levha((-.64 + s * .0068, (y0 + y1) / 2, 1.24), .80, .010, "BuzMavi", "x" if s > 0 else "-x")
        for z in (.45, 2.03): supur([(-.64, 1.9, z), (-.64, -1.9, z)], kare_k(.05, .045), B, dik=(1, 0, 0), kapak=(False, False))
        # oturak: dört lata, üç konsol, iki ayırma kolu
        for i in range(4): x = -.535 + i * .102; supur([(x, 1.5, .4675), (x, -1.7, .4675)], lata_k(.035, .088), "Ahsap", dik=(1, 0, 0), uc="AhsapAcik"); [civ((x, y, .4845), "z", .012, .004, "GriKoyu", 5) for y in (-1.45, -.1, 1.25)]
        for y in (-1.45, -.1, 1.25): supur([(-.60, y, .425), (-.18, y, .425)], kare_k(.045, .05), B); supur([(-.40, y, .41), (-.40, y, .012)], kare_k(.06, .05), B, kapak=(False, False)); ayak_plaka(-.40, y, .20, .12, C, civata="Metal", pay=.024, r=.011)
        for y in (-.78, .58): supur([(-.56, y, .48), (-.56, y, .66), (-.50, y, .70), (-.26, y, .70), (-.20, y, .66), (-.20, y, .48)], kare_k(.018, .045), "GriAcik", kapak=(False, False))
        # çatı altında çizgi ışık
        x, z = hat[6]; supur([(x, 1.75, z - .072), (x, -1.75, z - .072)], [(-.03, -.035), (.03, -.055), (.03, .055), (-.03, .035)], "GriAcik", dik=(1, 0, 0)); levha((x, 0, z - .1025), .055, 3.4, "SariAcik", "-z")
        # yandaki ışıklı pano: dışta ring hattı ve saatleri, içte ilanlar
        lof([[(x, y, z) for x, y in ((-.56, 1.86), (.56, 1.86), (.56, 1.98), (-.56, 1.98))] for z in (.30, 2.10)], "Antrasit", alt=True); lof([[(x, y, z) for x, y in ((-.58, 1.84), (.58, 1.84), (.58, 2.0), (-.58, 2.0))] for z in (2.10, 2.15)], C, alt=True)
        for x in (-.40, .40): lof([[(x + a * .03, 1.92 + b * .03, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (.012, .30)], C, ust=False); ayak_plaka(x, 1.92, .13, .13, C, civata="Metal", pay=.022, r=.011)
        for e, y in (("y", 1.98), ("-y", 1.86)):
            for a, b, w, h in ((0, 2.055, 1.08, .06), (0, .355, 1.08, .06), (-.51, 1.205, .06, 1.64), (.51, 1.205, .06, 1.64)): pah((a, y, b), w, h, .018, "GriAcik", e, .006)
        yo = 1.984; levha((0, yo, 1.205), .98, 1.66, "Beyaz", "y"); levha((0, yo + .001, 1.90), .96, .25, C, "y"); yaz("RİNG HATTI", 0, yo + .003, 1.93, .085, "Beyaz", 90, sade=.45); levha((0, yo + .002, 1.84), .46, .012, "Turuncu", "y")
        levha((.32, yo + .001, 1.24), .016, .98, "Turuncu", "y")
        for i, t in enumerate(DURAK_HAT):
            z = 1.70 - i * .23; pul((.32, yo + .002, z), .034, "Turuncu", "y", 10); pul((.32, yo + .003, z), .019, "Beyaz", "y", 8); yaz(t, .245, yo + .002, z, .052, C if i else "TuruncuKoyu", 90, ortala=False, sade=.6)
            levha((-.30, yo + .002, z), .26, .15, "BuzMavi" if i % 2 else "GriAcik", "y"); [levha((-.30 - .085 + .085 * k, yo + .003, z + .035 - .035 * m), .05, .014, "GriKoyu", "y") for k in range(3) for m in range(3)]
        levha((0, yo + .001, .56), .90, .20, "Hardal", "y"); yaz("SEFERLER 07.30-22.30", 0, yo + .003, .56, .050, C, 90, sade=.7)
        yi = 1.856; levha((0, yi, 1.205), .98, 1.66, "Beton", "-y"); levha((0, yi - .001, 1.95), .94, .13, B, "-y"); yaz("İLAN PANOSU", 0, yi - .003, 1.95, .065, "Beyaz", 270, sade=.6)
        for i, (a, b, w, h, r, d) in enumerate(((-.30, 1.66, .26, .36, "Beyaz", 2), (.02, 1.70, .24, .32, "Sari", -3), (.33, 1.64, .25, .35, "MaviAcik", 1), (-.28, 1.24, .28, .38, "SariAcik", -2), (.05, 1.28, .27, .36, "Beyaz", 3), (.35, 1.22, .22, .32, "Pembe", -4), (-.25, .80, .34, .26, "YesilAcik", 2), (.13, .82, .24, .34, "Beyaz", -2), (.37, .78, .20, .28, "Turuncu", 4))):
            q = yi - .002 - .0006 * i; levha((a, q, b), w, h, r, "-y", d); s, c = math.sin(math.radians(d)), math.cos(math.radians(d)); p = lambda u, v: (a + u * c - v * s, q - .0005, b + u * s + v * c); levha(p(0, h * .30), w * .74, h * .13, ("MaviKoyu", "Kirmizi", "Lacivert", "Yesil")[i % 4], "-y", d); [levha(p(-w * .06 * (k % 2), h * (.08 - .14 * k)), w * (.72 - .12 * (k % 2)), h * .035, "GriOrta", "-y", d) for k in range(3 if i % 3 else 2)]; civ((a, q, b + h * .44), "-y", .011, .010, ("Kirmizi", "Mavi", "Yesil")[i % 3], 5)
        # hat tabelası: ayrı direkte iki yüzlü levha, altında hat numaraları, sefer çizelgesi kutusu
        with yerel(.75, -2.6):
            ayak_plaka(0, 0, .22, .22, "Siyah", kal=.016, civata="Metal", pay=.032, r=.014); torna(0, 0, [(.055, .016), (.055, .09), (.034, .11), (.034, 2.60), (.040, 2.61), (.026, 2.645), (0, 2.66)], "Siyah", 10)
            H = lambda w, h, x, zo: [(x, a, zo + b) for a, b in ((-w + .05, -h), (w - .05, -h), (w, -h + .05), (w, h - .05), (w - .05, h), (-w + .05, h), (-w, h - .05), (-w, -h + .05))]   # direği içine alan kaset tabela, köşeleri kırık
            def kaset(w, h, d, zo, renk, yan): a, b = H(w, h, -d, zo), H(w, h, d, zo); [yz([a[(k + 1) % 8], a[k], b[k], b[(k + 1) % 8]][::-1], yan) for k in range(8)]; yz(b, renk); yz(a[::-1], renk)
            kaset(.275, .30, .048, 2.33, "Turuncu", "TuruncuKoyu"); [kaset(.20, .068, .044, 1.945 - k * .155, r, r) for k, r in enumerate(("Mavi", "Yesil"))]
            for e, s, yo_ in (("x", 1, 0), ("-x", -1, 180)):
                x = s * .0488; otobus_simge((x, 0, 2.47), e, .13, "Turuncu"); yaz("OTOBÜS", x + s * .0005, 0, 2.265, .078, "Beyaz", yo_, sade=.4); yaz("DURAĞI", x + s * .0005, 0, 2.145, .078, "Beyaz", yo_, sade=.4); [yaz(f"RİNG {k + 1}", s * .0448, 0, 1.945 - k * .155, .068, "Beyaz", yo_, sade=.55) for k in (0, 1)]
            pah((.034, 0, 1.30), .24, .34, .035, "GriAcik", "x", .006); levha((.0695, 0, 1.30), .20, .30, "Beyaz", "x"); levha((.0700, 0, 1.42), .20, .05, C, "x"); [levha((.0700, -.065 + .045 * (k % 4), 1.36 - .032 * (k // 4)), .030, .012, "GriKoyu", "x") for k in range(24)]
            [torna(0, 0, [(.034, z - .02), (.042, z - .015), (.042, z + .015), (.034, z + .02)], "GriKoyu", 8, ust=False) for z in (1.20, 1.40, 1.70)]
    with uzakta():
        for x in (-.62, .62):
            for y in (-1.9, 0, 1.9):
                if x < 0 or y: lof([[(x + a * .036, y + b * .036, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0, f((x + .95) / 1.9)[1] - .02)], B, ust=False)
        hat = [f(i / 6) for i in range(7)]
        for (x0, z0), (x1, z1) in zip(hat, hat[1:]): yz([(x0, -2.16, z0), (x1, -2.16, z1), (x1, 2.16, z1), (x0, 2.16, z0)], "MaviAcik"); yz([(x0, 2.16, z0 - .05), (x1, 2.16, z1 - .05), (x1, -2.16, z1 - .05), (x0, -2.16, z0 - .05)], "MaviGri"); [yz(P[::s], C) for s in (1, -1) for P in ([(x0, -2.16 * s, z0 - .06), (x1, -2.16 * s, z1 - .06), (x1, -2.16 * s, z1), (x0, -2.16 * s, z0)],)]
        pah((.935, 0, hat[-1][1] - .01), 4.3, .19, .035, C, "x", .008); levha((.971, -.62, hat[-1][1] - .01), 1.25, .06, "MaviAcik", "x"); yz([(-.95, 2.16, hat[0][1] - .06), (-.95, -2.16, hat[0][1] - .06), (-.95, -2.16, hat[0][1]), (-.95, 2.16, hat[0][1])], C)
        for y0, y1 in ((-1.86, -.03), (.03, 1.86)): camlevha(y0, y1, .50, 1.98, -.64)
        for s in (1, -1): levha((-.64 + s * .009, 0, 1.32), 3.6, .12, "MaviSoluk", "x" if s > 0 else "-x")
        for z in (.46, 2.02): supur([(-.64, 1.9, z), (-.64, -1.9, z)], kare_k(.06, .045), B, dik=(1, 0, 0), kapak=(False, False))
        lof([[(-.58, -1.7, z), (-.18, -1.7, z), (-.18, 1.5, z), (-.58, 1.5, z)] for z in (.44, .485)], "Ahsap", alt=True); [supur([(-.40, y, .44), (-.40, y, 0)], kare_k(.06, .05), B, kapak=(False, False)) for y in (-1.45, 1.25)]
        lof([[(x, y, z) for x, y in ((-.56, 1.86), (.56, 1.86), (.56, 1.98), (-.56, 1.98))] for z in (.30, 2.13)], "GriAcik"); [supur([(x, 1.92, .30), (x, 1.92, 0)], kare_k(.07, .07), C, kapak=(False, False)) for x in (-.40, .40)]
        for e, y in (("y", 1.985), ("-y", 1.855)): levha((0, y, 1.13), .98, 1.52, "Beyaz" if e == "y" else "Beton", e); levha((0, y + (.003 if e == "y" else -.003), 1.92), .98, .24, C if e == "y" else B, e)
        levha((.32, 1.99, 1.24), .03, .95, "Turuncu", "y"); levha((-.30, 1.99, 1.24), .26, 1.0, "BuzMavi", "y")
        for k, r in enumerate(("Beyaz", "Sari", "MaviAcik", "SariAcik", "Beyaz", "Pembe")): levha((-.29 + .31 * (k % 3), 1.850, 1.62 - .44 * (k // 3)), .24, .34, r, "-y")
        with yerel(.75, -2.6):
            torna(0, 0, [(.04, 0), (.036, 2.64)], "Siyah", 5); [levha((s * .046, 0, 2.33), .55, .60, "Turuncu", "x" if s > 0 else "-x") for s in (1, -1)]; [levha((s * .050, 0, z), w, h, "Beyaz", "x" if s > 0 else "-x") for s in (1, -1) for z, w, h in ((2.48, .25, .15), (2.265, .33, .05), (2.155, .33, .05))]
            [levha((s * .044, 0, 1.945 - .155 * k), .40, .125, r, "x" if s > 0 else "-x") for s in (1, -1) for k, r in enumerate(("Mavi", "Yesil"))]; levha((.06, 0, 1.30), .24, .34, "BeyazKirli", "x"); levha((-.04, 0, 1.30), .24, .34, "GriAcik", "-x")

# ---------------------------------------------------------------- çit
def _tel(hat_x, z0, z1, adim, en, y, renk, yon):
    """Baklava tel örgünün bir yöndeki çapraz telleri, dikdörtgene kırpılmış."""
    H = z1 - z0; o = en * .7071
    for i in range(int((hat_x + H) / adim) + 1):
        a = adim * (i + .5); x0, x1 = max(0, a - H), min(hat_x, a)
        if x1 - x0 < .03: continue
        P = [(x, z0 + (a - x) if yon > 0 else z1 - (a - x)) for x in (x0, x1)]; (xa, za), (xb, zb) = P; u, v = (o, o) if yon > 0 else (o, -o)
        for s in (1, -1): q = [(xa - u / 2, y - s * .0012, za - v / 2), (xb - u / 2, y - s * .0012, zb - v / 2), (xb + u / 2, y - s * .0012, zb + v / 2), (xa + u / 2, y - s * .0012, za + v / 2)]; yz(q[::s] if yon > 0 else q[::-s], renk)
@bina("cit3")
def _():
    """3 m'lik kort çiti: boru direk, baklava tel örgü, altında halkalarından bağlı lacivert bez. x boyunca uzanır."""
    with carp(): carpisma_kutu((1.5, 0, 1.8), (3, .08, 3.6))
    Y = "Yesil"
    with yakin():
        torna(0, 0, [(.095, 0), (.085, .05)], "Beton", 6); torna(0, 0, [(.038, .05), (.038, 3.575), (0, 3.615)], Y, 8)
        for z in (.08, 1.83, 3.54): supur([(0, 0, z), (3, 0, z)], boru_k(.021, 5, 18), Y, kapak=(False, False))
        _tel(3, 1.85, 3.52, .20, .0075, -.004, Y, 1); _tel(3, 1.85, 3.52, .20, .0075, .004, Y, -1)
        xs = [.05, .75, 1.5, 2.25, 2.95]; d = [0, .040, -.014, .036, 0]   # bezin boğum aralarında rüzgârla şişmesi
        for (x0, d0), (x1, d1) in zip(zip(xs, d), list(zip(xs, d))[1:]):
            for s in (-1, 1): P = [(x0, d0 + s * .004, .12), (x1, d1 + s * .004, .12), (x1, d1 * .3 + s * .004, 1.76), (x0, d0 * .3 + s * .004, 1.76)]; yz(P if s < 0 else P[::-1], "Lacivert"); P = [(x, y + s * .002, z) for (x, y, _), z in zip((P[3], P[2], P[2], P[3]), (1.70, 1.70, 1.765, 1.765))]; yz(P if s < 0 else P[::-1], "MaviKoyu")
        for x in (.05, .78, 1.5, 2.22, 2.95):
            for s in (-1, 1): levha((x, s * .024, 1.795), .012, .11, "BeyazKirli", "-y" if s < 0 else "y")
    with uzakta():
        lof([[(a * .035, b * .035, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0, 3.6)], Y)
        for z in (1.83, 3.54): supur([(0, 0, z), (3, 0, z)], kare_k(.045, .04), Y, kapak=(False, False))
        for s in (-1, 1): levha((1.5, s * .005, .94), 2.92, 1.68, "Lacivert", "-y" if s < 0 else "y"); [levha((1.5, s * .004, z), 3, .014, Y, "-y" if s < 0 else "y") for z in (2.12, 2.40, 2.69, 2.97, 3.25)]
@bina("parmaklik3")
def _():
    """3 m'lik sınır çiti: harpuştalı alçak beton duvar, başlıklı baba, mızrak uçlu beyaz demir. x boyunca."""
    with carp(): kutu((1.5, 0, .3), (3, .22, .6), "BeyazKirli", kati=True); kutu((0, 0, .95), (.3, .3, 1.9), "BeyazKirli", kati=True); carpisma_kutu((1.5, 0, 1.0), (3, .1, 2))
    G, W = "BeyazKirli", "Beyaz"
    with yakin():
        D = [(-.125, 0), (-.125, .09), (-.105, .115), (-.105, .525), (-.140, .535), (-.140, .575), (-.05, .605)]; D = D + [(-y, z) for y, z in D[::-1]]; R = ["Beton", "Beton", G, "Beton", G, G, G, G, G, "Beton", G, "Beton", "Beton"]
        for i in range(len(D) - 1): (y0, z0), (y1, z1) = D[i], D[i + 1]; yz([(0, y0, z0), (3, y0, z0), (3, y1, z1), (0, y1, z1)], R[i])
        yz([(3, y, z) for y, z in D[::-1]], G)
        k = lambda r, z: [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]; lof([k(.165, 0), k(.165, .10), k(.148, .125), k(.148, 1.855), k(.188, 1.895), k(.188, 1.94), [(0, 0, 2.0)]], ["Beton", "Beton", G, "Beton", W, W])
        for z in (.70, 1.56, 1.70): supur([(.14, 0, z), (2.87, 0, z)], kare_k(.032, .038), W, kapak=(False, z == 1.70))
        for i in range(1, 15):
            x = .15 + i * .18; g = .0115; lof([[(x + a * g, b * g, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (.59, 1.715)], W, ust=False); lof([[(x + a * .021, b * .021, 1.716) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x, 0, 1.815)]], W)
            if i % 3 == 0: lof([[(x + a * g, b * g, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for g, z in ((.0115, 1.10), (.025, 1.135), (.0115, 1.17))], W, ust=False)   # döküm boncuk
    with uzakta():
        for y in (-.12, .12): yz([(0, y, 0), (3, y, 0), (3, y, .59), (0, y, .59)][::1 if y < 0 else -1], G)
        yz([(0, -.12, .59), (3, -.12, .59), (3, .12, .59), (0, .12, .59)], G); yz([(3, -.12, 0), (3, .12, 0), (3, .12, .59), (3, -.12, .59)], G); lof([k(.15, 0), k(.15, 1.88)], G, ust=False); lof([k(.185, 1.88), [(0, 0, 2.0)]], W)
        for z in (.70, 1.56, 1.70): [levha((1.5, s * .02, z), 2.75, .042, W, "-y" if s < 0 else "y") for s in (-1, 1)]
        for i in range(7): [levha((.42 + i * .36, s * .012, 1.18), .042, 1.18, W, "-y" if s < 0 else "y") for s in (-1, 1)]

# ---------------------------------------------------------------- bisiklet parkı, çöp konteyneri, saha projektörü
def simit(c, R, r, renk, n=14, k=4, don=0):
    """y ekseni çevresinde ince halka (lastik, jant). k = 2: yalnız göbeğe bakan şerit."""
    X, Y, Z = c; q = lambda i, j: (X + (R + r * math.cos(math.radians(don) + math.tau * j / k)) * math.cos(math.tau * i / n), Y + r * math.sin(math.radians(don) + math.tau * j / k), Z + (R + r * math.cos(math.radians(don) + math.tau * j / k)) * math.sin(math.tau * i / n))
    for i in range(n):
        for j in range(k if k > 2 else 1): yz([q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)], renk)
def bisiklet(renk, y, egik=6):
    """Kilitli bisiklet: x boyunca, tekerler (-.05) ve (1.0). egik: demire yaslanma açısı."""
    t = math.tan(math.radians(egik)); g = lambda x, z, o=0: (x, y + z * t + o, z); b = lambda a, c, r, re_, k=4: supur([g(*a), g(*c)], boru_k(r, k), re_, dik=(0, 1, 0), kapak=(False, False))
    A, S, O, D, F, H = (-.05, .34), (.24, .80), (.40, .30), (.82, .80), (1.0, .34), (.86, .66)
    for x, z in (A, F):
        c = g(x, z); simit(c, .320, .021, "Siyah", 14, 3, 0); simit(c, .294, .011, "GriAcik", 14, 2, 90); civ((c[0], c[1] + .03, z), "y", .022, .012, "Metal", 5); civ((c[0], c[1] - .03, z), "-y", .022, .012, "Metal", 5)
        for i in range(5): w = math.pi * i / 5 + .2; u, v = math.cos(w), math.sin(w); p = [(x + .29 * u - .0022 * v, c[1], z + .29 * v + .0022 * u), (x - .29 * u - .0022 * v, c[1], z - .29 * v + .0022 * u), (x - .29 * u + .0022 * v, c[1], z - .29 * v - .0022 * u), (x + .29 * u + .0022 * v, c[1], z + .29 * v - .0022 * u)]; yz(p, "Gri", cift=True)
    for p, q, r in ((S, D, .015), (O, (.84, .72), .017), (O, (.225, .85), .015), (O, A, .010), ((.255, .77), A, .009)): b(p, q, r, renk)
    supur([g(.80, .87), g(.86, .66), g(.95, .44), g(1.0, .34)], boru_k(.014, 5), renk, kapak=(False, False)); b((.235, .82), (.215, .93), .012, "Metal")
    lof([[g(.08, .925, -.07), g(.22, .925, -.035), g(.36, .925, -.012), g(.36, .925, .012), g(.22, .925, .035), g(.08, .925, .07)], [g(.07, .965, -.06), g(.22, .955, -.028), g(.35, .955, -.01), g(.35, .955, .01), g(.22, .955, .028), g(.07, .965, .06)]], "Siyah", alt=True)
    supur([g(.82, .97, -.27), g(.90, .98, -.20), g(.80, .96, -.04), g(.80, .96, .04), g(.90, .98, .20), g(.82, .97, .27)], boru_k(.012, 5), "Metal", dik=(0, 0, 1)); [supur([g(.82, .97, s * .27), g(.86, .975, s * .235)], boru_k(.017, 5), "Siyah", dik=(0, 0, 1)) for s in (-1, 1)]; b((.80, .87), (.80, .96), .013, "Metal")
    c = g(*O); torna_ = [(c[0] + .085 * math.cos(math.tau * i / 10), c[1] + .045, c[2] + .085 * math.sin(math.tau * i / 10)) for i in range(10)]; yz(torna_[::-1], "GriKoyu", cift=True)
    supur([(c[0], c[1] + .055, c[2]), (c[0] + .12, c[1] + .06, c[2] - .11)], kare_k(.018, .012), "Metal"); supur([(c[0], c[1] - .055, c[2]), (c[0] - .12, c[1] - .06, c[2] + .11)], kare_k(.018, .012), "Metal"); [pah((c[0] + s * .12, c[1] + s * .105, c[2] - s * .125), .09, .08, .025, "Siyah", p=.005) for s in (-1, 1)]
@bina("bisiklet")
def _():
    """Üstü kavisli bisiklet parkı: konsol kirişli üç direk, dokuz U demiri, üç bisiklet."""
    f = lambda t: (-1.05 + 2.5 * t, 2.30 + .42 * math.sin(math.pi * t * .8)); T = "Turuncu"
    with carp(): [silindir(-.9, y, 0, 2.3, .05, T, 8, kati=True) for y in (-2.4, 0, 2.4)]
    with yakin():
        n = 10; hat = [f(i / n) for i in range(n + 1)]
        for y in (-2.4, 0, 2.4):
            supur([(-.9, y, .014), (-.9, y, 1.96), (-.86, y, 2.14), (-.74, y, 2.29), (-.55, y, 2.41)] + [(x, y, z - .065) for x, z in hat[4::2]], kare_k(.085, .07), T, olcek=[1, 1, 1, 1, .95, .85, .72, .6, .5]); ayak_plaka(-.9, y, .22, .20, T, kal=.016, civata="Kahve", pay=.032, r=.015)
            for a in (0, 90, 180, 270):
                with yerel(-.9, y, a): yz([(.04, -.004, .14), (.04, -.004, .016), (.10, -.004, .016)], T); yz([(.10, .004, .016), (.04, .004, .016), (.04, .004, .14)], T)
        for x, z in (hat[1], hat[4], hat[7], hat[10]): supur([(x - .01, 2.68, z - .025), (x - .01, -2.68, z - .025)], kare_k(.035, .05), "TuruncuKoyu", dik=(1, 0, 0))
        for (x0, z0), (x1, z1) in zip(hat, hat[1:]): yz([(x0, -2.7, z0), (x1, -2.7, z1), (x1, 2.7, z1), (x0, 2.7, z0)], "BeyazKirli"); yz([(x0, 2.7, z0 - .008), (x1, 2.7, z1 - .008), (x1, -2.7, z1 - .008), (x0, -2.7, z0 - .008)], "Kiremit")
        for i in range(9): y = -2.56 + i * .64; supur([(x, y, z + .010) for x, z in hat[::2]], kare_k(.028, .02), "GriAcik", atla=(3,))
        for s in (-1, 1): supur([(x, s * 2.71, z - .018) for x, z in hat[::2]], kare_k(.07, .022), T)
        for x in (-.25, .60): supur([(x, -2.35, .010), (x, 2.35, .010)], kare_k(.02, .08), "Metal", dik=(-1, 0, 0))
        for i in range(9): y = -2.2 + i * .55; supur([(-.25, y, .02), (-.25, y, .56), (-.19, y, .70), (-.05, y, .76), (.40, y, .76), (.54, y, .70), (.60, y, .56), (.60, y, .02)], boru_k(.024, 4, 45), "Sari", kapak=(False, False))
        for y, r in ((-1.60, "Kirmizi"), (-.50, "Mavi"), (1.15, "Antrasit")): bisiklet(r, y)
    with uzakta():
        for y in (-2.4, 0, 2.4): supur([(-.9, y, 0), (-.9, y, 2.12)], boru_k(.05, 3, 180), T, kapak=(False, False)); yz([(-.94, y - .035, 2.10), (-.94, y + .035, 2.10), (.1, y + .03, 2.58), (.1, y - .03, 2.58)][::-1], T, cift=True)
        hat = [f(i / 5) for i in range(6)]
        for (x0, z0), (x1, z1) in zip(hat, hat[1:]): yz([(x0, -2.7, z0), (x1, -2.7, z1), (x1, 2.7, z1), (x0, 2.7, z0)], "BeyazKirli"); yz([(x0, 2.7, z0 - .05), (x1, 2.7, z1 - .05), (x1, -2.7, z1 - .05), (x0, -2.7, z0 - .05)], "Kiremit")
        yz([(.17, -2.2, .72), (.17, 2.2, .72), (.17, 2.2, .78), (.17, -2.2, .78)], "Sari", cift=True)
        for y, r in ((-1.60, "Kirmizi"), (-.50, "Mavi"), (1.15, "Antrasit")): yz([(.36, y + .03, .28), (.44, y + .03, .28), (.86, y + .08, .82), (.20, y + .08, .82)], r, cift=True); [yz([(x - .27, y + .03, .33), (x, y, .05), (x + .27, y + .03, .33), (x, y + .06, .61)], "GriKoyu", cift=True) for x in (-.05, 1.0)]
@bina("konteyner")
def _():
    """1100 litrelik sac çöp konteyneri: kaburgalı gövde, kavisli kapak, muylular, frenli tekerler. Ön yüzü +x."""
    with carp(): carpisma_kutu((0, 0, .65), (1, 1.36, 1.3))
    G = "Yesil"; r = lambda a, b, z, c=0: [(-a + c, -b, z), (a + c, -b, z), (a + c, b, z), (-a + c, b, z)]
    with yakin():
        lof([r(.36, .52, .20), r(.38, .55, .24), r(.465, .64, 1.10), r(.505, .68, 1.115), r(.505, .68, 1.165), r(.46, .64, 1.165)], ["YesilKoyu", G, "YesilKoyu", G, G], alt=True, ust=False)
        for y in (-.42, 0, .42): lof([[(.382, y - .05, .27), (.382, y + .05, .27), (.468, y + .06, 1.06), (.468, y - .06, 1.06)], [(.400, y - .035, .30), (.400, y + .035, .30), (.488, y + .045, 1.03), (.488, y - .045, 1.03)]], "YesilKoyu" if y else G)
        for s in (-1, 1):   # yan muylu, tutamak, reflektör
            e = "y" if s > 0 else "-y"; pah((0, s * .615, .92), .30, .22, .03, G, e, .01); [torna_yan((0, s * (.64 + o), .92), rr, w, re_, 10, s) for o, rr, w, re_ in ((0, .035, .055, "Metal"), (.045, .055, .012, "Metal"))]
            supur([(-.22, s * .60, .62), (-.22, s * .675, .62), (.22, s * .675, .62), (.22, s * .60, .62)], boru_k(.014, 5), "Metal", dik=(0, 0, 1), kapak=(False, False)); pah((s * 0 + .497, s * .56, .98), .10, .16, .006, "Turuncu", "x", .002)
        # kapak: arkadan menteşeli, öne doğru yuvarlanan sac
        kp = [(-.52, 1.17), (-.50, 1.235), (-.36, 1.275), (.0, 1.29), (.30, 1.272), (.46, 1.235), (.515, 1.175)]
        for (x0, z0), (x1, z1) in zip(kp, kp[1:]): yz([(x0, -.69, z0), (x1, -.69, z1), (x1, .69, z1), (x0, .69, z0)], G)
        for s in (-1, 1): P = [(x, s * .69, z) for x, z in kp]; yz(P[::s] if s < 0 else P, G); yz([(-.52, -.69, 1.168), (-.52, .69, 1.168), (.515, .69, 1.168), (.515, -.69, 1.168)], "YesilKoyu") if s > 0 else None
        for y in (-.40, 0, .40): supur([(x, y, z + .004) for x, z in kp[1:-1]], kare_k(.018, .07), "YesilKoyu", atla=(3,))
        for y in (-.30, .30): supur([(.49, y - .09, 1.20), (.555, y - .09, 1.21), (.555, y + .09, 1.21), (.49, y + .09, 1.20)], boru_k(.011, 5), "Metal", dik=(0, 0, 1), kapak=(False, False)); pah((-.525, y, 1.14), .10, .07, .02, "GriKoyu", "-x", .004)
        for x in (-.28, .28):
            for y in (-.42, .42):
                torna(x, y, [(.05, .175), (.05, .20)], "Metal", 6); yatay(x + .02, y, .088, .088, .05, "Siyah", 12, False); yatay(x + .02, y, .088, .04, .056, "Gri", 8, False)
                for s in (-1, 1): yz([(x - .035, y + s * .036, .19), (x + .055, y + s * .036, .19), (x + .040, y + s * .036, .07), (x + .0, y + s * .036, .07)], "Metal", cift=True)
        k = (.468 - .382) / .79; X = lambda z, o=.0225: .382 + k * (z - .27) + o; yz([(X(.60), -.33, .60), (X(.60), .33, .60), (X(.80), .33, .80), (X(.80), -.33, .80)], "Beyaz"); yaz("DAÜ", X(.70) + .0062, 0, .70, .10, "YesilKoyu", sade=.6)
    with uzakta():
        lof([r(.37, .54, .20), r(.465, .64, 1.10), r(.505, .68, 1.115), r(.505, .68, 1.17)], [G, "YesilKoyu", G], alt=True, ust=False); q = [kp_ for kp_ in ((-.52, 1.17), (-.45, 1.25), (0, 1.29), (.42, 1.25), (.515, 1.17))]
        for (x0, z0), (x1, z1) in zip(q, q[1:]): yz([(x0, -.69, z0), (x1, -.69, z1), (x1, .69, z1), (x0, .69, z0)], G)
        for s in (-1, 1): P = [(x, s * .69, z) for x, z in q]; yz(P[::s] if s < 0 else P, G)
        for x in (-.28, .28): [lof([[(x + a * .08, y + b * .03, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0, .2)], "Siyah", ust=False) for y in (-.42, .42)]
        yz([(.445, -.33, .60), (.445, .33, .60), (.467, .33, .80), (.467, -.33, .80)], "Beyaz"); [yz([(.40, s * .42 - .05, .28), (.40, s * .42 + .05, .28), (.488, s * .42 + .06, 1.05), (.488, s * .42 - .06, 1.05)], "YesilKoyu") for s in (-1, 1)]; [levha((.51, s * .56, .98), .10, .16, "Turuncu", "x") for s in (-1, 1)]
def torna_yan(c, r, w, renk, n, s):
    """±y yönüne çıkan mil."""
    X, Y, Z = c; a = [(X + r * math.cos(math.tau * i / n), Z + r * math.sin(math.tau * i / n)) for i in range(n)]
    for i in range(n): p, q = a[i], a[(i + 1) % n]; P = [(p[0], Y + s * w, p[1]), (q[0], Y + s * w, q[1]), (q[0], Y, q[1]), (p[0], Y, p[1])]; yz(P[::-1] if s > 0 else P, renk)
    P = [(x, Y + s * w, z) for x, z in a]; yz(P[::-1] if s > 0 else P, renk)
@bina("projektor")
def _():
    """21 m saha direği: flanşlı kaide, merdiven, korkuluklu platform, on projektör."""
    with carp(): carpisma_kutu((0, 0, 3), (.6, .6, 6))
    M = "GriAcik"
    with yakin():
        lof([[(a * g, b * g, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for g, z in ((.62, 0), (.62, .34), (.58, .40))], "Beton"); torna(0, 0, [(.42, .40), (.42, .43), (.29, .43), (.276, .60), (.25, .612)], ["Metal", "Metal", "GriKoyu", "Metal"], 16, ust=False)
        for i in range(8): a = math.tau * (i + .5) / 8; torna(.355 * math.cos(a), .355 * math.sin(a), [(.03, .43), (.03, .465), (.016, .465), (.016, .52)], ["GriOrta", "GriOrta", "Kahve"], 6)
        torna(0, 0, [(.262, .43), (.215, 7.2), (.232, 7.2), (.228, 7.5), (.208, 7.5), (.172, 13.8), (.188, 13.8), (.185, 14.1), (.166, 14.1), (.13, 20.9), (0, 21.0)], [M, "Metal", "Metal", "Metal", M, "Metal", "Metal", "Metal", M, M], 12)
        pah((0, -.252, 1.35), .20, .55, .016, "Gri", "-y", .008, koseli=True); pul((.06, -.269, 1.35), .016, "Siyah", "-y", 6); yz([(-.06, -.250, 2.0), (.06, -.250, 2.0), (0, -.247, 2.11)], "Sari")
        # merdiven: iki lama, yuvarlak basamak, duvar bağlantıları
        for s in (-1, 1): supur([(.42, s * .19, 2.6), (.36, s * .19, 20.75)], kare_k(.012, .05), "Metal", dik=(0, 1, 0))
        for i in range(40): z = 2.75 + i * .452; x = .42 - .06 * (z - 2.6) / 18.15; supur([(x, .19, z), (x, -.19, z)], boru_k(.013, 3), "Metal", dik=(1, 0, 0), kapak=(False, False))
        for z in (3.2, 7.35, 13.95, 19.6): [supur([(.10, s * .10, z), (.41, s * .19, z)], kare_k(.05, .012), "Metal", dik=(0, 0, 1), kapak=(False, False)) for s in (-1, 1)]
        torna(0, 0, [(.13, 20.50), (1.10, 20.60), (1.12, 20.60), (1.12, 20.70), (1.10, 20.70), (.10, 20.70)], ["GriOrta", "Metal", "Metal", "Metal", "GriOrta"], 16, ust=False)
        for i in range(10):
            with yerel(0, 0, i * 36):
                supur([(1.0, -.29, 20.70), (1.10, -.29, 20.98)], kare_k(.03, .02), "GriKoyu", kapak=(False, False)); supur([(1.0, .29, 20.70), (1.10, .29, 20.98)], kare_k(.03, .02), "GriKoyu", kapak=(False, False))
                e = -28; ca, sa = math.cos(math.radians(e)), math.sin(math.radians(e)); q = lambda u, y, v: (1.10 + u * ca - v * sa, y, 20.98 + u * sa + v * ca); h = lambda u, a, b: [q(u, -a, -b), q(u, a, -b), q(u, a, b), q(u, -a, b)]
                lof([h(-.12, .13, .11), h(.02, .24, .19), h(.12, .27, .22)], [M, M], alt=True, ust=False); yz(h(.105, .25, .20), "SariAcik"); yz([q(.12, -.27, .22), q(.12, .27, .22), q(.22, .25, .205), q(.22, -.25, .205)], M, cift=True)
        for a in range(0, 360, 72):
            with yerel(0, 0, a + 18): supur([(.62, 0, 20.7), (.62, 0, 21.18)], kare_k(.03, .03), "Metal", kapak=(False, True))
    with uzakta():
        silindir(0, 0, 0, .4, .5, "Beton", 8); silindir(0, 0, .4, 21, .26, M, 8, .13); silindir(0, 0, 20.6, 20.7, 1.1, "Metal", 12)
        for i in range(10):
            with yerel(0, 0, i * 36): lof([[(1.04, -.13, 20.86), (1.04, .13, 20.86), (1.04, .13, 21.1), (1.04, -.13, 21.1)], [(1.30, -.27, 20.72), (1.30, .27, 20.72), (1.24, .27, 21.16), (1.24, -.27, 21.16)]], M, alt=True, ust=False); yz([(1.30, -.25, 20.74), (1.30, .25, 20.74), (1.24, .25, 21.14), (1.24, -.25, 21.14)], "SariAcik")
        [yz([(.42, s * .19 - .02, 2.6), (.42, s * .19 + .02, 2.6), (.36, s * .19 + .02, 20.7), (.36, s * .19 - .02, 20.7)], "Metal", cift=True) for s in (-1, 1)]

# ---------------------------------------------------------------- spor
def serit(a, b, en, renk, yon="y"):
    """İki yüzlü ince ip: a'dan b'ye. yon: enin açıldığı eksen."""
    o = dict(x=(en / 2, 0, 0), y=(0, en / 2, 0), z=(0, 0, en / 2))[yon]; f = lambda p, s: tuple(p[i] + s * o[i] for i in range(3)); yz([f(a, -1), f(b, -1), f(b, 1), f(a, 1)], renk, cift=True)
def file_(y0, y1, alt, ust, ara, dik_ara, renk="Antrasit", en=.006):
    """x = 0 düzleminde gergin file. ust: y'ye göre üst kot."""
    n = round((y1 - y0) / ara)
    for i in range(1, n): y = y0 + (y1 - y0) * i / n; serit((0, y, alt), (0, y, ust(y)), en, renk, "y")
    m = round((ust(y0) - alt) / dik_ara); k = 6
    for j in range(m):
        for i in range(k): ya, yb = y0 + (y1 - y0) * i / k, y0 + (y1 - y0) * (i + 1) / k; serit((0, ya, alt + (ust(ya) - alt) * j / m), (0, yb, alt + (ust(yb) - alt) * j / m), en, renk, "z")
def bant_(y0, y1, kot, boy, kal, renk, k=8):
    """Filenin beyaz bez bandı, kota göre sarkar."""
    for i in range(k):
        ya, yb = y0 + (y1 - y0) * i / k, y0 + (y1 - y0) * (i + 1) / k; za, zb = kot(ya), kot(yb)
        for s in (-1, 1): P = [(s * kal, ya, za - boy), (s * kal, yb, zb - boy), (s * kal, yb, zb), (s * kal, ya, za)]; yz(P if s > 0 else P[::-1], renk)
        yz([(kal, ya, za), (kal, yb, zb), (-kal, yb, zb), (-kal, ya, za)], renk)
@bina("tenis")
def _():
    """Tenis filesi ve hakem sandalyesi. Bant ortada kayışla aşağı çekilir."""
    with carp(): [silindir(0, y, 0, 1.12, .05, "Yesil", 8, kati=True) for y in (-6.2, 6.2)]; carpisma_kutu((0, 0, .5), (.06, 12.4, 1))
    kot = lambda y: .945 + .085 * (abs(y) / 6.2) ** 1.6; Y = "Yesil"
    with yakin():
        for s in (-1, 1): y = s * 6.2; torna(0, y, [(.075, 0), (.075, .02), (.045, .03), (.045, 1.09), (.052, 1.10), (.052, 1.115), (0, 1.13)], ["GriKoyu", "GriKoyu", Y, "Metal", "Metal", "Metal"], 10); pah((.045, y, .78), .07, .12, .06, "Metal", "x", .008); supur([(.105, y, .80), (.13, y, .80), (.13, y, .68)], boru_k(.009, 5), "GriKoyu", kapak=(False, True))
        file_(-6.15, 6.15, .05, kot, .15, .13); bant_(-6.16, 6.16, kot, .065, .008, "Beyaz")
        for x in (-.010, .010): levha((x, 0, .49), .05, .92, "Beyaz", "x" if x > 0 else "-x")
        pah((0, 0, 0), .10, .10, .012, "Metal")
        with yerel(0, 7.3):   # hakem sandalyesi (sahaya bakar: -y)
            for x in (-.30, .30): supur([(x, -.27, .0), (x * .85, -.20, 1.78)], kare_k(.035, .04), Y); supur([(x, .34, .0), (x * .85, .22, 1.80), (x * .85, .27, 2.0 - .17)], kare_k(.035, .04), Y); supur([(x * .92, -.24, .95), (x * .92, .28, .95)], kare_k(.03, .03), Y, dik=(-1, 0, 0), kapak=(False, False))
            for i in range(5): z = .28 + .32 * i; t = z / 1.78; k = .30 * (1 - .15 * t); supur([(-k, -.27 + .07 * t, z), (k, -.27 + .07 * t, z)], kare_k(.022, .05), "Metal", kapak=(False, False))
            for i in range(4): supur([(-.30, -.20 + .115 * i, 1.775), (.30, -.20 + .115 * i, 1.775)], lata_k(.028, .10, .008), "AhsapAcik")
    with uzakta():
        for s in (-1, 1): silindir(0, s * 6.2, 0, 1.12, .05, Y, 5)
        bant_(-6.16, 6.16, kot, .07, .01, "Beyaz", 2); [serit((0, -6.15, z), (0, 6.15, z), .012, "Antrasit", "z") for z in (.10, .30, .50, .70)]; serit((0, 0, .02), (0, 0, .94), .05, "Beyaz")
        with yerel(0, 7.3): [serit((x, y, 0), (x * .85, y * .75, 1.78), .045, Y, "x") for x in (-.30, .30) for y in (-.27, .32)]; kutu((0, -.02, 1.775), (.62, .46, .04), "AhsapAcik")
def pota():
    """Basketbol potası: yastıklı direk, çift kollu konsol, çerçeveli pano, çember ve file."""
    with carp(): silindir(0, 0, 0, 3.6, .11, "Beyaz", 10, .09, kati=True); kutu((1.2, 0, 3.42), (.05, 1.8, 1.05), "BeyazKirli", kati=True)
    W, R = "Beyaz", "Kirmizi"; n = 14; cem = [(1.5 + .23 * math.cos(math.tau * i / n), .23 * math.sin(math.tau * i / n)) for i in range(n)]
    with yakin():
        ayak_plaka(0, 0, .46, .46, "GriOrta", kal=.02, civata="Metal", pay=.06, r=.024); torna(0, 0, [(.10, .02), (.09, 3.60), (.02, 3.63)], W, 12)
        lof([[(a * g, b * g, z) for a, b in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))] for g, z in ((.15, .10), (.165, .125), (.165, 1.92), (.15, 1.95))], "Mavi", ust=True); [levha((0, s * .1655, 1.0), .012, 1.78, "MaviKoyu", "y" if s > 0 else "-y") for s in (-1, 1)]; [serit((-.166, 0, z - .03), (-.166, 0, z + .03), .20, "Siyah") for z in (.5, 1.5)]
        for y in (-.16, .16): supur([(0, y * .5, 3.50), (.5, y, 3.52), (1.13, y * 1.6, 3.60)], boru_k(.030, 6), W, dik=(0, 1, 0), kapak=(False, False)); supur([(0, y * .5, 2.62), (1.13, y * 1.6, 3.12)], boru_k(.026, 6), W, dik=(0, 1, 0), kapak=(False, False))
        [torna(0, 0, [(.095, z - .05), (.118, z - .045), (.118, z + .045), (.095, z + .05)], "GriAcik", 10, ust=False) for z in (2.62, 3.50)]
        for z in (3.12, 3.60): supur([(1.145, .62, z), (1.145, -.62, z)], kare_k(.05, .04), "GriAcik", dik=(1, 0, 0))
        lof([[(x, -.90, 2.90), (x, .90, 2.90), (x, .90, 3.95), (x, -.90, 3.95)] for x in (1.172, 1.222)], "GriAcik", alt=True, ust=False); levha((1.2222, 0, 3.425), 1.80, 1.05, "BeyazKirli", "x")
        for a, b, w, h in ((0, 3.925, 1.80, .05), (0, 2.925, 1.80, .05), (-.875, 3.425, .05, .95), (.875, 3.425, .05, .95), (0, 3.535, .61, .045), (0, 3.115, .61, .045), (-.2825, 3.325, .045, .375), (.2825, 3.325, .045, .375)): levha((1.2235, a, b), w, h, R, "x")
        lof([[(x, a, z) for a, z in ((-.88, 2.82), (.88, 2.82), (.94, 2.88), (.94, 3.06), (.86, 3.06), (.86, 2.94), (-.86, 2.94), (-.86, 3.06), (-.94, 3.06), (-.94, 2.88))] for x in (1.165, 1.235)], "Mavi", alt=True)   # alt kenar yastığı
        pah((1.224, 0, 3.05), .20, .16, .03, "Turuncu", "x", .006); [supur([(1.25, y, 3.045), (1.30, y * .8, 3.05)], kare_k(.025, .02), "Turuncu", kapak=(False, False)) for y in (-.09, .09)]
        for (x0, y0), (x1, y1) in zip(cem, cem[1:] + cem[:1]): supur([(x0, y0, 3.05), (x1, y1, 3.05)], boru_k(.011, 5), "Turuncu", dik=(0, 0, 1), kapak=(False, False))
        ic = lambda i, z: (1.5 + (.225 - .10 * min(1, (3.04 - z) / .30)) * math.cos(math.tau * i / n), (.225 - .10 * min(1, (3.04 - z) / .30)) * math.sin(math.tau * i / n), z)
        for k in range(3):
            for i in range(k % 2, n, 2):
                for d in (-1, 1): serit(ic(i, 3.04 - .14 * k), ic(i + d, 3.04 - .14 * (k + 1)), .009, W, "y" if abs(math.sin(math.tau * i / n)) < .7 else "x")
    with uzakta():
        silindir(0, 0, 0, 3.6, .10, W, 4); lof([[(a * .165, b * .165, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (.1, 1.95)], "Mavi"); serit((0, 0, 3.5), (1.2, 0, 3.55), .12, W); lof([[(x, -.90, 2.90), (x, .90, 2.90), (x, .90, 3.95), (x, -.90, 3.95)] for x in (1.17, 1.222)], "BeyazKirli", alt=True)
        [levha((1.224, a, b), w, h, R, "x") for a, b, w, h in ((0, 3.33, .61, .42),)]; levha((1.225, 0, 3.33), .52, .33, "BeyazKirli", "x"); [serit(a, b, .03, "Turuncu", "z") for a, b in (((1.27, -.2, 3.05), (1.70, -.2, 3.05)), ((1.27, .2, 3.05), (1.70, .2, 3.05)), ((1.70, -.2, 3.05), (1.70, .2, 3.05)))]
K.BINALAR["pota"] = pota
def kale_(G, H, D, ust, ara, r, zemin=True):
    """Futbol kalesi. G yarı genişlik, H üst direk kotu, D derinlik, ust filenin üstte geriye gittiği pay (0: doğrudan eğik)."""
    W, N = "Beyaz", "BeyazKirli"; hat = ([(0, H), (-ust, H - .09), (-D, .03)] if ust else [(0, H), (-D, .03)]); n = round(2 * G / ara)
    supur([(0, -G, 0), (0, -G, H), (0, G, H), (0, G, 0)], boru_k(r, 10), W, dik=(1, 0, 0), kapak=(False, False))
    for s in (-1, 1): supur([(x - r * .5 * (i == 0), s * G, z) for i, (x, z) in enumerate(hat)], boru_k(.022, 6), W, dik=(0, 1, 0), kapak=(False, True)); supur([(-D, s * G, .03), (0, s * G, .03)], boru_k(.022, 5), W, dik=(0, 1, 0), kapak=(False, False)); torna(0, s * G, [(r * 1.9, 0), (r * 1.9, .012), (r * 1.1, .03)], "GriKoyu", 8)
    supur([(-D, -G, .03), (-D, G, .03)], boru_k(.022, 5), W, dik=(-1, 0, 0), kapak=(False, False)); en = .007
    for i in range(1, n):
        y = -G + 2 * G * i / n
        for (x0, z0), (x1, z1) in zip(hat, hat[1:]): serit((x0, y, z0), (x1, y, z1), en, N, "y")
    L = [math.dist(a, b) for a, b in zip(hat, hat[1:])]
    for (a, b), l in zip(zip(hat, hat[1:]), L):
        m = round(l / ara)
        for j in range(m): t = j / m; x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; serit((x, -G, z), (x, G, z), en, N, "z") if j or a[0] else None
    xz = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(hat, hat[1:]) if b[0] - 1e-6 <= x <= a[0] + 1e-6)
    for s in (-1, 1):   # yan fileler
        for i in range(1, round(D / ara)): x = -D * i / round(D / ara); serit((x, s * G, .03), (x, s * G, xz(x)), en, N, "x")
        for j in range(1, round(H / ara)): z = H * j / round(H / ara); x1 = next((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(hat, hat[1:]) if b[1] <= z <= a[1]), 0); serit((0, s * G, z), (x1, s * G, z), en, N, "z")
def kale_uzak(G, H, D, ust, r, n=8):
    W, N = "Beyaz", "BeyazKirli"; k = [(0, -G), (0, G)]; [silindir(0, y, 0, H, r, W, 3, ust=False) for _, y in k]; supur([(0, -G, H), (0, G, H)], kare_k(r * 2, r * 2), W, dik=(-1, 0, 0), kapak=(False, False))
    for s in (-1, 1): serit((0, s * G, H), (-ust or -D, s * G, H - .09 if ust else .03), .04, W, "z"); ust and serit((-ust, s * G, H - .09), (-D, s * G, .03), .04, W, "x")
    for i in range(1, n // 2 + 1): y = -G + 2 * G * i / (n // 2 + 1); serit((-ust, y, H - .09 if ust else H), (-D, y, .03), .014, N, "y")
@bina("kale")
def _():
    with carp(): [silindir(0, y, 0, 2.44, .055, "Beyaz", 8, kati=True) for y in (-3.66, 3.66)]; kutu((0, 0, 2.44), (.11, 7.43, .11), "Beyaz", kati=True)
    with yakin(): kale_(3.66, 2.44, 1.9, 1.0, .24, .055)
    with uzakta(): kale_uzak(3.66, 2.44, 1.9, 1.0, .055)
@bina("kalekucuk")
def _():
    with carp(): [silindir(0, y, 0, 2, .045, "Beyaz", 8, kati=True) for y in (-1.8, 1.8)]; kutu((0, 0, 2), (.09, 3.7, .09), "Beyaz", kati=True)
    with yakin(): kale_(1.8, 2.0, 1.2, 0, .2, .045)
    with uzakta(): kale_uzak(1.8, 2.0, 1.2, 0, .045)
@bina("voleybol")
def _():
    with carp(): [silindir(0, y, 0, 2.55, .06, "Mavi", 8, kati=True) for y in (-4.6, 4.6)]
    kot = lambda y: 2.445 + .015 * (abs(y) / 4.6) ** 1.6
    with yakin():
        for s in (-1, 1):
            y = s * 4.6; torna(0, y, [(.09, 0), (.09, .02), (.05, .03), (.05, 2.53), (.056, 2.54), (0, 2.56)], ["GriKoyu", "GriKoyu", "Metal", "Metal", "Metal"], 10); torna(0, y, [(.085, .10), (.098, .115), (.098, 1.92), (.085, 1.94)], "Mavi", 10); [torna(0, y, [(.099, z - .02), (.099, z + .02)], "Beyaz", 10, ust=False) for z in (.5, 1.5)]
            pah((.05, y, 2.12), .08, .13, .06, "GriOrta", "x", .008); supur([(.11, y, 2.14), (.14, y, 2.14), (.14, y, 2.02)], boru_k(.009, 5), "GriKoyu", kapak=(False, True)); [serit((0, s * 4.5, z), (0, y, z), .010, "Siyah", "z") for z in (1.50, 2.41)]
            for k in range(6): torna(0, s * 4.42, [(.008, 1.5 + .22 * k), (.008, 1.72 + .22 * k)], "Kirmizi" if k % 2 else "Beyaz", 5, ust=k == 5)
        file_(-4.5, 4.5, 1.50, kot, .15, .155); bant_(-4.5, 4.5, kot, .07, .008, "Sari", 4); bant_(-4.5, 4.5, lambda y: 1.52, .05, .006, "Beyaz", 1); [levha((q * .009, s * 4.48, 1.97), .05, .90, "Beyaz", "x" if q > 0 else "-x") for s in (-1, 1) for q in (-1, 1)]
    with uzakta():
        [(silindir(0, y, 0, 1.94, .09, "Mavi", 4), silindir(0, y, 1.94, 2.55, .05, "Metal", 3, ust=False)) for y in (-4.6, 4.6)]; bant_(-4.6, 4.6, kot, .07, .01, "Sari", 1); bant_(-4.6, 4.6, lambda y: 1.52, .05, .01, "Beyaz", 1); [serit((0, -4.6, z), (0, 4.6, z), .012, "Antrasit", "z") for z in (1.73, 1.96, 2.19)]

# ---------------------------------------------------------------- bayraklar
def hilal(M_y, y, z, r, renk, isaret):
    """Bez üstünde ay yıldız: (y, z) merkez, bez dalgasını izler."""
    n = 20; dis = [(y + r * math.cos(t), z + r * math.sin(t)) for t in [math.radians(40 + 280 * i / n) for i in range(n + 1)]]; ic = [(y + r * .25 + r * .8 * math.cos(t), z + r * .8 * math.sin(t)) for t in [math.radians(52 + 256 * i / n) for i in range(n + 1)]]; q = lambda p: M_y(p[0], p[1], isaret * .012)
    for i in range(n): P = [q(dis[i]), q(dis[i + 1]), q(ic[i + 1]), q(ic[i])]; _dortgen(_S["L0"], renk, P if isaret > 0 else P[::-1])
    s = [(y + r * 1.12 + (r * .5 if k % 2 == 0 else r * .2) * math.cos(math.pi + k * math.pi / 5), z + (r * .5 if k % 2 == 0 else r * .2) * math.sin(math.pi + k * math.pi / 5)) for k in range(10)]
    for i in range(10): P = [q((y + r * 1.12, z)), q(s[i]), q(s[(i + 1) % 10])]; _dortgen(_S["L0"], renk, P if isaret > 0 else P[::-1])
def bayrak_direk():
    """9 m bayrak direği: devrilebilir kaide, ip ve kilidi, topuz. Yüksekte y > 9 cm'ye taşma: Bayrak malzemesi orayı rüzgârla dalgalandırır."""
    with yakin():
        lof([[(a * g, b * g, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for g, z in ((.24, 0), (.24, .22), (.215, .25))], "Beton"); ayak_plaka(0, 0, .30, .30, "Metal", .25, .018, "Kahve", .04, .017)
        for s in (-1, 1): lof([[(a * .06, s * .070 + b * .006, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (.268, .72)], "Metal"); [civ((0, s * .076, z), "y" if s > 0 else "-y", .020, .014, "GriOrta") for z in (.36, .64)]
        torna(0, 0, [(.056, .30), (.054, 3.1), (.060, 3.12), (.060, 3.17), (.050, 3.19), (.046, 6.1), (.051, 6.12), (.051, 6.17), (.042, 6.19), (.035, 8.96), (.058, 8.98), (.058, 9.0), (.020, 9.01)], ["Beyaz", "GriAcik", "GriAcik", "GriAcik", "Beyaz", "GriAcik", "GriAcik", "GriAcik", "Beyaz", "Metal", "Metal", "Metal"], 10)
        torna(0, 0, [(.018, 9.0), (.045, 9.03), (.052, 9.06), (.040, 9.09), (0, 9.10)], "Altin", 8)
        for y in (-.012, .012): supur([(.062, y, 1.24), (.050, y, 8.98)], boru_k(.004, 3), "BeyazKirli", kapak=(False, False))
        pah((.054, 0, 1.20), .03, .16, .025, "Metal", "x", .006); [supur([(.050, -.03, 1.18 + s * .05), (.095, 0, 1.18 + s * .085)], boru_k(.008, 4), "Metal", kapak=(False, True)) for s in (-1, 1)]
    with uzakta(): silindir(0, 0, 0, .3, .16, "Beton", 8); silindir(0, 0, .3, 9.0, .055, "Beyaz", 6, .035); silindir(0, 0, 9.0, 9.1, .06, "Altin", 6, .02)
def bayrak(tur):
    bayrak_direk(); W, H, z0 = 2.4, 1.6, 7.25; N = 12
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
