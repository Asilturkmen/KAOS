"""Fakülte eşyaları ve oda kabukları (Bilgisayar Mühendisliği). Oturulan her şeyin yüzü kendi +x yönüdür; duvar eşyalarının sırtı duvarda, yüzü +x."""
import json, math, os
import cmpe_plan as P
from bina_kit import kapi, pencere, Matrix, Vector
from ic_kit import font
D = os.path.dirname(os.path.abspath(__file__)); PEN = json.load(open(os.path.join(D, "cmpe_pencere.json")))
DUV, BANT, MOZ, SARI = "ebe8df", "ddbd94", "c5bdac", "e9bf3a"            # beyaz duvar, şeftali alt bant, cilalı mozaik, kantin bandı
MESE, CEVIZ, LACI, MAVI = "cfa56c", "7b4a2b", "24305a", "2f5f9e"
def katman(H, bant=BANT, z=1.12): return [(0, z, bant, "duz"), (z, H, DUV, "duz")] if bant else [(0, H, DUV, "duz")]


# ================================================================ kabuk: duvarlar, pencereler
def saat(Q): Q = [tuple(p) for p in Q]; return Q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) < 0 else Q[::-1]
def pencereler(kat, p, q, H):
    """p->q kenarının dışında (solunda) ona paralel duran kabuk pencereleri: [s0, s1, z0, z1, uzaklık, tip]. Bitişik camlar tek boşluk olur."""
    L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); n = (-d[1], d[0]); r = []
    for w in PEN:
        z0, z1 = w["z"]; k = 0 if z0 < 3.3 else 1 if z0 < 7.3 else 2
        if k != kat or w["tip"] in ("kapi", "camkapi") or n[0] * w["n"][0] + n[1] * w["n"][1] < .97: continue
        t = [((c[0] - p[0]) * d[0] + (c[1] - p[1]) * d[1], (c[0] - p[0]) * n[0] + (c[1] - p[1]) * n[1]) for c in (w["a"], w["b"])]; u = (t[0][1] + t[1][1]) / 2; s0, s1 = sorted(v[0] for v in t); s0, s1 = max(s0, .05), min(s1, L - .05)
        if not .02 < u < .95 or s1 - s0 < .25: continue
        z0, z1 = max(z0 - P.KOT[kat], .02), min(z1 - P.KOT[kat], H - .05)
        if z1 - z0 > .2: r.append([s0, s1, z0, z1, u, w["tip"]])
    i = 0
    while i < len(r):
        for j in range(i + 1, len(r)):
            a, b = r[i], r[j]
            if a[0] < b[1] + .13 and b[0] < a[1] + .13 and a[2] < b[3] + .13 and b[2] < a[3] + .13: r[i] = [min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), max(a[4], b[4]), a[5]]; r.pop(j); i = -1; break
        i += 1
    return r


def giydir(o, w, H, perde=None, gun=1.0):
    """Duvar ekseninde (x duvar boyu, oda -y'de) pencerenin doğraması, denizliği, gün ışığı ve perdesi."""
    s0, s1, z0, z1, u, tip = w; en, boy, x, y = s1 - s0, z1 - z0, (s0 + s1) / 2, min(u - .06, .2); c = "f3f3ef"; k = .05
    nx = 2 if tip in ("dortlu", "ikili_perde") else max(1, round(en / 1.45)) if tip == "koyu" else max(1, round(en / .62)); nz = 1 if tip in ("dortlu", "ikili_perde") and boy < 1.2 else 2 if tip != "izgara" else max(2, round(boy / .72))
    for a, b, p, q in ((s0, s1, z0, z0 + k), (s0, s1, z1 - k, z1), (s0, s0 + k, z0, z1), (s1 - k, s1, z0, z1)): o.kutu(((a + b) / 2, y, (p + q) / 2), (b - a, .06, q - p), c, gen=3)
    [o.kutu((s0 + en * i / nx, y, (z0 + z1) / 2), (.045, .05, boy), c, gen=3) for i in range(1, nx)]; [o.kutu((x, y, z0 + boy * (i / nz if tip == "izgara" else .68)), (en, .05, .045), c, gen=3) for i in range(1, nz)]
    if z0 > .3: o.kutu((x, u / 2 - .06, z0 - .018), (en + .1, u + .1, .036), "e4e0d6", "bmermer")
    if gun: o.lamba(x, -.05, (z0 + z1) / 2, 21 * en * boy * gun * (.3 if en * boy > 6 else 1), (.92, .96, 1), boy * .9, "AREA", (0, -1, -.2), en * .95)
    if perde in ("lacivert", "kirmizi"):
        o.tul(x, -.13, max(z0 - .35, .05), en + .34, min(z1 + .16, H - .02), renk=None, fon="25427e" if perde == "lacivert" else "9e2a2a", fon_en=min(.4, en * .3)); o.kutu((x, -.12, min(z1 + .16, H - .07)), (en + .5, .22, .13), MESE, "ahsap")
    elif perde == "stor":
        a = z0 + boy * o.r.choice((.35, .5, .5, .65)); o.kutu((x, -.05, z1 + .06), (en + .16, .09, .1), "e9e7e0"); q = [(s0 - .06, -.05, a), (s1 + .06, -.05, a), (s1 + .06, -.05, z1 + .03), (s0 - .06, -.05, z1 + .03)]; o.yuz(q, "2a355c", "hali"); o.yuz(q[::-1], "2a355c", "hali"); o.kutu((x, -.05, a), (en + .12, .025, .03), "1c2440")
    elif perde == "dikey":
        t = o.r.random() < .5; a, b = (s0 - .1, s0 + en * .45) if t else (s0 + en * .55, s1 + .1); o.kutu((x, -.06, z1 + .06), (en + .24, .06, .05), "e9e7e0"); q = [(a, -.06, max(.08, z0 - .1)), (b, -.06, max(.08, z0 - .1)), (b, -.06, z1 + .04), (a, -.06, z1 + .04)]; o.yuz(q, "e3d8c0", "perde", [(v[0], v[2]) for v in q]); o.yuz(q[::-1], "e3d8c0", "perde", [(v[0], v[2]) for v in q[::-1]])


