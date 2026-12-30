"""KAOS-9 tabancası: horozlu, alaşım gövdeli, 9 mm. Ölçüler mm, Unity ekseni. Çalıştırma uret.py üzerinden."""
import math
from ortak import *
import sahne

KARELER = sahne.KARELER_TABANCA
EGIM = .172        # kabza ekseninin yatıklığı: z = EGIM * (y + 30) + ...


def yatik(z, y, L, h, r=1.0, s=.577):
    k = h * s / 2; return [(z - L / 2 - k, y - h / 2, r), (z + L / 2 - k, y - h / 2, r), (z + L / 2 + k, y + h / 2, r), (z - L / 2 + k, y + h / 2, r)]


def surgu(S):
    M = "Grafit"; S.parca("Tabanca_Surgu", (0, 17.0, 0)); P = "Tabanca_Surgu"
    g = uzat(ayna([(12.5, 2.8), (13.3, 3.8), (13.3, 21.6), (9.6, 31.8, 2.2)]), "xy", -58, 134, M, (.9, .8), (1.8, 1.5), n=6)
    # Alt yan boydan boya hafif basamak, burun yatık incelir
    for s in (-1, 1):
        cikar(g, uzat([(60, 2.0), (140, 2.0), (140, 10.6), (66.8, 10.6, 1.5)], "zy", s * 20, s * 11.7, M), uzat([(-60, 1.0), (61, 1.0), (64.6, 7.2, 1), (-60, 7.2)], "zy", s * 20, s * 12.75, M),
              *[uzat(yatik(z, 18.6, 7.0, 8.4, 1.4), "zy", s * 20, s * 6.0, M) for z in (67.5, 80.0)],
              *[uzat(yatik(-48.5 + i * 4.7, 14.0, 1.9, 13.2, .8), "zy", s * 20, s * 12.35, M) for i in range(7)], *[uzat(yatik(97 + i * 4.7, 16.2, 1.9, 8.6, .8), "zy", s * 20, s * 12.35, M) for i in range(6)])
    # Kovan penceresi: üstte ve sağda açık
    cikar(g, uzat([(12, 18.6, 1.5), (50, 18.6, 1.5), (50, 50), (12, 50)], "zy", -8.6, 30, M),
          torna([(4, 8.1), (60, 8.1), (60, 7.6), (140, 7.45)], M, 32, (0, 17)), kutu((0, 5, 40), (17.2, 9, 178), M), kutu((1.2, 14.5, 32), (20.2, 21, 44), M),
          uzat([(-3.9, 0), (3.9, 0), (3.9, 24, 1.5), (-3.9, 24, 1.5)], "xy", -70, -49.5, M))
    # Tepede parlama kesen üç boyuna oluk, ağızda iç pah
    cikar(g, *[kutu((x, 31.9, 78), (1.0, 1.0, 66), M, 0, .3, "xy") for x in (-4.4, -2.2, 0, 2.2, 4.4)], torna([(132.6, 7.3), (134.2, 8.8), (136, 8.8)], M, 32, (0, 17)))
    # Gez ve arpacık yuvaları
    cikar(g, uzat([(-55, 30.4), (-41, 30.4), (-41, 40), (-55, 40)], "zy", -20, 20, M), uzat([(118.4, 30.6), (126.6, 30.6), (126.6, 40), (118.4, 40)], "zy", -2.2, 2.2, M))
    S.ekle(P, g, ad="surgu")
    # İğne plakası, tırnak, tırnak pimi, dolu göstergesi
    S.ekle(P, uzat([(-5.6, 24.4, 1), (5.6, 24.4, 1), (5.6, 29.6, 1), (-5.6, 29.6, 1)], "xy", -58.7, -57.0, M, (.4, .4), 0), ad="plaka")
    S.ekle(P, uzat([(-14, 16.6, .8), (11.4, 16.6, .8), (11.4, 20.8, .6), (-14, 20.8, .8)], "zy", 11.0, 13.75, "Celik", 0, (.5, .5)), ad="tirnak")
    S.ekle(P, yay_pim((5.4, 31.8, -14), (0, 1, 0), 1.15, .12), ad="tirnakpim")
    # Gez: çentikli blok, yatık ön yüz; noktalar gömme
    r = uzat([(-54.6, 30.5), (-41.4, 30.5), (-41.4, 32.4, .5), (-48.6, 38.0, .8), (-53.4, 38.0, .8), (-54.6, 36.6, .6)], "zy", -10.4, 10.4, M, .8)
    cikar(r, kutu((0, 37.4, -48), (3.5, 5.0, 30), M, 0, .4, "xy"), *[boru((x, 34.6, -60), (x, 34.6, -54.0), 1.25, "Karanlik", 16) for x in (-5.6, 5.6)])
    S.ekle(P, r, ad="gez"); [S.ekle(P, boru((x, 34.6, -53.9), (x, 34.6, -54.35), .95, "Fosfor", 14), ad=f"gn{x}") for x in (-5.6, 5.6)]; S.ekle(P, vida((10.2, 34.0, -47.6), (1, 0, 0), 1.6, "Celik", .35, "alti", 14), ad="gezvida")
    a = uzat([(118.6, 30.8), (126.4, 30.8), (126.4, 33.0, .8), (122.6, 37.8, .6), (120.2, 37.8, .4), (118.9, 34.0)], "zy", -1.75, 1.75, M, .25); cikar(a, boru((0, 35.0, 110), (0, 35.0, 120.4), 1.2, "Karanlik", 16)); S.ekle(P, a, ad="arpacik")
    S.ekle(P, boru((0, 35.0, 121), (0, 35.0, 119.75), .95, "Aksan", 14), ad="an")


