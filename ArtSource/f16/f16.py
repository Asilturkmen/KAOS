"""F-16C: gövde, kokpit, pilot, iniş takımı, kumanda yüzeyleri ve mühimmat, tamamı kodla.
blender -b --factory-startup -P f16.py -- <Assets/KAOS/Features/F16/Models> [önizleme.png klasörü]
Koordinat: x sağ, y yukarı (0 = zemin), z burun yönü, metre. Kaplama dokusu doku.py ile aynı izdüşümü kullanır."""
import bpy, bmesh, math, os, re, sys
from mathutils import Vector, Matrix
arg = sys.argv[sys.argv.index("--") + 1:]; CIK = arg[0]; os.makedirs(CIK, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
B = lambda p: (-p[0], -p[2], p[1])                      # uçak -> Blender
U = lambda p: Vector((-p[0], p[2], -p[1]))              # Blender -> uçak
PALET = ["siyah", "koyu", "gri", "acik", "celik", "yanik", "lastik", "beyaz", "kirmizi", "sari", "haki", "turuncu", "deri", "yesil", "vizor", "ic"]
S = 4096 / 15.6
MAL = {a: bpy.data.materials.new(a) for a in ("F16Kaplama", "F16Parca", "F16Cam", "F16Kokpit", "F16Hud", "F16Alev")}

def atlas(p, n):
    u = (8.2 - p.z) * S; ax = abs(p.x)
    if abs(n.x) > .64: v = 2626 + (5.3 - p.y) * S
    else: v = ax * S + (0 if n.y > 0 else 1313)
    return u / 4096, 1 - v / 4096

class Parca:
    """Köşe ve yüz biriktirir; mal: palet rengi, 'kaplama', 'cam' ya da (malzeme, uv listesi)."""
    def __init__(s): s.v, s.f = [], []
    def ekle(s, v, f, mal):
        k = len(s.v); s.v += [Vector(q) for q in v]; s.f += [([i + k for i in q], mal) for q in f]; return s
    def halka(s, hs, mal, kapak=(True, True), kapali=True):
        n = len(hs[0]); f = [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for a in range(len(hs) - 1) for i in range(n if kapali else n - 1)]
        if kapak[0]: f.append(list(range(n))[::-1])
        if kapak[1]: f.append([(len(hs) - 1) * n + i for i in range(n)])
        return s.ekle([p for h in hs for p in h], f, mal)
    def boru(s, yol, r, mal, n=10, r2=None):
        yol = [Vector(p) for p in yol]; hs = []; yan = None
        for i, p in enumerate(yol):
            t = (yol[min(i + 1, len(yol) - 1)] - yol[max(i - 1, 0)]).normalized()
            if yan is None: yan = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized()
            yan = (yan - t * yan.dot(t)).normalized(); ust = t.cross(yan); q = r[i] if isinstance(r, (list, tuple)) else r; q2 = (r2[i] if isinstance(r2, (list, tuple)) else r2) or q
            hs.append([p + yan * math.cos(a) * q + ust * math.sin(a) * q2 for a in (2 * math.pi * k / n for k in range(n))])
        return s.halka(hs, mal)
    def kutu(s, m, b, mal, don=(0, 0, 0), pah=0):
        R = Matrix.Rotation(math.radians(don[1]), 3, "Y") @ Matrix.Rotation(math.radians(don[0]), 3, "X") @ Matrix.Rotation(math.radians(don[2]), 3, "Z"); x, y, z = (q / 2 for q in b); m = Vector(m)
        if pah:
            hs = []
            for zz, k in ((-z, pah), (-z + pah, 0), (z - pah, 0), (z, pah)):
                X, Y = x - k, y - k; hs.append([m + R @ Vector(q) for q in ((X - pah, -Y, zz), (X, -Y + pah, zz), (X, Y - pah, zz), (X - pah, Y, zz), (-X + pah, Y, zz), (-X, Y - pah, zz), (-X, -Y + pah, zz), (-X + pah, -Y, zz))])
            return s.halka(hs, mal)
        return s.halka([[m + R @ Vector(q) for q in ((x, -y, zz), (x, y, zz), (-x, y, zz), (-x, -y, zz))] for zz in (-z, z)], mal)
    def donel(s, m, prof, mal, n=20, eksen="z", kapak=(True, True)):
        """prof: (eksen boyunca, yarıçap)"""
        m = Vector(m); c = {"z": lambda a, r, w: (r * math.cos(a), r * math.sin(a), w), "x": lambda a, r, w: (w, r * math.cos(a), r * math.sin(a)), "y": lambda a, r, w: (r * math.cos(a), w, r * math.sin(a))}[eksen]
        return s.halka([[m + Vector(c(2 * math.pi * k / n, max(r, 1e-4), w)) for k in range(n)] for w, r in prof], mal, kapak)
    def obje(s, ad, merkez=(0, 0, 0), aci=35):
        me = bpy.data.meshes.new(ad); m = Vector(merkez); me.from_pydata([B(v - m) for v in s.v], [], [f for f, _ in s.f]); return bitir(ad, me, [q for _, q in s.f], m, aci)

def bitir(ad, me, mal, m=Vector(), aci=35):
    adlar = []; idx = []
    for q in mal:
        a = "F16Kaplama" if q == "kaplama" else "F16Cam" if q == "cam" else q[0] if isinstance(q, tuple) else "F16Parca"
        if a not in adlar: adlar.append(a)
        idx.append(adlar.index(a))
    for a in adlar: me.materials.append(MAL[a])
    me.polygons.foreach_set("material_index", idx)
    b = bmesh.new(); b.from_mesh(me)
    no = b.faces.layers.int.new("no")
    for i, f in enumerate(b.faces): f[no] = i
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    uv = b.loops.layers.uv.new("UVMap")
    for f in b.faces:
        q = mal[f[no]]; n = U(f.normal)
        for k, l in enumerate(f.loops):
            p = U(l.vert.co) + m
            if q == "kaplama": l[uv].uv = atlas(p, n)
            elif isinstance(q, tuple): l[uv].uv = q[1](p)
            elif q != "cam": l[uv].uv = ((PALET.index(q) % 4 + .5) / 4, 1 - (PALET.index(q) // 4 + .5) / 4)
    b.faces.layers.int.remove(no); b.to_mesh(me); b.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(aci))
    o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); return o

def ara(tablo, z):   # yumuşak ara değer (Catmull-Rom)
    t = sorted(tablo, key=lambda q: -q[0])
    if z >= t[0][0]: return t[0][1:]
    if z <= t[-1][0]: return t[-1][1:]
    i = next(i for i in range(len(t) - 1) if t[i][0] >= z >= t[i + 1][0]); a, b = t[i], t[i + 1]; p, s = t[max(i - 1, 0)], t[min(i + 2, len(t) - 1)]; k = (a[0] - z) / (a[0] - b[0]); r = []
    for j in range(1, len(a)):
        d = b[0] - a[0]; m0 = (b[j] - p[j]) / (b[0] - p[0]) * d if b[0] != p[0] else 0; m1 = (s[j] - a[j]) / (s[0] - a[0]) * d if s[0] != a[0] else 0
        r.append((2 * k ** 3 - 3 * k * k + 1) * a[j] + (k ** 3 - 2 * k * k + k) * m0 + (3 * k * k - 2 * k ** 3) * b[j] + (k ** 3 - k * k) * m1)
    return r
def kesit(z, w, yu, yo, ya, us, n=48):   # w yarı en, yu üst, yo orta, ya alt
    q = []
    for k in range(n):
        a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a); e = 2 / us
        q.append((w * math.copysign(abs(c) ** e, c), yo + (yu - yo if s > 0 else yo - ya) * math.copysign(abs(s) ** e, s), z))
    return q
