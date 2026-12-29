"""Sökülebilen araçlar (Sedan, Spor): gövdeyi kopabilen parçalara ayırır, kopan parçanın altında kalan yeri doldurur.

    isaretle(ad, g, t)         yarım gövdede üçgenleri parçalara dağıtır (g.parca)
    yanlar(g)                  aynalanmış gövdede sağ ve sol parçaları adlandırır
    kalinlik(g, t)             parçalara iç yüz, gövdedeki deliklere dudak verir
    dolgu(ad, g, t, T, govde)  iç astar, çamurluk içi, motor bölmesi, bagaj çukuru, tampon taşıyıcısı
Açılan parçanın pivotu menteşesidir, ötekilerin ortası. Adlar AracKur'daki adlarla aynı: <Model>_<Ad>, txt'de Parca_<Ad>.
"""
from kaporta import *
import kaporta

# kaput_y: kaputun ızgara üstündeki ön kenarı. on_y / arka_y: tamponların üst kenarı. bagaj: arkadan görünen yarım kapak (x, y); bagaj_z: menteşesi
PLAN = dict(
    Sedan=dict(kaput_y=.777, on_y=.590, arka_y=.595, bagaj=[(-.1, .62), (.52, .62), (.60, .78), (.66, 1.02), (.66, 1.6), (-.1, 1.6)], bagaj_z=-1.655),
    Bmw=dict(kaput_y=.718, on_y=.545, arka_y=.560, bagaj=[(-.1, .58), (.52, .58), (.60, .74), (.66, .98), (.66, 1.6), (-.1, 1.6)], bagaj_z=-1.70),
    Spor=dict(kaput_y=.550, on_y=.505, arka_y=.575, bagaj=[(-.1, .60), (0, .60), (.60, .62), (.70, .74), (.68, .95), (.66, 1.6), (-.1, 1.6)], bagaj_z=-1.665))
KAPILAR = {0: ("Kapi", "KapiYolcu"), 1: ("KapiArkaSag", "KapiArkaSol")}   # t.kapilar sırası: (sağ, sol)


def kaput_yolu(t):
    """Kaput çizgisi (üstten, sağ yarı): menteşeden buruna."""
    kz = t.on_cam[0] + .02; return [(0, kz), (t.wr(kz) * .8, kz - .01), (t.wb(kz) - .045, kz - .06), (t.wb(kz + .4) - .05, kz + .4), (t.wb(t.z1 - .1) - .06, t.z1 - .08)]


def kapi_cokgeni(t, i):
    """Kapının yandan sınırı, panel aralığının tam ortası. Arka kapının arka kenarı kelebek camın önünden çıkar: o cam gövdede kalır."""
    z0, z1 = t.kapilar[i]; y0 = t.yb(0) + .11; ust = lambda z: max(t.yr(z) - .022, t.yk(z) + .03)
    if i == 0: return [(z0, y0 + .02), (z0 + .03, y0), (z1 - .04, y0), (z1, y0 + .06)] + [(z, ust(z)) for z in np.linspace(z1, z0, 12)]
    R = t.ark + .035; ye = [(-t.dingil + R * math.cos(math.radians(a)), t.r + R * math.sin(math.radians(a))) for a in range(0, 91, 15)]; ye = [p for p in ye if p[0] > z0 and p[1] > y0]; d = [(z0, ye[-1][1])] + ye[::-1] + [(ye[0][0], y0), (z1 - .04, y0), (z1, y0 + .06)]
    zc = (t.camlar[i][0] + t.camlar[i + 1][1]) / 2; bel = lambda z: t.yk(z) + .016; e = .01   # e: ön kapıya biner, sınırı ön kapı çizer
    return d + [(z1 + e, y0 + .07), (z1 + e, ust(z1) - .015), (z1, ust(z1) - .005)] + [(z, ust(z)) for z in np.linspace(z1, zc, 10)] + [(zc, bel(zc)), (z0, bel(z0))]


