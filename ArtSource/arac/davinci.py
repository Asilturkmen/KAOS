"""DA VINCI: DAÜ Mühendislik Fakültesi öğrencilerinin yaptığı tek kişilik elektrikli araç."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaporta import *
import kaporta, otomobil
P = kaporta.P; cikartma = kaporta.cikartma; AD = "DaVinci"
DG, TR, TW, TXO, TXA = .86, .275, .125, .60, .53
t = otomobil.Tip(dingil=DG, r=TR, lw=TW, jant="kol5", sis=0, ark=.31, yb=Egri((-1.25, .30), (-.8, .17), (.7, .16), (1.25, .26)), ym=Egri((-2, .60), (2, .50)),
    yc=Egri((-1.22, .80), (-1.05, .94), (-.75, 1.12), (-.35, 1.27), (0, 1.325), (.22, 1.30), (.40, 1.22), (.88, .80), (.98, .745), (1.15, .68), (1.28, .59)),
    yr=Egri((-1.22, .77), (-1.05, .90), (-.75, 1.06), (-.35, 1.205), (0, 1.255), (.22, 1.23), (.40, 1.15), (.88, .765), (.98, .715), (1.15, .655), (1.28, .57)),
    yk=Egri((-1.22, .71), (-.8, .82), (-.2, .80), (.4, .74), (.88, .68), (1.28, .50)),
    wr=Egri((-1.22, .32), (-.8, .38), (-.3, .43), (.2, .43), (.6, .40), (.95, .33), (1.28, .22)), wb=Egri((-1.22, .42), (-.7, .55), (0, .565), (.5, .52), (.95, .40), (1.28, .27)), wk=Egri((-1.22, .46), (-.75, .60), (0, .605), (.4, .56), (.8, .44), (1.28, .31)))


def govde(q):
    zl = np.unique(np.round(np.concatenate([np.arange(-1.22, 1.28, (.06, .14, .35)[q]), [1.28]]), 4)); zl = zl[np.concatenate([[True], np.diff(zl) > .02])]
    g = Govde.kesitten(list(zl), t.kesit, on=(.17, .42, 2.3, (8, 4, 2)[q], Egri((.2, .55), (.34, .95), (.45, 1), (.6, .75), (.8, .4))), arka=(.12, .52, 2.6, (6, 3, 2)[q], None), yay=(4, 2, 1)[q], ara=[(3, 1, 1)[q], 1, (4, 2, 1)[q], (3, 2, 1)[q], (5, 2, 1)[q], (6, 3, 1)[q]])
    n = 30 if q == 0 else 12; g.kes([(-3, -1), (3, -1), (3, .235), (-3, .235)], "yan", mat="Siyah", esik=0)
    g.kes(daire(-DG, TR, .315, n), "yan", mat="Bosluk", alan=(0, .30, 9), esik=.02)
    # yan açıklık (camsız), kapının siyah alt paneli, ön cam
    ac = yuvarla([(-.44, .84), (.40, .80), (.56, .84), (.30, 1.11), (.02, 1.205), (-.30, 1.17), (-.46, 1.06)], .06, 4 if q == 0 else 2); g.kes(genislet(ac, .022), "yan", mat="SiyahParlak", esik=.1); g.kes(ac, "yan", mat="Bosluk", esik=.1)
    pn = yuvarla([(-.42, .30), (.42, .30), (.47, .60), (-.42, .66)], .05, 3); g.kes(pn, "yan", mat="SiyahParlak", esik=.1)
    c = [(0, .41), (.36, .42), (.345, .82), (.22, .925), (0, .945)]; g.kes(genislet(c, .02), "ust", mat="SiyahParlak", yalniz="Boya", esik=.1); g.kes(c, "ust", mat="Cam", esik=.1)
    ar = [(0, -.90), (.26, -.88), (.30, -.66), (0, -.62)]; g.kes(ar, "ust", mat="SiyahParlak", esik=.1)
    if q == 0:
        g.derz(yuvarla([(-.47, .27), (.47, .27), (.58, .62), (.60, .84), (.30, 1.15), (.02, 1.24), (-.32, 1.205), (-.50, 1.07)], .05, 4), "yan", .008, yalniz="Boya"); g.cizgi([(0, 1.02), (.24, 1.0), (.30, 1.20)], "ust", .007, yalniz="Boya", esik=.2)
    return g


def camurluk(T, s, z, x, q=0, w=.105, mat="Boya"):
    """Tekerleğin üstünde ayrı duran damla biçimli, dolgun çamurluk."""
    na, nu = (30, 12) if q == 0 else (10, 4); A = np.radians(np.linspace(-14, 196, na + 1)); U = np.linspace(-1, 1, nu + 1); Pn = np.zeros((na + 1, nu + 1, 3))
    for i, a in enumerate(A):
        k = i / na; g = w * (.62 + .52 * math.sin(math.pi * min(1, max(0, .10 + k * .85))) ** .7); R = TR + .035 + .03 * math.sin(a) + (.11 * max(0, -math.cos(a)) ** 2 if math.cos(a) < 0 else .05 * math.cos(a) ** 2)
        for j, u in enumerate(U): h = .085 * (1 - abs(u) ** 2.6) * (.55 + .45 * math.sin(math.pi * k)); Pn[i, j] = (s * (x + u * g), TR + (R + h - .03) * math.sin(a), z + (R + h - .03) * math.cos(a))
    da, du = np.gradient(Pn, axis=0), np.gradient(Pn, axis=1); N = np.cross(da, du); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-12; m = np.array([s * x, TR, z]); N *= np.sign(((Pn - m) * N).sum(2))[..., None]
    for kat, sg in ((0, 1), (.012, -1)):
        V, NN = [], []; Q = Pn - N * kat
        for i in range(na):
            for j in range(nu):
                for f in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))): V.append([Q[k] for k in f]); NN.append([N[k] * sg for k in f])
        V, NN = np.array(V), np.array(NN); c = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); r = (c * NN.mean(1)).sum(1) < 0; V[r], NN[r] = V[r][:, ::-1], NN[r][:, ::-1]; T.ucgen(V, NN, [mat if sg > 0 else "Siyah"] * len(V))


FAR = ((.255, .56), (.20, .52))
def ekler(q, g, T):
    for s in (-1, 1):
        camurluk(T, s, DG, TXO, q)
        if q < 2: boru([(s * .30, .30, DG + .02), (s * (TXO - .06), TR, DG)], .022, "Siyah", n=7, ara=1); boru([(s * .32, .45, DG - .10), (s * (TXO - .05), .56, DG - .02)], .018, "Siyah", n=6, ara=1); kutu((s * .33, .34, -DG), (.06, .42, .66), "Siyah", r=0)
    if q: return
    sar(T, g, "gul", (0, .50), .155, "on", nx=5); [sar(T, g, "ag", (.02, .47), .80, k, boy=.27, nx=8) for k in ("sag", "sol")]
    h, _ = g.isin((0, .345, 9), (0, 0, -1)); cikartma("plaka_dv", (0, .345, h[2] + .012), .40, 0, boy=.092); h, _ = g.isin((0, .48, -9), (0, 0, 1)); cikartma("plaka_dv", (0, .48, h[2] - .012), .40, 180, boy=.092); sar(T, g, "logo", (0, .63), .15, "arka", nx=4)
    for s in (-1, 1):
        for x, y in FAR[:1]:   # damla farlar
            h, n = g.isin((s * x, y, 9), (0, 0, -1)); d = math.degrees(math.atan2(n[0], n[2])); top(h, (.050, .078, .016), "FarKoyu", n=16, rot=(0, d, s * -24)); top(h + n * .006, (.030, .032, .018), "FarMercek", n=14, rot=(0, d, 0))
        h, n = g.isin((s * .30, .62, -9), (0, 0, 1)); d = math.degrees(math.atan2(n[0], n[2])); top(h, (.050, .050, .014), "Siyah", n=16, rot=(0, d, 0)); top(h + n * .006, (.040, .040, .016), "Stop", n=16, rot=(0, d, 0))
        boru([(s * .50, .83, .60), (s * .62, .90, .62)], .012, "Siyah", n=6, ara=1); kutu((s * .70, .93, .62), (.17, .105, .06), "Boya", r=.026, seg=3, rot=(0, s * 10, 0)); kutu((s * .698, .93, .586), (.14, .08, .008), "Ayna", r=.003, rot=(0, s * 10, 0))
    for z, y in ((.24, 1.305), (-.42, 1.25)): kutu((0, y + .03, z), (.13, .07, .15), "Siyah", r=.025); top((0, y + .035, z + (.075 if z > 0 else -.075)), (.024, .024, .012), "FarMercek", n=12)
    boru([(-.30, .845, .87), (-.02, .90, .80), (.16, .93, .755)], .008, "Siyah", n=5, ara=3)
    # kabin: karbon taban, yarış koltuğu, gösterge
    kutu((0, .235, -.05), (.98, .03, 1.5), "Siyah", r=0); [kutu((s * .555, .53, 0), (.02, .56, .92), "Siyah", r=0) for s in (-1, 1)]; kutu((0, .66, .62), (.74, .18, .26), "Siyah", r=.05); kutu((0, .755, .50), (.24, .13, .02), "Ekran", r=.006, rot=(-18, 0, 0)); kutu((0, .60, -.62), (.90, .72, .03), "Siyah", r=0)
    with yer(0, .27, -.16): kutu((0, .08, .04), (.44, .12, .46), "DosemeKoyu", r=.05); kutu((0, .40, -.24), (.42, .62, .10), "DosemeKoyu", r=.045, rot=(-16, 0, 0)); kutu((0, .75, -.345), (.25, .18, .09), "DosemeKoyu", r=.04, rot=(-12, 0, 0)); [kutu((s * .21, .40, -.17), (.05, .46, .16), "DosemeKoyu", r=.022, rot=(-16, 0, 0)) or kutu((s * .20, .13, .06), (.06, .12, .42), "DosemeKoyu", r=.025) or kutu((s * .075, .43, -.182), (.035, .5, .01), "Kirmizi", r=0, rot=(-16, 0, 0)) for s in (-1, 1)]


def uret():
    for q in (0, 1, 2):
        KAL[0] = q; g = govde(q)
        if q == 0: g.gom("Cam", .005); g.kalinlastir("Govde", .016, "Siyah"); 
        g.aynala(); T = Toplayici(); T.govde(g); ekler(q, g, T)
        if q:
            for s in (-1, 1):
                for z, x in ((DG, TXO), (-DG, TXA)):
                    with yer(s * x, TR, z, don=0 if s > 0 else 180): otomobil.tekerlek(t, q)
        T.parcalar(); T.bitir(AD + ("", "_L1", "_L2")[q], opak=q > 0, sade=(.9, 3, 7)[q])
    KAL[0] = 0; g = govde(1); g.aynala(); f, st = Toplayici("FarIsik"), Toplayici("StopIsik")
    for s in (-1, 1): h, n = g.isin((s * FAR[0][0], FAR[0][1], 9), (0, 0, -1)); top(h + n * .012, (.034, .036, .02), "FarCam", n=12, rot=(0, math.degrees(math.atan2(n[0], n[2])), 0))
    f.parcalar().bitir(AD + "_Far")
    for s in (-1, 1): h, n = g.isin((s * .30, .62, -9), (0, 0, 1)); top(h + n * .012, (.042, .042, .016), "Stop", n=14, rot=(0, math.degrees(math.atan2(n[0], n[2])), 0))
    st.parcalar().bitir(AD + "_Stop"); otomobil.tekerlek(t); Toplayici().parcalar().bitir(AD + "_Teker"); otomobil.direksiyon(.15); Toplayici().parcalar().bitir(AD + "_Direksiyon")
    for i, (x, z) in enumerate(((-TXO, DG), (TXO, DG), (-TXA, -DG), (TXA, -DG))): nokta(f"Teker{i}", x, TR, z)
    nokta("Direksiyon", 0, .74, .36); nokta("Surucu", 0, .27, -.16); nokta("Goz", 0, 1.06, -.12); nokta("Inis", 1.15, .1, 0); nokta("InisSag", -1.15, .1, 0); nokta("Egzoz", 0, .3, -1.3); nokta("FarSol", -.25, .56, 1.45); nokta("FarSag", .25, .56, 1.45)


if __name__ == "__main__":
    import onizle; A = sys.argv[sys.argv.index("--") + 1:]; uret()
    for o in P.nesneler: o.hide_render = o.name.endswith(("_L1", "_L2", "_Teker", "_Direksiyon", "_Far", "_Stop"))
    def kopya(n, p, don=(0, 0, 0)): o = bpy.data.objects[n].copy(); o.hide_render = False; o.location = (-p[0], -p[2], p[1]); o.rotation_euler = don; bpy.context.collection.objects.link(o)
    for a, x, y, z, r in P.noktalar:
        if a.startswith("Teker"): kopya(AD + "_Teker", (x, y, z), (0, 0, 0 if x > 0 else math.pi))
        if a == "Direksiyon": kopya(AD + "_Direksiyon", (x, y, z), (math.radians(-60), 0, 0))
    onizle.resim(A[0], [(-35, 12, 4.4, (0, .6, .05), 42), (90, 4, 4.8, (0, .65, 0), 42), (140, 14, 4.4, (0, .6, 0), 42), (0, 8, 4.2, (0, .65, .5), 42)], boya=(.86, .87, .88), en=800, boy=450)
