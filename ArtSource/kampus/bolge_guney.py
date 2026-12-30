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


def disk(x, y, z, r, yon, renk, n=20, r0=0):
    """Duvara asılı yuvarlak levha; r0 verilirse halka."""
    with yerel(x, y, yon):
        f = lambda q, i: (0, -q * math.sin(2 * math.pi * i / n), z + q * math.cos(2 * math.pi * i / n))
        if r0: [yuzey([f(r0, i), f(r, i), f(r, i + 1), f(r0, i + 1)], renk, uzak=False) for i in range(n)]
        else: yuzey([f(r, i) for i in range(n)], renk)


def arma(x, y, z, r, yon):
    """DAÜ'nün yuvarlak arması, sadeleştirilmiş."""
    n = K.np.array([math.cos(math.radians(yon)), math.sin(math.radians(yon))])
    for k, (q, q0, c) in enumerate(((r, 0, "Beyaz"), (r * .97, r * .8, "Lacivert"), (r * .62, 0, "Mavi"), (r * .34, 0, "SariAcik"))): disk(x + n[0] * .02 * k, y + n[1] * .02 * k, z, q, yon, c, r0=q0)


# ================================================================ FEDU
@bina("FEDU")
def fedu():
    with yerel(277.3, -534.7, 35.81):  # +y kuzeybatı (ön), -y güneydoğu
        h = 3.6; H = 4 * h; dik_p = cephe("dar", ara=1.75, en=1.0, boy=2.0, den=.75, perde=0, denizlik=False)
        yan = cephe("uclu", ara=4.4, en=2.9, boy=1.75, nervur=(.45, .3, "Beyaz")); arka = cephe("ikili", ara=4.7, en=2.7, boy=1.75, nervur=(.75, .38, "Beton")); avlu = cephe("ikili", ara=3.0, en=1.8, boy=1.6)
        on0 = cephe("camkapi", ara=4.3, en=3.4, boy=2.7, den=.5, denizlik=False)
        kutle(dik(-23.6, -21.4, 23.6, 17.4), 4, h, ic=[dik(-13.3, -11.1, 13.4, 8.5)], cephe=avlu, kenar={0: arka, 1: yan, 2: [on0, None], 3: yan}, parapet=.8)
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


# ================================================================ ACTIVITY
@bina("ACTIVITY")
def activity():
    with yerel(336.1, -470.1, 33.78):  # +x otopark (kuzeydoğu), +y yol (kuzeybatı)
        D = "Krem"; h = 4.1; cx, cy = 18.2, 8.6
        P = [(-25.3, -26), (-7.1, -26), (-7.1, -28.4), (8, -28.4), (8, -30.4), (29.9, -30.4), (29.9, -21.2), (14.2, -21.2), (14.2, -16.5), (-3, -16.5), (-3, 2.6), (14.2, 2.6), (14.2, 8.2), (29.6, 8.2), (29.1, 11.6), (27.7, 14.1), (25.8, 16.4), (23.9, 18), (21.5, 19.4), (18.7, 20.2), (-10.7, 20.2), (-14.3, 18.8), (-17.5, 16.7), (-20.1, 13.8), (-21.7, 11.1), (-22.5, 7.8), (-22.6, 5), (-13.8, 4.5), (-13.8, -17.9), (-25.3, -17.9)]
        dar = cephe("dar", ara=1.5, en=.7, boy=2.2, den=.9); pen = cephe("ikili", ara=3.1, en=1.7, boy=1.6, den=1.0); av = cephe("uclu", ara=3.4, en=2.4, boy=1.8, den=.8)
        kutle(P, 1, h, duvar=D, cephe=pen, parapet=.55, kenar={5: cephe("ikili", ara=4, en=1.7, boy=1.6, say=1), 6: None, 7: None, 9: av, 10: av, 11: av, 12: None, **{i: None for i in range(13, 19)}, 19: cephe("uclu", ara=3.6, en=2.6, boy=2.1, den=.7, nervur=(.35, .2, D)), 20: dar, 21: dar, 22: dar, 23: dar, 24: dar, 25: dar})
        kutle(dik(-18.6, 5.2, -8, 14.6), 1, 1.3, taban=h, duvar=D, cephe=None, parapet=.4); kutle(dik(0, 8, 13, 17), 1, 1.0, taban=h, duvar=D, cephe=None, parapet=.4)  # çatıdaki yükseltiler
        # büyük salon: güneyden kuzeye alçalan eğik çatı
        x0, x1, y0, y1 = 14.2, 29.9, -21.2, 8.2; z0, z1 = 9.4, 6.0; Z = lambda y: z0 + (z1 - z0) * (y - y0) / (y1 - y0)
        yuzey([(x1, y0, 0), (x1, y1, 0), (x1, y1, z1), (x1, y0, z0)], D, True); yuzey([(x0, y1, 0), (x0, y0, 0), (x0, y0, z0), (x0, y1, z1)], D, True); yuzey([(x0, y0, 0), (x1, y0, 0), (x1, y0, z0), (x0, y0, z0)], D, True); yuzey([(x1, y1, 0), (x0, y1, 0), (x0, y1, z1), (x1, y1, z1)], D, True)
        yuzey([(x0, y0, z0 - .35), (x1, y0, z0 - .35), (x1, y1, z1 - .35), (x0, y1, z1 - .35)], "DuzCati", True); K._S["plan"].append(([K._g(p) for p in dik(x0, y0, x1, y1)], [], 0, 9))
        for a, b, zz in (((x0, y0), (x1, y0), 0), ((x0, y1), (x1, y1), 0), ((x0, y0), (x0, y1), 0), ((x1, y0), (x1, y1), 0)):  # parapet kapağı
            w = np.array([.25, 0]) if a[0] == b[0] else np.array([0, .25]); w = -w if a[0] == x1 == b[0] or a[1] == y1 == b[1] else w; c, d = tuple(np.add(a, w)), tuple(np.add(b, w)); A, B = Z(a[1]), Z(b[1])
            q = [(*a, A), (*b, B), (*d, B), (*c, A)]; s = (b[0] - a[0]) * w[1] - (b[1] - a[1]) * w[0]; yuzey(q if s > 0 else q[::-1], "GriAcik"); q = [(*c, A - .36), (*d, B - .36), (*d, B), (*c, A)]; yuzey(q if s < 0 else q[::-1], D, uzak=False)
        for i in range(9):  # doğu yüzünde boyları azalan dikey perdeli pencereler
            y = y0 + 1.9 + i * 3.2; t = Z(y + 1.05) - 1.15; a = .9 if i not in (5, 6) else 3.5
            yuzey([(x1 + .04, y - 1.05, a), (x1 + .04, y + 1.05, a), (x1 + .04, y + 1.05, t), (x1 + .04, y - 1.05, t)], "Gri")
            for k in range(1, 4): kutu((x1 + .05, y - 1.05 + .525 * k, (a + t) / 2), (.03, .04, t - a), "GriAcik", uzak=False)
            kutu((x1 + .04, y, a - .05), (.14, 2.3, .1), D)
        plaka(dik(x1, -7.2, x1 + 3.2, -.6), 2.95, 3.65, "Beyaz"); kolonlar([(x1 + 2.8, -5.6), (x1 + 2.8, -2.2)], .3, 2.95, .35); plaka(dik(x1, -6.6, x1 + 3.4, -1.2), 0, .3, "Bordo", kati=True); pencere(x1, -3.9, .3, 2.4, 2.5, "camkapi", 0)
        yazi("AKTİVİTE SALONU", x1 + 3.2, -3.9, 3.47, .27, yon=0); yazi("ACTIVITY HALL", x1 + 3.2, -3.9, 3.12, .27, yon=0); korkuluk([(x1 + 3.4, -1.4), (x1 + .3, -1.4)], .3, .9, "Mavi"); korkuluk([(x1 + 3.4, -6.4), (x1 + .3, -6.4)], .3, .9, "Mavi")
        for y in (-15, -8, -1): silindir(14.1, y, 0, 6.2, .95, "Metal", n=12); silindir(14.1, y, 6.2, 7.1, .95, "Metal", n=12, r2=.1)
        for x, y, r0 in ((17.0, 11.2, 1.5), (-5.5, 11, 1.9), (-9, -11, 1.5)): kutle(cokgen(x, y, r0 + .15, 4, 45), 1, .45, taban=h, duvar="Beyaz", cephe=None, parapet=.02, esya=False); silindir(x, y, h + .47, h + 1.5, r0, "MaviAcik", n=4, r2=.08); [cubuk((x + r0 * math.cos(a), y + r0 * math.sin(a), h + .5), (x, y, h + 1.55), .05, "Beyaz") for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]
        # yola bakan yuvarlak giriş
        r = 11.62; plaka(halka(cx, cy, r - .3, r + 1.9, 12, 80, 12), 3.35, 4.75, D, ust="DuzCati"); yay_yazi("SOSYAL VE KÜLTÜREL AKTİVİTELER MERKEZİ", cx, cy, r + 1.94, 46, 4.3, .34, "Antrasit"); yay_yazi("SOCIAL AND CULTURAL ACTIVITIES CENTER", cx, cy, r + 1.94, 46, 3.78, .34, "Antrasit")
        for k, (rr, zz) in enumerate(((r + 2.0, .45), (r + 2.45, .3), (r + 2.9, .15))): plaka(halka(cx, cy, r - .4 if not k else r + 1.9, rr, 14, 78, 12), 0, zz, "Bordo", kati=False)
        a, b = [K._g((cx + (r + 3) * math.cos(math.radians(q)), cy + (r + 3) * math.sin(math.radians(q)))) for q in (14, 78)]
        for q in range(14, 78, 8):
            f = lambda rr, t: K._g((cx + rr * math.cos(math.radians(t)), cy + rr * math.sin(math.radians(t)))); K._S["C"].yuz([(*f(r + 3, q), 0), (*f(r + 3, q + 8), 0), (*f(r + 1.9, q + 8), .45), (*f(r + 1.9, q), .45)], "c", None); K._S["C"].yuz([(*f(r + 1.9, q), .45), (*f(r + 1.9, q + 8), .45), (*f(r - .4, q + 8), .45), (*f(r - .4, q), .45)], "c", None)
        for t0, t1, tip, m in ((20, 33, "izgara", 2.6), (38, 56, "camkapi", 1.9), (61, 74, "izgara", 2.6)): camcephe(yay(cx, cy, r + .05, t0, t1, 3 if tip == "izgara" else 2), .5 if tip == "camkapi" else 1.0, 3.3, tip, m, 3)
        for t in (35.5, 58.5): silindir(cx + (r + .5) * math.cos(math.radians(t)), cy + (r + .5) * math.sin(math.radians(t)), .45, 3.35, .3, D, kati=True)
        korkuluk([(cx + rr * math.cos(math.radians(76)), cy + rr * math.sin(math.radians(76))) for rr in (r + .6, r + 3)], .3, .9, "Mavi")
        # güney kanadı önündeki beton çerçeveler
        for i in range(12):
            x = -5.8 + i * 3.2; y = -28.4 if x < 8 else -30.4; kutu((x, y - 2.6, 1.8), (.32, .5, 3.6), "Beyaz", kati=True); kutu((x, y - 1.3, 3.45), (.32, 3.1, .4), "Beyaz")
        kutu((30.4, -30.2, 1.9), (1.0, .4, 3.8), "Beyaz", kati=True); kutu((31.6, -28.3, 3.6), (3.4, 4.2, .4), "Beyaz"); kolonlar([(33, -30.1), (33, -26.6)], 0, 3.4, .35); kutu((30.0, -22.6, 2.5), (.25, 1.8, 3.2), "Kirmizi"); pencere(29.9, -24.6, .1, 1.1, 2.3, "kapi", 0); kutu((30.02, -28.2, 2.2), (.05, 3.4, 3.0), "Gri")