#        z     en    üst   orta  alt   köşelik
GOVDE = [(8.00, .012, 2.142, 2.13, 2.118, 2), (7.85, .075, 2.205, 2.13, 2.055, 2), (7.5, .165, 2.295, 2.13, 1.965, 2), (6.9, .285, 2.41, 2.14, 1.86, 2.05), (6.2, .405, 2.53, 2.15, 1.76, 2.1), (5.6, .49, 2.62, 2.17, 1.70, 2.2), (5.0, .55, 2.70, 2.19, 1.66, 2.3), (4.2, .60, 2.74, 2.20, 1.63, 2.4), (3.4, .66, 2.78, 2.20, 1.60, 2.5), (2.6, .76, 2.84, 2.20, 1.56, 2.6), (1.4, .92, 2.86, 2.20, 1.50, 2.7), (0, 1.0, 2.87, 2.20, 1.46, 2.7), (-1.5, 1.0, 2.86, 2.19, 1.44, 2.7), (-3, .92, 2.83, 2.17, 1.44, 2.6), (-4.2, .76, 2.77, 2.14, 1.46, 2.4), (-5.1, .63, 2.72, 2.12, 1.50, 2.1), (-5.75, .575, 2.69, 2.11, 1.54, 2)]
ALIK = [(3.75, .56, 1.50, 1.24, .93, 2.5), (3.3, .60, 1.53, 1.24, .89, 2.5), (2.4, .64, 1.62, 1.26, .87, 2.5), (.8, .70, 1.75, 1.3, .90, 2.6), (-1.2, .72, 1.85, 1.4, 1.0, 2.6), (-2.8, .62, 1.9, 1.55, 1.2, 2.4), (-4.2, .4, 1.85, 1.65, 1.44, 2.2)]
sira = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
OBJ = {}

# ------------------------------------------------ gövde: kokpit çukuru ve hava alığı oyularak açılır
def oy(o, kesen):
    m = o.modifiers.new("o", "BOOLEAN"); m.object = kesen; m.operation = "DIFFERENCE"; m.solver = "EXACT"; m.material_mode = "TRANSFER"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="o"); bpy.data.objects.remove(kesen)
