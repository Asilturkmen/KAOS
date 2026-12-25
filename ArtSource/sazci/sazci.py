"""Pavyon sazcısı: sandalyede oturur, kucağında elektro bağlama, önünde ayaklı mikrofon. Hareketi Unity'de kod verir (Sazci.cs).
Çalıştır: blender -b --factory-startup -P ArtSource/sazci/sazci.py -- <önbellek klasörü> [fbx=<çıktı.fbx>] [resim=<önizleme.png>]
Eksen: x sağ eli, y ileri, z yukarı, metre. Çalma duruşu modelin kendi duruşudur."""
import bpy, sys, os, math, numpy as np
from mathutils import Matrix, Vector, Euler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from yontu import *
args = sys.argv[sys.argv.index("--") + 1:]; opt = dict(a.split("=", 1) for a in args[1:] if "=" in a)
bpy.ops.wm.read_factory_settings(use_empty=True)

# renk (ekrandaki değer), pürüzsüzlük, metal. Hepsi tek dokuda birer karedir; dokular önbellek klasörüne yazılır.
COLORS = {"Ten": ((.78, .565, .43), .32, 0), "Sac": ((.075, .060, .055), .42, 0), "GozAk": ((.90, .88, .85), .8, 0), "Iris": ((.17, .09, .05), .85, 0), "Bebek": ((.02, .02, .02), .9, 0), "Gomlek": ((.085, .085, .105), .36, 0), "Dugme": ((.55, .55, .58), .7, 0), "Pantolon": ((.15, .15, .17), .2, 0), "Ayakkabi": ((.045, .04, .04), .85, 0), "Taban": ((.10, .08, .07), .2, 0), "Altin": ((.93, .70, .28), .78, .9),
          "Dilim1": ((.42, .20, .09), .8, 0), "Dilim2": ((.68, .42, .20), .8, 0), "Kapak": ((.87, .66, .38), .72, 0), "Klavye": ((.30, .15, .08), .55, 0), "Perde": ((.90, .88, .80), .4, 0), "Tel": ((.85, .85, .88), .8, .9),
          "Siyah": ((.05, .05, .055), .5, 0), "Krom": ((.72, .73, .76), .82, .9), "Kadife": ((.36, .05, .08), .15, 0), "Tezene": ((.93, .90, .80), .6, 0), "AgizIci": ((.20, .05, .05), .5, 0), "Dis": ((.90, .87, .79), .75, 0), "Dil": ((.62, .27, .25), .5, 0)}
lin = lambda c: tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
mats = {}
for n, (c, s, me) in COLORS.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin(c), 1); b.inputs["Roughness"].default_value = 1 - s; b.inputs["Metallic"].default_value = me; mats[n] = m

# ---------------------------------------------------------------- bağlamanın kendi eksenleri: u sap boyunca, s yukarı, f kapağın baktığı yön
_n = lambda v: v / np.linalg.norm(v)
AU = _n(np.array([-.90, .06, .43])); AF = np.array([0, .97, .24]); AF = _n(AF - (AF @ AU) * AU); AS = np.cross(AF, AU); SAZ0 = np.array([.10, .270, .762]) - .17 * AU
AXES = np.stack([AU, AS, AF], 1)
def W(u, s, f): return tuple(SAZ0 + u * AU + s * AS + f * AF)
def loc(P): return (P - SAZ0.astype(np.float32)) @ AXES.astype(np.float32)
SAP, BURGU = .92, 1.06
OUT_U = (-.004, 0, .012, .035, .07, .11, .155, .20, .25, .30, .35, .39, .43); OUT_W = (.001, .022, .050, .082, .108, .122, .126, .120, .102, .078, .052, .033, .020)
def width(u): return np.interp(u, OUT_U, OUT_W).astype(np.float32)
def bowl(P):
    q = loc(P); u, s, f = q[..., 0], q[..., 1], q[..., 2]; w = width(u); k = np.sqrt((s / w) ** 2 + (f / (w * 1.12)) ** 2); return smax(smax((k - 1) * w, f, .003), np.maximum(-u, u - .43), .006)
def board(P):
    q = loc(P); u, s, f = q[..., 0], q[..., 1], q[..., 2]; return smax(smax(np.abs(s) - width(u) - .0008, np.abs(f - .001) - .0028, .002), np.maximum(-u - .002, u - .425), .003)
def neck_wood(P):
    q = loc(P); u, s, f = q[..., 0], q[..., 1], q[..., 2]; k = np.sqrt((s / .0155) ** 2 + (np.minimum(f, 0) / .021) ** 2)
    d = smax(smax((k - 1) * .0155, f - .003, .002), np.maximum(.36 - u, u - SAP), .003); c = u - SAP; g = f + c * .32                               # burgu kısmı geriye yatık
    return smin(d, smax(smax(np.abs(s) - .0165 - c * .03, np.abs(g + .008) - .010, .004), np.maximum(-c - .01, c - (BURGU - SAP)), .004), .006)
def fingerboard(P):
    q = loc(P); return smax(smax(np.abs(q[..., 1]) - .0150, np.abs(q[..., 2] - .0045) - .0020, .001), np.maximum(.33 - q[..., 0], q[..., 0] - SAP + .003), .002)

# ---------------------------------------------------------------- insan
OMUZ, DIRSEK_R, DIRSEK_L = (.180, .005, 1.030), (.385, .085, .895), (-.305, .055, .790)
BILEK_R, BILEK_L = W(.095, .110, .062), W(.700, -.083, -.050)
def torso(P):
    d = ellipsoid(P, (0, .005, .565), (.165, .125, .120)); d = smin(d, ellipsoid(P, (0, .022, .72), (.148, .112, .16)), .08); d = smin(d, ellipsoid(P, (0, .020, .915), (.168, .112, .165)), .08)
    Q = mirror(P); d = smin(d, tube(Q, [(.02, .010, 1.055, .058), (.10, .004, 1.050, .058), (.180, .005, 1.028, .062)]), .05); return smin(d, ellipsoid(Q, (.075, .085, .965), (.075, .045, .055)), .05)
def neck_skin(P): return tube(P, [(0, -.005, 1.03, .062), (0, .020, 1.10, .054), (0, .040, 1.18, .056)])
def chest_skin(P): return smin(torso(P) + .008, neck_skin(P), .035)
def sleeve(P):
    r = tube(P, [(OMUZ[0], OMUZ[1], OMUZ[2], .062), (.285, .035, .962, .055), (*DIRSEK_R, .050), tuple(np.array(DIRSEK_R) * .62 + np.array(BILEK_R) * .38) + (.047,)]); R_ = np.array(OMUZ) * [-1, 1, 1]
    l = tube(P, [(*R_, .062), (-.245, .026, .905, .055), (*DIRSEK_L, .050), tuple(np.array(DIRSEK_L) * .62 + np.array(BILEK_L) * .38) + (.047,)]); return np.minimum(r, l)
