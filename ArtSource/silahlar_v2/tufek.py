"""KAOS-41 tüfeği: bütün parçaların geometrisi (mm, Unity ekseni). Çalıştırma uret.py üzerinden."""
import math
from ortak import *

NAMLU_Y = 30.0
RAY_UST = 65.3


def sekizgen(ap, cy, r=0, cx=0):
    R = ap / math.cos(math.pi / 8); return [(cx + R * math.cos(math.tau * (i + .5) / 8), cy + R * math.sin(math.tau * (i + .5) / 8), r) for i in range(8)]


def egik(z, y, L, h, r=1.2, s=.577):
    """Bu silahın imzası: 30 derece yatık yarık."""
    k = h * s / 2; return [(z - L / 2 - k, y - h / 2, r), (z + L / 2 - k, y - h / 2, r), (z + L / 2 + k, y + h / 2, r), (z - L / 2 + k, y + h / 2, r)]


# ------------------------------------------------------------------ gövde grupları
def ust_govde(S):
    M = "Eloksal"
    g = uzat(ayna([(14.6, 13.7), (15.8, 15.0), (15.8, 36.0, 3), (11.6, 47.5, 3), (8.8, 51, 2), (8.8, 57)]), "xy", -77.6, 131.4, M, (.7, .7))
    kasa = uzat([(0, 13.9), (17.3, 13.9, -1), (17.3, 40.5, 2.5), (12.4, 48.2, 1.5), (0, 48.2)], "xy", 19, 108, M, (3.0, 2.2))
    bilezik = uzat(ayna([(17.6, 13.9, -1), (17.6, 36.6, 3), (12.9, 49.0, 3), (8, 51)]), "xy", 110.5, 131.4, M, (1.6, 1.2))
    sap = uzat([(12, 18.5), (23.6, 15.2, 1.2), (24.8, 10.5, 1.5), (12, -14)], "xz", 22.5, 43, M, ("y", 1.6, 2))      # kovan sektirici
    it = boru((9, 34.5, -4), (22.6, 34.5, -34), 7.4, M, 32, 0, 1.0)                                                    # sürgü itme yuvası
    g = birles(g, kasa, bilezik, sap, it, ray_disleri(-77.2, 131.2, RAY_UST, M, faz=2.0))
    cikar(g,
          boru((0, 30, -90), (0, 30, 97), 12.7, M, 40), boru((0, 30, 96), (0, 30, 140), 11.3, M, 32),
          kutu((0, 48.2, -15), (9.6, 6.4, 150), M, 0, .8, "xy"), kutu((0, 41.5, -15), (9.6, 9, 150), M),
          kutu((0, 47.6, -78), (26, 8.0, 6), M, 0, 1.2, "xy"),
          uzat([(28, 20.6, 3), (98, 20.6, 3), (98, 41.4, 3), (28, 41.4, 3)], "zy", 5, 30, M),                          # kovan atma penceresi
          uzat([(24.6, 17.2, 1.5), (101.4, 17.2, 1.5), (101.4, 43.2, 2.5), (24.6, 43.2, 2.5)], "zy", 15.75, 30, M),    # kapağın oturduğu yatak
          boru((22.0, 34.5, -32.7), (26, 34.5, -41.5), 5.75, M, 28))
    # Sol yan: uçları yatık sığ cep; sağ arkada da eşi
    cikar(g, uzat([(-64, 19.0, 2.5), (76, 19.0, 2.5), (84.5, 34, 2.5), (-55.5, 34, 2.5)], "zy", -20, -14.75, M))
    cikar(g, *[uzat(egik(116.0 + i * 5.0, 31.2, 2.0, 11.5, .7), "zy", s * 30, s * 16.6, M) for i in range(3) for s in (-1, 1)])
    S.ekle("Tufek_Govde", g, ad="ust")
    # Namlu kilit vidaları (sol), itme yuvası pimi
    for z, y in ((94, 21.0), (104.5, 21.0), (101.5, 35.0)):
        S.ekle("Tufek_Govde", vida((-15.9, y, z), (-1, 0, 0), 3.0, "Celik", 1.0, "yildiz", 18), ad=f"nv{z}")
    S.ekle("Tufek_Govde", yay_pim((14.6, 41.0, -15.5), (.45, 1, .1), 1.3, .3), ad="itmepim")
    # Sürgü itme düğmesi, kapak mili
    S.ekle("Tufek_Govde", tirtik((21.4, 34.5, -31.4), (26.9, 34.5, -43.5), 5.45, "Celik", 18, .45, .6), ad="itme")
    k = boru((16.95, 16.4, 22.6), (16.95, 16.4, 103.4), 1.0, "Celik", 8, 0)
    S.ekle("Tufek_Govde", k, boru((16.6, 16.0, 26.5), (16.6, 16.0, 33), 2.0, "Eloksal", 10, .3), boru((16.6, 16.0, 60), (16.6, 16.0, 66), 2.0, "Eloksal", 10, .3), boru((16.6, 16.0, 93), (16.6, 16.0, 99.5), 2.0, "Eloksal", 10, .3), ad="kapakmili")


