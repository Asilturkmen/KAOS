"""Zemin ve ağaç dokuları: python kampus_zemin_doku.py <çıktı klasörü> [zemin|agac]. Hepsi kodla çizilir."""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as N
C = sys.argv[1]; NE = sys.argv[2] if len(sys.argv) > 2 else "hepsi"; os.makedirs(C, exist_ok=True); R = np.random.default_rng(11); rr = random.Random(5)
def gurultu(n, olcek, okt=4):
    f = np.fft.fftfreq(n) * n; q = np.hypot(*np.meshgrid(f, f)); g = np.zeros((n, n))
    for o in range(okt):
        k = olcek * 2 ** o; g += np.real(np.fft.ifft2(np.fft.fft2(R.standard_normal((n, n))) * np.exp(-((q - k) / (k * .5)) ** 2))) * .55 ** o * n / k
    g -= g.mean(); g /= g.std() * 5; return np.clip(g + .5, 0, 1)
def kaydet(a, ad): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(C, ad)); print(ad, a.shape)
def normal(h, guc, ad):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * guc; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * guc; n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); kaydet(n * 127.5 + 127.5, ad)
col = lambda *c: np.array(c, float)
mix = lambda a, b, k: a + (b - a) * k[..., None]
def cizgiler(n, say, boy, renkler, aci=None, kal=1, bul=.4, taban=None):
    """Dikişsiz ince fırça çizgileri (ot)."""
    im = taban.copy(); d = ImageDraw.Draw(im)
    for _ in range(say):
        x, y = rr.random() * n, rr.random() * n; a = (rr.random() * math.tau) if aci is None else math.radians(aci + rr.gauss(0, 24)); L = boy * rr.uniform(.5, 1.3); c = tuple(int(v + rr.uniform(-9, 9)) for v in rr.choice(renkler)); dx, dy = math.cos(a) * L, -math.sin(a) * L
        for ox in (-n, 0, n):
            for oy in (-n, 0, n):
                if -L < x + ox < n + L and -L < y + oy < n + L: d.line([(x + ox, y + oy), (x + ox + dx, y + oy + dy)], fill=c, width=kal)
    return im.filter(ImageFilter.GaussianBlur(bul)) if bul else im
