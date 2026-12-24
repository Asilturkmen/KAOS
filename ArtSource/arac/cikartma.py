"""Araçların tek dokusu (Arac.png): sol altta renk paleti, gerisinde logo, yazı, plaka, gösterge. Alfa kanalı parlaklıktır.
    python -X utf8 cikartma.py <çıktı.png>          aynı klasöre cikartma.json (yerler) yazar"""
import json, math, os, re, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); N = 2048
src = open(os.path.join(D, "kaporta.py"), encoding="utf8").read(); a_ = src.index("RENK = dict("); RENK = eval(src[a_ + 7:src.index("\nIZGARA", a_)]); K = 8; assert len(RENK) <= K * K, len(RENK)
im = Image.new("RGBA", (N, N), (128, 128, 128, 60)); q = ImageDraw.Draw(im); k = N // 4 // K
for i, (r, g, b, p) in enumerate(RENK.values()): x, y = i % K * k, N - (i // K + 1) * k; q.rectangle([x, y, x + k - 1, y + k - 1], fill=(r, g, b, int(p * 255)))
YER = {}; F = "C:/Windows/Fonts/"
def yazitipi(ad, boy): return ImageFont.truetype(F + ad, boy)
def koy(ad, w, h, zemin, ciz, pay=4, olcek=3):
    """Raf raf yerleştirir. ciz(resim, çizici, w, h) büyütülmüş tuvale çizer."""
    global rx, ry, rh
    if rx + w + pay > N: rx, ry, rh = (0 if ry + rh + pay < N * 3 // 4 else N // 4 + 8), ry + rh + pay, 0
    if ry + h > N * 3 // 4 and rx < N // 4 + 8: rx = N // 4 + 8
    z = RENK[zemin] if isinstance(zemin, str) else zemin; W, H = w * olcek, h * olcek; a = Image.new("RGBA", (W, H), (*z[:3], 255)); ciz(a, ImageDraw.Draw(a), W, H); a = a.resize((w, h), Image.LANCZOS); a.putalpha(int(z[3] * 255))
    buy = Image.new("RGBA", (w + 2 * pay, h + 2 * pay)); buy.paste(a.resize((w + 2 * pay, h + 2 * pay)), (0, 0)); buy.paste(a, (pay, pay)); im.paste(buy, (rx, ry)); X, Y = rx + pay, ry + pay; assert Y + h <= N, ad; YER[ad] = [X / N, 1 - (Y + h) / N, (X + w) / N, 1 - Y / N, w / h]; rx += w + 2 * pay; rh = max(rh, h + 2 * pay)
rx = ry = rh = 0
def sigdir(q_, metin, font, W, H, x=.5, y=.5, renk=(255, 255, 255), en=.94, boy=.8, capa="mm"):
    s = int(H * boy)
    while s > 6:
        f = yazitipi(font, s); b = q_.textbbox((0, 0), metin, font=f)
        if b[2] - b[0] <= W * en and b[3] - b[1] <= H * boy: break
        s -= 2
    q_.text((W * x, H * y), metin, font=f, fill=renk, anchor=capa); return f
def dau(a, cx, cy, R):
    """DAÜ mührü: lacivert halka, iki dilde yazı, mavi çizgili ve sarı amblem, 1979."""
    q = ImageDraw.Draw(a); L = (22, 58, 118); q.ellipse([cx - R, cy - R, cx + R, cy + R], fill=L); r = R * .965; q.ellipse([cx - r, cy - r, cx + r, cy + r], fill="white"); r = R * .93; q.ellipse([cx - r, cy - r, cx + r, cy + r], fill=L); r = R * .69; q.ellipse([cx - r, cy - r, cx + r, cy + r], fill="white")
    def halka(metin, a0, yon, boy):
        f = yazitipi("arialbd.ttf", int(R * boy)); ws = [f.getlength(c) * 1.04 for c in metin]; rr = R * .81; top = sum(ws) / rr; aci = a0 - yon * top / 2
        for c, w in zip(metin, ws):
            aci += yon * w / rr / 2; t = Image.new("RGBA", (int(R * .4), int(R * .4)), (255, 255, 255, 0)); ImageDraw.Draw(t).text((t.width / 2, t.height / 2), c, font=f, fill="white", anchor="mm"); t = t.rotate(-math.degrees(aci) - 90 if yon > 0 else -math.degrees(aci) + 90, resample=Image.BICUBIC); a.paste(t, (int(cx + rr * math.cos(aci) - t.width / 2), int(cy + rr * math.sin(aci) - t.height / 2)), t); aci += yon * w / rr / 2
    halka("EASTERN MEDITERRANEAN UNIVERSITY", -math.pi / 2, 1, .135); halka("DOĞU AKDENİZ ÜNİVERSİTESİ", math.pi / 2, -1, .135)
    for s in (-1, 1): q.ellipse([cx + s * R * .81 - R * .025, cy - R * .025 + R * .08, cx + s * R * .81 + R * .025, cy + R * .025 + R * .08], fill="white")
    p = lambda x, y: (cx + x * R, cy + y * R); S = (242, 170, 34)
    q.polygon([p(-.24, -.46), p(.24, -.46), p(.42, -.12), p(-.42, -.12)], fill=L)
    for i in range(5): y = -.43 + i * .068; q.polygon([p(-.5, y), p(.5, y), p(.5, y + .026), p(-.5, y + .026)], fill="white")
    q.polygon([p(-.24, -.115), p(.24, -.115), p(.5, .06), p(.30, .36), p(-.30, .36), p(-.5, .06)], fill=S); q.polygon([p(-.13, -.14), p(.13, -.14), p(.25, .15), p(-.25, .15)], fill="white"); q.polygon([p(-.10, -.12), p(.02, -.12), p(-.06, .11), p(-.20, .11)], fill=L); q.text(p(0, .49), "1979", font=yazitipi("arialbd.ttf", int(R * .15)), fill=L, anchor="mm")
def led(metin):
    def c(a, q_, W, H):
        t = Image.new("L", (int(W / H * 20), 20)); b = 16
        while yazitipi("arialbd.ttf", b).getlength(metin) > t.width - 3: b -= 1
        ImageDraw.Draw(t).text((t.width / 2, 17), metin, font=yazitipi("arialbd.ttf", b), fill=255, anchor="ms"); s = W / t.width
        for y in range(20):
            for x in range(t.width): on = t.getpixel((x, y)) > 105; q_.ellipse([x * s + s * .12, y * s + s * .12, x * s + s * .88, y * s + s * .88], fill=(255, 150, 30) if on else (34, 24, 14))
    return c
def plaka(metin, arka):
    def c(a, q_, W, H): q_.rounded_rectangle([0, 0, W, H], H * .12, fill=(20, 20, 20)); q_.rounded_rectangle([H * .05, H * .05, W - H * .05, H - H * .05], H * .1, fill=(250, 200, 30) if arka else (244, 244, 240)); sigdir(q_, metin, "arialbd.ttf", W, H, boy=.78, renk=(18, 18, 20), en=.86, y=.52)
    return c
koy("logo", 384, 384, (240, 240, 242, .6), lambda a, q_, W, H: dau(a, W / 2, H / 2, W / 2 * .995)); logo_big = None
koy("okul", 640, 118, "SiyahParlak", lambda a, q_, W, H: sigdir(q_, "OKUL OTOBÜSÜ", "impact.ttf", W, H, renk=(92, 196, 236), boy=.86, y=.53))
koy("dogu", 640, 96, "Lacivert", lambda a, q_, W, H: sigdir(q_, "Doğu Akdeniz", "arialbd.ttf", W, H, x=.0, capa="lm", boy=.95))
def uni(a, q_, W, H): sigdir(q_, "Üniversitesi", "arialbd.ttf", W, H * .6, x=0, y=.58, capa="lm", boy=.92); sigdir(q_, "“Uluslararası Kariyer İçin”", "MTCORSVA.TTF" if os.path.exists(F + "MTCORSVA.TTF") else "georgiaz.ttf", W, H * .4, x=0.01, y=2.0, capa="lm", en=.9, boy=.8)
koy("uni", 560, 150, "Lacivert", uni)
def eng(a, q_, W, H): sigdir(q_, "Eastern Mediterranean University", "arialbd.ttf", W, H * .6, x=0, y=.5, capa="lm", boy=1.0, en=1); sigdir(q_, "“For Your International Career”", "MTCORSVA.TTF" if os.path.exists(F + "MTCORSVA.TTF") else "georgiaz.ttf", W, H * .4, x=.0, y=2.0, capa="lm", en=.6, boy=.8)
koy("eng", 1000, 130, "Lacivert", eng)
def onyazi(a, q_, W, H): dau(a, H * .5, H * .5, H * .46); sigdir(q_, "Doğu Akdeniz Üniversitesi", "arialbd.ttf", W - H * 1.2, H * .62, x=0, y=.5, capa="lm", boy=.9) if False else None; f = yazitipi("arialbd.ttf", int(H * .42)); q_.text((H * 1.1, H * .36), "Doğu Akdeniz Üniversitesi", font=f, fill="white", anchor="lm"); q_.text((H * 1.1, H * .76), "“Uluslararası Kariyer İçin”", font=yazitipi("georgiaz.ttf", int(H * .24)), fill="white", anchor="lm")
koy("onyazi", 560, 84, "Lacivert", onyazi)
koy("led_on", 640, 92, (10, 8, 8, .8), led("DAÜ OTOBÜSÜ")); koy("led_ring", 640, 92, (10, 8, 8, .8), led("1  KAMPÜS RING")); koy("led_arka", 200, 92, (10, 8, 8, .8), led("1")); koy("led_yan", 400, 72, (10, 8, 8, .8), led("DAÜ RING"))
koy("otokar", 300, 52, "SiyahParlak", lambda a, q_, W, H: sigdir(q_, "OTOKAR", "arialbi.ttf", W, H, renk=(222, 226, 232), boy=.9)); koy("kent", 300, 40, "Lacivert", lambda a, q_, W, H: sigdir(q_, "KENT 290LF", "arialbi.ttf", W, H, renk=(28, 26, 60), boy=.95))
for i, p in enumerate(("TNJ 235", "NK 482", "TU 735", "PV 619", "RL 204", "SJ 951", "KAOS 01")): koy(f"plaka{i}", 240, 54, "Beyaz", plaka(p, False)); koy(f"plaka{i}a", 240, 54, "Beyaz", plaka(p, True))
def dv(a, q_, W, H): q_.rounded_rectangle([0, 0, W, H], H * .1, fill=(20, 20, 20)); q_.rounded_rectangle([H * .05, H * .05, W - H * .05, H - H * .05], H * .08, fill=(236, 238, 240)); sigdir(q_, "DA VINCI", "ariblk.ttf", W, H, boy=.5, renk=(24, 24, 28), en=.84)
koy("plaka_dv", 240, 96, "Beyaz", dv)
def gul(a, q_, W, H):
    c = W / 2; q_.ellipse([W * .03, W * .03, W * .97, W * .97], fill=(236, 238, 240))
    for r, n in ((.40, 12), (.26, 6)):
        for i in range(n): t = i / n * math.tau; x, y = c + math.cos(t) * W * r * .75, c + math.sin(t) * W * r * .75; q_.ellipse([x - W * .17, y - W * .17, x + W * .17, y + W * .17], outline=(40, 44, 52), width=int(W * .018))
    q_.ellipse([c - W * .06, c - W * .06, c + W * .06, c + W * .06], fill=(40, 44, 52))
koy("gul", 128, 128, "Beyaz", gul)
def ag(a, q_, W, H):
    random.seed(7); nx, ny = 9, 7; pt = {(i, j): ((i + (random.uniform(-.34, .34) if 0 < i < nx else 0)) * W / nx, (j + (random.uniform(-.34, .34) if 0 < j < ny else 0)) * H / ny) for i in range(nx + 1) for j in range(ny + 1)}
    for i in range(nx):
        for j in range(ny):
            A, B, C, E_ = pt[i, j], pt[i + 1, j], pt[i + 1, j + 1], pt[i, j + 1]; d = (A, C) if random.random() < .5 else (B, E_)
            for u, v in ((A, B), (A, E_), d): q_.line([u, v], fill=(214, 218, 224), width=int(W * .0045))
    for p in pt.values(): q_.ellipse([p[0] - W * .006, p[1] - W * .006, p[0] + W * .006, p[1] + W * .006], fill=(236, 238, 242))
koy("ag", 384, 300, "Desen", ag)
def simge(tur):
    def c(a, q_, W, H):
        q_.ellipse([0, 0, W, H], fill=(240, 244, 250)); q_.ellipse([W * .05, H * .05, W * .95, H * .95], fill=(70, 140, 214)); w = "white"; e = lambda x, y, r: q_.ellipse([W * (x - r), H * (y - r), W * (x + r), H * (y + r)], fill=w)
        if tur == "yaya": e(.5, .24, .08); q_.line([(W * .5, H * .34), (W * .5, H * .58)], fill=w, width=int(W * .13)); [q_.line([(W * .5, H * .56), (W * x, H * .84)], fill=w, width=int(W * .07)) for x in (.38, .62)]; [q_.line([(W * .5, H * .38), (W * x, H * .56)], fill=w, width=int(W * .05)) for x in (.32, .68)]
        else: e(.44, .2, .07); q_.line([(W * .44, H * .28), (W * .46, H * .54), (W * .66, H * .54), (W * .74, H * .78)], fill=w, width=int(W * .075)); q_.arc([W * .24, H * .42, W * .66, H * .84], 40, 290, fill=w, width=int(W * .06))
    return c
koy("yaya", 96, 96, "Lacivert", simge("yaya")); koy("engelli", 96, 96, "Lacivert", simge("engelli"))
def kadran(a, q_, W, H):
    for cx in (.25, .75):
        X, Y, R = W * cx, H * .54, H * .42; q_.ellipse([X - R, Y - R, X + R, Y + R], outline=(150, 156, 166), width=int(H * .025))
        for i in range(11): t = math.radians(135 + 27 * i); q_.line([(X + math.cos(t) * R * .78, Y + math.sin(t) * R * .78), (X + math.cos(t) * R * .92, Y + math.sin(t) * R * .92)], fill="white" if i < 9 else (230, 60, 50), width=int(H * .025))
        t = math.radians(150); q_.line([(X, Y), (X + math.cos(t) * R * .8, Y + math.sin(t) * R * .8)], fill=(240, 90, 40), width=int(H * .03)); q_.ellipse([X - H * .05, Y - H * .05, X + H * .05, Y + H * .05], fill=(60, 60, 64))
    q_.rounded_rectangle([W * .44, H * .4, W * .56, H * .8], H * .03, fill=(200, 120, 40))
koy("kadran", 256, 110, (14, 15, 18, .6), kadran)
koy("kart", 96, 72, (206, 40, 56, .3), lambda a, q_, W, H: sigdir(q_, "5", "arialbd.ttf", W, H, boy=.8)); koy("taksi", 200, 64, "TaksiSari", lambda a, q_, W, H: sigdir(q_, "TAKSİ", "ariblk.ttf", W, H, boy=.8, renk=(20, 20, 20)))
koy("guvenlik", 420, 64, "Lacivert", lambda a, q_, W, H: sigdir(q_, "DAÜ GÜVENLİK", "ariblk.ttf", W, H, boy=.8)); koy("guvenlikb", 420, 64, "Beyaz", lambda a, q_, W, H: sigdir(q_, "DAÜ GÜVENLİK", "ariblk.ttf", W, H, boy=.8, renk=(30, 44, 110)))
def petek(a, q_, W, H):
    r = W / 24
    for j in range(-1, int(H / (r * 1.5)) + 2):
        for i in range(-1, 15): cx, cy = i * r * 1.732 + (r * .866 if j % 2 else 0), j * r * 1.5; q_.polygon([(cx + r * .82 * math.cos(math.radians(60 * t + 30)), cy + r * .82 * math.sin(math.radians(60 * t + 30))) for t in range(6)], fill=(6, 6, 7))
koy("petek", 256, 128, (52, 54, 58, .5), petek)
def doseme(a, q_, W, H):
    random.seed(3); [q_.line([(x0 := random.uniform(0, W), y0 := random.uniform(0, H)), (x0 + random.uniform(-.12, .12) * W, y0 + random.uniform(-.12, .12) * H)], fill=random.choice([(90, 150, 230), (20, 44, 110), (240, 190, 60), (60, 116, 200)]), width=int(W * .012)) for _ in range(150)]
koy("doseme", 192, 192, (34, 76, 158, .1), doseme)
im.save(sys.argv[1]); json.dump(YER, open(os.path.join(D, "cikartma.json"), "w"), indent=0); print(len(RENK), "renk", len(YER), "çıkartma, son satır", ry + rh)