def namlu(S):
    S.parca("Tabanca_NamluIc", (0, 17.0, 30.0)); P = "Tabanca_NamluIc"; M = "Parlak"
    b = torna([(49, 7.2), (49, 7.2), (64, 7.2), (66, 6.75), (124, 6.75), (126, 7.1), (138.6, 7.1), (139.8, 6.0), (139.8, 4.9), (138.8, 4.5)], M, 36, (0, 17))
    k = uzat([(-8.3, 8.4, 1), (10.9, 8.4, 1), (10.9, 21.8, 2.4), (8.2, 31.2, 1.8), (-8.3, 31.2, 1)], "xy", 12.4, 49.7, M, .5)
    k = birles(k, uzat([(20, 9), (24, 1.5, 1.5), (34, 1.5, 1.5), (40, 9)], "zy", -4.5, 4.5, M, .5)); b = birles(b, k)
    cikar(b, torna([(0, 5.05), (31.5, 5.0), (32, 4.55), (145, 4.5)], "Celik", 24, (0, 17)), uzat([(10, 9), (16.5, 9), (12.6, 13.6), (10, 14)], "zy", -4.6, 4.6, M))
    cikar(b, *[don(torna([(120, .55), (145, .55)], "Celik", 6, (0, 17 + 4.75)), "Z", i * 60, (0, 17, 0)) for i in range(6)])
    S.ekle(P, b, ad="namlu"); S.ekle(P, boru((0, 17, 50), (0, 17, 51), 4.4, "Karanlik", 14), ad="dip")
    # Yay mili ve yay
    m = torna([(40, 2.0), (131.0, 2.0), (131.0, 3.6), (133.2, 3.6), (133.8, 3.0), (133.8, 1.2), (132, 1.0), (132, 0)], "Celik", 20, (0, 6.6)); S.ekle(P, m, ad="mil")
    y = []; n = 17
    for i in range(n): y.append(torna([(52 + i * 4.6, 2.6), (52.55 + i * 4.6, 3.15), (53.1 + i * 4.6, 2.6)], "Celik", 12, (0, 6.6)))
    S.ekle(P, birles(torna([(50, 2.3), (130.8, 2.3)], "Celik", 12, (0, 6.6)), y), ad="yay")


KAB = [(-8, 14, -52, 12.4, 0), (-16, 11.5, -53.5, 12.5, 0), (-24, 8.6, -51.0, 12.6, .02), (-32, 6.8, -47.6, 12.7, .04), (-42, 5.2, -46.6, 12.8, .06), (-54, 3.0, -49.0, 12.8, .09), (-66, .8, -52.4, 12.8, .12), (-80, -1.9, -56.2, 12.7, .15), (-94, -4.4, -58.8, 12.6, .17), (-108, -7.0, -61.0, 12.5, .18), (-114, -8.0, -62.0, 12.5, .18)]


