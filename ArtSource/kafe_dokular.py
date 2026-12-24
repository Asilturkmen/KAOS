"""Kafenin boyanmış dokuları ve menü tahtaları. Çalıştır: python ArtSource/kafe_dokular.py Assets/KAOS/Features/Kafe/Textures"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out = sys.argv[1]; rng = np.random.default_rng(5)


def noise(h, w, fy, fx, oct=4):
    """Kenarları birleşen gürültü, 0..1."""
    r = np.zeros((h, w)); a = 1; t = 0
    for o in range(oct):
        ny, nx = max(1, fy * 2 ** o), max(1, fx * 2 ** o); g = rng.random((ny, nx)); y = np.arange(h) / h * ny; x = np.arange(w) / w * nx; iy, ix = y.astype(int), x.astype(int); fyy, fxx = y - iy, x - ix; fyy = (fyy * fyy * (3 - 2 * fyy))[:, None]; fxx = (fxx * fxx * (3 - 2 * fxx))[None]
        A = g[iy % ny][:, ix % nx]; B = g[iy % ny][:, (ix + 1) % nx]; C = g[(iy + 1) % ny][:, ix % nx]; D = g[(iy + 1) % ny][:, (ix + 1) % nx]; r += a * ((A * (1 - fxx) + B * fxx) * (1 - fyy) + (C * (1 - fxx) + D * fxx) * fyy); t += a; a *= .5
    return r / t
def save(n, c): Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f"{out}/{n}.png")
def grain(h, w, k): n = noise(h, w, k, 2, 5); r = noise(h, w, k // 3, 1, 3); return .5 + .5 * np.sin((r * 9 + n * 2.4) * 6.28), n


# Ahşap: damarlar x boyunca, 1 m
g, n = grain(1024, 1024, 24); c = np.array([.66, .43, .25]) * (1 - .16 * g[..., None] ** 2) * (.86 + .28 * n[..., None]); save("Ahsap", c)
# Zemin: 8 sıra parke, 2 m
H = W = 1024; img = np.zeros((H, W, 3)); rows = 10; ph = H / rows; g, n = grain(H, W, 60); tint = []
for r in range(rows):
    y0, y1 = int(r * ph), int((r + 1) * ph); off = (r * 397) % W; cuts = [0, W // 2]
    for k, x0 in enumerate(cuts):
        t = rng.uniform(.80, 1.10); base = np.array([.60, .39, .235]) * t * np.array([1, rng.uniform(.97, 1.03), rng.uniform(.93, 1.05)]); xs = (np.arange(x0, x0 + W // 2) + off) % W; sh = (r * 131 + k * 77) % H; gg = np.roll(g, sh, 0)[y0:y1][:, xs]; nn = np.roll(n, sh, 0)[y0:y1][:, xs]; b = base * (1 - .17 * gg[..., None] ** 2) * (.86 + .28 * nn[..., None]); e = np.minimum(np.arange(y1 - y0), (y1 - y0 - 1) - np.arange(y1 - y0))[:, None]; ex = np.minimum(np.arange(W // 2), W // 2 - 1 - np.arange(W // 2))[None]; k_ = np.clip(np.minimum(e, ex) / 3.0, 0, 1); b = b * (.45 + .55 * k_[..., None]); img[y0:y1][:, xs] = b
save("Parke", img)
# Tuğla 2 m: beyaza boyanmış, hafif krem
img = np.zeros((H, W, 3)); rows = 24; ph = H / rows; bw = W / 8; yy, xx = np.mgrid[0:H, 0:W]; row = (yy / ph).astype(int); xo = (xx + (row % 2) * bw / 2) % W; col = (xo / bw).astype(int); fy = yy - row * ph; fx = xo - col * bw; d = np.minimum(np.minimum(fy, ph - fy), np.minimum(fx, bw - fx)); t = rng.uniform(.86, 1.05, (rows, 9))[row, col]; hue = rng.uniform(-.02, .03, (rows, 9))[row, col]; n = noise(H, W, 40, 40, 4); m = np.clip((d - 2.2) / 3, 0, 1)
brick = np.stack([.80 + hue, .47 + 0 * hue, .345 - hue], -1) * (t * (.84 + .32 * n))[..., None]; mort = np.array([.80, .74, .65]) * (.9 + .2 * n[..., None]); shade = np.clip(1 - np.clip(6 - fy, 0, 6) / 6 * -.12 - np.clip(6 - (ph - fy), 0, 6) / 6 * .18, .7, 1.12); save("Tugla", (brick * shade[..., None]) * m[..., None] + mort * (1 - m[..., None]))
# Kilim 1 m
y, x = np.mgrid[0:512, 0:512] / 512; img = np.ones((512, 512, 3)) * np.array([.10, .36, .37]); tri = np.abs(((x * 4) % 1) * 2 - 1); band = (y * 8) % 1; bi = (y * 8).astype(int); z = np.abs(band - .15 - tri * .6)
for k, c in ((0, (.93, .47, .16)), (2, (.92, .86, .74)), (4, (.72, .18, .13)), (6, (.92, .86, .74))): img[(bi == k) & (z < .16)] = c
dia = np.abs(((x * 4) % 1) - .5) + np.abs(band - .5); [img.__setitem__((bi == k) & (dia < .32), c) for k, c in ((1, (.93, .47, .16)), (3, (.92, .86, .74)), (5, (.93, .60, .22)), (7, (.72, .18, .13)))]; [img.__setitem__((bi == k) & (dia < .14), (.10, .36, .37)) for k in (1, 3, 5, 7)]; wv = .92 + .08 * np.sin(x * 512 * 1.57) * np.sin(y * 512 * 1.57); save("Kilim", img * wv[..., None] * (.9 + .2 * noise(512, 512, 30, 30)[..., None]))
# Sıva / beton hafif lekeli
save("Siva", np.ones((512, 512, 3)) * (.93 + .09 * noise(512, 512, 5, 5, 6)[..., None]))

# ---- Tahtalar
def font(sz, b=True): return ImageFont.truetype("C:/Windows/Fonts/segoeprb.ttf" if b else "C:/Windows/Fonts/segoepr.ttf", sz)
def board(w, h):
    n = noise(h, w, 3, 5, 5); c = np.array([.085, .115, .115]) * (.75 + .6 * n[..., None]); im = Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); return im, Image.new("RGBA", (w, h), (0, 0, 0, 0))
def finish(im, lay, name):
    a = np.array(lay).astype(float); k = noise(a.shape[0], a.shape[1], a.shape[0] // 5, a.shape[1] // 5, 2); a[..., 3] *= np.clip(.62 + .75 * k, 0, 1); lay = Image.fromarray(a.astype(np.uint8)); glow = lay.filter(ImageFilter.GaussianBlur(5)); g = np.array(glow).astype(float); g[..., 3] *= .25; im.alpha_composite(Image.fromarray(g.astype(np.uint8))); im.alpha_composite(lay); im.convert("RGB").save(f"{out}/{name}.png")
WHT, ORG, TEAL, YEL = (240, 236, 224, 255), (255, 158, 74, 255), (118, 224, 208, 255), (255, 216, 120, 255)
def cup(d, x, y, s, fill, foam=None, c=WHT):
    d.polygon([(x - s, y), (x + s, y), (x + s * .68, y + s * 1.25), (x - s * .68, y + s * 1.25)], outline=c, width=5); d.arc([x + s * .6, y + s * .15, x + s * 1.5, y + s * .9], -100, 110, fill=c, width=5); d.line([x - s * 1.3, y + s * 1.4, x + s * 1.3, y + s * 1.4], fill=c, width=5)
    f = lambda t: s - (s * .32) * t
    for a, b, col in fill: d.polygon([(x - f(a) + 7, y + s * 1.25 * a + 4), (x + f(a) - 7, y + s * 1.25 * a + 4), (x + f(b) - 7, y + s * 1.25 * b - 3), (x - f(b) + 7, y + s * 1.25 * b - 3)], fill=col)
w, h = 2048, 709; im, lay = board(w, h); d = ImageDraw.Draw(lay); K, M_, S_ = (150, 92, 52, 255), (222, 190, 150, 255), (246, 240, 226, 255)
d.text((w / 2, 62), "NASIL YAPILIR?", font=font(68), fill=ORG, anchor="mm"); d.line([520, 112, 1528, 112], fill=ORG, width=4)
cols = [("ESPRESSO", [(.55, 1, K)], ["1  Kolu al", "2  Değirmende doldur", "3  Makineye tak", "4  Altına fincan koy", "5  Düğmeye bas"]),
        ("LATTE", [(.12, .24, S_), (.24, .68, M_), (.68, 1, K)], ["1  Espresso yap", "2  Sürahiye süt koy", "3  Buharla: 55-65 derece", "4  Sütü fincana dök", "5  Üstüne resmini çiz!"]),
        ("CAPPUCCINO", [(.08, .5, S_), (.5, .75, M_), (.75, 1, K)], ["1  Espresso yap", "2  Sürahiye süt koy", "3  Buharla: 65-75 derece", "    (bol köpük)", "4  Dök ve çiz"]),
        ("TÜRK KAHVESİ", [(.1, .22, (176, 122, 78, 255)), (.22, 1, (92, 52, 30, 255))], ["1  Cezveye su, kahve, şeker", "2  Kuma göm", "3  Köpürünce hemen al", "4  Küçük fincana dök", "5  İç, falına bak"])]
for i, (t, f, st) in enumerate(cols):
    x = 262 + i * 508; d.text((x, 162), t, font=font(44), fill=YEL, anchor="mm"); cup(d, x - 12, 212, 58, f)
    for k, q in enumerate(st): d.text((x - 212, 348 + k * 56), q, font=font(31), fill=WHT, anchor="lm")
    if i: d.line([x - 254, 150, x - 254, 610], fill=(150, 160, 156, 255), width=3)
d.text((w / 2, 664), "sıcak su + espresso = americano      her kahve canını doldurur", font=font(32), fill=TEAL, anchor="mm"); finish(im, lay, "TahtaMenu")
w, h = 640, 985; im, lay = board(w, h); d = ImageDraw.Draw(lay); d.text((w / 2, 110), "KAOS", font=font(112), fill=ORG, anchor="mm"); d.text((w / 2, 212), "KAHVE", font=font(84), fill=WHT, anchor="mm"); cup(d, 305, 320, 118, [(.12, .3, S_), (.3, 1, K)])
for i, (t, c) in enumerate((("kendi kahveni", WHT), ("kendin yap", TEAL), ("silahını sırtına as", YEL), ("(H tuşu)", WHT))): d.text((w / 2, 590 + i * 88), t, font=font(54), fill=c, anchor="mm")
finish(im, lay, "TahtaDis")