def isaretle(ad, g, t):
    g.duvar = [(q[[1, 0, 3, 2]], -n, m, a) for q, n, m, a in g.duvar]   # cam fitili deliğe baksın
    p = PLAN[ad]; dg = t.dingil; za = math.sqrt(t.ark ** 2 - (t.yb(1.6) - t.r) ** 2) + .012
    k = kaput_yolu(t); g.ayir([(-.1, k[0][1])] + k + [(k[-1][0], 4), (-.1, 4)], "ust", "Kaput", alan=(1, p["kaput_y"], 9))
    g.ayir(p["bagaj"], "arka", "Bagaj", alan=(2, -9, p["bagaj_z"]))
    # tampon: çamurluk ağzından öne, altta yalnız uç
    g.ayir([(dg, t.r), (dg + za, t.r), (dg + za, -.5), (4, -.5), (4, p["on_y"]), (dg, p["on_y"])], "yan", "TamponOn"); g.ayir([(-dg, t.r), (-dg - za, t.r), (-dg - za, -.5), (-4, -.5), (-4, p["arka_y"]), (-dg, p["arka_y"])], "yan", "TamponArka")
    kc = [kapi_cokgeni(t, i) for i in range(len(t.kapilar))]
    for i in reversed(range(len(kc))): g.ayir(kc[i], "yan", f"_Kapi{i}", alan=(0, .3, 9))
    for i, w in enumerate(g.duvar):
        m = w[0].mean(0)
        for j, c in enumerate(kc):
            if kaporta._icinde(np.array(c), np.array([[m[2], m[1]]]))[0] and m[0] > .3: g.duvar[i] = (*w[:3], f"_Kapi{j}")
    # gövdede kalan camlar: bitişik öbekler
    s = np.nonzero((g.mat == "Cam") & (g.parca == "Govde"))[0]; e = np.arange(len(g.v))
    while True:
        y = e.copy(); m = e[g.f[s]].min(1); [np.minimum.at(y, g.f[s][:, i], m) for i in range(3)]
        if (y == e).all(): break
        e = y
    n = g._yuznormal()
    for o in np.unique(e[g.f[s][:, 0]]): q = s[e[g.f[s][:, 0]] == o]; nn = n[q].sum(0); nn /= np.linalg.norm(nn); z = g.v[g.f[q]][:, :, 2].mean(); g.parca[q] = "_CamYan" if abs(nn[0]) > .62 else "CamOn" if z > 0 else "CamArka"


def yanlar(g):
    x = g.v[g.f][:, :, 0].mean(1); ad = {f"_Kapi{i}": k for i, k in KAPILAR.items()}; ad["_CamYan"] = ("CamSag", "CamSol")
    for a, (sag, sol) in ad.items(): k = g.parca == a; g.parca[k & (x > 0)] = sag; g.parca[k & (x <= 0)] = sol
    g.duvar = [(q, n, m, ad[p][int(q[:, 0].mean() < 0)] if p in ad else p) for q, n, m, p in g.duvar]


def adlar(g): return [a for a in ("Kaput", "Bagaj", "TamponOn", "TamponArka", "Kapi", "KapiYolcu", "KapiArkaSag", "KapiArkaSol", "CamOn", "CamArka", "CamSag", "CamSol") if (g.parca == a).any()]


def kalinlik(g, t, sade=False):
    """Kopan sacların iç yüzü ve kenarı, gövdede kalan deliğin dudağı. Kapı ve kapak kasası gerçekteki gibi boyalıdır."""
    A = adlar(g); g.yumusat(.09)
    for a in A: c, k, tm = a.startswith("Cam"), a.startswith("Kapi"), a.startswith("Tampon"); g.dudak(a, .028 if c else .085 if tm else .05 if k else .06, "Derz" if c else "Boya", komsu=None if c else "Govde", flans=.045 if c or k else 0)
    for a in A:
        k, tm = a.startswith("Kapi"), a.startswith("Tampon")
        if not a.startswith("Cam"): g.kalinlastir(a, .05 if k else .028 if tm else .022, "IcKaplama" if k else "Siyah" if tm else "Boya", camsiz=True, kenar="Boya")
    ag = lambda q: min(math.hypot(q[:2, 2].mean() - z, q[:2, 1].mean() - t.r) for z in (t.dingil, -t.dingil)) < t.ark + .045
    g.duvar = [(q, n, "Siyah" if m == "Boya" and ag(q) else m, p) for q, n, m, p in g.duvar]   # çamurluk ağzından görünen kenar koyu kalsın
    if sade:
        g.duvar_sade(e=.0016, boy=.18)
    else:
        g.duvar_sade()


# ------------------------------------------------------------------ parçaların altında kalan yer
def yuzey(T, izgara, mat, bak, iki=None):
    """Nokta ızgarasından düz gölgeli yüzey; bak noktasına döner. iki: arka yüzünün malzemesi."""
    G = np.array(izgara, float); a, b, c, d = (q.reshape(-1, 3) for q in (G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:])); V = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); L = np.linalg.norm(n, axis=1); V, n = V[L > 1e-9], n[L > 1e-9] / L[L > 1e-9][:, None]
    t = (n * (np.array(bak) - V.mean(1))).sum(1) < 0; V[t], n[t] = V[t][:, ::-1], -n[t]; N = np.repeat(n[:, None], 3, 1); T.ucgen(V, N, [mat] * len(V))
    if iki: T.ucgen(V[:, ::-1], -N, [iki] * len(V))