if NE in ("hepsi", "zemin"):
    n = 1024
    # asfalt, 4 m
    g = gurultu(n, 3); f = gurultu(n, 60, 3); t = R.random((n, n)); t = N.gaussian_filter(t, .8, mode="wrap"); t = (t - t.mean()) / t.std(); a = mix(np.zeros((n, n, 3)) + col(98, 100, 104), col(122, 121, 119), g * .7) + (t * 5 + (f - .5) * 22)[..., None]; a[t > 2.3] += 26; kaydet(a, "Asfalt.png"); normal(t * .5 + f * 2, .35, "Asfalt_N.png")
    # kilit parke, 2 m: 20 x 10 cm şaşırtmalı
    def parke(sx, sy, der, yatay=True):
        """sx, sy: satır/sütun sayısı. Taş numarası, derz uzaklığı."""
        y, x = np.mgrid[0:n, 0:n] / n; r = np.floor(y * sy); xx = x * sx + (r % 2) * .5; k = np.floor(xx) % sx; u, v = xx % 1, (y * sy) % 1; d = np.minimum(np.minimum(u, 1 - u) / sx, np.minimum(v, 1 - v) / sy) * n; return (r * sx + k).astype(int), d
    no, d = parke(10, 20, 3); g = gurultu(n, 4); f = gurultu(n, 70, 2); r1 = R.random(400)[no]; r2 = R.random(400)[no]; derz = np.clip((d - 1.2) / 2.2, 0, 1); ton = .90 + r1 * .16 + (f - .5) * .16 + (g - .5) * .14
    notr = (np.zeros((n, n, 3)) + 222) * ton[..., None]; notr = mix(col(120, 112, 100) * np.ones((n, n, 3)), notr, derz); kaydet(notr, "ParkeNotr.png")
    p = mix(np.zeros((n, n, 3)) + col(196, 184, 160), col(178, 170, 156), r2) ; p = mix(p, col(190, 158, 136), (r2 > .93) * .6); p = p * ton[..., None]; p = mix(col(118, 106, 88) * np.ones((n, n, 3)), p, derz); kaydet(p, "Parke.png"); normal(np.clip(d / 5, 0, 1) * 3 + r1 * .5 + f * .8, .55, "Parke_N.png")
    # açık taş döşeme, 2.4 m: 60 x 30
    no, d = parke(4, 8, 3); r1 = R.random(64)[no]; g = gurultu(n, 5); t = mix(np.zeros((n, n, 3)) + col(228, 214, 182), col(210, 196, 166), r1) * (.93 + g * .14 + (f - .5) * .06)[..., None]; t = mix(col(160, 146, 118) * np.ones((n, n, 3)), t, np.clip((d - .8) / 1.6, 0, 1)); kaydet(t, "TasDoseme.png")
    # bordür: x kesit (0..1), y boyunca 1.4 m
    y, x = np.mgrid[0:512, 0:128]; g2 = gurultu(512, 8)[:, :128]; k = np.where((y < 256)[..., None], col(236, 234, 226), col(44, 45, 48)) * (.86 + g2 * .24)[..., None]; e = np.minimum(np.abs(y - 256), np.minimum(y, 512 - y)); k = mix(k, col(120, 116, 108), np.clip(1 - e / 5, 0, 1) * .8); as_ = N.gaussian_filter((R.random((512, 128)) > .985).astype(float), 1.6, mode="wrap") * 5; k = mix(k, col(140, 134, 124), np.clip(as_, 0, .55)); kaydet(k, "Bordur.png")
    k = np.zeros((512, 128, 3)) + col(196, 188, 172); k *= (.84 + g2 * .26)[..., None]; k = mix(k, col(126, 118, 104), np.clip(1 - np.minimum(np.abs(y - 256), np.minimum(y, 512 - y)) / 4, 0, 1) * .8); kaydet(k, "BordurBeton.png")
    # toprak örtüsü, hepsi 4 m
    def ot(taban, koyu, renkler, say, boy, ad, kal=2):
        g = gurultu(n, 3); f = gurultu(n, 24); b = mix(np.zeros((n, n, 3)) + taban, koyu, np.clip(g * .7 + f * .4, 0, 1)); im = cizgiler(n, say, boy, renkler, None, kal, .6, Image.fromarray(b.clip(0, 255).astype(np.uint8))); kaydet(np.asarray(im, float), ad)
    ot(col(104, 146, 62), col(72, 114, 44), [(128, 172, 74), (96, 140, 56), (84, 128, 48), (150, 184, 88), (112, 156, 60)], 15000, 26, "Cim.png")
    ot(col(164, 154, 98), col(128, 122, 70), [(190, 180, 118), (150, 142, 84), (134, 146, 74), (204, 192, 136), (116, 132, 60)], 11000, 24, "KuruOt.png")
    def toprak(c1, c2, c3, tas, ad):
        g = gurultu(n, 3); f = gurultu(n, 40, 3); b = mix(np.zeros((n, n, 3)) + c1, c2, g); b *= (.88 + f * .24)[..., None]; lab = N.gaussian_filter(R.standard_normal((n, n)), 5, mode="wrap"); lab /= lab.std(); m = np.clip((lab - 2.0) * 4, 0, 1); b = mix(b, c3, m * tas); golge = np.roll(m, (3, 3), (0, 1)) * (1 - m); b *= (1 - golge * .35 * tas)[..., None]; kaydet(b, ad)
    toprak(col(172, 108, 76), col(148, 90, 62), col(200, 152, 118), .8, "KirmiziToprak.png"); toprak(col(200, 176, 136), col(178, 152, 112), col(222, 206, 174), .9, "AcikToprak.png")
    # sahalar
    y, x = np.mgrid[0:n, 0:n]; f = gurultu(n, 60, 3); s = N.gaussian_filter1d(((x // 512) % 2).astype(float), 3, axis=1, mode="wrap"); a = mix(np.zeros((n, n, 3)) + col(92, 148, 58), col(114, 170, 74), s) * (.9 + f * .2)[..., None]; kaydet(a, "SahaCim.png")
    ince = R.standard_normal((n, n)); ince = N.gaussian_filter(ince, .9, mode="wrap"); ince /= ince.std(); g = gurultu(n, 3); kaydet((np.zeros((n, n, 3)) + 214) * (1 + ince * .045 + (g - .5) * .16)[..., None], "SahaNotr.png")
    g = gurultu(n, 6); y, x = np.mgrid[0:n, 0:n] / n; dal = np.sin((y * 18 + (g - .5) * 5) * math.tau) * .5 + .5; k = mix(np.zeros((n, n, 3)) + col(228, 204, 152), col(204, 178, 126), dal * .5 + g * .4) * (1 + ince * .03)[..., None]; kaydet(k, "Kum.png")
if NE in ("hepsi", "agac"):
    # yaprak atlası: 4 x 4 kutu, her kutu 512 (2 kat büyük çizilir)
    H, SS = 512, 2; B = H * SS; atlas = Image.new("RGBA", (H * 4, H * 4))
    def bitir(im, i, taban):
        im = im.resize((H, H), Image.LANCZOS); a = np.asarray(im).astype(float); m = a[..., 3:] / 255; dolu = a[..., 3] > 128
        idx = N.distance_transform_edt(~dolu, return_distances=False, return_indices=True); rgb = a[..., :3][tuple(idx)] if dolu.any() else a[..., :3]; o = np.concatenate([np.where(m > .6, a[..., :3], rgb), a[..., 3:]], -1); atlas.paste(Image.fromarray(o.astype(np.uint8), "RGBA"), (i % 4 * H, i // 4 * H))
    def yaprak(d, x, y, a, L, w, c, damar=True):
        dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx; p = [(x + dx * L * t + nx * w * k, y + dy * L * t + ny * w * k) for t, k in ((0, .12), (.25, .85), (.5, 1), (.78, .6), (1, 0), (.78, -.6), (.5, -1), (.25, -.85), (0, -.12))]; d.polygon(p, fill=c); 
        if damar: d.polygon([p[0], p[1], p[2], p[3], p[4], (x + dx * L * .5, y + dy * L * .5)], fill=tuple(min(255, int(v * 1.10)) for v in c[:3]) + (255,))
    ton = lambda c, s=.16: tuple(int(max(0, min(255, v * k))) for k in [1 + rr.uniform(-s, s)] for v in c) + (255,)
    yeni = lambda: (lambda im: (im, ImageDraw.Draw(im)))(Image.new("RGBA", (B, B)))
    def kume(renkler, say, L, w, yay_=1.0, dal=(96, 78, 56), merkez=(.5, .52), sik=.42):
        """Yuvarlak yaprak öbeği: dıştan içe, içteki koyu dıştaki açık."""
        im, d = yeni()
        for i in range(9): a = rr.random() * math.tau; r = B * sik * rr.uniform(.5, .95); d.line([(B * merkez[0], B * merkez[1]), (B * merkez[0] + math.cos(a) * r, B * merkez[1] + math.sin(a) * r)], fill=dal + (255,), width=7)
        for i in range(say):
            k = i / say; r = B * sik * math.sqrt(rr.random()) * (1.0 - .25 * k); a = rr.random() * math.tau; c = renkler[min(len(renkler) - 1, int(k * len(renkler)))]; yaprak(d, B * merkez[0] + math.cos(a) * r, B * merkez[1] + math.sin(a) * r, a + rr.gauss(0, .7) * yay_, L * rr.uniform(.7, 1.25), w * rr.uniform(.8, 1.2), ton(c))
        return im
    bitir(kume([(40, 74, 34), (56, 98, 42), (76, 124, 52), (100, 150, 64)], 420, 118, 27), 0, None)          # 0 ficus
    bitir(kume([(82, 98, 70), (106, 122, 88), (134, 150, 110), (166, 178, 138)], 560, 104, 11), 1, None)      # 1 zeytin
    # 2-3 yalancı karabiber: aşağı sarkan teller
    for q in (2, 3):
        im, d = yeni()
        for i in range(46):
            x = B * rr.uniform(.06, .94); y = B * rr.uniform(.0, .30); L = B * rr.uniform(.34, .72) * (1 - abs(x / B - .5) * .7); fa = rr.uniform(0, 6); kk = i / 46; c = [(72, 100, 46), (96, 128, 58), (122, 154, 74), (148, 178, 96)][int(kk * 4)]; on = (x, y); s = 0; eg = rr.uniform(-.10, .10)
            while s < L:
                yy = y + s; xx = x + math.sin(fa + s / B * 7) * 22 + (x - B / 2) * .10 * s / L + eg * s; d.line([on, (xx, yy)], fill=(122, 104, 66, 255), width=4); on = (xx, yy); u = (1 - .6 * (s / L) ** 1.5) * 46
                for sg in (-1, 1):
                    if rr.random() < .9: yaprak(d, xx, yy, math.pi / 2 + sg * rr.uniform(.5, 1.05), u * rr.uniform(.7, 1.2), 5.2, ton(c, .12), False)
                s += 15
        bitir(im, q, None)
    # 4 çam iğne öbeği
    im, d = yeni()
    for i in range(46):
        a0 = rr.random() * math.tau; r = B * .36 * math.sqrt(rr.random()); cx, cy = B * .5 + math.cos(a0) * r, B * .52 + math.sin(a0) * r; c = [(38, 66, 38), (52, 86, 46), (70, 110, 56), (92, 134, 70)][int(i / 46 * 4)]; yon_ = rr.uniform(-2.6, -.5)
        for j in range(44): a = yon_ + rr.gauss(0, .85); L = rr.uniform(70, 128); d.line([(cx, cy), (cx + math.cos(a) * L, cy + math.sin(a) * L)], fill=ton(c, .15), width=5)
    bitir(im, 4, None)
    # 5 servi / casuarina: yukarı bakan pul yaprak
    im, d = yeni()
    for i in range(420):
        k = i / 420; r = B * .42 * math.sqrt(rr.random()) * (1 - .2 * k); a0 = rr.random() * math.tau; x, y = B * .5 + math.cos(a0) * r, B * .55 + math.sin(a0) * r; c = [(32, 58, 38), (44, 76, 46), (60, 96, 54), (80, 118, 66)][int(k * 4)]
        for j in range(5): yaprak(d, x, y, -math.pi / 2 + rr.gauss(0, .4), rr.uniform(46, 84), 9, ton(c, .12), False)
    bitir(im, 5, None)
    # 6 yelpaze palmiye yaprağı: sap altta ortada
    im, d = yeni(); cx, cy = B * .5, B * .62; d.line([(cx, B), (cx, cy)], fill=(134, 146, 78, 255), width=20)
    for i in range(34):
        a = math.radians(-215 + 250 * i / 33); L = B * (.56 - .09 * abs(math.sin((a + math.pi / 2) / 2)) + rr.uniform(-.02, .02)); c = (92, 134, 62) if i % 2 else (112, 154, 76); n1 = .055; p = [(cx + math.cos(a - n1) * L * .55, cy + math.sin(a - n1) * L * .55), (cx, cy), (cx + math.cos(a + n1) * L * .55, cy + math.sin(a + n1) * L * .55), (cx + math.cos(a) * L, cy + math.sin(a) * L + 14)]; d.polygon(p, fill=ton(c, .1)); d.line([(cx, cy), p[3]], fill=(144, 178, 96, 255), width=3)
    bitir(im, 6, None)
    # 7 kuru palmiye eteği
    im, d = yeni()
    for i in range(260): x = B * rr.uniform(.04, .96); y = B * rr.uniform(0, .35); L = B * rr.uniform(.35, .62); a = math.pi / 2 + rr.gauss(0, .16); yaprak(d, x, y, a, L, 12, ton(rr.choice([(150, 112, 70), (174, 136, 88), (126, 92, 58), (190, 156, 106)]), .1), False)
    bitir(im, 7, None)
    # 8 çalı, 9 begonvil, 10 sardunya / kır çiçeği, 11 kuru ot
    bitir(kume([(52, 84, 40), (70, 108, 50), (92, 134, 62), (116, 158, 78)], 520, 74, 20), 8, None)
    im = kume([(52, 84, 40), (66, 102, 48), (176, 40, 120), (214, 62, 150), (238, 104, 178)], 520, 62, 24); bitir(im, 9, None)
    im, d = yeni()
    for i in range(170): x = B * rr.uniform(.12, .88); yaprak(d, x, B * .99, -math.pi / 2 + rr.gauss(0, .3), B * rr.uniform(.3, .7), 9, ton(rr.choice([(84, 128, 52), (106, 150, 66), (70, 110, 46)])), False)
    for i in range(46):
        x, y, q = B * rr.uniform(.12, .88), B * rr.uniform(.22, .6), rr.choice([(226, 66, 58), (244, 170, 60), (240, 236, 226)])
        for j in range(6): yaprak(d, x, y, j * math.tau / 6, 28, 13, ton(q, .06), False)
    bitir(im, 10, None)
    im, d = yeni()
    for i in range(210): x = B * rr.uniform(.1, .9); yaprak(d, x, B * .995, -math.pi / 2 + rr.gauss(0, .32) + (x / B - .5) * .7, B * rr.uniform(.3, .85), 7, ton(rr.choice([(196, 176, 112), (170, 152, 90), (146, 148, 78), (214, 196, 134), (120, 140, 66)])), False)
    bitir(im, 11, None)
    # 12 hurma (tüylü) yaprak: sap altta
    im, d = yeni(); 
    for t in range(64):
        k = t / 63; y = B * (.98 - .92 * k); x = B * .5; L = B * .40 * math.sin(min(1, .2 + k * 1.25) * math.pi * .62) * (1 - .75 * k ** 4)
        for sg in (-1, 1): yaprak(d, x, y, -math.pi / 2 + sg * (1.05 - .45 * k), L, 11, ton((104, 138, 78) if sg > 0 else (86, 120, 66), .1), False)
    d.line([(B * .5, B), (B * .5, B * .06)], fill=(150, 156, 96, 255), width=12); bitir(im, 12, None)
    atlas.save(os.path.join(C, "Yaprak.png")); on = Image.new("RGB", atlas.size, (150, 170, 190)); on.paste(atlas, (0, 0), atlas); on.resize((1024, 1024)).save(sys.argv[3] if len(sys.argv) > 3 else os.path.join(C, "../_yaprak.png")); print("Yaprak.png")
    # gövde kabuğu: sol yarı ağaç, sağ yarı palmiye
    n = 512; g = gurultu(n, 3, 2); y, x = np.mgrid[0:n, 0:n] / n; ciz = np.abs(np.sin((x * 11 + (g - .5) * 1.5) * math.pi)) ** .45; f = gurultu(n, 40, 2); a = mix(np.zeros((n, n, 3)) + col(122, 102, 84), col(172, 152, 128), np.clip(ciz * .8 + (f - .5) * .5, 0, 1)); kaydet(a, "Kabuk.png")
    r = np.floor(y * 14); u = (x * 7 + (r % 2) * .5) % 1; v = (y * 14) % 1; pul = np.clip(1 - np.abs(u - .5) * 2 - v * .55 + .3, 0, 1); a = mix(np.zeros((n, n, 3)) + col(84, 68, 54), col(150, 126, 100), pul * (.75 + f * .3)); kaydet(a, "PalmiyeGovde.png")