zs = sira(8, 7.4, 6) + sira(7.3, 5.6, 9) + sira(5.4, -5.75, 40)
g = Parca().halka([kesit(z, *ara(GOVDE, z)) for z in zs], "kaplama").obje("govde")
oy(g, Parca().halka([[(x * w, y, z) for x, y in ((-.36, 1.98), (.36, 1.98), (.40, 2.3), (.395, 3.1), (-.395, 3.1), (-.40, 2.3))] for z, w in ((3.2, .95), (3.4, 1), (4.9, 1), (5.12, .9))], "koyu").obje("k1", aci=20))
a = Parca().halka([kesit(z, *ara(ALIK, z)) for z in sira(3.75, -4.2, 26)], "kaplama").obje("alik")
oy(a, Parca().halka([kesit(z, w, u, o_, d, 2.5) for z, w, u, o_, d in ((3.95, .545, 1.485, 1.24, .945), (3.72, .54, 1.48, 1.24, .95), (3.4, .50, 1.44, 1.24, 1.0), (1.9, .44, 1.55, 1.3, 1.02))], "koyu").obje("k2"))

# ------------------------------------------------ kanatlar: (x, y, hücum kenarı z, firar kenarı z, kalınlık)
def yuzey(p, ist, mal="kaplama", bas=0., son=1., n=9, dik=False, yan=1):
    """Kanat profili boyunca katı; bas/son veterin hangi parçası (0 hücum, 1 firar)"""
    hs = []
    kal = lambda t: 2.6 * (.2969 * math.sqrt(t) - .126 * t - .3516 * t * t + .2843 * t ** 3 - .1036 * t ** 4)
    for x, y, zo, za, k in ist:
        c = zo - za; ts = [bas + (son - bas) * (1 - math.cos(math.pi * i / n)) / 2 for i in range(n + 1)]; h = []
        for t, s in [(t, 1) for t in ts] + [(t, -1) for t in ts[::-1]]:
            e = max(kal(t), .035) * k * s * .5 * (0 if t in (0,) else 1); z = zo - c * t
            h.append((x * yan + e, y, z) if dik else (x * yan, y + e, z))
        hs.append(h)
    return p.halka(hs, mal)
KANAT = [(.80, 2.20, 1.42, -2.95, .17), (4.62, 2.20, -1.86, -2.95, .05)]
KUYRUK = [(.92, 2.02, -4.05, -6.55, .10), (2.86, 1.72, -5.72, -6.75, .035)]
FIN = [(0, 2.74, -2.75, -6.05, .16), (0, 5.02, -5.35, -6.85, .05)]
ig = lambda ist, k: tuple(ist[0][j] + (ist[1][j] - ist[0][j]) * k for j in range(5))
d = Parca()
MEN = .79   # menteşe çizgisi
for y_ in (1, -1):
    k0, k1, k2, k3 = ig(KANAT, 0), ig(KANAT, .10), ig(KANAT, .70), ig(KANAT, 1)
    yuzey(d, [k0, k1], yan=y_); yuzey(d, [k1, ig(KANAT, .4), k2], son=MEN, yan=y_); yuzey(d, [k2, k3], yan=y_)
    kp = Parca(); yuzey(kp, [ig(KANAT, .103), ig(KANAT, .697)], bas=MEN + .004, n=5, yan=y_)
    mz = lambda q: q[2] + (q[3] - q[2]) * MEN; i0, i1 = ig(KANAT, .103), ig(KANAT, .697); OBJ["F16_Kanatcik" + ("Sag" if y_ > 0 else "Sol")] = (kp, (i0[0] * y_, 2.2, mz(i0)), (i1[0] * y_, 2.2, mz(i1)))
    ku = Parca(); yuzey(ku, KUYRUK, yan=y_); OBJ["F16_Kuyruk" + ("Sag" if y_ > 0 else "Sol")] = (ku, (.92 * y_, 2.02, -5.45), None)
    # hücum kenarı uzantısı: kokpitten kanada incelen keskin kenar
    L = [(4.35, .52, .57), (3.7, .60, .74), (3.0, .66, .92), (2.3, .72, 1.12), (1.6, .78, 1.34), (.9, .85, 1.42)]; d.halka([[(i * y_, 2.20 + e, z), (q * y_, 2.205, z), (i * y_, 2.20 - e, z), (i * .8 * y_, 2.2, z)] for (z, i, q), e in zip(L, (.03, .05, .06, .07, .075, .08))], "kaplama")
    # arka yan raf ve hız freni
    d.halka([[(x * y_, yy, z) for x, yy in ((.5, 2.2 + h), (w - .05, 2.13 + h), (w, 2.1), (w - .05, 2.06 - h), (.5, 2.0 - h))] for z, w, h in ((-2.2, .98, .08), (-3.2, 1.06, .13), (-4.4, 1.05, .15), (-5.6, .98, .11), (-6.25, .92, .03))], "kaplama")
    # karın kanatçığı
    d.halka([[(q[0] * y_, q[1], q[2]) for q in h] for h in ([(.50, 1.55, -3.6), (.525, 1.55, -4.2), (.50, 1.55, -5.0), (.475, 1.55, -4.2)], [(.68, .98, -4.05), (.69, .98, -4.4), (.68, .98, -4.85), (.67, .98, -4.4)])], "kaplama")
    d.boru([(4.70 * y_, 2.2, -1.2), (4.70 * y_, 2.2, -3.05)], .045, "gri", 8)                                  # kanat ucu rayı
    for x, z0, z1, h in ((3.05, -.9, -2.7, .28), (1.95, .1, -2.4, .34)):                                       # pilonlar
        d.halka([[(x * y_ + e, yy, z) for e, z in ((0, z0 - s), (.045, z0 - .5), (.045, z1 + .5), (0, z1), (-.045, z1 + .5), (-.045, z0 - .5))] for yy, s in ((2.17, 0), (2.17 - h, .25))], "kaplama")
    d.donel((4.77 * y_, 2.2, -1.1), [(-.05, .001), (0, .02), (.05, .001)], "kirmizi" if y_ < 0 else "yesil", 8)
    d.kutu((.93 * y_, 2.42, 2.05), (.01, .05, .55), "yesil", pah=.004)                                         # kol uçuşu ışık şeridi
