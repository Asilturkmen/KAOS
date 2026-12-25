"""E93 kabini: torpido, kadranlar, iDrive ekranı, orta konsol, direksiyon, koltuklar, kapı döşemeleri. Sürücü solda (x < 0)."""
from cekirdek import *
import govde as K
EGIM = 65; SX = -.37; OX = .02   # direksiyon eğimi, sürücü ve orta konsol ekseni
X, Y, Z = np.eye(3)
KAD_UST = np.array([0, .156, .020]) / math.hypot(.156, .020)   # gösterge düzleminin yukarı yönü
HIZ, DEVIR = (SX - .083, .866, .4195), (SX + .083, .866, .4195)
NOKTA = dict(Direksiyon=(SX, .845, .16), Surucu=(SX, .47, -.33), Goz=(SX, 1.148, -.285), Hiz=HIZ, Devir=DEVIR, AynaIc=(0, 1.215, .175), AynaDisSol=(-.925, .985, .46), AynaDisSag=(.925, .985, .46), GorusEkran=(OX, .908, .36))

# torpido kesitleri (z, y): yolcu yanı, gösterge siperi, orta ekran siperi. Satır sayıları aynı, x boyunca karışır.
YOLCU = [(.700, .900), (.60, .912), (.50, .917), (.42, .912), (.365, .897), (.330, .869), (.318, .836), (.326, .829), (.321, .825), (.311, .776), (.317, .771), (.322, .764), (.310, .742), (.300, .680), (.305, .600), (.335, .520), (.42, .470), (.66, .43)]
SURUCU = [(.700, .900), (.60, .926), (.50, .957), (.42, .974), (.350, .975), (.326, .967), (.322, .958), (.342, .951), (.434, .947), (.414, .791), (.336, .785), (.322, .778), (.310, .746), (.300, .690), (.305, .610), (.335, .525), (.42, .470), (.66, .43)]
EKRAN = [(.700, .900), (.60, .924), (.50, .950), (.42, .969), (.352, .972), (.331, .966), (.328, .959), (.336, .956), (.373, .953), (.353, .864), (.325, .858), (.317, .850), (.308, .835), (.300, .700), (.305, .600), (.335, .520), (.42, .470), (.66, .43)]


def torpido(g):
    a = np.array([YOLCU, SURUCU, EKRAN]); xs = sorted(set(np.round(np.concatenate([np.linspace(-.735, .735, 36), SX + np.linspace(-.24, .24, 34), OX + np.linspace(-.17, .17, 24)]), 4))); G = []
    for x in xs:
        d = 1 - yum(abs(x - SX), .168, .212); e = 1 - yum(abs(x - OX), .118, .150); t = max(1 - yum(abs(x - SX), .16, .262), 1 - yum(abs(x - OX), .11, .20)); yan = yum(abs(x), .60, .735); r = a[0] * (1 - d - e) + a[1] * d + a[2] * e if d + e <= 1 else (a[1] * d + a[2] * e) / (d + e)
        for i in range(1, 6): r[i] = r[i] * (1 - t) + (a[1][i] if x < -.16 else a[2][i]) * t if t > max(d, e) else r[i]
        u = min(1, abs(x - SX) / .168); r[2:7, 1] -= .010 * u * u * d; r[1:7, 1] -= .010 * yan; r[:, 0] += .035 * yan * (np.arange(18) > 3); G.append([(x, y, z) for z, y in r])
    G = np.array(G).transpose(1, 0, 2); m = ["Yumusak"] * 6 + ["Derz"] * 2 + ["Aluminyum"] + ["Derz"] * 2 + ["Yumusak"] * 6; bak = (0, 1.1, -.6)
    iki = [i for i, x in enumerate(xs) if .165 < x < .600]; bas, son = iki[0], iki[-1]; duz = ["Yumusak"] * 8 + ["Siyah"] + ["Yumusak"] * 8   # süs şeridi yalnız yolcu yanında
    for i0, i1, mm in ((0, bas + 1, duz), (bas, son + 1, m), (son, len(xs), duz)): izgara(G[:, i0:i1], mm, bak)
    for x0, x1 in ((.175, .70),):   # torpido gözü kapağı
        [boru([(x0, .735, .3085), (x1, .735, .3125), (x1, .575, .311), (x0, .575, .307), (x0, .735, .3085)], .0022, "Derz", n=5, ara=1)]; kutu(((x0 + x1) / 2, .716, .300), (.10, .018, .014), "KromKoyu", r=.005)
    g_ = np.array([(x, .9095, .690) for x in np.linspace(-.60, .60, 2)]); kutu((0, .9115, .655), (1.16, .006, .030), "Siyah", r=.002); [kutu((x, .915, .655), (.004, .003, .028), "Derz", r=0) for x in np.linspace(-.56, .56, 57)]   # buğu çözücü ızgarası
    boru([(x, .871 + .002, .3285) for x in np.linspace(.20, .70, 12)], .0011, "Dikis", n=4, ara=1)


