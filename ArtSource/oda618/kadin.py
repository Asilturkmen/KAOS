"""Prime Living A618'deki kadın: uzun dalgalı saç, diz hizasında koyu kırmızı elbise, topuklu. Hareketi Unity'de hazır klipler verir.
Çalıştır: blender -b --factory-startup -P ArtSource/oda618/kadin.py -- <önbellek klasörü> [fbx=<çıktı klasörü>] [resim=<önizleme.png>]
Eksen: x sağ, y ileri, z yukarı, metre. İskelet ortak karakterle aynı adlıdır (Unity Humanoid); ek olarak Cene ve Kapak kemikleri vardır."""
import bpy, sys, os, math, numpy as np
from mathutils import Matrix, Vector, Euler
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from yontu import *
args = sys.argv[sys.argv.index("--") + 1:]; opt = dict(a.split("=", 1) for a in args[1:] if "=" in a)
bpy.ops.wm.read_factory_settings(use_empty=True)

# renk (ekrandaki değer). Hepsi tek dokuda birer karedir.
COLORS = {"Ten": (.86, .63, .50), "Sac": (.17, .085, .050), "Elbise": (.45, .045, .11), "Kemer": (.88, .66, .26), "Dudak": (.70, .20, .22), "Agiz": (.20, .04, .05),
          "GozAk": (.93, .91, .89), "Iris": (.22, .12, .06), "Bebek": (.035, .02, .02), "Parilti": (1, 1, 1), "Kas": (.16, .085, .055), "Ayakkabi": (.055, .035, .04), "Oje": (.62, .06, .10), "Far": (.66, .42, .40)}
ADLAR = list(COLORS)
lin = lambda c: tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
mats = {}
for n, c in COLORS.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; m.diffuse_color = (*c, 1); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(c), 1); b.inputs["Roughness"].default_value = .55; mats[n] = m

# ---------------------------------------------------------------- iskelet ölçüleri
SH, EL, WR = (.140, -.008, 1.345), (.362, -.014, 1.345), (.575, -.006, 1.345)
HIP, KNEE, ANK, BALL, TOE = (.082, 0, .890), (.086, .004, .500), (.088, -.030, .118), (.090, .070, .034), (.090, .140, .028)
CENTER = {"pelvis": ((0, 0, .915), (0, 0, 1.010)), "spine_01": ((0, 0, 1.010), (0, .004, 1.105)), "spine_02": ((0, .004, 1.105), (0, 0, 1.215)),
          "spine_03": ((0, 0, 1.215), (0, -.008, 1.380)), "neck_01": ((0, -.008, 1.380), (0, 0, 1.470)), "Head": ((0, 0, 1.470), (0, 0, 1.700))}
FINGERS = {"index": (.026, .030, .023, .020), "middle": (.009, .033, .025, .021), "ring": (-.009, .030, .023, .020), "pinky": (-.026, .025, .019, .018)}
KOK = {"index": .650, "middle": .653, "ring": .650, "pinky": .642}
Z = 1.345
SIDE = {"clavicle": ((.022, .006, 1.355), SH), "upperarm": (SH, EL), "lowerarm": (EL, WR), "hand": (WR, (.650, 0, Z)), "thigh": (HIP, KNEE), "calf": (KNEE, ANK), "foot": (ANK, BALL), "ball": (BALL, TOE)}
for f, (y, a, b, c) in FINGERS.items():
    x = KOK[f]
    for i, l in enumerate((a, b, c)): SIDE[f"{f}_0{i + 1}"] = ((x, y, Z), (x + l, y * 1.03, Z)); x += l
THUMB = [(.592, .020, 1.338), (.615, .042, 1.330), (.637, .056, 1.326), (.657, .066, 1.324)]
for i in range(3): SIDE[f"thumb_0{i + 1}"] = (THUMB[i], THUMB[i + 1])

# ---------------------------------------------------------------- baş
def head_kaba(P):
    Q = mirror(P); d = ellipsoid(P, (0, .000, 1.602), (.086, .100, .100))
    d = smin(d, ellipsoid(P, (0, .022, 1.556), (.060, .074, .070)), .040)
    d = smin(d, tube(Q, [(.048, .012, 1.548, .014), (.034, .048, 1.512, .014), (.010, .070, 1.503, .013)], 5), .026)
    d = smin(d, ellipsoid(P, (0, .066, 1.507), (.020, .020, .016)), .026)
    return smin(d, ellipsoid(Q, (.038, .058, 1.558), (.024, .024, .020)), .022)