def _ara(T, y):
    k = max(0, min(len(T) - 2, next((i for i in range(len(T) - 1) if T[i][0] >= y >= T[i + 1][0]), len(T) - 2))); t = (T[k][0] - y) / (T[k][0] - T[k + 1][0]); P = [np.array(T[max(0, min(len(T) - 1, k + d))][1:], float) for d in (-1, 0, 1, 2)]
    return .5 * (2 * P[1] + (P[2] - P[0]) * t + (2 * P[0] - 5 * P[1] + 4 * P[2] - P[3]) * t * t + (3 * P[1] - P[0] - 3 * P[2] + P[3]) * t ** 3)


def _kesit(y, zf, zb, w, e, us=3.3, n=36):
    zc = (zf + zb) / 2; L = (zf - zb) / 2; out = []
    for i in range(480):
        a = math.tau * i / 480; c, s = math.cos(a), math.sin(a); z = zc + L * math.copysign(abs(c) ** (2 / us), c); x = w * math.copysign(abs(s) ** (2 / us), s); x *= 1 - .10 * max(0, (z - zc) / L) ** 3 - .07 * max(0, -(z - zc) / L) ** 3; out.append((x, y + e * (z - zc), z))
    # eşit aralıklı n nokta
    q = np.array(out + out[:1]); b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.arange(n) * b[-1] / n
    return [tuple(np.interp(v, b, q[:, k]) for k in range(3)) for v in t]


def kab(ys, pay=0.0, mat="Eloksal", n=36, us=3.3):
    R = []
    for y in ys: zf, zb, w, e = _ara(KAB, y); R.append(_kesit(y, zf + pay, zb - pay, w + pay, e, us, n))
    return halkalar(R, mat)


def sj(pay=0, y0=-125, y1=5, mat="Celik", genis=10.2, us=None):
    """Şarjör kutusu: yatık eksende uzanan yuvarlak köşeli kesit."""
    def h(y): c = -22.0 + EGIM * (y + 30); return [(p[0], y + .17 * (p[1] - c), p[1]) for p in halka([(-genis - pay, c - 16.4 - pay, 5.5), (genis + pay, c - 16.4 - pay, 5.5), (genis + pay, c + 16.6 + pay, 7), (-genis - pay, c + 16.6 + pay, 7)], 0)]
    return halkalar([h(y0), h(y1)], mat)


