"""Bilgisayar Mühendisliği, ortak alanlar: koridorlar, giriş rüzgârlığı, ana merdiven, yan merdivenler, kapı kanatları ve bütün parçaların yerleşimi."""
from cmpe import *
from cmpe import parca, PARCA, YOL, HUCRE, KOT, TAV, HO, HZ, J, dik, kapi_acisi, oda_kapisi
from cmpe_zemin import bolme
LEV = [z - KOT[0] for z in KOT]; TEPE = LEV[2] + TAV[2]; BASAMAK = "d8d1c1"
PAH_ORTA = (14.57, 15.275); KULE_ORTA = ((40.65, 4.65), (4.55, 41.25))


# ================================================================ koridorlar
def sira_isik(o, H, guc, *hat):
    for x0, y0, x1, y1, ara in hat:
        L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / ara)); d_ = 0 if abs(x1 - x0) >= abs(y1 - y0) else 90
        [floresan(o, x0 + (x1 - x0) * (i + .5) / n, y0 + (y1 - y0) * (i + .5) / n, H, d_, guc) for i in range(n)]
def koridor(o, k):
    H = TAV[k]; h = HUCRE[str(k)]; kp = [oda_kapisi(q) for q in P.ODA if q["kat"] == k]; ek = [PAH_ORTA] if k else []
    if k == 0:
        kp += [dict(x=q["c"][0], y=q["c"][1], a=q["yon"] + 90, en=q["en"], boy=2.3, dis=True, pervaz=None) for q in P.DIS if q["ad"] not in ("Kantin", "GecitBati")]
        kp.append(dict(x=36.9, y=37.3, a=135, en=6.1, boy=2.7, der=.29, pervaz=None))
    kalan = list(kp)
    for halka in J["cevre"][k]:   # dış çizgi ve avlu ayrı halkalar; kapıyı en yakın halka alır
        def yakin(q): return min(abs((q["y"] - a[1]) * (b[0] - a[0]) - (q["x"] - a[0]) * (b[1] - a[1])) / math.dist(a, b) for a, b in zip(halka, halka[1:] + halka[:1]) if 0 < ((q["x"] - a[0]) * (b[0] - a[0]) + (q["y"] - a[1]) * (b[1] - a[1])) / math.dist(a, b) < math.dist(a, b))
        bu = [q for q in kalan if yakin(q) < (.7 if q.get("dis") or q["en"] > 5 else .25)]; kalan = [q for q in kalan if q not in bu]; duvar_halka(o, k, halka, H, bu, ek)
    if kalan: print("KORIDOR KAPISI ACIKTA", k, [(q["x"], q["y"]) for q in kalan])
    o.dose(h["doseme"], 0, MOZ, "mozaik"); o.dose(h["tavan"], H, "f3f2ed", "duz", True)
    for q in P.ODA:
        if q["kat"] == k: kapi_levhasi(o, q)
    for x, y, yn, dn, ad, kat in P.KILITLI:
        if kat == k: a = math.radians(dn); kapalikapi(o, x + .1 * math.cos(a), y + .1 * math.sin(a), dn, ad)
def duvar_halka(o, k, halka, H, kp, ek):
    """Halkanın yönü korunur (avlu ters döner)."""
    import cmpe_esya as E
    asil = E.saat; E.saat = lambda Q: [tuple(p) for p in Q]
    try: E.duvarlar(o, k, halka, H, kp, None, list(KULE_ORTA) + ek)
    finally: E.saat = asil
KAPI_YER = [(q["kapi"][0], q["kapi"][1], q["kat"]) for q in P.ODA]
def kapi_levhasi(o, q):
    x, y, _, en = q["kapi"]; a = math.radians(kapi_acisi(q)); d_ = (math.cos(a), math.sin(a)); n = (-d_[1], d_[0]); cx, cy = [sum(c) / len(q["poly"]) for c in zip(*q["poly"])]
    if (cx - x) * n[0] + (cy - y) * n[1] > 0: n = (-n[0], -n[1])   # koridora bakan yön
    bos = lambda s: min([math.dist((x + d_[0] * s, y + d_[1] * s), (u, v)) for u, v, kt in KAPI_YER if kt == q["kat"] and (u, v) != (x, y)] + [9]); s = (en / 2 + (.42 if en > 1.2 else .32)); s = s if bos(s) >= bos(-s) else -s
    if q["kod"] in ("124", "224"): s = -abs(s)
    kod = q["kod"]; kod = "CMPE " + kod if kod.isdigit() else {"K1": "CMPE 139", "S1": "CMPE 227", "WCE1": "WC", "WCK1": "WC", "WCE2": "WC", "WCK2": "WC", "WCE0": "WC", "WCK0": "WC"}.get(kod, kod); w = .115
    levha(o, x + d_[0] * s + n[0] * w, y + d_[1] * s + n[1] * w, 1.62, math.degrees(math.atan2(n[1], n[0])), kod, q["ad"], q["en"], en > 1.2)