def izgarali(c, en, boy, egim=0, dik=1):
    """Havalandırma: çerçeve, yatay kanatlar, ayar tekeri."""
    with yer(*c, rx=egim):
        kutu((0, 0, .012), (en, boy, .012), "Derz", r=.004); tup([(np.array([a * (en / 2), b * (boy / 2), -.001]), X * a * .7 + Y * b * .7, Z) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))], oval(.005, .006, .003), "Siyah")
        n = max(4, int(boy / .0105)); [kutu((0, -boy / 2 + boy * (i + .5) / n, .000), (en - .008, .0022, .013), "PlastikSiyah", r=.0008, rot=(-18, 0, 0)) for i in range(n)]; [kutu((x, 0, .008), (.0018, boy - .008, .008), "PlastikSiyah", r=0) for x in np.linspace(-en * .36, en * .36, 5)]; kutu((0, 0, -.004), (.016, .009, .010), "Aluminyum", r=.003)


def gosterge(T):
    n = -np.cross(X, KAD_UST); on = lambda c, d: np.array(c) + n * d
    for ad, c in (("hiz", HIZ), ("devir", DEVIR)):
        resim(T, ad, on(c, .0025), X, KAD_UST, .137, mat="Kadran"); q = [on(np.array(c) + X * .0712 * math.cos(a) + KAD_UST * .0712 * math.sin(a), .004) for a in np.linspace(0, math.tau, 41)]; boru(q[:-1], .0030, "Krom", n=6, ara=1, kapali=True)
    resim(T, "lcd", on((SX, .803, .4115), .003), X, KAD_UST, .058, mat="Kadran"); resim(T, "uyarilambasi", on((SX, .934, .428), .003), X, KAD_UST, .080, mat="Kadran")
    u = np.array([0, .091, .020]); u /= np.linalg.norm(u); n = -np.cross(X, u); c = np.array([OX, .9085, .3628]); resim(T, "ekran", c + n * .003, X, u, .196, .0815, mat="Kadran"); boru([c + n * .0025 + X * a + u * b for a, b in ((-.100, -.043), (-.100, .043), (.100, .043), (.100, -.043), (-.100, -.043))], .0022, "SiyahParlak", n=6, ara=1)


KONSOL = [(.322, .852), (.312, .846), (.303, .775), (.293, .695), (.284, .620), (.276, .575), (.262, .545), (.225, .523), (.10, .512), (-.10, .508), (-.24, .506), (-.40, .500), (-.62, .490), (-.655, .470), (-.665, .25)]