def govde(S):
    M = "Eloksal"; P = "Tabanca_Govde"; S.parca(P, (0, 0, 0))
    g = kab([-10, -14, -18, -22, -26, -30, -35, -40, -47, -54, -62, -71, -80, -90, -100, -108.5], 0, M, 44)
    ust = uzat([(-20, 2.4), (-20, -20.5), (68, -20.5, 3), (76, -13.6, 2), (127, -13.6, 2), (128.5, -8, 2), (128.5, 2.4)], "zy", -12.6, 12.6, M, ("y", 1.4, 2))
    kk = uzat([(4, -16), (9.0, -38, 9), (15.5, -47.2, 10), (54, -50.6, 9.5), (64.5, -44, 9.5), (70, -29, 14), (74, -14)], "zy", -5.8, 5.8, M, ("y", 1.6, 2), n=7); cikar(kk, uzat([(12.6, -17), (17.0, -36, 9), (22, -42.4, 7), (50, -45.0, 7), (58.4, -40.0, 7), (63.8, -28, 14), (66.4, -17)], "zy", -20, 20, M, n=7))
    # Kuyruk: arkaya daralan, elin üstüne oturan yumuşak uzantı
    def h(z, w, a, b_, r): return [(q[0], q[1], z) for q in halka([(-w, a, r), (w, a, r), (w, b_, min(r, 1.6)), (-w, b_, min(r, 1.6))], 0, 4)]
    ky = halkalar([h(-6, 12.6, -20.5, 2.4, 1.8), h(-22, 12.6, -20.4, 2.4, 2.2), h(-36, 12.6, -18.8, 2.4, 3.2), h(-45, 12.0, -15.4, 2.4, 3.6), h(-53, 10.9, -12.0, 2.0, 3.8), h(-60, 9.4, -10.2, .2, 3.8), h(-66, 7.8, -9.4, -2.4, 3.2), h(-69.5, 6.0, -8.8, -4.0, 2.2), h(-70.6, 4.8, -7.9, -5.0, 1.2)], M)
    g = birles(g, ust, kk, ky)
    # Ray: iki yanda boyuna oluk, altta üç enine kanal
    for s in (-1, 1): cikar(g, uzat([(s * 10.0, -5.0), (s * 14, -2.6), (s * 14, -10.2), (s * 10.0, -7.8)], "xy", 80, 140, M))
    cikar(g, *[kutu((0, -13.8, z), (40, 5.0, 5.3), M, 0, .5) for z in (91, 101, 111)])
    # Sürgünün altındaki boşluk, şarjör yuvası, tetik ve horoz yarıkları
    cikar(g, kutu((0, 3, 34), (15.6, 12, 150), M, 0, 1, "xy"), kutu((0, 0, 98), (8.6, 18, 58), M, 0, 3, "xy"), kutu((0, -8, 30), (13.5, 20, 34), M, 0, 2, "xz"), sj(.45, -130, 20, M), kutu((0, -18, 33), (8, 12, 26), M, 0, 2, "xz"), kutu((0, 2, -53), (7.8, 26, 24), M, 0, 1.5, "zy"))
    # Yanlarda panel yatağı ve ince cepler; başparmak rahatlığı
    cikar(g, *[uzat([(24, -4.0, 2), (70, -4.0, 2), (66.5, -15.6, 2), (17.4, -15.6, 2)], "zy", s * 20, s * 12.05, M) for s in (-1, 1)])
    # Korkuluk ön yüzünde yatay tırtık
    cikar(g, *[kutu((0, -29 - i * 2.6, 69.0 - i * 1.25), (8.2, 1.0, 1.6), M) for i in range(6)])
    S.ekle(P, g, ad="govde")
    # Kabza panelleri: gövdenin üstünde ayrı kabuk
    pan = [(3.5, -24.5, 5), (-2.6, -64, 30), (-10.5, -105.5, 4), (-56.0, -97.2, 4), (-49.5, -66, 25), (-40.0, -38, 16), (-43.0, -21.5, 6)]
    for s, a in ((-1, "sol"), (1, "sag")):
        k = kab([-12, -18, -24, -30, -36, -42, -49, -56, -64, -72, -80, -88, -96, -104, -112], 2.7, "PolKum", 60, 2.5); k = kes(k, uzat(pan, "zy", s * 9.5, s * 30, "PolKum", 0, 0)); 
        for z, y in ((-9.5, -34), (-30.5, -96.0)): cikar(k, boru((s * 14.4, y, z), (s * 30, y, z), 3.3, "PolKum", 24))
        S.ekle(P, k, ad="panel" + a)
        for i, (z, y) in enumerate(((-9.5, -34), (-30.5, -96.0))): S.ekle(P, vida((s * 13.6, y, z), (s, 0, 0), 2.95, "Celik", 1.1, "yildiz", 20), ad=f"pv{a}{i}")
    # Sökme mandalı, şarjör düğmesi, horoz indirme kolu, pimler, askı pimi
    m = uzat([(43.5, -9.8, 3.4), (50.2, -9.8, 3.4), (50.6, -5.5, 2), (62.5, -5.2, 1.5), (62.5, -1.0, 1.5), (47, -1.6, 3), (43.5, -3.0, 3)], "zy", -15.2, -11.8, "Celik", (.7, .7), 0); cikar(m, *[kutu((-15.5, -3.2, 55.0 + i * 2.0), (1.4, 10, .85), "Celik") for i in range(4)]); S.ekle(P, m, ad="sokme")
    d = tirtik((-12.2, -27.0, 9.4), (-16.4, -27.0, 9.4), 4.5, "Celik", 14, .3, .6); cikar(d, torna([(3.6, 0), (3.6, 2.4), (4.4, 3.2), (8, 3.2)], "Celik", 20, M=eksen((-12.2, -27.0, 9.4), (-16.4, -27.0, 9.4)))); S.ekle(P, d, ad="dugme")
    h = uzat([(-31.5, -13.0, 2.5), (-24.5, -13.0, 2.5), (-24.0, -7.6, 2), (-13.2, -5.0, 1.5), (-13.6, -1.0, 1.5), (-29, -1.8, 3), (-32.5, -6.0, 3)], "zy", -15.6, -12.0, "Celik", (.8, .8), 0); cikar(h, *[kutu((-15.9, -3.2, -21.8 + i * 2.0), (1.4, 10, .85), "Celik") for i in range(4)]); S.ekle(P, h, ad="indirme")
    for i, (z, y, r) in enumerate(((33, -8.6, 2.1), (-44.0, -7.4, 1.6), (-49.5, -.6, 2.3))): S.ekle(P, boru((-12.95, y, z), (12.95, y, z), r, "Celik", 18, .3), ad=f"pim{i}")
    S.ekle(P, vida((12.7, -6.2, 47), (1, 0, 0), 3.0, "Celik", .6, "yarik", 18), ad="sokmevida")
    # Gövde rayları: sürgü geri gidince görünür
    for i, (s, z, L) in enumerate(((-1, -30, 34), (1, -30, 34), (-1, 62, 30), (1, 62, 30))): S.ekle(P, kutu((s * 9.2, 3.1, z), (2.0, 2.6, L), "Celik", .3), ad=f"r{i}")


