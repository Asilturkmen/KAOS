"""Bilgisayar Mühendisliği binasının içi: üç kat koridor, ana merdiven, iki yan merdiven, ofisler, derslikler, laboratuvarlar, amfi, kantin.
Plan ve kaynaklar cmpe_plan.py içinde. Katlar aynı olmadığı için hepsi yerinde durur (taşınmaz); oda yalnızca kapısı aralıkken ya da içindeyken çizilir.
Çoğu parça bina ekseninde yazılır (x doğu, y kuzey, z = 0 kendi katının döşemesi). Halka ofisleri, kanat odaları ve tuvaletler ise
kapı duvarı y = 0'da, pencere y = D'de olan kendi ekseninde yazılır ve birçok yere konur."""
import json, math, os
import cmpe_plan as P
from bina_kit import kapi, pencere, kanat, camkanat, Matrix, Vector
from cmpe_esya import *
D = os.path.dirname(os.path.abspath(__file__))
KOT, TAV = P.KOT, P.TAVAN; HO, HZ = 3.1, 2.76; dik = P.dik
J = json.load(open(os.path.join(D, "cmpe_koridor.json"))); HUCRE = dict(zip(("0", "KANTIN", "1", "2", "SEKIZ"), J["parca"]))
PARCA, YOL = {}, {}
def parca(kod, **kw):
    def sar(f): PARCA[kod] = (f, kw); return f
    return sar
def oda_bul(kod, kat=None): return next(o for o in P.ODA if o["kod"] == kod and kat in (None, o["kat"]))
def kapi_acisi(o): a = o["kapi"][2]; return {"x": 0, "y": 90}.get(a, a)
def oda_kapisi(o): x, y, _, en = o["kapi"]; return dict(x=x, y=y, a=kapi_acisi(o), en=en, boy=2.12, pervaz=CEVIZ if en < 1.2 else "eceae3", pdesen="ahsap" if en < 1.2 else "duz")


def bina_odasi(o, kod, kat, H=None, **k):
    """Odanın kabuğu, planındaki çokgen ve kabuktaki gerçek pencerelerle."""
    q = oda_bul(kod, kat); H = H or (HZ if kat == 0 else HO); Q = q["poly"]; dz = k.pop("zemin", (MOZ, "mozaik")); duvarlar(o, kat, Q, H, [oda_kapisi(q)], **k); xs, ys = [p[0] for p in Q], [p[1] for p in Q]
    if len(Q) == 4: o.zemin(min(xs), min(ys), max(xs), max(ys), *dz, gen=.6); o.tavan(min(xs), min(ys), max(xs), max(ys), H, gen=.8)
    return q


# ================================================================ halka ofisleri (kendi ekseninde)
def ofis(o, m, tip, W=2.76, L=4.4, kx=.75, px=.84, pen=.88, z0=.7, z1=2.95, tohum=0):
    """m = 1: kapı +x yanında; -1: aynası. tip: hoca | asistan"""
    X = lambda x: m * x; A = lambda a: a if m > 0 else 180 - a; r = o.r; pc_ = [(X(px), pen, z0, z1)]
    kutuoda(o, W, L, HO, [(X(kx), .94, CEVIZ, "ahsap")], pc_, "dikey", .28); floresan(o, 0, 1.3, HO, 0, 42); floresan(o, 0, 3.1, HO, 0, 42); klima(o, X(-W / 2), 3.5, 2.55, A(0))
    if tip == "hoca":
        renk = r.choice((CEVIZ, MESE, "a8743f")); calisma(o, X(-.5), 2.85, 1.55, .72, -90, renk, tohum); o.doner(X(-.5), 3.5, -90, "1b1b1e"); [iskemle(o, X(x), 1.95, 90, "2b2d32", "8d9298", r.choice(("2f5f9e", "3a3c42", "7a2f2a"))) for x in (-.78, -.12)]
        kitaplik(o, X(-W / 2 + .17), 1.0, 1.5, 2.0, A(0), renk); dosyadolabi(o, X(-W / 2 + .3), 4.1, A(0), "8e9299"); o.bitki(X(W / 2 - .28), 4.05, 0, 1.2, "f1efe9") if tohum % 2 == 0 else o.cop(X(W / 2 - .25), 4.1)
        beyaztahta(o, X(W / 2 - .002), 2.1, 1.6, 1.2, .8, A(180), None); o.cerceve(X(-W / 2 + .002), 2.35, 1.75, .42, .56, A(0), "siyah", tip="afis")
    else:
        for i, y in enumerate((1.35, 3.15)): calisma(o, X(-W / 2 + .36), y, 1.45, .66, A(180), "d9d6cc", i + tohum); o.doner(X(-W / 2 + .98), y, A(180), "2a4a86"); o.kutu((X(-W / 2 + .13), y, 1.62), (.26, 1.4, .025), MESE, "ahsap"); kitaplar(o, X(-W / 2 + .14), y, 1.633, 1.1, A(0), i)
        dosyadolabi(o, X(W / 2 - .3), 4.1, A(180), "8e9299"); o.panooglan(X(W / 2 - .002), 2.2, 1.6, 1.0, .7, A(180), n=6); o.cop(X(-W / 2 + .85), 2.25)