GOZ_X, GOZ_Z = .0325, 1.586
def head_goz(P):
    d = smax(head_kaba(P), -ellipsoid(mirror(P), (GOZ_X, .104, GOZ_Z), (.0185, .024, .0115)), .008)
    n = tube(P, [(0, .090, 1.592, .0042), (0, .0980, 1.572, .0048), (0, .1025, 1.559, .0064)], 5)
    n = smin(n, ellipsoid(mirror(P), (.0072, .0935, 1.5565), (.0052, .0075, .0048)), .006); return smin(d, n, .012)
def yuzey(x, z, fn=head_goz):
    """Verilen (x, z) için yüzün en öndeki noktasının y'si."""
    y = np.linspace(.02, .14, 1201, dtype=np.float32); P = np.stack([np.full_like(y, x), y, np.full_like(y, z)], -1); i = np.nonzero(fn(P) < 0)[0]; return float(y[i.max()]) if len(i) else .08
AGIZ_Z = 1.5275
AY0, AY1 = yuzey(0, AGIZ_Z), yuzey(.020, AGIZ_Z)
def agiz_cizgi(P, r): return tube(mirror(P), [(0, AY0 + .0012, AGIZ_Z, r), (.010, AY0 - .0004, AGIZ_Z + .0002, r), (.0205, AY1 + .0006, AGIZ_Z + .0014, r * .5)], 5)
def head(P): return smax(head_goz(P), -agiz_cizgi(P, .0022), .0012)
def dudak_ust(P): return tube(mirror(P), [(0, AY0 - .0012, AGIZ_Z + .0042, .0040), (.0065, AY0 - .0014, AGIZ_Z + .0056, .0042), (.0135, AY0 - .0034, AGIZ_Z + .0040, .0032), (.0222, AY1 - .0018, AGIZ_Z + .0018, .0011)], 6)
def dudak_alt(P): return tube(mirror(P), [(0, AY0 - .0020, AGIZ_Z - .0058, .0056), (.0085, AY0 - .0026, AGIZ_Z - .0052, .0050), (.0160, AY0 - .0050, AGIZ_Z - .0030, .0032), (.0215, AY1 - .0014, AGIZ_Z + .0004, .0010)], 6)
GY = yuzey(GOZ_X, GOZ_Z)                                       # göz çukurunun dibi
GOZ_Y = GY - .0070; OY = GOZ_Y + .0123                          # göz küresinin merkezi ve önü
def eyeball(P): return ellipsoid(P, (GOZ_X, GOZ_Y, GOZ_Z), (.0147, .0125, .0124))
def iris(P): return ellipsoid(P, (GOZ_X - .0008, OY - .0006, GOZ_Z - .0003), (.0075, .0022, .0075))
def pupil(P): return ellipsoid(P, (GOZ_X - .0008, OY + .0012, GOZ_Z - .0003), (.0037, .0012, .0037))
def glint(P): return ellipsoid(P, (GOZ_X + .0014, OY + .0024, GOZ_Z + .0022), (.0014, .0009, .0014))
def kure(P, r): return ellipsoid(P, (GOZ_X, GOZ_Y, GOZ_Z), (.0147 + r, .0125 + r, .0124 + r))
def lid(P): return smax(np.abs(kure(P, .0016)) - .0011, np.maximum(GOZ_Z + .0040 - P[..., 2], GOZ_Y - P[..., 1]), .0008)        # üst göz kapağı, kırpınca döner
def lash(P):
    g = GOZ_X; return tube(P, [(g - .0140, OY - .0050, GOZ_Z + .0038, .0009), (g - .0040, OY + .0012, GOZ_Z + .0066, .0014), (g + .0070, OY + .0004, GOZ_Z + .0067, .0017), (g + .0150, OY - .0055, GOZ_Z + .0048, .0015), (g + .0196, OY - .0090, GOZ_Z + .0078, .0005)], 5)
def altlid(P):
    g = GOZ_X; return tube(P, [(g - .0140, OY - .0060, GOZ_Z - .0045, .0016), (g - .001, OY - .0012, GOZ_Z - .0088, .0021), (g + .0140, OY - .0070, GOZ_Z - .0048, .0016)], 5)