def sarjor(S):
    M = "Celik"; P = "Tabanca_Sarjor"; S.parca(P, (0, -30.0, -22.0))
    g = sj(0, -112, 4.5, M)
    c = lambda y: -22.0 + EGIM * (y + 30)
    cikar(g, uzat([(c(0) - 14.8, 20), (c(-14) - 14.8, -14), (c(-14) + 15.2, -9), (c(0) + 15.2, 20)], "zy", -8.8, 8.8, M), kutu((0, 5, c(4) + 14), (15, 9, 12), M), *[boru((s * 8, -40 - i * 12, c(-40 - i * 12) - 9), (s * 20, -40 - i * 12, c(-40 - i * 12) - 9), 1.6, "Karanlik", 12) for s in (-1, 1) for i in range(6)])
    g = birles(g, *[uzat([(s * 10.1, .5), (s * 10.1, 4.6), (s * 7.6, 5.4), (s * 4.7, 4.0), (s * 5.2, 3.2), (s * 8.6, 3.0)], "xy", c(3) - 13, c(3) + 7, M, .3) for s in (-1, 1)])
    S.ekle(P, g, ad="kutu")
    def t(y, d): k = c(y); return [(p[0], y + .17 * (p[1] - k), p[1]) for p in halka([(-14.0 + d, k - 23.5 + d, 5), (14.0 - d, k - 23.5 + d, 5), (13.0 - d, k + 24.5 - d, 7), (-13.0 + d, k + 24.5 - d, 7)], 0)]
    b = halkalar([t(-118.6, 1.6), t(-117.4, .4), t(-111.4, 0), t(-110.6, .7)], "PolSiyah"); S.ekle(P, b, ad="taban")
    S.ekle(P, uzat([(c(-6) - 14, -13), (c(-6) + 14.5, -8), (c(-6) + 14.5, -2.6), (c(-6) - 14, -5.0)], "zy", -8.4, 8.4, "Aksan", .6), ad="gerdel")


def fisek(p, n=16, mermi=True):
    pr = [(0, 0), (0, 4.5), (.35, 4.95), (1.25, 4.95), (1.6, 4.35), (2.6, 4.35), (3.2, 4.92), (19.1, 4.78)]
    if mermi: g = torna(pr + [(19.1, 4.48), (22, 4.46), (24.6, 3.95), (27.2, 2.85), (29.0, 1.4), (29.7, 0)], "Pirinc", n)
    else: g = torna(pr + [(19.15, 4.5), (6, 4.3), (6, 0)], "Pirinc", n)
    for f in g.data.polygons:
        if mermi and f.center.z > 19.12 and f.center.xy.length < 4.49: f.material_index = NO["Bakir"]
    cikar(g, torna([(-1, 2.25), (.18, 2.25), (.18, 1.95), (.05, 1.6), (.05, 0)], "Pirinc", 14)); g.data.transform(Matrix.Translation(p) @ Matrix.Rotation(math.radians(-6), 4, "X")); return g