def vneck(P): return smax(np.abs(P[..., 0]) - .012 - clamp(P[..., 2] - .955, 0, .085) * .50, .955 - P[..., 2], .01)     # açık yaka
def shirt(P):
    d = smin(torso(P) - .006, sleeve(P), .035); z = P[..., 2]; x = np.abs(P[..., 0]); fold = np.sin(z * 95 + P[..., 0] * 28 + 2 * np.sin(x * 23)) * smooth(.88, .72, z) * smooth(.52, .62, z) + 1.1 * np.sin((P[..., 0] * 1.1 + z * .8 + P[..., 1]) * 105) * smooth(.17, .24, x)
    d = d + .0030 * fold + .0034 * wrinkle(P, 3, 34, 6) + .0016 * wrinkle(P, 9, 80, 5); d = smax(d, -np.maximum(neck_skin(P) + .005, .98 - z), .006); return smax(smax(d, -smax(vneck(P), .03 - P[..., 1], .01), .006), .500 - z, .01)
def placket(P): return smax(smax(np.abs(torso(P) - .0085) - .0022, np.abs(P[..., 0]) - .016, .002), np.maximum(.53 - P[..., 2], np.maximum(P[..., 2] - .965, .03 - P[..., 1])), .003)
def buttons(P):
    d = None
    for z, y in ((.945, .143), (.885, .150), (.825, .149)): q = ellipsoid(P, (0, y - .002, z), (.0058, .0045, .0058)); d = q if d is None else np.minimum(d, q)
    return d
def shirt_collar(P):
    """İki yana açılmış gömlek yakası."""
    Q = mirror(P); z = Q[..., 2]; ring = smax(np.abs(neck_skin(P) - .014 - .10 * clamp(1.105 - z, 0, .06)) - .0035, np.maximum(1.045 - z, z - 1.108 - .25 * np.minimum(P[..., 1], 0) * -1), .003); ring = smax(ring, -smax(Q[..., 0] - .030, .02 - P[..., 1], .004), .004)
    a = V(.040, .070, 1.095); b = V(.082, .118, .985); n = _n(np.cross(b - a, V(1, -.35, .55))); q = Q - a; t = q @ (b - a) / float((b - a) @ (b - a)); side = _n(np.cross(n, b - a)); u = q @ side.astype(np.float32)
    flap = smax(smax(np.abs(torso(P) - .013) - .0035, np.abs(u) - .030 * (1.12 - t), .004), np.maximum(-t - .12, t - 1), .004); return smin(ring, smax(flap, .01 - P[..., 1], .004), .006)
def cuffs(P):
    d = None
    for a, b in ((DIRSEK_R, BILEK_R), (DIRSEK_L, BILEK_L)): a, b = np.array(a), np.array(b); q = tube(P, [(*(a * .70 + b * .30), .0500), (*(a * .58 + b * .42), .0500)]); ax = _n(b - a).astype(np.float32); t = (P - a.astype(np.float32)) @ ax; L = np.linalg.norm(b - a); q = smax(q, np.maximum(L * .30 - t, t - L * .43), .005); d = q if d is None else np.minimum(d, q)
    return d + .0012 * wrinkle(P, 8, 60, 4)
def forearm(P, e, b, hand): return tube(P, [(*e, .042), tuple(np.array(e) * .55 + np.array(b) * .45) + (.041,), (*b, .0265), (*hand, .026)], 5)

# eller: noktalar bağlamanın kendi ekseninde (u, s, f)
def fgr(P, pts): return tube(P, [(*W(*p[:3]), p[3]) for p in pts], 4)
EL_R, EL_L = W(.140, .078, .070), W(.712, -.052, -.036)
def hand_r(P):
    d = forearm(P, DIRSEK_R, BILEK_R, W(.115, .098, .066)); d = smin(d, fgr(P, [(.105, .100, .064, .026), (.140, .080, .068, .031), (.168, .060, .064, .026)]), .02)
    d = smin(d, fgr(P, [(.128, .058, .058, .020), (.150, .050, .058, .017)]), .015); g = None
    for i, (u, s) in enumerate(((.190, .078), (.187, .059), (.180, .0405), (.168, .0235))):                                                      # işaretten serçeye: içe kıvrık
        k = fgr(P, [(u - .022, s + .002, .068, .0100), (u + .006, s - .008, .066, .0095), (u + .012, s - .022, .046, .0088), (u - .008, s - .030, .032, .0078)] if i else [(u - .022, s, .070, .0104), (u + .010, s - .014, .062, .0098), (u + .016, s - .040, .040, .0088), (u + .004, s - .056, .026, .0078)]); g = k if g is None else smin(g, k, .0015)
    th = fgr(P, [(.128, .062, .052, .0165), (.150, .040, .036, .0135), (.176, .024, .026, .0115), (.192, .018, .023, .0092)]); return smin(smin(d, g, .009), th, .008)
def pick(P): return fgr(P, [(.193, .026, .026, .0030), (.200, .010, .014, .0028), (.206, -.006, .0065, .0016)])
def hand_l(P):
    d = forearm(P, DIRSEK_L, BILEK_L, W(.705, -.068, -.043)); d = smin(d, fgr(P, [(.702, -.076, -.046, .026), (.710, -.052, -.036, .028), (.716, -.040, -.026, .021)]), .02); d = smin(d, fgr(P, [(.690, -.042, -.026, .0155), (.744, -.040, -.022, .0145)]), .015)
    return smin(d, fgr(P, [(.690, -.055, -.044, .0165), (.700, -.022, -.046, .0135), (.708, .010, -.034, .0118), (.712, .026, -.018, .0098)]), .010)
FING = [(.686, .682), (.708, .706), (.730, .733), (.750, .757)]                                                                                     # kökünün ve ucunun sap boyunca yeri
def _finger(P, i): a, b = FING[i]; return fgr(P, [(a, -.044, -.022, .0118), (a * .6 + b * .4, -.041, .012, .0112), (b, -.026, .029, .0100), (b, -.004, .018, .0084)])
def f1(P): return _finger(P, 0)
def f2(P): return _finger(P, 1)
def f3(P): return _finger(P, 2)
def f4(P): return _finger(P, 3)
def ring_gold(P): q = loc(P); a = FING[2][0] + .001; return smax(np.abs(np.sqrt((q[..., 1] + .0435) ** 2 + (q[..., 0] - a) ** 2) - .0122) - .0014, np.abs(q[..., 2] + .008) - .003, .001)
def watch(P):
    a, b = np.array(DIRSEK_L), np.array(BILEK_L); ax = _n(b - a); c = a * .10 + b * .90; q = P - c.astype(np.float32); t = q @ ax.astype(np.float32); r = np.sqrt(np.maximum((q * q).sum(-1) - t * t, 0)); d = smax(np.abs(r - .0315) - .0028, np.abs(t) - .0095, .002)
    o = _n(np.cross(ax, [0, 0, 1]) * -1 + np.array([0, 0, .5])); h = q @ o.astype(np.float32); f = np.sqrt(np.maximum((q * q).sum(-1) - h * h, 0)); return np.minimum(d, smax(f - .0185, np.abs(h - .034) - .0045, .003))

