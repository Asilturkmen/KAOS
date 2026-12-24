"""Bilgisayar Mühendisliği, zemin kat odaları: amfi, kantin ve merdiven holü, kulüp odası, öğrenci işleri, fotokopi, teknik destek (bina ekseninde)."""
from cmpe import *
from cmpe import parca, YOL, bina_odasi, istasyon, HUCRE, HZ, dik


def amfikoltuk(o, x, y, z):
    """Katlanır amfi koltuğu, yüzü -y; mavi-yeşil döşeme."""
    r = "2a6680"; o.kutu((x, y - .02, z + .43), (.46, .42, .08), r, gen=2); o.kutu((x, y + .22, z + .7), (.47, .07, .56), r, gen=2); o.kutu((x, y + .262, z + .66), (.44, .015, .5), "2a2c30", yuz="Y", gen=2); o.kutu((x + .27, y, z + .31), (.045, .4, .62), "2a2c30", gen=2)
@parca("AMFI", h=HZ)
def _(o):
    q = bina_odasi(o, "AMFİ", 0, perde="lacivert"); x0, y0, x1, y1 = 15.2, 44.7, 26.05, 61.0
    with o.yer(20.62, y0, 0, 90): onduvar(o, 0, 2.6, 0, 2.6, HZ, perde=(3.0, -1.0), kursu=(1.55, -3.4), konu=6)
    for i in range(1, 12):
        a = 48.45 + .95 * i; b = min(a + .95, y1); z = .05 * i
        if b > a: o.kutu(((x0 + x1) / 2, (a + b) / 2, z / 2), (x1 - x0, b - a, z), MOZ, "mozaik", True, yuz="yZ", gen=.7); o.kutu(((x0 + x1) / 2, a + .015, z + .001), (x1 - x0, .03, .003), "3a3c42", yuz="Z", gen=2)
    for i in range(12):
        y, z = 49.0 + .95 * i, .05 * i
        for a in (16.5, 21.45):
            for j in range(7): x = a + .55 * j; amfikoltuk(o, x, y, z); o.otur.append((Matrix.Translation((x, y - .02, z)), (0, 0, .47), (.5, .5, .5), -90))
            o.kutu((a - .28, y, z + .31), (.045, .4, .62), "2a2c30", gen=2); o.kutukati((a + 1.65, y + .06, z + .4), (3.86, .44, .8))
    for y in (50.2, 53.4, 56.6, 59.6):
        for x, d_ in ((x0, 1),): o.kutu((x + .05, y, 1.95), (.1, .2, .26), "d9702a", gen=2); o.kutu((x + .05, y, 2.085), (.09, .18, .012), (1, .62, .28), "isik", isik=1.8, yuz="Z", gen=2); o.lamba(x + .2, y, 2.15, 9, (1, .62, .3), .1)
    [floresan(o, x, y, HZ, 90, 48) for x in (17.6, 20.62, 23.7) for y in (46.2, 49.6, 53.0, 56.4, 59.6)]; klima(o, x0, 52.0, 2.3, 0); klima(o, 20.6, y1, 2.45, -90); o.cikis(15.6, 46.4, 2.45, 0); bayraklar(o, 16.0, 45.2)
YOL["AMFI"] = [(16.2, 46.4), (20.62, 47.9), (20.62, 60.0)]


