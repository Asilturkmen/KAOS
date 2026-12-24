"""DAÜ otobüsü: Otokar Kent 290LF (12,0 x 2,55 x 3,17 m, dingil arası 5,9 m). Kaynak: DAÜ'nün 2015 ve 2025 fotoğrafları. Sol trafik: kapılar solda, direksiyon sağda."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaporta import *
import kaporta
P = kaporta.P; cikartma = kaporta.cikartma
ZO, ZA, ZB, ZE = 2.95, -2.95, 5.22, -6.17   # ön ve arka dingil, düz gövdenin iki ucu
TY = .478; YAN = 1.275


def kesit(z): return [(0, .30, 0, 0), (1.10, .30, .08, 0), (YAN, .40, .10, .004), (YAN, 1.40, .02, .006), (1.245, 2.80, .10, 0), (1.12, 3.0, .22, .012), (0, 3.045, 0, 0)]


def kabuk(q):
    zl = np.linspace(ZE, ZB, (28, 9, 4)[q]); on = (.43, 1.5, 4.6, (10, 5, 3)[q], Egri((.3, .90), (.55, 1.0), (1.2, .985), (2.0, .92), (3.05, .74))); ar = (.18, 1.5, 6, (6, 3, 2)[q], Egri((.3, .8), (.6, 1.0), (1.5, 1.0), (3.05, .82)))
    return Govde.kesitten(zl, kesit, on=on, arka=ar, yay=(4, 2, 1)[q], ara=[(4, 2, 1)[q], 1, (5, 2, 1)[q], (6, 3, 1)[q], 1, (6, 3, 1)[q]], mat="Sari")


def z_(px):
    """Yan fotoğraftaki yatay piksel -> z (arka taraf perspektifte kısaldığı için açılır)."""
    z = 2.95 - (px - 500) / 87.8; return z if z > -2.95 else -2.95 + (z + 2.95) * 1.185


KAPILAR = dict(On=(z_(412), z_(286), .335, 2.50), Orta=(z_(801), z_(682), .335, 2.44))   # z0, z1, alt, üst
CAMLAR = [(z_(557), z_(420)), (z_(678), z_(563)), (z_(939), z_(806)), (z_(1085), z_(945)), (z_(1161), z_(1091))]


def govde(q=0):
    g = kabuk(q); ince = q == 0
    # ---- iki yanda ortak: tekerlek boşluğu, renkler, camlar
    alt = lambda z: .30
    for zc in (ZO, ZA): g.kes(daire(zc, TY + .02, .665, 40 if ince else 16, 0, 360), "yan", mat="Siyah", alan=(0, .9, 9)); g.kes(daire(zc, TY + .02, .60, 40 if ince else 16), "yan", mat="Bosluk", alan=(0, .9, 9))
    # lacivert şerit: arkaya doğru çapraz yükselip incelir
    kd = [(ZB + .02, .85), (z_(944), .85), (z_(984), 1.225), (-6.6, 1.225), (-6.6, 1.385), (ZB + .02, 1.385)]; g.kes(kd, "yan", mat="Lacivert", yalniz="Sari", alan=(2, ZE - .02, ZB + .01)); g.kes(kd, "yan", mat="Siyah", yalniz="Siyah")
    g.kes(dik(-6.10, 1.385, ZB + .02, 2.80), "yan", mat="SiyahParlak", esik=.2); g.boya("Beyaz", lambda m, n: (m[:, 1] > 2.80) & (m[:, 2] < ZB + .05), ("Sari", "SiyahParlak")); g.kes(dik(-6.5, 1.52, -6.10, 2.86), "yan", mat="Beyaz", esik=.02)
    # A direği: beyaz, altı sarı
    g.kes(dik(ZB + .02, 1.23, ZB + .17, 2.95), "yan", mat="Beyaz", esik=.02)
    # ---- ön yüz
    ust = [(0, 3.1), (1.4, 3.1), (1.4, 1.62), (1.225, 1.40), (1.17, 1.30), (.70, .74), (0, .70)]; g.kes(ust, "on", mat="SiyahParlak", esik=.02, alan=(2, ZB + .01, 9), yalniz="Sari"); g.kes([(0, 1.17), (1.09, 1.17), (1.15, 1.32), (1.165, 2.38), (0, 2.40)], "on", mat="Cam", esik=.12, alan=(2, ZB + .05, 9))
    g.kes([(0, .715), (.71, .755), (1.05, 1.165), (1.12, 1.06), (.93, .80), (.74, .585), (0, .53)], "on", mat="Lacivert", esik=.10, alan=(2, ZB, 9)) if False else g.kes([(0, .70), (.70, .74), (1.02, 1.12), (1.10, 1.02), (.72, .56), (0, .50)], "on", mat="Lacivert", esik=.10, alan=(2, ZB, 9))
    far = yuvarla([(.735, .575), (1.10, 1.03), (1.215, .985), (1.17, .70), (1.02, .575)], .04, 3); g.kes(far, "on", mat="FarKoyu", esik=.03, alan=(2, ZB - .1, 9))
    if ince: g.derz(far, "on", .018, "SiyahParlak", esik=.03, alan=(2, ZB - .1, 9)); g.cizgi([(0, .335 + .0), (1.2, .335)], "on", .012, esik=.05, alan=(2, ZB, 9)); g.cizgi([(0, 2.40), (1.18, 2.38)], "on", .02, "Derz", esik=.05, alan=(2, ZB, 9)); g.kes(yuvarla(dik(.82, .385, .93, .45), .03, 3), "on", mat="FarCam", esik=.03); g.kes(yuvarla(dik(0, .345, .40, .40), .0), "on", mat="Siyah", esik=.05)
    # ---- arka yüz
    A = dict(alan=(2, -9, ZE + .02)); g.kes([(0, 1.56), (1.02, 1.56), (1.05, 2.80), (.92, 2.93), (0, 2.95)], "arka", mat="SiyahParlak", esik=.1, **A); g.kes([(1.02, 1.56), (1.4, 1.56), (1.4, 3.1), (0, 3.1), (0, 2.95), (.92, 2.93), (1.05, 2.80)], "arka", mat="Beyaz", esik=.02, **A)
    if ince:
        for y, m in ((1.26, "Stop"), (1.11, "Stop"), (.96, "GeriVites"), (.81, "Sinyal")): g.kes(daire(1.10, y, .072, 18), "arka", mat="SiyahParlak", esik=.02, **A); g.kes(daire(1.10, y, .058, 18), "arka", mat=m, esik=.02, **A)
        g.derz([(-.01, .60), (.88, .60), (.88, 1.50), (-.01, 1.50)][0:4], "arka", .012, **A); g.kes(dik(0, .63, .33, .80), "arka", mat="Siyah", **A); g.cizgi([(0, .50), (1.2, .50)], "arka", .012, **A)
        # yan gövde panelleri
        for z in (z_(560), z_(942), z_(1086), z_(1163)): g.cizgi([(z, .33), (z, 1.385)], "yan", .010, alan=(0, .9, 9), yalniz=("Sari", "Lacivert"))
        g.cizgi([(z_(1088), .72), (z_(1262), .72)], "yan", .010, yalniz="Sari"); g.derz(dik(z_(941), .345, z_(874), .72), "yan", .010, yalniz=("Sari",)); g.cizgi([(ZB, .335), (ZE, .335)], "yan", .012, "Siyah", yalniz="Sari")
    for z0, z1 in CAMLAR: g.kes(yuvarla(dik(z0 + .015, 1.42, z1 - .015, 2.62), .05, 3 if ince else 1), "yan", mat="Cam", yalniz="SiyahParlak")
    if ince:
        for z in [c[0] for c in CAMLAR] + [z_(1163)]: g.cizgi([(z - .03, 1.39), (z - .03, 2.80)], "yan", .010, yalniz="SiyahParlak")
        g.cizgi([(z_(1085), 2.28), (z_(945), 2.28)], "yan", .02, "Siyah", yalniz="Cam")
    g.gom("Bosluk", .0) if False else None; g.dudak("X", .1) if False else None
    g.boya("Beyaz", lambda m, n: (m[:, 1] > 2.7) & (n[:, 1] >= .72), ("Sari", "SiyahParlak"))
    g.aynala()
    # ---- yalnız sağ (kapısız, şoför) yanı: ön doldurma camı ve boydan cam
    g.kes(yuvarla(dik(z_(412), 1.30, ZB - .16, 2.60), .06, 3), "sag", mat="Cam", yalniz=("SiyahParlak", "Lacivert", "Sari"))
    if ince: g.derz(yuvarla(dik(z_(412), 1.30, ZB - .16, 2.60), .06, 3), "sag", .014, "Siyah"); g.kes(yuvarla(dik(z_(680) + .02, 1.42, z_(803) - .02 + .1, 2.62), .05, 3) if False else yuvarla(dik(z_(803) + .015, 1.42, z_(680) - .015, 2.62), .05, 3), "sag", mat="Cam", yalniz="SiyahParlak")
    # ---- yalnız sol yan: iki kapı
    for ad, (z0, z1, y0, y1) in KAPILAR.items():
        g.kes(yuvarla(dik(z0 - .045, y0 - .035, z1 + .045, y1 + .09), .05, 3), "sol", mat="Siyah", esik=.03); m = (z0 + z1) / 2
        for k, (a, b) in enumerate(((m, z1), (z0, m))):
            p = f"Kapi{ad}{'AB'[k]}"
            if q: g.kes(dik(a + .05, y0 + .07, b - .05, y1 - .06), "sol", mat="Cam", esik=.03); continue
            g.kes(dik(a + .004, y0, b - .004, y1), "sol", mat="Plastik", parca=p, esik=.03); g.kes(yuvarla(dik(a + .05, y0 + .07, b - .05, y1 - .06), .03, 3), "sol", mat="Cam", esik=.03)
    if ince:   # motor havalandırması
        for a, b, y0, y1 in ((z_(1226), z_(1167), 1.44, 2.30), (z_(1252), z_(1233), 1.90, 2.30)):
            for w in ("sol",): g.kes(dik(a, y0, b, y1), w, mat="Siyah"); 
    for zc in (ZO, ZA): pass
    return g


def tekerlek(ad="OtobusTeker", q=0):
    """Dış yüzü +x'e bakan otobüs tekeri: 10 delikli çelik jant, bijon halkası."""
    n = (28, 20, 8)[q]; w = .28; t = Toplayici()
    if q < 2:
        torna([(.44, -w / 2), (TY, -w / 2 + .03), (TY, w / 2 - .03), (.44, w / 2), (.315, w / 2 - .005)] if q else [(.30, -w / 2 + .01), (.44, -w / 2), (TY - .015, -w / 2 + .03), (TY, -w / 2 + .06), (TY, w / 2 - .06), (TY - .015, w / 2 - .03), (.44, w / 2), (.315, w / 2 - .005)], "Lastik", n=n, rot=(0, 0, -90)); torna([(.318, w / 2 - .09), (.318, w / 2 - .004), (.20, w / 2 - .05), (.15, w / 2 + .014), (0, w / 2 + .05)] if q else [(.318, w / 2 - .004), (.322, w / 2 + .004), (.30, w / 2 + .004), (.285, w / 2 - .03), (.27, w / 2 - .06), (.20, w / 2 - .035), (.165, w / 2 - .02), (.16, w / 2 + .012), (.085, w / 2 + .016), (.08, w / 2 + .05), (0, w / 2 + .055)], "Jant", n=n, rot=(0, 0, -90))
        if q == 0:
            for i in range(10): a = i / 10 * math.tau; silindir((w / 2 - .05, math.cos(a) * .235, math.sin(a) * .235), (w / 2 - .036, math.cos(a) * .235, math.sin(a) * .235), .026, "Derz", n=8); a += .314; silindir((w / 2 + .008, math.cos(a) * .125, math.sin(a) * .125), (w / 2 + .034, math.cos(a) * .125, math.sin(a) * .125), .013, "Krom", n=6)
        if q == 0: torna([(0, -w / 2 + .05), (.31, -w / 2 + .05), (.31, -w / 2 + .01)], "Siyah", n=n, rot=(0, 0, -90))
    t.parcalar(); return t


