"""aktar.py'nin pişirdiği ham haritaları Unity'nin okuduğu dokulara çevirir. Çalıştır: python ArtSource/f1/doku.py <Textures klasörü> <KuzgunK01/Dokular klasörü>"""
import sys, os, glob, numpy as np
from PIL import Image
D, K = sys.argv[1], sys.argv[2]; yaz = lambda ad, d: Image.fromarray(d).save(os.path.join(D, ad), optimize=True)
g = lambda ad: np.asarray(Image.open(os.path.join(D, ad)).convert("L"))
if os.path.exists(os.path.join(D, "_renk.png")):
    yaz("F1_Kaplama.png", np.asarray(Image.open(os.path.join(D, "_renk.png")).convert("RGB")))
    m, p = (g("_metal.png") * .6).astype("u1"), 255 - g("_puruz.png"); yaz("F1_Kaplama_Metal.png", np.dstack([m, g("_ao.png"), m, p]))   # oyunun ışığında tam metal boya fazla koyu kalıyor, bu yüzden 0.6. R metal, G ortam gölgesi, A parlaklık
pal = (np.load(os.path.join(D, "_palet.npy"))[:, ::-1] * 255 + .5).astype("u1")
yaz("F1_Palet.png", pal[0][..., :3]); yaz("F1_Palet_Metal.png", pal[1]); yaz("F1_Palet_Vernik.png", pal[2][..., :3])
Image.open(os.path.join(K, "Karbon_Renk.png")).convert("RGB").resize((512, 512), Image.LANCZOS).save(os.path.join(D, "F1_Karbon.png"), optimize=True)
h = np.asarray(Image.open(os.path.join(K, "Karbon_Yukseklik.png")).convert("L").resize((512, 512), Image.LANCZOS)).astype("f") / 255
dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.6; dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * 1.6; n = np.dstack([-dx, -dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
yaz("F1_Karbon_Normal.png", ((n * .5 + .5) * 255 + .5).astype("u1"))
for y in glob.glob(os.path.join(D, "_*")): os.remove(y)
print({os.path.basename(y): os.path.getsize(y) // 1024 for y in glob.glob(os.path.join(D, "F1_*.png"))})