def alt_govde(S):
    M = "Eloksal"
    g = uzat([(-92, 13.35), (-92, -5, 5), (-83, -15, 6), (-72, -21, 4), (0, -22.5), (39, -22.5, 3), (43, -38), (113, -38), (118.5, -16, 6), (127.5, -9, 5), (127.5, 13.35)], "zy", -12.9, 12.9, M, 1.1)
    yuva = uzat([(39.5, 13.35), (39.5, -56, 2), (42, -61, 2), (114, -67.5, 2), (117.6, -62, 3), (116.6, 13.35)], "zy", -15.3, 15.3, M, 1.5)
    agiz = uzat([(37.2, -53.5, 2), (38.0, -63, 2.5), (114.8, -70.2, 2.5), (120.6, -59.5, 3)], "zy", -17.2, 17.2, M, ("y", 2.4, 3))
    kule = uzat(sekizgen(17.3, 30.6, 2.5), "xy", -92, -78.0, M, (1.0, 1.0)); kule2 = kutu((0, 9, -85), (25.8, 14, 14), M, .8)
    g = birles(g, yuva, agiz, kule, kule2)
    # Tetik korkuluğu
    k = uzat([(-7, -20), (-1.5, -44, 3), (3.5, -52.5, 5), (12, -55.2, 6), (33, -56.8, 7), (42.5, -51, 6), (43, -20)], "zy", -5.8, 5.8, M, 1.3)
    cikar(k, uzat([(1.5, -21.0, 1.5), (4.3, -44, 4), (11, -51.2, 5), (32, -52.8, 6), (38.6, -47.5, 5), (39.2, -21.0, 3)], "zy", -20, 20, M))
    # Yükseltiler: sürgü mandalı ve şarjör düğmesi çevresi
    p1 = uzat([(19, 10.5, 2), (50, 10.5, 2), (50, -15, 3), (31, -15, 3), (19, -8, 3)], "zy", -14.9, -11, M, (1.2, 1.0), 0)
    p2 = uzat([(24, 2, 3), (46, 2, 3), (46, -21, 3), (28, -21, 4), (24, -14, 4)], "zy", 11, 15.6, M, 0, (1.6, 1.2))
    kl = [uzat([(z, -7.2, 1.5), (z + 3.4, -7.2, 1.5), (z + 3.4, .8, 1.7), (z, .8, 1.7)], "zy", -18.4, -13.5, M, 0, .6) for z in (24.6, 46.2)]
    g = birles(g, k, p1, p2, kl)
    cikar(g,
          uzat([(47.4, -90), (109.6, -90), (109.6, 20), (47.4, 20)], "zy", -11.95, 11.95, M),                          # şarjör yuvası
          kutu((0, 6, -20), (17.5, 40, 118), M), kutu((0, -22, 13.5), (8.4, 14, 20), M, 0, 2, "xz"),
          boru((0, 30, -100), (0, 30, -70), 14.0, M, 40),
          kutu((0, 53, -85), (60, 11.4, 20), M), kutu((0, 48, -85), (10.4, 6, 20), M),                                                                       # kurma kolu üstünden geçer
          # sol ve sağ yazı cepleri, uçları yatık
          uzat([(46.5, -48, 3), (103, -52.4, 3), (110.5, 7.5, 3), (54.5, 7.5, 3)], "zy", -22, -14.55, M), uzat([(50.5, -48, 3), (103, -52.4, 3), (110.5, 7.5, 3), (58, 7.5, 3)], "zy", 14.55, 22, M),
          uzat([(-68, -14, 3), (-20, -14, 3), (-9, 7.5, 3), (-57, 7.5, 3)], "zy", -20, -12.2, M), uzat([(-68, -14, 3), (-20, -14, 3), (-9, 7.5, 3), (-57, 7.5, 3)], "zy", 12.2, 20, M),
          boru((10, -11.5, 35.5), (20, -11.5, 35.5), 6.0, M, 28))
    cikar(g, *[kutu((0, -20 - i * 5.0, 118.6), (13.5, 2.2, 5), M, 0, .7) for i in range(8)])                            # ön yüzde parmak olukları
    cikar(g, uzat([(-3, -58.6), (3, -58.6), (3, -40), (-3, -40)], "xy", 100, 101, M))
    S.ekle("Tufek_Govde", g, ad="alt")
    # Pimler
    for ad, z, y, r, w in (("p1", -80.5, 3.2, 4.4, 14.3), ("p2", 119.6, -2.6, 4.4, 14.3)):
        p = torna([(-w, r - .8), (-w + .8, r), (w - .5, r), (w, r - .5)], "Celik", 28, M=eksen((0, y, z), (1, y, z))); cikar(p, torna([(-w - 2, 3.0), (-w + .9, 1.6), (-w + .9, 0)], "Celik", 20, M=eksen((0, y, z), (1, y, z))))
        S.ekle("Tufek_Govde", p, ad=ad)
    for i, (z, y) in enumerate(((8, -11.8), (24.5, -4.2))):
        p = torna([(-13.7, 1.9), (-13.4, 2.2), (15.9 if i else 13.4, 2.2), (16.2 if i else 13.7, 1.9)], "Celik", 18, M=eksen((0, y, z), (1, y, z)))
        cikar(p, torna([(-16, 1.2), (-13.2, 1.0), (-13.2, 0)], "Celik", 14, M=eksen((0, y, z), (1, y, z)))); S.ekle("Tufek_Govde", p, ad=f"pim{i}")
    for ad, q in (("y1", (-5.6, -50.4, 39.2)), ("y2", (-5.6, -25.5, 39.8))): S.ekle("Tufek_Govde", yay_pim(q, (-1, 0, 0), 1.35, .25), ad=ad)
    S.ekle("Tufek_Govde", vida((-12.8, -16.2, -58), (-1, -.0, 0), 1.9, "Celik", .4, "alti", 14), ad="kv")
    # Şarjör düğmesi (sağ) ve sol kolu
    d = tirtik((12.5, -11.5, 35.5), (17.0, -11.5, 35.5), 5.35, "Celik", 16, .3, .6); cikar(d, torna([(3.6, 0), (3.6, 3.0), (4.2, 3.5), (9, 3.5)], "Celik", 24, M=eksen((12.5, -11.5, 35.5), (17, -11.5, 35.5))))
    S.ekle("Tufek_Govde", d, ad="dugme")
    kol = uzat([(29, -17.2, 2), (39.5, -17.2, 2), (43, -9.5, 1.5), (43, -7.0, 1.5), (31, -7.0, 2)], "zy", -16.7, -13.2, "Celik", (.6, .6), 0)
    S.ekle("Tufek_Govde", cikar(kol, *[kutu((-17.0, -15.2 + i * 1.8, 34), (1.2, .8, 7.5), "Celik") for i in range(4)]), ad="kol")


def _kesit(y, zf, zb, w, egim, us=2.7, n=40):
    out = []
    zc = (zf + zb) / 2; L = (zf - zb) / 2
    for i in range(n):
        a = math.tau * i / n; c, s = math.cos(a), math.sin(a)
        z = zc + L * math.copysign(abs(c) ** (2 / us), c); x = w * math.copysign(abs(s) ** (2 / us), s)
        x *= 1 - .20 * max(0, (z - zc) / L) ** 2 - .05 * max(0, -(z - zc) / L) ** 3       # öne doğru daralır
        out.append((x, y + egim * (z - zc), z))
    return out


def _ara(tab, y):
    """y'ye göre Catmull-Rom ara değer."""
    T = sorted(tab, reverse=True); ys = [t[0] for t in T]; k = max(0, min(len(T) - 2, next((i for i in range(len(T) - 1) if ys[i] >= y >= ys[i + 1]), len(T) - 2)))
    t = (ys[k] - y) / (ys[k] - ys[k + 1]); P = [np.array(T[max(0, min(len(T) - 1, k + d))][1:]) for d in (-1, 0, 1, 2)]
    return .5 * (2 * P[1] + (P[2] - P[0]) * t + (2 * P[0] - 5 * P[1] + 4 * P[2] - P[3]) * t * t + (3 * P[1] - P[0] - 3 * P[2] + P[3]) * t ** 3)


KABZA = [(-14, -2, -70, 12.6, 0), (-21, -4.5, -67.5, 12.8, 0), (-29, -8.5, -60.5, 13.4, .02), (-38, -11.2, -57.2, 14.4, .04), (-50, -11.4, -57.8, 15.3, .06), (-62, -13.6, -60.0, 15.8, .08),
         (-76, -17.0, -63.4, 15.8, .10), (-90, -20.4, -66.8, 15.7, .13), (-104, -23.4, -69.8, 15.7, .16), (-119, -26.6, -72.6, 15.8, .18), (-130, -28.6, -74.0, 15.9, .19)]


def kabza(S):
    ys = [-14, -18, -21, -25, -29, -33, -38, -44, -50, -56, -62, -69, -76, -83, -90, -97, -104, -111, -119.0]
    g = halkalar([_kesit(y, *_ara(KABZA, y)) for y in ys], "PolKum")
    kuyruk = uzat([(-60, -14), (-83, -14.5, 1.5), (-79, -21, 4), (-68, -25, 5), (-59, -34)], "zy", -9.5, 9.5, "PolKum", ("y", 3.2, 3))
    g = birles(g, kuyruk)
    S.ekle("Tufek_Govde", g, ad="kabza")
    def b(y, k): zf, zb, w, e = _ara(KABZA, y); return _kesit(y, zf + k, zb - k, w + k, e)
    t = halkalar([b(-119.6, -.9), b(-119.6, .3), b(-120.3, .8), b(-126, .8), b(-127.6, .1), b(-128.2, -1.4)], "PolSiyah")
    S.ekle("Tufek_Govde", t, ad="tapa"); S.ekle("Tufek_Govde", vida((0, -128.0, -50.5), (0, -1, -.19), 4.2, "Celik", 1.2, "yarik", 22), ad="tapavida")


