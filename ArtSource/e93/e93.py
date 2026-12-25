"""BMW E93 335i Cabrio'yu kurar. Unity'ye: blender -b --factory-startup -P e93.py   |   önizleme: ... -- <çıktı.blend> [dis|ic|motor]
Parça adları AracKur'un beklediği adlardır (../../Assets/KAOS/Features/Araclar/Editor/AracKur.cs). Sürücü soldadır (Türkiye plakalı araç)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cekirdek import *
import govde as K
from govde import DINGIL, R, ARK, IZ_ON, IZ_AR, Z0, Z1, yb, yk, yr, yc, wb, wr, wmid, ysh
AD = "E93"; LW = .232
TAVAN = ("TavanOn", "TavanOrta", "TavanArka")
KOPAN = ("Kaput", "Bagaj", "TamponOn", "TamponArka", "Kapi", "KapiYolcu", "CamOn", "CamArka", "CamSag", "CamSol", "CamKapiSag", "CamKapiSol") + TAVAN
KAPI_C = [(-.548, .30), (-.50, .262), (.715, .262), (.760, .32), (.768, .60), (.752, .800), (.700, .905), (.655, .915)] + [(z, y + .004) for z, y in K.CAM_YAN[1:7]] + [(-.548, 1.303)]


def ayir(g):
    h = ("Bosluk",); g.ayir([(-.1, .745)] + K.KAPUT[1:] + [(0, 3), (-.1, 3)], "ust", "Kaput", alan=(1, .700, 9), haric=("Bosluk", "FarIc"))
    g.ayir([(-.1, .54), (.352, .54), (.352, .592), (.402, .672), (.36, .694), (.29, .712), (-.1, .712)], "on", "TamponOn", alan=(2, 1.75, 9), haric=h)
    g.ayir([(DINGIL, R), (1.72, R), (1.72, -.5), (4, -.5), (4, .566), (1.742, .566), (1.742, .55), (DINGIL, .55)], "yan", "TamponOn", haric=("Bosluk", "FarIc"))
    g.ayir([(-DINGIL, R), (-1.72, R), (-1.72, -.5), (-4, -.5), (-4, .572), (-1.76, .572), (-DINGIL, .572)], "yan", "TamponArka", haric=h)
    g.ayir([(-.1, .572)] + K.BAGAJ_ARKA[1:] + [(-.1, 1.2)], "arka", "Bagaj", alan=(2, -9, -1.835), haric=h); 
    c = ("Bosluk", "CamOn", "CamArka", "CamYan"); z = (*K.TAVAN_Z, -1.7995)   # açılır tavan: kemer kromunun üstündeki her şey
    for i, a in enumerate(TAVAN): g.ayir([(z[i], 3), (z[i], 1.0)] + ([(-1.20, 1.0), (-1.262, .9865), (z[3], 1.0045)] if i == 2 else [(z[i + 1], 1.0)]) + [(z[i + 1], 3)], "yan", a, haric=c)
    g.ayir(KAPI_C, "yan", "_Kapi", alan=(0, .3, 9), haric=h + TAVAN); k = (g.parca == "_Kapi") & np.isin(g.mat, ["Boya", "Krom", "Fitil", "Derz"]) & (g.v[g.f].mean(1)[:, 1] > .985)   # çerçevesiz kapı: camın üstündeki krom tavanda kalır
    mz = g.v[g.f].mean(1)[:, 2]; g.parca[k & (mz < z[0])] = "TavanOn"; g.parca[k & (mz < z[1])] = "TavanOrta"; g.parca[k & (mz >= z[0])] = "Govde"; g.parca[(g.parca == "_Kapi") & (g.mat == "CamYan")] = "_CamKapi"
    m = g.v[g.f].mean(1); k = (m[:, 2] > -.60) & (m[:, 2] < -.50) & (m[:, 1] > .945) & (m[:, 1] < 1.296) & (g.mat == "Fitil")   # iki cam arasındaki fitil camlarla iner
    g.parca[k & (g.parca == "_Kapi")] = "_CamKapi"; g.parca[k & (g.parca != "_CamKapi")] = "_CamYan"
    for m, a in (("CamYan", "_CamYan"), ("CamOn", "CamOn"), ("CamArka", "CamArka")): g.parca[(g.mat == m) & (g.parca == "Govde")] = a


def gom(g, mat, derin, kenar="Derz"):
    for p in sorted(set(g.parca[g.mat == mat])): g.gom(mat, derin, kenar, parca=p)


def yanlar(g):
    x = g.v[g.f][:, :, 0].mean(1); ad = dict(_Kapi=("KapiYolcu", "Kapi"), _CamYan=("CamSag", "CamSol"), _CamKapi=("CamKapiSag", "CamKapiSol"))   # (sağ, sol): sürücü solda
    for a, (sag, sol) in ad.items(): k = g.parca == a; g.parca[k & (x > 0)] = sag; g.parca[k & (x <= 0)] = sol
    g.duvar = [(q, n, m, ad[p][int(q[:, 0].mean() < 0)] if p in ad else p) for q, n, m, p in g.duvar]


def tekerlek(q=0):
    """Dış yüzü +x. Beş geniş, bir yana savrulan kol (fotoğraftaki 19 inç jant)."""
    r, o = R, LW / 2; J = r * .735; n = (44, 16, 9)[q]; rot = (0, 0, -90); s = (1, .5, .5)[q]
    if q == 2: torna([(J, -o), (r, -o + .02), (r, o - .02), (J, o)], "Lastik", n=n, rot=rot); torna([(J, o - .01), (J * .9, o + .002), (0, o - .02)], "Jant", n=n, rot=rot); return
    torna([(J - .008, -o + .004), (J + .012, -o), (r - .030, -o + .001), (r - .009, -o + .012), (r, -o + .034), (r, o - .034), (r - .009, o - .012), (r - .030, o - .001), (J + .030, o + .002), (J + .010, o - .001), (J, o - .008), (J - .008, -o + .004)], "Lastik", n=n, rot=rot)
    if q == 0: [torna([(r + .0006, x - .0035), (r + .0006, x + .0035), (r - .004, x + .003), (r - .004, x - .003), (r + .0006, x - .0035)], "Derz", n=n, rot=rot) for x in (-.055, -.018, .018, .055)]
    torna([(J + .004, o - .006), (J + .002, o + .002), (J - .006, o + .001), (J - .012, o - .010), (J - .020, o - .05), (J - .026, -o + .02), (J + .002, -o + .004), (J + .004, o - .006)], "Jant", n=n, rot=rot); torna([(0, o - .115), (J * .82, o - .115), (J * .82, o - .137), (0, o - .137)], "Disk", n=n, rot=rot)
    torna([(J * .42, o - .100), (J * .38, o - .085), (0, o - .085)], "JantKoyu", n=16, rot=rot); torna([(0, -o + .03), (J - .03, -o + .03), (J - .03, -o + .02)], "Siyah", n=16, rot=rot)
    # kollar: göbekte dar, jant kenarında genişleyip bir yana dönen dört kesitli yüzey
    ist = [(.235, -.034, .034, .0), (.36, -.029, .030, -.004), (.52, -.036, .031, -.010), (.68, -.060, .034, -.012), (.82, -.096, .036, -.008), (.93, -.128, .037, -.001), (.985, -.140, .040, .002)]
    for i in range(5):
        with yer(0, 0, 0, rx=i * 72):
            H = []
            for t, a, b, dx in ist:
                rr = J * t; k = lambda u: (rr * math.cos(u / rr), rr * math.sin(u / rr)); yz = [k(kar(a, b, w)) for w in (0, .10, .5, .90, 1)]; H.append([(o + dx - d, y, z) for (y, z), d in zip(yz, (.012, .001, .006 * (1 - t), .001, .012))] + [(o + dx - .042, y, z) for y, z in (yz[4], yz[0])])
            izgara(H, "Jant", (o - .02, J * .6, 0), kapali=True)
        b = math.radians(i * 72 + 36); c = math.radians(i * 72); y, z = math.cos(b) * J * .225, math.sin(b) * J * .225
        if q == 0: torna([(.0145, .0), (.0135, -.020), (0, -.020)], "JantKoyu", c=(o + .0028, y, z), n=14, rot=rot); silindir((o - .022, y, z), (o - .003, y, z), .0095, "KromKoyu", n=6)
    torna([(J * .30, o - .045), (J * .30, o - .004), (J * .27, o + .001), (J * .135, o + .002), (J * .130, o - .003), (0, o - .003)], "Jant", n=30 if q == 0 else 10, rot=rot)
    if q == 0: kutu((o - .125, .02, J * .66), (.085, .21, .085), "Kaliper", r=.018, seg=3); silindir((o - .012, -J * .93, .03), (o + .012, -J * .92, .03), .004, "Siyah", n=6)


def dis_ekler(g, T, A):
    """Gövdeye takılı dış parçalar. A: kopan parçaların toplayıcıları."""
    on = lambda x, y: g.isin((x, y, 9), (0, 0, -1))[0]; ark = lambda x, y: g.isin((x, y, -9), (0, 0, 1))[0]; X, Y, Zz = np.eye(3)
    for s in (-1, 1):   # farlar: iki mercek, melek gözü halkaları, dışta sinyal yansıtıcısı
        for x, y, r in ((.485, .634, .040), (.615, .655, .047)):
            z = K_FAR[(x, y)] - .062; torna([(r * 1.28, .0), (r * 1.22, .018), (r * 1.12, .020), (r * 1.04, .004), (r * .98, -.02), (0, -.03)], "Reflektor", c=(s * x, y, z), n=28, rot=(90, 0, 0)); torna([(r * 1.20, .014), (r * 1.17, .026), (r * 1.10, .026), (r * 1.08, .014), (r * 1.20, .014)], "Halka", c=(s * x, y, z), n=28, rot=(90, 0, 0)); top((s * x, y, z + .000), (r * .80, r * .80, .030), "Mercek", n=20)
        with ayri(A["TamponOn"]):   # böbrek çubukları, sis farları, park algılayıcıları
            for i in range(10):
                x = .052 + i * .0275; y0, y1 = .566 + .014 * (i > 7) + .012 * (i == 9), .676 - .010 * (i == 9) - .006 * (i > 7); p = K_BOB[i]; tup([((s * x, y0, p[0] - .012), X, Zz), ((s * x, (y0 + y1) / 2, max(p) - .006), X, Zz), ((s * x, y1, p[1] - .012), X, Zz)], [(-.0035, -.026), (.0035, -.026), (.0035, 0), (0, .003), (-.0035, 0)], "SiyahParlak")
            q = (*K_SIS[:2], float(g.isin((s * K_SIS[0], K_SIS[1], 9), (0, 0, -1))[0][2])); torna([(.052, -.02), (.052, .012), (.046, .014), (.042, .002), (.034, -.012), (0, -.018)], "KromKoyu", c=(s * q[0], q[1], q[2] - .006), n=24, rot=(90, s * 10, 0)); top((s * q[0], q[1], q[2] - .008), (.034, .034, .008), "Mercek", n=18)
            for x, y in ((.30, .535), (.735, .50)): p, n = g.isin((s * x, y, 9), (0, 0, -1)); silindir(p - n * .004, p + n * .0015, .0095, "Siyah", n=14)
        with ayri(A["TamponArka"]):
            for x, y in ((.24, .505), (.70, .52)): p, n = g.isin((s * x, y, -9), (0, 0, 1)); silindir(p - n * .004, p + n * .0015, .0095, "Siyah", n=14)
            p = ark(s * .50, .33); torna([(.036, -.16), (.047, -.14), (.050, .0), (.050, .030), (.0475, .034), (.0445, .030), (.043, -.05), (0, -.055)], "Egzoz", c=(s * .50, .262, p[2] + .012), n=30, rot=(-90, 0, 0)); torna([(.0435, .0), (.0425, -.045), (0, -.05)], "EgzozIc", c=(s * .50, .262, p[2] - .008), n=20, rot=(-90, 0, 0))
        # kapı kolu, yan sinyal, ayna
        with ayri(A["Kapi" if s < 0 else "KapiYolcu"]):
            p, n = g.isin((s * 3, .812, -.425), (-s, 0, 0)); H = []
            for i in range(9): z = -.425 + (i - 4) * .0265; k = math.sin(math.pi * (.10 + .80 * i / 8)); q = g.isin((s * 3, .812, z), (-s, 0, 0))[0]; H.append(((q[0] + s * (.006 + .026 * k), .812 + .002 * i / 8, z), X * s, Y))
            tup(H, yuvarla([(-.009, -.013), (.009, -.011), (.009, .011), (-.009, .013)], .008, 2), "Boya"); top((p[0] - s * .004, .806, -.425), (.012, .028, .082), "Derz", n=16)
        p, n = g.isin((s * 3, .600, .893), (-s, 0, 0)); kutu((p[0], .600, .893), (.010, .024, .082), "KromKoyu", r=.004); kutu((p[0] + s * .003, .600, .893), (.009, .014, .070), "Sinyal", r=.003)
        with ayri(A["AynaSag" if s > 0 else "AynaSol"]):
            c = np.array([s * .925, .985, .505]); b = np.array([s * .795, .925, .545]); tup([(b, Y, Zz), ((b + c) / 2 + (0, -.012, 0), Y, Zz), (c + (-s * .05, -.045, 0), Y, Zz)], oval(.016, .045, .014, 3), "SiyahParlak"); H = []
            for i in range(11):   # gövde: önde sivrilen yuvarlak kabuk
                t = i / 10; k = (1 - t ** 2.6) ** .5 if i < 10 else 0; H.append([(c[0] + s * (.004 - .022 * t) + .100 * k * math.copysign(abs(math.cos(a)) ** .72, math.cos(a)), c[1] - .004 * t + .062 * k * math.copysign(abs(math.sin(a)) ** .72, math.sin(a)), c[2] - .052 + .135 * t) for a in np.linspace(0, math.tau, 25)[:-1]])
            izgara(H, "Boya", (c[0], c[1], c[2]), kapali=True); izgara([H[0], [(c[0] + (q[0] - c[0]) * .90, c[1] + (q[1] - c[1]) * .88, q[2] + .010) for q in H[0]]], "Siyah", (c[0], c[1], c[2] - 1)); kapak([(c[0] + (q[0] - c[0]) * .90, c[1] + (q[1] - c[1]) * .88, q[2] + .008) for q in H[0]], "AynaCam", (c[0] - s * .3, c[1] + .1, -3)); kutu((c[0] + s * .068, c[1] - .012, c[2] + .010), (.075, .010, .075), "Sinyal", r=.004)
    with ayri(A["TamponOn"]): p = on(0, .455); kutu((0, .455, p[2] + .002), (.545, .128, .022), "PlastikSiyah", r=.006)
    resim(A["TamponOn"], "plaka", (0, .455, p[2] + .0145), -X, Y, .52); p = ark(0, .715); q = p[2] + .004
    with ayri(A["Bagaj"]): kutu((0, .715, q - .002), (.535, .120, .014), "PlastikSiyah", r=.004); tup([(ark(x, .800) + (0, 0, -.004), Y, Zz) for x in np.linspace(-.27, .27, 9)], oval(.010, .010, .005), "Boya")
    resim(A["Bagaj"], "plaka", (0, .715, q - .0100), X, Y, .52)
    def rozet(T_, p, n, r):
        ust = Y - n * (n @ Y); ust /= np.linalg.norm(ust); sag = np.cross(n, ust) * -1; sag = -np.cross(ust, -n)
        with ayri(T_): silindir(p - n * .004, p + n * .0035, r, "Krom", n=32)
        resim(T_, "amblem", p + n * .0040, sag, ust, r * 1.97)
    p, n = g.isin((0, 1.40, 2.62), (0, -1, -1)); rozet(A["Kaput"], p, n, .041); p, n = g.isin((0, .846, -9), (0, 0, 1)); rozet(A["Bagaj"], p, n, .041); yapistir(A["Bagaj"], g, "m", (.325, .835, -2.3), X, Y, (0, 0, 1), .072, nx=3, ny=2); yapistir(A["Bagaj"], g, "turbo", (-.335, .832, -2.3), X, Y, (0, 0, 1), .13, nx=4, ny=2)
    yapistir(A["CamArka"], g, "rezistans", (0, 1.2, -1.46), X, Zz * -1 * -1, (0, -1, 0), .92, .50, nx=8, ny=6, pay=.0015)
    # silecekler
    for x0, x1, zk in ((-.30, -.62, .0), (.30, -.10, .0)):
        a = np.array([x0, 0, .742]); u = [g.isin((kar(x0 - .02, x1, t), 2, .700 - .012 * math.sin(t * 3)), (0, -1, 0)) for t in np.linspace(0, 1, 6)]
        with ayri(T): tup([(p + n * .012, Zz, Y) for p, n in u], [(-.005, -.010), (.005, -.010), (.007, .0), (.004, .010), (-.004, .010), (-.007, 0)], "PlastikSiyah"); p, n = u[0]; tup([(p + (.03, .010, .035), X, Y), (u[2][0] + n * .026, X, Y)], oval(.007, .005, .003), "PlastikSiyah"); silindir(p + (.03, -.02, .035), p + (.03, .022, .035), .013, "PlastikSiyah", n=12)


def altyapi(g, T):
    """Sacların arkası: iç kaplama, tampon kirişleri, davlumbazlar, motor ve bagaj çanağı, eşikler."""
    m = g.v[g.f].mean(1); o = g.o; k = (g.parca == "Govde") & ~np.isin(g.mat, ["Bosluk", "AltKaplama"]) & (m[:, 1] > .30); f = g.f[k]; mk = m[k]; d = .026
    mat = np.where(mk[:, 2] > .72, "Siyah", np.where(mk[:, 2] < -1.80, "Hali", np.where(mk[:, 1] > .975, "Tavan", "Doseme"))).astype(object); T.ucgen((g.v[f] - o[f] * d)[:, ::-1], -o[f][:, ::-1], mat)
    for a, y, s in (("TamponOn", .47, 1), ("TamponArka", .47, -1)):
        yuz = lambda x, y: g.isin((x, y, 9 * s), (0, 0, -s))[0]; tup([(yuz(x, y) - np.array([0, 0, s * .085]), (0, 1, 0), (0, 0, 1)) for x in np.linspace(-.62, .62, 9)], oval(.062, .026, .018), "JantKoyu")
    kab = lambda y, z, s=1: g.isin((s * 3, y, z), (-s, 0, 0))[0][0] * s
    for zc in (DINGIL, -DINGIL):
        for s in (-1, 1):
            r_ = ARK + .004; nk = [(.185, zc + r_)] + [(R + r_ * math.sin(a), zc + r_ * math.cos(a)) for a in np.radians(np.linspace(0, 180, 19))] + [(.185, zc - r_)]; ic_ = "Siyah" if zc > 0 else "Hali"
            yuzey(T, [[(s * .50, y, z) for y, z in nk], [(s * (kab(max(y, yb(z) + .10), z, s) - .012), y, z) for y, z in nk]], "PlastikSiyah", (s * .7, R, zc), ic_); yuzey(T, [[(s * .50, y, z) for y, z in nk], [(s * .50, nk[0][0], z) for y, z in nk]], "PlastikSiyah", (s * 2, R, zc), ic_)
    def canak(z0, yon, y1, y0, mat, zem):
        hal = []
        for y, pay in ((y1, .040), (y0, .055)): hal.append([(lambda q, d: q - d * pay)(g.isin(np.array([0, y, z0]) + d * 5, -d)[0], d) for d in (np.array([math.sin(a), 0, yon * math.cos(a)]) for a in np.radians(np.linspace(-88, 88, 19)))])
        for r in hal: r[0][2] = r[-1][2] = z0
        yuzey(T, hal, mat, (0, y1 + .3, z0 + yon * .25)); yuzey(T, [hal[1], [(q[0], q[1], z0) for q in hal[1]]], zem, (0, 5, z0))
    zo = DINGIL + ARK - .02; canak(zo, 1, .55, .24, "Siyah", "Siyah"); canak(-zo, -1, .60, .42, "Hali", "Hali")
    yu = lambda z: R + math.sqrt(max(0, (ARK + .004) ** 2 - min(abs(z - DINGIL), abs(z + DINGIL)) ** 2)) - .02
    for z, alt, mat in ((.775, .20, "Siyah"), (-1.50, .24, "Doseme")):   # motor ve bagaj bölmesi
        y = yu(z); s = [(.50, alt), (.50, y), (wmid(z) - .02, y), (wmid(z) - .02, ysh(z)), (wb(z) - .030, yk(z) - .012), (min(wr(z), .66) - .05, min(yr(z), .93) - .03), (0, min(yc(z), .95) - .035)]; levha([(-x, h) for x, h in s] + [(x, h) for x, h in s[-2::-1]], .02, mat, c=(0, 0, z), r=0)
    kutu((0, .235, (.775 + zo) / 2), (1.02, .02, zo - .775 + .02), "Siyah", r=0); kutu((0, .41, (-1.50 - zo) / 2), (1.02, .02, zo - 1.50 + .04), "Hali", r=0)
    for s in (-1, 1):   # eşik ve kapı ağzı
        x = s * (wmid(0) - .115); tup([((x, .245, z), (1, 0, 0), (0, 1, 0)) for z in (-.56, .77)], oval(.060, .026, .014), "Siyah"); kutu((x + s * .012, .273, .10), (.050, .005, .62), "Aluminyum", r=.002); resim(T, "m", (x + s * .012, .2765, .10), (0, 0, s), (-s, 0, 0), .06)


def kabuk_oku():
    """Kesilmiş kabuk 12 saniye sürüyor; govde.py değişmediyse geçici klasördeki kopyası okunur."""
    import pickle, tempfile, hashlib; y = os.path.join(tempfile.gettempdir(), "e93_" + hashlib.md5(open(K.__file__, "rb").read()).hexdigest()[:10] + ".pkl")
    if not os.path.exists(y): g = K.kes_hepsi(K.kabuk()); pickle.dump((g.v, g.f, g.n, g.mat, g.parca, g.duvar), open(y, "wb")); return g
    g = K.Govde(); g.v, g.f, g.n, g.mat, g.parca, g.duvar = pickle.load(open(y, "rb")); return g


def uret(neler=("dis", "ic", "motor"), uzak=True):
    import ickabin, motor
    global K_FAR, K_BOB, K_SIS
    g = kabuk_oku(); hiz = lambda x, y: float(g.isin((x, y, 9), (0, 0, -1))[0][2])
    K_FAR = {p: hiz(*p) for p in ((.485, .634), (.615, .655))}; K_BOB = [[hiz(.052 + i * .0275, y) for y in (.575, .665)] for i in range(10)]; K_SIS = (.632, .300, hiz(.632, .300)); print("yüzler", K_FAR, K_SIS)
    e = np.array([-1, 1, 1]); far = g.mat == "FarIc"; stp = np.isin(g.mat, ["StopIc", "StopParlak", "GeriVites"]); ayir(g); kap = {}
    for ad, k in (("FarCam", far if len(far) == len(g.mat) else g.mat == "FarIc"), ("StopCam", np.isin(g.mat, ["StopIc", "StopParlak", "GeriVites"]))):
        for p in set(g.parca[k]): f = g.f[k & (g.parca == p)]; kap[ad, p] = (g.v[f] + g.n[f] * .0005, g.n[f])
    V, N = g.parilti(["StopIc", "StopParlak"], .004); st = Top("StopIsik"); [st.ucgen(v[:, ::i], n[:, ::i], ["x"] * len(v)) for v, n, i in ((V, N, 1), (V * e, N * e, -1))]; st.bitir(AD + "_Stop")
    g.boya("Reflektor", lambda m, n: m[:, 0] > .725, yalniz="FarIc")
    for m, d_ in (("FarIc", .075), ("Reflektor", .035), ("Izgara", .040), ("Petek", .045), ("PlakaYuva", .016), ("StopIc", .026), ("StopParlak", .018), ("GeriVites", .020), ("CamOn", .004), ("CamYan", .005), ("CamArka", .004), ("SiyahParlak", -.005)): gom(g, m, d_, "Siyah" if m[0] != "S" or m == "SiyahParlak" else "StopKoyu")
    g.aynala(); yanlar(g); g.yumusat(.08); T = Top()
    A = {a: Top() for a in KOPAN + ("AynaSag", "AynaSol")}
    with ayri(T): altyapi(g, T)
    for a in KOPAN: c, k = a.startswith("Cam"), a.startswith("Kapi"); g.dudak(a, .026 if c else .06, "Derz" if c else "Siyah" if a.startswith("Tampon") else "Boya", komsu=None if c else "Govde", flans=0 if "CamKapi" in a else .040 if c or k else 0, hedef={"CamKapiSag": "KapiYolcu", "CamKapiSol": "Kapi", "CamArka": "TavanArka"}.get(a, "Govde"))
    for a in KOPAN:
        k, tm, tv = a.startswith("Kapi"), a.startswith("Tampon"), a in TAVAN
        if k: g.mat[(g.parca == a) & (g.mat == "CamYan")] = "Cam"   # kit camı bu adla tanır, iç yüzü de cam olur
        if not a.startswith("Cam"): g.kalinlastir(a, .045 if k else .024 if tm else .020, "Siyah" if tm or k else "Tavan" if tv else "Boya", camsiz=True, kenar="Boya")
    def yeri(q, p):   # cam ağzının kemer üstünde kalan duvarları: tavan açılınca havada kalmasın
        x, y, z = q.mean(0)
        if p not in ("Govde", "Kapi", "KapiYolcu") or not -1.80 < z < K.TAVAN_Z[0] or y < .945: return p
        if -.62 < z < -.50 and y < 1.27: return "CamSag" if x > 0 else "CamSol"
        return p if y < .985 else TAVAN[0 if z > K.TAVAN_Z[1] else 1 if z > K.TAVAN_Z[2] else 2]
    g.duvar = [(q, n, m, yeri(q, p)) for q, n, m, p in g.duvar]
    g.mat[g.mat == "Cam"] = "CamYan"; g.duvar_sade(); T.govde(g); [A[a].govde(g, a) for a in KOPAN]
    for (ad, p), (v, n) in kap.items(): t_ = A.get(p, T); [t_.ucgen(a[:, ::i], b[:, ::i], [ad] * len(a)) for a, b, i in ((v, n, 1), (v * e, n * e, -1))]
    I, M = Top(), Top()
    with ayri(T): dis_ekler(g, T, A)
    if "motor" in neler:
        with ayri(M): motor.motor(g, M, A); motor.bagaj(g, M, A)
    if "ic" in neler:
        with ayri(I): ickabin.kabin(g, I, A)
    piv = {a: t.orta() for a, t in ((a, (t.parcalar(), t)[1]) for a, t in A.items())}; kz = .765
    piv |= dict(Kaput=(0, float(yc(kz)), kz), Bagaj=(0, float(yc(-1.845)) - .02, -1.845), Kapi=(-(wmid(.74) - .05), 0, .745), KapiYolcu=(wmid(.74) - .05, 0, .745), TavanOn=(0, 1.33, -.26), TavanOrta=(0, 1.36, -.70), TavanArka=(0, 1.17, -1.38))
    piv |= {f"Cam{k}{a}": (s * x, y, z) for k, x, y, z in (("Kapi", .795, .925, .06), ("", .800, .945, -.90)) for a, s in (("Sag", 1), ("Sol", -1))}
    [t.tasi(piv[a]).bitir(f"{AD}_{a}") for a, t in A.items()]; A_raf = Top(); ickabin.raf(A_raf); piv["Raf"] = (0, .925, -1.415); A_raf.tasi(piv["Raf"]).bitir(AD + "_Raf"); T.bitir(AD); I.bitir(AD + "_Ic"); M.bitir(AD + "_Motor"); nokta("Kapi", *piv["Kapi"]); [nokta("Parca_" + a, *p) for a, p in piv.items() if a != "Kapi"]
    fi = Top("FarIsik")
    for s in (-1, 1): [top((s * x, y, K_FAR[x, y] - .040), (r, r, .012), "x", n=14) for x, y, r in ((.485, .634, .036), (.615, .655, .042))]
    fi.bitir(AD + "_Far")
    # uzak modeller
    for q, ad in ((1, "_L1"), (2, "_L2")) if uzak else ():
        KAL[0] = q; h = K.kes_hepsi(K.kabuk(True), sade=True); h.aynala(); t_ = Top().govde(h)
        for s in (-1, 1):
            for z, x in ((DINGIL, IZ_ON), (-DINGIL, IZ_AR)):
                with yer(s * x, R, z, don=0 if s > 0 else 180): tekerlek(q)
            kutu((s * .925, .985, .50), (.19, .115, .12), "Boya", r=.03 if q == 1 else 0)
        if q == 1: kutu((0, .455, 2.165), (.52, .11, .01), "Beyaz", r=0); kutu((0, .715, -2.405), (.52, .11, .01), "Beyaz", r=0)
        t_.bitir(AD + ad, opak=True, sade=(0, 1.5, 9)[q])
    KAL[0] = 0; tekerlek(); t_ = Top(); t_.parcalar(); resim(t_, "amblem", (LW / 2 - .0012, 0, 0), (0, 0, 1), (0, 1, 0), .058); t_.bitir(AD + "_Teker"); t_ = Top(); ickabin.direksiyon(t_); t_.bitir(AD + "_Direksiyon")
    ickabin.ibre(); Top().bitir(AD + "_Ibre", sade=0)
    for i, (x, z) in enumerate(((-IZ_ON, DINGIL), (IZ_ON, DINGIL), (-IZ_AR, -DINGIL), (IZ_AR, -DINGIL))): nokta(f"Teker{i}", x, R, z)
    for a, p in ickabin.NOKTA.items(): nokta(a, *p)
    w = wmid(0); nokta("Inis", -w - .55, .1, .1); nokta("InisSag", w + .55, .1, .1); nokta("Egzoz", -.50, .26, -2.46); nokta("FarSol", -.55, .645, 2.12); nokta("FarSag", .55, .645, 2.12)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True); A_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    uret(A_[1].split(",") if len(A_) > 1 else ("dis", "ic", "motor"), uzak=not A_)
    if not A_: M_ = os.path.join(YERI, "../../Assets/KAOS/Features/Araclar/Models/"); P.aktar(M_ + "E93.fbx", M_ + "E93.txt"); sys.exit()
    O = bpy.data.objects; [O.remove(O[AD + a]) for a in ("_Far", "_Stop")]
    if "tavansiz" in A_: [O.remove(o) for o in list(O) if any(a in o.name for a in (*TAVAN, "CamKapi", "CamSag", "CamSol", "CamArka"))]
    def kopya(n, p, don=(0, 0, 0)): o = O[n].copy(); o.location = (-p[0], -p[2], p[1]); o.rotation_euler = don; bpy.context.collection.objects.link(o)
    for a, x, y, z, r in [n for n in P.noktalar if not n[0].startswith("Parca_") or AD + "_" + n[0][6:] in O]:
        if a.startswith("Teker"): kopya(AD + "_Teker", (x, y, z), (0, 0, 0 if x > 0 else math.pi))
        if a == "Direksiyon": kopya(AD + "_Direksiyon", (x, y, z), (math.radians(-ickabin_egim), 0, 0)) if (ickabin_egim := __import__("ickabin").EGIM) else 0
        if a == "Kapi" or a.startswith("Parca_"):
            o = O[AD + "_" + a.replace("Parca_", "")]; o.location = (-x, -z, y); ac = "acik" in A_
            if ac and a in ("Parca_Kaput", "Parca_Bagaj"): o.rotation_euler = (math.radians(-55 if "Kaput" in a else 62), 0, 0)
            if ac and a in ("Kapi", "Parca_KapiYolcu"): o.rotation_euler = (0, 0, math.radians(-62 if a == "Kapi" else 62))
    [O.remove(O[AD + a]) for a in ("_Teker", "_Direksiyon", "_Ibre")]; bpy.ops.wm.save_as_mainfile(filepath=A_[0])