def tup(yol, kesit, mat):
    """Kesiti yol boyunca taşıyan kapalı parça. yol: [(nokta, u yönü, v yönü)], kesit: [(u, v)]."""
    import bmesh; bm = bmesh.new(); H = [[bm.verts.new(np.array(p) + np.array(u) * a + np.array(v) * b) for a, b in kesit] for p, u, v in yol]; n = len(kesit)
    for a, b in zip(H, H[1:]): [bm.faces.new([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]]) for i in range(n)]
    bm.faces.new(H[0]); bm.faces.new(H[-1]); P._ekle(bm, mat)


def oval(a, b, r, n=2): return yuvarla([(-a, -b), (a, -b), (a, b), (-a, b)], r, n)


def yuva_ust(t, z):
    """z kesitinde çamurluk içinin üst yüksekliği."""
    d = min(abs(z - t.dingil), abs(z + t.dingil)); R = t.ark + .004; return t.r + math.sqrt(max(0, R * R - d * d))


def bolme(t, z, alt, mat):
    """Kabini motordan ya da bagajdan ayıran sac: gövde kesitinin içe alınmış hâli, çamurluk içinin üstüne oturur."""
    y = yuva_ust(t, z) - .02; s = [(.50, alt), (.50, y), (t.wk(z) - .02, y), (t.wk(z) - .02, t.ym(z)), (t.wb(z) - .024, t.yk(z) - .01), (t.wr(z) - .05, t.yr(z) - .035), (0, t.yc(z) - .035)]; levha([(-x, h) for x, h in s] + [(x, h) for x, h in s[-2::-1]], .02, mat, c=(0, 0, z), r=0)


def motor(ad, t, y0, y1, zm, zr, yu):
    """Motor: blok, kapak, emme borusu, filtre, akü, su kabı, radyatör. Uzaktan okunan birkaç yuvarlak kütle."""
    b = y1 - y0
    if ad == "Spor":   # alçak V motor: iki kırmızı kapak, ortada emme gövdesi
        kutu((0, y0 + b * .36, zm), (.46, b * .66, .50), "JantKoyu", r=.04)
        for s in (-1, 1): kutu((s * .165, y1 - .075, zm), (.17, .085, .50), "Kirmizi", r=.026, rot=(0, 0, -s * 24)); [kutu((s * .185, y1 - .034, zm + z), (.12, .010, .022), "Siyah", r=0, rot=(0, 0, -s * 24)) for z in (-.15, 0, .15)]
        kutu((0, y1 - .035, zm - .02), (.15, .07, .40), "Metal", r=.03); boru([(0, y1 - .04, zm + .16), (0, y1 - .045, zm + .30), (.16, y1 - .07, zr - .06)], .042, "Siyah", n=8, ara=3)
    else:   # sıralı motor: siyah kapak, yandan giren dört emme borusu
        kutu((.04, y0 + b * .38, zm), (.36, b * .74, .52), "JantKoyu", r=.04); kutu((.06, y1 - .055, zm), (.24, .11, .50), "Siyah", r=.03); [kutu((.06, y1 + .001, zm + z), (.17, .010, .022), "JantKoyu", r=0) for z in (-.15, -.05, .05, .15)]; silindir((.10, y1 - .005, zm + .21), (.10, y1 + .022, zm + .21), .026, "Sari", n=8)
        boru([(-.27, y1 - .10, zm - .22), (-.27, y1 - .095, zm), (-.27, y1 - .10, zm + .22)], .058, "Metal", n=9, ara=2); [boru([(-.26, y1 - .06, zm + z), (-.17, y1 - .015, zm + z), (-.05, y1 - .06, zm + z)], .024, "Metal", n=6, ara=3) for z in (-.165, -.055, .055, .165)]
        boru([(-.27, y1 - .10, zm + .20), (-.27, y1 - .08, zm + .32), (-.12, y1 - .10, zr - .10)], .040, "Siyah", n=8, ara=3)
    for x, dy, r in ((.02, .30, .075), (.13, .55, .045)): torna([(0, 0), (r, 0), (r, .022), (r * .7, .026), (0, .018)], "Metal", c=(x, y0 + b * dy, zm + .25), n=12, rot=(90, 0, 0))
    kutu((.37, y0 + b * .46, zm - .12), (.17, b * .62, .24), "Siyah", r=.018); kutu((.37, y0 + b * .775, zm - .12), (.175, .022, .245), "PlastikAcik", r=.008); [silindir((.37 + x, y0 + b * .78, zm - .06), (.37 + x, y0 + b * .78 + .034, zm - .06), .015, c, n=7) for x, c in ((-.05, "Kirmizi"), (.05, "JantKoyu"))]
    top((.385, y0 + b * .60, zm + .14), (.075, b * .20, .085), "BeyazMat", n=12); silindir((.385, y0 + b * .77, zm + .14), (.385, y0 + b * .77 + .035, zm + .14), .026, "Mavi", n=9)
    kutu((-.385, y0 + b * .50, zm + .20 if ad == "Spor" else zm + .30), (.15, b * .50, .17), "Plastik", r=.03)
    # radyatör: petek, iki fan davlumbazı, üst hortum
    h = yu - y0; kutu((0, y0 + h / 2, zr), (.90, h, .05), "Siyah", r=.012); kutu((0, yu, zr), (.96, .034, .075), "JantKoyu", r=.012); [torna([(.0, 0), (.035, .004), (.045, .018), (R_ * .84, .010), (R_ * .86, .030), (R_, .030), (R_, -.02)], "JantKoyu", c=(x, y0 + h * .50, zr - .035), n=16, rot=(-90, 0, 0)) for R_ in (min(.17, h * .46),) for x in (-.21, .21)]
    boru([(.10, y1 - .13, zm + .22), (.26, y1 - .09, zm + .31), (.36, yu - .06, zr - .02)], .024, "Siyah", n=7, ara=3)