fin = yuzey(d, [ig(FIN, 0), ig(FIN, .08)], dik=True); yuzey(d, [ig(FIN, .08), ig(FIN, .80)], dik=True, son=.75); yuzey(d, [ig(FIN, .80), ig(FIN, 1)], dik=True)
dm = Parca(); yuzey(dm, [ig(FIN, .085), ig(FIN, .795)], dik=True, bas=.755, n=5); q0, q1 = ig(FIN, .085), ig(FIN, .795); OBJ["F16_Dumen"] = (dm, (0, q0[1], q0[2] + (q0[3] - q0[2]) * .755), (0, q1[1], q1[2] + (q1[3] - q1[2]) * .755))
d.halka([kesit(z, w, yu, 2.7, 2.5, 2.2, 20) for z, w, yu in ((-1.3, .05, 2.86), (-2.2, .13, 2.95), (-3.4, .17, 3.0), (-5.6, .19, 3.02), (-6.5, .15, 2.98), (-6.7, .06, 2.92))], "kaplama")   # dikey kuyruk dibi
d.donel((0, 5.03, -6.1), [(-.72, .02), (-.5, .05), (.5, .05), (.74, .01)], "gri", 10)
d.boru([(0, 2.13, 7.95), (0, 2.13, 8.62)], [.022, .008], "celik", 8)                                          # pitot
d.donel((-.33, 2.52, 3.05), [(-.05, .05), (.06, .055), (.065, .045)], "siyah", 12); d.donel((-.33, 2.52, 3.05), [(-.02, .02), (.13, .016)], "celik", 8)   # top namlusu
d.kutu((0, 2.93, 1.3), (.05, .16, .34), "gri", pah=.012); d.kutu((0, .84, .9), (.05, .14, .3), "gri", pah=.012)
# lüle: üst üste binen metal yapraklar
for i in range(15):
    a0 = 2 * math.pi * i / 15; pr = [(-5.72, .585, .56), (-6.15, .57, .545), (-6.55, .52, .49), (-6.95, .435, .415)]
    hs = [[(r * math.cos(a0 + t), 2.11 + r * math.sin(a0 + t), z) for r, t in ((rd, -.19), (rd + .012, 0), (rd, .19), (ri, .19), (ri, 0), (ri, -.19))] for z, rd, ri in pr]; d.halka(hs, "celik" if i % 2 else "yanik")
d.donel((0, 2.11, 0), [(-5.7, .56), (-6.9, .41)], "siyah", 24, kapak=(True, False)); d.donel((0, 2.11, 0), [(-5.74, .40), (-5.76, .36), (-5.9, .10), (-6.0, .01)], "yanik", 20)
do = d.obje("detay")

# ------------------------------------------------ kokpit
kabin = Parca(); ek = lambda x0, y0, x1, y1, m, R, w, h: ("F16Kokpit", lambda p: (lambda q: (x0 + (q.x / w + .5) * (x1 - x0), 1 - (y0 + (.5 - q.y / h) * (y1 - y0))))(R.inverted() @ (p - m)))
def pano(m, w, h, egim, uv, kalin=.03, yaw=0):
    R = Matrix.Rotation(math.radians(yaw), 3, "Y") @ Matrix.Rotation(math.radians(egim), 3, "X"); m = Vector(m); q = [m + R @ Vector(p) for p in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]; g_ = [p + R @ Vector((0, 0, kalin)) for p in q]
    kabin.ekle(q + g_, [[0, 1, 2, 3]], ek(*uv, m, R, w, h)); kabin.ekle(q + g_, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], "siyah")