FARLAR = ((1.05, .84, .085), (.935, .69, .068))


def ekler(q=0, g=None):
    """Gövdeye yapışan her şey: ayna, silecek, klima, ızgara, yazılar, alt takım."""
    b = "Beyaz"
    # çatı: klima, arka radyatör kamburu
    if q < 2:
        with yer(0, 3.02, z_(652)): levha([(-1.42, 0), (-1.10, .17), (-.95, .20), (1.15, .20), (1.38, .06), (1.40, 0)], 1.55, b, rot=(0, -90, 0), r=.03)
        with yer(0, 2.98, 0): levha([(z_(1118), 0), (z_(1160), .16), (z_(1180), .175), (-6.20, .15), (-6.31, .02), (-6.31, -.02)], 2.16, b, rot=(0, -90, 0), r=.03); kutu((0, .075, z_(1136)), (1.9, .10, .06), "Siyah", rot=(-32, 0, 0))
        for z in (z_(500), z_(880)): kutu((0, 3.05, z), (.72, .06, .72), "BeyazMat", r=.02)
    else: kutu((0, 3.09, z_(652)), (1.5, .16, 2.6), b, r=0); kutu((0, 3.05, -5.4), (2.1, .16, 1.6), b, r=0)
    if q == 1:   # uzaktan okunan yazılar
        Y = 1.283; cikartma("dogu", (-Y, 1.185, (z_(505) + z_(640)) / 2), 1.56, -90, boy=.235); cikartma("uni", (-Y, 1.125, (z_(820) + z_(938)) / 2), 1.40, -90, boy=.375); cikartma("eng", (Y, 1.12, .95), 3.05, 90, boy=.40); cikartma("okul", (0, .90, 5.660), 1.28, 0, boy=.235); cikartma("led_on", (0, 2.60, 5.590), 1.62, 0, boy=.235, rx=-7); cikartma("plaka0", (0, .425, 5.662), .50, 0, boy=.115); cikartma("plaka0a", (0, .715, -6.362), .50, 180, boy=.115)
        for s in (-1, 1): cikartma("logo", (s * Y, .965, z_(1127)), .46, s * 90, disk=True)
    # alt takım
    kutu((0, .40, 0), (2.2, .16, 11.0), "Siyah", r=0)
    for zc in (ZO, ZA):
        if q == 0: P.torna([(.60, -.45), (.60, 0)], "Siyah", c=(1.245, TY + .02, zc), n=30, rot=(0, 0, -90)) if False else None
        for s in (-1, 1): kutu((s * .86, TY + .16, zc), (.06, .9, 1.30), "Siyah", r=0)
    if q > 1: return
    # aynalar: tavandan sarkan kulak aynası
    for s in (-1, 1):
        boru([(s * 1.13, 2.62, ZB + .16), (s * 1.26, 2.66, ZB + .33), (s * 1.33, 2.62, ZB + .46), (s * 1.34, 2.50, ZB + .47)], .032, "Siyah", n=8, ara=3); kutu((s * 1.35, 2.20, ZB + .47), (.24, .58, .15), "Siyah", r=.05, seg=2); kutu((s * 1.35, 2.20, ZB + .393), (.19, .50, .01), "Ayna", r=.004)
        kutu((s * 1.17, .185, ZO - .72), (.26, .34, .02), "Siyah", r=.004); kutu((s * 1.12, .20, ZA - .72), (.30, .30, .02), "Siyah", r=.004)
        for z in (z_(433), z_(657), z_(866), z_(1074), -5.9): kutu((s * 1.283, .46, z), (.012, .035, .10), "Turuncu", r=.004)
        kutu((s * 1.284, .70, z_(431)), (.02, .05, .14), "Sinyal", r=.01)
    if q: return
    on = 5.648
    for s in (-1, 1):   # far mercekleri
        for x, y, r in FARLAR: h, n = g.isin((s * x, y, 8), (0, 0, -1)); d = math.degrees(math.atan2(n[0], n[2])); top(h, (r, r, .022), "Krom", n=16, rot=(0, d, 0)); top(h + n * .008, (r * .74, r * .74, .024), "FarCam", n=14, rot=(0, d, 0))
        h, n = g.isin((s * 1.165, .86, 8), (0, 0, -1)); kutu(h, (.03, .15, .03), "Sinyal", r=.01, rot=(0, s * 55, 0))
    for s, x in ((-1, -.30), (1, .62)):   # silecekler
        boru([(x + .12, 1.10, on + .022), (x - .25, 1.16, on + .035), (x - .52, 1.20, on + .02)], .013, "Siyah", n=6, ara=2); boru([(x - .92, 1.24, on - .005), (x - .5, 1.215, on + .012), (x - .1, 1.20, on + .016)], .010, "Lastik", n=5, ara=2)
    cikartma("okul", (0, .90, on + .008), 1.28, 0, boy=.235); cikartma("otokar", (0, 1.095, on + .008), .36, 0); cikartma("onyazi", (0, .605, on + .010), .92, 0, boy=.125); cikartma("plaka0", (0, .425, on + .012), .50, 0, boy=.115); cikartma("led_on", (0, 2.60, on - .070), 1.62, 0, boy=.235, rx=-7)
    cikartma("kart", (-.34, 1.36, on - .02), .28, 0, boy=.21)
    ar = -6.352; cikartma("plaka0a", (0, .715, ar - .006), .50, 180, boy=.115); cikartma("led_arka", (-.52, 2.48, ar - .012), .42, 180, boy=.2); cikartma("otokar", (-.72, 1.66, ar - .006), .42, 180)
    for i in range(13): kutu((.52, 1.72 + i * .075, ar - .006), (.74, .035, .03), "Siyah", r=.004, rot=(28, 0, 0))
    kutu((.52, 2.17, ar - .001), (.86, 1.06, .008), "Derz", r=.002); kutu((0, 1.0, ar - .012), (.14, .06, .03), "Siyah", r=.01); kutu((0, 2.905, ar + .05), (.5, .05, .03), "Stop", r=.01)
    # yan ızgara ve yazılar
    for a, b_, y0, y1 in ((z_(1226), z_(1167), 1.44, 2.30), (z_(1252), z_(1233), 1.90, 2.30)):
        for i in range(int((y1 - y0) / .062)): kutu((-1.268, y0 + .03 + i * .062, (a + b_) / 2), (.022, .026, b_ - a - .02), "Plastik", r=.003, rot=(0, 0, 24))
    Y = 1.281; cikartma("dogu", (-Y, 1.185, (z_(505) + z_(640)) / 2), 1.56, -90, boy=.235); cikartma("uni", (-Y, 1.125, (z_(820) + z_(938)) / 2), 1.40, -90, boy=.375); cikartma("kent", (-Y, 1.335, z_(462)), .60, -90, boy=.07); cikartma("eng", (Y, 1.12, .95), 3.05, 90, boy=.40)
    for s in (-1, 1): cikartma("logo", (s * Y, .965, z_(1127)), .46, s * 90, disk=True)
    cikartma("yaya", (-Y, 1.09, z_(430)), .15, -90, disk=True); cikartma("engelli", (-Y, 1.12, z_(811)), .15, -90, disk=True); cikartma("yaya", (-1.03, 1.27, on - .115), .15, -30, disk=True); cikartma("engelli", (-.86, 1.27, on - .06), .15, -22, disk=True)
    for z in (z_(430), z_(664)): silindir((-1.27, 1.26, z), (-1.295, 1.26, z), .045, "Turuncu", n=14); silindir((-1.29, 1.26, z), (-1.298, 1.26, z), .026, "Krom", n=12)
    for z in (z_(907), z_(1125), z_(1207)): [kutu((s * 1.279, .42, z), (.012, .05, .12), "Siyah", r=.01) for s in (-1, 1)]
    kutu((-1.278, .325, z_(349)), (.02, .03, 1.45), "Krom", r=.004); kutu((-1.278, .325, z_(741)), (.02, .03, 1.36), "Krom", r=.004)


