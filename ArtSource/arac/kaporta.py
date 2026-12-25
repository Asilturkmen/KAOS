"""Araç gövdesi kiti: yumuşak kesitlerden kabuk çıkarır, camı, kapıyı, farı, şeridi yüzeye izdüşümle keser.

Eksenler Unity'deki gibi: x sağ, y yukarı, z ileri (aracın burnu +z). Orijin iki dingilin ortası, yerde.
    g = Govde.kesitten(z_listesi, kesit)            # kesit(z) -> [(x, y, yuvarlama, şişkinlik), ...] alttan tepeye yarım profil
    g.burun(...), g.kuyruk(...)                     # kubbeli ön ve arka yüz
    g.kes(cokgen, "yan", mat="Cam", parca="Kapi")   # izdüşümü çokgenin içinde kalan yüzey
    g.gom("Cam", .008)                              # içeri göm, kenarına fitil koy
Küçük parçalar (jant, koltuk, ayna) parca.py ile yapılır, `Toplayici` hepsini tek nesnede birleştirir.
"""
import os, sys, math
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(D)); sys.path.insert(0, D)
import bpy
import parca as P
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector


# ------------------------------------------------------------------ eğri ve çokgen yardımcıları
class Egri:
    """Verilen noktalardan taşma yapmadan geçen yumuşak eğri (pchip)."""
    def __init__(s, *n):
        n = sorted(n); s.x = np.array([a for a, _ in n], float); s.y = np.array([b for _, b in n], float); h = np.diff(s.x); d = np.diff(s.y) / h; m = np.zeros(len(n))
        if len(n) == 2: m[:] = d[0]
        else:
            for i in range(1, len(n) - 1):
                if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
            m[0], m[-1] = d[0], d[-1]
        s.m = m
    def __call__(s, x):
        x = float(np.clip(x, s.x[0], s.x[-1])); i = int(np.clip(np.searchsorted(s.x, x) - 1, 0, len(s.x) - 2)); h = s.x[i + 1] - s.x[i]; t = (x - s.x[i]) / h
        return float((2 * t ** 3 - 3 * t * t + 1) * s.y[i] + (t ** 3 - 2 * t * t + t) * h * s.m[i] + (-2 * t ** 3 + 3 * t * t) * s.y[i + 1] + (t ** 3 - t * t) * h * s.m[i + 1])


def yuvarla(cok, r, n=4):
    """Çokgenin köşelerini yuvarlar. r tek sayı ya da köşe başına liste."""
    c = [np.array(p, float) for p in cok]; m = len(c); o = []
    for i in range(m):
        q = r[i] if hasattr(r, "__len__") else r; a, b, d = c[i - 1], c[i], c[(i + 1) % m]; u, v = a - b, d - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v)
        if q <= 1e-6 or lu < 1e-6 or lv < 1e-6: o.append(tuple(b)); continue
        t = min(q, lu * .48, lv * .48); s, e = b + u / lu * t, b + v / lv * t
        for k in range(n + 1): w = k / n; o.append(tuple((1 - w) ** 2 * s + 2 * w * (1 - w) * b + w * w * e))
    return o


def iz(aci, noktalar_):
    """Eğik bakış için 3B noktaları (yatay, y) düzlemine indirir."""
    a = math.radians(aci); return [(x * math.cos(a) - z * math.sin(a), y) for x, y, z in noktalar_]


def alan2(c): return .5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, list(c[1:]) + [c[0]]))


def genislet(cok, d):
    """Çokgeni d kadar dışarı (eksi ise içeri) kaydırır."""
    c = [np.array(p, float) for p in cok]; c = [p for i, p in enumerate(c) if np.linalg.norm(p - c[i - 1]) > 1e-6]; s = 1 if alan2(c) > 0 else -1; o = []
    for i, p in enumerate(c):
        a, b = p - c[i - 1], c[(i + 1) % len(c)] - p; na = np.array([a[1], -a[0]]) / np.linalg.norm(a) * s; nb = np.array([b[1], -b[0]]) / np.linalg.norm(b) * s; n = na + nb; L = max(.35, n @ n / 2); o.append(tuple(p + n / L / 1 * d * 1.0 if False else p + n * (d / max(.5, 1 + na @ nb))))
    return o


def daire(cx, cy, r, n=28, a0=0, a1=360): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n if a1 - a0 == 360 else n + 1)]
def dik(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def serit(yol, w):
    """Açık çizgiden w kalınlığında şerit çokgeni."""
    c = [np.array(p, float) for p in yol]; a, b = [], []
    for i, p in enumerate(c):
        t = c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]) * w / 2; a.append(tuple(p + n)); b.append(tuple(p - n))
    return a + b[::-1]