def dipcik(S):
    # Uç levhası, çentikli somun, tampon borusu
    l = uzat(sekizgen(19.4, 29.6, 5), "xy", -95.6, -92.4, "Celik", .5); l = birles(l, uzat([(-28, 7, 6), (-14, 5, 3), (-10, 24, 3), (-28, 20.5, 6)], "xy", -95.6, -92.4, "Celik", .5))
    cikar(l, boru((-21.2, 13.6, -100), (-21.2, 13.6, -88), 4.6, "Celik", 26), kutu((0, 53, -94), (70, 9.6, 10), "Celik")); S.ekle("Tufek_Govde", l, ad="levha")
    s = torna([(-105, 17.2), (-104.4, 17.8), (-96.8, 17.8), (-96.2, 17.2)], "Celik", 40, (0, 30))
    cikar(s, *[don(kutu((0, 48.6, -104), (4.2, 5.4, 5), "Celik", 0, .5, "xz"), "Z", i * 45 + 22.5, (0, 30, 0)) for i in range(8)]); S.ekle("Tufek_Govde", s, ad="somun")
    b = torna([(-233, 13.2), (-232, 14.6), (-100, 14.6), (-93, 14.2)], "Eloksal", 40, (0, 30)); b = birles(b, uzat([(-3.6, 12.6, 1), (3.6, 12.6, 1), (3.6, 20), (-3.6, 20)], "xy", -231, -106, "Eloksal", .8)); S.ekle("Tufek_Govde", b, ad="boru")
    # Dipçik gövdesi
    M = "PolKum"
    g = uzat(ayna([(9, 7.5, 5), (17.0, 13, 6), (18.6, 30, 10), (17.2, 40, 6), (9.8, 47.6, 5)]), "xy", -141, -267, M, ("y", 3, 3), 0)
    alt = uzat([(-150, 14), (-160, 5, 5), (-204, -36, 14), (-240, -67.5, 9), (-267, -71.5, 2), (-267, 14)], "zy", -14.2, 14.2, M, ("y", 3.4, 3))
    g = birles(g, alt)
    pencere = [(-190.5, -4.5, 5), (-215, -28.5, 7), (-238, -48, 6), (-248.5, -48, 5), (-248.5, -4.5, 5)]
    cikar(g, uzat(pencere, "zy", -40, 40, M), uzat(pencere, "zy", -40, -11.8, M, 0, ("y", 0.01, 1)),
          boru((0, 30, -135), (0, 30, -236), 15.1, M, 40), uzat([(-262.4, -58, 2.2), (-257.6, -58, 2.2), (-257.6, -33, 2.2), (-262.4, -33, 2.2)], "zy", -40, 40, M))
    for yan in (-1, 1):
        cikar(g, uzat([(a, b_, r) for a, b_, r in ((-183.0, -1.6, 5), (-213.4, -31.4, 7), (-237, -51, 6), (-251.2, -51, 6), (-251.2, -1.6, 6))], "zy", yan * 40, yan * 12.9, M),
              *[uzat(egik(-158 - i * 9.5, 30.5, 3.0, 17, 1.2), "zy", yan * 40, yan * 17.2, M) for i in range(4)], boru((yan * 30, 27, -255), (yan * 8, 27, -255), 6.6, M, 24))
        q = torna([(-6, 6.4), (2.4, 6.4), (3.2, 5.6), (3.2, 4.6), (-4.6, 4.6), (-4.6, 0)], "Celik", 24, M=eksen((yan * 15.0, 27, -255), (yan * 20, 27, -255))); S.ekle("Tufek_Govde", q, ad=f"qd{yan}")
    S.ekle("Tufek_Govde", g, ad="dipcik")
    kol = uzat([(-143.5, 10), (-144.5, -1, 2.5), (-150, -6.5, 3), (-161.5, -5.5, 2.5), (-160, 1, 1), (-157, 8)], "zy", -7.6, 7.6, "PolSiyah", 1.2); cikar(kol, *[kutu((0, -6.6, -148 - i * 3.2), (20, 1.4, 1.3), "PolSiyah") for i in range(4)])
    S.ekle("Tufek_Govde", kol, ad="kolu"); S.ekle("Tufek_Govde", boru((-14.8, 9.6, -164), (14.8, 9.6, -164), 1.9, "Celik", 16, .3), ad="kolpim")
    # Lastik taban
    t = uzat([(-267.4, 50.0, 1), (-267.4, -74.5, 1), (-279.5, -71.5, 5), (-283.8, -30, 40), (-284.0, 10, 40), (-279.5, 48.0, 6)], "zy", -18.4, 18.4, "Lastik", ("y", 4.2, 3))
    cikar(t, *[don(kutu((0, 40 - i * 9.4, -283.6), (50, 3.4, 6.4), "Lastik", 0, .9), "X", 0) for i in range(12)]); S.ekle("Tufek_Govde", t, ad="taban")


def el_kundagi(S):
    M = "Serakot"; cy = 31.5; ap = 23.84
    g = uzat(sekizgen(ap, cy, 2.2), "xy", 133.0, 403.0, M, (1.1, 1.1))
    g = birles(g, ray_disleri(133.6, 402.6, RAY_UST, M, faz=2.0), uzat(ayna([(8.6, 50), (12.6, 54.5, 1), (8.6, 58)]), "xy", 133.8, 402, M, .5))
    # Arka kelepçe: altta iki kulak
    kulak = uzat([(136.5, 11), (138, 2.6, 2), (161, 2.6, 2), (166.5, 11)], "zy", -9.5, 9.5, M, 1.2)
    g = birles(g, kulak)
    cikar(g, uzat(sekizgen(ap - 2.6, cy, 1.6), "xy", 135.6, 420, M), boru((0, 30, 120), (0, 30, 140), 17.7, M, 32), kutu((0, 3, 149.5), (2.0, 12, 60), M))
    # Yarıklar: yan, alt çapraz, alt, üst çapraz
    def yarik(z, L, h, aci, w=3.4):
        o = uzat(egik(z, cy, L, h, 1.5), "zy", ap - 8, ap + 8, M); return don(o, "Z", aci, (0, cy, 0))
    K = []
    for i in range(5):
        K += cift(yarik(186.5 + i * 43.5, 32, 7.2, 0)); K += cift(yarik(192 + i * 43, 32, 7.2, -45))
    for i in range(5): K.append(yarik(186.5 + i * 43.5, 32, 7.2, -90))
    for i in range(10): K += cift(yarik(176.5 + i * 21.75, 10.5, 7.0, 45))
    cikar(g, *K)
    # Ön ağız geriye yatık kesilir, alt taraf kısa kalır
    cikar(g, uzat([(404.4, 70), (391, 0), (430, 0), (430, 70)], "zy", -40, 40, M))
    # Bilezik oluğu
    ol = uzat(sekizgen(ap + 6, cy), "xy", 164.4, 166.0, M); cikar(ol, uzat(sekizgen(ap - .8, cy, 1.8), "xy", 160, 172, M), kutu((0, 60, 165), (30, 12.5, 8), M)); cikar(g, ol)
    cikar(g, *[boru((x * 30, cy, 150.5), (x * 20, cy, 150.5), 5.6, M, 28) for x in (-1, 1)], *[boru((x * 9.7, 6.0, z), (x * 7.6, 6.0, z), 3.0, M, 20) for x in (-1, 1) for z in (143.5, 156)])
    S.ekle("Tufek_Govde", g, ad="kundak")
    for x in (-1, 1):
        S.ekle("Tufek_Govde", torna([(-6, 5.4), (4.0, 5.4), (4.6, 4.9), (4.6, 4.3), (-4.8, 4.3), (-4.8, 0)], "Celik", 24, M=eksen((x * 20, cy, 150.5), (x * 30, cy, 150.5))), ad=f"kqd{x}")
        for z in (143.5, 156): S.ekle("Tufek_Govde", vida((x * 7.7, 6.0, z), (x, 0, 0), 2.7, "Celik", 1.5, "yildiz", 18), ad=f"kv{x}{z}")


