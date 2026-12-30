"""Silah modelleme kiti. Ölçüler milimetre, Unity ekseni: x sağ, y yukarı, z ileri.
Katı parçalar burada kurulur, Boolean ile oyulur, en son Blender eksenine ve metreye çevrilir.
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

MALZEME = ["Eloksal", "Serakot", "PolSiyah", "PolKum", "Celik", "Parlak", "Lastik", "Pirinc", "Bakir", "Optik", "Aksan", "Karanlik", "Fosfor", "Grafit"]
NO = {a: i for i, a in enumerate(MALZEME)}
RENK = {"Eloksal": (.045, .047, .052, .85, .42), "Serakot": (.23, .165, .098, 0, .55), "PolSiyah": (.016, .016, .018, 0, .58), "PolKum": (.20, .14, .082, 0, .6),
        "Celik": (.10, .10, .105, 1, .42), "Parlak": (.42, .41, .40, 1, .30), "Lastik": (.012, .012, .012, 0, .8), "Pirinc": (.62, .40, .15, 1, .28),
        "Bakir": (.60, .27, .15, 1, .3), "Optik": (.022, .023, .026, .5, .5), "Aksan": (.55, .13, .02, 0, .5), "Karanlik": (.003, .003, .003, 0, .9), "Fosfor": (.45, .75, .35, 0, .4), "Grafit": (.17, .17, .175, 1, .42)}
_mats = []


def malzemeler():
    if not _mats:
        for a in MALZEME:
            m = bpy.data.materials.new(a); m.use_nodes = True; r = RENK[a]
            b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*r[:3], 1); b.inputs["Metallic"].default_value = r[3]; b.inputs["Roughness"].default_value = r[4]
            _mats.append(m)
    return _mats


# ---------------------------------------------------------------- 2B kesit
def _ofset(raw, d):
    n = len(raw); P = [np.array(p[:2], float) for p in raw]; out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = b - a; e2 = c - b; e1 /= np.linalg.norm(e1); e2 /= np.linalg.norm(e2)
        n1 = np.array([-e1[1], e1[0]]); n2 = np.array([-e2[1], e2[0]]); k = 1 + n1 @ n2
        out.append(b + d * (n1 + n2) / max(k, .25))
    return out


def _adim(r): return 2 if r < 1.7 else 3 if r < 4.5 else 4 if r < 9 else 6 if r < 25 else 8


def halka(raw, d=0.0, n=None):
    """Köşeleri yuvarlatılmış kesit. raw: (u, v[, r]); r>0 yay, r<0 düz pah. d: içeri kaydırma."""
    P = _ofset(raw, d) if d else [np.array(p[:2], float) for p in raw]
    N = len(P); out = []
    for i in range(N):
        r = raw[i][2] if len(raw[i]) > 2 else 0; q = n or _adim(r)
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]
        if not r: out.append(b); continue
        e1 = a - b; e2 = c - b; l1 = np.linalg.norm(e1); l2 = np.linalg.norm(e2); e1 /= l1; e2 /= l2
        if r < 0:
            t = min(-r, .49 * l1, .49 * l2); out += [b + e1 * t, b + e2 * t]; continue
        dis = (e1[0] * e2[1] - e1[1] * e2[0]) < 0     # CCW kesitte dışbükey köşe
        R = max(r - d, .03) if dis else r + d
        cosT = float(np.clip(e1 @ e2, -1, 1)); th = math.acos(cosT)
        if th > math.pi - .02: out += [b] * (q + 1); continue
        t = R / math.tan(th / 2); tm = min(t, .495 * l1, .495 * l2); R = tm * math.tan(th / 2)
        bis = e1 + e2; bis /= np.linalg.norm(bis); m = b + bis * (R / math.sin(th / 2))
        p0 = b + e1 * tm - m; p1 = b + e2 * tm - m
        a0 = math.atan2(p0[1], p0[0]); da = math.atan2(p1[1], p1[0]) - a0; da = (da + math.pi) % math.tau - math.pi
        out += [m + R * np.array([math.cos(a0 + da * k / q), math.sin(a0 + da * k / q)]) for k in range(q + 1)]
    return out


def ccw(raw):
    a = sum(raw[i - 1][0] * raw[i][1] - raw[i][0] * raw[i - 1][1] for i in range(len(raw)))
    return list(raw) if a > 0 else list(raw)[::-1]


def ayna(yarim):
    """Sağ yarı kesitten (x>=0, alttan üste) simetrik kapalı kesit."""
    return list(yarim) + [(-p[0], *p[1:]) for p in reversed(yarim) if abs(p[0]) > 1e-6]


# ---------------------------------------------------------------- katı üretimi
def _nesne(verts, faces, mat, duz=False):
    me = bpy.data.meshes.new("k"); me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4)
    if not duz: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if not duz and bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for m in malzemeler(): me.materials.append(m)
    me.polygons.foreach_set("material_index", [NO[mat]] * len(me.polygons))
    o = bpy.data.objects.new("k", me); bpy.context.collection.objects.link(o); o["mat"] = NO[mat]
    return o


def halkalar(R, mat, kapali=True):
    """Eş sayıda noktalı halkaları birleştirir (loft)."""
    n = len(R[0]); V = [p for r in R for p in r]; F = []
    for k in range(len(R) - 1):
        for i in range(n):
            j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if kapali: F += [tuple(range(n)), tuple(range((len(R) - 1) * n, len(R) * n))]
    return _nesne(V, F, mat)


_DUZ = {"zy": lambda u, v, w: (w, v, u), "xy": lambda u, v, w: (u, v, w), "xz": lambda u, v, w: (u, w, v)}


def _kenar(k):
    if not k: return [(0, 0)]
    if isinstance(k, (int, float)): return [(0, k), (k, 0)]
    if k[0] == "y":     # yuvarlak: ("y", r, adım)
        r, s = k[1], k[2]; return [(r * (1 - math.sin(math.pi / 2 * i / s)), r * (1 - math.cos(math.pi / 2 * i / s))) for i in range(s, -1, -1)]
    return [(0, k[1]), (k[0], 0)]


def uzat(kesit, duzlem, a, b, mat, pah=0, pah2=None, n=None):
    """Kesiti a'dan b'ye uzatır. pah: iki uçta kenar kırığı; sayı, (derinlik, içeri) veya ("y", yarıçap, adım)."""
    raw = ccw(kesit); f = _DUZ[duzlem]; ka = _kenar(pah); kb = _kenar(pah if pah2 is None else pah2)
    s = 1 if b > a else -1
    L = [(a + s * d, i) for d, i in ka] + [(b - s * d, i) for d, i in reversed(kb)]
    return halkalar([[f(p[0], p[1], w) for p in halka(raw, i, n)] for w, i in L], mat)


def kutu(c, s, mat, pah=0, r=0, duzlem="zy", n=None):
    """Merkez c, ölçü s (x, y, z). r: kesit köşe yarıçapı."""
    x, y, z = c; w, h, d = (k / 2 for k in s)
    if duzlem == "zy": return uzat([(z - d, y - h, r), (z + d, y - h, r), (z + d, y + h, r), (z - d, y + h, r)], "zy", x - w, x + w, mat, pah, n=n)
    if duzlem == "xy": return uzat([(x - w, y - h, r), (x + w, y - h, r), (x + w, y + h, r), (x - w, y + h, r)], "xy", z - d, z + d, mat, pah, n=n)
    return uzat([(x - w, z - d, r), (x + w, z - d, r), (x + w, z + d, r), (x - w, z + d, r)], "xz", y - h, y + h, mat, pah, n=n)


def torna(prof, mat, n=32, c=(0, 0), M=None, faz=.5):
    """prof: [(z, r)...] z ekseni etrafında döner; c: (x, y) ekseni. M ile başka yere taşınır."""
    V = []; F = []; onceki = None
    for t, r in prof:
        if r < 1e-6: V.append((c[0], c[1], t)); simdi = [len(V) - 1]
        else:
            b = len(V); V += [(c[0] + r * math.cos(math.tau * (i + faz) / n), c[1] + r * math.sin(math.tau * (i + faz) / n), t) for i in range(n)]; simdi = list(range(b, b + n))
        if onceki:
            for i in range(n):
                j = (i + 1) % n
                if len(onceki) == 1 and len(simdi) > 1: F.append((onceki[0], simdi[i], simdi[j]))
                elif len(simdi) == 1 and len(onceki) > 1: F.append((onceki[i], onceki[j], simdi[0]))
                elif len(simdi) > 1: F.append((onceki[i], onceki[j], simdi[j], simdi[i]))
        elif len(simdi) > 1: F.append(tuple(simdi))
        onceki = simdi
    if len(onceki) > 1: F.append(tuple(onceki))
    o = _nesne(V, F, mat)
    if M is not None: o.data.transform(M)
    return o


def eksen(p0, p1):
    """z eksenini p0 -> p1 doğrultusuna taşıyan matris."""
    a, b = Vector(p0), Vector(p1); return Matrix.Translation(a) @ (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()


def boru(p0, p1, r, mat, n=24, pah=0, pah2=None, r2=None):
    L = (Vector(p1) - Vector(p0)).length; r2 = r if r2 is None else r2; pb = pah if pah2 is None else pah2
    pr = ([(0, r - pah), (pah, r)] if pah else [(0, r)]) + ([(L - pb, r2), (L, r2 - pb)] if pb else [(L, r2)])
    return torna(pr, mat, n, M=eksen(p0, p1))


def tasi(o, v): o.data.transform(Matrix.Translation(v)); return o


def don(o, eks, der, merkez=(0, 0, 0)):
    m = Vector(merkez); o.data.transform(Matrix.Translation(m) @ Matrix.Rotation(math.radians(der), 4, eks) @ Matrix.Translation(-m)); return o


def kopya(o, M=None):
    k = o.copy(); k.data = o.data.copy(); bpy.context.collection.objects.link(k)
    if M is not None: k.data.transform(M)
    return k


def aynala(o):
    k = kopya(o, Matrix.Scale(-1, 4, (1, 0, 0))); k.data.flip_normals(); return k


def cift(o): return [o, aynala(o)]


def sil(*obs):
    for o in obs:
        for k in (o if isinstance(o, (list, tuple)) else [o]):
            me = k.data; bpy.data.objects.remove(k); bpy.data.meshes.remove(me)


# ---------------------------------------------------------------- Boolean
def _duzles(L):
    out = []
    for o in L: out += _duzles(o) if isinstance(o, (list, tuple)) else [o]
    return out


def _bool(a, bs, islem, mat=None):
    bs = _duzles(bs)
    if not bs: return a
    if islem == "DIFFERENCE":
        for b in bs: b.data.polygons.foreach_set("material_index", [b.get("kmat", a["mat"] if mat is None else NO[mat])] * len(b.data.polygons))
    vl = bpy.context.view_layer
    for b in bs:
        once = len(a.data.polygons)
        for coz in ("MANIFOLD", "EXACT"):
            m = a.modifiers.new("b", "BOOLEAN"); m.operation = islem; m.solver = coz; m.object = b
            if coz == "EXACT": m.use_self = True
            vl.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = a.evaluated_get(dg)
            me = bpy.data.meshes.new_from_object(ev, depsgraph=dg); a.modifiers.remove(m)
            if len(me.polygons) > 3: break
            print("UYARI boolean", coz, islem, once, len(b.data.polygons)); bpy.data.meshes.remove(me)
        else: raise RuntimeError("Boolean olmadı")
        eski = a.data; a.data = me; bpy.data.meshes.remove(eski)
    sil(bs)
    return a


def cikar(a, *bs, mat=None): return _bool(a, bs, "DIFFERENCE", mat)
def birles(a, *bs): return _bool(a, bs, "UNION")
def kes(a, *bs): return _bool(a, bs, "INTERSECT")


def pahla(o, w, seg=2, aci=35, profil=.5):
    """Açısı büyük bütün kenarları yuvarlatır (yalın gövdelerde)."""
    vl = bpy.context.view_layer; m = o.modifiers.new("p", "BEVEL"); m.width = w; m.segments = seg; m.limit_method = "ANGLE"; m.angle_limit = math.radians(aci); m.profile = profil; m.use_clamp_overlap = True
    vl.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); o.modifiers.remove(m); e = o.data; o.data = me; bpy.data.meshes.remove(e)
    return o


# ---------------------------------------------------------------- hazır küçük parçalar
def ray_disleri(z0, z1, ust, mat, adim=10.0, dis=5.2, faz=0.0, pah=.45):
    """Standart 21 mm ray: 45 derece yanlı kesit, enine kanallar. Dişler tek katı."""
    y = ust; k = ayna([(7.7, y - 9.5), (7.7, y - 6.0), (10.55, y - 3.15), (10.55, y - 2.75), (7.9, y)])
    o = uzat(k, "xy", z0, z1, mat, pah)
    n0 = math.ceil((z0 - faz) / adim) - 1; kes_ = []
    for i in range(n0, n0 + int((z1 - z0) / adim) + 3):
        c = faz + i * adim + adim / 2
        if c - (adim - dis) / 2 > z0 - 4 and c + (adim - dis) / 2 < z1 + 4: kes_.append(kutu((0, y, c), (30, 6.0, adim - dis), mat))
    return cikar(o, kes_)


def vida(p, yon, r, mat="Celik", h=1.2, tip="alti", n=20, derin=None):
    """Başlı vida: yon baktığı yön, p başın oturduğu yer. tip: alti | yildiz | yarik."""
    p = Vector(p); y = Vector(yon).normalized(); derin = derin or h * .75
    o = boru(p - y * .6, p + y * h, r, mat, n, 0, min(.35, r * .15))
    if tip == "yarik": k = kutu((0, 0, h + .6), (r * 3, r * .32, derin * 2), mat)
    else:
        rr = r * .52; m = 6 if tip == "alti" else 12
        pr = [(rr * (1 if tip == "alti" or i % 2 == 0 else .74) * math.cos(math.tau * i / m), rr * (1 if tip == "alti" or i % 2 == 0 else .74) * math.sin(math.tau * i / m)) for i in range(m)]
        k = uzat(pr, "xy", h + .6 - derin, h + 3, mat)
    k.data.transform(eksen(p - y * .6, p + y)); return cikar(o, k)


def tirtik(p0, p1, r, mat, n=24, dis=.5, pah=.5):
    """Tırtıklı düğme (yıldız kesit)."""
    L = (Vector(p1) - Vector(p0)).length; pr = []
    for i in range(n):
        for da, rr in ((-.30, r), (.05, r), (.22, r - dis), (.48, r - dis)): a = math.tau * (i + da) / n; pr.append((rr * math.cos(a), rr * math.sin(a)))
    o = kes(uzat(pr, "xy", 0, L, mat), torna([(0, r + 1), (L - pah, r + .02), (L, r - pah)], mat, 32)); o.data.transform(eksen(p0, p1)); return o


def yay_pim(p, yon, r, h=.5, mat="Celik"):
    """Yarıklı yay pimi: gövdeden h kadar çıkar."""
    p = Vector(p); y = Vector(yon).normalized(); o = torna([(-1, r), (h - .25, r), (h, r - .25), (h, r * .55), (-.4, r * .5), (-.4, 0)], mat, 14)
    o.data.transform(eksen(p, p + y)); return o


# ---------------------------------------------------------------- bitirme
class Silah:
    """Gruplar: (parça, grup) -> nesne. Pah pişirmesi grup içinde yapılır, gruplar arasında gerçek ek yeri kalır."""
    def __init__(s): s.gruplar = []; s.pivot = {}

    def parca(s, ad, pivot): s.pivot[ad] = pivot

    def ekle(s, parca, *katilar, ad=None):
        L = _duzles(katilar); o = L[0]
        if len(L) > 1: o = birles(o, L[1:])
        s.gruplar.append((parca, ad or f"{parca}.{len(s.gruplar)}", o)); return o


def temizle(o, aci=1.2):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.004)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(aci), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=.004)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data); bm.free(); return o


UB = Matrix(((-.001, 0, 0, 0), (0, 0, -.001, 0), (0, .001, 0, 0), (0, 0, 0, 1)))   # Unity mm -> Blender m (yansıma)


def cevir(o):
    """Unity mm'den Blender metresine; yansıma olduğu için yüzler çevrilir."""
    o.data.transform(UB); o.data.flip_normals(); return o


def yumusat(o, aci=32):
    me = o.data; me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(aci))
    vl = bpy.context.view_layer; m = o.modifiers.new("w", "WEIGHTED_NORMAL"); m.keep_sharp = True; m.mode = "FACE_AREA_WITH_ANGLE"; m.weight = 50
    vl.update(); dg = bpy.context.evaluated_depsgraph_get(); yeni = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg); o.modifiers.clear(); e = o.data; o.data = yeni; bpy.data.meshes.remove(e); return o
