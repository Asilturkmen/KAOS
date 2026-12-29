"""Bulut3B.png: 64x64x64 döşenen kabarcık gürültüsü, 8x8 sayfa (Unity bunu Texture3D olarak alır). R iri kabarcık, G ince kabarcık."""
import numpy as np
from PIL import Image
N = 64; g = (np.arange(N, dtype=np.float32) + .5) / N; z, y, x = np.meshgrid(g, g, g, indexing='ij')
def w(f, s):
    r = np.random.default_rng(s).random((f, f, f, 3)).astype(np.float32); p = np.stack([x, y, z], -1) * f; i = p.astype(int); d = np.full(x.shape, 9., np.float32)
    for a in np.ndindex(3, 3, 3):
        o = np.array(a) - 1; q = (i + o) % f; d = np.minimum(d, np.linalg.norm(i + o + r[q[..., 2], q[..., 1], q[..., 0]] - p, axis=-1).astype(np.float32))
    return 1 - np.clip(d, 0, 1)
n = lambda a: np.clip((a - np.percentile(a, 1)) / (np.percentile(a, 99) - np.percentile(a, 1)), 0, 1)
R = n(w(4, 1) * .58 + w(8, 2) * .29 + w(16, 3) * .13); G = n(w(8, 4) * .5 + w(16, 5) * .32 + w(32, 6) * .18)
s = np.zeros((512, 512, 3), np.uint8)
for k in range(64): b = np.s_[(k // 8) * 64:(k // 8 + 1) * 64, (k % 8) * 64:(k % 8 + 1) * 64]; s[b + (0,)] = R[k] * 255; s[b + (1,)] = G[k] * 255
Image.fromarray(s).save('Assets/KAOS/Features/Gorunum/Resources/KaosGorunum/Bulut3B.png')