# ================================================================ NAMPORT (öğrencilerin Little Little dediği kafe)
@bina("NAMPORT")
def namport():
    with yerel(409.1, -416.4, -8.15):
        P = [(-10.6, -1.4), (-10.6, -8.5), (2.2, -8.5), (7, -4.9), (8.4, -3.8), (8.4, 3), (3, 3), (-4.4, 3), (-4.4, -1.4)]
        yuk = cephe("dar", ara=2.6, en=1.5, boy=.75, den=2.35, perde=0); cam = cephe("vitrin", ara=3.4, en=2.9, boy=2.7, den=.35, denizlik=False)
        kutle(P, 1, 3.9, cephe=yuk, parapet=.75, bant=("GriAcik", .25, .06), kenar={2: cephe("camkapi", ara=3, en=2.6, boy=2.7, den=.1, say=2, denizlik=False), 3: None, 5: cam, 6: cam, 7: cam, 8: cam})
        # kuzeydeki kırmızı kiremitli, camlı teras
        for q in (dik(-10.6, 3, 3, 10.5),): plaka(q, 0, .3, "TasKaplama", kati=True)
        kolonlar([(x, 10.2) for x in (-10.3, -7, -3.7, -.4, 2.7)] + [(-10.3, 6.7), (2.7, 6.7), (-10.3, 3.3)], .3, 3.1, .28); kutu((-3.8, 10.2, 3.0), (13.4, .3, .4), "Beyaz"); kutu((-10.3, 6.7, 3.0), (.3, 7.2, .4), "Beyaz"); kutu((2.7, 6.7, 3.0), (.3, 7.2, .4), "Beyaz")
        for i, (a, b) in enumerate((((2.7, 10.3), (-10.3, 10.3)), ((-10.4, 10.2), (-10.4, 3.2)), ((2.8, 4.8), (2.8, 10.2)))): camcephe([a, b], .75, 2.8, "camduvar", 1.7, 3); kutu(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .5), (abs(a[0] - b[0]) or .2, abs(a[1] - b[1]) or .2, .5), "Beyaz", kati=True)
        kirma(dik(-10.6, 3.1, 3, 10.5), 3.2, 1.5, "Kiremit_Cati", .5)
        # batıdaki ahşap gölgelik
        kolonlar([(x, y) for x in (-10.4, -4.8) for y in (-1.0, 2.6)], 0, 2.9, .2, "Kahve"); [kutu((-7.6, -1.2 + .5 * i, 3.0), (6.3, .12, .16), "Kahve", uzak=False) for i in range(9)]
        # çatıdaki tabela kafesi ve girişi
        for y in (-3.4, 2.4): kutu((8.1, y, 5.3), (.12, .12, 1.6), "BeyazKirli")
        for z in (4.7, 5.35, 6.0): kutu((8.1, -.5, z), (.1, 5.9, .08), "BeyazKirli")
        for i in range(8): kutu((8.1, -3.0 + i * .72, 5.35), (.06, .05, 1.4), "BeyazKirli", uzak=False)
        yazi("CHICKEN AND", 8.22, -.5, 5.78, .72, "Kirmizi", yon=0, kalin=.06); yazi("CHIPS", 8.22, -.5, 4.98, .72, "Kirmizi", yon=0, kalin=.06)
        plaka([(8.4, -3.8), (10.6, -3.8), (10.6, 3), (8.4, 3)], 0, .3, "Tugla", kati=True); merdiven(10.6, -.4, 4, 2, 0, yuk=.15, renk="Kiremit"); sacak(dik(8.3, -2.2, 10.1, 1.8), 2.95, .16)
        silindir(11.4, 2.9, 0, .9, .32, "Kiremit", n=10, r2=.48); [(silindir(x, y, 0, .74, .05, "Metal", n=6, uzak=False), silindir(x, y, .72, .77, .5, "Beyaz", n=10), [kutu((x + .85 * math.cos(q), y + .85 * math.sin(q), .42), (.4, .4, .06), "Kirmizi", uzak=False) for q in (.4, 2.0, 3.6, 5.2)]) for x, y in ((12.5, 5.8), (8.6, 6.3), (12.8, 9.4), (9, 10.2), (5.6, 8.2))]
        for x, y in ((12.5, 5.8), (8.6, 6.3), (12.8, 9.4), (9, 10.2), (5.6, 8.2)): silindir(x, y, 0, 2.3, .04, "Metal", n=6, uzak=False); [yuzey([(*cokgen(x, y, 1.45, 8)[i], 2.2), (*cokgen(x, y, 1.45, 8)[(i + 1) % 8], 2.2), (x, y, 2.75)], "Kirmizi", cift=True, uzak=False) for i in range(8)]