def namlu(S):
    b = torna([(98, 6.2), (98, 9.6), (99, 10.9), (128, 10.9), (128, 16.5), (129, 17.2), (147, 17.2), (148, 16.4), (148, 11.2), (158, 10.6), (299, 9.4), (299, 10.6), (300, 11.2), (322, 11.2), (323, 10.6), (323, 8.4), (396, 8.2), (402, 8.8), (478, 8.8), (480, 8.0), (487.6, 8.0), (487.6, 6)], "Celik", 40, (0, 30))
    b = birles(b, kutu((0, 42.5, 311), (11, 12, 21), "Celik", 1.0, 2, "xy"))
    cikar(b, torna([(90, 10.1), (102.6, 10.1), (102.6, 7.2), (104.5, 5.0), (125, 4.9), (125, 0)], "Celik", 24, (0, 30)), *[don(kutu((0, 47.4, 138), (5, 3.2, 40), "Celik", 0, .6, "xy"), "Z", i * 36, (0, 30, 0)) for i in range(10)])
    cikar(b, *[don(kutu((0, 38.8, 443), (3.0, 2.2, 52), "Celik", 0, .9, "xy"), "Z", i * 60 + 30, (0, 30, 0)) for i in range(6)])   # görünen kısımda altı oluk
    S.ekle("Tufek_Govde", b, ad="namlu"); S.ekle("Tufek_Govde", boru((0, 46.6, 120), (0, 46.6, 304), 2.3, "Parlak", 14), ad="gaztupu")
    # Alev gizleyen: altı yatık yarıklı, iç hazneli
    a = torna([(487.8, 9.2), (488.4, 10.4), (490.0, 10.4), (490.6, 9.4), (491.2, 9.4), (491.8, 11.3), (502.5, 11.3), (503.6, 10.3), (505.4, 10.3), (506.6, 11.4), (549.6, 11.4), (552, 9.4)], "Celik", 40, (0, 30))
    cikar(a, torna([(480, 3.2), (505, 3.2), (507.5, 7.2), (549.5, 7.2), (553, 8.4)], "Celik", 32, (0, 30)))
    for i in range(6): cikar(a, don(don(uzat([(-1.75, 511.5, 1.7), (1.75, 511.5, 1.7), (1.75, 543, 1.7), (-1.75, 543, 1.7)], "xz", 35, 45, "Celik"), "Y", 11, (0, 0, 527)), "Z", i * 60, (0, 30, 0)))
    cikar(a, *[don(kutu((14.2, 30, 497), (8, 30, 7.4), "Celik"), "Z", i * 60, (0, 30, 0)) for i in (1.5, 4.5)])
    S.ekle("Tufek_Govde", a, ad="alev"); S.ekle("Tufek_Govde", torna([(484, 3.1), (506, 3.1), (506, 0)], "Karanlik", 14, (0, 30)), ad="delik")


def nisan_katlanir(S):
    M = "Optik"
    for ad, z, yon in (("gez", -62, 1), ("arpacik", 384, -1)):
        k = uzat([(z - 13, 62.0), (z + 13, 62.0), (z + 13, 69.4, 1.5), (z + 9, 71.4, 1.5), (z - 9, 71.4, 1.5), (z - 13, 69.4, 1.5)], "zy", -11.6, 11.6, M, 1.0)
        cikar(k, uzat(ayna([(7.9, 65.45), (10.8, 62.6), (10.8, 62.2), (8, 59)]), "xy", z - 20, z + 20, M), kutu((0, 71.2, z + yon * 3.0), (12.4, 5.2, 22), M, 0, 1.0, "xy"))
        S.ekle("Tufek_Govde", k, ad=ad)
        y = kutu((0, 71.0, z + yon * 2.2), (11.4, 4.2, 17), M, .7, 1.0, "xy")
        if ad == "gez":
            y = birles(y, torna([(0, 6.4), (.5, 6.9), (2.6, 6.9), (3.1, 6.4)], M, 28, M=eksen((0, 71.2, z + 12), (0, 80, z + 12)))); cikar(y, boru((0, 60, z + 12), (0, 80, z + 12), 3.4, M, 24))
        else:
            y = birles(y, boru((0, 70.8, z - 6), (0, 70.8, z - 14.5), 1.4, "Celik", 12, .3), *[kutu((s * 6.4, 71.0, z - 9), (2.0, 4.2, 12), M, .5) for s in (-1, 1)])
        S.ekle("Tufek_Govde", y, ad=ad + "yaprak"); S.ekle("Tufek_Govde", boru((-12.4, 69.0, z - yon * 9), (12.4, 69.0, z - yon * 9), 1.7, "Celik", 16, .3), ad=ad + "mil")
        S.ekle("Tufek_Govde", vida((11.5, 65.6, z + yon * 6), (1, 0, 0), 3.1, "Celik", 1.6, "yarik", 18), ad=ad + "vida")


# ------------------------------------------------------------------ hareketli parçalar
def kurma_kolu(S):
    M = "Eloksal"; S.parca("Tufek_KurmaKolu", (0, 52.0, -86.0))
    m = uzat([(-4.4, 48.4, .6), (4.4, 48.4, .6), (4.4, 51.2, .6), (-4.4, 51.2, .6)], "xy", -84, 58, M, .5)
    cikar(m, kutu((0, 48.2, 20), (5.2, 2.0, 90), M, 0, .8, "xy"))
    kanat = uzat([(-7, -78.4), (7, -78.4), (11, -80.6, 2), (24, -82.6, 2), (27.4, -87.4, 2.5), (25.0, -93.2, 2.5), (12, -95.6, 3), (-12, -95.6, 3), (-25.0, -93.2, 2.5), (-27.4, -87.4, 2.5), (-24, -82.6, 2), (-11, -80.6, 2)], "xz", 48.0, 57.0, M, ("y", 1.5, 2))
    g = birles(m, kanat); cikar(g, kutu((0, 57.4, -90), (13, 2.4, 20), M, 0, .8, "xy"), *[don(kutu((s * (12.4 + i * 2.9), 57.6, -88), (1.3, 2.0, 30), M), "Y", s * 12, (s * (12.4 + i * 2.9), 0, -88)) for s in (1,) for i in range(5)])
    # Sol mandalın yuvası
    cikar(g, uzat([(-40, -100), (-9.4, -100), (-9.4, -78), (-40, -78)], "xz", 49.6, 55.4, M)); S.ekle("Tufek_KurmaKolu", g, ad="kurma")
    t = uzat([(-9.9, -80.4, 1), (-9.9, -93.6, 1), (-22, -95.6, 2), (-30.4, -92.4, 3), (-32.2, -87.2, 3), (-29.4, -81.6, 2.5), (-22.5, -80.8, 2)], "xz", 49.9, 55.1, "Celik", ("y", 1.1, 2))
    cikar(t, *[don(kutu((-22.6 - i * 2.4, 52.5, -80.6), (1.1, 20, 2.6), "Celik"), "Y", 0) for i in range(4)], *[kutu((-22.6 - i * 2.4, 52.5, -95.6), (1.1, 20, 2.4), "Celik") for i in range(4)]); S.ekle("Tufek_KurmaKolu", t, ad="kurmamandal")
    S.ekle("Tufek_KurmaKolu", boru((-14.6, 47.7, -87.2), (-14.6, 57.3, -87.2), 1.5, "Celik", 14, .25), ad="kurmapim")


