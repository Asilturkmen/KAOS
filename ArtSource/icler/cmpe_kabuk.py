"""Kampüsteki CMPE kabuğunu içi gezilebilir hâle getirir: iç mekâna bakan gizli yüzler atılır, kapı delikleri açılır.
kampus_kit.uret, bina bittiğinde ayikla(K) çağırır (bolge_muhendislik.K.SONRA). Pencerelerin yeri cmpe_pencere.json'a yazılır, iç duvarlar oradan delinir (cmpe.py).
Asil'in ArtSource/fakulte/dis_kabuk.py betiğinden, yeni plan için (cmpe_plan.py)."""
import json, math, os
import numpy as np
import cmpe_plan as F

D = os.path.dirname(os.path.abspath(__file__))
_a = math.radians(F.YER[2]); _R = np.array([[math.cos(_a), math.sin(_a)], [-math.sin(_a), math.cos(_a)]]); _T = np.array(F.YER[:2])
KUSAK = [(-1.0, 3.3, 0), (3.3, 7.05, 1), (7.05, 10.9, 2)]


def yerel(p): return (np.asarray(p)[..., :2] - _T) @ _R.T
def dunya(p): return np.asarray(p) @ _R + _T


def _icinde(P, Q):
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(Q, Q[1:] + Q[:1]):
        k = (y0 > y) != (y1 > y); r ^= k & (x < (x1 - x0) * (y - y0) / ((y1 - y0) if y1 != y0 else 1e-12) + x0)
    return r


def _buyut(Q, d):
    n = len(Q); r = []; s = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) > 0 else -1
    for i in range(n):
        p, q, t = (np.array(Q[(i + k) % n], float) for k in (-1, 0, 1)); a = (q - p) / np.linalg.norm(q - p); b = (t - q) / np.linalg.norm(t - q); na, nb = np.array([a[1], -a[0]]) * s, np.array([b[1], -b[0]]) * s
        r.append(tuple(q + (na + nb) * d / max(1 + na @ nb, .3)))
    return r


BOLGE = [[_buyut(q, .13) for q in F.bolgeler(k)] for k in range(3)]
YATAY = [_buyut(q, .13) for q in F.bolgeler(0, False)]   # ahşap girişin üstündeki saçak altı kesilmez
KUTU = [[(*np.min(q, 0), *np.max(q, 0)) for q in b] for b in BOLGE]
def sacakta(P): r = np.zeros(len(P), bool); [np.logical_or(r, _icinde(P, q), out=r) for q in YATAY]; return r
def icerde(P, k):
    (x0, y0), (x1, y1) = P.min(0), P.max(0); r = np.zeros(len(P), bool)
    for q, (a, b, c, e) in zip(BOLGE[k], KUTU[k]):
        if a <= x1 and c >= x0 and b <= y1 and e >= y0: r |= _icinde(P, q)
    return r


def _kapilar():
    """(orta nokta, dışarının yönü, yarı en, üst kot)"""
    for q in F.DIS: a = math.radians(q["yon"]); yield np.array(q["c"], float), np.array([math.cos(a), math.sin(a)]), q["en"] / 2, F.KOT[0] + q["boy"]
    a = math.radians(45); yield np.array((37.1, 37.5)), np.array([math.cos(a), math.sin(a)]), 3.05, F.KOT[0] + F.RUZGAR["boy"]


def _dikey(p, uv, n3):
    """Dikey yüz: kalan parçaları (köşeler, uv) olarak verir; değişmediyse None."""
    q = yerel(p); z = p[:, 2]; n = n3[:2] @ _R.T; n /= np.linalg.norm(n); d = np.array([-n[1], n[0]]); s = q @ d; o = float((q @ n).mean()); s0, s1, z0, z1 = s.min(), s.max(), z.min(), z.max()
    if s1 - s0 < 1e-3 or z1 - z0 < 1e-3: return None
    kose = len(p) == 4 and all(min(abs(a - s0), abs(a - s1)) < 1e-3 and min(abs(b - z0), abs(b - z1)) < 1e-3 for a, b in zip(s, z))
    if not kose:   # dikdörtgen değilse bütün olarak bak
        m = (n * (o + .06) + d * s.mean())[None]; k = next((k for a, b, k in KUSAK if a <= z.mean() < b), None); return [] if k is not None and icerde(m, k)[0] else None
    m = max(2, int((s1 - s0) / .04) + 1); t = np.linspace(s0, s1, m + 1); orta = (t[1:] + t[:-1]) / 2; zk = sorted({z0, z1} | {v for a, b, _ in KUSAK for v in (a, b) if z0 < v < z1} | {v for c, nd, w, ust in _kapilar() if abs(nd @ n) > .95 and abs(c @ n - o) < .5 for v in (ust,) if z0 < v < z1})
    izg = np.zeros((len(zk) - 1, m), bool); nok = n[None] * (o + .06) + d[None] * orta[:, None]
    for i, (a, b) in enumerate(zip(zk, zk[1:])):
        zz = (a + b) / 2; k = next((k for u, v, k in KUSAK if u <= zz < v), None)
        if k is not None: izg[i] |= icerde(nok, k)
        for c, nd, w, ust in _kapilar():
            if abs(nd @ n) > .95 and abs(c @ n - o) < .5 and zz < ust: izg[i] |= np.abs(orta - c @ d) < w
    if not izg.any(): return None
    A = np.column_stack([s, z, np.ones(4)]); U = np.linalg.lstsq(A, np.asarray(uv, float), rcond=None)[0] if uv else None; r = []; i = 0
    while i < len(izg):
        j = i
        while j + 1 < len(izg) and (izg[j + 1] == izg[i]).all(): j += 1
        bos = ~izg[i]; e = np.flatnonzero(np.diff(np.concatenate([[0], bos.astype(int), [0]])))
        for a, b in zip(e[::2], e[1::2]):
            if t[b] - t[a] < .03: continue
            k = [(t[a], zk[i]), (t[b], zk[i]), (t[b], zk[j + 1]), (t[a], zk[j + 1])]; P = [(*dunya(n * o + d * x), y) for x, y in k]; r.append((P, [tuple(np.array([x, y, 1.0]) @ U) for x, y in k] if uv else None))
        i = j + 1
    return r