def _icinde(cok, p):
    c = np.asarray(cok); x, y = p[:, 0], p[:, 1]; r = np.zeros(len(p), bool); a = c; b = np.roll(c, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 == y1: continue
        k = (y0 > y) != (y1 > y); r ^= k & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r


GORUNUS = {"yan": (2, 1, 0), "sag": (2, 1, 0), "sol": (2, 1, 0), "on": (0, 1, 2), "arka": (0, 1, 2), "ust": (0, 2, 1)}


class Govde:
    """Üçgen ağ: v konum, n normal, f üçgen, mat ve parca etiketi (üçgen başına)."""
    def __init__(s): s.v = np.zeros((0, 3)); s.n = np.zeros((0, 3)); s.f = np.zeros((0, 3), int); s.mat = np.array([], object); s.parca = np.array([], object); s.duvar = []

    # -------------------------------------------------------------- yüzey
    @classmethod
    def kesitten(cls, zler, kesit, on=None, arka=None, sekil=None, yay=4, ara=None, mat="Boya"):
        """on/arka: (derinlik, orta y, üs, halka sayısı, y'ye göre çarpan Egri|None). sekil(v) -> v son şekil düzeltmesi (çamurluk şişkinliği)."""
        def cizgi(z):
            k = kesit(z); pts = []; m = len(k)
            uc = []
            for j, (x, y, r, b) in enumerate(k):
                p = np.array([x, y], float)
                if j in (0, m - 1): uc.append((p, p, None)); continue
                a, c = np.array(k[j - 1][:2], float), np.array(k[j + 1][:2], float); u, w = a - p, c - p; lu, lw = max(1e-6, np.linalg.norm(u)), max(1e-6, np.linalg.norm(w)); t = min(max(r, .002), lu * .48, lw * .48); uc.append((p + u / lu * t, p + w / lw * t, p))
            for j in range(m):
                s0, s1, orta = uc[j]
                if orta is None: pts.append(s0)
                else:
                    for i in range(yay + 1): q = i / yay; pts.append((1 - q) ** 2 * s0 + 2 * q * (1 - q) * orta + q * q * s1)
                if j < m - 1:
                    A, B = uc[j][1], uc[j + 1][0]; d = B - A; L = np.linalg.norm(d); nn = np.array([d[1], -d[0]]) / max(L, 1e-6); ns = (ara[j] if ara else 2)
                    for i in range(1, ns): q = i / ns; pts.append(A + d * q + nn * k[j][3] * 4 * q * (1 - q))
            return np.array(pts)
        S = [(z, cizgi(z)) for z in sorted(zler)]; R = [np.column_stack([c[:, 0], c[:, 1], np.full(len(c), z)]) for z, c in S]
        def kubbe(son, par, yon):
            d, y0, us, hal, car = par; o = []
            for i in range(1, hal + 1):
                a = math.pi / 2 * i / hal; e = 2 / us; sc = math.cos(a) ** e if i < hal else 0; dz = math.sin(a) ** e; c = son.copy(); c[:, 0] *= sc; c[:, 1] = y0 + (c[:, 1] - y0) * sc; k = np.array([car(y) for y in c[:, 1]]) if car else 1; c[:, 2] += yon * d * dz * k; o.append(c)
            return o
        if arka: R = kubbe(R[0], arka, -1)[::-1] + R
        if on: R = R + kubbe(R[-1], on, 1)
        g = cls(); G = np.array(R); ns, nk = G.shape[:2]; v = G.reshape(-1, 3)
        if sekil is not None: v = sekil(v)
        idx = np.arange(ns * nk).reshape(ns, nk); a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
        # kısa köşegenden böl
        k = np.linalg.norm(v[a] - v[c], axis=1) <= np.linalg.norm(v[b] - v[d], axis=1); f = np.concatenate([np.column_stack([a, b, c])[k], np.column_stack([a, c, d])[k], np.column_stack([a, b, d])[~k], np.column_stack([b, c, d])[~k]])
        g.v, g.f = v, f; g._kaynat(1e-5); g._normal(); g.mat = np.full(len(g.f), mat, object); g.parca = np.full(len(g.f), "Govde", object); return g

    def _kaynat(g, e=1e-4, normal=False):
        k = np.round(g.v / e).astype(np.int64)
        if normal: k = np.column_stack([k, np.round(g.n * 3).astype(np.int64)])
        _, ilk, ters = np.unique(k, axis=0, return_index=True, return_inverse=True); ters = ters.ravel(); g.v = g.v[ilk]; g.n = g.n[ilk] if len(g.n) else g.n; g.f = ters[g.f]; iyi = (g.f[:, 0] != g.f[:, 1]) & (g.f[:, 1] != g.f[:, 2]) & (g.f[:, 0] != g.f[:, 2])
        g.f = g.f[iyi]
        if len(g.mat) == len(iyi): g.mat, g.parca = g.mat[iyi], g.parca[iyi]

    def _birles(g, a, b):
        """a[i] ile b[i] köşelerini tek köşe yapar (x=0 dikişindeki köşe kazanır), yassılan üçgenleri atar."""
        k = np.arange(len(g.v)); orta = np.abs(g.v[:, 0]) < 1e-5
        def bul(i):
            while k[i] != i: i = k[i]
            return i
        for i, j in zip(a, b):
            i, j = bul(i), bul(j)
            if i != j:
                if orta[j] and not orta[i]: i, j = j, i
                k[j] = i
        g.f = np.array([bul(i) for i in range(len(k))])[g.f]; iyi = (g.f[:, 0] != g.f[:, 1]) & (g.f[:, 1] != g.f[:, 2]) & (g.f[:, 0] != g.f[:, 2]); g.f, g.mat, g.parca = g.f[iyi], g.mat[iyi], g.parca[iyi]

    def temizle(g):
        """Ön ve arka kubbede katlanıp ters dönen iplik üçgenleri kısa kenarından kapatır: kapaklar ayrılınca sırtları görünürdü."""
        for _ in range(12):
            q = g._yuznormal(); L = np.linalg.norm(q, axis=1); k = np.nonzero(((q * g.n[g.f].sum(1)).sum(1) < 1.0 * L) | (L < 1e-9))[0]
            if not len(k): break
            v = g.v[g.f[k]]; j = np.argmin(np.linalg.norm(v - np.roll(v, -1, 1), axis=2), axis=1); g._birles(g.f[k, j], g.f[k, (j + 1) % 3]); g._normal()

    def dik(g, e=6e-5):
        """Bıçağın yalnız bir tarafta böldüğü kenarları komşusuna da böldürür. Sonrasında ağın tek açık kenarı x=0 dikişidir, parça sınırı güvenle bulunur."""
        def acik(): k = np.concatenate([g.f[:, [0, 1]], g.f[:, [1, 2]], g.f[:, [2, 0]]]); nv = len(g.v); b = np.isin(k[:, 0] * nv + k[:, 1], k[:, 1] * nv + k[:, 0], invert=True); i = np.nonzero(b)[0]; i = i[~((np.abs(g.v[k[i]][:, :, 0]) < 1e-5).all(1))]; return i % len(g.f), i // len(g.f), k[i]
        t, h, k = acik(); u = np.unique(k); P_ = g.v[u]; y = [(u[i], u[j]) for i in range(len(u)) for j in np.nonzero(np.abs(P_[i + 1:] - P_[i]).max(1) < e)[0] + i + 1]
        if y: g._birles(*zip(*y))
        for _ in range(40):
            t, h, k = acik(); u = np.unique(k); P_ = g.v[u]; bol = {}
            for ti, hi, (a, b) in zip(t, h, k):
                if ti in bol: continue
                d = g.v[b] - g.v[a]; L = np.linalg.norm(d); w = (P_ - g.v[a]) @ d / L; j = np.nonzero((w > e) & (w < L - e) & (np.linalg.norm(P_ - g.v[a] - np.outer(w / L, d), axis=1) < e) & (u != a) & (u != b))[0]
                if len(j): bol[ti] = (hi, u[j[np.argmin(np.abs(w[j] - L / 2))]])
            if not bol: break
            F = []; S = []
            for ti, (hi, v) in bol.items(): a, b, c = (g.f[ti][(hi + o) % 3] for o in range(3)); F += [q for q in ((a, v, c), (v, b, c)) if v != c]; S += [ti] * (2 if v != c else 0)
            kal = np.ones(len(g.f), bool); kal[list(bol)] = False; g.f = np.concatenate([g.f[kal], np.array(F).reshape(-1, 3)]); g.mat = np.concatenate([g.mat[kal], g.mat[S]]); g.parca = np.concatenate([g.parca[kal], g.parca[S]])

    def ada(g, matlar, alan=.004):
        """Farın içinde bıçağın atladığı ufak boyalı adaları çevresinin malzemesine katar."""
        nv = len(g.v); ke = np.sort(np.concatenate([g.f[:, [0, 1]], g.f[:, [1, 2]], g.f[:, [2, 0]]]), 1); ke = ke[:, 0] * nv + ke[:, 1]; s = np.argsort(ke, kind="stable"); n = len(g.f); i = np.nonzero(ke[s][1:] == ke[s][:-1])[0]; A, B = s[i] % n, s[i + 1] % n; e = np.arange(n); ayni = g.mat[A] == g.mat[B]
        while True:
            y = e.copy(); np.minimum.at(y, A[ayni], e[B[ayni]]); np.minimum.at(y, B[ayni], e[A[ayni]])
            if (y == e).all(): break
            e = y
        al = np.bincount(e, np.linalg.norm(g._yuznormal(), axis=1) / 2, n)
        for k in np.nonzero((np.bincount(e, minlength=n) > 0) & (al < alan))[0]:
            if g.mat[k] != "Boya": continue
            km = np.concatenate([g.mat[B[(e[A] == k) & ~ayni]], g.mat[A[(e[B] == k) & ~ayni]]])
            if len(km) and np.isin(km, matlar).mean() > .85: g.mat[e == k] = max(set(km), key=list(km).count)

    def _yuznormal(g): a, b, c = (g.v[g.f[:, i]] for i in range(3)); return np.cross(b - a, c - a)

    def _normal(g):
        """Yumuşak normal; yarım gövdede x=0 dikişi düz kalır. Yön: dışarı."""
        q = g._yuznormal(); mer = g.v.mean(0) * (0, 1, 1)
        c = g.v[g.f].mean(1) - mer
        if (q * c).sum() < 0: g.f = g.f[:, ::-1]; q = -q
        n = np.zeros_like(g.v); [np.add.at(n, g.f[:, i], q) for i in range(3)]; n[np.abs(g.v[:, 0]) < 1e-5, 0] = 0 if (g.v[:, 0] > -1e-5).all() else n[np.abs(g.v[:, 0]) < 1e-5, 0]; g.n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]

    def aynala(g):
        """Yarım gövdeyi (x >= 0) tam yapar."""
        m = len(g.v); e = np.array([-1, 1, 1]); g.v = np.concatenate([g.v, g.v * e]); g.n = np.concatenate([g.n, g.n * e]); g.f = np.concatenate([g.f, g.f[:, ::-1] + m]); g.mat = np.tile(g.mat, 2); g.parca = np.tile(g.parca, 2); g.duvar = g.duvar + [(q * e)[::-1] for q in [w[0] for w in g.duvar]] if False else g.duvar + [((q * e)[::-1], n * e, mt, pr) for q, n, mt, pr in g.duvar]; g._kaynat(1e-5, True)

    # -------------------------------------------------------------- bıçak
    def kes(g, cok, gor, mat=None, parca=None, yalniz=None, esik=.08, alan=None):
        """cok: izdüşüm düzleminde çokgen. yan/sag/sol: (z, y), on/arka: (x, y), ust: (x, z). yalniz: yalnız bu malzemeler. alan: (eksen, min, max) derinlik sınırı."""
        if isinstance(gor, (int, float)):   # verilen açıdan bakış (0 ön, 90 sağ, 180 arka): çokgen (yatay, y), yatay = iz() ile bulunur
            a = math.radians(gor); R_ = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]]); v0, n0 = g.v, g.n; ds = [(q_ @ R_.T, n_ @ R_.T, m_, p_) for q_, n_, m_, p_ in g.duvar]; d0 = g.duvar; g.v, g.n, g.duvar = v0 @ R_.T, n0 @ R_.T, ds
            try: return g.kes(cok, "on", mat, parca, yalniz, esik, alan)
            finally: g.v, g.n, g.duvar = g.v @ R_, g.n @ R_, d0
        i0, i1, der = GORUNUS[gor]; cok = [tuple(map(float, p)) for i, p in enumerate(cok) if math.dist(p, cok[i - 1]) > 1e-6]; c = np.array(cok); lo, hi = c.min(0), c.max(0)
        P2 = g.v[:, [i0, i1]]; T = P2[g.f]; yn = g._yuznormal(); yn /= np.maximum(np.linalg.norm(yn, axis=1), 1e-12)[:, None]; q = yn[:, der]
        aday = (q > esik) if gor in ("sag", "on", "ust") else (q < -esik) if gor in ("sol", "arka") else (np.abs(q) > esik)
        aday &= (T.max(1) >= lo - 1e-9).all(1) & (T.min(1) <= hi + 1e-9).all(1)
        if yalniz: aday &= np.isin(g.mat, [yalniz] if isinstance(yalniz, str) else list(yalniz))
        if alan: w = g.v[g.f].mean(1)[:, alan[0]]; aday &= (w >= alan[1]) & (w <= alan[2])
        idx = np.nonzero(aday)[0]
        if not len(idx): print("  KES BOS", gor, mat, parca, lo, hi); return 0
        A, B = c, np.roll(c, -1, 0); yeni_v, yeni_n, yeni_f, yeni_m, yeni_p = [], [], [], [], []; sil = []; nv = len(g.v); adet = 0
        for t in idx:
            tr = T[t]; l2, h2 = tr.min(0) - 1e-7, tr.max(0) + 1e-7; ke = np.nonzero((np.maximum(A, B) >= l2).all(1) & (np.minimum(A, B) <= h2).all(1))[0]
            # kenar üçgenin bir tarafında tamamen kalıyorsa atla
            if len(ke):
                iyi = []
                for e in ke:
                    a, b = A[e], B[e]; d = b - a; s_ = d[0] * (tr[:, 1] - a[1]) - d[1] * (tr[:, 0] - a[0])
                    if (s_ > 1e-10).all() or (s_ < -1e-10).all(): continue
                    dis = False
                    for i in range(3):
                        p, r_ = tr[i], tr[(i + 1) % 3]; o3 = tr[(i + 2) % 3]; m_ = r_ - p; f = lambda z: m_[0] * (z[1] - p[1]) - m_[1] * (z[0] - p[0]); so = f(o3)
                        if f(a) * so < -1e-14 and f(b) * so < -1e-14: dis = True; break
                    if not dis: iyi.append(e)
                ke = iyi
            if not len(ke):
                if _icinde(c, tr.mean(0)[None])[0]:
                    adet += 1
                    if mat: g.mat[t] = mat
                    if parca: g.parca[t] = parca
                continue
            pv = [Vector(p) for p in tr]; pe = [(0, 1), (1, 2), (2, 0)]; mp = {}
            for e in ke:
                ij = []
                for k in (e, (e + 1) % len(c)):
                    if k not in mp: mp[k] = len(pv); pv.append(Vector(c[k]))
                    ij.append(mp[k])
                pe.append(tuple(ij))
            try: rv, _, rf, *_ = delaunay_2d_cdt(pv, pe, [], 0, 1e-7)
            except Exception as h: print("  CDT", h); continue
            rv = np.array([tuple(p) for p in rv]); a, b, d = tr; det = (b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-13: continue
            w1 = ((rv[:, 0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (rv[:, 1] - a[1])) / det; w2 = ((b[0] - a[0]) * (rv[:, 1] - a[1]) - (rv[:, 0] - a[0]) * (b[1] - a[1])) / det; W = np.column_stack([1 - w1 - w2, w1, w2]); yuk = abs(det) / np.array([math.dist(b, d), math.dist(a, d), math.dist(a, b)]); ic = (W * yuk > -4e-6).all(1)
            rf = [f for f in rf if len(f) == 3 and all(ic[i] for i in f)]; rf = [f for f in rf if abs(np.cross(rv[f[1]] - rv[f[0]], rv[f[2]] - rv[f[0]])) > 1e-11]
            if not rf:
                if _icinde(c, tr.mean(0)[None])[0]:
                    if mat: g.mat[t] = mat
                    if parca: g.parca[t] = parca
                continue
            vi = g.f[t]; V3 = W @ g.v[vi]; N3 = W @ g.n[vi]; bas = nv + sum(len(x) for x in yeni_v) if False else None; yeni_v.append(V3); yeni_n.append(N3); mer = np.array([rv[list(f)].mean(0) for f in rf]); icr = _icinde(c, mer); on_ = yn[t]
            for f, ii in zip(rf, icr):
                f = list(f)
                if np.dot(np.cross(V3[f[1]] - V3[f[0]], V3[f[2]] - V3[f[0]]), on_) < 0: f = f[::-1]
                yeni_f.append((len(yeni_v) - 1, f)); yeni_m.append(mat if ii and mat else g.mat[t]); yeni_p.append(parca if ii and parca else g.parca[t]); adet += ii
            sil.append(t)
        if sil:
            kal = np.ones(len(g.f), bool); kal[sil] = False; bas = np.cumsum([nv] + [len(x) for x in yeni_v]); nf = np.array([[bas[i] + k for k in f] for i, f in yeni_f]); g.v = np.concatenate([g.v] + yeni_v); nn = np.concatenate([g.n] + yeni_n); g.n = nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]
            g.f = np.concatenate([g.f[kal], nf]); g.mat = np.concatenate([g.mat[kal], np.array(yeni_m, object)]); g.parca = np.concatenate([g.parca[kal], np.array(yeni_p, object)]); g._kaynat(2e-5)
        return adet

    def derz(g, cok, gor, w=.007, mat="Derz", **k):
        """Kapalı çizgi boyunca ince panel aralığı: dışını karartır, içini eski hâline döndürür."""
        dis, ic = genislet(cok, w / 2), genislet(cok, -w / 2); n = len(dis)
        for i in range(n):
            q = [dis[i], dis[(i + 1) % n], ic[(i + 1) % n], ic[i]]
            if math.dist(cok[i], cok[(i + 1) % n]) > 1e-4: g.kes(q, gor, mat=mat, **k)

    def cizgi(g, yol, gor, w=.007, mat="Derz", **k):
        for a, b in zip(yol, yol[1:]):
            if math.dist(a, b) > 1e-4: g.kes(serit([a, b], w), gor, mat=mat, **k)

    def boya(g, mat, kosul, yalniz=None):
        """Orta noktası koşula uyan üçgenleri boyar. kosul(m, n): m orta noktalar, n yüz normalleri."""
        n = g._yuznormal(); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; k = kosul(g.v[g.f].mean(1), n)
        if yalniz: k &= np.isin(g.mat, [yalniz] if isinstance(yalniz, str) else list(yalniz))
        g.mat[k] = mat

    def sil(g, mat=None, parca=None):
        k = np.ones(len(g.f), bool)
        if mat: k &= g.mat != mat
        if parca: k &= g.parca != parca
        g.f, g.mat, g.parca = g.f[k], g.mat[k], g.parca[k]

    def ayir(g, cok, gor, parca, alan=None, haric=("Bosluk", "Stop", "FarKoyu", "FarIc"), pay=.13):
        """Kopan parça sınırı: çokgeni bakış yönünde uzatıp ağı kenar kenar dilimler (yüzey eğik de olsa çatlak bırakmaz), içini parca yapar. alan: (eksen, min, max), sınırları da keser."""
        i0, i1, der = GORUNUS[gor]; c = np.array(cok, float); w = []
        for a, b in zip(c, np.roll(c, -1, 0)):
            L = np.linalg.norm(b - a)
            if L > 1e-6: t = (b - a) / L; w.append((lambda v, a=a, t=t: (v[:, [i0, i1]] - a) @ np.array([-t[1], t[0]]), lambda v, a=a, t=t, L=L: np.abs((v[:, [i0, i1]] - a) @ t - L / 2) < L / 2 + pay))
        if alan:
            lo, hi = c.min(0) - pay, c.max(0) + pay
            for s in alan[1:]:
                if abs(s) < 8: w.append((lambda v, s=s: v[:, alan[0]] - s, lambda v: ((v[:, [i0, i1]] > lo) & (v[:, [i0, i1]] < hi)).all(1)))
        for uz, icte in w: g._dilim(uz, (lambda v, i=icte: i(v) & (v[:, alan[0]] > alan[1] - .02) & (v[:, alan[0]] < alan[2] + .02)) if alan else icte)
        m = g.v[g.f].mean(1); k = _icinde(c, m[:, [i0, i1]]) & ~np.isin(g.mat, list(haric))
        if alan: k &= (m[:, alan[0]] > alan[1]) & (m[:, alan[0]] < alan[2])
        g.parca[k] = parca; return int(k.sum())

    def _dilim(g, uz, icte):
        """uz(v) = 0 düzlemini kesen üçgen kenarlarını böler. Karar kenar başınadır: komşu üçgenler aynı noktayı paylaşır."""
        d = uz(g.v); d = np.where(np.abs(d) < 3e-5, 0, d); nv = len(g.v); e = np.sort(np.concatenate([g.f[:, [0, 1]], g.f[:, [1, 2]], g.f[:, [2, 0]]]), 1); b, ters = np.unique(e[:, 0] * nv + e[:, 1], return_inverse=True); a, b = b // nv, b % nv; k = np.nonzero(d[a] * d[b] < 0)[0]
        if not len(k): return
        w = (d[a[k]] / (d[a[k]] - d[b[k]]))[:, None]; p = g.v[a[k]] * (1 - w) + g.v[b[k]] * w; n = g.n[a[k]] * (1 - w) + g.n[b[k]] * w; u = icte(p); k, p, n = k[u], p[u], n[u]
        if not len(k): return
        no = np.full(len(a), -1); no[k] = nv + np.arange(len(k)); M = no[ters.ravel()].reshape(3, -1).T; g.v = np.concatenate([g.v, p]); g.n = np.concatenate([g.n, n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]])
        F, S = [], []
        for t in np.nonzero((M >= 0).any(1))[0]:
            f, m = g.f[t], M[t]; r = int(np.nonzero(m >= 0)[0][0]) if (m >= 0).sum() == 1 else (int(np.nonzero(m < 0)[0][0]) + 1) % 3; i, j, q = (int(f[(r + o) % 3]) for o in range(3)); x, y = int(m[r]), int(m[(r + 1) % 3]); y3 = [(i, x, q), (x, j, q)] if y < 0 else [(x, j, y), (i, x, y), (i, y, q)]; F += y3; S += [t] * len(y3)
        kal = (M < 0).all(1); g.f = np.concatenate([g.f[kal], np.array(F)]); g.mat = np.concatenate([g.mat[kal], g.mat[S]]); g.parca = np.concatenate([g.parca[kal], g.parca[S]]); g._bvh_n = None

    def _sinir(g, sec):
        """Seçili üçgenlerin dış kenarları (yönlü). x=0 dikişinde kalanlar atlanır."""
        f = g.f[sec]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); s_ = set(map(tuple, e)); o = [(a, b) for a, b in s_ if (b, a) not in s_]; return [(a, b) for a, b in o if not (abs(g.v[a, 0]) < 1e-4 and abs(g.v[b, 0]) < 1e-4)]

    def gom(g, mat, derin, kenar="Derz", parca=None, yon=None):
        """Bir bölgeyi içeri (derin > 0) ya da dışarı (derin < 0) kaydırır, kenarına duvar örer."""
        sec = np.nonzero((g.mat == mat) & ((g.parca == parca) if parca else True))[0]
        if not len(sec): print("  GOM BOS", mat, parca); return
        sn = g._sinir(sec); u = np.unique(g.f[sec]); esle = np.full(len(g.v), -1); esle[u] = np.arange(len(u)) + len(g.v); d = g.n[u] if yon is None else -np.array(yon, float)
        yv = g.v[u] - d * derin; yv[np.abs(g.v[u, 0]) < 1e-5, 0] = 0
        for a, b in sn:
            q = np.array([g.v[b], g.v[a], yv[esle[a] - len(g.v)], yv[esle[b] - len(g.v)]]) if derin > 0 else np.array([g.v[a], g.v[b], yv[esle[b] - len(g.v)], yv[esle[a] - len(g.v)]][::-1]); nn = np.cross(q[1] - q[0], q[2] - q[0]); L = np.linalg.norm(nn)
            if L > 1e-12: g.duvar.append((q, nn / L, kenar, g.parca[sec[0]] if parca is None else parca))
        g.v = np.concatenate([g.v, yv]); g.n = np.concatenate([g.n, g.n[u]]); g.f[sec] = esle[g.f[sec]]

    def yumusat(g, r=.05):
        """Kalınlık yönü: çevredeki yüzün alan ağırlıklı ortalaması. Köşe normali dar yuvarlamada saçılıyor, içe alınan yüz dışarı fırlıyordu."""
        from mathutils.kdtree import KDTree
        q = g._yuznormal(); A = np.zeros_like(g.v); [np.add.at(A, g.f[:, i], q) for i in range(3)]; u = np.unique(g.f); t = KDTree(len(u)); [t.insert(g.v[i], i) for i in u]; t.balance(); g.o = g.n.copy()
        for i in u: k = np.array([(j, d) for _, j, d in t.find_range(g.v[i], r)]); n = (A[k[:, 0].astype(int)] * np.exp(-(k[:, 1] / r * 2) ** 2)[:, None]).sum(0); g.o[i] = n / max(np.linalg.norm(n), 1e-12)

    def kalinlastir(g, parca, t, ic="IcKaplama", camsiz=False, kenar=None):
        """Ayrı parçaya (kapı) iç yüz ve kenar verir. Cam bölgesi içeriden de camdır. camsiz: camın kendi kenarına duvar örme. kenar: dış kenarın malzemesi."""
        sec = np.nonzero(g.parca == parca)[0]; sn = g._sinir(sec[g.mat[sec] != "Cam"] if camsiz else sec); g.dis = getattr(g, "dis", len(g.f)); u = np.unique(g.f[sec]); esle = np.full(len(g.v), -1); esle[u] = np.arange(len(u)) + len(g.v); nv = len(g.v); o = getattr(g, "o", g.n); yv = g.v[u] - o[u] * t; cam = np.isin(g.mat[sec], ["Cam", "Bosluk"])
        ke = set(map(tuple, np.concatenate([g.f[:, [1, 0]], g.f[:, [2, 1]], g.f[:, [0, 2]]]))) if kenar else ()   # komşusu olan kenar dış kenardır, cam boşluğunun komşusu yoktur
        for a, b in sn: q = np.array([g.v[b], g.v[a], yv[esle[a] - nv], yv[esle[b] - nv]]); nn = np.cross(q[1] - q[0], q[2] - q[0]); L = np.linalg.norm(nn); g.duvar.append((q, nn / max(L, 1e-9), kenar if (a, b) in ke else ic, parca))
        g.v = np.concatenate([g.v, yv]); g.n = np.concatenate([g.n, -o[u]]); g.o = np.concatenate([o, -o[u]]); nf = esle[g.f[sec[~cam]]][:, ::-1]; g.f = np.concatenate([g.f, nf]); g.mat = np.concatenate([g.mat, np.full(len(nf), ic, object)]); g.parca = np.concatenate([g.parca, np.full(len(nf), parca, object)])

    def dudak(g, parca_sinir, t, mat="IcKaplama", hedef="Govde", komsu=None, flans=0):
        """Ayrı parçanın gövdede bıraktığı deliğin kenarına kalınlık verir. komsu: yalnız bu parçaya değen kenarlar. flans: dudağın dibinden delikten dışarı dönen, içeri bakan şerit."""
        sec = np.nonzero(g.parca == parca_sinir)[0]; sn = g._sinir(sec); o = getattr(g, "o", g.n)
        if komsu: f = g.f[(g.parca == komsu) & (g.mat != "Bosluk")]; ke = set(map(tuple, np.concatenate([f[:, [1, 0]], f[:, [2, 1]], f[:, [0, 2]]]))); sn = [k for k in sn if k in ke]
        for a, b in sn: q = np.array([g.v[a], g.v[b], g.v[b] - o[b] * t, g.v[a] - o[a] * t]); nn = np.cross(q[1] - q[0], q[2] - q[0]); L = np.linalg.norm(nn); g.duvar.append((q, nn / max(L, 1e-9), mat, hedef))
        if flans:
            D = {}
            for a, b in sn: d = np.cross(g.v[b] - g.v[a], o[a] + o[b]); [D.__setitem__(i, D.get(i, 0) + d) for i in (a, b)]
            for a, b in sn: u = [g.v[i] - o[i] * t for i in (a, b)]; w = [D[i] / max(np.linalg.norm(D[i]), 1e-9) * flans for i in (a, b)]; q = np.array([u[0], u[1], u[1] + w[1], u[0] + w[0]]); n = -(o[a] + o[b]); g.duvar.append((q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[[1, 0, 3, 2]], n / np.linalg.norm(n), "IcKaplama", hedef))

    def duvar_sade(g, e=.0004, boy=.11):
        """Örülen duvarları (dudak, kalınlık, fitil) seyreltir: düz giden komşu duvarlar birleşir, dönüşler yumuşak normal alır."""
        kum = {}; [kum.setdefault((m, p), []).append((q, n)) for q, n, m, p in g.duvar]; yeni = []; an = lambda q: tuple(np.round(q * 2e4).astype(np.int64))
        def sapma(P): u = P[-1] - P[0]; L = max(np.linalg.norm(u), 1e-9); return np.linalg.norm(np.cross(P - P[0], u / L), axis=1).max(), L
        for (m, p), D in kum.items():
            bas = {an(q[0]) + an(q[3]): i for i, (q, n) in enumerate(D)}; son = {an(q[1]) + an(q[2]) for q, n in D}; kalan = set(range(len(D)))
            for i0 in [i for i in range(len(D)) if an(D[i][0][0]) + an(D[i][0][3]) not in son] + list(range(len(D))):
                if i0 not in kalan: continue
                zi = [i0]; kalan.discard(i0)
                while (j := bas.get(an(D[zi[-1]][0][1]) + an(D[zi[-1]][0][2]), -1)) in kalan: zi.append(j); kalan.discard(j)
                U = np.array([D[i][0][0] for i in zi] + [D[zi[-1]][0][1]]); A = np.array([D[i][0][3] for i in zi] + [D[zi[-1]][0][2]]); par = []; a = 0
                while a < len(zi):
                    b = a + 1
                    while b < len(zi) and (r := sapma(U[a:b + 2]))[0] < e and r[1] < boy and sapma(A[a:b + 2])[0] < e * 3: b += 1
                    par.append((a, b)); a = b
                N = []
                for a, b in par: n = np.cross(U[b] - U[a], A[b] - U[a]) if np.linalg.norm(np.cross(U[b] - U[a], A[b] - U[a])) > 1e-9 else np.cross(A[b] - A[a], A[a] - U[a]); N.append(n / max(np.linalg.norm(n), 1e-12) if np.dot(n, D[zi[a]][1]) >= 0 else -n / max(np.linalg.norm(n), 1e-12))
                k = len(par); halka = k > 2 and an(U[0]) + an(A[0]) == an(U[-1]) + an(A[-1]); orta = lambda i, j: N[i] if not (halka or 0 <= j < k) or np.dot(N[i], N[j % k]) < .8 else (N[i] + N[j % k]) / np.linalg.norm(N[i] + N[j % k])
                for i, (a, b) in enumerate(par): n0, n1 = orta(i, i - 1), orta(i, i + 1); yeni.append((np.array([U[a], U[b], A[b], A[a]]), np.array([n0, n1, n1, n0]), m, p))
        g.duvar = yeni

    def isin(g, o, d):
        """o noktasından d yönüne ışın: (değdiği nokta, normal)."""
        from mathutils.bvhtree import BVHTree
        if getattr(g, "_bvh_n", None) != len(g.f): g._bvh = BVHTree.FromPolygons(g.v.tolist(), g.f.tolist()); g._bvh_n = len(g.f)
        h = g._bvh.ray_cast(Vector(o), Vector(d).normalized()); return (np.array(h[0]), np.array(h[1])) if h[0] else (np.array(o, float), np.array(d, float))

    def parilti(g, matlar, disari=.004):
        """Yanan ışık için bölgenin biraz dışarı alınmış kopyası (üçgen, normal)."""
        k = np.isin(g.mat, list(matlar)); f = g.f[k]; return g.v[f] + g.n[f] * disari, g.n[f]

    def ucgenler(g, parca):
        """(köşe konumları, normaller, malzeme) listesi döner."""
        k = g.parca == parca; f = g.f[k]; o = [(g.v[f], g.n[f], g.mat[k])]; dv = [d for d in g.duvar if d[3] == parca]
        if dv: q = np.array([d[0] for d in dv]); n = np.array([d[1] for d in dv]); m = np.array([d[2] for d in dv], object); o.append((np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), np.repeat(np.concatenate([n, n])[:, None], 3, 1) if n.ndim == 2 else np.concatenate([n[:, [0, 1, 2]], n[:, [0, 2, 3]]]), np.concatenate([m, m])))
        return np.concatenate([a[0] for a in o]), np.concatenate([a[1] for a in o]), np.concatenate([a[2] for a in o])


