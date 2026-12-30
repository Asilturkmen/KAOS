"""Kampüsün ortası: FAS, BIM, GRAD, TOURISM, MERKEZ, COMM, FARCH, ARCHSTUDIOS1-4, HIDDENCAFE, HEALTHCENTER, RECTORS (havuzuyla), REGISTRAR, ACCOUNTING, TABLDOT, VISUALARTS, EK1, LMP. Kaynak: 2017 foto albümü, 2019 Street View, PLAN_08/09, 2026 uydu."""
from kampus_kit import *
import kampus_kit as K


# ---------------------------------------------------------------- bölge yardımcıları
def govde(P, **kw):
    """kutle, ama her köşe kendi kenarının düzenini taşır: (x, y[, düzen[, parça]]). Parça > 1 ise kenar eşit bölünür, her parçanın pencereleri ayrı ortalanır."""
    plan, ken, n = [], {}, len(P)
    for i, q in enumerate(P):
        x, y = q[:2]; c = q[2] if len(q) > 2 else None; k = q[3] if len(q) > 3 else 1; x2, y2 = P[(i + 1) % n][:2]
        for j in range(k): ken[len(plan)] = c; plan.append((x + (x2 - x) * j / k, y + (y2 - y) * j / k))
    kw.setdefault("cephe", None); return kutle(plan, kenar=ken, **kw)


def blok(x0, y0, x1, y1, kat, h, S=None, E=None, N=None, W=None, **kw):
    """Dikdörtgen gövde, dört yüzün düzeni ayrı (yerel eksende güney, doğu, kuzey, batı)."""
    return govde([(x0, y0, S), (x1, y0, E), (x1, y1, N), (x0, y1, W)], kat=kat, kat_h=h, **kw)


def yuz(P, renk, m=None, uzak=True, kati=False):
    """Yerel noktalardan tek yüz (dışarıdan bakınca saat yönünün tersine)."""
    G = [(*K._g(p[:2]), K._z(p[2])) for p in P]; a = np.array(G[0]); b = np.array(G[1]); L = np.linalg.norm(b - a) or 1; d = (b - a) / L
    m = m or [(float((np.array(g) - a) @ d), g[2]) for g in G]; st = [(.1 + min(max(q[0] / 24, 0), .8), .45 + min(max((g[2] - G[0][2]) / 12, 0), .4)) for q, g in zip(m, G)]
    for M in K._hedef(uzak): K._dortgen(M, renk, G, st, m)
    if kati: K._S["C"].yuz(G, "c", None)


