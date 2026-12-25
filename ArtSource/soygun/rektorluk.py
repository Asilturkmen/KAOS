"""Rektörlüğün zemin katının içi. Eksen: binanın kendi ekseni (kampus/bolge_orta.py, yerel(-10, -307, 6.5)); x doğu, y kuzey, z = 0 döşeme.
Dış kabuk değişmez: Unity tarafı kabuğun kopyasını KES kutularından deler. Kapı, mal yeri, kamera, devriye yolu ve lambalar yerlesim() ile JSON'a yazılır."""
import math
from bina_kit import kapi, pencere, Matrix, kanat, camkanat

H, KEN, KY = 3.3, 1.24, 2.3          # tavan, kapı boşluğu
YER, F0 = (-10, -307, 6.5), .33
CEVIZ, KOYU, KREM, SIYAH, ALTIN = "5e3a22", "3a2418", "ece2cc", "1b1b1e", "c79a45"
LAMBRI = [(0, 1.05, CEVIZ, "lambri"), (1.05, 1.11, KOYU, "ahsap"), (1.11, H, "ebe3d2", "duz")]
DUZ = [(0, H, "e9e7e1", "duz")]; BETON = [(0, 1.2, "6f757c", "duz"), (1.2, 1.24, "2b2d32", "duz"), (1.24, H, "d5d6d4", "duz")]
kp = lambda s, en=KEN: kapi(s, en, KY)
LAMBA = []   # (x, y): oyundaki gerçek ışıkların yeri


def oda(o, P, kat, delik=None, acik=(), der=.1, **k):
    """Duvarlar; kapı üstü çarpışması 2,65'ten başlar (basamaktaki oyuncu takılmasın)."""
    o.h = H; o.cevre(P, kat, delik, acik, der=der, kati=False, **k)
    for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])):
        if i in acik: continue
        L = math.dist(p, q); f = lambda t: (p[0] + (q[0] - p[0]) * t / L, p[1] + (q[1] - p[1]) * t / L); D = sorted((d for d in (delik or {}).get(i, ()) if d["tip"] == "kapi"), key=lambda d: d["s0"]); t = 0
        for d in D + [None]:
            s = d["s0"] if d else L
            if s - t > .02: o.engel(f(t), f(s), 0, H, .1, .05)
            if d: o.engel(f(d["s0"]), f(d["s1"]), 2.65, H, .1, .05); t = d["s1"]


def aydinlat(o, x0, y0, x1, y1, nx, ny, guc=26, renk=(1, .92, .8), lamba=True):
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (x1 - x0) * (i + .5) / nx, y0 + (y1 - y0) * (j + .5) / ny; o.spot2(x, y, H, guc, renk, .085)
    if lamba: LAMBA.append(((x0 + x1) / 2, (y0 + y1) / 2))


def kaide(o, x, y, h=1.0, b=.5):
    o.kutu((x, y, h / 2), (b, b, h), "f1efe9", kati=True); o.kutu((x, y, .05), (b + .08, b + .08, .1), SIYAH, "smermer"); o.kutu((x, y, h + .012), (b + .04, b + .04, .024), "d8d4ca", "bmermer")


def levha(o, metin, x, y, z, don, boy=.09, en=None, zemin=CEVIZ, renk=ALTIN):
    en = en or len(metin) * boy * .82 + .16
    with o.yer(x, y, z, don): o.kutu((.012, 0, 0), (.024, en, boy * 2.3), zemin, "ahsap"); o.yazi(metin, .026, 0, 0, boy, renk, kalin=.006)