pano((0, 2.47, 4.74), .76, .44, -14, (0, 0, .75, .87), .12)            # ana gösterge: iki ekran, ortada kadranlar
pano((0, 2.18, 4.60), .20, .26, -20, (.75, 0, 1, .65), .1)             # orta konsol
for y_ in (1, -1): pano((.29 * y_, 2.33, 4.1), .19, .86, -88, (.75 if y_ > 0 else .875, .65, .875 if y_ > 0 else 1, 1), .2)
kabin.halka([[(x, y + (.05 if abs(x) < .2 else 0), z) for x in (-.41, -.3, -.12, .12, .3, .41)] + [(x, y - .05, z) for x in (.41, -.41)] for y, z in ((2.70, 4.80), (2.735, 4.92), (2.72, 5.15))], "siyah")   # güneşlik
kabin.kutu((0, 2.775, 4.86), (.17, .10, .26), "siyah", pah=.012)       # baş üstü gösterge kasası
kabin.kutu((-.115, 2.88, 4.80), (.008, .20, .03), "koyu", (-25, 0, 0)); kabin.kutu((.115, 2.88, 4.80), (.008, .20, .03), "koyu", (-25, 0, 0))
# koltuk (30 derece yatık)
kabin.kutu((0, 2.17, 3.98), (.44, .12, .46), "haki", (-8, 0, 0), .03); kabin.kutu((0, 2.52, 3.62), (.44, .66, .11), "haki", (-28, 0, 0), .03); kabin.kutu((0, 2.86, 3.44), (.30, .22, .13), "siyah", (-24, 0, 0), .03)
for y_ in (1, -1): kabin.kutu((.235 * y_, 2.55, 3.55), (.04, .86, .15), "koyu", (-24, 0, 0), .01); kabin.kutu((.10 * y_, 2.56, 3.70), (.045, .5, .012), "acik", (-28, 0, 0))
kabin.boru([(-.09, 2.27, 4.2), (-.05, 2.33, 4.22), (.05, 2.33, 4.22), (.09, 2.27, 4.2)], .013, "sari", 8)
kabin.boru([(.30, 2.33, 4.33), (.30, 2.40, 4.33)], .022, "siyah", 10); kabin.boru([(.30, 2.40, 4.33), (.298, 2.47, 4.34), (.29, 2.51, 4.36)], [.02, .024, .02], "koyu", 10); kabin.donel((.292, 2.515, 4.36), [(-.01, .008), (.0, .012), (.01, .006)], "kirmizi", 8, "y")
kabin.kutu((-.30, 2.39, 4.38), (.05, .10, .08), "koyu", (20, 0, 0), .012); kabin.boru([(-.33, 2.44, 4.40), (-.25, 2.44, 4.40)], .024, "siyah", 10)
kabin.halka([[(x * .44, 2.66 + (0 if abs(x) < 1 else -.01), z) for x in (-1, -.55, .55, 1)] + [(x * .44, 2.62, z) for x in (1, -1)] for z in (3.16, 3.36)], "koyu")
ko = kabin.obje("F16_Kabin", aci=30)

# ------------------------------------------------ kubbe
KUB = [(5.72, .10, 2.62), (5.45, .29, 2.80), (5.0, .43, 3.02), (4.5, .485, 3.20), (4.0, .50, 3.27), (3.5, .495, 3.24), (3.0, .45, 3.12), (2.5, .33, 2.98), (2.05, .10, 2.87)]
def kub(z, ofs=0, n=18):
    w, yu = ara(KUB, z); w += ofs; yu += ofs; y0 = ara(GOVDE, z)[1] - .12; r = []
    for k in range(n + 1): a_ = math.pi * k / n; r.append((w * math.copysign(abs(math.cos(a_)) ** .85, math.cos(a_)), y0 + (yu - y0) * math.sin(a_) ** .9, z))
    return r
cam = Parca().halka([kub(z) for z in sira(5.72, 3.17, 22)], "cam", (False, False), False).obje("F16_Cam")
kc = Parca()
for z0, z1, o1 in ((3.22, 3.10, .008), ): kc.halka([kub(z0, o1), kub(z1, o1)], "koyu", (False, False), False)
kc.halka([kub(z) for z in sira(3.1, 2.05, 9)], "kaplama", (False, True), False)
for y_ in (0, -1):   # eşik çerçevesi
    yol = [kub(z, .004)[y_] for z in sira(5.52, 3.1, 20)]; kc.boru([(p[0], ara(GOVDE, p[2])[1] - .105 if False else p[1] + .055, p[2]) for p in yol], .022, "koyu", 8)
co = kc.obje("cerceve")
hud = Parca(); hR = Matrix.Rotation(math.radians(-28), 3, "X"); hm = Vector((0, 2.915, 4.80)); hud.ekle([hm + hR @ Vector(p) for p in ((-.11, -.10, 0), (.11, -.10, 0), (.11, .09, 0), (-.11, .09, 0))], [[0, 1, 2, 3]], ("F16Hud", lambda p: (.5, .5))); hud.obje("F16_Hud")

