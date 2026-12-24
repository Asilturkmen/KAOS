"""Dükkân odalarının döşenişi (bkz. ic_kit.Oda: +x yola, x = 0 cam, içerisi x < 0; y yoldan bakınca sağa artar)."""
import math
from ic_kit import font
ODA = {}
def oda(kod):
    def sar(f): ODA[kod] = f; return f
    return sar


@oda("CRASH")
def crash(o):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("ahsap", "lambri", "gri", "karo", "antrasit", gun=.55)
    o.bar(-.55, 0, w - .5, 0, .55, .92, "koyukahve", "lambri", "ahsap", "ahsap"); o.kahvemak(-.6, -1.75, .97, 180); o.kasa(-.55, .55, .97, 180); [o.fincan(-.5, -2.75 + .16 * i, .97) for i in range(4)]; [o.silindir(-.45, 1.25 + .13 * i, .97, 1.13, .035, "beyaz", n=8, r2=.045) for i in range(6)]
    o.kutu((-D + .35, -.6, .45), (.6, 3.4, .9), "antrasit", kati=True); o.kutu((-D + .35, -.6, .92), (.66, 3.5, .05), "ahsap", "ahsap"); o.kahvemak(-D + .4, -1.4, .95); o.siserafi(-D + .02, -.6, 3.2, 1.35, 2.5, 0, 2, (1, .82, .55), guc=16); [o.kutucuk(-D + .35, -.5 + .3 * i, .95, (.2, .2, .32), c, "urun") for i, c in enumerate(("kirmizi", "sari", "yesil", "beyaz"))]
    o.dolap(-D + .36, 1.75, .7, 2.05, renk="kirmizi"); o.dolap(-D + .36, 2.5, .7, 2.05, renk="siyah"); o.arkakapi(-2.6)
    with o.yer(0, e - .01, 0, -90): [o.tahta(0, -1.3 - .95 * i, 1.75, .82, 1.1) for i in range(4)]
    with o.yer(0, -e + .01, 0, 90): o.raf(.18, 2.4, 2.6, 2.2, .3, 0, 5, "ahsap")
    o.neon("CRASH", -D + .06, .9, 2.62, .16, (.35, 1, .55), isik=2.4, guc=5); [o.sarkit(-.6, -2.4 + 1.2 * i, 2.2, 9, tip="konik") for i in range(5)]; o.spotlar(2, 4, guc=16)


@oda("QBAR")
def qbar(o):
    """Köşedeki bar: önde ve yanda camlı kış bahçesi, ortada iki kat yüksek salon, caddeye bakan asma kat, dipte tuğla sahne."""
    yl, yr, ys, xb, xm, xs, xr, H, h1, zm = -2.5, 5.0, 7.05, -12.0, -2.2, -6.4, -5.4, 5.5, 2.95, 3.25; KO, TA = "4a3a44", "3a3038"
    o.yerde(xb, yl, 0, yr, 0, "bej", "desenli"); o.yerde(xs, yr, 0, ys, 0, "bej", "desenli")
    o.tavanda(xb, yl, xm, yr, H, TA); o.tavanda(xm, yl, 0, ys, h1, TA); o.tavanda(xs, yr, xm, ys, h1, TA)
    o.duvar((0, yl), (xm, yl), 0, h1, KO); o.duvar((xm, yl), (xb, yl), 0, H, KO); o.duvar((xb, yl), (xb, yr), 0, H, "tugla", "tugla", gen=.4); o.duvar((xb, yr), (xs, yr), 0, H, KO); o.duvar((xs, yr), (xs, ys), 0, h1, KO); o.duvar((xs, yr), (xr, yr), h1, H, KO, kati=False)
    # asma kat, alnı, merdiveni
    o.kutu(((xr + xm) / 2, (yl + yr) / 2 + .57, (h1 + zm) / 2 - .1), (xm - xr, yr - yl - 1.14, zm - h1 + .2), "281d21", kati=True, yuz="xXz"); o.yerde(xr, yl + 1.14, xm, yr, zm, "koyukahve", "parke", False); o.yerde(xm - .9, yl, xm, yl + 1.14, zm, "koyukahve", "parke")
    o.merdiven(-9.9, xm - .9, yl + .02, yl + 1.12, 0, zm); o.telkorkuluk((xr, yl + 1.16), (xr, yr), zm); o.telkorkuluk((xr, yl + 1.16), (xm - .9, yl + 1.16), zm)
    with o.yer(xr - .02, 0, 0, 180):   # alın salona bakar: neonlar ve afişler (yerel y ters)
        o.neon("BEER", 0, -3.35, 2.98, .27, (1, .12, .12), isik=3.0, cerceve=True, guc=8); o.neon("Q", 0, -1.05, 2.93, .66, (1, .16, .10), isik=3.2, guc=9, font=font("georgiab.ttf")); o.neon("BAR", 0, -.2, 2.98, .32, (1, .16, .10), isik=3.2, guc=5, font=font("georgiab.ttf"))
        for y, en, b in ((-4.35, .32, .44), (-2.2, .3, .42), (.75, .34, .3), (1.15, .28, .4)): o.cerceve(0, y, 2.98, en, b)
    for y in (yl + 1.32, 1.75, yr - .22):   # koyu kolonlar ve alev aplikler
        o.kutu((xr + .2, y + .05, H / 2), (.42, .42, H), "221a1e", kati=True)
        with o.yer(xr - .02, y + .05, 2.25, 180): o.silindir(.1, 0, 0, .16, .07, (1, .5, .16), "isik", 9, .1, isik=2.6); o.kutu((.04, 0, -.03), (.14, .1, .05), "siyah"); o.lamba(.25, 0, .15, 16, (1, .55, .22), .1)
    o.duzlem((xr - .3, yl + 1, H - .32), (0, yr - yl - 1, 0), (0, 0, .2), (1, .84, .38), "isik", 1.2, .9); o.kutu((xr - .2, (yl + yr) / 2 + .5, H - .4), (.34, yr - yl - 1, .12), TA, yuz="xXz"); o.lamba(xr - .6, 1.6, H - .3, 40, (1, .82, .42), .3, "AREA", (-1, 0, -.3), 6)
    # sahne
    o.kutu((xb + 1.25, .55, .15), (2.5, 5.3, .3), "1a1517", "parke", True); o.kutu((xb + 2.52, .55, .27), (.03, 5.3, .04), (1, .2, .12), "isik", isik=2.6, yuz="X"); o.lamba(xb + 2.7, .55, .25, 14, (1, .2, .12), .1, "AREA", (1, 0, -.3), 5)
    q = font("georgiab.ttf"); o.yazi("Q", xb + .12, -1.35, 3.35, 1.75, (1, .10, .08), 1.7, .1, font=q); o.lamba(xb + .7, -1.35, 3.3, 45, (1, .12, .1), .7); o.yuruyen(xb + .04, .75, 2.75, 1.35, guc=22); o.davul(xb + .95, 1.35, .3); o.mikrofon(xb + 2.0, -.7, .3); o.mikrofon(xb + 2.1, 1.9, .3); o.gitar(xb + .6, -.4, .3, 20); o.tabure(xb + 1.45, -1.0, "siyah"); o.gitar(xb + .6, 2.9, .3, -10, "bordo")
    o.hoparlor(xb + .5, -1.85, .3, 20, .5, 1.1); o.hoparlor(xb + .5, 3.0, 2.2, -15, .5, .9); o.hoparlor(xb + .55, -2.05, 3.9, 20, .45, .8); o.hoparlor(xb + 2.3, .55, .3, 0, .6, .34, .42)
    o.truss((xb + 3.4, yl + .15, 4.75), (xb + 3.4, yr - .15, 4.75), [(t, r, (xb + .8, y, 1.2)) for t, r, y in ((.12, (1, .1, .08), -1.2), (.3, (.1, 1, .25), 0), (.48, (1, .12, .5), 1.2), (.64, (.15, .3, 1), .4), (.8, (.1, 1, .3), 2.2), (.93, (.2, .25, 1), 2.6))])
    # bar tezgâhı: sağ duvarda
    with o.yer(-9.05, yr, 0, -90): o.siserafi(.02, 0, 4.6, 1.1, 2.9, 0, 4, (1, .7, .35), "koyukahve", guc=26); o.kutu((.3, 0, .45), (.55, 4.6, .9), "siyah", kati=True); o.bar(1.55, 0, 4.4, 0, .55, 1.1, "2b1c16", "lambri", "siyah", "smermer", (1, .18, .1)); [o.tabure(2.22, -1.8 + .9 * i, "siyah", arka=True) for i in range(5)]; [o.sarkit(1.55, -1.7 + .85 * i, 2.35, 9, tip="ampul") for i in range(5)]; o.bardaklar(1.5, .5, 1.13, 4, .3); o.bardaklar(1.5, -1.3, 1.13, 3, .3); o.kasa(1.45, 1.7, 1.12, 180)
    with o.yer(-6.75, yr - .02, 0, -90): o.ekran(.06, 0, 3.7, 1.1, isik=1.1)
    # masalar: salon, kış bahçesi, asma kat
    for x, y, d in ((-8.0, -.2, 0), (-8.0, 1.9, 0), (-6.6, .8, 0), (-6.5, 3.4, 90)): o.masa(x, y, .75, .75, 1.04, "koyukahve"); [o.tabure(x + .66 * math.cos(math.radians(a + d)), y + .66 * math.sin(math.radians(a + d)), "siyah", don=a + d + 180, arka=True) for a in (0, 90, 180)]; o.bardaklar(x, y, 1.06, 3)
    for y in (-1.6, .1, 3.0, 4.7): o.masa(-1.05, y, .7, .7, .75, "koyukahve"); [o.sandalye(-1.05 + a * .72, y, 0 if a < 0 else 180, "siyah", tip="duz") for a in (-1, 1)]; o.bardaklar(-1.05, y, .77, 2)
    for x in (-3.1, -4.7): o.masa(x, 6.1, .7, .7, .75, "koyukahve"); [o.sandalye(x + a * .7, 6.1, 0 if a < 0 else 180, "siyah") for a in (-1, 1)]
    for y in (-.3, 1.0, 3.4):
        with o.yer(-3.7, y, zm): o.kutu((0, 0, .74), (.7, .7, .04), "hardal", "ahsap"); o.kutu((0, 0, .37), (.07, .07, .72), "siyah"); [o.sandalye(a * .7, 0, 0 if a < 0 else 180, "siyah") for a in (-1, 1)]
    o.lamba(-3.6, 3.6, H - .4, 90, (.16, .25, 1), .4); o.lamba(-7.6, 1.2, H - .4, 150, (.8, .3, .6), .6); o.lamba(-6.4, 1.2, H - .2, 150, (1, .8, .66), 3, "AREA", (0, 0, -1), 5); o.lamba(-8.6, -1.4, 3.6, 22, (.3, .2, 1), .4)
    # afişler, spotlar, peri ışıkları
    with o.yer(0, yl + .01, 0, 90): [o.cerceve(0, 6.0 + .68 * i, 3.9 + (i * 5 % 3) * .12, .5, .66) for i in range(7)]; [o.cerceve(0, .7 + .6 * i, 1.7, .42, .58) for i in range(3)]
    [o.spot(x, y, H, 26, (1, .82, .62), "siyah", .09) for x in (-6.6, -8.4, -10.4) for y in (-1.4, 1.2, 3.8)]; [o.spot(x, y, h1, 18, (1, .8, .55), "siyah") for x, y in ((-1.1, -1.6), (-1.1, 1.2), (-1.1, 4.0), (-2.6, 6.1), (-4.6, 6.1))]
    o.peri(-.16, yl + .15, ys - .15, 1.5, h1 - .05, guc=7)
    with o.yer(0, ys - .16, 0, 90): o.peri(0, .3, -xs - .2, 1.7, h1 - .05, guc=6)
    o.lamba(-.1, (yl + ys) / 2, 1.5, 95, (.92, .97, 1), 2.6, "AREA", (-1, 0, -.1), ys - yl); o.lamba(-3.2, ys - .1, 1.9, 45, (.92, .97, 1), 1.7, "AREA", (0, -1, -.1), 6.2); o.lamba(xm - .1, 1.2, 4.4, 40, (.92, .97, 1), 1.9, "AREA", (-1, 0, -.1), 7)