# ------------------------------------------------------------------ odalar
def lobi(o):
    P = [(-14.7, -17.2), (-14.7, -8.8), (13.8, -8.8), (13.8, -17.2)]; cx = [(10.6, 4.2), (5.6, 4.2), (.6, 4.2), (-9.2, 4.2), (-12.9, 2.4)]
    oda(o, P, LAMBRI, {0: [kp(4.7)], 1: [kp(4.7)], 2: [kp(3.7)], 3: [kapi(18.0, 2.04, KY)] + [dict(pencere(13.8 - x, en, .3, 2.95), yanak="d8d4ca") for x, en in cx]}, supurge=KOYU, der=.16, pervaz=KOYU)
    o.zemin(-14.7, -17.4, 13.8, -8.8, "e9e0cf", "bmermer", gen=.6); o.zemin(-10.7, -8.8, -9.3, -7.35, "e9e0cf", "bmermer")
    for x0, y0, a, b in ((-13.9, -16.4, 26.9, .18), (-13.9, -9.78, 26.9, .18), (-13.9, -16.22, .18, 6.44), (12.82, -16.22, .18, 6.44)): o.duzlem((x0, y0, .004), (a, 0, 0), (0, b, 0), "4a2c1c", "smermer", 1.2)
    o.kademe(-14.7, -17.2, 13.8, -8.8, H, .8, .14, guc=7); aydinlat(o, -14.2, -16.4, -5.2, -9.6, 3, 2, 34); aydinlat(o, -5.2, -16.4, 4.2, -9.6, 3, 2, 34); aydinlat(o, 4.2, -16.4, 13.4, -9.6, 3, 2, 34)
    for x, en in cx:
        o.dograma(x, -17.32, .3, en, 2.65, bol=3, renk="2b2d32"); o.engel((x + en / 2, -17.2), (x - en / 2, -17.2), 0, H, .1, .05); o.kutu((x, -17.24, .29), (en, .26, .03), "d8d4ca", "bmermer")
    # avlu geçidi
    for s, x in ((1, -10.7), (-1, -9.3)): a, b = ((x, -8.7), (x, -7.35)) if s > 0 else ((x, -7.35), (x, -8.7)); o.dv(a, b, [(0, 2.62, "e9e7e1", "duz")], der=0, h=2.62)
    o.tavan(-10.7, -8.7, -9.3, -7.35, 2.62); o.lamba(-10, -8.0, 2.4, 10, (1, .9, .75), .2)
    # danışma ve arkasındaki duvar
    with o.yer(1.6, -10.2, 0, -90):
        o.kutu((0, 0, .55), (.66, 4.6, 1.1), CEVIZ, "lambri", kati=True); o.kutu((.05, 0, 1.125), (.9, 4.8, .05), SIYAH, "smermer"); o.kutu((.336, 0, 1.0), (.012, 4.4, .03), (1, .85, .6), "isik", isik=1.6, yuz="XzZ"); o.lamba(.6, 0, .92, 30, (1, .85, .6), .1, "AREA", (.4, 0, -1), 4.4)
        for a in (-1.2, 1.0): o.kasa(-.12, a, 1.15, 180)
        o.doner(-.75, -.6, 0, SIYAH); o.yazi("DANIŞMA", .34, 0, .62, .17, ALTIN, kalin=.012)
    for i in range(27): o.kutu((-1.0 + .2 * i, -8.83, 1.75), (.1, .06, 2.9), KOYU, "ahsap", yuz="xXyZ", gen=1.5)
    o.kutu((1.6, -8.86, 2.35), (4.3, .05, .8), "f4f1ea", yuz="xXyYzZ"); o.yazi("REKTÖRLÜK", 1.6, -8.885, 2.45, .34, KOYU, don=-90, kalin=.03); o.yazi("DOĞU AKDENİZ ÜNİVERSİTESİ", 1.6, -8.885, 2.1, .11, ALTIN, don=-90, kalin=.012); o.lamba(1.6, -9.5, 3.0, 45, (1, .92, .8), .2, "AREA", (0, .7, -.6), 4)
    # bekleme köşeleri
    for cx_, y in ((8.6, -14.6), (-9.4, -15.1)):
        o.duzlem((cx_ - 1.9, y - 1.3, .006), (3.8, 0, 0), (0, 2.6, 0), "5e1620", "hali", .7)
        for dx, d in ((-1.45, 0), (1.45, 180)): o.koltuk(cx_ + dx, y, 1.9, d, "taba"); o.kutukati((cx_ + dx, y, .4), (.8, 1.9, .8))
        o.kutu((cx_, y, .2), (.7, 1.1, .36), CEVIZ, "ahsap", True); o.kutu((cx_, y, .4), (.8, 1.2, .04), "e9eaec", "bmermer"); o.kutu((cx_ + .1, y + .2, .43), (.22, .3, .015), "2563b8")
    # kupa dolabı (doğu duvarı) ve sütunlar
    with o.yer(13.75, -10.3, 0, 180):
        o.kutu((.2, 0, .4), (.4, 1.9, .8), CEVIZ, "ahsap", kati=True); o.kutu((.03, 0, 1.55), (.03, 1.9, 1.5), KOYU, "ahsap", yuz="X"); o.kutu((.2, 0, 2.3), (.4, 1.9, .06), CEVIZ, "ahsap"); o.lamba(.25, 0, 2.2, 14, (1, .9, .7), .1, "AREA", (0, 0, -1), 1.6)
        for y in (-.94, .94): o.kutu((.38, y, 1.55), (.03, .03, 1.5), ALTIN, "metal")
        for i, r in enumerate((.05, .06, .045)): y = (-.62, .0, .62)[i]; o.silindir(.2, y + (.22 if i == 1 else 0), .8, .83, r + .02, SIYAH, n=12); (o.silindir(.2, y, .83, 1.02 + .04 * i, r * .5, "c3c7cb", "metal", 12, r) if i != 1 else None)
    for x in (-5.7, 4.6):
        o.kutukati((x, -10.9 + .0, H / 2), (.5, .5, H)); o.kutu((x, -10.9, H / 2), (.5, .5, H), "f1efe9", "bmermer", yuz="xXyY"); o.kutu((x, -10.9, .12), (.58, .58, .24), SIYAH, "smermer"); o.kutu((x, -10.9, 3.1), (.56, .56, .1), ALTIN, "metal")
    for x, y in ((-14.1, -16.6), (13.1, -16.6), (-14.1, -9.4), (-7.6, -9.4), (6.4, -9.3)): o.bitki(x, y, 0, 1.7, "f1efe9", kap=.45, r=.2)
    for x, c in ((-6.9, "b3221f"), (-7.25, "f1efe9")): pass
    for x, y, d, m in ((-14.68, -10.9, 0, "YALNIZ PERSONEL"), (13.78, -14.1, 180, "ÖZEL KALEM  >"), (-8.6, -8.82, -90, "AVLU")): levha(o, m, x, y, 1.75, d)
    o.cikis(-10, -8.83, 2.62, -90); o.cikis(-4.2, -17.17, 2.62, 90); o.klima2(-6.5, -8.86, 2.75, -90)