# ------------------------------------------------ pilot: sağ el lövyede, sol el gazda
pl = Parca()
pl.halka([kesit_ for kesit_ in [[(w * math.cos(t), y + .0, z + dd * math.sin(t)) for t in (2 * math.pi * k / 16 for k in range(16))] for y, z, w, dd in ((2.24, 3.92, .17, .13), (2.36, 3.86, .175, .13), (2.52, 3.78, .20, .14), (2.66, 3.71, .215, .13), (2.75, 3.68, .15, .09), (2.80, 3.68, .07, .065))]], "haki")
pl.kutu((0, 2.55, 3.90), (.26, .26, .07), "koyu", (-26, 0, 0), .025); pl.boru([(-.05, 2.80, 3.82), (-.08, 2.68, 3.93), (-.14, 2.50, 3.98), (-.2, 2.38, 3.95)], .017, "siyah", 8)
for y_, el in ((1, (.295, 2.475, 4.34)), (-1, (-.29, 2.455, 4.39))):
    om = Vector((.205 * y_, 2.68, 3.72)); dr = Vector((.30 * y_, 2.44, 3.93)); e_ = Vector(el); bl = dr.lerp(e_, .78)
    pl.boru([om + Vector((-.05 * y_, .01, 0)), om, om.lerp(dr, .5), dr, dr.lerp(bl, .5), bl], [.06, .075, .062, .055, .05, .042], "haki", 12)
    pl.boru([bl, bl.lerp(e_, .3), e_.lerp(bl, .2), e_ + Vector((0, .01, .02))], [.04, .038, .046, .035], "deri", 10)
    for k in range(4): p0 = e_ + Vector((.028 * y_, .03 - k * .021, .03)); pl.boru([p0, p0 + Vector((-.02 * y_, 0, .024)), p0 + Vector((-.055 * y_, 0, .02))], .0105, "deri", 6)
    pl.boru([e_ + Vector((-.02 * y_, .02, -.02)), e_ + Vector((-.03 * y_, .05, .005))], .012, "deri", 6)
    pl.boru([(.09 * y_, 2.24, 3.98), (.12 * y_, 2.33, 4.2), (.13 * y_, 2.36, 4.38), (.12 * y_, 2.16, 4.62), (.11 * y_, 2.05, 4.75)], [.085, .08, .068, .055, .045], "haki", 12); pl.kutu((.11 * y_, 2.05, 4.82), (.08, .08, .2), "siyah", (0, 0, 0), .02)
pl.obje("F16_Pilot")
ks = Parca(); c = Vector((0, 2.965, 3.75)); ks.donel(c, [(-.135, .02), (-.12, .075), (-.08, .118), (-.02, .138), (.04, .134), (.09, .108), (.118, .07), (.125, .02)], "acik", 20)
ks.halka([[c + Vector((.143 * math.sin(t) * k, yy, .02 + .143 * math.cos(t) * k)) for t in sira(-1.25, 1.25, 12)] for yy, k in ((-.035, .99), (0, 1.02), (.05, .985), (.085, .87))], "vizor", (False, False), False)
ks.halka([[c + Vector(p) for p in h] for h in ([(-.05, -.03, .10), (.05, -.03, .10), (.06, -.12, .08), (-.06, -.12, .08)], [(-.032, -.045, .165), (.032, -.045, .165), (.034, -.105, .15), (-.034, -.105, .15)])], "siyah")
ks.obje("F16_Kask")

# ------------------------------------------------ iniş takımı (menteşe merkezli)
def teker(p, m, r, w): p.donel(m, [(-w / 2, r * .55), (-w / 2, r * .86), (-w * .36, r * .97), (-w * .15, r), (w * .15, r), (w * .36, r * .97), (w / 2, r * .86), (w / 2, r * .55)], "lastik", 24, "x"); p.donel(m, [(-w * .52, r * .2), (-w * .4, r * .57), (w * .4, r * .57), (w * .52, r * .2)], "beyaz", 18, "x"); p.donel(m, [(-w * .6, r * .1), (w * .6, r * .1)], "celik", 10, "x")
NOKTA = {}
bt = Parca(); bt.boru([(0, 1.05, 2.9), (0, .62, 3.0)], .055, "beyaz", 12); bt.boru([(0, .66, 2.99), (0, .30, 3.05)], .034, "celik", 10); bt.boru([(0, 1.0, 2.5), (0, .72, 2.97)], .025, "beyaz", 8); bt.boru([(-.11, .24, 3.05), (-.11, .33, 3.05), (0, .36, 3.05)], .022, "beyaz", 8); bt.kutu((0, .80, 3.06), (.13, .09, .05), "acik", pah=.01); bt.donel((0, .80, 3.085), [(0, .04), (.012, .035)], "beyaz", 12)
bt.kutu((.24, .93, 2.75), (.02, .30, .8), "kaplama", (0, 0, 20)); bt.obje("F16_TakimOn", (0, 1.05, 2.9)); NOKTA["TakimOn"] = (0, 1.05, 2.9)
tk = Parca(); teker(tk, (0, 0, 0), .24, .14); tk.obje("F16_TekerOn"); NOKTA["TekerOnYer"] = (0, .24, 3.05)
for y_, ad in ((1, "Sag"), (-1, "Sol")):
    h = (.50 * y_, 1.12, -.85); at = Parca(); at.boru([h, (.86 * y_, .60, -.98), (1.02 * y_, .36, -1.0)], [.06, .055, .05], "beyaz", 12); at.boru([(.45 * y_, 1.1, -.2), (.84 * y_, .64, -.95)], .032, "beyaz", 8); at.boru([(.40 * y_, 1.12, -1.3), (.86 * y_, .60, -.99)], .028, "celik", 8); at.boru([(1.0 * y_, .35, -1.0), (1.18 * y_, .35, -1.0)], .035, "celik", 8)
    at.kutu((.80 * y_, 1.0, -.6), (.02, .52, 1.1), "kaplama", (0, 0, 32 * y_)); at.obje("F16_Takim" + ad, h); NOKTA["Takim" + ad] = h