def duvarlar(o, kat, Q, H, kapilar=(), katm=None, acik=(), perde=None, supurge="8a5c3a", gun=1.0, yer=None):
    """Çokgen odanın bütün duvarları: kapı delikleri verilenlerden, pencereler kabuktan. acik: ortası bu noktalara yakın kenarlar açık bırakılır. yer: pencere bulan işlev."""
    Q = saat(Q); koyulan = 0
    for p, q in zip(Q, Q[1:] + Q[:1]):
        if any(math.dist(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2), a) < .6 for a in acik): continue
        L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); dl = []
        for k in kapilar:
            s = (k["x"] - p[0]) * d[0] + (k["y"] - p[1]) * d[1]; u = abs((k["y"] - p[1]) * d[0] - (k["x"] - p[0]) * d[1]); a = math.radians(k["a"])
            if u < .7 and k["en"] / 2 - .02 < s < L - k["en"] / 2 + .02 and abs(d[0] * math.cos(a) + d[1] * math.sin(a)) > .97: dl.append(dict(kapi(s, k["en"], k["boy"]), der=u if k.get("dis") else k.get("der", .1), pervaz=k.get("pervaz", CEVIZ), pdesen=k.get("pdesen", "ahsap"), esik=k.get("esik", "a9a396"))); koyulan += 1; k.get("dis") and esik(o, p, d, s, k["en"], u)
        win = []
        for w in (yer or pencereler)(kat, p, q, H):
            for k in dl:
                if w[0] < k["s1"] + .12 and w[1] > k["s0"] - .12: w[:2] = (w[0], k["s0"] - .12) if k["s0"] - w[0] > w[1] - k["s1"] else (k["s1"] + .12, w[1])
            if w[1] - w[0] > .25: win.append(w)
        o.dv(p, q, katm or katman(H), dl + [dict(s0=w[0], s1=w[1], z0=w[2], z1=w[3], tip="pencere", yanak="f1efe9", der=w[4] - .01) for w in win], der=.1, supurge=supurge, gen=.55)
        with o.yer(p[0], p[1], 0, math.degrees(math.atan2(d[1], d[0]))): [giydir(o, w, H, perde, gun) for w in win]
    if koyulan != len(kapilar): print("KAPI EKSIK", o.kod, koyulan, len(kapilar))


def esik(o, p, d, s, en, u):
    """Dış kapının taş eşiği: döşeme duvarın dışına kadar sürer, önünde basılacak dikey yüz olur (yoksa oyuncu kenarda takılır)."""
    with o.yer(p[0], p[1], 0, math.degrees(math.atan2(d[1], d[0]))): o.kutu((s, u / 2 + .03, -.16), (en, u + .08, .32), "bdb6a6", "bmermer", True, yuz="YZ")
def kolon(o, x, y, H, r=.24):
    """Yuvarlak kolon; ara halkalar ışığın yalnız süpürgelik ve tavan dibinde ölçülmemesi için."""
    o.silindir(x, y, 0, .1, r + .015, "8a5c3a", n=20); z = [.1, .22, .9, 1.7, H - .25, H]; [o.silindir(x, y, a, b, r, DUV, n=20, ust=False) for a, b in zip(z, z[1:])]; o.kutukati((x, y, H / 2), (2 * r * .9, 2 * r * .9, H))
def kutuoda(o, W, L, H, kapilar, pencere_, perde, der):
    """Kendi ekseninde dikdörtgen oda: kapı duvarı y = 0, pencere duvarı y = L. kapilar: (x, en, pervaz, desen); pencere_: (x, en, z0, z1)."""
    yer = lambda kat, p, q, H_: [[x + W / 2 - e / 2, x + W / 2 + e / 2, z0, z1, der, "dortlu" if e > 1 else "izgara"] for x, e, z0, z1 in pencere_] if p[1] == q[1] == L else []
    duvarlar(o, 0, [(-W / 2, 0), (-W / 2, L), (W / 2, L), (W / 2, 0)], H, [dict(x=x, y=0, a=0, en=e, boy=2.12, pervaz=pv, pdesen=ds) for x, e, pv, ds in kapilar], perde=perde, yer=yer); o.zemin(-W / 2, 0, W / 2, L, MOZ, "mozaik", gen=.6); o.tavan(-W / 2, 0, W / 2, L, H, gen=.8)
def lsekli(o, kod):
    """Güneybatı köşesindeki L odası (110, 210)."""
    q = next(k for k in P.ODA if k["kod"] == kod); x, y, _, en = q["kapi"]; duvarlar(o, q["kat"], q["poly"], 3.1, [dict(x=x, y=y, a=90, en=en, boy=2.12)], perde="dikey")
    for r in ((.25, .25, 7.6, 5.6), (.25, 5.6, 5.6, 7.6)): o.zemin(*r, MOZ, "mozaik", gen=.6); o.tavan(*r, 3.1, gen=.8)
    [floresan(o, a, b, 3.1, 0, 46) for a, b in ((1.9, 1.8), (5.2, 1.8), (1.9, 4.6), (5.2, 4.6), (2.9, 6.9))]