def _yatay(p, uv):
    r = []; yig = [(p[[0, i, i + 1]], [uv[0], uv[i], uv[i + 1]] if uv else None) for i in range(1, len(p) - 1)]; degisti = False
    while yig:
        t, u = yig.pop(); w = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3, [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]]) * .98 + .02 / 3; k = sacakta(yerel(w @ t))
        if k.all(): degisti = True; continue
        L = [np.linalg.norm(t[i] - t[(i + 1) % 3]) for i in range(3)]
        if max(L) < .5 or not k.any() and max(L) < 3: (r.append((list(map(tuple, t)), u)) if not k[6] else None); degisti |= bool(k[6]); continue
        i = int(np.argmax(L)); a, b, c = i, (i + 1) % 3, (i + 2) % 3; m = (t[a] + t[b]) / 2; um = tuple((np.array(u[a]) + np.array(u[b])) / 2) if u else None
        yig += [(np.array([t[a], m, t[c]]), [u[a], um, u[c]] if u else None), (np.array([m, t[b], t[c]]), [um, u[b], u[c]] if u else None)]
    return r if degisti else None


def ayikla(K):
    import kampus_renk as R
    say = {}
    for ad in ("L0", "C"):
        M = K._S[ad]; f, m, uv, ren = M.f, M.m, M.uv, M.k; M.f, M.m, M.uv, M.k = [], [], [], []; n0 = len(f); at = 0
        for y, mat, u, k in zip(f, m, uv, ren):
            p = np.array([M.v[i] for i in y], float); n = np.cross(p[1] - p[0], p[2] - p[0]); L = np.linalg.norm(n); r = None
            if L > 1e-9:
                n /= L
                if abs(n[2]) < .1 and p[:, 2].min() < 10.9: r = _dikey(p, u, n)
                elif abs(n[2]) > .9 and 2.4 < p[:, 2].mean() < 3.9 and (ad == "C" or n[2] < 0): r = _yatay(p, u) if L > .3 else ([] if sacakta(yerel(p.mean(0))[None])[0] else None)   # ince çıta: ortasına bakmak yeter
            if r is None: M.f.append(y); M.m.append(mat); M.uv.append(u); M.k.append(k); continue
            at += 1
            for P, U in r: M.yuz(P, mat, U, k)
        say[ad] = (n0, at, len(M.f))
    # pencereler: dış yüzdeki cam dörtgenleri, binanın kendi ekseninde
    P = []
    for y, mat, u in zip(K._S["L0"].f, K._S["L0"].m, K._S["L0"].uv):
        if mat != "Pencere": continue
        p = np.array([K._S["L0"].v[i] for i in y]); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); c = np.mean(u, 0); tip = R.PENCERE[int((1 - c[1]) * 4) * 4 + int(c[0] * 4)]
        q = yerel(p); i = np.argsort(p[:, 2]); a, b = q[i[0]], q[i[1]]; P.append(dict(a=[round(float(v), 3) for v in a], b=[round(float(v), 3) for v in b], z=[round(float(p[:, 2].min()), 3), round(float(p[:, 2].max()), 3)], n=[round(float(v), 4) for v in n[:2] @ _R.T], tip=tip))
    json.dump(P, open(os.path.join(D, "cmpe_pencere.json"), "w"), indent=0); print("  ic mekan icin ayiklandi", say, "pencere", len(P))