def dam(P, renk="Kiremit_Cati", kal=.16, kenar="BeyazKirli", kati=True):
    """Eğik düzlem çatı levhası. P: (x, y, z) noktaları; kiremit sıraları eğime göre döner."""
    P = P if K._alan([q[:2] for q in P]) > 0 else P[::-1]; G = [np.array((*K._g(p[:2]), K._z(p[2]))) for p in P]; n = np.cross(G[1] - G[0], G[2] - G[0]); n = n / np.linalg.norm(n); g = math.hypot(n[0], n[1]) / n[2]; up = np.array([-n[0], -n[1]]) / math.hypot(n[0], n[1]) if g > 1e-4 else np.array([0., 1.]); u = np.array([up[1], -up[0]]); m = [(float(q[:2] @ u), float(q[:2] @ up) * math.hypot(1, g)) for q in G]
    for M in K._hedef(True): K._dortgen(M, renk, [tuple(q) for q in G], [(.5, .9)] * len(G), m)
    if kal:
        A = [tuple(q - np.array([0, 0, kal])) for q in G]; K._dortgen(K._S["L0"], kenar, A[::-1], [(.5, .3)] * len(G))
        for i in range(len(G)): j = (i + 1) % len(G); K._dortgen(K._S["L0"], kenar, [A[i], A[j], tuple(G[j]), tuple(G[i])], [(.3, .5), (.7, .5), (.7, .6), (.3, .6)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    if kati: K._S["C"].yuz([tuple(q) for q in G], "c", None)


def kanat(x0, y0, x1, y1, z0, za, zb, kal=.25, renk="Beyaz", kati=True):
    """Üstü eğik ince duvar: (x0,y0) ucunda za, (x1,y1) ucunda zb yüksekliğinde."""
    L = math.dist((x0, y0), (x1, y1)); nx, ny = (y1 - y0) / L * kal / 2, -(x1 - x0) / L * kal / 2; a, b, c, d = (x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)
    for p, q, zp, zq in ((a, b, za, zb), (b, c, zb, zb), (c, d, zb, za), (d, a, za, za)): yuz([(*p, z0), (*q, z0), (*q, zq), (*p, zp)], renk, kati=kati)
    yuz([(*a, za), (*b, zb), (*c, zb), (*d, za)], renk)


def tekegim(x0, y0, x1, y1, za, zy, yon, renk="KoyuKiremit_Cati", duvar="Beyaz", sacak=0., kal=.16, kenar="BeyazKirli", sira=0):
    """za kotundaki dikdörtgenin üstüne tek yöne eğimli çatı. yon: suyun aktığı yön (0 doğu, 90 kuzey, 180 batı, 270 güney). Yan üçgenler ve yüksek duvar da kapanır."""
    t = {270: lambda x, y: (y - y0) / (y1 - y0), 90: lambda x, y: (y1 - y) / (y1 - y0), 180: lambda x, y: (x - x0) / (x1 - x0), 0: lambda x, y: (x1 - x) / (x1 - x0)}[yon]; z = lambda x, y: za + (zy - za) * t(x, y); c = dik(x0, y0, x1, y1)
    for a, b in zip(c, c[1:] + c[:1]):
        zA, zB = z(*a), z(*b); P = [(*a, za), (*b, za)] + ([(*b, zB)] if zB > za + .01 else []) + ([(*a, zA)] if zA > za + .01 else [])
        if len(P) > 2: yuz(P, duvar, kati=True)
    if sira:  # bindirmeli shingle: her sıranın alt kenarı 5 cm kalkık
        for i in range(sira):
            a, b = i / sira, (i + 1) / sira; e = lambda k: {270: [(x0, y0 + (y1 - y0) * k), (x1, y0 + (y1 - y0) * k)], 90: [(x1, y1 - (y1 - y0) * k), (x0, y1 - (y1 - y0) * k)], 180: [(x0 + (x1 - x0) * k, y1), (x0 + (x1 - x0) * k, y0)], 0: [(x1 - (x1 - x0) * k, y0), (x1 - (x1 - x0) * k, y1)]}[yon]
            (p, q), (u, v) = e(a), e(b); yuz([(*p, z(*p) + .03), (*q, z(*q) + .03), (*q, z(*q) + .1), (*p, z(*p) + .1)], renk, uzak=False); yuz([(*p, z(*p) + .1), (*q, z(*q) + .1), (*v, z(*v) + .04), (*u, z(*u) + .04)], renk, kati=True)
        return
    dam([(x, y, z(x, y) + .04) for x, y in dik(x0 - sacak, y0 - sacak, x1 + sacak, y1 + sacak)], renk, kal if sacak else .03, kenar)


def levha(x, y, z, en, boy, renk="Beyaz", yon=270, kal=.12, uzak=True):
    """Duvara asılı düz panel. (x, y) duvar üzerindeki orta, z panelin orta kotu."""
    with yerel(x, y, yon): kutu((kal / 2 - .02, 0, z), (kal + .04, en, boy), renk, uzak=uzak)


def ahsap(x, y, z, en, boy, yon=270, say=4, sira=5, renk="Kahve"):
    """Ahşap kareli camlı kapı."""
    pencere(x, y, z, en, boy, "koyu", yon, None)
    with yerel(x, y, yon):
        for i in range(say + 1): kutu((.07, -en / 2 + en * i / say, z + boy / 2), (.08, .16 if i in (0, say // 2, say) else .07, boy), renk, uzak=i in (0, say // 2, say))
        for j in range(sira + 1): kutu((.065, 0, z + .04 + (boy - .08) * j / sira), (.06, en, .34 if j == 0 else .08), renk, uzak=j in (0, sira))


def semsiye(x, y, renk="Kirmizi", r=1.5, z=0):
    silindir(x, y, z, z + 2.5, .04, "GriAcik", n=5, uzak=False); silindir(x, y, z + 2.15, z + 2.75, r, renk, n=8, r2=.05)
    silindir(x, y, z + .68, z + .74, .5, "Beyaz", n=8, uzak=False)


def boru(x, y, z0, z1, r=.25, renk="Metal"): silindir(x, y, z0, z1, r, renk, n=8)


def anten(x, y, z, h=3): silindir(x, y, z, z + h, .05, "GriAcik", n=5, uzak=False); kutu((x, y, z + h * .8), (.9, .05, .05), "GriAcik", uzak=False); kutu((x, y, z + h * .65), (.6, .05, .05), "GriAcik", uzak=False)


def lomboz(x, y, z, r, yon, renk="GriAcik"):
    """Yuvarlak pencere: çember ve koyu cam."""
    with yerel(x, y, yon):
        n = 14; c = [(math.cos(i * math.tau / n), math.sin(i * math.tau / n)) for i in range(n)]
        yuz([(.03, a * r, z + b * r) for a, b in c], "Lacivert")
        for (a, b), (e, f) in zip(c, c[1:] + c[:1]): R = r * 1.22; yuz([(.09, a * R, z + b * R), (.09, e * R, z + f * R), (.09, e * r, z + f * r), (.09, a * r, z + b * r)], renk, uzak=False); yuz([(0, a * R, z + b * R), (0, e * R, z + f * R), (.09, e * R, z + f * R), (.09, a * R, z + b * R)], renk, uzak=False)


def serit(x, y, z, L, boy, yon, tip="dortlu", modul=1.7, cerceve="Beyaz"):
    """Yan yana dizilmiş bant pencere, tek çerçeve içinde. (x, y) bandın ortası, L toplam boy."""
    n = max(1, round(L / modul)); m = L / n
    with yerel(x, y, yon):
        for i in range(n): pencere(0, -L / 2 + m * (i + .5), z, m - .03, boy, tip, 0, None)
        for zz in (z - .05, z + boy + .05): kutu((.04, 0, zz), (.12, L + .16, .1), cerceve, uzak=False)
        for t in (-1, 1): kutu((.04, t * (L / 2 + .03), z + boy / 2), (.12, .1, boy), cerceve, uzak=False)


def derz(x, y, z0, z1, en, yon, tohum=1, renk="Kahve", sik=1.0):
    """Panel kaplamanın düzensiz yatay derzleri: duvara 2.5 cm mesafede kısa ince çizgiler."""
    r = random.Random(tohum)
    with yerel(x, y, yon):
        for _ in range(int(en * (z1 - z0) / 2.2 * sik)):
            L = r.choice((.6, 1.2, 1.2, 1.8)); L = min(L, en * .8); a = r.uniform(-en / 2 + .05, en / 2 - L - .05); z = z0 + .25 + round(r.uniform(0, z1 - z0 - .5) / .3) * .3; yuz([(.025, a, z), (.025, a + L, z), (.025, a + L, z + .045), (.025, a, z + .045)], renk, uzak=False)


def yelken(k, cukur=.9, ic=.12, n=6, renk="Beyaz"):
    """Germe örtü. k: dört köşe (x, y, z), sırayla. Kenarlar içeri kavisli, yüzey sarkık; iki yüzü de görünür."""
    k = [np.array(q, float) for q in k]; o = sum(k) / 4
    def P(u, v):
        p = (k[0] * (1 - u) + k[1] * u) * (1 - v) + (k[3] * (1 - u) + k[2] * u) * v; e = (4 * u * (1 - u)) * (2 * v - 1) ** 2 + (4 * v * (1 - v)) * (2 * u - 1) ** 2; p = p + (o - p) * np.array([1, 1, 0]) * ic * e; p[2] -= cukur * 4 * u * (1 - u) * 4 * v * (1 - v) * .25; return tuple(p)
    for i in range(n):
        for j in range(n): q = [P(i / n, j / n), P((i + 1) / n, j / n), P((i + 1) / n, (j + 1) / n), P(i / n, (j + 1) / n)]; yuz(q, renk); yuz([(x, y, z - .03) for x, y, z in q[::-1]], "BeyazKirli")


SHINGLE = "BordoCati" if "BordoCati" in RENK else "Bordo"      # mimarlık ofislerinin kızıl kahve shingle çatısı
PANEL = "PanelKahve" if "PanelKahve" in RENK else "BejTas"      # rektörlük ve muhasebe üst katlarının kum kahvesi kaplaması
BAKIR = "Bakir" if "Bakir" in RENK else "Seftali"


# ---------------------------------------------------------------- mimarlık: renkli bina
@bina("FARCH")
def farch():
    """Kırmızı, sarı, mavi kutular; ortası camlı avlu. PLAN_08."""
    with yerel(59, 56, 29.4):
        h = 3.8; g2 = cephe("izgara", 4.2, 2.6, 2.0, .9, bos=.7); g1 = cephe("izgara", 3.4, 2.4, 2.0, .9); U = 3 * h
        govde([(-14.8, -9.1), (-10.9, -9.1), (-10.9, -12), (2.8, -12), (2.8, -9.1), (7.8, -9.1), (7.8, -13), (12, -13), (12, -6), (20.4, -6, cephe("izgara", 4.2, 2.3, 1.9, .95)), (20.4, 3.2), (8.2, 3.2), (8.2, 11), (-9.9, 11), (-9.9, 11.9, cephe("izgara", 3.3, 2.2, 1.9, .95)), (-19.5, 11.9), (-19.5, -6.5), (-14.8, -6.5)], kat=3, kat_h=h, parapet=.8)
        blok(-14.7, -13.2, 7.8, -11.9, 1, h, parapet=0, esya=False)
        # güneybatı köşesi: beyaz, iki kırmızı kuşak, altı kantin
        kn = cephe("izgara", 3.2, 2.9, 2.6, .35, denizlik=False)
        blok(-24.4, -13.2, -14.7, -6.5, 3, h, S=[kn, cephe("izgara", 4.6, 3.6, 2.1, .85), cephe("izgara", 4.6, 3.6, 2.1, .85)], W=[kn, g2, g2], parapet=.8)
        for z0, z1 in ((U - .15, U + 1.0), (h * 2 - .75, h * 2 + .35)):
            kutu((-21.55, -13.55, (z0 + z1) / 2), (7.5, .8, z1 - z0), "Kirmizi"); kutu((-24.85, -10.85, (z0 + z1) / 2), (.9, 6.2, z1 - z0), "Kirmizi")
        # batı (yol) cephesi: gri zemin, üstte mavi ve sarı kutu
        blok(-24.3, -6.9, -19, 11.9, 1, h, W=None, duvar="GriAcik", parapet=0)
        for v in (-4.7, -.6, 3.5): pencere(-24.3, v, 1.0, 3.2, 1.9, "izgara", 180)
        pencere(-24.3, 8.9, 2.3, 4.4, .8, "uclu", 180, "Kiremit"); levha(-24.3, 8.9, 1.1, 4.8, 1.7, "Gri", 180, .06)
        blok(-25, -6.7, -19.5, 5.7, 2, h, W=cephe("izgara", 5.6, 2.9, 2.0, .9), duvar="Mavi", taban=h, tavan=True, parapet=.8)
        blok(-24.75, 5.7, -19.5, 12.15, 2, h, W=cephe("izgara", 4, 2.9, 2.0, .9), N=cephe("izgara", 4, 2.2, 1.9, .95), duvar="Sari", taban=h, tavan=True, parapet=.8)
        # bahçe cephesi: iki mavi kule, arasında girişin üstünde sarı kutu
        for x0, x1 in ((-15.5, -10.9), (2.8, 7.85)):
            blok(x0, -19, x1, -9, 1, 15.2, duvar="Mavi", parapet=.45, esya=False)
            for z in (12.4, 13.35): pencere((x0 + x1) / 2 - .2, -19, z, 1.5, .8, "dortlu")
        pencere(-15.5, -16.2, h + .9, 1.9, 2.0, "izgara", 180)
        for z in (.9, 2.0, h + 1, h + 2.1, 2 * h + 1, 2 * h + 2.1): pencere(-14.75, -12.55, z, .9, .85, "kucuk", 180, cik=.02)
        blok(-10.9, -18.95, 2.8, -12, 2, h, S=cephe("izgara", 4.1, 2.9, 1.9, .95), duvar="GriAcik", taban=h, tavan=True, parapet=.8)
        zt = U + .84
        for c, s in (((-4.05, -19.3, h + .28), (13.7, .8, .96)), ((-4.05, -19.3, U + .24), (13.7, .8, 1.3)), ((-10.2, -19.3, U / 2 + h / 2 + .3), (1.4, .8, 2 * h)), ((2.1, -19.3, U / 2 + h / 2 + .3), (1.4, .8, 2 * h))): kutu(c, s, "Sari")
        for x in (-6.1, -2.0):
            for f in (1, 2): kutu((x, -19.05, f * h + 1.95), (.75, .3, 1.9), "Kirmizi")
        kolonlar([(-6.4, -19.2), (-1.7, -19.2)], 0, h, .8, "Kirmizi")
        plaka(dik(-10.9, -18.6, 2.8, -13.2), 0, .3, "BetonKoyu", "TasKaplama", kati=True); merdiven(-4.05, -18.6, 13.6, 2, 270, .15, .35, "Beton")
        for x in (-8.7, -4.2, .4): ahsap(x, -13.2, .3, 3.2, 2.9)
        levha(2.8, -16.4, 1.9, 1.7, 1.1, "Kahve", 180, .1); levha(2.72, -16.4, 1.9, 1.5, .9, "Krem", 180, .06)
        # tuvaletler, doğu (otopark) cephesi
        blok(7.8, -21.2, 20.4, -13, 3, h, S=[None, cephe("izgara", 4.4, 2.2, 1.7, 1.1), cephe("izgara", 4.4, 2.2, 1.7, 1.1)], parapet=.8)
        for f in range(3): pencere(20.4, -19.9, f * h + 1.6, .9, 1.2, "kucuk", 0)
        blok(11.9, -15.2, 23.3, -5.9, 3, h, E=g2, N=None, duvar="Sari", zemin_duvar="GriAcik", parapet=.8)
        kutu((23.2, -12.95, 2.5 * h + .4), (.56, 4.6, h + .9), "Kirmizi"); pencere(23.48, -12.7, 2 * h + .9, 2.6, 2.0, "izgara", 0)
        blok(8.2, 3.2, 23.3, 13.65, 3, h, E=g2, N=cephe("izgara", 4.6, 2.6, 2.0, .9), S=cephe("dar", 9, .9, 1.7, 1), duvar="Mavi", zemin_duvar="GriAcik", parapet=.8)
        pencere(20.4, -1.4, .05, 2.2, 2.7, "camkapi", 0, "Beyaz"); sacak(dik(20.3, -3.2, 22.6, .4), 3, .22, "Kirmizi"); merdiven(20.4, -1.4, 3.4, 1, 0, .12, 1.0)
        blok(-9.9, 11, 8.2, 16.9, 3, h, N=cephe("izgara", 4.3, 2.6, 2.0, .9), W=cephe("izgara", 3, 1.8, 1.8, 1), parapet=.8)
        # atriumun cam örtüsü
        blok(-11.5, -8.1, 3.5, 5.1, 1, 1.1, taban=U, duvar="BeyazKirli", parapet=0, esya=False)
        for i in range(5):
            y = -7.1 + i * 2.8; dam([(-10.9, y - 1.3, U + 1.12), (2.9, y - 1.3, U + 1.12), (2.9, y, U + 1.8), (-10.9, y, U + 1.8)], "GriAcik", 0, kati=False); dam([(-10.9, y, U + 1.8), (2.9, y, U + 1.8), (2.9, y + 1.3, U + 1.12), (-10.9, y + 1.3, U + 1.12)], "MaviAcik", 0, kati=False)
            for x, s in ((-10.9, -1), (2.9, 1)): yuz([(x, y - 1.3 * s * -1 * -1, U + 1.12), (x, y + 1.3 * s, U + 1.12), (x, y, U + 1.8)], "Beyaz", uzak=False)
        # kantinin önü: çelik sundurma, şemsiyeler
        dam([(-22.6, -18.6, 2.75), (-16.2, -18.6, 2.75), (-16.2, -13.8, 3.1), (-22.6, -13.8, 3.1)], "BeyazKirli", .1, "GriAcik"); kolonlar([(-22.4, -18.4), (-19.4, -18.4), (-16.4, -18.4)], 0, 2.72, .1, "GriAcik")
        for x, y, r in ((-24.6, -17.6, "Kirmizi"), (-24.9, -21.2, "Yesil"), (-21.4, -21.6, "Kirmizi"), (-17.9, -21.4, "Kirmizi")): semsiye(x, y, r)


# ---------------------------------------------------------------- fen edebiyat, bilgi işlem
@bina("FAS")
def fas():
    with yerel(102, -206, 36.1):
        h = 3.7; U = 3 * h; bt = ("Hardal", 1.25, .3); ne = (.42, .5, "Beyaz")
        c = cephe("dortlu", 3.45, 2.6, 2.05, .8, bos=.3, nervur=ne); ic = cephe("dortlu", 3.4, 2.4, 1.7, .95); kucuk = cephe("ikili", 3.2, 1.5, 1.4, 1.1, bos=.4); uc = cephe("uclu", 4, 2.4, 1.5, 1.1, bos=.4)
        # kuzeybatı kolu, avlu tarafı v=15.3
        govde([(-32.1, 15.3, ic), (11.7, 15.3), (11.7, 27.9, c), (-32.1, 27.9), (-32.1, 19.2, [cephe("uclu", 4, 2.2, .8, 1.5), uc, uc])], kat=3, kat_h=h, parapet=.75, bant=bt)
        govde([(10, 10.4, ic), (39.9, 10.4, [cephe("ikili", 3.4, 1.5, 1.4, 1.1, say=2, bos=.4)] * 3), (39.9, 21.9, c), (34.1, 21.9), (34.1, 25.9, c), (10, 25.9)], kat=3, kat_h=h, parapet=.75, bant=bt)
        # güneydoğu kolu
        bosluk = c
        govde([(-43.6, -20.5, bosluk), (-15, -20.5), (-15, -7.9, ic), (-43.6, -7.9), (-43.6, -16.8, [cephe("uclu", 4, 2.2, .8, 1.5), uc, uc])], kat=3, kat_h=h, parapet=.75, bant=bt)
        govde([(-15.5, -23.3, bosluk), (11.4, -23.3), (11.4, -7.9, ic), (-15.5, -7.9)], kat=3, kat_h=h, parapet=.95, bant=("Hardal", 1.35, .4), cati="Trapez")
        govde([(11, -20.5, c), (32.6, -20.5), (32.6, -16.7, c), (40, -16.7, [cephe("ikili", 3.4, 1.5, 1.4, 1.1, say=2, bos=.4)] * 3), (40, -6, ic), (11, -6)], kat=3, kat_h=h, parapet=.75, bant=bt)
        # orta blok ve teras, büyük salon
        blok(-6.1, -7.95, 11, 12.4, 3, h, W=ic, N=ic, S=ic, E=ic, parapet=.75, bant=("Beyaz", .5, .12))
        blok(-2.8, 7, 4, 15.4, 2, h, W=cephe("dortlu", 3.2, 2.2, 1.7, .95), parapet=.6, esya=False)
        blok(10.9, -6.2, 21.2, 10.6, 1, 4.0, parapet=.9, cati="TasKaplama", esya=False)
        blok(20.7, -5.3, 42.9, 10.4, 1, 10.2, parapet=.9, bant=bt, cati="DuzCati", esya=False)
        for v in (-2.6, -1.9, 6.2, 6.9): boru(43.2, v, 0, 10.4, .22)
        pencere(42.9, 2.2, 5.6, 1.3, 1.2, "ikili", 0)
        # çatı: tuğla ışıklık, uzun beyaz kutu
        kutu((3, 17.6, U + 1.6), (10.6, 4.6, 3.2), "Tugla"); halka(dik(-2.3, 15.3, 8.3, 19.9), U + 2.9, U + 3.35, "Beyaz")
        for i in range(6): kutu((-1.2 + i * 1.68, 17.6, U + 3.26), (1.3, 3.4, .16), "Lacivert")
        kutu((1.7, -9.2, U + .95), (11.2, 3.9, 1.9), "Beyaz"); kutu((1.7, -9.2, U + 1.93), (9.6, 2.5, .08), "Lacivert")
        kutu((-19, 21, U + .8), (3, 2.6, 1.6), "Beyaz")
        # güneydoğu ana giriş: geniş hardal saçak, yazı, rampalar
        plaka(dik(-5.2, -29.6, 7.2, -23.3), 0, .75, "BeyazKirli", "TasKaplama", kati=True); merdiven(1, -29.6, 6.2, 5, 270, .15, .33, "Beton")
        sacak(dik(-5.4, -29.9, 7.4, -23.0), 4.0, .95, "Hardal"); sacak(dik(-5.1, -29.6, 7.1, -23.0), 3.9, .1, "Beyaz")
        yazi("FEN VE EDEBİYAT FAKÜLTESİ", 1, -29.9, 4.68, .36, "Siyah"); yazi("FACULTY OF ARTS AND SCIENCES", 1, -29.9, 4.22, .3, "Siyah")
        kolonlar([(-4.6, -28.9), (6.6, -28.9), (-4.6, -24.6), (6.6, -24.6)], .75, 3.95, .42, "Beyaz")
        camcephe([(-3.6, -23.55), (5.6, -23.55)], .75, 3.9, "camkapi", 2.3, 3.2)
        rampa(13.6, -27.6, 7.2, -27.6, 1.8, 0, .75); korkuluk([(13.6, -28.4), (7.3, -28.4)], .35, .95, "Beyaz", 1.6); kanat(7.2, -26.6, 13.8, -26.6, 0, 1.2, .5, .22)
        rampa(-11.6, -27.6, -5.2, -27.6, 1.8, 0, .75); korkuluk([(-11.6, -28.4), (-5.3, -28.4)], .35, .95, "Beyaz", 1.6); kanat(-11.8, -26.6, -5.2, -26.6, 0, .5, 1.2, .22)
        korkuluk([(-5.2, -29.5), (-2.3, -29.5)], .75, .95, "Beyaz", 1.5); korkuluk([(4.3, -29.5), (7.1, -29.5)], .75, .95, "Beyaz", 1.5)
        # kuzeybatı girişi
        plaka(dik(4.6, 25.9, 13.6, 31), 0, .3, "Beton", "TasKaplama", kati=True); merdiven(9.1, 31, 8.8, 2, 90, .15, .35, "Beton")
        sacak(dik(4.4, 27.8, 13.8, 31.3), 3.3, .8, "Hardal"); kolonlar([(5, 30.7), (13.2, 30.7)], .3, 3.3, .4, "Beyaz"); yazi("FEN VE EDEBİYAT FAKÜLTESİ", 9.1, 31.3, 3.7, .4, "Beyaz", 90)
        pencere(8.2, 27.9, .3, 3.0, 2.8, "camkapi", 90)
        # kuzeydoğu ucu: kapı, küçük saçak, basamaklı rampa
        pencere(39.9, 12.2, .05, 1.3, 2.4, "kapi", 0); sacak(dik(39.8, 11.1, 41.6, 13.3), 2.75, .3, "Hardal")
        plaka(dik(43.0, 11.2, 46.4, 14.6), 0, .9, "Beton", kati=True); rampa(44.7, 22.5, 44.7, 14.6, 1.8, 0, .9); korkuluk([(45.7, 22.4), (45.7, 14.6), (46.3, 14.6), (46.3, 11.3)], .5, 1.0, "Beyaz", 1.8); merdiven(43.0, 12.9, 3, 5, 180, .18, .3)
        # güneybatı uçları: rampa ve korkuluk
        rampa(-34, 27.4, -34, 17.6, 1.7, 0, .6); korkuluk([(-34.9, 27.4), (-34.9, 16.4), (-32.4, 16.4)], .3, 1.0, "Beyaz", 1.9); plaka(dik(-34.9, 16.2, -32.15, 17.6), 0, .6, "Beton", kati=True)
        levha(-32.1, 21.6, 1.7, 2.0, 1.2, "GriAcik", 180, .06)
        kanat(40.2, -21.5, 22, -27.6, 0, 1.0, 1.0, .25, "BeyazKirli")
        for x, y in ((-28, 27.95), (-17.6, 27.95), (-3.8, 27.95), (24, 25.95), (-26, -20.55), (-12.2, -23.35), (18, -20.55)): klima(x + 1.72, y, h * 2 - .2, 90 if y > 0 else 270)


def halka(plan, z0, z1, renk="Beyaz", cik=.25): plaka(genislet(plan, cik), z0, z1, renk, ic=[genislet(plan, -cik)])


@bina("BIM")
def bim():
    with yerel(167, -188, 34.1):
        h = 3.6; c = cephe("uclu", 4.45, 3.7, 1.75, .95, bos=.2, nervur=(.5, .4, "Beyaz")); y = cephe("uclu", 5.6, 3.9, 1.75, .95, bos=.4, nervur=(.5, .4, "Beyaz")); z0 = cephe("izgara", 4.45, 3.7, 2.2, .75, bos=.2)
        U = blok(-11.2, -21.55, 12.05, -8.3, 4, h, S=c, E=y, W=y, N=cephe("dortlu", 4.45, 2.6, 1.6, 1), parapet=.2, silme=("Beyaz", .45, .3))
        blok(-11.75, -22.1, 12.6, -8.4, 1, h + .1, S=z0, E=cephe("izgara", 5.6, 3.7, 2.2, .75, bos=.4), W=cephe("izgara", 5.6, 3.7, 2.2, .75, bos=.4), parapet=.12, cati="BeyazKirli", esya=False)
        plaka(dik(-12.4, -22.75, 13.25, -7.3), U + .1, U + 1.0, "Beyaz", "DuzCati")
        blok(-6.8, -17.6, 7.6, -10.6, 1, 3.0, taban=U + 1.0, S=cephe("ikili", 2.4, 1.6, 1.2, .9), E=cephe("ikili", 2.4, 1.6, 1.2, .9), W=cephe("ikili", 2.4, 1.6, 1.2, .9), parapet=.35, esya=False)
        for x, y, k in ((-4, -14, 5), (5.8, -12, 6), (0, -12.4, 3.4)): anten(x, y, U + 4.3, k)
        silindir(3.2, -15, U + 4.3, U + 5.2, .15, "Metal", n=6); silindir(3.2, -15, U + 5.1, U + 5.4, .3, "Beyaz", n=10, r2=.9)
        # zemin kat biraz önde, kapı üçüncü aralıkta
        for i in range(5): klima(1.6 + (i - 2) * 4.45, -21.6, (1 + i % 3) * h + .4, 270)
        levha(.42, -22.1, 1.5, 4.1, 3.0, "Beyaz", 270, .1); camcephe([(-1.4, -22.24), (2.24, -22.24)], .15, 2.9, "camkapi", 1.9, 3); sacak(dik(-1.9, -24.5, 2.8, -22), 3.0, .35, "Turuncu"); sacak(dik(-2.0, -24.6, 2.9, -22), 3.35, .12, "Beyaz"); merdiven(.42, -22.1, 4.2, 1, 270, .14, 1.6)
        for f in range(1, 4): klima(12.05, -11.3 + (f % 2) * -5.6, f * h + .4, 0); klima(-11.2, -17.7 + (f % 2) * 5.6, f * h + .4, 180)
        # iki katlı salon, sığ metal çatı
        e = cephe("dortlu", 3.55, 3.0, 1.35, 1.35, bos=.5)
        blok(-11.2, -8.5, 12, 20.75, 2, 3.7, E=e, W=e, N=cephe("dortlu", 4, 2.4, 1.5, 1.1), parapet=0, cati=None); besik(dik(-11.2, -7.3, 12, 20.75), 7.4, 1.15, "Trapez", .35, "Beyaz", "Beyaz", .3, mahya=1)
        kutu((.4, 6.7, 8.62), (.6, 28.2, .35), "Beyaz")
        pencere(12, 17.6, .1, 1.6, 2.4, "kapi", 0); sacak(dik(11.9, 16.3, 13.4, 18.9), 2.8, .2, "Beyaz")
        # kuzey ucu: dar beyaz blok ve sarı yarım silindir merdiven
        T = blok(-7, 20.4, 1.6, 27.5, 3, 3.6, N=[cephe("uclu", 4, 4.4, .7, 2.1), cephe("ikili", 3.4, 1.1, 1.1, 1.4), cephe("ikili", 3.4, 1.1, 1.1, 1.4)], W=[None, cephe("ikili", 3, 1.1, 1.1, 1.4), cephe("ikili", 3, 1.1, 1.1, 1.4)], parapet=1.0, esya=False)
        kutle([(1.4, 21.3)] + yay(1.6, 23.8, 2.5, -90, 90, 10) + [(1.4, 26.3)], 1, T + .3, duvar="SariAcik", cephe=None, parapet=.5, esya=False)
        pencere(4.09, 23.8, 2.4, .8, 7.2, "dar_uzun", 0)


@bina("GRAD")
def grad():
    """Lisansüstü enstitüsü: kiremit çatısının mahyası yola yakın, üst kat yola taşar."""
    with yerel(175, -144, 19.9):
        h = 3.3; U = 2 * h; k = cephe("koyu", 2.6, 1.7, 1.4, 1)
        blok(-6, -6.8, 4.2, 5.2, 1, h, S=cephe("koyu", 4.6, 1.7, 1.4, 1, say=2), W=cephe("koyu", 2.9, 1.7, 1.4, 1), parapet=0, cati=None)
        blok(-6, -6.8, 6, 5.2, 1, h, taban=h, S=cephe("koyu", 5.2, 1.8, 1.4, .9, say=2), E=k, W=cephe("koyu", 2.6, 1.6, 1.4, .9), parapet=0, cati=None, tavan=True)
        kutle([(-6, 4.4), (6, 4.4), (6, 5.4)] + yay(4.4, 5.4, 1.6, 0, 90, 6)[1:] + [(-4.4, 7.0)] + yay(-4.4, 5.4, 1.6, 90, 180, 6)[1:], 1, U, cephe=None, parapet=.5, esya=False)
        for z in (1, h + .9): pencere(-1.6, 7, z, 1.7, 1.4, "koyu", 90); pencere(1.8, 7, z, 1.7, 1.4, "koyu", 90)
        # simetrik olmayan beşik: mahya u=2
        zr, m, s, g = U + 2.5, 2.0, .55, .5; e0 = U - s * 2.5 / 8; e1 = U - s * 2.5 / 4
        dam([(-6 - s, -6.8 - g, e0), (m, -6.8 - g, zr), (m, 4.6, zr), (-6 - s, 4.6, e0)], "Kiremit_Cati", .22, "MaviKoyu"); dam([(m, -6.8 - g, zr), (6 + s, -6.8 - g, e1), (6 + s, 4.6, e1), (m, 4.6, zr)], "Kiremit_Cati", .22, "MaviKoyu")
        yuz([(-6, -6.8, U), (6, -6.8, U), (m, -6.8, zr - .22)], "Beyaz"); yuz([(6, 4.55, U), (-6, 4.55, U), (m, 4.55, zr - .1)], "Beyaz")
        for x0, z0, x1, z1 in ((-6 - s, e0, m, zr), (m, zr, 6 + s, e1)): a = math.degrees(math.atan2(z1 - z0, x1 - x0)); yuz([(x0, -7.32, z0 - .34), (x1, -7.32, z1 - .34), (x1, -7.32, z1 + .04), (x0, -7.32, z0 + .04)], "Mavi")
        kutu((-6 - s - .03, -1.1, e0 - .13), (.08, 11.4, .34), "Mavi"); kutu((6 + s + .03, -1.1, e1 - .13), (.08, 11.4, .34), "Mavi")
        yazi("LİSANSÜSTÜ EĞİTİM", 1.2, -6.8, U + .55, .32, "Siyah"); yazi("ÖĞRETİM VE ARAŞTIRMA ENSTİTÜSÜ", 1.2, -6.8, U + .08, .28, "Siyah")
        kolonlar([(5.75, v) for v in (-6.5, -2.6, 1.3, 5.0)], 0, h, .35, "Beyaz")
        for v in (-4.2, 2.6): pencere(4.2, v, .1, 1.1, 2.3, "koyu", 0, "Kahve")
        for v in (-1.8, .4): pencere(4.2, v, 1.0, 1.5, 1.2, "koyu", 0, "Hardal")
        plaka(dik(4.2, -6.7, 6.1, 5.3), 0, .12, "Beton", kati=True); anten(4.6, 5.6, U, 2.2); silindir(-3.5, 5.7, U + .3, U + .9, .08, "Metal", n=5, uzak=False); silindir(-3.5, 5.7, U + .9, U + 1.2, .15, "Beyaz", n=10, r2=.8)
        for v, z in ((-3.6, 2.5), (-.8, 2.9), (2.1, 2.5)): klima(-6, v, z, 180)


# ---------------------------------------------------------------- turizm, merkez kafeterya, iletişim
@bina("COMM")
def comm():
    with yerel(321, -184, 34.9):
        h = 3.8; U = 3 * h; w4 = cephe("dortlu", 3.5, 2.5, 1.8, .95, nervur=(.35, .22, "Beyaz")); w3 = cephe("izgara", 4.45, 3.7, 2.3, .55, bos=.3, nervur=(.6, .55, "Beyaz"), denizlik=False); mv = "MaviAcik"
        dr = cephe("dar", 3.4, 1.3, .9, 1.5)
        govde([(-29.7, -7.6, cephe("ikili", 2.3, .9, 1.1, 1.3)), (-24.6, -7.6, [cephe("uclu", 4.45, 1.5, .7, 2.3, bos=.3), w3, w3]), (14.1, -7.6), (14.1, 3.6, w4), (-13, 3.6, w4), (-29.7, 3.6)], kat=3, kat_h=h, parapet=.8)
        # kuzeydoğu bloğu
        govde([(13.9, -7.6, [cephe("uclu", 4.45, 1.5, .7, 2.3, bos=.3), w3, w3]), (27.4, -7.6), (27.4, 10.3, w4), (13.9, 10.3)], kat=3, kat_h=h, parapet=.8)
        for z, k in ((h, "MaviAcik"), (2 * h, "MaviAcik"), (U + .3, "Mavi")): kutu((1.4, -8.15, z), (52.1, 1.3, 1.15), k); kutu((1.4, -8.15, z + .6), (52.3, 1.45, .08), "Beyaz")
        # güneybatı ucu: küçük pencere + uzun şerit
        for f in range(3):
            tip = ("koyu", "Kahve") if f == 0 else ("dortlu", "Beyaz"); pencere(-29.7, 1.7, f * h + 1.05, 1.7, 1.5, "uclu" if f else "koyu", 180, tip[1])
            for i in range(4): pencere(-29.7, -.6 - i * 1.62, f * h + 1.05, 1.6, 1.5, tip[0], 180, tip[1] if i in (0, 3) else None)
            levha(-29.7, -3.03, f * h + .98, 6.7, .1, tip[1], 180, .16)
        # kuzeydoğu ucu: solda şerit pencereler, sağda sağır çıkma, alçak beyaz ızgara, giriş saçağı
        for f in (1, 2):
            for i in range(4): pencere(27.4, -6.3 + i * 1.72, f * h + 1.0, 1.7, 1.7, "dortlu", 0, "Beyaz" if i in (0, 3) else None)
        blok(27.0, 1.6, 28.5, 10.0, 1, U + .5, parapet=1.3, cati="BeyazKirli", esya=False); lamel(28.5, 2.4, 28.5, 9.2, .4, 2.9, 22, .22, "Beyaz", True, .09)
        sacak(dik(27.5, -8.6, 35.4, 1.4), 3.55, .55, "Beyaz"); kolonlar([(x, y) for x in (30, 34.7) for y in (-7.9, -3.6, .7)], .45, 3.55, .42, "TasKaplama"); plaka(dik(27.4, -8.4, 35.0, 1.3), 0, .45, "Beton", "TasKaplama", kati=True); merdiven(35.0, -3.5, 9.6, 3, 0, .15, .35, "Beton")
        camcephe([(27.45, -6.9), (27.45, .9)], .45, 3.4, "camkapi", 1.95, 3)   # fakülte 2024'te eski DAÜ 1'e taşındı, tabela kalktı
        # kuzeybatı yüzü: mavi düz kule, mavi dar merdiven kulesi, tek katlı ek
        blok(11.0, 3, 13.95, 7.35, 1, U + 1.3, N=None, duvar=mv, parapet=.35, esya=False)
        for f in range(3): pencere(12.5, 7.35, f * h + 1.7, .9, 1.1, "kucuk", 90); pencere(11.0, 5.4, f * h + 1.7, .9, 1.1, "kucuk", 180)
        blok(-16.8, 3, -13, 8.5, 1, U + 3, duvar=mv, parapet=0, esya=False); sacak(dik(-17.3, 2.4, -12.5, 9.0), U + 3, .3, "Beyaz")
        for f in range(4): pencere(-14.9, 8.5, f * h + 1.4, .8, 1.5, "dar", 90)
        kutu((-12.4, 6.6, 7), (.8, .8, 14), "Metal"); pencere(-13, 7.4, .05, 1.1, 2.2, "kapi", 0)
        blok(-28.9, 3.3, -17.6, 7.9, 1, 3.3, N=cephe("ikili", 2.7, 1.5, 1.2, 1.1), W=cephe("ikili", 2.7, 1.5, 1.2, 1.1), parapet=.35)
        blok(-3, -3.4, 1.6, 1, 1, 2.7, taban=U, S=cephe("kucuk", 2, .9, .9, 1), duvar="Turkuaz", parapet=.25, esya=False); boru(-21, 3.9, 3.6, U + 1.6, .22)
        for x in (-9.4, 1.1, 8.0): klima(x, 3.6, 2 * h - .1, 90); klima(x - 3.4, 3.6, h - .2, 90)


def egim_c(x0, y0, x1, y1, en, z0, z1):
    """Yalnız çarpışma: basamakların üstündeki eğik yüz. (x0,y0) ucu z0, (x1,y1) ucu z1."""
    L = math.dist((x0, y0), (x1, y1)); nx, ny = (y1 - y0) / L * en / 2, -(x1 - x0) / L * en / 2; K._S["C"].yuz([(*K._g((x0 + nx, y0 + ny)), K._z(z0)), (*K._g((x1 + nx, y1 + ny)), K._z(z1)), (*K._g((x1 - nx, y1 - ny)), K._z(z1)), (*K._g((x0 - nx, y0 - ny)), K._z(z0))], "c", None)


@bina("TOURISM")
def tourism():
    """C planlı, iki köşesi kesik; köşelerde çokgen cumba, üstte gri kutu pencere, kiremit çatılar."""
    with yerel(212, -130, 33.4):
        h = 3.5; U = 4 * h; nv = (.35, .5, "Beyaz"); L = cephe("dortlu", 3.95, 2.6, 1.8, .9, nervur=nv, bos=.4); b = cephe("dortlu", 4.05, 3.0, 1.8, .9, nervur=(.3, .25, "Beyaz"), bos=.2); c1 = cephe("dortlu", 3.4, 2.2, 1.7, .95)
        # uzun batı kolu: mahya kol boyunca
        blok(-12.75, -15.7, -1.6, 17.2, 4, h, W=L, E=c1, parapet=.45, cati="DuzCati", esya=False); besik(dik(-12.75, -12.5, -1.6, 14.1), U + .45, 2.5, "Kiremit_Cati", .75, mahya=1)
        # iki köşe
        for v0, v1, k in ((-24.8, -12.4, 1), (26.3, 14.0, -1)):
            P = [(-13.2, v0 + 5 * k), (-8.2, v0), (2, v0), (2, v1), (-12.2, v1), (-12.2, v0 + 9.2 * k), (-13.2, v0 + 9.2 * k)]
            if k < 0: P = [P[1], P[0], P[6], P[5], P[4], P[3], P[2]]
            Q = [q + ((cephe("dortlu", 4, 2.3, 1.7, .95, say=1),) if (q == (-8.2, v0) and k > 0) or (q == (2, v0) and k < 0) else ()) for q in P]
            govde(Q, kat=4, kat_h=h, parapet=.55, esya=False)
            silindir(-6.0, v1 - 5.4 * k, U, U + 1.0, 2.9, "Beyaz", n=8); silindir(-6.0, v1 - 5.4 * k, U + .95, U + 2.3, 3.7, "Kiremit_Cati", n=8, r2=.15)
            # üst katta gri kutu pencereler, altlarında ikişer dar pencere
            for x, y, yo in ((-13.2, v0 + 7.1 * k, 180), (-6.1, v0, 270 if k > 0 else 90)):
                with yerel(x, y, yo):
                    blok(-.2, -1.75, 1.05, 1.75, 1, 3.9, taban=3 * h - .25, E=cephe("ikili", 4, 2.6, 2.3, .75, bos=.3, denizlik=False), duvar="GriAcik", parapet=0, cati="GriAcik", tavan=True, esya=False)
                    for f in range(3):
                        for d in (-.55, .55): pencere(0, d, f * h + 1.1, .62, 1.45, "dar", 0)
            # kesik köşe: kapı, tabela, cumba, geniş üst pencere
            with yerel(-10.7, v0 + 2.5 * k, 225 if k > 0 else 135):
                bay = [(-.2, -2.2), (0, -2.2), (1.05, -1.25), (1.05, 1.25), (0, 2.2), (-.2, 2.2)]; kutle(bay, 1, 2 * h - .3, taban=h + .1, duvar="GriAcik", cephe=None, parapet=.1, cati="GriAcik", tavan=True, esya=False)
                for f in (1, 2):
                    z = f * h + 1.25
                    for (ax, ay), (bx, by), t in (((0, -2.2), (1.05, -1.25), "dar"), ((1.05, -1.25), (1.05, 1.25), "uclu"), ((1.05, 1.25), (0, 2.2), "dar")): L_ = math.dist((ax, ay), (bx, by)); pencere((ax + bx) / 2, (ay + by) / 2, z, L_ - .22, 1.75, t, math.degrees(math.atan2(-(bx - ax), by - ay)), "Beyaz", .03)
                    for y in (-2.85, 2.85): pencere(0, y, z, .75, 1.6, "dar", 0)
                for y in (-1.45, 1.45): pencere(0, y, 3 * h + .7, 2.8, 2.05, "uclu", 0)
                levha(1.05, 0, h + .62, 2.5, 1.0, "BeyazKirli", 0, .05)
                if k > 0: yazi("FACULTY OF", 1.1, 0, h + .8, .26, "Siyah", 0); yazi("TOURISM", 1.1, 0, h + .4, .26, "Siyah", 0)
                else: yazi("TURİZM FAKÜLTESİ", 1.1, 0, h + .8, .2, "Siyah", 0); yazi("FACULTY OF TOURISM", 1.1, 0, h + .42, .18, "Siyah", 0)
                ahsap(0, 0, .45, 2.9, 2.7, 0)
                for y in (-2.6, 2.6): pencere(0, y, 1.1, .8, 1.5, "parmaklik", 0)
                for i, rr in enumerate((3.9, 3.45, 3.0)): plaka([(-.1, -rr)] + yay(-.1, 0, rr, -90, 90, 10)[1:-1] + [(-.1, rr)], 0 if i == 0 else i * .15 - .02, .15 * (i + 1), "Beton")
                egim_c(2.8, 0, 3.95, 0, 5, .45, 0); carpisma_kutu((1.35, 0, .22), (2.9, 5.4, .44))
        # doğu uçları: kiremit beşik, alın duvarı doğuya
        blok(1.8, -24.8, 14.3, -12.4, 4, h, S=b, E=[cephe("ikili", 5, 1.5, 1.4, 1), cephe("ikili", 5, 1.5, 1.4, 1), cephe("ikili", 5, 1.5, 1.4, 1), cephe("dortlu", 4.6, 2.0, 1.7, .9)], N=c1, parapet=.25, cati=None); besik(dik(1.8, -24.8, 14.3, -12.4), U + .25, 2.4, "Kiremit_Cati", .45, mahya=0)
        blok(1.8, 12.8, 12.4, 26.3, 4, h, S=b, N=b, E=[None, c1, c1, cephe("dortlu", 2.75, 2.65, 1.8, .85, bos=.2)], parapet=.25, cati=None); besik(dik(1.8, 12.8, 12.4, 26.3), U + .25, 2.4, "Kiremit_Cati", .45, mahya=0)
        # ortadaki alçak kırma çatılı salon, ara parça, merdiven kulesi, çelik yangın merdiveni
        blok(-1.9, -2.4, 11.2, 9.2, 2, 3.4, S=c1, E=c1, N=c1, parapet=0, cati=None); kirma(dik(-1.0, -2.4, 11.2, 9.2), 6.8, 2.3, "Kiremit_Cati", .55)
        blok(-1.9, -12.6, 1.8, -2.2, 3, h, E=cephe("ikili", 3.2, 1.4, 1.4, 1), parapet=0, cati=None); tekegim(-1.6, -12.4, 1.8, -2.2, 3 * h, 3 * h + 1.1, 0, "Kiremit_Cati", sacak=.35)
        blok(-1.9, 9.0, 3.6, 13.2, 1, U + 2.4, parapet=.35, esya=False); kutu((4.3, 10.6, 8.2), (.75, .75, 16.4), "Metal"); kutu((4.3, 10.6, 16.6), (1.3, 1.3, .4), "Metal")
        for x in (5.3, 7.5):
            for y in (9.9, 12.4): kutu((x, y, 6.5), (.1, .1, 13), "GriAcik")
        for i in range(8): kutu((6.4, 9.95 + (i % 2) * 2.0, .9 + i * 1.75), (2.3, 1.0, .08), "Gri"); dam([(5.45 + (i // 2 % 2) * 1.1, 10.4, .95 + (i - (i % 2 == 0)) * 1.75 + (0 if i % 2 == 0 else 0)), (6.35 + (i // 2 % 2) * 1.1, 10.4, .95 + (i - (i % 2 == 0)) * 1.75), (6.35 + (i // 2 % 2) * 1.1, 12.0, .95 + i * 1.75), (5.45 + (i // 2 % 2) * 1.1, 12.0, .95 + i * 1.75)], "Gri", 0, kati=False) if i % 2 else None
        pencere(14.3, -18.6, .05, 1.8, 2.5, "camkapi", 0); sacak(dik(14.2, -20.2, 16, -17), 2.75, .22, "Beyaz")
        for x, f in ((3.9, 2), (7.9, 1), (11.9, 3), (7.9, 3)): klima(x + 2.0, -24.8, f * h + .5, 270)
        for v in (-9.3, 1.2, 8.2): klima(-12.8, v, 2 * h + .35, 180)


@bina("MERKEZ")
def merkez():
    """Merkez kafeterya: geniş saçaklı kiremit beşik çatı, bordo alınlar; batısında bordo saçak bantlı alçak ek."""
    with yerel(283, -92, 34.3):
        a = cephe("dortlu", 3.6, 2.5, 1.5, 1.0, bos=.6); u = cephe("uclu", 3.6, 2.7, .75, .55, bos=.6, denizlik=False)
        blok(-7.8, -16.7, 8.2, 15.9, 1, 3.4, S=a, E=a, N=a, W=a, parapet=0, cati=None); blok(-7.8, -16.7, 8.2, 15.9, 1, 1.7, taban=3.4, S=u, E=u, N=u, W=u, parapet=0, cati=None)
        besik(dik(-7.8, -16.7, 8.2, 15.9), 5.1, 3.0, "Kiremit_Cati", 1.3, "Bordo", "Bordo", .32, mahya=1)
        for y, yo in ((-16.7, 270), (15.9, 90)): pencere(.2, y, 5.7, 2.2, 1.0, "uclu", yo); levha(.2, y, 3.35, 15.6, .32, "Bordo", yo, .14)
        for v in (-12.5, -5.3, 1.9, 9.1): kutu((8.95, v, 2.25), (.3, .3, 4.5), "Bordo")
        # batı eki
        blok(-15.5, -7.2, -7.6, 7.2, 1, 3.1, S=cephe("kucuk", 1.9, .75, .75, 1.6), W=cephe("kucuk", 2.3, .75, .75, 1.6), N=None, parapet=.5, bant=("Bordo", .75, .14))
        yazi("MERKEZ KAFETERYA", -11.6, -7.34, 3.27, .42, "Beyaz", 270)
        # giriş sundurması
        plaka(dik(-13.4, 7.2, -7.8, 11.6), 0, .3, "BetonKoyu", "TasKaplama", kati=True); merdiven(-10.6, 11.6, 5.4, 2, 90, .15, .34, "Beton")
        for x in (-13.0, -10.4, -8.3): kutu((x, 11.2, 1.6), (.26, .26, 2.6), "Kirmizi", kati=True)
        dam([(-13.8, 12.2, 3.0), (-13.8, 7.0, 3.55), (-7.6, 7.0, 3.55), (-7.6, 12.2, 3.0)], "Bordo", .22, "Bordo"); pencere(-10.6, 7.2, .3, 3.4, 2.5, "camkapi", 90); pencere(-7.8, 9.6, .3, 2.6, 2.5, "camkapi", 180)
        boru(5.6, 13, 5, 9.6, .28, "GriAcik"); silindir(5.6, 13, 9.5, 9.9, .45, "GriAcik", n=8, r2=.1); boru(-9, -5, 3.1, 5.6, .3); kutu((-12, 1, 3.7), (1.8, 1.2, 1.1), "GriAcik"); kutu((-12, -2.4, 3.6), (1.2, 1.0, .9), "BeyazKirli")
        pencere(8.2, -14.2, .05, 1.4, 2.3, "kapi", 0); pencere(8.2, 13.6, .05, 1.4, 2.3, "kapi", 0)


# ---------------------------------------------------------------- mimarlık ofisleri ve stüdyolar
@bina("ARCHSTUDIOS1")
def archofis():
    """Mimarlık ofis bloğu: beyaz, kademeli, bordo shingle çatılar, bahçe yanında mavi merdiven kuleleri. PLAN_09."""
    with yerel(106, 10, 34.0):
        # Demirtaş (2023), Revit kesiti s. 67: döşemeler 0 / 3.06 / 6.12 / 9.18 m.
        # Kulede +11.88'e kitin yakında çizdiği 7 cm harpuşta dahildir.
        h = 3.06
        kule_parapeti = .40
        kule_dami = 11.88 - kule_parapeti - .07
        w = cephe("dortlu", 3.05, 1.35, 1.25, 1.0, bos=.5); w2 = cephe("dortlu", 3.4, 1.35, 1.25, 1.0, bos=.5); q = cephe("dortlu", 4.5, 1.2, 1.2, 1.05, bos=1.2); kc = SHINGLE
        def yan(x, y0, y1, za, zb, x2, kal=.3): kanat(x, y0, x2, y0, 0, za, zb, kal); kanat(x, y1, x2, y1, 0, za, zb, kal)
        # E blok (kuzey): önde iki katlı kısım, arkada üç katlı, ortada beyaz mahya duvarı
        blok(-12.4, 14.4, -7.6, 34.5, 1, 5.6, parapet=0, cati=None)
        for z in (1.0, h + 1.0):
            for v in (17.2, 20.6, 24.4, 28.0, 31.6): pencere(-12.4, v, z, 1.35, 1.15, "dortlu", 180)
        tekegim(-12.4, 14.4, -7.6, 34.5, 5.6, 7.0, 180, kc, sira=5); kutu((-12.55, 24.45, 5.52), (.45, 20.4, .3), "Bordo")
        blok(-7.8, 14.4, -1.4, 34.5, 1, 7.4, parapet=0, cati=None); tekegim(-7.8, 14.4, -1.4, 34.5, 7.4, 9.3, 180, kc, sira=5); kutu((-7.92, 24.45, 7.32), (.4, 20.4, .26), "Bordo")
        blok(-1.6, 14.2, -.9, 34.6, 1, 9.9, parapet=0, cati="Beyaz", esya=False)
        # Eğimli kanatların saçakları aynı kotta kalır, üst kat pencereleri döşemeyi izler.
        blok(-1.1, 14.4, 5.1, 34.5, 2, 7.4 - h, zemin_h=h, E=w, parapet=0, cati=None); tekegim(-1.1, 14.4, 5.1, 34.5, 7.4, 9.2, 0, kc, sira=5); kutu((5.22, 24.45, 7.32), (.4, 20.4, .26), "Bordo")
        for u0, u1 in ((-7.8, -1.4), (-1.1, 5.1)):
            for z in (1.1, h + 1.1):
                for t in (.3, .72): pencere(u0 + (u1 - u0) * t, 34.5, z, 1.35, 1.25, "dortlu", 90)
        for x0, z0, x1, z1 in ((-12.7, 5.9, -7.6, 7.35), (-7.8, 7.8, -1.4, 9.7), (5.4, 7.75, -1.1, 9.6)): kanat(x0, 34.55, x1, 34.55, min(z0, z1) - .5, z0, z1, .3); kanat(x0, 14.3, x1, 14.3, min(z0, z1) - .5, z0, z1, .3)
        # D merdiven holü (düz çatı) ve mavi kulesi
        blok(-8.2, 5.9, 8.6, 14.4, 3, h, W=None, E=None, parapet=.9, esya=False)
        blok(-8.9, 8.0, -4.6, 11.4, 1, kule_dami, duvar="Mavi", parapet=kule_parapeti, esya=False)
        for z in (h + 1.05, 2 * h + 1.05): pencere(-8.2, 12.9, z, 1.5, 1.6, "uclu", 180)
        # C blok: üç kat, düz beyaz
        blok(-8.4, -5.5, 6.2, 6.2, 3, h, W=[q, q, cephe("dortlu", 3.0, 1.2, 1.2, 1.05, bos=.6)], parapet=1.1)
        blok(6.0, -5.9, 12.6, 14.2, 2, 6.6 - h, zemin_h=h, E=w, parapet=0, cati=None); tekegim(6.0, -5.9, 12.6, 14.2, 6.6, 8.5, 0, kc, sira=5); kutu((12.72, 4.15, 6.5), (.4, 20.2, .26), "Bordo")
        for v in (-5.95, 14.25): kanat(12.9, v, 6.0, v, 6.1, 6.95, 8.9, .3)
        # B merdiven holü ve mavi kulesi; doğu yanında mavi giriş bloğu
        blok(-3.9, -14.2, 8.2, -5.3, 3, h, parapet=.9, esya=False)
        blok(-4.9, -11.6, -1.8, -8.3, 1, kule_dami, duvar="Mavi", parapet=kule_parapeti, esya=False)
        pencere(-3.9, -6.8, h + 1.05, 1.5, 2 * h - 1.7, "camduvar", 180)
        blok(8.0, -14, 12.75, -5.7, 2, h, parapet=.5, duvar="Beyaz", esya=False); blok(9.0, -12.2, 12.95, -7.6, 1, 7.4, duvar="Mavi", parapet=.2, esya=False)
        # A blok (güney): bahçe yanında tek katlı eğimli kısım, üç katlı gövde, doğuda iki katlı kısım
        blok(-4, -35.1, .4, -13.9, 1, 3.0, W=w2, parapet=0, cati=None); tekegim(-4, -35.1, .4, -13.9, 3.0, 4.3, 180, kc, sira=5); kutu((-4.14, -24.5, 2.92), (.45, 21.4, .28), "Bordo")
        blok(.2, -35.1, 6.6, -13.9, 1, 8.7, parapet=0, cati=None); tekegim(.2, -35.1, 6.6, -13.9, 8.7, 10.3, 180, kc, sira=5); kutu((.08, -24.5, 8.62), (.4, 21.4, .26), "Bordo"); blok(6.4, -35.2, 7.2, -13.8, 1, 10.9, parapet=0, cati="Beyaz", esya=False)
        for v in range(6): pencere(.2, -32.9 + v * 3.35, 4.6, 1.35, .9, "dortlu", 180); pencere(.2, -32.9 + v * 3.35, 2 * h + 1, 1.35, 1.2, "dortlu", 180)
        blok(7.0, -35.1, 12.6, -13.9, 2, 6.6 - h, zemin_h=h, E=w, parapet=0, cati=None); tekegim(7.0, -35.1, 12.6, -13.9, 6.6, 8.4, 0, kc, sira=5); kutu((12.72, -24.5, 6.5), (.4, 21.4, .26), "Bordo")
        for kat, akslar in enumerate(((-2, 2.6, 9.6), (2.6, 9.6), (3.4,))):
            for u_ in akslar: pencere(u_, -35.1, kat * h + 1.1, 1.35, 1.25, "dortlu", 270)
        for x0, z0, x1, z1 in ((-4.3, 3.35, .4, 4.75), (0, 9.05, 6.6, 10.75), (12.9, 6.95, 7.0, 8.85)): kanat(x0, -35.15, x1, -35.15, min(z0, z1) - .5, z0, z1, .3); kanat(x0, -13.85, x1, -13.85, min(z0, z1) - .5, z0, z1, .3)
        # girişler: iki merdiven holünün iki yanında küçük saçaklar, basamak ve rampa
        for x, y, yo in ((-8.2, 7.0, 180), (-3.9, -13.0, 180), (8.6, 10, 0)):
            if yo == 0: continue
            with yerel(x, y, yo): plaka(dik(-.05, -1.5, 1.9, 1.5), 0, .3, "Beton", kati=True); merdiven(1.9, 0, 3.0, 2, 0, .15, .32); pencere(0, 0, .3, 1.8, 2.3, "camkapi", 0); sacak(dik(-.05, -1.7, 2.1, 1.7), 2.85, .25, "Beyaz"); kolonlar([(1.8, -1.45), (1.8, 1.45)], .3, 2.85, .22)
        for y in (-9.9, 11.4):
            with yerel(12.95 if y < 0 else 12.6, y, 0): plaka(dik(-.05, -1.6, 2.0, 1.6), 0, .3, "Beton", kati=True); merdiven(2.0, .6, 1.8, 2, 0, .15, .32); rampa(1.0, -5.2, 1.0, -1.6, 1.5, 0, .3); pencere(0, 0, .3, 1.9, 2.3, "camkapi", 0); sacak(dik(-.05, -1.8, 2.2, 1.8), 2.85, .25, "Mavi"); korkuluk([(1.9, -5.2), (1.9, -1.6)], .15, .9, "GriAcik", 1.8)
        for v in (-30.4, -20.6, 17.6, 24.2): klima(12.6 if v < 0 else 5.1, v, 2.9 if v < 0 else 3.4, 0)


def studyo(x0, y0, x1, y1, yon, za, zy, renk, burun=.7, **pen):
    """Stüdyo parçası: tek yöne eğimli koyu çatı, iki yanında çatıdan yüksek beyaz sivri duvarlar, arkada yüksek duvar."""
    blok(x0, y0, x1, y1, 1, za, parapet=0, cati=None, **pen); tekegim(x0, y0, x1, y1, za, zy, yon, renk); e = (zy - za) / ((x1 - x0) if yon in (0, 180) else (y1 - y0)); a, b = za + .4 - e * burun, zy + .4
    if yon == 270: U = [(x0, y0 - burun, x0, y1), (x1, y0 - burun, x1, y1)]; A = (x0, y1, x1, y1)
    if yon == 90: U = [(x0, y1 + burun, x0, y0), (x1, y1 + burun, x1, y0)]; A = (x0, y0, x1, y0)
    if yon == 180: U = [(x0 - burun, y0, x1, y0), (x0 - burun, y1, x1, y1)]; A = (x1, y0, x1, y1)
    if yon == 0: U = [(x1 + burun, y0, x0, y0), (x1 + burun, y1, x0, y1)]; A = (x0, y0, x0, y1)
    for p in U: kanat(*p, 0, a, b, .28)
    kanat(*A, za, b, b, .26)
    # damlalık
    m = {270: ((x0 + x1) / 2, y0 - .12, x1 - x0 - .3, .3), 90: ((x0 + x1) / 2, y1 + .12, x1 - x0 - .3, .3), 180: (x0 - .12, (y0 + y1) / 2, .3, y1 - y0 - .3), 0: (x1 + .12, (y0 + y1) / 2, .3, y1 - y0 - .3)}[yon]; kutu((m[0], m[1], za - .02), (m[2], m[3], .2), "BeyazKirli")


def studyo_L(renk, golge=False):
    """2 ve 4 numaralı stüdyoların ortak planı: rüzgar gülü gibi dizilmiş dört parça."""
    b = cephe("izgara", 3.5, 2.7, 2.1, .7, bos=.7); n = cephe("dortlu", 2.5, 1.5, 1.7, .9, bos=.9); k = cephe("dortlu", 3.4, 1.6, 1.4, 1.1, bos=.9)
    studyo(-14.4, -11.3, -4.6, 4.9, 180, 3.6, 6.6, renk, W=b, S=None, N=None)
    studyo(-4.4, -11.3, 10.4, -5.0, 270, 3.7, 6.2, renk, S=b, E=k)
    studyo(2.4, -2.4, 10.4, 12.9, 0, 3.6, 6.4, renk, E=n, N=k)
    studyo(-4.4, -4.8, 2.2, 4.9, 90, 3.5, 5.9, renk, burun=.4, N=None)
    kutu((6.4, -3.7, 1.6), (7.8, 2.4, 3.2), "Bordo"); pencere(10.3, -3.7, .1, 1.7, 2.4, "camkapi", 0, "Kirmizi")
    # avluya bakan giriş
    ahsap(-1.2, 4.9, .1, 2.0, 2.5, 90, 2, 4, "Bordo"); sacak(dik(-3.0, 4.8, .8, 6.4), 2.8, .2, "Beyaz"); plaka(dik(-3.4, 4.9, 1.2, 6.6), 0, .12, "Beton", kati=True)
    for i in range(3): pencere(2.4, 6.6 + i * 2.4, 2.3, 1.3, .8, "ikili", 180)
    if golge:
        for x in (-1.9 + i * 3.5 for i in range(4)):
            if x > 10: continue
            for i in range(4): kutu((x, -12.0 - .0 * i, 2.95 - i * .3), (2.95, .75, .05), "Metal", egim=-14)
            for s in (-1.42, 1.42): kutu((x + s, -11.95, 2.5), (.06, .8, 1.1), "Metal", uzak=False)
        sacak(dik(-4.2, -13.6, 10.2, -11.2), 3.35, .12, "GriAcik"); plaka(dik(-4.2, -14.0, 10.4, -11.35), 0, .1, "Beton", kati=True); plaka(dik(-17.2, -11.2, -14.5, 4.6), 0, .1, "Beton", kati=True)
        for x in (-3.2, .4, 4.0, 7.6, 10.0): kutu((x, -15.3, .35), (.25, 2.6, .7), "Beyaz", kati=True)
        for y in (-9.8, -6.4, -3.0, .4, 3.8): kutu((-18.4, y, .35), (2.4, .25, .7), "Beyaz", kati=True)


@bina("ARCHSTUDIOS2")
def studyo2():
    with yerel(154, -67, 34.6): studyo_L("KoyuKiremit_Cati"); yazi("STÜDYO", 6.4, 12.95, 2.95, .3, "Antrasit", 90)


@bina("ARCHSTUDIOS4")
def studyo4():
    with yerel(133, -94, 34.6): studyo_L("KoyuKiremit_Cati", True); yazi("MİMARLIK FAKÜLTESİ STÜDYOLARI", -10.4, -11.45, 3.0, .26, "Antrasit", 270)


@bina("ARCHSTUDIOS3")
def studyo3():
    with yerel(94, -78, 35.7):
        kc = "KoyuKiremit_Cati"; b = cephe("dortlu", 3.4, 2.2, 1.8, .9, bos=.8); d = cephe("ikili", 2.2, 1.3, 1.4, 1.1, bos=.8)
        studyo(-9.8, -6.9, .4, 11.8, 180, 3.9, 7.1, kc, W=d, N=None)
        studyo(.6, 3.2, 15.2, 11.8, 90, 3.6, 6.4, kc, N=b, E=d)
        studyo(.6, -6.7, 7.2, 3.0, 0, 3.6, 5.7, kc, burun=.3, E=None)
        studyo(-9.0, -15.0, 7.1, -8.7, 270, 3.7, 6.3, kc, S=b, E=d)
        kutu((-1.0, -7.8, 1.6), (15.6, 1.8, 3.2), "Beyaz"); ahsap(7.2, -1.9, .1, 2.2, 2.5, 0, 2, 4, "Bordo"); sacak(dik(7.1, -3.8, 9.0, 0), 2.85, .2, "Beyaz"); plaka(dik(7.2, -4.4, 9.4, .6), 0, .12, "Beton", kati=True)
        kanat(-9.9, -15.3, -9.9, -7.0, 0, 3.6, 7.6, .3); pencere(6.8, -7.8, .1, 1.3, 2.3, "kapi", 0)


@bina("HIDDENCAFE")
def hiddencafe():
    """Stüdyoların arasındaki kantin: küçük beyaz büfe, üstünde geniş ince beyaz saçak."""
    with yerel(130, -73, 31.7):
        blok(-5.0, -2.2, 4.8, 2.9, 1, 3.0, S=cephe("dortlu", 3.2, 1.5, 1.2, 1.2), E=cephe("dortlu", 3.2, 1.5, 1.2, 1.2), parapet=0, cati=None)
        plaka(dik(-8.2, -2.7, 5.4, 6.2), 3.05, 3.45, "Beyaz", "BeyazKirli", kati=True); kolonlar([(-7.8, 5.8), (-3.4, 5.8), (1.0, 5.8), (5.0, 5.8), (-7.8, -1.9), (-7.8, 1.9)], 0, 3.05, .16, "GriAcik")
        for x in (-3.2, -.4): pencere(x, 2.9, 1.05, 2.5, 1.45, "koyu", 90, "Kahve")
        kutu((-1.8, 3.25, 1.0), (5.6, .75, .1), "Ahsap"); kutu((-1.8, 3.1, .5), (5.4, .4, .95), "Ahsap"); pencere(3.4, 2.9, .05, 1.3, 2.3, "kapi", 90); levha(-.2, 6.2, 3.25, 7, .5, "Beyaz", 90, .06); yazi("MİMARLIK FAKÜLTESİ STÜDYOLAR KANTİNİ", -.2, 6.28, 3.25, .27, "Antrasit", 90)
        plaka(dik(-8.2, 2.9, 5.4, 6.4), 0, .1, "Beton", "TasKaplama", kati=True)
        for x in (-6.4, -3.0, 3.2): kutu((x, 4.9, .74), (1.3, .75, .06), "Ahsap", uzak=False); kutu((x, 4.9, .4), (.1, .5, .66), "Antrasit", uzak=False); [kutu((x, 4.9 + t, .5), (1.2, .28, .05), "Ahsap", uzak=False) for t in (-.65, .65)]


# ---------------------------------------------------------------- sağlık merkezi
# Kaynak: Khakzar tezindeki plan ve görünüşler (ölçek), DAÜ-PDRAM ve 2013/2017/2021 fotoğrafları (kütle, doğrama, eşya).
# Yerel eksen: x doğu (avlu, PDRAM), -x cadde; z = 0 doğu avlu. Gerçekte yapı yamaçta: kuzey ve doğu iki kat, batı ile oda kanadı tek kat.
# Oyunun arazisi burada düz, bu yüzden yamaç (çim set, yarım ay araç yolu, istinat duvarı, basamaklar) binanın kendi modelinde durur.
SM_ANA, SM_SACAK, SM_CATI, SM_UST = 3.3, 6.4, 7.35, 8.0   # ana kat döşemesi, revak saçak altı, çatı yüzeyi, parapet üstü
SM_Y = 12.9                                               # iki girişin ortak ekseni
SM_AKS = [-1.24 - 3.7 * i for i in range(7)]              # oda kanadının 7 gözü
SM_KESIT = dict(H5=((0, .2, .405, .595, .8, 1), {1: (.5,), 3: (.5,)}, (1, 3)), U3=((0, .3, .7, 1), {1: (.52,)}, (1,)), U3D=((0, .3, .7, 1), {}, (0, 2)), K3=((0, .24, .76, 1), {}, (0, 2)), I2=((0, .5, 1), {0: (.52,), 1: (.52,)}, ()), D1=((0, 1), {}, (0,)), P2=((0, .5, 1), {}, ()), KAPI=((0, .5, 1), {}, ()), PAR1=((0, 1), {0: (.80,)}, ()))
SM_UZAK = dict(H5="uclu", U3="uclu", U3D="uclu", K3="uclu", I2="ikili", D1="kucuk", P2="koyu", KAPI="camkapi", PAR1="koyu")   # uzak modelde çerçeve dokudan gelir


def sm_oda(jaluzi, rnd):
    """KampusCam odayı bu sayıdan kurar: jaluzisi kapalı (ya da kumaş perdesiz, içi görünen) bir oda seç."""
    z = lambda s, k: (math.sin(s * 91.7 + k * 17.3) * 43.758) % 1
    return rnd.choice([i / 255 for i in range(3, 253) if (z(i / 255, 8) < .33 and z(i / 255, 9) < .5) == jaluzi and (jaluzi or z(i / 255, 8) < .7)])


def sm_mal(P, mat, uv=None, k=None, uzak=False, kati=False):
    """Yerel noktalardan, paletin dışındaki bir malzemeyle yüz (Zemin, Yaprak, Bordur, Parke). uv verilmezse metre cinsinden plan."""
    G = [(*K._g(p[:2]), K._z(p[2])) for p in P]
    for M in K._hedef(uzak): M.yuz(G, mat, uv or [tuple(p[:2]) for p in P], k)
    if kati: K._S["C"].yuz(G, "c", None)


def sm_duvar(a, b, z0, z1, delik=(), renk="Beyaz", gir=.17, kati=True, uzak=True, jaluzi=.75):
    """a'dan b'ye duvar; dışı yürüyüş yönünün sağı. delik: (a'dan uzaklık, alt kot, en, boy, doğrama tipi[, jaluzili mi])."""
    A, B = np.array(K._g(a), float), np.array(K._g(b), float); L = float(np.linalg.norm(B - A)); d = (B - A) / L; n = np.array([d[1], -d[0]]); M, U = K._S["L0"], K._S["L1"]; k = dict(L=L, z0=K._z(z0), H=z1 - z0); rnd = random.Random(int(abs(a[0] * 31 + a[1] * 17 + z0 * 7) * 10))
    xs = sorted({0., L} | {q[0] + t * q[2] / 2 for q in delik for t in (-1, 1)})
    for s0, s1 in zip(xs, xs[1:]):
        z = z0
        for p, r in sorted((q[1], q[1] + q[3]) for q in delik if abs((s0 + s1) / 2 - q[0]) < q[2] / 2) + [(z1, z1)]: K._duvar(M, renk, A, B, K._z(z), K._z(p), s0, s1, k); z = r
    if uzak: K._duvar(U, renk, A, B, K._z(z0), K._z(z1), 0, L, k)
    if kati: K._S["C"].yuz([(*A, K._z(z0)), (*B, K._z(z0)), (*B, K._z(z1)), (*A, K._z(z1))], "c", None)
    for q in delik:
        s, z, w, h, tip = q[:5]; O = A + d * (s - w / 2); sm_dograma(O, d, n, K._z(z), w, h, tip, gir, renk, q[5] if len(q) > 5 else rnd.random() < jaluzi, rnd)
        if uzak: p, r = O + n * .04, O + d * w + n * .04; K._pencere(U, SM_UZAK[tip], [(*p, K._z(z)), (*r, K._z(z)), (*r, K._z(z) + h), (*p, K._z(z) + h)])


def sm_dograma(O, d, n, z, w, h, tip, g, renk, jaluzi, rnd):
    """Duvardaki boşluğa gerçek doğrama: pervaz, cam, kasa, kayıt, açılır kanat, denizlik. O: boşluğun sol altı (dünya)."""
    M = K._S["L0"]; q = lambda x, y, o: (*(O + d * x + n * o), z + y); kapi = tip.startswith("KAPI"); beyaz = "Beyaz"
    for P, t in (([q(0, 0, 0), q(0, 0, -g), q(0, h, -g), q(0, h, 0)], .45), ([q(w, 0, -g), q(w, 0, 0), q(w, h, 0), q(w, h, -g)], .45), ([q(0, 0, 0), q(w, 0, 0), q(w, 0, -g), q(0, 0, -g)], .85), ([q(0, h, -g), q(w, h, -g), q(w, h, 0), q(0, h, 0)], .2)): K._dortgen(M, renk, P, [(.2, t)] * 4)
    i = K.PENCERE.index("vitrin"); u0, v0 = i % 4 / 4 + .004, 1 - (i // 4 + 1) / 4 + .004; u = lambda s, t: (u0 + .242 * (.03 + .94 * s), v0 + .242 * (.03 + .75 * t))   # vitrin kutusunun çerçevesiz cam parçası
    M.yuz([q(0, 0, -g), q(w, 0, -g), q(w, h, -g), q(0, h, -g)], "Pencere", [u(0, 0), u(1, 0), u(1, 1), u(0, 1)], (w / .94 / 16, h / .75 / 16, sm_oda(jaluzi, rnd), .5 if kapi else 0))

    def cita(x0, x1, y0, y1, der, ne="lrud", re_=beyaz, o0=0.0):
        a, b = -g + o0, -g + der; K._dortgen(M, re_, [q(x0, y0, b), q(x1, y0, b), q(x1, y1, b), q(x0, y1, b)], [(.4, .93)] * 4)
        if "l" in ne: K._dortgen(M, re_, [q(x0, y0, a), q(x0, y0, b), q(x0, y1, b), q(x0, y1, a)], [(.4, .5)] * 4)
        if "r" in ne: K._dortgen(M, re_, [q(x1, y0, b), q(x1, y0, a), q(x1, y1, a), q(x1, y1, b)], [(.4, .5)] * 4)
        if "u" in ne: K._dortgen(M, re_, [q(x0, y1, b), q(x1, y1, b), q(x1, y1, a), q(x0, y1, a)], [(.4, .9)] * 4)
        if "d" in ne: K._dortgen(M, re_, [q(x0, y0, a), q(x1, y0, a), q(x1, y0, b), q(x0, y0, b)], [(.4, .2)] * 4)
    xs, yatay, kanat_ = SM_KESIT[tip]; k = .10 if kapi else .055; m = .075; D = .085
    cita(0, k, 0, h, D, "r"); cita(w - k, w, 0, h, D, "l"); cita(k, w - k, h - k, h, D, "d"); cita(k, w - k, 0, .05 if kapi else k, D, "u")
    if kapi:
        ust = 2.12 if h > 2.6 else h - k; goz = len(xs) - 1
        if h > 2.6: cita(k, w - k, ust, ust + .10, D, "ud")
        for i in range(goz):
            a, b = k + (w - 2 * k) * i / goz + .008, k + (w - 2 * k) * (i + 1) / goz - .008; t = .095; der = .065; cita(a, a + t, .05, ust, der, "lr"); cita(b - t, b, .05, ust, der, "lr"); cita(a + t, b - t, ust - t, ust, der, "d"); cita(a + t, b - t, .05, .20, der, "u"); cita(a + t, b - t, .92, 1.04, der, "ud")
            K._dortgen(M, "MaviSoluk" if i else "GriAcik", [q(a + t, .20, -g + .02), q(b - t, .20, -g + .02), q(b - t, .92, -g + .02), q(a + t, .92, -g + .02)], [(.4, .8)] * 4)   # alt göz buzlu
            if not i: K._dortgen(M, "MaviSoluk", [q(a + t, 1.04, -g + .02), q(b - t, 1.04, -g + .02), q(b - t, ust - t, -g + .02), q(a + t, ust - t, -g + .02)], [(.4, .9)] * 4)
            e = b - t * .5 if not i and goz > 1 else a + t * .5; s = -1 if not i and goz > 1 else 1; cita(e - .018, e + .018, .96, 1.14, .078, "lrud", "Antrasit", .06); cita(min(e, e + s * .12), max(e, e + s * .12), 1.055, 1.078, .115, "lrud", "Antrasit", .09)   # siyah kol
        return
    for x in xs[1:-1]: cita(x * w - m / 2, x * w + m / 2, k, h - k, D * .9, "lr")
    for i, ys in yatay.items():
        for y in ys: cita(xs[i] * w + m / 2, xs[i + 1] * w - m / 2, y * h - .04, y * h + .04, D * .8, "ud")
    for i in kanat_:   # açılır kanadın ikinci çerçevesi ve siyah kolu
        a, b, c = xs[i] * w + (m / 2 if i else k), xs[i + 1] * w - (m / 2 if i + 2 < len(xs) else k), .036; y0, y1 = (yatay[i][0] * h + .04, h - k) if i in yatay else (k, h - k); cita(a, a + c, y0, y1, .05, "r"); cita(b - c, b, y0, y1, .05, "l"); cita(a + c, b - c, y1 - c, y1, .05, "d"); cita(a + c, b - c, y0, y0 + c, .05, "u"); cita(b - c * .75, b - c * .25, (y0 + y1) / 2 - .05, (y0 + y1) / 2 + .05, .075, "lrud", "GriKoyu", .05)
    if tip == "PAR1":   # beyaz parmaklık, üstünde menfez
        for i in range(6): x = k + (w - 2 * k) * (i + .5) / 6; cita(x - .011, x + .011, k, h * .8, D + .02, "lr", beyaz, D - .02)
        for i in range(5): y = h * .84 + (h * .16 - k) * i / 5; cita(k, w - k, y, y + .02, D, "ud", "Gri", .03)
    if tip == "P2":   # parmaklık, duvar yüzünde
        for i in range(8): x = w * (i + .5) / 8; cita(x - .008, x + .008, .02, h - .02, g + .035, "lr", beyaz, g + .02)
        for y in (.12, .88): cita(-.03, w + .03, y * h - .012, y * h + .012, g + .045, "ud", beyaz, g + .03)
    K._prizma(M, O - d * .09, O + d * (w + .09), z - .075, z + .005, .10, "GriAcik", n); K._prizma(M, O - d * .09, O + d * (w + .09), z - .095, z - .075, .075, "BetonKoyu", n)   # denizlik ve altındaki damlalık gölgesi


def sm_boru(P, r=.04, renk="BeyazKirli", n=6, uzak=False):
    """Noktalar boyunca boru: yağmur inişi, klima borusu, korkuluk."""
    P = [np.array((*K._g(p[:2]), K._z(p[2]))) for p in P]; H = []
    for i, p in enumerate(P):
        y = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; y = y / np.linalg.norm(y); a = np.cross(y, (0, 0, 1.) if abs(y[2]) < .9 else (1., 0, 0)); a = a / np.linalg.norm(a) if i == 0 else H[-1][1] - y * (H[-1][1] @ y); a = a / np.linalg.norm(a); b = np.cross(y, a); H.append(([tuple(p + (a * math.cos(t) + b * math.sin(t)) * r) for t in [j / n * math.tau for j in range(n)]], a))
    for M in K._hedef(uzak):
        for (h0, _), (h1, _) in zip(H, H[1:]):
            for j in range(n): i = (j + 1) % n; K._dortgen(M, renk, [h0[j], h0[i], h1[i], h1[j]], [(.4, .5 + .4 * j / n)] * 4)
        K._dortgen(M, renk, H[-1][0]); K._dortgen(M, renk, H[0][0][::-1])


def sm_cati(plan, z, ust, atla=(), renk="DuzCati", kal=.2, duvar="Beyaz"):
    """Çatı yüzeyi, parapetin iç yüzü ve harpuştası. atla: harpuştasız kenarlar (yanındaki kütle daha yüksek)."""
    P = K._ccw([K._g(p) for p in plan]); I = genislet(P, -kal); z, t = K._z(z), K._z(ust)
    for M in (K._S["L0"], K._S["L1"]):
        K._kapak(M, renk, P, z)
        for i, (a, b, c, e) in enumerate(zip(P, P[1:] + P[:1], I, I[1:] + I[:1])):
            if i in atla: continue
            K._dortgen(M, duvar, [(*a, t), (*b, t), (*e, t), (*c, t)], [(.5, .95)] * 4); K._dortgen(M, duvar, [(*e, z), (*c, z), (*c, t), (*e, t)], [(.4, .5)] * 4)
    for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        if i in atla or math.dist(a, b) < .3: continue
        d = np.subtract(b, a) / math.dist(a, b); n = np.array([d[1], -d[0]]); K._prizma(K._S["L0"], np.array(a) - d * .05, np.array(b) + d * .05, t - .05, t + .05, .05, "BeyazKirli", n)
    K._cap_c(P, z)


def sm_altyuz(plan, z, kirisler):
    """Çarpışma ağına tavanın aşağı bakan yüzü ve kirişler. MeshCollider tek yönlüdür: bunlar yoksa kamera da mermi de altından yukarı geçer."""
    P = K._ccw([K._g(p) for p in plan])
    for t in K.tessellate_polygon([[K.Vector((*p, 0)) for p in P]]): q = [P[i] for i in t]; q = q[::-1] if K._alan(q) > 0 else q; K._S["C"].yuz([(*p, K._z(z)) for p in q], "c", None)
    for c, b in kirisler: carpisma_kutu(c, b)


def sm_yazi(metin, x, y, z, boy, renk, yon, aralik=1.0, kalin=0.0, on=.02, sol=False, cozum=1, en=None):
    """Kabartma harf. kalin: harfi şişirir (kalın yazı), on: duvardan uzaklık, en: verilirse yazı bu genişliğe sığdırılır."""
    import glob
    if K._font is None: K._font = bpy.data.fonts.load(glob.glob(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Inter.woff2"))[0])
    c = bpy.data.curves.new("y", "FONT"); c.body = metin; c.font = K._font; c.size = boy * 1.37; c.offset = kalin * c.size; c.resolution_u = cozum; c.space_character = aralik; c.align_x = "LEFT" if sol else "CENTER"; c.align_y = "CENTER"; o = bpy.data.objects.new("y", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    gx = [v.co.x for v in me.vertices]; e = en / (max(gx) - min(gx)) if en else 1; n = np.array(K._yon(yon)); d = np.array([-n[1], n[0]]); p0 = np.array(K._g((x, y))); zz = K._z(z)
    for p in me.polygons: P = [(*(p0 + d * me.vertices[i].co.x * e + n * on), zz + me.vertices[i].co.y) for i in p.vertices]; K._dortgen(K._S["L0"], renk, P if p.normal.z > 0 else P[::-1], [(.5, .7)] * len(P))
    bpy.data.objects.remove(o)


def sm_kart(ad, c, sag, yuk, w, h, golge=1.0, alt=.5, uzak=False):
    """Yaprak dokusundan bir kart (kampus_agac.kart ile aynı kutular). alt: c'nin karttaki yeri (0 dip, .5 orta)."""
    i = dict(ficus=0, zeytin=1, cam=4, servi=5, palmiye=6, cali=8, cicek=10, ot=11, hurma=12, cayir=15)[ad]; sag, yuk = (np.array(v, float) / np.linalg.norm(v) for v in (sag, yuk)); c = np.array(c, float) - yuk * h * alt; P = [c - sag * w / 2, c + sag * w / 2, c + sag * w / 2 + yuk * h, c - sag * w / 2 + yuk * h]
    sm_mal([tuple(p) for p in P], "Yaprak", [((i % 4 + .008 + u * .984) / 4, 1 - (i // 4 + 1 - .008 - v * .984) / 4) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))], (.0, golge, 0, 1), uzak)


def sm_cali(x, y, z, rx, ry, rz, tur="cali", say=26, boy=.7, rnd=random, uzak=False):
    """Top ya da yayvan çalı: yarım kürenin üstünde dışa bakan kartlar."""
    for i in range(say):
        a = i * 2.399 + rnd.uniform(-.3, .3); t = (i + .5) / say; r = math.sqrt(t); n = np.array([r * math.cos(a), r * math.sin(a), math.sqrt(1 - t * .92)]); s = np.cross((0, 0, 1.), n + (.01, 0, 0)); s = s / np.linalg.norm(s); e = rnd.uniform(-.7, .7); u = np.cross(n, s); s, u = s * math.cos(e) + u * math.sin(e), u * math.cos(e) - s * math.sin(e); b = boy * rnd.uniform(.85, 1.15)
        sm_kart(tur, (x + n[0] * rx * .85, y + n[1] * ry * .85, z + n[2] * rz * .85), s, u, b, b, .62 + .4 * n[2], uzak=uzak and i % 3 == 0)


def sm_saksi(x, y, z, tur, r=.19, h=.34, rnd=random):
    """Kiremit saksı ve içindeki bitki: pasa (paşa kılıcı), agav, yuka, cali."""
    silindir(x, y, z, z + h * .8, r * .72, "Kiremit", 9, r * .95, uzak=False, ust=False); silindir(x, y, z + h * .8, z + h, r * 1.06, "Kiremit", 9, r * 1.08, uzak=False); silindir(x, y, z + h, z + h + .006, r * .86, "Kahve", 9, uzak=False); t = z + h
    if tur == "cali": sm_boru([(x, y, t), (x + .04, y, t + .45)], .015, "Kahve", 4); sm_cali(x, y, t + .30, .26, .26, .42, "ficus", 13, .42, rnd); return
    n, L, eg, w, renk = dict(pasa=(11, .62, .14, .055, ("Yesil", "ZeytinYesil")), agav=(13, .62, .95, .085, ("GriMavi", "ZeytinYesil")), yuka=(20, .5, .8, .035, ("Yesil", "ZeytinYesil")))[tur]; t += .30 if tur == "yuka" else 0
    if tur == "yuka": silindir(x, y, z + h, t, .035, "Kahve", 6, .028, uzak=False)
    for i in range(n):   # kılıç yaprak: dipten uca üç parça, ortası oluklu
        a = i * 2.399; e = eg * rnd.uniform(.35, 1.1) * (.4 + .9 * i / n); b = L * rnd.uniform(.7, 1.15); c, s = math.cos(a), math.sin(a); f = lambda k, y: (x + c * (.05 + b * e * k ** 1.4) - s * y, y0 + s * (.05 + b * e * k ** 1.4) + c * y, t + b * (k - .45 * e * k * k)); y0 = y; re_ = renk[i % 2]
        for k0, k1, w0, w1 in ((0, .55, w * .8, w), (.55, 1, w, .004)):
            for yn in (1, -1): P = [f(k0, -w0 / 2), f(k0, w0 / 2), f(k1, w1 / 2), f(k1, -w1 / 2)]; yuz(P[::yn], re_, [(0, 0)] * 4, uzak=False)


def sm_yer(x, y): return -.04 - .045 * max(0, x - 11.5) - .012 * max(0, -26 - y)   # oyunun arazisi, bina tabanına göre


def sm_yol(P, z0, z1, dar=0., ara=1.15, e=2.4):
    """Yarım ay yolun bir kolu: (orta nokta, sol birim vektör, kot, yol, toplam yol, yarı en). Kot iki uçta yumuşar; dar: aşağı uçta yarı enden düşülen pay."""
    P = [np.array(p, float) for p in P]; Q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]; n = max(1, round(np.linalg.norm(c - b) / ara))
        for j in range(n): t = j / n; Q.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    Q.append(P[-1]); s = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(Q, Q[1:])])]); L = s[-1]; v = 1 / (L - e); out = []
    for i, p in enumerate(Q):
        y = Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]; y = y / np.linalg.norm(y); q = s[i]; k = v * q * q / (2 * e) if q < e else v * (q - e / 2) if q < L - e else 1 - v * (L - q) ** 2 / (2 * e); out.append((p, np.array([-y[1], y[0]]), z0 + (z1 - z0) * k, q, L, 2.6 - dar * min(max(q / L * 2.6 - 1.2, 0), 1)))
    return out


SM_KUZEY = sm_yol([(-14.4, 18.6), (-14.5, 22), (-15.0, 26), (-16.4, 30), (-18.4, 33.4), (-20.0, 36.2)], SM_ANA, .014)
SM_GUNEY = sm_yol([(-14.4, 7.2), (-14.6, 4.2), (-16.0, 1.2), (-18.8, -1.3), (-22.8, -3.5), (-27.8, -4.75), (-32.6, -4.15)], SM_ANA, .115, .5)   # alt uç, kaldırımdaki mavi bankla palmiyenin arasından geçer
SM_ETEK = [(-28.6, 11), (-27.3, 16), (-26.0, 21), (-24.9, 25.5), (-24.6, 30.6), (-10, 30.6), (-6, 28.6), (0, 26.6), (10, 25.6), (12.6, 24.2), (12.6, 19), (16.9, 6.4), (17.2, 0), (17.6, -10), (17.2, -24), (12.5, -31.5), (0, -33), (-10.5, -32.5), (-16.5, -27.5), (-18.2, -18), (-19.8, -10), (-26, -8.6), (-32.0, -7.0), (-31.5, 0)]


def sm_set():
    """Çim setin yüksekliği: yola, duvarlara ve kaldırıma verilen kotlar arasında gerilen zar (Laplace). Dönen işlev H(x, y)."""
    g = .4; X = np.arange(-34, 20.01, g); Y = np.arange(-36, 38.01, g); H = np.zeros((len(Y), len(X))); S = np.zeros_like(H, bool); k = lambda v, a, b: min(max((v - a) / (b - a), 0), 1); yum = lambda t: t * t * (3 - 2 * t)
    for j, y in enumerate(Y):
        for i, x in enumerate(X):
            v = None; q = min(((math.hypot(x - p[0], y - p[1]), (x - p[0]) * s[0] + (y - p[1]) * s[1], z, w, yo) for yo, kol in ((1, SM_KUZEY), (-1, SM_GUNEY)) for p, s, z, _, _, w in kol), key=lambda t: t[0])
            if not K._icinde(x, y, SM_ETEK): v = sm_yer(x, y) - .3
            elif -11 <= x <= 11 and 5.4 <= y <= 23.35 or abs(x) <= 9.2 and -26.9 <= y <= 5.4:   # yapının içi: en yakın dış duvarın dibindeki kot
                bati = 3.2 if y > 5 else 3.2 - .6 * k(-y, -5, 3); dogu = 2.6 * (1 - yum(k(y, -2.5, 6.2))) - .05; kuzey = 1.75 * (1 - yum(k(x, -11, -1.0))) - .05; u = [(x + (11 if y > 5.4 else 9.2), bati), ((11 if y > 5.4 else 9.2) - x, dogu)] + ([(23.35 - y, kuzey)] if y > 12 else [(y + 25.3, 2.6)] if y < -12 else []); v = min(u, key=lambda t: t[0])[1]
            elif x > 11 and y > 5.6: v = -.25                                                                 # avlu
            elif x < -11 and 7.2 <= y <= 18.6 and x > -18.6: v = 1.25 if x < -15 else 3.1                     # revağın altı: cadde yanı çimde, bina yanı yolda
            elif abs(y - 13.1) < 2.3 and x <= -18.6: v = 1.15 - .4 * k(-x, 22.4, 27.4) if x > -27.4 else .0   # basamak ve yaya yolu
            elif math.hypot(x + 28.8, y + 1.3) < 1.15: v = -.06                                                    # kampüs yerleşimindeki bank
            elif q[0] < q[3] + .3 and abs(q[1]) < q[3] + .1: v = min(1.25, q[2] - .12) if q[1] * q[4] > 0 else q[2] - .12
            if v is not None: H[j, i] = v; S[j, i] = True
    T = H.copy(); T[~S] = .8
    for _ in range(1500): O = T.copy(); O[1:-1, 1:-1] = (T[:-2, 1:-1] + T[2:, 1:-1] + T[1:-1, :-2] + T[1:-1, 2:]) / 4; O[S] = H[S]; T = O

    def oku(x, y): i, j = min(max((x - X[0]) / g, 0), len(X) - 1.001), min(max((y - Y[0]) / g, 0), len(Y) - 1.001); a, b = int(i), int(j); u, v = i - a, j - b; return float((T[b, a] * (1 - u) + T[b, a + 1] * u) * (1 - v) + (T[b + 1, a] * (1 - u) + T[b + 1, a + 1] * u) * v)
    return oku


def sm_kol(kol, sokak):
    """Yolun bir kolu: parke yüzey, cadde yanında (sokak: 1 sol, -1 sağ) beyaz istinat duvarı, öbür yanda bordür."""
    w = 2.6; C = K._S["C"]; n = len(kol)
    def d(i, o, z=0): p, s, y, _, _, h = kol[i]; o += math.copysign(h - w, o); q = p + s * o * sokak; return (float(q[0]), float(q[1]), y + z)
    for i in range(n - 1):
        yon = 1 if sokak > 0 else -1; B = lambda P: P[::yon]
        sm_mal(B([d(i, w), d(i, -w), d(i + 1, -w), d(i + 1, w)]), "Parke", uzak=True, kati=True)
        b0, b1 = (.12 + .38 * min(1, (kol[j][4] - kol[j][3]) / 5) for j in (i, i + 1)); f = lambda j, o, z: (*d(j, o)[:2], z)
        for P, uz in (([d(i, w, b0), d(i, w - .22, b0), d(i + 1, w - .22, b1), d(i + 1, w, b1)], True), ([d(i, w - .22, b0), d(i, w - .22), d(i + 1, w - .22), d(i + 1, w - .22, b1)], False), ([f(i, w, -.5), d(i, w, b0), d(i + 1, w, b1), f(i + 1, w, -.5)], True)): yuz(B(P), "Beyaz", uzak=uz)
        t = 0 if i == n - 2 else .05; yuz(B([d(i, w + .05, b0 + .05), d(i, w - .27, b0 + .05), d(i + 1, w - .22 - t, b1 + t), d(i + 1, w + t, b1 + t)]), "BeyazKirli", uzak=False); yuz(B([d(i, w + .05, b0 - .02), d(i, w + .05, b0 + .05), d(i + 1, w + t, b1 + t), d(i + 1, w + t, b1 - .02)]), "BeyazKirli", uzak=False)
        for P in ([d(i, w - .22, b0), d(i, w - .22), d(i + 1, w - .22), d(i + 1, w - .22, b1)], [f(i, w, -.5), d(i, w, b0), d(i + 1, w, b1), f(i + 1, w, -.5)], [d(i, w, b0), d(i, w - .22, b0), d(i + 1, w - .22, b1), d(i + 1, w, b1)]): C.yuz([(*K._g(p[:2]), K._z(p[2])) for p in B(P)], "c", None)
        for P in ([d(i, -w + .16, .12), d(i, -w, .12), d(i + 1, -w, .12), d(i + 1, -w + .16, .12)], [d(i, -w + .16), d(i, -w + .16, .12), d(i + 1, -w + .16, .12), d(i + 1, -w + .16)], [d(i, -w, .12), f(i, -w, -.5), f(i + 1, -w, -.5), d(i + 1, -w, .12)]): yuz(B(P), "Beyaz" if len(P[1]) and P[1][2] < -.4 else "BetonKoyu" if i % 2 else "BeyazKirli", uzak=False)
    for i, yon in ((n - 1, 1),):   # aşağı ucun kapağı
        p = [d(i, w, .12), d(i, w - .22, .12), d(i, w - .22, -.4), d(i, w, -.4)]; yuz(p if sokak < 0 else p[::-1], "Beyaz", uzak=False)


def sm_kule(P):
    """Merdiven kulesinin çatı üstünde kalan kısmı: üstü kuzeye alçalan beyaz duvarlar, koyu kahve oluklu sac çatı."""
    zt = lambda y: 10.5 - max(0, y - 9.2) * 1.2 / 2.65; Q = []
    for a, b in zip(P, P[1:] + P[:1]):
        Q.append(a)
        if (a[1] - 9.2) * (b[1] - 9.2) < -.01: t = (9.2 - a[1]) / (b[1] - a[1]); Q.append((a[0] + (b[0] - a[0]) * t, 9.2))
    for a, b in zip(Q, Q[1:] + Q[:1]): z0 = SM_UST if a[0] > 8.4 and b[0] > 8.4 and min(a[1], b[1]) < 8.4 else SM_CATI; yuz([(*a, z0), (*b, z0), (*b, zt(b[1])), (*a, zt(a[1]))], "Beyaz", kati=True)
    R = genislet(P, .24); ye = lambda x: (lambda h: (min(h), max(h)))([a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(R, R[1:] + R[:1]) if min(a[0], b[0]) - 1e-6 <= x <= max(a[0], b[0]) + 1e-6 and abs(a[0] - b[0]) > 1e-6] or [0, 0]); x0, x1 = min(p[0] for p in R), max(p[0] for p in R); n = 40; rnd = random.Random(4); sark = [rnd.uniform(-.05, .09) for _ in range(n + 1)]
    for i in range(n):   # her şerit bir oluk yüzü; kenarları yıpranmış, farklı uzunlukta
        a, b = x0 + (x1 - x0) * (i + .002) / n, x0 + (x1 - x0) * (i + .998) / n; (a0, a1), (b0, b1) = ye(a), ye(b); d0, d1 = (.015, .065) if i % 2 else (.065, .015); a1 += sark[i]; b1 += sark[i + 1]
        for u0, u1, v0, v1 in ((a0, min(a1, 9.2), b0, min(b1, 9.2)), (max(a0, 9.2), a1, max(b0, 9.2), b1)):
            if u1 - u0 < .02 and v1 - v0 < .02: continue
            T = [(a, u0, zt(u0) + d0), (b, v0, zt(v0) + d1), (b, v1, zt(v1) + d1), (a, u1, zt(u1) + d0)]; yuz(T, "KahveKoyu", [(0, 0)] * 4, uzak=False); yuz([(x, y, z - .015) for x, y, z in T[::-1]], "Kahve", [(0, 0)] * 4, uzak=False)
    for ust in (False, True):   # uzak model ve çarpışma: mahyada bölünmüş iki düz levha
        S_ = []
        for a, b in zip(R, R[1:] + R[:1]):
            if (a[1] > 9.2) == ust: S_.append(a)
            if (a[1] - 9.2) * (b[1] - 9.2) < 0: t = (9.2 - a[1]) / (b[1] - a[1]); S_.append((a[0] + (b[0] - a[0]) * t, 9.2))
        G = [(*K._g(p), K._z(zt(p[1]) + .1)) for p in S_]; K._dortgen(K._S["L1"], "KahveKoyu", G); K._S["C"].yuz(G, "c", None)


@bina("HEALTHCENTER")
def healthcenter():
    """DAÜ Sağlık Merkezi (batı, ana kat) ve DAÜ-PDRAM (doğu, alt kat). Ambulans artık gömülü değil: Araclar/Ambulans."""
    import bolge_esya as E
    with yerel(22, 148, 36.0):
        rnd = random.Random(11); W, G = "Beyaz", "BeyazKirli"; A, U = SM_ANA, SM_UST; dip = -.7
        # ---- oda kanadı: iki yanda 7'şer göz, göz aralarında ayak, pencere üstünde ayrı kutular
        by = [5.75 - 3.4] + [5.75 - v for v in SM_AKS]
        sm_duvar((-9.2, 5.75), (-9.2, -25.3), 0, U, [(s, 4.3, 1.65, 1.3, "U3", i not in (1, 2, 5)) for i, s in enumerate(by)])
        sm_duvar((9.2, -25.3), (9.2, 5.75), dip, U, [(v + 25.3, 4.3, 1.65, 1.3, "U3", True) for v in SM_AKS[1:]] + [(y + 25.3, 2.05, .88, .78, "P2", False) for y in (1.15, 2.4, 3.65, 4.9)] + [(1.15 + 25.3, 5.3, .88, .72, "I2", True)])
        sm_duvar((-9.2, -25.3), (9.2, -25.3), 0, U, [(9.2 - 5.8, 4.3, 1.65, 1.3, "U3"), (9.2 + 5.8, 4.3, 1.65, 1.3, "U3")]); sm_cati(dik(-9.2, -25.3, 9.2, 5.75), SM_CATI, U, renk=G)
        for a, b, dl in (((-2.3, -25.3), (-2.3, -26.85), ()), ((-2.3, -26.85), (2.3, -26.85), [(2.3, 5.3, 1.75, .7, "K3", True)]), ((2.3, -26.85), (2.3, -25.3), ())): sm_duvar(a, b, 0, 7.0, dl)
        sm_cati(dik(-2.3, -26.85, 2.3, -25.3), 6.75, 7.0, (2,), renk=G, kal=.15); ayak = [v + 1.85 for v in SM_AKS] + [-25.12]
        for s in (-1, 1):
            for i, v in enumerate(ayak): kutu((s * 9.475, v, (U + dip) / 2 - .01), (.55, .3, U - dip), W); (s > 0 and kutu((0, v, 7.66), (18.0, .3, .62), W))
            for v in SM_AKS:   # kutu: yanları hafif içe kırık, altı gölgede
                P = [(9.15, v - 1.475), (9.95, v - 1.475), (10.35, v - 1.36), (10.35, v + 1.36), (9.95, v + 1.475), (9.15, v + 1.475)]; P = P if s > 0 else [(-x, y) for x, y in P[::-1]]; plaka(P, 6.9, U + .02, W, G, kati=True); kutu((s * 10.3, v, U + .035), (.16, 2.75, .05), G, uzak=False)
            for v in SM_AKS[:6]: kutu((s * 4.2, v, 7.62), (.95, .95, .56), "GriKoyu"); silindir(s * 4.2, v, 7.9, 8.05, .42, "Gri", 8, .18, uzak=False)
        # ---- kuzey bloğu: alt kat (doğu girişi içeri çekik), üst kat, iki uçta ve ortada öne çıkan paneller
        TK = [(5.1, 11.85), (5.1, 9.1), (8.55, 5.75), (11, 5.75), (11, 8.4), (7.7, 11.85)]; h5 = lambda s, z, j=True: (s, z, 2.6, 1.25, "H5", j)
        sm_duvar((9.2, 5.75), (11, 5.75), dip, U, [(.95, 1.7, 1.0, 1.2, "I2", True), (.95, 4.5, 1.0, 1.2, "I2", True)])
        sm_duvar((11, 5.75), (11, 8.4), dip, U, [(1.1, .95, 1.1, 1.25, "I2", True), (1.1, 4.25, 1.1, 1.3, "I2", True)])
        sm_duvar((11, 8.4), (7.7, 11.85), dip, A); sm_duvar((7.7, 11.85), (7.7, 14.1), dip, A, [(1.125, .12, 2.06, 3.0, "KAPI", False)], gir=.12); sm_duvar((7.7, 14.1), (11, 17.6), dip, A, [(2.35, 1.1, .74, 1.65, "PAR1", False)]); sm_duvar((11, 17.6), (11, 23.35), dip, U, [(3.2, 4.3, 2.0, 1.3, "U3D", True)])
        sm_duvar((11, 23.35), (8.5, 23.35), dip, U); sm_duvar((8.5, 23.35), (8.5, 22.6), dip, U)
        sm_duvar((8.5, 22.6), (2.3, 22.6), dip, U, [h5(s, z) for z in (1.15, 4.3) for s in (1.62, 4.58)]); sm_duvar((2.3, 22.6), (2.3, 23.35), dip, U)
        sm_duvar((2.3, 23.35), (-2.4, 23.35), dip, U, [h5(2.35, 1.15, False), (2.35, 4.2, 1.1, 1.35, "D1", True), (1.38, 5.1, .44, .44, "D1", False), (3.32, 5.1, .44, .44, "D1", False)]); sm_duvar((-2.4, 23.35), (-2.4, 22.6), dip, U)
        sm_duvar((-2.4, 22.6), (-8.55, 22.6), dip, U, [h5(s, z, z > 2 or s < 3) for z in (1.15, 4.3) for s in (1.58, 4.55)]); sm_duvar((-8.55, 22.6), (-8.55, 23.35), dip, U); sm_duvar((-8.55, 23.35), (-11, 23.35), dip, U)
        sm_duvar((-11, 23.35), (-11, 17.6), 0, U); sm_duvar((-11, 8.4), (-11, 5.75), 0, U); sm_duvar((-11, 5.75), (-9.2, 5.75), 0, U)
        for a, b, c in ((-2.4, -8.55, 22.6), (8.5, 2.3, 22.6)):   # iki pencereyi birleştiren lento ve denizlik silmesi
            for z in (1.02, 4.17, 5.60, 2.45): kutu(((a + b) / 2, c + .025, z), (abs(a - b) - .3, .05, .05), G, uzak=False)
        # doğu çıkması: altı boş, üstünde DAÜ-PDRAM
        sm_duvar((11, 7.95), (13.2, 7.95), 3.2, U); sm_duvar((13.2, 7.95), (13.2, 17.85), 3.2, U, [(4.95, 4.3, 2.6, 1.3, "H5", True)]); sm_duvar((13.2, 17.85), (11, 17.85), 3.2, U, [(.95, 4.25, 1.25, 1.4, "I2", True)])
        for M in (K._S["L0"], K._S["L1"]): K._kapak(M, G, K._ccw([K._g(p) for p in [(13.2, 7.95), (13.2, 17.85), (11, 17.85), (11, 17.6), (7.7, 14.1), (7.7, 11.85), (11, 8.4), (11, 7.95)]]), K._z(3.2), (), True)
        sm_altyuz([(13.2, 7.95), (13.2, 17.85), (11, 17.85), (11, 17.6), (7.7, 14.1), (7.7, 11.85), (11, 8.4), (11, 7.95)], 3.2, [((12.1, y, 3.05), (2.18, .34, .34)) for y in (8.12, 17.68)] + [((9.05, y, 3.05), (2.8, .26, .34)) for y in (11.85, 14.08)])
        for y in (8.12, 17.68): kutu((12.1, y, 3.05), (2.18, .34, .34), W); yuz([(11, y - .17, 2.88), (13.2, y - .17, 2.88), (13.2, y - .17, 3.2), (11, y - .17, 3.2)], W, uzak=False)
        for y in (11.85, 14.08):
            kutu((10.5, y, 1.5), (.3, .3, 3.1), W, kati=True); kutu((9.05, y, 3.05), (2.8, .26, .34), W, uzak=False)
            for t in (-1, 1): P = [(10.45, y + t * .13, 2.88), (13.15, y + t * .13, 3.14), (13.15, y + t * .13, 3.22), (10.45, y + t * .13, 3.22)]; yuz(P if t < 0 else P[::-1], W, uzak=False)
            yuz([(10.45, y + .13, 2.88), (13.15, y + .13, 3.14), (13.15, y - .13, 3.14), (10.45, y - .13, 2.88)], G, uzak=False)
        for x, y, a in ((9.2, 11.0, 0), (9.0, 12.95, 90), (9.4, 14.95, 0)): kutu((x, y, 3.14), (.95, .14, .09), "GriAcik", don=a, uzak=False); kutu((x, y, 3.085), (.9, .06, .04), "SariAcik", don=a, uzak=False)
        sm_yazi("DAÜ-PDRAM", 13.2, 12.55, 4.03, .27, "Siyah", 0, 1.03, .012, .03, cozum=2); sm_yazi("EMU-PDRAM", 13.2, 12.55, 3.66, .27, "Siyah", 0, 1.03, .012, .03, cozum=2)
        # çatılar, kule
        cat = [(-9.2, 5.75), (8.55, 5.75), (11, 5.75), (11, 7.95), (13.2, 7.95), (13.2, 17.85), (11, 17.85), (11, 23.35), (8.5, 23.35), (8.5, 22.6), (2.3, 22.6), (2.3, 23.35), (-2.4, 23.35), (-2.4, 22.6), (-8.55, 22.6), (-8.55, 23.35), (-11, 23.35), (-11, 5.75)]
        sm_cati(cat, SM_CATI, U, (1, 2)); sm_duvar((-9.2, 5.6), (9.2, 5.6), SM_CATI, U, kati=False); sm_kule(TK); sm_boru([(9.3, 5.72, 9.9), (9.3, 5.55, 9.75), (9.3, 5.55, 8.1)], .035)
        # ---- batı revağı: önde iki ince kolon, üstte alınlık; altından yarım ay yol geçer
        R = [(-18.6, 7.75), (-17.7, 7.75), (-17.7, 7.2), (-11, 7.2), (-11, 18.6), (-17.7, 18.6), (-17.7, 18.05), (-18.6, 18.05)]; ic = [(-11, 8.4), (-7.8, 11.85), (-7.8, 14.1), (-11, 17.6)]
        for a, b in list(zip(R, R[1:] + R[:1]))[:3] + list(zip(R, R[1:] + R[:1]))[4:]: sm_duvar(a, b, SM_SACAK, U)
        sm_cati(R, SM_CATI, U, (3,)); sm_duvar((-11, 18.6), (-11, 7.2), SM_CATI, U, kati=False)
        for M in (K._S["L0"], K._S["L1"]): K._kapak(M, G, K._ccw([K._g(p) for p in R[:4] + ic + R[4:]]), K._z(6.6), (), True)
        sm_altyuz(R[:4] + ic + R[4:], 6.6, [((-18.4, SM_Y, 6.51), (.4, 10.3, .22))] + [((-14.35, y, 6.51), (6.7, .4, .22)) for y in (7.4, 18.4)] + [((-13.2, y, 6.42), (10.3, .28, .36)) for y in (SM_Y - 1.15, SM_Y + 1.15)])
        sm_duvar((-11, 17.6), (-7.8, 14.1), A, 6.6); sm_duvar((-7.8, 14.1), (-7.8, 11.85), A, 6.6, [(1.125, A, 2.06, 3.0, "KAPI", False)], gir=.12); sm_duvar((-7.8, 11.85), (-11, 8.4), A, 6.6, [(2.4, 4.3, 1.65, 1.3, "U3", False)])
        kutu((-18.4, SM_Y, 6.52), (.4, 10.3, .24), W, uzak=False); [kutu((-14.35, y, 6.52), (6.7, .4, .24), W, uzak=False) for y in (7.4, 18.4)]
        for y in (SM_Y - 1.15, SM_Y + 1.15): kutu((-18.34, y, (A + SM_SACAK) / 2), (.37, .37, SM_SACAK - A), W, kati=True); kutu((-10.5, y, 4.8), (.32, .32, 3.0), W, kati=True); kutu((-13.2, y, 6.42), (10.3, .28, .36), W, uzak=False)
        for y, t in ((8.0, 7.48), (17.8, 18.32)): kutu((-18.15, y, (A + SM_SACAK) / 2), (.9, .5, SM_SACAK - A), W, kati=True); kutu((-17.45, t, (A + SM_SACAK) / 2), (.5, .55, SM_SACAK - A), W, kati=True)
        sm_yazi("HEALTH CENTER", -18.6, SM_Y, 7.18, .35, "Siyah", 180, 1.28, .012, .035, cozum=2, en=4.3)
        for x in (-16.6, -13.2):
            for y in (9.4, SM_Y, 16.4): silindir(x, y, 6.5, 6.6, .11, "Bej", 10, .19, uzak=False, ust=False); silindir(x, y, 6.49, 6.51, .11, "SariAcik", 10, uzak=False)
        with yerel(-18.6, 17.7, 180, 6.62): kutu((.16, 0, 0), (.32, .05, .05), "Antrasit", uzak=False); kutu((.36, 0, .08), (.16, .32, .24), "Siyah", egim=0, uzak=False); kutu((.445, 0, .08), (.02, .26, .18), "SariAcik", uzak=False)   # kollu projektör
        # döşeme, eşik, önü açık istinat duvarı
        plaka(R[:4] + ic + R[4:], -.5, A, W, "Parke", kati=True); plaka([(-9.6, 10.6), (-7.8, 11.85), (-7.8, 14.1), (-9.6, 15.3)], A, A + .04, G, "TasDoseme", uzak=False)
        for y in (9.9, 15.9): kutu((-18.48, y, A + .2), (.24, 3.3, .4), W, kati=True); kutu((-18.48, y, A + .42), (.32, 3.36, .06), G, uzak=False)
        # ---- yelpaze merdiven, yaya yolu, caddedeki geniş basamaklar
        n, yk, dr = 13, .16, .29; gen = lambda i: 2.5 + 2.1 * (i / n) ** 1.25
        for i in range(n - 1):
            x, z, w = -18.6 - dr * (i + .5), A - yk * (i + 1), gen(i + 1); kutu((x, SM_Y, z / 2), (dr, w, z), "Bordo"); kutu((x - dr / 2 + .02, SM_Y, z - .015), (.05, w, .035), "BordoCati", uzak=False)
            for s in (-1, 1): kutu((x, SM_Y + s * (w / 2 + .15), z / 2 + .11), (dr + .002, .32, z + .22), W, uzak=i % 2 == 0)
        kutu((-18.62, SM_Y, A - .1), (.05, 2.5, .22), "Bordo"); kutu((-18.55, SM_Y, A + .005), (.2, 2.5, .03), "BordoCati", uzak=False)
        a, b = (-18.6, -18.6 - dr * n); [K._S["C"].yuz([(*K._g(p[:2]), K._z(p[2])) for p in [(a, SM_Y - 1.3, A), (a, SM_Y + 1.3, A), (b, SM_Y + 2.3, 1.22), (b, SM_Y - 2.3, 1.22)]], "c", None)]
        zy = lambda x: 1.22 - .42 * (b - x) / (b + 27.4); Y0, Y1 = (SM_Y - 2.35, SM_Y + 2.35), (13.35 - 2.4, 13.35 + 2.4); sm_mal([(-27.4, Y1[0], .8), (b + .3, Y0[0], 1.22), (b + .3, Y0[1], 1.22), (-27.4, Y1[1], .8)], "Parke", uzak=True, kati=True)
        for (y0, y1), s in (((Y0[0], Y1[0]), -1), ((Y0[1], Y1[1]), 1)):   # kiremit rengi bordür
            for t in range(2): xa, xb = b + (-27.4 - b) * t / 2, b + (-27.4 - b) * (t + 1) / 2; ya, yb = y0 + (y1 - y0) * t / 2, y0 + (y1 - y0) * (t + 1) / 2; P = [(xb, yb, zy(xb) + .06), (xa, ya, zy(xa) + .06), (xa, ya + s * .16, zy(xa) + .06), (xb, yb + s * .16, zy(xb) + .06)]; yuz(P if s > 0 else P[::-1], "Kiremit", uzak=False); Q = [(xb, yb + s * .16, -.3), (xa, ya + s * .16, -.3), (xa, ya + s * .16, zy(xa) + .06), (xb, yb + s * .16, zy(xb) + .06)]; yuz(Q if s < 0 else Q[::-1], "Kiremit", kati=True); Q = [(xb, yb, zy(xb) - .02), (xa, ya, zy(xa) - .02), (xa, ya, zy(xa) + .06), (xb, yb, zy(xb) + .06)]; yuz(Q if s > 0 else Q[::-1], "Kiremit", uzak=False)
        for i in range(4): z = .8 - .17 * (i + 1) + .17; kutu((-27.4 - .36 * (i + .5), 13.35, z / 2 - .17 * 0 - .1), (.36, 4.9, z + .2), "Bordo"); kutu((-27.4 - .36 * (i + 1) + .02, 13.35, z - .012), (.05, 4.9, .035), "BordoCati", uzak=False)
        K._S["C"].yuz([(*K._g(p[:2]), K._z(p[2])) for p in [(-27.4, 10.9, .8), (-27.4, 15.8, .8), (-29.0, 15.8, .05), (-29.0, 10.9, .05)]], "c", None)
        # ---- yarım ay yol ve çim set
        sm_kol(SM_KUZEY, 1); sm_kol(SM_GUNEY, -1); H = sm_set(); govde_ = lambda x, y: (-10.2 < x < 10.2 and 6.6 < y < 21.8) or (abs(x) < 8.4 and -24.5 < y < 7) or (-17.6 < x < -10 and 8.2 < y < 17.6)
        for g, M in ((1.35, K._S["L0"]), (2.7, K._S["L1"]), (1.35, K._S["C"])):
            for i in range(int(52 / g)):
                for j in range(int(72 / g)):
                    x0, y0 = -33.4 + i * g, -34 + j * g; Q = [(x0, y0), (x0 + g, y0), (x0 + g, y0 + g), (x0, y0 + g)]; h = [H(*q) for q in Q]
                    if all(v < sm_yer(*q) - .12 for v, q in zip(h, Q)) or all(govde_(*q) for q in Q) or (x0 > 11.2 and y0 > 6.6): continue
                    P = [(*K._g(q), K._z(v)) for q, v in zip(Q, h)]; T = ((0, 1, 2), (0, 2, 3)) if abs(h[0] - h[2]) < abs(h[1] - h[3]) else ((0, 1, 3), (1, 2, 3))
                    for t in T: M.yuz([P[k] for k in t], "Zemin" if M is not K._S["C"] else "c", [Q[k] for k in t])
        # ---- doğu avlusu: parke, siyah beyaz bordür, taş yatak
        # Levha y = 17'ye kadar düz (üstündeki eşya buna oturur), oradan otoparka doğru arazinin eğimiyle iner.
        zv = lambda y: .13 - .056 * max(0, y - 17)
        for P in ([(7.7, 11.85), (11, 8.4), (11, 5.7), (14, 5.5), (16.8, 6.3), (16.8, 14.5), (17.805, 17), (10.434, 17), (7.7, 14.1)], [(10.434, 17), (17.805, 17), (20.7, 24.2), (17.7, 24.7), (15.4, 19.7), (11, 19.7), (11, 17.6)]):
            for t in K.tessellate_polygon([[K.Vector((*p, 0)) for p in P]]):
                q = [P[i] for i in t]; q = q if K._alan(q) > 0 else q[::-1]; sm_mal([(*p, zv(p[1])) for p in q], "Parke", uzak=True, kati=True)
        for P, tas in (([(11, 5.7), (14, 5.5), (16.8, 6.3), (16.8, 14.5), (20.7, 24.2)], False), ([(17.7, 24.7), (15.4, 19.7), (11.0, 19.7)], False)):
            for a, b in zip(P, P[1:]):
                L = math.dist(a, b); m = max(1, round(L / .55)); an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                for i in range(m): t = (i + .5) / m; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; kutu((x, y, zv(y) - .34), (L / m - .015, .17, .82), ("Antrasit" if i % 2 else G) if x > 15 else "BetonKoyu", don=an, uzak=False)
        plaka(dik(7.75, 11.9, 10.2, 14.05), .13, .2, "GriAcik", "TasDoseme", uzak=False); kutu((8.7, SM_Y, .215), (.7, 1.3, .03), "Kiremit", uzak=False)   # eşik, paspas
        for s in (-1, 1): kutu((15.4 + s * .75, 16.0, .14), (.14, 1.64, .34), "BetonKoyu", uzak=False); kutu((15.4, 16.0 + s * .75, .14), (1.36, .14, .34), "BetonKoyu", uzak=False)
        kutu((15.4, 16.0, .1), (1.4, 1.4, .3), "Kahve", uzak=False)   # avludaki zeytinin dibi
        # avlu eşyası: iki satırlı kat tabelası, banklar, piknik masaları, çöp kutusu, saksılar, park tabelaları
        with yerel(9.35, 10.125, 46.2):
            for z, r, t, u in ((1.86, "MaviOkul", "KAT  1  FLOOR", "Sağlık Merkezi / Health Center"), (1.52, "TuruncuKoyu", "KAT  0  FLOOR", "DAÜ-PDRAM / EMU-PDRAM")): kutu((.03, 0, z), (.05, .95, .31), r, uzak=False); sm_yazi(t, .055, 0, z + .06, .085, W, 0, on=.004); sm_yazi(u, .055, 0, z - .075, .045, W, 0, on=.004)
            kutu((.02, 0, 1.69), (.03, 1.0, .72), "GriAcik", uzak=False)
        def ince_bank(x, y, z, don, L=2.0):
            with yerel(x, y, don, z): kutu((0, 0, .44), (.30, L, .045), "Mavi", uzak=False); [kutu((sx * .12, sy * (L / 2 - .2), .22), (.035, .035, .44), "Antrasit", uzak=False) for sx in (-1, 1) for sy in (-1, 0, 1)]; [kutu((0, sy * (L / 2 - .2), .1), (.24, .03, .03), "Antrasit", uzak=False) for sy in (-1, 1)]; carpisma_kutu((0, 0, .22), (.3, L, .44))
        ince_bank(10.0, 10.35, .13, 46); ince_bank(14.4, 7.1, .13, 97)
        for x, y, a, z in ((15.3, 9.6, 4, .13), (12.7, 9.0, 88, .13), (-21.6, -17.9, 12, -.07)):   # ikisi avlu levhasında, biri setin dışında düz arazide
            with yerel(x, y, a, z): E.K.BINALAR["piknik"]()
        with yerel(16.2, 11.7, 180, .13): E.K.BINALAR["cop"]()
        for x, y, t, r in ((10.55, 10.95, "pasa", .19), (10.6, 12.45, "pasa", .2), (10.55, 13.45, "pasa", .19), (10.6, 14.75, "agav", .2), (9.9, 15.15, "cali", .2), (10.35, 15.75, "pasa", .15), (10.75, 16.15, "cali", .18), (11.35, 16.55, "agav", .22), (11.4, 8.9, "yuka", .19), (11.45, 7.4, "pasa", .15), (11.5, 6.8, "cali", .14), (13.0, 6.1, "yuka", .19), (10.0, 11.45, "pasa", .15)): sm_saksi(x, y, .13, t, r, r * 1.75, rnd)
        for x, y in ((12.4, 5.2), (15.2, 5.6), (13.9, 20.2)): z = max(H(x, y), sm_yer(x, y)) - .05; silindir(x, y, z, z + .92, .035, G, 6, uzak=False); silindir(x, y, z + .75, z + .93, .10, "GriAcik", 8, .15, uzak=False)   # bahçe lambası
        for x, y, r, t, u in ((13.6, 21.3, "MaviOkul", "Müdür", "Director"), (15.9, 23.0, "TuruncuAcik", "Personel", "Staff")):
            z = sm_yer(x, y)
            with yerel(x, y, 12, z): kutu((0, 0, .45), (.045, .045, .9), "Siyah", uzak=False); kutu((.02, 0, 1.0), (.03, .44, .28), r, uzak=False); kutu((.012, 0, 1.0), (.03, .48, .32), W, uzak=False); sm_yazi(t, .035, 0, 1.055, .06, W, 0, on=.004); sm_yazi(u, .035, 0, .95, .05, W, 0, on=.004); carpisma_kutu((0, 0, .6), (.08, .3, 1.2))
        for i in range(30):   # kare biçilmiş çalı
            f = i % 5; x, y, z = 12.75 + rnd.uniform(-.45, .45), 21.2 + rnd.uniform(-1.05, 1.05), rnd.uniform(.25, .95); n_ = [(1, 0, .15), (0, -1, .15), (0, 0, 1), (1, 0, .15), (0, 1, .15)][f]; x, y, z = (13.3 if f in (0, 3) else x), (20.0 if f == 1 else 22.4 if f == 4 else y), (1.1 if f == 2 else z); s = np.cross((0, 0, 1.), n_) if f != 2 else np.array((1., 0, 0)); sm_kart("ficus", (x, y, z), s, np.cross(n_, s), .85, .75, .6 + .35 * z)
        kutu((12.75, 21.2, .5), (1.0, 2.3, 1.05), "YesilKoyu"); carpisma_kutu((12.75, 21.2, .55), (1.2, 2.5, 1.2))
        # ---- tesisat: yağmur inişleri, klimalar, borular, kamera, projektör
        for x, y, zt_, z0 in ((11.09, 18.35, 7.0, .15), (11.09, 23.0, 7.0, .2), (-2.55, 22.69, 7.0, .6), (2.45, 22.69, 7.0, .1), (9.29, .35, 7.0, 1.6), (-11.09, 19.6, 7.0, 3.0), (9.29, 5.45, 6.6, .6)):
            nx, ny = (0, 1) if abs(y) > 22.65 and abs(x) < 9 else (1 if x > 0 else -1, 0); sm_boru([(x - nx * .12, y - ny * .12, zt_ + .12), (x + nx * .02, y + ny * .02, zt_), (x + nx * .02, y + ny * .02, z0), (x + nx * .14, y + ny * .14, z0 - .1)], .045); [kutu((x, y, z), (.12, .12, .035), "GriAcik", uzak=False) for z in np.arange(z0 + .7, zt_, 1.9)]
        klima(11, 19.75, 2.55, 0); sm_boru([(11.1, 20.25, 2.5), (11.1, 20.45, 2.4), (11.06, 20.45, .4)], .025)
        with yerel(9.0, 15.5, 0): klima(0, 0, 2.72, -46.7)
        for i, v in enumerate(SM_AKS[1:], 1):
            for s in (-1, 1):
                if (i + (s > 0)) % 2 and not (s < 0 and i == 6): klima(s * 9.2, v - .95, 3.55, 0 if s > 0 else 180); sm_boru([(s * 9.28, v - 1.42, 3.5), (s * 9.28, v - 1.55, 4.0), (s * 9.28, v - 1.55, 6.3), (s * 9.28, v - 1.35, 6.7), (s * 9.28, v - 1.1, 6.95)], .03)
        for x, z in ((-5.45, .72), (9.75, .85), (9.75, 1.5), (5.4, 3.55)): klima(x, 23.35 if x > 9 else 22.6, z, 90)
        for y in (2.1, 3.3): sm_boru([(9.18, y, 3.0), (9.42, y + .1, 3.15), (9.42, y + .55, 3.55), (9.18, y + .7, 3.6)], .04)
        kutu((11.0 + .25 * 0 + 13.2 - 11, 15.6, 4.62), (.06, .12, .12), G, uzak=False); sm_boru([(13.2, 15.6, 4.62), (13.42, 15.6, 4.66)], .02); kutu((13.5, 15.52, 4.72), (.34, .13, .12), W, don=-24, uzak=False); kutu((13.67, 15.45, 4.71), (.02, .1, .09), "Siyah", don=-24, uzak=False)   # güvenlik kamerası
        for x, y, h_ in ((-6.5, 19.5, 2.2), (1.5, 9.0, 1.7)): anten(x, y, SM_CATI, h_)
        for x, y in ((-7.5, 11.0), (-3.0, 17.5)): silindir(x, y, 7.75, 8.75, .5, G, 12, uzak=False); [kutu((x + a, y + b, 7.55), (.08, .08, .4), "GriKoyu", uzak=False) for a in (-.3, .3) for b in (-.3, .3)]
        for x, y in ((2.5, 19.8), (6.4, 19.5), (-6.0, 7.6), (3.6, 13.5)): kutu((x, y, 7.75), (1.0, .42, .8), G, uzak=False); kutu((x, y - .22, 7.75), (.6, .02, .6), "Gri", uzak=False)
        for x, y in ((0, 14), (4, 21), (-4, 9.5)): kutu((x, y, 7.42), (.3, .3, .14), "GriKoyu", uzak=False); silindir(x, y, 7.4, 7.95, .06, "Gri", 6, uzak=False)
        # ---- cadde yanı: yol tabelası, üç bayrak, bahçe
        with yerel(-26.35, 17.1, 180, H(-26.35, 17.1) - .05):
            T = "TuruncuKoyu"; [silindir(0, s * .93, -.8, 1.75, .075, "Siyah", 10, kati=True) for s in (-1, 1)]
            for z, h_ in ((1.38, .46), (.84, .50)): kutu((.01, 0, z), (.035, 1.72, h_), W); kutu((.02, 0, z), (.035, 1.66, h_ - .06), T); kutu((-.012, 0, z), (.03, 1.66, h_ - .06), T, uzak=False)
            q = lambda t, z, boy, en, kal: sm_yazi(t, .038, -.79, z, boy, W, 0, 1, kal, .003, True, 1, en); q("Sağlık Merkezi", 1.46, .15, 1.02, .010); q("Health Center", 1.26, .11, .78, .008); q("Psikolojik Danışmanlık Rehberlik ve Araştırma Merkezi ( DAÜ - PDRAM )", .92, .10, 1.58, .006); q("Psychological Counseling Guidance & Research Center ( EMU - PDRAM )", .74, .07, 1.36, .004)
        for y, t in ((8.3, "tc"), (6.4, "dau"), (4.5, "kktc")):
            with yerel(-24.6, y, 200, H(-24.6, y) - .08): kutu((0, 0, -.1), (.42, .42, 1.3), W, kati=True); E.bayrak(t)
        for x, y, rx, ry, rz, t, n_, b_ in ((-23.6, 17.6, 1.0, 1.3, .55, "servi", 16, .85), (-24.9, 9.4, .9, 1.0, .5, "servi", 14, .85), (-20.4, 8.8, .8, .9, .75, "cali", 18, .7), (-20.6, 17.2, .8, .9, .7, "cali", 16, .7), (-12.6, -9.8, .7, 1.0, .7, "cali", 14, .7), (-12.4, -17.6, .7, .9, .6, "zeytin", 12, .7), (12.6, -5.2, .7, .9, .8, "cali", 14, .7), (13.6, -12.8, .8, .8, .7, "zeytin", 12, .75), (12.8, -20.4, .7, 1.0, .7, "cali", 14, .7), (13.4, 1.2, .7, .7, .6, "ficus", 12, .65), (-4.6, -28.3, 1.0, .7, .7, "cali", 14, .7), (4.8, -28.2, .9, .7, .6, "zeytin", 12, .7)): sm_cali(x, y, H(x, y) - .1, rx, ry, rz, t, n_, b_, rnd, True)
        for x, y, tur in [(-21.9 - i * .8, SM_Y + s * 2.95 + (i * .12 if s > 0 else i * .1), "cicek") for i in range(6) for s in (-1, 1)] + [(12.0 + i * .55, 4.7 + .25 * math.sin(i), "ot") for i in range(6)] + [(11.7, 20 + i * .7, "cayir") for i in range(4)] + [(-11.4 + .1 * (i % 2), -3 - i * 3.1, "ot") for i in range(7)]:
            for j in range(3): a = j * 1.05 + rnd.uniform(-.2, .2); sm_kart(tur, (x + rnd.uniform(-.15, .15), y + rnd.uniform(-.15, .15), max(H(x, y), sm_yer(x, y)) - .06), (math.cos(a), math.sin(a), 0), (rnd.uniform(-.12, .12), rnd.uniform(-.12, .12), 1), .72, .62, .95, 0)
        for x, y, r in ((13.2, 2.6, .9), (14.6, 3.6, .75), (-22.4, 20.8, .8)):   # yuka ve genç palmiye: dipten açılan sivri yapraklar
            z = H(x, y)
            for i in range(16): a = i * 2.399; e = .35 + .75 * i / 16; s = np.array((-math.sin(a), math.cos(a), 0)); u = np.array((math.cos(a) * e, math.sin(a) * e, 1.05 - .55 * e)); sm_kart("hurma" if r > .85 else "ot", (x, y, z - .05), s, u, .42 * r, 1.35 * r, .7 + .3 * i / 16, 0)
        for i in range(7): x, y = 12.2 + i * .62, 5.05 - .3 * math.sin(i * 1.3); silindir(x, y, H(x, y) - .2, H(x, y) + rnd.uniform(.1, .24), rnd.uniform(.2, .32), "BejTas" if i % 3 else "BetonKoyu", 6, .12, uzak=False)   # yatağın kaya sırası
        for P, z0, z1 in ((dik(-9.2, -25.3, 9.2, 5.75), 0, U), ([(-11, 5.75), (11, 5.75), (11, 23.35), (-11, 23.35)], 0, U), (R, 0, U), (dik(11, 7.95, 13.2, 17.85), 3.2, U)): K._S["plan"].append((K._ccw([K._g(p) for p in P]), [], K._z(z0), K._z(z1)))


# ---------------------------------------------------------------- rektörlük, öğrenci işleri, muhasebe
@bina("RECTORS")
def rectors():
    """Avlulu, iki katlı. Güney cephesi: uçlarda traverten, ortada panel kaplama, gri yatay lamel, altta ahşap lamelli cam. Önünde teras ve dört kademeli mavi havuz."""
    with yerel(-10, -307, 6.5):
        a, u, T = 3.75, 8.45, 9.4; kr = "TasKaplama"; av = cephe("dortlu", 3.4, 2.4, 1.6, 1.0)
        # teras: iki basamak yüksek, güneyi geniş
        dis = [(-33.4, -33.4), (32.6, -33.4), (32.6, 17.6), (15.6, 17.6), (15.6, 24), (-33.4, 24)]
        for i, d in enumerate((.42, 0)): plaka(genislet(dis, d), 0 if i == 0 else .13, .15 * (i + 1), "BejTas", "TasDoseme", kati=True)
        # güney cephesi, soldan sağa
        blok(-28.9, -17.6, -19, -10.6, 2, 4.4, parapet=.5, duvar=kr, esya=False); kutu((-28.75, -17.55, 4.65), (.9, .5, 9.3), "GriAcik"); kutu((-23.95, -17.55, 9.05), (9.95, .5, .85), "GriAcik")
        serit(-26.3, -17.6, 6.2, 2.4, 1.15, 270); serit(-21.8, -17.6, 6.2, 1.6, 1.15, 270); serit(-21.8, -17.6, 1.5, 1.6, 1.15, 270)
        for v in (-15.4, -12.6):
            for z in (1.5, 6.2): serit(-28.9, v, z, 1.3, 1.15, 180)
        blok(-27.6, -16.4, -19.3, -9, 1, 2.0, taban=T, duvar="GriAcik", parapet=.15, esya=False)
        blok(-19.2, -17.1, -14.8, -8, 1, u, duvar=PANEL, parapet=.95, esya=False); kutu((-17, -17.12, 9.0), (4.4, .3, .85), "GriAcik"); pencere(-17.9, -17.1, 6.0, .8, 1.2, "kucuk", 270); pencere(-16.9, -17.1, .3, 1.9, 2.7, "camkapi", 270)
        blok(-15, -19.8, 14.2, -7.4, 1, T - a - .7, taban=a, duvar=PANEL, tavan=True, parapet=.7, N=None); kutu((-.4, -19.85, 9.0), (29.3, .34, .85), "GriAcik")
        for x0, x1 in ((-14.0, -9.0), (5.4, 12.8)):
            m = (x0 + x1) / 2; L = 6.6
            m = -12.0 if x0 < 0 else 9.0
            L = 5.6 if x0 < 0 else 7.2
            for z in (5.15, 6.65): serit(m, -19.8, z, L, .95, 270, "dortlu", 1.8)
        derz(-12, -19.8, a, u, 5.8, 270, 3); derz(9.4, -19.8, a, u, 9, 270, 4)
        halka_k = lambda x0, x1, z0, z1, y: [kutu(c, s_, "GriAcik") for c, s_ in ((((x0 + x1) / 2, y, z1 - .2), (x1 - x0, .8, .4)), (((x0 + x1) / 2, y, z0 + .2), (x1 - x0, .8, .4)), ((x0 + .2, y, (z0 + z1) / 2), (.4, .8, z1 - z0)), ((x1 - .2, y, (z0 + z1) / 2), (.4, .8, z1 - z0)))]
        halka_k(-8.7, 4.3, a + .05, T - .25, -20.1); camcephe([(-8.4, -19.86), (4.0, -19.86)], a + .4, T - .6, "camduvar", 3.1, 4); lamel(-8.3, -20.0, 3.9, -20.0, a + .45, T - .65, 15, .42, "Metal", kal=.1)
        # zemin: geri çekilmiş cam, beyaz ayaklar, ahşap dikey lameller
        camcephe([(-15, -17.4), (14.2, -17.4)], .3, a, "camduvar", 2.4, 3.5); ks = [-14.7, -10.5, -6.3, -2.1, 2.1, 6.3, 10.5, 13.9]; kolonlar([(x, -19.45) for x in ks], .3, a, .5, "Beyaz")
        for x0, x1 in zip(ks, ks[1:]): lamel(x0 + .45, -18.75, x0 + .45 + (x1 - x0) * .62, -18.75, .45, a, 5, .42, "Ahsap", True, .12)
        for x in (-4.2, 8.4): pencere(x, -17.4, .3, 2.2, 2.7, "camkapi", 270)
        blok(14.1, -16.8, 18.9, -8, 1, u, duvar=PANEL, parapet=.95, esya=False); kutu((16.5, -16.85, 9.0), (4.7, .3, .85), "GriAcik"); serit(16.6, -16.8, 5.9, 1.7, 1.2, 270); camcephe([(14.3, -16.86), (18.7, -16.86)], .3, 3.2, "camkapi", 2.2, 3)
        # doğu kolu: traverten; güney ucunda açık gri çerçeve
        W = blok(18.75, -20, 28.6, 16.8, 2, 4.4, W=[None, av], parapet=.6, duvar=kr); kutu((18.95, -20, 4.7), (.6, .4, 9.4), "GriAcik"); kutu((23.7, -20, 9.05), (9.95, .4, .85), "GriAcik"); kutu((28.62, -1.6, 9.05), (.4, 36.9, .85), "GriAcik"); kutu((28.5, -19.9, 4.7), (.4, .5, 9.4), "GriAcik")
        for z in (1.5, 6.2): serit(20.4, -20, z, 1.8, 1.15, 270); serit(25.0, -20, z, 3.6, 1.15, 270)
        for v0, v1 in ((-16.4, -7.2), (4.0, 15.6)):  # eğik panel cumbalar
            P = [(28.3, v0), (29.4, v0), (30.4, v1), (28.3, v1)]; kutle(P, 1, 4.6, taban=a, duvar=PANEL, cephe=None, parapet=.25, tavan=True, cati="GriAcik", esya=False); ang = math.degrees(math.atan2(-1.0, v1 - v0)); m = (v0 + v1) / 2; serit(29.9, m, 6.0, (v1 - v0) * .6, 1.15, ang); derz(29.92, m, a, 8.2, v1 - v0 - .4, ang, int(m * 10) + 200); serit(28.6, m, 1.5, 3.2, 1.15, 0)
        blok(28.3, -5.6, 29.7, .6, 1, T + .3, duvar="GriAcik", parapet=.2, esya=False); camcephe([(29.74, -5.0), (29.74, 0)], .6, 9.0, "camduvar", 2.5, 2.8); lamel(29.75, -5.1, 29.75, .1, .6, 9.0, 22, .28, "GriAcik", kal=.07); serit(28.6, 2.4, 1.5, 1.6, 1.15, 0)
        serit(23.6, 16.8, 6.0, 4.6, 1.15, 90); serit(25.4, 16.8, 1.5, 1.8, 1.15, 90)
        # batı: lamelli yüksek kule, panel blok, üstü pergolalı kuzeybatı bloğu
        blok(-30.1, -10.8, -23.4, -7.6, 1, 12.0, duvar="GriAcik", parapet=.35, esya=False)
        for z0, z1 in ((1.2, 5.4), (6.2, 10.9)): kutu((-30.12, -9.2, (z0 + z1) / 2), (.08, 1.7, z1 - z0), "Antrasit"); lamel(-30.14, -8.4, -30.14, -10.0, z0, z1, 13, .22, "GriAcik", kal=.09)
        p2 = cephe("dortlu", 3.7, 2.6, 1.2, 1.7); blok(-27.4, -7.7, -17.2, 7.6, 2, 4.4, W=p2, E=av, duvar=PANEL, zemin_duvar=kr, parapet=.6); blok(-26.5, -4.6, -20.5, 2.6, 1, 1.9, taban=8.8, duvar="GriAcik", parapet=.12, esya=False)
        blok(-30.4, 7.4, -22.4, 20.3, 2, 4.0, W=[cephe("dortlu", 4.2, 2.8, 1.0, 1.7)] * 2, N=cephe("dortlu", 3.6, 2.6, 1.0, 1.7), S=None, duvar=PANEL, parapet=.5, cati="BeyazKirli", esya=False); derz(-30.4, 13.9, .3, 8, 12.5, 180, 9); derz(-26.4, 20.3, .3, 8, 7.6, 90, 10); derz(-27.4, 0, 4.5, 8.8, 14.5, 180, 11)
        kolonlar([(x, y) for x in (-31.6, -22.8) for y in (7.6, 13.9, 20.2)], 8.0, 10.3, .45, "BeyazKirli")
        for c, s_ in (((-27.4, 7.5, 10.5), (10, .5, .5)), ((-27.4, 20.3, 10.5), (10, .5, .5)), ((-32.2, 13.9, 10.5), (.5, 13.2, .5)), ((-22.6, 13.9, 10.5), (.5, 13.2, .5))): kutu(c, s_, "BeyazKirli")
        for i in range(16): kutu((-27.4, 8.35 + i * .74, 10.55), (9.4, .28, .3), "Bej")
        for y in (7.8, 20.0): kutu((-31.6, y, 4.2), (.5, .5, 8.4), "BeyazKirli", kati=True)
        # kuzey salonu: panel kutu havada, altı kolonlu açık giriş, üstünde bakır tonoz
        blok(-22.6, 8.0, 14.3, 20.35, 1, 5.3, taban=4.2, duvar=PANEL, tavan=True, parapet=.9, cati="BeyazKirli", esya=False); derz(-4, 20.35, 4.3, 9.4, 35, 90, 21, sik=.8); derz(14.3, 14.2, 4.3, 9.4, 11.6, 0, 22); kutu((-4.15, 20.4, 9.9), (36.9, .35, .95), "Beyaz"); kutu((14.35, 14.2, 9.9), (.35, 12.3, .95), "Beyaz")
        for x in (11.9, 10.6, 9.3): pencere(x, 20.35, 5.0, .55, 3.7, "dar_uzun", 90, "GriAcik")
        pencere(3.6, 20.35, 5.4, 6.4, 2.9, "camduvar", 90, "GriAcik"); lamel(6.8, 20.4, .4, 20.4, 5.4, 8.3, 9, .3, "GriAcik", kal=.08); serit(-12, 20.35, 6.2, 9, 1.3, 90)
        blok(-19.6, 8.7, 9.9, 19.4, 1, 2.7, taban=9.5, duvar="Beyaz", parapet=.12, cati="Beyaz", esya=False); tonoz(dik(-18.9, 9.3, 9.2, 18.8), 12.25, 2.5, BAKIR, 12, mahya=0); kutu((11.9, 14, 10.7), (2.4, 6, 2.4), "GriAcik")
        for x in range(-16, 9, 4): pencere(x, 8.7, 10.3, 2.6, 1.2, "serit", 270); pencere(x, 19.4, 10.3, 2.6, 1.2, "serit", 90)
        blok(-22.4, 8.0, 14, 13.6, 1, 4.2, N=cephe("camduvar", 3.2, 3.15, 3.7, .32, bos=.1, gir=.05, denizlik=False), E=cephe("camduvar", 2.7, 2.6, 3.7, .32, bos=.1, gir=.05, denizlik=False), duvar="BeyazKirli", parapet=0, cati=None); pencere(4.4, 13.66, .3, 3.2, 2.7, "camkapi", 90)
        kolonlar([(x, y) for x in (-21.6, -16, -10.4, -4.8, .8, 7.0, 13.5) for y in (19.6,)] + [(13.5, 16.4)], .3, 4.2, .62, "GriAcik")
        # avlu: kuzey ve güney yüzleri, ortada gri kule ve cam merdiven
        for x in range(-13, 14, 4): pencere(x, -7.4, 5.0, 2.6, 1.7, "dortlu", 90); pencere(x, 8.0, 5.0, 2.6, 1.7, "dortlu", 270)
        camcephe([(14.2, -7.36), (-17, -7.36)], .3, a, "camduvar", 3, 3.5)
        blok(-5.2, -8.2, -.6, -.4, 1, 12.2, duvar="GriAcik", parapet=.15, esya=False); blok(-.8, -8.6, 6.9, -.2, 1, 15.2, duvar="GriAcik", parapet=.25, esya=False); pencere(4.2, -8.6, 10.2, 2.5, 4.2, "camduvar", 270); serit(-2.9, -8.2, 10.3, 3.4, .95, 270); serit(3, -.2, 6, 4.4, 1.3, 90)
        blok(6.8, -8, 12, .2, 1, 9.0, E=cephe("camduvar", 2.6, 2.55, 8.2, .4, bos=.1, gir=.04, denizlik=False), N=cephe("camduvar", 2.5, 2.45, 8.2, .4, bos=.1, gir=.04, denizlik=False), duvar="GriAcik", parapet=.12, cati="MaviAcik", esya=False); blok(1.8, -.4, 5.2, 8.2, 1, 3.6, taban=4.6, W=cephe("camduvar", 2.8, 2.7, 2.6, .5, bos=.1, gir=.04), E=cephe("camduvar", 2.8, 2.7, 2.6, .5, bos=.1, gir=.04), duvar="GriAcik", parapet=.2, tavan=True, esya=False)
        # havuz: güneye doğru alçalan dört göz
        g = [(-49.2, -37.2), (-61.6, -49.6), (-74.2, -62.0), (-87.0, -74.6)]; x0, x1 = 10.0, 18.6
        for i, (v0, v1) in enumerate(g):
            z = 1.32 - i * .3
            for c, s_ in (((x0 - .25, (v0 + v1) / 2, (z + .16) / 2), (.5, v1 - v0 + .4, z + .16)), ((x1 + .25, (v0 + v1) / 2, (z + .16) / 2), (.5, v1 - v0 + .4, z + .16))): kutu(c, s_, "BejTas", kati=True); kutu((c[0], c[1], z + .19), (.62, s_[1], .07), "Krem")
            yuz([(x0, v0, z), (x1, v0, z), (x1, v1, z), (x0, v1, z)], "Turkuaz"); K._S["C"].yuz([(*K._g(q), z - .45) for q in dik(x0, v0, x1, v1)], "c", None)  # diz boyu su: içine düşen oyuncu geri çıkabilsin
            if i == 0: kutu(((x0 + x1) / 2, v1 + .2, (z + .16) / 2), (x1 - x0 + 1, .4, z + .16), "BejTas", kati=True); kutu(((x0 + x1) / 2, v1 + .2, z + .19), (x1 - x0 + 1.1, .52, .07), "Krem")
            alt = z - .3 if i < 3 else 0; kutu(((x0 + x1) / 2, v0 - .2, (z + .02) / 2), (x1 - x0, .4, z + .02), "Beyaz" if i < 3 else "BejTas", kati=True)
            if i < 3: yuz([(x0, v0 - .7, alt + .03), (x1, v0 - .7, alt + .03), (x1, v0 - .41, z + .02), (x0, v0 - .41, z + .02)], "Beyaz")
            else: kutu(((x0 + x1) / 2, v0 - .2, z + .19), (x1 - x0 + 1.1, .52, .07), "Krem"); kutu(((x0 + x1) / 2, v0 - .2, z + .09), (x1 - x0, .4, .14), "BejTas")
        # terastaki iki koyu yeşil kanatlı heykel
        for x in (8.2, 20.9):
            with yerel(x, -30.6, 0, .3):
                kutu((0, 0, .15), (2.4, 1.2, .3), "BejTas", kati=True); kutu((0, 0, 1.15), (.85, .3, 1.7), "Krem")
                for t in (-1, 1): yuz([(t * .45, -.2, .3), (t * 1.25, -.2, .3), (t * .75, -.2, 1.5), (t * 1.7, -.2, 2.9), (t * .45, -.2, 2.2)][::t], "Yesil"); yuz([(t * .45, .2, .3), (t * 1.25, .2, .3), (t * .75, .2, 1.5), (t * 1.7, .2, 2.9), (t * .45, .2, 2.2)][::-t], "Yesil"); [yuz([(p[0], -.2, p[1]), (p[0], .2, p[1]), (q[0], .2, q[1]), (q[0], -.2, q[1])][::-t], "Yesil") for p, q in (((t * 1.25, .3), (t * .75, 1.5)), ((t * .75, 1.5), (t * 1.7, 2.9)), ((t * 1.7, 2.9), (t * .45, 2.2)))]
                for i in range(6): kutu((0, 0, 2.35 + i * .42), (.62, .1, .08), "Yesil"); [kutu((t * .26, 0, 2.5 + i * .42), (.08, .1, .34), "Yesil", uzak=False) for t in (-1, 1)]


@bina("REGISTRAR")
def registrar():
    """Öğrenci işleri: kuzeyde kırmızı tuğla panelli, beş bakır tonozlu salon; güneyde ince beyaz saçaklı cam giriş."""
    with yerel(-16, -236, 6.0):
        H = 8.2; x0, x1, y0, y1 = -10.4, 13.8, -2.8, 17.2; g = "GriAcik"
        blok(x0, y0, x1, y1, 1, H, duvar=g, parapet=.35, cati="BeyazKirli", esya=False); kutu(((x0 + x1) / 2, (y0 + y1) / 2, 7.65), (x1 - x0 + .5, y1 - y0 + .5, 1.0), g)
        def pano(px, py, en, yo): levha(px, py, 3.85, en, 5.9, "Tugla", yo, .06); pencere(px + .06 * math.cos(math.radians(yo)), py + .06 * math.sin(math.radians(yo)), 2.0, .5, 3.6, "dar_uzun", yo, g, .1); w = math.radians(yo); kutu((px + .1 * math.cos(w), py + .1 * math.sin(w), 1.94), (.2, .72, .12), g, don=yo, uzak=False)
        n = 6; d = (x1 - x0) / n
        for i in range(n): pano(x0 + d * (i + .5), y1, d - .75, 90)
        for i in range(n + 1): kutu((x0 + d * i + (.25 if i == 0 else -.25 if i == n else 0), y1 + .12, 3.6), (.55, .5, 7.2), g)
        d = (y1 - y0) / n
        for s_, xx in ((0, x1), (180, x0)):
            for i in range(n): pano(xx, y0 + d * (i + .5), d - .75, s_)
            for i in range(n + 1): kutu((xx + (.12 if s_ == 0 else -.12), y0 + d * i + (.25 if i == 0 else -.25 if i == n else 0), 3.6), (.5, .55, 7.2), g)
        d = (y1 - y0 - .6) / 5
        for i in range(5):
            a = y0 + .3 + d * i; m = a + d / 2; tonoz(dik(x0 + .5, a + .12, x1 - .3, a + d - .12), H + .3, 1.95, BAKIR, 10, mahya=0, alin="Antrasit")
            for xx, t in ((x1 - .3, 1), (x0 + .5, -1)):
                for k in range(5): zz = .16 + k * .36; w = (d - .24) * math.sqrt(max(0, 1 - (zz / 1.95) ** 2)); kutu((xx + t * .06, m, H + .3 + zz), (.14, w, .13), "GriAcik", uzak=k % 2 == 0)
        # giriş bloğu
        top = 8.7; kr = "TasKaplama"
        blok(2.9, -17.8, 15.0, -2.6, 1, 7.9, parapet=.8, duvar=g); levha(10.2, -17.8, 4.1, 7.6, 6.7, kr, 270, .06); yazi("ÖĞRENCİ İŞLERİ", 8.8, -17.88, 5.0, .46, "Siyah", 270); yazi("REGISTRAR'S OFFICE", 8.8, -17.88, 4.4, .42, "Siyah", 270)
        for z in (1.4, 5.0): serit(15.0, -14.4, z, 2.4, 1.6, 0); serit(15.0, -6.5, z, 3.4, 1.6, 0)
        kutu((4.35, -17.76, 4.1), (2.7, .1, 7.0), "Antrasit"); lamel(3.05, -17.78, 5.65, -17.78, .6, 7.6, 20, .26, "GriAcik", kal=.1)
        blok(-10.4, -13.2, 3.1, -2.6, 1, 7.4, parapet=.6, duvar=g, esya=False); z = .15
        for i in range(3):
            xx = -5.1 + i * 2.9; camcephe([(xx - 1.35, -13.27), (xx + 1.35, -13.27)], .25, 3.4, "camkapi" if i == 1 else "izgara", 2.7, 3.3); camcephe([(xx - 1.35, -13.27), (xx + 1.35, -13.27)], 4.0, 7.0, "izgara", 2.7, 3.3)
        kutu((-2.2, -13.35, 3.7), (9.2, .3, .5), "Beyaz"); [kutu((xx, -13.35, 3.6), (.28, .3, 7.0), "Beyaz") for xx in (-6.65, -3.65, -.75, 2.25)]
        plaka(dik(-8.4, -20.2, 2.9, -13.2), 0, .15, "BejTas", "TasDoseme", kati=True); plaka(dik(-8.0, -19.8, 2.9, -13.2), .13, .3, "BejTas", "TasDoseme", kati=True)
        plaka([(-9.4, -20.6), (3.4, -20.6), (3.4, -12.8), (-9.4, -12.8)], 7.25, 7.8, "Beyaz", "BeyazKirli", kati=True); silindir(-2.6, -19.2, .3, 7.25, .42, "Beyaz", n=16, kati=True); kutu((-8.9, -17.0, 3.62), (.6, 6.8, 7.25), g, kati=True)
        # batıda yuvarlak pencereli traverten duvar, arkada panjurlu kule
        levha(-10.4, -7.9, 3.7, 9.6, 6.6, kr, 180, .06); [lomboz(-10.46, v, zz, .62, 180) for v in (-10.6,) for zz in (2.1, 4.9)]; levha(-9.6, -13.2, 3.7, 1.3, 6.6, kr, 270, .06)
        blok(-9.6, -11.8, -4.6, -6.4, 1, 10.9, duvar="GriAcik", parapet=.2, esya=False); kutu((-7.1, -11.82, 9.5), (3.9, .08, 1.7), "Antrasit"); lamel(-9.0, -11.84, -5.2, -11.84, 8.7, 10.3, 6, .24, "GriAcik", kal=.1); kutu((-9.62, -9.1, 9.5), (.08, 4.2, 1.7), "Antrasit"); lamel(-9.64, -7.1, -9.64, -11.1, 8.7, 10.3, 6, .24, "GriAcik", kal=.1)


@bina("ACCOUNTING")
def accounting():
    """Muhasebe: üst katı taşan panel kaplı uzun blok, altta traverten, yuvarlak pencereler ve ahşap lameller; doğusunda germe tente."""
    with yerel(-48, -236, 6.0):
        kr = "TasKaplama"; a, T = 3.7, 8.0
        blok(-6.8, -27.8, 6.7, 27.9, 1, a, duvar=kr, parapet=0, cati=None); blok(-7.55, -28.55, 7.35, 28.5, 1, T - a, taban=a, duvar=PANEL, tavan=True, parapet=.05); hl = dik(-7.55, -28.55, 7.35, 28.5)
        halka(hl, T, T + .75, "BeyazKirli", .14)
        # kuzey bölümü bir kademe yüksek
        blok(-6.9, 17.2, 6.8, 27.8, 1, 1.5, taban=T, duvar="BeyazKirli", parapet=.15, esya=False)
        for x, y, en, yo, t in ((0, -28.55, 14.6, 270, 31), (0, 28.5, 14.6, 90, 32), (7.35, 5, 46, 0, 33), (-7.55, 0, 56.5, 180, 34)): derz(x, y, a, T, en, yo, t)
        # güney ucu
        serit(4.2, -28.55, 5.4, 2.6, 1.15, 270); [lomboz(x, -27.8, 1.55, .5, 270) for x in (3.4, 5.1)]
        serit(-3.4, 28.5, 5.4, 4.6, 1.15, 90); serit(3.4, 27.9, 1.4, 2.2, 1.2, 90); pencere(-1.4, 27.9, .1, 1.8, 2.4, "camkapi", 90)
        # doğu yüzü: üstte bantlar, altta cam ve eğik ahşap lameller, panjurlu merdiven kulesi
        for v, L in ((24, 4.6), (14.8, 7.4), (4.6, 7.4), (-4.4, 5.4), (-9.6, 1.4), (-23.6, 2.8)): serit(7.35, v, 5.3, L, 1.2, 0)
        for v0, v1 in ((-9.5, 0.6), (3.0, 13.2), (15.6, 24.4)):
            camcephe([(6.75, v0), (6.75, v1)], .25, a, "camduvar", 2.5, 3.6); lamel(6.8, v0 + .3, 6.8, v1 - .3, .25, a, round((v1 - v0) / .62), .42, "Ahsap", True, .11)
        for v in (1.8, 14.4): pencere(6.7, v, .1, 1.7, 2.6, "camkapi", 0)
        blok(3, -18.6, 8.6, -12.6, 1, 10.2, duvar="GriAcik", parapet=.25, esya=False)
        for z0, z1 in ((.7, 4.4), (5.2, 9.5)): kutu((8.62, -15.6, (z0 + z1) / 2), (.08, 4.4, z1 - z0), "Antrasit"); lamel(8.64, -17.7, 8.64, -13.5, z0, z1, 13, .26, "GriAcik", kal=.1)
        [lomboz(6.7, v, 1.55, .5, 0) for v in (-26, -24.2, -22.4)]
        # batı yüzü
        for v, L in ((-23, 5.4), (-13.5, 7.2), (-2.5, 7.2), (8.5, 7.2), (21, 6)): serit(-7.55, v, 5.3, L, 1.2, 180); serit(-6.8, v, 1.5, L * .7, 1.2, 180)
        blok(-7.9, 13.2, -5, 15.9, 1, 8.9, duvar="GriAcik", parapet=.2, esya=False); camcephe([(-7.95, 15.5), (-7.95, 13.6)], .3, 8.2, "camduvar", 1.9, 2.7)
        for x, y in ((-3, -20), (2, -4), (-2, 8)): kutu((x, y, T + .5), (2.2, 1.4, 1.0), "GriAcik")
        # germe tente: üç yelken, aralarında mercek biçimli boşluk
        for v0, v1, w0, w1, a0, a1 in ((5.5, 12.6, 7.0, 12.9, 8.9, 10.4), (-3.4, 4.8, -5.2, 6.2, 10.3, 8.8), (-12.4, -4.2, -13.0, -6.0, 8.9, 10.2)):
            yelken([(7.7, v0, a0), (21.3, w0, a1 - .3), (21.3, w1, a0 + .3), (7.7, v1, a1)], 2.4, .13, 7)
            for x, y, z, t in ((7.7, v0, a0, -1), (21.3, w0, a1 - .3, 1), (21.3, w1, a0 + .3, 1), (7.7, v1, a1, -1)): silindir(x + t * .25, y, 7.6, z + .15, .07, "Metal", n=6); K._cubuk(K._g((x + t * .25, y)), K._g((x + t * 1.6, y)), K._z(z + .1), .02, "Metal", K._z(8.0))


@bina("TABLDOT")
def tabldot():
    """Eski tabldot: doğu yarısı 18 derece dönük, ince geniş beyaz çatı altında iki katlı derin veranda; batısında alçak çatılı veranda."""
    with yerel(11, -184, 12.0):
        by = "Beyaz"; cam = lambda m, h: cephe("camduvar", m, m - .06, h, .3, bos=.05, gir=.05, denizlik=False)
        # batı yarısı
        P = 4.15; blok(-17.6, -9.4, 1, 14.8, 2, 3.8, S=cam(3.1, 3.1), W=cam(3.0, 3.1), N=cephe("dortlu", 3.4, 2.2, 1.4, 1.1), parapet=0, cati=None)
        plaka(dik(-22.9, -13.8, .2, -9.3), 3.55, 4.1, by, "TasKaplama", kati=True); plaka(dik(-22.9, -9.5, -17.5, 14.8), 3.55, 4.1, by, "TasKaplama", kati=True)
        plaka([(-23.6, -14.5), (1.5, -14.5), (-4.4, 5.5), (-4.4, 15.4), (-23.6, 15.4)], 7.7, 8.35, by, "DuzCati", kati=True); plaka([(-4.6, 5.0), (17, 11.6), (17, 15.3), (-4.6, 15.3)], 7.7, 8.34, by, "DuzCati", kati=True)
        ks = [(x, -13.4) for x in (-22.4, -17.8, -13.2, -8.6, -4.0)] + [(-22.4, y) for y in (-8.2, -2.6, 3.0, 8.6, 14.3)]; kolonlar(ks, 0, 3.55, .45); kolonlar(ks, 4.1, 7.7, .45); korkuluk([(-.2, -13.7), (-22.75, -13.7), (-22.75, 14.6), (-17.7, 14.6)], 4.1, 1.0, "GriAcik", 2.3, 3)
        # dış merdiven
        n = 13
        for i in range(n): kutu((-7.6 + i * .32, -15.2, .3 + i * .295), (.34, 1.5, .1), "Gri", uzak=i % 3 == 0)
        egim_c(-7.8, -15.2, -3.5, -15.2, 1.5, 0, 4.1); plaka(dik(-3.6, -16, -1.8, -13.8), 3.95, 4.1, "Gri", kati=True); K._cubuk(K._g((-7.8, -16)), K._g((-3.6, -16)), 1.2, .03, "Antrasit", 5.1); K._cubuk(K._g((-7.8, -14.45)), K._g((-3.6, -14.45)), 1.2, .03, "Antrasit", 5.1); kolonlar([(-3.4, -15.8), (-2.0, -15.8)], 0, 3.95, .16, "Gri")
        # doğu yarısı: güney kenarı dönük
        aci = math.degrees(math.atan2(7.6, 23.6)); L = math.hypot(23.6, 7.6)
        with yerel(.1, -18.9, aci):
            govde([(.4, 5.2, cam(3.0, 3.3)), (L - .3, 5.2), (L - .3, 22.0), (.4, 22.0)], kat=2, kat_h=4.2, zemin_h=4.2, duvar=by, parapet=0, cati=None)
            plaka(dik(-.9, -.3, L + .1, 5.3), 3.7, 4.75, by, "TasKaplama", kati=True)
            xs = (.55, L * .5, L - .75); kolonlar([(x, .65) for x in xs], 0, 3.7, .95); kolonlar([(x, .65) for x in xs], 4.75, 9.6, .85, "Antrasit"); kolonlar([(-.2, 4.6)], 4.75, 9.3, .6)
            camcephe([(-.8, -.2), (L, -.2)], 4.8, 5.75, "camduvar", 2.7, 1); korkuluk([(-.8, -.2), (L, -.2)], 4.75, 1.05, "Metal", 2.75, 1)
            for x0, x1, t in ((1.8, L * .5 - 1.0, "TABLDOT"), (L * .5 + 1.0, L - 1.9, "ICE CREAM | CAFE")): levha((x0 + x1) / 2, 5.2, 7.9, x1 - x0, 1.25, "Lacivert", 270, .3); yazi(t, (x0 + x1) / 2, 4.86, 7.9, .55, "Beyaz")
            for x in (5.5, 17): pencere(x, 5.2, .15, 2.4, 2.7, "camkapi", 270)
            plaka(dik(-1.2, -1.2, L + .4, 5.4), 0, .14, "Beton", "TasKaplama", kati=True)
        ust = [(-.5, -20.2), (24.9, -12.1), (24.9, 13.4), (17.2, 11.6), (-5.6, 4.6)]; zt = lambda x, y: 9.62 + .035 * (x + 5) + .012 * (y + 20)
        dam([(x, y, zt(x, y) + .55) for x, y in ust], "DuzCati", .6, by)
        kutle([(-2.0, -9), (10, -9), (16.6, -6.6), (16.6, 10.5), (-4.2, 4.1)], 1, 9.5, duvar=by, cephe=None, parapet=0, cati=None, esya=False)
        blok(.9, 2, 16.1, 14.7, 2, 3.8, N=cephe("dortlu", 3.4, 2.2, 1.4, 1.1), parapet=0, cati=None)
        # doğu yüzü: iki kat boyu beyaz ayaklar, gri duvar, rampa
        govde([(16, -7.6), (22, -5.7), (22, 14.6, cephe("dortlu", 3.4, 2.2, 1.4, 1.1)), (16, 14.6)], kat=1, kat_h=8.0, duvar="Gri", parapet=0, cati=None); plaka(dik(16.8, 10.8, 24.2, 15.4), 7.72, 8.36, by, "DuzCati", kati=True)
        kolonlar([(23.2, v) for v in (-9.6, -3.8, 2.0, 7.8)], 0, 10.0, .6)
        for v in (-3.6, -.3): camcephe([(22.05, v - 1.5), (22.05, v + 1.5)], .2, 3.4, "camduvar", 1.5, 3.2); camcephe([(22.05, v - 1.5), (22.05, v + 1.5)], 4.6, 7.6, "camduvar", 1.5, 3.2)
        pencere(22.0, 9.6, .75, 1.9, 2.4, "camkapi", 0); plaka(dik(22, 8.2, 24.6, 11.2), 0, .75, "Beton", kati=True); rampa(23.6, 21, 23.6, 11.2, 1.7, 0, .75); korkuluk([(24.5, 21), (24.5, 8.3)], .35, 1.0, "Metal", 1.8); korkuluk([(22.7, 21), (22.7, 11.3)], .35, 1.0, "Metal", 1.8)
        for x, y in ((-13, 3), (-9, 9), (-14, -5)): kutu((x, y, 8.9), (2.2, 1.4, 1.1), "GriAcik")


@bina("VISUALARTS")
def visualarts():
    """Görsel sanatlar: beyaz hangar, çok yayvan beşik çatı, iki alında kutu saçaklı kapı, batıda sundurma, doğuda alçak ek."""
    with yerel(-91, -176, 14.1):
        y0, y1 = -17.7, 17.75; x0, x1 = -11.0, 10.2; m = -.4; e, r_ = 5.1, 8.0
        blok(x0, y0, x1, y1, 1, e, parapet=0, cati=None, W=cephe("serit", 5, 3.6, .8, 3.9, bos=.8, denizlik=False), E=cephe("serit", 5, 3.6, .8, 3.9, bos=.8, denizlik=False))
        for y, t in ((y0, 1), (y1, -1)): yuz([(x0, y, e), (x1, y, e), (m, y, r_)][::t], "Beyaz", kati=True)
        dam([(x0 - .3, y0 - .25, e - .05), (m, y0 - .25, r_ + .05), (m, y1 + .25, r_ + .05), (x0 - .3, y1 + .25, e - .05)], "Trapez", .22, "Antrasit"); dam([(m, y0 - .25, r_ + .05), (x1 + .3, y0 - .25, e - .05), (x1 + .3, y1 + .25, e - .05), (m, y1 + .25, r_ + .05)], "Trapez", .22, "Antrasit")
        for y, yo in ((y0, 270), (y1, 90)):  # kutu saçak, iki ayak, koyu cam kapı
            s_ = -1 if yo == 270 else 1
            pencere(1.2, y, .15, 3.4, 2.6, "koyu", yo, "Antrasit"); plaka(dik(-1.8, min(y, y + s_ * 3.4), 4.4, max(y, y + s_ * 3.4)), 2.95, 3.75, "Beyaz", "DuzCati", kati=True); kolonlar([(-1.4, y + s_ * 3.05), (4.0, y + s_ * 3.05)], 0, 2.95, .3); plaka(dik(-1.8, min(y, y + s_ * 3.4), 4.4, max(y, y + s_ * 3.4)), 0, .14, "Beton", kati=True)
        kutu((3.6, y0 - .15, 5.7), (.5, .4, .22), "GriAcik", uzak=False)
        w = cephe("ikili", 3.9, 1.6, 1.2, 1.1); blok(-15.2, y0, x0 + .2, y1, 1, 3.0, W=w, S=cephe("ikili", 2, 1.2, 1.2, 1.1), N=cephe("ikili", 2, 1.2, 1.2, 1.1), parapet=0, cati=None); dam([(-15.6, y0 - .2, 3.0), (x0 + .1, y0 - .2, 3.75), (x0 + .1, y1 + .2, 3.75), (-15.6, y1 + .2, 3.0)], "Trapez", .2, "Beyaz")
        for y, t in ((y0, 1), (y1, -1)): yuz([(-15.2, y, 3.0), (x0, y, 3.0), (x0, y, 3.6)][::t], "Beyaz")
        for v in (-8, 6.5): pencere(-15.2, v, .1, 1.3, 2.2, "kapi", 180); sacak(dik(-16.7, v - 1.2, -15.1, v + 1.2), 2.5, .2)
        blok(x1 - .2, -13.5, 15.1, 13.0, 1, 3.3, E=cephe("ikili", 4.1, 1.8, 1.2, 1.1), S=cephe("ikili", 3, 1.6, 1.2, 1.1), parapet=.35); pencere(15.1, 1.9, .1, 1.5, 2.3, "kapi", 0); sacak(dik(15, .6, 16.6, 3.2), 2.6, .2)


@bina("EK1")
def ek1():
    """Görsel sanatların yanındaki 160 m2'lik alçak ek (tahmini cephe)."""
    with yerel(-62, -169, 9.4):
        w = cephe("ikili", 3.6, 1.6, 1.2, 1.0); blok(-3.6, -10.3, 3.9, 3.4, 1, 3.1, S=cephe("ikili", 3, 1.6, 1.2, 1.0), E=w, W=w, parapet=.3); blok(-3.6, 3.2, 3.9, 11.2, 1, 2.8, E=w, W=w, N=cephe("ikili", 3, 1.6, 1.2, 1.0), parapet=.25)
        pencere(-3.6, -1.2, .1, 1.2, 2.2, "kapi", 180); sacak(dik(-5.0, -2.4, -3.5, 0), 2.5, .18); pencere(3.9, 6.9, .1, 1.2, 2.2, "kapi", 0); klima(3.9, .5, 2.3, 0); klima(-3.6, 7.2, 2.1, 180)


# ---------------------------------------------------------------- Lala Mustafa Paşa Spor Sarayı
@bina("LMP")
def lmp():
    """Spor sarayı: krem gövde, 5 m saçaklı koyu mavi derin alın, üstte dişli beyaz bant, yanlarda alçak kanatlar, platformlar ve geri dönen rampalar."""
    with yerel(-98, -396, -28.9):
        kr = "Krem"; X0, X1, Y0, Y1 = -22.8, 23.2, -29.4, 28.8; z1, z3, zc = 3.6, 12.4, 17.0
        blok(X0, Y0 + 3.2, X1, Y1, 1, z1, duvar=kr, parapet=0, cati=None); blok(X0, Y0, X1, Y1, 1, zc - z1 + .1, taban=z1, duvar=kr, parapet=0, cati=None, tavan=True)
        for y, yo in ((Y0, 270), (Y1, 90)):
            s_ = -1 if yo == 270 else 1; n = 8; d = (X1 - X0 - 1.4) / n
            for i in range(n):  # iki kat boyunca beyaz pano, iki yanında ikişer pencere
                x = X0 + .7 + d * (i + .5); kutu((x, y + s_ * .04, 7.5), (2.0, .3, 7.0), "Beyaz")
                for z, h in ((4.3, 2.3), (7.9, 2.6)):
                    for t in (-1.8, 1.8): pencere(x + t, y, z, 1.25, h, "dortlu", yo, "Beyaz", .05)
            # öne taşan dişli bant: üst yarısı pencere, alt yarısı pano
            kutu(((X0 + X1) / 2, y + s_ * .3, (z3 + zc) / 2 + .05), (X1 - X0 + .3, .9, zc - z3), "Beyaz"); kutu(((X0 + X1) / 2, y + s_ * .2, z3 - .12), (X1 - X0 + .1, .5, .3), "GriAcik"); f = y + s_ * .75; m = 30; g = (X1 - X0 - .6) / m
            for i in range(m): pencere(X0 + .3 + g * (i + .5), f, 14.75, g - .5, 1.35, "ikili", yo, None)
            for i in range(m + 1): kutu((X0 + .3 + g * i, f + s_ * .1, (z3 + zc) / 2 + .1), (.2, .3, zc - z3 - .3), "Beyaz", uzak=i % 3 == 0)
            kutu(((X0 + X1) / 2, f + s_ * .06, 14.5), (X1 - X0, .16, .14), "GriAcik", uzak=False)
            for i in (1, 3): boru(X0 + (X1 - X0) * i / 4, y + s_ * .12, 0 if yo == 90 else z1, z3, .09, "Beyaz")
            yazi("LALA MUSTAFA PAŞA SPOR SARAYI", 0, y + s_ * .01, 11.55, .7, "Siyah", yo)
        # kuzey zemini: alçak bant pencereler, camlı giriş, batı ucunda üç büyük spor fotoğrafı
        kutu(((X0 + X1) / 2, Y1 + .06, 3.75), (X1 - X0 + .2, .24, .18), "BeyazKirli")
        for x in (20.4, 15.2, 10.0, 4.8): serit(x, Y1, 2.0, 4.2, .75, 90, "ikili", 1.05)
        pencere(-.6, Y1, .15, 4.6, 2.5, "camkapi", 90, "Beyaz"); kutu((-.6, Y1 + .7, 3.0), (5.2, 1.5, .28), "Beyaz"); plaka(dik(-3.4, Y1, 2.2, Y1 + 1.7), 0, .14, "Beton", kati=True)
        levha(-13.2, Y1, 1.85, 17.0, 3.2, "Antrasit", 90, .1)
        for x, a, b, c in ((-7.4, "MaviGri", "Beyaz", "Kirmizi"), (-13.2, "BetonKoyu", "Turuncu", "Siyah"), (-19.0, "GriKoyu", "BeyazKirli", "Mavi")):  # fotoğraflar: zemin, top, sporcu
            levha(x, Y1 + .08, 1.85, 5.0, 2.5, a, 90, .06, uzak=False)
            with yerel(x, Y1 + .17, 90): cok = lambda P, r_: yuz([(0, -u, z) for u, z in P][::-1], r_, uzak=False); cok([(-1.5 + .42 * math.cos(k * math.pi / 5), 2.45 + .42 * math.sin(k * math.pi / 5)) for k in range(10)], b); [cok(P, c) for P in ([(.1, .8), (.75, .8), (1.2, 1.9), (.5, 2.1)], [(.5, 2.0), (1.2, 1.9), (.2, 2.7), (-.6, 2.85)], [(1.05, 1.6), (1.35, 1.85), (2.0, 2.6), (1.75, 2.7)])]; cok([(1.15 + .24 * math.cos(k * math.pi / 4), 2.4 + .24 * math.sin(k * math.pi / 4)) for k in range(8)], "Somon")
        # güney zemini: kolonlu geçit, geride cam ve ortada ahşap kapılar
        kolonlar([(X0 + .5 + (X1 - X0 - 1) * i / 9, Y0 + .45) for i in range(10)], 0, z1, .6); plaka(dik(X0 - .2, Y0 - 1.6, X1 + .2, Y0 + 3.3), 0, .15, "Beton", "TasDoseme", kati=True)
        for x in (-4.2, 0, 4.2): ahsap(x, Y0 + 3.2, .15, 3.4, 2.9, 270, 4, 4)
        for x in (-14.4, 14.4): serit(x, Y0 + 3.2, .35, 14, 2.7, 270, "camduvar", 2.3)
        # yan duvarlarda dışa taşan tribün: alt kenarı köşegen
        for x, t in ((X0, -1), (X1, 1)):
            for y, s_ in ((Y0, 1), (Y1, -1)):
                P = [(y - s_ * .02, 13.0), (y + s_ * 9.5, 5.2), (y + s_ * 9.5, zc), (y - s_ * .02, zc)]; P = P if t * s_ > 0 else P[::-1]; o = x + t * .75
                yuz([(o, a, b) for a, b in P], kr); [yuz([(x - t * .05, a, b), (x - t * .05, c, e), (o, c, e), (o, a, b)], kr) for (a, b), (c, e) in zip(P, P[1:] + P[:1])]
        # çatı: derin mavi alın, ortası hafif yüksek; kuzey ve güneyde 5 m, yanlarda 2.7 m saçak
        a0, a1, b0, b1 = -25.5, 25.9, -34.4, 33.8; m = (a0 + a1) / 2; e0, eh = 19.4, 21.0; al = zc; my = "Mavi"
        yuz([(a0, b0, al), (a1, b0, al), (a1, b0, e0), (m, b0, eh), (a0, b0, e0)], my); yuz([(a1, b1, al), (a0, b1, al), (a0, b1, e0), (m, b1, eh), (a1, b1, e0)], my)
        yuz([(a1, b0, al), (a1, b1, al), (a1, b1, e0), (a1, b0, e0)], my); yuz([(a0, b1, al), (a0, b0, al), (a0, b0, e0), (a0, b1, e0)], my)
        for y, s_ in ((b0, -1), (b1, 1)):  # oluklu sac alnın dikey dikişleri
            for i in range(1, 20): x = a0 + (a1 - a0) * i / 20; h = eh - abs(x - m) / (a1 - m) * (eh - e0); kutu((x, y + s_ * .03, (al + h) / 2), (.09, .1, h - al - .06), "MaviOkul", uzak=False)
        for x, t in ((a0, -1), (a1, 1)):
            for i in range(1, 26): y = b0 + (b1 - b0) * i / 26; kutu((x + t * .03, y, (al + e0) / 2), (.1, .09, e0 - al - .06), "MaviOkul", uzak=False)
        yuz([(a0, b1, al), (a1, b1, al), (a1, b0, al), (a0, b0, al)], "BeyazKirli", kati=True)
        for p, q in (((a0, e0), (m, eh)), ((m, eh), (a1, e0))): yuz([(p[0], b0, p[1]), (q[0], b0, q[1]), (q[0], b1, q[1]), (p[0], b1, p[1])], "Beyaz", kati=True)
        for x in (m - 15.6, m, m + 15.6): z = eh - abs(x - m) / (a1 - m) * (eh - e0); kutu((x, (b0 + b1) / 2, z + .02), (.8, b1 - b0 - .6, .2), "Gri")
        # alçak yan kanatlar: zemini kapalı, üstte iki sıra ızgara pencere, açık mavi alın, çatıda klima santralleri
        for t, xi, xo, v0, v1 in ((-1, X0, -35.2, -21.8, 21.6), (1, X1, 34.0, -20.2, 20.2)):
            lo, hi = min(xi, xo), max(xi, xo); lo, hi = (lo, hi + .1) if t < 0 else (lo - .1, hi); iz = cephe("izgara", 4.9, 4.3, 2.1, .95, bos=.9); k_ = dict(W=iz) if t < 0 else dict(E=iz)
            blok(lo, v0, hi, v1, 1, z1, duvar=kr, parapet=0, cati=None); blok(lo, v0, hi, v1, 2, 3.75, taban=z1, duvar=kr, parapet=.1, esya=False, **k_)
            for y, yo in ((v0, 270), (v1, 90)): [pencere(xo - t * 1.5, y, z, .8, 2.0, "dar", yo) for z in (4.5, 8.2)]
            kutu(((lo + hi) / 2 + t * .15, (v0 + v1) / 2, 11.35), (hi - lo + .4, v1 - v0 + .8, 1.15), "MaviAcik"); kutu(((lo + hi) / 2 + t * .15, (v0 + v1) / 2, 11.94), (hi - lo + .1, v1 - v0 + .5, .08), "GriAcik"); r = random.Random(7 + t)
            for i in range(8): kutu(((lo + hi) / 2 + t * r.uniform(.6, 3.4), v0 + 3.2 + i * (v1 - v0 - 6.4) / 7, 12.75), (r.uniform(2, 3.6), r.uniform(1.6, 2.8), 1.55), r.choice(("GriAcik", "Gri", "BeyazKirli"))); kutu(((lo + hi) / 2 - t * 2.2, v0 + 3.2 + i * (v1 - v0 - 6.4) / 7, 12.6), (3.4, .7, .7), "Metal")
            kutu(((lo + hi) / 2 - t * 2.9, (v0 + v1) / 2, 12.6), (1.0, v1 - v0 - 5, .8), "Metal"); [boru(xi + t * .35, v0 + (v1 - v0) * j / 6, 11.9, zc, .1, "Beyaz") for j in range(1, 6)]
        # kuzeydoğuda kalın paslanmaz kanallar, güneydoğuda çift baca
        [boru(x, 18.2, 11.9, 15.6, .55, "Metal") for x in (28.2, 30.0)]; kutu((29.1, 18.2, 15.7), (3.2, 1.3, 1.0), "Metal"); [boru(x, -20.9, 0, 17.4, .3, "Metal") for x in (32.4, 33.3)]
        # köşe nişlerinde koyu çelik yangın merdivenleri; kuzeydoğudaki döner merdiven
        for t, x0, y0 in ((-1, -27.0, 24.0), (-1, -27.0, -24.2), (1, 27.4, -22.6)):
            kolonlar([(x0 + i, y0 + j) for i in (-1.6, 1.6) for j in (-1.5, 1.5)], 0, 12.6, .14, "Antrasit")
            for i in range(4):
                z = 3.1 * (i + 1); q = 1 if i % 2 == 0 else -1; plaka(dik(x0 + (1.0 if q > 0 else -1.7), y0 - 1.6, x0 + (1.7 if q > 0 else -1.0), y0 + 1.6), z - .08, z, "Antrasit"); w = -.8 if q > 0 else .8; yuz([(x0 - q * 1.1, y0 + w - .55, z - 3.05), (x0 + q * 1.1, y0 + w - .55, z), (x0 + q * 1.1, y0 + w + .55, z), (x0 - q * 1.1, y0 + w + .55, z - 3.05)][::q], "GriKoyu"); yuz([(x0 - q * 1.1, y0 + w - .55, z - 3.15), (x0 + q * 1.1, y0 + w - .55, z - .1), (x0 + q * 1.1, y0 + w + .55, z - .1), (x0 - q * 1.1, y0 + w + .55, z - 3.15)][::-q], "GriKoyu")
                for j in (-1.6, 1.6): K._cubuk(K._g((x0 - q * 1.6, y0 + j)), K._g((x0 + q * 1.6, y0 + j)), z - 2.1, .03, "Antrasit", z + .95); K._cubuk(K._g((x0 - 1.6, y0 + j)), K._g((x0 + 1.6, y0 + j)), z, .04, "Antrasit")
            carpisma_kutu((x0, y0, 6.3), (3.4, 3.2, 12.6))
        silindir(28.4, 24.2, 0, 12.6, .16, "Gri", n=8); c_ = lambda a, r_: (28.4 + math.cos(math.radians(a)) * r_, 24.2 + math.sin(math.radians(a)) * r_)
        for i in range(40): kutu((*c_(i * 28, .75), .3 + i * .29), (1.3, .42, .06), "Gri", don=i * 28, uzak=i % 3 == 0); K._cubuk(K._g(c_(i * 28, 1.4)), K._g(c_(i * 28 + 28, 1.4)), 1.25 + i * .29, .03, "Gri", 1.54 + i * .29)
        carpisma_kutu((28.4, 24.2, 6), (2.4, 2.4, 12)); plaka(dik(26.6, 20, 30.2, 22.9), 11.3, 11.42, "Gri")
        # pembe parke platformlar, dıştan çıkıp uçta geri dönen rampalar (duvar üstleri taş)
        Z = 3.42; pb = "Pembe"
        def platform(P): plaka(P, 0, Z - .04, "BejTas", "BejTas", kati=True); plaka(genislet(P, -.02), Z - .04, Z, pb)
        def duvar(P):  # P: (x, y, zemin) noktaları; kenar duvarı zeminden .8 yüksek
            for (x, y, z), (u, v, w) in zip(P, P[1:]): kanat(x, y, u, v, 0, z + .8, w + .8, .22, "BejTas")
        def don_(cx, cy, r_, a, b, z, n=8):
            K_ = [(cx + r_ * math.cos(math.radians(a + (b - a) * i / n)), cy + r_ * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]; plaka(K_, 0, z, "BejTas", pb, kati=True); duvar([(*k_, z) for k_ in K_])
        platform(dik(-45.8, -20.5, -35.1, 10.8)); pencere(-35.2, -4, Z, 3.0, 2.6, "camkapi", 180); sacak(dik(-38.4, -7, -35.1, -1), 6.6, .3, "MaviAcik")
        for o, y0, z_, y1, yi in ((-47.35, 2.5, 1.85, 29.5, 10.8), (-47.35, -2.5, 2.55, -28, -20.5)):
            s_ = 1 if y1 > 0 else -1; rampa(o, y0, o, y1, 2.9, 0, z_, pb); rampa(-44.0, y1, -44.0, yi, 3.4, z_, Z, pb); don_(-45.55, y1, 3.25, 0 if s_ > 0 else -180, 180 if s_ > 0 else 0, z_)
            duvar([(-48.8, y0, 0), (-48.8, y1, z_)]); duvar([(-45.8, y0, Z), (-45.8, yi, Z), (-45.8, y1 - s_ * 1.6, z_)]); duvar([(-42.3, yi, Z), (-42.3, y1, z_)]); duvar([(-42.3, yi, Z), (-35.3, yi, Z)])
        korkuluk([(-45.8, -2.5), (-45.8, 2.5)], Z, 1.0, "GriAcik", 2.5)
        platform([(34, -3.2), (49.4, -3.4), (50, 3.2), (47.6, 5.4), (45.2, 8.6), (44.2, 12.2), (44, 16.5), (34, 16.5)]); pencere(34.0, 4, Z, 3.0, 2.6, "camkapi", 0); sacak(dik(33.9, 1, 37.2, 7), 6.6, .3, "MaviAcik")
        rampa(41.9, 26.4, 41.9, 16.5, 3.9, 2.35, Z, pb); don_(43.9, 26.4, 4.0, 0, 180, 2.35); rampa(46.0, 26.4, 46.0, 13.4, 3.8, 2.35, 1.0, pb); rampa(46.35, 14.4, 49.4, 9.2, 3.6, 1.02, .42, pb); rampa(48.6, 10.2, 54.4, 7.2, 3.6, .44, 0, pb)
        duvar([(39.9, 16.5, Z), (39.9, 26.4, 2.35)]); duvar([(34.2, 16.5, Z), (39.9, 16.5, Z)]); duvar([(47.95, 26.4, 2.35), (47.95, 14.0, 1.0), (50.4, 10.6, .45), (54.9, 8.7, 0)]); duvar([(34.2, -3.2, Z), (49.4, -3.4, Z), (50, 3.2, Z), (47.6, 5.4, Z), (45.2, 8.6, Z), (44.05, 12.2, Z), (43.95, 16.5, Z), (43.95, 24.8, 2.5)])
        # kuzeydoğuda kirişli geçit saçağı
        [kutu((36.2, 18.2 + i * 1.1, 6.9), (4.2, .22, .4), "Beyaz") for i in range(5)]; kolonlar([(34.4, 18.0), (38.0, 18.0), (34.4, 22.8), (38.0, 22.8)], 0, 6.7, .32)