# ---------------------------------------------------------------- baş: uzun oval yüz, kemerli burun, kalın düz kaş, bıyık ve çenede gür sakal, üstü kabarık dalgalı saç
GOZ = .0325
def skull(P): return ellipsoid(P, (0, .052, 1.288), (.0745, .0975, .0860))
def seg2(x, z, pts):
    """(x, z) düzleminde kırık çizgiye uzaklık eksi kalınlık. Noktalar (x, z, kalınlık)."""
    best = None
    for a, b in zip(pts[:-1], pts[1:]):
        ax, az, bx, bz = a[0], a[1], b[0] - a[0], b[1] - a[1]; t = clamp(((x - ax) * bx + (z - az) * bz) / (bx * bx + bz * bz)); d = np.sqrt((x - ax - t * bx) ** 2 + (z - az - t * bz) ** 2) - a[2] - t * (b[2] - a[2]); best = d if best is None else np.minimum(best, d)
    return best
def beard(P):
    """Sakalın sıklığı 0..1: bıyık, çene altı tutam, çene, çene kemiği boyunca favoriye uzanan seyrek sakal."""
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; on = smooth(.085, .115, y)
    biyik = smooth(.0030, -.0025, seg2(x, z, [(.0035, 1.2045, .0040), (.015, 1.2035, .0062), (.028, 1.1965, .0052), (.0345, 1.1880, .0025)])) * on * (.55 + .45 * smooth(.001, .006, x))
    cene = .97 * smooth(.012, -.010, seg2(x, z, [(0, 1.1540, .0185), (.012, 1.1500, .0225), (.026, 1.1470, .0190)])) * on; tutam = .85 * smooth(.003, -.002, seg2(x, z, [(0, 1.1770, .0045), (0, 1.1640, .0075)])) * on
    ust = np.interp(y, (.03, .05, .075, .105, .135, .150), (1.250, 1.232, 1.203, 1.188, 1.182, 1.172)).astype(np.float32); alt = np.interp(y, (.03, .06, .10, .14), (1.190, 1.150, 1.128, 1.122)).astype(np.float32)
    serit = .58 * smooth(.006, -.010, z - ust) * smooth(-.008, .010, z - alt) * smooth(.020, .040, y); yanak = .14 * smooth(.022, -.004, z - ust) * smooth(-.01, .01, z - alt) * smooth(.03, .06, y); kose = .42 * smooth(.004, -.003, seg2(x, z, [(.034, 1.188, .003), (.036, 1.170, .006)])) * on
    favori = .85 * smooth(.003, -.003, np.abs(y - .043) - .0125 + .20 * clamp(1.265 - z, 0, .05)) * smooth(1.218, 1.236, z) * smooth(1.33, 1.30, z) * smooth(.055, .062, x)
    r = np.maximum.reduce([biyik, cene, tutam, serit, yanak, kose, favori]); dudak = smooth(.0025, -.0005, seg2(x, z, [(0, 1.1880, .0075), (.012, 1.1880, .0068), (.0245, 1.1872, .0022)])); return r * (1 - dudak)
def brow(P): x, z = np.abs(P[..., 0]), P[..., 2]; return smooth(.0018, -.0022, seg2(x, z, [(.0125, 1.2795, .0034), (.026, 1.2835, .0050), (.042, 1.2860, .0043), (.0575, 1.2805, .0014)])) * smooth(.07, .10, P[..., 1])
def lip(P): x, z = np.abs(P[..., 0]), P[..., 2]; return smooth(.0010, -.0010, seg2(x, z, [(0, 1.1880, .0068), (.012, 1.1881, .0062), (.0245, 1.1874, .0014)])) * smooth(.10, .12, P[..., 1])
def head(P):
    Q = mirror(P); d = skull(P); d = smin(d, ellipsoid(P, (0, .088, 1.214), (.0565, .0680, .0810)), .045); d = smin(d, tube(Q, [(.056, .040, 1.224, .014), (.045, .066, 1.176, .0150), (.020, .122, 1.150, .0155), (0, .137, 1.145, .017)]), .032)
    d = smin(d, ellipsoid(Q, (.046, .110, 1.236), (.020, .026, .015)), .025); d = smin(d, neck_skin(P), .03)
    d = smin(d, tube(Q, [(.010, .147, 1.278, .0095), (.032, .144, 1.282, .0105), (.057, .118, 1.276, .0090)]), .013); d = smax(d, -ellipsoid(Q, (GOZ, .160, 1.262), (.0185, .021, .0105)), .011)
    n = tube(P, [(0, .147, 1.279, .0085), (0, .1600, 1.258, .0096), (0, .1690, 1.241, .0108), (0, .1725, 1.2275, .0134)]); n = smin(n, ellipsoid(Q, (.0142, .1560, 1.2235), (.0100, .0150, .0095)), .010); d = smin(d, n, .013)
    d = smax(d, -ellipsoid(Q, (.0078, .1610, 1.2125), (.0040, .0062, .0040)), .003); d = smin(d, ellipsoid(P, (0, .148, 1.156), (.018, .014, .013)), .015)
    d = smin(d, tube(Q, [(0, .1570, 1.1930, .0050), (.010, .1555, 1.1935, .0050), (.0240, .1440, 1.1885, .0025)]), .005); d = smin(d, tube(Q, [(0, .1555, 1.1830, .0062), (.011, .1530, 1.1835, .0056), (.0230, .1440, 1.1875, .0026)]), .005)
    d = smax(d, -tube(Q, [(0, .1640, 1.1885, .0013), (.013, .1610, 1.1882, .0013), (.0265, .1475, 1.1895, .0011)]), .0025)
    kil = .5 + .5 * np.sin(P[..., 0] * 1500 + 5 * np.sin(P[..., 2] * 210)) * np.sin(P[..., 2] * 620 + P[..., 0] * 300); return d - beard(P) * (.0016 + .0016 * kil) - brow(P) * (.0014 + .0010 * kil)
# ağız: baş, çenesi açıkken yontulur (dudaklar yapışmasın), sonra köşeler kapalı yerine döndürülür; oyunda "Cene" kemiği açar
MENTESE, ACI, AGIZ_Z, AGIZ_EN = (.045, 1.225), .155, 1.1885, .0225                      # menteşe (y, z), açıklık (radyan), dudak çizgisi, yarım genişlik
def cene_w(P):
    """Çeneyle inen payın miktarı; P açık ağızdaki yerdir. Dudak köşesinde sıfırdan başlar, aşağı doğru bire çıkar."""
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; prof = np.sqrt(np.maximum(1 - (x / AGIZ_EN) ** 2, 0)); g = ACI * np.maximum(y - MENTESE[0], 0) * prof; alt = AGIZ_Z - g
    return np.where(z > AGIZ_Z - g * .5, 0, prof + (1 - prof) * smooth(0, .024, alt - z)) * smooth(.055, .105, y)
def dondur_cene(P, a):
    y, z = P[..., 1] - MENTESE[0], P[..., 2] - MENTESE[1]; Q = P.copy(); Q[..., 1] = MENTESE[0] + y * np.cos(a) - z * np.sin(a); Q[..., 2] = MENTESE[1] + y * np.sin(a) + z * np.cos(a); return Q
def kapat(P): return dondur_cene(P, ACI * cene_w(P))
def bas_acik(P):
    d = head(kapat(P)); g = ACI * np.maximum(P[..., 1] - MENTESE[0], .06); k = np.sqrt((P[..., 0] / AGIZ_EN) ** 2 + ((P[..., 2] - AGIZ_Z + g * .5) / (g * .5)) ** 2); return smax(d, -np.maximum((k - 1) * .0085, .112 - P[..., 1]), .0015)