@oda("BARCODE")
def barcode(o):
    """Koyu lambri, çerçeveler, dişliler, kırmızı minderler; dipte tuğla sahne ve kırmızı neon; önde sarmaşıklı ahşap teras."""
    w, D, h = o.w, o.D, o.h; e = w / 2; KA = "4b2a17"
    o.kabuk(KA, "lambri", "3f2a1c", "parke", "17141a", arka=("tugla", "tugla"), sag=("tugla", "tugla"), gun=.55); [o.kutu((-.9 - 1.25 * i, 0, h - .13), (.16, w, .26), "1b1512", "ahsap", yuz="xXz") for i in range(10)]
    # iki yüzlü bar: terasa ve salona bakar
    y0, y1 = -e + .15, -.25; m, L = (y0 + y1) / 2, y1 - y0; o.kutu((-.32, m, .54), (.5, L, 1.06), KA, "lambri", True); o.kutu((-.25, m, 1.09), (.72, L + .05, .05), "ahsap", "ahsap")
    with o.yer(-2.2, m, 0, 180): o.bar(0, 0, L, 0, .5, 1.1, "tugla", "tugla", "ceviz", "ahsap", (1, .12, .08)); [o.tabure(.85, -1.6 + .8 * i) for i in range(5)]
    o.kutu((-2.2, m, 2.55), (.5, L, .5), KA, "lambri", yuz="xXyYz"); o.neon("BARCODE", -2.46, m, 2.55, .24, (.95, .95, 1), 180, 2.2, guc=6); [o.silindir(-2.35 + .3 * (i % 2), y0 + .3 + .19 * i, 2.02, 2.24, .03, "7d8c91", "cam", 7, .04) for i in range(int(L / .19) - 2)]
    with o.yer(-1.25, -e, 0, 90): o.siserafi(.02, 0, 1.25, 1.15, 2.5, 0, 3, (1, .62, .3), "koyukahve", guc=12)
    o.dolap(-1.0, y1 - .36, .62, 1.9, 0, "mavi"); [o.sarkit(-.4, y0 + .5 + .85 * i, 2.35, 9, tip="kova") for i in range(5)]; [o.sarkit(-2.2, y0 + .4 + .9 * i, 1.98, 5, (1, .3, .18), tip="ampul") for i in range(5)]; o.kasa(-2.1, y0 + .5, 1.12); o.bardaklar(-2.2, m, 1.13, 4, .16); o.bardaklar(-.25, m + .8, 1.12, 3, .14)
    # sol duvar: fotoğraflar, harfler, neon
    with o.yer(0, -e + .01, 0, 90): o.cerceveler(0, 2.7, 8.0, 1.25, 2.45, 0); o.yazi("MUTLU YILLAR", .06, 5.2, 2.72, .26, "e8e4dc", kalin=.05, font=font("georgiab.ttf")); o.neon("PUB", .02, 5.4, 3.16, .2, (1, 1, 1), isik=2.6, zemin="b3221f", guc=8)
    # kafes duvar ve üstündeki dişliler
    with o.yer(-8.4, 0, 0):
        o.kutu((-.06, -e + .95, h / 2), (.1, 1.9, h), "1c1719", kati=True); o.kafes(0, -e, -e + 1.88, .0, 2.15); [o.cerceve(.0, -e + .35 + .58 * i, 2.48, .44, .54) for i in range(3)]; o.disli(0, -e + .55, 3.2, .42, dis=12); o.disli(0, -e + 1.32, 3.08, .30, dis=10, donus=.2); o.disli(0, -e + 1.75, 3.38, .2, dis=9)
    # sahne
    sx = -D + 2.5; o.kutu((-D + 1.25, .3, .11), (2.5, 5.4, .22), "1a1412", "parke", True); [o.yol([(sx + .03, -2.35, .15), (sx + .03, 2.95, .15)], .016, (1, .1, .08), "isik", 5, 3.4)]; o.lamba(sx + .2, .3, .2, 26, (1, .12, .1), .12, "AREA", (1, 0, -.1), 5.2)
    o.neon("BAR CODE", -D + .02, .45, 2.62, .44, (1, .14, .12), isik=3.4, guc=55, aralik=1.12); o.davul(-D + 1.05, .7, .22, renk="siyah"); o.mikrofon(-D + 1.9, -.7, .22); o.mikrofon(-D + 1.9, 2.1, .22); o.gitar(-D + .55, -1.2, .22, 10, "bordo"); o.gitar(-D + .5, 2.4, .22, -10); [o.hoparlor(-D + .55, y, .22, a, .55, 1.15) for y, a in ((-2.0, 15), (2.95, -15))]
    o.truss((-D + 3.6, -e + .1, 3.18), (-D + 3.6, e - .1, 3.18), [(t, r, (-D + 1, y, 1)) for t, r, y in ((.25, (1, .1, .12), -1), (.42, (.55, .15, 1), .6), (.58, (.15, .3, 1), 1), (.75, (1, .1, .2), 2))])
    # sağ duvar: ekranlar, afişler, çark, sedir
    with o.yer(0, e - .01, 0, -90):
        o.ekran(.08, -2.2, 2.55, 1.15, isik=1.3); o.ekran(.08, -6.6, 2.55, 1.15, renk="turuncu", isik=1.2); [o.cerceve(0, -3.5 - .62 * i, 2.35 + .1 * (i % 2), .46, .62, renk=("siyah", "kirmizi")[i % 2]) for i in range(4)]; o.neon("OPEN", .02, -.7, 2.6, .2, (.25, .5, 1), isik=3, cerceve=True, guc=9)
        with o.yer(.03, -8.1, 2.45): [o.yuz([(.03, 0, 0), (.03, .5 * math.cos(a), .5 * math.sin(a)), (.03, .5 * math.cos(a + math.tau / 16), .5 * math.sin(a + math.tau / 16))], ("kirmizi", "siyah")[i % 2]) for i, a in enumerate(math.tau * k / 16 for k in range(16))]; o.yol([(.04, .5 * math.cos(math.tau * i / 20), .5 * math.sin(math.tau * i / 20)) for i in range(21)], .03, "altin", "metal", 5)
        o.kutu((.24, -5.3, .36), (.46, 6.4, .72), KA, "lambri", True); o.kutu((.24, -5.3, .77), (.48, 6.4, .1), "kirmizi")
    # yüksek masalar, kırmızı minderli tabureler
    for x, y, u, n in ((-4.6, -3.35, "hardal", 4), (-6.9, -3.35, "ahsap", 4), (-5.2, .1, "ahsap", 4), (-7.6, .2, "hardal", 4), (-9.6, -3.4, "ahsap", 3)):
        o.masa(x, y, 1.25, .72, 1.02, u, tip="dort", don=0); [o.tabure(x + a * .33, y + b * .68) for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1))[4 - n:]]; o.bardaklar(x, y, 1.04, 3)
    for x in (-3.4, -5.3, -7.2): o.masa(x, 3.35, .75, .7, 1.02, "ahsap", tip="dort"); [o.tabure(x + a * .3, 2.72) for a in (-1, 1)]; o.bardaklar(x, 3.35, 1.04, 2)
    [o.sarkit(x, y, 2.45, 13, (1, .62, .34), tip="konik") for x, y in ((-4.6, -3.3), (-6.9, -3.3), (-5.2, .1), (-7.6, .2), (-3.4, 3.3), (-5.3, 3.3), (-7.2, 3.3))]; o.lamba(-6, 0, h - .35, 55, (.75, .12, .3), .6); o.arkakapi(3.9, "bordo", "WC")
    # teras: çıtalı tavandan sarkan sarmaşık, kova lambalar, duvar lambaları
    o.sarkan((.6, -e + .2, 3.12), (.6, e - .3, 3.12), 46, (.1, .55), "yaprak2", ("yaprak",), .55); o.sarkan((2.0, -e + .3, 3.12), (2.2, e - .4, 3.12), 40, (.08, .4), "yaprak2", ("yaprak",), .55); o.sarkan((3.3, -e + .2, 3.1), (3.3, e - .2, 3.1), 44, (.12, .6), "yaprak2", ("yaprak",), .5)
    o.lamba(1.8, 0, 6, 900, (1, .97, .9), 4, "AREA", (0, 0, -1), 9)