# ================================================================ ADMINISTRATIVE
@bina("ADMINISTRATIVE")
def yonetsel():
    with yerel(429, -534.6, 14.52):  # +y ön (yol), -y arkadaki büyük salon
        D = "Krem"; T = "Turkuaz"; h = 3.4; H = 4 * h
        p4 = cephe("dortlu", ara=3.05, en=1.4, boy=1.65, den=1.0, denizlik=False); yan = cephe("dortlu", ara=4.4, en=1.3, boy=1.6, den=1.0, denizlik=False); arka = cephe("ikili", ara=5, en=2.4, boy=1.6)
        kutle(dik(-2.2, .1, 26.7, 18), 4, h, duvar=D, kenar={0: [None, None, arka, arka], 1: yan, 2: [None, p4, p4, p4], 3: None}, parapet=.35, zemin_h=h)
        kutle(dik(-26.5, .1, -2.2, 22.1), 4, h, duvar=D, kenar={0: [None, None, arka, arka], 1: None, 2: [None, p4, p4, p4], 3: [None, yan, None, yan]}, parapet=.35)
        for P in (dik(-1.6, .1, 26.7, 18), dik(-26.5, .1, -2.2, 22.1)):  # eğik turkuaz saçak
            o, i = genislet(P, 1.0), genislet(P, -.05)
            for k in range(4): a, b, c, d = o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]; yuzey([(*a, H - .15), (*b, H - .15), (*c, H + .75), (*d, H + .75)], T); yuzey([(*d, H - .2), (*c, H - .2), (*b, H - .15), (*a, H - .15)], "Beyaz")
        kutu((-15.5, 22.18, .8), (21.9, .14, 1.6), "Beyaz"); kutu((-26.58, 11, .8), (.14, 21.9, 1.6), "Beyaz")
        for i in range(5): x = -26.3 + 6.1 * i if i < 4 else -5.0; kutu((x, 22.2, (H - .2) / 2), (.42, .24, H - .2), D)
        for i in range(8): kutu((5.05 + 3.05 * i, 18.1, (H - .2) / 2), (.36, .24, H - .2), D)
        for y in (1.0, 11.0, 21.6): kutu((-26.6, y, (H - .2) / 2), (.24, .42, H - .2), D)
        pencere(-26.5, 8.6, 1.9, 2.6, 1.3, "serit", 180); pencere(-26.5, 13.8, 1.9, 1.0, 1.6, "dar", 180)
        for i in range(5):  # doğu yarının zemini: garaj kapıları ve parmaklıklı pencereler
            x = 7.3 + i * 4.3
            if i in (1, 2, 4): kutu((x, 18.05, 1.4), (3.2, .1, 2.8), T); [kutu((x, 18.11, .35 + .45 * j), (3.2, .02, .05), "Beyaz", uzak=False) for j in range(6)]
            else: pencere(x, 18, 1.1, 2.4, 1.4, "parmaklik", 90)
        # ortadaki merdiven kulesi
        kutle(dik(-4.6, 14, 4.8, 23.5), 4, h + .35, duvar=D, kenar={0: None, 1: None, 3: None, 2: cephe("izgara", ara=5, en=4.6, boy=2.2, den=.75, say=1)}, parapet=.3, bant=(T, .28, .08), esya=False); HK = 4 * (h + .35)
        o, i = genislet(dik(-4.6, 14, 4.8, 23.5), .7), genislet(dik(-4.6, 14, 4.8, 23.5), -.05)
        for k in range(4): a, b, c, d = o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]; yuzey([(*a, HK - .1), (*b, HK - .1), (*c, HK + .7), (*d, HK + .7)], T); yuzey([(*d, HK - .15), (*c, HK - .15), (*b, HK - .1), (*a, HK - .1)], "Beyaz")
        kapak(dik(-4.6, 14, 4.8, 23.5), HK + .5, ic=0)
        # birinci kat girişi: balkon, saçak, dış merdiven, bayraklar
        plaka(dik(4.85, 18.02, 11.6, 22.6), 3.1, 3.4, "Beyaz", ust="BetonKoyu", kati=True); kolonlar([(11.2, 22.2), (8, 22.2), (5.3, 22.2)], 0, 3.1, .35); pencere(7.6, 18, 3.4, 3.0, 2.5, "camkapi", 90); plaka(dik(4.9, 18.02, 11, 22), 6.35, 6.75, T, ust=T); kolonlar([(10.7, 21.7), (5.3, 21.7)], 3.4, 6.35, .22)
        kutu((7.9, 22.05, 6.55), (5.8, .08, .5), "Beyaz"); yazi("YÖNETSEL VE TEKNİK İŞLER", 7.9, 22.12, 6.55, .26, yon=90)
        kol((23.6, 20.6), (17.6, 20.6), 2.4, 0, 3.4, basamak=20); korkuluk([(11.6, 21.8), (17.6, 21.8)], 3.4, 1.0, T, cubuk=True); plaka(dik(11.6, 19.4, 17.6, 21.8), 3.1, 3.4, "Beyaz", ust="BetonKoyu", kati=True); kolonlar([(14.4, 21.5), (17.3, 21.5)], 0, 3.1, .3)
        for y in (19.4, 21.8): cubuk((17.6, y, 4.4), (23.6, y, 1.0), .05, T); [direk(17.6 + 1.5 * j, y, 4.4 - .85 * j, T, .025, 3.3 - .85 * j) for j in range(5)]
        korkuluk([(11.6, 22.6), (4.9, 22.6)], 3.4, 1.0, T, cubuk=True)
        for i, t in enumerate(("TC", "KKTC", "DAU")): bayrak(5.6 + 2.1 * i, 22.9, 9.4, t, yon=20)
        merdiven(-28.4, 19.6, 3, 7, 180, renk="Beton"); plaka(dik(-28.4, 18, -26.5, 21.2), 0, 1.05, "Beton", kati=True); pencere(-26.5, 19.6, 1.05, 1.6, 2.2, "camkapi", 180)
        # arkadaki yüksek salon
        ust = cephe("serit", ara=5.4, en=4.2, boy=1.0, den=5.0, nervur=(.5, .22, D), denizlik=False, perde=0)
        kutle(dik(-26.5, -40.1, 26.7, .05), 1, 7.2, duvar=D, kenar={0: ust, 1: ust, 2: None, 3: ust}, cati=None, parapet=0, bant=None, esya=False); besik([(26.7, -40.1), (26.7, .05), (-26.5, .05), (-26.5, -40.1)], 7.2, 2.6, "Trapez", .35, D, "BeyazKirli")
        for x in (-13, 10): pencere(x, -40.1, 0, 4, 4, "koyu", 270); kutu((x, -40.18, 2), (3.8, .08, 3.9), "GriAcik")
        for x in (-18, -9, 0, 9, 18): silindir(x, -20 if x else -12, 7.4 + 2.6 * (1 - abs(x) / 26.6) - .3, 8.6 + 2.6 * (1 - abs(x) / 26.6), .45, "Metal", n=10, uzak=False)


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
    with yerel(468.8, -369.5, 30.11):
        D = "Tugla"; gen = cephe("ikili", ara=3.6, en=1.8, boy=1.5, den=.95, sove=(.08, .04, "Beton"))
        kutle(dik(-16.5, -9.4, 16.5, 9.4), 1, 3.3, duvar=D, cephe=None, kenar={0: gen, 3: gen}, parapet=0, esya=False); kutle(dik(-15.4, -13.6, -11.6, -9.4), 1, 3.0, duvar=D, cephe=None, kenar={0: cephe("camkapi", en=2.2, boy=2.4, den=.1, say=1, denizlik=False)}, cati=None, parapet=0, esya=False)
        tek_cati(-15.4, -13.6, -11.6, -9.42, 270, 3.0, 3.9); tek_cati(-16.5, -9.4, -10.9, 9.4, 180, 3.3, 5.3)  # batı kanadı batıya alçalır
        kutu((-6.7, -2.3, 3.9), (8.36, 4.96, 1.2), D); tek_cati(-10.88, .2, -2.5, 9.4, 90, 3.3, 5.9); tek_cati(-10.88, -4.8, -2.5, .18, 270, 4.5, 5.9, sac=.15); tek_cati(-10.88, -9.4, 16.5, -4.82, 270, 3.3, 4.4)
        tek_cati(3.5, 4, 16.5, 9.4, 90, 3.5, 5.7); kutu((10, 6.7, 3.4), (12.98, 5.38, .22), D); tek_cati(7.5, -4.8, 16.5, 3.98, 0, 3.3, 4.9); besik(dik(-1.4, -3.6, 3.0, 5.0), 3.38, 1.1, "Kiremit_Cati", .3, D, "Beton")
        # caddeye bakan doğu yüzü: arma, KOOPBANK yazısı, parmaklıklı iki dar pencere
        yazi("KOOPBANK", 16.54, 6.9, 2.7, .62, "Beyaz", yon=0, aralik=1.1); disk(16.54, 6.9, 3.75, .55, 0, "Beyaz"); disk(16.56, 6.9, 3.75, .42, 0, "Yesil")
        for y in (3.3, -.9, -6.6): pencere(16.5, y, .9, .7, 1.9, "parmaklik", 0, "Beton")
        # otoparka bakan kuzey yüzü: beton hatıl, derin kapılar
        kutu((0, 9.5, 2.95), (33, .22, .3), "Beton"); [pencere(x, 9.4, .05, w, 2.4, t, 90, "Beton") for x, w, t in ((-14, 1.0, "kapi"), (-8.6, 1.1, "kapi"), (-4.6, 1.1, "kapi"), (9.5, 2.6, "camkapi"))]; [pencere(x, 9.4, 1.0, 1.7, 1.4, "ikili", 90, "Beton") for x in (0, 5, 13.6)]
        plaka(dik(7.4, 9.42, 11.6, 11.2), 0, .15, "Beton", kati=True); plaka(dik(-3, -11.6, 9, -9.42), 0, .3, D, kati=True)
        kutu((23.4, -6.2, 2.1), (.3, 1.9, 4.2), "GriKoyu", kati=True)
        for i, t in enumerate(("KOOPBANK", "KAFETERYA", "KIRTASİYE", "MARKET")): [yazi(t, 23.4 + .165 * q, -6.2, 3.7 - .55 * i, .22, "Beyaz", yon=0 if q > 0 else 180, kalin=.01) for q in (1, -1)]