def ic(q=0):
    """Sade iç mekân: zemin, tavan, mavi koltuklar, sarı tutamaklar, şoför mahalli."""
    kutu((0, .37, -.3), (2.40, .04, 11.2), "Zemin", r=0); kutu((0, 2.86, -.3), (2.30, .03, 11.0), "Tavan", r=0); kutu((0, 1.6, -6.02), (2.4, 2.5, .06), "IcKaplama", r=0); kutu((0, .72, -5.0), (2.4, .70, 2.0), "IcKaplama", r=0)
    for zc in (ZO, ZA):
        for s in (-1, 1): kutu((s * .95, .74, zc), (.58, .74, 1.30), "IcKaplama", r=.03)
    for s in (-1, 1): kutu((s * 1.22, .88, -1.2 if s < 0 else -.6), (.03, 1.0, 6.2 if s < 0 else 8.8), "IcAcik", r=0) if s > 0 else None; kutu((s * .62, 2.80, -.4), (.10, .03, 9.6), "FarCam", r=.01)
    def koltuk(x, y, z, don=0):
        with yer(x, y, z, don): kutu((0, .42, 0), (.43, .09, .42), "DosemeMavi", r=.03, seg=1); kutu((0, .78, -.20), (.43, .70, .07), "DosemeMavi", r=.03, seg=1, rot=(-8, 0, 0)); kutu((0, .20, -.02), (.10, .38, .24), "Siyah", r=0); kutu((0, 1.15, -.255), (.36, .03, .03), "SariTutamac", r=0)
    for z in (1.55, .75, -.10, -.95, -1.80): [koltuk(x, .39, z) for x in (.99, .53)]
    for z in (1.55,): [koltuk(-x, .39, z) for x in (.99, .53)]
    for z in (-1.05, -1.85): [koltuk(-x, .39, z) for x in (.99, .53)]
    for z in (-2.7, -3.35): [koltuk(s * x, 1.08 - .39 + .0, z) for s in (-1, 1) for x in (.99, .53)]
    for z in (-4.3, -5.15): [koltuk(s * x, 1.05, z) for s in (-1, 1) for x in (.99, .53)]
    for x, z in ((-.36, 3.72), (-.36, 1.05), (-.36, -.62), (.32, 1.95), (.32, .35), (.32, -1.40), (-.32, -2.3)): silindir((x, .39, z), (x, 2.84, z), .017, "SariTutamac", n=8)
    for s in (-1, 1): silindir((s * .40, 2.52, 3.6), (s * .40, 2.52, -5.4), .015, "SariTutamac", n=8)
    # şoför mahalli
    kutu((.66, .62, 4.20), (1.10, .50, 1.75), "Plastik", r=.03); kutu((0, .98, 5.18), (2.18, .24, .52), "Plastik", r=.08); kutu((.66, 1.14, 4.98), (.92, .24, .30), "PlastikAcik", r=.08, rot=(-24, 0, 0)); cikartma("kadran", (.66, 1.205, 4.822), .52, 180, rx=0) if False else None
    with yer(.66, .87, 4.06): kutu((0, .20, 0), (.50, .13, .50), "Doseme", r=.05); kutu((0, .62, -.26), (.48, .78, .12), "Doseme", r=.05, rot=(-8, 0, 0)); kutu((0, 1.08, -.33), (.27, .18, .09), "Doseme", r=.04); kutu((0, .06, 0), (.22, .16, .3), "Siyah", r=.02)
    kutu((.66, 1.40, 3.42), (1.10, 2.0, .04), "PlastikAcik", r=.01); kutu((.09, 1.05, 4.2), (.04, .78, 1.6), "PlastikAcik", r=.01); silindir((.66, 1.02, 4.86), (.66, 1.24, 4.62), .035, "Siyah", n=10)


