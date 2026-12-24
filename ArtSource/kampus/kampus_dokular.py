"""Kampüsün tüm dokularını üretir: python kampus_dokular.py <çıktı klasörü>. Hepsi kodla çizilir, dışarıdan görsel kullanılmaz."""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kampus_renk import RENK, SUTUN, PENCERE, CERCEVE
C = sys.argv[1]; os.makedirs(C, exist_ok=True); R = np.random.default_rng(7)


def gurultu(n, olcek, okt=4):
    """Dikişsiz yumuşak gürültü, 0..1."""
    f = np.fft.fftfreq(n) * n; q = np.hypot(*np.meshgrid(f, f)); g = np.zeros((n, n))
    for o in range(okt):
        k = olcek * 2 ** o; g += np.real(np.fft.ifft2(np.fft.fft2(R.standard_normal((n, n))) * np.exp(-((q - k) / (k * .5)) ** 2))) * .55 ** o * n / k
    g -= g.mean(); g /= g.std() * 5; return np.clip(g + .5, 0, 1)


def kaydet(a, ad, boy=None):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im = im.resize(boy, Image.LANCZOS) if boy else im; im.save(os.path.join(C, ad)); print(ad, im.size)


def karistir(a, b, k): return a + (np.asarray(b, float) - a) * k[..., None]


# ---- palet: her kutu kendi içinde sıva dokusu ve altta hafif kir taşır
B = 256; P = np.zeros((B * SUTUN, B * SUTUN, 3)) + 200; g1, g2 = gurultu(B, 3), gurultu(B, 24, 3); t = np.linspace(1, 0, B)[:, None]
for i, (ad, c) in enumerate(RENK.items()):
    s = np.zeros((B, B, 3)) + c; v = 1 + (g1 - .5) * .10 + (g2 - .5) * .05; v = v * (.93 + .09 * t ** .6); s *= v[..., None]
    kir = np.clip(1 - t / .16, 0, 1) ** 1.6 * (.5 + g1 * .8); s = karistir(s, np.array(c) * .72 + 18, np.clip(kir * .38, 0, 1)); x, y = i % SUTUN * B, i // SUTUN * B; P[y:y + B, x:x + B] = s
kaydet(P, "Duvar.png")

# ---- pencereler
S = 1024; N = 4; H = S // 2  # her kutu 512, iki kat büyük çizilip küçültülür
def cam(d, x0, y0, x1, y1, ton=(74, 98, 118), koyu=(30, 42, 56)):
    n = int(y1 - y0)
    for i in range(n): k = i / n; d.line([(x0, y0 + i), (x1, y0 + i)], fill=tuple(int(a * (1 - k) ** 1.3 + b * (1 - (1 - k) ** 1.3)) for a, b in zip(ton, koyu)))
def yansima(im, x0, y0, x1, y1, gu=26):
    o = Image.new("RGBA", im.size); d = ImageDraw.Draw(o); w, h = x1 - x0, y1 - y0; d.polygon([(x0 + w * .15, y1), (x0 + w * .55, y0), (x0 + w * .8, y0), (x0 + w * .4, y1)], fill=(190, 220, 240, gu)); d.polygon([(x0 + w * .5, y1), (x0 + w * .9, y0), (x0 + w * .96, y0), (x0 + w * .56, y1)], fill=(190, 220, 240, gu)); m = Image.new("L", im.size); ImageDraw.Draw(m).rectangle([x0, y0, x1, y1], fill=255); im.paste(Image.alpha_composite(im.convert("RGBA"), o).convert("RGB"), (0, 0), m)