def konsol(T):
    H = []
    for i, (z, y) in enumerate(KONSOL):
        a, b = np.array(KONSOL[max(0, i - 1)]), np.array(KONSOL[min(len(KONSOL) - 1, i + 1)]); t = (b - a) / np.linalg.norm(b - a); n = np.array([0, -t[0], t[1]]); n = -n if n @ (0, .7, -.7) < 0 else n; w = kar(.130, .112, yum(-z, -.30, -.1)); c = np.array([OX, y, z])
        H.append([c + X * u * w - n * d for u, d in ((-1.02, .30), (-1, .014), (-.985, .004), (-.93, 0), (0, -.001), (.93, 0), (.985, .004), (1, .014), (1.02, .30))])
    izgara(H, ["Yumusak"] * 14, (OX, 1.4, -.6)); u = np.array([0, .846 - .620, .312 - .284]); u /= np.linalg.norm(u); n = -np.cross(X, u); p = lambda y, x=0, d=0: np.array([OX + x, y, kar(.284, .312, (y - .620) / .226)]) + n * d
    ac = math.degrees(math.atan2(u[2], u[1])); [izgarali(p(.812, x, .001), .108, .052, ac) for x in (-.058, .058)]
    with yer(): kutu(p(.7375, 0, .001), (.226, .076, .010), "Siyah", r=.003, rot=(ac, 0, 0)); kutu(p(.6605, 0, .001), (.226, .064, .010), "Siyah", r=.003, rot=(ac, 0, 0)); kutu(p(.6975, 0, .003), (.232, .0035, .006), "Aluminyum", r=.001, rot=(ac, 0, 0)); kutu(p(.779, 0, .003), (.232, .0035, .006), "Aluminyum", r=.001, rot=(ac, 0, 0))
    resim(T, "radyo", p(.7375, 0, .0067), X, u, .220, .0695, mat="Kadran"); resim(T, "klima", p(.6605, 0, .0067), X, u, .220, .0590, mat="Kadran")
    dug = lambda c, r, b, m="Aluminyum": torna([(r, 0), (r, b * .8), (r * .92, b), (0, b)], m, c=c, n=22, rot=(-90 + ac, 0, 0)); dug(p(.7345, -.0785, .006), .0145, .013); [dug(p(.6605, x, .006), .0165, .013, "Dugme") for x in (-.0715, .0715)]; [dug(p(.6605, x, .018), .0135, .002, "Aluminyum") for x in (-.0715, .0715)]
    kutu(p(.603, 0, .002), (.222, .040, .010), "Siyah", r=.004, rot=(ac, 0, 0)); kutu(p(.6175, 0, .006), (.060, .006, .008), "Aluminyum", r=.002, rot=(ac, 0, 0)); resim(T, "konsol", (OX, .5305, .2285), X, (0, .022, .037), .12, .034, mat="Kadran")
    # vites, iDrive düğmesi, el freni
    kutu((OX, .513, .075), (.150, .010, .190), "SiyahParlak", r=.004); [kutu((OX + a, .5190, .075 + b), q, "Aluminyum", r=.001) for a, b, q in ((-.070, 0, (.004, .003, .180)), (.070, 0, (.004, .003, .180)), (0, -.088, (.144, .003, .004)), (0, .088, (.144, .003, .004)))]; c = (OX, .520, .080); izgara([[(c[0] + r * math.cos(a), c[1] + h, c[2] + dz + r * 1.25 * math.sin(a)) for a in np.linspace(0, math.tau, 21)[:-1]] for r, h, dz in ((.046, 0, 0), (.040, .012, 0), (.034, .016, .002), (.030, .030, .003), (.022, .046, .004), (.0165, .062, .004))], "DeriSiyah", (c[0], c[1] + .02, c[2]), kapali=True)
    silindir((OX, .575, .084), (OX, .622, .080), .0095, "Krom", n=14); top((OX, .652, .076), (.0245, .036, .029), "DeriSiyah", n=22); kutu((OX, .672, .056), (.022, .022, .022), "Aluminyum", r=.007); resim(T, "vites", (OX + .055, .5195, .078), X, Z, .026, mat="Kadran")
    with yer(OX, .510, -.085): torna([(.041, 0), (.041, .004), (.036, .007), (0, .007)], "SiyahParlak", n=30); torna([(.0285, .006), (.0285, .030), (.0265, .0335), (.018, .0345), (0, .0335)], "Aluminyum", n=30); torna([(.0292, .012), (.0292, .024)], "Dugme", n=30); torna([(.0165, .0348), (0, .0352)], "Siyah", n=20)
    izgara([[(OX + .075 + r * .8 * math.cos(a), .507 + h, -.185 + dz + r * 1.7 * math.sin(a)) for a in np.linspace(0, math.tau, 17)[:-1]] for r, h, dz in ((.034, 0, 0), (.026, .018, -.006), (.019, .034, -.016))], "DeriSiyah", (OX + .075, .52, -.19), kapali=True); boru([(OX + .075, .535, -.195), (OX + .075, .562, -.27), (OX + .075, .572, -.37)], [.011, .0165, .0175], "DeriSiyah", n=12, ara=4); silindir((OX + .075, .572, -.366), (OX + .075, .5735, -.386), .0095, "Aluminyum", n=12)
    [torna([(.036, 0), (.036, .004), (.032, .004), (.030, -.045), (0, -.045)], "Siyah", c=(OX - .055, .5065, z), n=24) for z in (-.19, -.275)]; [boru([(OX - .055 + .034 * math.cos(a), .511, z + .034 * math.sin(a)) for a in np.linspace(0, math.tau, 25)[:-1]], .002, "Krom", n=5, ara=1, kapali=True) for z in (-.19, -.275)]
    kutu((OX, .555, -.52), (.190, .085, .26), "Siyah", r=.018, seg=3); kutu((OX, .605, -.515), (.200, .038, .285), "Deri", r=.016, seg=4); boru([(OX + a * .092, .6235, -.515 + b * .135) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1), (-1, -1))], .0010, "Dikis", n=4, ara=1); izgarali((OX, .40, -.668), .12, .06, 0) if False else kutu((OX, .40, -.668), (.13, .06, .012), "Derz", r=.004)