def disler(P): Q = mirror(P); q = Q.copy(); q[..., 2] = 0; return smax(tube(q, [(0, .1475, 0, .0030), (.011, .1435, 0, .0030), (.0185, .1330, 0, .0028)]), np.abs(P[..., 2] - 1.1895) - .0052, .0015)
def dil(P): return ellipsoid(P, (0, .1290, 1.1790), (.0130, .0150, .0045))
def lids(P):
    Q = mirror(P); g = GOZ; up = tube(Q, [(g - .0165, .1385, 1.2595, .0030), (g - .004, .1478, 1.2672, .0044), (g + .009, .1436, 1.2668, .0044), (g + .0175, .1310, 1.2595, .0032)]); lo_ = tube(Q, [(g - .0155, .1390, 1.2580, .0026), (g - .001, .1470, 1.2538, .0029), (g + .0165, .1315, 1.2578, .0026)]); return np.minimum(up, lo_)
def lash(P): Q = mirror(P); g = GOZ; return tube(Q, [(g - .0150, .1405, 1.2592, .0009), (g - .004, .1508, 1.2648, .0013), (g + .009, .1470, 1.2645, .0014), (g + .0185, .1325, 1.2588, .0011)])
def eyeball(P): return ellipsoid(P, (GOZ, .1315, 1.2610), (.0145, .0145, .0145))
def iris(P): return ellipsoid(P, (GOZ, .1432, 1.2608), (.0066, .0036, .0066))
def pupil(P): return ellipsoid(P, (GOZ, .1457, 1.2608), (.0034, .0018, .0034))
def ear(P): d = ellipsoid(P, (.0800, .036, 1.250), (.0095, .0195, .0310)); d = smax(d, -ellipsoid(P, (.0900, .040, 1.252), (.0060, .0110, .0190)), .004); return smin(d, ellipsoid(P, (.0770, .041, 1.228), (.0060, .0100, .0100)), .006)
def _locks():
    """Tepedeki dalgalı tutamlar: kökten öne ve yana yatar, alnın üstüne düşer."""
    rng = np.random.default_rng(11); out = []
    for i in range(74):
        z = 1 - (i + .5) / 74 * .62; a = i * 2.39996; r = math.sqrt(1 - z * z); n = np.array([r * math.cos(a), r * math.sin(a), z]); c = np.array([0, .052, 1.288]); e = np.array([.0745, .0975, .086]); p = c + n * e
        if n[1] < -.55 or (n[1] < 0 and z < .55): continue
        yon = np.array([n[0] * .9 + rng.normal() * .35, .75 + .3 * n[1], .30 - .35 * max(0, n[1])]); yon -= n * (yon @ n); yon /= np.linalg.norm(yon); yan = np.cross(n, yon); f = rng.uniform(0, 6.28); L = rng.uniform(.040, .056); lift = .017 + .019 * max(z, 0); pts = []
        for k in range(6):
            t = k / 5; w = .0068 * math.sin(f + t * 5.6); q = p + yon * L * (t - .25) + n * (lift * math.sin(min(1, t * 1.5 + .25) * 1.57) - .012 * t * t) + yan * w; pts.append((*q, .0104 * (1 - .74 * t ** 1.7)))
        out.append(pts)
    out += [[(.014, .112, 1.384, .010), (.024, .146, 1.380, .009), (.034, .160, 1.364, .007), (.036, .160, 1.348, .004), (.030, .157, 1.336, .0014)], [(-.018, .112, 1.388, .010), (-.022, .148, 1.386, .009), (-.034, .160, 1.370, .007), (-.046, .152, 1.354, .003)],
            [(-.002, .114, 1.390, .010), (.000, .152, 1.388, .009), (.010, .167, 1.372, .007), (.008, .168, 1.354, .0035), (.000, .164, 1.340, .0014)], [(.040, .094, 1.376, .010), (.050, .126, 1.368, .009), (.060, .136, 1.350, .006), (.060, .130, 1.334, .0022)], [(-.044, .094, 1.374, .010), (-.054, .122, 1.366, .009), (-.062, .128, 1.348, .006), (-.062, .120, 1.334, .002)]]
    return tuple(tuple(tuple(float(v) for v in q) for q in p) for p in out)
LOCKS = _locks()
def hair(P):
    x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]; s_ = skull(P); line = np.interp(y, (-.08, -.03, .02, .032, .056, .062, .085, .11, .16), (1.195, 1.195, 1.215, 1.262, 1.262, 1.300, 1.312, 1.326, 1.338)).astype(np.float32)
    yan = smax(s_ - .0055 - .0030 * smooth(1.27, 1.31, z) + .0009 * np.sin(P[..., 0] * 700 + z * 300) * np.sin(y * 640 + z * 250), line - z, .006)                                                  # kısa yanlar ve ense
    tepe = smax(s_ - .026 * smooth(1.300, 1.350, z), 1.315 + .02 * smooth(.08, .14, y) - z, .010); d = smin(yan, tepe, .012)
    F = P.reshape(-1, 3); D = d.reshape(-1).copy()
    for p in LOCKS:                                                                                                     # her tutam yalnız kendi çevresinde hesaplanır
        q = np.array(p, np.float32); i = np.nonzero(((F > q[:, :3].min(0) - .022) & (F < q[:, :3].max(0) + .022)).all(1))[0]
        if len(i): D[i] = smin(D[i], tube(F[i], p, 3), .0045)
    d = D.reshape(d.shape)
    return smax(d + .0009 * np.sin(P[..., 0] * 900 + 6 * np.sin(y * 70 + z * 60)), -(s_ + .007), .002)

# ---------------------------------------------------------------- pantolon ve ayakkabı
def legs(P):
    d = None
    for t in (1, -1): q = tube(P, [(t * .085, .01, .555, .098), (t * .125, .20, .552, .084), (t * .165, .435, .545, .066), (t * .166, .452, .47, .064), (t * .160, .430, .28, .057), (t * .157, .415, .105, .055)], 6); d = q if d is None else smin(d, q, .03)
    d = smin(d, ellipsoid(P, (0, .0, .555), (.170, .135, .105)), .05); z = P[..., 2]; d = d + .0024 * wrinkle(P, 12, 34, 6) + .0022 * np.sin(z * 120 + P[..., 0] * 40) * smooth(.22, .12, z); return smax(d, np.maximum(.085 - z, z - .625), .006)
def shoe(P): q = tube(P, [(.157, .395, .055, .040), (.158, .450, .058, .043), (.162, .520, .042, .040), (.166, .590, .034, .030)], 5); q = smin(q, tube(P, [(.157, .408, .06, .042), (.157, .412, .12, .040)]), .03); return smax(q, .012 - P[..., 2], .004)
def sole(P): q = P.copy(); q[..., 2] = 0; a = tube(q, [(.157, .392, 0, .041), (.158, .450, 0, .040), (.163, .530, 0, .044), (.166, .590, 0, .032)], 5); return smax(a, np.maximum(-P[..., 2], P[..., 2] - np.where(P[..., 1] < .435, .020, .014)), .002)