def dolgu(ad, g, t, T, govde):
    p = PLAN[ad]; dg = t.dingil; alt = t.yb(1.6) + .07; kabuk = lambda y, z, s=1: g.isin((s * 3, y, z), (-s, 0, 0))[0][0] * s
    # iç astar: sade gövdenin içe alınmış, ters çevrilmiş kopyası; parçaların yeri açık kalır
    KAL[0] = 1; h = govde(ad, 1); isaretle(ad, h, t); h.aynala(); yanlar(h); KAL[0] = int(ad in ("Sedan", "Spor")); m = h.v[h.f].mean(1); on, arka = m[:, 2] > t.on_cam[0] + .02, m[:, 2] < t.ar_cam[0]; k = (h.parca == "Govde") & ~np.isin(h.mat, ["Cam", "Bosluk"]) & (on | arka | (m[:, 1] > t.yb(0) + .12))
    f = h.f[k]; V = h.v[f] - h.n[f] * .028; T.ucgen(V[:, ::-1], -h.n[f][:, ::-1], np.where(on, "Siyah", np.where(arka, "DosemeKoyu", "IcKaplama")).astype(object)[k])
    # tampon arkası: tamponun içe alınmış kopyası, önünde yuvarlak köşeli taşıyıcı kiriş ve ayakları
    for a, y, s in (("TamponOn", p["on_y"] - .13, 1), ("TamponArka", p["arka_y"] - .13, -1)):
        f = h.f[(h.parca == a) & (h.mat != "Bosluk")]; T.ucgen(h.v[f] - h.n[f] * .078, h.n[f], ["Siyah"] * len(f)); yuz = lambda x, y: g.isin((x, y, 9 * s), (0, 0, -s))[0]
        tup([(yuz(x, y) - np.array([0, 0, s * .064]), (0, 1, 0), (0, 0, 1)) for x in np.linspace(-.62, .62, 9)], oval(.062, .026, .018), "JantKoyu"); [kutu((x, y, yuz(x, y)[2] - s * .040), (.12, .085, .018), "Plastik", r=.008) for x in (-.40, .40)]
    # çamurluk içi: tekerleğin üstünü kapatan yarım silindir ve iç yanağı
    for zc in (dg, -dg):
        for s in (-1, 1):
            R = t.ark + .004; aci = [math.radians(a) for a in np.linspace(-8, 188, 13)]; nk = [(t.r + R * math.sin(a), zc + R * math.cos(a)) for a in aci]; ic_ = "Plastik" if zc > 0 else "DosemeKoyu"
            yuzey(T, [[(s * .50, y, z) for y, z in nk], [(s * (kabuk(max(y, t.yb(z) + .10), z, s) - .012), y, z) for y, z in nk]], "Siyah", (s * .7, t.r, zc), ic_); yuzey(T, [[(s * .50, y, z) for y, z in nk], [(s * .50, nk[0][0], z) for y, z in nk]], "Siyah", (s * 2, t.r, zc), ic_)
    # motor bölmesi ve bagaj çukuru: gövdeye uyan çanak
    def canak(z0, yon, y1, y0, mat, zem):
        aci = np.radians(np.linspace(-88, 88, 15)); hal = []
        for y, pay in ((y1, .034), (y0, .05)): hal.append([(lambda q, d: q - d * pay)(g.isin(np.array([0, y, z0]) + d * 5, -d)[0], d) for d in (np.array([math.sin(a), 0, yon * math.cos(a)]) for a in aci)])
        for r in hal: r[0][2] = r[-1][2] = z0
        yuzey(T, hal, mat, (0, y1 + .3, z0 + yon * .25)); yuzey(T, [hal[1], [(q[0], q[1], z0) for q in hal[1]]], zem, (0, 5, z0))
    zo = dg + t.ark - .02; canak(zo, 1, p["on_y"] + .02, alt, "Siyah", "Siyah"); zf = t.on_cam[0] - .012; bolme(t, zf, alt - .05, "Plastik"); kutu((0, alt - .01, (zf + zo) / 2), (1.02, .02, zo - zf + .02), "Siyah", r=0)
    zb = p["bagaj_z"] + .035; ba = alt + .14; canak(-zo, -1, p["arka_y"] + .03, ba, "IcKaplama", "DosemeKoyu"); bolme(t, zb, alt, "IcKaplama"); kutu((0, ba - .01, (zb - zo) / 2), (1.02, .02, abs(zb + zo) + .04), "DosemeKoyu", r=0); torna([(0, .010), (.225, .010), (.235, .004), (.235, -.01)], "IcKaplama", c=(0, ba, (t.z0 + zb) / 2 - .03), n=22)
    zm = dg + (.10 if ad == "Sedan" else .08); y1 = min(t.yc(zm + .28) - .075, t.yc(zm) - .10); zr = g.isin((0, p["on_y"] + .03, 9), (0, 0, -1))[0][2] - (.26 if ad == "Spor" else .17); motor(ad, t, alt, y1, zm, zr, p["kaput_y"] - .01 if ad == "Spor" else p["kaput_y"] - .035)
    if ad == "Sedan":   # amortisör kuleleri
        for s in (-1, 1): torna([(0, .795), (.045, .795), (.055, .782), (.075, .778), (.098, .765), (.115, .66)], "Plastik", c=(s * .585, 0, dg - .02), n=16); torna([(0, .81), (.022, .81), (.028, .79)], "Metal", c=(s * .585, 0, dg - .02), n=8)
    else: boru([(-.60, y1 + .045, dg - .10), (-.42, y1 + .052, dg - .10), (.42, y1 + .052, dg - .10), (.60, y1 + .045, dg - .10)], .015, "Metal", n=7, ara=2)
    KAL[0] = 0
    # eşikler, kapı arasındaki orta direk
    zs = [z for c in t.kapilar for z in c]; y = t.yb(0) + .11; a, b = min(zs), max(zs)
    for s in (-1, 1):
        x = s * (t.wk(0) - .105); tup([((x, y - .026, z), (1, 0, 0), (0, 1, 0)) for z in (a, b)], oval(.052, .022, .012), "Plastik")
        for z0, z1 in t.kapilar: kutu((x, y - .003, (max(z0, -dg + t.ark + .06) + z1) / 2), (.055, .006, (z1 - max(z0, -dg + t.ark + .06)) * .62), "PlastikAcik", r=0)
        if len(t.kapilar) > 1: zk = t.kapilar[0][0]; hy = [y - .03, .45, .62, .78, t.yk(zk), t.yk(zk) + .16, t.yr(zk) - .12, t.yr(zk) - .03]; [tup([((s * (kabuk(q, zk, s) - d), q, zk), (s, 0, 0), (0, 0, 1)) for q in hy], oval(a_, b_, r_, 1), m_) for d, a_, b_, r_, m_ in ((.063, .007, .035, .006, "Boya"), (.090, .021, .040, .014, "IcKaplama"))]


def pivotlar(ad, t, g, ort):
    """ort: parçanın orta noktası (menteşesi olmayanlar için)."""
    p = PLAN[ad]; kz = t.on_cam[0] + .02; o = dict(Kaput=(0, t.yc(kz), kz), Bagaj=(0, t.yc(p["bagaj_z"]), p["bagaj_z"]))
    for i, (z0, z1) in enumerate(t.kapilar): x = t.wk(z1) - .04; o[KAPILAR[i][0]] = (x, 0, z1 - .02); o[KAPILAR[i][1]] = (-x, 0, z1 - .02)
    return {a: o.get(a, tuple(q)) for a, q in ort.items()}
