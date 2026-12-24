"""Peyzajın dokuları: çim, kuru ot, kırmızı toprak (çam altı), açık toprak, siyah-beyaz bordür, ağaç kabuğu, palmiye gövdesi. python kampus_peyzaj_doku.py [ad ...]
Hepsi kodla çizilir ve dikişsiz döşenir. Renkler kampüsün fotoğraflarındaki tona göre seçildi."""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as N
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/KAOS/Features/Kampus/Textures/"); R = np.random.default_rng(23); rr = random.Random(7); n = 1024; SEC = sys.argv[1:]
col = lambda *c: np.array(c, float); mix = lambda a, b, k: a + (b - a) * np.clip(k, 0, 1)[..., None]; duz = lambda c: np.zeros((n, n, 3)) + col(*c)
def g_(kx, ky=None, okt=4):
    """Dikişsiz bulutumsu gürültü 0..1; kx, ky: doku başına dalga sayısı."""
    ky = ky or kx; f = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(f, f); g = np.zeros((n, n))
    for o in range(okt): q = np.hypot(X / (kx * 2 ** o), Y / (ky * 2 ** o)); h = np.real(np.fft.ifft2(np.fft.fft2(R.standard_normal((n, n))) * np.exp(-((q - 1) / .5) ** 2))); g += h / h.std() * .55 ** o
    g = (g - g.mean()) / g.std(); return np.clip(g / 5 + .5, 0, 1)
def kaydet(a, ad): (not SEC or ad in SEC) and (Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(T + ad + ".png"), print(ad, a.reshape(-1, 3).mean(0).astype(int)))
def cizgi(a, say, boy, renkler, kal=(1, 2), egik=None, SS=2, seyrek=None, saydam=1.0):
    """Zemine ince ot ya da iğne serper; her çizginin altında ufak bir gölge kalır."""
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((n * SS,) * 2, Image.BICUBIC); d = ImageDraw.Draw(im); M = n * SS
    for _ in range(say):
        x, y = rr.random() * M, rr.random() * M
        if seyrek is not None and rr.random() > seyrek[int(y / SS) % n, int(x / SS) % n]: continue
        t = rr.random() * math.tau; L = boy * SS * rr.uniform(.45, 1.3); e = rr.uniform(-.5, .5); c = rr.choice(renkler); k = rr.uniform(.86, 1.12); c = tuple(int(min(255, v * k)) for v in c); P = [(x + math.cos(t + e * s) * L * s, y + math.sin(t + e * s) * L * s) for s in (0, .33, .66, 1)]; w = rr.randint(*kal)
        for ox in (-M, 0, M):
            for oy in (-M, 0, M):
                if -L < x + ox < M + L and -L < y + oy < M + L: Q = [(p + ox, q + oy) for p, q in P]; d.line([(p + 1.6, q + 2.2) for p, q in Q], fill=tuple(int(v * .62) for v in c), width=w); d.line(Q, fill=c, width=w)
    b = np.asarray(im.resize((n, n), Image.LANCZOS)).astype(float); return a + (b - a) * saydam
def tas(a, say, r0, r1, renkler):
    M = n; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for _ in range(say):
        x, y, q = rr.random() * M, rr.random() * M, rr.uniform(r0, r1) ** 1; c = rr.choice(renkler); k = rr.uniform(.85, 1.1); P = [(math.cos(t) * q * rr.uniform(.7, 1.15), math.sin(t) * q * rr.uniform(.55, .95)) for t in [i / 7 * math.tau for i in range(7)]]
        for ox in (-M, 0, M):
            for oy in (-M, 0, M):
                if -9 < x + ox < M + 9 and -9 < y + oy < M + 9: d.polygon([(x + ox + p + q * .3, y + oy + s + q * .4) for p, s in P], fill=tuple(int(v * .5) for v in c)); d.polygon([(x + ox + p, y + oy + s) for p, s in P], fill=tuple(int(v * k) for v in c))
    return np.asarray(im).astype(float)
ist = lambda ad: not SEC or ad in SEC
if ist("Cim"):   # 4 m: sık biçilmiş, yer yer sararmış çim
    g, f = g_(3), g_(22); a = mix(duz((90, 106, 54)), col(108, 121, 65), g * .8 + f * .3); a *= (.80 + g_(90, okt=2) * .4)[..., None]; a = cizgi(a, 26000, 15, [(104, 124, 60), (120, 139, 70), (136, 153, 84), (112, 130, 64), (152, 160, 100), (94, 113, 56)]); a = cizgi(a, 2600, 14, [(166, 156, 106), (150, 142, 92), (178, 168, 122)], seyrek=np.clip(g_(5) * 1.6 - .5, 0, 1)); kaydet(a, "Cim")