YOL_OFIS = lambda m: [(m * .75, .8), (m * .8, 2.2), (m * .8, 3.2)]
for kod_, m_, t_, k_ in (("OFIS_A", 1, "hoca", {}), ("OFIS_B", -1, "hoca", dict(px=.89, tohum=1)), ("OFIS_A2", 1, "asistan", {}), ("OFIS_B2", -1, "asistan", dict(px=.89, tohum=1)), ("OFIS_C", -1, "hoca", dict(W=2.86, L=4.7, kx=.8, px=0, pen=1.5, z0=.92, z1=2.55, tohum=2)), ("OFIS_C2", -1, "asistan", dict(W=2.86, L=4.7, kx=.8, px=0, pen=1.5, z0=.92, z1=2.55, tohum=3))):
    PARCA[kod_] = ((lambda m, t, k: lambda o: ofis(o, m, t, **k))(m_, t_, k_), {}); YOL[kod_] = YOL_OFIS(m_)


# ================================================================ büyük ofisler, toplantı odaları (bina ekseninde)
@parca("OFIS9")
def _(o):
    bina_odasi(o, "109", 1, perde="dikey"); [floresan(o, 10, y, HO, 0, 46) for y in (2.4, 4.4)]; calisma(o, 9.1, 2.75, 1.7, .8, 90, CEVIZ, 3); o.doner(9.1, 2.0, 90, "1b1b1e"); [iskemle(o, x, 3.75, -90, "2b2d32", "8d9298", "7a2f2a") for x in (8.75, 9.45)]
    kitaplik(o, 7.97, 4.3, 2.2, 2.1, 0, CEVIZ); koltuk3(o, 11.82, 2.5, 1.7, 180, "3a3c42"); klima(o, 12.2, 2.5, 2.55, 180); dosyadolabi(o, 8.1, 1.5, 0); o.bitki(11.85, 1.5, 0, 1.4, "f1efe9"); o.cerceve(12.198, 4.2, 1.7, .9, .65, 180, tip="manzara")
YOL["OFIS9"] = [(11.3, 4.9), (10.4, 4.2), (10.25, 1.9)]
@parca("OFIS11")
def _(o):
    bina_odasi(o, "111", 1, perde="dikey"); [floresan(o, x, 10, HO, 90, 46) for x in (2.4, 4.4)]; calisma(o, 2.75, 9.1, 1.7, .8, 0, CEVIZ, 4); o.doner(2.0, 9.1, 0, "1b1b1e"); [iskemle(o, 3.75, y, 180, "2b2d32", "8d9298", "2f5f9e") for y in (8.75, 9.45)]
    kitaplik(o, 4.3, 7.97, 2.2, 2.1, 90, CEVIZ); koltuk3(o, 2.7, 11.82, 1.7, -90, "5a4636"); klima(o, 2.6, 12.2, 2.55, -90); dosyadolabi(o, 1.5, 8.1, 90); o.bitki(1.5, 11.85, 0, 1.4, "f1efe9"); bayraklar(o, 1.55, 10.3)
YOL["OFIS11"] = [(4.9, 11.3), (4.3, 10.4), (3.6, 10.2)]