# ================================================================ kantin (Jojo Pasta House) ve ana merdivenin ayağı
def ekosemasa(o, x, y, en, der, don=0, i=0, sandalye=(1, 1, 1, 1)):
    """Mavi ekose örtülü masa, sarı sandalyeler, ortada çiçek (eş binanın kantini)."""
    with o.yer(x, y, 0, don):
        r = "2c5a9e"; o.duzlem((-en / 2, -der / 2, .765), (en, 0, 0), (0, der, 0), r, "ekose", .6); [o.duzlem(*q, r, "ekose", .6) for q in (((-en / 2, -der / 2, .52), (en, 0, 0), (0, 0, .245)), ((en / 2, der / 2, .52), (-en, 0, 0), (0, 0, .245)), ((en / 2, -der / 2, .52), (0, der, 0), (0, 0, .245)), ((-en / 2, der / 2, .52), (0, -der, 0), (0, 0, .245)))]
        [o.kutu((a * (en / 2 - .08), b * (der / 2 - .08), .28), (.045, .045, .56), "e4e2da", yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]; o.kutukati((0, 0, .38), (en - .05, der - .05, .76)); o.silindir(0, 0, .766, .9, .035, "f4f4f2", n=9, r2=.045); [o.kutu((.04 * math.cos(a), .04 * math.sin(a), .95), (.06, .06, .05), ("d9702a", "e8b62c")[k % 2], gen=3) for k, a in enumerate((0, 1.3, 2.6, 3.9, 5.2))]; o.silindir(.16, .1, .766, .85, .025, "b3221f", n=7); o.silindir(.21, .08, .766, .84, .022, "f1efe9", n=7)
        for s, (a, b, d_) in zip(sandalye, ((-en * .22, -der / 2 - .22, 90), (en * .22, -der / 2 - .22, 90), (-en * .22, der / 2 + .22, -90), (en * .22, der / 2 + .22, -90))): s and iskemle(o, a, b, d_ + (i * 17) % 14 - 7, "e2b93c", "26282c")
def bolme(o, a, b, H, kapi_=None):
    """Beyaz çerçeveli camlı bölme (eş binanın kantin ve vitrin bölmeleri). kapi_: (orta, en) açık geçit."""
    L = math.dist(a, b); c = "f1f1ee"
    with o.yer(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        par = [(0, L)] if not kapi_ else [(0, kapi_[0] - kapi_[1] / 2), (kapi_[0] + kapi_[1] / 2, L)]
        for p, q in par:
            if q - p < .1: continue
            n = max(1, round((q - p) / .95)); [o.kutu((p + (q - p) * i / n, 0, H / 2), (.07, .08, H), c, gen=1.2) for i in range(n + 1)]; [o.kutu(((p + q) / 2, 0, z), (q - p, .07, .07), c, gen=1.2) for z in (.88, 2.18)]; o.kutu(((p + q) / 2, 0, .44), (q - p, .05, .86), c, gen=.8, yuz="yY"); o.cam([(p, 0, .92), (q, 0, .92), (q, 0, 2.14), (p, 0, 2.14)]); o.engel((p, 0), (q, 0), 0, H, .08)
        o.kutu((L / 2, 0, H - .035), (L, .08, .07), c, gen=1.2); o.cam([(0, 0, 2.22), (L, 0, 2.22), (L, 0, H - .07), (0, 0, H - .07)])
        if kapi_: o.kutu((kapi_[0], 0, 2.18), (kapi_[1], .08, .07), c)
        if kapi_:   # açık duran kanat
            with o.yer(kapi_[0] - kapi_[1] / 2 + .03, -.03, 0, -82): camkanat(o, .92, 2.1, "f1f1ee", "duz")
@parca("KANTIN", h=HZ)
def _(o):
    H = HZ; D_ = {q["ad"]: q for q in P.DIS}; kp = lambda ad: dict(x=D_[ad]["c"][0], y=D_[ad]["c"][1], a=D_[ad]["yon"] + 90, en=D_[ad]["en"], boy=2.3, dis=True, pervaz=None)
    K1 = [(4.8, 7.5), (4.8, 10.95), (8.55, 10.95), (8.55, 7.75), (12.7, 7.75), (12.7, 4.8), (7.5, 4.8), (7.5, 7.5)]; K2 = [(4.8, 11.05), (4.8, 18.2), (12.82, 18.2), (16.184, 12.59), (12.7, 10.5), (12.7, 7.85), (8.65, 7.85), (8.65, 11.05)]
    duvarlar(o, 0, K1, H, [kp("Kantin")], katman(H, SARI, 1.0), [(6.675, 10.95), (8.55, 9.35), (10.625, 7.75)]); duvarlar(o, 0, K2, H, [kp("GecitBati")], None, [(14.5, 15.395), (10.675, 7.85), (8.65, 9.45), (6.725, 11.05)])
    h = HUCRE["KANTIN"]; o.dose(h["doseme"], 0, MOZ, "mozaik"); o.dose(h["tavan"], H, "f3f2ed", "duz", True)
    bolme(o, (4.8, 11.0), (8.6, 11.0), H); bolme(o, (8.6, 11.0), (8.6, 7.8), H, (1.5, 1.0)); bolme(o, (8.6, 7.8), (12.7, 7.8), H)
    # tezgâh: müşteri kuzeyde, mutfak güney pencerenin önünde
    o.kutu((10.75, 6.25, .5), (3.9, .62, 1.0), "a8743f", "lambri", True); o.kutu((10.75, 6.3, 1.02), (3.96, .8, .05), "2b2d32", "smermer"); o.kasa(9.2, 6.2, 1.045, 90)
    with o.yer(11.3, 6.12, 1.045, 90): [o.kutu((-.02, a * .5, .17), (.4, .9, .02), "c3c7cb", "metal") or [o.silindir(-.02, a * .5 - .3 + .2 * j, .0, .1, .08, c, n=12) for j, c in enumerate(("c4552d", "e9d9a8", "7ea65e", "b3221f"))] for a in (-1, 1)]; o.cam([(.24, -1.0, 0), (.24, 1.0, 0), (.1, 1.0, .42), (.1, -1.0, .42)])
    with o.yer(10.75, 4.8, 0, 90):
        o.kutu((.3, 1.45, .45), (.58, 1.0, .9), "c3c7cb", "metal", True); o.kutu((.3, 0, .45), (.58, 1.6, .9), "d9dbdc", "metal", True); o.kutu((.3, 0, .915), (.6, 1.62, .03), "c3c7cb", "metal"); [o.silindir(.3, -.5 + .4 * j, .93, 1.1, .13, "8e9299", "metal", 12) for j in range(3)]
    [o.kutu((9.65 + 1.1 * j, 5.95, 2.32), (1.02, .05, .5), "1f2023", gen=1) for j in range(3)]; [o.yazi(a, 9.65 + 1.1 * j, 5.982, 2.45, .075, "f2c94c", .9, .002, 90, coz=1) or [o.kutu((9.45 + 1.1 * j, 5.98, 2.33 - .07 * k), (.4, .006, .018), "e9e6dd", gen=2) or o.kutu((9.98 + 1.1 * j, 5.98, 2.33 - .07 * k), (.14, .006, .018), "f2c94c", gen=2) for k in range(4)] for j, a in enumerate(("MAKARNALAR", "TOST KEBAP", "İÇECEK"))]
    o.kutu((10.75, 7.70, 2.45), (3.3, .06, .42), "b3221f", gen=1); o.yazi("JOJO PASTA HOUSE", 10.75, 7.668, 2.45, .19, "fdf3dc", .9, .004, -90, coz=2); o.yazi("JOJO PASTA HOUSE", 10.75, 7.86, 2.45, .19, "b3221f", 0, .02, 90, coz=2); o.dolap(12.36, 7.1, .62, 1.95, 180, "b3221f"); o.dolap(8.0, 5.12, .7, 1.95, 90, "2563b8")
    ekosemasa(o, 5.7, 10.1, 1.25, .8, 0, 1); ekosemasa(o, 7.25, 10.25, 1.1, .75, 0, 2); ekosemasa(o, 7.9, 6.55, .001, .001) if False else None
    for i, (x, y) in enumerate(((5.75, 12.3), (5.75, 14.2), (5.75, 16.1), (7.75, 16.9))): ekosemasa(o, x, y, 1.3, .85, 90 if i < 3 else 0, i)
    # karşı duvar: aynalar, yeşil ilan panosu, bank
    for x in (9.4, 11.6):
        with o.yer(x, 18.2, 1.45, -90): o.kutu((.012, 0, 0), (.024, .62, 1.3), "a8743f", "ahsap", yuz="XyYzZ"); o.duzlem((.026, -.27, -.61), (0, .54, 0), (0, 0, 1.22), "b4c2c8", "duz", 1)
    o.kutu((10.5, 18.18, 1.55), (1.1, .03, .8), "2f6e45", gen=1); [o.kutu((10.15 + .24 * j, 18.155, 1.5 + .1 * (j % 2)), (.18, .006, .25), ("f6f4ee", "f4e3a8", "dfe9f2", "e9c9c4")[j], gen=2) for j in range(4)]; bank(o, 10.5, 17.9, -90, 1.7); o.cikis(12.4, 9.0, 2.5, 0, "ÇIKIŞ"); o.panooglan(4.803, 10.2, 1.7, .9, .7, 0, n=5) if False else None
    saksili(o, 5.2, 17.8, 1.7); saksili(o, 12.3, 10.0, 1.4); saksili(o, 9.0, 8.2, 1.3); saksili(o, 5.15, 8.0, 1.2) if False else None; o.cop(8.35, 11.3)
    with o.yer(8.645, 10.0, 0, 0): pass
    [floresan(o, x, y, H, d_, 30) for x, y, d_ in ((6.6, 8.6, 0), (6.6, 10.2, 0), (9.7, 7.0, 0), (11.8, 7.0, 0), (10.8, 5.3, 0), (10.6, 8.7, 0), (7.2, 12.5, 0), (7.2, 14.9, 0), (6.8, 17.2, 0), (10.6, 10.6, 0), (9.6, 17.2, 0), (9.2, 12.3, 0))]
    o.lamba(8.9, 13.6, 2.6, 34, (1, .97, .9), .5)


# ================================================================ kulüp, öğrenci işleri, fotokopi, teknik destek
@parca("KULUP", h=HZ)
def _(o):
    bina_odasi(o, "KULÜP", 0, perde="dikey"); [floresan(o, x, y, HZ, 0, 44) for x in (6.8, 10.6) for y in (25.6, 28.4)]
    koltuk3(o, 5.25, 28.3, 1.9, 0, "2a4a86"); koltuk3(o, 6.9, 24.75, 1.9, 90, "7a2f2a"); o.kutu((6.6, 26.9, .006), (2.2, 2.0, .012), "8a3b36", "hali"); alcakmasa(o, 6.6, 26.9); [o.silindir(x, y, 0, .5, .42, c, n=14, r2=.2) for x, y, c in ((8.3, 28.9, "d9702a"), (9.1, 29.2, "2f6e45"))]
    # langırt
    with o.yer(9.7, 26.2, 0, 0):
        o.kutu((0, 0, .72), (.75, 1.4, .3), "5e3a22", "ahsap", True); o.kutu((0, 0, .872), (.6, 1.2, .004), "2f8f4a", yuz="Z"); [o.kutu((a * .3, b * .6, .3), (.08, .08, .6), "2b2d32", yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]
        for j in range(8): y = -.52 + .149 * j; o.boru((-.6, y, .95), (.6, y, .95), .009, "c3c7cb", "metal", 5); [o.kutu((-.2 + .2 * k, y, .92), (.05, .03, .1), "b3221f" if j % 2 else "2563b8", gen=3) for k in range(3)]; s = 1 if j % 2 else -1; o.boru((s * .5, y, .95), (s * .64, y, .95), .02, "1b1b1e", n=6)
    o.ekran(9.6, 24.33, 1.6, 1.4, 90, "2563b8", .9); kitaplik(o, 12.52, 26.3, 1.6, 2.0, 180, MESE); masa = o.masa(11.6, 25.1, 1.5, .8, .75, MESE, "3a3c42", tip="dort"); [iskemle(o, x, 25.75, -90, "2f5f9e", "3a3c42") for x in (11.25, 11.95)]; dizustu(o, 11.3, 25.15, .75, -90, 1)
    o.panooglan(12.698, 28.3, 1.6, 1.6, 1.0, 180, n=12); [o.cerceve(x, 29.748, 1.65, .5, .72, -90, tip="afis") for x in (6.0, 7.0, 8.0, 9.0)]; o.yazi("IEEE  ·  ACM  ·  GDSC", 7.6, 24.31, 2.35, .16, "2563b8", 0, .02, 90, coz=1); klima(o, 4.8, 24.9 if False else 29.0, 2.4, 0); saksili(o, 12.3, 29.3, 1.2)
YOL["KULUP"] = [(11.6, 28.9), (10.9, 27.6), (8.2, 27.7), (8.2, 25.8)]
def bankotezgah(o, x0, x1, y, don):
    L = x1 - x0
    with o.yer((x0 + x1) / 2, y, 0, don): o.kutu((0, 0, .52), (.5, L, 1.04), "e4e2da", kati=True); o.kutu((.26, 0, .5), (.02, L - .04, .9), MESE, "ahsap", yuz="XyYzZ"); o.kutu((.02, 0, 1.06), (.66, L + .04, .045), "2b2d32", "smermer")
@parca("OGR", h=HZ)
def _(o):
    bina_odasi(o, "ÖĞRENCİ", 0, perde="dikey"); [floresan(o, x, y, HZ, 0, 38) for x in (6.5, 9.7) for y in (34.7, 36.8, 38.8)]; bankotezgah(o, 4.8, 9.7, 35.9, -90)
    [istasyon(o, x, 37.3, -90, i) for i, x in enumerate((6.4, 8.6))]; [dosyadolabi(o, x, 39.62, -90) for x in (5.4, 5.9, 6.4, 6.9)]; kitaplik(o, 8.9, 39.73, 2.4, 2.0, -90, MESE); [iskemle(o, 5.1, y, 0, "2f5f9e", "8d9298") for y in (33.95, 34.6)]; [iskemle(o, x, 33.72, 90, "2f5f9e", "8d9298") for x in (6.6, 7.25, 7.9)]
    o.yazi("ÖĞRENCİ İŞLERİ", 7.25, 35.62, .72, .12, LACI, 0, .012, -90, coz=1); o.panooglan(11.598, 35.4, 1.6, 1.4, .9, 180, n=10); [o.kutu((6.2 + 1.9 * i, 35.9, 1.14), (.3, .22, .12), ("b98a5a", "f1efe9")[i], gen=2) for i in range(2)]; klima(o, 4.8, 38.9, 2.4, 0); saksili(o, 11.2, 39.5, 1.3); saat_(o, 11.598, 37.6, 2.2, 180)
YOL["OGR"] = [(10.6, 34.3), (10.6, 36.0), (10.6, 38.2), (7.6, 38.45)]
@parca("FOTO", h=HZ)
def _(o):
    bina_odasi(o, "FOTOKOPİ", 0); [floresan(o, x, y, HZ, 90, 44) for x in (22.8, 25.4) for y in (34.8, 38)]; bankotezgah(o, 23.7, 26.7, 35.9, -90); o.kasa(24.2, 35.85, 1.085, 90)
    for i, y in enumerate((37.2, 38.5)):
        with o.yer(26.3, y, 0, 180): o.kutu((0, 0, .5), (.68, .95, 1.0), "e7e8e6", kati=True); o.kutu((.01, 0, 1.06), (.66, .93, .12), "4c4f55"); o.kutu((.3, -.28, 1.13), (.16, .3, .05), "2a2c30"); o.kutu((.39, 0, .72), (.12, .5, .04), "c9ccce"); [o.kutu((.343, 0, .14 + .2 * j), (.01, .85, .17), "d3d5d3", yuz="XyYzZ", gen=2) for j in range(2)]; o.kutu((.345, .38, 1.05), (.01, .05, .03), (.3, 1, .4), "isik", isik=1.5, yuz="X", gen=3)
    o.raf(21.6, 37.4, 3.0, 2.0, .36, 0, 5, "f1efe9", "kitap"); [o.kutu((24.6 + .36 * (j % 4), 39.62, .15 + .27 * (j // 4)), (.32, .42, .25), "f3f2ea", gen=2) for j in range(8)]; o.yazi("FOTOKOPİ · ÇIKTI · CİLT", 25.2, 35.62, .72, .1, "b3221f", 0, .012, -90, coz=1); o.panooglan(26.698, 34.6, 1.6, 1.0, .8, 180); klima(o, 24.2, 39.9, 2.4, -90)
YOL["FOTO"] = [(22.6, 34.3), (22.7, 36.2), (22.7, 38.6), (24.6, 38.4)]
@parca("TEKNIK0", h=HZ)
def _(o):
    bina_odasi(o, "OFİS", 0, perde="dikey"); [floresan(o, x, y, HZ, 0, 48) for x in (34.9, 37.6) for y in (6.6, 10.2)]; bankotezgah(o, 35.2, 39.3, 9.2, 90); [tezgah(o, x, 5.2, 1.7, 90, i) for i, x in enumerate((36.9,))]; istasyon(o, 38.95, 7.4, 0, 1); metalraf(o, 33.5, 7.4, 2.4, 0, 1); metalraf(o, 37.4, 11.95, 2.6, -90, 2); klima(o, 39.3, 11.0, 2.4, 180); doner_mavi(o, 36.9, 5.95, -90)
    o.yazi("TEKNİK DESTEK", 37.2, 9.48, .72, .12, LACI, 0, .012, 90, coz=1); [iskemle(o, 34.0 + .62 * i, 11.9 if False else 11.85, -90, "2f5f9e", "8d9298") for i in range(3)]; o.kutu((38.3, 9.2, 1.2), (.34, .4, .22), "2a2c30", gen=2)
YOL["TEKNIK0"] = [(34.1, 11.0), (34.5, 9.2), (34.6, 6.6)]