def mermi(S): S.parca("Tabanca_Mermi", (0, -.4, -16.0)); S.ekle("Tabanca_Mermi", fisek((0, -1.6, -31.0), 20), ad="mermi")
def kovan(S): S.parca("Kovan_Tabanca", (0, 0, 0)); o = fisek((0, 0, 0), 12, False); o.data.transform(Matrix.Translation((0, 0, -9.6)) @ Matrix.Rotation(math.radians(6), 4, "X")); S.ekle("Kovan_Tabanca", o, ad="kovan")


def tetik(S):
    S.parca("Tabanca_Tetik", (0, -8.6, 33.0)); g = uzat([(28, -4, 2), (38, -4, 2), (40.4, -14, 5), (37.6, -25, 10), (39.8, -36.4, 3), (37.6, -39.0, 1.2), (34.2, -37.4, 2), (31.0, -26, 10), (30.6, -16, 5)], "zy", -3.5, 3.5, "Celik", ("y", 1.1, 2)); S.ekle("Tabanca_Tetik", g, ad="tetik")


def horoz(S):
    S.parca("Tabanca_Horoz", (0, -.6, -49.5))
    g = uzat([(-53.0, -4.4, 3), (-46.0, -4.4, 3), (-46.0, 2.0, 3), (-53.6, 6, 4), (-56.6, 11, 2), (-58.6, 19.6, 1), (-60.6, 22.2, 2), (-67.4, 23.0, 3), (-70.6, 18.6, 3), (-66.4, 13.6, 3), (-60.2, 9.6, 5), (-55.6, 2, 5)], "zy", -3.3, 3.3, "Celik", .7)
    cikar(g, boru((-10, 17.8, -63.8), (10, 17.8, -63.8), 2.3, "Celik", 20), *[kutu((0, 23.6, -65.4 + i * 1.7), (10, 1.6, .8), "Celik") for i in range(4)], *[kutu((0, 20.6 - i * 1.5, -70.4 + i * 1.1), (10, .7, 1.8), "Celik") for i in range(3)]); S.ekle("Tabanca_Horoz", g, ad="horoz")


def mandal(S):
    S.parca("Tabanca_Mandal", (-13.4, -1.6, 33.6))
    g = uzat([(29.4, -5.2, 3), (37.6, -5.2, 3), (37.8, 1.6, 3), (30, 1.9, 2), (6, 1.6, 1.5), (-6.0, 2.0, 1.2), (-6.0, -2.6, 1.2), (3, -3.0, 2), (18, -2.6, 3)], "zy", -15.0, -12.75, "Celik", (.5, .5), 0)
    u = uzat([(-5.6, 1.6, 1), (5.0, 1.3, 1), (4.0, -2.6, 1), (-5.6, -2.3, 1)], "zy", -16.8, -14.6, "Celik", (.8, .7), 0); cikar(u, *[kutu((-17.0, 0, -4.2 + i * 1.7), (1.2, 10, .75), "Celik") for i in range(5)]); g = birles(g, u, boru((-15.7, -1.6, 33.6), (-12.5, -1.6, 33.6), 2.6, "Celik", 20, .4)); S.ekle("Tabanca_Mandal", g, ad="mandal")


def kur(yalniz=None):
    import time; S = Silah()
    for f in (govde, surgu, namlu, sarjor, mermi, tetik, horoz, mandal, kovan):
        if yalniz and f.__name__ not in yalniz: continue
        t = time.time(); f(S); print("KURULDU", f.__name__, round(time.time() - t, 1), flush=True)
    S.cam = []; return S


SERT = {"surgu": 13}
YOGUNLUK = {"Tabanca_NamluIc": .75, "Tabanca_Sarjor": .75, "Kovan_Tabanca": .7, "Tabanca_Surgu": 1.1, "yay": .4, "taban": .8}
SABIT = ("Tabanca_Tetik", "Tabanca_Mandal")