# ================================================================ ışık, iklim
def floresan(o, x, y, z, don=0, guc=45, boy=1.3):
    with o.yer(x, y, z, don): o.kutu((0, 0, -.025), (boy, .17, .05), "f4f4f1", gen=2, yuz="xXyYz"); [o.kutu((0, a * .042, -.066), (boy - .08, .03, .03), (1, .985, .95), "isik", isik=1.7, gen=2, yuz="yYz") for a in (-1, 1)]; o.lamba(0, 0, -.1, guc, (1, .97, .91), .16, "AREA", (0, 0, -1), boy)
def klima(o, x, y, z, don):
    with o.yer(x, y, z, don): o.kutu((.11, 0, 0), (.22, .86, .29), "f3f3f0"); o.kutu((.222, 0, -.09), (.006, .78, .06), "c9ccce", yuz="XzZ"); o.kutu((.222, .3, .06), (.004, .1, .03), "8fb8a0", yuz="X")
def vantilator(o, x, y, H): o.boru((x, y, H), (x, y, H - .35), .015, "f1f1ee", n=5); o.silindir(x, y, H - .45, H - .35, .11, "f1f1ee", n=12, alt=True); [o.yuz([(x + math.cos(a + s) * r, y + math.sin(a + s) * r, H - .4) for r, s in ((.1, -.4), (.62, -.1), (.62, .1), (.1, .4))][::t], "e9e6dd") for a in (0, 2.094, 4.189) for t in (1, -1)]
def projektor(o, x, y, H, don=0):
    with o.yer(x, y, H, don): o.boru((0, 0, 0), (0, 0, -.3), .02, "8d9298", n=6); o.kutu((0, 0, -.36), (.32, .4, .12), "e9e9e6"); o.silindir(0, 0, 0, 0, 0, "siyah") if False else None; o.kutu((-.165, .1, -.36), (.02, .08, .08), "2b2d32")
def saat_(o, x, y, z, don):
    with o.yer(x, y, z, don, 90): o.silindir(0, 0, .0, .03, .16, "2b2d32", n=18); o.silindir(0, 0, .03, .032, .145, "f6f5f1", n=18); o.kutu((-.045, 0, .036), (.09, .012, .004), "141417"); o.kutu((0, .035, .036), (.012, .07, .004), "141417")


# ================================================================ sandalye, masa, bilgisayar
def iskemle(o, x, y, don=0, renk="eceae4", ayak="8d9298", minder=None):
    o.sandalye(x, y, don, renk, ayak, minder)
    with o.yer(x, y, 0, don): o.otur.append((o.y[-1].copy(), (0, 0, .5), (.5, .5, .5), 0))
def doner_mavi(o, x, y, don): o.doner(x, y, don, "1b1b1e", MAVI)
def koltuk3(o, x, y, en, don, renk):
    o.koltuk(x, y, en, don, renk, "duz", .8)
    with o.yer(x, y, 0, don): n = max(1, round(en / .7)); [o.otur.append((o.y[-1].copy(), (.06, -en / 2 + en * (i + .5) / n, .47), (.5, .5, .5), 0)) for i in range(n)]
