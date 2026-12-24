"""Mesafe alanıyla (SDF) yontma araçları. Eksen: x sağ, y ileri, z yukarı, birim metre."""
import bpy, hashlib, os, types, numpy as np, openvdb
from mathutils import Matrix


def V(*p): return np.array(p, dtype=np.float32)
def length(p): return np.sqrt((p * p).sum(-1))
def clamp(x, a=0.0, b=1.0): return np.minimum(np.maximum(x, a), b)
def smooth(a, b, x):
    t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)


def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
def mirror(P):
    Q = P.copy(); Q[..., 0] = np.abs(Q[..., 0]); return Q


def ellipsoid(P, c, r):
    q = P - V(*c); r = V(*r); k0 = length(q / r); k1 = length(q / (r * r)); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)


def box(P, c, half, round=.01, rot=None):
    q = P - V(*c)
    if rot is not None: q = q @ np.asarray(rot, dtype=np.float32)
    d = np.abs(q) - V(*half) + round
    return length(np.maximum(d, 0)) + np.minimum(d.max(-1), 0) - round


def curve(points, n=6):
    """Noktalardan geçen yumuşak eğri (Catmull-Rom). Yarıçap gibi ek sütunlar da yumuşar."""
    p = np.array(points, dtype=np.float64); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]], dtype=np.float32)


def tube(P, points, n=5, scale=(1, 1, 1)):
    """Kalınlığı değişen boru, noktalar (x, y, z, yarıçap). scale kesiti yassılaştırır."""
    c = curve(points, n) if len(points) > 2 else np.array(points, dtype=np.float32); s = V(*scale); best = None; Q = P / s
    for a, b in zip(c[:-1], c[1:]):
        pa, pb = a[:3] / s, b[:3] / s; ab = pb - pa; t = clamp(((Q - pa) @ ab) / max(float(ab @ ab), 1e-9))
        d = length(Q - pa - t[..., None] * ab) - (a[3] + (b[3] - a[3]) * t)
        best = d if best is None else np.minimum(best, d)
    return best * min(scale)


def column(P, rows):
    """Yatay kesitleri elips olan gövde. Satırlar: (z, rx, ry, y merkezi)."""
    r = np.array(rows, dtype=np.float64); z = P[..., 2]; zz = np.linspace(r[0, 0], r[-1, 0], 96)
    c = curve(r, 24); order = np.argsort(c[:, 0]); c = c[order]
    rx, ry, yc = (np.interp(z, c[:, 0], c[:, i]).astype(np.float32) for i in (1, 2, 3))
    k = np.sqrt((P[..., 0] / rx) ** 2 + ((P[..., 1] - yc) / ry) ** 2); return (k - 1) * np.minimum(rx, ry)


def quilt(u, sharp=.5):
    """Şişme mont dikişi: dikişte 0, dolgunun ortasında 1."""
    f = 2 * (u - np.floor(u)) - 1; return np.maximum(1 - f * f, 0) ** sharp


def wrinkle(P, seed, freq, n=5):
    rng = np.random.default_rng(seed); out = 0
    for i in range(n):
        d = rng.normal(size=3); d /= np.linalg.norm(d); f = freq * rng.uniform(.6, 1.6)
        out = out + np.sin((P @ d.astype(np.float32)) * f + rng.uniform(0, 6.28) + 1.3 * np.sin((P @ np.roll(d, 1).astype(np.float32)) * f * .6))
    return out / n