@parca("KOSE")
def _(o):
    lsekli(o, "110"); calisma(o, 2.6, 2.9, 1.9, .85, 45, CEVIZ, 5); o.doner(2.05, 2.35, 45, "1b1b1e"); [iskemle(o, x, y, 225, "2b2d32", "8d9298", "3a3c42") for x, y in ((3.55, 3.35), (3.05, 3.85))]
    kitaplik(o, .42, 6.2, 2.2, 2.1, 0, CEVIZ); kitaplik(o, 6.2, .42, 2.2, 2.1, 90, CEVIZ); o.yuvarlak(5.9, 3.7, .5, ust=MESE, desen="ahsap"); [iskemle(o, 5.9 + .78 * math.cos(math.radians(a)), 3.7 + .78 * math.sin(math.radians(a)), a + 180, "2b2d32", "8d9298", "2f5f9e") for a in (90, 210, 330)]
    klima(o, .25, 1.6, 2.55, 0); beyaztahta(o, 7.598, 2.6, 1.6, 1.8, 1.0, 180, 2); o.bitki(.75, .75, 0, 1.7, "f1efe9"); dosyadolabi(o, 7.3, 4.6, 180)
YOL["KOSE"] = [(4.9, 6.7), (4.4, 5.2), (4.5, 1.6)]
@parca("KURUL")
def _(o):
    lsekli(o, "210"); o.kutu((3.4, 3.0, .74), (3.4, 1.3, .05), CEVIZ, "ahsap"); [o.kutu((3.4 + a, 3.0, .36), (.5, .8, .7), "4a2e1c", "ahsap") for a in (-1.1, 1.1)]; o.kutukati((3.4, 3.0, .38), (3.4, 1.3, .76))
    for i in range(4): [o.doner(2.2 + .8 * i, 3.0 + s * .95, -90 * s, "1b1b1e", "2a4a86") for s in (-1, 1)]
    o.doner(1.35, 3.0, 0, "1b1b1e"); beyaztahta(o, 7.598, 3.0, 1.65, 2.2, 1.1, 180, 4); klima(o, .25, 1.6, 2.55, 0); bayraklar(o, .7, 5.0); kitaplik(o, .42, 6.6, 1.6, 2.1, 0, CEVIZ); o.bitki(7.2, .7, 0, 1.6, "f1efe9"); [o.silindir(2.3 + .8 * i, 3.0 + .35 * (1 if i % 2 else -1), .765, .86, .03, "dfe6ea", "cam", 8) for i in range(4)]; projektor(o, 3.4, 3.0, HO, 0)
YOL["KURUL"] = [(4.9, 6.7), (3.5, 5.3), (5.9, 4.7), (5.9, 1.4)]


@parca("TOPLANTI")
def _(o):
    bina_odasi(o, "112", 1, perde="lacivert"); [floresan(o, x, 10, HO, 0, 62) for x in (20.6, 23.2, 25.8)]; o.kutu((22.7, 9.9, .74), (4.6, 1.25, .045), MESE, "ahsap"); [o.kutu((22.7 + a, 9.9, .36), (.08, .9, .7), "2b2d32") for a in (-2, 0, 2)]; o.kutukati((22.7, 9.9, .38), (4.6, 1.25, .76))
    for i in range(6): [o.doner(20.8 + .76 * i, 9.9 + s * .98, -90 * s, "1b1b1e", "2f5f9e") for s in (-1, 1)]
    o.ekran(19.13, 9.9, 1.65, 1.5, 0, "2563b8", .7); beyaztahta(o, 27.298, 10.4, 1.6, 1.8, 1.1, 180, 1); klima(o, 21.0, 12.2, 2.55, -90); dolapcik(o, 26.6, 11.95, 1.2, -90); o.bitki(19.5, 11.8, 0, 1.4, "f1efe9")
YOL["TOPLANTI"] = [(26.4, 8.6), (26.1, 9.9), (26.1, 11.0)]


def istasyon(o, x, y, don, i, L=1.5, govde="d9d6cc"):
    """Asistan masası: bilgisayarlı masa ve döner sandalye; oturan don yönüne bakar."""
    calisma(o, x, y, L, .7, don, govde, i); a = math.radians(don); o.doner(x - .68 * math.cos(a), y - .68 * math.sin(a), don, "1b1b1e", ("2a4a86", "3a3c42", "2a4a86")[i % 3])