def koridor(o):
    P = [(18.9, -19.7), (18.9, -13.8), (14.0, -13.8), (14.0, -11.2), (18.9, -11.2), (18.9, 16.5), (21.3, 16.5), (21.3, -19.7)]
    oda(o, P, LAMBRI, {2: [kp(1.3)], 4: [kp(13.2)], 5: [kp(1.2)], 6: [kp(4.6, 1.34), kp(13.4), kp(22.5), kp(31.9)]}, supurge=KOYU, pervaz=KOYU)
    for q in ((18.9, -19.7, 21.3, 16.5), (14.0, -13.8, 18.9, -11.2)): o.zemin(*q, "c9b48f", "parke", gen=.6); o.tavan(*q, H)
    o.duzlem((19.45, -19.2, .005), (1.3, 0, 0), (0, 35.2, 0), "5e1620", "hali", .65); [o.duzlem((x, -19.2, .007), (.07, 0, 0), (0, 35.2, 0), ALTIN, "hali", .8) for x in (19.5, 20.63)]
    for y0, y1, n in ((-19.7, -10.5, 4), (-10.5, -1.5, 4), (-1.5, 7.5, 4), (7.5, 16.5, 4)): aydinlat(o, 18.9, y0, 21.3, y1, 1, n, 24)
    aydinlat(o, 14.0, -13.8, 18.9, -11.2, 2, 1, 24)
    for y, m in ((13.0, "KASA DAİRESİ"), (4.15, "REKTÖR"), (-4.95, "SERGİ SALONU"), (-14.35, "MUHASEBE")): levha(o, m, 21.28, y, 1.7, 180)
    levha(o, "AVLU", 18.92, 3.1, 1.7, 0); o.cikis(20.1, 16.47, 2.62, -90); o.cikis(18.93, 2.0, 2.62, 0)
    o.kutu((18.98, 2.0 - 1.0, 1.2), (.05, .12, .18), "b3221f"); o.yangintupu(o_x := 19.05, -4.0) if False else o.yangintupu(19.02, -4.0)
    for y in (-17.2, -8.4, -1.6, 6.6, 9.6): o.cerceve(18.93, y, 1.75, 1.0, .72, 0, "altin")
    for y in (-10.6, 7.0): kaide(o, 18.9 + .3, y, .9, .36); o.silindir(19.2, y, .93, 1.25, .07, "2563b8", n=14, r2=.12)
    o.bitki(19.35, -19.2, 0, 1.6, "f1efe9", kap=.42, r=.18); o.bitki(20.9, -19.2, 0, 1.4, "f1efe9", kap=.42, r=.18)


def perde(o, y, en, x=28.28):
    """Doğu duvarındaki kapalı perde: dış kabuğun penceresi görünmesin."""
    o.perde(x - .06, y, en, 2.75, 180, "5e1620"); o.boru((x - .07, y - en / 2 - .15, 2.8), (x - .07, y + en / 2 + .15, 2.8), .018, ALTIN, "metal")


def muhasebe(o):
    P = [(21.5, -19.7), (21.5, -11.1), (28.3, -11.1), (28.3, -19.7)]; oda(o, P, DUZ, {0: [kp(4.3)]}, supurge="55585e", pervaz=KOYU); o.zemin(21.5, -19.7, 28.3, -11.1, "8d9299", "hali", gen=.6); o.tavan(21.5, -19.7, 28.3, -11.1, H)
    for x in (23.2, 26.6):
        for y in (-18.0, -15.4, -12.8): o.panel(x, y, 26, 1.2, .3, z=H)
    LAMBA.append((24.9, -15.4))
    for y in (-18.2, -12.6):
        for x in (24.0, 26.9): o.masa(x, y, 1.5, .75, .75, "d9bd92", "8e9299", tip="dort"); o.ekran(x + .3, y - .1, 1.03, .5, 90 if y < -15 else -90, "24507a", .9); o.doner(x, y + (.75 if y < -15 else -.75), -90 if y < -15 else 90, SIYAH); o.kutucuk(x - .5, y, .75, (.22, .3, .06), "f1efe9")
    for i in range(6): o.kutu((22.0 + .62 * i, -19.42, .7), (.58, .5, 1.4), "9ba0a6", "metal", kati=True); [o.kutu((22.0 + .62 * i, -19.16, z), (.5, .012, .4), "8e9299", "metal", yuz="xXYzZ", gen=1) for z in (.25, .7, 1.15)]
    o.raf(28.05, -15.4, 2.6, 2.1, .36, 180, 5, "d9bd92", "kitap"); perde(o, -18.2, 1.6); perde(o, -12.7, 1.6); o.panooglan(25.0, -11.13, 1.7, 1.7, 1.0, -90, n=9); o.bitki(27.8, -11.7, 0, 1.3, "f1efe9", kap=.42)
    o.masa(22.4, -11.75, 1.3, .7, .75, "d9bd92", "8e9299", tip="dort")


