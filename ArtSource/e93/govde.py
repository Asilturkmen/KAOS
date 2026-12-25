"""BMW E93 335i Cabrio (2008, M paket) dış kabuğu. Eksenler Unity gibi: x sağ, y yukarı, z ileri; orijin dingillerin ortası, yerde. Ölçüler metre.
Yarım gövde kesitlerden çıkar, far/ızgara/cam/panel çizgileri yüzeye izdüşümle kesilir (kit: ../arac/kaporta.py).
"""
import os, sys, math
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(D), "arac"))
from kaporta import Govde, Egri, yuvarla, iz, daire, serit, genislet

DINGIL, R, ARK = 1.38, .325, .358
IZ_ON, IZ_AR = .750, .757          # tekerlek ortası (x)
Z1, Z0 = 1.70, -2.06; ON_D, AR_D = .457, .365

yb = Egri((-2.06, .255), (-1.72, .20), (-1.0, .165), (1.0, .160), (1.70, .185))
wsk = Egri((-2.06, .795), (-1.38, .868), (-.9, .878), (.9, .876), (1.38, .862), (1.70, .800))
wlo = Egri((-2.06, .815), (-1.38, .884), (-.8, .866), (.8, .866), (1.38, .884), (1.70, .812))
wmid = Egri((-2.06, .820), (-1.38, .891), (-.6, .882), (.7, .880), (1.38, .889), (1.70, .812))
ysh = Egri((-2.06, .872), (-1.38, .864), (-.5, .832), (.5, .800), (1.0, .782), (1.38, .765), (1.70, .728))
wsh = Egri((-2.06, .800), (-1.38, .874), (-.5, .872), (.6, .868), (1.38, .866), (1.70, .775))
yk = Egri((-2.06, .968), (-1.8, .976), (-1.3, .962), (-.5, .934), (.7, .902), (1.0, .885), (1.38, .853), (1.70, .782))
wb = Egri((-2.06, .705), (-1.75, .755), (-1.3, .800), (-.5, .812), (.7, .806), (1.0, .795), (1.38, .765), (1.70, .672))
yr = Egri((-2.06, .988), (-1.88, .990), (-1.80, 1.000), (-1.5, 1.135), (-1.2, 1.262), (-.95, 1.312), (-.5, 1.336), (-.1, 1.322), (.08, 1.285), (.40, 1.105), (.70, .930), (.80, .916), (1.0, .905), (1.38, .871), (1.70, .800))
wr = Egri((-2.06, .640), (-1.80, .665), (-1.5, .590), (-1.2, .560), (-.5, .558), (.05, .568), (.40, .625), (.72, .690), (1.0, .640), (1.38, .545), (1.70, .440))
yc = Egri((-2.06, 1.004), (-1.88, 1.008), (-1.80, 1.022), (-1.5, 1.172), (-1.2, 1.308), (-.95, 1.360), (-.5, 1.386), (-.1, 1.370), (.08, 1.330), (.40, 1.158), (.72, .955), (.82, .940), (1.0, .928), (1.38, .892), (1.70, .822))


def kesit(z):
    kab = min(1, max(0, (yr(z) - yk(z) - .02) / .15))      # kabin bölgesinde 1, kaput ve bagajda 0
    b, s = yb(z), ysh(z)
    return [(0, b, 0, 0), (wsk(z) - .10, b, .05, 0), (wsk(z), b + .085, .035, .002), (wsk(z) - .010, .315, .014, 0), (wlo(z) - .004, .40, .05, .002), (wmid(z), .62, .12, .006),
            (wsh(z), s, .013, .003), (wb(z), yk(z), .045 - .030 * kab, .006 * (1 - kab) + .002), (wr(z), yr(z), .055 if kab > .5 else .030, .014 * kab + .002), (0, yc(z), 0, .010)]


