"""Ortak görünümün döşenebilir dokuları. python ArtSource/gorsel/gurultu.py  (dış kaynak yok, hepsi hesap)
Bulut.png    R bulut kümesi, G ayrıntı, B tül bulut (saç gibi), A büyük kapalı/açık bölge
Gurultu.png  R yumuşak leke, G çatlak ağı, B damla/yağ lekesi, A ince pütür"""
import numpy as np
from PIL import Image
N = 1024; O = 'Assets/KAOS/Features/Gorunum/Resources/KaosGorunum/'
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
def perlin(f, seed, fy=None):
    fy = fy or f; r = np.random.default_rng(seed); a = r.random((fy, f)) * 2 * np.pi; gx, gy = np.cos(a), np.sin(a); x, y = xx * f, yy * fy; i, j = x.astype(int), y.astype(int); u, v = x - i, y - j
    d = lambda p, q: gx[(j + q) % fy, (i + p) % f] * (u - p) + gy[(j + q) % fy, (i + p) % f] * (v - q)
    s = lambda t: t * t * t * (t * (t * 6 - 15) + 10); U, V = s(u), s(v); return (d(0, 0) * (1 - U) + d(1, 0) * U) * (1 - V) + (d(0, 1) * (1 - U) + d(1, 1) * U) * V
def fbm(f, n, seed, k=.5, fy=None): return sum(perlin(f * 2 ** o, seed + o, (fy or f) * 2 ** o) * k ** o for o in range(n))
def worley(f, seed, ikinci=False):
    r = np.random.default_rng(seed); px, py = r.random((f, f)), r.random((f, f)); x, y = xx * f, yy * f; i, j = x.astype(int), y.astype(int); d1 = np.full((N, N), 9., np.float32); d2 = d1.copy()
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            q, w = (i + a) % f, (j + b) % f; d = np.hypot(i + a + px[w, q] - x, j + b + py[w, q] - y).astype(np.float32); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return (d1, d2) if ikinci else d1
def nrm(a, lo=1, hi=99): p, q = np.percentile(a, (lo, hi)); return np.clip((a - p) / (q - p), 0, 1)
def egri(d, bx, by): return d[((yy + by) * N).astype(int) % N, ((xx + bx) * N).astype(int) % N]
puf = lambda f, s: 1 - np.clip(worley(f, s) * 1.15, 0, 1)
kume = nrm(fbm(4, 5, 1, .52)); kabar = nrm(puf(9, 20) * .55 + puf(18, 21) * .3 + puf(36, 22) * .15); R = nrm(kume * .68 + kabar * .32 * (0.4 + kume))
G = nrm(puf(14, 30) * .5 + puf(28, 31) * .3 + puf(56, 32) * .2 + fbm(16, 4, 33) * .15)
B = nrm(egri(fbm(3, 6, 40, .62, 14), fbm(3, 3, 41) * .06, fbm(3, 3, 42) * .05)) ** 1.5
A = nrm(fbm(2, 3, 50))
Image.fromarray((np.stack([R, G, B, A], -1) * 255).astype(np.uint8)).save(O + 'Bulut.png')
r = nrm(fbm(4, 7, 60, .55))
bx, by = fbm(6, 4, 70) * .035, fbm(6, 4, 71) * .035; d1, d2 = worley(7, 72, True); e1, e2 = worley(19, 73, True)
cat = np.maximum(1 - np.clip(egri(d2 - d1, bx, by) / .035, 0, 1), .7 * (1 - np.clip(egri(e2 - e1, bx, by) / .05, 0, 1)) * (nrm(fbm(5, 3, 74)) > .55)); cat *= .35 + .65 * nrm(fbm(9, 4, 75))
yag = np.clip(1 - egri(worley(11, 80), bx * .6, by * .6) * 2.6, 0, 1) * (nrm(fbm(7, 2, 81)) > .5); yag = np.maximum(nrm(yag, 0, 100) ** .8, .5 * nrm(np.clip(fbm(10, 5, 82) - .22, 0, 1), 0, 99.5))
rnd = np.random.default_rng(90).random((N, N)).astype(np.float32); ince = nrm(fbm(64, 3, 91, .7) + (rnd - .5) * .5)
Image.fromarray((np.stack([r, cat, yag, ince], -1) * 255).astype(np.uint8)).save(O + 'Gurultu.png')