lo = lambda *p: tuple(np.min(np.array(p), 0)); hi = lambda *p: tuple(np.max(np.array(p), 0))
sz = [W(u, s, f) for u in (-.02, .45) for s in (-.14, .14) for f in (-.16, .01)]; nk = [W(u, s, f) for u in (.30, 1.09) for s in (-.035, .035) for f in (-.075, .015)]
hr = [np.array(DIRSEK_R) + .05, np.array(DIRSEK_R) - .05] + [W(u, s, f) for u in (.07, .24) for s in (-.02, .15) for f in (0, .12)]; hl = [np.array(DIRSEK_L) + .05, np.array(DIRSEK_L) - .05] + [W(u, s, f) for u in (.64, .79) for s in (-.13, .05) for f in (-.10, .05)]
fl = [W(u, s, f) for u in (.66, .78) for s in (-.065, .02) for f in (-.04, .05)]; pk = [W(u, s, f) for u in (.18, .22) for s in (-.02, .04) for f in (0, .04)]
wt = [np.array(BILEK_L) + .07, np.array(BILEK_L) - .07]; cf = [np.array(p) + t for p in (DIRSEK_R, BILEK_R) for t in (-.07, .07)]; cl = [np.array(p) + t for p in (DIRSEK_L, BILEK_L) for t in (-.07, .07)]
parts = [("Gomlek", "Gomlek", shirt, (-.42, -.16, .49), (.46, .32, 1.14), .0065, 5600, "deri", False), ("Yaka", "Gomlek", shirt_collar, (-.13, -.08, .96), (.13, .17, 1.13), .0035, 900, "Govde", False), ("Pat", "Gomlek", placket, (-.03, .06, .52), (.03, .18, .98), .003, 260, "Govde", False),
         ("Dugme", "Dugme", buttons, (-.01, .12, .80), (.01, .17, .96), .0016, 150, "Govde", False), ("Gogus", "Ten", chest_skin, (-.11, -.08, .92), (.11, .16, 1.13), .005, 700, "Govde", False), ("Manset", "Gomlek", cuffs, lo(*cf, *cl), hi(*cf, *cl), .005, 700, "altkol", False),
         ("El_r", "Ten", hand_r, lo(*hr), hi(*hr), .0034, 3000, "kol_r", False), ("El_l", "Ten", hand_l, lo(*hl), hi(*hl), .0034, 2200, "kol_l", False), ("Tezene", "Tezene", pick, lo(*pk), hi(*pk), .0014, 100, "El_r", False),
         *[(f"Parmak{i + 1}", "Ten", (f1, f2, f3, f4)[i], lo(*fl), hi(*fl), .0028, 330, f"Parmak{i + 1}", False) for i in range(4)], ("Yuzuk", "Altin", ring_gold, lo(*fl), hi(*fl), .0016, 160, "Parmak3", False), ("Saat", "Altin", watch, lo(*wt), hi(*wt), .0024, 420, "AltKol_l", False),
         ("Bas", "Ten", bas_acik, (-.10, -.06, 1.09), (.10, .21, 1.39), .0020, 13000, "bas", False), ("Disler", "Dis", disler, (-.03, .12, 1.18), (.03, .16, 1.20), .0011, 260, "Kafa", False), ("Dil", "Dil", dil, (-.02, .11, 1.17), (.02, .15, 1.19), .0016, 120, "Cene", False), ("Kapak_goz", "Ten", lids, (.0, .11, 1.245), (.06, .16, 1.28), .0014, 300, "Kafa", True), ("Kirpik", "Bebek", lash, (.01, .125, 1.250), (.06, .156, 1.272), .0009, 160, "Kafa", True),
         ("Goz", "GozAk", eyeball, (.01, .11, 1.24), (.055, .15, 1.28), .0025, 160, "Kafa", True), ("Iris", "Iris", iris, (.02, .135, 1.25), (.045, .15, 1.27), .0009, 220, "Kafa", True), ("GozBebek", "Bebek", pupil, (.026, .142, 1.254), (.040, .149, 1.268), .0006, 120, "Kafa", True),
         ("Kulak", "Ten", ear, (.062, .005, 1.20), (.098, .07, 1.29), .0022, 320, "Kafa", True), ("Sac", "Sac", hair, (-.115, -.085, 1.18), (.115, .185, 1.43), .0028, 8500, "Kafa", False),
         ("Pantolon", "Pantolon", legs, (-.27, -.16, .07), (.27, .54, .64), .0075, 3600, "Kok", False), ("Ayakkabi", "Ayakkabi", shoe, (.10, .34, 0), (.22, .64, .17), .004, 520, "Ayak", True), ("Taban", "Taban", sole, (.10, .34, -.004), (.22, .64, .03), .004, 200, "Ayak", True),
         ("Tekne", "Dilim1", bowl, lo(*sz), hi(*sz), .0045, 2600, "Saz", False), ("KapakTahta", "Kapak", board, lo(*sz), hi(*sz), .0030, 900, "Saz", False), ("Sap", "Klavye", neck_wood, lo(*nk), hi(*nk), .0035, 700, "Saz", False), ("Klavye", "Siyah", fingerboard, lo(*nk), hi(*nk), .0022, 200, "Saz", False)]
objs = sculpt(parts, mats, args[0], globals(), job=opt.get("is"))
if "is" in opt: sys.exit()

# başı kapalı yerine getir
for o in objs:
    if o.name == "Bas":
        co = np.array([v.co for v in o.data.vertices], np.float32); ACIK_CO = co.copy(); CENE_W = cene_w(co); co = kapat(co); o.data.vertices.foreach_set("co", co.ravel()); o.data.update(); BAS_ICI = (head(co) < -.0011) & (np.abs(ACIK_CO[:, 0]) < AGIZ_EN + .002) & (ACIK_CO[:, 1] > .09) & (np.abs(ACIK_CO[:, 2] - 1.180) < .022)

# tekne dilimleri: açık ve koyu ağaç şeritleri; kapağın kenarı koyu yanık
for o in objs:
    if o.name == "Tekne":
        o.data.materials.append(mats["Dilim2"])
        for p in o.data.polygons: q = (np.array(p.center) - SAZ0) @ AXES; p.material_index = 1 if q[2] < -.004 and int((math.atan2(-q[2], q[1]) / math.pi) * 15) % 2 else 0
    if o.name == "KapakTahta":
        o.data.materials.append(mats["Dilim1"])
        for p in o.data.polygons: q = (np.array(p.center) - SAZ0) @ AXES; p.material_index = 1 if abs(q[1]) > float(width(q[0])) - .009 or q[0] < .008 else 0

# ---------------------------------------------------------------- düz parçalar: teller, perdeler, burgular, sandalye, mikrofon
def ekle(me, mat, bag, ad):
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mats[mat]); o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); o["bag"] = bag; objs.append(o); return o
def cyl(a, b, r, mat, bag, r2=None, n=10, ad="Cubuk"):
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat("Z", "Y").to_matrix().to_4x4(); v, f = [], []; r2 = r if r2 is None else r2
    for k, (z, rr) in enumerate(((0, r), (d.length, r2))):
        for rep in range(2): v += [Matrix.Translation(a) @ q @ Vector((rr * math.cos(math.tau * i / n), rr * math.sin(math.tau * i / n), z)) for i in range(n)]
    f = [(i, (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)] + [tuple(range(2 * n - 1, n - 1, -1)), tuple(range(3 * n, 4 * n))]; me = bpy.data.meshes.new(ad); me.from_pydata([tuple(x) for x in v], [], f); me.update(); return ekle(me, mat, bag, ad)
def yol(pts, r, mat, bag, n=8, ara=6): c = curve(pts, ara); [cyl(a, b, r, mat, bag, n=n) for a, b in zip(c[:-1], c[1:])]
def kutu(c, half, mat, bag, bev=.006, M=None):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2); bmesh.ops.scale(bm, vec=half, verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, affect="EDGES", profile=.5)
    bm.transform(Matrix.Translation(c) @ (M.to_4x4() if M else Matrix())); me = bpy.data.meshes.new("Kutu"); bm.to_mesh(me); bm.free(); return ekle(me, mat, bag, "Kutu")
