"""Kan dokusu (özgün, prosedürel): üst sıra 4 yer lekesi, alt sıra 4 damla. python ArtSource/silahlar/kan.py"""
import os
import numpy as np
from PIL import Image, ImageFilter
S, C = 2, 256
r = np.random.default_rng(41)
def gurultu(n, olcek):
    a = Image.fromarray((r.random((olcek, olcek)) * 255).astype('uint8')).resize((n, n), Image.BICUBIC); return np.asarray(a, np.float32) / 255
def alan(n):
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; return x, y
def leke(n):
    x, y = alan(n); w = .16; x0, y0 = x + (gurultu(n, 6) - .5) * w + (gurultu(n, 14) - .5) * .07, y + (gurultu(n, 6) - .5) * w + (gurultu(n, 14) - .5) * .07
    f = np.exp(-(np.hypot(x0, y0) / r.uniform(.24, .33)) ** 2) * 1.25; ana = r.random() * 2 * np.pi
    for _ in range(int(r.integers(9, 15))):        # birleşen yan göller, bir yöne daha çok savrulur
        a = ana + r.normal(0, 1.1); q = abs(r.normal(.26, .14)); s = r.uniform(.05, .13); f = f + np.exp(-(np.hypot(x0 - np.cos(a) * q, y0 - np.sin(a) * q) / s) ** 2) * r.uniform(.5, .95)
    for _ in range(int(r.integers(45, 80))):       # sıçrayan damlalar: uzaklaştıkça küçük ve uzun
        a = ana + r.normal(0, 1.25); q = r.uniform(.3, .92); s = r.uniform(.006, .030) * (1.2 - q); cx, cy = np.cos(a) * q, np.sin(a) * q
        u, v = (x - cx) * np.cos(a) + (y - cy) * np.sin(a), -(x - cx) * np.sin(a) + (y - cy) * np.cos(a); f = np.maximum(f, 1.3 * np.exp(-((u / (s * r.uniform(1.2, 3.4))) ** 2 + (v / s) ** 2)))
    a = np.clip((f - .50) * 9, 0, 1) * np.clip((1 - np.hypot(x, y)) * 14, 0, 1); ic = np.clip((f - .5) * 1.1, 0, 1); g = gurultu(n, 40)
    return np.stack([.055 + .13 * (1 - ic) + .035 * g, .0025 + .006 * (1 - ic), .003 + .005 * (1 - ic)], -1), a * (.80 + .18 * ic)
def damla(n):
    x, y = alan(n); g = gurultu(n, 7) * .6 + gurultu(n, 16) * .4; f = np.zeros((n, n), np.float32)
    for _ in range(int(r.integers(1, 4))):
        cx, cy, s = r.uniform(-.28, .28), r.uniform(-.3, .3), r.uniform(.28, .5); f = np.maximum(f, np.clip((s * (.7 + .6 * g) - np.hypot((x - cx) * 1.5, y - cy)) * 9, 0, 1))
    isik = np.clip(1 - np.hypot(x + .18, y + .22) * 1.6, 0, 1) ** 3; return np.stack([.17 + .35 * isik, .005 + .10 * isik, .005 + .09 * isik], -1), f
im = np.zeros((2 * C * S, 4 * C * S, 4), np.float32)
for i in range(4):
    for j, u in enumerate((leke, damla)):
        c, a = u(C * S); im[j * C * S:(j + 1) * C * S, i * C * S:(i + 1) * C * S] = np.dstack([c, a])
o = Image.fromarray((np.clip(im, 0, 1) ** np.array([1 / 2.2] * 3 + [1]) * 255).astype('uint8'), 'RGBA').resize((4 * C, 2 * C), Image.LANCZOS)
y = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'KAOS', 'Features', 'Silahlar', 'Resources', 'KaosKatana', 'KanDokusu.png'); o.save(y)
b = Image.new('RGB', o.size, (150, 145, 135)); b.paste(o, (0, 0), o); b.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Logs', 'Kareler', '_kan.png')); print(o.size)