HAL_ON, HAL_AR = 18, 16
CAR_ON = Egri((.12, .90), (.17, .965), (.22, .975), (.30, .985), (.40, 1.0), (.50, .990), (.57, .965), (.68, .930), (.76, .87), (.86, .80))
CAR_AR = Egri((.18, .90), (.27, .97), (.42, 1.0), (.585, 1.0), (.640, .965), (.70, .905), (.88, .845), (.95, .870), (1.02, .885))


def uclar(v, na, no):
    """Burnu ve kuyruğu kapatır. Üstten bakışta yuvarlak, yandan bakışta köşelidir; alt dudak yerinde kalır."""
    V = v.reshape(-1, NK[0], 3)
    def uc(son, satir, hal, Z, D, ux, uust, ualt, y0, car, yon):
        for i in range(1, hal + 1):
            u = (i / hal) ** .8; s_ = math.sin(math.pi / 2 * u) ** .72 if i < hal else 1.0; k = lambda e: max(0.0, 1 - s_ ** e) ** (1 / e); c = son.copy()
            c[:, 0] *= k(ux); s_ = min(s_, .94 + .03 * i / hal); c[:, 1] = np.where(c[:, 1] > y0, y0 + (c[:, 1] - y0) * k(uust), y0 + (c[:, 1] - y0) * k(ualt)); s_ = math.sin(math.pi / 2 * u) ** .72; c[:, 2] = Z + yon * D * s_ * np.array([car(y) for y in c[:, 1]]); V[satir(i)] = c
    uc(V[na].copy(), lambda i: na - i, na, Z0, AR_D, 3.0, 7.0, 9.0, .62, CAR_AR, -1); uc(V[-no - 1].copy(), lambda i: V.shape[0] - no - 1 + i, no, Z1, ON_D, 2.35, 4.6, 11.0, .43, CAR_ON, 1); return V.reshape(-1, 3)


NK = [0]
def sekil(v):
    x, y, z = v[:, 0].copy(), v[:, 1], v[:, 2]
    for zc in (DINGIL, -DINGIL):   # çamurluk dudağı
        d = np.hypot(z - zc, y - R); k = np.exp(-((d - ARK - .010) / .040) ** 2) * (x > .55) * np.clip((R + ARK + .16 - y) / .08, 0, 1); v[:, 0] += .013 * k
    # kaputun ortası burunda böbreklere doğru kabarır
    k = np.clip((z - 1.25) / .5, 0, 1) * np.exp(-(x / .34) ** 4) * np.clip((y - .60) / .15, 0, 1); v[:, 1] += .014 * k
    # kaputun boyuna çizgileri dalgasız: satır satır yumuşatılır
    V = v.reshape(-1, NK[0], 3); w = np.clip((V[1:-1, :, 2] - .95) / .2, 0, 1) * np.clip((2.06 - V[1:-1, :, 2]) / .10, 0, 1) * np.clip((V[1:-1, :, 1] - .70) / .06, 0, 1) * np.clip((.74 - V[1:-1, :, 0]) / .08, 0, 1)
    dz = V[2:, :, 2] - V[:-2, :, 2]; t = np.where(np.abs(dz) > 1e-5, (V[1:-1, :, 2] - V[:-2, :, 2]) / np.where(np.abs(dz) > 1e-5, dz, 1), .5)
    for _ in range(60 if len(V) > 40 else 0): V[1:-1, :, 1] += .6 * w * (V[:-2, :, 1] * (1 - t) + V[2:, :, 1] * t - V[1:-1, :, 1])
    # bagaj dudağı: kısa rüzgârlık
    k = np.exp(-((z + 2.27) / .055) ** 2) * (y > .90) * np.clip((.70 - x) / .10, 0, 1); v[:, 1] += .030 * k
    return V.reshape(-1, 3)


