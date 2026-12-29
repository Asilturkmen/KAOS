"""KursunIzi.png: 4x2 göz, her göz 256: üst sıra metal, cam çatlağı, beton, toprak; alt sıra ahşap, yanık yer izi, metal 2, cam 2. RGB renk, A örtü."""
import numpy as np
from PIL import Image
S = 256; g = (np.arange(S) + .5) / S * 2 - 1; X, Y = np.meshgrid(g, g); R = np.hypot(X, Y); T = np.arctan2(Y, X)
def n1(a, f, s, k=5):
    r = np.random.default_rng(s); v = 0
    for i in range(k): v = v + np.sin(a * (f + i * 3 + r.integers(0, 3)) + r.random() * 6.28) / (i + 1.3)
    return v
def goz(c, a): return np.dstack([np.clip(c, 0, 1) * 1.0, np.clip(a, 0, 1)])
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def metal(s):
    k = 1 + .10 * n1(T, 3, s); r = R / k; cu = 1 - ss(.15, .19, r); hal = ss(.15, .2, r) * (1 - ss(.30, .40 + .05 * n1(T, 5, s + 1), r)); is_ = (1 - ss(.35, .75, r)) * .35; c = np.full((S, S, 3), .10); c = c * (1 - hal[..., None]) + np.array([.62, .63, .66]) * hal[..., None] * (.75 + .35 * np.sin(T * 2 + 1))[..., None]; c = np.where(cu[..., None] > .5, .015, c); return goz(c, np.maximum(np.maximum(cu, hal), is_))
def cam(s):
    r = np.random.default_rng(s); a = np.zeros((S, S)); 
    for t in np.sort(r.random(15) * 6.283):
        L = r.uniform(.45, .98); w = (T - t - .10 * np.sin(R * 9 + t * 5) + np.pi) % (2 * np.pi) - np.pi; a = np.maximum(a, (np.abs(w) * R < .008 + .006 * (1 - R)) * (R < L) * (1 - R * .6))
    for q in (.22, .38, .60): a = np.maximum(a, (np.abs(R - q * (1 + .06 * n1(T, 4, s + int(q * 100)))) < .008) * (n1(T, 2, s + 9) > -.4 + q) * .8)
    m = 1 - ss(.10, .17, R * (1 + .15 * n1(T, 7, s))); delik = R < .055; c = np.full((S, S, 3), .92); c = np.where(delik[..., None], .02, c); return goz(c, np.maximum(a * .9, np.maximum(m * .75, delik)))
def beton(s, ic, dis, son=.62):
    k = 1 + .16 * n1(T, 3, s); r = R / k; oy = 1 - ss(.26, .34, r); cu = 1 - ss(.07, .13, r); toz = (1 - ss(.35, son + .3, r)) * .38; d = np.random.default_rng(s).random((S, S, 1)); c = np.array(dis) * np.ones((S, S, 3)); c = c * (1 - oy[..., None]) + np.array(ic) * (.72 + .5 * d) * oy[..., None] * (.75 + .3 * np.clip(Y + .5, 0, 1))[..., None]; c = c * (1 - cu[..., None] * .82); return goz(c, np.maximum(oy, toz))
def ahsap(s):
    k = 1 + .2 * n1(T, 4, s); r = np.hypot(X * 1.25, Y * .55) / k; o = 1 - ss(.20, .30, r); cu = 1 - ss(.09, .14, R); c = np.ones((S, S, 3)) * np.array([.74, .56, .36]) * (.7 + .4 * np.sin(X * 60))[..., None]; c = c * (1 - cu[..., None] * .9); return goz(c, np.maximum(o, cu))
def yanik(s):
    y = 1 - ss(.35, .98, R * (1 + .10 * n1(T, 5, s))); d = np.random.default_rng(s).random((S, S)); return goz(np.full((S, S, 3), .025), y * (.72 + .28 * d) * (1 - ss(.62, .97, R)))
A = [[metal(1), cam(2), beton(3, (.55, .53, .50), (.72, .70, .66)), beton(4, (.20, .14, .09), (.30, .22, .15), .8)], [ahsap(5), yanik(6), metal(7), cam(8)]]
Image.fromarray((np.vstack([np.hstack(r) for r in A]) * 255).astype(np.uint8), 'RGBA').save('Assets/KAOS/Features/Gorunum/Resources/KaosGorunum/KursunIzi.png')