def far(P):
    g = GOZ_X; return tube(P, [(g - .0140, yuzey(g - .0140, GOZ_Z + .0105) - .0012, GOZ_Z + .0100, .0016), (g + .001, yuzey(g + .001, GOZ_Z + .0135) - .0016, GOZ_Z + .0130, .0030), (g + .0165, yuzey(g + .0165, GOZ_Z + .0110) - .0016, GOZ_Z + .0110, .0018)], 5)
KASLAR = [(.0125, 1.6105, .0022), (.0240, 1.6162, .0026), (.0390, 1.6188, .0021), (.0525, 1.6128, .0009)]
KAS_PTS = [(x, yuzey(x, z) - r * .35, z, r) for x, z, r in KASLAR]
def brow(P): return tube(P, KAS_PTS, 6)
def neck(P): return tube(P, [(0, -.008, 1.340, .047), (0, -.004, 1.420, .0385), (0, .004, 1.505, .040), (0, .008, 1.545, .040)], 6)
def ear(P): return ellipsoid(mirror(P), (.083, -.004, 1.568), (.008, .016, .025))
def kupe(P):
    Q = mirror(P); return np.minimum(ellipsoid(Q, (.0905, .000, 1.544), (.0055, .0055, .0055)), tube(Q, [(.0915, .001, 1.540, .0016), (.0945, .003, 1.515, .0040), (.0945, .003, 1.506, .0052)]))

