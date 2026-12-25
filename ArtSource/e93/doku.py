"""E93 dokuları: python doku.py . Yazı atlası (plaka, amblem, kadran, ekran, düğmeler), renk paleti, deri ve petek. Atlas yerleri atlas.json'a yazılır."""
import os, math, json, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(D, "../../Assets/KAOS/Features/E93/Textures"); W = "C:/Windows/Fonts/"
PLAKA = ("01", "NK", "402")   # yalnızca bu arabanın plakası; değişirse doku.py yeniden çalıştırılır
F = lambda b, ad="arialbd": ImageFont.truetype(W + ad + ".ttf", b)
N = 2048; A = Image.new("RGBA", (N, N), (0, 0, 0, 0)); yerler = {}; imlec = [8, 8, 0]
KAT = 2


def koy(ad, im):
    w, h = im.size
    if imlec[0] + w + 8 > N: imlec[0] = 8; imlec[1] += imlec[2] + 10; imlec[2] = 0
    assert imlec[1] + h < N, ad
    A.paste(im, (imlec[0], imlec[1])); yerler[ad] = [(imlec[0] + .5) / N, 1 - (imlec[1] + h - .5) / N, (imlec[0] + w - .5) / N, 1 - (imlec[1] + .5) / N]; imlec[0] += w + 10; imlec[2] = max(imlec[2], h)