SM = Matrix([list(r) for r in AXES])
for g, s in enumerate((-.0085, 0, .0085)):
    for k in ((-.0011, .0011) if g != 1 else (-.0011, .0011)): cyl(W(.004, s * 1.6 + k, .004), W(.105, s * 1.25 + k, .0135), .00055, "Tel", "Saz", n=4); cyl(W(.105, s * 1.25 + k, .0135), W(SAP, s * .95 + k, .0105), .00055, "Tel", "Saz", n=4); cyl(W(SAP, s * .95 + k, .0105), W(SAP + .035 + .03 * g, s * 1.1 + k, -.004 - .0096 * g), .00055, "Tel", "Saz", n=4)
kutu(W(.105, 0, .0075), (.0022, .026, .0055), "Klavye", "Saz", .001, SM); kutu(W(SAP, 0, .0065), (.002, .0155, .0038), "Perde", "Saz", .0008, SM); kutu(W(.006, 0, .004), (.004, .020, .004), "Krom", "Saz", .001, SM)
kutu(W(.232, 0, .0062), (.0115, .036, .0042), "Siyah", "Saz", .002, SM); [cyl(W(.232, s, .010), W(.232, s, .0112), .0028, "Krom", "Saz", n=8) for s in (-.026, -.0155, -.005, .005, .0155, .026)]           # manyetik
for u, s in ((.085, -.085), (.125, -.096)): cyl(W(u, s, .003), W(u, s, .015), .0085, "Siyah", "Saz", n=14); cyl(W(u, s, .015), W(u, s, .0162), .0060, "Krom", "Saz", n=14)                                                   # ses düğmeleri
f_, u_ = 1.0, .105; T = SAP - u_
for i in range(1, 23):
    u = SAP - T * (1 - 2 ** (-i * .78 / 12 * 1.05))
    if u > .385: cyl(W(u, -.0155, .0068), W(u, .0155, .0068), .0011, "Perde", "Saz", n=6); cyl(W(u, -.0158, -.006), W(u, -.0158, .0068), .0009, "Perde", "Saz", n=5); cyl(W(u, .0158, -.006), W(u, .0158, .0068), .0009, "Perde", "Saz", n=5)
for i in range(4): u = SAP + .030 + i * .029; c = -(u - SAP) * .32; cyl(W(u, 0, c - .004), W(u, 0, c + .024), .0030, "Klavye", "Saz", n=8); cyl(W(u, 0, c + .020), W(u, 0, c + .040), .0050, "Klavye", "Saz", .0090, n=10)
for i in range(3): u = SAP + .044 + i * .029; c = -(u - SAP) * .32 - .008; cyl(W(u, .010, c), W(u, .036, c), .0030, "Klavye", "Saz", n=8); cyl(W(u, .032, c), W(u, .054, c), .0050, "Klavye", "Saz", .0090, n=10)
yol([W(.02, -.05, -.03), (.30, .20, .60), (.33, .22, .40), (.34, .16, .12), (.36, .02, .008), (.50, -.25, .006), (.62, -.55, .006)], .0032, "Siyah", "Kok", 6)                                                                    # saz kablosu
# altın zincir
C_ = curve([(-.052, .012, 1.090), (-.050, .062, 1.050), (-.026, .112, 1.008), (0, .127, .988), (.026, .112, 1.008), (.050, .062, 1.050), (.052, .012, 1.090)], 7); [cyl(a, b, .0021, "Altin", "Govde", n=6) for a, b in zip(C_[:-1], C_[1:])]
# sandalye
kutu((0, .015, .432), (.215, .215, .028), "Kadife", "Kok", .018); kutu((0, -.232, .80), (.190, .020, .150), "Kadife", "Kok", .016); kutu((0, .015, .400), (.205, .205, .008), "Altin", "Kok", .003)
for t in (1, -1): yol([(t * .185, -.170, 0), (t * .188, -.185, .40), (t * .185, -.225, .66), (t * .180, -.250, .97)], .0105, "Altin", "Kok", 8); cyl((t * .190, .195, 0), (t * .180, .185, .40), .0105, "Altin", "Kok"); cyl((t * .186, -.178, .20), (t * .186, .190, .20), .0070, "Altin", "Kok", n=8)
yol([(-.180, -.250, .97), (-.09, -.258, .990), (.09, -.258, .990), (.180, -.250, .97)], .0105, "Altin", "Kok", 8)
# ayaklı mikrofon
MB, MT = (.46, .70), (.030, .232, 1.176)
for i in range(3): a = math.tau * i / 3 + .5; cyl((MB[0], MB[1], .09), (MB[0] + .24 * math.cos(a), MB[1] + .24 * math.sin(a), .012), .0075, "Siyah", "Kok", n=8)
cyl((*MB, .07), (*MB, .75), .0110, "Siyah", "Kok"); cyl((*MB, .75), (*MB, 1.24), .0080, "Krom", "Kok"); cyl((*MB, .73), (*MB, .77), .0170, "Siyah", "Kok"); cyl((*MB, 1.22), (*MB, 1.265), .0160, "Siyah", "Kok")
d_ = _n(np.array(MT) - np.array([*MB, 1.245])); e_ = np.array(MT) - d_ * .165; cyl(np.array([*MB, 1.245]) - d_ * .12, e_ + d_ * .03, .0065, "Krom", "Kok", n=8); cyl(e_, np.array(MT) - d_ * .045, .0110, "Siyah", "Kok", .0185, n=14); cyl(np.array(MT) - d_ * .047, np.array(MT) - d_ * .037, .0225, "Krom", "Kok", n=16)
bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=.0245, location=tuple(np.array(MT) - d_ * .018)); o = bpy.context.object; bpy.ops.object.transform_apply(location=True); o.data.materials.append(mats["Krom"]); [setattr(p, "use_smooth", True) for p in o.data.polygons]; o["bag"] = "Kok"; objs.append(o)

# ---------------------------------------------------------------- iskelet
m3 = lambda a, k=(-1, 1, 1): tuple(np.array(a) * k)
B = {"Kok": ((0, 0, 0), (0, 0, .2), None), "Govde": ((0, 0, .60), (0, .02, 1.02), "Kok"), "Boyun": ((0, .010, 1.07), (0, .035, 1.165), "Govde"), "Kafa": ((0, .035, 1.165), (0, .060, 1.36), "Boyun"), "Cene": ((0, .045, 1.225), (0, .150, 1.165), "Kafa"), "Saz": (tuple(SAZ0), W(SAP, 0, 0), "Govde"),
     "UstKol_r": (OMUZ, DIRSEK_R, "Govde"), "AltKol_r": (DIRSEK_R, BILEK_R, "UstKol_r"), "El_r": (BILEK_R, W(.175, .055, .066), "AltKol_r"), "UstKol_l": (m3(OMUZ), DIRSEK_L, "Govde"), "AltKol_l": (DIRSEK_L, BILEK_L, "UstKol_l"), "El_l": (BILEK_L, W(.718, -.036, -.024), "AltKol_l"),
     "Ayak_r": ((.157, .400, .02), (.166, .60, .02), "Kok"), "Ayak_l": ((-.157, .400, .02), (-.166, .60, .02), "Kok")}