# ---------------------------------------------------------------- saç: ortadan yana ayrık, omuzdan aşağı dalgalı
def kabuk(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ax = np.abs(x)
    d = ellipsoid(P, (0, -.008, 1.612), (.101, .112, .104))
    perde = column(P, [(1.300, .078, .030, -.082), (1.36, .112, .040, -.080), (1.45, .114, .050, -.062), (1.53, .108, .068, -.042), (1.60, .100, .085, -.022), (1.66, .085, .090, -.010)])
    perde = smax(perde, np.maximum(1.305 - z - .030 * np.sin(x * 55), z - 1.66), .022)
    d = smin(d, perde, .030)
    cizgi = np.interp(ax, (0, .030, .055, .072, .085, .10), (1.668, 1.660, 1.640, 1.605, 1.555, 1.53)).astype(np.float32)
    yuz = np.maximum(np.maximum(.018 - y, z - cizgi), ax - .086); d = smax(d, -yuz, .006)
    d = smax(d, -ellipsoid(P, (0, .060, 1.43), (.110, .080, .100)), .014)                                                      # boyun ve göğüs önü açık
    return d
def _locks():
    rng = np.random.default_rng(5); out = []
    def dalga(pts, a, f, faz):
        c = curve(pts, 5); n = len(c); t = np.linspace(0, 1, n); c[:, 0] += a * np.sin(f * t * math.tau + faz) * t; c[:, 1] += a * .7 * np.cos(f * t * math.tau + faz) * t
        return tuple(tuple(float(v) for v in q) for q in c[::2]) + (tuple(float(v) for v in c[-1]),)
    for s in (1, -1):                                                                                                           # yüzü çerçeveleyen tutamlar
        out.append(dalga([(s * .018, .060, 1.704, .016), (s * .064, .060, 1.672, .019), (s * .090, .042, 1.615, .018), (s * .098, .030, 1.545, .017), (s * .098, .030, 1.470, .016), (s * .104, .040, 1.400, .012), (s * .100, .058, 1.335, .006), (s * .092, .066, 1.300, .002)], .010, 1.6, 0 if s > 0 else 2.2))
        out.append(dalga([(s * .040, .020, 1.708, .018), (s * .092, .010, 1.650, .022), (s * .106, -.008, 1.560, .022), (s * .110, -.020, 1.470, .022), (s * .122, -.035, 1.390, .018), (s * .112, -.040, 1.320, .010), (s * .100, -.040, 1.280, .002)], .011, 1.5, 1.0 + s))
    out.append(dalga([(.026, .082, 1.700, .011), (-.012, .100, 1.684, .018), (-.052, .088, 1.660, .017), (-.076, .064, 1.626, .012), (-.090, .042, 1.590, .006), (-.094, .030, 1.565, .002)], .002, 1.0, 0))   # alnı çapraz geçen perçem
    out.append(dalga([(.028, .082, 1.700, .010), (.052, .086, 1.682, .013), (.072, .068, 1.650, .010), (.086, .046, 1.610, .006), (.092, .034, 1.575, .002)], .002, 1.0, 0))
    for i in range(11):                                                                                                        # arkadaki tutamlar
        u = (i - 5) / 5; x = u * .080; L = rng.uniform(1.285, 1.33); y = -.108 + .030 * u * u
        out.append(dalga([(x * .5, -.070, 1.690, .018), (x, -.108 + .02 * u * u, 1.620, .024), (x * 1.12, y - .008, 1.520, .024), (x * 1.22, y, 1.420, .023), (x * 1.20, y + .006, 1.350, .015), (x * 1.15, y + .010, L, .003)], .012, 1.7, rng.uniform(0, 6.28)))
    return tuple(out)
LOCKS = _locks()
def hair(P):
    d = smax(kabuk(P), -ellipsoid(P, (0, .004, 1.596), (.080, .094, .096)), .004)
    F = P.reshape(-1, 3); D = d.reshape(-1).copy()
    for p in LOCKS:
        q = np.array(p, np.float32); i = np.nonzero(((F > q[:, :3].min(0) - .028) & (F < q[:, :3].max(0) + .028)).all(1))[0]
        if len(i): D[i] = smin(D[i], tube(F[i], p, 3), .026)
    d = D.reshape(d.shape); x, y, z = P[..., 0], P[..., 1], P[..., 2]
    return d + .0007 * np.sin(np.arctan2(y, x) * 70 + 5 * np.sin(z * 38)) * smooth(1.69, 1.66, z)

# ---------------------------------------------------------------- gövde: elbise
def torso(P):
    return smax(column(P, [(.86, .150, .106, -.006), (.93, .156, .108, -.008), (1.00, .132, .092, -.002), (1.085, .108, .080, .002), (1.17, .122, .088, .006),
                      (1.245, .136, .100, .010), (1.305, .142, .090, .000), (1.355, .134, .070, -.008), (1.395, .082, .052, -.010)]), P[..., 2] - 1.394, .024)
def yaka(P): return ellipsoid(P, (0, .072, 1.402), (.068, .082, .068))
def bodice(P):
    Q = mirror(P); d = smin(torso(P), tube(Q, [(.060, -.010, 1.355, .040), (.140, -.010, 1.345, .048), (.205, -.012, 1.345, .041), (.232, -.013, 1.345, .0385)], 5), .032)
    d = smax(d, -yaka(P), .006); d = smax(d, -(neck(P) - .004), .006); d = smax(d, .99 - P[..., 2], .006); return smax(d, Q[..., 0] - .232, .004) - .0012 * wrinkle(P, 4, 55, 5) * smooth(1.16, 1.09, P[..., 2])
def etek(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ang = np.arctan2(x, y)
    d = column(P, [(.515, .156, .118, -.002), (.60, .148, .108, -.002), (.72, .146, .104, -.004), (.82, .154, .108, -.006), (.93, .158, .110, -.008), (1.00, .133, .093, -.002), (1.085, .109, .081, .002)])
    d = d - (.0050 * np.sin(ang * 11 + 1.5 * np.sin(z * 9)) * smooth(.86, .56, z))
    return smax(d, np.maximum(.520 - z + .006 * np.sin(ang * 11), z - 1.06), .006)
def kemer(P): return smax(np.abs(torso(P) - .0035) - .0030, np.abs(P[..., 2] - 1.066) - .0105, .002)
def toka(P): return box(P, (0, .0880, 1.066), (.016, .0045, .0135), .004)
def chest(P):
    d = smin(torso(P) - .0035, neck(P), .034); return smax(d, np.maximum(1.29 - P[..., 2], -(P[..., 1] + .01)), .006)

# ---------------------------------------------------------------- kollar, eller, bacaklar
def arm(P): return tube(P, [(.195, -.012, 1.345, .0340), (.280, -.014, 1.345, .0300), (.362, -.014, 1.345, .0268), (.430, -.012, 1.345, .0285), (.520, -.008, 1.345, .0225), (.580, -.006, 1.345, .0190)], 5)
def hand(P):
    d = smax(box(P, (.622, -.001, Z), (.036, .0340, .0135), .0130), -9 - P[..., 0], .001); d = smin(d, tube(P, [(.570, -.005, Z, .0205), (.605, -.002, Z, .0200)]), .020)
    for f, (y, a, b, c) in FINGERS.items():
        x = KOK[f]; r = {"index": .0087, "middle": .0089, "ring": .0086, "pinky": .0079}[f]
        d = smin(d, tube(P, [(x - .016, y * .98, Z, r * 1.06), (x + a, y * 1.02, Z + .001, r), (x + a + b, y * 1.03, Z, r * .90), (x + a + b + c - .004, y * 1.03, Z - .001, r * .68)], 4), .0042)
    return smin(d, tube(P, [(.588, .012, 1.338, .0150), (.615, .042, 1.330, .0105), (.637, .056, 1.326, .0090), (.654, .065, 1.325, .0068)], 4), .012)
def tirnak(P):
    d = None
    for f, (y, a, b, c) in FINGERS.items():
        x = KOK[f] + a + b + c - .011; e = ellipsoid(P, (x, y * 1.03, Z + .0048), (.0078, .0048, .0026)); d = e if d is None else np.minimum(d, e)
    return d
def leg(P): return tube(P, [(.080, -.004, .91, .066), (.084, .000, .74, .057), (.086, .004, .545, .040), (.086, .008, .500, .0385), (.087, -.010, .395, .0440), (.088, -.020, .300, .0345), (.088, -.028, .160, .0240), (.088, -.030, .110, .0255)], 5)
def foot(P): return smax(smin(tube(P, [(.088, -.034, .120, .0255), (.089, -.004, .084, .0300), (.090, .055, .046, .0305), (.090, .105, .030, .0230)], 5), tube(P, [(.088, -.052, .092, .022), (.088, -.026, .104, .024)]), .016), .010 - P[..., 2], .003)
def ayakkabi(P):
    d = tube(P, [(.088, -.050, .090, .0290), (.089, -.012, .066, .0320), (.090, .060, .030, .0345), (.090, .112, .022, .0250), (.090, .148, .016, .0090)], 6, (1, 1, .86))
    d = smax(d, -ellipsoid(P, (.089, .010, .108), (.034, .074, .052)), .006); d = smin(d, tube(P, [(.088, -.052, .080, .0170), (.088, -.058, .046, .0085), (.088, -.060, .006, .0075)], 5), .007)
    return smax(d, .002 - P[..., 2], .002)
def bilek_bandi(P): return tube(P, [(.063, -.030, .132, .0040), (.088, -.003, .128, .0042), (.113, -.030, .132, .0040), (.088, -.057, .136, .0040), (.063, -.030, .132, .0040)], 8)

# ---------------------------------------------------------------- parçalar
HB = ((-.11, -.11, 1.46), (.11, .13, 1.72))
def kutu3(c, r): return tuple(np.array(c) - r), tuple(np.array(c) + r)
G = (GOZ_X, GOZ_Y, GOZ_Z)
PARTS = [  # ad, malzeme, sdf, alt, üst, voksel, üçgen, bağ, iki yan mı
    ("Bas", "Ten", head, (-.10, -.11, 1.46), (.10, .12, 1.71), .0019, 6000, "bas", 0), ("DudakUst", "Dudak", dudak_ust, (-.028, .06, AGIZ_Z - .006), (.028, .11, AGIZ_Z + .015), .0008, 320, "kafa", 0),
    ("DudakAlt", "Dudak", dudak_alt, (-.028, .06, AGIZ_Z - .016), (.028, .11, AGIZ_Z + .006), .0008, 320, "cene", 0),
    ("Goz", "GozAk", eyeball, *kutu3(G, .018), .0012, 260, "kafa", 1), ("Iris", "Iris", iris, *kutu3((GOZ_X, OY, GOZ_Z), .010), .0006, 160, "kafa", 1), ("GozBebek", "Bebek", pupil, *kutu3((GOZ_X, OY, GOZ_Z), .006), .0005, 80, "kafa", 1),
    ("Parilti", "Parilti", glint, *kutu3((GOZ_X, OY, GOZ_Z), .006), .0005, 40, "kafa", 1), ("Kapak", "Ten", lid, *kutu3(G, .020), .0009, 400, "kapak", 1), ("Kirpik", "Bebek", lash, *kutu3((GOZ_X, OY, GOZ_Z), .028), .0007, 260, "kapak", 1),
    ("AltKapak", "Ten", altlid, *kutu3((GOZ_X, OY, GOZ_Z), .025), .0009, 200, "kafa", 1), ("Far", "Far", far, *kutu3((GOZ_X, OY, GOZ_Z + .012), .026), .0009, 200, "kafa", 1),
    ("Kas", "Kas", brow, (.004, .05, 1.600), (.062, .12, 1.628), .0008, 200, "kafa", 1), ("Kulak", "Ten", ear, (-.095, -.024, 1.54), (.095, .016, 1.60), .002, 300, "kafa", 0),
    ("Kupe", "Kemer", kupe, (-.106, -.010, 1.495), (.106, .012, 1.552), .0012, 300, "kafa", 0), ("Sac", "Sac", hair, (-.145, -.150, 1.265), (.145, .125, 1.735), .0030, 5000, "sac", 0),
    ("Boyun", "Ten", neck, (-.06, -.06, 1.33), (.06, .06, 1.55), .003, 500, "boyun", 0), ("Gogus", "Ten", chest, (-.12, -.05, 1.27), (.12, .12, 1.47), .003, 400, "govde", 0),
    ("Elbise", "Elbise", bodice, (-.245, -.13, .97), (.245, .13, 1.42), .0036, 2000, "govde", 0), ("Etek", "Elbise", etek, (-.18, -.15, .50), (.18, .14, 1.08), .0045, 1600, "etek", 0),
    ("Kemer", "Kemer", kemer, (-.13, -.09, 1.05), (.13, .10, 1.085), .0022, 500, "govde", 0), ("Toka", "Kemer", toka, (-.02, .078, 1.05), (.02, .098, 1.084), .0012, 100, "govde", 0),
    ("Kol", "Ten", arm, (.15, -.06, 1.30), (.61, .04, 1.39), .003, 500, "kol", 1), ("El", "Ten", hand, (.56, -.05, 1.31), (.76, .08, 1.37), .0016, 1300, "el", 1), ("Tirnak", "Oje", tirnak, (.69, -.04, 1.34), (.75, .04, 1.355), .0009, 260, "el", 1),
    ("Bacak", "Ten", leg, (.01, -.09, .09), (.16, .08, .93), .0045, 700, "bacak", 1), ("Ayak", "Ten", foot, (.05, -.08, .0), (.13, .14, .15), .0025, 500, "ayak", 1),
    ("Ayakkabi", "Ayakkabi", ayakkabi, (.045, -.075, -.002), (.135, .165, .125), .0022, 600, "ayak", 1), ("Bant", "Ayakkabi", bilek_bandi, (.055, -.066, .122), (.122, .006, .146), .0018, 200, "bilek", 1),
]
objs = sculpt(PARTS, mats, args[0], globals())

# ---------------------------------------------------------------- iskelet
arm_ = bpy.data.armatures.new("Iskelet"); rig = bpy.data.objects.new("Iskelet", arm_); bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
def bone(name, a, b, parent):
    e = arm_.edit_bones.new(name); e.head, e.tail = a, b; e.parent = arm_.edit_bones.get(parent) if parent else None; e.roll = 0
bone("root", (0, 0, 0), (0, .15, 0), None); last = "root"
for n, (a, b) in CENTER.items(): bone(n, a, b, last); last = n
PARENT = {"clavicle": "spine_03", "upperarm": "clavicle", "lowerarm": "upperarm", "hand": "lowerarm", "thigh": "pelvis", "calf": "thigh", "foot": "calf", "ball": "foot"}
BONES = {n: (np.array(a), np.array(b)) for n, (a, b) in CENTER.items()}
for s, e in ((1, "_r"), (-1, "_l")):
    for n, (a, b) in SIDE.items():
        a, b = (a[0] * s, *a[1:]), (b[0] * s, *b[1:]); par = PARENT.get(n) or ("hand" if n.endswith("01") else n[:-1] + str(int(n[-1]) - 1))
        bone(n + e, a, b, par if par in CENTER else par + e); BONES[n + e] = (np.array(a), np.array(b))
    bone("Kapak" + e, (s * GOZ_X, GOZ_Y, GOZ_Z), (s * (GOZ_X + .02), GOZ_Y, GOZ_Z), "Head")
bone("Cene", (0, .015, 1.548), (0, .085, 1.505), "Head")
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- deri ağırlıkları
def chain(P, names, widths):
    W = {}; left = np.ones(len(P))
    for i, n in enumerate(names[:-1]):
        a, b = BONES[n]; c, d = BONES[names[i + 1]]; axis = (b - a) / np.linalg.norm(b - a) + (d - c) / np.linalg.norm(d - c); axis /= np.linalg.norm(axis)
        t = smooth(-widths[i], widths[i], (P - c) @ axis); W[n] = left * (1 - t); left = left * t
    W[names[-1]] = left; return W
def scale(W, k): return {n: w * k for n, w in W.items()}
def add(*Ws):
    out = {}
    for W in Ws:
        for n, w in W.items(): out[n] = out.get(n, 0) + w
    return out
SPINE = ["pelvis", "spine_01", "spine_02", "spine_03"]
def arm_w(P, e): return chain(P, ["upperarm" + e, "lowerarm" + e, "hand" + e], (.045, .022))
def w_govde(P):
    out = chain(P, SPINE, (.05, .055, .055)); x, z = np.abs(P[:, 0]), P[:, 2]
    clav = smooth(.04, .13, x) * smooth(1.24, 1.34, z) * .7; sh = smooth(.108, .185, x) * np.maximum(smooth(.165, .200, x), smooth(1.260, 1.320, z))
    for e, s in (("_r", 1), ("_l", -1)):
        on = P[:, 0] * s > 0; k = sh * on; c = clav * on * (1 - k); out = add(scale(out, 1 - k - c), {"clavicle" + e: c}, scale(arm_w(P, e), k))
    return out
def w_etek(P):
    z = P[:, 2]; up = chain(P, ["pelvis", "spine_01"], (.05,)); k = smooth(.92, .60, z) * .75; out = scale(up, 1 - k); side = smooth(-.07, .07, P[:, 0])
    return add(out, {"thigh_r": k * side, "thigh_l": k * (1 - side)})
def w_side(P, f):
    e = "_r" if P[:, 0].mean() > 0 else "_l"; return f(P, e)
def w_bacak(P): return w_side(P, lambda P, e: chain(P, ["thigh" + e, "calf" + e, "foot" + e], (.055, .028)))
def w_ayak(P):
    def f(P, e):
        ff = chain(P, ["foot" + e, "ball" + e], (.022,)); k = smooth(.115, .150, P[:, 2]); return add(scale(ff, 1 - k), {"calf" + e: k})
    return w_side(P, f)
def w_el(P):
    e = "_r" if P[:, 0].mean() > 0 else "_l"; s = 1 if e == "_r" else -1; Q = P * [s, 1, 1]
    dist = lambda a, b: np.linalg.norm(Q - a - np.clip(((Q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a), axis=1)
    names = list(FINGERS) + ["thumb"]; B0 = {n: [BONES[f"{n}_0{i}_r"] for i in (1, 2, 3)] for n in names}
    D = np.stack([np.min([dist(a, b) for a, b in B0[n]], axis=0) for n in names], 1); near = np.exp(-(D / .0045) ** 2 * .5) + 1e-9; near /= near.sum(1, keepdims=True)
    base = chain(P, ["lowerarm" + e, "hand" + e], (.020,)); total = np.zeros(len(P)); parts = []
    for i, n in enumerate(names):
        c = chain(P, [f"{n}_0{j}{e}" for j in (1, 2, 3)], (.006, .0055)); a, b = B0[n][0]; ax = (b - a) / np.linalg.norm(b - a); on = smooth(-.009, .008, (Q - a) @ ax)
        if n == "thumb": on = on * smooth(.022, .013, D[:, i]) * smooth(.0, .016, Q[:, 1])
        k = near[:, i] * on; parts.append(scale(c, k)); total += k
    return add(scale(base, 1 - total), *parts)
def w_boyun(P): return chain(P, ["spine_03", "neck_01", "Head"], (.028, .028))
def w_bas(P):
    y, z = P[:, 1], P[:, 2]; on = smooth(.045, .075, y); alt = smooth(AGIZ_Z + .0006, AGIZ_Z - .0022, z)
    dar = smooth(.040, .016, np.abs(P[:, 0])); c = on * alt * np.maximum(dar, smooth(1.515, 1.500, z)) * smooth(1.470, 1.495, z); return {"Head": 1 - c, "Cene": c}
def w_sac(P):
    z = P[:, 2]; k = smooth(1.50, 1.36, z); return {"Head": 1 - k, "neck_01": k * smooth(1.32, 1.45, z), "spine_03": k * (1 - smooth(1.32, 1.45, z))}
def rigid(n): return lambda P: {n: np.ones(len(P))}
def side_rigid(n): return lambda P: {n + ("_r" if P[:, 0].mean() > 0 else "_l"): np.ones(len(P))}
WEIGHTS = {"bas": w_bas, "kafa": rigid("Head"), "cene": rigid("Cene"), "kapak": side_rigid("Kapak"), "sac": w_sac, "boyun": w_boyun, "govde": w_govde, "etek": w_etek,
           "kol": w_govde, "el": w_el, "bacak": w_bacak, "ayak": w_ayak, "bilek": lambda P: w_side(P, lambda P, e: {"calf" + e: np.full(len(P), .5), "foot" + e: np.full(len(P), .5)})}
def bind(o):
    P = np.array([v.co for v in o.data.vertices]); W = WEIGHTS[o["bag"]](P); names = list(W); M = np.stack([np.broadcast_to(W[n], len(P)) for n in names], 1).astype(float)
    order = np.argsort(-M, 1)[:, 4:]
    if order.shape[1]: np.put_along_axis(M, order, 0, 1)
    M[M < .004] = 0; M /= M.sum(1, keepdims=True)
    for i, n in enumerate(names):
        nz = np.nonzero(M[:, i])[0]
        if len(nz): g = o.vertex_groups.new(name=n); [g.add([int(v)], float(M[v, i]), "REPLACE") for v in nz]
for o in objs: bind(o)

# ---------------------------------------------------------------- tek doku: her renk bir kare
KARE = 8; TW = KARE * 16
px = np.zeros((KARE, TW, 4), np.float32); px[..., 3] = 1
for i, n in enumerate(ADLAR): px[:, i * KARE:(i + 1) * KARE, :3] = COLORS[n]
im = bpy.data.images.new("KadinRenk", TW, KARE, alpha=False); im.pixels.foreach_set(px.ravel())
doku = opt.get("fbx", args[0]); im.filepath_raw = os.path.join(doku, "KadinRenk.png"); im.file_format = "PNG"; im.save()
for o in objs:
    me = o.data; lay = me.uv_layers.new(name="UV"); ad = o.data.materials[0].name
    for p in me.polygons:
        k = ADLAR.index(ad)
        if o.name == "Bas":
            c = np.array(p.center, np.float32)[None]
            if agiz_cizgi(c, .0022)[0] < .0012 and head_goz(c)[0] < -.0005: k = ADLAR.index("Agiz")
        for l in p.loop_indices: lay.data[l].uv = ((k + .5) / 16, .5)
tek = bpy.data.materials.new("Kadin"); tek.use_nodes = True; nt = tek.node_tree; b_ = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.interpolation = "Closest"; nt.links.new(t.outputs[0], b_.inputs["Base Color"]); b_.inputs["Roughness"].default_value = .6
for o in objs: o.data.materials.clear(); o.data.materials.append(tek)
for x in bpy.context.selected_objects: x.select_set(False)
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); body = bpy.context.object; body.name = body.data.name = "KadinGovde"; body.parent = rig; m = body.modifiers.new("Iskelet", "ARMATURE"); m.object = rig
print("TOPLAM ucgen", sum(len(p.vertices) - 2 for p in body.data.polygons))

if "resim" in opt:
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .5, .55, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8; sc.view_settings.view_transform = "Standard"
    s = bpy.data.lights.new("g", "SUN"); s.energy = 2.6; so = bpy.data.objects.new("g", s); so.rotation_euler = Euler((-.8, .35, .3)); sc.collection.objects.link(so)
    for e, a in (("_r", 1), ("_l", -1)):                                                                   # kollar aşağıda görünsün
        pb = rig.pose.bones["upperarm" + e]; pb.rotation_mode = "QUATERNION"; M = pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion = (M.inverted() @ Matrix.Rotation(a * math.radians(74), 3, "Y") @ M).to_quaternion()
    c = bpy.data.cameras.new("k"); co = bpy.data.objects.new("k", c); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 640, 900
    for i, (p, t_, f) in enumerate((((0, 3.6, 1.15), (0, 0, .88), 62), ((-1.9, 2.4, 1.3), (0, 0, .9), 58), ((0, 1.15, 1.60), (0, 0, 1.56), 120), ((-.62, .92, 1.60), (0, 0, 1.56), 115), ((1.6, -2.6, 1.3), (0, 0, .95), 58))):
        co.location = p; co.rotation_euler = (Vector(t_) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); c.lens = f; sc.render.filepath = opt["resim"].replace(".png", f"{i}.png"); bpy.ops.render.render(write_still=True)
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)

if "fbx" in opt:
    t = Matrix.Rotation(math.pi, 4, "Z"); body.data.transform(t); rig.data.transform(t)   # Unity'de ileri = Blender'da -y
    for x in bpy.context.selected_objects: x.select_set(False)
    rig.select_set(True); body.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=os.path.join(opt["fbx"], "Kadin.fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, add_leaf_bones=False, bake_space_transform=False)
    print("AKTARILDI")