BY, GK, KY = (238, 238, 234), (150, 153, 156), (52, 56, 62)
def bolmeler(d, im, xs, ys, kal, renk, perde=None, ton=None, dis=None):
    """xs, ys: 0..1 çerçeve çizgileri."""
    q = [v * S for v in xs]; r = [v * S for v in ys]; dis = dis or kal
    d.rectangle([0, 0, S, S], fill=renk)
    for i in range(len(q) - 1):
        for j in range(len(r) - 1):
            a = (q[i] + (dis if i == 0 else kal / 2), r[j] + (dis if j == 0 else kal / 2), q[i + 1] - (dis if i == len(q) - 2 else kal / 2), r[j + 1] - (dis if j == len(r) - 2 else kal / 2)); cam(d, *a, **(dict(ton=ton) if ton else {})); MASKE.rectangle(a, fill=0)
            if perde and (i, j) in perde:
                ren, oran = perde[i, j]; y = a[1] + (a[3] - a[1]) * oran; d.rectangle([a[0], a[1], a[2], y], fill=ren)
                if len(ren) and oran < .99:
                    for yy in range(int(a[1]), int(y), 26): d.line([(a[0], yy), (a[2], yy)], fill=tuple(int(c * .9) for c in ren), width=4)
                else:
                    for xx in range(int(a[0]), int(a[2]), 44): d.line([(xx, a[1]), (xx, a[3])], fill=tuple(int(c * .88) for c in ren), width=9)
            yansima(im, *[int(v) for v in a]); d.line([(a[0], a[1]), (a[2], a[1])], fill=(20, 26, 34), width=10); d.line([(a[0], a[1]), (a[0], a[3])], fill=(26, 32, 40), width=6)