for i, (a, b) in enumerate(FING): B[f"Parmak{i + 1}"] = (W(a, -.046, -.020), W(b, -.026, .029), "El_l")
arm = bpy.data.armatures.new("Iskelet"); rig = bpy.data.objects.new("Sazci", arm); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
for n, (a, b, p) in B.items(): e = arm.edit_bones.new(n); e.head, e.tail = a, b
for n, (a, b, p) in B.items():
    if p: arm.edit_bones[n].parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")
def seg(P, a, b): a, b = np.array(a), np.array(b); ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[:, None] * ab, axis=1)
def soft(P, items, k):
    D = np.stack([d for _, d in items], 1); M = np.exp(-(D - D.min(1, keepdims=True)) / k); return {n: M[:, i] for i, (n, _) in enumerate(items)}
def armw(P, e, wr=None):
    """Kol zinciri: dirsek ve bilekte yumuşak geçiş."""
    a, b, c = (np.array(B[x + e][0]) for x in ("UstKol", "AltKol", "El")); n1 = _n(_n(b - a) + _n(c - b)); t = smooth(-.035, .035, (P - b) @ n1); h = np.array(B["El" + e][1]); n2 = _n(_n(c - b) + _n(h - c)); w = smooth(-.022, .022, (P - c) @ n2) * t
    return {"UstKol" + e: 1 - t, "AltKol" + e: t - w, "El" + e: w}
def weights(o):
    P = np.array([v.co for v in o.data.vertices]); b = o["bag"]; left = P[:, 0].mean() < 0
    if b == "Ayak": return {"Ayak" + ("_l" if left else "_r"): np.ones(len(P))}
    if b in ("kol_r", "kol_l"): return armw(P, b[3:])
    if b == "altkol": k = P[:, 0] > 0; return {"AltKol_r": k * 1.0, "AltKol_l": ~k * 1.0}
    if b == "bas": k = smooth(1.115, 1.165, P[:, 2] + .25 * np.clip(P[:, 1] - .05, 0, .1)); g = smooth(1.115, 1.085, P[:, 2]); c = np.minimum(CENE_W, 1) * k; return {"Kafa": k - c, "Cene": c, "Govde": g * (1 - k), "Boyun": (1 - k) * (1 - g)}
    if b == "deri":
        x = P[:, 0]; k = smooth(.135, .215, np.abs(x) + .30 * np.clip(1.0 - P[:, 2], 0, .1)) * (np.minimum(seg(P, OMUZ, DIRSEK_R), seg(P, m3(OMUZ), DIRSEK_L)) < .085); near = np.minimum(np.minimum(seg(P, OMUZ, DIRSEK_R), seg(P, DIRSEK_R, BILEK_R)), np.minimum(seg(P, m3(OMUZ), DIRSEK_L), seg(P, DIRSEK_L, BILEK_L)))
        k = np.where(np.abs(x) > .24, 1, k) * (near < .09); out = {"Kok": (1 - k) * smooth(.66, .54, P[:, 2]), "Govde": (1 - k) * (1 - smooth(.66, .54, P[:, 2]))}
        for e, s in (("_r", x > 0), ("_l", x <= 0)):
            for n, w in armw(P, e).items(): out[n] = k * s * w
        return out
    return {b: np.ones(len(P))}
for o in objs:
    Wt = weights(o); names = list(Wt); M = np.stack([Wt[n] for n in names], 1).astype(float); order = np.argsort(-M, 1)[:, 4:]
    if order.shape[1]: np.put_along_axis(M, order, 0, 1)
    M[M < .01] = 0; M /= M.sum(1, keepdims=True)
    for i, n in enumerate(names):
        nz = np.nonzero(M[:, i])[0]
        if len(nz): g = o.vertex_groups.new(name=n); [g.add([int(v)], float(M[v, i]), "REPLACE") for v in nz]
# ---------------------------------------------------------------- tek doku: altta her malzemeye bir kare, üstte başın silindirik açılımı (yüz burada boyanır)
TW, TH, SER = 2048, 1024, 64; ADLAR = list(COLORS); Z0, Z1 = 1.085, 1.385; EKSEN = (0, .055)
def ac(a): t = a / math.pi; return .5 + .5 * t * (1.5 - .5 * np.abs(t))                                                                               # açıdan u'ya: ön yüze daha çok yer
def kapa(u): k = 2 * u - 1; t = 1.5 - np.sqrt(np.maximum(2.25 - 2 * np.abs(k), 0)); return np.sign(k) * t * math.pi
def baski(ad, renk, deger):
    im = bpy.data.images.new(ad, TW, TH, alpha=True); im.colorspace_settings.name = "sRGB" if renk else "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; im.pixels.foreach_set(deger.astype(np.float32).ravel()); im.filepath_raw = os.path.join(args[0], ad + ".png"); im.file_format = "PNG"; im.save(); return im
def bul(n, M, ax):
    k = np.exp(-.5 * (np.arange(-3 * n, 3 * n + 1) / n) ** 2); k /= k.sum(); return np.apply_along_axis(lambda v: np.convolve(v, k, "same"), ax, M)