# ================================================================ SABANCI ve DAU1 (ikiz kavisli bloklar)
def kavisli(cx, cy, don, C, S, ek=False, yeni=False):
    """yeni: DAÜ 1'in 2024'te bembeyaz yenilenip İletişim Fakültesi olmuş hali."""
    with yerel(cx, cy, don):  # iç bükey yüz (kenar 4,5,6) yola bakar
        P = [(13.4, -8.8), (9.6, 5.2), (1.1, 17.4), (-10.3, 29), (-20, 19.3), (-7.3, 6.5), (-.1, -8.7), (-.1, -30.1), (13.4, -30.1)]; Q = P[:4] + [(-18.6, 20.7), (-5.6, 7.7), (1.9, -8.2), (1.9, -30.1), (13.4, -30.1)]
        g = 3.6; h = 3.05; n = {0: 4, 1: 4, 2: 5, 4: 5, 6: 6, 8: 6}; H = g + 3 * h
        w = lambda k, **a: cephe("ikili", ara=3.25, en=1.9, boy=1.5, den=.95, say=n[k], **a); dk = cephe("vitrin", ara=3.6, en=3.1, boy=2.6, den=.25, denizlik=False)
        kutle(Q, 1, g, kenar={0: w(0), 1: w(1), 2: w(2), 3: None, 4: dk, 5: None if yeni else dk, 6: w(6) if yeni else dk, 7: None, 8: w(8)}, cati=None, parapet=0, esya=False)
        kutle(P, 3, h, taban=g, tavan=True, kenar={**{k: w(k) for k in n}, 3: None, 5: None if yeni else cephe("serit", ara=5.4, en=4.6, boy=1.55, den=1.15, say=3, denizlik=False), 7: cephe("kucuk", ara=4, en=.8, boy=.8, den=1.4, say=2)}, parapet=.9)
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


@bina("SABANCI")
def sabanci(): kavisli(154.3, -616.4, 9.85, "MaviAcik", "MaviAcik")


@bina("DAU1")
def dau1(): kavisli(217.3, -669.7, 6.05, "Beyaz", "Beyaz", ek=True, yeni=True)


def al_duvar(P, h=.72, boru=False, renk="Beyaz"):
    """Kaldırımın arkasındaki alçak duvar; boru: üstünde tek sıra demir."""
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        with yerel(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
            kutu((L / 2, 0, h / 2), (L + .12, .26, h), renk, kati=True); kutu((L / 2, 0, h + .02), (L + .16, .34, .06), "BeyazKirli" if renk == "Beyaz" else "Beton")
            if boru: n = max(1, round(L / 2.6)); [kutu((L * (i + .5) / n, 0, h + .2), (.05, .05, .36), "Metal", uzak=False) for i in range(n)]; kutu((L / 2, 0, h + .38), (L, .05, .05), "Metal")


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
    with yerel(212.5, -633, -41.9): kutle(dik(-3.6, -2, 3.6, 2), 1, 2.7, cephe=None, kenar={}, parapet=.12, esya=False); kutu((1.6, 2.02, 1.15), (2.2, .06, 2.1), "GriKoyu"); [kutu((1.6, 2.06, .3 + .24 * i), (2.1, .03, .05), "Gri", uzak=False) for i in range(8)]


# ================================================================ Karakol yolundaki üç adsız yurt bloku
def ucyurt(cx, cy, don, kat, C, dukkan, bag=None):
    with yerel(cx, cy, don):  # +y yola bakar
        g, h = 4.4, 3.0; H = g + kat * h; cam = cephe("vitrin", ara=3.9, en=3.3, boy=3.0, den=.3, denizlik=False); yan = cephe("ikili", ara=5.2, en=1.7, boy=1.4, den=1.0)
        on = cephe("ikili", ara=4.05, en=1.5, boy=1.5, den=.95, say=4)
        kutle(dik(-8.1, -8.5, 8.1, 8.5), kat + 1, h, zemin_h=g, kenar={0: yan, 1: [cam] + [yan] * kat, 2: [cam] + [on] * kat, 3: [cam] + [yan] * kat}, parapet=1.0)
        for k in range(kat):  # ortada üst üste balkonlar, gri mavi bantlı
            z = g + k * h; plaka(dik(-3.6, 8.52, 3.6, 9.9), z - .2, z, "Beyaz"); kutu((0, 9.86, z + .42), (7.2, .1, 1.2), C); [kutu((q * 3.56, 9.2, z + .42), (.1, 1.3, 1.2), C) for q in (-1, 1)]; [pencere(q * 1.75, 8.5, z + .02, 1.5, 2.2, "balkon", 90) for q in (-1, 1)]; klima(3.05 if k % 2 else -3.05, 8.5, z + 1.9, 90)
        kutu((0, 9.2, H + .1), (7.2, 1.4, .25), "Beyaz"); plaka(dik(-8.2, 8.5, 8.2, 10.4), g - .75, g - .45, "Beyaz")
        for i, (t, c) in enumerate(dukkan): x = -8.1 + 16.2 * (i + .5) / len(dukkan); kutu((x, 10.46, g - .15), (16.2 / len(dukkan) - .3, .12, .8), c); yazi(t, x, 10.53, g - .15, .42, "Beyaz" if c not in ("Beyaz", "SariAcik") else "Antrasit", yon=90)
        kutle(dik(-2.6, -4, 2.6, 1.5), 1, 2.5, taban=H, cephe=None, parapet=.25, esya=False)
        for i in range(5):  # güneş enerjili su ısıtıcılar
            x, y = -6 + 3 * i, 4.6 if i % 2 else -6.2; kutu((x, y, H + .75), (1.5, .08, 1.7), "Lacivert", egim=-48, uzak=False); silindir(x, y + .75, H + 1.0, H + 1.05, .02, "Metal", n=4, uzak=False); kutu((x, y + .72, H + 1.55), (1.6, .5, .5), "BeyazKirli", uzak=False)
        if bag: bag()


@bina("YURTK1")
def yurtk1():
    def bag():  # batısındaki alçak beyaz yapı, teraslı
        kutle(dik(-23.5, -6.5, -8.15, 6.5), 1, 4.2, cephe=cephe("vitrin", ara=3.8, en=3.2, boy=2.8, den=.35, denizlik=False), kenar={0: None, 1: None}, parapet=.3, esya=False); korkuluk([(-23.3, -6.3), (-23.3, 6.3), (-8.3, 6.3)], 4.5, .9, "Beyaz"); kutu((-15.8, 6.62, 3.75), (7, .12, .75), "Yesil"); yazi("KAFETERYA", -15.8, 6.7, 3.75, .45, "Beyaz", yon=90)
        for i, c in enumerate(("Kirmizi", "Turuncu", "SariAcik", "Yesil", "Mavi")): kutu((-15.8, 7.0 + .36 * (4 - i), .08 * (i + 1)), (9, .36, .16 * (i + 1)), c)
    ucyurt(-55.1, -479.4, -5.92, 6, "Gri", [("MARKET", "Yesil"), ("KIRTASİYE", "Mavi")], bag)


@bina("YURTK2")
def yurtk2():
    def bag():
        kutle(dik(-15.6, -6, -8.15, 6.2), 1, 4.0, cephe=None, kenar={2: cephe("vitrin", ara=3.4, en=3.0, boy=2.7, den=.3, denizlik=False)}, parapet=.4, esya=False); kutu((-11.9, 6.32, 3.6), (7.2, .14, .9), "Antrasit"); yazi("EĞLENCE MERKEZİ", -11.9, 6.41, 3.6, .46, "Kirmizi", yon=90)
    ucyurt(-30.3, -484.8, -10.83, 7, "Gri", [("BERBER", "Bordo"), ("KAFE", "KahveKoyu"), ("MARKET", "Kirmizi")], bag)


@bina("YURTK3")
def yurtk3():
    def bag(): kutle(dik(-12.1, -5.5, -8.15, 5.4), 1, 4.0, cephe=None, kenar={2: cephe("vitrin", ara=3.4, en=2.8, boy=2.7, den=.3, say=1, denizlik=False)}, parapet=.4, esya=False)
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
    for x, y, r, h in ((312.4, -606, 4.45, 3.4), (308, -618.6, 4.45, 3.4), (296.2, -621.5, 4.45, 3.4), (310.1, -632.8, 5.4, 3.8)):
        silindir(x, y, 0, h, r, "Beyaz", n=24, kati=True); silindir(x, y, h, h + .55, r + .12, "Beyaz", n=24, r2=.3); silindir(x, y, h - .28, h - .04, r + .1, "GriAcik", n=24); silindir(x, y, 0, .35, r + .25, "Beton", n=24); silindir(x, y, h + .5, h + .95, .35, "Metal", n=8)
        for q in (-.22, .22): kutu((x + q, y + r + .16, h / 2 + .3), (.05, .05, h + .6), "Metal", uzak=False)
        for i in range(9): kutu((x, y + r + .16, .4 + .38 * i), (.44, .04, .04), "Metal", uzak=False)
        kutu((x - r - .5, y, .5), (1.2, .22, .22), "Mavi"); silindir(x - r - 1.0, y, 0, .85, .14, "Mavi", n=8)
    with yerel(310.7, -643, 15.26):
        kutle(dik(-2, -3.15, 2, 3.15), 1, 2.9, cephe=cephe("ikili", ara=3, en=1.1, boy=1.1, den=1.1, say=1), kenar={2: None, 1: None}, parapet=.2, esya=False); pencere(2, 0, .05, 2.8, 2.3, "camkapi", 0); sacak(dik(1.9, -2.6, 3.6, 2.6), 2.6, .14); kolonlar([(3.4, -2.4), (3.4, 2.4)], 0, 2.6, .14); plaka(dik(2, -2.6, 3.7, 2.6), 0, .12, "Beton", kati=True)


# ================================================================ NOVELDORM
def ccw(P): return P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]