def mesh(name, sdf, lo, hi, voxel, tris=None, mat=None):
    """SDF'yi yüzeye çevirir, noktaları tam yüzeye oturtur, istenen üçgen sayısına indirir."""
    lo = np.array(lo, dtype=np.float32); hi = np.array(hi, dtype=np.float32); dims = np.ceil((hi - lo) / voxel).astype(int) + 1
    axes = [lo[i] + voxel * np.arange(dims[i], dtype=np.float32) for i in range(3)]
    D = np.empty(dims, dtype=np.float32); step = max(1, int(900000 / (dims[1] * dims[2])))
    for i in range(0, dims[0], step):
        P = np.stack(np.meshgrid(axes[0][i:i + step], axes[1], axes[2], indexing="ij"), -1); D[i:i + step] = sdf(P)
    band = 3 * voxel; g = openvdb.FloatGrid(band); g.copyFromArray(np.clip(D, -band, band))
    pts, tri, quad = g.convertToPolygons(isovalue=0.0, adaptivity=0.0)
    pts = pts.astype(np.float32) * voxel + lo
    if len(pts) == 0: raise Exception("boş yüzey " + name)
    e = voxel * .5
    for _ in range(2):
        d = sdf(pts); G = np.stack([sdf(pts + V(*(e * (j == i) for j in range(3)))) - sdf(pts - V(*(e * (j == i) for j in range(3)))) for i in range(3)], -1) / (2 * e)
        m = np.maximum((G * G).sum(-1), .25); pts = pts - np.clip(d / m, -voxel, voxel)[..., None] * G
    me = bpy.data.meshes.new(name); me.from_pydata(pts.tolist(), [], [tuple(int(v) for v in f) for f in quad] + [tuple(int(v) for v in f) for f in tri]); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True)
    # Dışa bakan yüz yönü
    vol = sum((me.vertices[p.vertices[0]].co.dot(p.normal)) * p.area for p in me.polygons)
    if vol < 0: me.flip_normals()
    count = sum(len(p.vertices) - 2 for p in me.polygons)
    if tris and count > tris:
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = tris / count; bpy.ops.object.modifier_apply(modifier="d")
    for p in o.data.polygons: p.use_smooth = True
    if mat: o.data.materials.append(mat)
    print("PARCA", name, "voksel", int(np.prod(dims)), "ucgen", sum(len(p.vertices) - 2 for p in o.data.polygons))
    return o


def fingerprint(fn, scope, seen=None):
    """Fonksiyonun ve çağırdıklarının özeti: şekil değişmediyse parça önbellekten gelir."""
    seen = set() if seen is None else seen
    if fn.__name__ in seen: return ""
    seen.add(fn.__name__)
    def code(c): return repr((c.co_code, c.co_names, [code(k) if isinstance(k, types.CodeType) else k for k in c.co_consts]))
    out = code(fn.__code__) + repr(fn.__defaults__)
    for n in fn.__code__.co_names:
        v = scope.get(n)
        if isinstance(v, types.FunctionType): out += fingerprint(v, scope, seen)
        elif isinstance(v, (tuple, dict, list, float)): out += repr(v)
    return out


def sculpt(parts, mats, cache, scope, job=None, only=None):
    """Parçaları üretir. Parça: (ad, malzeme, sdf, alt, üst, voksel, üçgen, bağ, iki yan mı). job "i/n" yalnızca o dilimi önbelleğe yazar."""
    os.makedirs(cache, exist_ok=True); objs = []
    if job:  # Büyük parçalar farklı süreçlere dağılsın
        i, n = map(int, job.split("/")); size = lambda p: np.prod([(h - l) / p[5] for l, h in zip(p[3], p[4])])
        parts = sorted(parts, key=size, reverse=True)[i::n]
    for name, mat, fn, lo, hi, vox, tris, bind, both in parts:
        if only and name not in only: continue
        key = hashlib.md5((fingerprint(fn, scope) + repr((lo, hi, vox, tris))).encode()).hexdigest()[:12]; path = os.path.join(cache, f"{name}_{key}.npz")
        if not os.path.exists(path):
            o = mesh(name, fn, lo, hi, vox, tris); me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
            np.savez(path + ".gecici.npz", co=co.reshape(-1, 3), n=np.array([len(p.vertices) for p in me.polygons]), f=np.array([v for p in me.polygons for v in p.vertices])); os.replace(path + ".gecici.npz", path); bpy.data.objects.remove(o)
        if job: continue
        z = np.load(path); cut = np.cumsum(z["n"])[:-1]; faces = [f.tolist() for f in np.split(z["f"], cut)]
        for side in ((1, -1) if both else (1,)):
            me = bpy.data.meshes.new(name); me.from_pydata((z["co"] * [side, 1, 1]).tolist(), [], faces); me.update()
            if side < 0: me.flip_normals()
            for p in me.polygons: p.use_smooth = True
            me.materials.append(mats[mat]); o = bpy.data.objects.new(name + ("_Sol" if side < 0 else ""), me); bpy.context.collection.objects.link(o); o["bag"] = bind; objs.append(o)
    return objs