def direksiyon(T):
    """x-z düzleminde, +y sürücüye bakar, +z çemberin üstü."""
    n = 60; r = .186; P_ = [(r * math.cos(a), 0, r * math.sin(a)) for a in np.linspace(0, math.tau, n + 1)[:-1]]
    kal = lambda a: .0155 + .0030 * (math.exp(-((math.degrees(a) % 180 - 28 if math.degrees(a) < 180 else 99) / 13) ** 2) + math.exp(-((math.degrees(a) - 152) / 13) ** 2)); H = [[(p[0] * (1 + kal(a) * math.cos(b) / r * 1.0), kal(a) * 1.08 * math.sin(b), p[2] * (1 + kal(a) * math.cos(b) / r)) for b in np.linspace(0, math.tau, 15)[:-1]] for p, a in zip(P_ + P_[:1], np.linspace(0, math.tau, n + 1))]
    bm = bmesh.new(); V = [[bm.verts.new(q) for q in h] for h in H[:-1]]; [bm.faces.new([V[i][k], V[(i + 1) % n][k], V[(i + 1) % n][(k + 1) % 14], V[i][(k + 1) % 14]]) for i in range(n) for k in range(14)]; P._ekle(bm, "DeriSiyah"); ic = lambda a, d=0: ((r - .0165) * math.cos(a), .004 + d, (r - .0165) * math.sin(a)); [boru([ic(math.radians(a), .0028) for a in range(b, b + 71, 5)], .0010, "Dikis", n=4, ara=1) for b in (10, 100, 215, 255)]
    # göbek: hava yastığı kapağı
    kont = yuvarla([(-.070, -.052), (-.045, -.072), (.045, -.072), (.070, -.052), (.083, .014), (.066, .048), (.030, .062), (-.030, .062), (-.066, .048), (-.083, .014)], .022, 4); izgara([[(x * s_, y, z * s_ + dz) for x, z in kont] for s_, y, dz in ((1.02, -.045, 0), (1.03, -.004, 0), (.99, .010, 0), (.92, .0165, 0), (.60, .0205, 0), (.33, .0215, .0))], "Yumusak", (0, 0, 0), kapali=True); torna([(.0305, .0185), (.0305, .0228), (.028, .0240), (0, .0240)], "Krom", n=36); resim(T, "amblem", (0, .0247, 0), X, Z, .054)
    for s in (-1, 1):   # yan kollar, düğmeler, alüminyum süs
        izgara([[(s * kar(.070, r - .008, t), y - .010 * math.sin(t * math.pi) * 0, kar(z0, z1, t)) for y, z0, z1 in ((-.012, .036, .026), (.006, .034, .024), (.0085, .028, .019), (.0085, -.030, -.020), (.006, -.036, -.025), (-.012, -.038, -.027))] for t in (0, .3, .65, 1)], "Yumusak", (s * .13, 0, 0), kapali=True); resim(T, "dirdugme", (s * .118, .0092, .003), X, Z, .056, .036, mat="Kadran"); boru([(s * .090, .0085, .031), (s * .15, .0085, .024), (s * .166, .0085, .019)], .0022, "Aluminyum", n=6, ara=3); boru([(s * .092, .0085, -.031), (s * .15, .0085, -.024), (s * .166, .0085, -.021)], .0022, "Aluminyum", n=6, ara=3)
        izgara([[(s * kar(.040, .058, t) + d * .010, y, kar(-.060, -(r - .012), t)) for y, d in ((-.012, -1), (.007, -1), (.010, -.6), (.010, .6), (.007, 1), (-.012, 1))] for t in (0, .35, .7, 1)], "Aluminyum", (s * .05, 0, -.12), kapali=True); kutu((s * .118, -.020, .044), (.052, .005, .026), "Dugme", r=.0024, rot=(0, -s * 12, 0)); kutu((s * .118, -.0168, .047), (.030, .002, .003), "Aluminyum", r=0, rot=(0, -s * 12, 0))
    torna([(.050, -.150), (.056, -.070), (.052, -.030)], "Siyah", n=24); kutu((0, .0105, -.092), (.052, .004, .012), "Siyah", r=.002); resim(T, "m", (0, .0130, -.092), X, Z, .026)