A = Image.new("RGBA", (H * N, H * N))
for i, ad in enumerate(PENCERE):
    im = Image.new("RGB", (S + 1, S + 1)); d = ImageDraw.Draw(im); K = (214, 208, 190); mk = Image.new("L", im.size, 255); MASKE = ImageDraw.Draw(mk)
    if ad == "ikili": bolmeler(d, im, [0, .5, 1], [0, 1], 44, BY)
    elif ad == "ikili_perde": bolmeler(d, im, [0, .5, 1], [0, 1], 44, BY, {(0, 0): (K, .46), (1, 0): (K, .3)})
    elif ad == "dortlu": bolmeler(d, im, [0, .5, 1], [0, .34, 1], 46, BY)
    elif ad == "dar": bolmeler(d, im, [0, 1], [0, .3, 1], 70, BY)
    elif ad == "izgara": bolmeler(d, im, [0, .25, .5, .75, 1], [0, .25, .5, .75, 1], 30, BY)
    elif ad == "uclu": bolmeler(d, im, [0, .333, .667, 1], [0, .3, 1], 34, BY, {(1, 1): (K, .35)})
    elif ad == "serit": bolmeler(d, im, [0, .25, .5, .75, 1], [0, 1], 26, GK)
    elif ad == "camduvar": bolmeler(d, im, [0, .5, 1], [0, .28, 1], 22, KY, ton=(78, 118, 146))
    elif ad == "camkapi":
        bolmeler(d, im, [0, .5, 1], [0, .24, 1], 40, (196, 199, 202), ton=(92, 112, 124)); [q.rounded_rectangle([x, 560, x + 22, 780], 10, fill=f) for x in (446, 556) for q, f in ((d, (226, 228, 230)), (MASKE, 255))]
    elif ad == "kapi": d.rectangle([0, 0, S, S], fill=(112, 82, 60)); [d.rectangle([x, y, x + 370, y + h], outline=(84, 60, 44), width=14, fill=(122, 90, 66)) for x in (80, 574) for y, h in ((70, 380), (520, 420))]; d.line([(512, 0), (512, S)], fill=(60, 44, 34), width=12); d.ellipse([440, 480, 484, 524], fill=(214, 200, 150)); d.ellipse([540, 480, 584, 524], fill=(214, 200, 150))
    elif ad == "parmaklik": bolmeler(d, im, [0, .5, 1], [0, 1], 44, BY); [d.line([(x, 0), (x, S)], fill=(222, 222, 218), width=13) for x in range(60, S, 92)]; [d.line([(0, y), (S, y)], fill=(222, 222, 218), width=13) for y in (120, 512, 900)]
    elif ad == "vitrin": bolmeler(d, im, [0, 1], [0, .2, 1], 26, KY, ton=(120, 128, 122))
    elif ad == "balkon": bolmeler(d, im, [0, .5, 1], [0, 1], 52, BY, {(1, 0): (K, 1)}); MASKE.rectangle([540, 52, 972, 972], fill=255)
    elif ad == "dar_uzun": bolmeler(d, im, [0, 1], [0, .33, .66, 1], 80, BY)
    elif ad == "koyu": bolmeler(d, im, [0, .5, 1], [0, .5, 1], 26, (70, 66, 64), ton=(52, 62, 72))
    elif ad == "kucuk": bolmeler(d, im, [0, 1], [0, 1], 110, BY)
    im.putalpha(mk); A.paste(im.crop((0, 0, S, S)).resize((H, H), Image.LANCZOS), (i % N * H, i // N * H))
A.save(os.path.join(C, "Pencere.png")); print("Pencere.png", A.size)

# ---- döşemeler
def kiremit(ad, renk):
    n = 1024; im = Image.new("RGB", (n, n), tuple(int(c * .55) for c in renk)); d = ImageDraw.Draw(im); w, h = n // 8, n // 6; r = np.random.default_rng(3)
    for y in range(6):
        for x in range(8):
            f = r.uniform(.9, 1.1); X, Y = x * w, y * h
            for i in range(w):  # yuvarlak alaturka kiremit gölgesi
                k = math.sin(math.pi * i / w); d.line([(X + i, Y + 6), (X + i, Y + h - 1)], fill=tuple(int(min(255, c * f * (.62 + .46 * k))) for c in renk))
            d.rectangle([X, Y + h - 16, X + w, Y + h - 1], fill=tuple(int(c * .5) for c in renk)); d.rectangle([X, Y + 4, X + w, Y + 10], fill=tuple(int(min(255, c * 1.14)) for c in renk))
    a = np.asarray(im, float) * (.9 + .2 * gurultu(n, 4))[..., None]; kaydet(a, ad, (512, 512))
kiremit("KiremitCati.png", (196, 98, 74)); kiremit("KoyuKiremitCati.png", (92, 78, 76))
n = 1024; g = gurultu(n, 3); h = gurultu(n, 40, 3); a = np.zeros((n, n, 3)) + (182, 178, 170); a *= (.84 + .22 * g + .12 * h)[..., None]; a = karistir(a, (128, 124, 116), np.clip((gurultu(n, 5) - .62) * 1.6, 0, .22))
for k in range(0, n, n // 4): a[:, k:k + 5] *= .86; a[k:k + 5] *= .9
kaydet(a, "DuzCati.png")
im = Image.new("RGB", (n, n), (150, 138, 118)); d = ImageDraw.Draw(im); r = np.random.default_rng(5); w, h = n // 4, n // 8
for y in range(8):
    for x in range(-1, 5): f = r.uniform(.94, 1.05); X = x * w + (y % 2) * w // 2; d.rectangle([X + 3, y * h + 3, X + w - 3, y * h + h - 3], fill=tuple(int(c * f) for c in (222, 207, 181)))
a = np.asarray(im, float); a[:, :3] = a[:, n - 3:n]; kaydet(a * (.92 + .16 * gurultu(n, 8))[..., None], "TasKaplama.png", (512, 512))
im = Image.new("RGB", (n, n), (206, 188, 170)); d = ImageDraw.Draw(im); w, h = n // 4, n // 16
for y in range(16):
    for x in range(-1, 5): f = r.uniform(.86, 1.1); X = x * w + (y % 2) * w // 2; d.rectangle([X + 5, y * h + 5, X + w - 5, y * h + h - 5], fill=tuple(int(c * f) for c in (176, 84, 66)))
kaydet(np.asarray(im, float) * (.93 + .14 * gurultu(n, 12))[..., None], "Tugla.png", (512, 512))
x = np.arange(512); k = .82 + .2 * np.clip(np.sin(x / 512 * 2 * np.pi * 4) * 3, -1, 1); a = np.zeros((512, 512, 3)) + (226, 228, 228); a *= k[None, :, None]; kaydet(a * (.96 + .08 * gurultu(512, 3))[..., None], "Trapez.png")

# ---- sıva ayrıntısı (KampusDuvar.shader): RG eğim, B ince ton, A yağmur izi / leke
n = 1024; a = gurultu(n, 90, 3) * .7 + gurultu(n, 26, 3) * .5; dx, dy = np.roll(a, -1, 1) - np.roll(a, 1, 1), np.roll(a, -1, 0) - np.roll(a, 1, 0); k = 127 / (np.abs(dx).std() * 5); lk = gurultu(n, 4, 4) * .6 + gurultu(n, 14, 3) * .4
Image.fromarray(np.clip(np.dstack([127.5 + dx * k, 127.5 - dy * k, 127.5 + (a - a.mean()) / a.std() * 34, lk * 255]), 0, 255).astype(np.uint8), "RGBA").save(os.path.join(C, "Siva.png")); print("Siva.png")