# ================================================================ ortak parçalar
def sol(o): return o.yer(0, -o.w / 2 + .01, 0, 90)   # sol duvar: yerel y = camdan içeriye uzaklık
def sag(o): return o.yer(0, o.w / 2 - .01, 0, -90)   # sağ duvar: yerel y = -(camdan içeriye uzaklık)
def paneller(o, nx, ny, guc=42): [o.panel(-o.D * (i + .5) / nx, -o.w / 2 + o.w * (j + .5) / ny, guc) for i in range(nx) for j in range(ny)]
def camli(o, duvar, desen, zemin, zdesen, tavan, arka=None, yan=-2.45, sol_=None, sag_=None, gun=1.0):
    """Üç yanı cam kış bahçesi: döşeme, tavan, arka duvar ve yan duvarların camdan sonraki kısmı."""
    e, D, h = o.w / 2, o.D, o.h; o.yerde(-D, -e, 0, e, 0, zemin, zdesen); o.tavanda(-D, -e, 0, e, h, tavan); o.duvar((-D, -e), (-D, e), 0, h, *(arka or (duvar, desen)))
    if yan > -D: o.duvar((yan, -e), (-D, -e), 0, h, *(sol_ or (duvar, desen))); o.duvar((-D, e), (yan, e), 0, h, *(sag_ or (duvar, desen)))
    o.lamba(-.1, 0, 1.5, 14 * o.w * gun, (.92, .97, 1), 2.4, "AREA", (-1, 0, -.1), o.w * .95); [o.lamba(max(yan, -D) / 2, b * (e - .08), 1.5, 10 * min(-yan, D) * gun, (.92, .97, 1), 2.4, "AREA", (0, -b, -.1), min(-yan, D)) for b in (-1, 1)]
def dalga(o, z, y0, y1, faz, genlik=.09, renk=(1, .93, .72)): o.yol([(.03, y0 + (y1 - y0) * i / 22, z + genlik * math.sin(i * .9 + faz) + genlik * .6 * math.sin(i * .37 + faz * 2)) for i in range(23)], .011, renk, "isik", 4, 2.6)
def gul(o, y, z, R):
    """Duvarda iç içe dalgalı halkalardan gül, aralarında ışık çizgileri."""
    K = ("6b2a30", "caa7a0", "39443a", "8a3038", "c4a097", "4a3a34", "39443a", "caa7a0", "7a2a30", "39443a", "b98f86", "8f1f2a"); n = 34
    for k, c in enumerate(K):
        r = R * (1 - k / len(K)); f = k * 1.7; q = [(.012 + .004 * k, y + r * (1 + .085 * math.sin(5 * a + f) + .05 * math.sin(9 * a - f)) * math.cos(a), z + r * (1 + .085 * math.sin(5 * a + f) + .05 * math.sin(9 * a - f)) * math.sin(a) * .98) for a in [math.tau * i / n for i in range(n)]]; m = (.012 + .004 * k, y, z)
        [o.yuz([m, q[i], q[(i + 1) % n]], c) for i in range(n)]
        if k % 2 == 0: o.yol([(p[0] + .015, p[1], p[2]) for p in q + q[:1]], .009, (1, .93, .74), "isik", 4, 2.8)
    o.lamba(.35, y, z, 26, (1, .9, .72), R)
def telefon_tezgahi(o, x, y, L, don=0, govde="beyaz", led=(.6, .8, 1)):
    with o.yer(x, y, 0, don):
        o.kutu((0, 0, .45), (.6, L, .9), govde, kati=True); o.kutu((0, 0, .925), (.64, L + .04, .05), "krom", "metal"); o.kutu((.305, 0, .82), (.01, L - .1, .03), led, "isik", isik=2.2, yuz="X"); n = int(L / .16)
        [o.kutu((dx, -L / 2 + .12 + (L - .24) * i / max(1, n - 1), .96), (.15, .075, .012), ("siyah", "antrasit", "lacivert", "beyaz")[(i * 3 + (dx > 0)) % 4]) for i in range(n) for dx in (-.14, .12)]
def aski(o, y0, y1, z0, z1, renk="beyaz"):
    """Aksesuar askılı pano (yüzü +x)."""
    o.kutu((.02, (y0 + y1) / 2, (z0 + z1) / 2), (.04, y1 - y0, z1 - z0), renk, yuz="XyYzZ"); n, m = int((y1 - y0) / .2), int((z1 - z0) / .3)
    [o.kutu((.07, y0 + (y1 - y0) * (i + .5) / n, z0 + (z1 - z0) * (j + .5) / m), (.04, .13, .21), o.r.choice(("siyah", "mavi", "kirmizi", "beyaz", "turuncu", "pembe", "yesil", "sari")), "urun", yuz="XyYzZ") for i in range(n) for j in range(m)]


# ================================================================ türüne göre döşenen dükkânlar
def kirtasiye(o, renk="mavi", ad="KIRTASİYE", kitap=True):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("beyaz", "duz", "krem", "karo", "beyaz", gun=.8); L = D - 1.9
    with sol(o): o.raf(.18, D / 2 + .45, L, 2.2, .34, 0, 5, "beyaz", "kitap" if kitap else "urun")
    with sag(o): o.raf(.18, -D / 2 - .45, L, 2.2, .34, 0, 5, "beyaz", "urun"); [o.cerceve(0, -.75, 1.6, .55, .8, renk=renk)]
    for s in (-1, 1) if w > 4.4 else ():
        with o.yer(-D * .46, s * .17, 0, -90 * s): o.raf(0, 0, D * .4, 1.35, .32, 0, 3, "beyaz", ("urun", "kitap")[s > 0])
    o.bar(-D + 1.35, 0, w * .5, 0, .55, 1.0, renk, "duz", "beyaz", "duz"); o.kasa(-D + 1.35, .35, 1.04, 180); [o.kutucuk(-D + .4, y, 0, (.6, .7, 1.05), "gri") or o.kutucuk(-D + .4, y, 1.05, (.5, .6, .12), "beyaz") or o.kutucuk(-D + .62, y + .1, 1.0, (.1, .3, .05), "siyah") for y in (-w * .22, w * .2)]
    o.yazi(ad, -D + .03, 0, h - .45, min(.3, w * .6 / len(ad)), renk, kalin=.03); o.kutucuk(-1.1, -e + 1.1, 0, (.35, .35, 1.2), renk, "urun"); paneller(o, 2 if D < 8 else 3, 1 if w < 4 else 2)


def doviz(o, renk="lacivert", ad="DÖVİZ"):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("krem", "duz", "bej", "smermer", "beyaz", gun=.7); x = -D + 1.7
    o.bar(x, .0, w - .1, 0, .5, 1.08, renk, "duz", "siyah", "smermer", (1, .85, .5)); [o.kutu((x, y, 1.72), (.05, .05, 1.2), "krom", "metal", yuz="xXyY") for y in (-e + .1, -w / 6, w / 6, e - .1)]; o.kutu((x, 0, 2.32), (.08, w - .1, .08), "krom", "metal"); [o.kasa(x - .1, y, 1.13, 180) for y in (-w / 4, w / 4)]
    with o.yer(-D, 0, h - .72): o.kutu((.03, 0, 0), (.06, min(2.6, w - .5), .95), "siyah"); [o.yazi(t, .06, -.75, .32 - .21 * i, .1, "beyaz", 1.2, .01) or o.yazi(v, .06, .1, .32 - .21 * i, .1, (1, .25, .15), 2.2, .01) or o.yazi(q, .06, .8, .32 - .21 * i, .1, (.3, 1, .35), 2.2, .01) for i, (t, v, q) in enumerate((("USD", "00.00", "00.00"), ("EUR", "00.00", "00.00"), ("GBP", "00.00", "00.00"), ("TRY", "00.00", "00.00")))]
    o.yazi(ad, -D + .03, 0, 1.55, .2, "altin", kalin=.03); [o.sandalye(-.9, y, 180 if y < 0 else 180, "antrasit") for y in (-e + .5, -e + 1.05)]; o.bitki(-.55, e - .4, 0, 1.3)
    with sag(o): [o.cerceve(0, -1.3 - .8 * i, 1.7, .55, .75, renk=renk) for i in range(2)]
    paneller(o, 2, 1 if w < 4.4 else 2, 36)


def telefoncu(o, renk="mavi", ad="MOBILE"):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("beyaz", "duz", "gri", "karo", "beyaz", arka=(renk, "duz"), gun=.8)
    with sol(o): aski(o, 1.0, D - .8, .95, 2.35); telefon_tezgahi(o, .45, D / 2, D - 2.2)
    with sag(o): aski(o, -D * .55, -.9, .95, 2.35); telefon_tezgahi(o, .45, -D * .4, D * .45) if w > 4 else None; o.ekran(.05, -D * .75, 1.9, 1.2, renk="turuncu"); o.cerceve(0, -D * .9, 1.8, .6, .9, renk="siyah")
    telefon_tezgahi(o, -D + 1.3, 0, min(2.6, w * .55), 0, renk); o.kasa(-D + 1.3, .4, .96, 180); o.raf(-D + .16, 0, min(3, w * .7), 1.0, .28, 0, 2, "beyaz"); o.yazi(ad, -D + .03, 0, 2.25, min(.32, w * .72 / len(ad)), "beyaz", 1.4, .04); paneller(o, 2, 1 if w < 4 else 2, 46)


def market(o, renk="yesil", ad="MARKET"):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("beyaz", "duz", "krem", "karo", "beyaz", gun=.8); n = max(1, int((w - 2.4) / 1.9))
    with sol(o): [o.dolap(.34, 1.6 + .72 * i, .7, 2.1, renk=("mavi", "kirmizi", "siyah", "yesil")[i % 4]) for i in range(int((D - 2.6) / .72))]
    with sag(o): o.raf(.2, -D / 2 - 1.1, D - 3.2, 2.1, .38, 0, 5, "beyaz")
    for i in range(n):
        y = -e + 1.9 + 1.05 + (w - 3.9) * (i / max(1, n - 1) if n > 1 else .5) - .4
        for s in (-1, 1):
            with o.yer(-D * .58, y + s * .19, 0, -90 * s): o.raf(0, 0, D * .5, 1.55, .36, 0, 4, "beyaz")
    o.raf(-D + .22, 0, w - 1.8, 2.1, .38, 0, 5, "beyaz"); o.bar(-1.35, e - 1.05, 1.5, 180, .6, 1.0, renk, "duz", "beyaz", "duz"); o.kasa(-1.4, e - .8, 1.04, 0); o.raf(-.45, e - 1.0, 1.4, 1.1, .3, 180, 3, "beyaz"); o.yazi(ad, -D + .03, 0, h - .35, .3, renk, kalin=.03); paneller(o, 3, 2 if w > 5 else 1)