@parca("ACIK")
def _(o):
    bina_odasi(o, "125", 1, perde="dikey"); [floresan(o, x, 33, HO, 0, 62) for x in (15.8, 18.9, 22)]; [istasyon(o, x, 31.12, -90, i) for i, x in enumerate((15.6, 17.35, 19.1, 20.85))]; [istasyon(o, x, 34.83, 90, i + 4) for i, x in enumerate((17.6, 19.4, 21.2))]
    [o.kutu((x, 31.3, .62), (.04, 1.1, 1.24), "8d9db5", "hali") for x in (16.48, 18.23, 19.98)]; [o.kutu((x, 34.65, .62), (.04, 1.1, 1.24), "8d9db5", "hali") for x in (18.5, 20.3)]; kitaplik(o, 23.42, 32.9, 2.6, 2.0, 180, MESE); klima(o, 14.2, 32.4, 2.55, 0); dosyadolabi(o, 14.5, 31.2, 0); o.panooglan(14.203, 33.7, 1.6, 1.2, .8, 0); o.bitki(22.9, 34.8, 0, 1.3, "f1efe9")
YOL["ACIK"] = [(15.2, 34.4), (15.6, 33.0), (22.4, 33.0)]
@parca("ACIK2")
def _(o):
    bina_odasi(o, "226", 2); [floresan(o, x, y, HO, 90, 58) for x in (22.9, 25.5) for y in (39.3, 42.3)]; [istasyon(o, 21.78, y, 180, i) for i, y in enumerate((39.9, 41.55, 43.2))]; [istasyon(o, 26.57, y, 0, i + 3) for i, y in enumerate((38.5, 40.15, 41.8))]
    kitaplik(o, 24.2, 43.93, 2.6, 2.0, -90, MESE); klima(o, 24.2, 44.1, 2.6, -90); dosyadolabi(o, 26.6, 43.6, 180); beyaztahta(o, 24.9, 37.602, 1.65, 1.8, 1.0, 90, 3)
YOL["ACIK2"] = [(22.4, 38.5), (24.2, 39.4), (24.2, 42.8)]
@parca("ACIK3")
def _(o):
    bina_odasi(o, "130", 1, perde="dikey"); [floresan(o, 32.8, y, HO, 90, 58) for y in (13.9, 16.1, 18.3)]; [istasyon(o, 30.87, y, 180, i) for i, y in enumerate((13.6, 15.3, 17.0, 18.7))]; [istasyon(o, 34.83, y, 0, i + 4) for i, y in enumerate((13.6, 15.3))]
    klima(o, 32.8, 12.6, 2.6, 90); kitaplik(o, 32.6, 19.42, 1.8, 2.0, -90, MESE); dosyadolabi(o, 34.9, 19.25, 180); o.panooglan(35.198, 16.4, 1.65, .8, .7, 180, n=5)
YOL["ACIK3"] = [(34.3, 17.6), (32.85, 17.4), (32.85, 13.6)]


@parca("OKUMA")
def _(o):
    """Eş binanın kitaplığı gibi: açık meşe kare masalar, mavi kumaş sandalyeler, duvar boyunca camlı ahşap kitaplık."""
    bina_odasi(o, "K1", 1); [floresan(o, x, y, HO, 90, 60) for x in (22.9, 25.4) for y in (39.3, 42.3)]
    for x, y in ((23.6, 39.9), (23.6, 42.3)): o.masa(x, y, 1.1, 1.1, .75, MESE, "3a3c42", tip="dort"); [iskemle(o, x + .82 * math.cos(math.radians(a)), y + .82 * math.sin(math.radians(a)), a + 180, "2f5f9e", "3a3c42", "3568ad") for a in (0, 90, 180, 270)]
    [camlikitaplik(o, 26.77, y, 2.0, 180) for y in (38.8, 40.9, 43.0)]; camlikitaplik(o, 24.4, 43.92, 2.4, -90); o.panooglan(21.402, 41.0, 1.6, 1.6, .9, 0); klima(o, 21.4, 43.2, 2.6, 0); o.bitki(21.8, 43.7, 0, 1.4, "f1efe9")
YOL["OKUMA"] = [(22.4, 38.5), (22.2, 41.0), (24.9, 41.1)]