if ist("KuruOt"):   # 4 m: seyrek, sararmış ot, altından toprak görünür
    g, f = g_(3), g_(18); a = mix(duz((142, 122, 94)), col(124, 108, 80), g); a = mix(a, col(116, 116, 74), np.clip(f * 1.8 - .85, 0, .7)); a *= (.82 + g_(100, okt=2) * .36)[..., None]; a = cizgi(a, 15000, 19, [(172, 158, 118), (156, 140, 102), (188, 174, 136), (142, 130, 90), (126, 126, 80), (112, 122, 68)]); kaydet(a, "KuruOt")
if ist("KirmiziToprak"):   # 4 m: kızıl toprak üstünde çam iğnesi ve ufak taş
    g, f = g_(3), g_(26); a = mix(duz((136, 106, 84)), col(114, 90, 73), g); a = mix(a, col(152, 122, 97), np.clip(f * 2 - 1.05, 0, .8)); a *= (.78 + g_(110, okt=2) * .44)[..., None]; a = tas(a, 420, 1.2, 4.5, [(164, 138, 114), (140, 112, 90), (178, 158, 136)]); a = cizgi(a, 9000, 24, [(152, 126, 97), (128, 102, 78), (170, 146, 114), (102, 82, 64), (160, 138, 108)], (1, 2), seyrek=np.clip(g_(4) * 1.9 - .4, .08, 1)); kaydet(a, "KirmiziToprak")
if ist("AcikToprak"):   # 4 m: çiğnenmiş açık toprak
    g, f = g_(3), g_(30); a = mix(duz((180, 160, 130)), col(160, 141, 113), g); a = mix(a, col(194, 178, 150), np.clip(f * 2 - 1, 0, .7)); a *= (.86 + g_(120, okt=2) * .28)[..., None]; a = tas(a, 1100, 1.0, 4.2, [(196, 182, 158), (168, 150, 124), (148, 130, 106), (206, 196, 176)]); a = cizgi(a, 1500, 18, [(150, 132, 98), (172, 156, 118), (132, 128, 84)], seyrek=np.clip(g_(4) * 2 - .7, 0, 1)); kaydet(a, "AcikToprak")
if ist("Bordur"):   # x: yol boyunca 1.4 m (yarısı beyaz yarısı siyah), y: kesit
    h, w = 128, 512; q = lambda *k: g_(*k)[:h, :w]; x = np.arange(w)[None, :] + (q(6) - .5) * 5; t = np.where((x % w < w // 2)[..., None], col(222, 219, 208), col(52, 53, 56)); t = t * (.86 + q(9) * .26)[..., None]; asin = np.clip(q(34, 40) * 4.2 - 2.75, 0, 1); t = mix(t, col(150, 146, 136), asin * .6); kir = np.clip(1 - np.abs(np.arange(h) / h - .5) * 2.2, 0, 1)[:, None] * 0 + np.clip((np.abs(np.arange(h) / h - .5) - .33) * 5, 0, .55)[:, None]; t = mix(t, col(126, 116, 100), kir * (.5 + q(12) * .6)); e = np.minimum(np.abs((np.arange(w) % 256) - 0), 256 - np.arange(w) % 256); t = mix(t, col(98, 94, 86), np.repeat(np.clip(1 - e / 3.2, 0, 1)[None, :] * .85, h, 0)); kaydet(t, "Bordur")
if ist("Kabuk"):   # u: gövdenin çevresi, v: 1.6 m; dikey çatlaklı plaka kabuk
    s = g_(9, 2.2, 3); s2 = g_(17, 4, 3); y = 1 - np.abs(s - .5) * 7; z = 1 - np.abs(s2 - .5) * 8; c = np.clip(np.maximum(y, z * .8), 0, 1) ** 1.6; a = mix(duz((134, 118, 101)), col(156, 141, 122), g_(6, 3)); a = mix(a, col(116, 98, 82), np.clip(g_(40, 14, 3) * 2 - .9, 0, .8)); a = mix(a, col(66, 54, 46), c * .88); a = mix(a, col(148, 146, 128), np.clip(g_(5) * 3 - 2, 0, .35)); a *= (.88 + g_(120, 60, 2) * .24)[..., None]; kaydet(a, "Kabuk")
if ist("PalmiyeGovde"):   # u: çevre, v: 1.2 m; dökülen yaprakların halka izleri ve lifler
    y = np.arange(n)[:, None] / n; o = (g_(3, 2) - .5) * .030 + (g_(14, 3) - .5) * .012; h = ((y + o) * 9) % 1; hal = np.clip(1 - np.abs(h - .5) * 9, 0, 1); isik = np.clip(1 - np.abs(h - .64) * 8, 0, 1); lif = g_(70, 8, 3); a = mix(duz((146, 130, 110)), col(122, 106, 88), g_(4)); a = mix(a, col(168, 152, 130), np.clip(lif * 2 - .9, 0, .8)); a = mix(a, col(82, 68, 55), np.clip(1 - np.abs(g_(16, 2, 2) - .5) * 14, 0, 1) * .75); a = mix(a, col(80, 66, 54), hal * .7); a = mix(a, col(182, 168, 146), isik * .35); kaydet(a, "PalmiyeGovde")