def balkonlu(a, b, kot, h, der, n, bant=2):
    """Novel'in cephesi: kesintisiz beyaz döşemeler, cam korkuluk, odalar arası koyu perde ve kat kat zikzak yapan delikli bantlar."""
    L = math.dist(a, b); q = yonu(a, b); ub = [(0, z, z + kot[i + 1] - z if i + 1 < len(kot) else h) for i, z in enumerate(kot)]
    with yerel(*ara_nokta(a, b, .5), q):
        for i, z in enumerate(kot): kutu((der / 2, 0, z - .02), (der, L, .42), "Beyaz"); korkuluk([(der - .06, -L / 2), (der - .06, L / 2)], z + .19, .85, "GriAcik", ara=3.4, cam=True)
        zs = list(kot) + [h]; s = L / n
        for i, (z0, z1) in enumerate(zip(zs, zs[1:])):
            for j in range(n + 1):
                y = -L / 2 + s * j; y = min(max(y, -L / 2 + .7), L / 2 - .7)
                if bant and j % bant == 0 and 0 < j < n:
                    e = .28 if i % 2 else -.28; f = lambda y0, y1, x: [(x, y0 - e, z0 + .1), (x, y1 - e, z0 + .1), (x, y1 + e, z1 - .1), (x, y0 + e, z1 - .1)]
                    kalin(f(y - .5, y + .5, der + .12), (-.25, 0, 0), "Antrasit"); kalin(f(y + .5, y + .78, der + .16), (-der - .1, 0, 0), "Beyaz")
                    for m in range(5): t = (m + .5) / 5; yy = y + e * (2 * t - 1); [kutu((der + .135, yy + o, z0 + .1 + (z1 - z0 - .2) * t + w), (.03, .16, .2), "Gri", uzak=False) for o, w in ((-.24, .1), (.2, -.12))]
                elif 0 < j < n: kutu((der * .45, y, (z0 + z1) / 2), (der * .9, .1, z1 - z0 - .4), "Antrasit", uzak=False)


