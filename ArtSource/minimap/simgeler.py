"""Minimap simgeleri ve araç efekt dokuları. Çalıştır: python ArtSource/minimap/simgeler.py Minimap/Textures Araclar/Textures"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
mm, ar = sys.argv[1:3]; B = 512
def yeni(): im = Image.new("RGBA", (B, B), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def kaydet(im, ad): im.resize((64, 64), Image.LANCZOS).save(f"{mm}/{ad}.png")
def rozet(renk): im, d = yeni(); d.ellipse([16, 16, 496, 496], fill=(22, 26, 32, 255)); d.ellipse([46, 46, 466, 466], fill=renk); return im, d
W = (255, 255, 255, 255)
im, d = yeni(); d.polygon([(256, 20), (452, 470), (256, 372), (60, 470)], fill=(18, 22, 28, 255)); d.polygon([(256, 84), (402, 424), (256, 344), (110, 424)], fill=(255, 214, 66, 255)); im.save(f"{mm}/_ok.png"); im.resize((128, 128), Image.LANCZOS).save(f"{mm}/Ok.png"); import os; os.remove(f"{mm}/_ok.png")
im, d = yeni(); d.ellipse([60, 60, 452, 452], fill=(18, 22, 28, 255)); d.ellipse([112, 112, 400, 400], fill=W); kaydet(im, "S_Nokta")
im, d = rozet((236, 168, 28, 255)); d.rounded_rectangle([140, 120, 372, 372], 34, fill=W); d.rectangle([168, 160, 344, 256], fill=(60, 52, 130, 255)); [d.ellipse([x, 300, x + 40, 340], fill=(236, 168, 28, 255)) for x in (164, 308)]; [d.rectangle([x, 366, x + 44, 408], fill=W) for x in (160, 308)]; kaydet(im, "S_Otobus")
im, d = rozet((150, 88, 50, 255)); d.rounded_rectangle([136, 196, 320, 372], 40, fill=W); d.arc([286, 214, 396, 322], -100, 100, fill=W, width=30); [d.line([(x, 168), (x + 14, 138), (x, 108)], fill=W, width=18) for x in (176, 236, 290)]; kaydet(im, "S_Kahve")
im, d = rozet((52, 140, 84, 255)); d.rectangle([168, 110, 196, 410], fill=W); d.polygon([(196, 116), (384, 176), (196, 250)], fill=W); kaydet(im, "S_Bayrak")
im, d = rozet((40, 44, 56, 255)); d.polygon([(256 + (170 if i % 2 == 0 else 72) * math.sin(i * math.pi / 5), 262 - (170 if i % 2 == 0 else 72) * math.cos(i * math.pi / 5)) for i in range(10)], fill=W); kaydet(im, "S_Yildiz")
im, d = rozet((44, 110, 196, 255)); d.polygon([(168, 236), (200, 156), (312, 156), (344, 236)], fill=W); d.rounded_rectangle([124, 226, 388, 336], 26, fill=W); [d.ellipse([x, 300, x + 66, 366], fill=(22, 26, 32, 255)) for x in (146, 300)]; kaydet(im, "S_Araba")
# duman, alev, lastik izi
rng = np.random.default_rng(2); n = 256; y, x = np.mgrid[0:n, 0:n] / (n / 2) - 1; r = np.hypot(x, y)
def bulut(s): a = np.zeros((n, n)); [a.__iadd__(np.asarray(Image.fromarray((rng.random((k, k)) * 255).astype("uint8")).resize((n, n), Image.BICUBIC), float) / 255 * w) for k, w in s]; return (a - a.min()) / (a.max() - a.min())
b = bulut(((5, 1), (10, .6), (22, .35), (45, .18))); a = np.clip(1.15 - r * 1.2 + (b - .5) * .8, 0, 1) ** 1.4 * np.clip((1 - r) * 6, 0, 1); Image.fromarray(np.dstack([np.clip(200 + b * 55, 0, 255)] * 3 + [a * 230]).astype("uint8"), "RGBA").resize((128, 128), Image.LANCZOS).save(f"{ar}/Duman.png")
b = bulut(((4, 1), (9, .7), (20, .4))); a = np.clip(1.1 - r * 1.25 + (b - .5) * .9, 0, 1) ** 1.6 * np.clip((1 - r) * 6, 0, 1); Image.fromarray(np.dstack([np.full((n, n), 255), 120 + 135 * a, 40 + 170 * a ** 2, a * 255]).astype("uint8"), "RGBA").resize((128, 128), Image.LANCZOS).save(f"{ar}/Alev.png")
v = np.clip((1 - np.abs(np.linspace(-1, 1, 64))) * 5, 0, 1); pr = .72 + .28 * (np.abs(np.sin(np.linspace(0, math.pi * 4, 64))) > .35); g = v * pr; Image.fromarray(np.dstack([np.full((64, 8), 255)] * 3 + [np.repeat((g * 255)[:, None], 8, 1)]).astype("uint8"), "RGBA").save(f"{ar}/Iz.png"); print("simgeler tamam")