def ibre():
    """Kadran ibresi: +y ucu, -z sürücüye bakar."""
    levha([(-.0022, -.012), (.0022, -.012), (.0008, .060), (-.0008, .060)], .0012, "Ibre", c=(0, 0, -.0055), r=0); torna([(.0105, 0), (.0105, .006), (.0085, .0085), (0, .009)], "Siyah", n=22, rot=(-90, 0, 0))


def suzgec(T):
    """Direksiyon kolonu, kollar, çalıştırma düğmesi, far anahtarı, pedallar."""
    kutu((SX, .800, .275), (.105, .085, .20), "Yumusak", r=.026, seg=4, rot=(24, 0, 0))
    for s, d in ((-1, .165), (1, .160)): boru([(SX + s * .040, .832, .245), (SX + s * .10, .846, .235), (SX + s * d, .858, .222)], [.0085, .0070, .0085], "PlastikSiyah", n=10, ara=4); silindir((SX + s * (d - .03), .8525, .2285), (SX + s * (d - .022), .8545, .2268), .0092, "Aluminyum", n=12)
    kutu((SX + .205, .770, .317), (.052, .070, .016), "Siyah", r=.006); torna([(.0185, 0), (.0185, .008), (.0165, .010), (0, .010)], "KromKoyu", c=(SX + .205, .783, .309), n=26, rot=(-90, 0, 0)); resim(T, "start", (SX + .205, .783, .2985), X, Y, .0325, mat="Kadran"); kutu((SX + .205, .750, .309), (.034, .017, .004), "Derz", r=.002)
    torna([(.029, 0), (.029, .006), (.021, .008), (.020, .022), (0, .023)], "Dugme", c=(SX - .245, .742, .322), n=26, rot=(-90, 0, 0)); kutu((SX - .245, .742, .298), (.004, .030, .006), "Aluminyum", r=.001)
    for x, en, boy, y in ((SX + .125, .056, .150, .335), (SX + .015, .092, .070, .370), (SX - .175, .080, .190, .320)):
        kutu((x, y, .645), (en, boy, .012), "Aluminyum", r=.004, rot=(28, 0, 0)); [kutu((x, y + (i - 1.5) * boy / 5, .636 + (i - 1.5) * boy / 5 * .53), (en * .78, .008, .006), "Siyah", r=.002, rot=(28, 0, 0)) for i in range(4)]
        if en != .080: boru([(x, y + .02, .655), (x, y + .10, .69), (x, y + .17, .70)], .008, "Siyah", n=7, ara=3)