def alcakmasa(o, x, y, don=0, en=.9):
    with o.yer(x, y, 0, don): o.kutu((0, 0, .4), (.5, en, .035), MESE, "ahsap"); [o.kutu((a * .2, b * (en / 2 - .06), .19), (.04, .04, .38), "3a3c42", yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]; o.kutukati((0, 0, .35), (.5, en, .7)); o.kutu((.05, .1, .425), (.2, .28, .015), "b5352c")
def ekranyuzu(o, x, y0, y1, z0, z1, i):
    """-x'e bakan açık monitör: masaüstü ya da renkli kod satırları."""
    q = lambda a, b, c, e, r, g, dx: o.yuz([(x - dx, b, c), (x - dx, a, c), (x - dx, a, e), (x - dx, b, e)], r, "isik", None, g); H, W = z1 - z0, y1 - y0
    if i % 5 == 4: q(y0, y1, z0, z1, "16181c", .35, 0); return
    if i % 3 == 0: q(y0, y1, z0, z1, "2563b8", .75, 0); q(y0 + W * .1, y0 + W * .55, z0 + H * .3, z0 + H * .85, "e9edf2", .8, .001); q(y0, y1, z0, z0 + H * .08, "101a30", .6, .001); return
    q(y0, y1, z0, z1, "1b1f29", .6, 0); [q(y1 - W * (.08 + g) - W * w_, y1 - W * (.08 + g), z1 - H * (.16 + .12 * j), z1 - H * (.11 + .12 * j), r, .9, .001) for j, (g, w_, r) in enumerate(((0, .45, "d9a24a"), (.08, .55, "7fb7e6"), (.16, .4, "8fce8a"), (.16, .3, "d6d6d2"), (.08, .5, "c58ad6"), (0, .2, "d9a24a")))]
def pc(o, x, y, z, don, i=0, kasa=True, imac=False):
    """don: oturanın baktığı yön; (x, y) masada ekranın ayağı."""
    with o.yer(x, y, 0, don):
        g = "d9dbde" if imac else "1b1c20"; o.kutu((.05, 0, z + .008), (.17, .22, .016), g); o.kutu((.09, 0, z + .1), (.025, .06, .2), g); o.kutu((.06, 0, z + .31), (.03, .53, .32), g, yuz="xXyYzZ", gen=2); ekranyuzu(o, .0445, -.25, .25, z + (.2 if imac else .165), z + .455, i)
        o.kutu((-.26, 0, z + .011), (.15, .42, .022), "e4e5e6" if imac else "2a2c30", gen=2); o.kutu((-.26, -.29, z + .012), (.1, .06, .024), "e4e5e6" if imac else "2a2c30", gen=2)
        if kasa: o.kutu((.06, .38, z + .2), (.4, .17, .4), "e7e8e9", gen=2); o.kutu((-.142, .38, z + .3), (.005, .12, .1), "9a9da1", yuz="x", gen=2)
def labmasa(o, x, y, L, don, n, i0=0, imac=False):
    """Uzun açık meşe masa, siyah metal ayaklar, arkada beyaz kablo kanalı, n bilgisayar ve mavi döner sandalyeler."""
    with o.yer(x, y, 0, don):
        r = "eceae6" if imac else MESE; o.kutu((0, 0, .735), (.72, L, .035), r, "duz" if imac else "ahsap"); k = max(2, round(L / 1.9) + 1); [o.kutu((a * .3, -L / 2 + .06 + (L - .12) * j / (k - 1), .36), (.045, .045, .72), "1d1e22", yuz="xXyY") for a in (-1, 1) for j in range(k)]; o.kutu((.28, 0, .5), (.02, L - .1, .32), r, "duz" if imac else "ahsap", yuz="xX"); o.kutu((.33, 0, .79), (.05, L, .08), "f0f0ee", yuz="xXyYZ"); o.kutukati((0, 0, .38), (.72, L, .76))
        for j in range(n): yy = -L / 2 + L * (j + .5) / n; pc(o, .12, yy - .08, .753, 0, i0 + j, not imac, imac); a = (i0 + j) * 37 % 30 - 15; o.doner(-.62, yy - .06, a, "1b1b1e", MAVI)
def dizustu(o, x, y, z, don, i):
    with o.yer(x, y, 0, don): r = ("3a3c42", "b9bcc0", "1b1b1e")[i % 3]; o.kutu((0, 0, z + .009), (.23, .33, .018), r, gen=2); o.yuz([(.115, .165, z + .02), (.115, -.165, z + .02), (.18, -.165, z + .235), (.18, .165, z + .235)][::1], ("2563b8", "1f2a3a", "e4e8ec")[i % 3], "isik", None, .8); o.yuz([(.118, -.165, z + .02), (.118, .165, z + .02), (.185, .165, z + .235), (.185, -.165, z + .235)], r)
def sira(o, x, y, don, i=0):
    """İki kişilik derslik sırası (gri laminat, gri demir ayak) ve iki beyaz sandalye; oturan don yönüne bakar."""
    with o.yer(x, y, 0, don):
        o.kutu((0, 0, .735), (.5, 1.18, .03), "d6d4cc", gen=.8); o.kutu((.22, 0, .53), (.018, 1.12, .34), "d6d4cc", yuz="xX", gen=1.2); [o.kutu((a, b * .54, .36), (.035, .035, .72), "83888e", yuz="xXyY", gen=2) for a in (-.2, .2) for b in (-1, 1)]; [o.kutu((0, b * .54, .03), (.5, .035, .035), "83888e", yuz="xXyYZ", gen=2) for b in (-1, 1)]; o.kutukati((0, 0, .38), (.5, 1.18, .76))
        [iskemle(o, -.46 - .03 * ((i + j) % 3), b * .29, (i * 13 + j * 29) % 16 - 8) for j, b in enumerate((-1, 1))]
        if i % 4 == 1: o.kutu((-.05, -.25, .755), (.21, .28, .012), "f6f4ee", gen=2); o.kutu((-.02, .3, .765), (.17, .24, .03), ("b5352c", "26424f", "e0a83c")[i % 3], gen=2)
def calisma(o, x, y, L, der, don, govde, i=0):
    """Ofis masası: ekran, kâğıtlar, çekmece. don: oturanın baktığı yön."""
    with o.yer(x, y, 0, don):
        o.kutu((0, 0, .735), (der, L, .035), govde, "ahsap" if govde != "d9d6cc" else "duz"); [o.kutu((0, a * (L / 2 - .02), .36), (der - .06, .035, .72), govde, "ahsap" if govde != "d9d6cc" else "duz", gen=1) for a in (-1, 1)]; o.kutu((der / 2 - .05, 0, .47), (.02, L - .06, .48), govde, "ahsap" if govde != "d9d6cc" else "duz", yuz="xX", gen=1); o.kutukati((0, 0, .38), (der, L, .76))
        o.kutu((-.02, L / 2 - .24, .4), (der - .12, .4, .6), "c9ccd0", gen=1); [o.kutu((-der / 2 + .035, L / 2 - .24, .2 + .2 * j), (.01, .36, .18), "e4e5e6", yuz="xyYzZ", gen=2) for j in range(3)]
        pc(o, der / 2 - .24, .05, .753, 0, i, False); o.kutu((-.1, -L / 2 + .25, .76), (.3, .22, .02 + .012 * (i % 4)), "f6f4ee", gen=2); o.kutu((.12, -L / 2 + .22, .775), (.24, .18, .045), ("b5352c", "26424f", "2f5d50", "e0a83c")[i % 4], gen=2); o.silindir(.05, L / 2 - .2, .753, .85, .036, ("f1efe9", "2563b8", "b5352c")[i % 3], n=9); o.kutu((.18, L / 2 - .45, .78), (.12, .2, .06), "2a2c30", gen=2) if i % 2 else None


# ================================================================ dolap, raf, tahta
def kitaplar(o, x, y, z, L, don, i):
    with o.yer(x, y, z, don):
        yb = -L / 2
        while yb < L / 2 - .1: en = o.r.uniform(.1, .3); h = o.r.uniform(.2, .29); o.kutu((0, yb + en / 2, h / 2), (.18, en - .01, h), o.r.choice(("kirmizi", "mavi", "sari", "beyaz", "yesil", "lacivert", "krem", "siyah")), "kitap", yuz="XxyYZ", gen=2); yb += en + (.12 if o.r.random() < .25 else 0)
def kitaplik(o, x, y, L, h, don, renk): o.raf(x, y, L, h, .32, don, 5, renk, "kitap")
def camlikitaplik(o, x, y, L, don):
    """Altı kapaklı, üstü camlı ahşap kitap dolabı."""
    with o.yer(x, y, 0, don):
        o.raf(0, 0, L, 2.15, .34, 0, 5, "a8743f", "kitap"); n = max(2, round(L / .55)); [o.kutu((.18, -L / 2 + L * j / n, 1.45), (.03, .05, 1.4), "8a5a30", "ahsap", gen=2) for j in range(n + 1)]; [o.kutu((.18, 0, z), (.03, L, .05), "8a5a30", "ahsap", gen=2) for z in (.76, 2.13)]
        [o.kutu((.18, -L / 2 + L * (j + .5) / n, .41), (.025, L / n - .02, .66), "b98048", "ahsap", gen=1) or o.kutu((.2, -L / 2 + L * (j + .5) / n + (.16 if j % 2 == 0 else -.16), .5), (.02, .02, .1), "c79a45", "metal", gen=2) for j in range(n)]
def dosyadolabi(o, x, y, don, renk="8e9299"):
    with o.yer(x, y, 0, don): o.kutu((0, 0, .66), (.5, .46, 1.32), renk, kati=True); [o.kutu((.253, 0, .18 + .32 * j), (.012, .42, .3), "a7abb1", yuz="XyYzZ", gen=2) or o.kutu((.27, 0, .26 + .32 * j), (.02, .12, .02), "3a3c42", gen=2) for j in range(4)]
def dolapcik(o, x, y, L, don):
    with o.yer(x, y, 0, don): o.kutu((0, 0, .43), (.42, L, .86), MESE, "ahsap", True); n = max(2, round(L / .5)); [o.kutu((.213, -L / 2 + L * (j + .5) / n, .42), (.012, L / n - .015, .78), "dcb680", "ahsap", yuz="XyYzZ", gen=1) for j in range(n)]; o.kutu((0, -.2, .9), (.24, .32, .08), "2a2c30"); [o.silindir(.02, .15 + .1 * j, .86, .95, .035, "f1efe9", n=9) for j in range(3)]
def metalraf(o, x, y, L, don, i=0): 
    """Açık metal raf: kutular, klavyeler, eski kasalar."""
    if L < .1: return
    with o.yer(x, y, 0, don):
        [o.kutu((a * .2, b * (L / 2 - .02), 1.0), (.03, .03, 2.0), "6f747b", yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]; o.kutukati((0, 0, 1.0), (.44, L, 2.0))
        for j in range(5):
            z = .12 + .45 * j; o.kutu((0, 0, z), (.44, L, .025), "8d9298", "metal"); yb = -L / 2 + .08
            while j < 4 and yb < L / 2 - .3: en = o.r.uniform(.2, .5); h = o.r.uniform(.14, .36); o.kutu((o.r.uniform(-.04, .04), yb + en / 2, z + .013 + h / 2), (.34, en - .03, h), o.r.choice(("b98a5a", "c79a68", "e7e8e9", "2a2c30", "4c4f55", "2f5f9e")), gen=1); yb += en + .03
YAZI = [None, [("Gündem", .1), ("1. Ders programı", .07), ("2. Lab bakımı", .07), ("3. Bitirme projeleri", .07)], [("O(n log n) < O(n²)", .1), ("T(n) = 2T(n/2) + n", .1)], [("deadline: cuma!", .1), ("rapor + demo", .08)], [("ABET 2026", .11), ("PÇ1  PÇ2  PÇ3", .08)],
        [("for (int i = 0; i < n; i++)", .1), ("    toplam += dizi[i];", .1), ("return toplam;", .1)], [("SELECT ad, not", .1), ("FROM ogrenci", .1), ("WHERE not > 85;", .1)], [("F = A·B + A'·C", .13), ("Karnaugh: 4 değişken", .09)], [("Sprint 3", .12), ("yapılacak / yapılıyor / bitti", .08)], [("y = f(w·x + b)", .13), ("kayıp = 0.031", .1)]]
def beyaztahta(o, x, y, z, en, b, don, konu=None):
    with o.yer(x, y, z, don):
        o.kutu((.012, 0, 0), (.024, en, b), "3a4a86", yuz="XyYzZ"); o.duzlem((.026, -en / 2 + .03, -b / 2 + .03), (0, en - .06, 0), (0, 0, b - .06), "f7f8f8", gen=.6); o.kutu((.05, 0, -b / 2 - .01), (.08, en * .6, .02), "c3c7cb"); [o.kutu((.05, -.2 + .12 * j, -b / 2 + .012), (.025, .09, .02), c, gen=2) for j, c in enumerate(("1b2a52", "b5352c", "1b1b1e"))]
        for j, (t, h) in enumerate(YAZI[konu % len(YAZI)] or [] if konu else []): o.yazi(t, .029, -en / 2 + .15, b / 2 - .2 - .19 * j, h, ("1b2a86", "b5352c", "1b1b1e")[j % 3], kalin=.001, orta=False, coz=1, font=font("segoepr.ttf"))


def onduvar(o, X, Y, don, en, H, perde=None, kursu=None, konu=1):
    """Dersliğin ön duvarı: beyaz tahta, inik perde, projektör, öğretmen masası ve kürsü. X duvarın yüzü, Y tahtanın ortası; yüz +x. perde: (en, y); kursu: (x, y)."""
    if en > .1: beyaztahta(o, X + .002, Y, 1.6, en, 1.25, 0, konu)
    if perde:
        w, y = perde; h = w * .72; zt = min(H - .12, 2.72); o.kutu((X + .08, y, zt + .04), (.09, w + .2, .09), "eceae4"); q = [(X + .075, y - w / 2, zt - h), (X + .075, y + w / 2, zt - h), (X + .075, y + w / 2, zt), (X + .075, y - w / 2, zt)]; o.yuz(q, "26282c"); q = [(X + .078, y - w / 2 + .05, zt - h + .05), (X + .078, y + w / 2 - .05, zt - h + .05), (X + .078, y + w / 2 - .05, zt - .02), (X + .078, y - w / 2 + .05, zt - .02)]; o.yuz(q, "f4f6f8", "isik", None, .78)
        o.yuz([(X + .08, y - w * .42, zt - h * .3), (X + .08, y + w * .42, zt - h * .3), (X + .08, y + w * .42, zt - h * .14), (X + .08, y - w * .42, zt - h * .14)], "24407a", "isik", None, .7); [o.yuz([(X + .08, y - w * .4, zt - h * c), (X + .08, y - w * .4 + w * u, zt - h * c), (X + .08, y - w * .4 + w * u, zt - h * (c - .035)), (X + .08, y - w * .4, zt - h * (c - .035))], "6a7280", "isik", None, .7) for c, u in ((.42, .6), (.52, .7), (.62, .5), (.72, .64))]; projektor(o, X + 3.0, y, H, 0); o.lamba(X + .5, y, zt - h / 2, 14, (.85, .92, 1), h, "AREA", (1, 0, 0), w)
    if kursu:
        x, y = kursu; o.kutu((x, y, .74), (.7, 1.45, .04), "a8743f", "ahsap"); o.kutu((x + .28, y, .4), (.03, 1.4, .66), "a8743f", "ahsap"); [o.kutu((x, y + a * .7, .37), (.62, .03, .72), "a8743f", "ahsap") for a in (-1, 1)]; o.kutukati((x, y, .38), (.7, 1.45, .76)); pc(o, x + .12, y + .3, .76, 0, 0, False); o.doner(x - .7, y + .1, 8, "1b1b1e")
        with o.yer(x + .05, y - 1.25, 0, 0): o.kutu((0, 0, .52), (.42, .56, 1.04), "8a5a30", "ahsap", True); o.kutu((-.03, 0, 1.08), (.5, .62, .05), "8a5a30", "ahsap"); o.boru((.1, .12, 1.1), (.0, .12, 1.4), .008, "1b1b1e", n=5)


# ================================================================ laboratuvar gereçleri
def osiloskop(o, x, y, z, don):
    with o.yer(x, y, 0, don): o.kutu((.05, 0, z + .1), (.2, .36, .2), "d9dbd8", gen=2); o.yuz([(-.052, .02, z + .05), (-.052, -.15, z + .05), (-.052, -.15, z + .17), (-.052, .02, z + .17)], "0f2a22", "isik", None, .7); [o.yuz([(-.054, .01 - .04 * j, z + .1 + .03 * (j % 2)), (-.054, .01 - .04 * (j + 1), z + .1 + .03 * ((j + 1) % 2)), (-.054, .01 - .04 * (j + 1), z + .106 + .03 * ((j + 1) % 2)), (-.054, .01 - .04 * j, z + .106 + .03 * (j % 2))], "f0e060", "isik", None, 1.2) for j in range(4)]; [o.kutu((-.055, .07 + .035 * (j % 3), z + .06 + .05 * (j // 3)), (.012, .02, .02), "4c4f55", gen=2) for j in range(6)]
def deneymasa(o, x, y, L, don, i):
    with o.yer(x, y, 0, don):
        o.kutu((0, 0, .8), (.75, L, .045), MESE, "ahsap"); [o.kutu((0, a * (L / 2 - .05), .39), (.66, .06, .78), "b98a54", "ahsap", gen=1) for a in (-1, 0, 1)]; o.kutu((.3, 0, .5), (.03, L - .1, .5), "b98a54", "ahsap", yuz="xX"); o.kutu((.3, 0, 1.14), (.22, L, .03), MESE, "ahsap"); [o.kutu((.3, a * (L / 2 - .04), .98), (.2, .03, .3), MESE, "ahsap", gen=2) for a in (-1, 0, 1)]; o.kutukati((0, 0, .42), (.75, L, .84))
        for j in range(3):
            yy = -L / 2 + L * (j + .5) / 3; osiloskop(o, .26, yy + .2, .823, 0); o.kutu((.3, yy - .28, .91), (.2, .24, .17), "3a3c42", gen=2); o.kutu((.195, yy - .28, .94), (.005, .16, .05), (1, .25, .15), "isik", isik=.9, yuz="x", gen=2); o.kutu((-.08, yy, .835), (.26, .38, .025), "f3f2ea", gen=2); [o.kutu((-.08 + .05 * (k % 3), yy - .12 + .06 * k, .852), (.05, .02, .012), c, gen=3) for k, c in enumerate(("1b1b1e", "b5352c", "1b1b1e", "2563b8", "2f6e45"))]
            o.kutu((.3, yy, 1.22), (.16, .3, .13), ("2f5f9e", "e0a83c", "8e9299")[(i + j) % 3], gen=2)
            with o.yer(-.62, yy, 0, 0): o.silindir(0, 0, .58, .64, .17, MAVI, n=12, alt=True); o.boru((0, 0, .08), (0, 0, .58), .022, "9a9da1", "metal", 6); [o.boru((0, 0, .1), (.2 * math.cos(a), .2 * math.sin(a), .02), .014, "9a9da1", "metal", 4) for a in (.3, 1.87, 3.44, 5.01)]; o.otur.append((o.y[-1].copy(), (0, 0, .62), (.5, .5, .5), 0))
def tezgah(o, x, y, L, don, i):
    """Açık kasa tamir tezgâhı (yüzü +x)."""
    with o.yer(x, y, 0, don):
        o.kutu((0, 0, .86), (.65, L, .05), "8a5a30", "ahsap"); [o.kutu((a * .27, b * (L / 2 - .05), .42), (.05, .05, .84), "4c4f55", yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]; o.kutukati((0, 0, .44), (.65, L, .88)); o.kutu((0, -.45, .97), (.42, .44, .18), "9a9da1", "metal", yuz="xXyY"); o.kutu((0, -.45, .9), (.4, .42, .02), "2f6e45", yuz="Z"); [o.kutu((-.08 + .1 * j, -.5, .94), (.05, .12, .05), c, gen=3) for j, c in enumerate(("1b1b1e", "c3c7cb", "2563b8"))]; pc(o, -.12, .45, .885, 180, i, False)
        o.kutu((-.31, 0, 1.55), (.03, L, .8), "c9b48f"); [o.kutu((-.285, -L / 2 + .2 + .22 * j, 1.55 + .12 * (j % 3)), (.02, .04, .2), ("b5352c", "e0a83c", "1b1b1e")[j % 3], gen=3) for j in range(7)]
def sunucu(o, x, y, don, i):
    with o.yer(x, y, 0, don): o.kutu((0, 0, 1.0), (.8, .68, 2.0), "1d1e22", kati=True); [o.kutu((.403, 0, .25 + .17 * j), (.01, .58, .13), ("3a3c42", "2a2c30", "4c4f55")[(i + j) % 3], yuz="XyYzZ", gen=2) for j in range(10)]; [o.kutu((.41, -.24 + .07 * ((i * 3 + j * 5) % 7), .25 + .17 * (j % 10)), (.004, .015, .015), ((.2, 1, .3), (.2, .6, 1), (1, .6, .1))[(i + j) % 3], "isik", isik=2.0, yuz="X", gen=3) for j in range(18)]
def robot(o, x, y, z, i): o.kutu((x, y, z + .07), (.3, .2, .06), ("e0a83c", "2f5f9e", "b5352c")[i % 3], gen=2); [o.silindir(x + a * .11, y + b * .12 - .012, z, z + .001, .001, "siyah") if False else o.kutu((x + a * .1, y + b * .12, z + .045), (.09, .03, .09), "1b1b1e", gen=2) for a in (-1, 1) for b in (-1, 1)]; o.boru((x, y, z + .1), (x, y, z + .24), .012, "c3c7cb", "metal", 5); o.kutu((x + .03, y, z + .26), (.05, .12, .05), "2a2c30", gen=2)
def yazici3b(o, x, y, don):
    with o.yer(x, y, 0, don): dolapcik(o, 0, 0, .9, 0) if False else o.kutu((0, 0, .42), (.6, .9, .84), MESE, "ahsap", True); [o.kutu((a * .2, b * .2, 1.08), (.03, .03, .48), "1d1e22", yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]; [o.kutu((0, 0, z), (.44, .44, .03), "1d1e22") for z in (.86, 1.32)]; o.kutu((0, 0, 1.15), (.03, .4, .03), "c3c7cb", "metal"); o.silindir(0, 0, .88, .98, .06, "d9702a", n=10, r2=.03)
def bayraklar(o, x, y):
    """Yerde duran iki makam bayrağı (kapalı dökümlü): kırmızı ve beyaz."""
    for dy, c, k in ((-.16, "c4201c", "f1efe9"), (.16, "f1efe9", "c4201c")):
        o.silindir(x, y + dy, 0, .04, .14, "c79a45", "metal", 12); o.boru((x, y + dy, 0), (x, y + dy, 2.2), .014, "c79a45", "metal", 6); o.silindir(x, y + dy, 2.2, 2.27, .02, "c79a45", "metal", 6, .003); o.silindir(x + .05, y + dy, .75, 2.1, .13, c, n=9, r2=.05); o.kutu((x + .15, y + dy, 1.55), (.012, .05, .5), k, gen=2)


# ================================================================ ortak alan
def bank(o, x, y, don, L=1.8):
    """Koridor bankı: siyah demir ayak, meşe oturak; sırtı duvara."""
    with o.yer(x, y, 0, don): o.kutu((0, 0, .44), (.42, L, .045), MESE, "ahsap"); o.kutu((-.19, 0, .74), (.03, L, .3), MESE, "ahsap"); [o.kutu((0, a * (L / 2 - .15), .21), (.38, .04, .42), "1d1e22", gen=2) or o.kutu((-.2, a * (L / 2 - .15), .6), (.03, .04, .5), "1d1e22", gen=2) for a in (-1, 1)]; o.kutukati((0, 0, .24), (.42, L, .48)); n = max(1, round(L / .62)); [o.otur.append((o.y[-1].copy(), (.02, -L / 2 + L * (j + .5) / n, .47), (.5, .5, .5), 0)) for j in range(n)]
def otomat(o, x, y, don, renk, ad):
    with o.yer(x, y, 0, don): o.dolap(0, 0, .9, 1.85, 0, renk, .75); o.yazi(ad, .4, 0, 1.72, .1, "f4f4f2", .9, .002, coz=1)
def saksili(o, x, y, h=1.3, s="7a4a30", tur="palmiye"): o.bitki(x, y, 0, h, s, tur)
def korkuluk(o, a, b, engel=True, dik=None):
    """Ana merdivenin korkuluğu (eş binanın fotoğrafları): koyu demir dikme, iki geniş meşe bant, koyu kırmızı ahşap küpeşte. a, b: basamak kotunda (x, y, z)."""
    A, B = Vector(a), Vector(b); L = (B - A).length; n = max(1, round(L / 1.15)); q = lambda t, z: tuple(A.lerp(B, t) + Vector((0, 0, z)))
    [o.boru(q(i / n, 0), q(i / n, .95), .019, "23262b", n=6) for i in range(n + 1)]; o.boru(q(0, .97), q(1, .97), .036, "74301c", "ahsap", 8); u = (B - A).normalized(); y = Vector((-u.y, u.x, 0)).normalized() * .012
    for z in (.27, .6):
        c = [A + Vector((0, 0, z)), B + Vector((0, 0, z)), B + Vector((0, 0, z + .13)), A + Vector((0, 0, z + .13))]; o.yuz([tuple(p - y) for p in c], "b9824a", "ahsap"); o.yuz([tuple(p + y) for p in c[::-1]], "b9824a", "ahsap"); o.yuz([tuple(c[3] - y), tuple(c[2] - y), tuple(c[2] + y), tuple(c[3] + y)], "b9824a", "ahsap")
    if engel: m = (A + B) / 2; yaw = math.atan2(u.y, u.x); e = math.asin(u.z); o.kati.append((o.y[-1] @ Matrix.Translation(tuple(m + Vector((0, 0, .5)))) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(-e, 4, "Y"), (0, 0, 0), (L, .06, 1.0)))
def levha(o, x, y, z, don, kod, tr, en, buyuk=False):
    """Kapı levhası: gümüş yan raylar, üstte altın sarısı şeritte oda kodu, lacivert gövdede Türkçe ve İngilizce ad (CMPE 236'nın fotoğrafı)."""
    w, h = (.46, .3) if buyuk else (.32, .2); k = w / .46
    with o.yer(x, y, z, don):
        o.kutu((.007, 0, 0), (.014, w, h), LACI, yuz="XyYzZ", gen=2); o.kutu((.0085, 0, h / 2 - h * .15), (.015, w, h * .3), "d8b04a", yuz="XyYzZ", gen=2); [o.kutu((.01, a * w / 2, 0), (.02, .014, h + .02), "c3c7cb", "metal", yuz="xXyYzZ", gen=2) for a in (-1, 1)]
        o.yazi(kod, .0165, 0, h / 2 - h * .15, .052 * k, "1b2340", kalin=.0005, coz=1); sg = lambda t, b: min(b, w * .92 / max(1, len(t)) * 1.28); o.yazi(tr, .0145, 0, h * .03, sg(tr, .043 * k), "f4f4f2", kalin=.0005, coz=1); en and o.yazi(en, .0145, 0, -h * .27, sg(en, .034 * k), "cdd6e6", kalin=.0005, coz=1)
def kapalikapi(o, x, y, don, ad, z=1.62):
    """Açılmayan servis kapısı."""
    with o.yer(x, y, 0, don): [o.kutu(c, b, CEVIZ, "ahsap", yuz="XyYzZ", gen=2) for c, b in (((.015, -.5, 1.07), (.03, .07, 2.14)), ((.015, .5, 1.07), (.03, .07, 2.14)), ((.015, 0, 2.14), (.03, 1.07, .07)))]; o.kutu((.012, 0, 1.05), (.024, .93, 2.1), "8a5230", "ahsap", yuz="X", gen=.7); o.boru((.03, .36, 1.02), (.075, .36, 1.02), .011, "c3c7cb", "metal", 5); o.boru((.075, .36, 1.02), (.075, .25, 1.02), .01, "c3c7cb", "metal", 5); o.kutu((.03, 0, z), (.012, .34, .1), LACI, yuz="XyYzZ", gen=2); o.yazi(ad, .037, 0, z, .04, "f4f4f2", kalin=.0005, coz=1); o.kutukati((.0, 0, 1.05), (.05, 1.0, 2.1))