BOBREK = yuvarla([(.030, .682), (.282, .688), (.328, .655), (.312, .594), (.262, .560), (.062, .554), (.030, .584)], [.022, .035, .04, .04, .04, .03, .02], 4)
FAR = [(.352, .592, 2.10), (.405, .668, 2.04), (.60, .708, 1.95), (.745, .742, 1.80), (.812, .762, 1.63), (.842, .700, 1.66), (.80, .628, 1.80), (.66, .590, 1.99), (.48, .574, 2.08)]
ORTA_AGIZ = yuvarla([(-.02, .384), (.425, .384), (.480, .352), (.405, .216), (-.02, .206)], [0, .03, .02, .03, 0], 3)
YAN_AGIZ = [(.545, .352, 2.02), (.800, .372, 1.80), (.812, .300, 1.80), (.720, .245, 1.92), (.560, .238, 2.02)]
STOP = [(.430, .842, -2.33), (.640, .868, -2.24), (.812, .876, -2.00), (.835, .800, -1.98), (.800, .700, -2.12), (.640, .690, -2.28), (.452, .738, -2.34)]
CAM_YAN = [(.640, .922), (.56, .985), (.40, 1.086), (.20, 1.196), (.06, 1.252), (-.12, 1.285), (-.40, 1.302), (-.68, 1.292), (-.92, 1.252), (-1.08, 1.196), (-1.20, 1.110), (-1.262, 1.030), (-1.268, .985), (-1.235, .966), (-.9, .956), (-.3, .938), (.3, .922)]
KAPUT = [(0, .745), (.700, .745), (.742, .80), (.738, 1.0), (.718, 1.4), (.655, 1.795), (.50, 1.98), (.395, 2.045), (.29, 2.085), (0, 2.12)]
TAVAN_Z = (-.06, -.46, -.95)      # açılır tavanın ek yerleri: ön parça, orta parça, camlı arka parça
KAPI = [(-.545, .30), (-.50, .262), (.715, .262), (.760, .32), (.768, .60), (.752, .800), (.700, .912)]
BAGAJ_UST = [(0, -1.835), (.655, -1.835), (.690, -1.90), (.672, -2.30), (.60, -2.6), (0, -2.6)]
BAGAJ_ARKA = [(0, .572), (.545, .572), (.585, .640), (.640, .880), (.672, 1.2), (0, 1.2)]


def on_iz(n, a=38): return iz(a, n)
def arka_iz(n, a=142): return iz(a, n)


def kabuk(kaba=False):
    """Yarım gövde; yüzeyin tamamı, panel ayrımı yapılmamış."""
    adim = .17 if kaba else .055; zl = list(np.arange(Z0, Z1, adim)) + [Z1] + ([] if kaba else [.05, .72, -1.2, -1.80, -1.86]); zl = sorted(set(np.round(zl, 4))); zl = [z for i, z in enumerate(zl) if i == 0 or z - zl[i - 1] > .012]
    no, na = (5, 4) if kaba else (HAL_ON, HAL_AR); yay = 1 if kaba else 4; ara = [2, 1, 1, 1, 1, 2, 2, 2, 3] if kaba else [5, 1, 2, 2, 3, 4, 3, 5, 10]
    NK[0] = 2 + 8 * (yay + 1) + sum(a - 1 for a in ara)
    return Govde.kesitten(zl, kesit, on=(ON_D, .43, 3, no, None), arka=(AR_D, .62, 3, na, None), sekil=lambda v: sekil(uclar(v, na, no)), yay=yay, ara=ara)