# ------------------------------------------------------------------ renk paleti (tek doku: Arac.png)
# ad: (r, g, b, parlaklık)
RENK = dict(
    Derz=(14, 14, 16, .1), Siyah=(22, 22, 25, .35), SiyahParlak=(10, 10, 13, .85), Lastik=(30, 30, 32, .08), LastikYan=(40, 40, 42, .12), Plastik=(48, 50, 54, .3), PlastikAcik=(92, 95, 100, .3), IcKaplama=(58, 60, 66, .15), IcAcik=(168, 166, 160, .15), Tavan=(206, 204, 198, .1),
    Krom=(214, 218, 224, .92), Jant=(176, 181, 188, .75), JantKoyu=(64, 67, 72, .6), Metal=(130, 134, 140, .6), Disk=(98, 98, 102, .6), Ayna=(150, 176, 200, .95), Doseme=(66, 68, 78, .08), DosemeKoyu=(38, 39, 45, .08), DosemeMavi=(38, 82, 164, .1), Dikis=(196, 60, 44, .1),
    Sari=(246, 178, 24, .72), SariTutamac=(248, 190, 20, .55), Lacivert=(66, 60, 148, .7), Beyaz=(238, 240, 242, .72), BeyazMat=(226, 226, 222, .2), Gri=(150, 153, 158, .3), Zemin=(88, 94, 106, .2), ZeminSari=(232, 190, 50, .2),
    FarCam=(226, 234, 242, .95), FarMercek=(186, 200, 214, .97), FarIc=(112, 118, 126, .9), FarKoyu=(58, 62, 68, .9), Stop=(168, 16, 18, .85), StopKoyu=(96, 10, 14, .85), Sinyal=(240, 126, 20, .85), GeriVites=(228, 228, 226, .85), Ekran=(16, 40, 64, .9), Gosterge=(224, 236, 255, .4), Kirmizi=(196, 34, 30, .5), Turuncu=(240, 120, 24, .5), Yesil=(40, 150, 72, .5), Karton=(214, 206, 180, .1), TaksiSari=(250, 196, 24, .7), Mavi=(28, 92, 190, .7), CamOpak=(26, 32, 40, .92), Desen=(24, 24, 28, .5), Turkuaz=(60, 178, 226, .4))