@parca("TEKNIK")
def _(o):
    bina_odasi(o, "134", 1, zemin=("b9bcbc", "karo")); [floresan(o, x, y, HO, 90, 60) for x in (39.4, 42.3) for y in (23, 26.4)]; [sunucu(o, 43.6, y, 180, i) for i, y in enumerate((24.6, 25.35, 26.1, 26.85))]
    for i, x in enumerate((39.4, 41.3)): tezgah(o, x, 27.7, 1.8, -90, i)
    [doner_mavi(o, x, 26.95, 90) for x in (39.4, 41.3)]; metalraf(o, 41.6, 21.65, 3.0, 90, 2); metalraf(o, 38.7, 21.65, .001, 90) if False else None; istasyon(o, 43.55, 23.0, 0, 2); klima(o, 37.6, 26.0, 2.6, 0); [o.kutu((38.0, 24.4 + .5 * i, .22 + .02 * i), (.45, .42, .44), "b98a5a", kati=True) for i in range(3)]
YOL["TEKNIK"] = [(38.5, 22.6), (40.6, 23.4), (41.4, 25.4)]


# ================================================================ sekizgen salon (girişin üstü)
def sekizgen(o, kat, kod, perde):
    q = oda_bul(kod, kat); duvarlar(o, kat, P.SEKIZ, HO, [oda_kapisi(q)], perde=perde); h = HUCRE["SEKIZ"]; o.dose(h["doseme"], 0, MOZ, "mozaik"); o.dose(h["tavan"], HO, "f3f2ed", "duz", True); return q
def sekiz_sira(x): return 37.51 - (x - 27.3) * .892 + 1.75, min(44.3, 44.3 - (x - 35.4)) - .75
YS = [(32.95, 33.55), (31.6, 34.7), (29.7, 36.3), (29.6, 42.6)]
@parca("BUYUKLAB")
def _(o):
    sekizgen(o, 1, "138", "lacivert"); onduvar(o, 27.3, 41.0, 0, 3.4, HO, perde=(1.9, 38.6), kursu=(28.6, 43.2)); s = 0
    for x in (31.0, 32.6, 34.2, 35.8, 37.4, 39.0, 40.6):
        a, b = sekiz_sira(x); n = int((b - a) / .95)
        if n >= 2: labmasa(o, x, (a + b) / 2, n * .95, 180, n, s); s += n
    [floresan(o, x, y, HO, 90, 62) for x, y in ((29.4, 38.6), (29.4, 42), (32.6, 36), (32.6, 39.4), (32.6, 42.6), (35.8, 33), (35.8, 36.4), (35.8, 40), (39, 30.6), (39, 34), (39, 37.4), (42, 30.6), (42, 34))]; klima(o, 30.0, 44.3, 2.6, -90); klima(o, 43.95, 29.1, 2.6, 180)
YOL["BUYUKLAB"] = YS
@parca("SEMINER")
def _(o):
    sekizgen(o, 2, "S1", "lacivert"); onduvar(o, 27.3, 40.6, 0, .001, HO, perde=(3.0, 41.0), kursu=(28.7, 43.3)); bayraklar(o, 27.7, 38.4)
    for x in (31.2, 32.2, 33.2, 34.2, 35.2, 36.2, 37.2, 38.2):
        a, b = sekiz_sira(x); n = int((b - a) / .58)
        for i in range(n):
            y = (a + b) / 2 + (i - (n - 1) / 2) * .58
            if n > 8 and i == n // 2: continue
            iskemle(o, x, y, 180, "24407a", "3a3c42", "2f5f9e")
    [floresan(o, x, y, HO, 90, 62) for x, y in ((29.4, 38.6), (29.4, 42), (32.6, 36), (32.6, 39.4), (32.6, 42.6), (35.8, 33), (35.8, 36.4), (35.8, 40), (39, 30.6), (39, 34), (39, 37.4), (42, 30.6), (42, 34))]
    dolapcik(o, 42.9, 28.65, 1.8, 90); klima(o, 30.0, 44.3, 2.6, -90); klima(o, 43.95, 29.1, 2.6, 180); [o.bitki(x, y, 0, 1.6, "f1efe9") for x, y in ((43.4, 34.9), (27.8, 43.8))]; koltuk3(o, 43.5, 32.0, 2.0, 180, "2a4a86")
YOL["SEMINER"] = YS