@bina("NOVELDORM")
def noveldorm():
    with yerel(561.1, -505, 28.82):  # +x cadde (doğu), kuzey ucu yuvarlak köşe
        P = [(-13.7, -7.4), (-2.5, -7.4), (-2.4, -42.1), (11.4, -42.1), (11.4, 6.5), (-13.7, 6.5)]; Y = [tuple((1 - t) ** 2 * np.array((8.8, 6.3)) + 2 * t * (1 - t) * np.array((8, 25)) + t * t * np.array((-13.7, 24.4))) for t in np.linspace(0, 1, 13)]   # Y: kuzey ucundaki yuvarlak cam cephe
        Q = [(-13.7, -7.4), (-2.5, -7.4), (-2.4, -42.1), (9.8, -42.1), (9.8, 5.2), (6.8, 5.6), (2.8, 16.8), (0, 19.2), (-3.8, 21.4), (-13.7, 22.4)]
        g, m, h = 4.0, 3.2, 3.05; B = g + m; H = B + 4 * h
        dk = cephe("vitrin", ara=4.1, en=3.7, boy=3.2, den=.2, denizlik=False); asma = cephe("camduvar", ara=4.1, en=3.7, boy=2.3, den=.45, denizlik=False); sade = cephe("ikili", ara=4, en=1.6, boy=1.4, den=1)
        kutle(Q, 2, m, zemin_h=g, kenar={0: sade, 1: sade, 2: None, **{i: [dk, asma] for i in range(3, 9)}, 9: sade, **{i: [cephe("vitrin", ara=3.3, en=2.9, boy=3.2, den=.2, denizlik=False), cephe("camduvar", ara=3.3, en=2.9, boy=2.3, den=.45, denizlik=False)] for i in range(5, 9)}}, cati=None, parapet=0, esya=False)
        kp = lambda n: cephe("balkon", ara=3, en=1.75, boy=2.25, den=.2, say=n, denizlik=False, perde=0); ar = cephe("ikili", ara=3.5, en=1.7, boy=1.5, den=.95); O = "NovelKahve"
        kutle(P, 4, h, taban=B, tavan=True, esya=False, duvar=O, kenar={0: None, 1: kp(10), 2: None, 3: kp(14), 4: None, 5: None}, parapet=1.0, bant=("GriKoyu", .95, .3))
        ust = [B + k * h for k in range(4)]
        balkonlu(P[1], P[2], [g] + ust, H - .1, 1.35, 10); balkonlu(P[3], P[4], ust, H - .1, 1.25, 14)
        balkonlu((-9.2, -7.4), (-3.9, -7.4), [g] + ust, H - .1, 1.35, 2, 0); [pencere(x, -7.4, z + .2, 1.75, 2.25, "balkon", 270) for x in (-7.9, -5.2) for z in [g] + ust]
        for i, z in enumerate(ust): kutu((-9.3, -8.1, z + .55), (1.0, 1.45, 1.5), "Beyaz") if i % 2 else None  # köşedeki beyaz kutular
        for x, y in zip(P[3:4] + Y, P[4:5] + Y[1:]):
            if x != Y[0] or y == Y[1]: kutu((*ara_nokta(x, y, .5), g + .1), (3.3, math.dist(x, y) + .5, .16), "Antrasit", don=yonu(x, y))
        for z in ust: kutu((4.5, -42.2, z), (13.8, .3, .4), "Beyaz")
        kolonlar([(11.0, -41.6 + 5.9 * i) for i in range(9)], 0, B - .2, .5, "Antrasit"); kolonlar([(7.6, 6.2), (3.6, 17.6), (.8, 20.1), (-3.5, 22.5), (-8.5, 23.0), (-13.3, 23.4)], 0, B - .2, .5, "Antrasit")
        for y, t, c in ((-26, "KAFETERYA", "KahveKoyu"), (-3, "KIRTASİYE", "Mavi")): kutu((13.12, y, g + .1), (.12, 6, .85), c); yazi(t, 13.2, y, g + .1, .45, "Beyaz", yon=0)
        # batıdaki koyu gri kule, kuzeybatıdaki beyaz delikli perde
        kutle(dik(-14.3, -8.0, -9.2, -1.0), 1, H + 2.6, duvar="GriKoyu", cephe=None, parapet=.3, esya=False); [pencere(-11.7, -8.0, g + 1 + k * 3.1, 1.3, 2.0, "koyu", 270, None) for k in range(5)]
        kutu((-13.95, 4.6, (g + H + .8) / 2), (.22, 11, H + .8 - g), "Beyaz")
        for i in range(8):
            for k in range(12): kutu((-14.07, 0 + 1.3 * i + (.35 if k % 2 else 0), g + .7 + 1.3 * k), (.05, .42, .6), "GriKoyu", uzak=False)
        # yuvarlak uçtaki koyu cam giydirme, üstünde boydan boya dikey tabela, iki yanında beyaz kanat
        gc = Y + [(-13.7, 6.5)]; gh = (H + 1.6 - B + .15) / 5; cam = lambda n, L: cephe("petrol", ara=(L - .1) / n, en=(L - .1) / n - .05, boy=gh - .05, den=.02, bos=.01, gir=.02, denizlik=False, say=n)
        kutle(gc, 5, gh, taban=B - .15, tavan=True, duvar="Antrasit", esya=False, cephe=None, kenar={**{i: cam(1 if math.dist(Y[i], Y[i + 1]) < 1.9 else 2, math.dist(Y[i], Y[i + 1])) for i in range(12)}, 12: cam(9, 17.9)}, parapet=.25)
        for (x, y), q in ((Y[0], yonu(Y[0], Y[1])), (Y[12], yonu(Y[11], Y[12]))): kutu((x, y, (B + H + 1.9) / 2), (.9, .5, H + 1.9 - B + .5), "Beyaz", don=q)
        with yerel(*ara_nokta(Y[5], Y[6], .5), yonu(Y[5], Y[6])):
            kutu((.12, 0, (B + H + 2.3) / 2 - .1), (.4, 1.45, H + 2.3 - B + .2), "GriOrta"); [kutu((.34, s_ * .7, (B + H + 2.3) / 2 - .1), (.06, .07, H + 2.3 - B + .2), "Beyaz") for s_ in (-1, 1)]; [kutu((.35, 0, H + 1.55 + .16 * i), (.05, 1.0 - .14 * i, .07), "Beyaz", uzak=False) for i in range(4)]
            for i, c in enumerate("NOVEL CENTRE POINT"): c != " " and yazi(c, .33, 0, H + 1.15 - .72 * i, .56, "Beyaz", yon=0, kalin=.05)
        kutle(dik(8.8, 29.2, 11.2, 31.6), 1, 2.5, duvar="Yesil", cephe=None, kenar={}, parapet=.15, esya=False); kutu((10, 29.14, 1.25), (1.9, .06, 2.0), "Beyaz"); kutu((10, 31.66, 1.25), (1.9, .06, 2.0), "Beyaz"); yazi("ATM", 10, 31.72, 1.8, .5, "Yesil", yon=90); kutu((10, 31.7, 1.0), (.8, .06, .6), "Siyah", uzak=False)   # köşedeki bankamatik
        # güney ucundaki çelik yangın merdiveni
        for k in range(5):
            z0, dz = (0, B / 2) if k == 0 else (B + (k - 1) * h, h / 2)
            kol((8.2, -43.1), (3.6, -43.1), 1.0, z0, z0 + dz, "Metal"); kutu((2.9, -43.7, z0 + dz - .08), (1.4, 2.4, .14), "Metal", kati=True); kol((3.6, -44.3), (8.2, -44.3), 1.0, z0 + dz, z0 + 2 * dz, "Metal"); kutu((8.9, -43.7, z0 + 2 * dz - .08), (1.4, 2.4, .14), "Metal", kati=True)
            pencere(8.9, -42.1, z0 + 2 * dz, 1.0, 2.1, "kapi", 270); cubuk((8.2, -44.85, z0 + 2 * dz + 1), (3.6, -44.85, z0 + dz + 1), .03, "Antrasit")
        kolonlar([(2.3, -44.8), (9.5, -44.8), (2.3, -42.5), (9.5, -42.5)], 0, H + .2, .14, "Antrasit")
        for i in range(7):  # çatıdaki güneş panelleri
            for x in (.8, 4.6): kutu((x, -38 + 4.6 * i, H + .85), (3.4, 2.2, .07), "Lacivert", egim=22, uzak=False)
        kutle(dik(-8, 6, -2, 11.5), 1, 2.6, taban=H, cephe=None, parapet=.25, esya=False)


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
                if t == "b": pencere(.05, m, z + .03, min(2.3, w - .8), 2.25, "balkon", 0); kutu((d0 - .07, m, z + .47), (.05, w - .16, .94), "GriAcik", uzak=False)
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
        for f in range(7): z = B + f * h + .95; pencere(-18.1, -.72, z, 1.5, 1.6, "ikili", 90); pencere(-14.6, -22.6, z + .3, 1.0, .9, "kucuk", 270, "Antrasit"); pencere(26.3, 21.3, z + .2, 1.1, 1.0, "kucuk", 0, "Antrasit"); pencere(9.4, 32.18, z + .2, 1.1, 1.0, "kucuk", 90, "Antrasit"); pencere(7.6, 17.4, z, 1.7, 1.5, "ikili", 270)
        # camlı silindir, delikli iki taş şerit, üstte gri bant
        Y = yay(cx, cy, r, 92, 181, 14); IC = yay(3.8, 5.7, 10.6, 214, 86, 12); G = ccw(Y + [(-16.8, -3.5), (-9, -3.5)] + IC + [(4.5, 17.6)]); kutle(G, 7, h, taban=B, cephe=None, kenar={}, parapet=1.4, esya=False)
        camcephe(yay(cx, cy, r + .06, 92, 181, 14), B + .1, H + .3, "koyu", 2.2, h); plaka(halka(cx, cy, r - .1, r + .4, 92, 181, 14), H + .3, H + 1.65, "Gri")
        for a in (110, 159.5):
            p, q = nok(a, .3), nok(a, .92); z0, z1 = B, H + 2.3; kutu((*p, (z0 + z1) / 2), (1.2, 3.4, z1 - z0), "BeyazKirli", don=a)
            with yerel(*q, a): delikler([(.02, -1.3 + .65 * i + (.3 if j % 2 else 0), z0 + .6 + .72 * j) for i in range(4) for j in range(33)], .24, .28, "GriKoyu"); [kutu((-.6, s * 1.76, (z0 + z1) / 2), (1.5, .14, z1 - z0 + .1), "Beyaz") for s in (-1, 1)]
        # caddeye bakan içbükey mavi cam, iki koyu dilme, delikli taş kule ve dikey ad (2021-2026 fotoğrafları)
        ic_ = yay(3.8, 5.7, 10.54, 86, 214, 12); [camcephe(ic_, B + f * h + .55, B + (f + 1) * h - .25, "koyu", 2.0, 9) for f in range(7)]
        for f in range(8): plaka(yay(3.8, 5.7, 10.62, 86, 214, 12) + yay(3.8, 5.7, 10.36, 214, 86, 12), B + f * h - .25, B + f * h + .55, "MaviAcik")
        kutu((-5.2, -.9, (B + H + 2.2) / 2 + 2), (2.4, 1.5, H + 2.2 - B + .1), "Lacivert", don=-40); kutu((6.6, 15.4, (B + H + 2.6) / 2 + 2), (2.6, 2.8, H + 2.6 - B + .1), "Lacivert"); kutu((10.2, 13.4, (B + H + 2.6) / 2), (3.3, 3.6, H + 2.6 - B), "BeyazKirli")
        with yerel(10.2, 11.58, 270): delikler([(.02, -1.3 + .52 * i + (.26 if j % 2 else 0), B + .6 + .62 * j) for i in range(5) for j in range(38)], .22, .26, "GriKoyu")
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
        c = (17.7, -12.7); D = yay(*c, 17.3, -104, 2, 14); plaka(D + [(33.0, -10.7), (29.6, -14.3), (24, -13.7), (17, -11.7), (13.4, -12.5), (12.8, -15.6), (13.0, -25.8), (13.2, -29.4)], 2 * g - 1.35, 2 * g - .1, "GriKoyu", ust="Pembe", kati=True); korkuluk(D, 2 * g - .1, 1.0, "Antrasit", ara=2.4, cubuk=1, cam=True); [silindir(x, y, 2 * g + .9, 2 * g + 1.12, .11, "SariAcik", n=8, uzak=False) for x, y in D[::2]]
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
        kutle([(-11.19, -18.8), (13.1, -18.8), (13.1, -16.3), (16.8, -16.3), (20.2, -12.9), (20.2, -9.5), (22.9, -9.5), (23.1, 14.4), (6.6, 14.4), (-11.19, -3.4)], 2, h, kenar={0: R("Turuncu"), 1: None, 2: None, 3: None, 4: None, 5: None, 6: R("Yesil"), 7: None, 8: R("Turuncu"), 9: None}, parapet=1.1)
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