def tuval(w, h, zemin=(0, 0, 0, 0)): im = Image.new("RGBA", (w * KAT, h * KAT), zemin); return im, ImageDraw.Draw(im)
def bit(ad, im): koy(ad, im.resize((im.width // KAT, im.height // KAT), Image.LANCZOS))
def yaz(d, x, y, s, f, r, a="mm"): d.text((x, y), s, font=f, fill=r, anchor=a)


def halka(im, s, cx, cy, r, a0, a1, f, renk):
    """Yazıyı yay üzerine dizer (derece, saat yönü, 0 üst)."""
    for i, h in enumerate(s):
        a = a0 + (a1 - a0) * i / max(1, len(s) - 1); t = Image.new("RGBA", (f.size * 2, f.size * 2)); ImageDraw.Draw(t).text((f.size, f.size), h, font=f, fill=renk, anchor="mm"); t = t.rotate(-a, resample=Image.BICUBIC); q = math.radians(a); im.alpha_composite(t, (int(cx + r * math.sin(q) - f.size), int(cy - r * math.cos(q) - f.size)))


def amblem():
    im, d = tuval(256, 256); c = 256; d.ellipse((2, 2, 510, 510), fill=(205, 208, 212, 255)); d.ellipse((12, 12, 500, 500), fill=(12, 12, 14, 255)); d.ellipse((118, 118, 394, 394), fill=(205, 208, 212, 255))
    for a, r in ((180, (36, 118, 200)), (270, (245, 246, 248)), (0, (36, 118, 200)), (90, (245, 246, 248))): d.pieslice((128, 128, 384, 384), a, a + 90, fill=(*r, 255))
    halka(im, "BMW", c, c, 190, -52, 52, F(92), (238, 240, 242, 255)); bit("amblem", im)
def m_rozet():
    im, d = tuval(192, 80)
    for i, r in enumerate(((90, 170, 225), (28, 50, 130), (205, 28, 34))): x = 8 + i * 44; d.polygon([(x + 44, 10), (x + 82, 10), (x + 38, 150), (x, 150)], fill=(*r, 255))
    x = 146; d.polygon([(x + 44, 10), (x + 100, 10), (x + 126, 80), (x + 180, 10), (x + 234, 10), (x + 190, 150), (x + 140, 150), (x + 166, 66), (x + 112, 138), (x + 92, 138), (x + 66, 60), (x + 40, 150), (x, 150)], fill=(214, 217, 222, 255)); bit("m", im)
def plaka():
    im, d = tuval(620, 132, (238, 239, 240, 255)); w, h = im.size; d.rectangle((0, 0, w - 1, h - 1), outline=(20, 20, 20, 255), width=8); d.rectangle((8, 8, 96, h - 9), fill=(22, 70, 190, 255)); yaz(d, 52, h - 52, "TR", F(46), (255, 255, 255, 255)); f = F(212, "bahnschrift")
    f.set_variation_by_axes([700, 78]) if hasattr(f, "set_variation_by_axes") else None
    s = "  ".join(PLAKA); yaz(d, (w + 100) / 2, h / 2 + 4, s, f, (16, 16, 18, 255)); bit("plaka", im)
def turbo(): im, d = tuval(256, 80); yaz(d, 256, 82, "Turbo", F(120, "segoescb" if os.path.exists(W + "segoescb.ttf") else "ariali"), (205, 24, 28, 255)); bit("turbo", im)


def kadran(ad, en, adim, kirmizi, birim, alt):
    im, d = tuval(420, 420); c = 420; R = 410; d.ellipse((c - R, c - R, c + R, c + R), fill=(9, 10, 12, 255)); d.ellipse((c - R, c - R, c + R, c + R), outline=(150, 153, 158, 255), width=9)
    p = lambda a, r: (c + r * math.cos(math.radians(a)), c - r * math.sin(math.radians(a))); say = int(en / adim); ince = 5 if ad == "devir" else 4
    if kirmizi: d.arc((c - 372, c - 372, c + 372, c + 372), -(220 - 260 * kirmizi / en), 40, fill=(200, 28, 22, 255), width=20)
    for i in range(say * ince + 1):
        a = 220 - 260 * i / (say * ince); b = i % ince == 0; d.line([p(a, 330 if b else 352), p(a, 384)], fill=(240, 243, 246, 255), width=11 if b else 5)
        if b: v = i // ince * adim; yaz(d, *p(a, 276), str(int(v)), F(62 if en < 20 else 50), (240, 243, 246, 255))
    yaz(d, c, c - 118, birim, F(34, "arial"), (200, 204, 210, 255))
    # küçük alt gösterge: yakıt ya da yağ sıcaklığı
    d.arc((c - 150, c + 90, c + 150, c + 390), 180, 360, fill=(220, 224, 228, 255), width=5)
    for i in range(5): a = math.radians(180 - i * 45); d.line([(c + 150 * math.cos(a), c + 240 - 150 * math.sin(a)), (c + (122 if i % 2 == 0 else 134) * math.cos(a), c + 240 - (122 if i % 2 == 0 else 134) * math.sin(a))], fill=(220, 224, 228, 255), width=7)
    [yaz(d, c + x, c + 262, s, F(34), (220, 224, 228, 255)) for x, s in zip((-138, 0, 138), alt)]; bit(ad, im)


def ekran():
    im, d = tuval(560, 236, (8, 14, 24, 255)); w, h = im.size; random.seed(4)
    for i in range(26): x, y = random.randrange(w * 6 // 10), random.randrange(70, h - 60); d.rectangle((x, y, x + random.randrange(40, 130), y + random.randrange(30, 80)), fill=(20, 32 + i % 5 * 3, 46, 255))
    for q, r, k in (([(0, 380), (180, 330), (330, 250), (480, 200), (690, 120)], (196, 160, 60), 16), ([(120, 60), (190, 200), (330, 250), (400, 420)], (110, 126, 140), 11), ([(0, 180), (260, 170), (460, 60)], (90, 104, 118), 8), ([(520, 60), (480, 200), (560, 430)], (90, 104, 118), 8)): d.line(q, fill=(*r, 255), width=k, joint="curve")
    d.line([(330, 420), (330, 250), (480, 200)], fill=(60, 140, 255, 255), width=14, joint="curve"); d.polygon([(330, 300), (306, 352), (330, 340), (354, 352)], fill=(255, 255, 255, 255)); d.rectangle((0, 0, w, 54), fill=(24, 34, 52, 255)); yaz(d, 24, 28, "Navigasyon", F(34, "arial"), (235, 240, 246, 255), "lm"); yaz(d, w - 24, 28, "20:26", F(34), (235, 240, 246, 255), "rm")
    d.rectangle((700, 54, w, h - 50), fill=(14, 22, 36, 255)); [yaz(d, 722, 104 + i * 62, s, F(32, "arial"), r, "lm") for i, (s, r) in enumerate((("Gazimağusa", (255, 200, 90, 255)), ("DAÜ Kampüsü", (225, 232, 240, 255)), ("1,2 km", (225, 232, 240, 255)), ("Varış 20:31", (170, 180, 194, 255)), ("FM 98.4", (120, 180, 255, 255))))]
    d.rectangle((0, h - 50, w, h), fill=(24, 34, 52, 255)); yaz(d, w // 2, h - 25, "335i Cabrio", F(28, "arial"), (200, 208, 218, 255)); bit("ekran", im)


def dugme(d, x, y, w, h, s="", b=26, r=(226, 229, 233, 255), isik=None): d.rounded_rectangle((x, y, x + w, y + h), 10, fill=(34, 35, 38, 255), outline=(12, 12, 13, 255), width=5); s and yaz(d, x + w / 2, y + h / 2, s, F(b), r); isik and d.rectangle((x + w / 2 - 14, y + h - 12, x + w / 2 + 14, y + h - 6), fill=isik)
def radyo():
    im, d = tuval(560, 176, (20, 21, 23, 255)); d.rounded_rectangle((150, 14, 970, 60), 12, fill=(6, 6, 7, 255)); d.rectangle((180, 34, 940, 40), fill=(40, 41, 44, 255)); [dugme(d, 150 + i * 138, 236, 128, 84, str(i + 1), 40) for i in range(6)]; [dugme(d, 150 + i * 207, 92, 196, 62, s, 30) for i, s in enumerate(("FM", "AM", "CD", "AUX"))]; dugme(d, 150, 166, 404, 58, "◄  ►", 30); dugme(d, 562, 166, 408, 58, "MENU", 30)
    d.ellipse((24, 120, 136, 232), fill=(52, 54, 58, 255), outline=(170, 173, 178, 255), width=8); dugme(d, 990, 92, 116, 90, "▲", 40); dugme(d, 990, 214, 116, 90, "TP", 32); bit("radyo", im)
def klima():
    im, d = tuval(560, 150, (20, 21, 23, 255)); d.rounded_rectangle((330, 22, 790, 104), 10, fill=(10, 6, 3, 255)); yaz(d, 420, 63, "21.5", F(56), (255, 140, 40, 255)); yaz(d, 700, 63, "21.5", F(56), (255, 140, 40, 255)); yaz(d, 560, 63, "AUTO", F(28), (255, 140, 40, 255))
    [dugme(d, 330 + i * 117, 124, 108, 66, s, 26, isik=q) for i, (s, q) in enumerate((("A/C", (255, 150, 40, 255)), ("MAX", None), ("OFF", None), ("REST", None)))]; [dugme(d, 330 + i * 156, 206, 148, 66, s, 28) for i, s in enumerate(("−", "FAN", "+"))]; [dugme(d, x, y, 74, 74, s, 26, q) for x, y, s, q in ((14, 20, "≡", (255, 120, 40, 255)), (14, 200, "▒", (226, 229, 233, 255)), (1032, 20, "≡", (255, 120, 40, 255)), (1032, 200, "▓", (226, 229, 233, 255)))]; bit("klima", im)
def ufaklar():
    im, d = tuval(128, 128); d.ellipse((4, 4, 252, 252), fill=(150, 153, 158, 255)); d.ellipse((16, 16, 240, 240), fill=(26, 27, 30, 255)); yaz(d, 128, 96, "START", F(46), (236, 238, 240, 255)); yaz(d, 128, 146, "ENGINE", F(38), (236, 238, 240, 255)); yaz(d, 128, 192, "STOP", F(42), (236, 238, 240, 255)); bit("start", im)
    im, d = tuval(150, 96, (24, 25, 27, 255)); dugme(d, 10, 14, 86, 74, "+", 60); dugme(d, 10, 102, 86, 74, "−", 60); dugme(d, 106, 14, 86, 74, "▲", 40); dugme(d, 106, 102, 86, 74, "▼", 40); dugme(d, 202, 14, 86, 162, "☏" if False else "R/T", 30); bit("dirdugme", im)
    im, d = tuval(96, 160); [yaz(d, 60, 40 + i * 78, s, F(56), (236, 238, 240, 255) if s != "D" else (255, 140, 40, 255)) for i, s in enumerate("PRND")]; yaz(d, 140, 274, "M/S", F(36), (200, 204, 210, 255)); bit("vites", im)
    im, d = tuval(240, 64, (6, 7, 9, 255)); yaz(d, 24, 40, "148 362 km", F(44), (255, 140, 50, 255), "lm"); yaz(d, 24, 94, "+31.0°C   D", F(40), (255, 140, 50, 255), "lm"); bit("lcd", im)
    im, d = tuval(512, 256); [d.line([(10, 18 + i * 34), (1014, 18 + i * 34)], fill=(120, 84, 60, 190), width=4) for i in range(15)]; [d.rectangle((x, 14, x + 14, 500), fill=(120, 84, 60, 190)) for x in (4, 1006)]; bit("rezistans", im)
    im, d = tuval(320, 90); yaz(d, 320, 90, "BMW 335i", F(120), (200, 204, 210, 255)); bit("motoryazi", im)
    im, d = tuval(300, 70); yaz(d, 300, 70, "TWIN TURBO  •  6", F(60), (200, 204, 210, 255)); bit("motoryazi2", im)
    im, d = tuval(160, 100, (238, 196, 30, 255)); d.rectangle((6, 6, 313, 193), outline=(10, 10, 10, 255), width=8); yaz(d, 160, 70, "DİKKAT", F(56), (10, 10, 10, 255)); yaz(d, 160, 136, "SICAK YÜZEY", F(36), (10, 10, 10, 255)); bit("uyari", im)
    im, d = tuval(180, 110, (240, 240, 238, 255)); [d.rectangle((14, 20 + i * 22, 14 + (300 if i % 3 else 200), 28 + i * 22), fill=(60, 60, 64, 255)) for i in range(8)]; bit("etiket", im)
    im, d = tuval(128, 128, (18, 18, 19, 255)); [d.ellipse((x * 16 + (y % 2) * 8 + 3, y * 14 + 3, x * 16 + (y % 2) * 8 + 11, y * 14 + 11), fill=(3, 3, 3, 255)) for x in range(-1, 17) for y in range(19)]; bit("hoparlor", im)
    im, d = tuval(200, 60, (20, 21, 23, 255)); [dugme(d, 6 + i * 98, 10, 92, 98, s, 30) for i, s in enumerate(("DTC", "PDC", "▲", "❄" if False else "M"))]; bit("konsol", im)
    im, d = tuval(256, 24, (9, 10, 12, 255)); [d.ellipse((30 + i * 58, 12, 54 + i * 58, 36), fill=r) for i, r in enumerate([(40, 170, 80, 255), (40, 90, 220, 255)] + [(60, 26, 20, 255)] * 6)]; bit("uyarilambasi", im)


# ad: (r, g, b, metal, parlaklık)
PALET = dict(
    SiyahParlak=(6, 6, 7, 0, .92), Derz=(5, 5, 6, 0, .1), Izgara=(5, 5, 6, 0, .55), PlastikSiyah=(24, 24, 26, 0, .35), Siyah=(18, 18, 20, 0, .3), Fitil=(12, 12, 13, 0, .45), AltKaplama=(17, 17, 18, 0, .12), Lastik=(25, 25, 27, 0, .16), LastikYan=(33, 33, 35, 0, .26),
    Krom=(226, 229, 233, 1, .93), KromKoyu=(120, 123, 128, 1, .86), Aluminyum=(186, 189, 194, 1, .62), Jant=(188, 191, 196, .75, .74), JantIc=(96, 98, 102, .7, .5), JantKoyu=(52, 54, 58, .6, .5), Disk=(120, 121, 124, .9, .62), Kaliper=(176, 18, 20, 0, .72), Ayna=(140, 176, 206, 1, .97),
    FarIc=(30, 31, 34, .2, .72), Reflektor=(150, 154, 160, 1, .82), Mercek=(150, 170, 190, .3, .97), Halka=(240, 246, 252, .1, .9), Sinyal=(236, 130, 24, 0, .8), StopIc=(118, 8, 12, 0, .8), StopParlak=(196, 16, 18, 0, .9), StopKoyu=(40, 6, 8, 0, .85), StopUst=(120, 8, 10, 0, .9), GeriVites=(58, 20, 24, 0, .85),
    Yumusak=(27, 27, 29, 0, .24), Doseme=(20, 20, 22, 0, .06), Hali=(24, 24, 26, 0, .02), Tavan=(166, 160, 152, 0, .05), TavanKoyu=(52, 50, 49, 0, .1), Dikis=(120, 60, 40, 0, .2), Kemer=(20, 20, 22, 0, .3), Dugme=(38, 39, 42, 0, .42), PlastikGri=(74, 76, 80, 0, .35), PlakaYuva=(9, 9, 10, 0, .5),
    Motor=(22, 22, 24, 0, .38), MotorMetal=(142, 145, 150, .85, .5), MotorKoyu=(48, 49, 52, .5, .4), Hortum=(15, 15, 16, 0, .4), Bakir=(150, 84, 48, .9, .5), Depo=(208, 204, 190, 0, .45), Mavi=(30, 110, 200, 0, .7), Kirmizi=(186, 24, 26, 0, .6), Sari=(240, 184, 30, 0, .6), Beyaz=(236, 238, 240, 0, .5), Ten=(238, 196, 164, 0, .3), Yesil=(40, 140, 70, 0, .5),
    CamOpak=(16, 20, 25, .1, .94), Kagit=(120, 116, 200, 0, .2), Turuncu=(240, 120, 24, 0, .5), Egzoz=(200, 203, 208, 1, .85), EgzozIc=(20, 18, 17, .3, .2), Folyo=(170, 172, 176, .9, .55))


def palet():
    n = 8; k = 16; a = Image.new("RGB", (n * k, n * k)); m = Image.new("RGBA", (n * k, n * k)); d, e = ImageDraw.Draw(a), ImageDraw.Draw(m); assert len(PALET) <= n * n, len(PALET)
    for i, (ad, (r, g, b, me, pr)) in enumerate(PALET.items()): x, y = i % n * k, (n - 1 - i // n) * k; d.rectangle((x, y, x + k, y + k), fill=(r, g, b)); e.rectangle((x, y, x + k, y + k), fill=(int(me * 255), 0, 0, int(pr * 255)))
    a.save(H + "/E93_Palet.png"); m.save(H + "/E93_Palet_Metal.png"); return {ad: [(i % n + .5) / n, (i // n + .5) / n] for i, ad in enumerate(PALET)}


def deri(n=512, say=900):
    """Döşenebilir deri: rastgele hücrelerin sınırları çukur. Yükseklikten normal çıkarılır."""
    import numpy as np; r = np.random.default_rng(7); p = r.random((say, 2)); p = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); p = p[((p > -.08) & (p < 1.08)).all(1)]
    y, x = np.mgrid[0:n, 0:n] / n; d1, d2 = np.full((n, n), 9.), np.full((n, n), 9.)
    for q in p: d = np.hypot(x - q[0], y - q[1]); k = d < d1; d2 = np.where(k, d1, np.minimum(d2, d)); d1 = np.where(k, d, d1)
    h = np.clip((d2 - d1) * say ** .5 * 1.6, 0, 1) ** .6; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.1, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.1; L = np.sqrt(gx * gx + gy * gy + 1); nr = np.stack([-gx / L, gy / L, 1 / L], 2)
    Image.fromarray(((nr * .5 + .5) * 255).astype("uint8")).save(H + "/E93_Deri_Normal.png"); g = (h * 40 + 215)[..., None]; [Image.fromarray(np.clip(g * np.array(c) / 255, 0, 255).astype("uint8")).save(H + f"/E93_{ad}.png") for ad, c in (("Deri", (128, 58, 38)), ("DeriSiyah", (30, 29, 29)))]


def petek(n=256):
    im = Image.new("RGB", (n * 2, n * 2), (30, 30, 32)); d = ImageDraw.Draw(im); a = n * 2 / 2; b = n * 2 / 2
    for i in range(-1, 4):
        for j in range(-1, 4): cx, cy = i * a / 1 + (j % 2) * a / 2, j * b / 1 * .5; r = a * .29; d.polygon([(cx + r * 1.0 * math.cos(math.radians(60 * k)), cy + r * .92 * math.sin(math.radians(60 * k))) for k in range(6)], fill=(1, 1, 2))
    im.resize((n, n), Image.LANCZOS).save(H + "/E93_Petek.png")


amblem(); m_rozet(); plaka(); turbo(); kadran("hiz", 260, 20, 0, "km/h", ("E", "½", "F")); kadran("devir", 8, 1, 7, "1/min x1000", ("70", "120", "160")); ekran(); radyo(); klima(); ufaklar()
A.save(H + "/E93_Yazi.png"); json.dump(dict(yazi=yerler, palet=palet()), open(D + "/atlas.json", "w"), indent=0); deri(); petek(); print("tamam", imlec)