def koltuk(x0, dis):
    """Ön spor koltuk. dis: kapı yanı (-1 sol, 1 sağ)."""
    def dilim(yol, en, kal, yanak, ek):
        H, M = [], []; n = len(yol)
        for i, (z, y) in enumerate(yol):
            a, b = np.array(yol[max(0, i - 1)]), np.array(yol[min(n - 1, i + 1)]); t = (b - a) / np.linalg.norm(b - a); nrm = np.array([0, -t[0], t[1]]) * ek; f = i / (n - 1); w = np.interp(f, *en); k = np.interp(f, *kal); yk_ = np.interp(f, *yanak); dik = -.0045 * (abs(math.sin(f * math.pi * 5.0)) ** 8 if .08 < f < .92 else 0); c = np.array([x0, y, z]); r = []
            for u, d in ((-1, -.60), (-1.03, -.10), (-.98, .62), (-.88, 1), (-.76, .92), (-.62, .22), (-.52, .02), (-.30, 0), (0, .02), (.30, 0), (.52, .02), (.62, .22), (.76, .92), (.88, 1), (.98, .62), (1.03, -.10), (1, -.60), (.90, -1), (0, -1.05), (-.90, -1)): r.append(c + X * u * w + nrm * (d * yk_ + dik * (abs(u) < .55) if d >= 0 else d * k))
            H.append(r)
        return H
    ot = dilim([(-.065, .425), (-.050, .462), (-.075, .488), (-.13, .494), (-.20, .488), (-.28, .478), (-.36, .470), (-.44, .464), (-.52, .462), (-.60, .468)], ([0, .3, 1], [.235, .262, .262]), ([0, .2, 1], [.03, .10, .13]), ([0, .12, .35, 1], [.012, .030, .062, .055]), 1); sr = dilim([(-.560, .455), (-.592, .52), (-.622, .60), (-.648, .68), (-.672, .76), (-.696, .84), (-.722, .92), (-.750, .985), (-.772, 1.015), (-.790, 1.020)], ([0, .25, .7, .9, 1], [.245, .268, .262, .225, .19]), ([0, .5, 1], [.09, .095, .05]), ([0, .2, .55, .85, 1], [.040, .078, .080, .030, .006]), 1)
    # dilim normali minderde yukarı, sırtlıkta öne bakmalı
    for H, bak in ((ot, (x0, .30, -.35)), (sr, (x0, .72, -.75))):
        izgara(H, "Deri", bak, kapali=True); [kapak(h, "Deri", np.array(bak) + (np.array(h).mean(0) - np.array(bak)) * 5) for h in (H[0], H[-1])]
        for u in (6, 10): boru([np.array(h[u]) + (0, .0012, .0) for h in H[2:-1]], .0011, "Dikis", n=4, ara=1)
    bas = [[(x0 + a * w, y + b * h, z + c_ + d * t) for a, b, d in ((-1, 0, -.4), (-.96, .0, .5), (-.7, 0, .95), (0, 0, 1.08), (.7, 0, .95), (.96, 0, .5), (1, 0, -.4), (.8, 0, -.9), (0, 0, -1), (-.8, 0, -.9))] for y, z, w, h, t, c_ in ((1.048, -.792, .105, 0, .030, 0), (1.056, -.790, .122, 0, .046, 0), (1.10, -.792, .130, 0, .054, 0), (1.15, -.800, .128, 0, .054, 0), (1.182, -.808, .116, 0, .044, 0), (1.194, -.812, .090, 0, .022, 0))]
    izgara(bas, "Deri", (x0, 1.12, -.80), kapali=True); [kapak(h, "Deri", (x0, y, -.8)) for h, y in ((bas[0], -5), (bas[-1], 5))]; [silindir((x0 + s * .05, 1.00, -.782), (x0 + s * .05, 1.055, -.792), .0065, "Krom", n=8) for s in (-1, 1)]
    kutu((x0, .335, -.33), (.43, .10, .46), "Siyah", r=.02); [kutu((x0 + s * .19, .245, -.33), (.035, .03, .60), "PlastikGri", r=.006) for s in (-1, 1)]; kutu((x0 + dis * .268, .40, -.30), (.022, .085, .40), "PlastikSiyah", r=.012); kutu((x0 + dis * .281, .415, -.22), (.010, .016, .080), "Dugme", r=.004); kutu((x0 + dis * .281, .430, -.30), (.010, .050, .016), "Dugme", r=.004)
    kutu((x0 - dis * .262, .52, -.50), (.028, .10, .045), "Siyah", r=.008, rot=(-14, 0, 0)); kutu((x0 - dis * .262, .569, -.488), (.020, .010, .030), "Kirmizi", r=.002, rot=(-14, 0, 0)); boru([(x0 + dis * .245, .955, -.80), (x0 + dis * .262, .80, -.755), (x0 + dis * .272, .60, -.69), (x0 + dis * .275, .38, -.63)], .006, "Kemer", n=4, ara=4); kutu((x0 + dis * .235, .965, -.795), (.060, .030, .045), "Siyah", r=.010)
    kutu((x0, .72, -.800), (.36, .36, .014), "Siyah", r=.008, rot=(-17, 0, 0))


