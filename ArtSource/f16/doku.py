"""F-16 dokuları: python doku.py <Assets/KAOS/Features/F16/Textures>. İzdüşüm f16.py'deki atlas() ile aynı: üst, alt, yan; 262,6 piksel/m."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
C = sys.argv[1]; os.makedirs(C, exist_ok=True); N = 4096; S = N / 15.6; r = np.random.default_rng(16)
ust = lambda x, z: ((8.2 - z) * S, x * S); alt = lambda x, z: ((8.2 - z) * S, 1313 + x * S); yan = lambda y, z: ((8.2 - z) * S, 2626 + (5.3 - y) * S)
def gur(n, k): return np.asarray(Image.fromarray(r.random((k, k)).astype(np.float32)).resize((n, n), 3))
def fnt(b): return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", b)
KOYU, ORTA, ACIK = np.array([88, 97, 106.]), np.array([128, 137, 143.]), np.array([158, 166, 171.])
# ---- boya: üstte koyu gri leke, yanlar ve altı açık, sınır yumuşak
m = Image.new("L", (N, N), 0); d = ImageDraw.Draw(m)
d.polygon([ust(*p) for p in ((0, 5.55), (.6, 5.3), (.75, 3), (1.7, 1), (3.1, -.6), (3.3, -1.6), (2.9, -3.2), (1.3, -3.4), (1.0, -4.6), (0, -5))], fill=255)
d.polygon([yan(*p) for p in ((2.36, 5.5), (2.34, 3.5), (2.3, 1), (2.3, -2), (2.45, -3.6), (2.62, -4.6), (3.05, -4.6), (3.05, 5.5))], fill=255)
m = np.asarray(m.filter(ImageFilter.GaussianBlur(9)), np.float32)[..., None] / 255
im = np.empty((N, N, 3), np.float32); im[:] = ORTA; im[1313:2626] = ACIK
yy = np.arange(N); a = np.clip((5.3 - (yy - 2626) / S - 1.7) / .5, 0, 1)[:, None, None]; im[2626:4017] = (ACIK * (1 - a) + ORTA * a)[2626:4017]
im = im * (1 - m) + KOYU * m
rad = Image.new("L", (N, N), 0); d = ImageDraw.Draw(rad)
for y0, y1 in ((0, 200), (1313, 1513), (2626 + int(2.4 * S), 2626 + int(3.9 * S))): d.rectangle([0, y0, (8.2 - 6.15) * S, y1], fill=255)
rad = np.asarray(rad, np.float32)[..., None] / 255; im = im * (1 - rad) + np.array([112, 119, 124.]) * rad
# ---- panel çizgileri ve perçin
L = Image.new("L", (N, N), 0); d = ImageDraw.Draw(L); P = Image.new("L", (N, N), 0); pd = ImageDraw.Draw(P)
def ciz(p, percin=True, k=2):
    d.line(p, fill=255, width=k, joint="curve")
    if not percin: return
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        u = np.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / max(u, 1), (x1 - x0) / max(u, 1)
        for t in np.arange(6, u, 11):
            for s in (-7, 7): X, Y = x0 + (x1 - x0) * t / u + nx * s, y0 + (y1 - y0) * t / u + ny * s; pd.ellipse([X - 1.6, Y - 1.6, X + 1.6, Y + 1.6], fill=150)
def kap(F, u, v, w, h, yv=6): x, y = F(u, v); d.rounded_rectangle([x, y, x + w * S, y + h * S], yv, outline=255, width=2)
for F in (ust, alt):
    for z in (6.15, 5.6, 2.0, .7, -.5, -1.7, -2.9, -4.0, -5.1): ciz([F(0, z), F(1.0, z)])
    for x in (.30, .62): ciz([F(x, 2.6 if F is ust else 5.5), F(x, -5.6)])
    LE = lambda x: 1.42 - (x - .8) * .8586
    for x in (1.35, 1.95, 2.5, 3.05, 3.65, 4.2): ciz([F(x, LE(x) - .02), F(x, -2.95)])
    for k in (.13, .34, .56): ciz([F(.95, LE(.95) - k * (LE(.95) + 2.95)), F(4.6, LE(4.6) - k * (LE(4.6) + 2.95))])
    ciz([F(1.18, -2.03), F(3.47, -2.42)], False, 5)
    ciz([F(1.3, -4.6), F(2.8, -5.95)]); ciz([F(1.0, -6.1), F(2.85, -6.55)]); ciz([F(1.9, -4.9), F(1.9, -6.65)])
    for x, z, w, h in ((.08, 1.7, .5, .16), (.38, .4, .4, .2), (.7, -.8, .5, .2), (1.45, -.4, .3, .22), (2.1, -1.0, .35, .25), (2.65, -1.4, .28, .2), (.1, -3.2, .6, .15), (.68, -3.3, .5, .2)): kap(F, x, z, w, h)
for z in (6.15, 5.6, 4.9, 4.1, 3.3, 2.4, 1.3, .2, -.9, -2.0, -3.1, -4.2, -5.1): ciz([yan(2.9 if z < 3 else 2.7, z), yan(.85, z)])
for y in (2.42, 1.95, 1.55): ciz([yan(y, 5.6), yan(y, -5.6)])
for y, z, w, h in ((2.3, 5.4, .5, .22), (2.32, 4.7, .35, .25), (2.35, 2.9, .5, .25), (2.38, 1.1, .7, .3), (1.85, .8, .5, .22), (2.32, -1.2, .6, .25), (1.85, -2.2, .7, .22), (2.3, -3.4, .5, .22), (1.4, 2.6, .6, .3), (1.4, 1.0, .5, .3)): kap(yan, y, z, w, h)
FL = lambda y: -2.75 - (y - 2.74) * 1.140
for y in (3.2, 3.75, 4.3, 4.75): ciz([yan(y, FL(y)), yan(y, -6.05 - (y - 2.74) * .35)])
for k in (.18, .45, .755): ciz([yan(3.1, FL(3.1) - k * 3.02), yan(4.95, FL(4.95) - k * 1.55)])
cz = np.asarray(L, np.float32)[..., None] / 255; pz = np.asarray(P, np.float32)[..., None] / 255
im *= (.955 + .09 * gur(N, 60)[..., None]) * (.975 + .05 * gur(N, 700)[..., None])
kir = np.asarray(L.filter(ImageFilter.GaussianBlur(11)), np.float32)[..., None] / 255; im *= 1 - np.clip(kir * .8, 0, .09)
im = im * (1 - .42 * cz) * (1 - .13 * pz)
# akıntı izleri: hava akışı boyunca (sağa doğru)
iz = np.zeros((N, N), np.float32)
for _ in range(900): x, y, u = r.integers(700, 3300), r.integers(0, 4010), r.integers(40, 260); iz[y:y + r.integers(1, 4), x:x + u] += np.linspace(.13, 0, min(u, N - x)) * r.random()
im *= 1 - np.asarray(Image.fromarray(np.clip(iz * 255, 0, 110).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
top = np.exp(-(((np.arange(N) - (8.2 - 2.75) * S) / 190.) ** 2))[None, :] * np.exp(-(((np.arange(N) - (2626 + (5.3 - 2.5) * S)) / 24.) ** 2))[:, None]; im *= (1 - .55 * top)[..., None]   # top isi
s = np.clip(np.arange(N) / S - 13, 0, 1) * .35; im[2626 + int(2.4 * S):2626 + int(3.9 * S)] *= (1 - s)[None, :, None]
im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
# ---- işaretler
def kokart(F, u, v, q): x, y = F(u, v); [d.ellipse([x - q * k, y - q * k, x + q * k, y + q * k], fill=c) for k, c in ((1, (186, 32, 40)), (.72, (232, 232, 230)), (.40, (186, 32, 40)))]
kokart(ust, 3.35, -1.55, 88); kokart(alt, 3.35, -1.55, 88); kokart(yan, 1.33, 1.9, 58)
import math
x, y = yan(4.55, -5.45); w, h = 235, 157; d.rectangle([x, y, x + w, y + h], fill=(200, 24, 36))   # Türk bayrağı
cx, cy, q = x + h * .5, y + h / 2, h * .25; d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=(240, 240, 238)); cx2, q2 = cx + h * .0625, h * .2; d.ellipse([cx2 - q2, cy - q2, cx2 + q2, cy + q2], fill=(200, 24, 36))
sx, q3 = cx + h * .355, h * .125; d.polygon([(sx - (q3 if i % 2 == 0 else q3 * .382) * math.cos(i * math.pi / 5), cy - (q3 if i % 2 == 0 else q3 * .382) * math.sin(i * math.pi / 5)) for i in range(10)], fill=(240, 240, 238))
for F, x, z in ((ust, 1.1, -.2), (ust, 1.1, -1.9)): X, Y = F(x, z); d.line([X, Y, X + 420, Y], fill=(52, 57, 62), width=4)
def ucgen(F, u, v, b=26): X, Y = F(u, v); d.polygon([(X, Y), (X + b * 1.7, Y), (X + b * .85, Y + b * 1.5)], outline=(170, 40, 40), width=3)
ucgen(yan, 2.62, 4.6); ucgen(yan, 1.7, 3.5)
d.rectangle([*yan(4.95, -5.2 - .35), yan(4.95, -5.55)[0] + 330, yan(4.95, 0)[1] + 34], fill=(150, 30, 38))
im.save(C + "/F16_Kaplama.png")
# ---- normal ve metal
hh = -np.asarray(L.filter(ImageFilter.GaussianBlur(.8)), np.float32) / 255 * 1.5 - np.asarray(P.filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255 * .8
gx, gy = np.gradient(hh, axis=1), np.gradient(hh, axis=0); nn = np.dstack([-gx, gy, np.ones_like(gx)]); nn /= np.linalg.norm(nn, axis=2, keepdims=True); Image.fromarray(((nn * .5 + .5) * 255).astype(np.uint8)).resize((2048, 2048), 1).save(C + "/F16_Kaplama_Normal.png")
# ---- palet 4x4 (f16.py PALET sırası): renk, metal, pürüzsüzlük
PAL = [((20, 21, 23), 0, .35), ((44, 47, 51), 0, .35), ((92, 98, 104), .1, .4), ((186, 190, 192), 0, .5), ((150, 150, 152), .85, .55), ((92, 80, 72), .8, .45), ((26, 26, 27), 0, .2), ((226, 226, 222), 0, .55), ((190, 30, 34), 0, .5), ((214, 168, 40), 0, .45), ((84, 90, 62), 0, .15), ((220, 100, 30), 0, .4), ((74, 72, 58), 0, .25), ((120, 210, 130), 0, .5), ((24, 26, 34), .6, .95), ((60, 64, 68), 0, .3)]
im = Image.new("RGB", (32, 32)); me = Image.new("RGBA", (32, 32))
for i, (c, mt, sm) in enumerate(PAL): b = [i % 4 * 8, i // 4 * 8, i % 4 * 8 + 7, i // 4 * 8 + 7]; ImageDraw.Draw(im).rectangle(b, fill=c); ImageDraw.Draw(me).rectangle(b, fill=(int(mt * 255), 255, 0, int(sm * 255)))
im.save(C + "/F16_Palet.png"); me.save(C + "/F16_Palet_Metal.png")
# ---- kokpit: ana pano, orta konsol, yan konsollar; ışıma ayrı doku
W = 1024; k = Image.new("RGB", (W, W), (34, 37, 41)); e = Image.new("RGB", (W, W), 0); d, g = ImageDraw.Draw(k), ImageDraw.Draw(e); YES, BEY = (70, 235, 110), (190, 196, 190)
def iki(f, *a, **q): getattr(d, f)(*a, **q); getattr(g, f)(*a, **q)
def tus(x, y, b=16): d.rounded_rectangle([x, y, x + b, y + b], 3, fill=(62, 66, 70), outline=(14, 15, 17), width=2)
def ekran(x, y, b):
    d.rounded_rectangle([x - 34, y - 34, x + b + 34, y + b + 34], 8, fill=(50, 53, 57), outline=(12, 13, 14), width=3); iki("rectangle", [x, y, x + b, y + b], fill=(4, 14, 9))
    for i in range(5):
        for X, Y in ((x + 14 + i * (b - 40) / 4, y - 27), (x + 14 + i * (b - 40) / 4, y + b + 10), (x - 27, y + 14 + i * (b - 40) / 4), (x + b + 10, y + 14 + i * (b - 40) / 4)): tus(X, Y)
def kadran(x, y, q, a_):
    d.ellipse([x - q, y - q, x + q, y + q], fill=(8, 9, 10), outline=(88, 92, 96), width=4)
    for i in range(12): t = i * math.pi / 6; iki("line", [x + math.cos(t) * q * .72, y + math.sin(t) * q * .72, x + math.cos(t) * q * .86, y + math.sin(t) * q * .86], fill=BEY, width=2)
    iki("line", [x, y, x + math.cos(a_) * q * .7, y + math.sin(a_) * q * .7], fill=(235, 235, 225), width=4)
ekran(62, 470, 215); ekran(490, 470, 215)
# sol ekran: hava radarı; sağ ekran: silah sayfası
for i in range(1, 4): iki("line", [62 + i * 54, 470, 62 + i * 54, 685], fill=(20, 80, 42), width=1); iki("line", [62, 470 + i * 54, 277, 470 + i * 54], fill=(20, 80, 42), width=1)
for x, y in ((130, 540), (190, 580), (215, 520)): iki("rectangle", [x, y, x + 9, y + 9], fill=YES)
iki("line", [169, 685, 140, 470], fill=(40, 150, 80), width=2); f = fnt(15)
for x, y, t in ((68, 474, "CRM RWS"), (232, 474, "40"), (68, 664, "A-A"), (498, 476, "SMS  AAM"), (498, 660, "M61 510")): iki("text", (x, y), t, font=f, fill=YES)
iki("polygon", [(597, 510), (606, 560), (680, 620), (606, 612), (603, 640), (591, 640), (588, 612), (514, 620), (588, 560)], outline=YES, width=2)
for x in (512, 545, 640, 673): iki("text", (x - 3, 590), "I", font=fnt(22), fill=YES)
kadran(384, 520, 46, -1.1); kadran(384, 640, 46, .6)
d.rounded_rectangle([282, 60, 486, 420], 8, fill=(46, 49, 53), outline=(12, 13, 14), width=3)
for i in range(4):
    for j in range(3): x, y = 300 + j * 58, 190 + i * 54; d.rounded_rectangle([x, y, x + 46, y + 42], 5, fill=(70, 74, 78), outline=(14, 15, 16), width=2); iki("text", (x + 16, y + 8), str((i * 3 + j + 1) % 10) if i < 3 else "CEN"[j], font=fnt(22), fill=BEY)
iki("rectangle", [296, 74, 472, 176], fill=(3, 16, 9)); [iki("text", (304, 78 + i * 24), t, font=fnt(18), fill=YES) for i, t in enumerate(("UHF  305.00", "VHF  121.5", "STPT  01", "KAOS 11"))]
for x, y, t in ((90, 90, 2.2), (210, 90, .3), (90, 220, -2), (210, 220, 1.5), (560, 90, -.4), (680, 90, 2.6), (560, 220, 1.1), (680, 220, -1.6)): kadran(x, y, 48, t)
for i in range(8): iki("rectangle", [40 + i * 30, 330, 62 + i * 30, 352], fill=((60, 40, 10) if i % 3 else (190, 120, 20))); iki("rectangle", [520 + i * 28, 330, 540 + i * 28, 352], fill=((14, 40, 20) if i % 2 else (40, 150, 70)))
for i in range(60): x, y = r.integers(10, 750), r.integers(760, 880); tus(x, y, 10)
d.rectangle([768, 0, 1023, 665], fill=(40, 43, 47)); kadran(896, 130, 90, -.8); kadran(896, 350, 90, 1.9); [tus(790 + i % 6 * 38, 480 + i // 6 * 42, 22) for i in range(24)]
for x0 in (768, 896):
    d.rectangle([x0, 666, x0 + 127, 1023], fill=(42, 45, 49), outline=(16, 17, 18), width=3)
    for i in range(6):
        d.rectangle([x0 + 8, 676 + i * 57, x0 + 119, 726 + i * 57], outline=(20, 21, 22), width=2, fill=(48, 51, 55))
        for j in range(3): X, Y = x0 + 26 + j * 36, 702 + i * 57; d.ellipse([X - 10, Y - 10, X + 10, Y + 10], fill=(16, 17, 18), outline=(90, 94, 98), width=2); iki("line", [X, Y, X + 6, Y - 7], fill=BEY, width=2)
k.save(C + "/F16_Kokpit.png"); e.save(C + "/F16_Kokpit_Isik.png")
# ---- alev: dikey geçiş (altta sönük, üstte lüle ağzı), solda dış, sağda çekirdek
t = np.linspace(0, 1, 128)[::-1][:, None]; q = np.zeros((128, 64, 4), np.float32); dis, ic = np.array([255, 120, 40.]), np.array([190, 205, 255.])
q[:, :32, :3] = dis; q[:, 32:, :3] = ic; q[:, :32, 3] = (t ** 1.5 * 150 * (.75 + .25 * np.sin(t * 40))); q[:, 32:, 3] = t ** 1.1 * 235 * (.7 + .3 * np.sin(t * 34)); Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), "RGBA").save(C + "/F16_Alev.png")
# ---- duman izi: kenarları yumuşak şerit
t = np.sin(np.linspace(0, np.pi, 64)) ** 1.6; q = np.full((64, 64, 4), 255, np.uint8); q[:, :, 3] = (t[:, None] * 255 * (.82 + .18 * gur(64, 9))).astype(np.uint8); Image.fromarray(q, "RGBA").save(C + "/F16_Iz.png")
print("doku tamam")