def sergi(o):
    P = [(21.5, -10.9), (21.5, -1.1), (28.3, -1.1), (28.3, -10.9)]; oda(o, P, [(0, H, "f3f1ec", "duz")], {0: [kp(4.9)]}, supurge=SIYAH, pervaz=SIYAH); o.zemin(21.5, -10.9, 28.3, -1.1, "a8743f", "parke", gen=.55); o.tavan(21.5, -10.9, 28.3, -1.1, H, "2b2d32")
    for x0, y0, x1, y1 in ((22.2, -1.9, 27.6, -1.9), (27.5, -9.9, 27.5, -2.0), (22.2, -10.1, 27.6, -10.1)): o.kutu(((x0 + x1) / 2, (y0 + y1) / 2, H - .12), (abs(x1 - x0) + .05, abs(y1 - y0) + .05, .05), SIYAH, "metal")
    for x, y, d in TABLO:   # resim lambaları
        a = math.radians(d); nx, ny = math.cos(a), math.sin(a); lx, ly = x + nx * .85, y + ny * .85; o.silindir(lx, ly, H - .3, H - .14, .05, SIYAH, n=10, alt=True); o.lamba(lx, ly, H - .32, 60, (1, .93, .82), .06, "SPOT", (-nx * .5, -ny * .5, -.85), aci=62)
        o.kutu((x + nx * .006, y + ny * .006, 1.6), (.012 if abs(nx) > .5 else 1.5, .012 if abs(ny) > .5 else 1.5, 1.2), "e6e2d8", yuz="xXyY")
        with o.yer(x, y, 0, d): o.kutu((.01, 1.0, 1.2), (.012, .24, .15), "f1efe9", yuz="xXyYzZ", gen=1)
    aydinlat(o, 21.9, -10.4, 27.9, -1.6, 2, 3, 17)
    for x, y in KAIDE:
        kaide(o, x, y); o.lamba(x, y, H - .3, 45, (1, .93, .82), .06, "SPOT", aci=40)
        for a, b in ((-.55, -.55), (.55, -.55), (.55, .55), (-.55, .55)): o.silindir(x + a, y + b, 0, .85, .02, ALTIN, "metal", 8); o.silindir(x + a, y + b, 0, .02, .12, SIYAH, n=12)
    o.kutu((23.7, -10.2, .22), (1.6, .5, .44), SIYAH, "kapitone", kati=True); o.yazi("KIBRIS'TAN İZLER", 21.53, -8.9, 2.0, .2, SIYAH, don=0, kalin=.015); o.yazi("sürekli sergi", 21.53, -8.9, 1.75, .09, "8e9299", don=0, kalin=.008)


def rektor(o):
    P = [(21.5, -.9), (21.5, 7.1), (28.3, 7.1), (28.3, -.9)]; oda(o, P, [(0, 2.2, CEVIZ, "lambri"), (2.2, 2.27, KOYU, "ahsap"), (2.27, H, "ebe3d2", "duz")], {0: [kp(4.0)]}, supurge=KOYU, pervaz=KOYU); o.zemin(21.5, -.9, 28.3, 7.1, "6b452c", "parke", gen=.55)
    o.kademe(21.5, -.9, 28.3, 7.1, H, .6, .14, guc=9); aydinlat(o, 22.2, -.2, 27.6, 6.4, 2, 2, 24); o.duzlem((22.9, .5, .006), (4.2, 0, 0), (0, 5.2, 0), "1b2a52", "hali", .7); o.duzlem((23.05, .65, .008), (3.9, 0, 0), (0, 4.9, 0), "5e1620", "hali", .7)
    with o.yer(26.6, 3.1, 0, 180):   # makam masası, arkasında kitaplık
        o.kutu((0, 0, .38), (.9, 2.2, .74), KOYU, "ahsap", kati=True); o.kutu((0, 0, .775), (1.05, 2.4, .05), CEVIZ, "ahsap"); o.kutu((0, 0, .805), (.6, 1.3, .008), "1d4632"); o.doner(-.95, 0, 0, SIYAH, "3a2418")
        o.silindir(.2, .95, .8, .83, .09, ALTIN, "metal"); o.silindir(.2, .95, .83, 1.12, .012, ALTIN, "metal", 6); o.silindir(.2, .95, 1.1, 1.28, .15, "1d4632", n=14, r2=.08, alt=True); o.lamba(.2, .95, 1.06, 8, (1, .85, .55), .08)
        for y in (-.6, .6): o.sandalye(1.35, y, 180, "taba", KOYU, "taba", "kol")
        o.yazi("REKTÖR", .53, 0, .45, .13, ALTIN, kalin=.01)
    for y in (1.2, 5.0): o.raf(28.08, y, 1.7, 2.3, .34, 180, 5, CEVIZ, "kitap")
    o.cerceve(28.24, 3.1, 1.9, 1.5, 1.0, 180, "altin")
    with o.yer(24.6, 6.65, 0, -90): o.kutu((0, 0, .45), (.5, 2.4, .9), KOYU, "ahsap", kati=True); o.kutu((0, 0, .915), (.56, 2.46, .03), CEVIZ, "ahsap"); [o.kutu((.26, y, .45), (.012, .55, .72), CEVIZ, "ahsap", yuz="xXyYzZ") for y in (-.9, -.3, .3, .9)]
    o.koltuk(23.6, -.4, 2.0, 90, "taba"); o.kutukati((23.6, -.4, .4), (2.0, .8, .8)); o.bitki(27.8, 6.6, 0, 1.6, "f1efe9", kap=.42); o.bitki(22.0, 6.6, 0, 1.5, "f1efe9", kap=.42); o.bitki(27.8, -.4, 0, 1.6, "f1efe9", kap=.42)
    for y, c in ((-.45, "b3221f"), ): o.silindir(26.6, y, 0, .05, .16, ALTIN, "metal"); o.silindir(26.6, y, .05, 2.2, .018, ALTIN, "metal", 8); o.kutu((26.68, y, 1.4), (.16, .1, 1.4), c, "perde")