DIR = (.66, 1.27, 4.60); DIR_EGIM = 38
def direksiyon(R=.24):
    """Düzlemi xz: ekseni +y (Unity'de eğim verilir)."""
    n = 26; boru([(R * math.cos(i / n * math.tau), 0, R * math.sin(i / n * math.tau)) for i in range(n)], .015, "Siyah", n=7, ara=1, kapali=True); torna([(0, -.05), (.05, -.045), (.065, -.01), (.05, .008), (0, .012)], "Plastik", n=14)
    for a in (0, 180, 270): a = math.radians(a); kutu((math.cos(a) * R * .55, -.012, math.sin(a) * R * .55), (R * .95 if abs(math.cos(a)) > .5 else .035, .014, .035 if abs(math.cos(a)) > .5 else R * .95), "Plastik", r=.005)


def uret(aktar=True):
    parca = {}
    for q in (0, 1, 2):
        KAL[0] = q; g = govde(q); t = Toplayici()
        if q == 0:
            for ad in ("KapiOnA", "KapiOnB", "KapiOrtaA", "KapiOrtaB"): g.dudak(ad, .05, "Siyah")
            for ad in ("KapiOnA", "KapiOnB", "KapiOrtaA", "KapiOrtaB"):
                g.kalinlastir(ad, .035, "Siyah"); w = ad[4:-1]; z0, z1, *_ = KAPILAR[w]; piv = (-1.262, 0, z1 if ad.endswith("A") else z0); k = Toplayici(); k.govde(g, ad, piv); s = -1 if ad.endswith("A") else 1
                with yer(): boru([(.05, .75, s * .12), (.09, 1.05, s * .30), (.05, 1.45, s * .50)], .014, "SariTutamac", n=6, ara=3); kutu((.03, 1.38, s * .012), (.05, 2.0, .035), "Siyah", r=.005)
                k.parcalar(); k.bitir("Otobus_" + ad); nokta(ad, *piv)
        else:
            for ad in ("KapiOnA", "KapiOnB", "KapiOrtaA", "KapiOrtaB"): g.parca[g.parca == ad] = "Govde"
        t.govde(g); ekler(q, g)
        if q == 0: ic()
        else:
            t.parcalar(); tk = tekerlek(q=q) if q == 1 else None   # önce ekler toplanır, yoksa tekerleğe karışır
            for s in (-1, 1) if tk else ():
                for z in (ZO, ZA): V, N, U, M = (np.concatenate(x) for x in (tk.v, tk.n, tk.uv, tk.m)); e = np.array([s, 1, 1]); W = (V * e + np.array([s * 1.115, TY, z])).reshape(-1, 3, 3); W2 = (N * e).reshape(-1, 3, 3); UU = U.reshape(-1, 3, 2); r = slice(None, None, -1 if s < 0 else 1); t.ucgen(W[:, r], W2[:, r], M, UU[:, r])
            if q == 2: [silindir((s * 1.0, TY, z), (s * 1.24, TY, z), TY, "Lastik", n=10, r=0) or silindir((s * 1.24, TY, z), (s * 1.255, TY, z), .3, "Jant", n=8, r=0) for s in (-1, 1) for z in (ZO, ZA)]
        t.parcalar(); parca[q] = t.bitir("Otobus" + ("", "_L1", "_L2")[q], opak=q > 0, sade=(.9, 3, 7)[q])
    KAL[0] = 0; g = govde(0); fi = Toplayici("FarIsik"); st = Toplayici("StopIsik")
    for s in (-1, 1):
        for x, y, r in FARLAR: h, n = g.isin((s * x, y, 8), (0, 0, -1)); d = math.degrees(math.atan2(n[0], n[2])); top(h + n * .012, (r * .78, r * .78, .026), "FarCam", n=12, rot=(0, d, 0))
    fi.parcalar(); V, N = g.parilti(["Stop"]); st.ucgen(V, N, ["Stop"] * len(V)); kutu((0, 2.905, -6.312), (.5, .05, .03), "Stop", r=0); st.parcalar(); fi.bitir("Otobus_Far"); st.bitir("Otobus_Stop")
    tekerlek().bitir("Otobus_Teker"); direksiyon(); Toplayici().parcalar().bitir("Otobus_Direksiyon")
    for i, (x, z) in enumerate(((-1.115, ZO), (1.115, ZO), (-1.115, ZA), (1.115, ZA))): nokta(f"Teker{i}", x, TY, z)
    nokta("Direksiyon", *DIR); nokta("Surucu", .66, .93, 4.06); nokta("Goz", .66, 2.06, 4.12); nokta("Inis", -2.1, .1, 4.7); nokta("InisSag", 2.2, .1, 3.9); nokta("Egzoz", .8, .4, -6.35); nokta("FarSol", -.98, .8, 5.5); nokta("FarSag", .98, .8, 5.5)
    return parca