@bina("DOGASPOR")
def dogaspor():  # fotoğrafı yok: uydudaki çatı bölünmesine göre
    with yerel(-275.5, -280.6, .48):
        d = cephe("serit", ara=5.4, en=4.2, boy=1.1, den=5.4, nervur=(.45, .25, "Beyaz"), denizlik=False, perde=0); a = cephe("ikili", ara=4.2, en=2.2, boy=1.5)
        kutle([(-6.8, -16), (11.1, -16), (11.1, 14.5), (-6.8, 14.5)], 1, 7.6, kenar={0: None, 1: d, 2: d, 3: d}, cati=None, parapet=0, bant=("Turuncu", .7, .1), esya=False); besik([(11.1, -16), (11.1, 14.5), (-6.8, 14.5), (-6.8, -16)], 7.6, 1.9, "Trapez", .3, "Beyaz")
        kutle([(-6.8, -48.2), (11.1, -48.2), (11.1, -16.02), (-6.8, -16.02)], 2, 3.4, cephe=a, kenar={2: None}, parapet=.7); kutle(dik(-9.6, -2.2, -6.82, 14.5), 1, 3.2, cephe=cephe("kucuk", ara=3.4, den=1.8), kenar={1: None}, parapet=.4, esya=False); kutle(dik(-.2, 14.52, 5.6, 21.2), 1, 3.4, duvar="Turuncu", cephe=a, kenar={0: None, 2: cephe("camkapi", ara=5, en=3.6, boy=2.6, den=.05, say=1, denizlik=False)}, parapet=.6, esya=False); yazi("SPOR SALONU", 2.7, 21.26, 3.35, .5, "Beyaz", yon=90)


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
                if L > 10:  # arka cephe: zemin parmaklıklar, birinci kat dört gözlü pencere, üstte ince şerit
                    for j in range(m):
                        t = (j + .5) / m; p = ara_nokta(P0, P1, t); q = min(T(ara_nokta(P0, P1, max(0, t - .06))), T(ara_nokta(P0, P1, min(1, t + .06)))) - 1.4
                        if -9.9 < p[1] < 1.9 and p[0] < -10.5: continue
                        if q > 3.2: pencere(*p, .5 if j % 3 else .05, 2.2, 2.2 if j % 3 else 2.7, "parmaklik" if j % 3 else "koyu", y)
                        if q > 6.0: pencere(*p, 4.3, 2.3, 1.5, "dortlu", y)
                        if q > 8.6: pencere(*p, 7.4, 2.3, .7, "serit", y)
                    for j in range(m + 1): p = ara_nokta(P0, P1, j / m); kutu((*p, (T(p) - 1.3) / 2), (.24, .35, T(p) - 1.3), "BeyazKirli", don=y); p = k(p, -.12); direk(*p, T(p) + 1.1, "GriAcik", .03, T(p))
        a, b = (-11.5, 4.4), (-11, -19.9)
        with yerel(-11.33, -4, yonu((-11.5, 4.4), (-11, -19.9))):  # arka orta giriş
            kutu((.16, 0, 1.95), (.4, 9.2, 3.9), "GriAcik"); [pencere(.37, s * 2.9, .05, 2.3, 3.0, "camkapi", 0) for s in (-1, 1)]; pencere(.37, 0, .05, 2.5, 3.2, "kapi", 0); kutu((.42, 0, 1.6), (.06, 2.2, 3.0), "Bordo"); kutu((1.2, 0, 3.95), (2.6, 9.6, .22), "Beyaz")
            for s in (-1, 0, 1): pencere(0, s * 3.0, 4.6, 2.3, 1.5, "dortlu", 0); pencere(0, s * 3.0, 7.4, 2.3, .7, "serit", 0)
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
        for y in (-20, 8): kutle([(.6, y - 1.7), (5.2, y - 1.7), (5.2, y + 1.7), (.6, y + 1.7)], 1, 3.1, taban=st(7) - .3, cephe=None, kenar={1: cephe("koyu", ara=3, en=1.7, boy=2.3, den=.35, say=1, denizlik=False)}, cati="DuzCati", parapet=.35, esya=False)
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
                f = [(*k2, 0), (*m2, 0), (*m2, hm), (*k2, hk)]; yuzey(f if s > 0 else [f[1], f[0], f[3], f[2]], "Beyaz", True); f = [(*k2, hk - .3), (*m2, hm - .3), b(m), b(k)]; yuzey(f if s > 0 else f[::-1], "BeyazKirli")
                L = math.dist(k2, m2); y = yonu(k2, m2) + (0 if s > 0 else 180)
                for j in range(1, 5): q = j / 4.6; p = ara_nokta(k2, m2, q); z = hk + (hm - hk) * q - .25; kutu((*p, z / 2), (.06, .14, z), "GriAcik", don=y)  # düz beyaz panellerin derzleri
            # sırt boyunca genişleyen koyu cam şerit, köşede yere inen beyaz payanda
            f = [(*P(.02, a), zt + .02), (*kose(a, -1), zk + .02), (*kose(a, 1), zk + .02)]; yuzey(f, "Antrasit", True)
            for q in (.2, .3, .4, .5, .6, .7, .8, .9): r = rk * q; cubuk((*kose(a, -1, r), dz(r) + .05), (*kose(a, 1, r), dz(r) + .05), .05, "GriKoyu")
            for s in (1, -1): cubuk((*P(.3, a), zt + .06), (*kose(a, s), zk + .06), .08, "KahveKoyu"); cubuk((*P(.3, a), zt + .05), (*kose(a, s * .33), zk + .05), .05, "Siyah")
            for s in (1, -1): f = [(*kose(a, s, 17.0), 0), (*kose(a, s, 24.0, .86), 0), (*kose(a, s, rk, 1.0), zk), (*kose(a, s, 17.0), dz(17.0) - .2)]; yuzey(f[::-1] if s > 0 else f, "Beyaz", True)
            yuzey([(*kose(a, -1, 24, .86), 0), (*kose(a, 1, 24, .86), 0), (*kose(a, 1), zk + .01), (*kose(a, -1), zk + .01)], "Beyaz", True)
        K._S["plan"].append(([K._g(P(17.4 if i % 2 else 20.6, 45 * i)) for i in range(8)], [], 0, 14)); silindir(0, 0, zt - .25, zt + .35, .45, "Kahve", n=10); silindir(0, 0, zt + .35, zt + 1.7, .1, "Altin", n=8); silindir(0, 0, zt + .7, zt + 1.05, .3, "Altin", n=10, r2=.1); disk(0, 0, zt + 2.0, .34, 45, "Altin", n=14, r0=.2); disk(0, 0, zt + 2.0, .34, 225, "Altin", n=14, r0=.2)
        with yerel(0, 0, 45):  # kuzey kuzeybatıdaki kapı
            x = 14.9; kutu((x + .5, 0, 2.6), (1.6, 4.6, 5.2), "Beyaz", kati=True); kutu((x + 1.32, 0, 3.95), (.08, 3.4, 1.5), "Kahve"); pencere(x + 1.3, 0, .32, 3.0, 2.8, "kapi", 0); plaka(dik(x + 1.25, -3.2, x + 3.6, 3.2), 0, .3, "BejTas", kati=True); merdiven(x + 3.6, 0, 5, 1, 0, yuk=.15, renk="BejTas")
            for s in (-1, 1): silindir(x + 2.0, s * 2.7, .3, .75, .3, "Beton", n=10)
        with yerel(*ara_nokta(kose(0, 1, 17.3), P(14.9, 45), .62), yonu(kose(0, 1, 17.3), P(14.9, 45))):
            kutu((.42, 0, 2.6), (.1, 5.0, 2.1), "Beyaz")
            for i, t in enumerate(("II. SELİM CAMİİ", "İSLAMİ KÜLTÜR MERKEZİ", "SELIM II MOSQUE", "ISLAMIC CULTURAL CENTER")): yazi(t, .48, 0, 3.3 - .46 * i, .27, "Siyah", yon=0, kalin=.03)
    with yerel(-460.5, 40, 0):  # üçgen kesitli beyaz minare
        h = 30; r = 2.6; Q = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (80, 200, 320)]; Z = (h, h - 4.2, h - 2.6)
        for i in range(3): j = (i + 1) % 3; yuzey([(*Q[i], 0), (*Q[j], 0), (*Q[j], Z[j]), (*Q[i], Z[i])], "Beyaz", True)
        yuzey([(*Q[i], Z[i]) for i in range(3)], "BeyazKirli"); K._S["plan"].append(([K._g(p) for p in Q], [], 0, h)); plaka(cokgen(0, 0, 3.6, 3, 80), 0, .4, "Beyaz", kati=True)
        for i in (0, 2):  # yüzlerdeki dar uzun turuncu üçgen
            j = (i + 1) % 3; y = math.radians(yonu(Q[i], Q[j])); n = (math.cos(y) * .03, math.sin(y) * .03); a, b = ara_nokta(Q[i], Q[j], .3), ara_nokta(Q[i], Q[j], .7); t = ara_nokta(Q[i], Q[j], .5); yuzey([(a[0] + n[0], a[1] + n[1], 3), (b[0] + n[0], b[1] + n[1], 3), (t[0] + n[0], t[1] + n[1], 25)], "Kiremit")
            [kutu((t[0] * 1.08, t[1] * 1.08, z), (.5, .4, .4), "GriAcik", don=math.degrees(y), uzak=False) for z in (22.6,)]
        pencere(*ara_nokta(Q[1], Q[2], .5), .4, 1.0, 2.1, "kapi", yonu(Q[1], Q[2]))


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
    with yerel(-273.1, 110.2, 15.89):
        p = cephe("ikili", ara=3.6, en=1.8, boy=1.5, den=1.0, sove=(.07, .03, "Kahve")); H = 6.5
        kutle(dik(-13, -5.98, 20.4, 11.5), 2, 3.25, cephe=p, kenar={3: None}, cati=None, parapet=0, esya=False); besik([(20.4, 11.5), (-13, 11.5), (-13, -5.98), (20.4, -5.98)], H, 2.1, "Trapez", .45, "Beyaz", "Mavi")
        for y in (-6.44, 11.96): kutu((3.7, y, H - .32), (34.2, .16, .2), "Mavi")
        for x in (-8, 4, 16): kutu((x, 11.62, 3.1), (.1, .1, 6.2), "Mavi", uzak=False)
        kutle(dik(-20.4, -11.5, -13.02, 11.5), 2, 3.4, cephe=p, kenar={1: None}, parapet=.7); kutle(dik(-13, -11.5, 20.4, -6), 1, 3.2, cephe=cephe("ikili", ara=3.6, en=2.0, boy=1.5, den=.9, sove=(.07, .03, "Kahve")), kenar={2: None, 3: None, 1: cephe("kapi", ara=5, en=1.1, boy=2.2, den=.05, say=1, denizlik=False)}, parapet=.25, esya=False); korkuluk([(-12.8, -11.3), (20.2, -11.3), (20.2, -6.2)], 3.45, .95, "Mavi")
        pencere(20.42, 3, .05, 3.4, 3.2, "koyu", 0); kutu((20.5, 3, 1.65), (.08, 3.2, 3.1), "Mavi"); [kutu((20.55, 3, .4 + .45 * i), (.03, 3.2, .05), "Beyaz", uzak=False) for i in range(6)]; kutu((20.5, 2.76, 7.05), (.1, 7.4, .7), "BeyazKirli"); yazi("TEKNİK İŞLER MÜDÜRLÜĞÜ", 20.56, 2.76, 7.05, .42, "Lacivert", yon=0); sacak(dik(20.4, .4, 22.2, 5.6), 3.55, .14); [klima(x, 11.5, 4.0, 90) for x in (-11.4, 1.2, 8.4)]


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
        kutu((3.7, -2.9, .5), (.45, 1.7, .06), "MaviOkul"); kutu((3.5, -2.9, .8), (.06, 1.7, .4), "MaviOkul"); [kutu((3.7, -2.9 + s * .7, .3), (.4, .06, .4), "Metal", uzak=False) for s in (-1, 1)]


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
            for m in (.06, .24): u0, u1, w0, w1 = x0 + m, x0 + dx - m, z0 + m, z0 + dz - m; cubuk((*f(u0), w0), (*f(u1), w0), .022, renk); cubuk((*f(u0), w1), (*f(u1), w1), .022, renk); [kutu((*f(u), (w0 + w1) / 2), (.044, .044, w1 - w0), renk, don=yonu(a, b) - 90, uzak=False) for u in (u0, u1)]
    with yerel(*ara_nokta(a, b, .5), yonu(a, b) - 90): carpisma_kutu((0, 0, h / 2), (L, .12, h))