def kasa(o):
    P = [(21.5, 7.3), (21.5, 16.5), (28.3, 16.5), (28.3, 7.3)]; oda(o, P, [(0, H, "8e9299", "metal")], {0: [dict(kp(4.6, 1.34), pdesen="metal")]}, supurge="2b2d32", pervaz="55585e"); o.zemin(21.5, 7.3, 28.3, 16.5, "6f757c", "karo", gen=.6); o.tavan(21.5, 7.3, 28.3, 16.5, H, "c3c7cb")
    for y in (8.9, 11.9, 14.9): o.panel(24.9, y, 40, 3.0, .24, (.85, .93, 1), z=H)
    LAMBA.append((24.9, 11.9))
    for y in range(8):   # kiralık kasalar, kuzey ve güney duvarında
        for z in range(6):
            for yy, d in ((16.47, -90), (7.33, 90)):
                with o.yer(23.0 + .62 * y, yy, .35 + .38 * z, d): o.kutu((.02, 0, 0), (.04, .58, .34), "9ba0a6" if (y + z) % 3 else "a9aeb4", "metal", yuz="xXyYzZ", gen=1); o.silindir(0, 0, 0, 0, 0, "gri") if False else o.kutu((.045, .18, 0), (.012, .05, .05), ALTIN, "metal", yuz="XyYzZ", gen=1)
    for y in (9.6, 14.2): o.kutu((27.95, y, .45), (.6, 2.2, .9), "55585e", "metal", kati=True); o.kutu((27.95, y, .915), (.66, 2.26, .03), "2b2d32", "smermer")
    o.kutu((24.9, 11.9, .4), (1.2, 1.0, .8), "55585e", "metal", kati=True); o.kutu((24.9, 11.9, .815), (1.3, 1.1, .03), "2b2d32", "smermer"); o.yazi("KASA DAİRESİ", 28.27, 11.9, 2.4, .24, "2b2d32", don=180, kalin=.02)