def kes_hepsi(g, sade=False):
    """Malzeme bölgeleri. sade: uzak model, ince çizgiler atlanır."""
    n = 14 if sade else 44; boya = ("Boya", "PlastikSiyah")
    g.kes([(-3, -.1), (3, -.1), (3, .192), (-3, .192)], "yan", mat="PlastikSiyah", esik=0); g.boya("AltKaplama", lambda m, nn: (nn[:, 1] < -.6) & (m[:, 1] < .32))
    for zc in (DINGIL, -DINGIL): g.kes([(zc + ARK * math.cos(a), R + ARK * math.sin(a)) for a in np.radians(np.linspace(0, 180, n // 2 + 1))] + [(zc - ARK, -.1), (zc + ARK, -.1)], "yan", mat="Bosluk", alan=(0, .45, 9), esik=.02)
    # camlar: siyah fitil, ortasında cam; yan camın çevresi krom
    cam = lambda a, b, p: [(0, a + p)] + [(wr(z) - .030 - p, z) for z in np.linspace(a + p, b - p, 9)] + [(0, b - p)]
    g.kes(cam(.085, .715, 0), "ust", mat="Fitil", yalniz="Boya", esik=.12, alan=(1, .93, 2)); g.kes(cam(.085, .715, .028), "ust", mat="CamOn", yalniz="Fitil", esik=.12, alan=(1, .93, 2))
    g.kes(cam(-1.79, -1.13, 0), "ust", mat="Fitil", yalniz="Boya", esik=.12, alan=(1, .97, 2)); g.kes(cam(-1.79, -1.13, .022), "ust", mat="CamArka", yalniz="Fitil", esik=.12, alan=(1, .97, 2))
    y_ = dict(esik=.30, alan=(0, .4, 9))
    if not sade: g.kes(genislet(CAM_YAN, .020), "yan", mat="Krom", yalniz="Boya", esik=.55, alan=(0, .4, 9)); g.kes(genislet(CAM_YAN, .007), "yan", mat="Fitil", yalniz="Krom", **y_)
    g.kes(CAM_YAN, "yan", mat="CamYan", yalniz=("Boya", "Fitil"), **y_); g.kes([(-.572, .90), (-.552, .90), (-.532, 1.33), (-.548, 1.33)], "yan", mat="Fitil", yalniz="CamYan", esik=.1)
    # ön yüz
    g.kes(on_iz(FAR), 38, mat="FarIc", esik=.05, alan=(2, 1.5, 9), yalniz="Boya"); g.kes(genislet(BOBREK, .013), "on", mat="SiyahParlak", esik=.05, alan=(2, 1.7, 9)); g.kes(BOBREK, "on", mat="Izgara", esik=.05, alan=(2, 1.7, 9))
    g.kes(ORTA_AGIZ, "on", mat="Petek", esik=.05, alan=(2, 1.7, 9), yalniz=boya); g.kes(iz(25, YAN_AGIZ), 25, mat="Petek", esik=.05, alan=(2, 1.7, 9), yalniz=boya)
    # arka yüz
    g.kes(arka_iz(STOP), 142, mat="StopIc", esik=.05, yalniz="Boya"); g.kes(yuvarla([(-.02, .642), (.285, .642), (.310, .792), (-.02, .792)], [0, .03, .03, 0], 3), "arka", mat="PlakaYuva", esik=.05, alan=(2, -9, -1.8), yalniz="Boya")
    g.kes(yuvarla([(-.02, .355), (.50, .355), (.60, .300), (.72, .285), (.72, .15), (-.02, .15)], [0, .03, .03, .01, 0, 0], 3), "arka", mat="PlastikSiyah", esik=.02, alan=(2, -9, -1.8))
    if sade: return g
    g.kes([(0, .715), (.69, .715), (.72, .745), (0, .745)], "ust", mat="PlastikSiyah", yalniz="Boya", esik=.1, alan=(1, .9, 2))
    for z in (.075, *TAVAN_Z): g.kes([(0, z - .003), (.62, z - .003), (.62, z + .003), (0, z + .003)], "ust", mat="Derz", yalniz="Boya", esik=.3, alan=(1, 1.2, 2))
    g.kes([(0, -1.812), (.80, -1.812), (.80, -1.800), (0, -1.800)], "ust", mat="Krom", yalniz="Boya", esik=.15, alan=(1, .975, 2)); g.kes([(-1.806, .990), (-1.262, .972), (-1.262, .984), (-1.806, 1.002)], "yan", mat="Krom", yalniz="Boya", esik=.1, alan=(0, .4, 9))
    # stopun içi: iki parlak çubuk, altta geri vites şeridi
    c = dict(esik=.03, yalniz="StopIc"); [g.kes(arka_iz([(.44, y, -2.33), (.64, y + .012, -2.25), (.84, y + .020, -2.0), (.84, y + .033, -2.0), (.64, y + .025, -2.25), (.44, y + .013, -2.33)]), 142, mat="StopParlak", **c) for y in (.765, .800)]
    g.kes(arka_iz([(.40, .700, -2.34), (.64, .694, -2.28), (.80, .704, -2.12), (.80, .727, -2.10), (.64, .722, -2.27), (.40, .752, -2.34)]), 142, mat="GeriVites", **c); g.kes(arka_iz([(.800, .69, -2.10), (.86, .69, -1.96), (.86, .89, -1.96), (.790, .89, -2.06)]), 142, mat="StopParlak", **c)
    g.kes([(0, .898), (.215, .895), (.215, .912), (0, .915)], "arka", mat="StopUst", esik=.02, alan=(2, -9, -1.8), yalniz="Boya")
    # panel aralıkları
    c = dict(w=.0055, yalniz=("Boya", "Krom", "Fitil", "PlastikSiyah"))
    g.cizgi(KAPI, "yan", alan=(0, .5, 9), esik=.05, **c); g.cizgi([(-.545, .30), (-.552, .60), (-.560, .905)], "yan", alan=(0, .5, 9), esik=.05, **c)
    g.cizgi(KAPUT[1:7], "ust", esik=.05, alan=(1, .60, 2), **c); g.cizgi([(0, .712), (.29, .712), (.36, .694), (.402, .674)], "on", esik=.02, alan=(2, 1.7, 9), **c)
    g.cizgi(BAGAJ_UST[1:4], "ust", esik=.05, alan=(1, .88, 2), **c); g.cizgi(BAGAJ_ARKA[:5], "arka", esik=.02, alan=(2, -9, -1.8), w=.0055, yalniz=("Boya", "StopIc", "StopParlak", "GeriVites"))
    g.cizgi([(1.738, .30), (1.742, .55), (1.70, .672)], "yan", alan=(0, .5, 9), esik=.05, **c); g.cizgi([(-1.735, .30), (-1.76, .58), (-1.985, .690)], "yan", alan=(0, .4, 9), esik=.05, **c)
    g.derz(yuvarla([(.575, .505), (.655, .520), (.665, .555), (.60, .545)], .012, 2), "on", w=.004, alan=(2, 1.7, 9), esik=.02, yalniz="Boya")   # far yıkama kapağı
    g.derz(yuvarla([(-1.62, .800), (-1.43, .800), (-1.42, .925), (-1.60, .932)], .045, 4), "yan", w=.005, alan=(0, .4, 9), esik=.05, yalniz="Boya")
    return g


if __name__ == "__main__":
    import time; import bpy; t = time.time(); g = kes_hepsi(kabuk()); print("SURE", round(time.time() - t, 1), len(g.f))
    g.aynala(); bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new("K"); k = g.mat != "Bosluk"; f = g.f[k]; me.from_pydata(np.stack([-g.v[:, 0], -g.v[:, 2], g.v[:, 1]], 1).tolist(), [], f[:, ::-1].tolist()); ad = sorted(set(g.mat[k])); [me.materials.append(bpy.data.materials.new(a)) for a in ad]
    me.polygons.foreach_set("material_index", [ad.index(a) for a in g.mat[k]]); me.polygons.foreach_set("use_smooth", [True] * len(f)); me.normals_split_custom_set_from_vertices(np.stack([-g.n[:, 0], -g.n[:, 2], g.n[:, 1]], 1).tolist())
    o = bpy.data.objects.new("K", me); bpy.context.collection.objects.link(o); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
