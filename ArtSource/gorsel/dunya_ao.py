"""Dunya.png: R yerdeki göğün açıklığı, G en üst yapının yüksekliği / 64 m, B ağaç örtüsü. Girdi: Logs/dunya.raw (dunya.cs), Logs/agaclar.csv (agaclar.cs)"""
import numpy as np, sys
from PIL import Image
H = np.fromfile('Logs/dunya.raw', np.float32); n = int(len(H) ** .5); H = np.clip(H.reshape(n, n), 0, 64); m = 2000 / n
q = np.abs((np.arange(n) + .5) * m - 1000); qx, qy = np.meshgrid(q, q); H[np.hypot(np.maximum(qx - 700, 0), np.maximum(qy - 700, 0)) > 262] = 0   # sınır dağları yapı sayılmaz
AG = ('biber', 'cam', 'ficus', 'palmiye', 'hurma', 'servi', 'zeytin', 'okaliptus', 'kazuarina', 'topficus', 'dut', 'cali', 'begonvil', 'topiari')
T = np.zeros((n, n), np.float32); O = np.zeros((n, n), np.float32)
for l in open('Logs/agaclar.csv', encoding='utf-8'):
    ad, x, z, r, h = l.split(';')
    if ad.split('_')[0] not in AG: continue
    x, z, r, h = (float(x) + 1000) / m, (float(z) + 1000) / m, float(r) / m, float(h); a = int(r + 2); i, j = int(x), int(z)
    if not (a < i < n - a - 1 and a < j < n - a - 1): continue
    yy, xx = np.mgrid[j - a:j + a + 1, i - a:i + a + 1]; d = np.hypot(xx + .5 - x, yy + .5 - z) / max(r, .6); k = np.clip(1.15 - d, 0, 1) ** .7
    s = np.s_[j - a:j + a + 1, i - a:i + a + 1]; O[s] = 1 - (1 - O[s]) * (1 - .8 * k * min(1, h / 3)); T[s] = np.maximum(T[s], h * k)
def bul(a, s):   # hızlı yaklaşık bulanıklaştırma
    r = max(1, int(s)); 
    for _ in range(3):
        for e in (0, 1):
            p = np.pad(a, [(r + 1, r) if q == e else (0, 0) for q in (0, 1)], 'edge'); c = np.cumsum(p, e, dtype=np.float64); a = ((np.take(c, range(2 * r + 1, c.shape[e]), e) - np.take(c, range(0, c.shape[e] - 2 * r - 1), e)) / (2 * r + 1)).astype(np.float32)
    return a
# Ufuk: 16 yönde binanın kapattığı açı. Ağaç yarı saydamdır, ayrı katılır.
Hb = np.where(O > .15, np.minimum(H, np.where(H > 3.2, H, 0)), H); gok = np.zeros((n, n), np.float32); yon = 16
for q in range(yon):
    a = 2 * np.pi * q / yon; t = np.zeros((n, n), np.float32)
    for u in (1.2, 2.4, 4, 6.5, 10, 16, 26):
        i, j = int(round(np.cos(a) * u / m)), int(round(np.sin(a) * u / m)); t = np.maximum(t, np.roll(Hb, (-j, -i), (0, 1)) / u)
    gok += 1 - t / np.sqrt(1 + t * t)
gok /= yon; gok = np.where(H > 2.5, np.maximum(gok, bul(gok, 2)), gok)
R = np.clip(gok * (1 - .62 * bul(O, 1.5)) * (1 - .25 * bul(O, 6)), 0, 1); R = bul(R, 1)
Image.fromarray((np.stack([R, bul(H, 1) / 64, O, np.ones_like(R)], -1) * 255).clip(0, 255).astype(np.uint8)[::-1]).save('Assets/KAOS/Features/Gorunum/Resources/KaosGorunum/Dunya.png')
Image.fromarray((np.concatenate([R, O], 1)[::-1] * 255).astype(np.uint8)).resize((1600, 800)).save('Logs/Kareler/dunya.jpg'); print('aciklik ort', R.mean(), 'en az', R.min())