def guvenlik(o):
    L = [(-19.0, -13.8), (-19.0, -7.5), (-17.4, -7.5), (-17.4, -11.2), (-14.9, -11.2), (-14.9, -13.8)]; oda(o, L, BETON, {1: [kp(.8)], 4: [kp(1.3)]}, supurge="2b2d32", pervaz="55585e")
    for q in ((-19.0, -13.8, -17.4, -7.5), (-17.4, -13.8, -14.9, -11.2)): o.zemin(*q, "9a9da1", "karo"); o.tavan(*q, H)
    aydinlat(o, -19.0, -13.8, -14.9, -11.2, 2, 1, 22, (.95, .97, 1)); aydinlat(o, -19.0, -11.2, -17.4, -7.5, 1, 1, 24, (.95, .97, 1), False)
    P = [(-27.2, -7.3), (-27.2, 7.3), (-17.5, 7.3), (-17.5, -7.3)]; oda(o, P, BETON, {2: [kp(9.3)], 3: [kp(.7)]}, supurge="2b2d32", pervaz="55585e", der=.12); o.zemin(-27.2, -7.3, -17.5, 7.3, "6f757c", "karo", gen=.6); o.tavan(-27.2, -7.3, -17.5, 7.3, H)
    for x, y in ((-24.8, -4.6), (-19.9, -4.6), (-24.8, 0), (-19.9, 0), (-19.9, 4.6)): o.panel(x, y, 30, 1.2, .3, (.92, .96, 1), H)
    o.panel(-24.6, 4.8, 20, .6, .6, (1, .9, .75), H); LAMBA.extend([(-22.3, -3.4), (-22.3, 4)])
    # ekran duvarı ve masa
    with o.yer(-27.15, -3.6, 0, 0):
        o.kutu((.05, 0, 1.75), (.1, 4.4, 1.7), "2b2d32"); o.kutu((.75, 0, .72), (.8, 4.2, .05), "3a3c42"); [o.kutu((.75, y, .35), (.74, .06, .7), "2b2d32", yuz="xXyY") for y in (-2.05, 0, 2.05)]; o.kutukati((.75, 0, .38), (.8, 4.2, .76))
        for i in range(4):
            for j in range(2): o.ekran(.13, -1.6 + 1.07 * i, 1.38 + .72 * j, 1.0, 0, ("3d5a44", "46565e")[(i + j) % 2], .95)
        for y in (-1.0, 1.0): o.kutu((.8, y, .76), (.2, .5, .02), SIYAH); o.doner(1.5, y, 180, SIYAH)
        o.kutu((.75, 0, .8), (.22, .22, .1), "e8b62c"); o.silindir(.75, 0, .85, .89, .07, "b3221f", n=16)
    o.dolap(-26.85, .9, 1.4, 1.95, 0, "55585e", .5, isikli=False) if False else [o.kutu((-26.9, .3 + .5 * i, .95), (.5, .48, 1.9), "55585e", "metal", kati=True) for i in range(3)]
    o.masa(-20.9, -.6, 1.2, .8, .75, "9a9da1", "2b2d32", tip="dort"); o.sandalye(-20.9, -1.3, 90, SIYAH); o.sandalye(-20.9, .1, -90, SIYAH); o.fincan(-20.7, -.6, .75); o.fincan(-21.2, -.5, .75)
    o.panooglan(-22.2, -7.27, 1.7, 1.8, 1.0, 90, n=10); levha(o, "NEZARETHANE", -21.96, 4.8, 2.2, 0, .12, zemin="2b2d32", renk="f1efe9"); o.cikis(-17.53, -2, 2.62, 180)
    # nezaret: parmaklık ve bank
    B, C, A = (-22.0, 2.2), (-22.0, 7.3), (-27.2, 2.2)
    def bar(p, q, z0=0, z1=2.6):
        n = max(1, round(math.dist(p, q) / .13)); [o.boru((p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z0), (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, z1), .014, "3a3c42", "metal", 5) for i in range(n + 1)]
        [o.boru((*p, z), (*q, z), .026, "2b2d32", "metal", 6) for z in (max(z0, .06), 1.2, z1) if z >= z0]; o.engel(p, q, z0, H, .09)
    bar(A, (-25.2, 2.2)); bar((-24.0, 2.2), B); bar(B, C); o.engel((-25.2, 2.2), (-24.0, 2.2), 2.65, H, .09); bar((-25.2, 2.2), (-24.0, 2.2), 2.36, 2.6)
    o.kutu((-26.8, 4.9, .23), (.7, 3.6, .46), "6f757c", kati=True); o.kutu((-26.8, 4.9, .49), (.68, 3.5, .06), "4c4f55", "hali"); o.silindir(-22.6, 6.8, 0, .42, .19, "e9eaec", n=14, r2=.23, kati=True)
    for i in range(11): o.kutu((-24.9 + .07 * (i % 5) + .5 * (i // 5), 7.285, 1.5), (.012, .01, .22), "4c4f55", yuz="y", gen=1)


TABLO = [(23.4, -1.1, -90), (26.4, -1.1, -90), (28.3, -4.1, 180), (28.3, -8.3, 180), (25.9, -10.9, 90)]
KAIDE = [(24.3, -3.9), (24.3, -8.1), (26.5, -6.0)]


# ------------------------------------------------------------------ kapı kanatları (ışığı sabit)
def k_ahsap(o): kanat(o, 1.2, 2.27, CEVIZ, "ahsap", .05)
def k_demir(o): kanat(o, 1.2, 2.27, "6f757c", "metal", .055, "yangin")
def k_cam(o): camkanat(o, 1.0, 2.27, "2b2d32", "metal")
def k_parmak(o):
    [o.boru((.05 + 1.08 * i / 9, 0, .05), (.05 + 1.08 * i / 9, 0, 2.3), .014, "3a3c42", "metal", 5) for i in range(10)]; [o.boru((.03, 0, z), (1.16, 0, z), .024, "2b2d32", "metal", 6) for z in (.06, 1.2, 2.3)]; o.kutu((1.05, 0, 1.1), (.16, .07, .22), "55585e", "metal")
def k_kasa(o):
    """Kasa dairesinin kalın çelik kapısı: iki yüzünde de çark ve sürgüler."""
    o.kutu((.65, 0, 1.145), (1.29, .2, 2.27), "9ba0a6", "metal", gen=2)
    for t in (-1, 1):
        o.kutu((.65, t * .115, 1.145), (1.08, .03, 2.04), "8e9299", "metal", gen=2); y = t * .15
        with o.yer(.65, y, 1.25, 90 * t):
            n = 18; [o.boru((.06, .2 * math.cos(math.tau * i / n), .2 * math.sin(math.tau * i / n)), (.06, .2 * math.cos(math.tau * (i + 1) / n), .2 * math.sin(math.tau * (i + 1) / n)), .018, ALTIN, "metal", 6) for i in range(n)]; [o.boru((.05, -.2 * math.cos(a), -.2 * math.sin(a)), (.05, .2 * math.cos(a), .2 * math.sin(a)), .012, ALTIN, "metal", 5) for a in (0, math.pi / 3, 2 * math.pi / 3)]; o.boru((-.03, 0, 0), (.08, 0, 0), .04, "55585e", "metal", 10)
        for z in (.35, 1.145, 1.95): o.kutu((1.12, y, z), (.2, .03, .07), "55585e", "metal")
    for z in (.4, 1.9): o.boru((0, 0, z - .15), (0, 0, z + .15), .06, "55585e", "metal", 10)


GUC = dict(LOBI=1.35, KORIDOR=9, MUHASEBE=1.9, SERGI=8, REKTOR=1.7, KASA=3.4, GUVENLIK=3.6)   # odanın lambaları bu kadar güçlendirilir
def _yap(kod, f):
    def yap(o):
        f(o)
        for q in o.isiklar: q["guc"] *= GUC.get(kod, 1)
    return yap
PARCA = {k: (_yap(k, f), dict(h=H, **kw)) for k, f, kw in (("LOBI", lobi, {}), ("KORIDOR", koridor, {}), ("MUHASEBE", muhasebe, {}), ("SERGI", sergi, {}), ("REKTOR", rektor, {}), ("KASA", kasa, {}), ("GUVENLIK", guvenlik, {}),
    ("K_AHSAP", k_ahsap, dict(sabit=.55)), ("K_DEMIR", k_demir, dict(sabit=.55)), ("K_CAM", k_cam, dict(sabit=.55)), ("K_PARMAK", k_parmak, dict(sabit=.55)), ("K_KASA", k_kasa, dict(sabit=.55)))}
ODA = ["LOBI", "KORIDOR", "MUHASEBE", "SERGI", "REKTOR", "KASA", "GUVENLIK"]


def yerlesim():
    k = lambda ad, model, x, y, don, en, tur, yon: dict(ad=ad, model=model, x=x, y=y, don=don, en=en, tur=tur, yon=yon)   # x, y: menteşe; tur: acik / kilitli / kasa / hucre; yon: içerisinin yönü (derece)
    w = KEN / 2 - .02
    kapilar = [k("Ana kapı", "K_CAM", -4.2 - 1.0, -17.3, 0, 1.0, "kilitli", 90), k("Ana kapı", "K_CAM", -4.2 + 1.0, -17.3, 180, 1.0, "es", 90),
        k("Avlu kapısı", "K_DEMIR", -10 - w, -7.5, 0, 1.2, "kilitli", -90), k("Koridorun avlu kapısı", "K_DEMIR", 18.82, 2 - w, 90, 1.2, "kilitli", 0), k("Acil çıkış", "K_DEMIR", 20.1 - w, 16.62, 0, 1.2, "acil", -90),
        k("Koridor kapısı", "K_AHSAP", 13.9, -12.5 - w, 90, 1.2, "acik", 0), k("Muhasebe", "K_AHSAP", 21.4, -15.4 - w, 90, 1.2, "acik", 0), k("Sergi salonu", "K_AHSAP", 21.4, -6 - w, 90, 1.2, "kilitli", 0),
        k("Rektörün odası", "K_AHSAP", 21.4, 3.1 - w, 90, 1.2, "kilitli", 0), k("Kasa dairesi", "K_KASA", 21.4, 11.9 - .65, 90, 1.3, "kasa", 0), k("Personel kapısı", "K_AHSAP", -14.8, -12.5 - w, 90, 1.2, "acik", 180),
        k("Güvenlik odası", "K_DEMIR", -18.2 - w, -7.4, 0, 1.2, "acik", 90), k("Güvenliğin arka kapısı", "K_DEMIR", -17.35, -2 - w, 90, 1.2, "kilitli", 180), k("Nezarethane", "K_PARMAK", -24.6 - .59, 2.2, 0, 1.16, "hucre", 90)]
    s = lambda x, y, z, don, *tur: dict(x=x, y=y, z=z, don=don, tur=list(tur))
    yerler = [s(x, y, 1.6, d, "tablo") for x, y, d in TABLO] + [s(x, y, 1.024, a, "heykel", "vazo") for (x, y), a in zip(KAIDE, (0, 180, 90))] + [s(13.55, -10.3, .8, 180, "kupa"), s(24.4, -18.2, .75, 90, "laptop"), s(27.3, -12.6, .75, -90, "laptop"), s(22.4, -11.75, .75, 0, "kutu"),
        s(26.45, 2.3, .8, 180, "laptop"), s(24.6, 6.65, .93, -90, "vazo", "heykel"), s(27.9, 9.2, .93, 180, "canta", "kulce"), s(27.9, 14.4, .93, 180, "canta", "kulce"), s(24.9, 11.9, .83, 180, "kasa"), s(25.6, 6.65, .93, -90, "saat")]
    kart = [s(26.3, 3.9, .81, 180), s(27.0, -18.3, .76, 0), s(-20.6, -.7, .76, 0)]
    n = dict(L1=(-4.2, -15.7), L0=(-4.2, -12.8), L2=(-10, -12.5), L3=(-13.4, -12.5), L4=(4.4, -12.8), L5=(12.4, -12.5), L6=(-10, -9.9), L7=(-7.2, -12.8), W1=(-16.2, -12.5), W2=(-18.2, -12.5), W3=(-18.2, -8.6), G1=(-18.4, -5.9), G2=(-22.6, -5.0), G3=(-24.6, .9), G4=(-18.9, -2), G5=(-19.0, 4.8), G6=(-22.8, -1.6), C1=(-24.6, 4.4),
        K1=(15.4, -12.5), K2=(20.1, -12.5), K3=(20.1, -15.4), K4=(20.1, -6), K5=(20.1, 2.4), K6=(20.1, 11.9), K7=(20.1, 15.2), M1=(22.7, -15.4), M2=(25.4, -15.4), S1=(22.8, -6), S2=(25.3, -6), S3=(26.4, -2.8), S4=(26.4, -9.3), R1=(22.8, 3.1), R2=(24.3, 1.6), V1=(22.8, 11.9), V2=(23.3, 9.4), V3=(26.4, 9.4), V4=(26.4, 14.4), V5=(23.3, 14.4),
        D1=(-4.2, -21.5), A1=(-10, -5.8), A2=(-14.6, -2), A3=(-13.5, 4.2), A5=(15.6, 2), A6=(16.4, 13), N1=(20.1, 19.2), N2=(16.4, 22.5))
    yol = "L1-L0 L0-L4 L4-L5 L0-L7 L7-L2 L2-L3 L2-L6 L3-W1 W1-W2 W2-W3 W3-G1 G1-G2 G1-G4 G2-G6 G6-G3 G6-G4 G4-G5 G3-C1 L5-K1 K1-K2 K2-K3 K2-K4 K4-K5 K5-K6 K6-K7 K3-M1 M1-M2 K4-S1 S1-S2 S2-S3 S2-S4 K5-R1 R1-R2 K6-V1 V1-V2 V2-V3 V3-V4 V4-V5 V5-V1 L1-D1 L6-A1 A1-A2 A2-G4 A2-A3 K5-A5 A5-A6 A6-N2 K7-N1 N1-N2".split()
    ad = list(n); kes = lambda x0, y0, x1, y1, z0=.0, z1=H + .02: [x0, y0, x1, y1, z0, z1]
    return dict(yer=list(YER), f0=F0, h=H, oda=ODA, kapi=kapilar, mal=yerler, kart=kart, lamba=[v for p in LAMBA_SABIT for v in p], nokta=[v for a in ad for v in n[a]], nokta_ad=ad, yol=[ad.index(v) for e in yol for v in e.split("-")],
        kamera=[dict(ad=a, x=x, y=y, z=2.95, don=d) for a, x, y, d in (("Giriş", 13.2, -9.4, 205), ("Koridor", 20.1, -19.3, 90), ("Sergi", 21.9, -1.5, -42), ("Kasa", 27.9, 7.7, 135), ("Avlu", 18.4, 7.4, 215))],
        hucre=[-24.6, 4.8], ekran=[-25.2, -3.6], alarm=[-26.4, -3.6], birak=[-4.2, -25], devriye=[[ad.index(v) for v in t.split()] for t in ("L0 L2 L3 W2 G1 G2 W2 L3 L6 L4 L5 K2 K3 K2 L5", "K2 K4 S1 S4 S3 S1 K5 R1 K6 K7 K4 M1", "D1 L1 L4 L2 A1 A2 A1 L6", "K5 A5 A6 N2 N1 K7 K6")],
        kes=[kes(-14.85, -17.35, 13.95, -8.65), kes(13.85, -13.95, 19.0, -11.05), kes(18.75, -19.85, 28.45, 16.65), kes(-27.3, -7.6, -17.35, 7.45), kes(-19.15, -13.95, -17.25, -7.4), kes(-17.5, -13.95, -14.75, -11.05),
            kes(-5.24, -19.3, -3.16, -17.2, .0, 2.32), kes(-10.7, -8.7, -9.3, -7.1, .0, 2.32), kes(18.5, 1.36, 19.0, 2.64, .0, 2.32), kes(19.46, 16.4, 20.74, 17.2, .0, 2.32), kes(-17.6, -2.64, -16.9, -1.36, .0, 2.32)])


LAMBA_SABIT = [(-9.7, -13), (-.5, -13), (8.8, -13), (20.1, -15.1), (20.1, -6), (20.1, 3), (20.1, 12), (16.4, -12.5), (24.9, -15.4), (24.9, -6), (24.9, 3.1), (24.9, 11.9), (-17, -12.5), (-22.3, -3.4), (-22.3, 4)]