def ahsapcam(o, a, b, H, n=1, orta=None):
    """Girişin ahşap camlı bölmesi: koyu çerçeve, altta açık kontrplak, üstte camlar. orta: kapı için boş bırakılan göz aralığı (i0, i1)."""
    L = math.dist(a, b); c, p_ = "6b4122", "c18f52"
    with o.yer(a[0], a[1], 0, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        [o.kutu((L * i / n, 0, H / 2), (.09, .1, H), c, "ahsap", gen=1) for i in range(n + 1)]; [o.kutu((L / 2, 0, z), (L, .09, .08), c, "ahsap", gen=1) for z in (2.34, H - .04)]; o.cam([(0, 0, 2.38), (L, 0, 2.38), (L, 0, H - .08), (0, 0, H - .08)])
        for i in range(n):
            if orta and orta[0] <= i < orta[1]: continue
            x0, x1 = L * i / n + .045, L * (i + 1) / n - .045; o.kutu(((x0 + x1) / 2, 0, .5), (x1 - x0, .05, .86), p_, "ahsap", gen=1); [o.kutu(((x0 + x1) / 2, 0, z), (x1 - x0, .08, .08), c, "ahsap", gen=1) for z in (.05, .96, 1.65)]; o.cam([(x0, 0, 1.0), (x1, 0, 1.0), (x1, 0, 2.3), (x0, 0, 2.3)]); o.engel((x0 - .045, 0), (x1 + .045, 0), 0, H, .09)
def ruzgarlik(o):
    """Giriş: dışarı taşan ahşap rüzgârlık. Yerel x duvar boyu, +y dışarı."""
    with o.yer(37.1, 37.5, 0, -45):
        H = P.RUZGAR["boy"] - .03; A = [(-3.05, .0), (-2.1, 1.08), (2.1, 1.08), (3.05, .0)]; ahsapcam(o, A[1], A[0], H); ahsapcam(o, A[2], A[1], H, 4, (1, 3)); ahsapcam(o, A[3], A[2], H)
        o.duzlem((-3.05, -.28, .002), (6.1, 0, 0), (0, .3, 0), MOZ, "mozaik", .7); o.yuz([(-3.05, .0, .002), (3.05, .0, .002), (2.1, 1.08, .002), (-2.1, 1.08, .002)], MOZ, "mozaik"); o.tavan(-2.0, -.28, 2.0, 1.02, H, "f3f2ed", gen=.45, kati=False); [o.yuz(q, "f3f2ed") for q in ([(-2.0, 1.02, H), (-2.0, -.28, H), (-2.95, -.1, H)], [(2.0, -.28, H), (2.0, 1.02, H), (2.95, -.1, H)])]; o.kutukati((0, .4, -.09), (6.1, 1.5, .18)); o.kutu((0, .55, .008), (2.2, .8, .012), "3a3c42", "hali", yuz="Zy"); floresan(o, 0, .4, H, 0, 26)
        for a, b in ((-1.02, -.16), (.16, 1.02)): o.kutu(((a + b) / 2, 1.02, 2.34), (.001, .001, .001), "siyah") if False else None


@parca("KOR0", h=HZ)
def _(o):
    koridor(o, 0); ruzgarlik(o); H = HZ
    sira_isik(o, H, 33, (5, 31.6, 23.5, 31.6, 3.1), (13.4, 34, 13.4, 60.5, 3.2), (5, 41.25, 11, 41.25, 3), (33.5, 13.95, 60, 13.95, 3.2), (31.6, 13, 31.6, 20, 3.4), (20, 6.8, 33, 6.8, 3.3), (20, 10.3, 33, 10.3, 3.3), (40.65, 5, 40.65, 12, 3.4), (28.6, 34.5, 28.6, 43, 2.9), (31.4, 34.5, 31.4, 42, 2.6), (34, 30.6, 42.5, 30.6, 2.9), (34.4, 33.6, 40.4, 33.6, 3), (25.4, 26.5, 25.4, 33, 3.2), (28.6, 22.5, 28.6, 33, 3.3), (31.6, 21.5, 31.6, 33, 3.6))
    # giriş holü: beyaz çerçeveli camlı danışma, kolonlar, bölüm yazısı, vitrin, oturma
    x0, x1, y0, y1 = 33.0, 36.8, 28.25, 30.7; bolme(o, (x0, y1), (x1, y1), H, None); bolme(o, (x1, y1), (x1, y0), H, (1.55, .95)); istasyon_(o, 34.6, 30.1, 90, 2); kitaplik(o, 33.6, 28.45, 1.0, 1.9, 90, MESE); o.kutu((34.9, 30.73, 2.45), (1.7, .05, .3), LACI, gen=1); o.yazi("DANIŞMA", 34.9, 30.77, 2.45, .16, "f4f4f2", 0, .006, 90, coz=1)
    for x, y in ((30.0, 27.4), (30.0, 34.2), (35.6, 33.4)): kolon(o, x, y, H)
    with o.yer(23.9, 28.95, 0, 0): pass
    with o.yer(26.9, 38.2, 0, 0): o.kutu((.012, 0, 1.75), (.024, 4.6, 1.1), "f7f6f2", yuz="XyYzZ"); [o.yazi(t, .04, 0, z, b, c, 0, .02, coz=2) for t, z, b, c in (("BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ", 1.95, .17, LACI), ("DEPARTMENT OF COMPUTER ENGINEERING", 1.62, .11, "8a8f98"))]; o.kutu((.03, 0, 1.4), (.012, 4.0, .02), "d8b04a", gen=2)
    for y in (35.3, 37.6, 39.9): bank(o, 27.15, y, 0, 1.8)
    vitrin_(o, 32.7, 24.6, 180, 3.0); o.panooglan(32.898, 21.0, 1.6, 1.4, 1.0, 180, n=10); [saksili(o, x, y, h, s) for x, y, h, s in ((27.3, 42.6, 1.9, "f1efe9"), (32.2, 42.0, 1.5, "7a4a30"), (42.4, 28.7, 1.9, "f1efe9"), (42.3, 32.5, 1.4, "7a4a30"), (24.3, 32.8, 1.6, "f1efe9"), (30.6, 20.2, 1.5, "7a4a30"))]
    for x in (38.4, 40.6): bank(o, x, 28.55, 90, 1.8)
    # güney ve batı bölümü: dinlenme alanı, otomatlar
    otomat(o, 32.55, 6.4, 180, "b3221f", "İÇECEK"); otomat(o, 32.55, 7.4, 180, "2563b8", "ATIŞTIRMA"); koltuk3(o, 21.6, 11.75, 2.0, -90, "2a4a86"); koltuk3(o, 24.6, 11.75, 2.0, -90, "2a4a86"); alcakmasa(o, 21.6, 10.8, 90); alcakmasa(o, 24.6, 10.8, 90)
    for x, y in ((22.0, 6.4), (24.6, 6.9)): o.yuvarlak(x, y, .45, ust=MESE, desen="ahsap"); [iskemle(o, x + .72 * math.cos(math.radians(a)), y + .72 * math.sin(math.radians(a)), a + 180, "2f5f9e", "3a3c42") for a in (45, 165, 285)]
    [saksili(o, x, y, 1.5) for x, y in ((20.2, 11.8), (26.6, 11.8), (20.2, 5.2))]; o.panooglan(23.0, 4.803, 1.6, .001, .001, 90) if False else None; o.cop(29.6, 5.1)
    # kanat koridorları
    bank(o, 14.7, 54.5, 180) if False else None; [o.panooglan(11.802, y, 1.6, 1.8, .95, 0, n=12) for y in (52.8,)]; bank(o, 12.05, 50.6, 0, 1.8); bank(o, 12.05, 55.0, 0, 1.8); bank(o, 52.5, 15.25, -90, 1.8); o.panooglan(52.5, 12.402, 1.6, 1.8, .95, 90, n=12); [o.yangintupu(x, y) for x, y in ((14.85, 45.2), (33.4, 12.55), (24.1, 26.6), (60.2, 12.55), (5.0, 33.0))]
    o.cikis(60.0, 14.9, 2.5, 180); o.cikis(5.2, 31.0, 2.5, 0); o.cikis(27.5, 5.2, 2.5, 90); o.cikis(20.2, 8.3, 2.5, 0); yon_levhasi(o, 32.895, 14.6 if False else 19.0, 180, (("< KANTİN · ANA MERDİVEN", ""), ("LAB 3-4 · E LAB >", "")))
def istasyon_(o, x, y, don, i):
    calisma(o, x, y, 1.5, .7, don, MESE, i); a = math.radians(don); o.doner(x - .68 * math.cos(a), y - .68 * math.sin(a), don, "1b1b1e", "2a4a86")
def vitrin_(o, x, y, don, L):
    """Duvar vitrini: kupalar, ödüller, eski bilgisayar."""
    with o.yer(x, y, 0, don):
        o.kutu((0, 0, .4), (.42, L, .8), MESE, "ahsap", True); o.kutu((-.19, 0, 1.45), (.03, L, 1.3), "e9e6dd"); o.kutu((0, 0, 2.12), (.42, L, .06), MESE, "ahsap"); [o.kutu((0, a * (L / 2 - .02), 1.45), (.42, .04, 1.3), MESE, "ahsap") for a in (-1, 1)]; o.kutu((0, 0, 1.45), (.34, L - .1, .02), "c9d6d8"); o.cam([(.2, -L / 2, .82), (.2, L / 2, .82), (.2, L / 2, 2.09), (.2, -L / 2, 2.09)]); o.kutukati((0, 0, 1.45), (.42, L, 1.3)); o.lamba(.1, 0, 2.0, 12, (1, .95, .85), .2, "AREA", (0, 0, -1), L)
        for j in range(5): y_ = -L / 2 + .35 + .56 * j; o.silindir(-.02, y_, .8, .84, .06, "2b2d32", n=10); o.silindir(-.02, y_, .84, .96, .015, "d8b04a", "metal", 8); o.silindir(-.02, y_, .96, 1.12, .035, "d8b04a", "metal", 10, .07)
        for j in range(4): y_ = -L / 2 + .45 + .68 * j; o.kutu((-.03, y_, 1.62), (.03, .3, .3), ("a8743f", "2b2d32")[j % 2], "ahsap" if j % 2 == 0 else "duz", gen=2); o.kutu((-.012, y_, 1.63), (.004, .22, .18), "d8b04a", yuz="X", gen=2)
def yon_levhasi(o, x, y, don, sat):
    with o.yer(x, y, 2.2, don): o.kutu((.012, 0, 0), (.024, 1.9, .36), LACI, yuz="XyYzZ", gen=1); [o.yazi(t, .026, 0, .08 - .16 * j, .062, "f4f4f2", kalin=.001, coz=1) for j, (t, _) in enumerate(sat)]


def ust_koridor(o, k):
    koridor(o, k); H = TAV[k]
    sira_isik(o, H, 36, (6.7, 9, 6.7, 43, 3.2), (8.5, 6.7, 43, 6.7, 3.2), (8.5, 36.4, 26, 36.4, 3.2), (36.4, 8.5, 36.4, 20, 3.2), (13.4, 38.5, 13.4, 60.5, 3.2), (38, 13.95, 60, 13.95, 3.2), (25.4, 26, 25.4, 34.5, 3), (28.6, 22.5, 28.6, 34, 3.2), (32.0, 21.2, 32.0, 31, 3.2), (35.2, 21.2, 35.2, 28.5, 3.4), (10.5, 9.6, 18, 9.6, 2.9))
    # merdiven sahanı: çiçekler, bank, pano; fuaye: oturma, kolonlar
    [saksili(o, x, y, h, s) for x, y, h, s in ((8.05, 17.8, 1.6, "f1efe9"), (9.0, 17.0, 1.1, "7a4a30"), (18.4, 11.7, 1.7, "f1efe9"), (15.6, 11.7, 1.2, "7a4a30"), (24.4, 26.2, 1.6, "f1efe9"), (30.7, 20.3, 1.5, "7a4a30"), (37.0, 27.7, 1.6, "f1efe9"), (24.3, 35.0, 1.4, "7a4a30"))]
    for x, y in ((29.6, 26.4),): kolon(o, x, y, H)
    with o.yer(26.95, 31.6, 0, 0): koltuk3(o, 0, 0, 2.0, 0, "2a4a86"); koltuk3(o, 1.9, 0, 2.0, 180, "2a4a86"); alcakmasa(o, .95, 0); o.kutu((.95, 0, .006), (2.8, 2.4, .012), "5b6478", "hali")
    bank(o, 15.0, 7.0 + .85, 90, 1.8) if False else None; o.panooglan(18.898, 9.6, 1.6, 1.8, 1.0, 180, n=12); bank(o, 18.6, 9.6, 180, 1.8); otomat(o, 34.0, 20.25, 90, "b3221f", "İÇECEK")
    [o.panooglan(11.802, y, 1.6, 1.8, .95, 0, n=12) for y in (52.8,)]; bank(o, 12.05, 50.6, 0, 1.8); bank(o, 12.05, 55.0, 0, 1.8); bank(o, 52.5, 15.3, -90, 1.8); o.panooglan(52.5, 12.352, 1.6, 1.8, .95, 90, n=12)
    [o.yangintupu(x, y) for x, y in ((5.95, 39.4), (43.6, 7.45), (14.85, 45.2), (43.9, 12.55))]; o.cikis(40.65, 6.0, 2.6, 90); o.cikis(6.0, 41.25, 2.6, 0); o.cerceve(10.6, 5.802, 1.7, .001, .001) if False else None
    with o.yer(7.55, 18.3, 0, 0): pass
@parca("KOR1", h=TAV[1])
def _(o): ust_koridor(o, 1)
@parca("KOR2", h=TAV[2])
def _(o): ust_koridor(o, 2)


# ================================================================ merdivenler
def kol(o, x0, x1, ya, za, yb, zb, n):
    """Düz merdiven kolu: (ya, za) altından (yb, zb) üstüne, n basamak; son basamak sahanlıkla aynı kottadır."""
    r = (zb - za) / n; t = (yb - ya) / n; g = 1 if t > 0 else -1; xm, w = (x0 + x1) / 2, x1 - x0
    for i in range(n):
        y, z = ya + t * i, za + r * (i + 1); o.kutu((xm, y + t / 2 - g * .012, z - .02), (w, abs(t) + .024, .04), BASAMAK, "mozaik", gen=.8); o.duzlem((x0, y, z - r), (w, 0, 0), (0, 0, r - .04), "e8e3d6", gen=.9) if g > 0 else o.duzlem((x1, y, z - r), (-w, 0, 0), (0, 0, r - .04), "e8e3d6", gen=.9); o.kutu((xm, y + g * .035, z + .001), (w - .12, .035, .003), "55524a", yuz="Z", gen=2)
    al = [(x0, ya, za - .2), (x1, ya, za - .2), (x1, yb, zb - .2), (x0, yb, zb - .2)]; o.yuz(al[::-1] if g > 0 else al, "ebe8df")
    for X, s in ((x0, -1), (x1, 1)): q = [(X, ya, za - .2), (X, yb, zb - .2), (X, yb, zb), (X, ya, za + r)]; o.yuz(q if s * g > 0 else q[::-1], "ebe8df")
    L = math.hypot(yb - ya, zb - za); e = math.atan2(zb - za, abs(yb - ya)); o.kati.append((o.y[-1] @ Matrix.Translation((xm, (ya + yb) / 2, (za + zb) / 2 + .02)) @ Matrix.Rotation(e * g, 4, "X"), (0, 0, -.08), (w, L + .1, .16)))
def sahanlik(o, x0, x1, y0, y1, z, kal=.2):
    o.zemin(x0, y0, x1, y1, MOZ, "mozaik", z=z, kati=False); o.kutukati(((x0 + x1) / 2, (y0 + y1) / 2, z - kal / 2), (x1 - x0, y1 - y0, kal)); o.tavan(x0, y0, x1, y1, z - kal, "ebe8df", kati=False)
@parca("MERD_ANA")
def _(o):
    """Geniş orta kol, pencereli sahanlık, iki yan kol; iki kat. Yerel eksen: x yana, y pencereye (dışarı)."""
    A, B, C, W, W0 = -P.MU2, -P.MU1, -.31, P.MS, P.MO
    with o.yer(*P.M0, 0, math.degrees(math.atan2(P.S_[1], P.S_[0]))):
        pn = [(-1.4, 1.4, z0 - KOT[0], z1 - KOT[0], .3, "izgara") for z0, z1 in ((2.5, 4.0), (5.95, 7.55), (8.9, 10.5))]; o.dv((-3.55, C), (3.7, C), [(0, TEPE, DUV, "duz")], [dict(s0=3.55 + a, s1=3.55 + b, z0=z0, z1=min(z1, TEPE - .06), tip="pencere", yanak="f1efe9", der=.29) for a, b, z0, z1, _, _ in pn], gen=.7)
        with o.yer(0, C, 0, 0): [giydir(o, (a, b, z0, min(z1, TEPE - .06), u, t), TEPE, None, 1.2) for a, b, z0, z1, u, t in pn]
        for i in (0, 1):
            z0, z1 = LEV[i], LEV[i + 1]; zm = (z0 + z1) / 2; n = 10 + i; kol(o, -W0, W0, A, z0, B, zm, n); kol(o, W0 + .13, W, B, zm, A, z1, n); kol(o, -W, -W0 - .13, B, zm, A, z1, n); sahanlik(o, -W, W, B, C, zm); o.duzlem((-W, B, zm - .2), (2 * W, 0, 0), (0, 0, .2), "ebe8df")
            for s in (-1, 1):
                korkuluk(o, (s * (W0 - .04), A + .06, z0 + .06), (s * (W0 - .04), B, zm)); korkuluk(o, (s * (W0 + .17), B, zm), (s * (W0 + .17), A + .06, z1))
                if s < 0 or i: korkuluk(o, (s * (W - .04), B, zm), (s * (W - .04), A + .06, z1)); korkuluk(o, (s * (W - .04), C - .03, zm), (s * (W - .04), B, zm))
                k = LEV[i + 1]; korkuluk(o, (s * (W + .05), A, k), (s * (W + .05), C - .03, k))
            for x, h_, s_ in ((-2.6, 1.3, "f1efe9"), (2.6, 1.5, "7a4a30"), (-1.75, .8, "7a4a30"), (1.8, .9, "f1efe9")):
                with o.yer(x, C - .42, zm, 0): o.bitki(0, 0, 0, h_, s_, r=.15, kap=.3, yay=.4)
            for y0_, dz0, dz1 in ((A, LEV[i] + TAV[i], LEV[i + 1]),): o.duzlem((W, A, dz0), (-2 * W, 0, 0), (0, 0, dz1 - dz0), "ebe8df"); o.duzlem((-W, A, dz0), (0, C - A, 0), (0, 0, dz1 - dz0), "ebe8df"); o.duzlem((W, C, dz0), (0, A - C, 0), (0, 0, dz1 - dz0), "ebe8df")
        korkuluk(o, (-W0 - .17, A, LEV[2]), (W0 + .17, A, LEV[2]))
        # zeminde merdiven altı kapalı: yan duvarlar ve ön yüzler
        zm = LEV[1] / 2; y_ = -2.9; zu = zm + (B - y_) / (B - A) * (LEV[1] - zm) - .2
        for s in (-1, 1):
            q = [(s * W0, A, 0), (s * W0, B, 0), (s * W0, B, zm - .02), (s * W0, A, .02)]; o.yuz(q if s > 0 else q[::-1], DUV); a, b = sorted((s * W0, s * W)); o.duzlem((a, y_, 0), (b - a, 0, 0), (0, 0, zu), DUV); o.engel((a, y_), (b, y_), 0, zu, .1); o.engel((s * W0, A + .5), (s * W0, B), 0, 1.0, .08)
        o.yuz([(-W, C, 0), (-W, y_, 0), (-W, y_, zu), (-W, B, zm - .2), (-W, C, zm - .2)][:4], DUV); o.yuz([(-W, C, 0), (-W, B, zm - .2), (-W, C, zm - .2)], DUV); o.engel((-W, C), (-W, y_), 0, zm, .1)
        [saksili(o, s * 1.5, A - .1, h_, r_) for s, h_, r_ in ((-1, 1.3, "f1efe9"), (1, 1.1, "7a4a30"))]; [saksili(o, s * 2.0, y_ - .3, .9, "7a4a30") for s in (-1, 1)]
        floresan(o, 0, -1.2, LEV[1] + (LEV[2] - LEV[1]) / 2 - .2, 0, 60); [floresan(o, x, y, TEPE, 0, 70) for x in (-2.1, 0, 2.1) for y in (-3.6, -1.4)]; [floresan(o, s * 2.2, -3.4, LEV[1] + 2.42, 0, .01) for s in (-1, 1)] if False else None
        # ışık yalnız bu parçayla hesaplandığı için kantin holünün ve üst sahanların lambalarının yerine geçen ışıklar
        [o.lamba(x, -6.6, z + 1.9, g, (1, .97, .9), 1.6, "AREA", (0, 1, .1), 5.0) for x, z, g in ((0, LEV[0], 210), (0, LEV[1], 130), (0, LEV[2], 90))]; [o.lamba(-4.9, -2.6, z + 1.9, g, (1, .97, .9), 1.6, "AREA", (1, 0, .1), 3.0) for z, g in ((LEV[0], 120), (LEV[1], 70), (LEV[2], 45))]; [o.lamba(4.9, -2.6, z + 1.9, 55, (1, .97, .9), 1.6, "AREA", (-1, 0, .1), 3.0) for z in LEV[1:]]; [o.lamba(0, -3.4, z + .35, 26, (1, .95, .86), 2.6, "AREA", (0, 0, 1), 5.0) for z in LEV[1:]]
@parca("KULE")
def _(o):
    """Uçtaki kutu merdiven (üç kat): kapısız açıklığı y = 0'da, pencereleri y = 6,05'te."""
    W, L, A, B = 2.05, 6.05, 1.45, 4.35; k = [(0, TEPE, DUV, "duz")]
    o.dv((-W, 0), (-W, L), k, gen=.8); o.dv((W, L), (W, 0), k, gen=.8); pn = [(z0 - KOT[0], min(z1 - KOT[0], TEPE - .1)) for z0, z1 in ((1.1, 3.45), (4.8, 7.15), (8.5, 10.85))]; o.dv((-W, L), (W, L), k, [dict(s0=W - .42, s1=W + .42, z0=a, z1=b, tip="pencere", yanak="f1efe9", der=.34) for a, b in pn], gen=.8)
    with o.yer(0, L, 0, 0): [giydir(o, (-.42, .42, a, b, .35, "izgara"), TEPE, None, 2.2) for a, b in pn]
    o.dv((W, 0), (-W, 0), k, [dict(s0=W - 1.15, s1=W + 1.15, z0=LEV[i], z1=LEV[i] + TAV[i], tip="pencere", der=.1) for i in range(3)], gen=.8, kati=False); o.engel((-W, -.05), (-1.15, -.05), 0, TEPE, .1); o.engel((1.15, -.05), (W, -.05), 0, TEPE, .1); [o.engel((-1.15, -.05), (1.15, -.05), LEV[i] + TAV[i], (LEV + [TEPE])[i + 1], .1) for i in range(2)]
    o.zemin(-W, -.1, W, L, MOZ, "mozaik"); o.tavan(-W, -.1, W, L, TEPE)
    for i in range(3):
        z0 = LEV[i]
        if i: sahanlik(o, -W, W, -.1, A, z0); o.duzlem((W, A, z0 - .2), (-2 * W, 0, 0), (0, 0, .2), "ebe8df")
        if i == 2: korkuluk(o, (.04, A - .02, z0), (W, A - .02, z0)); break
        z1 = LEV[i + 1]; zm = (z0 + z1) / 2; n = 10 + i; kol(o, .08, W, A, z0, B, zm, n); kol(o, -W, -.08, B, zm, A, z1, n); sahanlik(o, -W, W, B, L, zm); o.duzlem((-W, B, zm - .2), (2 * W, 0, 0), (0, 0, .2), "ebe8df"); korkuluk(o, (.05, A + .05, z0 + .06), (.05, B, zm)); korkuluk(o, (-.05, B, zm), (-.05, A + .05, z1)); floresan(o, 0, .6, z1 - .2, 0, 48); floresan(o, 0, 5.2, zm - .2, 0, .01) if False else o.lamba(0, 5.3, zm - .3, 16, (1, .97, .9), .4)
        [o.kutu((0, L - .012, z), (1.0, .02, .3), "f6f4ee", yuz="y") for z in ()]
    zm = LEV[1] / 2; y_ = 3.3; zu = zm + (B - y_) / (B - A) * (LEV[1] - zm) - .2; o.duzlem((-W, y_, 0), (W + .08, 0, 0), (0, 0, zu), DUV); o.engel((-W, y_), (.08, y_), 0, zu, .1); q = [(.08, A, 0), (.08, B, 0), (.08, B, zm - .02), (.08, A, .02)]; o.yuz(q[::-1], DUV); o.engel((.08, A + .5), (.08, B), 0, 1.0, .06)
    [floresan(o, 0, y, TEPE, 0, 55) for y in (1.0, 4.6)]; saksili(o, -1.65, 2.9, 1.3); [saksili(o, 1.6, L - .35, .9, "7a4a30") for _ in ()]
    for i, z in enumerate(LEV): o.kutu((-W + .012, .75, z + 1.9), (.02, .5, .5), LACI, yuz="XyYzZ", gen=1); o.yazi(("Z", "1", "2")[i], -W + .024, .75, z + 1.9, .28, "d8b04a", 0, .006, 0, coz=2)


# ================================================================ kapı kanatları (menteşe z ekseninde, +x'e uzanır)
@parca("KANAT_O", sabit=.72)
def _(o): kanat(o, .93, 2.107, "8a5230", tip="duz")
@parca("KANAT_D", sabit=.72)
def _(o):
    """Derslik ve laboratuvarların beyaz kasetli çift kapısının bir kanadı: üstte sekiz buzlu göz, altta iki tabla."""
    en, h = .797, 2.107; o.kutu((en / 2, 0, h / 2), (en, .045, h), "eceae3", gen=4)
    for t in (-1, 1):
        y = t * .0235
        for i in range(2):
            for j in range(3): o.kutu((en * (.29 + .42 * i), y, 1.25 + .28 * j), (.27, .003, .23), "bcc8cb", yuz="yY", gen=4); o.kutu((en * (.29 + .42 * i), y, 1.25 + .28 * j - .118), (.27, .008, .008), "cfccc2", gen=4)
        for z, b in ((.72, .5), (.28, .3)): o.kutu((en / 2, y, z), (en - .22, .004, b), "dedbd2", yuz="yY", gen=4)
        o.boru((en - .07, y, 1.02), (en - .07, y + t * .05, 1.02), .011, "c79a45", "metal", 6); o.boru((en - .07, y + t * .05, 1.02), (en - .19, y + t * .05, 1.02), .01, "c79a45", "metal", 6); o.kutu((en - .07, y + t * .004, 1.0), (.045, .008, .2), "c79a45", "metal", gen=4)
def camkapi(o, en, h, c="6b4122", ds="ahsap", tabla="c18f52"):
    k = .09; [o.kutu(q, b, c, ds, gen=4) for q, b in (((k / 2, 0, h / 2), (k, .05, h)), ((en - k / 2, 0, h / 2), (k, .05, h)), ((en / 2, 0, h - k / 2), (en - 2 * k, .05, k)), ((en / 2, 0, .05), (en - 2 * k, .05, .1)), ((en / 2, 0, .95), (en - 2 * k, .05, .1)), ((en / 2, 0, 1.6), (en - 2 * k, .045, .05)))]; o.kutu((en / 2, 0, .5), (en - 2 * k, .03, .82), tabla, ds, gen=4); o.cam([(k, 0, 1.0), (en - k, 0, 1.0), (en - k, 0, h - k), (k, 0, h - k)]); [o.boru((en - .13, t * .06, .95), (en - .13, t * .06, 1.35), .014, "c79a45" if ds == "ahsap" else "8d9298", "metal", 6) for t in (-1, 1)]
@parca("KANAT_A", sabit=.8)
def _(o): camkapi(o, 1.042, 2.3)
for ad_, en_ in (("KANAT_C", .947), ("KANAT_C8", .797), ("KANAT_C10", .99)): PARCA[ad_] = ((lambda e: lambda o: camkapi(o, e, 2.285, "eceeee", "duz", "dfe1e1"))(en_), dict(sabit=.8))


# ================================================================ yerleşim
MODUL = {"109": "OFIS9", "209": "OFIS9", "111": "OFIS11", "211": "OFIS11", "110": "KOSE", "210": "KURUL", "112": "TOPLANTI", "212": "TOPLANTI", "125": "ACIK", "225": "ACIK", "226": "ACIK2", "130": "ACIK3", "228": "ACIK3", "K1": "OKUMA", "134": "TEKNIK", "234": "TEKNIK", "138": "BUYUKLAB", "S1": "SEMINER", "AMFİ": "AMFI", "KULÜP": "KULUP", "ÖĞRENCİ": "OGR", "FOTOKOPİ": "FOTO", "OFİS": "TEKNIK0"}
def oda_parcasi(q):
    """(parça, x, y, dönüş, odaya giren yön)"""
    x, y, _, en = q["kapi"]; k = q["kat"]
    if "modul" in q: cx, cy, dn = q["c"]; return q["modul"] + ("2" if "Araştırma" in q["ad"] else ""), cx, cy, dn
    if "kanat" in q:
        yr, i = q["kanat"], q["sira"]; tip = {"derslik": "DERS_", "pclab": "PC_", "imac": "IMAC_", "elektronik": "ELEK_", "proje": "PROJE_", "mantik": "MANTIK_", "yapayzeka": "YZ_"}[q["tip"]]; s = {"KB": "EA", "KD": "AE", "DG": "AE", "DK": "EA"}[yr][i]; yc, xc = (48.725, 56.975)[i], (48.58, 56.52)[i]
        return (("Z_" if k == 0 else "") + tip + yr[0] + s, *{"KB": (11.6, yc, 90), "KD": (15.2, yc, -90), "DG": (xc, 12.2, 180), "DK": (xc, 15.75, 0)}[yr])
    if q["kod"].startswith("WC"): return q["kod"][:3], x, y + .1, 0
    return MODUL[q["kod"]], 0, 0, 0
def yerlesim():
    p, kp = [], []
    def ekle(ad, isim, x, y, k, dn, tur, alan, **ek): p.append(dict(parca=ad, ad=isim, x=x, y=y, z=KOT[k], don=dn, grup="sabit", tur=tur, alan=alan, kat=k, **ek)); return len(p) - 1
    def cift(x, y, a, en, model, boy, oda, yazi, k):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); e = en / 2; kp.append(dict(model=model, x=x - c * e, y=y - s * e, z=KOT[k], don=a, en=e, boy=boy, grup="sabit", oda=oda, yazi=yazi, es=1)); kp.append(dict(model=model, x=x + c * e, y=y + s * e, z=KOT[k], don=a + 180, en=e, boy=boy, grup="sabit", oda=oda, yazi=yazi, es=-1))
    for k in range(3): ekle(f"KOR{k}", f"Koridor {k}", 0, 0, k, 0, "koridor", [-1.5, -1.5, 61.2, 61.6])
    ekle("KANTIN", "Kantin", 0, 0, 0, 0, "lobi", [4.4, 4.4, 16.7, 18.6]); ekle("MERD_ANA", "Ana Merdiven", 0, 0, 0, 0, "merdiven", [7.5, 7.5, 16.7, 18.6])
    for ad, q, al in (("Güneydoğu", P.KULE["GD"], [38.4, -1.6, 42.9, 6.4]), ("Kuzeybatı", P.KULE["KB"], [-1.6, 39.0, 6.4, 43.5])): ekle("KULE", f"{ad} Merdiveni", *q["yer"], 0, q["don"], "merdiven", al)
    for q in P.ODA:
        m, x, y, dn = oda_parcasi(q); k = q["kat"]; xs, ys = [a[0] for a in q["poly"]], [a[1] for a in q["poly"]]; kx, ky, _, en = q["kapi"]; a = kapi_acisi(q); n = (-math.sin(math.radians(a)), math.cos(math.radians(a))); cx, cy = sum(xs) / len(xs), sum(ys) / len(ys); s = 1 if (cx - kx) * n[0] + (cy - ky) * n[1] > 0 else -1
        kod = q["kod"]; ad = "CMPE " + kod if kod.isdigit() else {"K1": "Okuma Salonu", "S1": "Seminer Salonu"}.get(kod, q["ad"]); i = ekle(m, f"Oda {ad} {k}", x, y, k, dn, "oda", [min(xs) - .16, min(ys) - .16, max(xs) + .16, max(ys) + .16], giris=[round(kx, 3), round(ky, 3), round(n[0] * s, 4), round(n[1] * s, 4)])
        if en > 1.2: cift(kx, ky, a, en, "KANAT_D", 2.11, i, ad, k)
        else: c, t = math.cos(math.radians(a)), math.sin(math.radians(a)); kp.append(dict(model="KANAT_O", x=kx - c * .465, y=ky - t * .465, z=KOT[k], don=a, en=.93, boy=2.11, grup="sabit", oda=i, yazi=ad))
    for q in P.DIS:
        a = math.radians(q["yon"]); x, y = q["c"][0] - .14 * math.cos(a), q["c"][1] - .14 * math.sin(a); ad = {"Avlu": "Avlu kapısı", "Yan": "Yan kapı", "GecitBati": "Kantin ve merdiven holü", "GecitDogu": "Geçit kapısı", "Kantin": "Kantin kapısı"}.get(q["ad"], "Bina kapısı")
        if q["en"] > 1.2: cift(x, y, q["yon"] + 90, q["en"], "KANAT_C" if q["en"] > 1.7 else "KANAT_C8", 2.29, -1, ad, 0)
        else: b = a + math.pi / 2; kp.append(dict(model="KANAT_C10", x=x - math.cos(b) * .495, y=y - math.sin(b) * .495, z=KOT[0], don=q["yon"] + 90, en=.99, boy=2.29, grup="sabit", oda=-1, yazi=ad))
    s = math.sqrt(.5); cift(37.1 + 1.08 * s, 37.5 + 1.08 * s, -45, 2.1, "KANAT_A", 2.3, -1, "Ana giriş", 0)
    return dict(yol={k: [v for q in L for v in q] for k, L in YOL.items()}, ad="Bilgisayar Mühendisliği", kod="CMPE", yer=list(P.YER), tasinir=False, f0=KOT[0], kh=3.525, kat=3, kot=list(KOT), uzaklik=16, kopru=[], alan=[-2.0, -2.0, 62.5, 62.0], parca=p, kapi=kp, asansor=[], doner=[])