# ================================================================ kanat odaları (kendi ekseninde): kapı y = 0'da, dört pencere y = L'de, tahta x = -W/2'de
KW, DW = 8.05, 7.78
def kanat_kabuk(o, yer, s, zemin=False, perde="lacivert"):
    """yer: K (kuzey kanadı) ya da D (doğu kanadı); s: kapının yanı (-1 tahta tarafı, 1 arka)."""
    W, L, dx, px = (KW, 10.85 if zemin else 11.15, 2.725, (-3.095, -1.035, 1.035, 3.095)) if yer == "K" else (DW, 11.4 if zemin else 11.7, 2.53, (-2.985, -.995, .995, 2.985)); H = HZ if zemin else HO; z = (.68, 2.43) if zemin else (1.03, 2.78)
    kutuoda(o, W, L, H, [(s * dx, 1.6, "eceae3", "duz")], [(x, 1.42, *z) for x in px], perde, .24); dus = .2
    for y in (L / 3, 2 * L / 3): o.kutu((0, y, H - dus / 2), (W, .34, dus), "f3f2ed", yuz="yYz", gen=1.0); o.duzlem((-W / 2, y + .75, H - .012), (W, 0, 0), (0, -.55, 0), "b9bcbd", "perde", 1.0)
    [floresan(o, x, y, H, 90 if False else 0, 60 if zemin else 68) for y in (L / 6, L / 2, 5 * L / 6) for x in (-W / 4, W / 4)]; klima(o, W / 2, L * .3, H - .45, 180); klima(o, W / 2, L * .75, H - .45, 180); return W, L, H


def derslik(o, yer, s):
    W, L, H = kanat_kabuk(o, yer, s); onduvar(o, -W / 2, L / 2 + .3, 0, 3.7, H, perde=(2.3, L / 2 - 3.1), kursu=(-W / 2 + 1.35, L - 1.7), konu=s + 2 + (yer == "K")); k = 0
    for i in range(5):
        x = -W / 2 + 2.55 + .98 * i
        for y in (1.95, 3.2, 5.25, 6.5, 8.55, 9.8): sira(o, x, y + (0 if yer == "K" else .3), 180, k); k += 1
    o.kutu((W / 2 - .02, L / 2, 1.55), (.03, 1.6, .09), "c8803a", "ahsap"); [o.silindir(W / 2 - .06, L / 2 - .7 + .2 * i, 1.52, 1.55, .014, "8e9299", n=6) for i in range(8)]; saat_(o, W / 2 - .002, L / 2, 2.35, 180); o.cop(W / 2 - .3, .35)
def pclab(o, yer, s, zemin=False, imac=False):
    W, L, H = kanat_kabuk(o, yer, s, zemin, "stor" if yer == "D" else "lacivert"); onduvar(o, -W / 2, L / 2, 0, 2.6, H, perde=(2.1, L / 2 - 2.9), kursu=(-W / 2 + 1.3, L - 1.8), konu=5 + (yer == "D"))
    for i in range(4): x = -W / 2 + 2.7 + 1.32 * i; [labmasa(o, x, y, 3.8, 180, 4, 8 * i + j * 4, imac=imac) for j, y in enumerate((3.55 if L > 11 else 3.6, L - 2.4 if L > 11 else L - 2.35))]
    saat_(o, W / 2 - .002, L / 2, 2.3, 180); o.cerceve(W / 2 - .002, L / 2 + 1.6, 1.6, .7, 1.0, 180, tip="afis"); o.cerceve(W / 2 - .002, L / 2 - 1.6, 1.6, .7, 1.0, 180, tip="afis")
def mantik(o, yer, s, zemin=False):
    """Uzun açık meşe tezgâhlar tahtaya bakar; osiloskop, güç kaynağı, deney tahtası."""
    W, L, H = kanat_kabuk(o, yer, s, zemin, "kirmizi" if yer == "K" else "stor"); onduvar(o, -W / 2, L / 2, 0, 3.2, H, perde=None, kursu=(-W / 2 + 1.3, L - 1.8), konu=7)
    for i in range(4): x = -W / 2 + 2.7 + 1.32 * i; [deneymasa(o, x, y, 3.8, 180, i * 2 + j) for j, y in enumerate((3.55 if L > 11 else 3.6, L - 2.4 if L > 11 else L - 2.35))]
    camlikitaplik(o, W / 2 - .19, L / 2, 2.4, 180); saat_(o, W / 2 - .002, 1.2 if s < 0 else L - 1.2, 2.3, 180)