def ocakbasi(o, renk="kirmizi", ad="DÖNER", et=2, masa="acikahsap", sand="kirmizi"):
    """Dönerci, tantunici, kokoreççi: camın dibinde ocak ve dönerler, arkada masalar."""
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("beyaz", "metro", "gri", "karo", "beyaz", sag=(renk, "duz"), gun=.7); L = min(w * (.52 if w > 4.6 else .45), 3.2); y = -e + L / 2 + .1
    o.bar(-1.25, y, L, 0, .7, 1.02, renk, "metro", "krom", "metal"); o.kutu((-2.6, y, .45), (.6, L, .9), "krom", "metal", True); o.kutu((-2.6, y, 2.35), (.8, L, .5), "krom", "metal"); [o.boru((-1.0, y - L / 2 + L * i / 3, 1.04), (-1.1, y - L / 2 + L * i / 3, 1.5), .012, "krom", "metal", 4) for i in range(4)]; o.boru((-1.1, y - L / 2, 1.5), (-1.1, y + L / 2, 1.5), .016, "krom", "metal", 5); [o.kutu((-1.3, y - L / 2 + .25 + .42 * i, 1.08), (.4, .36, .05), o.r.choice(("a5401c", "8fae4a", "c0392b", "e8dcc0", "c98a3a")), gen=2) for i in range(int((L - .5) / .42))]
    for i in range(et): k = -e + .55 + .75 * i; o.kutu((-2.72, k, 1.35), (.1, .42, .85), "antrasit"); o.duzlem((-2.66, k - .17, 1.0), (0, .34, 0), (0, 0, .7), (1, .35, .12), "isik", 1, 1.7); o.silindir(-2.45, k, 1.0, 1.12, .1, "7a3d1c", n=12, r2=.19); o.silindir(-2.45, k, 1.12, 1.62, .19, "8a4720", n=12, r2=.23); o.silindir(-2.45, k, .9, 1.85, .015, "krom", "metal", 5); o.lamba(-2.2, k, 1.35, 7, (1, .5, .25), .3)
    o.dolap(-2.65, y + L / 2 + .55, .65, 2.0, renk="kirmizi") if w > 4.6 else None; o.kasa(-1.25, y + L / 2 - .3, 1.05, 0)
    with o.yer(-2.9, y, 2.72): [o.kutu((.03, -L / 2 + L * (i + .5) / 3, -.02), (.05, L / 3 - .05, .42), (1, .93, .8), "isik", isik=.8, yuz="X") or o.cerceve(.055, -L / 2 + L * (i + .5) / 3, -.02, L / 3 - .16, .34, renk=renk) for i in range(3)]
    ns = 2 if w > 3.8 else 1
    for i in range(max(1, int((D - 4.4) / 1.35))):
        for s in ((-1, 1) if ns == 2 else (1,)): x = -4.6 - 1.35 * i; yy = s * (e - .75) if ns == 2 else -(e - .5); o.masa(x, yy, .7, .7, .75, masa); [o.sandalye(x + a * .62, yy, 0 if a < 0 else 180, sand) for a in (-1, 1)]
    with sag(o): o.yazi(ad, .01, -D * .55, 2.1, min(.34, D * .4 / len(ad)), "beyaz", 1.2, .03); [o.cerceve(0, -D * .3 - 1.3 * i, 1.55, .6, .45, renk="siyah") for i in range(2)]
    paneller(o, 2, ns, 40)


def kafe(o, duvar="krem", desen="duz", zemin="acikahsap", zdesen="parke", tavan="antrasit", govde="ceviz", vurgu="yesil", ad="CAFE", sand="ahsap", koltuk="taba", tip="konik", arka=None, neon=(1, .85, .5), guc=16):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk(duvar, desen, zemin, zdesen, tavan, arka=arka or (govde, "lambri"), gun=.8); L = min(w - 1.5, 4.2); y = -e + L / 2 + .15
    o.bar(-D + 1.9, y, L - 1.5, 0, .65, 1.05, govde, "lambri", "beyaz", "bmermer"); o.vitrin(-D + 1.9, y + L / 2 - .1, 1.4, 0, 1.3, .72, govde); o.kutu((-D + .35, y, .45), (.6, L, .9), govde, "lambri", True); o.kutu((-D + .35, y, .92), (.64, L + .04, .05), "beyaz", "bmermer"); o.kahvemak(-D + .4, y - L / 4, .95); o.kasa(-D + 1.85, y + .1, 1.08, 180); [o.fincan(-D + .4, y + .1 + .17 * i, .95) for i in range(5)]
    [o.kutu((-D + .16, y, z), (.28, L - .3, .04), "ahsap", "ahsap") for z in (1.6, 2.05)]; [o.silindir(-D + .16, y - L / 2 + .3 + .24 * i, z + .02, z + .02 + o.r.uniform(.1, .22), .05, o.r.choice(("beyaz", vurgu, "krem", "kahve", "siyah")), n=8) for i in range(int((L - .4) / .24)) for z in (1.6, 2.05)]
    o.neon(ad, -D + .02, y, h - .38, min(.3, L * .8 / len(ad)), neon, guc=12); [o.sarkit(-D + 1.9, y - L / 2 + .4 + .9 * i, 2.1, 10, tip=tip) for i in range(max(2, int(L / .9)))]
    with sag(o):
        q = D - 2.6; o.koltuk(.42, -q / 2 - .7, q, 0, koltuk, "kapitone", .95, False); [o.masa(1.1, -1.1 - 1.25 * i, .65, .7, .75, "ceviz") for i in range(int(q / 1.25))]; [o.sandalye(1.72, -1.1 - 1.25 * i, 180, sand) for i in range(int(q / 1.25))]; [o.cerceve(0, -1.2 - 1.3 * i, 1.85, .6, .8, renk="siyah") for i in range(int(q / 1.3))]
    if w > 5:
        for i in range(int((D - 3.4) / 1.6)): x = -1.2 - 1.6 * i; o.yuvarlak(x, -e + 1.3, .38, .74, "ceviz", desen="ahsap"); [o.sandalye(x + .62 * math.cos(q), -e + 1.3 + .62 * math.sin(q), math.degrees(q) + 180, sand) for q in (.6, 2.7, 4.7)]; o.sarkit(x, -e + 1.3, 2.0, 12, tip=tip)
    n = int((w - 5.6) / 2.1) if w > 7.5 else 0
    for j in range(n):   # geniş salonun ortası
        y1 = -e + 3.2 + (w - 5.9) * (j + .5) / n
        for i in range(int((D - 3.6) / 1.7)): x = -1.3 - 1.7 * i; o.masa(x, y1, .8, .8, .75, "ceviz"); [o.sandalye(x + .7 * math.cos(q), y1 + .7 * math.sin(q), math.degrees(q) + 180, sand) for q in ((0, math.pi) if (i + j) % 2 else (math.pi / 2, -math.pi / 2, 0))]; o.sarkit(x, y1, 2.15, 16, tip=tip); [o.fincan(x + a, y1 + a, .75) for a in (-.16, .16)]
    o.bitki(-.5, -e + .4, 0, 1.6); o.bitki(-D + 3.1, -e + .35, 0, 1.3, tur="cali"); o.spotlar(3 if D > 7 else 2, 2 if w < 7 else 4, guc=guc)


@oda("GUNES")
def _(o): kirtasiye(o, "sari", "GÜNEŞ KIRTASİYE")
@oda("YAPI")
def _(o): kirtasiye(o, "mavi", "YAPI KIRTASİYE")
@oda("HARMONY")
def _(o): kirtasiye(o, "mor", "HARMONY KIRTASİYE")
@oda("INFOFM")
def _(o): kirtasiye(o, "turuncu", "İNFO FM KIRTASİYE")
@oda("FOTO")
def _(o):
    kirtasiye(o, "kirmizi", "FOTO ÖZAY", False)
    with sag(o): [o.cerceve(.36, -1.5 - .7 * i, 2.45, .6, .4, renk="kirmizi") for i in range(5)]
@oda("BANKA")
def _(o): doviz(o, "siyah", "PARA TRANSFERİ")
@oda("MONTRA")
def _(o): doviz(o, "lacivert", "MONTRA DÖVİZ")
@oda("TATIS")
def _(o): doviz(o, "mavi", "TATİS DÖVİZ")
@oda("ERTUR")
def _(o): telefoncu(o, "kirmizi", "ERTÜR MOBILE")
@oda("TELEFON")
def _(o): telefoncu(o, "lacivert", "MOBİL")
@oda("TURKCELL")
def _(o): telefoncu(o, "sari", "TURKCELL")
@oda("SEZAI")
def _(o): telefoncu(o, "lacivert", "SEZAI")
@oda("TEKNO")
def _(o): telefoncu(o, "mavi", "TEKNO ASYA")
@oda("HAPPY")
def _(o): market(o, "yesil", "HAPPY BUY")
@oda("KOKOREC")
def _(o): ocakbasi(o, "kirmizi", "KOKOREÇ", 1)
@oda("MYSOS")
def _(o): ocakbasi(o, "turuncu", "MYSOS DÖNER", 2, sand="siyah")
@oda("NAR")
def _(o): kafe(o, "f3ddd6", vurgu="kirmizi", ad="NAR CAFE", koltuk="bordo", neon=(1, .3, .25))
@oda("EFGAR")
def _(o): kafe(o, "3f3029", "duz", "koyukahve", "parke", "siyah", "koyukahve", "altin", "EFGAR", "taba", "taba", "ampul", neon=(1, .75, .35), guc=34)
@oda("STOCKHOLM")
def _(o): kafe(o, "e9eef2", "duz", "acikahsap", "parke", "beyaz", "ahsap", "mavi", "STOCKHOLM", "beyaz", "2f4a63", "konik", neon=(1, .88, .35))
@oda("ADACATI")
def _(o):
    kafe(o, "e6ead9", "duz", "bej", "desenli", "beyaz", "acikahsap", "yesil", "ADAÇATI", "yesil", "koyuyesil", "ampul", neon=(.55, 1, .5)); o.sarkan((-1, -o.w / 2 + .3, o.h - .1), (-o.D + 2.4, -o.w / 2 + .3, o.h - .1), 26, (.1, .5), "yaprak2", ("yaprak",), .5)
@oda("TEETA")
def _(o): kafe(o, "f6d9e2", "duz", "beyaz", "karo", "beyaz", "pembe", "pembe", "TEETA", "beyaz", "pembe", "ampul", ("f0b6c8", "metro"), neon=(1, .45, .7))