def arka(g):
    for s in (-1, 1):
        for yol, k, bak in (([(-.905, .40), (-.890, .455), (-.925, .488), (-1.00, .486), (-1.09, .474), (-1.18, .466), (-1.25, .470)], .10, (s * .33, .3, -1.08)), ([(-1.215, .46), (-1.245, .55), (-1.285, .66), (-1.325, .77), (-1.360, .87), (-1.385, .925), (-1.42, .935)], .07, (s * .33, .7, -1.45))):
            H = []
            for i, (z, y) in enumerate(yol):
                a, b = np.array(yol[max(0, i - 1)]), np.array(yol[min(len(yol) - 1, i + 1)]); t = (b - a) / np.linalg.norm(b - a); n = np.array([0, -t[0], t[1]]); c = np.array([s * .315, y, z]); H.append([c + X * u * .245 + n * d for u, d in ((-1, -k), (-1.02, 0), (-.94, .034), (-.78, .038), (-.60, .010), (-.3, 0), (0, .002), (.3, 0), (.60, .010), (.78, .038), (.94, .034), (1.02, 0), (1, -k))])
            izgara(H, "Deri", bak, kapali=True); kapak(H[0], "Deri", (s * .3, .4, 0))
        kutu((s * .315, .985, -1.435), (.22, .105, .055), "Deri", r=.022, seg=4, rot=(-12, 0, 0))
    kutu((0, .50, -1.06), (.13, .07, .36), "Siyah", r=.012); kutu((0, .72, -1.375), (.10, .42, .10), "DeriSiyah", r=.02, rot=(-18, 0, 0)); kutu((0, .33, -.98), (1.26, .26, .16), "Hali", r=.01)


def raf(T):
    """Arka cam altındaki raf. Tavan bagaja inerken makaralı perde gibi toplanır, bu yüzden ayrı parçadır."""
    with ayri(T): kutu((0, .925, -1.61), (1.46, .020, .39), "TavanKoyu", r=.004); [kutu((s * .40, .937, -1.60), (.20, .006, .12), "Siyah", r=.003) for s in (-1, 1)]; [kutu((0, .9365, z), (1.44, .003, .006), "Siyah", r=0) for z in (-1.50, -1.70)]


def panel(T, g, s, z0, z1, kapi=True):
    """Kapı (ya da arka yan) döşemesi. Satırlar yukarıdan aşağı, her satırın gövdeden içeri payı var."""
    st = [(.918, .052, "Yumusak"), (.914, .074, "Yumusak"), (.890, .088, "Yumusak"), (.810, .084, "Yumusak"), (.775, .080, "Derz"), (.772, .084, "Aluminyum"), (.752, .084, "Derz"), (.749, .078, "Deri"), (.700, .074, "Deri"), (.655, .080, "DeriSiyah"), (.648, .134, "DeriSiyah"), (.630, .146, "DeriSiyah"), (.602, .140, "Yumusak"), (.572, .100, "Yumusak"), (.480, .084, "Yumusak"), (.440, .086, "Siyah"), (.436, .122, "Siyah"), (.340, .116, "Siyah"), (.305, .076, "Siyah")]; zl = np.linspace(z0, z1, 17); G = []
    disx = np.array([[g.isin((s * 3, min(max(y, .34), .84), z), (-s, 0, 0))[0][0] for z in zl] for y in (.34, .50, .66, .84)])
    for y, d, m in st:
        r = []
        for i, z in enumerate(zl):
            f = i / 16; kol = .146 - .084 if .60 <= y <= .65 else 0; uc = yum(f, 0, .16) * (1 - yum(f, .80, 1)) if d > .095 else 1; dd = d if uc == 1 else kar(.082, d, uc); yy = y + (float(K.yk(z)) - .918) * yum(y, .60, .90) + (.020 * (f - .5) if .74 < y < .78 else 0); r.append((np.interp(min(max(y, .34), .84), (.34, .50, .66, .84), disx[:, i]) - s * dd, yy, z))
        G.append(r)
    izgara(G, [m for *_, m in st[:-1]], (-s * .2, .8, (z0 + z1) / 2)); yx = lambda y, z, d: float(np.interp(y, (.34, .50, .66, .84), [np.interp(z, zl, q) for q in disx])) - s * d
    boru([(yx(.70, z, .0835), .7405, z) for z in zl[1:-1]], .0011, "Dikis", n=4, ara=1)
    if not kapi: return
    z = z1 - .16; x = yx(.66, z - .20, .150); kutu((yx(.83, z + .02, .092), .835, z + .02), (.018, .050, .125), "Siyah", r=.008); boru([(yx(.83, z + .02, .108), .838, z + .065), (yx(.83, z + .02, .120), .840, z + .02), (yx(.83, z + .02, .110), .840, z - .035)], [.006, .0085, .006], "Aluminyum", n=8, ara=4)
    for i, (a, b) in enumerate(((0, 0), (1, 0), (0, 1), (1, 1))): kutu((x + s * (.012 + .026 * a), .654, z - .16 - .040 * b), (.020, .010, .030), "Dugme", r=.004, rot=(0, 0, 0))
    q = yx(.46, z1 - .16, .088); torna([(.074, 0), (.074, .006), (.066, .008), (0, .006)], "Siyah", c=(q, .505, z1 - .135), n=32, rot=(0, 0, s * 90)); resim(T, "hoparlor", (q - s * .0085, .505, z1 - .135), (0, 0, s), Y, .098); kutu((yx(.84, z1 - .06, .082), .895, z1 - .055), (.03, .05, .06), "Siyah", r=.012); boru([(x + s * .010, .660, z - .27), (x - s * .004, .700, z - .30), (x + s * .002, .735, z - .36)], [.012, .013, .011], "DeriSiyah", n=8, ara=4)