def proje(o, yer, s, zemin=False):
    W, L, H = kanat_kabuk(o, yer, s, zemin, "stor"); beyaztahta(o, -W / 2 + .002, L / 2 + 1.2, 1.6, 3.0, 1.15, 0, 8); o.ekran(-W / 2 + .03, L / 2 - 2.6, 1.7, 1.3, 0, "2563b8", .7)
    for i, (x, y) in enumerate(((-1.7, 3.2), (1.5, 3.4), (-1.7, 5.9), (1.5, 6.1), (-1.7, 8.6), (1.5, 8.8))):
        o.kutu((x, y, .74), (1.7, 1.1, .04), MESE, "ahsap"); [o.kutu((x + a * .78, y + b * .48, .36), (.05, .05, .72), "2b2d32", yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]; o.kutukati((x, y, .38), (1.7, 1.1, .76)); [doner_mavi(o, x + a * .45, y + b * .85, -90 * b) for a in (-1, 1) for b in (-1, 1)]
        [dizustu(o, x + a * .45, y + b * .25, .76, -90 * b, i * 4 + a + b) for a, b in ((-1, -1), (1, 1), (1, -1) if i % 2 else (-1, 1))]; i % 2 == 0 and robot(o, x, y, .76, i)
    metalraf(o, W / 2 - .28, L / 2 - 2.0, 2.4, 180, 3); metalraf(o, W / 2 - .28, L / 2 + 1.2, 2.4, 180, 4); yazici3b(o, W / 2 - .4, L - 1.0, 180); o.panooglan(-W / 2 + .002, 1.5, 1.6, 1.4, .9, 0)
def yapayzeka(o, yer, s):
    """CMPE 236: duvar boyu ve ortada uzun meşe masalar, beyaz kasalar, lacivert stor, mavi afiş (üniversitenin haber fotoğrafları)."""
    W, L, H = kanat_kabuk(o, yer, s, False, "stor"); onduvar(o, -W / 2, L / 2 - .6, 0, 2.6, H, perde=(2.2, L - 3.6), kursu=(-W / 2 + 1.25, 1.9), konu=9)
    with o.yer(-W / 2, L - 1.6, 0, 0): o.kutu((.02, 0, 1.45), (.03, .85, 2.0), "1f4fa0"); [o.yazi(t, .04, 0, z, b, "f3f4f6", kalin=.002, coz=1) for t, z, b in (("DAÜ", 2.1, .2), ("YAPAY ZEKA", 1.7, .085), ("ArGe LABORATUVARI", 1.55, .06), ("ARTIFICIAL INTELLIGENCE", 1.25, .045), ("R&D LABORATORY", 1.17, .045))]
    n = 0
    for x, y, u, a, k in ((W / 2 - .4, L / 2 + .3, 8.4, 0, 8), (.75, L / 2 + .4, 6.6, 180, 7), (.0, L / 2 + .4, 6.6, 0, 7)): labmasa(o, x, y, u, a, k, n); n += k
    labmasa(o, 0, L - .42, 3.0, 90, 3, n); o.boru((-W / 2 + .3, 1.4, H - .16), (W / 2 - .3, 1.4, H - .16), .05, "f3f3f0", n=8); o.boru((-W / 2 + .3, L - 1.2, H - .16), (W / 2 - .3, L - 1.2, H - .16), .05, "f3f3f0", n=8); vantilator(o, -1.0, L / 2 + .5, H)
for kod_, f_, a_ in (("DERS_KE", derslik, ("K", -1)), ("DERS_KA", derslik, ("K", 1)), ("DERS_DE", derslik, ("D", -1)), ("PC_DA", pclab, ("D", 1)), ("PC_DE", pclab, ("D", -1)), ("IMAC_DE", pclab, ("D", -1, False, True)), ("Z_PC_KE", pclab, ("K", -1, True)), ("Z_PC_KA", pclab, ("K", 1, True)), ("Z_PC_DE", pclab, ("D", -1, True)),
                      ("MANTIK_KA", mantik, ("K", 1)), ("Z_ELEK_DA", mantik, ("D", 1, True)), ("PROJE_KE", proje, ("K", -1)), ("Z_PROJE_DA", proje, ("D", 1, True)), ("YZ_DA", yapayzeka, ("D", 1))):
    PARCA[kod_] = ((lambda f, a: lambda o: f(o, *a))(f_, a_), {}); s_ = a_[1]; dx_ = 2.725 if a_[0] == "K" else 2.53; ld = 6.9
    YOL[kod_] = [(s_ * dx_, .95), (-2.55 if s_ < 0 else 0, .85), (-2.45, 1.0), (-2.45, ld)] if f_ in (derslik, pclab, mantik) else [(s_ * dx_, .95), (-.1, 1.5), (-.1, 9.8)] if f_ is proje else [(s_ * dx_, 1.0), (-1.3, 1.1), (-1.75, 4.0), (-1.75, 9.6)]


# ================================================================ tuvaletler (kendi ekseninde: kapı y = 0, x = 0; 2,9 x 6,5 m)
def wc(o, kadin):
    W, L, H = 2.9, 6.5, 2.72; k = [(0, 2.0, "e9eceb", "metro"), (2.0, H, DUV, "duz")]; o.cevre([(-W / 2, 0), (-W / 2, L), (W / 2, L), (W / 2, 0)], k, {3: [dict(kapi(W / 2), pervaz=CEVIZ)]}, der=.1); o.zemin(-W / 2, 0, W / 2, L, "a9adae", "karo"); o.tavan(-W / 2, 0, W / 2, L, H); [floresan(o, 0, y, H, 90, 42) for y in (1.4, 4.4)]
    o.kutu((-W / 2 + .27, 1.75, .82), (.54, 2.1, .06), "e6e4de", "bmermer"); o.kutu((-W / 2 + .5, 1.75, .7), (.03, 2.1, .2), "e6e4de", "bmermer"); o.kutukati((-W / 2 + .27, 1.75, .43), (.54, 2.1, .86)); o.duzlem((-W / 2 + .006, .75, 1.1), (0, 2.0, 0), (0, 0, .85), "aebfc6", "duz", 1)
    for y in (1.1, 1.75, 2.4): o.silindir(-W / 2 + .28, y, .851, .853, .17, "cfd6d8", n=14); o.boru((-W / 2 + .07, y, .85), (-W / 2 + .07, y, 1.0), .012, "c3c7cb", "metal", 5); o.boru((-W / 2 + .07, y, 1.0), (-W / 2 + .2, y, .97), .011, "c3c7cb", "metal", 5)
    n = 4; b = (L - 2.3) / n
    for i in range(n + 1): o.kutu((W / 2 - .7, 2.3 + b * i - (.015 if i else -.015), 1.08), (1.4, .03, 1.86), "8fa3b5", kati=True)
    for i in range(n):
        y = 2.3 + b * (i + .5); o.kutu((W / 2 - 1.4, y, 1.08), (.03, b - .02, 1.86), "9fb2c3", kati=True); o.kutu((W / 2 - 1.42, y + b * .33, 1.05), (.03, .1, .03), "c3c7cb", "metal")
        with o.yer(W / 2, y, 0, 90): o.kutu((0, .1, .6), (.38, .17, .36), "f4f4f2"); o.silindir(0, .42, 0, .36, .15, "f4f4f2", n=12, r2=.19); o.silindir(0, .42, .36, .41, .2, "f4f4f2", n=14)
    if not kadin:
        for y in (3.5, 4.25, 5.0, 5.75): o.kutu((-W / 2 + .15, y, .82), (.3, .36, .6), "f4f4f2"); o.kutu((-W / 2 + .306, y, .78), (.004, .26, .42), "cfd4d6", yuz="X"); o.boru((-W / 2 + .08, y, 1.12), (-W / 2 + .08, y, 1.3), .014, "c3c7cb", "metal", 5)
        [o.kutu((-W / 2 + .2, y, 1.0), (.4, .03, .8), "8fa3b5") for y in (3.88, 4.63, 5.38)]; o.kutukati((-W / 2 + .15, 4.6, .8), (.3, 2.6, .7))
    else: o.kutu((-W / 2 + .2, 4.4, .45), (.4, 1.6, .06), MESE, "ahsap", kati=True); o.duzlem((-W / 2 + .006, 3.8, .7), (0, 1.2, 0), (0, 0, 1.3), "aebfc6", "duz", 1)
    o.cop(-W / 2 + .2, 3.05); o.kutu((-W / 2 + .06, .45, 1.25), (.12, .28, .3), "f1efe9")
PARCA["WCE"] = (lambda o: wc(o, False), {}); PARCA["WCK"] = (lambda o: wc(o, True), {}); YOL["WCE"] = YOL["WCK"] = [(0, .8), (-.25, 1.6 if False else 1.9), (-.35, 5.6)]

import cmpe_zemin, cmpe_ortak  # zemin kat odaları; koridorlar, merdivenler, kapı kanatları, yerleşim
yerlesim = cmpe_ortak.yerlesim
