"""AMBULANS: DAÜ Sağlık Merkezi'nin aracı. Uzun şasi, yüksek tavan, beyaz van; biri kalın biri ince iki kırmızı şerit.
Ölçü ve tarif 2020 broşürü ile sağlık merkezi sayfasındaki fotoğraflardan. Üretici adı ve logosu yok, plaka uydurma.

    blender -b --factory-startup -P ambulans.py -- aktar              Models/Ambulans.fbx ve Ambulans.txt
    blender -b --factory-startup -P ambulans.py -- <klasör> on yan    önizleme (BAKIS adları, boşsa hepsi)

Mesh adları Panelvan düzenindedir. Fazlası:
    Ambulans_Tepe               tepe lambaları ve projektörler (AracKur'da ek: park çiziminde de görünür)
    Ambulans_Isik1, _Isik2      yanan mavi yüzler, malzemesi MaviIsik: sırayla açılıp kapatılır
    Ambulans_TamponOn, _TamponArka, _AynaSag, _AynaSol    kopabilen parçalar (txt'de Parca_ satırları)
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaporta import *
import kaporta, panel
from types import SimpleNamespace
P = kaporta.P; cikartma = kaporta.cikartma; AD = "Ambulans"

# ------------------------------------------------------------------ ölçüler (orijin iki dingilin ortası, yerde)
DG, TR, LW, ARK = 1.785, .335, .21, .425       # yarım dingil, teker yarıçapı ve eni, çamurluk ağzı
Z1, Z0 = 2.56, -2.66                           # kesitli gövdenin iki ucu; burun ve arka yüz bunların dışında
yb = Egri((-2.7, .44), (-1.9, .38), (1.6, .36), (2.2, .37), (2.56, .40))
yc = Egri((-2.66, 2.26), (-2.58, 2.35), (-2.35, 2.405), (-1, 2.425), (.10, 2.42), (.48, 2.385), (.74, 2.27), (.98, 2.055), (1.78, 1.375), (1.88, 1.325), (2.1, 1.235), (2.35, 1.115), (2.50, 1.02), (2.56, .965))
yr = Egri((-2.66, 2.17), (-2.58, 2.24), (-2.35, 2.285), (-1, 2.30), (.10, 2.295), (.48, 2.26), (.74, 2.17), (.98, 2.005), (1.78, 1.345), (1.88, 1.30), (2.1, 1.205), (2.35, 1.085), (2.50, .985), (2.56, .93))
yg = Egri((-2.66, 1.98), (.30, 2.00), (.74, 1.965), (.98, 1.90), (1.78, 1.31), (1.88, 1.27), (2.1, 1.17), (2.35, 1.05), (2.56, .895))
yk = Egri((-2.66, 1.30), (.9, 1.30), (1.5, 1.275), (1.78, 1.235), (2.1, 1.12), (2.35, 1.00), (2.56, .85))
wr = Egri((-2.66, .70), (-2.4, .735), (.10, .735), (.60, .725), (.98, .715), (1.78, .775), (2.1, .76), (2.56, .66))
wg = Egri((-2.66, .865), (-2.4, .895), (.30, .895), (.74, .865), (.98, .825), (1.78, .855), (2.1, .84), (2.56, .75))
wb = Egri((-2.66, .945), (-2.4, .965), (1.2, .965), (1.78, .945), (2.2, .90), (2.56, .80))
wk = Egri((-2.66, .955), (-2.4, .985), (1.4, .985), (2.0, .965), (2.3, .93), (2.56, .855))
t = SimpleNamespace(r=TR, lw=LW, wk=wk, wb=wb, yk=yk)

SERIT = ((1.10, 1.22, 1.98, 1.80), (.94, .99, 2.26, 2.21))                         # alt, üst, öndeki uç (alt, üst köşe)
KAPI = [(.24, .53), (.275, .475), (1.29, .475), (1.345, .55), (1.40, .68), (1.485, .80), (1.55, 1.0), (1.60, 1.27), (1.61, 1.335), (.905, 1.93), (.83, 1.955), (.28, 1.955), (.24, 1.92)]
KCAM = [(.325, 1.365), (1.545, 1.345), (.895, 1.885), (.835, 1.905), (.325, 1.905)]
SAGCAM = ((-2.46, -1.94), (-1.86, -.90), (-.71, .11))                              # sağ yan: iki sabit, bir sürgülü
SURGU = (-.82, .20)
PLAKA, YAZI = "VB 417", "DosemeMavi"


def kesit(z):
    b, k, g, r, c = yb(z), yk(z), yg(z), yr(z), yc(z); w = min(1, max(0, (z - .5) / .5)); m = min(.84, k - .12)
    return [(0, b, 0, 0), (wk(z) - .13, b, .06, 0), (wk(z) - .012, b + .13, .09, 0), (wk(z), m, .03, .003), (wb(z), k, .07 - .04 * w, .008), (wg(z), g, .10 - .06 * w, .010), (wr(z), r, .13 - .07 * w, (c - r) / 4), (0, c, 0, 0)]


def sekil(v):   # çamurluk ağzında ince sac dudağı
    for zc in (DG, -DG): d = np.hypot(v[:, 2] - zc, v[:, 1] - TR); v[:, 0] += .016 * np.exp(-((d - ARK - .02) / .06) ** 2) * (np.abs(v[:, 0]) > .6) * np.clip((TR + ARK + .2 - v[:, 1]) / .1, 0, 1) * np.sign(v[:, 0])
    return v


def govde(q=0):
    ince = q == 0; zl = list(np.arange(Z0, Z1, (.155, .33, .7)[q])) + [Z1] + ([z for e in (yc, yk) for z in e.x] if q < 2 else [.10, .98, 1.78, -2.45]); zl = sorted(zl); zl = [z for i, z in enumerate(zl) if i == 0 or z - zl[i - 1] > (.035 if q < 2 else .1) or z in (.98, 1.78)]
    g = Govde.kesitten(zl, kesit, on=(.11, .70, 3.4, (6, 3, 2)[q], Egri((.3, .8), (.5, .98), (.72, 1), (.88, .92), (1, .62), (1.2, .5))), arka=(.055, 1.35, 9, (4, 2, 1)[q], None), sekil=sekil, yay=(3, 1, 1)[q], ara=([1, 1, 1, 2, 2, 1, 4], [1, 1, 1, 1, 2, 1, 3], [1, 1, 1, 1, 1, 1, 2])[q])
    n = 26 if ince else 12; S = dict(esik=.12, yalniz="Boya")
    g.kes([(-3, -1), (3, -1), (3, .455), (-3, .47)], "yan", mat="Plastik", esik=0); g.boya("Siyah", lambda m, nn: nn[:, 1] < -.6)
    for zc in (DG, -DG): g.kes(daire(zc, TR, ARK, n), "yan", mat="Bosluk", alan=(0, .45, 9), esik=.02)
    # şeritler: yanlarda ve arkada kesintisiz
    for a, b, za, zb in SERIT: g.kes([(-3, a), (za, a), (zb, b), (-3, b)], "yan", mat="Kirmizi", yalniz="Boya", esik=.3); g.kes(dik(-.01, a, 1.2, b), "arka", mat="Kirmizi", yalniz="Boya", esik=.3)
    # ön cam, sürücü ve yolcu camı, arka kapı camları: siyah fitil içinde
    def oncam(p): zz = np.linspace(.985 + p, 1.765 - p, 5 if ince else 3); return [(0, zz[0])] + [(wr(z) - .02 - p, z) for z in zz] + [(0, zz[-1])]
    g.kes(oncam(0), "ust", mat="SiyahParlak", yalniz="Boya", esik=.12); g.kes(oncam(.035), "ust", mat="Cam", esik=.12)
    kc = yuvarla(KCAM, [.05, .02, .04, .04, .05], 3 if ince else 1); g.kes(genislet(kc, .026), "yan", mat="SiyahParlak", **S); g.kes(kc, "yan", mat="Cam", esik=.12, alan=(0, .3, 9))
    ac = yuvarla([(.085, 1.40), (.755, 1.40), (.73, 1.89), (.085, 1.89)], .075, 4 if ince else 1); g.kes(genislet(ac, .026), "arka", mat="SiyahParlak", yalniz=("Boya", "Kirmizi"), esik=.2); g.kes(ac, "arka", mat="Cam", esik=.2)
    # ön yüz: oval ızgara, dış ucu turuncu sinyalli far
    iz_ = yuvarla([(-.01, .795), (.33, .80), (.40, .865), (.345, .935), (-.01, .94)], [0, .05, .06, .05, 0], 4 if ince else 1); g.kes(iz_, "on", mat="Derz", esik=.05, alan=(2, 2, 9))
    f = yuvarla(iz(32, FAR), .02, 3 if ince else 1); g.kes(f, 32, mat="FarKoyu", esik=.05)
    if q < 2: g.kes(iz(32, SINYAL), 32, mat="Sinyal", yalniz="FarKoyu", esik=.03) if q else None
    if ince:
        g.kes(genislet(f, -.014), 32, mat="FarIc", yalniz="FarKoyu", esik=.05); g.kes(iz(32, SINYAL), 32, mat="Sinyal", yalniz="FarIc", esik=.03); g.cizgi([(1.165, 1.34), (1.10, 1.72)], "yan", .030, "SiyahParlak", yalniz="Cam", esik=.1); Y = dict(yalniz=("Boya", "Kirmizi", "SiyahParlak", "Plastik"))
        g.derz(KAPI, "yan", .009, alan=(0, .3, 9), **Y)
        g.cizgi([(0, 1.80), (.60, 1.80), (.775, 1.86), (.80, 2.1), (.74, 2.50)], "ust", .009, yalniz="Boya", esik=.3); g.cizgi([(-.01, .985), (.40, .975), (.72, 1.0)], "on", .008, yalniz="Boya", esik=.02, alan=(2, 2.2, 9))   # kaput
        g.cizgi([(.004, .50), (.004, 2.14)], "arka", .010, **Y); g.cizgi([(-.01, 2.145), (.58, 2.14), (.735, 2.06), (.825, 1.88), (.872, 1.30), (.872, .53), (-.01, .52)], "arka", .009, esik=.1, alan=(2, -9, -2.5), **Y)   # arka kapılar
        g.cizgi([(-2.55, .735), (-DG - ARK - .02, .735)], "yan", .006, "Gri", yalniz="Boya"); g.cizgi([(-DG + ARK + .02, .735), (.22, .735)], "yan", .006, "Gri", yalniz="Boya"); g.cizgi([(-2.60, 2.005), (.75, 2.005), (.96, 1.94)], "yan", .012, "Gri", yalniz="Boya", esik=.1)   # etek kırığı, yağmur oluğu
    return g


FAR = [(.445, .785, 2.68), (.475, .965, 2.60), (.80, .985, 2.44), (.905, .955, 2.27), (.925, .835, 2.27), (.82, .775, 2.60)]
SINYAL = [(.775, .74, 2.64), (.765, 1.02, 2.48), (1.0, 1.02, 2.1), (1.02, .74, 2.1)]


def sagcam(g, q):
    """Yalnız sağ yan: iki sabit cam, sürgü kapı ve onun iki gözlü sürgülü camı. Aynalanmış gövdeye uygulanır."""
    A = dict(alan=(0, .3, 9))
    for a, b in SAGCAM: c = yuvarla(dik(a, 1.42, b, 1.945), .07, 4 if q == 0 else 1); g.kes(genislet(c, .026), "sag", mat="SiyahParlak", yalniz="Boya", esik=.12, **A); g.kes(c, "sag", mat="Cam2", esik=.12, **A)
    if q: g.mat[g.mat == "Cam2"] = "Cam"; return
    a, b = SAGCAM[2]; m = (a + b) / 2 - .02; g.kes(dik(m - .012, 1.40, m + .012, 1.96), "sag", mat="SiyahParlak", yalniz="Cam2", esik=.1, **A)
    s0, s1 = SURGU; g.derz([(s0, .53), (s0 + .03, .475), (s1 - .03, .475), (s1, .53), (s1, 1.90), (s1 - .05, 1.955), (s0 + .05, 1.955), (s0, 1.90)], "sag", .009, yalniz=("Boya", "Kirmizi", "Plastik"), **A)
    g.gom("Cam2", .010); g.mat[g.mat == "Cam2"] = "Cam"


# ------------------------------------------------------------------ yüzeye oturan yazı, süpürme, küçük parçalar
def silindir(a, b, r, mat, r2=None, n=12): M, L = P._yon(np.array(a, float), b); r2 = r if r2 is None else r2; P.torna([(0, 0), (r, 0), (r2, L), (0, L)], mat, n=n if KAL[0] == 0 else max(6, n // 2), M=M)   # kiti yuvarlak kenarlı, burada yüz sayısı önemli


def yuzle(p, mat, bak):
    """panel.parca, ama içinde bulunulan yer(...) dönüşümüyle."""
    M = P._yigin[-1]; panel.parca(np.asarray(p, float) @ M[:3, :3].T + M[:3, 3], mat, M[:3, :3] @ np.asarray(bak, float))


_fontlar = {}
def sadelestir(me, tol):
    """Harf dış çizgilerini tol (em) sapmayla seyreltip yeniden doldurur: küçük yazıda üçgen yarıya iner."""
    from mathutils.geometry import tessellate_polygon
    say = {}
    yer3 = {}; no = [yer3.setdefault((round(v.co.x, 4), round(v.co.y, 4)), len(yer3)) for v in me.vertices]; K = [np.array(p) for p in yer3]
    for p in me.polygons:
        q = [no[i] for i in p.vertices]
        for a, b in zip(q, q[1:] + q[:1]):
            if a != b: say[a, b] = 1
    son = {}; [son.setdefault(a, []).append(b) for a, b in say if (b, a) not in say]; hat = []
    while son:
        a = next(iter(son)); h = [a]
        while h[-1] in son: b = son[h[-1]].pop(); son.pop(h[-1]) if not son[h[-1]] else None; h.append(b)
        hat.append([K[i] for i in h[:-1]])
    def dp(P):
        if len(P) < 3: return P
        d = P[-1] - P[0]; L = np.linalg.norm(d) or 1; u = [abs(d[0] * (p - P[0])[1] - d[1] * (p - P[0])[0]) / L for p in P[1:-1]]; i = int(np.argmax(u)) + 1; return [P[0], P[-1]] if u[i - 1] < tol else dp(P[:i + 1])[:-1] + dp(P[i:])
    o = []
    for h in hat: i = int(np.argmax([np.linalg.norm(p - h[0]) for p in h])); q = dp(h[:i + 1])[:-1] + dp(h[i:] + h[:1])[:-1]; (o.append(np.array(q)) if len(q) > 2 else None)
    dis = [h for h in o if alan2(h) > 0]; delik = {i: [] for i in range(len(dis))}; F = []
    for h in o:   # her delik, kendisini saran en küçük harf çizgisine ait
        if alan2(h) < 0: i = min((i for i, a in enumerate(dis) if kaporta._icinde(a, h[:1])[0]), key=lambda i: alan2(dis[i]), default=None); (delik[i].append(h) if i is not None else None)
    for i, a in enumerate(dis): g = [a, *delik[i]]; duz = [p for h in g for p in h]; F += [[tuple(duz[k]) for k in t] for t in tessellate_polygon([[Vector((*p, 0)) for p in h] for h in g])]
    return F


def yaz(metin, en, mat, yer_, kalin=.010, egik=0., ayna_=False, cozum=1, aralik=1.0, sade=0):
    """Geometriyle yazı: doku gerektirmez, uzaktan da keskin durur. yer_(u, v) -> gövde üstündeki nokta ve dışarı bakan yön. en: yazının genişliği (m)."""
    import glob
    f = _fontlar.get(0) or _fontlar.setdefault(0, bpy.data.fonts.load(glob.glob(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Inter.woff2"))[0])); c = bpy.data.curves.new("y", "FONT"); c.body = metin; c.font = f; c.size = 1; c.offset = kalin; c.resolution_u = cozum; c.space_character = aralik; o = bpy.data.objects.new("y", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); al = lambda: bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me = al()
    if "H" not in _fontlar: c.body = "H"; bpy.context.view_layer.update(); _fontlar["H"] = max(p.co.y for p in al().vertices)
    pol = [[(me.vertices[i].co.x, me.vertices[i].co.y) for i in p.vertices] for p in me.polygons] if not sade else sadelestir(me, sade)
    u = np.array([(a + b * egik, b) for p in pol for a, b in p]); lo, hi = u.min(0), u.max(0); s = en / (hi[0] - lo[0]); u = (u - np.array([(lo[0] + hi[0]) / 2, _fontlar["H"] / 2])) * s; u[:, 0] *= -1 if ayna_ else 1; Q = iter([yer_(*p) for p in u])
    for p in pol: q = [next(Q) for _ in p]; yuzle([a for a, _ in q], mat, q[0][1])
    bpy.data.objects.remove(o)


def yuzey(g, yon, m, y, pay=.0035):
    """yaz() için: gövdenin sag, sol, on ya da arka yüzünde (m, y) merkezli düzlem. Yazı bakana göre soldan sağa akar."""
    d = dict(sag=(1, 0, 0), sol=(-1, 0, 0), on=(0, 0, 1), arka=(0, 0, -1))[yon]; d = np.array(d, float)
    def f(u, v): p = {"sag": (4, y + v, m + u), "sol": (-4, y + v, m - u), "on": (m - u, y + v, 9), "arka": (m + u, y + v, -9)}[yon]; h, n = g.isin(p, -d); return h + d * pay, d
    return f


def supur(yol, profil, mat, kapak=True):
    """Tampon: profil [(dışarı, y)] plandaki yol [(x, z)] boyunca süpürülür. Yol soldan sağa, dışı yolun solunda kalır."""
    Y = [np.array(p, float) for p in yol]; H = []
    for i, p in enumerate(Y):
        a = Y[min(i + 1, len(Y) - 1)] - Y[max(i - 1, 0)]; a /= np.linalg.norm(a); n = np.array([-a[1], a[0]]); H.append([(p[0] + n[0] * o, y, p[1] + n[1] * o) for o, y in profil])
    k = len(P._P["v"]); m = len(profil); P._P["v"] += [q for h in H for q in h]; F = [[k + i * m + j, k + i * m + j + 1, k + (i + 1) * m + j + 1, k + (i + 1) * m + j] for i in range(len(Y) - 1) for j in range(m - 1)] + ([[k + j for j in range(m)][::-1], [k + (len(Y) - 1) * m + j for j in range(m)]] if kapak else [])
    for q in F: P._P["f"].append(q); P._P["m"].append(mat); P._P["uv"].append(None)


def tampon_on(q=0):
    yol = [(-.985, 2.22), (-.985, 2.40), (-.93, 2.56), (-.76, 2.675), (-.40, 2.735), (0, 2.75), (.40, 2.735), (.76, 2.675), (.93, 2.56), (.985, 2.40), (.985, 2.22)]
    if q == 2: yol = yol[::2]
    supur(yol, [(-.12, .74), (-.01, .755), (.022, .725), (.030, .60), (.022, .455), (-.03, .415), (-.12, .42)] if q == 0 else [(-.12, .74), (.02, .74), (.02, .43), (-.12, .42)], "Plastik")
    if q: kutu((0, .60, 2.785), (.50, .11, .01), "Beyaz", r=0); return
    supur(yol, [(.024, .628), (.040, .616), (.040, .596), (.024, .584)], "PlastikAcik", False); kutu((0, .475, 2.772), (.95, .045, .02), "Derz", r=.006, seg=1); [kutu((s * .62, .50, 2.722), (.20, .075, .03), "Derz", r=.01, seg=1, rot=(0, s * 14, 0)) for s in (-1, 1)]
    plaka((0, .575, 2.796), 0)


def tampon_arka(q=0):
    yol = [(.985, -2.25), (.985, -2.58), (.93, -2.71), (.70, -2.745), (0, -2.75), (-.70, -2.745), (-.93, -2.71), (-.985, -2.58), (-.985, -2.25)]; supur(yol, [(-.10, .655), (0, .67), (.03, .64), (.03, .49), (0, .455), (-.10, .455)] if q == 0 else [(-.10, .66), (.03, .66), (.03, .46), (-.10, .455)], "Plastik")
    kutu((0, .672, -2.80), (1.30, .022, .17), "Metal", r=.006, seg=1)   # alüminyum basamak
    if q: return
    for i in range(12): kutu((-.60 + i * 1.2 / 11, .686, -2.80), (.012, .006, .14), "Jant", r=0, rot=(0, 38 if i % 2 else -38, 0))
    for s in (-1, 1): kutu((s * .80, .60, -2.785), (.10, .075, .012), "BeyazMat", r=.004, seg=1); kutu((s * .955, .56, -2.60), (.05, .06, .09), "Stop", r=.01, seg=1)


def plaka(c, don):
    """Önde beyaz, arkada sarı KKTC plakası."""
    with yer(*c, don=don): kutu((0, 0, 0), (.50, .115, .012), "Siyah", r=.004, seg=1); kutu((0, 0, .004), (.486, .101, .008), "Beyaz" if don == 0 else "Sari", r=.003, seg=1); yaz(PLAKA, .39, "Siyah", lambda u, v: ((-u, v, .0095), (0, 0, 1)), .014)


def ayna(s, q=0):
    """Dik, iri siyah dış ayna."""
    x, y, z = s * (wb(1.43) + .135), 1.52, 1.47
    if q == 0: boru([(s * (wb(1.45) - .03), 1.36, 1.47), (s * (wb(1.45) + .05), 1.40, 1.475), (x - s * .02, 1.42, z)], .018, "Siyah", n=6, ara=2); boru([(s * (wb(1.45) - .06), 1.60, 1.30), (s * (wb(1.45) + .03), 1.62, 1.40), (x - s * .02, 1.60, z)], .013, "Siyah", n=5, ara=2); kutu((s * (wb(1.45) + .004), 1.37, 1.46), (.03, .10, .14), "Siyah", r=.012, seg=1)
    else: kutu((s * (wb(1.45) + .03), 1.42, 1.47), (.14, .04, .04), "Siyah", r=0)
    kutu((x, y, z), (.185, .30, .105), "Siyah", r=.036, seg=2 if q == 0 else 1, rot=(0, s * 10, 0)); kutu((x - s * .008, y + .035, z - .053), (.15, .175, .008), "Ayna", r=.006, seg=1, rot=(0, s * 10, 0))
    if q == 0: kutu((x - s * .008, y - .095, z - .053), (.15, .06, .008), "Ayna", r=.006, seg=1, rot=(0, s * 10, 0))


def teker():
    """Dış yüzü +x: gri, çok kollu sac kapak."""
    r, o, rot = TR, LW / 2, (0, 0, -90); R = r * .66; n = 20
    torna([(R, -o + .006), (r - .026, -o), (r, -o + .030), (r, -.008), (r - .008, 0), (r, .008), (r, o - .030), (r - .010, o - .008), (r - .034, o), (R, o - .002), (R, -o + .006)], "Lastik", n=n, rot=rot)   # torna açık uçları kapatır: lastik kapalı halka, kapak içeriden başlar
    torna([(0, -o + .02), (R + .004, -o + .02)], "Siyah", n=n, rot=rot); torna([(0, o - .03), (R + .012, o - .03), (R + .012, o - .004), (R + .006, o + .012), (R - .012, o + .008), (R - .020, o - .018), (R * .60, o - .003), (R * .36, o + .010), (R * .30, o + .021), (0, o + .022)], "Jant", n=n, rot=rot)
    for i in range(12):   # kollar arasındaki koyu yarıklar
        with yer(0, 0, 0, rx=i * 30): yuzle([(o - .0125, R * .87, -.027), (o - .0125, R * .87, .027), (o + .0045, R * .50, .014), (o + .0045, R * .50, -.014)], "Derz", (1, 0, 0))
    for i in range(6): a = i / 6 * math.tau; yuzle([(o + .0245, math.cos(a) * R * .22 + .011 * math.sin(k * math.tau / 6), math.sin(a) * R * .22 + .011 * math.cos(k * math.tau / 6)) for k in range(6)], "Metal", (1, 0, 0))
    torna([(R * .12, o + .018), (R * .12, o + .032), (0, o + .034)], "JantKoyu", n=10, rot=rot)


def stop(s, sis=0, yalniz=None):
    """Arka köşedeki dikey lamba: kırmızı, turuncu, beyaz, kırmızı."""
    for y0, y1, m in ((1.065, 1.215, "Stop"), (.975, 1.06, "Sinyal"), (.90, .97, "GeriVites"), (.80, .895, "Stop")):
        if yalniz is None or m == yalniz: kutu((s * .905, (y0 + y1) / 2, -2.665), (.125 + sis, y1 - y0 + sis, .10 + sis), m, r=.012, seg=1)
    if yalniz is None: kutu((s * .902, 1.007, -2.655), (.120, .425, .095), "StopKoyu", r=0)


# ------------------------------------------------------------------ gövdeye takılanlar
def ekler(q, g):
    s_ = (-1, 1); h = lambda s, y, z: g.isin((s * 4, y, z), (-s, 0, 0))[0]
    for s in s_:
        stop(s) if q < 2 else kutu((s * .905, 1.007, -2.665), (.13, .42, .10), "Stop", r=0)
        if q < 2: [kutu(h(s, 2.13, z), (.045, .05, .14), "Sinyal", r=.012, seg=1, rot=(0, 0, s * 30)) for z in (.56, -2.40)]   # tavan köşe işaretleri
    kutu((0, .43, 0), (1.5, .10, 2 * DG - .9), "Siyah", r=0)
    if q == 1:
        for y in (.835, .87, .905): kutu((0, y, 2.675), (.66, .012, .02), "PlastikAcik", r=0)
        yaz("AMBULANS", 1.20, "Kirmizi", yuzey(g, "arka", 0, 2.022, .006), .012, .20, sade=.03)
        for yon in ("sag", "sol"): f = yuzey(g, yon, -1.45, 1.335, .008); [panel.parca([f(*p)[0] for p in ((a, -.03), (b, -.03), (b, .03), (a, .03))], YAZI, f(a, 0)[1]) for a, b in ((-.66, -.40), (-.36, .08), (.12, .66))]
        kutu((h(1, 1.055, -1.5)[0] + .004, 1.045, -1.55), (.02, .035, 1.45), "PlastikAcik", r=0)
    if q: return
    # ızgara dilimleri, kaputta dikiz aynasından okunan ters yazı
    for i, y in enumerate((.825, .848, .871, .894, .917)): w = (.335, .365, .378, .362, .335)[i]; k = [g.isin((x, y, 9), (0, 0, -1))[0] + [0, 0, .008] for x in np.linspace(-w, w, 7)]; boru(k, .0055, "PlastikAcik", n=4, ara=1)
    kc = yuvarla([(-.345, .935), (-.40, .865), (-.33, .80), (.33, .80), (.40, .865), (.345, .935)], .05, 3); boru([g.isin((x, y, 9), (0, 0, -1))[0] + [0, 0, .004] for x, y in kc], .009, "Boya", n=5, ara=1, kapali=True)
    def kaput(u, v): z = 2.13 - v * .93; H, n = g.isin((-u, 4, z), (0, -1, 0)); return H + n * .004, (0, 1, .3)
    yaz("AMBULANS", 1.02, "Kirmizi", kaput, .014, 0, True)
    # yan yazılar (iki dilde), arkada eğik AMBULANS
    for yon in ("sag", "sol"): yaz("Doğu Akdeniz Üniversitesi", 1.24, YAZI, yuzey(g, yon, -1.50, 1.336), .010, sade=.022); yaz("Eastern Mediterranean University", 1.04, YAZI, yuzey(g, yon, -1.50, 1.257), .010, sade=.035)
    yaz("AMBULANS", 1.20, "Kirmizi", yuzey(g, "arka", 0, 2.022), .016, .20)
    for s in s_:
        # far içi: yansıtıcı ve mercek
        for x, y, r in ((.60, .872, .070), (.515, .868, .045)): H, n = g.isin((s * x, y, 9), (0, 0, -1)); d = math.degrees(math.atan2(n[0], n[2])); top(H - n * .006, (r, r, .026), "Krom", n=10, rot=(0, d, 0)); top(H + n * .010, (r * .66, r * .66, .018), "FarMercek", n=8, rot=(0, d, 0))
        H = h(s, .995, 2.22); top(H, (.016, .020, .032), "Sinyal", n=8)                                        # çamurluk sinyali
        # silecek
        x0 = -.62 if s < 0 else .02; a, na = g.isin((x0, 4, 1.80), (0, -1, 0)); b, nb = g.isin((x0 + .55, 4, 1.62), (0, -1, 0)); boru([a + na * .012, (a + b) / 2 + na * .035, b + nb * .016], .008, "Siyah", n=5, ara=2); c, nc = g.isin((x0 + .12, 4, 1.72), (0, -1, 0)); e, ne = g.isin((x0 + .62, 4, 1.56), (0, -1, 0)); boru([c + nc * .012, e + ne * .012], .009, "Siyah", n=4, ara=1)
        # arka kapı: menteşe, kol, dikey havalandırma, paçalık
        for y in (.76, 1.38): kutu((s * .915, y, -2.70), (.085, .055, .045), "Beyaz", r=.01, seg=1); kutu((s * .872, y, -2.722), (.02, .04, .012), "Derz", r=0)
        kutu((s * .955, 1.72, -2.60), (.02, .40, .075), "Siyah", r=.02, seg=2); kutu((s * .968, 1.72, -2.60), (.012, .34, .03), "Derz", r=.006, seg=1)
        kutu((s * .86, .28, -DG - ARK - .06), (.24, .26, .012), "Siyah", r=0); kutu((s * .84, .30, DG - ARK - .06), (.22, .20, .012), "Siyah", r=0)
        # iki göz arası çıta ve alt eşik
        kutu((s * (wk(-.2) - .03), .435, -.2), (.05, .05, 2 * DG - 2 * ARK - .1), "Siyah", r=.012, seg=1)
        for zc in (DG, -DG):
            kutu((s * .52, TR + .14, zc), (.06, .60, .90), "Siyah", r=0); A_ = [math.radians(-14 + 208 * i / 9) for i in range(10)]; R = ARK + .012
            for a, b in zip(A_, A_[1:]): panel.parca([(s * x, TR + R * math.sin(w), zc + R * math.cos(w)) for x, w in ((.50, a), (wk(zc) - .012, a), (wk(zc) - .012, b), (.50, b))], "Siyah", (0, -math.sin((a + b) / 2), -math.cos((a + b) / 2)))
    kutu((.075, 1.30, -2.722), (.045, .15, .022), "Siyah", r=.012, seg=1); silindir((.07, 1.045, -2.70), (.07, 1.045, -2.726), .024, "Siyah", n=10); plaka((-.44, .80, -2.735), 180); [kutu((x, .895, -2.735), (.055, .03, .03), "Siyah", r=.006, seg=1) for x in (-.52, -.36)]
    # sürgü kapı kolu ve rayı (sağ), yolcu kapısı kolu ve yakıt kapağı (sol)
    kapi_kolu(1, SURGU[1] - .09, g); H = h(1, 1.045, -1.5); kutu((H[0] + .004, 1.045, -1.58), (.022, .038, 1.44), "PlastikAcik", r=.008, seg=1); kutu((H[0] + .014, 1.045, -1.58), (.010, .012, 1.42), "Derz", r=0); kutu((H[0] + .012, 1.045, -.835), (.026, .05, .045), "Siyah", r=.008, seg=1)
    kapi_kolu(-1, .33, g); H = h(-1, .84, .02); silindir(H + [.010, 0, 0], H - [.012, 0, 0], .070, "Siyah", n=16); silindir(H - [.010, 0, 0], H - [.024, 0, 0], .030, "Plastik", n=10)
    # tavan kaburgaları, anten, egzoz
    for z in np.linspace(-2.18, .02, 9): k = [(x, g.isin((x, 4, z), (0, -1, 0))[0][1] + .001, z) for x in (-.80, -.74, -.66, -.35, .35, .66, .74, .80)]; boru(k, .013, "Boya", n=4, ara=1)
    boru([(.62, g.isin((.62, 4, .45), (0, -1, 0))[0][1], .45), (.62, 2.62, .32)], .005, "Siyah", n=4, ara=1); boru([(-.55, .30, -1.2), (-.62, .30, -2.3), (-.62, .29, -2.72)], .030, "Metal", n=7, ara=1)


def kapi_kolu(s, z, g):
    """Dik, gömme siyah kol; altında kilit."""
    H = g.isin((s * 4, 1.30, z), (-s, 0, 0))[0]; kutu(H, (.022, .15, .052), "Siyah", r=.010, seg=1); kutu(H + [s * .012, 0, 0], (.016, .11, .026), "Plastik", r=.007, seg=1); H = g.isin((s * 4, 1.045, z), (-s, 0, 0))[0]; silindir(H - [s * .006, 0, 0], H + [s * .007, 0, 0], .018, "Siyah", n=8)


# ------------------------------------------------------------------ içerisi
def ic():
    B, Z = "BeyazMat", "Zemin"
    kutu((0, .56, -.55), (1.80, .04, 4.0), Z, r=0); [kutu((s * .72, .87, -DG), (.34, .14, .92), "IcAcik", r=.04, seg=1) for s in (-1, 1)]
    # sürücü bölümü: torpido, gösterge, vites, koltuklar
    kutu((0, 1.10, 1.52), (1.76, .34, .40), "Plastik", r=.07, seg=2); kutu((0, 1.285, 1.60), (1.70, .05, .36), "Siyah", r=.02, seg=1); kutu((.42, 1.315, 1.42), (.44, .11, .20), "Plastik", r=.04, seg=1); kutu((.42, 1.31, 1.315), (.34, .08, .008), "Metal", r=0, rot=(-14, 0, 0)); kutu((.42, 1.31, 1.312), (.31, .062, .008), "Ekran", r=0, rot=(-14, 0, 0))
    kutu((0, 1.13, 1.315), (.24, .17, .012), "Siyah", r=.006, seg=1); kutu((0, 1.17, 1.306), (.18, .05, .008), "Ekran", r=0); [kutu((-.07 + i * .07, 1.09, 1.306), (.03, .03, .012), "Kirmizi" if i == 1 else "Metal", r=.004, seg=1) for i in range(3)]; boru([(.10, 1.0, 1.36), (.12, 1.10, 1.20), (.12, 1.17, 1.16)], .012, "Siyah", n=6, ara=2); top((.12, 1.19, 1.155), (.026, .030, .026), "Siyah", n=8)
    kutu((0, .72, .95), (1.70, .28, .9), "IcKaplama", r=0)
    for x, w in ((.42, .52), (-.36, .92)):
        kutu((x, .90, .58), (w, .16, .50), "Doseme", r=.05, seg=1); kutu((x, 1.24, .31), (w, .64, .13), "Doseme", r=.05, seg=1, rot=(-10, 0, 0)); kutu((x, .985, .58), (w * .62, .012, .40), "DosemeKoyu", r=0)
        for dx in ((0,) if w < .6 else (-.23, .23)): kutu((x + dx, 1.66, .235), (.24, .17, .08), "Doseme", r=.03, seg=1); kutu((x + dx, 1.25, .382), (.05, .52, .008), "DosemeKoyu", r=0, rot=(-10, 0, 0))
    kutu((-.18, 1.16, .10), (.02, .02, .02), "Metal", r=0)
    # ara bölme: ortasında geçiş penceresi
    for c, s in (((0, 1.00, .14), (1.76, .84, .03)), ((0, 2.05, .14), (1.40, .32, .03)), ((-.62, 1.66, .14), (.56, .48, .03)), ((.62, 1.66, .14), (.56, .48, .03))): kutu(c, s, "PlastikAcik", r=0)
    # sedye: tekerlekli ayak, mavi yatak, yükseltilmiş baş, kemer
    with yer(.16, .58, -1.05):
        for s in (-1, 1): boru([(s * .24, .12, .78), (s * .24, .34, .10), (s * .24, .12, -.62)], .014, "Metal", n=5, ara=1); boru([(s * .24, .36, .90), (s * .24, .36, -.98)], .016, "Metal", n=5, ara=1); [silindir((s * .225, .05, z), (s * .265, .05, z), .05, "Siyah", n=8) for z in (.78, -.62)]; boru([(s * .29, .40, .30), (s * .30, .56, .22), (s * .30, .56, -.18), (s * .29, .40, -.26)], .010, "Krom", n=4, ara=1)
        kutu((0, .42, .28), (.50, .09, 1.28), "DosemeMavi", r=.035, seg=1); kutu((0, .53, -.62), (.50, .09, .66), "DosemeMavi", r=.035, seg=1, rot=(26, 0, 0)); kutu((0, .69, -.80), (.40, .09, .26), B, r=.04, seg=2, rot=(26, 0, 0)); kutu((0, .475, .52), (.52, .02, .70), B, r=.01, seg=1); [kutu((0, .478, z), (.53, .022, .05), "SariTutamac", r=.004, seg=1) for z in (.05, .62)]
    # sol duvar: ilaç dolabı, tezgâh, monitör; ara bölmede oksijen tüpleri
    with yer(-.70, .58, -1.12):
        kutu((0, .53, 0), (.34, .62, 2.2), B, r=.012, seg=1); kutu((.01, .855, 0), (.37, .03, 2.22), "PlastikAcik", r=.008, seg=1); kutu((0, 1.20, 0), (.24, .38, 2.2), B, r=.012, seg=1)
        for i in range(5): z = -.88 + i * .44; kutu((.174, .53, z), (.008, .54, .40), "IcAcik", r=.003, seg=1); kutu((.184, .62, z + .14), (.014, .12, .016), "Metal", r=0); kutu((.124, 1.20, z), (.008, .32, .40), "CamOpak" if i % 2 else "IcAcik", r=.003, seg=1)
        kutu((.03, .955, .62), (.20, .17, .30), "PlastikAcik", r=.02, seg=1); kutu((.132, .965, .62), (.008, .12, .22), "Ekran", r=0); kutu((.137, .98, .62), (.004, .012, .18), "Turkuaz", r=0); kutu((.05, .945, -.30), (.16, .14, .34), "Kirmizi", r=.03, seg=1); kutu((.132, .945, -.30), (.006, .03, .09), "Beyaz", r=0); kutu((.132, .945, -.30), (.007, .09, .03), "Beyaz", r=0)
    for x in (-.40, -.20): silindir((x, .60, .02), (x, 1.30, .02), .078, "Mavi", n=12); torna([(.078, 0), (.066, .05), (.03, .085), (0, .09)], "BeyazMat", c=(x, 1.30, .02), n=12); kutu((x, 1.42, .02), (.045, .08, .045), "Krom", r=.008, seg=1); [torna([(.083, -.02), (.083, .02)], "Siyah", c=(x, y, .02), n=12) for y in (.78, 1.18)]
    # hemşire koltuğu, tavan lambası, sarı tutamak, serum askısı
    kutu((.70, .98, -.35), (.32, .10, .42), "DosemeMavi", r=.035, seg=1); kutu((.80, 1.24, -.35), (.08, .46, .42), "DosemeMavi", r=.03, seg=1); kutu((.70, .76, -.35), (.10, .36, .10), "Metal", r=0)
    kutu((.05, 2.27, -1.1), (.26, .03, 1.8), "Gosterge", r=.01, seg=1); boru([(.38, 2.27, .0), (.38, 2.20, -.08), (.38, 2.20, -2.1), (.38, 2.27, -2.2)], .013, "SariTutamac", n=6, ara=2); boru([(.38, 2.20, -1.5), (.38, 2.05, -1.5)], .004, "Metal", n=4, ara=1); kutu((.38, 1.96, -1.5), (.10, .17, .035), "FarCam", r=.015, seg=1)


def astar(T):
    """Gövdenin iç yüzü: sade gövdenin içe alınmış, ters çevrilmiş kopyası."""
    KAL[0] = 1; g = govde(1); g.aynala(); sagcam(g, 1); KAL[0] = 0; m = g.v[g.f].mean(1); k = ~np.isin(g.mat, ["Cam", "Bosluk"]) & ((m[:, 2] < 1.0) | (m[:, 2] < 1.80) & (m[:, 1] > .95)) & (m[:, 1] > np.where((m[:, 0] < 0) & (np.abs(m[:, 2] + 1.05) < 1.1), 1.22, .60)); f = g.f[k]; V = g.v[f] - g.n[f] * .030; T.ucgen(V[:, ::-1], -g.n[f][:, ::-1], np.where(m[k, 2] > .14, "IcKaplama", "IcAcik").astype(object))


def film(g):
    """Sağ ve arka camların alt yarısındaki buzlu kaplama; üstünden içerisi görünür."""
    for a, b in SAGCAM:
        p = [g.isin((4, y, z), (-1, 0, 0))[0] - [.006, 0, 0] for z, y in dik(a + .01, 1.43, b - .01, 1.70)]; panel.parca(p, "BeyazMat", (1, 0, 0)); panel.parca([q - [.004, 0, 0] for q in p], "BeyazMat", (-1, 0, 0))
    for s in (-1, 1): p = [g.isin((s * x, y, -9), (0, 0, 1))[0] + [0, 0, .006] for x, y in dik(.095, 1.41, .745, 1.66)]; panel.parca(p, "BeyazMat", (0, 0, -1)); panel.parca([q + [0, 0, .004] for q in p], "BeyazMat", (0, 0, 1))


# ------------------------------------------------------------------ tepe lambaları
CUBUK = (0, 2.535, .22)
def tepe():
    x, y, z = CUBUK; yt = yc(z)
    for s in (-1, 1): kutu((s * .45, (yt + y) / 2 - .03, z), (.07, y - yt, .12), "Siyah", r=.012, seg=1); silindir((s * .10, y, z), (s * .60, y, z), .074, "Mavi", n=12); silindir((s * .60, y, z), (s * .675, y, z), .070, "FarCam", n=12); silindir((s * .672, y, z), (s * .690, y, z), .060, "Krom", n=12); [silindir((s * a, y, z), (s * (a + .012), y, z), .077, "Ekran", n=12) for a in (.235, .365, .495)]
    kutu((0, y - .062, z), (1.24, .034, .13), "Siyah", r=.010, seg=1); kutu((0, y, z), (.21, .12, .15), "PlastikAcik", r=.02, seg=1); [kutu((0, y - .035 + i * .023, z + .076), (.17, .008, .006), "Derz", r=0) for i in range(4)]
    # arkada mavi silindir ve iki projektör
    zt = -2.40; yt = yc(zt); silindir((.12, yt - .02, zt), (.12, yt + .035, zt), .092, "Siyah", n=12); torna([(.080, 0), (.078, .15), (.066, .185), (0, .195)], "Mavi", c=(.12, yt + .033, zt), n=16); torna([(.0815, .06), (.0815, .075)], "Ekran", c=(.12, yt + .033, zt), n=16)
    for px in (-.42, .36):
        boru([(px, yt - .04, zt - .02), (px, yt + .05, zt - .02)], .014, "Siyah", n=6, ara=1)
        with yer(px, yt + .115, zt - .05, rx=8): torna([(0, .10), (.045, .085), (.075, .03), (.086, -.02), (.080, -.03), (.070, -.024), (0, -.020)], "Krom", n=16, rot=(90, 0, 0)); torna([(.074, -.026), (.05, -.038), (0, -.042)], "FarMercek", n=14, rot=(90, 0, 0)); torna([(.088, -.022), (.088, -.008)], "Siyah", n=16, rot=(90, 0, 0))


def tepe_isik(s):
    x, y, z = CUBUK; silindir((s * .115, y, z), (s * .598, y, z), .0785, "Mavi", n=12)
    if s > 0: torna([(.0835, .012), (.0815, .152), (.069, .19), (0, .20)], "Mavi", c=(.12, yc(-2.40) + .033, -2.40), n=12)


# ------------------------------------------------------------------ üretim
def ayri_parca(ad, f, piv):
    """Kopabilen parça: kendi pivotunda ayrı nesne ve txt satırı."""
    T = Toplayici()
    with ayri(T): f()
    T.tasi(piv).bitir(f"{AD}_{ad}", sade=3); return ad, piv


def uret():
    for q in (0, 1, 2):
        KAL[0] = q; g = govde(q); T = Toplayici()
        if q == 0: g.gom("FarIc", .020, "SiyahParlak", yon=(0, 0, -1)); g.gom("Derz", .0, "Derz") if False else None; g.gom("Cam", .008)
        g.aynala(); sagcam(g, q)
        if q == 0:   # sürücü kapısı (sağda) menteşesiyle ayrı parça
            g.kes(KAPI, "sag", parca="Kapi", esik=.02, alan=(0, .3, 9))
            for i, w in enumerate(g.duvar):
                m = w[0].mean(0)
                if m[0] > .3 and kaporta._icinde(np.array(KAPI), np.array([[m[2], m[1]]]))[0]: g.duvar[i] = (*w[:3], "Kapi")
            g.dudak("Kapi", .06); g.kalinlastir("Kapi", .05); piv = (wk(1.55) - .04, 0, 1.56); k = Toplayici().govde(g, "Kapi")
            with ayri(k): kapi_kolu(1, .33, g); kutu((wb(.8) - .10, 1.12, .78), (.07, .06, .62), "Plastik", r=.02, seg=1); kutu((wb(.8) - .082, .98, .75), (.03, .30, .82), "IcAcik", r=.012, seg=1); H = g.isin((4, 1.36, .9), (-1, 0, 0))[0]
            k.tasi(piv).bitir(f"{AD}_Kapi", sade=2.1); nokta("Kapi", *piv)
        T.govde(g); ekler(q, g)
        if q == 0:
            film(g); astar(T); ic(); T.parcalar(); parcalar_ = [ayri_parca("TamponOn", tampon_on, (0, .585, 2.62)), ayri_parca("TamponArka", tampon_arka, (0, .565, -2.62)), ayri_parca("AynaSag", lambda: ayna(1), (1.10, 1.50, 1.47)), ayri_parca("AynaSol", lambda: ayna(-1), (-1.10, 1.50, 1.47))]
        else:
            tampon_on(q); tampon_arka(q); [ayna(s, q) for s in (-1, 1)]
            for s in (-1, 1):
                for z in (DG, -DG):
                    if q == 1: panel.orta_teker(t, s, z, False)
                    else: torna([(TR, -LW / 2), (TR, LW / 2)], "Lastik", c=(s * (wk(z) - LW / 2 - .005), TR, z), n=12, rot=(0, 0, -90)); panel.parca([(s * (wk(z) - .002), TR + TR * .62 * math.sin(a), z + TR * .62 * math.cos(a)) for a in np.arange(8) * math.pi / 4], "Jant", (s, 0, 0))
            T.parcalar()
        T.bitir(AD + ("", "_L1", "_L2")[q], opak=q > 0, sade=(2.1, 3, 7)[q])
    KAL[0] = 0; g = govde(1); g.aynala(); far, st = Toplayici("FarIsik"), Toplayici("StopIsik")
    for s in (-1, 1):
        for x, y, r in ((.60, .872, .058), (.515, .868, .036)): H, n = g.isin((s * x, y, 9), (0, 0, -1)); silindir(H + n * .012, H + n * .036, r, "FarCam", r * .8, n=12)
    far.parcalar().bitir(AD + "_Far"); [stop(s, .006, "Stop") for s in (-1, 1)]; st.parcalar().bitir(AD + "_Stop")
    teker(); Toplayici().parcalar().bitir(AD + "_Teker"); panel.direksiyon(); Toplayici().parcalar().bitir(AD + "_Direksiyon"); tepe(); Toplayici().parcalar().bitir(AD + "_Tepe", sade=3)
    mavi = bpy.data.materials.new("MaviIsik")
    for i, s in enumerate((-1, 1), 1): tepe_isik(s); o = Toplayici("FarIsik").parcalar().bitir(f"{AD}_Isik{i}"); o.data.materials[0] = mavi
    for i, (s, z) in enumerate(((-1, DG), (1, DG), (-1, -DG), (1, -DG))): nokta(f"Teker{i}", s * (wk(z) - LW / 2 - .005), TR, z)
    nokta("Direksiyon", .42, 1.30, 1.02); nokta("Surucu", .42, .80, .56); nokta("Goz", .42, 1.68, .56); nokta("Inis", 1.60, .1, .8); nokta("InisSag", -1.60, .1, .8); nokta("Egzoz", -.62, .29, -2.76); nokta("FarSol", -.60, .872, 2.75); nokta("FarSag", .60, .872, 2.75); [nokta("Parca_" + a, *p) for a, p in parcalar_]


BAKIS = dict(on=(-36, 10, 8.6, (0, 1.12, .2), 42), sag=(90, 4, 9.6, (0, 1.2, 0), 42), arka=(142, 11, 8.4, (0, 1.2, -.1), 42), sol=(-90, 4, 9.6, (0, 1.2, 0), 42), yuz=(0, 5, 7.0, (0, 1.2, 1.2), 42), kic=(180, 5, 7.0, (0, 1.25, -1.2), 42), far=(-28, 10, 3.6, (0, .85, 2.3), 40), icsag=(96, 12, 3.4, (0, 1.6, -.9), 32), kabin=(180, 10, 1.25, (.42, 1.42, 1.72), 19), brosur=(147, 2, 6.6, (.30, 1.30, -.7), 30), acik=(75, 14, 3.6, (0, 1.2, .8), 30))
if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]; uret(); M = os.path.join(D, "../../Assets/KAOS/Features/Araclar/Models")
    if A[0] == "aktar": P.aktar(os.path.join(M, AD + ".fbx"), os.path.join(M, AD + ".txt"))
    else:
        import onizle; gor = A[1:] or list(BAKIS); lod = "_L1" if "L1" in gor else "_L2" if "L2" in gor else ""; gor = [a for a in gor if a in BAKIS] or list(BAKIS)
        for o in P.nesneler: o.hide_render = o.name.endswith(("_L1", "_L2", "_Teker", "_Direksiyon", "_Far", "_Stop", "_Isik1", "_Isik2"))
        if lod:
            for o in P.nesneler: o.hide_render = o.name not in (AD + lod, AD + "_Tepe")
        def kopya(n, p, don=(0, 0, 0)): o = bpy.data.objects[n].copy(); o.hide_render = False; o.location = (-p[0], -p[2], p[1]); o.rotation_euler = don; bpy.context.collection.objects.link(o)
        for a, x, y, z, r in P.noktalar if not lod else ():
            if a.startswith("Teker"): kopya(AD + "_Teker", (x, y, z), (0, 0, 0 if x > 0 else math.pi))
            if a == "Kapi" or a.startswith("Parca_"): bpy.data.objects[AD + "_" + a.replace("Parca_", "")].location = (-x, -z, y)
            if a == "Direksiyon": kopya(AD + "_Direksiyon", (x, y, z), (math.radians(-50), 0, 0))
        for a in gor: onizle.resim(os.path.join(A[0], f"ambulans{lod}_{a}.png"), [BAKIS[a]], boya=(.80, .81, .82), en=1280, boy=720, sutun=1)