if __name__ == "__main__":
    import onizle; from importlib import reload
    A = sys.argv[sys.argv.index("--") + 1:]; uret(); 
    for o in P.nesneler: o.hide_render = o.name.endswith(("_L1", "_L2")) or o.name.endswith(("_Teker", "_Direksiyon", "_Far", "_Stop"))
    def kopya(ad, p, sx=1, don=(0, 0, 0)):
        o = bpy.data.objects[ad].copy(); o.hide_render = False; o.location = (-p[0], -p[2], p[1]); o.scale = (sx, 1, 1); o.rotation_euler = don; bpy.context.collection.objects.link(o)
    for a, x, y, z, r in P.noktalar:
        if a.startswith("Teker"): kopya("Otobus_Teker", (x, y, z), -1 if x < 0 else 1)
        if a.startswith("Kapi"): bpy.data.objects["Otobus_" + a].location = (-x, -z, y)
    kopya("Otobus_Direksiyon", DIR, 1, (math.radians(-DIR_EGIM), 0, 0))
    if len(A) > 1: bpy.ops.wm.save_as_mainfile(filepath=A[1])
    onizle.resim(A[0], [(-32, 9, 15, (0, 1.5, 0), 40), (-90, 4, 16, (0, 1.5, -.3), 38), (0, 6, 9, (0, 1.45, 5), 50), (180, 8, 9, (0, 1.5, -6), 50), (40, 12, 15, (0, 1.5, 0), 40), (-145, 10, 15, (0, 1.4, 0), 40)])