@oda("ECZANE")
def eczane(o):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("beyaz", "duz", "beyaz", "bmermer", "beyaz", gun=.8)
    with sol(o): o.raf(.18, D / 2, D - 2.4, 2.25, .32, 0, 6, "beyaz")
    with sag(o): o.raf(.18, -D / 2, D - 2.4, 2.25, .32, 0, 6, "beyaz")
    o.bar(-D + 2.1, .3, w - 1.5, 0, .55, 1.02, "beyaz", "duz", "yesil", "duz", (.3, 1, .5)); o.kasa(-D + 2.1, .6, 1.06, 180); o.kutu((-D + .3, 0, 1.0), (.5, w - .3, 2.0), "beyaz", "urun", True); [o.kutu((-D + .06, 0, 2.42), b, (.25, 1, .4), "isik", isik=2.2, yuz="XyYzZ") for b in ((.06, .5, .16), (.06, .16, .5))]; o.lamba(-D + .5, 0, 2.4, 12, (.3, 1, .5), .3)
    [o.sandalye(-.8, y, 180, "yesil") for y in (-e + .75, -e + 1.3)]; o.bitki(-.5, e - .4, 0, 1.2); paneller(o, 3, 1, 50)


@oda("PARFUM")
def parfum(o):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("2a2426", "duz", "beyaz", "bmermer", "siyah", gun=.6)
    with sol(o): o.siserafi(.02, D / 2 + .3, D - 1.8, .5, 2.3, 0, 5, (1, .88, .68), "siyah", "duz", 40)
    with sag(o): o.siserafi(.02, -D / 2 - .3, D - 1.8, .5, 2.3, 0, 5, (1, .88, .68), "siyah", "duz", 40)
    for x in (-2.2, -4.2): o.kutu((x, 0, .45), (1.0, 1.7, .9), "siyah", kati=True); o.kutu((x, 0, .92), (1.06, 1.76, .05), "altin", "metal"); [o.silindir(x + a, b, .945, .945 + o.r.uniform(.1, .2), .04, o.r.choice(("e6b98a", "caa0b8", "d8d3b0", "9db7c9", "c98a3a")), "cam", 6) for a in (-.3, 0, .3) for b in (-.65, -.4, -.15, .1, .35, .6)]
    o.bar(-D + 1.0, 0, 2.6, 0, .55, 1.05, "siyah", "duz", "beyaz", "bmermer", (1, .8, .45)); o.kasa(-D + 1.0, .6, 1.09, 180); o.neon("D&P PARFÜM", -D + .02, 0, 2.2, .26, (1, .82, .45), guc=14); o.halka(-3.2, 0, 2.35, .7, guc=50); o.spotlar(3, 3, guc=18, cerceve="siyah")


@oda("TATTOO")
def tattoo(o):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("26262a", "duz", "gri", "karo", "siyah", arka=("tugla", "tugla"), gun=.7)
    with sol(o): o.cerceveler(0, .7, D - .6, 1.0, 2.6)
    with sag(o): o.cerceveler(0, -D * .55, -.6, 1.1, 2.6, renk="bordo"); o.raf(.18, -D + 1.2, 1.6, 1.9, .3, 0, 5, "siyah")
    o.koltuk(-1.3, -e + .5, 1.7, 90, "bordo", kol=True); o.masa(-1.3, -e + 1.35, .5, .9, .42, "siyah", desen="duz")
    for x in (-3.0, -4.6): o.kutu((x, .5, .5), (.55, .55, .16), "siyah", kati=True); o.kutu((x, .5, .22), (.12, .12, .44), "krom", "metal"); o.kutu((x + .75, .5, .46), (.95, .5, .1), "siyah"); o.kutu((x - .35, .5, .85), (.14, .5, .62), "siyah"); o.lamba(x, .5, 2.1, 22, (1, .97, .92), .3); o.kutucuk(x, 1.3, 0, (.4, .5, .85), "kirmizi", "metal")
    o.neon("INK", -D + .02, 0, 2.1, .5, (1, .12, .15), guc=45); o.bar(-.9, e - .9, 1.2, 180, .5, 1.05, "siyah", "lambri", "siyah", "smermer", (1, .1, .1)); o.spotlar(3, 2, guc=17, cerceve="siyah")


@oda("BESTNET")
def bestnet(o):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("1d1f28", "duz", "siyah", "hali", "14151b", gun=.45); r = ((.1, .4, 1), (1, .15, .6), (.2, 1, .5), (.6, .2, 1))
    def masalar(x0, n, don, y):
        for i in range(n):
            with o.yer(x0 - 1.05 * i, y, 0, don): o.kutu((.32, 0, .73), (.6, 1.0, .04), "siyah"); [o.kutu((.32, b * .48, .36), (.55, .03, .72), "siyah") for b in (-1, 1)]; o.ekran(.12, 0, 1.08, .62, renk=("mavi", "mor", "yesil", "turuncu")[i % 4], isik=1.5); o.kutu((.42, 0, .765), (.14, .42, .02), r[i % 4], "isik", isik=1.3); o.kutucuk(.3, .4, .76, (.4, .16, .36), "siyah"); o.kutu((.51, .4, .95), (.005, .1, .26), r[(i + 1) % 4], "isik", isik=1.8, yuz="X"); o.sandalye(1.05, 0, 180, "siyah", minder=("kirmizi", "mavi", "yesil", "mor")[i % 4]); o.kati.append((o.y[-1].copy(), (.32, 0, .5), (.6, 1.0, 1.0)))
    n = int((D - 2.6) / 1.05); masalar(-2.0, n, 90, -e + .02); masalar(-2.0, n, -90, e - .02); masalar(-2.6, n - 1, 90, .05) if w > 5.4 else None
    [o.kutu((-D / 2, s * (e - .02), 2.5), (D - .4, .02, .05), r[(s > 0) * 2], "isik", isik=2.6, yuz="yYzZ") or o.lamba(-D / 2, s * (e - .25), 2.4, 60, r[(s > 0) * 2], .2, "AREA", (0, -s, -.4), D - 1) for s in (-1, 1)]
    o.neon("BEST NET", -D + .02, 0, 2.2, .42, (1, .8, .2), guc=30); o.bar(-1.0, e - 1.0, 1.6, 180, .5, 1.05, "siyah", "duz", "siyah", "smermer", (.2, .5, 1)); o.kasa(-1.05, e - 1.0, 1.09, 0); [o.panel(-D * (i + .5) / 3, 0, 14, 1.2, .1, (.75, .85, 1)) for i in range(3)]


@oda("PHONEX")
def phonex(o):
    telefoncu(o, "mavi", "PHONEX COMPUTER"); [o.masa(x, .5, .7, 1.3, .8, "beyaz", desen="duz", tip="dort") or o.ekran(x - .1, .25, 1.08, .55, renk="mavi") or o.kutucuk(x, .85, .8, (.42, .2, .42), "siyah") for x in (-2.2, -3.8)]