def ust(T):
    """Tavan: güneşlikler, okuma lambası, iç ayna ve aynadan sarkan süs."""
    for s in (-1, 1): kutu((s * .34, 1.297, .020), (.38, .012, .100), "Tavan", r=.006, seg=3, rot=(14, 0, -s * 4)); silindir((s * .10, 1.300, .052), (s * .15, 1.297, .052), .006, "PlastikGri", n=8)
    kutu((0, 1.296, .018), (.17, .030, .13), "Tavan", r=.012, seg=3, rot=(12, 0, 0)); [kutu((x, 1.279, .008), (.040, .006, .050), "Beyaz", r=.003, rot=(12, 0, 0)) for x in (-.045, .045)]
    kutu((0, 1.215, .272), (.075, .075, .030), "Siyah", r=.010, rot=(-58, 0, 0)); boru([(0, 1.222, .245), (0, 1.222, .215), (0, 1.217, .197)], .009, "Siyah", n=8, ara=3); a = 8; H = []
    kont = yuvarla([(-.118, -.026), (.118, -.026), (.108, .032), (-.108, .032)], .020, 5)
    with yer(0, 1.215, .175, don=a, rx=0): izgara([[(x * k, y * k, z) for x, y in kont] for k, z in ((.97, -.006), (1.0, -.002), (.99, .008), (.80, .022), (.30, .028))], "Siyah", (0, 0, 0), kapali=True); kapak([(x * .97, y * .97, -.0055) for x, y in kont], "AynaCam", (0, 0, -5))
    boru([(.012, 1.188, .172), (.013, 1.12, .172), (.012, 1.055, .172)], .0012, "Beyaz", n=5, ara=2); torna([(0, .016), (.010, .008), (.0125, 0), (.008, -.012), (0, -.018)], "Mavi", c=(.012, 1.045, .172), n=14); [silindir((.012 + x, 1.030, .172), (.012 + x * 1.8, .990, .172 + x * .5), .0014, "Beyaz", n=4) for x in (-.006, -.003, 0, .003, .006)]


def kabin(g, T, A):
    import kaporta as kp
    torpido(g); konsol(T); gosterge(T); suzgec(T); [izgarali((s * .652, .800, .3225 + .012), .098, .056, 6) for s in (-1, 1)]; ust(T); arka(g)
    for s in (-1, 1): koltuk(s * .37, s)
    G = [[(x, y, z) for x in np.linspace(-.70, .70, 9)] for z, y in ((-1.40, .222), (.55, .218), (.66, .250), (.765, .42))]; izgara(G, "Hali", (0, 1, -.2)); [kutu((s * .40, .229, .27), (.45, .012, .60), "Doseme", r=.004) for s in (-1, 1)]; [kutu((s * .40, .229, -.79), (.42, .012, .26), "Doseme", r=.004) for s in (-1, 1)]
    # torpido üstündekiler: iki küçük figür ve kâğıt (fotoğraftaki gibi)
    for x, r in ((.115, "Mavi"), (.148, "Beyaz")): torna([(.0, .0), (.011, .001), (.012, .012), (.007, .022), (0, .023)], r, c=(x, .957, .46), n=14); top((x, .987, .46), (.0115, .0115, .0115), "Ten", n=14); top((x, .991, .463), (.0128, .0115, .0125), "Mavi", n=14)
    kutu((.40, .9225, .545), (.30, .0012, .15), "Kagit", r=0, rot=(-2, 8, 0)); panel(T, g, -1, -1.26, -.565, False); panel(T, g, 1, -1.26, -.565, False)
    for ad, s in (("Kapi", -1), ("KapiYolcu", 1)):
        with kp.ayri(A[ad]): panel(A[ad], g, s, -.525, .69)