tk = Parca(); teker(tk, (0, 0, 0), .35, .2); tk.obje("F16_Teker")

# ------------------------------------------------ mühimmat (merkez orijinde)
def fuze(ad, boy, r, burun, kanatlar, renk="acik", serit="sari"):
    p = Parca(); u = boy / 2; p.donel((0, 0, 0), [(-u, r * .8), (-u + .02, r), (u - burun, r), (u - burun * .5, r * .78), (u - burun * .15, r * .35), (u, .004)], renk, 14); p.donel((0, 0, 0), [(-u - .005, .001), (-u - .004, r * .7)], "siyah", 14)
    for z in (u - burun - .12, u - burun - .75): p.donel((0, 0, 0), [(z, r + .0015), (z + .05, r + .0015)], serit, 14)
    if burun > .1: p.donel((0, 0, 0), [(u - burun, r + .001), (u - burun * .5, r * .78 + .001), (u - burun * .15, r * .35 + .001), (u + .001, .004)], "gri" if serit == "sari" else renk, 14)
    for z, ko_, uc, h in kanatlar:
        for k in range(4):
            a_ = math.pi / 4 + k * math.pi / 2; e, q = Vector((math.cos(a_), math.sin(a_), 0)), Vector((-math.sin(a_), math.cos(a_), 0)) * .005; p.halka([[e * rr + Vector((0, 0, zz)) + q * s for zz, s in ((z0, 0), ((z0 + z1) / 2, 1), (z1, 0), ((z0 + z1) / 2, -1))] for rr, z0, z1 in ((r * .9, z + ko_ / 2, z - ko_ / 2), (r + h, z - ko_ / 2 + uc, z - ko_ / 2))], renk)
    return p.obje(ad)
fuze("F16_Aim9", 3.0, .064, .16, [(-1.22, .56, .36, .25), (.95, .28, .06, .20)]); fuze("F16_Aim120", 3.65, .089, .52, [(-1.55, .34, .16, .22), (-.05, .50, .05, .17)])
bm = Parca(); bm.donel((0, 0, 0), [(-1.1, .07), (-.75, .10), (-.35, .135), (.2, .137), (.65, .11), (.95, .055), (1.08, .02)], "haki", 16); bm.donel((0, 0, 0), [(.62, .1135), (.68, .108)], "sari", 16)
for k in range(4): a_ = math.pi / 4 + k * math.pi / 2; e = Vector((math.cos(a_), math.sin(a_), 0)); q = Vector((-e.y, e.x, 0)) * .006; bm.halka([[e * rr + Vector((0, 0, zz)) + q * s for zz, s in ((z0, 0), (-1.0, 1), (-1.14, 0), (-1.0, -1))] for rr, z0 in ((.08, -.72), (.19, -.95))], "haki")
bm.obje("F16_Mk82")
# art yakıcı alevi: u boyunca söner
al = Parca()
for r0, uz, k in ((.36, 1., 0), (.22, .62, 1)): al.halka([[(r * math.cos(t), r * math.sin(t), -z * uz) for t in (2 * math.pi * i / 16 for i in range(16))] for z, r in ((0, r0), (.15, r0 * 1.12), (.45, r0 * .8), (.8, r0 * .35), (1, .01))], ("F16Alev", lambda p, uz=uz, k=k: (.25 + .5 * k, 1 + p.z / uz * .98 - .01)), (False, False))
al.obje("F16_Alev")
for ad, (p, m, m2) in OBJ.items():
    p.obje(ad, m); NOKTA[ad[4:]] = m
    if m2: NOKTA[ad[4:] + "Uc"] = m2

# ------------------------------------------------ birleştir, uzak modeller
def sec(l):
    bpy.ops.object.select_all(action="DESELECT")
    for o in l: o.select_set(True)
    bpy.context.view_layer.objects.active = l[0]
for o in (g, a):   # oyulan gövdelerin UV'si ve sivri kenarları baştan
    me = o.data; uv = me.uv_layers.active.data; adlar = [m.name if m else "" for m in me.materials]
    for p in me.polygons:
        n = U(p.normal)
        if adlar[p.material_index] == "F16Kaplama":
            for l in p.loop_indices: uv[l].uv = atlas(U(me.vertices[me.loops[l].vertex_index].co), n)
        else:
            for l in p.loop_indices: uv[l].uv = (.375, .875)
    me.set_sharp_from_angle(angle=math.radians(35))