def surgu(S):
    M = "Parlak"; S.parca("Tufek_Surgu", (0, 30, 0))
    g = torna([(-52, 10.2), (-51, 11.2), (-46, 11.2), (-44, 12.25), (70, 12.25), (71.2, 11.4), (71.2, 9.2), (85.5, 9.2), (86.2, 8.4), (92, 8.4), (92, 9.2), (100.6, 9.2), (101, 8.8), (101, 0)], M, 40, (0, 30))
    cikar(g, torna([(-60, 7.2), (-20, 7.2), (-20, 0)], M, 24, (0, 30)), kutu((0, 17.4, 14), (13, 7, 62), M, 0, 1), kutu((0, 18.0, 62), (9, 5, 26), M),
          *[don(kutu((0, 39.4, 96.9), (2.0, 4.0, 9.2), M), "Z", i * 45 + 22.5, (0, 30, 0)) for i in range(8)],
          boru((0, 30, 99.4), (0, 30, 105), 5.1, M, 24), boru((8, 32, 50), (20, 32, 50), 2.3, "Karanlik", 18), boru((8, 32, 60.5), (20, 32, 60.5), 2.3, "Karanlik", 18),
          *[don(kutu((14.2, 30, -30 + i * 5.4), (5.4, 9, 2.6), M), "Z", 8, (0, 30, 0)) for i in range(7)],
          uzat([(66, 33, 2), (75, 33, 2), (75, 44), (52, 44), (52, 38, 2)], "zy", 5.6, 12.9, M), torna([(78.5, 9.6), (78.9, 8.8), (79.8, 8.8), (80.2, 9.6)], M, 8, (0, 90)))
    # Gaz anahtarı: kurma kolunun altındaki kanalda
    gk = uzat([(-4, 41.0), (4, 41.0), (4, 44.6, 1), (-4, 44.6, 1)], "xy", 2, 40, M, .8); gb = torna([(40, 3.0), (58, 3.0), (59, 2.6)], M, 18, (0, 42.0))
    g = birles(g, gk, gb); S.ekle("Tufek_Surgu", g, ad="surgu")
    S.ekle("Tufek_Surgu", uzat([(84.5, 27.4), (100.0, 27.4), (100.0, 32.6), (84.5, 32.6)], "zy", 7.8, 9.9, "Celik", 0, .5), ad="cektirme")
    S.ekle("Tufek_Surgu", vida((0, 44.4, 10), (0, 1, 0), 2.3, "Celik", 1.0), vida((0, 44.4, 24), (0, 1, 0), 2.3, "Celik", 1.0), ad="anahtarvida")


def port_kapagi(S):
    M = "Celik"; S.parca("Tufek_PortKapagi", (16.95, 16.4, 63.0))
    # Kapalı duruş: x = 16..17.1 düzleminde, üst kenarı gövdenin pahına doğru kıvrık
    k = [(16.0, 18.4), (17.15, 18.0), (17.15, 39.4, 2), (14.9, 43.0), (13.9, 42.3), (16.0, 38.8, 1.5)]
    g = uzat(k, "xy", 25.4, 100.6, M, .4)
    for a, b_ in ((35, 57.6), (68.4, 91)): g = birles(g, boru((16.95, 16.4, a), (16.95, 16.4, b_), 1.75, M, 14, .3), kutu((16.7, 17.6, (a + b_) / 2), (1.0, 2.6, b_ - a - .6), M))
    g = birles(g, uzat([(33, 24, 2), (93, 24, 2), (93, 33.5, 2), (33, 33.5, 2)], "zy", 16.8, 17.75, M, 0, (.6, .9)), kutu((15.3, 34, 63), (2.0, 4, 7), M, .4))
    S.ekle("Tufek_PortKapagi", g, ad="kapak")


def mandal(S):
    """Sürgü bırakma: üstte tırtıklı geniş pabuç, iki kulak arasında mil, altta küçük pabuç. z ekseninde döner."""
    M = "Celik"; S.parca("Tufek_Mandal", (-16.4, -3.2, 37.0))
    g = uzat([(29.6, 9.6, 2.2), (44.6, 9.6, 2.2), (44.6, 1.2, 2), (41.6, -1.4, 1), (41.6, -7.5, 1), (43.2, -9.2, 1), (43.2, -13.2, 2), (31.0, -13.2, 2), (31.0, -9.2, 1), (32.6, -7.5, 1), (32.6, -1.4, 1), (29.6, 1.2, 2)], "zy", -17.6, -15.1, M, (.5, .5), 0)
    ust = uzat([(30.2, 9.0, 2), (44.0, 9.0, 2), (44.0, 1.6, 2), (30.2, 1.6, 2)], "zy", -19.6, -17.0, M, (1.2, 1.0), 0); cikar(ust, *[kutu((-19.9, 2.6 + i * 1.75, 36), (1.8, .85, 30), M) for i in range(4)])
    alt = uzat([(31.6, -9.6, 1), (42.6, -9.6, 1), (42.6, -12.8, 1.5), (31.6, -12.8, 1.5)], "zy", -18.6, -17.0, M, (.7, .7), 0)
    g = birles(g, ust, alt, boru((-16.6, -3.2, 28.4), (-16.6, -3.2, 45.8), 2.0, M, 14, 0)); S.ekle("Tufek_Mandal", g, ad="mandal")


def emniyet(S):
    M = "Celik"; S.parca("Tufek_Emniyet", (0, -3.8, -50.0)); y, z = -3.8, -50.0
    def kol(s, L):
        o = uzat([(z - 5.6, y - 5.6, 5.5), (z + 2, y - 5.6, 3), (z + L, y - 2.6, 1.5), (z + L + 2.2, y + 1.0, 1.5), (z + L + 1, y + 3.4, 1.2), (z + 3, y + 5.6, 3), (z - 5.6, y + 5.6, 5.5)], "zy", s * 13.1, s * 17.6, M, 0, (1.0, .9))
        return cikar(o, *[kutu((s * 18.2, y + .4, z + L - 7.6 + i * 2.2), (2.0, 20, 1.0), M) for i in range(4)], boru((s * 16.4, y, z), (s * 20, y, z), 2.3, M, 18))
    g = birles(boru((-14.5, y, z), (14.5, y, z), 4.7, M, 24), kol(-1, 19.5), kol(1, 13.5)); S.ekle("Tufek_Emniyet", g, ad="emniyet")


def tetik(S):
    M = "Celik"; S.parca("Tufek_Tetik", (0, -11.8, 8.0))
    g = uzat([(2.5, -8.0, 2), (12, -7.5, 2), (17.5, -13, 4), (20.0, -22, 8), (18.0, -32, 10), (20.4, -42.6, 3), (18.6, -45.8, 1.4), (15.6, -44.4, 2), (12.6, -34, 10), (12.2, -24, 6), (8.4, -18, 4), (3.0, -16, 2)], "zy", -3.4, 3.4, M, ("y", 1.0, 2))
    cikar(g, *[kutu((0, -21.5 - i * 2.3, 20.6), (3.6, .9, 4.4), M) for i in range(9)]); S.ekle("Tufek_Tetik", g, ad="tetik")