def yuz_dokusu():
    H = TH - SER; K = 4                                                                                               # yüzey dörtte bir sıklıkta aranır, arası doldurulur
    def izgara(w, h): A, Z = np.meshgrid(kapa((np.arange(w) + .5) / w), Z0 + (Z1 - Z0) * (np.arange(h) + .5) / h); return A, np.stack([np.sin(A), np.cos(A)], -1).astype(np.float32), Z
    def yuzey(D, Z, r): P = np.empty(D.shape[:2] + (3,), np.float32); P[..., 0] = D[..., 0] * r; P[..., 1] = EKSEN[1] + D[..., 1] * r; P[..., 2] = Z; return P
    A, D, Z = izgara(TW // K, H // K); r = np.full(A.shape, .16, np.float32)
    for _ in range(20): r = np.clip(r - head(yuzey(D, Z, r)) * .85, .01, .2)
    A, D, Z = izgara(TW, H); iu = (np.arange(TW) + .5) / K - .5; iz = (np.arange(H) + .5) / K - .5; r = np.stack([np.interp(iu, np.arange(r.shape[1]), q) for q in r]); r = np.stack([np.interp(iz, np.arange(r.shape[0]), q) for q in r.T], 1); P = yuzey(D, Z, r)
    rng = np.random.default_rng(4); ham = rng.random(A.shape); tel = bul(5, bul(1, ham, 1), 0); tel = np.clip((tel - tel.mean()) / tel.std() * .28 + .5, 0, 1); leke = bul(14, bul(14, ham, 0), 1); leke = (leke - leke.mean()) / leke.std()
    x, y, zz = np.abs(P[..., 0]), P[..., 1], P[..., 2]; on = smooth(.06, .10, y) * smooth(1.125, 1.16, zz); T = np.array(COLORS["Ten"][0]); C = np.ones(A.shape + (3,)) * T; kar = lambda C, R, m: C + (np.array(R) - C) * m[..., None]
    C *= 1 + (.012 * leke * on)[..., None]; C = kar(C, (.80, .47, .37), .42 * on * np.exp(-((x / .016) ** 2 + ((zz - 1.230) / .014) ** 2))); C = kar(C, (.80, .50, .39), .22 * on * np.exp(-(((x - .043) / .018) ** 2 + ((zz - 1.232) / .016) ** 2)))   # burun ve yanak kızarıklığı
    C = kar(C, (.55, .37, .29), .42 * on * np.exp(-(((x - GOZ) / .017) ** 2 + ((zz - 1.2525) / .0070) ** 2))); C = kar(C, (.60, .41, .32), .30 * on * np.exp(-(((x - GOZ) / .017) ** 2 + ((zz - 1.272) / .006) ** 2)))                         # göz altı ve kapağı
    C = kar(C, (.55, .38, .30), .30 * on * np.exp(-((seg2(x, zz, [(.020, 1.222, 0), (.031, 1.206, 0)]) / .0022) ** 2)))
    L = lip(P); C = kar(C, (.71, .41, .36), .88 * L); C = kar(C, (.34, .16, .14), .85 * np.exp(-((seg2(x, zz, [(0, 1.1885, 0), (.013, 1.1882, 0), (.0265, 1.1895, 0)]) / .0011) ** 2)) * on)
    S_ = np.array(COLORS["Sac"][0]) * 1.05; b = beard(P); m = clamp(b + (tel - .5) * 4.2 * b * (1 - b)); C = kar(C, S_, m * .95); k = brow(P); C = kar(C, S_, clamp(k * (.70 + .55 * tel))); C = kar(C, T * .55 + S_ * .45, .55 * smooth(1.318, 1.336, zz) * smooth(.03, .06, y))
    p = COLORS["Ten"][1] + .10 * L + .06 * on * np.exp(-((x / .02) ** 2)); p = p * (1 - .55 * np.maximum(m, k)); return np.clip(C, 0, 1), p
R_ = np.ones((TH, TW, 4)); M_ = np.zeros((TH, TW, 4)); KARE = TW // len(ADLAR)
for i, n in enumerate(ADLAR): c, sm, me = COLORS[n]; R_[:SER, i * KARE:(i + 1) * KARE, :3] = c; M_[:SER, i * KARE:(i + 1) * KARE] = (me, 0, 0, sm)
C_, p_ = yuz_dokusu(); R_[SER:, :, :3] = C_; M_[SER:, :, 3] = p_; renk_ = baski("SazciRenk", True, R_); parlak_ = baski("SazciParlak", False, M_)
for o in objs:
    me = o.data; lay = me.uv_layers.new(name="UV"); ad = [m.name for m in me.materials]
    for p in me.polygons:
        if o.name == "Bas":
            a = [math.atan2(me.vertices[v].co.x, me.vertices[v].co.y - EKSEN[1]) for v in p.vertices]
            if max(a) - min(a) > math.pi: a = [math.copysign(math.pi, a[0])] * len(a)
            if sum(BAS_ICI[v] for v in p.vertices) * 2 > len(p.vertices):                                                                              # ağzın içi
                for l in p.loop_indices: lay.data[l].uv = ((ADLAR.index("AgizIci") + .5) * KARE / TW, .5 * SER / TH)
                p.material_index = 0; continue
            for l, v, q in zip(p.loop_indices, p.vertices, a): lay.data[l].uv = (float(ac(q)), (SER + (TH - SER) * min(max((me.vertices[v].co.z - Z0) / (Z1 - Z0), .004), .996)) / TH)
        else:
            for l in p.loop_indices: lay.data[l].uv = ((ADLAR.index(ad[p.material_index]) + .5) * KARE / TW, .5 * SER / TH)
        p.material_index = 0
    me.materials.clear(); m = bpy.data.materials.get("Sazci")
    if not m:
        m = bpy.data.materials.new("Sazci"); m.use_nodes = True; nt = m.node_tree; b_ = nt.nodes["Principled BSDF"]; t1 = nt.nodes.new("ShaderNodeTexImage"); t1.image = renk_; t2 = nt.nodes.new("ShaderNodeTexImage"); t2.image = parlak_; iv = nt.nodes.new("ShaderNodeInvert"); sp = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(t1.outputs[0], b_.inputs["Base Color"]); nt.links.new(t2.outputs[1], iv.inputs[1]); nt.links.new(iv.outputs[0], b_.inputs["Roughness"]); nt.links.new(t2.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[0], b_.inputs["Metallic"])
    me.materials.append(m)
for x in bpy.context.selected_objects: x.select_set(False)
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); body = bpy.context.object; body.name = body.data.name = "SazciGovde"; body.parent = rig; m = body.modifiers.new("Iskelet", "ARMATURE"); m.object = rig
print("TOPLAM ucgen", sum(len(p.vertices) - 2 for p in body.data.polygons), "malzeme", [s.material.name for s in body.material_slots])

if "resim" in opt:
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .5, .55, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8; sc.view_settings.view_transform = "Standard"
    s = bpy.data.lights.new("g", "SUN"); s.energy = 3; so = bpy.data.objects.new("g", s); so.rotation_euler = Euler((-.8, .35, .3)); sc.collection.objects.link(so)
    bpy.ops.mesh.primitive_plane_add(size=8); z = bpy.data.materials.new("z"); bpy.context.object.data.materials.append(z)
    c = bpy.data.cameras.new("k"); co = bpy.data.objects.new("k", c); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 720, 720
    kareler = [((.0, 3.1, 1.25), (0, .1, .70), 58), ((-1.6, 1.9, 1.45), (0, .15, .85), 58), ((.0, 1.15, 1.27), (0, .08, 1.26), 90), ((-.45, .95, 1.25), (0, .09, 1.20), 110), ((.0, 1.15, 1.27), (0, .08, 1.26), 90), ((-.62, .85, 1.30), (0, .07, 1.26), 80), ((.0, 1.0, 1.2), (0, .1, 1.19), 200)]
    for i, (p, t, f) in enumerate(kareler):
        ac_ = {2: 0, 3: 10, 4: 10, 5: 4, 6: 5}.get(i, 0); pb = rig.pose.bones['Cene']; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Matrix.Rotation(math.radians(-ac_), 3, pb.bone.matrix_local.to_3x3().inverted() @ Vector((1, 0, 0))).to_quaternion()
        co.location = p; co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); c.lens = f; sc.render.filepath = opt["resim"].replace(".png", f"{i}.png"); bpy.ops.render.render(write_still=True)

if "fbx" in opt:
    t = Matrix.Rotation(math.pi, 4, "Z"); body.data.transform(t); rig.data.transform(t)   # Unity'de ileri = Blender'da -y
    for x in bpy.context.selected_objects: x.select_set(False)
    rig.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=opt["fbx"], use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, add_leaf_bones=False, bake_space_transform=False)
    print("AKTARILDI")