IZGARA = 8  # palet dokusunun sol alt çeyreğinde 8x8 kare; gerisi çıkartmalar (cikartma.py)


def renk_uv(ad): i = list(RENK).index(ad); return ((i % IZGARA + .5) / IZGARA * .25, (i // IZGARA + .5) / IZGARA * .25)


# parca.py parçalarının kaliteye göre sadeleşen hâlleri: KAL[0] = 0 yakın, 1 uzak, 2 çok uzak
KAL = [0]
def kutu(c, s, mat, r=.008, seg=2, rot=(0, 0, 0)): P.kutu(c, s, mat, r if KAL[0] == 0 else 0, seg, rot)
def silindir(a, b, r1, mat, r2=None, r=.003, n=20): P.silindir(a, b, r1, mat, r2, r if KAL[0] == 0 else 0, n if KAL[0] == 0 else max(5, n // 2)) if KAL[0] == 0 or r1 > .03 else None
def boru(nk, r, mat, n=10, ara=5, kapali=False): P.boru(nk, r, mat, n if KAL[0] == 0 else 4, ara if KAL[0] == 0 else 1, kapali) if KAL[0] == 0 or (r if not hasattr(r, "__len__") else max(r)) > .02 else None
def torna(pr, mat, c=(0, 0, 0), n=32, rot=(0, 0, 0), s=1): P.torna(pr, mat, c, n if KAL[0] == 0 else max(8, n // 2), rot, s)
def levha(nk, kal, mat, c=(0, 0, 0), rot=(0, 0, 0), r=.003): P.levha(nk, kal, mat, c, rot, r if KAL[0] == 0 else 0)
def top(c, r, mat, n=20, rot=(0, 0, 0)): P.top(c, r, mat, n if KAL[0] == 0 else 8, rot)
yer, nokta = P.yer, P.nokta


@P.contextmanager
def ayri(T, aci=38):
    """İçinde eklenen parca.py parçaları o ana kadarkilere karışmadan T'ye gider."""
    eski, P._P = P._P, {k: [] for k in P._P}
    try: yield; T.parcalar(aci)
    finally: P._P = eski


_yer = None
def cikartma(ad, c, en, don=0, rx=0, boy=None, disk=False, eg=0):
    """Çıkartma: c merkezli, don yönüne bakan (0 = +z, 90 = +x) dokulu düz parça. disk: yuvarlak keser. Kabarıklık için c'yi yüzeyden 3-4 mm dışarı ver."""
    global _yer
    if _yer is None: import json; _yer = json.load(open(os.path.join(D, "cikartma.json")))
    u0, v0, u1, v1, o = _yer[ad]; boy = boy or en / o; import bmesh; bm = bmesh.new(); lay = bm.loops.layers.uv.new(); n = 28 if disk else 4
    pt = [(.5 * math.cos(i / n * math.tau), .5 * math.sin(i / n * math.tau)) for i in range(n)] if disk else [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]
    v = [bm.verts.new((x * en, y * boy, 0)) for x, y in pt]; f = bm.faces.new(v)
    for l, (x, y) in zip(f.loops, pt): l[lay].uv = (u1 + (u0 - u1) * (x + .5), v0 + (v1 - v0) * (y + .5))
    f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    P._ekle(bm, "@", P._mat4(c, (rx, don, eg)), uv=True, kapali=False)


def sar(t, g, ad, c, en, yon, boy=None, nx=10, ny=4, pay=.004):
    """Çıkartmayı gövdenin eğimine sarar. yon: 'sag', 'sol', 'on', 'arka'; c: (yatay, y) = yanlarda (z, y), önde/arkada (x, y)."""
    global _yer
    if _yer is None: import json; _yer = json.load(open(os.path.join(D, "cikartma.json")))
    u0, v0, u1, v1, o = _yer[ad]; boy = boy or en / o; P3, NN, UU = {}, {}, {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            a, b = i / nx - .5, j / ny - .5; h = c[0] + a * en; y = c[1] + b * boy
            o_, d_ = {"sag": ((4, y, h), (-1, 0, 0)), "sol": ((-4, y, h), (1, 0, 0)), "on": ((h, y, 9), (0, 0, -1)), "arka": ((h, y, -9), (0, 0, 1))}[yon]; q, n = g.isin(o_, d_); P3[i, j], NN[i, j] = q - np.array(d_) * pay, n; k = -a if yon in ("on", "sol") else a; UU[i, j] = (u0 + (u1 - u0) * (k + .5), v0 + (v1 - v0) * (b + .5))
    V, N, U = [], [], []
    for i in range(nx):
        for j in range(ny):
            for q in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))): V.append([P3[k] for k in q]); N.append([NN[k] for k in q]); U.append([UU[k] for k in q])
    V, N, U = np.array(V), np.array(N), np.array(U); w = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); r = (w * N.mean(1)).sum(1) < 0; V[r], N[r], U[r] = V[r][:, ::-1], N[r][:, ::-1], U[r][:, ::-1]; t.ucgen(V, N, ["@"] * len(V), U)


class Toplayici:
    """Gövde parçalarını ve parca.py nesnelerini tek mesh'te birleştirir. Palet renkleri 'Arac' malzemesine iner."""
    OZEL = ("Boya", "Cam", "Bosluk", "FarIsik", "StopIsik")
    def __init__(s, isik=None): s.v, s.n, s.uv, s.m, s.sac = [], [], [], [], []; s.isik = isik
    def ucgen(s, V, N, M, UV=None, sac=0):
        s.v.append(V.reshape(-1, 3)); s.n.append(N.reshape(-1, 3)); s.m.append(np.asarray(M, object))
        if UV is None: r = {a: renk_uv(a) if a in RENK else (.5, .5) for a in set(M)}; UV = np.repeat(np.array([r[a] for a in M])[:, None], 3, 1)
        s.uv.append(UV.reshape(-1, 2)); s.sac.append(np.repeat(np.broadcast_to(sac, len(V)), 3))
    def govde(s, g, parca="Govde", pivot=(0, 0, 0)):
        V, N, M = g.ucgenler(parca); k = M != "Bosluk"; i = np.nonzero(g.parca == parca)[0]; sac = np.full(len(M), 1); sac[:len(i)] = np.where(i < getattr(g, "dis", len(g.f)), 2, 3)   # 1 duvar, 2 dış sac, 3 iç yüz
        s.ucgen(V[k] - np.array(pivot), N[k], M[k], sac=sac[k]); return s
    def tasi(s, pivot): s.v = [v - np.array(pivot) for v in s.v]; return s
    def orta(s): v = np.concatenate(s.v); return np.round((v.min(0) + v.max(0)) / 2, 4)
    def parcalar(s, aci=38):
        """parca.py ile o ana kadar eklenen her şeyi alır."""
        if not P._P["v"]: return s
        o = P.bitir("_gecici", aci=aci); P.nesneler.pop(); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); cn = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get("vector", cn); cn = cn.reshape(-1, 3)
        t = len(me.loop_triangles); tv, tl, tm = np.empty(t * 3, int), np.empty(t * 3, int), np.empty(t, int); me.loop_triangles.foreach_get("vertices", tv); me.loop_triangles.foreach_get("loops", tl); me.loop_triangles.foreach_get("material_index", tm); uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
        un = lambda q: np.stack([-q[:, 0], q[:, 2], -q[:, 1]], 1); V = un(v)[tv].reshape(-1, 3, 3); N = un(cn)[tl].reshape(-1, 3, 3); ad = [m.name.split(".0")[0] for m in me.materials]; M = np.array([ad[i] for i in tm], object); UV = uv[tl].reshape(-1, 3, 2)
        for i, a in enumerate(M):
            if a in RENK: UV[i] = renk_uv(a)
        # Blender ekseninden dönüşte sarım yönü değişmez (iki eksen ters), yine de normale göre düzelt
        q = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); ters = (q * N.mean(1)).sum(1) < 0; V[ters] = V[ters][:, ::-1]; N[ters] = N[ters][:, ::-1]; UV[ters] = UV[ters][:, ::-1]; s.ucgen(V, N, M, UV); bpy.data.objects.remove(o); return s
    @staticmethod
    def _bol(me, bol, cam, boya):
        """Gövde sacında bol'dan uzun kenarları ortadan böler. Karar yalnız uzunluğa bağlı: üst üste gelen kenarlar (malzeme ve parça sınırı) aynı yerden bölünür."""
        al = lambda k, ad, n, tip: (lambda b: (k.foreach_get(ad, b), b.reshape(-1, n) if n > 1 else b)[1])(np.empty(len(k) * n, tip)); f = al(me.loops, "vertex_index", 1, np.int64).reshape(-1, 3); m = al(me.polygons, "material_index", 1, np.int64); uv = np.empty((len(me.vertices), 2)); uv[f.ravel()] = al(me.uv_layers["UV"].data, "uv", 2, float); X = np.column_stack([al(me.vertices, "co", 3, float), al(me.attributes["nrm"].data, "vector", 3, float), uv]); sac = al(me.attributes["sac"].data, "value", 1, np.int32)
        tam = np.zeros(len(X), bool); tam[f[m == boya].ravel()] = True   # boyalı yüz tam bölünür, ötekilerin yalnız kenarı
        for _ in range(8):
            nv = len(X); e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); b, ters = np.unique(e[:, 0] * nv + e[:, 1], return_inverse=True); ters = ters.ravel(); a, b = b // nv, b % nv; sacli = np.zeros(len(a), bool); sacli[ters[np.tile(m != cam, 3)]] = True; tek = np.bincount(ters) == 1; k = np.nonzero(sacli & (sac[a] > 0) & ((sac[a] == 2) & tam[a] | tek) & (np.linalg.norm(X[a, :3] - X[b, :3], axis=1) > bol))[0]
            if not len(k): break
            no = np.full(len(a), -1); no[k] = nv + np.arange(len(k)); M = no[ters].reshape(3, -1).T; X = np.concatenate([X, (X[a[k]] + X[b[k]]) / 2]); sac = np.concatenate([sac, sac[a[k]]]); tam = np.concatenate([tam, tam[a[k]]]); F, S = [], []
            for t in np.nonzero((M >= 0).any(1))[0]:
                q, w = f[t], M[t]; n = (w >= 0).sum(); r = 0 if n == 3 else int(np.nonzero(w >= 0)[0][0]) if n == 1 else (int(np.nonzero(w < 0)[0][0]) + 1) % 3; i, j, l = (q[(r + o) % 3] for o in range(3)); x, y, z = (w[(r + o) % 3] for o in range(3))
                if n == 3: y3 = [(i, x, z), (x, j, y), (z, y, l), (x, y, z)]
                elif n == 1: y3 = [(i, x, l), (x, j, l)]
                else: y3 = [(x, j, y)] + ([(i, x, y), (i, y, l)] if np.linalg.norm(X[i, :3] - X[y, :3]) < np.linalg.norm(X[x, :3] - X[l, :3]) else [(i, x, l), (x, y, l)])
                F += y3; S += [t] * len(y3)
            kal = (M < 0).all(1); f = np.concatenate([f[kal], np.array(F)]); m = np.concatenate([m[kal], m[S]])
        me.clear_geometry(); me.from_pydata(X[:, :3].tolist(), [], f.tolist()); me.polygons.foreach_set("material_index", m); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); (me.uv_layers.get("UV") or me.uv_layers.new(name="UV")).data.foreach_set("uv", X[f.ravel(), 6:].ravel()); me.attributes.new("nrm", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", X[:, 3:6].ravel())

    def bitir(s, ad, opak=False, sade=.9, bol=None):
        """Blender nesnesi yapar. opak: cam da palete iner (uzak model). bol: gövde sacında en uzun kenar (m), ezilebilsin diye."""
        V, N, UV, M = np.concatenate(s.v), np.concatenate(s.n), np.concatenate(s.uv), np.concatenate(s.m)
        if s.isik: M[:] = s.isik
        if opak: k = M == "Cam"; UV = UV.copy(); UV[np.repeat(k, 3)] = renk_uv("CamOpak"); M = np.where(k, "CamOpak", M)
        M = np.array([a if a in s.OZEL else "Arac" for a in M], object)
        key = np.column_stack([np.round(V / 2e-5), np.round(N * 60), np.round(UV * 4096)]).astype(np.int64); _, ilk, ters = np.unique(key, axis=0, return_index=True, return_inverse=True); f = ters.ravel().reshape(-1, 3); iyi = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, M = f[iyi], M[iyi]; vv, nn, uu = V[ilk], N[ilk], UV[ilk]
        me = bpy.data.meshes.new(ad); me.from_pydata(np.stack([-vv[:, 0], -vv[:, 2], vv[:, 1]], 1).tolist(), [], f[:, ::-1].tolist()); adlar = [a for a in ("Boya", "Arac", "Cam", "FarIsik", "StopIsik") if a in set(M)]
        for a in adlar: me.materials.append(bpy.data.materials.get(a) or bpy.data.materials.new(a))
        me.polygons.foreach_set("material_index", [adlar.index(a) for a in M]); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); uvl = me.uv_layers.new(name="UV").data; lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); uvl.foreach_set("uv", uu[lv].ravel()); nb = np.stack([-nn[:, 0], -nn[:, 2], nn[:, 1]], 1); at = me.attributes.new("nrm", "FLOAT_VECTOR", "POINT"); at.data.foreach_set("vector", nb.ravel())
        if bol: me.attributes.new("sac", "INT", "POINT").data.foreach_set("value", np.concatenate(s.sac)[ilk])
        if sade:   # aynı renkteki düz üçgenleri birleştir
            import bmesh; bm = bmesh.new(); bm.from_mesh(me)
            if bol: sl = bm.verts.layers.int["sac"]; iv = [v for v in bm.verts if v[sl] == 3]; bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2.2), use_dissolve_boundaries=False, verts=iv, edges=[e for e in bm.edges if e.verts[0][sl] == 3 == e.verts[1][sl]], delimit={"MATERIAL"})
            bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(sade), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"}); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
            bm.to_mesh(me); bm.free()
        if bol: s._bol(me, bol, *(adlar.index(k) if k in adlar else -1 for k in ("Cam", "Boya")))
        nv_ = len(me.vertices); nb = np.empty(nv_ * 3); me.attributes["nrm"].data.foreach_get("vector", nb); nb = nb.reshape(-1, 3); lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); [me.attributes.remove(me.attributes[k]) for k in ("nrm", "sac") if k in me.attributes]; me.normals_split_custom_set(nb[lv].tolist()); me.update()
        o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); P.nesneler.append(o); print("MODEL", ad, len(f), "->", len(me.polygons), {a: int((M == a).sum()) for a in adlar}); return o