# ------------------------------------------------------------------ nişangah
def nisangah(S):
    M = "Optik"; S.parca("Tufek_Nisangah", (0, 65.3, 27.0)); P = "Tufek_Nisangah"
    ap, ust = 21.6, 122.6
    # Kaide: raya oturan çene
    k = uzat([(-10, 61.0, 1), (64, 61.0, 1), (64, 70, 2), (59, 74.5, 2), (-5, 74.5, 2), (-10, 70, 2)], "zy", -13.2, 13.2, M, 1.0)
    cikar(k, uzat(ayna([(8.2, 65.45), (10.95, 62.6), (10.95, 62.2), (8, 58)]), "xy", -20, 80, M))
    S.ekle(P, k, ad="kaide")
    # Gövde: altta elektronik bölmesi, üstte pencere çerçevesi (yandan bakınca yatık)
    alt = uzat([(-7, 73.5), (61, 73.5), (61, 81, 3), (55, 87.5, 3), (-1, 87.5, 3), (-7, 82, 3)], "zy", -18.5, 18.5, M, ("y", 2.2, 3))
    cer = uzat(ayna([(18, 74, 3), (24.2, 82.0, 5), (24.6, 112, 7), (19.0, ust, 5)]), "xy", -8, 66, M, 0)
    cer = kes(cer, uzat([(1.5, 72), (56, 72), (56.0, 84), (60.5, 121, 3), (58, 124.5), (16, 124.5), (12.5, 121, 3), (0.2, 88, 3)], "zy", -40, 40, M))
    g = birles(alt, cer)
    ic = ayna([(17.5, 84.8, 3.5), (21.2, 89, 4), (21.4, 111.5, 5.5), (17.0, 119.0, 4)])
    cikar(g, uzat(ic, "xy", -30, 90, M))
    # Yan kanatlarda yatık boşaltma, tepede iki basamak
    for s in (-1, 1): cikar(g, uzat([(17.0, 94, 2.5), (49.5, 94, 2.5), (53.0, 111.5, 3), (23.0, 111.5, 3)], "zy", s * 40, s * 23.5, M))
    cikar(g, *[kutu((0, 123.4, 24 + i * 5.4), (22, 2.6, 2.4), M, 0, .7) for i in range(5)])
    cikar(g, boru((21.6, 80.3, 15), (30, 80.3, 15), 8.0, M, 32), boru((20.4, 80.3, 42), (30, 80.3, 42), 5.6, M, 24), uzat([(10, 76.2, 3), (45, 76.2, 3), (45, 84.4, 3), (10, 84.4, 3)], "zy", -40, -17.6, M))
    S.ekle(P, g, ad="cerceve")
    # Merceğin oturduğu ince çelik bilezikler
    for i, z in enumerate((14.4, 50.6)):
        b = uzat(ayna([(17.7, 84.6, 3.5), (21.4, 88.9, 4), (21.6, 111.6, 5.5), (17.1, 119.2, 4)]), "xy", z - 1, z + 1, "Celik", 0); cikar(b, uzat(ayna([(17.2, 85.7, 3), (20.3, 89.4, 3.5), (20.5, 111.2, 5), (16.6, 118.0, 3.5)]), "xy", z - 5, z + 5, "Celik")); S.ekle(P, b, ad=f"bilezik{i}")
    # Pil kapağı (sağ), ayar vidaları, parlaklık düğmeleri (sol), sıkma kolu
    p = tirtik((21.7, 80.3, 15), (28.0, 80.3, 15), 7.7, M, 22, .5, .8); cikar(p, kutu((28.4, 80.3, 15), (3.0, 2.2, 10.0), M, 0, .8)); S.ekle(P, p, ad="pil")
    a = tirtik((20.5, 80.3, 42), (26.0, 80.3, 42), 5.3, M, 18, .35, .5); cikar(a, kutu((26.3, 80.3, 42), (2.2, 1.4, 7), M, 0, .5)); S.ekle(P, a, ad="ruzgar")
    for i, z in enumerate((19.0, 36.0)): S.ekle(P, uzat([(z - 6.6, 77.4, 2.2), (z + 6.6, 77.4, 2.2), (z + 6.6, 83.4, 2.2), (z - 6.6, 83.4, 2.2)], "zy", -19.4, -17.0, "Lastik", (.8, .7), 0), ad=f"dugme{i}")
    c = uzat([(2, 60.6, 1.5), (52, 60.6, 1.5), (52, 71.2, 2), (2, 71.2, 2)], "zy", 13.4, 17.2, M, 0, 1.0); cikar(c, kutu((12.6, 64, 27), (6, 5.0, 70), M)); S.ekle(P, c, ad="cene")
    for z in (12.5, 41.5):
        S.ekle(P, vida((17.0, 66.4, z), (1, 0, 0), 4.6, "Celik", 2.8, "yildiz", 24), ad=f"cv{z}"); S.ekle(P, boru((-14.4, 66.4, z), (-12.6, 66.4, z), 3.0, "Celik", 6, .4), ad=f"cs{z}")
    for s in (-1, 1):
        S.ekle(P, vida((s * 24.05, 88.6, 9.6 if s < 0 else 49), (s, 0, 0), 2.1, "Celik", .7, "yildiz", 16), ad=f"yv{s}")


def cam(S):
    S.parca("Tufek_Cam", (0, 101.0, 32.0)); k = ayna([(17.1, 85.8, 3), (20.2, 89.5, 3.5), (20.4, 111.1, 5), (16.5, 117.9, 3.5)])
    return [uzat(k, "xy", z - .35, z + .35, "Optik") for z in (14.4, 50.6)]


# ------------------------------------------------------------------ şarjör ve fişek
FT = [(12, 108.6), (-34, 107.8), (-75, 108.2), (-115, 114.8), (-158, 128.6), (-177, 136.2)]      # ön kenar (y, z)
BT = [(12, 48.2), (-30, 48.4), (-75, 50.4), (-118, 56.2), (-165, 69.4), (-193, 79.6)]           # arka kenar


def _egri(T, t):
    y = T[0][0] + (T[-1][0] - T[0][0]) * t; return y, float(_ara([(a, b, 0) for a, b in T], y)[0])


def mt(t, u):
    """Şarjör yüzü: t 0 üst, 1 alt; u 0 arka, 1 ön -> (z, y)."""
    yf, zf = _egri(FT, t); yb, zb = _egri(BT, t); return zb + (zf - zb) * u, yb + (yf - yb) * u