sec([g, a, do, co]); bpy.ops.object.join(); g.name = g.data.name = "F16"
def kopya(ad, kaynak, oran):
    l = []
    for o in kaynak:
        k = o.copy(); k.data = o.data.copy(); bpy.context.collection.objects.link(k)
        if o.name in OBJ: k.location = B(OBJ[o.name][1])
        l.append(k)
    sec(l); bpy.ops.object.transform_apply(location=True); bpy.ops.object.join(); k = l[0]; m = k.modifiers.new("d", "DECIMATE"); m.ratio = oran; bpy.ops.object.modifier_apply(modifier="d"); k.name = k.data.name = ad; k.data.set_sharp_from_angle(angle=math.radians(40)); return k
O = bpy.data.objects; kay = [g, cam] + [O[a] for a in OBJ]
kopya("F16_L1", kay, .32); kopya("F16_L2", kay, .07)
for o in O:
    if o.type == "MESH": o.data.calc_loop_triangles(); print("UCGEN", o.name, len(o.data.loop_triangles), [m.name for m in o.data.materials if m])
sec([o for o in O]); y = os.path.join(CIK, "F16.fbx")
bpy.ops.export_scene.fbx(filepath=y, use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=True, bake_anim=False)
v = open(y, "rb").read(); open(y, "wb").write(re.sub(rb"[A-Za-z]:[\\/][Uu]sers[\\/][^\x00-\x1f]*", lambda m: b" " * len(m[0]), v))
NOKTA.update(Goz=(0, 3.0, 3.93), Aim9Sag=(4.70, 2.2, -1.75), Aim9Sol=(-4.70, 2.2, -1.75), Aim120Sag=(3.05, 1.80, -1.55), Aim120Sol=(-3.05, 1.80, -1.55), Mk82Sag=(1.95, 1.68, -1.0), Mk82Sol=(-1.95, 1.68, -1.0), Namlu=(-.33, 2.52, 3.3), Lule=(0, 2.11, -6.75), TekerSag=(1.18, .35, -1.0), TekerSol=(-1.18, .35, -1.0))
open(os.path.join(CIK, "F16.txt"), "w", encoding="utf8").write("".join(f"{a} {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}\n" for a, p in NOKTA.items()))

# ------------------------------------------------ önizleme
if len(arg) > 1:
    P = arg[1]; import mathutils
    dk = os.path.join(CIK, "../Textures/F16_")
    for ad, m in MAL.items():
        m.use_nodes = True; n = m.node_tree.nodes; b = next(q for q in n if q.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .5
        d_ = {"F16Kaplama": "Kaplama", "F16Parca": "Palet", "F16Kokpit": "Kokpit"}.get(ad)
        if d_ and os.path.exists(dk + d_ + ".png"): t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(dk + d_ + ".png"); t.interpolation = "Closest" if d_ == "Palet" else "Linear"; m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        if ad in ("F16Cam", "F16Hud", "F16Alev"): b.inputs["Alpha"].default_value = .18; m.surface_render_method = "BLENDED"
    for a in ("F16_L1", "F16_L2", "F16_Alev"): O[a].hide_render = True
    for ad in OBJ: O[ad].location = B(OBJ[ad][1])
    for a in ("TakimOn", "TakimSag", "TakimSol"): O["F16_" + a].location = B(NOKTA[a])
    O["F16_TekerOn"].location = B(NOKTA["TekerOnYer"])
    def koy(a, y): k = O[a].copy(); bpy.context.collection.objects.link(k); k.location = B(y); return k
    for y_ in ("Sag", "Sol"): koy("F16_Teker", NOKTA["Teker" + y_]); [koy("F16_" + q, NOKTA[q + y_]) for q in ("Aim9", "Aim120", "Mk82")]
    for q in ("Teker", "Aim9", "Aim120", "Mk82"): O["F16_" + q].hide_render = True
    s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; s.render.resolution_x, s.render.resolution_y = 960, 540; w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .68, .85, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
    su = bpy.data.objects.new("su", bpy.data.lights.new("su", "SUN")); su.data.energy = 3; su.rotation_euler = (.7, .3, .6); bpy.context.collection.objects.link(su); ze = Parca().kutu((0, -.05, 0), (60, .1, 60), "gri").obje("zemin")
    k = bpy.data.objects.new("k", bpy.data.cameras.new("k")); bpy.context.collection.objects.link(k); s.camera = k
    for i, (y, h, f) in enumerate((((9, 4.2, 12), (0, 2, 0), 38), ((-13, 2.2, .5), (0, 2.4, .3), 45), ((-8, 6.5, -12), (0, 2, -1), 40), ((0, 22, .1), (0, 0, 0), 45), ((2.2, 3.6, 7.6), (0, 2.5, 4.2), 40), ((0, 3.0, 3.93), (0, 2.75, 5.4), 85), ((3, .8, 7), (0, 1.3, 1), 45), ((-3.5, 3.2, 4.4), (0, 2.7, 4.1), 35))):
        k.location = B(y); k.data.angle = math.radians(f); k.data.clip_start = .03; k.rotation_euler = (Vector(B(h)) - Vector(B(y))).to_track_quat("-Z", "Y").to_euler(); O["F16_Kask"].hide_render = i == 5; s.render.filepath = f"{P}/f{i}.png"; bpy.ops.render.render(write_still=True)