def bariyer(x, y, yon, L, aci=72, renk="Mavi"):
    """Kalkık duran bariyer: mavi kutu, beyaz mavi kol. yon: kolun uzandığı taraf. Kol açık durur ki araçla geçilebilsin."""
    with yerel(x, y, yon):
        kutu((0, 0, .55), (.38, .32, 1.1), renk, kati=True); kutu((0, 0, 1.13), (.42, .36, .06), "Beyaz"); c, d = math.cos(math.radians(aci)), math.sin(math.radians(aci)); n = max(4, round(L / .9))
        for i in range(-1, n): u, w = L * i / n, L * (i + 1) / n; w = 0 if i < 0 else w; u = -.5 if i < 0 else u; cubuk((u * c, .22, .95 + u * d), (w * c, .22, .95 + w * d), .05, renk if i % 2 else "Beyaz")


def kulube(x, y, don, a=1.3, b=1.1, h=2.5, bant="Mavi", yazi_="GÜVENLİK"):
    """Beyaz camlı güvenlik kulübesi, mavi tabela bantlı."""
    with yerel(x, y, don):
        kutle(dik(-a, -b, a, b), 1, h, cephe=None, parapet=.1, bant=None, esya=False); plaka(dik(-a - .25, -b - .25, a + .25, b + .25), h, h + .42, bant, ust="DuzCati"); plaka(dik(-a - .35, -b - .35, a + .35, b + .35), 0, .12, "Beton")
        for q, e, n in ((0, b, a), (90, a, b), (180, b, a), (270, a, b)): c, d = round(math.cos(math.radians(q))), round(math.sin(math.radians(q))); pencere(c * n, d * n, .95 if q != 180 else .14, 2 * e - .45 if q != 180 else .9, 1.35 if q != 180 else 2.15, "ikili" if q != 180 else "kapi", q)
        for s in (1, -1): yazi(yazi_, 0, s * (b + .26), h + .21, .24, "Beyaz", yon=90 * s, kalin=.015)
        yazi(yazi_, a + .26, 0, h + .21, .24, "Beyaz", yon=0, kalin=.015)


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
        for i, t in enumerate(("KKTC", "DAU", "TC")): kutu((-14.2, .9 + 1.6 * i, .2), (.7, .7, .4), "Beton"); bayrak(-14.2, .9 + 1.6 * i, 10.5, t, yon=200)
        bariyer(-2.6, .15, 270, 7.0); bariyer(-2.6, 4.65, 90, 6.4)
        # kuzey duvarının ucundan dışarı süren alçak duvar ve parmaklık
        cit([(1.3, 15.2), (6.0, 16.6), (10.8, 21.6)])


def tasit_kapi(x, y, don, w, taraf=1, kanat=True, kx=None, ky=.0):
    """Sade araç kapısı: açık duran demir kanatlar, kulübe, kalkık bariyer. +x kapı çizgisi, +y içeri. w: yarım açıklık."""
    with yerel(x, y, don):
        for s in (-1, 1): baba(s * (w + .35), 0)
        if kanat: [demir((s * (w + .35), .35), (s * (w + .6), .35 + w * .92)) for s in (-1, 1)]
        k = taraf * (w + 2.2) if kx is None else kx; kulube(k, -1.6 + ky, 0 if taraf < 0 else 180); [bariyer(q * (w + .3), -1.7 + ky, 180 if q > 0 else 0, min(5.8, 2 * w - .3)) for q in ((taraf, -taraf) if w > 5 else (taraf,))]
        a, b = -taraf * (w + .6), -taraf * (w + 4.4); cit([(min(a, b), 0), (max(a, b), 0)])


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
        for s in (-1, 1): baba(0, s * 1.35, 2.3)
        demir((-.2, 1.1), (-1.9, 1.25), 1.9, "Beyaz", False); kutu((0, 0, 2.62), (.14, 3.3, .42), "Mavi"); [yazi("DOĞU AKDENİZ ÜNİVERSİTESİ", s * .075, 0, 2.62, .17, "Beyaz", yon=0 if s > 0 else 180, kalin=.01) for s in (1, -1)]


@bina("KAPILAR6")
def yaya1(): yaya_kapi(279.5, -38.0, 37)


@bina("KAPILAR7")
def yaya2(): yaya_kapi(329.7, -114.8, 10)


@bina("KAPILAR8")
def yaya3(): yaya_kapi(418.1, -251.2, 35)


@bina("KAPILAR9")
def yaya4(): yaya_kapi(446.8, -292.2, -7)