def sarjor(S):
    M = "PolSiyah"; S.parca("Tufek_Sarjor", (0, -30.0, 77.5)); P = "Tufek_Sarjor"
    def kesit(t, w=11.3, p=0.0):
        (z0, y0), (z1, y1) = mt(t, 0), mt(t, 1); d = np.array([z1 - z0, y1 - y0]); L = np.linalg.norm(d); d /= L; h = halka([(p, -w, 2.6), (L - p, -w, 4.0), (L - p, w, 4.0), (p, w, 2.6)], 0, 3); return [(q[1], y0 + d[1] * q[0], z0 + d[0] * q[0]) for q in h]
    ts = [0, .12, .2, .28, .36, .44, .52, .60, .68, .76, .84, .92, 1.0]; g = halkalar([kesit(t) for t in ts], M)
    # Yuvaya girmeyen kısımda durdurma çıkıntısı
    g = birles(g, halkalar([kesit(.418, 11.4, 0), kesit(.425, 12.5, -1.1), kesit(.452, 12.5, -1.1), kesit(.462, 11.4, 0)], M))
    # Yanlarda uçları yatık cepler
    K = []
    for i in range(5):
        for u0, u1 in ((.10, .47), (.55, .90)):
            t0, t1 = .487 + i * .089, .487 + i * .089 + .066; e = .035
            for s in (-1, 1): K.append(uzat([(*mt(t0 - e, u1), 1.6), (*mt(t0 + e * .2, u0), 1.6), (*mt(t1 + e * .2, u0), 1.6), (*mt(t1 - e, u1), 1.6)], "zy", s * 20, s * 10.55, M, 0, (.01, .01)))
    cikar(g, *K)
    # Sırtta ve önde kavrama olukları
    for i in range(9):
        t = .50 + i * .047
        for u in (0, 1): z, y = mt(t, u); cikar(g, kutu((0, y, z + (-.2 if u == 0 else .2)), (13, 2.6, 2.4), M, 0, .8))
    # Ağız: besleme dudakları, içerisi boş
    cikar(g, uzat([(-9.8, 49.7, 1.5), (9.8, 49.7, 1.5), (9.8, 106.6, 3.4), (-9.8, 106.6, 3.4)], "xz", -12, 14, M), kutu((0, 10.5, 103), (14, 9, 16), M),
          *[uzat([(63, 2, 2), (101, 2, 2), (101.5, -52, 2), (64, -48, 2)], "zy", s * 20, s * 10.8, M) for s in (-1, 1)], *[kutu((s * 11.3, -11.5, 56), (1.8, 5.5, 7), M, 0, .8, "zy") for s in (-1, 1)])
    g = birles(g, *[uzat([(s * 11.2, 5.5), (s * 11.2, 12), (s * 8.4, 12), (s * 4.9, 8.8), (s * 5.4, 8.0), (s * 9.6, 8.0)], "xy", 50, 88, M, .3) for s in (-1, 1)])
    S.ekle(P, g, ad="sarjor")
    # Taban
    def tab(d, h): (z0, y0), (z1, y1) = mt(1.0, 0), mt(1.0, 1); e = np.array([z1 - z0, y1 - y0]); L = np.linalg.norm(e); e /= L; nn = np.array([e[1], -e[0]]); nn = nn if nn[1] < 0 else -nn; return [(q[1], y0 + e[1] * q[0] + nn[1] * h, z0 + e[0] * q[0] + nn[0] * h) for q in halka([(-1.6 + d, -14.0 + d, 4), (L + 3.4 - d, -14.0 + d, 5), (L + 3.4 - d, 14.0 - d, 5), (-1.6 + d, 14.0 - d, 4)], 0, 4)]
    b = halkalar([tab(.8, -5.4), tab(0, -4.6), tab(0, 2.2), tab(1.4, 3.8)], M); (za, ya), (zb, yb) = mt(1.0, .5), mt(1.0, .5)
    S.ekle(P, b, ad="taban2")
    S.ekle(P, uzat([(50.2, -7.6), (50.2, -11.6), (102.6, -11.6), (102.6, -8.6), (92, -7.0)], "zy", -9.4, 9.4, "Aksan", .5), ad="gerdel")
    S.ekle(P, fisek((-3.9, -3.2, 50.0), 10), ad="ikincifisek")


def fisek(p, n=18, mermi=True, M=None):
    pr = [(0, 0), (0, 4.4), (.4, 4.8), (1.2, 4.8), (1.6, 4.25), (2.8, 4.25), (3.4, 4.75), (36.4, 4.52), (39.6, 3.24), (44.6, 3.22)]
    if mermi: g = torna(pr + [(44.6, 2.86), (47, 2.84), (50, 2.5), (52.6, 1.85), (55.0, .95), (56.2, .4), (56.4, 0)], "Pirinc", n)
    else: g = torna(pr + [(44.7, 2.9), (39.8, 2.9), (36.6, 4.1), (30, 4.0), (30, 0)], "Pirinc", n)
    if mermi:
        me = g.data
        for f in me.polygons:
            if f.center.z > 44.62 and f.center.xy.length < 3.0: f.material_index = NO["Bakir"]
    cikar(g, torna([(-1, 2.3), (.18, 2.3), (.18, 2.0), (.05, 1.7), (.05, 0)], "Pirinc", 14)); M = M or Matrix.Translation(p); g.data.transform(M); return g


def mermi(S):
    S.parca("Tufek_Mermi", (3.0, 4.2, 77.0)); S.ekle("Tufek_Mermi", fisek((3.0, 4.2, 49.9), 16), ad="mermi")


def kovan(S):
    S.parca("Kovan_Tufek", (0, 0, 0)); S.ekle("Kovan_Tufek", fisek((0, 0, -22), 12, False), ad="kovan")


def kur(yalniz=None):
    S = Silah(); S.parca("Tufek_Govde", (0, 0, 0))
    for f in (ust_govde, alt_govde, kabza, dipcik, el_kundagi, namlu, nisan_katlanir, kurma_kolu, surgu, port_kapagi, mandal, emniyet, tetik, nisangah, sarjor, mermi, kovan):
        if yalniz and f.__name__ not in yalniz: continue
        import time; t = time.time(); f(S); print("KURULDU", f.__name__, round(time.time() - t, 1), flush=True)
    S.cam = cam(S); return S


# Doku yoğunluğu: oyuncunun hiç görmediği dipçik düşük, göz önündeki gövde ve nişangah yüksek
YOGUNLUK = {"dipcik": .62, "taban": .5, "boru": .7, "kabza": .85, "tapa": .6, "kundak": .92, "namlu": .8, "Tufek_Sarjor": .85, "ust": 1.12, "alt": 1.05, "Tufek_Nisangah": 1.12, "Tufek_KurmaKolu": 1.2, "Tufek_Mandal": 1.3, "Tufek_Emniyet": 1.3, "Kovan_Tufek": .8, "gaztupu": .3}
SABIT = ("Tufek_Nisangah", "Tufek_Mandal", "Tufek_Emniyet", "Tufek_Tetik")