def uzak():
    """Üçüncü şahıs modeli: tek mesh, aynı siluet."""
    M = "Eloksal"; L = []
    L.append(uzat(ayna([(12.7, 2.8), (13.3, 4.0), (13.3, 21.6), (9.6, 31.8)]), "xy", -58, 134, "Grafit", 1.4)); L.append(torna([(120, 7.1), (138.6, 7.1), (139.8, 6.0), (139.8, 4.4), (134, 4.4), (134, 0)], "Parlak", 14, (0, 17)))
    L.append(uzat([(-54.6, 30.5), (-41.4, 30.5), (-41.4, 32.4), (-48.6, 38.0), (-54.6, 38.0)], "zy", -10.4, 10.4, "Celik", .6)); cikar(L[-1], kutu((0, 37.4, -48), (3.5, 5.0, 30), "Celik")); L.append(uzat([(118.6, 30.8), (126.4, 30.8), (126.4, 33.0), (120.2, 37.8), (118.9, 34)], "zy", -1.75, 1.75, "Celik"))
    L.append(uzat([(-20, 2.4), (-20, -20.5), (68, -20.5), (76, -13.6), (128, -13.6), (128.5, 2.4)], "zy", -12.4, 12.4, M, 1.2)); cikar(L[-1], *[kutu((0, -13.8, z), (40, 5.0, 5.3), M) for z in (91, 101, 111)])
    def h(z, w, a, b_): return [(-w, a, z), (w, a, z), (w, b_, z), (-w, b_, z)]
    L.append(halkalar([h(-10, 12.4, -20.4, 2.4), h(-36, 12.4, -18.6, 2.4), h(-52, 10.9, -12.2, 2.0), h(-62, 8.6, -9.8, -1), h(-70, 5.0, -8.2, -5.0)], M))
    kk = uzat([(4, -16), (9.0, -38), (15.5, -47.2), (22, -50.0), (54, -50.6), (64.5, -44), (70, -29), (74, -14)], "zy", -5.8, 5.8, M, 1.2); cikar(kk, uzat([(12.6, -17), (17.0, -36), (22, -42.4), (50, -45.0), (58.4, -40.0), (63.8, -28), (66.4, -17)], "zy", -20, 20, M)); L.append(kk)
    L.append(kab([-14, -26, -38, -54, -72, -92, -108.5], 0, M, 16)); L.append(kab([-23, -38, -54, -72, -90, -104], 2.4, "PolKum", 16, 2.6)); kes(L[-1], uzat([(2.5, -24.5), (-2.6, -64), (-10.5, -105.5), (-56.0, -97.2), (-49.5, -66), (-40.0, -38), (-43.0, -22)], "zy", -30, 30, "PolKum"))
    c = lambda y: -22.0 + EGIM * (y + 30); t = lambda y, d: [(p[0], y + .17 * (p[1] - c(y)), p[1]) for p in ((-14.0 + d, c(y) - 23.5 + d), (14.0 - d, c(y) - 23.5 + d), (13.0 - d, c(y) + 21 - d), (8, c(y) + 24.5 - d), (-8, c(y) + 24.5 - d), (-13.0 + d, c(y) + 21 - d))]
    L.append(halkalar([t(-118.6, 1.6), t(-117, 0), t(-108, .4)], "PolSiyah"))
    L.append(uzat([(30, -8), (39.6, -14), (37.6, -25), (39.8, -36.4), (37.2, -38.6), (31.0, -26)], "zy", -3.5, 3.5, "Celik", .6)); L.append(uzat([(-53.0, -4.4), (-46.0, -4.4), (-58.6, 19.6), (-60.6, 22.2), (-67.4, 23.0), (-70.6, 18.6), (-60.2, 9.6)], "zy", -3.3, 3.3, "Celik", .6))
    L.append(uzat([(37.6, -5.2), (37.8, 1.6), (-6.0, 2.0), (-6.0, -2.6), (29, -4)], "zy", -15.6, -12, "Celik", .6)); L.append(uzat([(43.5, -9.8), (50.2, -9.8), (62.5, -5.2), (62.5, -1.0), (43.5, -2.0)], "zy", -15.0, -12, "Celik", .6)); L.append(uzat([(-31.5, -13.0), (-24.5, -13.0), (-13.2, -5.0), (-13.6, -1.0), (-32, -2.5)], "zy", -15.4, -12, "Celik", .6)); L.append(boru((-12, -27.0, 9.4), (-16.2, -27.0, 9.4), 4.5, "Celik", 10))
    return L
