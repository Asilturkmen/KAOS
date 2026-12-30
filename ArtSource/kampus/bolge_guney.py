"""Güney bölgesi: Eğitim, Aktivite, Yönetsel, KOOP, Sabancı ve DAÜ 1, Novel yurtları, Doğa Koleji, stadyum tribünü, cami, fabrika, büfeler, su deposu ve bütün kapılar."""
from kampus_kit import *
import kampus_kit as K
from mathutils import Vector as V3


# ================================================================ yardımcılar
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


def kalin(P, v, renk, kati=False, uzak=True):
    """P yüzünü v vektörü kadar arkaya kalınlaştırır (v, yüzün baktığı yönün tersine)."""
    Q = [tuple(np.add(p, v)) for p in P]; yuzey(P, renk, kati, uzak); yuzey(Q[::-1], renk, kati, uzak)
    for a, b, c, d in zip(P, P[1:] + P[:1], Q, Q[1:] + Q[:1]): yuzey([b, a, c, d], renk, kati, uzak)


def ara_nokta(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def yonu(a, b): return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))  # a-b duvarının dışa baktığı yön


def panel(a, b, say, ara, en, z0, z1, renk, cik=.05):
    """a-b duvarında kitin pencere eksenlerine denk gelen düz paneller (pencere altı renkli dolgu)."""
    L = math.dist(a, b); y = yonu(a, b)
    for j in range(say):
        t = (L / 2 - (say - 1) * ara / 2 + j * ara) / L; p = ara_nokta(a, b, t)
        with yerel(*p, y): kutu((cik / 2 - .01, 0, (z0 + z1) / 2), (cik + .02, en, z1 - z0), renk)


def direk(x, y, h, renk="BeyazKirli", r=.06, z=0): silindir(x, y, z, h, r, renk, n=6, r2=r * .7, uzak=False)


def bayrak(x, y, h, tur, yon=20, z=0):
    """TC, KKTC veya DAÜ bayrağı, direğiyle."""
    direk(x, y, h, z=z); zem, iz = dict(TC=("Kirmizi", "Beyaz"), KKTC=("Beyaz", "Kirmizi"), DAU=("MaviKoyu", "Turuncu"))[tur]
    with yerel(x, y, yon):
        P = [(.06, 0), (.6, .1), (1.2, -.06), (1.75, .05)]; z0, z1 = h - 1.35, h - .15
        for a, b in zip(P, P[1:]): yuzey([(*a, z0), (*b, z0 - .03), (*b, z1 - .03), (*a, z1)], zem, cift=True, uzak=False)
        for s in (1, -1):
            f = lambda P: yuzey([(.95 + u, .13 * s, (z0 + z1) / 2 + w) for u, w in P][::-s], iz, uzak=False)
            for w in ((z0 + .12, z0 + .24), (z1 - .24, z1 - .12)) if tur == "KKTC" else (): yuzey([(.1, .11 * s, w[0]), (1.65, .11 * s, w[0]), (1.65, .11 * s, w[1]), (.1, .11 * s, w[1])][::s], iz, uzak=False)
            if tur == "DAU": f(cokgen(-.05, 0, .33, 12)); continue
            hd = math.radians(48); f([(-.2 + .3 * math.cos(q), .3 * math.sin(q)) for q in np.linspace(hd, 2 * math.pi - hd, 11)] + [(-.125 + .24 * math.cos(q), .24 * math.sin(q)) for q in np.linspace(2 * math.pi - hd * 1.32, hd * 1.32, 9)])  # hilal
            f([(.2 + (.13 if i % 2 else .055) * math.cos(math.pi * (i + 1) / 5 + math.pi), (.13 if i % 2 else .055) * math.sin(math.pi * (i + 1) / 5 + math.pi)) for i in range(10)])  # yıldız


def parmak(a, b, z0, z1, ara=.16, renk="Beyaz", kal=.03, alt=.1, kati=True):
    """Dikey çubuklu demir parmaklık veya kapı kanadı."""
    L = math.dist(a, b); n = max(2, round(L / ara)); y = yonu(a, b) - 90
    with yerel(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        for i in range(n + 1):
            x = L * i / n; yuzey([(x - kal / 2, -.012, z0), (x + kal / 2, -.012, z0), (x + kal / 2, -.012, z1), (x - kal / 2, -.012, z1)], renk, uzak=False); yuzey([(x + kal / 2, .012, z0), (x - kal / 2, .012, z0), (x - kal / 2, .012, z1), (x + kal / 2, .012, z1)], renk, uzak=False)
        for z in (z0 + alt, z1 - .14): kutu((L / 2, 0, z), (L, .045, .05), renk)
        if kati: carpisma_kutu((L / 2, 0, (z0 + z1) / 2), (L, .1, z1 - z0))


def cit(P, ara=3.2, duvar="GriAcik", bas="Bordo"):
    """Kampüsün sokak çiti: alçak gri duvar, beyaz parmaklık, kırmızı başlıklı babalar."""
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); n = max(1, round(L / ara)); d = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        with yerel(*a, d):
            kutu((L / 2, 0, .42), (L, .22, .84), duvar, kati=True)
            for i in range(n + 1): kutu((L * i / n, 0, 1.05), (.42, .42, 2.1), duvar, kati=True); kutu((L * i / n, 0, 2.14), (.5, .5, .1), bas)
            yk((L / 2, 0, .87), (L, .3, .06), "BeyazKirli"); yk((L / 2, 0, .08), (L, .28, .16), "BetonKoyu")
            for i in range(n): parmak((L * i / n + .25, 0), (L * (i + 1) / n - .25, 0), .84, 1.95, .19)


def yay_yazi(metin, cx, cy, r, a0, z, boy, renk="Siyah", em=.66):
    """Yazıyı yay üstüne kelime kelime dizer (dışarıdan soldan sağa okunur)."""
    w = metin.split(" "); u = [len(q) * boy * em for q in w]; T = sum(u) + boy * .5 * (len(w) - 1); s = -T / 2
    for q, l in zip(w, u): a = a0 + math.degrees((s + l / 2) / r); yazi(q, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), z, boy, renk, yon=a, kalin=.05); s += l + boy * .5


def halka(cx, cy, r0, r1, a0, a1, n=10): return yay(cx, cy, r1, a0, a1, n) + yay(cx, cy, r0, a1, a0, n)


def cubuk(a, b, r, renk): K._cubuk(K._g(a[:2]), K._g(b[:2]), K._z(a[2]), r, renk, K._z(b[2]))  # eğik çubuk


def kol(a, b, en, z0, z1, renk="Beton", basamak=8, kal=.18):
    """Boşta duran merdiven kolu: basamaklı üst, düz alt yüz, eğik çarpışma."""
    L = math.dist(a, b)
    with yerel(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        e = en / 2; dx, dz = L / basamak, (z1 - z0) / basamak
        for i in range(basamak): kutu((dx * (i + .5), 0, z0 + dz * (i + 1) - .09), (dx, en, .18), renk, uzak=False)
        for y in (-e, e): q = [(0, y, z0 - kal), (L, y, z1 - kal), (L, y, z1), (0, y, z0)]; yuzey(q if y < 0 else q[::-1], renk, uzak=False)
        yuzey([(0, e, z0 - kal), (L, e, z1 - kal), (L, -e, z1 - kal), (0, -e, z0 - kal)], renk); f = [K._g(p) for p in ((0, -e), (L, -e), (L, e), (0, e))]
        K._S["C"].yuz([(*f[0], K._z(z0)), (*f[1], K._z(z1)), (*f[2], K._z(z1)), (*f[3], K._z(z0))], "c", None)


def kapak(P, z, kal=.06, ic=.2): plaka(genislet(P, -ic), z - kal, z, "DuzCati")  # iç içe geçen kütlelerin parapetlerini örten çatı


def disk(x, y, z, r, yon, renk, n=20, r0=0, uzak=True):
    """Duvara asılı yuvarlak levha; r0 verilirse halka."""
    with yerel(x, y, yon):
        f = lambda q, i: (0, -q * math.sin(2 * math.pi * i / n), z + q * math.cos(2 * math.pi * i / n))
        if r0: [yuzey([f(r0, i), f(r, i), f(r, i + 1), f(r0, i + 1)], renk, uzak=False) for i in range(n)]
        else: yuzey([f(r, i) for i in range(n)], renk, uzak=uzak)


def arma(x, y, z, r, yon):
    """DAÜ'nün yuvarlak arması, sadeleştirilmiş."""
    n = K.np.array([math.cos(math.radians(yon)), math.sin(math.radians(yon))])
    for k, (q, q0, c) in enumerate(((r, 0, "Beyaz"), (r * .97, r * .8, "Lacivert"), (r * .62, 0, "Mavi"), (r * .34, 0, "SariAcik"))): disk(x + n[0] * .02 * k, y + n[1] * .02 * k, z, q, yon, c, r0=q0)


# ================================================================ cephe ve çatı ayrıntıları
# "duvarda" içinde: +x duvardan dışarı, +y duvar boyunca (a'dan b'ye), köken a. Ayrıntılar yalnız yakın modelde.
@contextmanager
def duvarda(a, b, z=0):
    with yerel(*a, yonu(a, b), z): yield math.dist(a, b)


@contextmanager
def cercevesiz(evet=True):
    """İçinde yerleştirilen camlara 3B çıta konmaz, yalnız dokudaki çizgi kalır: yerden 15 m yukarıda fark edilmez, üçgeni çok azaltır."""
    c = dict(K.CERCEVE); evet and K.CERCEVE.clear()
    try: yield
    finally: K.CERCEVE.clear(); K.CERCEVE.update(c)


def yk(c, s, renk, **k): kutu(c, s, renk, uzak=False, **k)


def yuvali(a, b, z0, z1, D=(), renk="Beyaz", sub=None, subh=.35, kati=True, uzak=True, kenar="BeyazKirli", gir=.24):
    """Derin pencereli duvar. D: (yer, alt kot, en, boy, tip[, dict]) listesi; yer a'dan uzaklık (orta).
    dict: gir derinlik, denizlik, lento (renk), sove (renk), klima, tente (renk), parmak (demir), renk (söve içi)."""
    P, Q = np.array(K._g(a), float), np.array(K._g(b), float); L = float(np.linalg.norm(Q - P)); d = (Q - P) / L; n = np.array([d[1], -d[0]]); Z0, Z1 = K._z(z0), K._z(z1); M = K._S["L0"]; KK = dict(L=L, z0=Z0, H=Z1 - Z0); D = [tuple(q) + (({},) if len(q) == 5 else ()) for q in D]
    xs = sorted({0., L, *[q[0] - q[2] / 2 for q in D], *[q[0] + q[2] / 2 for q in D]}); serit = []
    for u, v in zip(xs, xs[1:]):
        if v - u < 1e-4: continue
        w = sorted((q[1], q[1] + q[3]) for q in D if q[0] - q[2] / 2 < (u + v) / 2 < q[0] + q[2] / 2); bos, z = [], z0
        for y0, y1 in w: bos.append((z, y0)); z = y1
        bos.append((z, z1)); bos = [q for q in bos if q[1] - q[0] > 1e-3]
        if serit and serit[-1][2] == bos: serit[-1][1] = v
        else: serit.append([u, v, bos])
    for u, v, bos in serit:
        for y0, y1 in bos: K._duvar(M, renk, P, Q, K._z(y0), K._z(y1), u, v, KK)
    if uzak: K._duvar(K._S["L1"], renk, P, Q, Z0, Z1, 0, L, KK)
    if kati: K._S["C"].yuz([(*P, Z0), (*Q, Z0), (*Q, Z1), (*P, Z1)], "c", None)
    for s, z, w, h, tip, o in D:
        g = o.get("gir", gir); ic = o.get("renk", kenar); p, q = P + d * (s - w / 2), P + d * (s + w / 2); pi, qi = p - n * g, q - n * g; za, zb = K._z(z), K._z(z + h); r = [(.2, .4)] * 4; mm = [(0, 0), (g, 0), (g, 1), (0, 1)]
        K._dortgen(M, ic, [(*p, za), (*pi, za), (*pi, zb), (*p, zb)], r, mm); K._dortgen(M, ic, [(*qi, za), (*q, za), (*q, zb), (*qi, zb)], r, mm); K._dortgen(M, ic, [(*p, za), (*q, za), (*qi, za), (*pi, za)], [(.2, .8)] * 4, mm); K._dortgen(M, ic, [(*pi, zb), (*qi, zb), (*q, zb), (*p, zb)], [(.2, .2)] * 4, mm)
        if tip == "KEPENK": _kepenk_ic(s, z, w, h, g, o.get("boya", "GriAcik"), a, b)
        elif tip == "KAPI": _kapi_ic(s, z, w, h, g, o.get("boya", "Kahve"), a, b)
        elif tip != "BOS": K._pencere(M, tip, [(*pi, za), (*qi, za), (*qi, zb), (*pi, zb)], o.get("ayna", False)); uzak and K._pencere(K._S["L1"], tip, [(*(p + n * .05), za), (*(q + n * .05), za), (*(q + n * .05), zb), (*(p + n * .05), zb)], o.get("ayna", False))
        if uzak and tip in ("KEPENK", "KAPI"): K._duvar(K._S["L1"], o.get("boya", "Kahve"), P, Q, za, zb, s - w / 2, s + w / 2, KK, n, .05)
        if o.get("denizlik", z - z0 > .4): K._prizma(M, p - d * .07, q + d * .07, za - .07, za + .004, .08, o.get("deniz", "BeyazKirli" if renk != "BeyazKirli" else "GriAcik"), n)
        if o.get("lento"): K._prizma(M, p - d * .16, q + d * .16, zb - .004, zb + .2, .05, o["lento"], n)
        if o.get("sove"):
            c, e = o["sove"], .11
            for x0, x1, y0, y1 in ((s - w / 2 - e, s + w / 2 + e, zb, zb + e), (s - w / 2 - e, s - w / 2, za, zb), (s + w / 2, s + w / 2 + e, za, zb)): K._prizma(M, P + d * x0, P + d * x1, y0, y1, .045, c, n)
        with duvarda(a, b):
            if o.get("klima"): klima(0, s + (o["klima"] if isinstance(o["klima"], float) else 0), z - .5, 0); yk((.035, s + (o["klima"] if isinstance(o["klima"], float) else 0) + .53, z - .3), (.05, .06, .62), "BeyazKirli")
            if o.get("tente"): tente(s, z + h + .12, w + .5, .95, o["tente"])
            if o.get("parmak"):
                m = max(3, round(w / .15)); c = o["parmak"]
                for i in range(m): yk((.03, s - w / 2 + w * (i + .5) / m, z + h / 2), (.022, .022, h), c)
                for t in (.1, .9): yk((.045, s, z + h * t), (.03, w + .1, .035), c)
    if sub:
        dolu = sorted((q[0] - q[2] / 2, q[0] + q[2] / 2) for q in D if q[1] - z0 < subh); x = 0
        for u, v in dolu + [(L, L)]:
            if u - x > .05: K._prizma(M, P + d * x, P + d * u, Z0 - .05, Z0 + subh, .05, sub, n)
            x = max(x, v)


def dam(plan, z, ust, atla=(), renk="DuzCati", duvar="Beyaz", kal=.22, serit="BeyazKirli"):
    """Duvarları yuvali ile örülen gövdenin çatısı: döşeme, parapetin iç yüzü ve harpuşta. ust == z ise parapetsiz."""
    P = K._ccw([K._g(p) for p in plan]); I = genislet(P, -kal); q, t = K._z(z), K._z(ust); K._S["plan"].append((P, [], K._z(0), t)); K._cap_c(P, q)
    for M in (K._S["L0"], K._S["L1"]): K._kapak(M, renk, P, q)
    if ust - z < .02: return
    for i, (a, b, c, e) in enumerate(zip(P, P[1:] + P[:1], I, I[1:] + I[:1])):
        if i in atla: continue
        for M in (K._S["L0"], K._S["L1"]): K._dortgen(M, duvar, [(*a, t), (*b, t), (*e, t), (*c, t)], [(.5, .95)] * 4)
        K._dortgen(K._S["L0"], duvar, [(*e, q), (*c, q), (*c, t), (*e, t)], [(.4, .5)] * 4); L = math.dist(a, b)
        if serit and L > .3: d = np.subtract(b, a) / L; n = np.array([d[1], -d[0]]); K._prizma(K._S["L0"], np.array(a) - d * .05, np.array(b) + d * .05, t - .05, t + .05, .05, serit, n)


def _kepenk_ic(s, z, w, h, g, renk, a, b):
    """Sarmal kepenk: dişli yüz, yan raylar, üstte kutu."""
    with duvarda(a, b):
        m = max(5, round(h / .24)); H = h - .34; yuzey([(-g + .008, s - w / 2, z), (-g + .008, s + w / 2, z), (-g + .008, s + w / 2, z + h), (-g + .008, s - w / 2, z + h)], "Antrasit", uzak=False)
        for i in range(m):
            y0, y1 = z + H * i / m, z + H * (i + 1) / m; x0, x1 = -g + .015, -g + .055
            yuzey([(x1, s - w / 2, y0), (x1, s + w / 2, y0), (x0, s + w / 2, y1 - .012), (x0, s - w / 2, y1 - .012)], renk, uzak=False)
        yk((-g + .02, s, z + .06), (.12, w, .12), "GriKoyu"); yk((-g + .16, s, z + h - .17), (.34, w, .34), renk)
        for t in (-1, 1): yk((-g + .06, s + t * (w / 2 - .04), z + H / 2), (.12, .08, H), "Metal")


def _kapi_ic(s, z, w, h, g, renk, a, b):
    """Düz kapı: kasa, tablalı kanat(lar), menteşe yanı koyu fuga, kol, eşik."""
    with duvarda(a, b):
        k = .07; yk((-g + .05, s, z + h - k / 2), (.12, w, k), "BeyazKirli" if renk != "Beyaz" else "GriAcik"); [yk((-g + .05, s + t * (w - k) / 2, z + h / 2), (.12, k, h), "BeyazKirli" if renk != "Beyaz" else "GriAcik") for t in (-1, 1)]
        m = 2 if w > 1.35 else 1; e = (w - 2 * k) / m; yuzey([(-g + .005, s - w / 2, z), (-g + .005, s + w / 2, z), (-g + .005, s + w / 2, z + h), (-g + .005, s - w / 2, z + h)], "Siyah", uzak=False)
        for i in range(m):
            y = s - w / 2 + k + e * (i + .5); yk((-g + .035, y, z + (h - k) / 2 + .005), (.05, e - .016, h - k - .03), renk)
            for z0, z1 in ((.18, .92), (1.08, h - .28)): yk((-g + .066, y, z + (z0 + z1) / 2), (.018, e - .3, z1 - z0), renk)
            t = 1 if i == 0 else -1; yk((-g + .1, y + t * (e / 2 - .1), z + 1.02), (.05, .11, .03), "Metal")
        yk((-g / 2, s, z + .012), (g + .06, w, .024), "Metal")


def tente(s, z, w, d, renk, egim=.42):
    """Duvara bağlı eğik tente, önünde sarkan etek ve iki kol."""
    a, b = s - w / 2, s + w / 2; z1 = z - egim; yuzey([(.03, a, z), (d, a, z1), (d, b, z1), (.03, b, z)], renk, cift=True, uzak=False); yuzey([(d, a, z1 - .2), (d, b, z1 - .2), (d, b, z1), (d, a, z1)], renk, cift=True, uzak=False)
    for y in (a, b): t = [(.03, y, z), (.03, y, z1), (d, y, z1)]; yuzey(t if y == b else t[::-1], renk, cift=True, uzak=False)
    for y in (a + .15, b - .15): cubuk((.03, y, z1 - .05), (d, y, z1), .018, "Metal")


def inis(s, z0, z1, x=.09, r=.05, renk="BeyazKirli", hazne=True):
    """Yağmur borusu: hazne, kelepçeler, dirsekli ayak."""
    silindir(x, s, z0 + .12, z1, r, renk, n=6, uzak=False, ust=False); yk((x + .06, s, z0 + .1), (r * 2 + .12, r * 2, .1), renk)
    if hazne: yk((x - .005, s, z1 + .02), (.19, .26, .26), renk)
    for i in range(max(1, int((z1 - z0) / 2.4))): yk((x - .02, s, z0 + 1.1 + 2.4 * i), (r * 2 + .09, r * 2 + .05, .045), "Gri")


def dere(y0, y1, z, x=.1, renk="BeyazKirli"):
    """Saçak oluğu: önü yuvarlatılmış U kesit."""
    q = [(0, .06), (0, -.05), (.05, -.09), (.12, -.06), (.14, .06)]
    for (u0, v0), (u1, v1) in zip(q, q[1:]): yuzey([(x + u0, y1, z + v0), (x + u0, y0, z + v0), (x + u1, y0, z + v1), (x + u1, y1, z + v1)], renk, cift=True, uzak=False)
    for y, t in ((y0, 1), (y1, -1)): yuzey([(x + u, y, z + v) for u, v in q][::t], renk, uzak=False)


def izgara(s, z, w, h, renk="Gri", x=.0, m=None):
    """Duvar menfezi: çerçeve ve eğik kanatlar."""
    yk((x + .03, s, z), (.06, w, h), "Antrasit"); m = m or max(3, round(h / .16))
    for i in range(m): zz = z - h / 2 + h * (i + .5) / m; yuzey([(x + .1, s - w / 2, zz - h / m * .42), (x + .1, s + w / 2, zz - h / m * .42), (x + .065, s + w / 2, zz + h / m * .42), (x + .065, s - w / 2, zz + h / m * .42)], renk, uzak=False)
    for t in (-1, 1): yk((x + .06, s + t * (w / 2 + .02), z), (.12, .05, h + .08), renk); yk((x + .06, s, z + t * (h / 2 + .02)), (.12, w + .08, .05), renk)


def aplik(s, z, renk="Antrasit"): yk((.05, s, z), (.1, .1, .16), renk); yk((.13, s, z + .06), (.2, .18, .07), renk); yk((.13, s, z + .015), (.15, .13, .03), "SariAcik")


def dolap(s, z, w=.7, h=1.0, d=.28, renk="GriAcik"):
    """Elektrik panosu."""
    yk((d / 2, s, z + h / 2), (d, w, h), renk); yk((d + .008, s, z + h / 2), (.016, w - .08, h - .08), renk); yk((d + .025, s + w / 2 - .12, z + h / 2), (.03, .03, .14), "GriKoyu"); yk((d / 2 + .02, s, z + h + .02), (d + .08, w + .08, .04), "Gri")


def dunite(x, y, z, don=0, kat=1):
    """Yerde ya da çatıda duran klima dış ünitesi, ayakları tabana basar."""
    with yerel(x, y, don, z):
        for j in range(kat):
            q = .12 + .72 * j; yk((0, 0, q + .33), (.36, .92, .66), "BeyazKirli"); yk((0, 0, q + .67), (.39, .95, .03), "GriAcik"); M = K._S["L0"]; X = lambda *p: (*K._g(p[:2]), K._z(p[2])); f = lambda r, o: [X(o, -.13 + r * math.cos(math.tau * i / 12), q + .34 + r * math.sin(math.tau * i / 12)) for i in range(12)]
            K._dortgen(M, "Gri", f(.27, .186), [(.5, .5)] * 12); K._dortgen(M, "Antrasit", f(.235, .19), [(.5, .5)] * 12); yk((.195, -.13, q + .34), (.012, .48, .022), "GriAcik"); yk((.195, -.13, q + .34), (.012, .022, .48), "GriAcik"); [yk((.184, .32, q + .16 + .1 * i), (.01, .2, .03), "Gri") for i in range(4)]
        for t in (-1, 1): yk((0, t * .3, .06), (.44, .09, .12), "GriKoyu")


def isitici(x, y, z, don=0, renk="BeyazKirli"):
    """Kıbrıs damlarının güneş enerjili su ısıtıcısı: ayaklı iki panel, üstünde yatık depo ve soğuk su varili. +x güneye bakmalı."""
    with yerel(x, y, don, z):
        for t in (-.52, .52): kalin([(.95, t - .48, .22), (.95, t + .48, .22), (-.35, t + .48, 1.2), (-.35, t - .48, 1.2)], (-.045, 0, -.06), "Lacivert", uzak=False); [yuzey([(.95 - 1.3 * k + .018, t - .46, .235 + .98 * k), (.95 - 1.3 * k + .018, t + .46, .235 + .98 * k), (.95 - 1.3 * k - .012, t + .46, .262 + .98 * k), (.95 - 1.3 * k - .012, t - .46, .262 + .98 * k)], "GriAcik", uzak=False) for k in (0.0, .5, .97)]
        for t in (-.95, .95): cubuk((-.42, t, 0), (-.42, t, 1.42), .025, "Metal") if False else yk((-.42, t, .72), (.05, .05, 1.44), "Metal"); yk((.93, t, .11), (.05, .05, .22), "Metal"); yk((.25, t, .045), (1.4, .05, .05), "Metal"); cubuk((-.42, t, 1.2), (.93, t, .2), .02, "Metal")
        n = 9; r = .27; c = [(-.5 + r * math.cos(math.tau * i / n), 1.62 + r * math.sin(math.tau * i / n)) for i in range(n)]
        for (a, b), (e, f) in zip(c, c[1:] + c[:1]): yuzey([(a, 1.0, b), (a, -1.0, b), (e, -1.0, f), (e, 1.0, f)], renk, uzak=False)
        yuzey([(a, 1.0, b) for a, b in c][::-1], "GriAcik", uzak=False); yuzey([(a, -1.0, b) for a, b in c], "GriAcik", uzak=False); [yk((-.46, t, 1.39), (.34, .06, .12), "Metal") for t in (-.95, .95)]


def su_varil(x, y, z, r=.55, h=1.25, renk="BeyazKirli", ayak=.35):
    """Plastik su deposu: ayaklı tabla, boğumlu gövde, kapak."""
    for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): yk((x + i * r * .62, y + j * r * .62, z + ayak / 2), (.07, .07, ayak), "GriKoyu")
    yk((x, y, z + ayak), (r * 1.7, r * 1.7, .06), "GriKoyu"); q = z + ayak + .03
    for a, b, r0, r1 in ((0, .42, r, r), (.42, .47, r, r * .94), (.47, .52, r * .94, r), (.52, .9, r, r), (.9, 1.0, r, r * .55)): silindir(x, y, q + a * h, q + b * h, r0, renk, n=12, r2=r1, uzak=False, ust=b == 1.0)
    silindir(x, y, q + h, q + h + .09, .2, "Gri", n=8, uzak=False)


def baca(x, y, z, h=1.0, r=.16, renk="Metal"): silindir(x, y, z, z + h, r, renk, n=8, uzak=False); silindir(x, y, z + h + .1, z + h + .3, r * 1.7, renk, n=8, r2=.03, uzak=False); [yk((x + i * r * .8, y, z + h + .06), (.03, .03, .16), renk) for i in (-1, 1)]; silindir(x, y, z, z + .1, r * 1.5, "GriKoyu", n=8, uzak=False)


def anten(x, y, z, h=3.0): direk(x, y, z + h, "Metal", .03, z); yk((x, y, z + .05), (.4, .4, .1), "Beton"); [yk((x, y, z + h - .3 - .28 * i), (.03, 1.1 - .2 * i, .03), "Metal") for i in range(3)]; yk((x, y, z + h - .58), (1.0, .03, .03), "Metal")


def canak(x, y, z, r=.5, don=-60):
    """Uydu çanağı, ayağıyla."""
    yk((x, y, z + .04), (.5, .5, .08), "Beton"); direk(x, y, z + .75, "Metal", .035, z)
    with yerel(x, y, don, z + .8 + r * .5):
        f = lambda q, o: [(o + .5 * q * math.cos(t) * -.5, q * math.sin(t), q * math.cos(t) * .87) for t in np.linspace(0, math.tau, 13)[:-1]]; A, B = f(r, .16), f(r * .45, .03)
        for i in range(12): j = (i + 1) % 12; yuzey([B[i], A[i], A[j], B[j]][::-1], "BeyazKirli", cift=True, uzak=False)
        yuzey(B[::-1], "BeyazKirli", cift=True, uzak=False); cubuk((.05, 0, -r * .8), (.55, 0, .1), .015, "Metal"); yk((.55, 0, .1), (.1, .08, .08), "GriKoyu")


def cati_hol(x0, y0, x1, y1, z, h=2.5, renk="Beyaz", yon=270):
    """Çatıya çıkış hacmi: döşeme saçağı, kapı, menfez."""
    kutle(dik(x0, y0, x1, y1), 1, h, taban=z, duvar=renk, cephe=None, parapet=.02, esya=False); plaka(dik(x0 - .18, y0 - .18, x1 + .18, y1 + .18), z + h, z + h + .14, "BeyazKirli"); q = {270: ((x0, y0), (x1, y0)), 0: ((x1, y0), (x1, y1)), 90: ((x1, y1), (x0, y1)), 180: ((x0, y1), (x0, y0))}
    with duvarda(*q[yon]) as L: yk((.03, L / 2, z + 1.05), (.08, 1.02, 2.1), "GriKoyu"); yk((.06, L / 2, z + 1.05), (.06, .88, 1.98), "Metal"); yk((.11, L / 2 + .3, z + 1.05), (.05, .12, .03), "Antrasit"); aplik(L / 2, z + 2.3)


def masa(x, y, don=0, renk="Kirmizi", semsiye=True, tabla="Beyaz", z=0, say=4):
    """Kafe masası, sırtlıklı sandalyeler ve şemsiye."""
    with yerel(x, y, don, z):
        silindir(0, 0, 0, .05, .26, "GriKoyu", n=8, uzak=False); silindir(0, 0, .05, .72, .035, "Metal", n=6, uzak=False); silindir(0, 0, .72, .76, .5, tabla, n=12, uzak=False)
        for i in range(say):
            with yerel(0, 0, 45 + 360 * i / say): yk((.82, 0, .44), (.42, .42, .05), renk); yk((1.01, 0, .72), (.04, .4, .3), renk); [yk((.82 + i_ * .18, j * .18, .21 if i_ < 0 else .29), (.03, .03, .42 if i_ < 0 else .58), "Metal") for i_ in (-1, 1) for j in (-1, 1)]
        if semsiye:
            silindir(0, 0, .76, 2.69, .028, "Metal", n=6, uzak=False); P = cokgen(0, 0, 1.5, 8, 22.5)
            for a, b in zip(P, P[1:] + P[:1]): yuzey([(*a, 2.2), (*b, 2.2), (0, 0, 2.7)], renk, cift=True, uzak=False); yuzey([(*a, 2.04), (*b, 2.04), (*b, 2.2), (*a, 2.2)], renk, cift=True, uzak=False)


def piknik(x, y, don=0, z=0):
    """Ahşap piknik masası."""
    with yerel(x, y, don, z): [yk((0, -.32 + .16 * i, .74), (1.7, .14, .04), "Ahsap") for i in range(5)]; [yk((0, s * .72, .44), (1.7, .26, .04), "Ahsap") for s in (-1, 1)]; [(cubuk((t * .6, -.75, 0), (t * .6, .25, .74), .035, "Kahve"), cubuk((t * .6, .75, 0), (t * .6, -.25, .74), .035, "Kahve"), yk((t * .6, 0, .4), (.06, 1.6, .07), "Kahve")) for t in (-1, 1)]


def cop(x, y, don=0, renk="Mavi", z=0):
    with yerel(x, y, don, z): yk((0, 0, .55), (.5, .55, .9), renk); yk((-.02, 0, 1.04), (.56, .6, .1), renk); [yk((-.2, s * .24, .08), (.1, .06, .16), "Siyah") for s in (-1, 1)]; yk((.2, 0, .05), (.06, .5, .1), "GriKoyu")


# ================================================================ FEDU
@bina("FEDU")
def fedu():
    with yerel(277.3, -534.7, 35.81):  # +y kuzeybatı (ön), -y güneydoğu
        h = 3.6; H = 4 * h; dik_p = cephe("dar", ara=1.75, en=1.0, boy=2.0, den=.75, perde=0, denizlik=False)
        yan = cephe("uclu", ara=4.4, en=2.9, boy=1.75, nervur=(.45, .3, "Beyaz")); arka = cephe("ikili", ara=4.7, en=2.7, boy=1.75, nervur=(.75, .38, "Beton")); avlu = cephe("ikili", ara=3.0, en=1.8, boy=1.6)
        on0 = cephe("camkapi", ara=4.3, en=3.4, boy=2.7, den=.5, denizlik=False)
        kutle(dik(-23.6, -21.4, 23.6, 17.4), 4, h, ic=[dik(-13.3, -11.1, 13.4, 8.5)], cephe=avlu, kenar={0: arka, 1: yan, 2: [on0, None], 3: yan}, parapet=.8, esya=False)
        # ön cephe: zemin kat kolonlu revak, üstü üç kat dikey pencere
        kutle(dik(-17.8, 17.4, 17.8, 21.4), 3, h, taban=h, tavan=True, cephe=None, parapet=.8, esya=False)
        for s in (-1, 1):
            for k in range(3): kutu((s * 11.0, 21.39, h * (k + 1) + 1.75), (13.0, .12, 2.1), "Gri")  # pencere sırasının gri panelleri
            for i in range(3):
                x = s * (6.7 + 4.15 * i)
                for q in (-.95, .95):
                    for k in range(3): pencere(x + q, 21.46, h * (k + 1) + .7, .95, 2.1, "dar", 90, None)
                if i: kutu((x - s * 2.08, 21.6, h + 1.5 * h), (.3, .42, 3 * h), "GriAcik")
        kutle(dik(-4.3, 21.0, 4.3, 22.7), 2, h, taban=2 * h, tavan=True, duvar="Hardal", cephe=None, parapet=1.3, esya=False, kenar={2: cephe("izgara", ara=5, en=4.7, boy=2.2, den=.6, say=1, denizlik=False)}); kapak(dik(-4.3, 21.0, 4.3, 22.7), H + 1.0)
        for z in (2 * h + .2, 3 * h, H + 1.0): kutu((0, 22.71, z), (8.6, .03, .04), "Kahve", uzak=False)
        pencere(0, 21.4, h + .75, 4.7, 2.1, "izgara", 90); yazi("EĞİTİM FAKÜLTESİ", 0, 21.42, h + .5, .2, "Antrasit", yon=90, kalin=.02); yazi("FACULTY OF EDUCATION", 0, 21.42, h + .2, .2, "Antrasit", yon=90, kalin=.02)
        kolonlar([(x, 21.0) for x in (-17.2, -12.9, -8.6, -4.3, 4.3, 8.6, 12.9, 17.2)], .3, h, .5)
        # köşe kuleleri
        yatay = cephe("serit", ara=4, en=2.7, boy=.62, den=1.7, say=1, denizlik=False)
        for s in (-1, 1):  # dış köşesi pahlı uç kuleler
            q = [(17.6, 13), (24.4, 13), (24.4, 20.5), (22.8, 22.1), (17.6, 22.1)]; q = q if s > 0 else [(-x, y) for x, y in q][::-1]; kutle(q, 4, h, cephe=None, kenar={3 if s > 0 else 0: yatay}, parapet=1.25, esya=False); kapak(q, H + .95)
        kutu((24.44, 16.75, H / 2 + .3), (.16, 7.4, H + .6), "Hardal"); kutu((24.44, 10.9, H / 2), (.1, 3.6, H), "GriAcik")
        cift = cephe("dar", ara=1.5, en=.85, boy=1.5, den=1.0, say=2, denizlik=False)
        for s in (-1, 1):
            P = dik(14.2, -22.1, 23.6, -14) if s > 0 else dik(-23.6, -22.1, -14.2, -14); kutle(P, 4, h, kenar={0: cift, 1: None, 3: None, 2: None}, parapet=1.3, esya=False); kapak(P, H + .95)
            for y in (-21.75, -14.35): kutu((s * 24.35, y, (H + 1.9) / 2), (1.9, .75, H + 1.9), "Beyaz", kati=True)
            q = [(23.6, -20.6), (24.9, -19.8), (24.9, -16.3), (23.6, -15.5)]; q = q if s > 0 else [(-x, y) for x, y in q][::-1]
            kutle(q, 3, h, taban=h, tavan=True, cephe=cephe("uclu", ara=9, en=1.0, boy=1.75, say=1, denizlik=False), kenar={1: cephe("serit", ara=9, en=3.3, boy=1.75, say=1, denizlik=False), 3: None}, parapet=.4, esya=False)
            pencere(s * 23.62, -18.05, .1, 3.0, 2.7, "camkapi", 0 if s > 0 else 180); sacak(dik(23.6, -20.9, 25.8, -15.2) if s > 0 else dik(-25.8, -20.9, -23.6, -15.2), 3.05, .18)
        # ön teras, beyaz alçak duvarlar
        plaka(dik(-17.6, 17.4, 17.6, 27.2), 0, .45, "Beyaz", ust="BetonKoyu", kati=True); merdiven(0, 27.2, 9, 3, 90, yuk=.15, renk="Beyaz")
        for a, b in ((-17.6, -4.7), (4.7, 17.6)): kutu(((a + b) / 2, 27.05, .75), (b - a, .3, 1.5), "Beyaz", kati=True)
        plaka(halka(-15.5, 25, 5.2, 5.5, 60, 175), 0, .95, "Beyaz", kati=True); plaka(halka(15.5, 25, 5.2, 5.5, 5, 120), 0, .95, "Beyaz", kati=True)
        rampa(17.6, 24.2, 25.4, 24.2, 1.6, .45, 0); korkuluk([(17.6, 23.4), (25.4, 23.4)], .2, .9)
        kutu((-19, -5, H + 1.2), (4, 5, 2.4), "Beyaz"); silindir(2, -16, H, H + .5, .35, "Metal", n=8)
        # ön teras: ayak başları, saçak altı ışıklar, ahşap banklar, saksılar, ilan panosu
        G = "BeyazKirli"
        for x in (-17.2, -12.9, -8.6, -4.3, 4.3, 8.6, 12.9, 17.2): yk((x, 21.0, .52), (.62, .62, .14), G); yk((x, 21.0, h - .1), (.6, .6, .16), G)
        [yk((x, 19.6, h - .03), (.5, .5, .06), "SariAcik") for x in (-15, -10.7, -6.4, 0, 6.4, 10.7, 15)]
        for x in (-14.2, -8.0, 8.0, 14.2): yk((x, 25.4, .88), (1.9, .5, .06), "Kahve"); yk((x, 25.63, 1.12), (1.9, .06, .44), "Kahve"); [yk((x + s * .75, 25.45, .65), (.08, .46, .42), "Antrasit") for s in (-1, 1)]
        for x in (-11.1, -5.6, 5.6, 11.1): silindir(x, 26.2, .45, 1.05, .34, "Kiremit", n=10, r2=.46, uzak=False); silindir(x, 26.2, 1.0, 1.04, .42, "Kahve", n=10, uzak=False)
        korkuluk([(-17.4, 26.9), (-4.9, 26.9)], 1.5, .35, "GriOrta", ara=2.1, cubuk=1); korkuluk([(4.9, 26.9), (17.4, 26.9)], 1.5, .35, "GriOrta", ara=2.1, cubuk=1)
        # arka ve yan cepheler: silmeler, borular, panolar
        with duvarda((-23.6, -21.4), (23.6, -21.4)) as L:
            [yk((.03, L / 2, k * h - .06), (.08, 28.2, .14), G) for k in range(1, 5)]; [inis(s, 0, H + .3, .12, .055, G) for s in (9.65, L - 9.65)]
        for s, a, b_ in ((1, (23.6, -14), (23.6, 13)), (-1, (-23.6, 13), (-23.6, -14))):
            with duvarda(a, b_) as L: [yk((.03, L / 2, k * h - .06), (.08, L, .14), G) for k in range(1, 5)]; [inis(q, 0, H + .3, .12, .055, G) for q in (.3, L - .3)]
        with duvarda((24.4, 13), (24.4, 20.5)) as L: [yk((.13, L / 2, k * h), (.03, L - .1, .05), "Kahve") for k in range(1, 5)]
        # iç avlu: zemin ve köşelerde borular; damda cihaz sıraları
        plaka(dik(-13.2, -11.0, 13.3, 8.4), 0, .06, "BejTas", ust="TasDoseme", uzak=False); plaka(dik(-5, -5.2, 5, 2.6), .06, .5, G, uzak=False, ic=[dik(-4.7, -4.9, 4.7, 2.3)]); plaka(dik(-4.7, -4.9, 4.7, 2.3), .06, .42, "Kahve", uzak=False); [(yk((x, y, .48), (1.8, .5, .06), "Kahve"), [yk((x + q * .7, y, .26), (.08, .42, .4), "Antrasit") for q in (-1, 1)]) for x, y in ((-9, -8.6), (9, -8.6), (-9, 6), (9, 6))]
        [isitici(-6.4 + 3.2 * i, -15.6, H, -90) for i in range(4)]; [su_varil(x, 13.6, H, .6, 1.3) for x in (-11, 11)]; [dunite(-6.4 + 2.6 * i, 14.2, H, 270, 1 + i % 2) for i in range(5)]; [dunite(18.5, -8 + 2.2 * i, H, 0) for i in range(3)]; yk((0, 12.4, H + .12), (22, .2, .24), "Metal"); anten(18.6, 9, H, 3.4); canak(-18.6, 9.4, H, .6); baca(-18.4, -12, H, 1.1, .2)


# ================================================================ ACTIVITY
@bina("ACTIVITY")
def activity():
    with yerel(336.1, -470.1, 33.78):  # +x otopark (kuzeydoğu), +y yol (kuzeybatı)
        D = "Krem"; h = 4.1; cx, cy = 18.2, 8.6
        P = [(-25.3, -26), (-7.1, -26), (-7.1, -28.4), (8, -28.4), (8, -30.4), (29.9, -30.4), (29.9, -21.2), (14.2, -21.2), (14.2, -16.5), (-3, -16.5), (-3, 2.6), (14.2, 2.6), (14.2, 8.2), (29.6, 8.2), (29.1, 11.6), (27.7, 14.1), (25.8, 16.4), (23.9, 18), (21.5, 19.4), (18.7, 20.2), (-10.7, 20.2), (-14.3, 18.8), (-17.5, 16.7), (-20.1, 13.8), (-21.7, 11.1), (-22.5, 7.8), (-22.6, 5), (-13.8, 4.5), (-13.8, -17.9), (-25.3, -17.9)]
        dar = cephe("dar", ara=1.5, en=.7, boy=2.2, den=.9); pen = cephe("ikili", ara=3.1, en=1.7, boy=1.6, den=1.0); av = cephe("uclu", ara=3.4, en=2.4, boy=1.8, den=.8)
        kutle(P, 1, h, duvar=D, cephe=pen, parapet=.55, kenar={5: cephe("ikili", ara=4, en=1.7, boy=1.6, say=1), 6: None, 7: None, 9: av, 10: av, 11: av, 12: None, **{i: None for i in range(13, 19)}, 19: cephe("uclu", ara=3.6, en=2.6, boy=2.1, den=.7, nervur=(.35, .2, D)), 20: dar, 21: dar, 22: dar, 23: dar, 24: dar, 25: dar}, esya=False)
        kutle(dik(-18.6, 5.2, -8, 14.6), 1, 1.3, taban=h, duvar=D, cephe=None, parapet=.4, esya=False); kutle(dik(0, 8, 13, 17), 1, 1.0, taban=h, duvar=D, cephe=None, parapet=.4, esya=False)  # çatıdaki yükseltiler
        # büyük salon: güneyden kuzeye alçalan eğik çatı
        x0, x1, y0, y1 = 14.2, 29.9, -21.2, 8.2; z0, z1 = 9.4, 6.0; Z = lambda y: z0 + (z1 - z0) * (y - y0) / (y1 - y0)
        yuzey([(x1, y0, 0), (x1, y1, 0), (x1, y1, z1), (x1, y0, z0)], D, True); yuzey([(x0, y1, 0), (x0, y0, 0), (x0, y0, z0), (x0, y1, z1)], D, True); yuzey([(x0, y0, 0), (x1, y0, 0), (x1, y0, z0), (x0, y0, z0)], D, True); yuzey([(x1, y1, 0), (x0, y1, 0), (x0, y1, z1), (x1, y1, z1)], D, True)
        yuzey([(x0, y0, z0 - .35), (x1, y0, z0 - .35), (x1, y1, z1 - .35), (x0, y1, z1 - .35)], "DuzCati", True); K._S["plan"].append(([K._g(p) for p in dik(x0, y0, x1, y1)], [], 0, 9))
        for a, b, zz in (((x0, y0), (x1, y0), 0), ((x0, y1), (x1, y1), 0), ((x0, y0), (x0, y1), 0), ((x1, y0), (x1, y1), 0)):  # parapet kapağı
            w = np.array([.25, 0]) if a[0] == b[0] else np.array([0, .25]); w = -w if a[0] == x1 == b[0] or a[1] == y1 == b[1] else w; c, d = tuple(np.add(a, w)), tuple(np.add(b, w)); A, B = Z(a[1]), Z(b[1])
            q = [(*a, A), (*b, B), (*d, B), (*c, A)]; s = (b[0] - a[0]) * w[1] - (b[1] - a[1]) * w[0]; yuzey(q if s > 0 else q[::-1], "GriAcik"); q = [(*c, A - .36), (*d, B - .36), (*d, B), (*c, A)]; yuzey(q if s < 0 else q[::-1], D, uzak=False)
        PN = [y0 + 1.9 + i * 3.2 for i in range(9)]   # doğu yüzü: öne çıkan ayaklar arasında, çatıyla birlikte alçalan buzlu panolar
        for i, y in enumerate(PN):
            t = Z(y + 1.05) - 1.15; a = .9 if i not in (5, 6) else 3.5
            yuzey([(x1 + .02, y - 1.05, a), (x1 + .02, y + 1.05, a), (x1 + .02, y + 1.05, t), (x1 + .02, y - 1.05, t)], "GriMavi")
            for k in range(1, 4): yk((x1 + .05, y - 1.05 + .525 * k, (a + t) / 2), (.06, .05, t - a), "GriAcik")
            for z in ([a + (t - a) * q for q in (.34, .67)] if t - a > 2 else []): yk((x1 + .045, y, z), (.05, 2.1, .05), "GriAcik")
            yk((x1 + .1, y, a - .06), (.3, 2.2, .12), "BeyazKirli"); a < 1 and yk((x1 + .09, y, .45), (.18, 2.1, .78), D)
        for i in range(10):
            ya, yb = (PN[i - 1] + 1.05 if i else y0), (PN[i] - 1.05 if i < 9 else y1); ta, tb = Z(ya) - .95, Z(yb) - .95; alt = 3.7 if -7.2 < (ya + yb) / 2 < -.6 else 0
            kalin([(x1 + .24, ya, alt), (x1 + .24, yb, alt), (x1 + .24, yb, tb), (x1 + .24, ya, ta)], (-.24, 0, 0), D, uzak=False)
        kalin([(x1 + .24, y0, Z(y0) - .95), (x1 + .24, y1, Z(y1) - .95), (x1 + .24, y1, Z(y1) - .5), (x1 + .24, y0, Z(y0) - .5)], (-.24, 0, 0), D, uzak=False); yk((x1 + .13, (y0 + y1) / 2 - 9.2, .3), (.3, 11, .6), "BetonKoyu"); yk((x1 + .13, 4.4, .3), (.3, 7.4, .6), "BetonKoyu")
        with duvarda((x0, y0), (x1, y0)) as L:   # salonun güney alnı: ayaklar, kuşaklar, menfez, çatı merdiveni
            for s in (.3, L / 3, 2 * L / 3, L - .3): yk((.12, s, (h + z0) / 2), (.24, .5, z0 - h - .1), D)
            for z in (h + .75, 7.2, z0 - .35): yk((.09, L / 2, z), (.18, L, .2), "BeyazKirli")
            for s in (L / 6, L * 5 / 6): izgara(s, 8.15, 2.6, .9)
            for q in (-.24, .24): yk((.34, L / 2 + q, (h + z0) / 2 + .3), (.05, .05, z0 - h + .9), "Metal")
            [yk((.34, L / 2, h + .35 + .4 * i), (.04, .5, .04), "Metal") for i in range(15)]; [yk((.17, L / 2 + q, z), (.34, .04, .04), "Metal") for q in (-.24, .24) for z in (h + .9, 6.6, 8.9)]; inis(.75, h, z0 - .5, .1, .06); inis(L - .75, h, z0 - .5, .1, .06)
        with duvarda((x0, y1), (x0, y0)) as L:   # avluya bakan batı yüzü
            for i in range(5): s = 1.2 + 6.75 * i; yk((.12, s, Z(y1 - s) / 2 + 1.6), (.24, .45, Z(y1 - s) - 3.6), D)
            yk((.08, L / 2, 4.9), (.16, L, .16), "BeyazKirli")
        with duvarda((x1, y1), (x0, y1)) as L: yk((.08, L / 2, 5.35), (.16, L + .1, .14), "BeyazKirli"); izgara(4.4, 4.75, 1.6, .5)
        plaka(dik(x1, -7.2, x1 + 3.2, -.6), 2.95, 3.65, "Beyaz"); kolonlar([(x1 + 2.8, -5.6), (x1 + 2.8, -2.2)], .3, 2.95, .35); plaka(dik(x1, -6.6, x1 + 3.4, -1.2), 0, .3, "Bordo", kati=True); pencere(x1, -3.9, .3, 2.4, 2.5, "camkapi", 0)
        yazi("AKTİVİTE SALONU", x1 + 3.2, -3.9, 3.47, .27, yon=0); yazi("ACTIVITY HALL", x1 + 3.2, -3.9, 3.12, .27, yon=0); korkuluk([(x1 + 3.4, -1.4), (x1 + .3, -1.4)], .3, .9, "Mavi"); korkuluk([(x1 + 3.4, -6.4), (x1 + .3, -6.4)], .3, .9, "Mavi")
        for y in (-15, -8, -1): silindir(14.1, y, 0, 6.2, .95, "Metal", n=12); silindir(14.1, y, 6.2, 7.1, .95, "Metal", n=12, r2=.1); [silindir(14.1, y, z, z + .07, .99, "Gri", n=12, uzak=False) for z in (.3, 2.2, 4.1, 6.0)]
        for x, y, r0 in ((17.0, 11.2, 1.5), (-5.5, 11, 1.9), (-9, -11, 1.5)): kutle(cokgen(x, y, r0 + .15, 4, 45), 1, .45, taban=h, duvar="Beyaz", cephe=None, parapet=.02, esya=False); silindir(x, y, h + .47, h + 1.5, r0, "MaviAcik", n=4, r2=.08); [cubuk((x + r0 * math.cos(a), y + r0 * math.sin(a), h + .5), (x, y, h + 1.55), .05, "Beyaz") for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]
        # yola bakan yuvarlak giriş
        r = 11.62; plaka(halka(cx, cy, r - .3, r + 1.9, 12, 80, 12), 3.35, 4.75, D, ust="DuzCati"); yay_yazi("SOSYAL VE KÜLTÜREL AKTİVİTELER MERKEZİ", cx, cy, r + 1.94, 46, 4.3, .34, "Antrasit"); yay_yazi("SOCIAL AND CULTURAL ACTIVITIES CENTER", cx, cy, r + 1.94, 46, 3.78, .34, "Antrasit")
        for k, (rr, zz) in enumerate(((r + 2.0, .45), (r + 2.45, .3), (r + 2.9, .15))): plaka(halka(cx, cy, r - .4 if not k else r + 1.9, rr, 14, 78, 12), 0, zz, "Bordo", kati=False)
        a, b = [K._g((cx + (r + 3) * math.cos(math.radians(q)), cy + (r + 3) * math.sin(math.radians(q)))) for q in (14, 78)]
        for q in range(14, 78, 8):
            f = lambda rr, t: K._g((cx + rr * math.cos(math.radians(t)), cy + rr * math.sin(math.radians(t)))); K._S["C"].yuz([(*f(r + 3, q), 0), (*f(r + 3, q + 8), 0), (*f(r + 1.9, q + 8), .45), (*f(r + 1.9, q), .45)], "c", None); K._S["C"].yuz([(*f(r + 1.9, q), .45), (*f(r + 1.9, q + 8), .45), (*f(r - .4, q + 8), .45), (*f(r - .4, q), .45)], "c", None)
        T = "Turkuaz"; n_ = lambda q, o: (cx + (r + o) * math.cos(math.radians(q)), cy + (r + o) * math.sin(math.radians(q)))
        for t0, t1, kapi, m in ((18.5, 32, False, 3), (38, 56.5, True, 4), (62.5, 76, False, 3)):   # kavisli camlar, firuze çıtaları gerçek kalınlıkta
            zb, zu = (.5, 3.3) if kapi else (1.0, 3.3); Q = yay(cx, cy, r + .05, t0, t1, m); camcephe(Q, zb, zu, "koyu", 9, 9)
            for i, (a, b_) in enumerate(zip(Q, Q[1:])):
                with duvarda(a, b_) as L:
                    for s in (0, L / 2, L): yk((.07, s, (zb + zu) / 2), (.1, .075, zu - zb), T)
                    for z in ((zb + .04, 2.62, zu - .04) if kapi else (zb + .04, 1.76, 2.52, zu - .04)): yk((.07, L / 2, z), (.09, L, .075), T)
                    if kapi and i in (1, 2): [yk((.13, L / 2 + s * .12, 1.5), (.05, .03, .5), "Metal") for s in (-1, 1)]; yk((.075, L / 2, .72), (.06, L, .3), T)
                    if not kapi: yk((.09, L / 2, .97), (.2, L + .06, .07), "BeyazKirli")
        for t in (35, 59.5):   # iki yanda taş kaplı ayak, üstünde küçük panolar
            a, b_ = n_(t - 2.6, .16), n_(t + 2.6, .16)
            with duvarda(a, b_) as L: kutu((-.12, L / 2, 1.95), (.42, L, 2.9), "BejTas", kati=True); yk((.11, L / 2, 1.9), (.05, .55, .95), "GriOrta"); yk((.14, L / 2, 1.9), (.01, .45, .82), "Beyaz"); yk((.1, L / 2, .75), (.1, L + .05, .5), "Bej")
        for t in (26, 47, 68): silindir(*n_(t, 1.1), 3.27, 3.36, .16, "GriKoyu", n=10, uzak=False); silindir(*n_(t, 1.1), 3.25, 3.28, .12, "SariAcik", n=10, uzak=False)
        with duvarda((29.62, 8.4), (29.2, 11.4)): kutu((.08, 1.4, 1.95), (.1, 2.1, .85), "MaviKoyu"); yk((.14, 1.1, 1.95), (.02, .9, .6), "Beyaz"); yk((.14, 2.0, 2.05), (.02, .55, .38), "SariAcik")
        plaka(halka(cx, cy, r + 1.86, r + 1.96, 12, 80, 12), 3.35, 3.47, "BeyazKirli", uzak=False)
        korkuluk([(cx + rr * math.cos(math.radians(76)), cy + rr * math.sin(math.radians(76))) for rr in (r + .6, r + 3)], .3, .9, "Mavi")
        # güney kanadı önündeki beton gölgelik: kolon, konsol, iki boy kiriş ve ahşap latalar
        for i in range(12):
            x = -5.8 + i * 3.2; y = -28.4 if x < 8 else -30.4; kutu((x, y - 2.6, 1.8), (.32, .5, 3.6), "Beyaz", kati=True); kutu((x, y - 1.3, 3.45), (.32, 3.1, .4), "Beyaz"); yk((x, y - 2.6, .1), (.44, .62, .2), "BetonKoyu")
        for a, b_, y in ((-5.8, 7.0, -28.4), (10.2, 29.4, -30.4)): [yk(((a + b_) / 2, y - o, 3.72), (b_ - a + .8, .12, .2), "Beyaz") for o in (.5, 2.4)]; [yk((a + .4 * k, y - 1.45, 3.86), (.06, 2.5, .1), "Ahsap") for k in range(int((b_ - a) / .4) + 1)]
        kutu((30.4, -30.2, 1.9), (1.0, .4, 3.8), "Beyaz", kati=True); kutu((31.6, -28.3, 3.6), (3.4, 4.2, .4), "Beyaz", kati=True); kolonlar([(33, -30.1), (33, -26.6)], 0, 3.4, .35); kutu((30.0, -22.6, 2.5), (.25, 1.8, 3.2), "Kirmizi")
        with duvarda((29.9, -30.4), (29.9, -21.2)): yk((.03, 2.2, 2.2), (.08, 3.5, 3.1), "GriKoyu"); yk((.08, 2.2, 2.2), (.02, 3.3, 2.9), "GriAcik"); yk((.05, 5.8, 1.2), (.1, 1.2, 2.4), "BeyazKirli"); yk((.09, 5.8, 1.15), (.06, 1.0, 2.2), "Kirmizi"); yk((.14, 6.15, 1.1), (.05, .12, .03), "Metal"); aplik(5.8, 2.65); yk((.5, 5.8, .04), (1.0, 1.5, .08), "Beton")
        # uzun cephelerin gereçleri: saçak altı kuşak, borular, klimalar, menfezler
        for i in (0, 1, 2, 3, 19, 25, 27, 28, 29):
            a, b_ = P[i], P[(i + 1) % 30]
            with duvarda(a, b_) as L: yk((.04, L / 2, h - .28), (.1, L + .06, .16), "BeyazKirli")
        with duvarda(P[2], P[3]): inis(.6, 0, 3.6); inis(9.1, 0, 3.6)
        with duvarda(P[4], P[5]): inis(.3, 0, 3.6); inis(12.5, 0, 3.6); inis(21.5, 0, 3.6)
        with duvarda(P[0], P[1]): inis(9.0, 0, 3.6); [klima(0, s, .55, 0) for s in (4.4, 13.7)]
        with duvarda(P[29], P[0]) as L: inis(.4, 0, 3.6); dolap(7.4, .5, .7, 1.1)
        with duvarda(P[28], P[29]) as L: yk((.05, 5.6, 1.15), (.1, 1.2, 2.3), "BeyazKirli"); yk((.09, 5.6, 1.1), (.06, 1.0, 2.15), "Turkuaz"); yk((.14, 5.95, 1.08), (.05, .12, .03), "Metal"); tente(5.6, 2.75, 1.7, .9, "Turkuaz"); yk((.5, 5.6, .04), (1.0, 1.5, .08), "Beton")
        with duvarda(P[27], P[28]) as L: [klima(0, s, .55, 0) for s in (4.2, 10.6, 16.8)]; [inis(s, 0, 3.6) for s in (6.55, 18.95)]; dolap(15.85, .4, .8, 1.2)
        with duvarda(P[9], P[10]) as L: [klima(0, s, .5, 0) for s in (3.2, 13.4)]; inis(11.25, 0, 3.6)
        # damdaki cihazlar
        for x, y in ((-6.5, -22), (-3.4, -22), (-20.5, -22), (3, -25.5)): isitici(x, y, h, -90)
        for x, y in ((-10.4, -23.4), (-10.6, 1.5), (22, -27.6)): su_varil(x, y, h, .6, 1.3)
        [dunite(11.5 + 1.5 * i, -27.4, h, 90, 1 + i % 2) for i in range(5)]; [dunite(-4.2, -8 + 1.6 * i, h, 0) for i in range(4)]; [dunite(-15.4 + 1.6 * i, 12.6, h + 1.3, 90, 2) for i in range(3)]; dunite(3, 14.6, h + 1.0, 90, 2); dunite(9, 14.6, h + 1.0, 90, 2); baca(-12, -2.4, h, 1.1, .2); baca(-22.6, -19.4, h, 1.1, .2); canak(24.2, -28.8, h, .6); anten(-24, -24.6, h, 3.2); yk((-8.8, -9.5, h + .12), (.24, 13, .24), "Metal"); yk((2.4, -19.6, h + .12), (14, .24, .24), "Metal")


# ================================================================ NAMPORT (öğrencilerin Little Little dediği kafe)
@bina("NAMPORT")
def namport():
    """Öğrencilerin Little Little dediği kafe: beyaz mutfak gövdesi, kiremit çatılı ahşap direkli teras (master plan fotoğrafı 2, hava fotoğrafı)."""
    with yerel(409.1, -416.4, -8.15):
        P = [(-10.6, -1.4), (-10.6, -8.5), (2.2, -8.5), (7, -4.9), (8.4, -3.8), (8.4, 3), (3, 3), (-4.4, 3), (-4.4, -1.4)]; H, U = 3.9, 4.65; W, G, K_ = "Beyaz", "BeyazKirli", "KahveKoyu"
        dam(P, H, U, serit=None); v = lambda i, D=(), **o: yuvali(P[i], P[(i + 1) % 9], 0, U, D, W, "BetonKoyu", .32, **o); cam = lambda s, w=2.9: (s, .35, w, 2.7, "vitrin", dict(gir=.2, renk=K_, denizlik=True, deniz=G)); yuk = lambda s, **o: (s, 2.35, 1.5, .75, "dar", dict(gir=.2, **o))
        v(0, [(1.6, .05, 1.0, 2.3, "KAPI", dict(gir=.18, boya="Mavi")), (4.6, 1.5, 1.6, 1.3, "parmaklik", dict(gir=.2))])
        v(1, [(1.5, .05, 1.0, 2.2, "KAPI", dict(gir=.18, boya="GriOrta")), yuk(3.9), yuk(6.3), (8.9, .05, 1.9, 2.5, "KEPENK", dict(gir=.2, boya="GriMavi")), yuk(11.4)])
        v(2, [(s, .1, 2.35, 2.75, "camkapi", dict(gir=.24, renk=K_, denizlik=False)) for s in (1.6, 4.4)]); v(3); v(4, [(3.6, .3, 2.3, 2.6, "camkapi", dict(gir=.24, renk=K_, denizlik=False)), (1.3, 1.0, 1.1, 1.9, "dar", {}), (5.8, 1.0, 1.1, 1.9, "dar", {})])
        v(5, [cam(2.7, 3.6)]); v(6, [cam(1.9), cam(5.5)]); v(7, [cam(2.2)]); v(8, [cam(3.1, 3.6)])
        for i in range(9):  # tepede bant ve damlalık, alın yazısı bandı
            with duvarda(P[i], P[(i + 1) % 9]) as L: kutu((.04, L / 2, U - .12), (.12, L + .12, .26), "GriAcik"); yk((.03, L / 2, 3.22), (.08, L + .06, .09), G)
        with duvarda(P[1], P[2]) as L:   # servis yüzü: davlumbaz bacası, tüp kafesi, pano, borular
            [yk((.05, s, U / 2), (.12, .34, U - .3), G) for s in (.18, 5.1, L - .18)]; yk((.3, 7.45, 3.6), (.5, .5, 2.6), "Metal"); yk((.3, 7.45, 5.1), (.62, .62, .5), "GriAcik"); yk((.3, 7.45, 2.2), (.5, .74, .3), "Metal"); yk((-.3, 7.45, 5.25), (.9, .3, .3), "Metal"); [yk((.3, 7.45, z), (.56, .56, .05), "Gri") for z in (2.9, 3.7, 4.5)]
            [silindir(.32, 10.6 + .36 * i, 0, 1.1, .15, "Mavi", n=8, uzak=False) for i in range(3)]; [yk((.62, 10.3 + .3 * i, .68), (.03, .03, 1.36), "GriKoyu") for i in range(5)]; [yk((.62, 10.9, z), (.03, 1.24, .03), "GriKoyu") for z in (.1, .72, 1.34)]; yk((.32, 10.9, 1.38), (.66, 1.3, .04), "Metal")
            dolap(2.8, .9, .8, 1.1); klima(0, 3.9, 1.7, 0); klima(0, 5.75, 1.7, 0); inis(L - .5, 0, 3.6); inis(.5, 0, 3.6); aplik(1.5, 2.55); aplik(8.9, 2.9); yk((.05, 6.6, 3.05), (.05, 6.4, .06), "Metal"); kutu((.5, 1.5, .05), (1.0, 1.4, .1), "Beton"); [yk((.45, 5.5 + .52 * i, .2), (.44, .48, .36), c) for i, c in enumerate(("Mavi", "Kirmizi"))]; yk((.45, 5.75, .56), (.44, .48, .34), "Yesil")
        cop(4.6, -9.5, -90, "YesilKoyu"); cop(3.5, -9.5, -90, "Mavi")
        with duvarda(P[2], P[3]) as L: tente(3.0, 3.1, 5.6, 1.15, "Kirmizi"); aplik(3.0, 2.95); kutu((.6, 3.0, .05), (1.2, 5.6, .1), "Kiremit", kati=False)
        with duvarda(P[0], P[1]): inis(6.6, 0, 3.6); klima(0, 3.0, 2.6, 0); aplik(1.6, 2.6)
        # kuzeydeki teras: taş döşeme, alçak beyaz duvar, kahverengi ahşap direkler, camlar içeride
        plaka(dik(-10.6, 3, 3, 10.5), 0, .3, "TasKaplama", ust="TasDoseme", kati=True); X = [-10.3, -7.05, -3.8, -.55, 2.7]
        for x, y in [(x, 10.2) for x in X] + [(-10.3, 6.7), (2.7, 6.7), (-10.3, 3.3)]: kutu((x, y, 1.75), (.2, .2, 2.9), "Kahve", kati=True); yk((x, y, .42), (.3, .3, .26), "Beton"); yk((x, y, 2.86), (.26, .26, .08), "Kahve")
        kutu((-3.8, 10.2, 3.08), (13.5, .2, .3), "Kahve"); kutu((-10.3, 6.75, 3.08), (.2, 7.1, .3), "Kahve"); kutu((2.7, 6.75, 3.08), (.2, 7.1, .3), "Kahve")
        for x, y in [(x, 10.2) for x in X]:   # direk başındaki eğik payandalar
            for t in (-1, 1): -10.4 < x + t * .75 < 2.8 and cubuk((x + t * .06, y, 2.3), (x + t * .72, y, 2.95), .05, "Kahve")
        for a, b, n in (((2.62, 10.0), (-10.22, 10.0), 8), ((-10.12, 10.0), (-10.12, 3.2), 4), ((2.52, 3.1), (2.52, 10.0), 4)):
            camcephe([a, b], .85, 2.92, "camduvar", math.dist(a, b) / n, 3); y = yonu(a, b); m = ara_nokta(a, b, .5); kutu((*m, .58), (.16, math.dist(a, b), .56), W, don=y, kati=True); yk((*m, .88), (.24, math.dist(a, b) + .1, .06), "Kahve", don=y)
        kirma(dik(-10.6, 3.1, 3, 10.5), 3.2, 1.5, "Kiremit_Cati", .55)
        sirt = [(-6.9, 6.8, 4.76), (-.7, 6.8, 4.76)]; uc = [(-11.1, 11.0, 3.02), (-11.1, 2.6, 3.02), (3.5, 11.0, 3.02), (3.5, 2.6, 3.02)]
        for a, b in ((sirt[0], sirt[1]), (sirt[0], uc[0]), (sirt[0], uc[1]), (sirt[1], uc[2]), (sirt[1], uc[3])): cubuk(a, b, .085, "Kiremit")
        with duvarda((3.55, 11.05), (-11.15, 11.05)) as L: dere(0, L, 3.0, .0, "KahveKoyu"); [inis(s, 0, 2.85, -.68, .045, "KahveKoyu", False) for s in (.8, L - .8)]
        with duvarda((3.0, 10.3), (-10.6, 10.3)) as L: yk((.42, L / 2, 3.42), (.08, 6.4, .62), "KahveKoyu"); yazi("RESTAURANT & CAFE", .47, L / 2, 3.42, .36, "Beyaz", yon=0, kalin=.02)
        # batıdaki ahşap gölgelik
        kolonlar([(x, y) for x in (-10.4, -4.8) for y in (-1.0, 2.6)], 0, 2.9, .2, "Kahve"); [yk((-7.6, -1.2 + .43 * i, 3.06), (6.3, .08, .18), "Kahve") for i in range(10)]; [yk((x, .8, 2.9), (.14, 4.3, .2), "Kahve") for x in (-10.4, -4.8)]; piknik(-7.6, .8, 0)
        # çatıdaki tabela kafesi, su ısıtıcılar, dış üniteler, merdiven çıkışı
        for y in (-3.4, -.5, 2.4): kutu((8.1, y, 5.35), (.1, .1, 1.7), G); cubuk((8.05, y, 6.0), (7.0, y, H + .05), .035, "Metal")
        for z in (4.7, 5.38, 6.06): kutu((8.1, -.5, z), (.08, 6.0, .07), G)
        for i in range(9): yk((8.1, -3.1 + i * .65, 5.38), (.05, .05, 1.4), G)
        yazi("CHICKEN AND", 8.22, -.5, 5.78, .72, "Kirmizi", yon=0, kalin=.06); yazi("CHIPS", 8.22, -.5, 4.98, .72, "Kirmizi", yon=0, kalin=.06)
        cati_hol(-9.9, -7.9, -7.7, -6.0, H, 2.1, yon=0); isitici(-2.6, -5.2, H, -90); isitici(-5.2, -5.2, H, -90); su_varil(-7.0, -3.4, H, .5, 1.0); su_varil(1.2, 1.6, H, .55, 1.15); [dunite(x, .6, H, 90) for x in (-3.4, -2.2, 3.4)]; dunite(4.6, .6, H, 90, 2); baca(.6, -6.9, H, 1.5, .22); canak(5.4, -3.4, H, .5); yk((-.2, -1.9, H + .1), (7.4, .16, .2), "Metal"); yk((1.4, -4.4, H + .22), (.9, .9, .44), "Metal"); silindir(1.4, -4.4, H + .44, H + .7, .3, "GriAcik", n=10, uzak=False)
        # doğu girişi: tuğla sahanlık, saçak, korkuluk; bahçedeki masalar
        plaka([(8.4, -3.8), (10.6, -3.8), (10.6, 3), (8.4, 3)], 0, .3, "Tugla", ust="TasDoseme", kati=True); merdiven(10.6, -.4, 4, 2, 0, yuk=.15, renk="Kiremit"); plaka(dik(8.35, -2.4, 10.3, 2.0), 3.0, 3.18, W, kati=True); yk((10.33, -.2, 3.09), (.06, 4.46, .28), "Kirmizi"); [cubuk((8.42, y, 3.75), (10.1, y, 3.2), .02, "Metal") for y in (-2.1, 1.7)]; [silindir(9.3, y, 2.96, 3.0, .12, "SariAcik", n=8, uzak=False) for y in (-1.4, 1.0)]
        for y0, y1 in ((-3.7, -2.5), (1.7, 2.9)): korkuluk([(10.5, y0), (10.5, y1)], .3, .85, K_, ara=1.2)
        for x, y in ((11.4, 2.9), (11.2, -3.6)): silindir(x, y, 0, .62, .3, "Kiremit", n=10, r2=.42, uzak=False); silindir(x, y, .56, .6, .4, "Kahve", n=10, uzak=False)
        for i, (x, y) in enumerate(((12.5, 5.8), (8.6, 6.3), (12.8, 9.4), (9, 10.2), (5.6, 8.2))): masa(x, y, 17 * i)


# ================================================================ ADMINISTRATIVE
@bina("ADMINISTRATIVE")
def yonetsel():
    with yerel(429, -534.6, 14.52):  # +y ön (yol), -y arkadaki büyük salon
        D = "Krem"; T = "Turkuaz"; h = 3.4; H = 4 * h
        p4 = cephe("dortlu", ara=3.05, en=1.4, boy=1.65, den=1.0, denizlik=False); yan = cephe("dortlu", ara=4.4, en=1.3, boy=1.6, den=1.0, denizlik=False); arka = cephe("ikili", ara=5, en=2.4, boy=1.6)
        kutle(dik(-2.2, .1, 26.7, 18), 4, h, duvar=D, kenar={0: [None, None, arka, arka], 1: yan, 2: "acik", 3: None}, parapet=.35, zemin_h=h, esya=False)
        # ön yüzün doğu yarısı: zeminde ayaklar arasına oturan kepenkler, birinci katta camlı giriş, üstte dörtlü pencereler
        pw = lambda x, k, **o: (26.7 - x, k * h + 1.0, 1.4, 1.65, "dortlu", dict(gir=.2, renk=D, denizlik=True, deniz="BeyazKirli", **o)); X = [24.45, 21.4, 18.35, 15.3, 12.25, 9.2, 6.15]
        yuvali((26.7, 18), (-2.2, 18), 0, H + .35, [pw(x, k, klima=(i * 5 + k * 3) % 7 == 1) for k in (1, 2, 3) for i, x in enumerate(X) if not (k == 1 and x < 10)] + [(26.7 - 7.6, h, 3.0, 2.5, "camkapi", dict(gir=.3, renk=T))] + [(26.7 - x, .06, 2.45, 2.75, "KEPENK", dict(gir=.3, boya=T, renk="BeyazKirli")) for x in (12.675, 15.725, 24.875)] + [(26.7 - x, 1.2, 1.9, 1.3, "parmaklik", dict(gir=.22, renk=D, deniz="BeyazKirli")) for x in (6.6, 9.62, 18.78, 21.82)], D, "BetonKoyu", .4, uzak=False); K._pencere(K._S["L1"], "camkapi", [(*K._g((x, 18.06)), K._z(z)) for x, z in ((9.1, h), (6.1, h), (6.1, h + 2.5), (9.1, h + 2.5))])
        for x in (12.675, 15.725, 24.875): K._dortgen(K._S["L1"], T, [(*K._g((x + u, 18.05)), K._z(z)) for u, z in ((1.22, .06), (-1.22, .06), (-1.22, 2.8), (1.22, 2.8))])
        for k in (1, 2, 3):
            for x in X: (k > 1 or x > 10) and K._pencere(K._S["L1"], "dortlu", [(*K._g((q, 18.05)), K._z(z)) for q, z in ((x + .7, k * h + 1), (x - .7, k * h + 1), (x - .7, k * h + 2.65), (x + .7, k * h + 2.65))])
        kutle(dik(-26.5, .1, -2.2, 22.1), 4, h, duvar=D, kenar={0: [None, None, arka, arka], 1: None, 2: [None, p4, p4, p4], 3: [None, yan, None, yan]}, parapet=.35, esya=False)
        for P in (dik(-1.6, .1, 26.7, 18), dik(-26.5, .1, -2.2, 22.1)):  # eğik turkuaz saçak
            o, i = genislet(P, 1.0), genislet(P, -.05)
            for k in range(4): a, b, c, d = o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]; yuzey([(*a, H - .15), (*b, H - .15), (*c, H + .75), (*d, H + .75)], T); yuzey([(*d, H - .2), (*c, H - .2), (*b, H - .15), (*a, H - .15)], "Beyaz")
        kutu((-15.5, 22.18, .8), (21.9, .14, 1.6), "Beyaz"); kutu((-26.58, 11, .8), (.14, 21.9, 1.6), "Beyaz")
        for i in range(5): x = -26.3 + 6.1 * i if i < 4 else -5.0; kutu((x, 22.2, (H - .2) / 2), (.42, .24, H - .2), D)
        for i in range(8): kutu((5.05 + 3.05 * i, 18.1, (H - .2) / 2), (.36, .24, H - .2), D)
        for y in (1.0, 11.0, 21.6): kutu((-26.6, y, (H - .2) / 2), (.24, .42, H - .2), D)
        pencere(-26.5, 8.6, 1.9, 2.6, 1.3, "serit", 180); pencere(-26.5, 13.8, 1.9, 1.0, 1.6, "dar", 180)
        # ortadaki merdiven kulesi
        kutle(dik(-4.6, 14, 4.8, 23.5), 4, h + .35, duvar=D, kenar={0: None, 1: None, 3: None, 2: cephe("izgara", ara=5, en=4.6, boy=2.2, den=.75, say=1)}, parapet=.3, bant=(T, .28, .08), esya=False); HK = 4 * (h + .35)
        o, i = genislet(dik(-4.6, 14, 4.8, 23.5), .7), genislet(dik(-4.6, 14, 4.8, 23.5), -.05)
        for k in range(4): a, b, c, d = o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]; yuzey([(*a, HK - .1), (*b, HK - .1), (*c, HK + .7), (*d, HK + .7)], T); yuzey([(*d, HK - .15), (*c, HK - .15), (*b, HK - .1), (*a, HK - .1)], "Beyaz")
        kapak(dik(-4.6, 14, 4.8, 23.5), HK + .36, ic=0)
        # birinci kat girişi: balkon, saçak, dış merdiven, bayraklar
        plaka(dik(4.85, 18.02, 11.6, 22.6), 3.1, 3.4, "Beyaz", ust="BetonKoyu", kati=True); kolonlar([(11.2, 22.2), (8, 22.2), (5.3, 22.2)], 0, 3.1, .35); plaka(dik(4.9, 18.02, 11, 22), 6.35, 6.75, T, ust=T); kolonlar([(10.7, 21.7), (5.3, 21.7)], 3.4, 6.35, .22)
        kutu((7.9, 22.05, 6.55), (5.8, .08, .5), "Beyaz"); yazi("YÖNETSEL VE TEKNİK İŞLER", 7.9, 22.12, 6.55, .26, yon=90)
        kol((23.6, 20.6), (17.6, 20.6), 2.4, 0, 3.4, basamak=20); korkuluk([(11.6, 21.8), (17.6, 21.8)], 3.4, 1.0, T, cubuk=True); plaka(dik(11.6, 19.4, 17.6, 21.8), 3.1, 3.4, "Beyaz", ust="BetonKoyu", kati=True); kolonlar([(14.4, 21.5), (17.3, 21.5)], 0, 3.1, .3)
        for y in (19.4, 21.8): cubuk((17.6, y, 4.4), (23.6, y, 1.0), .05, T); [direk(17.6 + 1.5 * j, y, 4.4 - .85 * j, T, .025, 3.3 - .85 * j) for j in range(5)]
        korkuluk([(11.6, 22.6), (4.9, 22.6)], 3.4, 1.0, T, cubuk=True)
        for i, t in enumerate(("TC", "KKTC", "DAU")): bayrak(5.6 + 2.1 * i, 22.9, 9.4, t, yon=20)
        merdiven(-28.4, 19.6, 3, 7, 180, renk="Beton"); plaka(dik(-28.4, 18, -26.5, 21.2), 0, 1.05, "Beton", kati=True); pencere(-26.5, 19.6, 1.05, 1.6, 2.2, "camkapi", 180)
        # cephe gereçleri: yağmur boruları, menfezler, merdiven altı panosu, saçak altı ışıkları
        with duvarda((26.7, 18), (-2.2, 18)): [inis(s, 0, H - .5, .29, .055, T) for s in (.3, 9.45)]; [aplik(s, 2.98) for s in (1.83, 12.5)]; aplik(17.2, 6.05); aplik(21.0, 6.05); dolap(5.0, .5, .7, 1.1)
        with duvarda((-2.2, 22.1), (-26.5, 22.1)):
            inis(8.95, 0, H - .5, .13, .055, T); inis(23.6, 0, H - .5, .13, .055, T); kutu((.12, 13.35, 1.62), (.2, 22, .1), "BeyazKirli"); [izgara(s, .85, 1.5, .55, x=.08) for s in (6.0, 10.6, 14.9, 21.2)]; dolap(17.6, .3, .9, 1.15, .4)
        with duvarda((-26.5, 22.1), (-26.5, .1)): inis(.55, 1.1, H - .5, .13, .055, T); inis(21.2, 0, H - .5, .13, .055, T); [izgara(s, .85, 1.4, .55, x=.08) for s in (6.5, 14.5, 18.6)]; tente(2.5, 3.55, 2.6, 1.3, T); aplik(4.2, 3.0); aplik(.95, 3.0)
        with duvarda((26.7, .1), (26.7, 18)): [inis(s, 0, H - .5, .09, .055, T) for s in (.5, 17.4)]; [klima(0, 6.7 + 4.4 * i, z + .55, 0) for i, z in ((0, h), (1, 2 * h), (0, 3 * h), (2, 2 * h))]
        with duvarda((4.8, 23.5), (-4.6, 23.5)) as L:   # kulenin kat silmeleri
            [yk((.03, L / 2, k * (h + .35) + .42), (.09, L + .1, .1), "BeyazKirli") for k in range(1, 4)]; [yk((.03, L / 2 + s * 2.75, HK / 2), (.08, .16, HK - .3), D) for s in (-1, 1)]
        korkuluk([(-28.3, 18.05), (-26.6, 18.05)], 1.05, .9, T, ara=.85); korkuluk([(-28.3, 21.15), (-26.6, 21.15)], 1.05, .9, T, ara=.85)
        # çatıdaki cihazlar
        for x, y in ((20.5, 5), (17.4, 5), (14.3, 5), (-9, 5), (-12.1, 5), (-15.2, 5)): isitici(x, y, H, -90)
        for x, y in ((22.6, 13), (9.2, 4.4), (-22.8, 14.6), (-6, 4.4)): su_varil(x, y, H, .6, 1.3)
        [dunite(6.4 + 1.5 * i, 11.6, H, 90, 1 + i % 2) for i in range(5)]; [dunite(-20 + 1.5 * i, 15.2, H, 90, 1 + (i + 1) % 2) for i in range(6)]; anten(2.6, 20.6, HK + .36, 3.4); canak(-2.4, 16.4, HK + .36, .6); baca(-23.6, 4, H, 1.2, .22); baca(24.4, 3.2, H, 1.2, .22); yk((10, 9.6, H + .12), (17, .18, .24), "Metal"); yk((-14, 12.8, H + .12), (18, .18, .24), "Metal")
        # arkadaki yüksek salon: ayaklar arasında bant pencere, altında kepenk, kapı, küçük pencere ve menfezler
        y0, zs = -40.1, 7.2; A4 = [((-26.5, y0), (26.7, y0), 10), ((26.7, y0), (26.7, .05), 7), ((-26.5, .05), (-26.5, y0), 7)]
        alt = [{0: "p", 1: "m", 2: "K", 3: "p", 4: "k", 5: "p", 6: "K", 7: "m", 8: "p", 9: "p"}, {0: "p", 1: "p", 2: "m", 3: "K", 4: "p", 5: "k", 6: "m"}, {0: "m", 1: "p", 2: "k", 3: "p", 4: "p", 5: "m", 6: "p"}]
        for (a, b, n), d in zip(A4, alt):
            L = math.dist(a, b); g = L / n; F = []
            for i in range(n):
                s = g * (i + .5); t = d[i]; F.append((s, 5.0, 4.2, 1.05, "serit", dict(gir=.2, renk=D, deniz="BeyazKirli")))
                if t == "K": F.append((s, .05, 3.7, 3.7, "KEPENK", dict(gir=.3, renk="BeyazKirli", boya="GriAcik" if i % 2 else "GriMavi")))
                if t == "k": F.append((s - .9, .05, 1.0, 2.2, "KAPI", dict(gir=.2, renk="BeyazKirli", boya=T))); F.append((s + .9, 1.2, 1.2, 1.1, "parmaklik", dict(gir=.2, renk=D)))
                if t == "p": F.append((s, 1.25, 2.6, 1.25, "ikili", dict(gir=.2, renk=D, klima=i % 3 == 0 and 1.0)))
            yuvali(a, b, 0, zs, F, D, "BetonKoyu", .5)
            with duvarda(a, b):
                yk((.04, L / 2, 4.55), (.1, L, .14), "BeyazKirli"); yk((.05, L / 2, zs - .2), (.12, L + .1, .3), "BeyazKirli")
                for i in range(1, n): kutu((.12, g * i, zs / 2 - .1), (.26, .46, zs - .2), D)
                a[1] == y0 and a[0] < 0 and [kutu((.02, s, zs / 2 - .1), (.54, .54, zs - .2), D) for s in (.02, L - .02)]
                for i in range(n):
                    s = g * (i + .5); t = d[i]
                    if t == "m": izgara(s, 2.4, 1.7, 1.1); dolap(s - 1.6, .6, .6, .9)
                    if t == "K": kutu((.75, s, 4.1), (1.5, 4.3, .12), "BeyazKirli"); [cubuk((.05, s + q * 1.9, 4.75), (1.4, s + q * 1.9, 4.16), .02, "Metal") for q in (-1, 1)]; [yk((.3, s + q * 2.05, .5), (.18, .18, 1.0), "Hardal") for q in (-1, 1)]; aplik(s, 4.3)
                    if t == "k": tente(s - .9, 2.75, 1.6, .9, T); yk((.45, s - .9, .03), (.9, 1.5, .06), "Beton")
                    if i % 2: inis(g * i + .42, 0, zs - .45, .12, .06, "BeyazKirli")
        K._S["plan"].append(([K._g(p) for p in dik(-26.5, -40.1, 26.7, .05)], [], K._z(0), K._z(zs))); besik([(26.7, -40.1), (26.7, .05), (-26.5, .05), (-26.5, -40.1)], zs, 2.6, "Trapez", .35, D, "BeyazKirli"); yk((.1, -20.02, zs + 2.62), (54, .5, .1), "Gri"); kc = lambda y: zs + 2.6 * (1 - abs(y + 20.02) / 20.08)
        with duvarda((-26.85, -40.45), (27.05, -40.45)) as L: dere(0, L, zs - .1, 0)
        for i in range(8):   # çatının ışıklık levhaları ve döner havalandırmalar
            x = -23.2 + 6.65 * i
            for a, b in ((-37.5, -23.2), (-16.8, -2.6)): yuzey([(x - .55, a, kc(a) + .05), (x + .55, a, kc(a) + .05), (x + .55, b, kc(b) + .05), (x - .55, b, kc(b) + .05)], "MaviSoluk", uzak=False)
            if i % 2: silindir(x + 3.3, -20, zs + 2.55, zs + 3.0, .3, "GriAcik", n=10, uzak=False); silindir(x + 3.3, -20, zs + 3.0, zs + 3.35, .42, "Metal", n=10, r2=.16, uzak=False)
        for x, t in ((26.72, 0), (-26.52, 180)):   # üçgen alınlardaki menfez ve merkez kuşak
            with yerel(x, -20.02, t): izgara(0, zs + 1.35, 2.2, .8); yk((.03, 0, zs + .02), (.08, 40, .12), "BeyazKirli")


# ================================================================ KOOP
def tek_cati(x0, y0, x1, y1, yon, z0, z1, duvar="Tugla", sac=.6):
    """Tek eğimli kiremit çatı: yon yönüne alçalır (0, 90, 180, 270), z0 alçak kenar, z1 yüksek kenar. Üçgen yan duvarları da örer."""
    X, Y = (x1 - x0, y1 - y0) if yon % 180 == 0 else (y1 - y0, x1 - x0); e = (z1 - z0) / X
    with yerel((x0 + x1) / 2, (y0 + y1) / 2, yon):
        a, b = -X / 2 - .12, X / 2 + sac; w = Y / 2 + .3; za, zb = z1 + .2 + .12 * e, z0 + .2 - sac * e
        kalin([(a, -w, za), (b, -w, zb), (b, w, zb), (a, w, za)], (0, 0, -.17), "Kiremit_Cati", True)
        kutu((b + .03, 0, zb - .09), (.06, 2 * w, .24), "Beton", uzak=False); [kalin([(a, s * w, za - .22), (b, s * w, zb - .22), (b, s * w, zb + .03), (a, s * w, za + .03)][::s * -1], (0, -s * .08, 0), "Beton", uzak=False) for s in (-1, 1)]
        yuzey([(-X / 2, -Y / 2, z0), (X / 2, -Y / 2, z0), (-X / 2, -Y / 2, z1)], duvar); yuzey([(X / 2, Y / 2, z0), (-X / 2, Y / 2, z0), (-X / 2, Y / 2, z1)], duvar)
        yuzey([(-X / 2, Y / 2, z0), (-X / 2, -Y / 2, z0), (-X / 2, -Y / 2, z1), (-X / 2, Y / 2, z1)], duvar)


@bina("KOOP")
def koop():
    """Koopbank: tuğla kütleler, dar uzun yarık pencereler, beton hatıl ve su basman, kademeli kiremit sundurmalar (master plan fotoğrafı 1)."""
    with yerel(468.8, -369.5, 30.11):
        D, B, C = "Tugla", "Beton", "Bakir"; H = 3.3; yar = lambda s, z=.5, h=2.55, w=.62, **o: (s, z, w, h, "koyu", {**dict(gir=.3, renk="KahveKoyu", denizlik=False), **o})
        # gövde: güneyde içeri çekik giriş (x -9.6..-3.2), geri kalan duvarlar elle delinir
        P = [(-16.5, -9.4), (-9.6, -9.4), (-9.6, -7.1), (-3.2, -7.1), (-3.2, -9.4), (16.5, -9.4), (16.5, 9.4), (-16.5, 9.4)]
        dam(P, H, H)
        yuvali(P[0], P[1], 0, H, [yar(1.0, .5, 1.6), yar(6.2, .5, 1.6), yar(1.0, 2.55, .6), yar(6.2, 2.55, .6)], D, B, .5)
        yuvali(P[1], P[2], 0, H, (), D, B, .5); yuvali(P[3], P[4], 0, H, (), D, B, .5)
        yuvali(P[2], P[3], 0, H, [(3.9, .3, 2.0, 2.45, "camkapi", dict(gir=.18, renk="KahveKoyu")), (1.3, .75, 1.1, 1.9, "koyu", dict(gir=.2, renk="KahveKoyu", deniz=B)), (5.7, .75, .8, 1.9, "koyu", dict(gir=.2, renk="KahveKoyu", deniz=B))], D, B, .3)
        yuvali(P[4], P[5], 0, H, [yar(s) for s in (2.0, 5.1, 8.2, 11.3, 14.4, 17.5)] + [(s + 1.55, 1.75, .9, .6, "kucuk", dict(gir=.2, deniz=B)) for s in (2.0, 11.3)], D, B, .62)
        yuvali(P[5], P[6], 0, H, [yar(s) for s in (2.8, 8.5, 12.7)], D, B, .62)
        yuvali(P[6], P[7], 0, H, [(2.9, 1.0, 1.7, 1.4, "koyu", dict(lento=B, deniz=B, klima=True)), (7, .15, 2.6, 2.5, "camkapi", dict(gir=.34, lento=B)), (11.5, 1.0, 1.7, 1.4, "koyu", dict(lento=B, deniz=B)), (16.5, 1.0, 1.7, 1.4, "koyu", dict(lento=B, deniz=B, klima=True)), (21.1, .05, 1.1, 2.4, "KAPI", dict(lento=B, gir=.3)), (25.1, .05, 1.1, 2.4, "KAPI", dict(lento=B, gir=.3)), (30.5, .05, 1.0, 2.4, "KAPI", dict(lento=B, gir=.3))] + [yar(s, .6, 2.1, .5) for s in (19.1, 23.1, 27.4)], D, B, .5)
        yuvali(P[7], P[0], 0, H, [yar(s, z, h) for s in (1.4, 4.6, 7.8, 11, 14.2, 17.4) for z, h in ((.5, 1.6), (2.55, .6))], D, B, .5)
        for M in (K._S["L0"], K._S["L1"]): K._kapak(M, "Bej", K._ccw([K._g(p) for p in dik(-9.6, -9.4, -3.2, -7.1)]), K._z(3.18), (), True)
        K._S["C"].yuz([(*K._g(p), K._z(3.18)) for p in dik(-9.6, -9.4, -3.2, -7.1)[::-1]], "c", None); yk((-6.4, -9.3, 3.06), (6.4, .3, .36), B)
        # batı kanadını yarıda dolanan beton hatıl; güneydeki kiremitli küçük giriş
        for a, b in ((P[0], P[1]), (P[7], P[0])):
            with duvarda(a, b) as L: yk((.06, L / 2, 2.3), (.16, L + .1, .32), B); [yk((.045, s, 1.65), (.1, .24, 3.3), B) for s in ((3.6,) if L < 9 else (3.0, 9.4, 15.8))]; inis(L - .35, 0, 3.05)
        yuvali((-15.4, -13.6), (-11.6, -13.6), 0, 3.0, [(1.9, .1, 2.2, 2.4, "camkapi", dict(gir=.26, renk="KahveKoyu", lento=B))], D, B, .4); yuvali((-11.6, -13.6), (-11.6, -9.4), 0, 3.0, [yar(2.1, .5, 1.9)], D, B, .4); yuvali((-15.4, -9.4), (-15.4, -13.6), 0, 3.0, [yar(2.1, .5, 1.9)], D, B, .4)
        with duvarda((-15.4, -13.6), (-11.6, -13.6)): aplik(.35, 2.2); aplik(3.45, 2.2); yk((.5, 1.9, .05), (1.0, 2.8, .1), B)
        # çatılar: batı kanadı batıya, ortadaki yüksek bölüm iki yana, ötekiler dışa alçalır
        tek_cati(-15.4, -13.6, -11.6, -9.42, 270, 3.0, 3.9); tek_cati(-16.5, -9.4, -10.9, 9.4, 180, 3.3, 5.3)
        kutu((-6.7, -2.3, 3.9), (8.36, 4.96, 1.2), D); tek_cati(-10.88, .2, -2.5, 9.4, 90, 3.3, 5.9); tek_cati(-10.88, -4.8, -2.5, .18, 270, 4.5, 5.9, sac=.15); tek_cati(-10.88, -9.4, 16.5, -4.82, 270, 3.3, 4.4)
        tek_cati(3.5, 4, 16.5, 9.4, 90, 3.5, 5.7); kutu((10, 6.7, 3.4), (12.98, 5.38, .22), D); tek_cati(7.5, -4.8, 16.5, 3.98, 0, 3.3, 4.9); besik(dik(-1.4, -3.6, 3.0, 5.0), 3.38, 1.1, "Kiremit_Cati", .3, D, B)
        # yüksek alınlardaki bant pencereler, mahya kapakları, saçak altı merteklerinin uçları
        with duvarda((-10.9, -9.4), (-10.9, 9.4)): yk((.05, 9.4, 3.62), (.12, 18.8, .22), B)
        for x0, x1, y, z, yo in ((-10.88, -2.5, .19, 6.12, 0), (3.5, 16.5, 4.0, 5.92, 0)): yk(((x0 + x1) / 2, y, z), (x1 - x0 + .5, .3, .13), "Kiremit")
        yk((-10.85, 0, 5.52), (.3, 19.3, .13), "Kiremit"); yk((2.8, -4.85, 4.62), (27.7, .26, .13), "Kiremit")
        with duvarda((3.5, 4.0), (16.5, 4.0)): [(yk((.02, 1.6 + 2.45 * i, 4.72), (.1, 1.7, .62), B), yk((.08, 1.6 + 2.45 * i, 4.72), (.02, 1.45, .42), "Siyah")) for i in range(5)]
        for i in range(14): yk((-9.9 + 2.0 * i, -9.7, 3.2), (.09, .5, .14), "KahveKoyu")
        for i in range(10): yk((-16.8, -9 + 2.0 * i, 3.16), (.5, .09, .14), "KahveKoyu")
        for i in range(7): yk((4.1 + 2.0 * i, 9.75, 3.42), (.09, .6, .14), "KahveKoyu")
        for x, s in ((-10.5, 0), (-3.0, 0), (3.9, 0), (16.1, 0)):
            with duvarda((16.5, 9.4), (-16.5, 9.4)): inis(16.5 - x, 0, 2.7)
        for x in (-2.75, 7.0, 16.1):
            with duvarda((-3.2, -9.4), (16.5, -9.4)): inis(x + 3.2, .1, 2.95)
        # caddeye bakan doğu yüzü: amblem, ad, para çekme gözü
        yazi("KOOPBANK", 16.54, 6.6, 2.98, .5, "Beyaz", yon=0, aralik=1.1); disk(16.54, 6.6, 3.9, .5, 0, "Beyaz"); disk(16.56, 6.6, 3.9, .38, 0, "Yesil"); yazi("KOOPBANK", -1.2, -9.44, 2.95, .34, "Beyaz", yon=270)
        with duvarda((16.5, -9.4), (16.5, 9.4)):
            kutu((.12, 16.2, 1.22), (.3, 1.9, 2.1), "Beyaz"); yk((.28, 16.2, 1.98), (.03, 1.8, .42), "Yesil"); yazi("ATM", .3, 16.2, 1.98, .24, "Beyaz", yon=0, kalin=.01); yk((.285, 16.0, 1.36), (.03, .8, .55), "Siyah"); yk((.29, 16.7, 1.36), (.03, .3, .5), "Metal"); yk((.36, 16.05, .98), (.2, .9, .05), "Metal"); yk((.55, 16.2, 2.36), (1.1, 2.3, .1), "Yesil"); yk((.6, 16.2, 2.29), (.5, 1.2, .04), "SariAcik"); yk((.5, 16.2, .06), (1.1, 2.3, .12), B)
            for s in (2.8, 8.5, 12.7): yk((.03, s, 3.13), (.08, .9, .16), B)
        # otoparka bakan kuzey yüzü: hatıl, giriş saçağı, rampa, gece lambaları
        kutu((0, 9.5, 3.02), (33, .22, .3), B); kutu((9.5, 10.35, 2.86), (4.0, 1.9, .16), B); yk((9.5, 11.28, 2.86), (4.06, .08, .3), "Yesil"); K._S["C"].yuz([(*K._g(p), K._z(2.78)) for p in dik(7.5, 9.4, 11.5, 11.3)[::-1]], "c", None); [cubuk((x, 9.45, 3.5), (x, 11.2, 2.95), .025, "Metal") for x in (7.8, 11.2)]
        plaka(dik(7.4, 9.42, 11.6, 11.2), 0, .15, B, ust="TasDoseme", kati=True); rampa(13.6, 10.35, 11.6, 10.35, 1.3, 0, .15); korkuluk([(11.6, 11.05), (13.6, 11.05)], .1, .85, "Metal")
        with duvarda((16.5, 9.4), (-16.5, 9.4)):
            [aplik(s, 2.62) for s in (5.2, 8.8, 21.1, 25.1, 30.5)]; dolap(13.9, .55); dolap(22.3, .55, .5, .8); [yk((.45, s, .03), (.9, 1.5, .06), B) for s in (21.1, 25.1, 30.5)]; tente(23.1, 2.95, 5.6, .9, "Yesil")
        # güneydeki tuğla teras, içeri çekik girişin basamağı, cam gölgelik, piknik masaları
        plaka(dik(-3, -11.6, 9, -9.42), 0, .3, D, ust="TasDoseme", kati=True); plaka(dik(-9.6, -9.7, -3.2, -7.1), 0, .3, B, ust="TasDoseme", kati=True); merdiven(-6.4, -9.7, 5.2, 2, 270, .15, .32); merdiven(3, -11.6, 3, 2, 270, .15, .32)
        for x in (-9.3, -3.5): yk((x, -9.95, 1.6), (.09, .09, 3.2), "KahveKoyu")
        for i in range(8): cubuk((-9.3 + .83 * i, -9.4, 3.3), (-9.3 + .83 * i, -11.1, 2.86), .03, "Kahve")
        yuzey([(-9.5, -11.15, 2.9), (-3.3, -11.15, 2.9), (-3.3, -9.35, 3.36), (-9.5, -9.35, 3.36)], "MaviSoluk", cift=True, uzak=False); [yk((x, -11.05, 1.42), (.09, .09, 2.84), "KahveKoyu") for x in (-9.3, -3.5)]; yk((-6.4, -11.08, 2.8), (6.2, .1, .12), "KahveKoyu"); carpisma_kutu((-9.3, -11.05, 1.4), (.12, .12, 2.8)); carpisma_kutu((-3.5, -11.05, 1.4), (.12, .12, 2.8))
        piknik(.2, -10.5, 0, .3); piknik(6.2, -10.5, 0, .3); [dunite(x, -9.85, 0, 270) for x in (10.6, 12.0)]
        # düz çatıdaki cihazlar
        dunite(5.2, 1.0, H, 0, 2); dunite(5.2, 2.6, H, 0); baca(4.6, -2.6, H, .9); baca(.6, 7.6, H, 1.2, .2); su_varil(2.0, 7.2, H, .5, 1.0); anten(-1.9, 8.2, H, 3.2); yk((4.9, -.6, H + .1), (.3, 6.0, .2), "Metal")
        # yol kenarındaki tabela
        yk((23.4, -6.2, .12), (.7, 2.3, .24), B, kati=True); kutu((23.4, -6.2, 2.2), (.3, 1.9, 4.0), "GriKoyu", kati=True); [yk((23.4, -6.2 + s * .98, 2.2), (.36, .08, 4.04), "Metal") for s in (-1, 1)]; yk((23.4, -6.2, 4.24), (.4, 2.04, .08), "Metal")
        for i, (t, c) in enumerate((("KOOPBANK", "Yesil"), ("KAFETERYA", "Beyaz"), ("KIRTASİYE", "Beyaz"), ("MARKET", "Beyaz"))): yk((23.4, -6.2, 3.7 - .66 * i), (.34, 1.8, .56), c); [yazi(t, 23.4 + .175 * q, -6.2, 3.7 - .66 * i, .22, "Beyaz" if c == "Yesil" else "Antrasit", yon=0 if q > 0 else 180, kalin=.01) for q in (1, -1)]


# ================================================================ SABANCI ve DAU1 (ikiz kavisli bloklar)
def kavisli(cx, cy, don, C, S, ek=False, yeni=False):
    """yeni: DAÜ 1'in 2024'te bembeyaz yenilenip İletişim Fakültesi olmuş hali."""
    with yerel(cx, cy, don):  # iç bükey yüz (kenar 4,5,6) yola bakar
        P = [(13.4, -8.8), (9.6, 5.2), (1.1, 17.4), (-10.3, 29), (-20, 19.3), (-7.3, 6.5), (-.1, -8.7), (-.1, -30.1), (13.4, -30.1)]; Q = P[:4] + [(-18.6, 20.7), (-5.6, 7.7), (1.9, -8.2), (1.9, -30.1), (13.4, -30.1)]
        g = 3.6; h = 3.05; n = {0: 4, 1: 4, 2: 5, 4: 5, 6: 6, 8: 6}; H = g + 3 * h
        w = lambda k, **a: cephe("ikili", ara=3.25, en=1.9, boy=1.5, den=.95, say=n[k], **a); dk = cephe("vitrin", ara=3.6, en=3.1, boy=2.6, den=.25, denizlik=False)
        kutle(Q, 1, g, kenar={0: w(0), 1: w(1), 2: w(2), 3: None, 4: dk, 5: None if yeni else dk, 6: w(6) if yeni else dk, 7: None, 8: w(8)}, cati=None, parapet=0, esya=False)
        kutle(P, 3, h, taban=g, tavan=True, kenar={**{k: w(k) for k in n}, 3: None, 5: None if yeni else cephe("serit", ara=5.4, en=4.6, boy=1.55, den=1.15, say=3, denizlik=False), 7: cephe("kucuk", ara=4, en=.8, boy=.8, den=1.4, say=2)}, parapet=.9, esya=False)
        for k in n:
            a, b = P[k], P[(k + 1) % 9]
            for f in range(3 if k in (4, 6) else 3): panel(a, b, n[k], 3.25, 2.0, g + f * h + .02, g + f * h + .9, C)
            if k not in (4, 6): panel(a, b, n[k], 3.25, 2.0, .1, .9, C)
            y = yonu(a, b)
            for j in range(0, n[k] - 1, 2):
                for f in (0, 1, 2): t = .5 + (j - (n[k] - 1) / 2 + .5) * 3.25 / math.dist(a, b); klima(*ara_nokta(a, b, t), g + f * h + .5, y)
        # iç bükey ortası: renkli yatay bantlar, çatıyı aşan iki dikey kanat
        a, b = P[5], P[6]; y = yonu(a, b); L = math.dist(a, b)
        with yerel(*ara_nokta(a, b, .5), y):
            if yeni:   # kat kat göz biçimli dar yarıklar, çatıda iki eğik çıkıntı
                for f in range(6):
                    z = g + .85 + 1.5 * f; q = [(.03, (L * .42) * k / 6, z + .17 * (1 - (k / 6) ** 2)) for k in range(-6, 7)] + [(.03, (L * .42) * k / 6, z - .05 * (1 - (k / 6) ** 2)) for k in range(5, -6, -1)]; yuzey(q[::-1], "GriKoyu", uzak=True)
                for s in (-1, 1): kutu((-.4, s * (L / 2 - .5), H + 1.2), (1.6, 1.0, 2.4), "Beyaz"); [pencere(0, s * (L / 2 - .55), g + f * h + .75, .6, 1.5, "dar", 0) for f in range(3)]
            else:
                for f in range(4): kutu((.16, 0, g + f * h + .42 if f < 3 else H + .5), (.36, L - .3, 1.05), C)
                for s in (-1, 1): kutu((.5, s * 2.9, (g + H + 2.6) / 2), (1.1, .38, H + 2.6 - g), "Beyaz")
            for s in (-1, 1): kutu((.7, s * 2.9, g / 2), (.45, .45, g), "Beyaz", kati=True)
            kutu((.75, 0, g - .12), (1.6, 6.2, .3), C); pencere(-2.0, 0, .05, 3.0, 2.7, "camkapi", 0)
            if yeni:   # girişin saçağındaki lacivert tabela, önünde alçak beyaz duvarlı platform
                kutu((1.62, 0, g - .1), (.12, 6.0, .95), "Lacivert"); yazi("İletişim Fakültesi", 1.69, 0, g + .06, .42, "Beyaz", yon=0); yazi("Faculty of Communication and Media Studies", 1.69, 0, g - .36, .19, "Beyaz", yon=0)
                for s in (-1, 1): kutu((2.6, s * 4.4, .4), (5.2, .3, .8), "Beyaz", kati=True)
        for k in (4, 5, 6):  # kolonlu dükkan önü
            a, b = P[k], P[(k + 1) % 9]; m = max(3, round(math.dist(a, b) / 4.6)); q = yonu(a, b); d = (-.3 * math.cos(math.radians(q)), -.3 * math.sin(math.radians(q))); kolonlar([tuple(np.add(ara_nokta(a, b, (i + .5) / m), d)) for i in range(m)], 0, g, .42, don=q)
        # kuzeybatı ucundaki açık merdiven ve armalı renkli perde
        a, b = P[3], P[4]
        with yerel(*ara_nokta(a, b, .5), yonu(a, b)):
            y0, y1 = -6.6, 1.2  # bakana göre solda merdiven ve renkli perde, sağda sağır beyaz duvar
            kutu((.3, -2.5, (H + 3.6) / 2 + .1), (.55, 5.8, H + 3.4), S, kati=True); yeni or (arma(.59, -.9, H + 2.3, .95, 0), arma(.01, -4.1, H + 2.3, .95, 180))
            kot = [0, g, g + h, g + 2 * h, H]
            for z0, z2 in zip(kot, kot[1:]):
                zm = (z0 + z2) / 2; kol((1.35, y1 - 1.2), (1.35, y0 + 1.3), 1.3, z0, zm, "BeyazKirli"); kol((2.75, y0 + 1.3), (2.75, y1 - 1.2), 1.3, zm, z2, "BeyazKirli")
                kutu((2.05, y0 + .65, zm - .1), (2.9, 1.3, .2), "BeyazKirli", kati=True); kutu((1.75, y1 - .1, z2 - .1), (3.5, 2.2, .2), "BeyazKirli", kati=True)
                kalin([(3.52, y0, zm - .35), (3.52, y0 + 1.3, zm - .35), (3.52, y1 - 1.2, z2 - .35), (3.52, y1 + 1.0, z2 - .35), (3.52, y1 + 1.0, z2 + 1.0), (3.52, y1 - 1.2, z2 + 1.0), (3.52, y0 + 1.3, zm + 1.0), (3.52, y0, zm + 1.0)], (-.14, 0, 0), "Beyaz", True)
                kutu((1.9, y0 + .06, zm + .33), (3.2, .12, 1.35), "Beyaz", kati=True); kutu((1.75, y1 + .94, z2 + .33), (3.5, .12, 1.35), "Beyaz", kati=True); pencere(.02, y1, z2 + .02, 1.0, 2.1, "kapi", 0) if z2 < H else None
            kolonlar([(3.3, y0 + .2), (3.3, y1 + .8)], 0, g / 2 - .3, .3); kutu((.12, 4.6, g + (H - g) / 2 + .3), (.3, 4.4, H - g + 1.2), "Beyaz"); pencere(0, 4.6, .05, 2.6, 2.8, "koyu", 0)
        with yerel(4.2, 2.6, 113): kutle(dik(-5.2, -2.1, 5.2, 2.1), 1, 2.6, taban=H, cephe=None, parapet=.3, bant=(C, .7, .3), esya=False)
        if ek: kutle(dik(13.4, -29.6, 19.6, -17.5), 1, 3.3, kenar={3: None}, parapet=.4); plaka(dik(19.6, -28, 22, -19), 0, .15, "BejTas", kati=True)
        # kat silmeleri, borular, damlalıklar: bütün pencereli yüzlerde
        G = "BeyazKirli"
        for k in n:
            with duvarda(P[k], P[(k + 1) % 9]) as L:
                [yk((.035, L / 2, g + f * h - .07), (.09, L + .04, .13), G) for f in range(1, 3)]; yk((.05, L / 2, g - .02), (.12, L + .06, .2), G); yk((.05, L / 2, H + .1), (.1, L + .06, .12), C if not yeni else "GriAcik")
                inis(.24, 0 if k not in (4, 6) else g, H - .1, .13, .055, G); k in (2, 8) and inis(L - .24, 0, H - .1, .13, .055, G)
        with duvarda(P[7], P[8]) as L:   # güneydeki dar uç: ayaklar arasında küçük pencereler, yangın kapısı, panolar
            [yk((.07, s, (H + g) / 2), (.14, .4, H - g), G) for s in (.22, L / 2, L - .22)]; [yk((.045, L / 2, g + f * h - .05), (.1, L, .16), G) for f in range(4)]
        with duvarda(Q[7], Q[8]) as L: yk((.05, 3.0, 1.2), (.1, 1.3, 2.4), G); yk((.09, 3.0, 1.15), (.06, 1.1, 2.25), "GriOrta"); yk((.13, 3.38, 1.1), (.05, .12, .03), "Metal"); aplik(3.0, 2.7); yk((.5, 3.0, .04), (1.0, 1.6, .08), "Beton"); dolap(5.4, .45, .9, 1.3); dolap(6.6, .45, .7, 1.0); izgara(8.7, 1.9, 1.6, .9)
        # girişin iki yanı: basamak, aydınlatma, ilan panosu, oturma duvarı
        a, b = P[5], P[6]
        with yerel(*ara_nokta(a, b, .5), yonu(a, b)):
            yk((.4, 0, .06), (3.6, 6.4, .12), "BejTas"); [yk((.8, y, g - .29), (.5, .5, .05), "SariAcik") for y in (-1.8, 0, 1.8)]; yk((1.56, 0, g + .06), (.06, 6.26, .07), "Metal")
            for s in (-1, 1): silindir(1.6, s * 3.7, 0, .55, .32, "Beton", n=10, r2=.42, uzak=False); silindir(1.6, s * 3.7, .5, .54, .38, "Kahve", n=10, uzak=False)
        for k in (4, 6):   # dükkân saçağı: camların üstünde sürekli ince tabla, altında ışık, camlarda yatay kayıt
            with duvarda(Q[k], Q[k + 1]) as L: yk((.42, L / 2, 3.16), (.84, L - .3, .1), G); yk((.85, L / 2, 3.16), (.05, L - .3, .2), C if not yeni else "Lacivert"); [yk((.45, L * (q + .5) / 4, 3.08), (.16, 1.1, .05), "SariAcik") for q in range(4)]
        # dam: iki sıra güneş ısıtıcısı, depolar, klima üniteleri, kırlangıç, anten
        with yerel(6.6, -19.3, 0, H): [isitici(-3.2 + 3.2 * i, 7.2 * j, 0, -90) for i in range(3) for j in range(1 if yeni else 2)]; [su_varil(-4.8, y, 0, .6, 1.3) for y in (-7.6, -6.0)]; [dunite(5.2, -6 + 1.6 * i, 0, 0, 1 + i % 2) for i in range(2 if yeni else 4)]; yk((4.2, 0, .12), (.2, 14, .24), "Metal")
        with yerel(-6.6, 17.6, 45, H): [dunite(-3 + 1.6 * i, 3.4, 0, 90, 1 + i % 2) for i in range(4)]; [su_varil(x, -3.2, 0, .6, 1.3) for x in (-2.4, -.8)]; canak(5, -2.6, 0, .6); baca(3.4, 3.2, 0, 1.0)
        with yerel(4.2, 2.6, 113, H + 2.6): anten(3.8, 0, 0, 2.8); yeni or canak(-3.6, .6, 0, .5)
        with yerel(4.2, 2.6, 113, H): yk((-2, -2.16, 1.05), (1.0, .1, 2.1), "GriKoyu"); yk((-2, -2.22, 1.05), (.86, .05, 1.96), "Metal"); [yk((1.5, -2.16, 1.2 + .16 * q), (2.2, .1, .05), "Gri") for q in range(6)]


@bina("SABANCI")
def sabanci(): kavisli(154.3, -616.4, 9.85, "MaviAcik", "MaviAcik")


@bina("DAU1")
def dau1(): kavisli(217.3, -669.7, 6.05, "Beyaz", "Beyaz", ek=True, yeni=True)


def al_duvar(P, h=.72, boru=False, renk="Beyaz"):
    """Kaldırımın arkasındaki alçak duvar: 2,8 m'de bir baba, araları derzli panel, üstte harpuşta; boru: tek sıra demir (master plan fotoğrafı 4)."""
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); n = max(1, round(L / 2.8))
        with yerel(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
            kutu((L / 2, 0, h / 2), (L + .12, .26, h), renk, kati=True); kutu((L / 2, 0, h + .02), (L + .16, .34, .06), "BeyazKirli" if renk == "Beyaz" else "Beton"); yk((L / 2, 0, .07), (L + .1, .32, .14), "BetonKoyu")
            for i in range(n + 1): yk((min(max(L * i / n, .08), L - .08), 0, h / 2 + .03), (.2, .36, h + .06), "BeyazKirli" if renk == "Beyaz" else "Beton"); boru and yk((min(max(L * i / n, .08), L - .08), 0, h + .24), (.06, .06, .4), "Metal")
            if boru: [yk((L / 2, 0, h + z), (L, .05, .05), "Metal") for z in (.2,)]; kutu((L / 2, 0, h + .42), (L, .06, .06), "Metal")


# Sabancı ve İletişim Fakültesi'nin (eski DAÜ 1) çevresi: iki yol boyunca alçak beyaz duvar, güneybatıda demir parmaklıklı gri duvar, köşede beyaz trafo yapısı
@bina("YDUVAR1")
def yduvar1(): al_duvar([(105.3, -588.1), (120.6, -614.3), (121.9, -617.6), (133.8, -630.6)])
@bina("YDUVAR2")
def yduvar2(): cit([(134.4, -631.4), (136.5, -634), (165.1, -680.8)])
@bina("YDUVAR3")
def yduvar3(): cit([(174.4, -695.5), (211.4, -755.2)])
@bina("YDUVAR4")
def yduvar4(): al_duvar([(158.2, -575.1), (197.1, -607.8), (200.5, -611.9)])
@bina("YDUVAR5")
def yduvar5(): al_duvar([(214.5, -623.4), (226.3, -634), (237, -645.5), (243.2, -654.8)], boru=True)
@bina("YDUVAR6")
def yduvar6(): al_duvar([(246.6, -659.9), (249.6, -664.4), (279.5, -720.7)], boru=True)
@bina("YTRAFO")
def ytrafo():
    with yerel(212.5, -633, -41.9):   # saçak döşemeli trafo: çift sac kapı, menfezler, pano (master plan fotoğrafı 4)
        P = dik(-3.6, -2, 3.6, 2); kp = dict(gir=.14, renk="BeyazKirli", boya="GriOrta"); dam(P, 2.7, 2.7); plaka(genislet(P, .32), 2.7, 2.88, "Beyaz", ust="DuzCati", kati=True)
        yuvali(P[2], P[3], 0, 2.7, [(2.0, .1, 2.2, 2.15, "KAPI", kp), (5.4, .1, 1.1, 2.15, "KAPI", kp)], "Beyaz", "BetonKoyu", .3); yuvali(P[0], P[1], 0, 2.7, [(2.0, .1, 2.2, 2.15, "KAPI", kp)], "Beyaz", "BetonKoyu", .3); yuvali(P[1], P[2], 0, 2.7, (), "Beyaz", "BetonKoyu", .3); yuvali(P[3], P[0], 0, 2.7, (), "Beyaz", "BetonKoyu", .3)
        for k in range(4):
            with duvarda(P[k], P[(k + 1) % 4]) as L: [yk((.05, s, 1.35), (.1, .24, 2.7), "BeyazKirli") for s in (.1, L - .1)]; k % 2 and (izgara(L / 2 - .6, 2.0, 1.1, .7), izgara(L / 2 + .75, .7, 1.1, .7), dolap(L / 2 + .95, 1.35, .5, .7))
        with duvarda(P[2], P[3]): [yuzey([(-.055, s - .16, 1.42), (-.055, s + .16, 1.42), (-.055, s, 1.7)], "Sari", uzak=False) for s in (1.45, 5.3)]; aplik(3.75, 2.35); [izgara(s, .5, .7, .4, x=-.07) for s in (1.5, 2.5)]; yk((.5, 2.0, .05), (1.0, 2.6, .1), "Beton")
        with duvarda(P[0], P[1]): izgara(5.2, 1.6, 1.6, 1.1); yk((.5, 2.0, .05), (1.0, 2.6, .1), "Beton"); yuzey([(-.055, 1.29, 1.42), (-.055, 1.61, 1.42), (-.055, 1.45, 1.7)], "Sari", uzak=False)
        baca(-2.4, 0, 2.86, .3, .16); baca(2.4, 0, 2.86, .3, .16)


# ================================================================ Karakol yolundaki üç adsız yurt bloku
def ucyurt(cx, cy, don, kat, C, dukkan, bag=None):
    """Zemini dükkân, üstü yurt olan kule (fotoğrafı yok): betonarme çerçevesi dışarıdan okunan cephe, önde boydan balkon, arkada mutfak balkonları."""
    with yerel(cx, cy, don):  # +y yola bakar
        g, h = 4.4, 3.0; H = g + kat * h; U = H + 1.0; P = dik(-8.1, -8.5, 8.1, 8.5); G = "BeyazKirli"; n = len(dukkan); dam(P, H, U)
        kl = lambda k, i: (k * 7 + i * 5) % 4 == 0; pn = lambda s, z, w=1.75, b=1.5, tip="ikili", **o: (s, z + .95, w, b, tip, dict(gir=.2, **o))
        on, dogu, bati, arka = [], [], [], []
        for k in range(kat):
            z = g + k * h; on += [pn(1.95, z, 1.9, 1.55, "uclu"), pn(14.25, z, 1.9, 1.55, "uclu"), (6.25, z + .02, 1.6, 2.3, "balkon", dict(gir=.2)), (9.95, z + .02, 1.6, 2.3, "balkon", dict(gir=.2))]
            dogu += [pn(2.9, z, klima=kl(k, 0) and .3), pn(6.9, z + .45, .75, .8, "kucuk"), pn(10.1, z + .45, .75, .8, "kucuk"), pn(14.1, z, klima=kl(k, 1) and -.3)]
            bati += [pn(2.9, z, klima=kl(k, 2) and .3), (8.5, z - .75, 1.5, 1.6, "izgara", dict(gir=.2)) if k else pn(8.5, z + .5, 1.5, .9, "izgara"), pn(14.1, z, klima=kl(k, 3) and -.3)]
            arka += [pn(1.7, z + .3, 1.0, 1.1, "ikili"), (4.05, z + .02, .95, 2.25, "balkon", dict(gir=.2)), pn(6.7, z, 1.5), pn(9.5, z, 1.5), (12.15, z + .02, .95, 2.25, "balkon", dict(gir=.2)), pn(14.5, z + .3, 1.0, 1.1, "ikili")]
        w = 16.2 / n; on += [(w * (i + .5), .18, w - 1.0, 3.05, "vitrin", dict(gir=.45, renk="Antrasit", denizlik=False)) for i in range(n)]
        yv = {1: [(2.9, .3, 3.2, 3.0, "vitrin", dict(gir=.3, renk="Antrasit", denizlik=False)), (8.5, .1, 2.0, 2.7, "camkapi", dict(gir=.5, renk="Antrasit")), (14.1, .3, 3.2, 3.0, "vitrin", dict(gir=.3, renk="Antrasit", denizlik=False))], 3: [(2.3, 1.5, 1.6, 1.2, "parmaklik", {})] if bag else [(2.9, .3, 3.2, 3.0, "vitrin", dict(gir=.3))]}
        yuvali((8.1, 8.5), (-8.1, 8.5), 0, U, on, "Beyaz", "BetonKoyu", .18); yuvali((8.1, -8.5), (8.1, 8.5), 0, U, dogu + yv[1], "Beyaz", "BetonKoyu", .3); yuvali((-8.1, 8.5), (-8.1, -8.5), 0, U, bati + yv[3], "Beyaz", "BetonKoyu", .3)
        yuvali((-8.1, -8.5), (8.1, -8.5), 0, U, arka + [(1.9, .05, 1.05, 2.3, "KAPI", dict(gir=.2, boya="GriOrta")), (5.6, .05, 2.6, 2.9, "KEPENK", dict(gir=.25, boya="GriAcik")), (9.6, 1.9, 1.5, .9, "parmaklik", {}), (12.3, 1.9, 1.5, .9, "parmaklik", {}), (14.8, .05, 1.05, 2.3, "KAPI", dict(gir=.2, boya="GriOrta"))], "Beyaz", "BetonKoyu", .3)
        # betonarme çerçeve: köşe ve ara kolonlar, kat kirişleri
        for (a, b), S_ in ((((8.1, 8.5), (-8.1, 8.5)), (.22, 4.1, 12.1, 15.98)), (((8.1, -8.5), (8.1, 8.5)), (.22, 5.1, 11.9, 16.78)), (((-8.1, 8.5), (-8.1, -8.5)), (.22, 5.1, 11.9, 16.78)), (((-8.1, -8.5), (8.1, -8.5)), (.22, 8.1, 15.98))):
            with duvarda(a, b) as L: [yk((.045, s, H / 2 + (g / 2 if L < 17 and b[0] < a[0] else 0)), (.09, .44, H - (g if L < 17 and b[0] < a[0] else 0)), G) for s in S_]; [yk((.03, L / 2, g + k * h - .16), (.06, L + .06, .3), G) for k in range(kat + 1)]; yk((.05, L / 2, U - .3), (.1, L + .1, .12), C)
        # yola bakan balkonlar
        for k in range(kat):
            z = g + k * h; plaka(dik(-3.7, 8.52, 3.7, 9.95), z - .2, z, "Beyaz"); kutu((0, 9.9, z + .2), (7.4, .1, .82), C); [kutu((q * 3.65, 9.22, z + .2), (.1, 1.36, .82), C) for q in (-1, 1)]; yk((0, 9.2, z + .8), (.09, 1.3, 1.6), "Beyaz")
            for t in (.78, .98): yk((0, 9.9, z + t), (7.4, .04, .04), "Metal"); [yk((q * 3.65, 9.22, z + t), (.04, 1.36, .04), "Metal") for q in (-1, 1)]
            [yk((x, 9.9, z + .8), (.04, .04, .4), "Metal") for x in (-3.65, -1.8, 0, 1.8, 3.65)]; yk((0, 9.96, z - .12), (7.46, .05, .12), G)
            klima(3.2 if k % 2 else -3.2, 8.5, z + 2.1, 90); (k * 3 + kat) % 3 == 0 and [yk((-2.7 + 1.0 * i, 9.94, z + .74), (.7, .05, .55), c) for i, c in enumerate(("MaviSoluk", "Beyaz"))]
            for s in (4.05, 12.15):   # arkadaki küçük mutfak balkonları
                x = -8.1 + s; plaka(dik(x - 1.15, -9.55, x + 1.15, -8.52), z - .16, z, "Beyaz", uzak=False); [yk((x, -9.5, z + t), (2.3, .04, .04), "GriOrta") for t in (.1, .5, .95)]; [yk((x + q * 1.13, -9.02, z + t), (.04, .98, .04), "GriOrta") for q in (-1, 1) for t in (.1, .5, .95)]; [yk((x - 1.13 + .452 * i, -9.5, z + .5), (.03, .03, 1.0), "GriOrta") for i in range(6)]
                su = (k + int(s)) % 3; su == 0 and yk((x + .7, -8.95, z + .4), (.6, .55, .8), G); su == 1 and dunite(x + .65, -8.85, z, 90)
        # dükkân önleri: sürekli saçak, tabela, tente, lamba
        kutu((0, 9.2, H + .1), (7.4, 1.4, .22), "Beyaz"); plaka(dik(-8.2, 8.5, 8.2, 10.4), g - .75, g - .55, "Beyaz")
        for i, (t, c) in enumerate(dukkan):
            x = 8.1 - w * (i + .5); kutu((x, 10.46, g - .22), (w - .3, .12, .8), c); yk((x, 10.53, g + .2), (w - .26, .06, .06), "Metal"); yk((x, 10.53, g - .64), (w - .26, .06, .06), "Metal"); yazi(t, x, 10.53, g - .22, .42, "Beyaz" if c not in ("Beyaz", "SariAcik") else "Antrasit", yon=90)
            with duvarda((8.1, 8.5), (-8.1, 8.5)): s = w * (i + .5); [yk((-.36, s + q * .55, 1.35), (.08, .05, .7), "Metal") for q in (-1, 1)]; yk((-.38, s, 2.42), (.1, w - 1.0, .08), "Antrasit"); [yk((-.38, s + q * 1.0, 1.7), (.1, .08, 3.0), "Antrasit") for q in (-1, 1)]; yk((.95, s, g - .78), (.5, 1.1, .05), "SariAcik"); i % 2 or tente(s, 3.2, w - .9, 1.1, c)
        for i in range(n + 1):
            with duvarda((8.1, 8.5), (-8.1, 8.5)): yk((.05, min(max(w * i, .24), 15.96), (g - .75) / 2), (.1, .46, g - .75), "BejTas")
        with duvarda((8.1, -8.5), (8.1, 8.5)): kutu((.8, 8.5, 3.05), (1.6, 2.7, .16), C); yk((.6, 8.5, .05), (1.2, 2.6, .1), "BejTas"); aplik(6.9, 2.5); yk((.05, 9.95, 1.45), (.08, .5, .7), "Metal"); [inis(s, 0, H + .1, .16, .055, G) for s in (5.1, 11.9)]
        with duvarda((-8.1, -8.5), (8.1, -8.5)): [inis(s, 0, H + .1, .16, .055, G) for s in (8.1,)]; inis(10.95, 0, H - .4, .1, .07, "GriAcik", False); dolap(7.6, .4, .8, 1.2, .3); dolap(11.0, .4, .7, 1.0, .3); aplik(1.9, 2.6); aplik(14.8, 2.6); aplik(5.6, 3.3)
        cop(3.4, -9.3, -90, "YesilKoyu"); cop(4.2, -9.3, -90, "YesilKoyu")
        # çatı: merdiven kulesi, güneş ısıtıcıları, depolar
        cati_hol(-2.6, -3.6, 2.6, 1.5, H, 2.6); [isitici(-6.2 + 3.1 * i, 4.4, H, -90) for i in range(5)]; [isitici(x, -6.0, H, -90) for x in (-6.2, -3.4, 3.6, 6.2)]; [su_varil(x, y, H, .55, 1.2) for x, y in ((-6.6, -.8), (-5.2, -.8), (5.2, -.8), (6.6, -.8))]; anten(1.6, .4, H + 2.74, 2.6); canak(-1.6, -.6, H + 2.74, .5); canak(5.8, 1.6, H, .5)
        if bag: bag()


@bina("YURTK1")
def yurtk1():
    def bag():  # batısındaki alçak beyaz kafeterya: derin vitrinler, saçak, damında pergolalı teras, önünde renkli basamaklar
        P = dik(-23.5, -6.5, -8.15, 6.5); vt = lambda s, w=3.3: (s, .3, w, 2.8, "vitrin", dict(gir=.3, renk="Antrasit", denizlik=False)); dam(P, 4.2, 4.5, (1,)); G = "BeyazKirli"
        yuvali(P[2], P[3], 0, 4.5, [(1.8, .05, 2.2, 2.9, "camkapi", dict(gir=.4, renk="Antrasit")), vt(5.2), vt(9.1), vt(13.0)], "Beyaz", "BetonKoyu", .3); yuvali(P[3], P[0], 0, 4.5, [vt(2.4), vt(6.5), (10.7, 1.2, 1.8, 1.3, "ikili", dict(klima=.2))], "Beyaz", "BetonKoyu", .3)
        yuvali(P[0], P[1], 0, 4.5, [(1.6, .05, 1.0, 2.3, "KAPI", dict(boya="GriOrta")), (4.4, 1.9, 1.6, .8, "parmaklik", {}), (7.4, 1.9, 1.6, .8, "parmaklik", {}), (11.4, .05, 2.4, 2.8, "KEPENK", dict(boya="GriAcik"))], "Beyaz", "BetonKoyu", .3)
        for i in (0, 2, 3):
            with duvarda(P[i], P[(i + 1) % 4]) as L: yk((.05, L / 2, 3.35), (.1, L + .1, .14), G); [yk((.05, s, 1.68), (.1, .36, 3.3), G) for s in (.2, L - .2)]; inis(L - .6, 0, 3.7)
        with duvarda(P[0], P[1]): izgara(9.2, 2.3, 1.0, .8); dolap(13.6, .4, .9, 1.2); yk((.28, 5.9, 3.4), (.46, .46, 2.6), "Metal"); yk((.28, 5.9, 4.9), (.6, .6, .4), "GriAcik")
        plaka(dik(-23.7, 6.5, -8.2, 8.0), 3.3, 3.48, "Beyaz"); kutu((-15.8, 8.05, 3.6), (7, .12, .75), "Yesil"); yk((-15.8, 8.06, 3.2), (15.4, .06, .1), "Metal"); yazi("KAFETERYA", -15.8, 8.13, 3.6, .45, "Beyaz", yon=90)
        korkuluk([(-23.3, -6.3), (-23.3, 6.3), (-8.3, 6.3)], 4.5, .9, "Beyaz")
        for x in (-22.4, -18.4, -14.4, -10.4): [yk((x, y, 5.6), (.14, .14, 2.8), "Kahve") for y in (1.4, 5.4)]; yk((x, 3.4, 7.05), (.12, 5.0, .18), "Kahve")
        [yk((-16.4, 1.2 + .55 * i, 7.18), (13.4, .07, .12), "Ahsap") for i in range(9)]; [masa(x, 3.4, 20, "Turuncu", False, z=4.2) for x in (-20.4, -16.4, -12.4)]; [dunite(-21.5 + 1.5 * i, -4.6, 4.2, 90) for i in range(4)]; baca(-11, -4.2, 4.2, 1.2, .2)
        for i, c in enumerate(("Kirmizi", "Turuncu", "SariAcik", "Yesil", "Mavi")): kutu((-15.8, 7.0 + .36 * (4 - i), .08 * (i + 1)), (9, .36, .16 * (i + 1)), c)
    ucyurt(-55.1, -479.4, -5.92, 6, "Gri", [("MARKET", "Yesil"), ("KIRTASİYE", "Mavi")], bag)


def kucuk_ek(x0, y0, x1, y1, h, on, arka=(), yan=()):
    """Kulelerin yanındaki tek katlı dükkân eki; x1 kuleye yaslanır."""
    P = dik(x0, y0, x1, y1); dam(P, h, h + .4, (1,)); yuvali(P[2], P[3], 0, h + .4, on, "Beyaz", "BetonKoyu", .3); yuvali(P[0], P[1], 0, h + .4, arka, "Beyaz", "BetonKoyu", .3); yuvali(P[3], P[0], 0, h + .4, yan, "Beyaz", "BetonKoyu", .3)
    for i in (0, 2, 3):
        with duvarda(P[i], P[(i + 1) % 4]) as L: yk((.04, L / 2, h - .55), (.08, L + .08, .14), "BeyazKirli"); [yk((.05, s, h / 2 - .3), (.1, .34, h - .6), "BeyazKirli") for s in ((.19, L - .19) if i == 3 else (L - .19,) if i == 2 else (.19,))]
    with duvarda(P[3], P[0]) as L: inis(L - .7, 0, h - .3); klima(0, L * .5, 2.5, 0)
    xo = (x0 + x1) / 2; dunite(xo, y0 + 1.6, h, 90, 2); dunite(xo + 1.4, y0 + 1.6, h, 90); baca(xo - 1.6, y0 + 3, h, 1.1, .18); yk((xo, y0 + 5, h + .2), (1.1, 1.1, .4), "Gri"); yuzey([(xo - .5, y0 + 4.5, h + .42), (xo + .5, y0 + 4.5, h + .42), (xo + .5, y0 + 5.5, h + .42), (xo - .5, y0 + 5.5, h + .42)], "MaviSoluk", uzak=False)


@bina("YURTK2")
def yurtk2():
    def bag():
        v = dict(gir=.35, renk="Antrasit", denizlik=False); kucuk_ek(-15.6, -6, -8.15, 6.2, 4.0, [(1.9, .3, 2.7, 2.7, "vitrin", v), (5.5, .05, 2.3, 2.95, "camkapi", v)], [(1.4, .05, 1.0, 2.3, "KAPI", dict(boya="GriOrta")), (4.6, 1.8, 2.0, .9, "parmaklik", {})], [(3.0, 1.6, 2.0, 1.0, "serit", {}), (9.4, 1.6, 2.0, 1.0, "serit", {})])
        kutu((-11.9, 6.34, 3.62), (7.2, .18, .9), "Antrasit"); yk((-11.9, 6.36, 4.1), (7.3, .24, .06), "Kirmizi"); yk((-11.9, 6.36, 3.14), (7.3, .24, .06), "Kirmizi"); yazi("EĞLENCE MERKEZİ", -11.9, 6.44, 3.62, .46, "Kirmizi", yon=90)
    ucyurt(-30.3, -484.8, -10.83, 7, "Gri", [("BERBER", "Bordo"), ("KAFE", "KahveKoyu"), ("MARKET", "Kirmizi")], bag)


@bina("YURTK3")
def yurtk3():
    def bag(): kucuk_ek(-12.1, -5.5, -8.15, 5.4, 4.0, [(1.95, .3, 2.8, 2.7, "vitrin", dict(gir=.35, renk="Antrasit", denizlik=False))], [(1.3, .05, 1.0, 2.3, "KAPI", dict(boya="GriOrta"))], [(2.6, 1.6, 1.8, 1.0, "serit", {}), (8.0, 1.6, 1.8, 1.0, "serit", {})])
    ucyurt(-10, -491.4, -19.37, 6, "Gri", [("RESTORAN", "Turuncu"), ("ECZANE", "Yesil")], bag)


# ================================================================ Karakol yolu ek yapıları
# Yalnız yakın cepheler. Kütleler, çarpışma ve tabelalar eski akslarında kalır.
def _kaplama(x, y, z, d, w, h, renk, **aci):
    kutu((x, y, z), (d, w, h), renk, uzak=False, **aci)


def _pano(x, y, z, w, h, renk):
    # Düz zemine basılan boyalı levha, +x tarafına bakar.
    a, b = y - w / 2, y + w / 2
    lo, hi = z - h / 2, z + h / 2
    yuzey([(x, a, lo), (x, b, lo), (x, b, hi), (x, a, hi)], renk, uzak=False)


def _menfez(x, y, z, w, h):
    _kaplama(x + .052, y, z, .13, w, h, "Antrasit")
    for i in range(5):
        _kaplama(x + .16, y, z + h * (.2 * i - .4), .116, w + .05, h * .082, "Metal")


def _kuafor():
    # Üst kattaki Fransız pencerelerine iki sıra metal küpeşte ve duman camı.
    for k in (3.3, 6.6):
        for i in range(-2, 3):
            y = i * 3.2
            _kaplama(12.96, y, k + .34, .47, 2.17, .135, "BeyazKirli")
            _kaplama(13.13, y, k + .79, .042, 1.94, .73, "MaviGri")
            _kaplama(13.14, y, k + 1.28, .085, 2.07, .065, "Antrasit")
            for s in (-1, 1):
                _kaplama(13.14, y + s * .976, k + .83, .072, .065, .92, "Antrasit")
                _kaplama(12.96, y + s * .976, k + 1.28, .36, .065, .06, "Antrasit")
            _kaplama(12.96, y, k + 2.76, .38, 2.12, .135, "Kiremit")
    # İki kanadın birleşimi, üst kat köşe panelleri ve giriş saçağının ışık bandı.
    for s in (-1, 1):
        _kaplama(12.89, s * 8.15, 6.62, .35, .52, 6.59, "Kiremit")
        _kaplama(4.94, s * 8.5, 6.61, 15.74, .18, .19, "BeyazKirli")
        for x in (-2.75, 12.55):
            _kaplama(x, s * 8.54, 6.65, .44, .30, 6.47, "Kiremit")
        for x in (.10, 3.30, 6.50, 9.70):
            _kaplama(x + .10, s * 8.55, 9.35, 2.48, .46, .14, "BeyazKirli")
    _kaplama(14.43, 0, 3.12, .115, 16.86, .14, "Kiremit")
    _kaplama(13.94, 0, 3.018, .111, 16.7, .075, "SariAcik")
    for x, w, z, renk in ((4.91, 15.78, 10.61, "GriKoyu"), (-7.90, 9.80, 7.45, "Kiremit")):
        for s in (-1, 1):
            _kaplama(x, s * 8.36, z, w + .29, .39, .21, renk)
            _kaplama(x + s * (w / 2 - .07), 0, z, .39, 16.34, .21, renk)
    # Arka hizmet kanadında klima hatları ve kademeli duvar payandaları.
    with yerel(-12.8, 0, 180):
        for y in (-7.75, -1.55, 4.65, 7.75):
            _kaplama(.076, y, 3.48, .212, .25, 6.82, "BejTas")
        for y in (-3.1, 3.1):
            klima(.075, y, 3.77, 0)
            _kaplama(.092, y + .81, 3.83, .092, .11, 5.83, "GriAcik")
        _kaplama(.065, 0, 3.31, .19, 16.86, .18, "Kiremit")
    _kaplama(-4.9, -8.88, 5.70, 2.02, 1.24, .129, "Antrasit")
    for i in (-1, 1):
        cubuk((-4.9 + i * .85, -8.52, 6.17), (-4.9 + i * .85, -9.4, 5.77), .034, "GriKoyu")


def _santiye(plan, kat, h, gy, cek):
    """Kaba yapı iki farklı aşamada. Çit, kolonlar ve döşemelerin çarpışması iskelet() içinde."""
    buyuk = kat == 6
    boya = "Hardal" if buyuk else "Turuncu"
    ag = "MaviOkul" if buyuk else "Yesil"
    # Alt katların bir bölümünde gazbeton ve delikli tuğla arasında boş pencere açıklıkları.
    for taraf in (1, -1):
        x = (5.5 if taraf == 1 else -4.8) if buyuk else taraf * 2.90
        aks = [taraf * y for y in gy if not (buyuk and taraf == -1 and abs(y) > 7.4)]
        aks.sort()
        with yerel(x, 0, 0 if taraf == 1 else 180):
            for i, (a, b) in enumerate(zip(aks, aks[1:])):
                y, en = (a + b) / 2, b - a - .41
                for k in range(1, 3 if buyuk else 2):
                    if (i + k + taraf) % 4 == 1:
                        continue
                    z = h * k
                    renk = "Kiremit" if buyuk else "BejTas"
                    _kaplama(-.38, y, z + .52, .215, en, 1.04, renk)
                    w = (en - min(1.62, en * .56)) / 2
                    for s in (-1, 1):
                        _kaplama(-.38, y + s * (en - w) / 2, z + 1.98, .215, w, 1.88, renk)
                    _kaplama(-.37, y, z + 2.66, .255, en - 2 * w + .02, .52, "BetonKoyu")
                    for j in range(1, 5):
                        _pano(-.264, y, z + j * .202, en - .015, .018, "Bej")
                    for j in range(4):
                        _pano(-.263, y + (-.24 if j % 2 else .24), z + .104 + j * .202,
                              .021, .18, "Bej")
            # İnce kenar koruması ve son katta sökülmemiş kalıp tahtaları.
            for k in range(kat - 2, kat + 1):
                z = k * h
                for y in aks:
                    _kaplama(-.053, y, z + .576, .082, .086, 1.16, "GriKoyu")
                for yuk in (.48, 1.02):
                    _kaplama(.015, (aks[0] + aks[-1]) / 2, z + yuk, .07,
                              aks[-1] - aks[0] + .24, .11, boya)
                _kaplama(.04, (aks[0] + aks[-1]) / 2, z - .156, .10,
                          aks[-1] - aks[0] + .48, .24, "PanelKahve")
            if taraf < 0:
                continue
            # İki göz genişliğinde cephe iskelesi. Kısmi filede kat döşemeleri görünür.
            a = aks[1 if buyuk else 2]
            w = 2.42
            for i in range(3):
                _kaplama(.955, a + i * w, (kat * h + .96) / 2, .091, .094, kat * h + .96, "Metal")
            for k in range(1, kat + 1):
                z = k * h
                _kaplama(.49, a + w, z - .12, 1.08, 2 * w + .27, .129, "AhsapAcik")
                for j in range(2):
                    y = a + j * w
                    cubuk((1.033, y, z - h), (1.033, y + w, z - .12), .034, "GriAcik")
                    cubuk((1.04, y + w, z - h), (1.04, y, z - .12), .034, "GriAcik")
                if 1 < k < kat - 1:
                    _kaplama(.888, a + w, z + 1.22, .035, 2 * w, 2.49, ag)
                    _pano(.912, a + w, z + 2.22, 2 * w, .095, "BeyazKirli")
    # Şantiye çevresi. Tahta perdenin arkasına eklenen kuşaklar açıklıkları değiştirmez.
    o = genislet(plan, 1.6)
    for a, b in zip(o, o[1:] + o[:1]):
        L = math.dist(a, b)
        if L < 1.2:
            continue
        with yerel(*ara_nokta(a, b, .5), yonu(a, b)):
            for z in (.32, 2.34):
                _kaplama(.058, 0, z, .077, L, .133, "KahveKoyu")
            _pano(.049, 0, .71, L - .07, .32, "GriKoyu")
            say = math.ceil(L / 1.1)
            for j in range(say):
                y = L * ((j + .5) / say - .5)
                yuzey([(.052, y - .31, .55), (.052, y + .01, .55),
                       (.052, y + .31, .87), (.052, y - .01, .87)], boya, uzak=False)
    # Asansör çekirdeğinde açık kat kapıları ve lento izi.
    for k in range(1, kat):
        _pano(cek[0] + cek[2] / 2 + .012, cek[1], k * h + 1.10, 1.49, 2.20, "Antrasit")
        _kaplama(cek[0] + cek[2] / 2, cek[1], k * h + 2.28, .24, 1.85, .16, "Beton")


@bina("EK2")
def ek2():
    with yerel(447.4, -469.3, 21.22):
        kc = cephe("kucuk", ara=3.1, en=1.0, boy=1.0, den=1.3); pn = cephe("ikili", ara=3.2, en=1.6, boy=1.6, den=.95); dik_c = cephe("parmaklik", ara=3.2, en=1.7, boy=2.2, den=.4)
        kutle(dik(-12.8, -8.4, -3, 8.4), 2, 3.3, cephe=kc, parapet=.9); kutle(dik(-2.98, -8.4, 12.8, 8.4), 3, 3.3, duvar="Krem", cephe=pn, zemin=cephe("vitrin", ara=3.6, en=3.1, boy=2.6, den=.3, denizlik=False), kenar={3: [None, None, pn], 1: [cephe("vitrin", ara=3.6, en=3.1, boy=2.6, den=.3, denizlik=False), dik_c, dik_c]}, parapet=.8, silme=("GriAcik", .22, .1))
        kutle(dik(-1.5, -6.6, 3.6, -1.2), 1, 2.8, taban=9.9, duvar="Krem", cephe=cephe("kucuk", ara=4, den=1.2, say=1), parapet=.3, esya=False)
        sacak(dik(-3, 8.4, 13.6, 10.2), 3.15, .2, "GriKoyu"); sacak(dik(12.8, -8.4, 14.4, 8.45), 3.15, .2, "GriKoyu"); lamel(12.98, -7.9, 12.98, -2.5, .3, 2.9, 14, .08, "Kiremit"); lamel(-2.4, 8.58, 2.6, 8.58, .3, 2.9, 14, .08, "Kiremit"); kutu((14.46, 0, 3.55), (.1, 7, .8), "Antrasit"); yazi("KUAFÖR", 14.52, 0, 3.55, .5, "Beyaz", yon=0)
        kol((-11.6, -9.2), (-5.6, -9.2), 1.0, 0, 3.3, "Metal", basamak=14)
        kutu((-4.9, -9.2, 3.2), (1.4, 1.5, .15), "Metal", kati=True); korkuluk([(-4.2, -9.95), (-5.6, -9.95)], 3.28, 1.0, "Metal"); pencere(-4.9, -8.4, 3.3, 1.0, 2.1, "kapi", 270); cubuk((-11.6, -9.7, .95), (-5.6, -9.7, 4.25), .03, "Metal")
        _kuafor()


def iskelet(plan, kat, h, gx, gy, cek, ust="Beton", tahta=True):
    """Kaba inşaat: döşemeler, kolon ızgarası, asansör kutusu, çevresinde tahta perde."""
    for k in range(1, kat + 1): plaka(plan, k * h - .28, k * h, "Beton", ust=ust if k == kat else "BetonKoyu", kati=True)
    N = [(x, y) for x in gx for y in gy if ic_mi(x, y, plan)]
    for k in range(kat): kolonlar(N, k * h, k * h + h - .28, .42, "Beton") if k else kolonlar(N, 0, h - .28, .42, "Beton")
    for k in range(kat): kutu((cek[0], cek[1], k * h + (h - .28) / 2), (cek[2], cek[3], h - .28), "BetonKoyu", kati=True)
    kutu((cek[0], cek[1], kat * h + 1.2), (cek[2], cek[3], 2.4), "Beton")
    for x, y in N: [kutu((x + a, y + b, kat * h + .4), (.03, .03, .8), "KahveKoyu", uzak=False) for a, b in ((-.12, -.12), (.12, .12))]
    if tahta:
        o = genislet(plan, 1.6)
        for a, b in zip(o, o[1:] + o[:1]):
            L = math.dist(a, b); n = max(1, round(L / 2.4)); q = yonu(a, b); kutu((*ara_nokta(a, b, .5), 1.2), (.08, L + .08, 2.4), "Ahsap", don=q, kati=True); [kutu((*ara_nokta(a, b, (i + 1) / n), 1.2), (.13, .1, 2.42), "Kahve", don=q, uzak=False) for i in range(n)]
        _santiye(plan, kat, h, gy, cek)
    return o if tahta else plan


def ic_mi(x, y, P):
    t = False
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): t ^= (b > y) != (d > y) and x < (c - a) * (y - b) / ((d - b) or 1e-9) + a
    return t


@bina("EK3")
def ek3():
    with yerel(536.9, -531.3, 25.9):
        P = [(-4.8, -7.1), (.8, -7.1), (.8, -11), (5.5, -11), (5.5, 10.5), (-1.3, 10.5), (-1.3, 7.7), (-4.8, 7.7)]
        iskelet(P, 6, 3.2, (-4.4, -.9, 5.1), (-10.6, -6.7, -1.2, 3.2, 7.3, 10.1), (1.2, 1.0, 2.6, 3.0), "Beyaz"); yazi_tabela("İNŞAAT ALANI", 7.2, 1, 1.5, 2.6, .9, 0, "SariAcik", "Siyah")


@bina("EK4")
def ek4():
    with yerel(522.4, -504.2, 26.74): iskelet(dik(-2.9, -10.2, 2.9, 10.2), 5, 3.2, (-2.5, 2.5), (-9.8, -4.9, 0, 4.9, 9.8), (0, -2.4, 2.4, 2.8)); yazi_tabela("GİRMEK YASAKTIR", 4.55, -3, 1.5, 2.6, .9, 0, "Beyaz", "Kirmizi")


def yazi_tabela(t, x, y, z, en, boy, yon, zemin, renk, harf=None):
    n = (math.cos(math.radians(yon)), math.sin(math.radians(yon))); kutu((x, y, z), (.06, en, boy), zemin, don=yon); yazi(t, x + n[0] * .04, y + n[1] * .04, z, harf or min(boy * .55, en / len(t) * 1.25), renk, yon=yon, kalin=.02)


# ================================================================ SUDEPOSU
@bina("SUDEPOSU")
def sudeposu():
    """Su depoları: kuşaklı gövde, kafesli merdiven, çatı küpeştesi, vanalı borular; pompa odası."""
    T_ = ((312.4, -606, 4.45, 3.4), (308, -618.6, 4.45, 3.4), (296.2, -621.5, 4.45, 3.4), (310.1, -632.8, 5.4, 3.8))
    for x, y, r, h in T_:
        silindir(x, y, 0, h, r, "Beyaz", n=24, kati=True); silindir(x, y, h, h + .55, r + .12, "Beyaz", n=24, r2=.3); silindir(x, y, h - .28, h - .04, r + .1, "GriAcik", n=24); silindir(x, y, 0, .35, r + .25, "Beton", n=24); silindir(x, y, h + .5, h + .95, .35, "Metal", n=8)
        K._cap_c(K._ccw([K._g(p) for p in cokgen(x, y, r, 12)]), K._z(h + .12))   # üstüne çıkılabilsin
        for z in (.34, 1.35, 2.35): silindir(x, y, z, z + .08, r + .05, "BeyazKirli", n=24, uzak=False)
        for i in range(12): a = 30 * i + 15; yk((x + (r + .03) * math.cos(math.radians(a)), y + (r + .03) * math.sin(math.radians(a)), h / 2 + .1), (.1, .16, h - .3), "BeyazKirli", don=a)
        with yerel(x, y, 90):   # merdiven ve sırt kafesi
            for q in (-.24, .24): yk((r + .3, q, h / 2 + .5), (.05, .05, h + 1.0), "Metal"); [yk((r + .16, q, z), (.3, .04, .04), "Metal") for z in (.6, 1.9, h - .2)]
            for i in range(int((h + .7) / .32)): yk((r + .3, 0, .3 + .32 * i), (.035, .48, .035), "Metal")
            for z in (2.1, 2.9, 3.7, h + .9):
                q = [(r + .3 + .62 * math.sin(math.radians(k)), -.24 * math.cos(math.radians(k)) * (1 + .5 * math.sin(math.radians(k))), z) for k in (0, 45, 90, 135, 180)]; [cubuk(u, w, .018, "Metal") for u, w in zip(q, q[1:])]
            for k in (45, 90, 135): yk((r + .3 + .62 * math.sin(math.radians(k)), -.24 * math.cos(math.radians(k)) * (1 + .5 * math.sin(math.radians(k))), h / 2 + 1.5), (.03, .03, h - 1.2), "Metal")
            K_ = yay(0, 0, r - .1, 8, 60, 4) + []; K2 = yay(0, 0, r - .1, -60, -8, 4)
            for Y_ in (K_, K2): [cubuk((*u, h + z), (*w, h + z), .022, "Metal") for z in (.55, 1.0) for u, w in zip(Y_, Y_[1:])]; [yk((*u, h + .53), (.045, .045, 1.0), "Metal") for u in Y_]
        kutu((x - r - .5, y, .5), (1.2, .22, .22), "Mavi"); silindir(x - r - 1.0, y, 0, .85, .14, "Mavi", n=8); silindir(x - r - 1.0, y, .85, .92, .2, "MaviKoyu", n=8, uzak=False); yk((x - r - .55, y, .5), (.1, .36, .36), "MaviKoyu"); yk((x - r - .1, y, .5), (.1, .4, .4), "MaviKoyu"); yk((x - r - .55, y, .85), (.05, .05, .5), "Metal"); silindir(x - r - .55, y, 1.08, 1.12, .17, "Kirmizi", n=8, uzak=False); yk((x - r - .6, y, .06), (1.5, .7, .12), "Beton")
        yk((x + .9, y + .6, h + .42), (.8, .8, .3), "GriAcik", don=20)
    with yerel(310.7, -643, 15.26):
        P = dik(-2, -3.15, 2, 3.15); dam(P, 2.9, 3.1); s_ = dict(gir=.18, renk="BeyazKirli")
        yuvali(P[0], P[1], 0, 3.1, [(2.0, 1.1, 1.1, 1.1, "parmaklik", dict(s_, klima=.7))], "Beyaz", "BetonKoyu", .3); yuvali(P[1], P[2], 0, 3.1, [(3.15, .12, 2.2, 2.2, "KAPI", dict(s_, boya="MaviOkul")), (1.0, 1.3, .8, .9, "parmaklik", s_)], "Beyaz", "BetonKoyu", .3); yuvali(P[2], P[3], 0, 3.1, (), "Beyaz", "BetonKoyu", .3); yuvali(P[3], P[0], 0, 3.1, [(3.15, 1.1, 1.1, 1.1, "parmaklik", s_)], "Beyaz", "BetonKoyu", .3)
        for k in range(4):
            with duvarda(P[k], P[(k + 1) % 4]) as L: [yk((.04, s, 1.4), (.08, .22, 2.75), "BeyazKirli") for s in (.1, L - .1)]
        with duvarda(P[2], P[3]): izgara(1.2, 1.7, 1.0, .9); dolap(2.8, .7, .9, 1.2)
        with duvarda(P[1], P[2]): aplik(3.15, 2.5); yuzey([(.09, 5.0, 1.5), (.09, 5.36, 1.5), (.09, 5.18, 1.82)], "Sari", uzak=False)
        sacak(dik(1.9, -2.6, 3.6, 2.6), 2.72, .14); kolonlar([(3.4, -2.4), (3.4, 2.4)], 0, 2.72, .14); plaka(dik(2, -2.6, 3.7, 2.6), 0, .12, "Beton", kati=True); baca(-1, 1.6, 2.9, .7, .14)


# ================================================================ NOVELDORM
def ccw(P): return P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]


# Dayanak: DAÜ yurtlar sayfasının kapak fotoğrafı (iç avlu cephesi) ve 2023-24 yurt broşüründeki havadan görüntü (cadde cephesi, çatı).
# Kat: g zemin + ara kat, üstünde güney yarıda 4, kuzey yarıda 5 balkonlu kat. Fotoğrafta görünmeyen yerler "tahmin" diye işaretli.
NV_G, NV_B, NV_K = 4.0, 7.2, 3.05; NV_H = NV_B + 4 * NV_K; NV_H2 = NV_H + NV_K; NV_BAS = -17.85   # NV_BAS: çatının bir kat yükseldiği hat


@contextmanager
def nv_yalniz(*kapali):
    """İçinde çizilen her şey yalnız öteki modele gider ("L1" kapalıysa yakına, "L0" kapalıysa uzağa)."""
    eski = {k: K._S[k] for k in kapali}
    for k in kapali: K._S[k] = K._M()
    try: yield
    finally: K._S.update(eski)


def nv_yazi(*a, **k):
    """kampus_ince'nin az üçgenli yazısı; o dosyanın kitte değiştirdiği üç işlev geri alınır."""
    if not hasattr(nv_yazi, "m"):
        import importlib.util as iu
        eski = K.klima, K._cati_esya, K._cap_c; s = iu.spec_from_file_location("kampus_ince_guney", os.path.join(os.path.dirname(os.path.abspath(__file__)), "kampus_ince.py")); nv_yazi.m = iu.module_from_spec(s); s.loader.exec_module(nv_yazi.m); K.klima, K._cati_esya, K._cap_c = eski
    nv_yazi.m.yazi(*a, **k)


def nv_cam(P, no, uzak=True):
    """Göğü yansıtan çerçevesiz cam. no: her levhaya ayrı sayı ver, yansıma levhadan levhaya hafifçe kırılsın."""
    W = [(*K._g(p[:2]), K._z(p[2])) for p in P]; u, v = lambda t: .5 + .012 + .1 * t, lambda t: .012 + .1 * t
    for M in K._hedef(uzak): M.yuz(W, "Pencere", [(u(0), v(0)), (u(1), v(0)), (u(1), v(1)), (u(0), v(1))], (min(math.dist(W[0], W[1]) / 16, 1), min(math.dist(W[1], W[2]) / 16, 1), (no * .6180) % 1, .25))


def nv_kat(a, b, og, katlar, der, uclar=(None, None), taban_c=0, pay=(0, 0)):
    """Balkonlu cephe. og: a'dan b'ye ("b" balkon, en, kapının yeri 0..1) | ("f" beyaz yanaklı delikli şerit, en) | ("d" koyu ara duvar, en).
    katlar: [(döşeme kotu, üstteki döşeme kotu, y0, y1)]. Şeritler iki kat boyunca gider, ortadaki döşemede dışarı kırılır; o döşeme şeritte kesilir.
    pay: çatı saçağının iki uçta köşeyi kapatmak için uzadığı boy. uclar: iki uçta beyaz kutu olan katların sıra numaraları (None: ucu açık, cam döner)."""
    n0 = 0; yer = []; y = 0; rnd = random.Random(int(abs(a[0] * 31 + a[1] * 17)))
    for q in og: yer.append((q[0], y, y + q[1], q[2] if len(q) > 2 else .5)); y += q[1]
    K1 = len(katlar)
    with duvarda(a, b) as L:
        kir = lambda i: i > 0 and (i - taban_c) % 2 == 1   # bu döşemede şerit dışarı kırılır mı
        for i, (z, zu, lo, hi) in enumerate(katlar):
            sus = [q for q in yer if lo - .1 <= (q[1] + q[2]) / 2 <= hi + .1]; ustu = i + 1 < K1; cati = lambda y_: not any(k > i and katlar[k][2] - .1 <= y_ <= katlar[k][3] + .1 for k in range(K1))
            # ---- arka duvar, kapı, lata derzi; korkuluk saydam cam: yalnız kenarı, ekleri ve kelepçeleri görünür (fotoğraftaki gibi)
            for t, y0, y1, k in sus:
                if t == "d": yuzey([(0, y0, z), (der - .12, y0, z), (der - .12, y0, zu - .45), (0, y0, zu - .45)], "Antrasit"); yuzey([(der - .12, y1, z), (0, y1, z), (0, y1, zu - .45), (der - .12, y1, zu - .45)], "Antrasit"); yuzey([(der - .12, y0, z), (der - .12, y1, z), (der - .12, y1, zu - .45), (der - .12, y0, zu - .45)], "GriKoyu")
                if t != "b": continue
                w = y1 - y0; e = min(1.9, w - .7); c = min(max(y0 + w * k, y0 + e / 2 + .2), y1 - e / 2 - .2); s0, s1, zt, zk = c - e / 2, c + e / 2, z + 2.3, zu - .45; O = "NovelKahve"; g = .13
                with nv_yalniz("L1"):
                    for u, v, p, q in ((y0, s0, z, zk), (s1, y1, z, zk), (s0, s1, zt, zk)): yuzey([(0, u, p), (0, v, p), (0, v, q), (0, u, q)], O)
                    for P in ([(0, s0, z), (-g, s0, z), (-g, s0, zt), (0, s0, zt)], [(-g, s1, z), (0, s1, z), (0, s1, zt), (-g, s1, zt)], [(-g, s0, zt), (-g, s1, zt), (0, s1, zt), (0, s0, zt)]): yuzey(P, "KahveKoyu")
                    with cercevesiz(i > 2): K._pencere(K._S["L0"], "balkon", [(*K._g((-g, s0)), K._z(z + .16)), (*K._g((-g, s1)), K._z(z + .16)), (*K._g((-g, s1)), K._z(zt)), (*K._g((-g, s0)), K._z(zt))], (n0 + i) % 2 == 1)
                    n = 6 if i < 4 else 5
                    for j in range(1, n):
                        zz = z + (zk - z) * j / n
                        for u, v in ((y0, y1),) if zz > zt + .03 else ((y0, s0), (s1, y1)):
                            if v - u > .35 and (zz > z + .5 or i < 2): yuzey([(.006, u, zz - .014), (.006, v, zz - .014), (.006, v, zz + .014), (.006, u, zz + .014)], "KahveKoyu")
                    m = max(1, round(w / 1.45)); x = der - .07
                    for j in range(m): u, v = y0 + .05 + (w - .1) * j / m + .012, y0 + .05 + (w - .1) * (j + 1) / m - .012; [yuzey([(x, q - .009, z + .2), (x, q + .009, z + .2), (x, q + .009, z + 1.08), (x, q - .009, z + 1.08)], "MaviSoluk") for q in (u, v)]; [yuzey([(x + .012, q - .04, p - .04), (x + .012, q + .04, p - .04), (x + .012, q + .04, p + .04), (x + .012, q - .04, p + .04)], "GriAcik") for q in (u + .22, v - .22) for p in ((z + .34, z + .92) if i < 2 else (z + .34,))]
                    yuzey([(x + .008, y0 + .05, z + 1.08), (x + .008, y1 - .05, z + 1.08), (x + .008, y1 - .05, z + 1.115), (x + .008, y0 + .05, z + 1.115)], "BuzMavi"); yuzey([(x + .008, y0 + .05, z + 1.115), (x + .008, y1 - .05, z + 1.115), (x - .02, y1 - .05, z + 1.115), (x - .02, y0 + .05, z + 1.115)], "BuzMavi")
                    yz_ = zu - .505; q = (y0 + y1) / 2; yuzey([(der * .5 + .13 * math.cos(-math.tau * j / 7), q + .13 * math.sin(-math.tau * j / 7), yz_) for j in range(7)], "GriAcik"); i < 3 and yuzey([(der * .5 + .085 * math.cos(-math.tau * j / 6), q + .085 * math.sin(-math.tau * j / 6), yz_ - .006) for j in range(6)], "SariAcik")
                with nv_yalniz("L0"):
                    yuzey([(0, y0, z), (0, y1, z), (0, y1, zk), (0, y0, zk)], O); K._pencere(K._S["L1"], "balkon", [(*K._g((.04, s0)), K._z(z + .16)), (*K._g((.04, s1)), K._z(z + .16)), (*K._g((.04, s1)), K._z(zt)), (*K._g((.04, s0)), K._z(zt))]); yuzey([(der - .06, y0 + .05, z + 1.06), (der - .06, y1 - .05, z + 1.06), (der - .06, y1 - .05, z + 1.12), (der - .06, y0 + .05, z + 1.12)], "BuzMavi")
                n0 += 1
            # ---- döşeme alınları: kırılan katta şeritler arasında kesik
            bol = [[lo if not sus else max(lo, sus[0][1]), min(hi, sus[-1][2])]]
            if kir(i):
                for t, y0, y1, _ in sus:
                    if t == "f": bol[-1][1] = y0; bol.append([y1, min(hi, sus[-1][2])])
            for u, v in bol:
                if v - u < .05: continue
                yuzey([(der, u, z - .5), (der, v, z - .5), (der, v, z + .2), (der, u, z + .2)], "Beyaz"); yuzey([(der, u, z + .2), (der, v, z + .2), (0, v, z + .2), (0, u, z + .2)], "BeyazKirli"); yuzey([(0, u, z - .5), (0, v, z - .5), (der, v, z - .5), (der, u, z - .5)], "Beyaz")
            # ---- şeritler
            for t, y0, y1, _ in sus:
                if t != "f": continue
                d0, d1 = (.36 if kir(i) else .04), (.36 if kir(i + 1) and ustu and not cati((y0 + y1) / 2) else .10 if cati((y0 + y1) / 2) else .04); p0 = z + (.06 if kir(i) else .2); p1 = zu - (.36 if d1 > .3 else .5); par = [((der + d0, p0), (der + d1, p1))] + ([((der + .36, z - .36), (der + .36, z + .06))] if kir(i) else [])
                for q, ((x0, z0), (x1, z1)) in enumerate(par):
                    k = .075; yuzey([(x0 - .03, y0 + k, z0), (x0 - .03, y1 - k, z0), (x1 - .03, y1 - k, z1), (x1 - .03, y0 + k, z1)], "GriKoyu" if q == 0 else "GriOrta"); [yuzey([(x0, u, z0), (x0, u + k, z0), (x1, u + k, z1), (x1, u, z1)], "Beyaz") for u in (y0, y1 - k)]; yuzey([(0, y0, z0), (x0, y0, z0), (x1, y0, z1), (0, y0, z1)], "Beyaz"); yuzey([(x0, y1, z0), (0, y1, z0), (0, y1, z1), (x1, y1, z1)], "Beyaz")
                    if q: continue
                    sat = 8 if i < 3 else 6; sut = 4; wi = y1 - y0 - 2 * k
                    for r in range(sat):
                        for s in range(sut):
                            if i > 2 and (r + s) % 2: continue
                            h = (r + .5 + rnd.uniform(-.22, .22)) / sat; o = y0 + k + wi * (s + .5 + (.22 if r % 2 else -.22) + rnd.uniform(-.1, .1)) / sut; rr = rnd.choice((.032, .045, .045, .062, .078)) * (1.25 if i > 2 else 1); m = 6 if rr > .06 else 4; cx, cz = x0 + (x1 - x0) * h - .022, z0 + (z1 - z0) * h
                            yuzey([(cx + (x1 - x0) / (z1 - z0) * rr * math.sin(math.tau * w / m), o + rr * math.cos(math.tau * w / m), cz + rr * math.sin(math.tau * w / m)) for w in range(m)], "Siyah", uzak=False)
            # ---- çatı bitişi: beyaz saçak, üstünde koyu metal parapet
            kes = sorted({lo, hi} | {k[2] for k in katlar[i + 1:]} | {k[3] for k in katlar[i + 1:]}); kes = [q for q in kes if lo - .01 <= q <= hi + .01]
            for u, v in zip(kes, kes[1:]):
                if v - u > .1 and cati((u + v) / 2): nv_sacak(u - pay[0] * (u == lo), v + pay[1] * (v == hi), zu, der)
            # ---- uçlar: beyaz kutu ya da dönen cam
            for uc, y, s in ((uclar[0], 0, -1), (uclar[1], L, 1)):
                if not lo - .1 <= y <= hi + .1 or uc is None: continue
                if i in uc:
                    P = [(0, y, z - .5), (der, y, z - .5), (der, y, zu + .2), (0, y, zu + .2)]; yuzey(P if s < 0 else P[::-1], "Beyaz"); y_ = y - s * .26; P = [(0, y_, z + .2), (der, y_, z + .2), (der, y_, zu - .5), (0, y_, zu - .5)]; yuzey(P if s > 0 else P[::-1], "Beyaz"); P = [(der + .004, y, z + .2), (der + .004, y_, z + .2), (der + .004, y_, zu - .5), (der + .004, y, zu - .5)]; yuzey(P if s < 0 else P[::-1], "Beyaz")
                else: [yuzey(q if s < 0 else q[::-1], r, uzak=False) for q, r in (([(.05, y - s * .07, z + 1.08), (der - .06, y - s * .07, z + 1.08), (der - .06, y - s * .07, z + 1.115), (.05, y - s * .07, z + 1.115)], "BuzMavi"), ([(der - .078, y - s * .07, z + .2), (der - .06, y - s * .07, z + .2), (der - .06, y - s * .07, z + 1.08), (der - .078, y - s * .07, z + 1.08)], "MaviSoluk"), ([(.3, y - s * .069, z + .3), (.38, y - s * .069, z + .3), (.38, y - s * .069, z + .38), (.3, y - s * .069, z + .38)], "GriAcik"))]
                P = [(0, y, z - .5), (der, y, z - .5), (der, y, z + .2), (0, y, z + .2)]; i in uc or yuzey(P if s < 0 else P[::-1], "Beyaz")


def nv_sacak(u, v, z, der, uc=(0, 0)):
    """duvarda içinde: balkonların üstünü örten beyaz saçak ve koyu metal parapet."""
    a, b = der + .12, der + .18; yuzey([(a, u, z - .5), (a, v, z - .5), (a, v, z + .12), (a, u, z + .12)], "Beyaz"); yuzey([(0, u, z - .5), (0, v, z - .5), (a, v, z - .5), (a, u, z - .5)], "Beyaz"); yuzey([(a, u, z + .12), (a, v, z + .12), (b, v, z + .12), (b, u, z + .12)][::-1], "Antrasit")
    yuzey([(b, u, z + .12), (b, v, z + .12), (b, v, z + 1.05), (b, u, z + 1.05)], "Antrasit"); yuzey([(b, u, z + 1.05), (b, v, z + 1.05), (-.25, v, z + 1.05), (-.25, u, z + 1.05)], "GriKoyu"); yuzey([(-.25, v, z), (-.25, u, z), (-.25, u, z + 1.05), (-.25, v, z + 1.05)], "BeyazKirli")
    with nv_yalniz("L1"):
        n = max(1, round((v - u) / 2.4))
        for i in range(1, n): y = u + (v - u) * i / n; yuzey([(b + .004, y - .012, z + .14), (b + .004, y + .012, z + .14), (b + .004, y + .012, z + 1.03), (b + .004, y - .012, z + 1.03)], "Siyah")


def nv_siding(a, b, z0, z1, uzak=True, ara=.5, renk="NovelKahve"):
    """Düz ahşap görünümlü kaplama ve yatay derzleri."""
    with duvarda(a, b) as L:
        yuzey([(0, 0, z0), (0, L, z0), (0, L, z1), (0, 0, z1)], renk, uzak=uzak)
        for i in range(1, round((z1 - z0) / ara)): z = z0 + (z1 - z0) * i / round((z1 - z0) / ara); yuzey([(.006, 0, z - .015), (.006, L, z - .015), (.006, L, z + .015), (.006, 0, z + .015)], "KahveKoyu", uzak=False)


def nv_duvar_c(P, z0, z1, kapak=True, acik=()):
    """Çarpışma: planı çevreleyen duvarlar ve üst yüz."""
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        if i not in acik: K._S["C"].yuz([(*K._g(a), K._z(z0)), (*K._g(b), K._z(z0)), (*K._g(b), K._z(z1)), (*K._g(a), K._z(z1))], "c", None)
    if kapak: nv_kapak_c(P, z1)


def nv_kapak_c(P, z):
    """Yatay çarpışma yüzü, iki yöne de: kitinki tek yönlü, alttan zıplayan oyuncu kata giriyor."""
    for t in tessellate_polygon([[V3((*K._g(p), 0)) for p in P]]):
        q = [K._g(P[i]) for i in t]; s = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
        if abs(s) > 1e-9: q = q if s > 0 else q[::-1]; K._S["C"].yuz([(*p, K._z(z)) for p in q], "c", None); K._S["C"].yuz([(*p, K._z(z) - .012) for p in q[::-1]], "c", None)


def nv_gunes(x, y, z, n, don=0):
    """Çatıda sıra hâlinde eğik kolektörler: n panel, ayakları."""
    with yerel(x, y, don, z):
        L = 1.06 * n; kalin([(-L / 2, -.62, .18), (L / 2, -.62, .18), (L / 2, .55, 1.05), (-L / 2, .55, 1.05)], (0, .04, -.06), "Lacivert", uzak=False)
        for i in range(n + 1): u = -L / 2 + 1.06 * i; yuzey([(u - .02, -.632, .196), (u + .02, -.632, .196), (u + .02, .538, 1.066), (u - .02, .538, 1.066)], "GriAcik", uzak=False)
        for i in range(0, n + 1, 2): u = min(max(-L / 2 + 1.06 * i, -L / 2 + .06), L / 2 - .06); yk((u, .56, .5), (.05, .05, 1.0), "Metal"); yk((u, -.02, .04), (.05, 1.2, .08), "Metal")
        with nv_yalniz("L0"): yuzey([(-L / 2, -.62, .18), (L / 2, -.62, .18), (L / 2, .55, 1.05), (-L / 2, .55, 1.05)], "Lacivert", cift=True)


@bina("NOVELDORM")
def noveldorm():
    with yerel(561.1, -505, 28.82):  # +x cadde (doğu), kuzey ucu yuvarlak köşe
        g, B, h, H, H2 = NV_G, NV_B, NV_K, NV_H, NV_H2; O = "NovelKahve"; BS = NV_BAS
        Y = [tuple((1 - t) ** 2 * np.array((8.8, 6.3)) + 2 * t * (1 - t) * np.array((8, 25)) + t * t * np.array((-13.7, 24.4))) for t in np.linspace(0, 1, 13)]   # kuzey ucundaki yuvarlak cam cephe
        KZ = [(-13.7, 2.4), (-13.7, -4.4), (-9.2, -4.4), (-9.2, -7.4), (-2.5, -7.4), (-2.45, BS), (11.4, BS), (11.4, 6.5), (8.8, 6.3)]; GY = [(-2.45, BS), (-2.4, -42.1), (11.4, -42.1), (11.4, BS)]
        ZE = [(-13.7, -4.4), (-9.2, -4.4), (-9.2, -7.4), (-2.5, -7.4), (-2.4, -42.1), (9.8, -42.1), (9.8, 5.2), (6.8, 5.6), (2.8, 16.8), (0, 19.2), (-3.8, 21.4), (-13.7, 22.4)]
        # ---- çarpışma
        nv_duvar_c(ZE, 0, B, kapak=False); nv_duvar_c(GY, B - .4, H + 1.05, kapak=False, acik=(3,)); nv_duvar_c(KZ + Y[1:], B - .4, H2 + 1.05, kapak=False)
        for P, z in ((GY, H), (KZ + Y[1:], H2), (KZ + Y[1:], B - .4), (GY, B - .4)): nv_kapak_c(P, z)
        for a, b, d in (((11.4, -42.1), (11.4, 6.5), 1.25), ((-2.5, -7.4), (-2.4, -42.1), 1.35)):   # balkon döşemelerinin altı: tırmanınca içeri girilmesin
            with duvarda(a, b) as L: carpisma_kutu((d / 2, L / 2, B - .15), (d, L, .7))
        # ---- balkonlu cepheler
        ust = [B + k * h for k in range(5)]; D4 = [(z, z + h) for z in ust]
        dogu = [("b", 3.5, .62)] + [q for i in range(5) for q in (("f", 1.1), ("b", 3.35, .32), ("d", .25), ("b", 3.35, .68))] + [("f", 1.1), ("b", 3.5, .38)]; top = sum(q[1] for q in dogu); dogu = [(q[0], q[1] * 48.6 / top, *q[2:]) for q in dogu]
        nv_kat((11.4, -42.1), (11.4, 6.5), dogu, [(z, zu, 0 if i < 4 else BS + 42.1, 48.6) for i, (z, zu) in enumerate(D4)], 1.25, uclar=({1, 3}, None), pay=(.28, .2))
        bati = [("b", 2.95, .60), ("d", .25), ("b", 2.85, .45), ("f", 1.1), ("b", 3.1, .5), ("d", .3), ("b", 3.4, .55), ("f", 1.1), ("b", 8.2, .56), ("f", 1.1), ("b", 10.35, .24)]
        BK = [(g, B)] + D4; nv_kat((-2.5, -7.4), (-2.4, -42.1), bati, [(z, zu, 0, 34.7 if i < 5 else -7.4 - BS) for i, (z, zu) in enumerate(BK)], 1.35, uclar=(None, {2, 4}), taban_c=1, pay=(0, .28))
        nv_kat((-9.2, -7.4), (-3.85, -7.4), [("b", 2.25, .6), ("f", .95), ("b", 2.15, .45)], [(z, zu, 0, 5.35) for z, zu in BK], 1.35, uclar=({2, 4}, None), taban_c=1, pay=(.06, 0))
        nv_siding((-3.85, -7.4), (-2.5, -7.4), g - .5, H2 - .4); kutu((-2.75, -7.65, (g + H2) / 2 - .2), (.5, .5, H2 - g - .6), "Antrasit")   # iç köşedeki koyu dikme
        # köşe kutularının batıya dönen beyaz yüzleri, aralarda ahşap kaplama
        nv_siding((-9.2, -4.4), (-9.2, -7.4), g - .5, H2 - .4)
        for i in (2, 4): z, zu = BK[i]; plaka(dik(-9.52, -8.76, -9.2, -5.7), z - .5, zu + .2, "Beyaz")
        with duvarda((-9.2, -4.4), (-9.2, -8.93)) as L: nv_sacak(0, L, H2, -.12)
        # çatının yükseldiği yerdeki alın duvarı, saçak dönüşü
        nv_siding((-3.8, BS), (12.65, BS), H + .1, H2 - .4)
        with duvarda((-4.03, BS), (12.83, BS)) as L: nv_sacak(0, L, H2, .1)
        # ---- güney ucu: ahşap kaplama, beyaz döşeme bantları, kaçış kapıları
        nv_siding((-2.4, -42.1), (11.4, -42.1), B - .5, H - .4)
        for z in ust[:4]: kutu((4.5, -42.2, z - .15), (13.8, .3, .7), "Beyaz")
        with duvarda((-3.93, -42.1), (12.83, -42.1)) as L: nv_sacak(0, L, H, .1)
        for z in ust[:4]: pencere(1.2, -42.1, z + 1.0, 1.1, 1.3, "ikili", 270)
        # ---- kuzeydoğu dönüşü ve yuvarlak cam giydirme
        nv_siding((11.4, 6.5), (8.8, 6.3), B - .4, H2 - .4)
        with duvarda((12.83, 6.51), (8.8, 6.3)) as L: nv_sacak(0, L, H2, .02)
        tz = H2 + .25; bz = B - .3; sat = 11
        for i, (a, b) in enumerate(zip(Y, Y[1:])):
            with duvarda(a, b) as L:
                with nv_yalniz("L1"):
                    for k in range(sat):
                        z0, z1 = bz + (tz - bz) * k / sat, bz + (tz - bz) * (k + 1) / sat; [nv_cam([(0, L * j / 2, z0), (0, L * (j + 1) / 2, z0), (0, L * (j + 1) / 2, z1), (0, L * j / 2, z1)], i * 23 + k * 5 + j) for j in (0, 1)]
                        if k: yuzey([(.05, 0, z0 - .03), (.05, L, z0 - .03), (.05, L, z0 + .03), (.05, 0, z0 + .03)], "GriKoyu"); k % 2 and yuzey([(.05, 0, z0 + .03), (.05, L, z0 + .03), (0, L, z0 + .03), (0, 0, z0 + .03)], "GriKoyu")
                    for y in (0, L / 2): [yuzey(P, "Antrasit" if y else "GriKoyu") for P in ([(.1, y - .035, bz), (.1, y + .035, bz), (.1, y + .035, tz), (.1, y - .035, tz)], [(0, y - .035, bz), (.1, y - .035, bz), (.1, y - .035, tz), (0, y - .035, tz)], [(.1, y + .035, bz), (0, y + .035, bz), (0, y + .035, tz), (.1, y + .035, tz)])]
                with nv_yalniz("L0"): [nv_cam([(0, 0, bz + (tz - bz) * k / 3), (0, L, bz + (tz - bz) * k / 3), (0, L, bz + (tz - bz) * (k + 1) / 3), (0, 0, bz + (tz - bz) * (k + 1) / 3)], i * 23 + k) for k in range(3)]; [yuzey([(.04, 0, z - .06), (.04, L, z - .06), (.04, L, z + .06), (.04, 0, z + .06)], "GriKoyu") for z in (bz + (tz - bz) / 3, bz + (tz - bz) * 2 / 3)]
                yuzey([(.16, -.02, tz), (.16, L + .02, tz), (.16, L + .02, tz + 1.15), (.16, -.02, tz + 1.15)], "GriOrta"); yuzey([(.16, -.02, tz + 1.15), (.16, L + .02, tz + 1.15), (-.25, L, tz + 1.15), (-.25, 0, tz + 1.15)], "GriAcik"); yuzey([(0, 0, tz), (0, L, tz), (.16, L + .02, tz), (.16, -.02, tz)], "GriKoyu"); yuzey([(-.25, L, H2), (-.25, 0, H2), (-.25, 0, tz + 1.15), (-.25, L, tz + 1.15)], "BeyazKirli", uzak=False)
                yuzey([(.12, -.02, bz - .55), (.12, L + .02, bz - .55), (.12, L + .02, bz), (.12, -.02, bz)], "GriAcik"); yuzey([(.12, -.02, bz), (.12, L + .02, bz), (0, L, bz), (0, 0, bz)], "GriAcik")
        for (x, y), q in ((Y[0], yonu(Y[0], Y[1])), (Y[12], yonu(Y[11], Y[12]))): kutu((x, y, (B + tz + .6) / 2), (.9, .45, tz + 1.4 - B + .5), "Beyaz", don=q)
        # dikey tabela: beyaz çerçeve, koyu zemin, üstünde bina simgesi (havadan görüntü)
        with yerel(*ara_nokta(Y[5], Y[6], .5), yonu(Y[5], Y[6])):
            z0, z1 = B - .5, H2 + 2.3; kutu((.20, 0, (z0 + z1) / 2), (.42, 1.3, z1 - z0), "MaviKoyu"); [kutu((.26, s * .74, (z0 + z1) / 2), (.60, .18, z1 - z0 + .1), "Beyaz") for s in (-1, 1)]; kutu((.26, 0, z1 + .08), (.60, 1.66, .16), "Beyaz")
            for i in range(5): yk((.42, 0, z1 - .42 - .17 * i), (.04, .5 + .13 * i, .08), "Beyaz")
            for i, c in enumerate("NOVEL CENTRE POINT"): c != " " and nv_yazi(c, .425, 0, z1 - 1.75 - .87 * i, .62, "Beyaz", yon=0, kalin=0)
        # ---- batı: koyu metal kule, cam şerit, delikli beyaz perde
        kx, ky0, ky1, kt = -14.3, -4.4, 2.4, H2 + 2.5; P = dik(kx, ky0, -9.2, ky1); nv_duvar_c(P, 0, kt)
        for a, b in ((P[0], P[1]), (P[1], P[2]), (P[2], P[3])):
            with duvarda(a, b) as L: yuzey([(0, 0, 0 if a == P[0] else H2), (0, L, 0 if a == P[0] else H2), (0, L, kt), (0, 0, kt)], "Antrasit"); a == P[0] and [yuzey([(.004, 0, z - .012), (.004, L, z - .012), (.004, L, z + .012), (.004, 0, z + .012)], "Siyah", uzak=False) for z in np.arange(2.4, kt, 2.4)]
        plaka(dik(kx - .05, ky0 - .05, -9.15, ky1 + .05), kt, kt + .14, "GriKoyu", ust="DuzCati")
        with duvarda((kx, ky1), (kx, ky0)) as L:   # y: kuzeyden güneye 0..6,8
            for u, v, r in ((0, .3, "Antrasit"), (5.95, L, "Antrasit")): yuzey([(0, u, 0), (0, v, 0), (0, v, kt), (0, u, kt)], r)
            yuzey([(.0, .3, kt - 1.0), (.0, 5.95, kt - 1.0), (0, 5.95, kt), (0, .3, kt)], "Antrasit"); yuzey([(0, 4.45, 0), (0, 5.95, 0), (0, 5.95, 3.2), (0, 4.45, 3.2)], "Antrasit")
            n = 13
            for k in range(n): z0, z1 = 3.2 + (kt - 4.2) * k / n, 3.2 + (kt - 4.2) * (k + 1) / n; nv_cam([(-.16, 4.45, z0), (-.16, 5.95, z0), (-.16, 5.95, z1), (-.16, 4.45, z1)], 300 + k * 3, uzak=False); yuzey([(-.10, 4.45, z0 - .025), (-.10, 5.95, z0 - .025), (-.10, 5.95, z0 + .025), (-.10, 4.45, z0 + .025)], "GriKoyu", uzak=False)
            with nv_yalniz("L0"): nv_cam([(.0, 4.45, 3.2), (.0, 5.95, 3.2), (.0, 5.95, kt - 1), (.0, 4.45, kt - 1)], 300)
            for q in (4.45, 5.95): yuzey([(0, q, 3.2), (-.17, q, 3.2), (-.17, q, kt - 1), (0, q, kt - 1)], "GriKoyu", uzak=False, cift=True)
            yuzey([(-.17, 4.45, 3.2), (0, 4.45, 3.2), (0, 5.95, 3.2), (-.17, 5.95, 3.2)], "GriKoyu", uzak=False, cift=True); yuzey([(-.16, 4.45, kt - 1), (-.16, 5.95, kt - 1), (0, 5.95, kt - 1), (0, 4.45, kt - 1)][::-1], "GriKoyu", uzak=False)
            kalin([(.12, .3, 2.9), (.12, 4.4, 2.9), (.12, 4.4, kt - 1.05), (.12, .3, kt - 1.05)], (-.1, 0, 0), "Beyaz"); yuzey([(0, .3, 0), (0, 4.45, 0), (0, 4.45, 2.9), (0, .3, 2.9)], "BeyazKirli"); rn = random.Random(5); sat_ = 40
            for r in range(sat_):   # perdenin küçük delikleri: aşağıda sık, yukarıda seyrek ve iri
                z = 3.2 + (kt - 4.5) * (r + .5) / sat_
                for s in range(9):
                    if z > 13 and (s + r) % 2: continue
                    y_, zz, q = .52 + 3.66 * (s + .5 + (.25 if r % 2 else -.25)) / 9 + rn.uniform(-.07, .07), z + rn.uniform(-.1, .1), rn.choice((.045, .06, .075)) * (1.3 if z > 13 else 1); yuzey([(.13, y_ - q, zz), (.13, y_, zz - q), (.13, y_ + q, zz), (.13, y_, zz + q)], "GriKoyu", uzak=False)
        # kuzeybatı yüzü: kapak fotoğrafının sol kenarında ahşap kaplama ve katlar arası beyaz kutular görünür; pencere yerleri tahmin
        nv_siding((-13.7, 24.2), (-13.7, 2.4), B - .4, tz + .1)
        with duvarda((-13.7, 24.2), (-13.7, 2.4)) as L:
            for i, z in enumerate(ust):
                for j in range(5):
                    y = 2.4 + 4.25 * j
                    if (i + j) % 2 == 0: Q = [(.36, y - 1.35, z + .1), (.36, y + 1.35, z + .1), (.36, y + 1.35, z + 2.6), (.36, y - 1.35, z + 2.6)]; kalin(Q, (-.36, 0, 0), "Beyaz", uzak=False)
                    if (i + j) % 2 == 0:
                        with nv_yalniz("L0"): yuzey(Q, "Beyaz")
                    with cercevesiz(i > 1): pencere(.37 if (i + j) % 2 == 0 else 0, y, z + .75, 1.7, 1.45, "ikili", 0, "Antrasit" if (i + j) % 2 == 0 else "KahveKoyu")
            yuzey([(.05, 0, B - .9), (.05, L, B - .9), (.05, L, B - .38), (.05, 0, B - .38)], "GriAcik"); yuzey([(.12, 0, tz + .05), (.12, L, tz + .05), (.12, L, tz + 1.15), (.12, 0, tz + 1.15)], "GriOrta"); yuzey([(.12, 0, tz + 1.15), (.12, L, tz + 1.15), (-.25, L, tz + 1.15), (-.25, 0, tz + 1.15)], "GriAcik"); yuzey([(-.25, L, H2), (-.25, 0, H2), (-.25, 0, tz + 1.15), (-.25, L, tz + 1.15)], "BeyazKirli", uzak=False); inis(L - .4, .3, B - .9, r=.05)
        # ---- caddedeki çarşı: taş ayaklar, dükkân camları, tabelalar, ara kat
        nv_carsi(g, B)
        # ---- yuvarlak ucun altı: iki kat cam, kavisli saçak, yurt girişi
        nv_uc(Y, g, B)
        # ---- avlu tarafı zemin katı: sıva, kapı ve pencereler (tahmin)
        for a, b, D in (((-2.5, -7.4), (-2.4, -42.1), [(2.6, 1.2, 1.6, 1.4, "ikili", dict(klima=True)), (6.6, 1.2, 1.6, 1.4, "ikili")] + [(10.2, .12, 1.1, 2.2, "KAPI", dict(boya="GriOrta"))] + [(13.6 + 3.9 * i, 1.2, 1.6, 1.4, "ikili", dict(klima=i % 2 == 0)) for i in range(4)] + [(29.0, .1, 2.2, 2.5, "KEPENK", dict(boya="GriAcik")), (32.4, 1.2, 1.2, 1.2, "parmaklik")]),
                        ((-9.2, -7.4), (-2.5, -7.4), [(1.8, 1.2, 1.6, 1.4, "ikili"), (4.9, .12, 1.4, 2.3, "camkapi")]), ((-9.2, -4.4), (-9.2, -7.4), ()), ((-13.7, 22.4), (-13.7, 2.4), [(2.5 + 3.8 * i, z, 1.6, 1.4, "ikili") for i in range(5) for z in (1.1, 4.6)]), ((-2.4, -42.1), (9.8, -42.1), [(2.2, .12, 1.1, 2.2, "KAPI", dict(boya="GriOrta")), (6.2, 1.2, 1.6, 1.4, "ikili")])):
            yuvali(a, b, 0, g - .5 if b[1] < -20 and a[0] < -2.45 or a[0] == -9.2 else B - .4, D, "Beyaz", "BetonKoyu", .45, kati=False)
        yuzey([(-2.4, -42.1, B - .4), (9.8, -42.1, B - .4), (9.8, -42.1, B - .5), (-2.4, -42.1, B - .5)], "Beyaz", uzak=False)
        # ---- çatılar: kuzeyde kolektör sıraları ve asansör evi, güneyde menfezler
        for P, z in ((GY, H), (KZ + Y[1:], H2)): yuzey([(x, y, z) for x, y in P], "DuzCati")
        for i in range(5): nv_gunes(4.2, -15.6 + 3.0 * i, H2, 9 if i < 4 else 7)
        for i in range(3): nv_gunes(-4.5 - 1.6 * i, 11.0 + 3.2 * i, H2, 7 - i)
        cati_hol(-8.4, -3.0, -3.0, 2.2, H2, 2.9); kutle(dik(-3.0, -1.6, .4, 2.2), 1, 2.1, taban=H2, duvar="Beyaz", cephe=None, parapet=.02, esya=False)
        for x, y in ((1, -21.5), (7.8, -23), (4.6, -27), (.8, -31.5), (7.6, -33.6), (4.0, -38)): baca(x, y, H, .55, .2)
        for x, y in ((9.2, -38.5), (9.2, -37.2), (9.2, -35.9)): dunite(x, y, H, 180)
        for x, y in ((-6.6, 5.0), (-4.6, 5.0)): su_varil(x, y, H2, .7, 1.5)
        canak(9.2, -20.2, H); anten(-5.4, -.4, H2 + 2.9, 2.6)
        # ---- güney ucundaki çelik kaçış merdiveni
        for k in range(5):
            z0, dz = (0, B / 2) if k == 0 else (B + (k - 1) * h, h / 2)
            kol((8.2, -43.1), (3.6, -43.1), 1.0, z0, z0 + dz, "Metal"); kutu((2.9, -43.7, z0 + dz - .08), (1.4, 2.4, .14), "Metal", kati=True); kol((3.6, -44.3), (8.2, -44.3), 1.0, z0 + dz, z0 + 2 * dz, "Metal")
            if k < 4: kutu((8.9, -43.7, z0 + 2 * dz - .08), (1.4, 2.4, .14), "Metal", kati=True); pencere(8.9, -42.13, z0 + 2 * dz, 1.0, 2.1, "kapi", 270); yk((9.55, -43.7, z0 + 2 * dz + .98), (.04, 2.3, .04), "Antrasit"); [yk((9.55, -44.8 + .55 * i, z0 + 2 * dz + .5), (.03, .03, .96), "Antrasit") for i in range(5)]
            for a, b, y in (((8.2, z0), (3.6, z0 + dz), -42.62), ((3.6, z0 + dz), (8.2, z0 + 2 * dz), -44.78)): [cubuk((a[0], y, a[1] + q), (b[0], y, b[1] + q), .02, "Antrasit") for q in (.55, 1.0)]
        kolonlar([(2.3, -44.8), (9.5, -44.8), (2.3, -42.5), (9.5, -42.5)], 0, H + 1.6, .14, "Antrasit")
        kutle(dik(8.8, 29.2, 11.2, 31.6), 1, 2.5, duvar="Yesil", cephe=None, kenar={}, parapet=.15, esya=False); kutu((10, 29.14, 1.25), (1.9, .06, 2.0), "Beyaz"); kutu((10, 31.66, 1.25), (1.9, .06, 2.0), "Beyaz"); yazi("ATM", 10, 31.72, 1.8, .5, "Yesil", yon=90); kutu((10, 31.7, 1.0), (.8, .06, .6), "Siyah", uzak=False)   # köşedeki bankamatik


def nv_carsi(g, B):
    """Cadde boyundaki iki katlı dükkân cephesi. Dükkân adları tahmin: havadan görüntüde yalnız tabela şeritleri okunuyor."""
    x0, y0, y1 = 9.8, -42.1, 5.2; ayak = [-42.1 + 4.05 * (2 * i + 1) for i in range(6)]; SK = [("KAFETERYA", "KahveKoyu"), ("MARKET", "Kirmizi"), ("KUAFÖR", "Antrasit"), ("FOTOKOPİ", "MaviOkul"), ("KIRTASİYE", "Mavi"), ("ÇAMAŞIRHANE", "Turkuaz")]
    with duvarda((x0, y0), (x0, y1)) as L:
        n = 23; w = L / n
        with nv_yalniz("L1"):
            for i in range(n):
                u, v = i * w + .07, (i + 1) * w - .07; kapi = i % 4 == 1
                K._pencere(K._S["L0"], "camkapi" if kapi else "vitrin", [(*K._g((.02, u)), K._z(.1 if kapi else .5)), (*K._g((.02, v)), K._z(.1 if kapi else .5)), (*K._g((.02, v)), K._z(3.05)), (*K._g((.02, u)), K._z(3.05))])
                if not kapi: yuzey([(.05, u, .08), (.05, v, .08), (.05, v, .5), (.05, u, .5)], "GriKoyu")
                with cercevesiz(): K._pencere(K._S["L0"], "camduvar", [(*K._g((.02, u)), K._z(g + .55)), (*K._g((.02, v)), K._z(g + .55)), (*K._g((.02, v)), K._z(B - .75)), (*K._g((.02, u)), K._z(B - .75))])
            for i in range(n + 1): y = min(max(i * w, .07), L - .07); [yuzey(P, "Antrasit") for P in ([(.12, y - .07, .08), (.12, y + .07, .08), (.12, y + .07, B - .5), (.12, y - .07, B - .5)], [(0, y - .07, .08), (.12, y - .07, .08), (.12, y - .07, B - .5), (0, y - .07, B - .5)], [(.12, y + .07, .08), (0, y + .07, .08), (0, y + .07, B - .5), (.12, y + .07, B - .5)])]
            yuzey([(.03, 0, B - .75), (.03, L, B - .75), (.03, L, B - .4), (.03, 0, B - .4)], "Ahsap"); yuzey([(.03, 0, g), (.03, L, g), (.03, L, g + .55), (.03, 0, g + .55)], "Ahsap"); yuzey([(.03, 0, 3.05), (.03, L, 3.05), (.03, L, g), (.03, 0, g)], "Antrasit")
            for i in range(12): y = 2.0 + 4.05 * i; yuzey([(1.6 + .1 * math.cos(-math.tau * j / 7), y + .1 * math.sin(-math.tau * j / 7), B - .505) for j in range(7)], "SariAcik"); yuzey([(1.5 + .09 * math.cos(-math.tau * j / 6), y + .09 * math.sin(-math.tau * j / 6), g - .055) for j in range(6)], "SariAcik")
        with nv_yalniz("L0"):
            for i in range(6): u, v = L * i / 6 + .3, L * (i + 1) / 6 - .3; [K._pencere(K._S["L1"], "camduvar", [(*K._g((.04, u)), K._z(p)), (*K._g((.04, v)), K._z(p)), (*K._g((.04, v)), K._z(q)), (*K._g((.04, u)), K._z(q))]) for p, q in ((.3, 3.05), (g + .55, B - .75))]
            yuzey([(0, 0, 0), (0, L, 0), (0, L, B - .4), (0, 0, B - .4)], "Antrasit")
        # ara kat döşemesi ve saçak: önde koyu çelik alın, cam korkuluk
        plaka(dik(0, 0, 2.95, L), g - .05, g + .16, "Antrasit", ust="GriOrta", kati=True); plaka(dik(2.95, 0, 3.1, L), g - .14, g + .24, "GriKoyu")
        with nv_yalniz("L1"):
            for i in range(24): u, v = L * i / 24 + .03, L * (i + 1) / 24 - .03; nv_cam([(2.5, u, g + .22), (2.5, v, g + .22), (2.5, v, g + 1.08), (2.5, u, g + 1.08)], 400 + i)
            yuzey([(2.51, 0, g + 1.08), (2.51, L, g + 1.08), (2.51, L, g + 1.12), (2.51, 0, g + 1.12)], "BuzMavi")
        for i, (t, r) in enumerate(SK):   # tabelalar
            y = 4.05 * (2 * i + 1) + (4.05 if i < 5 else 1.4); wd = 5.4 if i < 5 else 2.6; kutu((3.16, y, g + .05), (.12, wd, .74), r); yuzey([(3.225, y - wd / 2 + .08, g - .27), (3.225, y + wd / 2 - .08, g - .27), (3.225, y + wd / 2 - .08, g - .24), (3.225, y - wd / 2 + .08, g - .24)], "Beyaz", uzak=False); nv_yazi(t, 3.225, y, g + .06, .42 if i < 5 else .27, "Beyaz", yon=0, kalin=0)
    yuzey([(9.8, y0, B - .5), (9.8, y1 + 1.3, B - .5), (11.4, y1 + 1.3, B - .5), (11.4, y0, B - .5)], "BeyazKirli")   # kolonlu geçidin tavanı
    for y in ayak:   # iki kat yüksek taş kaplı ayaklar, köşeli başlık
        kutu((11.7, y, (B - .5) / 2), (.85, .85, B - .5), "TasKaplama", kati=True); yk((11.7, y, .12), (.97, .97, .24), "BetonKoyu"); yk((11.7, y, g - .32), (.95, .95, .3), "Antrasit")
    for y in [q + 4.05 for q in ayak[:-1]]: yk((11.7, y, (B - .5) / 2), (.22, .22, B - .5), "Antrasit"); carpisma_kutu((11.7, y, (B - .5) / 2), (.22, .22, B - .5))
    kalin([(12.3, -41.75, 0), (13.0, -41.75, 0), (12.65, -41.75, B - .5), (11.7, -41.75, B - .5)][::1], (0, .5, 0), "Antrasit", kati=True)   # güneydoğu köşesindeki eğik koyu ayak
    for x, y in ((14.6, -39.4), (14.9, -36.6)): masa(x, y, 20, "Pembe", True)


def nv_uc(Y, g, B):
    """Yuvarlak cam ucun altındaki iki kat cam ve kavisli saçak; yurdun girişi burada (tahmin)."""
    Qn = [(9.8, 5.2), (6.8, 5.6), (2.8, 16.8), (0, 19.2), (-3.8, 21.4), (-13.7, 22.4)]; no = 0
    for a, b in zip(Qn, Qn[1:]):
        with duvarda(a, b) as L:
            n = max(1, round(L / 2.0)); w = L / n
            for j in range(n):
                kap = b == (2.8, 16.8) and j in (2, 3); q = lambda u, z: (*K._g((.02, u)), K._z(z)); u, v = j * w + .05, (j + 1) * w - .05
                with nv_yalniz("L1"):
                    with cercevesiz(not kap): K._pencere(K._S["L0"], "camkapi" if kap else "vitrin", [q(u, .12), q(v, .12), q(v, 3.0 if kap else 3.5), q(u, 3.0 if kap else 3.5)]); K._pencere(K._S["L0"], "camduvar", [q(u, g + .3), q(v, g + .3), q(v, B - .5), q(u, B - .5)])
                    y = j * w
                    for t0, t1 in ((0, 3.0), (g + .3, B - .4)) if b == (2.8, 16.8) and j in (2, 3, 4) else ((0, B - .4),): [yuzey(P, "Antrasit") for P in ([(.12, y - .06, t0), (.12, y + .06, t0), (.12, y + .06, t1), (.12, y - .06, t1)], [(0, y - .06, t0), (.12, y - .06, t0), (.12, y - .06, t1), (0, y - .06, t1)], [(.12, y + .06, t0), (0, y + .06, t0), (0, y + .06, t1), (.12, y + .06, t1)])]
                    kap and yuzey([(.14, j * w - .06, 3.0), (.14, (j + 1) * w + .06, 3.0), (.14, (j + 1) * w + .06, g + .3), (.14, j * w - .06, g + .3)], "Antrasit")
                    yuzey([(.05, j * w, 2.0), (.05, (j + 1) * w, 2.0), (.05, (j + 1) * w, 2.06), (.05, j * w, 2.06)], "Antrasit") if not kap else None   # kapı kuşağı
            with nv_yalniz("L0"): m = max(1, round(L / 5)); [K._pencere(K._S["L1"], "camduvar", [q(L * k / m, z), q(L * (k + 1) / m, z), q(L * (k + 1) / m, zz), q(L * k / m, zz)]) for k in range(m) for z, zz in ((.12, 3.5), (g + .3, B - .5))]
            yuzey([(.03, 0, 3.5), (.03, L, 3.5), (.03, L, g + .3), (.03, 0, g + .3)], "Antrasit"); yuzey([(.03, 0, B - .5), (.03, L, B - .5), (.03, L, B - .3), (.03, 0, B - .3)], "Antrasit"); yuzey([(.06, 0, 0), (.06, L, 0), (.06, L, .12), (.06, 0, .12)], "BetonKoyu")
    # tavan: dış hat ile cam arasındaki boşluk
    yuzey([(x, y, B - .85) for x, y in (Qn + Y[::-1] + [(11.4, 6.5), (11.4, 5.2)])], "BeyazKirli")
    # kavisli saçak: tek parça, önde çelik alın
    ic, dis = genislet([(9.8, 5.2)] + Y + [(-13.7, 5.2)], -1.55), genislet([(9.8, 5.2)] + Y + [(-13.7, 5.2)], 1.55); ic, dis = ic[1:-1], dis[1:-1]
    for (a, b), (c, d) in zip(zip(ic, ic[1:]), zip(dis, dis[1:])): yuzey([(*c, g + .16), (*d, g + .16), (*b, g + .16), (*a, g + .16)], "GriOrta"); yuzey([(*a, g - .05), (*b, g - .05), (*d, g - .05), (*c, g - .05)], "GriKoyu"); yuzey([(*c, g - .14), (*d, g - .14), (*d, g + .24), (*c, g + .24)], "GriKoyu"); yuzey([(*d, g + .24), (*c, g + .24), (*c, g + .16), (*d, g + .16)], "GriKoyu", uzak=False); nv_kapak_c([a, c, d, b], g + .12)
    for x, y in [(7.6, 6.2), (3.6, 17.6), (.8, 20.1), (-3.5, 22.5), (-8.5, 23.0), (-13.3, 23.4)]: kutu((x, y, (B - .85) / 2), (.62, .62, B - .85), "TasKaplama", kati=True); yk((x, y, .1), (.74, .74, .2), "BetonKoyu")
    with duvarda((6.8, 5.6), (2.8, 16.8)) as L:   # giriş: eşik, paspas, saçak üstünde ad
        y = L * 3 / 6; plaka(dik(.0, y - 2.6, 2.2, y + 2.6), 0, .12, "Beton", ust="TasDoseme", kati=True); yk((1.0, y, .13), (1.3, 2.4, .02), "GriKoyu"); [silindir(1.9, y + s * 2.2, .12, .62, .26, "Antrasit", 10, .32) for s in (-1, 1)]; [silindir(1.9, y + s * 2.2, .5, 1.15, .1, "YesilKoyu", 7, .34, uzak=False) for s in (-1, 1)]
        nv_yazi("NOVEL CENTRE POINT", .145, y, 3.62, .27, "Beyaz", yon=0, kalin=0); nv_yazi("DORMITORY", .145, y, 3.24, .16, "Altin", yon=0, kalin=0)


# ================================================================ NOVELPRES (9 katlı büyük yurt)
def delikler(N, en, boy, renk):
    """Dışa (+x) bakan düz delik lekeleri: tek yüz, yalnız yakın modelde."""
    for x, y, z in N: yuzey([(x, y - en / 2, z - boy / 2), (x, y + en / 2, z - boy / 2), (x, y + en / 2, z + boy / 2), (x, y - en / 2, z + boy / 2)], renk, uzak=False)


def kutulu(a, b, B, h, n, duzen, serit="Antrasit", delik="GriAcik", duvar=None, sar=(0, 0)):
    """Kulelerin balkonlu yüzü. duzen: ("b" balkon | "p" beyaz perde | "s" delikli şerit, genişlik). sar: köşeden yan duvara dönen beyaz kutuların boyu."""
    L = math.dist(a, b); o = L / sum(w for _, w in duzen); H = B + n * h; der = lambda i: 1.8 if i % 2 else 1.4
    with yerel(*ara_nokta(a, b, .5), yonu(a, b)):
        if duvar: kutu((.02, 0, (B + H) / 2), (.06, L - .02, H - B), duvar)
        for i in range(n + 1): kutu((der(i) / 2, 0, B + i * h - .17), (der(i), L, .34), "Beyaz")
        y = -L / 2
        for t, w in duzen:
            w *= o; m = y + w / 2; y += w
            for i in range(n):
                z = B + i * h; d0, d1 = der(i), der(i + 1); z1 = z + h - .34; e = .16 if i % 2 else -.16
                if t == "b":
                    with cercevesiz(i > 1): pencere(.05, m, z + .03, min(2.3, w - .8), 2.25, "balkon", 0, "Beyaz" if i < 2 else None)
                    kutu((d0 - .07, m, z + .47), (.05, w - .16, .94), "GriAcik", uzak=False)
                else:
                    k = w if t == "p" else .14; kalin([(0, m - k / 2, z), (d0 - .03, m - k / 2, z), (d1 - .03, m - k / 2, z1), (0, m - k / 2, z1)], (0, k, 0), "Beyaz", uzak=t == "p")
                    if t == "s":
                        kalin([(d0, m - w / 2 - e, z), (d0, m + w / 2 - e, z), (d1, m + w / 2 + e, z1), (d1, m - w / 2 + e, z1)], (-.12, 0, 0), serit)
                        for j in range(6): u = (j + .5) / 6; delikler([(d0 + (d1 - d0) * u + .04, m + e * (2 * u - 1) + (-.24 if j % 2 else .2) * w, z + (z1 - z) * u)], .19 + .07 * (j % 3 == 0), .22, delik)
        for s, w in zip((-1, 1), sar):
            for i in range(0 if s < 0 else 1, n, 2):
                if w: kutu(((1.95 - w) / 2, s * (L / 2 + .17), B + i * h + 1.3), (1.95 + w, .32, h - .1), "Beyaz")


def carsi(a, b, der, g, kat=2, teras=False):
    """Taş kolonlu, antrasit çerçeveli iki katlı dükkân cephesi; teras: üst katta ahşap ayaklı pergola."""
    L = math.dist(a, b); n = round(L / 4.2); s = L / n
    with yerel(*ara_nokta(a, b, .5), yonu(a, b)):
        kutu((.02, 0, g - .13), (.06, L - .04, 2 * g - .26), "Ahsap")
        for i in range(n): [pencere(.05, -L / 2 + s * (i + .5), (g + .3 if f else .1 if teras else .5), s - 1.3, 3.2 if f or not teras else 3.6, "camduvar", 0, "Antrasit") for f in range(2)]
        kutu((der / 2, 0, g - .2), (der, L, .3), "Beyaz"); kutu((der, 0, g), (.4, L, .8), "GriKoyu"); korkuluk([(der, -L / 2 + .2), (der, L / 2 - .2)], g + .4, .85, "GriAcik", ara=s, cubuk=1, cam=True)
        kutu((der, 0, 2 * g), (.5, L, .75), "Antrasit"); kolonlar([(der, -L / 2 + .5 + (L - 1) * i / n) for i in range(n + 1)], 0, g - .4, .75, "TasKaplama"); kolonlar([(der, -L / 2 + .5 + (L - 1) * i / n) for i in range(n + 1)], g + .4, 2 * g - .37, .7, "Ahsap" if teras else "TasKaplama")
        if teras: kutu((der / 2, 0, 2 * g - .2), (der, L, .3), "Beyaz"); kolonlar([(der, -L / 2 + .5 + (L - 1) * i / n) for i in range(n + 1)], 2 * g + .37, 2 * g + 3.0, .6, "Ahsap"); kutu((der, 0, 2 * g + 3.3), (.5, L, .7), "Antrasit"); korkuluk([(der, -L / 2 + .2), (der, L / 2 - .2)], 2 * g + .37, .8, "GriAcik", ara=s, cubuk=1, cam=True)
        for i in range(n + 1): kutu((der / 2, -L / 2 + .5 + (L - 1) * i / n, 2 * g + (3.35 if teras else .05)), (der, .3, .4), "Antrasit", uzak=False)


@bina("NOVELPRES")
def novelpres():
    with yerel(495.9, -446.2, 28.12):  # batı yüzü yuvarlak camlı köşe, doğu yüzü caddeye bakan çarşı
        T = ccw([(30.2, 32.3), (-.9, 32.1), (-1.4, 17.8), (-6, 15.3), (-10.4, 12.6), (-13.7, 9.1), (-15.6, 5.6), (-16.7, -.2), (-23.2, -.5), (-23.65, -27.4), (12.7, -27.4), (12.5, -25.8), (12.3, -15.6), (12.7, -11.4), (30.2, -10.1)])
        g, h = 4.5, 3.1; B = 2 * g; H = B + 7 * h; cx, cy, r = 1.3, -.4, 18.1; nok = lambda a, k: (cx + (r + k) * math.cos(math.radians(a)), cy + (r + k) * math.sin(math.radians(a)))
        cam = cephe("camduvar", ara=4.4, en=3.6, boy=3.5, den=.4, denizlik=False); yan = cephe("ikili", ara=4.2, en=1.8, boy=1.6, den=.95); uz = cephe("camduvar", ara=5, en=1.7, boy=3.3, den=.5, denizlik=False)
        kutle(T, 2, g, kenar={0: cam, 1: cam, 8: uz, 10: yan, 11: yan, 12: yan, **{i: None for i in (2, 3, 4, 5, 6, 7, 9, 13, 14)}}, parapet=.6, bant=("GriAcik", .5, .1))
        N = [(-.6, 17.4), (11.7, 17.4), (11.7, 11.6), (26.3, 11.6), (26.3, 23.6), (22.8, 23.6), (22.8, 32.1), (-.6, 32.1)]; W = [(-23.7, -22.6), (-6.5, -22.6), (-6.5, -6.2), (-10, -6.2), (-10, -.8), (-23.7, -.8)]
        for p in (N, W): kutle(p, 7, h, taban=B, duvar="Ahsap", cephe=None, kenar={}, parapet=1.1, bant=("GriKoyu", 1.2, .12))
        # kulelerin balkonlu yüzleri: kutu balkonlar, delikli dikey şeritler, köşeden dönen beyaz kutular
        P = ("p", .35); bal = ("b", 3.7); ser = ("s", 1.0); iki = [P, bal, ser, bal, P]
        kutulu((-.6, 32.1), (-.6, 17.7), B, h, 7, [("p", .5), ("b", 3.7), ("s", 1.4), ("b", 3.6), P, ("b", 3.6), ("s", 1.2)], "BeyazKirli", "GriKoyu", "Beyaz", (2.3, 0))
        kutulu((22.8, 23.65), (22.8, 32.1), B, h, 7, iki); kutulu((11.7, 11.6), (26.3, 11.6), B, h, 7, iki[:-1] + [P, bal, P], sar=(0, 2.6))
        kutulu((-23.7, -.8), (-23.7, -22.6), B, h, 7, iki + iki[1:], duvar="Beyaz", sar=(2.3, 2.6)); kutulu((-6.5, -22.6), (-6.5, -6.2), B, h, 7, iki + [bal, P], sar=(2.4, 0))
        kutu((-20.25, -.76, (B + H) / 2), (6.8, .08, H - B), "Beyaz"); kutu((11.1, 32.14, (B + H) / 2), (23.3, .08, H - B), "Beyaz")
        for f in range(7):
            with cercevesiz(f > 1): z = B + f * h + .95; pencere(-18.1, -.72, z, 1.5, 1.6, "ikili", 90); pencere(-14.6, -22.6, z + .3, 1.0, .9, "kucuk", 270, "Antrasit"); pencere(26.3, 21.3, z + .2, 1.1, 1.0, "kucuk", 0, "Antrasit"); pencere(9.4, 32.18, z + .2, 1.1, 1.0, "kucuk", 90, "Antrasit"); pencere(7.6, 17.4, z, 1.7, 1.5, "ikili", 270)
        # camlı silindir, delikli iki taş şerit, üstte gri bant
        Y = yay(cx, cy, r, 92, 181, 14); IC = yay(3.8, 5.7, 10.6, 214, 86, 12); G = ccw(Y + [(-16.8, -3.5), (-9, -3.5)] + IC + [(4.5, 17.6)]); kutle(G, 7, h, taban=B, cephe=None, kenar={}, parapet=1.4, esya=False)
        gy = yay(cx, cy, r + .06, 92, 181, 14); camcephe(gy, B + .1, B + h + .13, "koyu", 2.2, h)
        with cercevesiz(): camcephe(gy, B + h + .13, H + .3, "koyu", 2.2, h)
        for x, y in gy[1:-1]: yk((x, y, (B + h + H) / 2 + .2), (.12, .09, H - B - h + .1), "GriKoyu", don=math.degrees(math.atan2(y - cy, x - cx)))
        plaka(halka(cx, cy, r - .1, r + .4, 92, 181, 14), H + .3, H + 1.65, "Gri")
        for a in (110, 159.5):
            p, q = nok(a, .3), nok(a, .92); z0, z1 = B, H + 2.3; kutu((*p, (z0 + z1) / 2), (1.2, 3.4, z1 - z0), "BeyazKirli", don=a)
            with yerel(*q, a): delikler([(.02, -1.3 + .65 * i + (.3 if j % 2 else 0), z0 + .6 + .86 * j) for i in range(4) for j in range(27)], .24, .3, "GriKoyu"); [kutu((-.6, s * 1.76, (z0 + z1) / 2), (1.5, .14, z1 - z0 + .1), "Beyaz") for s in (-1, 1)]
        # caddeye bakan içbükey mavi cam, iki koyu dilme, delikli taş kule ve dikey ad (2021-2026 fotoğrafları)
        ic_ = yay(3.8, 5.7, 10.54, 86, 214, 12); [camcephe(ic_, B + f * h + .55, B + (f + 1) * h - .25, "koyu", 2.0, 9) for f in range(2)]
        with cercevesiz(): [camcephe(ic_, B + f * h + .55, B + (f + 1) * h - .25, "koyu", 2.0, 9) for f in range(2, 7)]
        for f in range(8): plaka(yay(3.8, 5.7, 10.62, 86, 214, 12) + yay(3.8, 5.7, 10.36, 214, 86, 12), B + f * h - .25, B + f * h + .55, "MaviAcik")
        kutu((-5.2, -.9, (B + H + 2.2) / 2 + 2), (2.4, 1.5, H + 2.2 - B + .1), "Lacivert", don=-40); kutu((6.6, 15.4, (B + H + 2.6) / 2 + 2), (2.6, 2.8, H + 2.6 - B + .1), "Lacivert"); kutu((10.2, 13.4, (B + H + 2.6) / 2), (3.3, 3.6, H + 2.6 - B), "BeyazKirli")
        with yerel(10.2, 11.58, 270): delikler([(.02, -1.3 + .52 * i + (.26 if j % 2 else 0), B + .6 + .76 * j) for i in range(5) for j in range(31)], .22, .28, "GriKoyu")
        for i, ch in enumerate("NOVEL CENTRE POINT"): ch != " " and yazi(ch, 6.6, 13.97, H + 1.2 - 1.08 * i, .74, "Beyaz", yon=270, kalin=.06)
        # girişin üstündeki koyu saçaklı yuvarlak cam örtü ve ışıklığı
        Dk = cokgen(3.8, 5.7, 9.9, 28); plaka(Dk, B + 3.3, B + 4.2, "GriKoyu", ust="MaviAcik", kati=True); silindir(3.8, 5.7, B + 4.2, B + 5.4, 2.7, "Antrasit", n=8, r2=.2); [cubuk((3.8 + 2.8 * math.cos(a), 5.7 + 2.8 * math.sin(a), B + 4.23), (3.8 + 9.7 * math.cos(a), 5.7 + 9.7 * math.sin(a), B + 4.23), .04, "GriAcik") for a in (math.tau * i / 14 for i in range(14))]
        camcephe(yay(3.8, 5.7, 8.7, -146, 86, 14), B, B + 3.3, "camduvar", 2.4, 4); kolonlar([(3.8 + 9.2 * math.cos(math.radians(a)), 5.7 + 9.2 * math.sin(math.radians(a))) for a in (-125, -90, -55, -20, 15, 50)], B, B + 3.3, .55, "Ahsap", yuvarlak=True)
        # önündeki iki kat yüksek, yuvarlak kolonlu kavisli giriş
        plaka(halka(cx, cy, r - .3, r + 5.4, 96.5, 179, 14), 0, .3, "BejTas", kati=True); plaka(halka(cx, cy, r - .2, r + 2.9, 96.5, 179, 14), .3, B - .9, "Beyaz", kati=True); plaka(halka(cx, cy, r + .1, r + 4.8, 96.5, 179, 14), B - .9, B, "Beyaz", ust="BetonKoyu", kati=True)
        for z0, z1 in ((.35, 4.0), (4.75, B - .95)): camcephe(yay(cx, cy, r + 2.96, 97.5, 178, 12), z0, z1, "camduvar", 2.5, 4)
        plaka(halka(cx, cy, r + 2.85, r + 3.7, 96.5, 179, 14), 4.05, 4.65, "Beyaz"); plaka(halka(cx, cy, r + 4.75, r + 5.15, 96.5, 179, 14), B - 1.05, B + .75, "Gri", kati=True); kolonlar([nok(a, 4.4) for a in range(99, 179, 11)], .3, B - .9, .75, "Beyaz", yuvarlak=True); pencere(*nok(138, 3.0), .32, 3.4, 2.9, "camkapi", 138, "Antrasit")
        # doğu caddesine bakan üç katlı orta bölüm
        E1 = [(17, -10.6), (24, -12.6), (29.4, -13.2), (32.2, -10.5), (33, -5), (33, 14.9), (17, 14.9)]; kc = cephe("camduvar", ara=4.6, en=3.7, boy=3.3, den=.4, denizlik=False)
        kutle(E1, 3, g, zemin_h=g + .05, duvar="Ahsap", cephe=kc, kenar={5: None, 6: None}, parapet=1.0, bant=("Antrasit", .9, .3))
        for f in (1, 2): plaka(genislet(E1[:5] + [(33, 14.8), (17.5, 14.8), (17.5, -9)], .9), f * g - .35, f * g + .4, "GriKoyu", kati=True)
        kolonlar([(33.5, -4.4 + 4.6 * i) for i in range(5)], 0, g - .35, .75, "TasKaplama")
        for x, y in ((21, -5), (27, -5), (21, 5), (27, 5)): kutu((x, y, 3 * g + 2.3), (3.4, 3.4, .12), "Bordo", uzak=False); direk(x, y, 3 * g + 2.3, "Beyaz", .05, 3 * g)
        carsi((30.2, 15.0), (30.2, 32.3), 3.0, g, teras=True); kalin([(33.7, 32.35, 0), (29.8, 32.35, 0), (29.8, 32.35, 12.6), (35.0, 32.35, 12.6)][::-1], (0, .6, 0), "Antrasit", kati=True)
        for t, y, c in (("OPTİK", -1.5, "Beyaz"), ("REZAN ECZANESİ", 8, "Yesil")): kutu((33.94, y, g + .02), (.1, 5.0, .62), c); yazi(t, 34.0, y, g + .02, .4, "Antrasit" if c == "Beyaz" else "Beyaz", yon=0)
        for t, y, c, k in (("TUBIS ICE CREAM HOUSE", 20.2, "SariYesil", "Mor"), ("MUHABBET CAFE BISTRO", 27.6, "Bordo", "Beyaz")): kutu((33.46, y, g + .02), (.1, 6.2, .7), c); yazi(t, 33.52, y, g + .02, .38, k, yon=0)
        # güney cephesi: taş teras, eğik antrasit köşe ayağı, taş kolonlar
        plaka(dik(-24.4, -35.6, 13.0, -27.45), 0, .45, "TasKaplama", ust="TasDoseme", kati=True); [merdiven(x, -35.6, 3.2, 2, 270, .15, z=0) for x in (-14, 4)]
        carsi((-23.6, -27.42), (12.9, -27.42), 3.2, g)
        kalin([(-25.0, -31.2, 0), (-23.6, -31.2, 0), (-22.9, -31.2, 9.5), (-24.3, -31.2, 9.5)], (0, 1.4, 0), "Antrasit", kati=True); kutu((-17.2, -30.9, g), (4.6, .2, 1.3), "TasKaplama"); yazi("NORTH", -17.2, -31.01, g, .5, "Beyaz", yon=270)
        kutu((6.6, -30.9, g + .02), (8.4, .14, .86), "Lacivert"); yazi("MACKBEAR COFFEE CO.", 6.6, -30.98, g + .02, .5, "Beyaz", yon=270, kalin=.06)
        # güneydoğu köşedeki yuvarlak kolonlu teras
        c = (17.7, -12.7); D = yay(*c, 17.3, -104, 2, 14); plaka(D + [(33.0, -10.7), (29.6, -14.3), (24, -13.7), (17, -11.7), (13.4, -12.5), (12.8, -15.6), (13.0, -25.8), (13.2, -29.4)], 2 * g - 1.35, 2 * g - .1, "GriKoyu", ust="Pembe", kati=True); korkuluk(D, 2 * g - .1, 1.0, "Antrasit", ara=2.4, cubuk=1, cam=True); [silindir(x, y, 2 * g + .9, 2 * g + 1.12, .11, "SariAcik", n=5, uzak=False) for x, y in D[::2]]
        for i, ch in enumerate("CENTRE POINT INN"):
            a = -46 + 2.15 * i; ch != " " and yazi(ch, c[0] + 17.34 * math.cos(math.radians(a)), c[1] + 17.34 * math.sin(math.radians(a)), 2 * g - .72, .62, "SariAcik", yon=a, kalin=.07)
        kolonlar(yay(*c, 16.2, -98, -4, 6) + yay(*c, 9.5, -96, -12, 3), 0, 2 * g - 1.35, 1.05, "TasKaplama", yuvarlak=True); kutu((24.5, -15.2, 1.7), (8, .4, 3.4), "Gri", don=-6, kati=True)
        plaka([(12.7, -27.4)] + yay(*c, 9.0, -100, -14, 10) + [(26.5, -13.9), (12.7, -11.4)], 0, 1.05, "TasKaplama", ust="TasDoseme", kati=True); merdiven(c[0] + 8.6 * math.cos(math.radians(-30)), c[1] + 8.6 * math.sin(math.radians(-30)), 4.6, 7, -30, .15, .34, "GriKoyu"); plaka(halka(16.2, -17.5, 3.6, 4.0, -170, 60, 14), 1.05, 4.6, "TasKaplama", kati=True)
        for a0, a1 in ((-96, -42), (-18, -4)): plaka(halka(*c, 9.05, 14.6, a0, a1, 12), 0, .42, "TasKaplama", kati=True); plaka(halka(*c, 9.05, 14.3, a0 + 1.2, a1 - 1.2, 12), .42, .46, "Kahve", uzak=False)
        kutu((29.2, -15.9, 1.4), (1.6, .5, 2.8), "Kirmizi", don=-6, kati=True)
        for x0, y0, nx, ny in ((-21, -20, 3, 5), (2.2, 20.5, 5, 3), (15, 14, 3, 1)): [kutu((x0 + 4.1 * i, y0 + 4.2 * j, H + .9), (3.3, 2.3, .07), "Lacivert", egim=20, uzak=False) for i in range(nx) for j in range(ny)]


# ================================================================ DOGA (Doğa Koleji)
@bina("DOGA")
def doga():
    with yerel(-352.1, -219, -39.6):
        h = 3.8; H = 2 * h
        R = lambda c, tip="uclu", **a: cephe(tip, **{**dict(ara=4.6, en=2.7, boy=1.75, den=.95, sove=(.24, .14, c)), **a}); renk = [("Seftali", "Beyaz"), ("Beyaz", "Yesil"), ("SariAcik", "Turuncu"), ("Beyaz", "Turuncu"), ("MaviAcik", "Beyaz")]
        us = [-66.8, -54.6, -43.4, -32.2, -21.4, -11.2]
        for i, (a, b) in enumerate(zip(us, us[1:])): kutle(dik(a + .005, -18.8, b - .005, -3.4), 2, h, duvar=renk[i][0], cephe=R(renk[i][1]), kenar={1: None, 3: R(renk[i][1], ara=6) if not i else None}, parapet=.9 + .35 * (i % 2 == 0), cati=None, esya=False)
        kutle([(-11.19, -18.8), (13.1, -18.8), (13.1, -16.3), (16.8, -16.3), (20.2, -12.9), (20.2, -9.5), (22.9, -9.5), (23.1, 14.4), (6.6, 14.4), (-11.19, -3.4)], 2, h, kenar={0: R("Turuncu"), 1: None, 2: None, 3: None, 4: None, 5: None, 6: R("Yesil"), 7: None, 8: R("Turuncu"), 9: None}, parapet=1.1, esya=False)
        N = [((6.6, 14.42), (23.1, 14.42), (23.2, 25.4), (7.4, 25.4)), ((7.4, 25.42), (23.2, 25.42), (23.3, 36.4), (8.2, 36.4)), ((8.2, 36.42), (23.3, 36.42), (23.4, 47.2), (9, 47.3))]
        for i, q in enumerate(N): c = (("Turuncu", "Beyaz"), ("Beyaz", "Yesil"), ("Pembe", "Beyaz"))[i]; kutle(list(q), 2, h, duvar=c[0], cephe=R(c[1]), kenar={0: None, 2: R(c[1], ara=6) if i == 2 else None}, parapet=.9 + .35 * (i % 2 == 0), cati=None, esya=False)
        for a, b in zip(us, us[1:]): besik(dik(a + .28, -18.5, b - .28, -3.7), H + .06, .85, "Trapez", 0, "Beyaz")
        for a, b, x in ((14.7, 25.1, 7.7), (25.7, 36.1, 8.5), (36.7, 47.0, 9.3)): besik([(22.95, a), (22.95, b), (x, b), (x - .5, a)], H + .06, .85, "Trapez", 0, "Beyaz")
        # çatı kenarında büyük yeşil harfler
        for x in range(-48, 13, 6): kutu((x, -17.9, H + 1.5), (.08, .08, 2.9), "Metal"); cubuk((x, -17.8, H + 2.6), (x, -16.6, H + .9), .04, "Metal")
        kutu((-18, -17.95, H + 1.35), (62, .06, .1), "Metal"); kutu((-18, -17.95, H + 2.9), (62, .06, .1), "Metal"); yazi("DOĞU AKDENİZ DOĞA KOLEJİ", -18, -18.05, H + 2.15, 2.2, "Yesil", yon=270, kalin=.12, aralik=1.25)
        # köşedeki kırmızı ana giriş
        a, b = (16.8, -16.3), (20.2, -12.9)
        with yerel(*ara_nokta(a, b, .5), -45):
            kutu((.75, 0, 5.9), (1.8, 8.6, 5.4), "Kirmizi"); kolonlar([(1.3, -3.9), (1.3, 3.9)], 0, 3.3, .6, "Kirmizi"); pencere(0, 0, .1, 4.2, 2.9, "camkapi", 0); camcephe([(1.7, -3.2), (1.7, 3.2)], 3.9, 6.0, "camduvar", 2.1, 3); yazi("DOĞA KOLEJİ", 1.68, 0, 7.4, .85, "Beyaz", yon=0, kalin=.08)
            plaka(dik(0, -4.4, 3.6, 4.4), 0, .15, "BejTas", kati=True)
        # batı ucunda yeşil döner yangın merdiveni
        x, y, r = -69.0, -11.1, 1.75; silindir(x, y, 0, H + 1.2, .12, "Yesil", n=8)
        for i in range(10): a = math.radians(36 * i); kutu((x + r * math.cos(a), y + r * math.sin(a), (H + 1.2) / 2), (.07, .07, H + 1.2), "Yesil")
        for i in range(40):
            a = 18 * i; kutu((x + r / 2 * math.cos(math.radians(a)), y + r / 2 * math.sin(math.radians(a)), .19 * i + .1), (r, .5, .06), "Yesil", don=a, uzak=False); p, q = [(x + r * math.cos(math.radians(k)), y + r * math.sin(math.radians(k))) for k in (a, a + 18)]; cubuk((*p, .19 * i + 1.1), (*q, .19 * i + 1.29), .03, "Yesil")
        carpisma_kutu((x, y, 4.4), (3.0, 3.0, 8.8)); kutu((-67.4, -11.1, h - .08), (1.4, 1.6, .16), "Yesil"); kutu((-67.4, -11.1, H - .08), (1.4, 1.6, .16), "Yesil")
        for i, c in enumerate(("Kirmizi", "SariAcik", "Mavi", "Yesil")): direk(-6 + 2.2 * i, -20.6, 7, "Beyaz"); kutu((-6 + 2.2 * i, -20.6, 6.3), (.04, .9, 1.2), c, uzak=False)
        # blokların ayrıntısı: kat silmesi, boyalı su basman, harpuşta altı kuşak, derzlerde borular, bahçe kapıları
        def yuz_(p, q, zemin, vurgu, par, kapi=None, boru=(.22,), pen=True):
            with duvarda(p, q) as L:
                yk((.05, L / 2, h - .02), (.12, L - .04, .2), vurgu if zemin == "Beyaz" else "BeyazKirli"); yk((.03, L / 2, H + par - .28), (.09, L - .04, .14), vurgu if zemin == "Beyaz" else "BeyazKirli")
                if kapi is None: yk((.045, L / 2, .4), (.1, L - .04, .8), vurgu)
                else:
                    for a_, b_ in ((.02, kapi - .8), (kapi + .8, L - .02)): b_ - a_ > .1 and yk((.045, (a_ + b_) / 2, .4), (.1, b_ - a_, .8), vurgu)
                    yk((.04, kapi, 1.3), (.12, 1.5, 2.6), "BeyazKirli"); yk((.09, kapi, 1.24), (.07, 1.26, 2.42), "GriKoyu"); [yk((.13, kapi + s * .31, 1.24), (.03, .52, 2.2), "MaviGri") for s in (-1, 1)]; [yk((.16, kapi + s * .07, 1.15), (.05, .03, .4), "Metal") for s in (-1, 1)]; tente(kapi, 3.05, 2.4, 1.2, vurgu if vurgu != "Beyaz" else "Turuncu"); yk((.6, kapi, .05), (1.2, 2.2, .1), "BejTas"); aplik(kapi, 2.7)
                [inis(s_, 0, H + .05, .13, .055, "BeyazKirli") for s_ in boru]
        for i, (a, b) in enumerate(zip(us, us[1:])):
            c0, c1 = renk[i]; pr = .9 + .35 * (i % 2 == 0); yuz_((a, -18.8), (b, -18.8), c0, c1, pr, (b - a) / 2 if i in (1, 3) else None); yuz_((b, -3.4), (a, -3.4), c0, c1, pr, (b - a) / 2 if i in (0, 2, 4) else None)
        yuz_((us[0], -3.4), (us[0], -18.8), *renk[0], 1.25); yuz_((-11.19, -18.8), (13.1, -18.8), "Beyaz", "Turuncu", 1.1, None, (.3, 12.1, 24)); yuz_((6.6, 14.4), (-11.19, -3.4), "Beyaz", "Yesil", 1.1, 12.6, (.3, 8.4, 16.8, 24.8)); yuz_((22.9, -9.5), (23.1, 14.4), "Beyaz", "Yesil", 1.1, None, (.3, 23.6))
        for i, q in enumerate(N): c0, c1 = (("Turuncu", "Beyaz"), ("Beyaz", "Yesil"), ("Pembe", "Beyaz"))[i]; pr = .9 + .35 * (i % 2 == 0); yuz_(q[1], q[2], c0, c1, pr, 5.5 if i == 1 else None); yuz_(q[3], q[0], c0, c1, pr, 5.45 if i != 1 else None); i == 2 and yuz_(q[2], q[3], c0, c1, pr)
        # derslik blokları arasındaki dilatasyon çıtaları
        for x in us[1:-1]: yk((x, -18.86, (H + .8) / 2), (.12, .14, H + .8), "BeyazKirli"); yk((x, -3.34, (H + .8) / 2), (.12, .14, H + .8), "BeyazKirli")
        # damlar: havalandırma bacaları, orta blokta cihazlar
        for a, b in zip(us, us[1:]): x = (a + b) / 2; silindir(x, -11.1, H + .8, H + 1.25, .24, "GriAcik", n=8, uzak=False); silindir(x, -11.1, H + 1.25, H + 1.5, .34, "Metal", n=8, r2=.1, uzak=False)
        cati_hol(4, -6, 8, -2.4, H, 2.5, yon=270); [isitici(-6 + 3.1 * i, -14.2, H, -90) for i in range(4)]; [su_varil(10.4 + 1.6 * i, -13.6, H, .6, 1.3) for i in range(3)]; [dunite(13.5 + 1.6 * (i % 4), 4.4 + 2.0 * (i // 4), H, 90, 1 + i % 2) for i in range(8)]; anten(6, -4, H + 2.64, 2.8); canak(18.6, -4, H, .6); baca(2, 4, H, 1.1, .2); baca(17, 10, H, 1.1, .2); yk((14.5, 1.0, H + .12), (.2, 12, .24), "Metal")
        # ana girişin gövdesi: doğramalar, basamak, küpeşte
        with yerel(*ara_nokta((16.8, -16.3), (20.2, -12.9), .5), -45):
            [yk((1.72, y, 5.0), (.1, .12, 2.2), "Beyaz") for y in (-3.3, 0, 3.3)]; yk((1.72, 0, 3.86), (.16, 6.8, .14), "Beyaz"); yk((1.72, 0, 6.08), (.16, 6.8, .14), "Beyaz"); yk((.75, 0, 8.66), (1.96, 8.76, .14), "BeyazKirli"); yk((1.7, 0, 3.32), (.14, 8.7, .2), "BeyazKirli"); [yk((.95, y, 3.17), (.5, .5, .06), "SariAcik") for y in (-2.4, 0, 2.4)]; merdiven(3.6, 0, 6, 1, 0, .08, .4, "Beton")
            [silindir(3.0, s * 3.6, .15, .75, .3, "Kirmizi", n=10, r2=.4, uzak=False) for s in (-1, 1)]; [silindir(3.0, s * 3.6, .7, .73, .37, "Kahve", n=10, uzak=False) for s in (-1, 1)]; yk((.08, 2.9, 1.7), (.08, 1.1, .8), "MaviKoyu"); yk((.13, 2.9, 1.7), (.02, .95, .65), "Beyaz")


@bina("DOGASPOR")
def dogaspor():
    """Doğa Koleji spor salonu (fotoğrafı yok; uydudaki çatı bölünmesine göre, cephe tahmin): turuncu kuşaklı salon, güneyde iki katlı derslik kolu."""
    with yerel(-275.5, -280.6, .48):
        W, G, T = "Beyaz", "BeyazKirli", "Turuncu"; H = 7.6; o_ = dict(gir=.22, renk=G)
        # salon: akslarda ayaklar, üstte bant pencere, altta kapı, menfez ve pencereler
        S_ = [((11.1, -16), (11.1, 14.5), 6, "pmKpmk"), ((11.1, 14.5), (-6.8, 14.5), 3, "p.p"), ((-6.8, 14.5), (-6.8, -16), 6, "...pmp")]
        for a, b, n, tur in S_:
            L = math.dist(a, b); g = L / n; F = []
            for i, c in enumerate(tur):
                s = g * (i + .5); F.append((s, 5.2, g - 1.1, 1.25, "serit", o_))
                if c == "p": F.append((s, 1.1, 2.3, 1.4, "ikili", dict(o_, klima=i % 2 == 0 and .7)))
                if c == "K": F.append((s, .05, 3.0, 3.0, "KEPENK", dict(gir=.3, renk=G, boya="GriMavi")))
                if c == "k": F.append((s, .05, 1.6, 2.4, "KAPI", dict(o_, boya=T)))
            yuvali(a, b, 0, H, F, W, "BetonKoyu", .4)
            with duvarda(a, b):
                kutu((.05, L / 2, H - .36), (.12, L + .1, .7), T); yk((.04, L / 2, 4.75), (.1, L, .16), G); [yk((.04, g * (i + .5), .82), (.07, g - .4, .14), T) for i, c in enumerate(tur) if c not in "Kk"]
                for i in range(n + 1): yk((.12, min(max(g * i, .22), L - .22), (H - .7) / 2), (.26, .44, H - .7), G)
                for i, c in enumerate(tur):
                    s = g * (i + .5)
                    if c == "m": izgara(s, 2.6, 1.9, 1.1); dolap(s + 1.5, .5, .6, 1.0)
                    if c == "K": kutu((.7, s, 3.5), (1.4, 3.8, .14), W); yk((1.42, s, 3.5), (.06, 3.86, .26), T); [yk((.3, s + q * 1.75, .5), (.18, .18, 1.0), "Hardal") for q in (-1, 1)]; aplik(s, 3.85)
                    if c == "k": tente(s, 2.9, 2.4, 1.1, T); yk((.5, s, .04), (1.0, 2.2, .08), "Beton"); aplik(s + 1.3, 2.4)
                    if n == 6 and i % 2: inis(g * i + .4, 0 if a[0] > 0 or i > 3 else 3.7, H - .85, .12, .06, G)
        K._S["plan"].append(([K._g(p) for p in dik(-6.8, -16, 11.1, 14.5)], [], K._z(0), K._z(H))); besik([(11.1, -16), (11.1, 14.5), (-6.8, 14.5), (-6.8, -16)], H, 1.9, "Trapez", .3, W); yk((2.15, -.75, H + 1.92), (.5, 31.3, .1), "Gri"); kc = lambda x: H + 1.9 * (1 - abs(x - 2.15) / 8.95)
        with duvarda((11.4, -16.3), (11.4, 14.8)) as L: dere(0, L, H - .1, .0)
        with duvarda((-7.1, 14.8), (-7.1, -16.3)) as L: dere(0, L, H - .1, .0)
        for i in range(5):
            y = -12.8 + 6 * i; [yuzey([(a, y - .5, kc(a) + .05), (b, y - .5, kc(b) + .05), (b, y + .5, kc(b) + .05), (a, y + .5, kc(a) + .05)], "MaviSoluk", uzak=False) for a, b in ((-5.4, .9), (3.4, 9.7))]
            if i < 4: silindir(2.15, y + 3, H + 1.85, H + 2.3, .28, "GriAcik", n=10, uzak=False); silindir(2.15, y + 3, H + 2.3, H + 2.6, .38, "Metal", n=10, r2=.1, uzak=False)
        with duvarda((11.1, 14.5), (-6.8, 14.5)) as L: izgara(L / 2, H + .85, 2.0, .7); yk((.03, L / 2, H + .04), (.08, L, .12), G)
        # güneydeki iki katlı kol: turuncu söveli derin pencereler, kat silmesi, saçaklı giriş
        P = [(-6.8, -48.2), (11.1, -48.2), (11.1, -16.02), (-6.8, -16.02)]; dam(P, 6.8, 7.5, (2,))
        for e, xs in ((0, (2.4, 6.75, 11.1, 15.4)), (1, (2.4, 6.6, 10.8, 15, 19.2, 23.4, 27.6, 30.6)), (3, (1.6, 4.8, 9, 13.2, 17.4, 21.6, 25.8, 30))):
            a, b = P[e], P[(e + 1) % 4]; w = lambda s: 1.3 if s in (1.6, 30.6) else 2.2; F = [(s, z, w(s), 1.55, "uclu" if w(s) > 2 else "ikili", dict(gir=.24, renk=W, sove=T if (k + e) % 3 == 0 else "GriAcik", klima=(k * 5 + int(z)) % 4 == 2 and .8)) for k, s in enumerate(xs) for z in (.95, 4.35) if not (e == 1 and s == 15 and z < 1) and not (e == 3 and s == 25.8 and z < 1)]
            if e == 1: F.append((15, .15, 2.6, 2.6, "camkapi", dict(gir=.4, renk="GriKoyu")))
            if e == 3: F.append((25.8, .05, 1.1, 2.3, "KAPI", dict(gir=.24, renk=G, boya=T)))
            yuvali(a, b, 0, 7.5, F, W, "BetonKoyu", .4)
            with duvarda(a, b) as L: yk((.05, L / 2, 3.4), (.12, L + .1, .24), G); yk((.05, L / 2, 6.85), (.12, L + .1, .2), T); [inis(s, 0, 6.6, .12, .055, G) for s in ((.4, L - .4) if L < 20 else (.4, 12.9 if e == 1 else 11.1, L - 4 if e == 1 else 23.7))]
        with duvarda(P[1], P[2]): kutu((1.0, 15, 3.0), (2.0, 4.2, .2), T, kati=True); [kutu((1.8, 15 + s * 1.8, 1.45), (.22, .22, 2.9), G, kati=True) for s in (-1, 1)]; yk((1.0, 15, .075), (2.0, 4.0, .15), "Beton"); [yk((1.0, 15 + s * .9, 2.88), (.4, .4, .05), "SariAcik") for s in (-1, 1)]; aplik(12.6, 2.4); dolap(28.9, .5, .7, 1.1)
        with duvarda(P[3], P[0]): tente(25.8, 2.85, 1.8, 1.0, T); yk((.5, 25.8, .04), (1.0, 1.6, .08), "Beton"); izgara(28.0, 1.6, .9, .7)
        cati_hol(4.6, -26, 8.2, -22.4, 6.8, 2.4, yon=180); [isitici(x, y, 6.8, -90) for x in (-3.6, -.4) for y in (-44, -39.5)]; [su_varil(x, -34, 6.8, .6, 1.3) for x in (-4.6, -3.0)]; [dunite(8.6, -44 + 1.6 * i, 6.8, 0, 1 + i % 2) for i in range(6)]; yk((7.8, -40, 6.92), (.2, 9, .24), "Metal"); canak(6.4, -30, 6.8, .5); baca(-4, -20, 6.8, 1.0)
        # batıdaki soyunma kolu
        Q = dik(-9.6, -2.2, -6.82, 14.5); dam(Q, 3.2, 3.6, (1,)); k_ = dict(gir=.2, renk=G)
        yuvali(Q[3], Q[0], 0, 3.6, [(s, 1.9, 1.0, .75, "kucuk", dict(k_, klima=i == 2 and -.0)) for i, s in enumerate((1.7, 4.4, 7.1, 9.8, 12.5))] + [(15.2, .05, 1.0, 2.3, "KAPI", dict(k_, boya="GriOrta"))], W, "BetonKoyu", .4); yuvali(Q[0], Q[1], 0, 3.6, [(1.4, 1.9, 1.0, .75, "kucuk", k_)], W, "BetonKoyu", .4); yuvali(Q[2], Q[3], 0, 3.6, [(1.4, 1.9, 1.0, .75, "kucuk", k_)], W, "BetonKoyu", .4)
        with duvarda(Q[3], Q[0]) as L: yk((.04, L / 2, 3.05), (.1, L + .1, .14), T); aplik(15.2, 2.6); inis(8.45, 0, 2.9); yk((.45, 15.2, .04), (.9, 1.5, .08), "Beton")
        dunite(-8.4, 3, 3.2, 180); dunite(-8.4, 4.6, 3.2, 180); baca(-8.2, 9, 3.2, .9, .14); baca(-8.2, 11, 3.2, .9, .14)
        # kuzeydeki turuncu giriş
        E_ = dik(-.2, 14.52, 5.6, 21.2); dam(E_, 3.4, 4.0, (0,), duvar=T); yuvali(E_[1], E_[2], 0, 4.0, [(3.4, .9, 2.4, 1.6, "uclu", dict(gir=.24, renk=W))], T, "BetonKoyu", .35); yuvali(E_[3], E_[0], 0, 4.0, [(3.3, .9, 2.4, 1.6, "uclu", dict(gir=.24, renk=W))], T, "BetonKoyu", .35); yuvali(E_[2], E_[3], 0, 4.0, [(2.9, .12, 3.6, 2.6, "camkapi", dict(gir=.5, renk=W))], T, "BetonKoyu", .35)
        with duvarda(E_[2], E_[3]) as L: kutu((.85, 2.9, 2.92), (1.7, 4.8, .16), W, kati=True); yk((1.72, 2.9, 2.92), (.06, 4.86, .3), "GriKoyu"); [kutu((1.5, 2.9 + s * 2.1, 1.42), (.16, .16, 2.84), "GriKoyu") for s in (-1, 1)]; kutu((.9, 2.9, .06), (1.8, 5, .12), "Beton"); yazi("SPOR SALONU", .06, 2.9, 3.45, .5, W, yon=0); [yk((.8, 2.9 + s, 2.82), (.4, .4, .05), "SariAcik") for s in (-1.1, 1.1)]; [yk((-.35, 2.9 + s * .9, 1.4), (.1, .06, 2.5), "GriAcik") for s in (-1, 1)]


# ================================================================ STADIUM (yalnız tribün)
def kafes_direk(x, y, h, yon, renk="Gri"):
    """Kafes aydınlatma direği, tepesinde projektör sırası (yon: ışığın baktığı taraf)."""
    with yerel(x, y, yon):
        w = lambda z: .75 - .45 * z / h; K4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); n = 12
        for i in range(n):
            z0, z1 = h * i / n, h * (i + 1) / n
            for (a, b), (c, d) in zip(K4, K4[1:] + K4[:1]): cubuk((a * w(z0), b * w(z0), z0), (a * w(z1), b * w(z1), z1), .1, renk); cubuk((a * w(z0), b * w(z0), z0), (c * w(z1), d * w(z1), z1), .05, renk); cubuk((a * w(z1), b * w(z1), z1), (c * w(z1), d * w(z1), z1), .05, renk)
        kutu((0, 0, .2), (2.2, 2.2, .4), "Beton", kati=True); carpisma_kutu((0, 0, 3), (1.4, 1.4, 6))
        import kampus_kit as K; yakin = K._S["L0"]; K._S["L0"] = K._M(); silindir(0, 0, .4, h, .45, renk, 6, .2); K._S["L0"] = yakin  # kafes uzaktan tek direk
        for k in range(3): kutu((.45, 0, h - .3 - 1.0 * k), (.1, 4.6, .1), renk); [(kutu((.62, -1.9 + .95 * j, h - .3 - 1.0 * k), (.3, .62, .55), "GriKoyu", uzak=False), kutu((.78, -1.9 + .95 * j, h - .3 - 1.0 * k), (.03, .54, .47), "SariAcik")) for j in range(5)]


@bina("STADIUM")
def stadyum():
    with yerel(-418.2, -.8, -36.27):  # +x saha
        ust = [(11.5, 43.6), (3.9, 43.6), (-6.1, 26.8), (-11.5, 4.4)]; alt = [(11.5, -49.3), (1.8, -49.4), (-11, -19.9), (-11.5, 4.4)]
        def v(Z, u):
            for (a, b), (c, d) in zip(Z, Z[1:]):
                if c - 1e-6 <= u <= a + 1e-6: return b + (d - b) * (a - u) / ((a - c) or 1)
        egim = .45; n = 28; D = 23. / n; U = lambda i: 11.5 - D * i; S = lambda u: .12 + egim * (11.5 - u) + .18; st = lambda i: .12 + egim * D * (i + 1)
        for i in range(n):  # oturma basamakları
            a, b = U(i), U(i + 1); z, zz = st(i), 0 if not i else st(i - 1)
            orta = lambda Z: [p for p in Z if b + .01 < p[0] < a - .01]
            q = [(a, v(alt, a)), (a, v(ust, a))] + orta(ust) + ([(b, v(ust, b)), (b, v(alt, b))] if i < n - 1 else [(b, 4.4)]) + orta(alt)[::-1]
            yuzey([(*p, z) for p in q], "Beton"); yuzey([(a, v(alt, a), zz), (a, v(ust, a), zz), (a, v(ust, a), z), (a, v(alt, a), z)], "BetonKoyu")
        for (Z, s) in ((ust, 1), (alt, -1)):  # eğik çarpışma ve dış duvarlar
            for a, b in zip(Z, Z[1:]):
                w = [K._g(p) for p in (a, b)]; o = K._g((11.5, 4.4)); f = [(*w[0], S(a[0])), (*w[1], S(b[0])), (*o, S(11.5))]; f = f if s > 0 else f[::-1]
                c, e = K._g((a[0], 4.4)), K._g((b[0], 4.4)); g = [(*c, S(a[0])), (*w[0], S(a[0])), (*w[1], S(b[0])), (*e, S(b[0]))]
                if a[0] - b[0] > .01: K._S["C"].yuz(g if s > 0 else g[::-1], "c", None)
                P0, P1 = (a, b) if s > 0 else (b, a); T = lambda p: S(p[0]) + 1.05; L = math.dist(a, b); nx, ny = [(-(P1[1] - P0[1]) * -1) / L, -(P1[0] - P0[0]) / L]; k = lambda p, m: (p[0] + nx * m, p[1] + ny * m)
                yuzey([(*P0, 0), (*P1, 0), (*P1, T(P1)), (*P0, T(P0))], "Beyaz", True); yuzey([(*k(P0, .06), T(P0) - 1.25), (*k(P1, .06), T(P1) - 1.25), (*k(P1, .06), T(P1) + .04), (*k(P0, .06), T(P0) + .04)], "Turkuaz")
                yuzey([(*k(P1, -.28), S(P1[0]) - .4), (*k(P0, -.28), S(P0[0]) - .4), (*k(P0, -.28), T(P0)), (*k(P1, -.28), T(P1))], "Beyaz", True); yuzey([(*k(P0, .06), T(P0) + .04), (*k(P1, .06), T(P1) + .04), (*k(P1, -.28), T(P1) + .02), (*k(P0, -.28), T(P0) + .02)], "Turkuaz")
                yuzey([(*k(P0, .06), T(P0) - 1.25), (*P0, T(P0) - 1.25), (*P1, T(P1) - 1.25), (*k(P1, .06), T(P1) - 1.25)], "GriKoyu", uzak=False)
                y = yonu(P0, P1); m = max(1, int(L // 3.3))
                if L > 10:  # arka cephe: kolon araları derin; zeminde parmaklık ve kepenkler, üstte dört gözlü pencereler, tepede ince şerit
                    alt_ = 4.05; g3 = L / m; yuzey([(*P0, 0), (*P1, 0), (*P1, T(P1)), (*P0, T(P0))], "Beyaz", uzak=False)
                    with duvarda(P0, P1) as L_:
                        Tk = lambda s_: T(ara_nokta(P0, P1, min(max(s_ / L, 0), 1)))
                        for j in range(m):
                            s0 = g3 * (j + .5); p = ara_nokta(P0, P1, s0 / L); q = min(Tk(s0 - 1.2), Tk(s0 + 1.2)) - 1.45
                            if -9.9 < p[1] < 1.9 and p[0] < -10.5: continue
                            if q > 3.2:
                                if j % 3: pencere(0, s0, .95, 2.2, 1.75, "parmaklik", 0); yk((.09, s0, .88), (.24, 2.5, .1), "BeyazKirli")
                                else:
                                    yk((.03, s0, 1.45), (.1, 2.6, 2.9), "BeyazKirli"); [yk((.1 - .02 * (i % 2), s0, .2 + .27 * i), (.06, 2.3, .25), "GriMavi") for i in range(10)]; yk((.2, s0, 2.85), (.4, 2.5, .28), "GriMavi"); K._dortgen(K._S["L1"], "GriMavi", [(*K._g((.06, s0 + u)), K._z(z)) for u, z in ((-1.2, .1), (1.2, .1), (1.2, 2.9), (-1.2, 2.9))]); aplik(s0 + 1.55, 2.6)
                            if q > 6.0: pencere(0, s0, 4.4, 2.3, 1.45, "dortlu", 0); yk((.1, s0, 4.33), (.26, 2.6, .1), "BeyazKirli"); (j * 5) % 4 == 1 and klima(0, s0 + .5, 3.85, 0)
                            if q > 8.6: pencere(0, s0, 7.4, 2.3, .7, "serit", 0); yk((.1, s0, 7.33), (.24, 2.6, .09), "BeyazKirli")
                        for j in range(m + 1):   # taşıyıcı ayaklar
                            s_ = min(max(g3 * j, .2), L - .2); h_ = Tk(s_) - 1.3; kutu((.16, s_, h_ / 2), (.34, .42, h_), "BeyazKirli"); direk(-.14, s_, Tk(s_) + 1.1, "GriAcik", .03, Tk(s_)); j % 3 == 1 and h_ > 3 and not (s_ < 13 and Z is alt and L < 25) and inis(s_ + .38, 0, h_ - .3, .1, .055, "Turkuaz")
                        for z in (3.55, 6.75):   # kat silmeleri yalnız duvarın o kadar yükseldiği yerde
                            u = [g3 * j / 4 for j in range(4 * m + 1) if Tk(g3 * j / 4) - 1.35 > z + .15]
                            if u: yk((.1, (u[0] + u[-1]) / 2, z), (.22, u[-1] - u[0], .22), "BeyazKirli")
                        for z in (.55, 1.05): cubuk((-.14, .2, Tk(.2) + z), (-.14, L - .2, Tk(L - .2) + z), .025, "GriAcik")
        a, b = (-11.5, 4.4), (-11, -19.9)
        with yerel(-11.33, -4, yonu((-11.5, 4.4), (-11, -19.9))):  # arka orta giriş
            for s in (-1, 1): kutu((.28, s * 4.25, 1.95), (.6, .75, 3.9), "GriAcik", kati=True); kutu((.28, s * 1.55, 1.95), (.6, .4, 3.9), "GriAcik"); pencere(.03, s * 2.9, .05, 2.1, 3.0, "camkapi", 0); yk((.12, s * 2.9, 3.4), (.2, 2.2, .7), "GriAcik")
            yk((.05, 0, 1.6), (.12, 2.5, 3.2), "KahveKoyu"); yk((.14, 0, 3.4), (.24, 2.5, .7), "GriAcik"); [(yk((.13, s * .6, 1.5), (.07, 1.12, 2.9), "Bordo"), [yk((.18, s * .6, z), (.04, .8, .75), "Bordo") for z in (.65, 1.55, 2.4)], yk((.21, s * .12, 1.4), (.06, .05, .45), "Metal")) for s in (-1, 1)]
            kutu((1.35, 0, 3.98), (2.9, 9.8, .26), "Beyaz", kati=True); yk((2.82, 0, 3.98), (.08, 9.86, .4), "Turkuaz"); [cubuk((.1, y, 5.4), (2.6, y, 4.1), .03, "Metal") for y in (-4.4, 4.4)]; [yk((1.4, y, 3.83), (.5, .5, .06), "SariAcik") for y in (-2.9, 0, 2.9)]; plaka(dik(.0, -4.7, 2.7, 4.7), 0, .1, "BejTas", ust="TasDoseme"); yazi("PROTOKOL GİRİŞİ", 2.87, 0, 3.98, .26, "Beyaz", yon=0, kalin=.01)
            for s in (-1, 0, 1): pencere(0, s * 3.0, 4.6, 2.3, 1.5, "dortlu", 0); yk((.1, s * 3, 4.53), (.24, 2.6, .1), "BeyazKirli"); pencere(0, s * 3.0, 7.4, 2.3, .7, "serit", 0); yk((.1, s * 3, 7.33), (.24, 2.6, .09), "BeyazKirli")
            for s in (-1.5, 1.5): kutu((.14, s, 7.2), (.3, .36, 6.2), "BeyazKirli")
            yk((.1, 0, 6.75), (.22, 10, .22), "BeyazKirli"); aplik(-4.25, 3.2); 
        # tepede çelik ayaklı tabela
        for y in (-7, -2, 3): kutu((-10.9, y, 13.2), (.12, .12, 3.6), "Metal"); cubuk((-10.9, y, 14.6), (-9.4, y, 11.6), .05, "Metal")
        kutu((-10.95, -2, 14.1), (.14, 13.4, 1.5), "Beyaz"); yazi("YASİN DÜŞÜNER STADYUMU", -10.86, -2, 14.1, .72, "Turkuaz", yon=0); yazi("YASİN DÜŞÜNER STADYUMU", -11.04, -2, 14.1, .72, "Turkuaz", yon=180)
        for i0, i1, blk, c in ((11, 20, ((-11, -.3), (2.3, 6.2)), "BeyazKirli"), (10, 17, ((-5.6, -.4),), "Turkuaz"), (3, 9, ((-11.8, -.4), (2.0, 5.5)), "SariAcik")):  # ortada protokol ve koltuklu bloklar
            for i in range(i0, i1):
                for a, b in blk: kutu((U(i) - .32 + (.02 if c == "Turkuaz" else 0), (a + b) / 2, st(i) + .22 + (.03 if c == "Turkuaz" else 0)), (.42, b - a, .42), c, uzak=False)
        # ara merdivenler ve iki çıkış ağzı
        for y in (-41, -27, -13, 1, 15, 29):
            for i in range(n - 1):
                a = U(i)
                if v(alt, a - D) is None or not v(alt, a - D) + 1 < y < v(ust, a - D) - 1: break
                kutu((a - D * .25, y, st(i) + egim * D / 4 + .005), (D / 2, 1.15, egim * D / 2), "GriAcik", uzak=False)
            for i in range(2, n - 2, 3):   # merdivenin ortasında kesik küpeşteler
                u0, u1 = U(i), U(i + 2)
                if v(alt, u1 - D) is None or not v(alt, u1 - D) + 1.2 < y < v(ust, u1 - D) - 1.2: break
                [yk((u, y, st(k) + .5), (.045, .045, 1.0), "Turkuaz") for u, k in ((u0 - .3, i), (u1 - .3, i + 2))]; cubuk((u0 - .3, y, st(i) + 1.0), (u1 - .3, y, st(i + 2) + 1.0), .028, "Turkuaz")
        for y in (-20, 8):   # çıkış ağızları
            kutle([(.6, y - 1.7), (5.2, y - 1.7), (5.2, y + 1.7), (.6, y + 1.7)], 1, 3.1, taban=st(7) - .3, cephe=None, kenar={1: cephe("koyu", ara=3, en=1.7, boy=2.3, den=.35, say=1, denizlik=False)}, cati="DuzCati", parapet=.35, esya=False); zt = st(7) + 2.8
            korkuluk([(.75, y - 1.55), (5.05, y - 1.55), (5.05, y + 1.55), (.75, y + 1.55)], zt + .3, .7, "Turkuaz", ara=1.6); yk((5.24, y, zt - .1), (.08, 3.5, .5), "Turkuaz"); yazi("ÇIKIŞ", 5.29, y, zt - .1, .3, "Beyaz", yon=0, kalin=.01); [yk((5.22, y + s * 1.05, st(7) + 1.1), (.1, .24, 2.6), "BeyazKirli") for s in (-1, 1)]
        # sahaya bakan ön duvarın üstü: levhalar, su basman, gazeteci masası
        for i, c in enumerate(("Beyaz", "MaviAcik", "Beyaz", "Turkuaz", "Beyaz", "MaviAcik")): a = (-48.4, -39.2, -25.2, -11.2, 2.8, 16.8)[i]; yk((11.65, a + 5.4, .52), (.04, 6.2 if i else 5.6, .8), c)
        for y in (-9.0, 3.0): yk((U(21), y, st(21) + .82), (.5, 3.6, .06), "Ahsap"); [yk((U(21), y + s * 1.6, st(21) + .4), (.4, .06, .8), "GriOrta") for s in (-1, 1)]; [yk((U(22) - .1, y - 1.2 + .8 * i, st(22) + .28), (.4, .45, .5), "Mavi") for i in range(4)]
        for a, b in ((-49, -42.2), (-39.8, -28.2), (-25.8, -14.2), (-11.8, -.2), (2.2, 13.8), (16.2, 27.8), (30.2, 43.3)): korkuluk([(11.62, a), (11.62, b)], 0, 1.1, "Beyaz", ara=2.4)
        kafes_direk(14.4, 46.5, 25, 190); kafes_direk(14.4, -52.3, 25, 170)


# ================================================================ MOSQUE (II. Selim Camii)
@bina("MOSQUE")
def cami():
    with yerel(-455, 71, 74):  # yerel eksen: alçak köşeler 0, 90, 180, 270 derecede, yüksek orta noktalar 45, 135, ...
        P = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a))); C = "Kiremit_Cati"; zt, zk, zo, rk, ro = 14.4, 1.9, 6.3, 20.6, 17.4; wk = 1.35
        dz = lambda r: zt + (zk - zt) * r / rk
        def kose(a, s, r=rk, k=1.0): x, y = r, s * wk * k * r / rk; c, d = math.cos(math.radians(a)), math.sin(math.radians(a)); return (x * c - y * d, x * d + y * c)
        for a in (0, 90, 180, 270):
            for s in (1, -1):  # sekiz çatı levhası
                m = (*P(ro, a + 45 * s), zo); k = (*kose(a, s), zk); t = (0, 0, zt); f = [t, k, m] if s > 0 else [t, m, k]; yuzey(f, "Kahve", True)
                for j in range(1, 9):  # çatıdaki kenet çizgileri
                    q = j / 9; u = [k[i] + (m[i] - k[i]) * q for i in range(3)]; w = [t[i] + (u[i] - t[i]) * .02 for i in range(3)]; cubuk((*w[:2], w[2] + .03), (*u[:2], u[2] + .03), .03, "KahveKoyu")
                al = .95; b = lambda p: (p[0], p[1], p[2] - al); f = [b(k), b(m), m, k] if s > 0 else [b(m), b(k), k, m]; yuzey(f, "Kiremit", False)
                # içeri çekik beyaz duvar ve saçak altı
                r1, r2 = 17.3, 14.9; k2, m2 = kose(a, s, r1), P(r2, a + 45 * s); hk, hm = dz(r1) - .15, zt + (zo - zt) * r2 / ro - .15
                f = [(*k2, hk - .3), (*m2, hm - .3), b(m), b(k)]; yuzey(f if s > 0 else f[::-1], "BeyazKirli")
                L = math.dist(k2, m2); A_, B_ = (k2, m2) if s > 0 else (m2, k2); kapida = (a, s) in ((0, 1), (90, -1)); tab = (a, s) == (0, 1); ust = lambda q: hk + (hm - hk) * q - .3; g5 = L / 5
                # alt kuşak: derin dar pencereler; üst kuşak: çatıyla yükselen cam şerit; aralarda duvar payandaları
                yer = [q for q in range(5) if not (kapida and q > 3) and not (tab and q > 0)]; F = [((q + .5) * g5 if s > 0 else L - (q + .5) * g5, .95, .62, 1.75, "dar_uzun", dict(gir=.3, renk="BeyazKirli")) for q in yer]
                yuvali(A_, B_, 0, 3.05, F, "Beyaz", "BejTas", .45); q3 = [(*k2, 3.05), (*m2, 3.05), (*m2, hm), (*k2, hk)]; yuzey(q3 if s > 0 else [q3[1], q3[0], q3[3], q3[2]], "Beyaz", True)
                with duvarda(A_, B_) as L_:
                    yk((.05, L / 2, 3.05), (.1, L, .14), "BeyazKirli"); y_ = lambda q: q * L if s > 0 else L - q * L
                    for j in range(1, 6):   # üst cam şeridi, iki payanda arasında
                        q0, q1 = (j - 1) / 5 + .035, j / 5 - .035; z0_, z1_ = ust(q0) - .28, ust(q1) - .28
                        if min(z0_, z1_) < 3.75 or (kapida and j > 4): continue
                        f = [(.03, y_(q0), 3.4), (.03, y_(q1), 3.4), (.03, y_(q1), z1_), (.03, y_(q0), z0_)]; yuzey(f if s > 0 else [f[1], f[0], f[3], f[2]], "Antrasit"); o = (q0 + q1) / 2; yk((.05, y_(o), (3.4 + (z0_ + z1_) / 2) / 2), (.05, .06, (z0_ + z1_) / 2 - 3.4), "GriAcik"); yk((.06, y_(o), 3.38), (.12, (q1 - q0) * L + .08, .07), "BeyazKirli"); cubuk((.06, y_(q0), z0_ + .02), (.06, y_(q1), z1_ + .02), .035, "BeyazKirli")
                    for j in range(0 if s else 0, 6):
                        if kapida and j == 5 or tab and j in (3, 4): continue
                        q = min(max(j / 5, .012), .988); yk((.13, y_(q), ust(q) / 2), (.26, .26, ust(q)), "Beyaz")
                # saçak: alın üstünde damlalık, altında dudak, tavanda mertekler
                for dz_, r_, c_ in ((.03, .07, "KahveKoyu"), (-al - .02, .05, "BeyazKirli")): cubuk((k[0], k[1], k[2] + dz_), (m[0], m[1], m[2] + dz_), r_, c_)
                for j in range(1, 8): q = j / 8; u0, u1 = ara_nokta(k2, m2, q), ara_nokta(k, m, q); cubuk((*u0, ust(q) - .02), (*u1, k[2] + (m[2] - k[2]) * q - al - .02), .07, "Beyaz")
            # sırt boyunca genişleyen koyu cam şerit, köşede yere inen beyaz payanda
            f = [(*P(.02, a), zt + .02), (*kose(a, -1), zk + .02), (*kose(a, 1), zk + .02)]; yuzey(f, "Antrasit", True)
            for q in (.2, .3, .4, .5, .6, .7, .8, .9): r = rk * q; cubuk((*kose(a, -1, r), dz(r) + .05), (*kose(a, 1, r), dz(r) + .05), .05, "GriAcik")
            for s in (1, -1): cubuk((*P(.3, a), zt + .06), (*kose(a, s), zk + .06), .08, "KahveKoyu"); cubuk((*P(.3, a), zt + .05), (*kose(a, s * .33), zk + .05), .05, "Siyah")
            for s in (1, -1): f = [(*kose(a, s, 17.0), 0), (*kose(a, s, 24.0, .86), 0), (*kose(a, s, rk, 1.0), zk), (*kose(a, s, 17.0), dz(17.0) - .2)]; yuzey(f[::-1] if s > 0 else f, "Beyaz", True)
            yuzey([(*kose(a, -1, 24, .86), 0), (*kose(a, 1, 24, .86), 0), (*kose(a, 1), zk + .01), (*kose(a, -1), zk + .01)], "Beyaz", True)
        K._S["plan"].append(([K._g(P(17.4 if i % 2 else 20.6, 45 * i)) for i in range(8)], [], 0, 14)); silindir(0, 0, zt - .25, zt + .35, .45, "Kahve", n=10); silindir(0, 0, zt + .35, zt + 1.7, .1, "Altin", n=8); silindir(0, 0, zt + .7, zt + 1.05, .3, "Altin", n=10, r2=.1); disk(0, 0, zt + 2.0, .34, 45, "Altin", n=14, r0=.2); disk(0, 0, zt + 2.0, .34, 225, "Altin", n=14, r0=.2)
        with yerel(0, 0, 45):  # kuzey kuzeybatıdaki kapı
            x = 14.9; [kutu((x + .5, s * 1.98, 2.6), (1.6, .64, 5.2), "Beyaz", kati=True) for s in (-1, 1)]; kutu((x + .5, 0, 4.55), (1.6, 3.4, 1.3), "Beyaz", kati=True); kutu((x + .12, 0, 2.1), (.5, 3.4, 4.2), "Beyaz", kati=True); plaka(dik(x - .3, -2.55, x + 1.55, 2.55), 5.2, 5.36, "BeyazKirli")   # derin taçkapı
            yk((x + 1.33, 0, 4.55), (.06, 3.0, .9), "Kahve"); [yk((x + 1.37, -1.3 + .52 * i, 4.55), (.05, .07, .9), "KahveKoyu") for i in range(6)]; [yk((x + 1.32, s * 1.98, 2.0), (.06, .36, 3.4), "BejTas") for s in (-1, 1)]
            with yerel(x + .37, 0, 0):   # ahşap çift kapı: kafesli tepe camı, geçme tablalar
                yk((.03, 0, 1.75), (.08, 2.9, 2.9), "KahveKoyu"); yk((.08, 0, 3.55), (.06, 2.9, .75), "Antrasit"); [yk((.12, -1.35 + .3 * i, 3.55), (.05, .05, .75), "Ahsap") for i in range(10)]; [yk((.12, 0, z), (.05, 2.9, .06), "Ahsap") for z in (3.2, 3.55, 3.9)]
                for s in (-1, 1):
                    yk((.09, s * .7, 1.72), (.07, 1.3, 2.74), "Kahve"); [yk((.14, s * .7 + i * .3, z), (.05, .48, h_), "Ahsap") for i in (-1, 1) for z, h_ in ((.85, .8), (1.75, .7), (2.6, .7))]; yk((.18, s * .14, 1.55), (.06, .05, .5), "Altin")
            aplik_ = [yk((x + 1.38, s * 1.98, 3.95), (.16, .2, .34), "Altin") for s in (-1, 1)]
            plaka(dik(x + 1.25, -3.2, x + 3.6, 3.2), 0, .3, "BejTas", ust="TasDoseme", kati=True); merdiven(x + 3.6, 0, 5, 1, 0, yuk=.15, renk="BejTas"); yk((x + 1.02, 0, .16), (.5, 3.4, .32), "BejTas")
            for s in (-1, 1): yk((x + 1.65, s * 2.75, .72), (.42, .9, .06), "Ahsap"); [yk((x + 1.65, s * 2.75 + q * .38, .5), (.38, .06, .4), "Kahve") for q in (-1, 1)]
            for s in (-1, 1): silindir(x + 2.0, s * 2.7, .3, .75, .3, "Beton", n=10)
        with yerel(*ara_nokta(kose(0, 1, 17.3), P(14.9, 45), .62), yonu(kose(0, 1, 17.3), P(14.9, 45))):
            kutu((.42, 0, 2.27), (.1, 5.0, 2.1), "Beyaz"); [yk((.2, s * 2.2, 2.27), (.4, .1, .1), "Metal") for s in (-1, 1)]
            for i, t in enumerate(("II. SELİM CAMİİ", "İSLAMİ KÜLTÜR MERKEZİ", "SELIM II MOSQUE", "ISLAMIC CULTURAL CENTER")): yazi(t, .48, 0, 2.97 - .46 * i, .27, "Siyah", yon=0, kalin=.03)
    with yerel(-460.5, 40, 0):  # üçgen kesitli beyaz minare
        h = 30; r = 2.6; Q = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (80, 200, 320)]; Z = (h, h - 4.2, h - 2.6)
        for i in range(3): j = (i + 1) % 3; yuzey([(*Q[i], 0), (*Q[j], 0), (*Q[j], Z[j]), (*Q[i], Z[i])], "Beyaz", True)
        yuzey([(*Q[i], Z[i]) for i in range(3)], "BeyazKirli"); K._S["plan"].append(([K._g(p) for p in Q], [], 0, h)); plaka(cokgen(0, 0, 3.6, 3, 80), 0, .4, "Beyaz", kati=True)
        for i in range(3):   # döküm derzleri ve köşe pahları
            j = (i + 1) % 3
            with duvarda(Q[i], Q[j]) as L: [yk((.012, L / 2, z), (.05, L - .1, .05), "GriAcik") for z in np.arange(3.4, min(Z[i], Z[j]) - .4, 3.1)]
            cubuk((*Q[i], Z[i]), (*Q[j], Z[j]), .09, "BeyazKirli")
        for i in (0, 2):  # iki yüzde yerden yükselen, ucu sivrilen turuncu burun; üstünde ses penceresi ve hoparlör
            j = (i + 1) % 3
            with duvarda(Q[i], Q[j]) as L:
                a, b, c = (0, L * .24, .4), (0, L * .76, .4), (1.05, L / 2, .4); T_ = (.02, L / 2, 25.0); yuzey([a, c, T_], "Kiremit"); yuzey([c, b, T_], "Kiremit"); cubuk((1.05, L / 2, .4), T_, .03, "TuruncuKoyu")
                yk((.04, L / 2, 26.1), (.08, .62, 1.5), "BeyazKirli"); yk((.085, L / 2, 26.1), (.03, .44, 1.32), "Siyah"); [yk((.1, L / 2, 25.6 + .25 * q), (.05, .44, .05), "GriAcik") for q in range(5)]
                for s in (-1, 1): silindir(.42, L / 2 + s * .75, 24.9, 25.3, .1, "GriAcik", n=8, r2=.26, uzak=False); yk((.18, L / 2 + s * .75, 24.95), (.36, .06, .06), "Metal")
        with duvarda(Q[1], Q[2]) as L: yk((.03, L / 2, 1.5), (.1, 1.3, 2.4), "BeyazKirli"); yk((.08, L / 2, 1.45), (.06, 1.0, 2.1), "Kahve"); yk((.13, L / 2 + .35, 1.45), (.05, .12, .03), "Altin"); yk((.35, L / 2, 2.8), (.7, 1.6, .1), "BeyazKirli"); [yk((.03, L / 2, z), (.08, .5, 1.1), "Antrasit") for z in (6.5, 12.7, 18.9)]
        silindir(*Q[0], h - .2, h + 1.6, .05, "Altin", n=6, uzak=False); silindir(*Q[0], h + .5, h + .8, .16, "Altin", n=8, r2=.05, uzak=False); disk(*Q[0], h + 1.85, .24, 45, "Altin", n=12, r0=.15); disk(*Q[0], h + 1.85, .24, 225, "Altin", n=12, r0=.15)


# ================================================================ FABRIKA
def _atolye_cephe(Y):
    # Fabrika salonu. Son üç alın açıkta, ilk ikisinin önünde dükkânlar var.
    for i, (a, b) in enumerate(zip(Y, Y[1:])):
        y = (a + b) / 2
        t = 6.4 + .18 * (b - a)
        _kaplama(-4.875, y, t + .015, 49.89, .38, .135, "GriMavi")
        for yon, x in ((0, 19.85), (180, -29.60)):
            with yerel(x, y, yon):
                for s in (-1, 1):
                    cubuk((.167, 0, t), (.167, s * (b - a) / 2, 6.40), .106, "MaviKoyu")
                _kaplama(.073, 0, 6.29, .20, b - a, .245, "MaviKoyu")
                if b - a > 12:
                    _menfez(.0, 0, 7.21, 2.44, .80)
        if a >= -9.1:
            # Yüksek şerit pencereler, havalandırma kasetleri ve dışarı alınmış emiş kanalı.
            li, hi = max(a, -5.55) + .7, b - .7
            w = (hi - li) / (3 if hi - li > 12 else 2)
            for j in range(round((hi - li) / w)):
                merkez = li + w * (j + .5)
                p = [(*K._g((19.925, merkez + s * (w - .54) / 2)), K._z(z))
                     for s, z in ((-1, 3.79), (1, 3.79), (1, 5.10), (-1, 5.10))]
                K._pencere(K._S["L0"], "serit", p)
                _kaplama(20.01, merkez, 5.23, .45, w - .20, .18, "MaviKoyu")
                _kaplama(19.97, merkez, 3.68, .28, w - .25, .16, "BetonKoyu")
            _kaplama(19.904, (li + hi) * .5, .76, .14, hi - li + 1.3, 1.50, "GriMavi")
            _menfez(19.88, hi - 1.45, 2.40, 2.18, 1.06)
            _kaplama(20.13, li + .24, 2.41, .55, .81, 1.49, "GriAcik")
            _pano(20.414, li + .24, 2.43, .664, 1.24, "GriKoyu")
            _kaplama(20.15, (li + hi) * .5, 3.23, .14, hi - li, .14, "Metal")
    for y in (-5.46, 5.90, 20.90, 27.49):
        _kaplama(19.98, y, 3.16, .32, .38, 6.32, "BetonKoyu")
        silindir(20.205, y, .14, 6.26, .088, "MaviKoyu", n=8, uzak=False)
        for z in (.48, 3.15, 5.93):
            _kaplama(20.20, y, z, .22, .21, .081, "Metal")
    # İki uzun duvarda çelik akslar ve pencere altındaki yatay gölge.
    for s, y in ((-1, -39.1), (1, 27.7)):
        with yerel(-4.86, y, s * 90):
            for z, h, c in ((.58, 1.13, "GriMavi"), (3.40, .12, "BetonKoyu"),
                             (4.88, .16, "MaviKoyu"), (6.27, .24, "MaviKoyu")):
                _kaplama(.092, 0, z, .31 if z > 4.7 else .20, 49.57, h, c)
            for j in range(10):
                u = (j - 4.5) * 5.2
                _kaplama(.131, u, 3.24, .29, .36, 6.43, "BeyazKirli")
                _kaplama(.291, u, 3.24, .075, .145, 6.43, "GriMavi")
            for j in (-3, 0, 3):
                _menfez(0, j * 5.2, 2.02, 2.74, .84)
                _kaplama(.39, j * 5.2, 5.81, .63, .75, .13, "Antrasit")
                _kaplama(.56, j * 5.2, 5.716, .31, .57, .07, "Krem")
    # Batı yükleme kapısının mevcut panjuruna kepenk dişleri ve raylar.
    with yerel(-29.6, 13.4, 180):
        for z in range(15):
            _pano(.139, 0, .31 + z * .263, 3.76, .055, "GriOrta")
        for s in (-1, 1):
            _kaplama(.17, 2.02 * s, 2.21, .32, .27, 4.41, "MaviKoyu")
            for j in range(4):
                _pano(.341, 2.02 * s, .27 + j * .37, .26, .16, "Hardal")
            cubuk((.11, s * 1.97, 5.5), (1.8, s * 1.97, 4.59), .044, "GriKoyu")
        _kaplama(1.02, 0, 4.48, 2.08, 5.18, .21, "GriMavi")
        _kaplama(2.056, 0, 4.47, .095, 5.23, .24, "MaviKoyu")
    # Girişte saçak alnı ile dükkan modüllerini ayıran dikmeler.
    _kaplama(45.02, -18.75, 3.79, .15, 40.6, .22, "MaviKoyu")
    _kaplama(43.53, -18.75, 6.37, .46, 40.62, .20, "BeyazKirli")
    _kaplama(43.49, -18.75, 7.88, .33, 40.62, .19, "MaviKoyu")
    for j in range(6):
        y = -36 + 7 * j
        _kaplama(43.75, y, 3.74, .90, 5.38, .065, "GriAcik")
        for s in (-1, 1):
            cubuk((43.48, y + 2.77 * s, 4.45), (44.93, y + 2.77 * s, 3.93), .041, "Antrasit")
    for y in (-38.78, -33.45, -29.04, -24.63, -20.23, -15.82, -11.43, -6.10, 1.30):
        _kaplama(43.51, y, 1.86, .27, .24, 3.72, "GriOrta")
    # Dış merdivenin bulunduğu taraftaki servis hacmi.
    for y in (-29.47, -19.40, -9.4, .60):
        _kaplama(-40.87, y, 2.35, .19, .37, 4.68, "GriMavi")
    _kaplama(-40.89, -16.05, 4.71, .28, 46.31, .22, "MaviKoyu")


@bina("FABRIKA")
def fabrika():
    with yerel(-379.1, 113.7, 16.33):
        D = "Beyaz"; se = cephe("serit", ara=5.2, en=4.0, boy=1.1, den=3.6, denizlik=False, perde=0); H = 6.4; Y = [-39.1, -24.1, -9.1, 5.9, 20.9, 27.7]
        kutle([(-29.55, -39.1), (19.85, -39.1), (19.85, 27.7), (-29.6, 27.7)], 1, H, duvar=D, cephe=se, kenar={1: None}, cati=None, parapet=0, esya=False)
        for a, b in zip(Y, Y[1:]): besik(dik(-29.6, a, 19.85, b), H, 2.7 * (b - a) / 15, "Trapez", .12, D)
        for y in (-16.6, 13.4): pencere(-29.58, y, .05, 4.0, 4.2, "koyu", 180); kutu((-29.68, y, 2.2), (.1, 3.8, 4.1), "Gri")
        for x in range(-24, 18, 8): [silindir(x, y + 7.5, H + 2.5, H + 3.3, .5, "Metal", n=10, uzak=False) for y in Y[:4]]
        a2 = cephe("serit", ara=4.4, en=3.4, boy=1.2, den=1.0); dk = cephe("vitrin", ara=4.4, en=3.7, boy=2.6, den=.3, denizlik=False); tek = cephe("ikili", ara=4.6, en=2.2, boy=1.5)
        kutle(dik(-40.8, -39.1, -29.6, 7), 1, 4.2, duvar=D, cephe=cephe("ikili", ara=5, en=2.2, boy=1.4, den=1.2), kenar={1: None}, parapet=.6); kutle(dik(19.87, -39.1, 43.4, -5.8), 2, 3.6, duvar=D, kenar={0: [dk, a2], 1: [dk, a2], 2: tek, 3: None}, parapet=.8); kutle(dik(35.4, -5.78, 43.4, 1.6), 2, 3.6, duvar=D, kenar={0: None, 1: [dk, a2], 2: a2, 3: tek}, parapet=.8, esya=False)
        for i, (t, c) in enumerate((("KIRTASİYE", "Mavi"), ("FOTOKOPİ", "Yesil"), ("KAFE", "Kahve"), ("BERBER", "Bordo"), ("MARKET", "Kirmizi"), ("ECZANE", "Yesil"))): y = -36 + 7.0 * i; kutu((43.5, y, 3.3), (.14, 5.6, .7), c); yazi(t, 43.6, y, 3.3, .42, "Beyaz", yon=0)
        sacak(dik(43.4, -39, 45.0, 1.5), 3.75, .16)
        kutu((31, -38.4, 8.05), (14, .1, .12), "Metal"); [kutu((25 + 4 * i, -38.4, 8.4), (.1, .1, 1.6), "Metal") for i in range(4)]; yazi("TUBE LTD.", 31, -38.5, 9.3, 1.7, "Mavi", yon=270, kalin=.15); yazi("TUBE LTD.", 31, -38.3, 9.3, 1.7, "Mavi", yon=90, kalin=.15)
        kol((26.0, -4.6), (32.4, -4.6), 1.3, 0, 3.6, basamak=16); kutu((33.7, -4.6, 3.5), (2.6, 1.8, .2), "Beton", kati=True); korkuluk([(35, -3.7), (32.4, -3.7)], 3.6, 1.0, "Mavi"); cubuk((26, -3.95, 1), (32.4, -3.95, 4.6), .035, "Mavi"); pencere(33.7, -5.8, 3.6, 1.1, 2.1, "kapi", 90)
        _atolye_cephe(Y)


# ================================================================ TECHNICALWORKS
@bina("TECHNICALWORKS")
def teknik():
    """Teknik İşler: önü iki katlı düz damlı ofis (üst katı hafif çıkma, master plan fotoğrafı 30), arkası mavi alınlı sac çatılı atölye."""
    with yerel(-273.1, 110.2, 15.89):
        W, G, M_ = "Beyaz", "BeyazKirli", "Mavi"; H = 6.5; sv = dict(gir=.2, renk=G); pz = lambda s, z, w=1.8, b=1.5, tip="uclu", **o: (s, z, w, b, tip, {**sv, **o})
        # atölye: çelik aks araları, altta pencere, üstte bant; doğuda kepenk
        A = [((20.4, 11.5), (-13, 11.5), 9), ((-13, -5.98), (20.4, -5.98), 9)]
        for i, (a, b, n) in enumerate(A):
            L = math.dist(a, b); g = L / n; F = []
            for j in range(n):
                s = g * (j + .5); F.append(pz(s, 4.25, 2.2, 1.4, "ikili", klima=not i and j in (1, 4, 7) and .4))
                if not i: F.append(pz(s, .05, 1.0, 2.3, "KAPI", boya=M_) if j in (3, 6) else pz(s, 1.0, 2.2, 1.5, "ikili", klima=j == 1 and -.4))
            yuvali(a, b, 0, H, F, W, "BetonKoyu", .35)
            with duvarda(a, b):
                for j in range(n + 1): yk((.08, min(max(g * j, .15), L - .15), H / 2), (.16, .3, H - .1), G)
                kutu((.05, L / 2, 3.35), (.12, L, .2), M_); kutu((.05, L / 2, H - .4), (.1, L, .5), M_); dere(-.3, L + .45, H - .28, .42, M_)
                for j in (1, 4, 7): inis(g * j + .25, 0 if not i else 3.2, H - .55, .14, .055, M_)
                if not i: [(tente(g * (j + .5), 2.75, 1.7, .9, M_), kutu((.45, g * (j + .5), 2.5), (.8, 1.6, .1), M_)) for j in (3, 6)]; [yk((.45, g * (j + .5), .04), (.9, 1.5, .08), "Beton") for j in (3, 6)]; izgara(g * 8.5, 2.95, 1.3, .5); dolap(g * 3 + .75, .5, .8, 1.2)
        yuvali((20.4, -5.98), (20.4, 11.5), 0, H, [(8.98, .05, 3.4, 3.3, "KEPENK", dict(gir=.35, renk=G, boya=M_)), (3.2, .05, 1.0, 2.3, "KAPI", dict(sv, boya=M_)), pz(5.4, 1.2, 1.3, 1.3, "ikili"), pz(13.2, 1.0, 2.2, 1.5, "ikili"), pz(3.6, 4.3, 2.2, 1.3, "ikili"), pz(8.98, 4.3, 2.2, 1.3, "ikili"), pz(14.3, 4.3, 2.2, 1.3, "ikili")], W, "BetonKoyu", .35)
        K._S["plan"].append(([K._g(p) for p in dik(-13, -5.98, 20.4, 11.5)], [], K._z(0), K._z(H))); besik([(20.4, 11.5), (-13, 11.5), (-13, -5.98), (20.4, -5.98)], H, 2.1, "Trapez", .45, W, M_); yk((3.7, 2.76, H + 2.12), (34.3, .5, .1), M_)
        with duvarda((20.4, -5.98), (20.4, 11.5)) as L:
            [yk((.08, s, H / 2), (.16, .3, H - .1), G) for s in (.15, 6.6, 11.4, L - .15)]; kutu((.12, 8.74, 7.05), (.14, 7.6, .74), G); yazi("TEKNİK İŞLER MÜDÜRLÜĞÜ", .2, 8.74, 7.05, .42, "Lacivert", yon=0); izgara(8.74, 7.85, 1.5, .5); kutu((.95, 8.98, 3.62), (1.9, 5.2, .14), "Beyaz"); kutu((1.92, 8.98, 3.62), (.06, 5.26, .28), M_); [cubuk((.05, 8.98 + s * 2.3, 4.25), (1.7, 8.98 + s * 2.3, 3.7), .025, "Metal") for s in (-1, 1)]
            [yk((.3, 8.98 + s * 1.95, .5), (.18, .18, 1.0), "Hardal") for s in (-1, 1)]; aplik(8.98, 4.0); aplik(3.2, 2.6); yk((.45, 3.2, .04), (.9, 1.5, .08), "Beton"); dolap(15.6, .5, .8, 1.2); kutu((.05, L / 2, 3.95), (.1, L, .1), M_)
        for i in range(4):   # sac çatıda ışıklık levhaları ve havalandırma
            x = -9 + 8 * i; kc = lambda y: H + 2.1 * (1 - abs(y - 2.76) / 8.74); [yuzey([(x - .5, a, kc(a) + .05), (x + .5, a, kc(a) + .05), (x + .5, b, kc(b) + .05), (x - .5, b, kc(b) + .05)], "MaviSoluk", uzak=False) for a, b in ((-4.6, 1.2), (4.3, 10.2))]; i % 2 and (silindir(x + 4, 2.76, H + 2.05, H + 2.5, .28, "GriAcik", n=10, uzak=False), silindir(x + 4, 2.76, H + 2.5, H + 2.8, .36, "Metal", n=10, r2=.1, uzak=False))
        # batıdaki iki katlı ofis: zemini parmaklıklı üç gözlü pencere, üst kat 12 cm çıkma, parçalı parapet
        P = dik(-20.4, -11.5, -13.02, 11.5); dam(P, 6.8, 7.4); O = genislet(P, .12)
        zem = {0: [pz(1.9, 1.0, klima=.6), pz(5.5, 1.0)], 2: [pz(1.9, 1.0), (5.5, .05, 1.1, 2.35, "KAPI", dict(sv, boya=M_))], 3: [pz(s, 1.0, klima=(k in (1, 4)) and .5) if k != 3 else (s, .12, 2.0, 2.6, "camkapi", dict(sv, gir=.35)) for k, s in enumerate((2.2, 5.9, 9.2, 11.5, 13.8, 17.1, 20.8))]}
        us_ = {0: [1.9, 5.5], 2: [1.9, 5.5], 3: [2.2, 5.9, 9.2, 13.8, 17.1, 20.8]}
        for e in (0, 2, 3):
            a, b = P[e], P[(e + 1) % 4]; o0, o1 = O[e], O[(e + 1) % 4]; yuvali(a, b, 0, 3.4, zem[e], W, "BetonKoyu", .35)
            yuvali(o0, o1, 3.4, 7.4, [pz(s + .12, 4.4, 1.9, 1.5, "ikili", klima=(k + e) % 3 == 1 and .4) for k, s in enumerate(us_[e])], W)
            with duvarda(o0, o1) as L: yk((.03, L / 2, 3.45), (.1, L + .06, .16), G); yk((.05, L / 2, 6.75), (.12, L + .1, .1), "GriAcik"); [yk((.05, s, 7.09), (.1, .05, .62), "GriAcik") for s in np.arange(1.2, L, 1.9)]; inis(L - .3 if e == 3 else .3, 0, 6.5, .1, .055, G)
        yuvali(P[1], P[2], 0, 7.4, [(2.6, 3.3, 1.0, 2.2, "KAPI", dict(sv, boya=M_))], W)
        for M in (K._S["L0"], K._S["L1"]): K._kapak(M, G, K._ccw([K._g(p) for p in O]), K._z(3.4), (), True)
        with duvarda(P[3], P[0]) as L:   # giriş: saçak, basamak, tabela; önünde asma çardağı
            kutu((.9, 11.5, 2.98), (1.8, 3.4, .14), W); yk((1.82, 11.5, 2.98), (.06, 3.46, .26), M_); [yk((1.65, 11.5 + s * 1.5, 1.49), (.09, .09, 2.9), "Metal") for s in (-1, 1)]; yk((.75, 11.5, .06), (1.5, 3.2, .12), "Beton"); aplik(10.1, 2.4); yk((.05, 13.0 - .35, 2.05), (.04, .0 + .3, .4), M_)
            for s in (2.4, 5.2, 8.0): yk((2.1, s, 1.25), (.07, .07, 2.5), "GriKoyu"); cubuk((.1, s, 2.75), (2.3, s, 2.5), .03, "GriKoyu")
            for x, z in ((.5, 2.72), (1.1, 2.65), (1.7, 2.58), (2.25, 2.52)): yk((x, 5.2, z), (.04, 6.2, .04), "GriKoyu")
        with duvarda(P[2], P[3]): tente(5.5, 2.8, 1.8, .9, M_); yk((.5, 5.5, .04), (1.0, 1.6, .08), "Beton")
        # güneydeki tek katlı kol ve üstündeki teras
        R = dik(-13, -11.5, 20.4, -6); dam(R, 3.2, 3.45, (2, 3)); n = 9; g = 33.4 / n
        yuvali(R[0], R[1], 0, 3.45, [pz(g * (j + .5), .9, 2.0, 1.5, "ikili", klima=j in (2, 5) and .5) if j != 4 else (g * 4.5, .1, 2.0, 2.4, "camkapi", dict(sv, gir=.35)) for j in range(n)], W, "BetonKoyu", .35); yuvali(R[1], R[2], 0, 3.45, [(2.75, .05, 1.1, 2.2, "KAPI", dict(sv, boya=M_))], W, "BetonKoyu", .35)
        with duvarda(R[0], R[1]) as L: yk((.04, L / 2, 2.95), (.1, L, .14), G); [yk((.06, g * j if 0 < j < n else abs(j * g - .16), 1.5), (.12, .28, 2.9), G) for j in range(n + 1)]; tente(g * 4.5, 2.9, 2.8, 1.1, M_); yk((.55, g * 4.5, .05), (1.1, 2.6, .1), "Beton"); inis(g * 2 + .3, 0, 2.8); inis(g * 7 + .3, 0, 2.8)
        with duvarda(R[1], R[2]): aplik(2.75, 2.5); yk((.45, 2.75, .04), (.9, 1.5, .08), "Beton")
        korkuluk([(-12.8, -11.3), (20.2, -11.3), (20.2, -6.2)], 3.45, .95, M_); [dunite(-8 + 1.5 * i, -7.2, 3.2, 270, 1 + i % 2) for i in range(4)]; su_varil(17.5, -8.0, 3.2, .55, 1.2)
        # ofis damı
        cati_hol(-15.8, 6.4, -13.3, 9.6, 6.8, 2.3, yon=180); [isitici(-16.6, y, 6.8, -90) for y in (-8.2, -4.9)]; su_varil(-18.8, -8.4, 6.8, .55, 1.2); su_varil(-18.8, -6.8, 6.8, .55, 1.2); [dunite(-18.4, -.5 + 1.5 * i, 6.8, 180, 1 + i % 2) for i in range(4)]; anten(-14.5, 8, 9.24, 2.6); canak(-15.6, 2.4, 6.8, .5); yk((-17.4, 1.5, 6.92), (.2, 6, .24), "Metal")


# ================================================================ ahşap büfeler
def _bufe_detay(a, b, ad, h, sundurma, pergola):
    # Ortak tezgâhın parçaları ve her işletmeye özgü tente / doğrama rengi.
    renk = {"EMU CAFE BREAK": "Turkuaz", "BÜFE": "Kiremit", "KAHVE": "Yesil",
            "SULTAN": "Hardal", "KAMPÜS BÜFE": "Bordo"}[ad]
    ahsap = "PanelKahve" if ad in ("KAHVE", "SULTAN") else "AhsapAcik"
    m = -.12 * b
    w = 1.25 * b
    for s in (-1, 1):
        for t in (-1, 1):
            _kaplama(s * a, t * b, h / 2, .18, .21, h + .18, "KahveKoyu")
        _kaplama(0, s * (b + .136), 1.03, a + .42, .26, .09, ahsap)
        _kaplama(0, s * (b + .18), 2.18, a + .45, .44, .13, renk)
        for t in (-1, 1):
            _kaplama(t * (a / 2 + .192), s * (b + .084), 1.60, .23, .11, 1.15, ahsap)
        # Çatıdaki sacın kesitini örten alın tahtası.
        with yerel(0, s * (b + .49), 90):
            _kaplama(0, .25, h + .18, .089, 2 * a + .31, .15, "KahveKoyu",
                      egim=-math.degrees(math.atan2(.2, 2 * a + .3)))
        if sundurma:
            cubuk((a - .10, s * (b + .48), h + .30), (a + 1.7, s * (b + .48), h - .145),
                  .066, "KahveKoyu")
            cubuk((a + 1.55, s * (b + .30), h - .88), (a + .66, s * (b + .30), h + .073),
                  .048, ahsap)
    _kaplama(-a - .38, 0, h + .075, .105, 2 * b + 1.05, .17, "KahveKoyu")
    if sundurma:
        _kaplama(a + 1.70, 0, h - .188, .09, 2 * b + 1, .185, renk)
        for i in range(-6, 7):
            _pano(a + 1.751, (b + .45) * i / 6.5, h - .188, (b + .45) / 13, .18, "Krem")
    if pergola:
        # Aralıklı bez örtüler, aralarından tezgâha ışık girer.
        for i in (0, 2, 4, 6, 8):
            y = -b + i * 2 * b / 9
            _kaplama(a + pergola * .5, y + b / 9, 2.991, pergola + .23, 2 * b / 9, .05, "Krem")
            _kaplama(a + pergola + .13, y + b / 9, 2.87, .07, 2 * b / 9, .28, "Krem")
    # Servis penceresi: katlanır kepenk, raf, fiyat levhası, bardaklar.
    _kaplama(a + .057, m, .54, .14, w + .19, .74, "KahveKoyu")
    for i in range(5):
        _pano(a + .139, m, .27 + .132 * i, w + .123, .109, ahsap)
    _kaplama(a + .433, m, .948, .056, w + .27, .108, renk)
    _kaplama(a + .17, m, 2.22, .39, w + .26, .19, ahsap)
    _kaplama(a + .285, m, 2.11, .117, w - .18, .046, "SariAcik")
    for y in (m - .293 * w, m + .272 * w):
        _kaplama(a + .14, y, 1.565, .123, .08, 1.13, "KahveKoyu")
    y = m - .392 * w
    _kaplama(a + .155, y, 1.59, .06, .178 * w, .835, ahsap)
    _pano(a + .191, y, 1.59, .159 * w, .759, "YesilKoyu")
    for i in range(5):
        _pano(a + .198, y - .018 * w, 1.82 - i * .115, (.079 + .018 * (i % 2)) * w, .02, "BeyazKirli")
        _pano(a + .198, y + .054 * w, 1.82 - i * .115, .024 * w, .02, "SariAcik")
    for i in range(3):
        y = m + .142 * w + i * .136
        silindir(a + .309, y, 1.002, 1.17, .046, "Krem", n=7, r2=.059, uzak=False)
        silindir(a + .309, y, 1.17, 1.192, .062, renk, n=7, uzak=False)
    # Arkada sayaç kutusu, ızgara, elektrik hattı.
    with yerel(-a, 0, 180):
        _menfez(.08, -.52 * b, 1.86, min(1.42, b * .41), .72)
        _kaplama(.172, .36 * b, 1.42, .217, .70, .84, "GriAcik")
        _pano(.29, .36 * b, 1.538, .45, .205, "Antrasit")
        _kaplama(.126, .36 * b, (h + 1.82) / 2, .076, .062, h - 1.80, "Metal")
        _kaplama(.135, b - .29, h * .5, .134, .132, h, "GriOrta")
    # Şişe dolaplarının rafları ve kutuları camın hemen önündeki palet yüzeyleri.
    for s in (-1, 1):
        y = s * (b * .55 if pergola else b + .42)
        x = a + (.743 if pergola else -.157)
        _kaplama(x, y, 1.806, .047, .55, .124, "BeyazKirli")
        for j in range(4):
            z = .42 + j * .307
            _pano(x, y, z, .487, .021, "GriAcik")
            for i in range(4):
                c = ("Kirmizi", "MaviAcik", "Yesil", "Turuncu")[(i + j) % 4]
                _pano(x, y - .181 + .12 * i, z + .104, .084, .176, c)


def bufe(cx, cy, don, a, b, ad, govde="Kahve", tabela=("Beyaz", "Bordo"), h=2.7, sundurma=True, yuksek=False, pergola=0):
    with yerel(cx, cy, don):  # +x ön yüz
        kutle(dik(-a, -b, a, b), 1, h, duvar=govde, cephe=None, cati="Trapez", parapet=.12, bant=None, esya=False)
        for s in (-1, 1): [kutu((0, s * (b + .02), .25 + .3 * i), (2 * a + .06, .05, .05), "KahveKoyu", uzak=False) for i in range(int((h - .3) / .3))]
        [kutu((-a - .02, 0, .25 + .3 * i), (.05, 2 * b + .06, .05), "KahveKoyu", uzak=False) for i in range(int((h - .3) / .3))]
        pencere(a, -.12 * b, 1.0, 1.25 * b, 1.15, "vitrin", 0, "KahveKoyu"); kutu((a + .2, -.12 * b, .96), (.45, 1.35 * b, .08), "Ahsap"); pencere(a, .78 * b, .05, .75, 2.0, "kapi", 0, "KahveKoyu"); [pencere(0, s * (b + .04), 1.1, a, .9, "koyu", 90 * s) for s in (-1, 1)]
        yuzey([(a - .1, b + .5, h + .35), (-a - .4, b + .5, h + .15), (-a - .4, -b - .5, h + .15), (a - .1, -b - .5, h + .35)], "Trapez", cift=True); yuzey([(a - .1, -b - .5, h + .35), (a + 1.7, -b - .5, h - .1), (a + 1.7, b + .5, h - .1), (a - .1, b + .5, h + .35)], "Trapez", cift=True) if sundurma else None
        if sundurma: kolonlar([(a + 1.55, -b - .3), (a + 1.55, b + .3)], 0, h - .1, .1, govde)
        z = h + (.95 if yuksek else .42); x = a + .15 if yuksek else a + 1.72; kutu((x, 0, z), (.1, 2 * b * .92, .7), tabela[0]); yazi(ad, x + .06, 0, z, .36, tabela[1], yon=0); [kutu((a - .05, s * b * .7, h + .5), (.08, .08, 1.0), "KahveKoyu", uzak=False) for s in ((-1, 1) if yuksek else ())]
        for s, c in ((-1, "Kirmizi"), (1, "Beyaz")): y = s * (b + .42) if not pergola else s * (b * .55); X = a - .5 if not pergola else a + .4; kutu((X, y, .95), (.62, .62, 1.9), c); kutu((X + .32, y, 1.05), (.03, .5, 1.4), "Lacivert", uzak=False)
        if pergola:
            kolonlar([(a + pergola, y) for y in (-b, 0, b)], 0, 2.7, .18, "Kahve"); kutu((a + pergola, 0, 2.75), (.16, 2 * b + .6, .2), "Kahve"); [kutu((a + pergola / 2, -b + 2 * b * i / 9, 2.9), (pergola + .8, .1, .14), "Kahve", uzak=False) for i in range(10)]
            for x, y in ((a + 1.9, -b * .5), (a + 3.1, b * .35)): silindir(x, y, 0, .72, .16, "BejTas", n=8); silindir(x, y, .72, .82, .55, "BejTas", n=12); [silindir(x + 1.0 * math.cos(q), y + 1.0 * math.sin(q), 0, .45, .22, "BejTas", n=8) for q in (.6, 2.2, 3.8, 5.4)]
        else: [(silindir(a + 3.0, y, 0, 2.5, .035, "Metal", n=6, uzak=False), silindir(a + 3.0, y, .7, .76, .45, "Ahsap", n=10), silindir(a + 3.0, y, 1.15, 2.45, .24, "Bej", n=8, r2=.05), kutu((a + 3.0, y - .85, .44), (1.3, .34, .06), "Ahsap"), kutu((a + 3.0, y - .85, .2), (1.1, .1, .42), "KahveKoyu", uzak=False)) for y in (-b * .6, b * .8)]
        _bufe_detay(a, b, ad, h, sundurma, pergola)


@bina("WOODENKIOSK")
def bufe_a(): bufe(192.9, -408.8, 37.26, 2.9, 2.9, "EMU CAFE BREAK", "Kahve", ("KahveKoyu", "Beyaz"))


@bina("KIBHAS")
def kibhas():  # havaalanı servis bürosu: beyaz tek kat, mavi yeşil tabela, yeşil ilan panosu, önünde mavi bank
    with yerel(-134, 106, 110):
        kutle(dik(-2.8, -4.4, 2.8, 4.4), 1, 3.0, duvar="Beyaz", cephe=cephe("ikili", ara=2.6, en=1.4, boy=1.2, den=1), kenar={1: None}, parapet=.15, bant=None, esya=False); plaka(dik(-3.2, -5, 4.6, 5), 0, .14, "BejTas", kati=True)
        camcephe([(2.86, -1.0), (2.86, 4.0)], .14, 2.35, "camkapi", 1.6, 3); kutu((3.0, 1.55, 3.05), (.24, 5.7, 1.1), "Beyaz"); kutu((3.0, -2.85, 3.05), (.24, 3.1, 1.1), "Yesil"); yazi("KIBHAS", 3.14, 2.0, 3.25, .62, "MaviOkul", 0, .04); yazi("AIRPORT SHUTTLE SERVICE", 3.14, 2.0, 2.78, .2, "MaviOkul", 0, .02); yazi("ONLINE", 3.14, -2.85, 3.05, .4, "Beyaz", 0, .03)
        kutu((2.9, -2.75, 1.45), (.1, 2.9, 1.7), "YesilAcik"); yazi("KIBHAS", 2.97, -2.75, 1.95, .42, "MaviOkul", 0, .02); [yazi(m, 2.97, -2.75, 1.5 - i * .24, .17, "Beyaz", 0, .02) for i, m in enumerate(("easy and fast", "transfer to the", "airport!"))]
        kutu((3.7, -2.9, .5), (.45, 1.7, .06), "MaviOkul"); kutu((3.5, -2.9, .76), (.06, 1.7, .5), "MaviOkul"); [kutu((3.7, -2.9 + s * .7, .3), (.4, .06, .4), "Metal", uzak=False) for s in (-1, 1)]
        with duvarda((2.8, -4.4), (2.8, 4.4)) as L:   # saçak, tabela ışıkları, kenar dikmeleri
            plaka([(.05, 3.3), (1.3, 3.3), (1.3, 8.6), (.05, 8.6)], 2.42, 2.5, "Beyaz", uzak=False); yk((1.32, 5.95, 2.46), (.05, 5.36, .16), "MaviOkul"); [yk((.45, s, 3.62), (.4, .05, .05), "Metal") for s in (1.0, 2.2, 4.4, 5.9, 7.4)]; [yk((.64, s, 3.58), (.12, .2, .1), "Antrasit") for s in (1.0, 2.2, 4.4, 5.9, 7.4)]; [yk((.6, s, 2.4), (.3, .3, .04), "SariAcik") for s in (4.6, 7.3)]; [yk((.05, s, 1.5), (.12, .14, 3.0), "GriAcik") for s in (.08, 3.18, 8.72)]
            yk((.3, 3.05, .75), (.22, .5, 1.2), "Metal"); [yk((.42, 3.05, .45 + .3 * i), (.03, .42, .2), c) for i, c in enumerate(("Beyaz", "YesilAcik", "SariAcik", "MaviAcik"))]; yk((.55, 6.0, .165), (.9, 3.0, .04), "GriKoyu")
        for a, b_ in (((-2.8, 4.4), (-2.8, -4.4)), ((-2.8, -4.4), (2.8, -4.4)), ((2.8, 4.4), (-2.8, 4.4))):
            with duvarda(a, b_) as L: yk((.03, L / 2, 2.78), (.08, L + .06, .12), "GriAcik"); [yk((.04, s, 1.4), (.1, .2, 2.7), "BeyazKirli") for s in (.12, L - .12)]
        with duvarda((-2.8, 4.4), (-2.8, -4.4)): klima(0, 4.3, .6, 0); inis(.5, 0, 2.7); dolap(3.1, .6, .5, .9)
        dunite(-.6, 2.4, 3.0, 0); dunite(-.6, .9, 3.0, 0); canak(-1.4, -2.6, 3.0, .45); cop(4.1, 4.3, 0, "Mavi", .14)



@bina("WOODENKIOSKB")
def bufe_b(): bufe(-289.1, 391.3, 31.15, 2.9, 3.65, "BÜFE", "Kahve", ("Beyaz", "Kahve"))


@bina("WOODENKIOSKD")
def bufe_d(): bufe(73.3, -275.3, 33.63, 2.1, 2.7, "KAHVE", "KahveKoyu", ("Yesil", "Beyaz"))


@bina("WOODENKIOSKF")
def bufe_f(): bufe(215.7, -470.7, 40.39, 2.9, 3.3, "SULTAN", "Ahsap", ("KahveKoyu", "Krem"), yuksek=True)


@bina("WOODENKIOSKG")
def bufe_g(): bufe(-157.42, -158.63, 21.74, 3.9, 7.1, "KAMPÜS BÜFE", "Bordo", ("Beyaz", "Bordo"), h=3.0, sundurma=False, yuksek=True, pergola=4.95)


# ================================================================ kapılar
def egri_duvar(P, zt, zb, kal, renk):
    """Kavisli serbest duvar. P: orta çizgi noktaları, zt/zb: her noktada üst ve alt kot. Kemer açıklığı için zb > 0."""
    N = []
    for i in range(len(P)): a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; L = math.dist(a, b); N.append((-(b[1] - a[1]) / L * kal / 2, (b[0] - a[0]) / L * kal / 2))
    for i in range(len(P) - 1):
        q = [(P[k][0] + s * N[k][0], P[k][1] + s * N[k][1]) for s in (-1, 1) for k in (i, i + 1)]; sa, sb, ka, kb = q; t0, t1 = zt[i], zt[i + 1]; b0, b1 = zb[i] if zb[i + 1] or i == 0 else 0, zb[i + 1] if zb[i] else 0
        if not (zb[i] and zb[i + 1]): b0 = b1 = 0
        yuzey([(*sa, b0), (*sb, b1), (*sb, t1), (*sa, t0)], renk, True); yuzey([(*kb, b1), (*ka, b0), (*ka, t0), (*kb, t1)], renk, True); yuzey([(*sa, t0), (*sb, t1), (*kb, t1), (*ka, t0)], renk)
        if b0: yuzey([(*sa, b0), (*ka, b0), (*kb, b1), (*sb, b1)], renk)
        for k, (u, w) in enumerate(((ka, sa), (sb, kb))):  # açıkta kalan uç yüzler
            j = i if not k else i + 1; komsu = i - 1 if not k else i + 1
            if komsu < 0 or komsu >= len(P) - 1 or bool(zb[komsu] and zb[komsu + 1]) != bool(b0): t = t0 if not k else t1; yuzey([(*u, 0 if not b0 else b0), (*w, 0 if not b0 else b0), (*w, t), (*u, t)], renk)


HARF = dict(I=.42, İ=.42, J=.68, L=.68, E=.72, T=.76, M=1.08, W=1.2)


def yol_yazi(metin, P, orta, z, boy, renk, kal, ters=False, sag=False):
    """Harfleri kavisli duvar boyunca tek tek dizer. orta: çizgi boyunca oran; ters: çizginin sol yanına."""
    S = [0]; [S.append(S[-1] + math.dist(a, b)) for a, b in zip(P, P[1:])]
    def nok(s):
        i = max(0, min(len(P) - 2, sum(1 for q in S if q <= s) - 1)); t = (s - S[i]) / (S[i + 1] - S[i]); a, b = P[i], P[i + 1]; L = math.dist(a, b); n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L); n = (-n[0], -n[1]) if ters else n
        return (a[0] + (b[0] - a[0]) * t + n[0] * kal, a[1] + (b[1] - a[1]) * t + n[1] * kal), math.degrees(math.atan2(n[1], n[0]))
    g = [HARF.get(h, .88) * boy for h in metin]; s = S[-1] * orta + (sum(g) / 2 if ters else -sum(g) / 2) if not sag else S[-1] * orta - (0 if ters else sum(g))
    for h, w in zip(metin, g): s += -w / 2 if ters else w / 2; (x, y), a = nok(s); yazi(h, x, y, z, boy, renk, yon=a, kalin=.04); s += -w / 2 if ters else w / 2


def egri(a, b, c, n=16): return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]) for t in (i / n for i in range(n + 1))]


def meander(a, b, h, renk="Mavi", goz=.82):
    """İç içe kareli (anahtar desenli) demir kapı kanadı."""
    L = math.dist(a, b); nx, nz = max(1, round(L / goz)), max(1, round((h - .25) / goz)); dx, dz = L / nx, (h - .25) / nz; f = lambda u: ara_nokta(a, b, u / L)
    for u in (0.03, L - .03): kutu((*f(u), h / 2 + .05), (.08, .08, h + .1), renk, don=yonu(a, b) - 90)
    for z in (.12, h): cubuk((*a, z), (*b, z), .04, renk)
    for i in range(nx):
        for j in range(nz):
            x0, z0 = dx * i, .18 + dz * j
            zc = z0 + dz / 2; [cubuk((*f(max(u, .02)), zc), (*f(v), zc), .018, renk) for u, v in ((x0, x0 + .24), (x0 + dx - .24, x0 + dx - .001))]; yk((*f(x0 + dx / 2), z0 + dz - .02), (.03, .03, .16), renk, don=yonu(a, b) - 90)
            for m in (.06, .24): u0, u1, w0, w1 = x0 + m, x0 + dx - m, z0 + m, z0 + dz - m; cubuk((*f(u0), w0), (*f(u1), w0), .022, renk); cubuk((*f(u0), w1), (*f(u1), w1), .022, renk); [kutu((*f(u), (w0 + w1) / 2), (.044, .044, w1 - w0), renk, don=yonu(a, b) - 90, uzak=False) for u in (u0, u1)]
    with yerel(*ara_nokta(a, b, .5), yonu(a, b) - 90): carpisma_kutu((0, 0, h / 2), (L, .12, h))


def bariyer(x, y, yon, L, aci=72, renk="Mavi"):
    """Kalkık duran bariyer: mavi kutu, beyaz mavi kol. yon: kolun uzandığı taraf. Kol açık durur ki araçla geçilebilsin."""
    with yerel(x, y, yon):
        kutu((0, 0, .55), (.38, .32, 1.1), renk, kati=True); kutu((0, 0, 1.13), (.42, .36, .06), "Beyaz"); c, d = math.cos(math.radians(aci)), math.sin(math.radians(aci)); n = max(4, round(L / .9)); yk((0, 0, .04), (.62, .56, .08), "Beton"); yk((0, .22, .95), (.2, .14, .2), "Metal"); yk((-.52 * c, .22, .95 - .52 * d), (.3, .16, .3), "GriKoyu"); yk((.2, 0, .62), (.02, .22, .34), "Beyaz"); yk((.0, -.17, .8), (.24, .02, .14), "Sari")
        with yerel(L * .5 * c, .22, 0, .95 + L * .5 * d): disk(0, -.07, 0, .26, 270, "Kirmizi", 12, uzak=False); disk(0, .07, 0, .26, 90, "Kirmizi", 12, uzak=False); [yk((0, q * .085, 0), (.34, .02, .08), "Beyaz") for q in (-1, 1)]
        for i in range(-1, n): u, w = L * i / n, L * (i + 1) / n; w = 0 if i < 0 else w; u = -.5 if i < 0 else u; cubuk((u * c, .22, .95 + u * d), (w * c, .22, .95 + w * d), .05, renk if i % 2 else "Beyaz")


def kulube(x, y, don, a=1.3, b=1.1, h=2.5, bant="Mavi", yazi_="GÜVENLİK"):
    """Beyaz camlı güvenlik kulübesi, mavi tabela bantlı."""
    with yerel(x, y, don):
        kutle(dik(-a, -b, a, b), 1, h, cephe=None, parapet=.1, bant=None, esya=False); plaka(dik(-a - .25, -b - .25, a + .25, b + .25), h, h + .42, bant, ust="DuzCati"); plaka(dik(-a - .35, -b - .35, a + .35, b + .35), 0, .12, "Beton")
        for q, e, n in ((0, b, a), (90, a, b), (180, b, a), (270, a, b)): c, d = round(math.cos(math.radians(q))), round(math.sin(math.radians(q))); pencere(c * n, d * n, .95 if q != 180 else .14, 2 * e - .45 if q != 180 else .9, 1.35 if q != 180 else 2.15, "ikili" if q != 180 else "kapi", q)
        for s in (1, -1): yazi(yazi_, 0, s * (b + .26), h + .21, .24, "Beyaz", yon=90 * s, kalin=.015)
        yazi(yazi_, a + .26, 0, h + .21, .24, "Beyaz", yon=0, kalin=.015)
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)): yk((i * a, j * b, h / 2 + .06), (.12, .12, h - .12), "GriAcik")   # köşe dikmeleri
        for s in (-1, 1): yk((0, s * (b + .09), .88), (2 * a - .3, .2, .06), "GriAcik"); yk((0, s * (b + .03), .5), (2 * a - .3, .05, .55), bant)
        yk((a + .16, 0, .88), (.32, 2 * b - .3, .06), "Ahsap"); yk((a + .03, 0, .5), (.05, 2 * b - .3, .55), bant); yk((0, 0, h + .47), (2 * a + .6, 2 * b + .6, .06), "GriAcik"); dunite(-.4, 0, h + .5, 90); [yk((s * .7, -b - .12, h - .03), (.3, .14, .05), "SariAcik") for s in (-1, 1)]
        yk((-a - .55, 0, .06), (.6, 1.1, .12), "Beton"); yk((-a - .1, -.62, 1.5), (.08, .24, .34), "GriOrta"); direk(a + .1, -b - .1, h + 1.5, "Metal", .025, h + .4); yk((a + .1, -b - .1, h + 1.45), (.14, .3, .14), "Antrasit")


def demir(a, b, h=2.0, renk="Antrasit", armali=True):
    parmak(a, b, .08, h, .17, renk, .035); [kutu((*p, h / 2 + .05), (.09, .09, h + .1), renk, don=yonu(a, b)) for p in (a, b)]
    if armali: p = ara_nokta(a, b, .5); y = yonu(a, b); [arma(p[0] + .05 * math.cos(math.radians(q)), p[1] + .05 * math.sin(math.radians(q)), h * .62, .42, q) for q in (y, y + 180)]


def baba(x, y, h=2.2, renk="GriAcik", en=.5, don=0): kutu((x, y, h / 2), (en, en, h), renk, don=don, kati=True); kutu((x, y, h + .06), (en + .12, en + .12, .12), "Bordo", don=don)


@bina("KAPI_DOGU")
def kapi_dogu():
    with yerel(435, -355, 30):  # +x dışarı (doğu), yol x ekseni boyunca; kuzey ve güney şerit arasında kulübe adası
        n = 16; T = lambda t: .95 + 3.0 * math.sin(math.pi / 2 * min(1, t / .76)) ** 1.15 if t < .76 else 3.95 - .75 * ((t - .76) / .24) ** 1.6
        kem = lambda t: 1.75 + 1.5 * math.sqrt(max(0, 1 - ((t - .8) / .145) ** 2))
        for (a, b, c, ters, Y) in (((-10.6, 14.4), (.4, 15.4), (-3.6, 11.6), False, ("EASTERN", "MEDITERRANEAN", "UNIVERSITY")), ((-5.0, -9.3), (4.0, -8.8), (-.2, -7.4), True, ("DOĞU", "AKDENİZ", "ÜNİVERSİTESİ"))):
            t = sorted(set([i / n for i in range(13)] + [.8, .84, .875, .905, .93, .945, 1.0])); f = lambda u: ((1 - u) ** 2 * a[0] + 2 * u * (1 - u) * c[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * c[1] + u * u * b[1]); P = [f(u) for u in t]
            egri_duvar(P, [T(u) for u in t], [kem(u) if .7999 <= u <= .9451 else 0 for u in t], .42, "Beton")
            G = [f(i / 24) for i in range(25)]
            for k, w in enumerate(Y): yol_yazi(w, G, .775, 2.45 - .46 * k, .34, "MaviKoyu", .215, ters, sag=True)
            m, q = f(.735), f(.745); an = math.degrees(math.atan2(q[1] - m[1], q[0] - m[0])) + (90 if ters else -90); arma(m[0] + .24 * math.cos(math.radians(an)), m[1] + .24 * math.sin(math.radians(an)), 3.12, .34, an)
        meander((-10.75, 14.35), (-13.9, 13.9), 2.0); meander((-5.05, -9.5), (-5.05, -12.6), 2.0); meander((-1.7, 14.75), (-1.95, 16.3), 2.0); meander((2.2, -8.95), (2.0, -10.4), 2.0)
        # adadaki kulübe: tuğla kaide, mavi tabela bandı, kiremit çatı, iki yanda alçalan gri kanatlar
        x, y = -6, 2.4; plaka(dik(x - 6.6, y - 1.75, x + 5.2, y + 1.75), 0, .16, "Beton", ust="TasKaplama", kati=True); kutle(dik(x - 1.6, y - 1.15, x + 1.6, y + 1.15), 1, 2.75, cephe=None, cati=None, parapet=0, esya=False)
        plaka(dik(x - 1.68, y - 1.23, x + 1.68, y + 1.23), .16, 1.0, "Tugla"); arma(x + 1.7, y, .58, .34, 0)
        for q, e in ((0, 1.9), (180, 1.5), (90, 2.5), (270, 2.5)): c, w = round(math.cos(math.radians(q))), round(math.sin(math.radians(q))); pencere(x + 1.6 * c, y + 1.15 * w, 1.05, e, 1.25, "koyu", q)
        plaka(dik(x - 1.95, y - 1.5, x + 1.95, y + 1.5), 2.6, 3.1, "Mavi"); [yazi("DOĞU AKDENİZ ÜNİVERSİTESİ", x + 1.96 * math.cos(math.radians(q)), y, 2.85, .19, "Beyaz", yon=q, kalin=.012) for q in (0, 180)]; [yazi("DOĞU AKDENİZ ÜNİVERSİTESİ", x, y + 1.51 * k, 2.85, .24, "Beyaz", yon=90 * k, kalin=.012) for k in (1, -1)]
        kirma(dik(x - 1.95, y - 1.5, x + 1.95, y + 1.5), 3.12, 1.0, "Kiremit_Cati", .25)
        prof = [(-2.0, .16), (4.9, .16), (4.9, .55), (3.9, .75), (3.0, 1.2), (2.3, 1.95), (1.7, 3.0), (1.1, 3.85), (.3, 4.25), (-2.0, 4.25)]
        for k in (1, -1): Q = [(x + u, y + k * 1.62, z) for u, z in prof]; kalin(Q if k < 0 else Q[::-1], (0, -k * .3, 0), "Gri", True)
        for k, z in ((1, 1.3), (-1, 1.3)): meander((x - 2.3, y + k * z), (x - 5.4, y + k * z), 1.9)
        for q, e in ((0, 1.9), (180, 1.5), (90, 2.5), (270, 2.5)):   # kulübe: denizlik, dikmeler, saçak altı ışık
            with yerel(x, y, q): n_ = 1.6 if q % 180 == 0 else 1.15; yk((n_ + .1, 0, 1.02), (.24, e + .2, .07), "Beyaz"); [yk((n_ + .05, s * (e / 2 + .06), 1.7), (.1, .1, 1.4), "KahveKoyu") for s in (-1, 1)]; yk((n_ + .2, 0, 2.58), (.16, .8, .05), "SariAcik")
        yk((x - 1.72, y + .45, 1.15), (.12, .95, 2.05), "BeyazKirli"); yk((x - 1.8, y + .45, 1.12), (.06, .78, 1.9), "Kahve"); yk((x - 1.85, y + .75, 1.1), (.05, .12, .03), "Metal"); dunite(x - 2.6, y - .55, .16, 180)
        for kx, ky in ((x + 6.0, y - 2.2), (x + 6.2, y + 2.3)): silindir(kx, ky, .04, .62, .15, "Turuncu", n=8, r2=.03, uzak=False); silindir(kx, ky, .28, .4, .105, "Beyaz", n=8, r2=.077, uzak=False); yk((kx, ky, .02), (.38, .38, .04), "Turuncu")
        [(yk((x + 5.0, y + s * 1.1, .56), (.16, .16, .8), "Hardal"), yk((x + 5.0, y + s * 1.1, .66), (.17, .17, .16), "Siyah")) for s in (-1, 1)]; plaka(dik(-14.75, .3, -13.65, 4.7), 0, .14, "Beton", ust="TasKaplama", uzak=False); levha(x + 5.0, y, 0)
        for i, t in enumerate(("KKTC", "DAU", "TC")): kutu((-14.2, .9 + 1.6 * i, .2), (.7, .7, .4), "Beton"); bayrak(-14.2, .9 + 1.6 * i, 10.5, t, yon=200)
        bariyer(-2.6, .15, 270, 7.0); bariyer(-2.6, 4.65, 90, 6.4)
        # kuzey duvarının ucundan dışarı süren alçak duvar ve parmaklık
        cit([(1.3, 15.2), (6.0, 16.6), (10.8, 21.6)])


def levha(x, y, don, tur="girilmez", h=2.3):
    """Direkli trafik levhası. +x yüzü yola bakar."""
    with yerel(x, y, don):
        silindir(0, 0, 0, h + .3, .035, "Metal", n=6, uzak=False); yk((0, 0, .03), (.26, .26, .06), "Beton")
        for q, s in ((0, 1), (180, -1)): disk(s * .045, 0, h, .32, q, "Beyaz" if s > 0 else "Gri", 14, uzak=False)
        disk(.06, 0, h, .29, 0, "Kirmizi" if tur == "girilmez" else "Mavi", 14, uzak=False); yk((.07, 0, h), (.02, .4, .1) if tur == "girilmez" else (.02, .1, .36), "Beyaz")


def tasit_kapi(x, y, don, w, taraf=1, kanat=True, kx=None, ky=.0):
    """Sade araç kapısı: açık duran demir kanatlar, kulübe, kalkık bariyer. +x kapı çizgisi, +y içeri. w: yarım açıklık."""
    with yerel(x, y, don):
        for s in (-1, 1): baba(s * (w + .35), 0); yk((s * (w + .35), 0, .12), (.62, .62, .24), "BetonKoyu"); yk((s * (w + .35), 0, 2.36), (.16, .16, .2), "GriKoyu"); yk((s * (w + .35), 0, 2.52), (.26, .26, .16), "SariAcik"); [yk((s * (w + .02), 0, z), (.08, .1, .12), "Antrasit") for z in (.5, 1.7)]
        if kanat: [demir((s * (w + .35), .35), (s * (w + .6), .35 + w * .92)) for s in (-1, 1)]; [yk((s * (w + .6), .35 + w * .92, .03), (.14, .14, .06), "GriKoyu") for s in (-1, 1)]
        k = taraf * (w + 2.2) if kx is None else kx; kulube(k, -1.6 + ky, 0 if taraf < 0 else 180); [bariyer(q * (w + .3), -1.7 + ky, 180 if q > 0 else 0, min(5.8, 2 * w - .3)) for q in ((taraf, -taraf) if w > 5 else (taraf,))]
        a, b = -taraf * (w + .6), -taraf * (w + 4.4); cit([(min(a, b), 0), (max(a, b), 0)]); levha(-taraf * (w + .95), -.55, 270)


@bina("KAPILAR1")
def kapi_gbati(): tasit_kapi(138.6, -652.4, 31, 6.1, 1)  # güneybatı, Sabancı önü


@bina("KAPILAR2")
def kapi_guney(): tasit_kapi(274.7, -698.2, 28, 3.7, 1)  # güney (tahmin)


@bina("KAPILAR3")
def kapi_bati():  # batı (tahmin): sokağın dışbükey kenarında yaya geçişi ve kulübe
    with yerel(-375.6, -370.2, 133): baba(-1.9, 0); baba(1.9, 0); demir((-1.6, .2), (-1.75, 1.9)); demir((1.6, .2), (1.75, 1.9)); kulube(4.2, .3, 90); bariyer(-2.6, .6, 180, 3.0)


@bina("KAPILAR4")
def kapi_kuzey(): tasit_kapi(-339.4, 718.6, 181, 3.8, 1)


@bina("KAPILAR5")
def kapi_kdogu():  # kuzeydoğu: yolun iki yanında mavi bariyer kutuları
    with yerel(8.4, 228.0, 133):
        for s in (-1, 1): bariyer(s * 4.3, 0, 180 if s > 0 else 0, 3.6); kutu((s * 4.3, 1.1, .5), (.38, .5, 1.0), "Mavi", kati=True)


def yaya_kapi(x, y, don):
    """Bulvar tarafındaki yaya kapısı (tahmin): kırmızı başlıklı iki baba, açık duran beyaz kanat. +x dışarı bakar."""
    with yerel(x, y, don):
        for s in (-1, 1): baba(0, s * 1.35, 2.3); yk((0, s * 1.35, .12), (.62, .62, .24), "BetonKoyu"); yk((0, s * 1.35, 1.2), (.53, .53, .08), "BeyazKirli"); [yk((-.16, s * 1.08, z), (.1, .08, .12), "GriKoyu") for z in (.45, 1.6)]
        demir((-.2, 1.1), (-1.9, 1.25), 1.9, "Beyaz", False); kutu((0, 0, 2.62), (.14, 3.3, .42), "Mavi"); [yazi("DOĞU AKDENİZ ÜNİVERSİTESİ", s * .075, 0, 2.62, .17, "Beyaz", yon=0 if s > 0 else 180, kalin=.01) for s in (1, -1)]
        yk((0, 0, 2.85), (.22, 3.4, .05), "GriAcik"); [yk((0, s * 1.35, 2.9), (.2, .2, .1), "GriKoyu") for s in (-1, 1)]; [yk((0, s * 1.35, 3.03), (.28, .28, .18), "SariAcik") for s in (-1, 1)]; yk((0, 0, .015), (.7, 2.2, .05), "Beton"); yk((-1.9, 1.25, .03), (.12, .12, .06), "GriKoyu"); yk((.28, -1.35, 1.55), (.03, .34, .46), "MaviOkul"); yk((.3, -1.35, 1.55), (.02, .28, .38), "Beyaz")


@bina("KAPILAR6")
def yaya1(): yaya_kapi(279.5, -38.0, 37)


@bina("KAPILAR7")
def yaya2(): yaya_kapi(329.7, -114.8, 10)


@bina("KAPILAR8")
def yaya3(): yaya_kapi(418.1, -251.2, 35)


@bina("KAPILAR9")
def yaya4(): yaya_kapi(446.8, -292.2, -7)


# ================================================================ çarpışma tamamlama
def carpisma_tamamla():
    """MeshCollider tek yönlü: görünen geniş tavanların (saçak, revak, balkon altı) aşağı bakan yüzünü, üstü boş kalan saçakların da üst yüzünü çarpışma ağına ekler."""
    from mathutils.bvhtree import BVHTree
    G, C = K._S["L0"], K._S["C"]
    if not C.f: return
    b = BVHTree.FromPolygons([V3(v) for v in C.v], [tuple(f) for f in C.f], epsilon=0); ek = []
    def var(o, d, u):
        while u > 0:
            h, n, i, t = b.ray_cast(o, d, u)
            if h is None: return False
            if n.dot(d) < -.05: return True
            o = h + d * 1e-3; u -= t + 1e-3
        return False
    for f in G.f:
        q = [V3(G.v[i]) for i in f]; n = V3((0, 0, 0))
        for i in range(1, len(q) - 1): n += (q[i] - q[0]).cross(q[i + 1] - q[0])
        al = n.length / 2
        if al < .5 or abs(n.z) < 1.9 * al * .95: continue
        en = al / max((p - r).length for p, r in zip(q, q[1:] + q[:1])) * (2 if len(q) == 3 else 1); c = sum(q, V3((0, 0, 0))) / len(q)
        if n.z < 0 and en > .55 and c.z > 1.9 and not var(c - V3((0, 0, .08)), V3((0, 0, 1)), .4): ek.append((q, -.02))
        if n.z > 0 and en > .9 and al > 1.5 and c.z > 1.9 and not var(c + V3((0, 0, .3)), V3((0, 0, -1)), 1.0): ek.append((q, .02))
    for q, dz in ek: C.yuz([(p.x, p.y, p.z + dz) for p in q], "c", None)   # 2 cm kaydırılır: aynı düzlemdeki ters yüz mesh birleştirilirken silinmesin


for _ad in list(BINALAR):
    if not _ad.startswith(("EK", "FABRIKA", "WOODENKIOSK")): K.SONRA.setdefault(_ad, carpisma_tamamla)