def uzak():
    """Üçüncü şahıs modeli: tek mesh, aynı siluet, ayrıntı dokudan gelir."""
    M = "Eloksal"; L = []
    L.append(uzat(ayna([(15.6, 13.7), (15.8, 36.0), (11.6, 47.5), (8.8, 52), (8.8, 57)]), "xy", -77.6, 131.4, M, (.8, .8)))
    L.append(uzat(ayna([(17.6, 13.9), (17.6, 36.6), (12.9, 49.0), (8, 51)]), "xy", 110.5, 131.4, M, (1.6, 1.2)))
    L.append(uzat([(0, 13.9), (17.3, 13.9), (17.3, 40.5), (12.4, 48.2), (0, 48.2)], "xy", 19, 108, M, (3.0, 2.2)))
    L.append(uzat([(12, 18.5), (24.8, 15.2), (25.0, 10.5), (12, -14)], "xz", 22.5, 43, M, 1.4)); L.append(boru((9, 34.5, -4), (24, 34.5, -37), 7.2, M, 10)); L.append(boru((22, 34.5, -33), (26.9, 34.5, -43.5), 5.4, M, 8))
    ray = ayna([(7.7, 54.4), (7.7, 59.3), (10.5, 61.9), (10.5, 62.3)]); L.append(uzat(ray, "xy", -77, 402, M))
    L += [uzat(ayna([(10.5, 62.2), (7.9, 65.3)]), "xy", z - 2.6, z + 2.6, M) for z in range(-68, 402, 10)]
    g = uzat([(-92, 13.35), (-92, -6), (-83, -15), (-72, -21), (39, -22.5), (43, -38), (113, -38), (118.5, -16), (127.5, -9), (127.5, 13.35)], "zy", -12.9, 12.9, M, 1.2); L.append(g)
    L.append(uzat([(39.5, 13.35), (39.5, -57), (116.6, -64), (116.6, 13.35)], "zy", -15.3, 15.3, M, 1.5)); L.append(uzat([(37.2, -53.5), (38.0, -63), (114.8, -70.2), (120.6, -59.5)], "zy", -17.2, 17.2, M, 1.8)); L.append(uzat(sekizgen(17.3, 30.6), "xy", -96, -78.0, M, 1.0))
    k = uzat([(-7, -20), (-1.5, -44), (3.5, -52.5), (12, -55.2), (33, -56.8), (42.5, -51), (43, -20)], "zy", -5.8, 5.8, M, 1.2); cikar(k, uzat([(1.5, -21.0), (4.3, -44), (11, -51.2), (32, -52.8), (38.6, -47.5), (39.2, -21.0)], "zy", -20, 20, M)); L.append(k)
    L.append(uzat([(3, -9), (17.5, -13), (20.0, -22), (18.0, -32), (20.4, -42.6), (16, -45.0), (12.2, -28), (8.4, -18)], "zy", -3.4, 3.4, "Celik", .6))
    ys = [-16, -25, -36, -50, -66, -84, -104, -127]; L.append(halkalar([_kesit(y, *_ara(KABZA, y), n=18) for y in ys], "PolKum")); L.append(uzat([(-60, -14), (-83, -14.5), (-79, -21), (-68, -25), (-59, -34)], "zy", -9.5, 9.5, "PolKum", 2.0))
    L.append(torna([(-240, 14.6), (-105, 14.6), (-105, 17.8), (-95, 17.8)], M, 14, (0, 30)))
    L.append(uzat(ayna([(9, 7.5), (17.0, 13), (18.6, 30), (17.2, 40), (9.8, 47.6)]), "xy", -141, -268, "PolKum", 2.2, 0))
    a = uzat([(-150, 14), (-160, 5), (-204, -36), (-240, -67.5), (-267, -71.5), (-267, 14)], "zy", -14.2, 14.2, "PolKum", 2.5); cikar(a, uzat([(-190.5, -4.5), (-215, -28.5), (-238, -48), (-248.5, -48), (-248.5, -4.5)], "zy", -40, 40, "PolKum")); L.append(a)
    L.append(uzat([(-267.4, 50.0), (-267.4, -74.5), (-279.5, -71.5), (-283.8, -30), (-284.0, 10), (-279.5, 48.0)], "zy", -18.4, 18.4, "Lastik", 3.5)); L.append(uzat([(-143.5, 10), (-144.5, -1), (-150, -6.5), (-161.5, -5.5), (-157, 8)], "zy", -7.6, 7.6, "PolSiyah", 1))
    h = uzat(sekizgen(23.84, 31.5), "xy", 133.0, 402.0, "Serakot", 1.0); cikar(h, uzat(sekizgen(21.2, 31.5), "xy", 136, 430, "Serakot"), uzat([(404.4, 70), (391, 0), (430, 0), (430, 70)], "zy", -40, 40, "Serakot"))
    def yr(z, W, H, aci): return don(uzat([(p[0], p[1]) for p in egik(z, 31.5, W, H)], "zy", 16, 30, "Serakot"), "Z", aci, (0, 31.5, 0))
    cikar(h, *[cift(yr(186.5 + i * 43.5, 32, 7.2, 0)) for i in range(5)], *[cift(yr(192 + i * 43, 32, 7.2, -45)) for i in range(5)], *[yr(186.5 + i * 43.5, 32, 7.2, -90) for i in range(5)], *[cift(yr(176.5 + i * 21.75, 10.5, 7.0, 45)) for i in range(10)]); L.append(h); L.append(uzat([(136.5, 11), (138, 2.6), (161, 2.6), (166.5, 11)], "zy", -9.5, 9.5, "Serakot", 1.0))
    L.append(torna([(130, 10), (300, 9.4), (300, 11), (322, 11), (322, 8.6), (480, 8.6), (488, 8.0), (488, 10.4), (491, 10.4), (491.8, 11.3), (549.6, 11.4), (552, 9.6), (552, 6.5), (535, 6.5), (535, 0)], "Celik", 16, (0, 30)))
    for z, y in ((-62, 1), (384, -1)): L.append(uzat([(z - 13, 62.0), (z + 13, 62.0), (z + 13, 69.4), (z + 9, 72.6), (z - 9, 72.6), (z - 13, 69.4)], "zy", -11.6, 11.6, "Optik", 1.0))
    L.append(uzat([(-7, -78.4), (7, -78.4), (11, -80.6), (24, -82.6), (27.4, -87.4), (25.0, -93.2), (12, -95.6), (-12, -95.6), (-30.0, -93.2), (-32, -87.4), (-28, -82.0), (-11, -80.6)], "xz", 48.0, 57.0, M, 1.2))
    L.append(uzat([(-10, 61.0), (64, 61.0), (64, 70), (59, 74.5), (-5, 74.5), (-10, 70)], "zy", -13.2, 15.5, "Optik", 1.0)); L.append(uzat([(-7, 73.5), (61, 73.5), (61, 81), (55, 87.5), (-1, 87.5), (-7, 82)], "zy", -18.5, 18.5, "Optik", 1.8))
    c = kes(uzat(ayna([(18, 74), (24.2, 82.0), (24.6, 112), (19.0, 122.6)]), "xy", -8, 66, "Optik"), uzat([(1.5, 72), (56, 72), (56.0, 84), (60.5, 121), (58, 124.5), (16, 124.5), (12.5, 121), (0.2, 88)], "zy", -40, 40, "Optik")); cikar(c, uzat(ayna([(17.5, 84.8), (21.2, 89), (21.4, 111.5), (17.0, 119.0)]), "xy", -30, 90, "Optik")); L.append(c); L.append(boru((22, 80.3, 15), (28, 80.3, 15), 7.7, "Optik", 12, 0, .6)); L.append(boru((22, 80.3, 42), (26, 80.3, 42), 5.3, "Optik", 10))
    def kst(t, w=11.3): (z0, y0), (z1, y1) = mt(t, 0), mt(t, 1); return [(-w, y0, z0), (w, y0, z0), (w, y1, z1), (-w, y1, z1)]
    L.append(halkalar([kst(t) for t in (.40, .5, .6, .7, .8, .9, 1.0)], "PolSiyah")); (z0, y0), (z1, y1) = mt(1.0, 0), mt(1.0, 1); L.append(halkalar([[(-14, y0 + 2, z0 - 2), (14, y0 + 2, z0 - 2), (14, y1 + 3, z1 + 3), (-14, y1 + 3, z1 + 3)], [(-13.4, y0 - 5, z0 - 0), (13.4, y0 - 5, z0 - 0), (13.4, y1 - 4, z1 + 4.6), (-13.4, y1 - 4, z1 + 4.6)]], "PolSiyah"))
    L.append(uzat([(29.6, 9.6), (44.6, 9.6), (43.2, -13.2), (31.0, -13.2)], "zy", -18.8, -14, "Celik", .6)); L.append(uzat([(-55.6, -9.4), (-28.5, -6.4), (-28.5, -.4), (-55.6, 1.8)], "zy", -17.6, 17.6, "Celik", .8)); L.append(boru((11, -11.5, 35.5), (17, -11.5, 35.5), 5.3, "Celik", 10))
    return L