@oda("ARCELIK")
def arcelik(o):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("beyaz", "duz", "beyaz", "bmermer", "beyaz", arka=("kirmizi", "duz"), gun=1); B = ("beyaz", "krom", "beyaz", "antrasit")
    def buz(x, y, d, c): 
        with o.yer(x, y, 0, d): o.kutu((0, 0, .95), (.65, .72, 1.88), c, "metal" if c == "krom" else "duz", True); o.kutu((.328, 0, 1.22), (.006, .7, .012), "siyah", yuz="X"); [o.kutu((.35, .28, z), (.03, .025, .4), "krom", "metal") for z in (.95, 1.5)]
    def cam_(x, y, d, c):
        with o.yer(x, y, 0, d): o.kutu((0, 0, .43), (.58, .62, .85), c, kati=True); o.kutu((.292, 0, .78), (.006, .56, .1), "gri", yuz="X")
        with o.yer(x, y, .42, d, 90): o.silindir(0, 0, .28, .31, .19, "krom", "metal", 16); o.silindir(0, 0, .31, .315, .15, "siyah", n=16)
    with sol(o): [buz(.36, 1.4 + .85 * i, 0, B[i % 4]) for i in range(int((D - 2) / .85))]
    with sag(o): [cam_(.33, -1.4 - .75 * i, 0, B[(i // 2) % 2 * 3]) for i in range(int((D - 2) / .75))]; [o.ekran(.05, -2.2 - 2.2 * i, 1.95, 1.5, renk=("mavi", "turuncu", "yesil")[i % 3], isik=1.3) for i in range(3)]
    for x in (-2.4, -4.6): [cam_(x, -2.6 + .72 * i, 0, B[i % 2 * 3]) for i in range(3)]; [buz(x, 1.0 + .85 * i, 0, B[(i + 1) % 4]) for i in range(3)]
    o.bar(-D + 1.4, 0, 3.2, 0, .6, 1.0, "beyaz", "duz", "kirmizi", "duz"); o.kasa(-D + 1.4, .5, 1.04, 180); o.yazi("ARÇELİK", -D + .03, 0, 2.2, .5, "beyaz", 1.4, .05); paneller(o, 3, 4, 46)


# ================================================================ fotoğraflarına bakılarak döşenen mekânlar
@oda("EHLIKEYF")
def ehlikeyf(o):
    """Karanlık canlı müzik barı: açık taş-tuğla kolonlar, kemerli pencereli krem duvar, yeşil sedir, dipte kapitone sahne ve neon."""
    w, D, h = o.w, o.D, o.h; e = w / 2; TAS = ("b3a48e", "tugla"); o.kabuk("2a2220", "duz", "koyukahve", "parke", "191618", arka=("26221f", "kapitone"), sol=TAS, gun=.45); [o.kutu((-1.6 - 1.7 * i, 0, h - .1), (.18, w, .2), "2b1d14", "ahsap", yuz="xXz") for i in range(7)]
    for x in (-4.2, -8.2):   # taş kaplı kolonlar
        o.kutu((x, .3, h / 2), (.5, .5, h), *TAS, True); o.cerceve(x + .255, .3, 1.9, .3, .5)
    with sol(o):   # bar solda: sarı ışıklı raf
        o.siserafi(.02, 4.4, 4.6, 1.1, 2.7, 0, 4, (1, .72, .28), "koyukahve", guc=34); o.kutu((.28, 4.4, .45), (.5, 4.6, .9), "siyah", kati=True); o.bar(1.5, 4.4, 4.8, 0, .55, 1.1, "2b1c14", "lambri", "siyah", "smermer", (1, .6, .2)); [o.tabure(2.18, 2.5 + .95 * i, "siyah", arka=True) for i in range(5)]; [o.sarkit(1.5, 2.6 + .9 * i, 2.2, 11, tip="ampul") for i in range(5)]; o.bardaklar(1.45, 3.4, 1.14, 4, .3); o.bardaklar(1.45, 5.6, 1.14, 3, .3); o.kasa(1.4, 6.3, 1.13, 180); o.ekran(.06, 8.6, 2.3, 1.2, isik=1.2); o.neon("BLUES", .02, 10.2, 2.35, .22, (.35, .6, 1), guc=10)
    with sag(o):   # krem duvar, kemerli koyu pencereler, yeşil sedir
        o.duzlem((.012, -8.4, .0), (0, 7.6, 0), (0, 0, h), "d9c08c", "duz", .5)
        for y in (-1.9, -3.5, -5.6, -7.2):
            P = [(-.42, .95), (.42, .95), (.42, 2.0)] + [(.42 * math.cos(math.pi * k / 8), 2.0 + .34 * math.sin(math.pi * k / 8)) for k in range(1, 8)] + [(-.42, 2.0)]; m = (.03, y, 1.6); [o.yuz([m, (.03, y + a[0], a[1]), (.03, y + b[0], b[1])], "241712", "metal") for a, b in zip(P, P[1:] + P[:1])]; o.yol([(.035, y + a, b) for a, b in P + P[:1]], .022, "3a2418", n=4)
        o.koltuk(.42, -4.6, 7.2, 0, "koyuyesil", "kapitone", .95, False); [o.kutu((.12, -4.55, z), (.2, .9, .03), "ahsap", "ahsap") for z in (1.45, 1.8)]; [o.bardak(.12, -4.85 + .15 * i, 1.465, "7a3b16") for i in range(5)]
        for i in range(5): o.masa(1.15, -1.5 - 1.55 * i, .65, .7, .75, "koyukahve"); o.sandalye(1.8, -1.5 - 1.55 * i, 180, "siyah"); o.bardaklar(1.15, -1.5 - 1.55 * i, .77, 2, .18)
        o.neon("PUB", .02, -10.0, 2.3, .24, (1, .15, .12), cerceve=True, guc=12)
    for x, y in ((-2.6, -.2), (-6.2, .2), (-8.4, -1.6), (-9.6, 1.1)): o.yuvarlak(x, y, .42, .75, "3a2016", desen="ahsap"); [o.sandalye(x + .66 * math.cos(q), y + .66 * math.sin(q), math.degrees(q) + 180, "siyah") for q in (.4, 2.5, 4.4)]; o.bardaklar(x, y, .77, 3, .2); o.sarkit(x, y, 2.1, 13, (1, .62, .3), tip="ampul")
    # sahne: siyah kapitone arka, iki "ehl-i keyf" neonu
    o.kutu((-D + 1.1, .3, .12), (2.2, 5.2, .24), "141214", "parke", True); f = font("FORTE.TTF"); o.neon("ehl-i keyf", -D + .02, .3, 2.35, .52, (.9, .95, 1), isik=3.2, guc=40, aralik=.95, font=f); o.davul(-D + .95, 1.5, .24, renk="siyah"); o.mikrofon(-D + 1.7, -.3, .24); o.tabure(-D + 1.2, -.5, "siyah"); o.gitar(-D + .5, -1.4, .24, 15); o.gitar(-D + .5, 2.8, .24, -15, "bordo"); [o.hoparlor(-D + .5, y, .24, a, .5, 1.1) for y, a in ((-2.0, 15), (3.3, -15))]
    o.truss((-D + 3.0, -e + .1, h - .32), (-D + 3.0, e - .1, h - .32), [(t, r, (-D + .8, y, 1)) for t, r, y in ((.22, (.1, 1, .3), -1), (.4, (1, .1, .12), 0), (.6, (.2, .3, 1), 1), (.78, (1, .1, .1), 2))]); o.lamba(-7, .3, h - .3, 60, (1, .3, .2), .6); o.lamba(-3, -.6, h - .3, 55, (1, .62, .35), .6); o.arkakapi(-e + .8, "siyah", "WC")


@oda("NOOK")
def nook(o):
    """Turuncu ışık, koyu kırmızı perdeler, bej iri karo ve kırmızı halı; camın önünde yüksek masalar, dipte sahne."""
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("c9752e", "duz", "d8b98a", "karo", "2a1a14", gun=.5); o.duzlem((-D, -e, .006), (D - 1.0, 0, 0), (0, 1.9, 0), "8a1a1c", "hali", .6); [o.kutu((-1.3 - 1.5 * i, 0, h - .1), (.14, w, .2), "24150f", "ahsap", yuz="xXz") for i in range(8)]
    with sol(o): [o.perde(.07, 1.4 + 2.1 * i, 1.7, h - .2, 0, "7a1518") for i in range(5)]; [o.silindir(.1, 2.45 + 2.1 * i, 2.0, 2.16, .07, (1, .6, .22), "isik", 9, .1, isik=2.6) or o.lamba(.35, 2.45 + 2.1 * i, 2.05, 22, (1, .55, .2), .12) for i in range(4)]
    [o.kutu((x, -e + 1.95, h / 2), (.24, .24, h), "e9d9bd", kati=True) for x in (-3.0, -6.5)]
    with sag(o): o.siserafi(.02, -7.0, 3.4, 1.1, 2.6, 0, 4, (1, .6, .25), "koyukahve", guc=30); o.kutu((.28, -7.0, .45), (.5, 3.4, .9), "siyah", kati=True); o.bar(1.35, -7.0, 3.6, 0, .5, 1.1, "siyah", "lambri", "siyah", "smermer", (1, .5, .15)); [o.tabure(1.95, -8.3 + .85 * i, "siyah", arka=True) for i in range(4)]; [o.sarkit(1.35, -8.2 + .8 * i, 2.15, 10, (1, .6, .28), tip="ampul") for i in range(4)]; o.cerceveler(0, -4.9, -.8, 1.2, 2.6)
    for x, y in ((-1.4, -.7), (-1.4, 1.3), (-3.3, 1.5), (-3.4, -.1), (-5.0, -.6)): o.masa(x, y, .7, .7, 1.05, "1b1512"); [o.tabure(x + a * .62, y + b * .1, "siyah", don=0 if a < 0 else 180, arka=True) for a, b in ((-1, 1), (1, -1))]; o.bardaklar(x, y, 1.07, 3, .2)
    o.kutu((-D + 1.2, -.2, .1), (2.4, w - .5, .2), "7a1518", "hali", True); o.kutucuk(-D + 1.5, -1.6, .2, (.7, 1.3, .95), "siyah"); o.mikrofon(-D + 2.0, .3, .2); o.tabure(-D + 1.6, .3, "siyah"); o.gitar(-D + .6, .9, .2, -10); o.hoparlor(-D + .5, e - .6, .2, -15, .5, 1.0); o.hoparlor(-D + .5, -e + .6, .2, 15, .5, 1.0); o.neon("NOOK", -D + .02, .1, 2.35, .5, (.55, .8, 1), isik=3.2, guc=36); [o.spot(-2.0 - 2.4 * i, y, h - .0, 20, (1, .55, .25), "siyah") for i in range(5) for y in (-1, 1.2)]


@oda("ENTANTUNI")
def entantuni(o): ocakbasi(o, "kirmizi", "eNtantuni", 0, "beyaz", "kirmizi"); y = -o.w / 2 + 1.2; o.silindir(-2.6, y, .92, 1.0, .34, "krom", "metal", 18, .38); o.silindir(-2.6, y, .95, .985, .3, "8a4720", n=16); o.lamba(-2.5, y, 1.3, 9, (1, .6, .3), .3)


@oda("TEKYON")
def tekyon(o):
    """Koyu yeşil duvarda ışıklı dev gül, ahşap kaplı bar, hasır avize, pudra kadife koltuklar."""
    w, D, h = o.w, o.D, o.h; e = w / 2; YE = ("37423a", "duz"); camli(o, *YE, "4a3228", "parke", "f0ece2", ("2b2320", "duz"), -4.6, sol_=YE, sag_=YE); o.duvar((-4.6, e), (0, e), 0, h, *YE); [o.kutu((-3.2 - .13 * i, 1.0, h - .06), (.06, 3.6, .05), "acikahsap", "ahsap", yuz="xXyYz") for i in range(18)]
    with sag(o): gul(o, -6.4, 1.62, 1.18); dalga(o, 2.55, -8.4, -7.6, .5); [o.yol([(.03, -4.95 + .12 * math.sin(i * .7 + k), .35 + .12 * i) for i in range(20)], .011, (1, .93, .74), "isik", 4, 2.6) for k in (0, 1.3)]
    y = -.9; o.bar(-D + 1.9, y, w - 2.0, 0, .6, 1.12, "6b4427", "lambri", "krom", "metal"); o.kutu((-D + .3, y, .45), (.5, w - 2.0, .9), "siyah", kati=True); o.siserafi(-D + .02, y, w - 2.2, 1.05, 1.95, 0, 2, (1, .75, .4), "siyah", "duz", 22); [o.kutu((-D + .05, y + .2, 2.12 + .09 * i), (.06, 1.5, .05), "ahsap", "ahsap") for i in range(8)]; o.neon("Be a Lert", -D + .02, -2.6, 2.45, .2, (1, .9, .7), guc=6); o.kasa(-D + 1.8, .9, 1.16, 180); [o.silindir(-D + 1.9, .2 + .28 * i, 1.16, 1.5, .05, c, "cam", 8, .02) or o.silindir(-D + 1.9, .2 + .28 * i, 1.5, 1.7, .015, "krom", "metal", 5) for i, c in enumerate(("kirmizi", "turkuaz", "mor"))]
    for x, yy in ((-1.3, -1.9), (-1.3, .2), (-3.4, -1.7), (-3.5, .7), (-5.3, 1.6), (-5.2, -.6)):
        o.masa(x, yy, .8, .8, .75, "ceviz")
        for a in (-1, 1): o.kutu((x + a * .75, yy, .44), (.5, .52, .1), "c9a39b"); o.kutu((x + a * .98, yy, .68), (.09, .52, .42), "c9a39b"); [o.kutu((x + a * .78, yy + b * .26, .58), (.42, .06, .2), "c9a39b") or o.boru((x + a * .6, yy + b * .2, .4), (x + a * .55, yy + b * .23, 0), .016, "acikahsap", n=4) or o.boru((x + a * .92, yy + b * .2, .4), (x + a * .98, yy + b * .23, 0), .016, "acikahsap", n=4) for b in (-1, 1)]
    for x, yy in ((-2.4, -.8), (-5.2, .5)):   # hasır avize
        o.boru((x, yy, h), (x, yy, 2.5), .008, "siyah", n=4); [o.yol([(x + r * math.cos(q), yy + r * math.sin(q), z) for r, z in ((.05, 2.5), (.13, 2.38), (.26, 2.12), (.2, 1.92), (.12, 1.85))], .012, "d9b27c", "ahsap", 4) for q in [math.tau * i / 16 for i in range(16)]]; o.silindir(x, yy, 2.05, 2.25, .06, (1, .85, .6), "isik", 10, isik=2.2); o.lamba(x, yy, 1.9, 36, (1, .82, .58), .2)
    o.bitki(-.6, e - .5, 0, 1.2, "hardal"); o.kutucuk(-.5, -e + .5, 0, (.35, .35, .8), "hardal"); o.spotlar(4, 3, guc=16)


@oda("CROWNL")
def crownl(o):
    """Crown Lounge: koyu çerçeveli kış bahçesi, bitki duvarında yuvarlak ışıklı tabela, koyu ahşap masalar, zeytin yeşili sandalyeler."""
    w, D, h = o.w, o.D, o.h; e = w / 2; camli(o, "e9e2d4", "duz", "b9a68c", "karo", "1f1d1c", ("5e3a22", "lambri")); [o.kutu((-.5 - .62 * i, 0, h - .05), (.12, w, .1), "3a2418", "ahsap", yuz="xXz") for i in range(13)]
    with sol(o): o.bitkiduvar(0, 5.3, .5, 3.2, 1.9, say=260); [o.yol([(.16, 5.3 + r * math.cos(math.tau * i / 28), 1.5 + r * math.sin(math.tau * i / 28)) for i in range(29)], .014, (1, .85, .5), "isik", 5, 3) for r in (.62, .5)]; o.yazi("CROWN", .17, 5.3, 1.62, .2, (1, .85, .5), 3, .03); o.yazi("LOUNGE", .17, 5.3, 1.36, .11, (1, .85, .5), 3, .03); o.lamba(.5, 5.3, 1.5, 22, (1, .85, .5), .5)
    with sag(o): [o.cerceve(0, -3.4 - 1.5 * i, 1.7, .9, .9, renk="altin") for i in range(3)]
    o.bar(-D + 1.7, .2, 3.8, 0, .6, 1.08, "ceviz", "lambri", "siyah", "smermer", (1, .8, .45)); o.siserafi(-D + .02, .2, 3.8, 1.1, 2.4, 0, 3, (1, .8, .5), guc=30); o.kutu((-D + .3, .2, .45), (.5, 3.8, .9), "ceviz", "lambri", True); o.kahvemak(-D + .35, 1.2, .92); o.kasa(-D + 1.6, -1, 1.12, 180); [o.sarkit(-D + 1.7, -1.3 + 1.0 * i, 2.1, 11, tip="konik", govde="altin") for i in range(4)]
    for x in (-1.0, -2.9, -4.8): 
        for y in ((-2.5, 0) if x == -1.0 else (-2.5, 0, 2.5)): o.masa(x, y, .8, 1.2, .75, "koyukahve"); [o.sandalye(x + a * .68, y + b * .3, 0 if a < 0 else 180, "6b6f45", "koyukahve", tip="kol") for a in (-1, 1) for b in (-1, 1)]; [o.fincan(x + .15 * b, y + .3 * b, .75) for b in (-1, 1)]
    [o.ipisik((-.3 - 2.0 * i, -e + .2, h - .14), (-1.4 - 2.0 * i, e - .2, h - .14), .22, 16, guc=1.6) for i in range(3)]; o.spotlar(4, 4, guc=15, cerceve="siyah"); o.bitki(-.45, e - .32, 0, 1.4); o.bitki(-.6, -e + .5, 0, 1.7)


@oda("LOBI")
def lobi(o):
    """Otel girişi: parlak mermer, siyah çapraz çizgili beyaz duvar, siyah kapitone kanepe, taş kaplı merdiven."""
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("efe9dd", "duz", "cbbfae", "bmermer", "beyaz", arka=("6f6a64", "smermer"), sol=("7a746c", "smermer"), gun=.9)
    with sag(o): [o.boru((.02, a, b), (.02, c, d), .025, "siyah", n=4) for a, b, c, d in ((-.2, .2, -2.6, h - .1), (-1.2, h - .1, -3.4, .3), (-2.2, .2, -4.9, h - .3), (-3.6, h - .1, -6.4, .8), (-.3, 1.9, -2.0, .2))]; o.koltuk(.45, -2.2, 2.6, 0, "siyah"); o.koltuk(.45, -5.2, 1.8, 0, "siyah"); o.masa(1.5, -2.2, .6, 1.1, .4, "siyah", desen="smermer")
    o.bar(-D + 1.5, -.9, 3.0, 0, .7, 1.1, "siyah", "smermer", "ceviz", "ahsap", (1, .85, .55)); o.kasa(-D + 1.4, -.5, 1.14, 180); o.kutu((-D + .04, -.9, 1.7), (.08, 3.2, 2.3), "ceviz", "lambri"); o.yazi("CROWN SALAMIS", -D + .09, -.9, 2.05, .22, "altin", .9, .04); o.yazi("HOTEL", -D + .09, -.9, 1.75, .16, "altin", .9, .04)
    [o.kutu((-D + .25 + .0 * i, e - 1.6 + .0, .09 + .17 * i), (1.5 - .28 * i if i < 5 else .1, 1.3, .17), "6f6a64", "smermer") for i in range(5)]; [o.halka(x, y, z, r, guc=45) for x, y, z, r in ((-2.4, -.6, 2.55, .65), (-3.0, .1, 2.35, .45), (-4.4, -.4, 2.5, .55))]
    o.bitki(-.7, e - .5, 0, 1.7, "antrasit"); o.bitki(-.7, -e + .5, 0, 1.7, "antrasit"); o.spotlar(3, 4, guc=18)


@oda("SUITES")
def suites(o):
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("efe6d6", "duz", "9b9791", "bmermer", "beyaz", sol=("ceviz", "lambri"), gun=.9); o.bar(-D + 1.8, -.4, 3.2, 0, .75, 1.1, "siyah", "smermer", "ceviz", "ahsap"); o.kasa(-D + 1.7, .2, 1.14, 180); o.yazi("CROWN SALAMIS", -D + .03, -.4, 2.3, .26, "altin", .9, .05); o.yazi("SUITES", -D + .03, -.4, 1.95, .18, "altin", .9, .05); o.klima(-D + .01, -.4, 2.85)
    [o.halka(x, y, z, r, guc=48) for x, y, z, r in ((-2.2, -1.4, 2.7, .55), (-2.8, .2, 2.5, .7), (-3.8, 1.3, 2.75, .5))]; [o.berjer(x, y, d, "taba") for x, y, d in ((-1.2, 2.4, 180), (-2.6, 2.6, 200), (-1.9, 1.5, 90))]; o.yuvarlak(-1.9, 2.5, .3, .5, "siyah", desen="smermer"); o.bitki(-.6, -e + .5, 0, 1.8)
    with sag(o): [o.cerceve(0, -1.6 - 1.7 * i, 1.75, 1.2, .8, renk="ceviz") for i in range(3)]
    o.arkakapi(e - .9, "antrasit"); o.spotlar(3, 3, guc=20)


@oda("GLORIA")
def gloria(o):
    """Kahveci: gri tavan, ahşap yüzlü uzun tezgâh, beyaz tuğla duvar, turuncu vurgular, kitap rafı."""
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("e9e6df", "metro", "8c8f92", "karo", "5a5d61", arka=("3a2418", "lambri"), sag=("efece6", "tugla"), gun=.85); L = 5.2
    with sol(o):
        y = D - L / 2 - .6; o.bar(1.75, y - .7, L - 1.5, 0, .7, 1.05, "ahsap", "lambri", "siyah", "smermer", (1, .7, .35)); o.vitrin(1.75, y + L / 2 - .75, 1.5, 0, 1.32, .78, "ahsap"); o.kutu((.32, y, .45), (.6, L, .9), "siyah", kati=True); [o.kahvemak(.36, y + a, .92) for a in (-1.4, -.2)]; [o.kutu((.16, y, z), (.28, L - .4, .04), "ahsap", "ahsap") for z in (1.55, 1.95)]; [o.silindir(.16, y - L / 2 + .4 + .2 * i, z + .02, z + o.r.uniform(.14, .26), .055, o.r.choice(("turuncu", "beyaz", "siyah", "kahve")), n=8) for i in range(22) for z in (1.55, 1.95)]
        with o.yer(.3, y, 2.62): [o.kutu((.05, -L / 2 + L * (i + .5) / 4, 0), (.05, L / 4 - .06, .5), "siyah") or o.duzlem((.08, -L / 2 + L * (i + .5) / 4 - .5, -.18), (0, 1.0, 0), (0, 0, .36), "26292b", "tahta", 4, .6) for i in range(4)]
        o.kasa(1.7, y - 1.6, 1.09, 180); [o.sarkit(1.75, y - L / 2 + .5 + .95 * i, 2.15, 13, tip="konik") for i in range(5)]
    with sag(o): o.koltuk(.45, -2.6, 2.1, 0, "taba"); o.koltuk(.45, -5.2, 2.1, 0, "taba"); [o.masa(1.35, y, .6, .9, .45, "ceviz") for y in (-2.6, -5.2)]; [o.berjer(2.15, y + d, 180, "turuncu") for y in (-2.6, -5.2) for d in (-.45, .45)]; o.neon("coffee", .02, -3.9, 2.15, .32, (1, .6, .2), guc=14, font=font("segoescb.ttf")); o.raf(.18, -7.6, 1.8, 2.1, .32, 0, 5, "ahsap", "kitap")
    for x in (-1.2, -3.0): o.yuvarlak(x, -1.6, .38, .74, "ceviz", desen="ahsap"); [o.sandalye(x + .64 * math.cos(q), -1.6 + .64 * math.sin(q), math.degrees(q) + 180, "siyah", minder="turuncu") for q in (.5, 2.6, 4.7)]
    o.bitki(-.55, e - .45, 0, 1.6); o.spotlar(4, 4, guc=17, cerceve="siyah")


@oda("TOGO")
def togo(o):
    """Dar kahveci: siyah petek karolu tezgâh, ahşap raflar, yeşil fincan neonu, çapraz arkalıklı ahşap sandalyeler."""
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("3a3c3f", "duz", "8d8f8f", "karo", "26272a", sag=("e6e2d8", "duz"), gun=.8); y = -.5; L = w - 1.2
    o.bar(-3.4, y, L, 0, .6, 1.08, "1a1b1e", "metro", "ahsap", "ahsap"); o.neon("TIME", -3.06, y + .9, .78, .15, (.35, 1, .6), guc=6); o.kutu((-D + 2.4, y, .45), (.6, L, .9), "siyah", kati=True); o.kutu((-D + 2.08, 0, h / 2), (.08, w, h), "2c2d30", "metro", True); o.kahvemak(-D + 2.4, y - .8, .92); [o.kutu((-D + 2.26, y, z), (.28, L, .04), "ahsap", "ahsap") for z in (1.5, 1.95, 2.4)]
    [o.silindir(-D + 2.26, y - L / 2 + .15 + .2 * i, z + .02, z + o.r.uniform(.14, .32), .045, o.r.choice(("c98a3a", "1f3a22", "7a1f1c", "beyaz", "3a2010")), "cam", 7) for i in range(int(L / .2)) for z in (1.5, 1.95, 2.4)]; o.kasa(-3.4, y - 1.2, 1.12, 180); [o.sarkit(-3.4, y - L / 2 + .4 + .8 * i, 2.1, 12, tip="ampul") for i in range(5)]
    with sag(o): o.cerceve(0, -1.2, 1.7, .7, 1.0, renk="ahsap"); o.cerceve(0, -2.2, 1.75, .5, .7); o.koltuk(.42, -1.7, 2.4, 0, "antrasit", "kapitone", .9, False)
    for x in (-1.0, -2.1): o.yuvarlak(x, e - 1.15, .33, .74, "ahsap", desen="ahsap")
    o.yuvarlak(-1.2, -e + .95, .33, .74, "ahsap", desen="ahsap"); [o.sandalye(-1.2 + a * .6, -e + .95, 0 if a < 0 else 180, "ahsap") for a in (-1, 1)]; o.bitki(-.5, -e + .35, 0, 1.3, tur="palmiye"); o.spotlar(2, 3, guc=17, cerceve="siyah")


@oda("OKTAY")
def oktay(o):
    """Ev yemekleri: boydan camlı sıcak yemek tezgâhı, sade ahşap masalar."""
    w, D, h = o.w, o.D, o.h; e = w / 2; o.kabuk("ece0c8", "duz", "b8a88e", "karo", "beyaz", arka=("beyaz", "metro"), sag=("ahsap", "lambri"), gun=.9); L = 5.6; y = -e + L / 2 + .2
    o.kutu((-D + 2.3, y, .45), (.8, L, .9), "krom", "metal", True); [o.kutu((-D + 2.3 + dx, y - L / 2 + .35 + .5 * i, .93), (.3, .42, .06), o.r.choice(("a5401c", "c98a3a", "5b7a2c", "d9c08c", "8a2a1a", "e0b050")), gen=2) for i in range(int(L / .5)) for dx in (-.18, .18)]; [o.boru((-D + 2.68, y - L / 2 + L * i / 4, .93), (-D + 2.6, y - L / 2 + L * i / 4, 1.5), .014, "krom", "metal", 4) for i in range(5)]; o.kutu((-D + 2.35, y, 1.52), (.7, L, .04), "krom", "metal"); o.kutu((-D + 2.3, y, 1.49), (.1, L - .1, .02), (1, .8, .5), "isik", isik=2.6, yuz="z"); o.lamba(-D + 2.4, y, 1.45, 50, (1, .82, .55), .3, "AREA", (0, 0, -1), L)
    o.kutu((-D + .4, y, .45), (.7, L, .9), "krom", "metal", True); o.kutu((-D + .45, y, 2.3), (.9, L, .5), "krom", "metal"); o.kasa(-D + 2.3, y + L / 2 + .5, 1.06, 180); o.kutu((-D + 2.3, y + L / 2 + .5, .52), (.7, .9, 1.04), "ahsap", "lambri", True); o.yazi("EV YEMEKLERİ", -D + .91, y, 2.3, .28, "bordo", kalin=.03); o.dolap(-D + .45, e - .6, .75, 2.05, renk="kirmizi")
    for x in (-1.3, -3.2, -5.1):
        for yy in (-3.1, -1.0, 1.1, 3.2): o.masa(x, yy, .8, 1.2, .75, "acikahsap", tip="dort"); [o.sandalye(x + a * .66, yy + b * .3, 0 if a < 0 else 180, "ceviz") for a in (-1, 1) for b in (-1, 1)]
    with sag(o): [o.cerceve(0, -1.8 - 1.9 * i, 1.8, .9, .6, renk="ceviz") for i in range(4)]
    paneller(o, 3, 3, 46)


@oda("OKKA")
def okka(o):
    """Kahve bahçesi: pembe çiçek sarkıtları, hasır-ahşap sandalyeler, saksıda palmiyeler, sarı ip ışıklar, dipte koyu ahşap bar."""
    w, D, h = o.w, o.D, o.h; e = w / 2; camli(o, "3a2418", "lambri", "cfa36c", "parke", "1d1b1a", ("3a2418", "lambri"), -9)
    o.bar(-D + 1.75, -.6, 4.4, 0, .6, 1.08, "3a2418", "lambri", "d8c7a4", "bmermer", (1, .8, .4)); o.kutu((-D + .35, -.6, .45), (.55, 4.4, .9), "3a2418", "lambri", True); o.kahvemak(-D + .4, -1.6, .92); o.kasa(-D + 1.7, .7, 1.12, 180); [o.kutu((-D + .16, -.6, z), (.28, 4.2, .04), "ahsap", "ahsap") for z in (1.5, 1.95)]; [o.silindir(-D + .16, -2.5 + .22 * i, z + .02, z + o.r.uniform(.14, .26), .055, o.r.choice(("yesil", "krem", "kahve", "beyaz")), n=8) for i in range(18) for z in (1.5, 1.95)]; o.neon("Belgian Chocolate", -D + .02, -.6, 2.5, .24, (1, .78, .25), guc=20, font=font("segoescb.ttf")); o.vitrin(-D + 1.75, 2.4, 1.5, 0, 1.3, .72, "koyukahve")
    for x, y in ((-1.1, -3.4), (-1.1, -1.1), (-1.1, 3.4), (-2.9, -2.3), (-2.9, .2), (-3.0, 2.9)): o.masa(x, y, .75, .75, .75, "acikahsap", tip="orta"); [o.sandalye(x + .68 * math.cos(math.radians(q)), y + .68 * math.sin(math.radians(q)), q + 180, "ahsap", "koyukahve", "d9b98a", tip="kol") for q in (0, 90, 180, 270)]; [o.fincan(x + a, y + a, .75) for a in (-.18, .18)]
    [o.sarkan((-.5 - 1.35 * i, -e + .3, h - .06), (-.5 - 1.35 * i, e - .3, h - .06), 34, (.12, .6), "pembe", ("yaprak", "acikpembe"), .7) for i in range(3)]; [o.ipisik((-.2 - 1.5 * i, -e + .1, h - .1), (-1.2 - 1.5 * i, e - .1, h - .1), .25, 18, guc=1.8) for i in range(3)]; [o.bitki(-.5, y, 0, 1.9, "krem") for y in (-e + .5, e - .5)]; o.bitki(-D + 2.6, e - .5, 0, 2.0, "krem"); o.spotlar(2, 4, guc=16, cerceve="siyah")


@oda("HOOK")
def hook(o):
    """Taba kapitone koltuklar, siyah mermer masalar, turuncu berjerler, bitki duvarında yeşil neon, halka avizeler, şömine."""
    w, D, h = o.w, o.D, o.h; e = w / 2; camli(o, "26272b", "duz", "e8e4dc", "bmermer", "1a1a1d", ("26272b", "duz"), -9); o.duzlem((-D, -1.3, .006), (D, 0, 0), (0, 2.6, 0), "bej", "desenli", .5)
    o.bitkiduvar(-D + .01, -2.3, .9, 3.8, 2.0, say=330); o.neon("HOOK LOUNGE", -D + .16, -2.3, 1.95, .3, (.4, 1, .45), isik=3.2, guc=30); o.bar(-D + 1.6, 2.6, 3.8, 0, .6, 1.1, "siyah", "smermer", "siyah", "smermer", (1, .6, .25)); o.siserafi(-D + .02, 2.6, 3.8, 1.1, 2.6, 0, 4, (1, .75, .4), "siyah", "duz", 30); o.kutu((-D + .3, 2.6, .45), (.5, 3.8, .9), "siyah", kati=True); [o.tabure(-D + 2.3, 1.2 + .95 * i, "taba", arka=True) for i in range(4)]
    o.kutu((-D + .25, -.05, .8), (.45, .55, 1.6), "siyah", "smermer", True)   # şömine kolonu
    with o.yer(-D + .48, -.05, .55): o.duzlem((.005, -.2, -.2), (0, .4, 0), (0, 0, .4), (1, .45, .1), "isik", 1, 1.8); o.lamba(.2, 0, 0, 14, (1, .5, .15), .3)
    for x, y, d in ((-.7, -3.4, 180), (-3.3, -3.4, 0)): o.koltuk(x, y, 2.2, d, "taba")
    o.masa(-2.0, -3.4, .7, 1.3, .45, "siyah", desen="smermer"); [o.berjer(-2.0 + a, -1.85, 270, "turuncu") for a in (-.45, .45)]
    for x, y in ((-1.2, .1), (-3.0, .3), (-1.2, 2.0), (-1.2, 4.1)): o.yuvarlak(x, y, .42, .74, "siyah", desen="smermer"); [o.berjer(x + .78 * math.cos(q), y + .78 * math.sin(q), math.degrees(q) + 180, c) for q, c in ((.5, "turuncu"), (2.6, "taba"), (4.7, "turuncu"))]
    [o.halka(x, y, z, r, guc=42) for x, y, z, r in ((-2.0, -3.2, 2.45, .7), (-2.1, .2, 2.5, .55), (-1.3, 3.0, 2.4, .7))]; [o.bitki(-.5, y, 0, 1.8, "siyah") for y in (-e + .45, e - .45)]; o.spotlar(3, 4, guc=14, cerceve="siyah")
