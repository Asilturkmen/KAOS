"""Silahın adım adım mekanik sesleri: Features/Silahlar/Resources/KaosSilah.
Gövde kayıtlar The Free Firearm Sound Library'nin ham parçaları (gerçek AR-15, AK-47, Walther PPQ, 1911; CC0): önce python silah_indir.py, sonra
    python silah.py tufek tabanca ortak yere kuyruk isabet    (boşsa hepsi)
    python silah.py denetle | dinle | yerlestir | kaynak"""
import json, shutil, sys
from ses import *
from isabet import karis, dib
SH = f"{K}/ham/silah/"; YOL = "Features/Silahlar/Resources/KaosSilah/"; TAS = f"{K}/ham/taslak/{YOL}"; KUN = f"{K}/ham/silah_kunye.json"; os.makedirs(TAS, exist_ok=True)
TOK = [(60, 1), (140, 4.5), (320, 4.5), (650, 2), (1300, 0), (4500, 0), (10000, -1), (16000, -3)]   # yakın mikrofonun inceliğine, kaydın kendi alt ortasından gövde
def par(ad, a, b, bas=.6, son=45, ek=TOK, alt_kes=55, k=1.):
    """Ham kayıttan [a, b) sn; tepe 1."""
    y = SH + ad + ".wav"; x = oku(y if os.path.exists(y) else ad, max(0, a - .05), b + .05); x = ust(x, alt_kes, 3); x = egri(x, ek) if ek else x; o = int(min(a, .05) * H); x = x[o:o + int((b - a) * H)]
    x = perde(x, k) if k != 1 else x; x = bas_son(x, bas, son); return x / np.abs(x).max()
def yakin(x, g=.2, tohum=5):
    """Göğüs hizasında tutulan silahın kısacık çevresi: gövdeden, elden, yerden dönen seyrek yansımalar. Bütün setin tutkalı."""
    from scipy.signal import fftconvolve
    r = np.random.default_rng(tohum); n = int(.11 * H); k = np.zeros(n); i = r.integers(int(.003 * H), n, 90); k[i] = r.standard_normal(90) * np.exp(-i / H * 42); y = np.concatenate([x, np.zeros(n)]); z = ust(alt(fftconvolve(y, k)[:len(y)], 7500, 1), 220, 1); return y + g * z * np.abs(x).max() / (np.abs(z).max() + 1e-9)
def tok(uz, f=95, d=.022):
    """Kütlenin gövdeye vuran alt darbesi (kendi sentezimiz)."""
    q = np.arange(int(uz * H)) / H; f = f * (1 + .7 * np.exp(-q * 90)); y = np.sin(2 * np.pi * np.cumsum(f) / H) * np.exp(-q / d) * np.clip(q / .0012, 0, 1); return bas_son(y, .3, uz * 400)
def dolgun(x, c=.42, taban=-46, sal=.022):
    """Yukarı doğru sıkıştırma: tıkın ardındaki sürtünme ve sönme öne gelir, ses dolar; tepe yerinde kalır."""
    n = 64; e = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), n)) / n); a = np.exp(-n / H / sal)
    for i in range(1, len(e)): e[i] = max(e[i], e[i - 1] * a)
    g = np.maximum(e / e.max(), gen(taban)) ** -c; from scipy.ndimage import uniform_filter1d
    k = np.interp(np.arange(len(x)), np.arange(len(g)) * n + n / 2, uniform_filter1d(g, 3)); q = np.clip((len(x) / H - np.arange(len(x)) / H) / .09, 0, 1); return x * k * q
BIR = [(60, 2), (120, 5.5), (300, 5), (650, 2), (1300, 0), (4500, -1), (9000, -3), (16000, -6)]
TAB = [(60, 0), (140, 3), (320, 3), (650, 1), (1300, 0), (4500, 0), (10000, -1.5), (16000, -4)]   # tabanca daha küçük kütle
def vurus(no, t, uz, ek, alt_kes=60, son=70):
    """t yakınındaki vuruşu tam başladığı örnekten keser."""
    z = zarf(ust(oku(no, t - .05, t + .2), 80), 2); i = int(np.argmax(z > z.max() * .15)); return par(no, t - .051 + i / H, t - .05 + i / H + uz, .3, son, ek, alt_kes)
def yaz1(ad, x, kay, gur, tp=-1.6, sur=1.5, son=60, bas=.4, cevre=.08, uz=None, c=.16):
    x = dolgun(np.concatenate([x, np.zeros(int(.05 * H))]), c) if c else x
    x0 = yakin(x, cevre) if cevre else x; x0 = x0[:int(uz * H)] if uz else x0; x0 = x0 / np.abs(x0).max()
    while True:   # tepe sınırına takılan sivri tık, istenen gürlüğe gelene dek yumuşak doyurulur: aynı işin çeşitleri eşit duyulur
        x = np.tanh(x0 * sur) / np.tanh(sur); x = ust(x, 35); m = np.abs(x); x = x[max(0, int(np.argmax(m > m.max() * .03)) - 18):]; x = x[:int(uz * H)] if uz else x; x = bas_son(x, bas, son); x = x * gen(gur - gurluk(x)); x = sinirla(x, tp) if tepe(x) > tp else x
        if gurluk(x) > gur - .5 or sur > 5: break
        sur *= 1.25
    yaz(f"{TAS}{ad}.wav", x); d = json.load(open(KUN, encoding="utf8")) if os.path.exists(KUN) else {}; d[ad] = list(dict.fromkeys(map(str, kay))); json.dump(d, open(KUN, "w", encoding="utf8"), ensure_ascii=False, indent=0); return x
KUMAS = [(60, -8), (200, 0), (900, 1), (3000, -1), (8000, -3), (14000, -7)]
def kumas(i, uz, k=1., son=60):
    """Kolun, eldivenin kumaşı: ceket kaydından kısa parça."""
    n, a = ((494791, .24), (494795, .36), (494791, .29), (494795, .27), (494791, .16), (494795, .45))[i % 6]; return par(str(n), a, a + uz * k, 6, son, KUMAS, 90, k)
# Dinleme sonucu: en inandırıcı olan, aynı silahın kendi kaydı. Yabancı katman, sentez darbe ve çınlama eklenmez; yalnız gövde ve düzey verilir.
BOS = [(60, 2), (200, 8), (700, 5), (1500, 2), (4500, 0), (9000, -4), (16000, -8)]   # tek başına duyulan küçük tık: gövde payı büyük
def tufek():
    # şarjör sökme: mandal tıkı, yuvadan kayma, çıkış
    yaz1("tufek_sarjorcik_1", karis(.42, (par("D_3", 1.456, 1.86, son=140), 0, 1), (kumas(0, .3), .06, .13)), ["D_3", 494791], -18); yaz1("tufek_sarjorcik_2", karis(.42, (par("D_3", 5.726, 6.13, son=140), 0, 1), (kumas(1, .3), .08, .13)), ["D_3", 494795], -18)
    # şarjör takma: ağza değme, kayma, yerine oturma ve mandal
    yaz1("tufek_sarjorgir_1", karis(.38, (par("D_4", 1.232, 1.60, son=170), 0, 1), (kumas(2, .26), .02, .1)), ["D_4", 494791], -15); yaz1("tufek_sarjorgir_2", karis(.38, (par("D_2", 8.028, 8.38, son=160), 0, 1), (kumas(3, .26), .02, .1)), ["D_2", 494795], -15)
    # avuçla şarjörün altına vurma: etli avuç, arkasında şarjörün metal yuvada çakılması ve oynaması
    AV = [(60, -3), (160, 4), (400, 3), (1000, 1), (2500, -2), (6000, -8), (13000, -16)]; BR = [(60, -12), (300, -3), (700, -3), (1500, 1), (4000, 1), (9000, -1), (16000, -4)]; r = par("D_2", 5.047, 5.2, son=70, ek=BR)
    yaz1("tufek_vur_1", karis(.3, (vurus("542506", .66, .12, AV), 0, 1), (par("D_4", 1.285, 1.5, son=150, ek=BR), .004, .5), (r, .03, .3)), [542506, "D_4", "D_2"], -14, sur=1.6, cevre=.1, c=.2)
    yaz1("tufek_vur_2", karis(.3, (vurus("540077", .2, .12, AV), 0, 1), (par("C_10", .298, .45, son=100, ek=BR), .004, .55), (par("D_3", 1.622, 1.80, son=100, ek=BR), .006, .35), (r, .03, .25)), [540077, "C_10", "D_3", "D_2"], -14, sur=1.6, cevre=.1, c=.2)
    # kurma kolu: mandal, yaya karşı kayma, arkada durma
    yaz1("tufek_kurma_1", karis(.42, (par("D_6", .398, .445, son=16), 0, .6), (par("D_6", .52, .88, bas=8, son=150), .034, 1)), ["D_6"], -16); yaz1("tufek_kurma_2", par("D_9", .344, .74, son=150), ["D_9"], -16)
    # sürgü ileri çarpar
    yaz1("tufek_birak_1", par("D_12", .316, .72, son=150, ek=BIR), ["D_12"], -13.5, sur=1.8); yaz1("tufek_birak_2", par("D_7", .364, .76, son=150, ek=BIR), ["D_7"], -13.5, sur=1.8)
    # atış katmanı: sürgü arkaya, sürgü öne; 90 ms, tizi atışın içinden geçer, altı atışa bırakılır
    MEK = [(60, -30), (350, -10), (900, 0), (2500, 3), (6000, 1), (11000, -2), (16000, -6)]
    for i, (g1, g2, ara, k1) in enumerate(((("D_6", .5945), ("D_12", .327), .046, 1.), (("C_0", .3595), ("D_7", .379), .048, 1.05), (("D_6", .673), ("D_11", .4205), .044, .97), (("C_12", .27), ("D_13", .386), .05, 1.03))):
        x = karis(.09, (par(g1[0], g1[1], g1[1] + .05, .3, 28, MEK, 300, k1), 0, .75), (par(g2[0], g2[1], g2[1] + .05, .8, 26, MEK, 300, k1), ara - .004, 1)); yaz1(f"tufek_mekanizma_{i + 1}", x, [g1[0], g2[0]], -13, son=14, cevre=0, sur=1.8, uz=.09, bas=.2, c=.2)
    yaz1("tufek_bos_1", par("D_16", .3685, .58, son=110, ek=BOS), ["D_16"], -18, c=.2)
    yaz1("tufek_bos_2", par("C_7", .331, .54, son=110, ek=BOS), ["C_7"], -18, c=.2)
    esle("tufek_", [(60, 0), (300, 1), (3000, 0), (6000, -2), (14000, -4)])
def tabanca():
    yaz1("tabanca_sarjorcik_1", par("X_3", .824, 1.14, son=70, ek=TAB), ["X_3"], -18.5); yaz1("tabanca_sarjorcik_2", par("X_5", 3.632, 3.94, son=80, ek=TAB), ["X_5"], -18.5)
    yaz1("tabanca_sarjorgir_1", par("X_2", .718, 1.02, son=140, ek=TAB), ["X_2"], -15.5); yaz1("tabanca_sarjorgir_2", par("X_4", .8885, 1.16, son=100, ek=TAB), ["X_4"], -15.5)
    yaz1("tabanca_kurma_1", par("X_7", 1.091, 1.36, son=110, ek=TAB), ["X_7"], -16); yaz1("tabanca_kurma_2", par("X_8", .883, 1.12, son=90, ek=TAB), ["X_8"], -16)
    yaz1("tabanca_birak_1", par("X_16", .9, 1.2, son=130, ek=TAB), ["X_16"], -14, sur=1.8); yaz1("tabanca_birak_2", par("X_17", 1.152, 1.45, son=130, ek=TAB), ["X_17"], -14, sur=1.8)
    MEK = [(60, -30), (400, -9), (1100, 0), (3000, 3), (7000, 3), (12000, 1), (16000, -3)]
    for i, (g1, g2) in enumerate(((("X_7", 1.1025), ("X_10", .811)), (("X_6", .824), ("X_9", 3.0055)), (("X_8", .891), ("X_10", 3.0785)))):
        x = karis(.08, (par(g1[0], g1[1], g1[1] + .04, .3, 22, MEK, 350), 0, .75), (par(g2[0], g2[1], g2[1] + .042, .6, 24, MEK, 350), .034 + .003 * i, 1)); yaz1(f"tabanca_mekanizma_{i + 1}", x, [g1[0], g2[0]], -13.5, son=14, cevre=0, sur=1.8, uz=.08, bas=.2)
    yaz1("tabanca_bos_1", par("X_19", 2.917, 3.1, son=100, ek=[(60, 1), (220, 6), (700, 4), (1500, 1), (4500, -1), (9000, -5), (16000, -9)]), ["X_19"], -19, c=.2)
    esle("tabanca_", [(60, 0), (300, 2), (2500, 0), (5000, -2.5), (14000, -5)])
KAY = [(60, -14), (200, -2), (500, 1), (1500, 0), (4000, -3), (9000, -6), (15000, -12)]   # kayış, kumaş: tizi kapalı, kulağın yanında
def ortak():
    KU = [(60, -6), (150, 1), (400, 1), (1500, 0), (4000, -1), (9000, -4), (15000, -9)]
    ceket = lambda n, a, b, k=1., bas=8, son=60: par(str(n), a, b, bas, son, KU, 80, k)             # gerçek ceket hareketi, kesintisiz
    canta = lambda k, a=.13, b=.40, son=60: par("fsd_264653", a, b, 8, son, KU, 70, k)              # asker çantası
    halka = lambda a, b, k=1.: par("399926", a, b, 2, 60, KU, 150, k)                               # kayış halkası
    kavra = lambda a, uz=.09: par("D_17", a, a + uz, .5, 50, BOS); vurma = lambda a, uz=.07, ek=TOK: par("D_4", a, a + uz, .5, 45, ek); tik = lambda a, uz=.06: par("D_2", a, a + uz, .5, 40, BOS)   # tüfeğin kendisi (AR-15)
    omuz = lambda i: vurus("435770", (1.65, 4.2, 9.4)[i], .08, KAY)
    # nişan: ceket kalkar, kayış halkası, tüfek oturur, dipçik omza değer; indirirken daha gevşek ve küt
    N = [((ceket(494791, .17, .45, 1.7), 0, 1), (halka(4.455, 4.53), .055, .35), (vurma(.951), .09, .45)), ((canta(1.6), 0, .9), (halka(.86, .94), .05, .3), (vurma(.951, .07, BOS), .085, .5)), ((ceket(494791, .20, .48, 1.85), 0, 1), (halka(4.62, 4.70), .045, .28), (vurma(.986), .08, .42))]
    for i, n in enumerate(N): yaz1(f"nisan_ac_{i + 1}", karis(.24, *n, (omuz(i), .09, .3)), [494791 if i != 1 else "fsd_264653", 399926, "D_4", 435770], -20, son=70, uz=.24)
    M = [((ceket(494791, .15, .46, 1.45), 0, 1), (vurma(.986, .07, BOS), .115, .25)), ((canta(1.35), 0, 1), (tik(4.725), .12, .22)), ((ceket(494791, .22, .52, 1.55), 0, .9), (canta(1.7), .02, .4), (vurma(.951, .06, BOS), .12, .22))]
    for i, n in enumerate(M): yaz1(f"nisan_kapa_{i + 1}", karis(.28, *n, (omuz((i + 1) % 3), .12, .22)), [(494791, "fsd_264653", 494791)[i], *(["fsd_264653"] if i == 2 else []), ("D_4", "D_2", "D_4")[i], 435770], -22, son=90, uz=.27)
    # silahı eline alma: ceket ve kayış halkası, elin kavraması, silahın elde oturması
    for i, (n, a, b, h, g, z, v) in enumerate(((494795, .2, .62, .82, 3.105, .26, .951), (494791, .12, .54, 4.455, 2.985, .25, .986), (494795, .24, .66, 4.62, 3.105, .24, .951))):
        yaz1(f"cek_{i + 1}", karis(.55, (ceket(n, a, b, (1., .97, 1.06)[i], 15, 90), 0, .9), (halka(h, h + .18), .12, .5), (kavra(g), z - .06, .6), (vurma(v, .13), z, .6), (omuz(i), z, .25)), [n, 399926, "D_17", "D_4", 435770], -18, son=110)
    # koşu: tek adımda çantanın, kayışın ve silahın oynaması; dördü birbirinden belirgin farklı
    for i, (k, a, b, t, z, h, gh) in enumerate(((1.15, .13, .40, 4.553, .055, 4.455, .22), (1.02, .11, .36, 4.725, .08, .84, .1), (1.28, .14, .42, 5.047, .045, 4.70, .32), (1.09, .16, .44, 4.6, .095, 4.62, .16))):
        yaz1(f"kos_{i + 1}", karis(.3, (canta(k, a, b, 90), 0, 1), (halka(h, h + .08), z - .02, gh), (tik(t), z, .28)), ["fsd_264653", 399926, "D_2"], -29, son=80, uz=.3)
    yaz1("emniyet_1", par("D_19", .3165, .46, son=90, ek=BOS), ["D_19"], -21, c=.2); yaz1("emniyet_2", par("D_20", .3675, .52, son=90, ek=BOS), ["D_20"], -21, c=.2)
    # inceleme: silahı elde çevirme; kavrama, kumaş, gevşek parçaların tıkırtısı
    yaz1("incele_1", karis(1.3, (ceket(494795, .2, .66, 1., 15, 120), 0, .8), (kavra(2.985), .10, .5), (vurma(.951, .1), .2, .4), (halka(.82, 1.02), .42, .35), (ceket(494791, .12, .56, .95, 15, 120), .5, .9), (kavra(3.105, .12), .66, .55), (vurma(.986, .1), .8, .55), (tik(5.047, .12), .98, .4)), [494795, 494791, 399926, "D_17", "D_4", "D_2"], -20, son=130)
    yaz1("incele_2", karis(1.25, (canta(.95, .1, .48, 120), 0, .8), (kavra(3.105, .12), .12, .55), (tik(4.553, .1), .24, .45), (ceket(494791, .14, .58, 1.05, 15, 120), .38, .9), (vurma(.951, .12), .56, .5), (halka(4.62, 4.80), .7, .3), (ceket(494795, .26, .62, 1.1, 15, 110), .74, .7), (vurma(1.0, .1), .9, .5)), ["fsd_264653", 494791, 494795, 399926, "D_17", "D_4", "D_2"], -20, son=130)
PIR = [(60, -30), (500, -6), (1500, 3), (3500, 5), (6000, 3), (9500, -1), (12000, -6), (16000, -11)]   # pirincin en ince çınlaması kısık
def sekme(x): return [(t, 10 ** ((d - max(e[1] for e in vuruslar(x, 14, .045))) / 20)) for t, d, _ in vuruslar(x, 14, .045)]
ORT = "Features/Ses/Audio/"
def yere():
    kv = lambda a, uz, k=1., ek=PIR, son=120: par("fsd_337233", a, a + uz, .3, son, ek, 300, k)
    for i, (a, uz, k) in enumerate(((3.236, .9, 1.), (21.402, .95, 1.04), (16.698, 1., .97), (5.147, .85, .985), (23.415, .95, 1.02))): yaz1(f"kovan_beton_{i + 1}", kv(a, uz, k), ["fsd_337233"], -20, son=150, cevre=.1, c=0)
    # ahşap: ahşaba düşen küçük metalin gerçek sesi, üstüne gerçek pirinç ve zeminin tok gövdesi
    AH = [(60, -30), (500, -4), (1500, 3), (3500, 4), (6000, 1), (9000, -6), (12000, -12), (16000, -18)]; TA = [(60, -20), (250, 0), (500, 1), (1000, -3), (3000, -12), (12000, -24)]; KP = [(60, -20), (300, 0), (1000, 2), (3000, 2), (8000, -3), (15000, -10)]; W = [t for t, d, _ in vuruslar(oku("475273"), 20, .3) if d > -45]
    for i, (t, a, g, z) in enumerate(((9.4, 9.436, .6, .3), (12.56, 21.402, .7, .33), (24.28, 3.236, .7, .36))):
        t = next(q for q, _, _ in vuruslar(oku("578870", t - .3, t + .4), 20, .3)) + t - .3; x = kv(a, .8, .97, AH, 140); y = karis(.9, (par("578870", t, t + .85, .3, 120, KP, 150), 0, 1), (x, 0, g))
        for j, (q, v) in enumerate(sekme(x)[:5]): koy(y, vurus("475273", W[(3 + i + j) % len(W)], .09, TA, 90, 60), q, z * v ** .7)
        yaz1(f"kovan_ahsap_{i + 1}", y, [578870, "fsd_337233", 475273], -21, son=140, cevre=.1, c=0)
    # çimen: yumuşak küçük düşüş, hafif ot, çok kısık ve kısa metal
    OT = [(60, -20), (300, -6), (900, 0), (3000, 0), (7000, -5), (14000, -12)]; B1 = [(60, -30), (500, -4), (1500, 3), (4000, 2), (8000, -3), (12000, -9), (16000, -18)]; TP = [(60, 0), (200, 3), (800, 0), (3000, -6), (12000, -14)]
    pr = lambda a, k, d: (lambda x: x * np.exp(-np.arange(len(x)) / H * d))(kv(a, .35, k, B1, 220)); to = lambda t: vurus("319216", t, .13, TP, 90, 60); ot = lambda n: par(f"{KOK}/{ORT}Adim/cim_yuru_{n}.wav", 0, .26, 3, 140, OT, 200, 1.25)   # oyunun kendi çimen adımı
    for i, (a, d, t, n, g, ko) in enumerate(((21.402, 20, 3.791, 1, .35, ['556042']), (5.147, 26, 1.267, 0, 0, []), (16.698, 23, 5.066, 3, .28, ['556042']))):
        L = [(pr(a, 1., d), 0, 1), (to(t), 0, .6 if n else .9), (pr(a, 1.07, d + 10), .125 + .01 * i, .33)] + ([(ot(n), .004, g)] if n else [(to(3.791), .12, .25)]); yaz1(f"kovan_cim_{i + 1}", karis(.4, *L), ["fsd_337233", 319216, *ko], -24, son=120, cevre=0, c=0)
    # boş şarjör betona: sert plastik ve sac gövde, bir iki sekme, içindeki yayın tıkırtısı
    SA = [(60, 2), (200, 4), (600, 2), (1500, 0), (4000, -2), (9000, -5), (15000, -9)]
    p = lambda a, b, k, s=120: par("fsd_197472", a, b, .3, s, SA, 70, k); m = lambda a, b, k, s=120: par("fsd_259553", a, b, .3, s, SA, 120, k); y = lambda a, b: par("D_5", a, b, 2, 90, SA); be = lambda t: vurus("354111", t, .12, SA)
    yaz1("sarjordus_1", karis(.75, (p(.205, .43, .92), 0, 1), (be(7.2), 0, .5), (y(1.53, 1.72), .012, .32), (p(.43, .75, .95), .2, .5), (m(.45, .53, .9, 70), .202, .17), (p(.515, .7, .9), .33, .25), (y(1.56, 1.72), .34, .12)), ["fsd_197472", 354111, "D_5", "fsd_259553"], -15.5, son=160, c=.2)
    yaz1("sarjordus_2", karis(.7, (p(.205, .40, 1.04), 0, .8), (m(.155, .3, .85), .001, .55), (be(13.95), 0, .45), (y(1.535, 1.7), .02, .25), (p(.43, .72, 1.1), .155, .55), (p(.515, .72, 1.), .25, .35), (y(1.56, 1.72), .26, .15)), ["fsd_197472", "fsd_259553", 354111, "D_5"], -15.5, son=160, c=.2)
    yaz1("sarjordus_3", karis(.8, (be(21.6), 0, .5), (p(.215, .43, .84), 0, .9), (m(.455, .7, .8), .002, .35), (y(1.54, 1.72), .015, .3), (p(.43, .75, .86), .245, .45), (m(.2, .3, .9), .247, .2), (p(.515, .72, .95), .39, .22)), [354111, "fsd_197472", "fsd_259553", "D_5"], -15.5, son=170, c=.2)
def atis_basi(ad):
    x = oku(SH + ad + ".wav"); m = np.abs(x); return x, int(np.argmax(m > m.max() * .3))
def uzun(x, c, sal=.09, taban=-40):
    """Yankının sönüşünü yavaşlatır (yukarı sıkıştırma, uzun salınımlı)."""
    e = zarf(x, 30)[::256]; a = np.exp(-256 / H / sal)
    for i in range(1, len(e)): e[i] = max(e[i], e[i - 1] * a)
    return x * np.interp(np.arange(len(x)), np.arange(len(e)) * 256, np.maximum(e / e.max(), gen(taban)) ** -c)
BANT = [(0, 250), (250, 700), (700, 2000), (2000, 5500), (5500, 20000)]
def bantla(x):
    r = [x if hi > 19000 else alt(x, hi, 3) for _, hi in BANT]; return [r[0]] + [b - a for a, b in zip(r, r[1:])]
def patlama():
    """Yankısız kısa atış (gerçek AR-15, yakın mikrofon): odayı ve sokağı bu uyarır."""
    x, i = atis_basi("D_32P"); x = ust(x[max(0, i - 40):i + int(.075 * H)], 45); x = np.tanh(x / np.abs(x).max() * 2.5); return bas_son(x, .3, 40)
def yanki(yol, uz, rt, tohum, yay, dipg, yuk, titre):
    """yol: [(gecikme sn, güç, yayılma sn, kaçıncı yansıma)]; rt: bant başına 60 dB sönme süresi. Her yansıma cephedeki girinti çıkıntı kadar dağılır, her sekmede tizi azalır; altta yoğunlaşan dağınık sönme."""
    from scipy.signal import fftconvolve
    r = np.random.default_rng(tohum); n = int(uz * H); P = bantla(patlama()); y = np.zeros(n + len(P[0]) - 1); q = np.arange(n) / H; J = [(max(.0005, t * (1 + titre * r.standard_normal())), g * r.uniform(.75, 1.2), w, s) for t, g, w, s in yol]
    for b, p in enumerate(P):
        k = np.zeros(n); f = (1.6, 1.3, 1., .8, .6)[b]
        for t, g, w, s in J:
            i = int(t * H); m = max(8, int(w * yay * f * H)); d = r.standard_normal(m) * np.minimum(1, np.arange(m) / (m * .12)) * np.exp(-np.arange(m) / m * 4.5); d /= np.sqrt((d ** 2).sum()); j = min(m, n - i)
            if j > 0: k[i:i + j] += g * (1 - .06 * b) ** s * d[:j]
        k += r.standard_normal(n) * np.exp(-6.9 * q / rt[b]) * np.clip(q / yuk, 0, 1) * yol[0][1] * dipg; y += fftconvolve(p, k)[:len(y)]
    return y / np.abs(y).max()
def sok(w1, w2, uc, tohum):
    """Karşılıklı iki cephe (oyuncuya w1 ve w2 metre) ve sokağın ucu."""
    W = w1 + w2; L = [(d / 343, 6 / max(6, d) * (1.5 if s == 1 else 1) * .8 ** (s - 1), .004 + .005 * s, s) for s in range(1, 12) for ilk in (w1, w2) for d in (2 * ilk + (s - 1) * W if s % 2 else s * W,)] + [(uc, .42, .035, 3), (uc + .07, .22, .05, 4), (uc * 1.9, .14, .08, 6)]; L.sort(); t0 = L[0][0]
    return yanki([(t - t0 + .0005, g, w, s) for t, g, w, s in L], 1.5, (1.3, 1.35, 1.2, .85, .5), tohum, 1.8, .02, .03, .08)
def oda(o, k, m, rt, tohum):
    """Dikdörtgen oda (o metre, silah k noktasında, duvar yansıtması m): görüntü kaynaklarıyla ilk 60 ms, sonrası dağınık."""
    N = [int(.06 * 343 / a) + 1 for a in o]; L = []
    for i in np.ndindex(*(2 * n + 1 for n in N)):
        v = [a - n for a, n in zip(i, N)]; s = sum(map(abs, v))
        if not s: continue
        d = np.sqrt(sum((n * a if n % 2 == 0 else n * a + a - 2 * p) ** 2 for n, a, p in zip(v, o, k)))
        if d / 343 < .06: L.append((d / 343, 2 / max(2, d) * m ** s * (1 if s > 1 else .6), .0015 + .0012 * s, s))
    L.sort(); t0 = L[0][0]; return yanki([(t - t0 + .0005, g, w, s) for t, g, w, s in L], 1., rt, tohum, 6., .2, .004, .01)
def yanit(ad, uz):
    """Gerçek odada el çırpmasının kaydından odanın yankı yanıtı: çırpmanın kendi rengi bant bant düzlenir."""
    x, i = atis_basi(ad); x = x[i:i + int(uz * H)]; y = np.zeros(len(x)); kn = np.geomspace(180, 14000, 17)
    for lo, hi in zip(kn, kn[1:]): b = suz(x, "bandpass", (lo, hi)); y += b / np.sqrt((b[:int(.03 * H)] ** 2).mean() + 1e-9) * np.sqrt(hi - lo) * (1 if lo < 4000 else gen(-6 * np.log2(lo / 4000)))
    y[:int(.006 * H)] *= np.linspace(0, 1, int(.006 * H)); return bas_son(y / np.abs(y).max(), .5, uz * 350)
def gercek_oda(ad, uz, rt, tohum):
    from scipy.signal import fftconvolve
    k = yanit(ad, uz); q = np.arange(len(k)) / H; k += np.sqrt((k[:int(.05 * H)] ** 2).mean()) * .7 * alt(ust(np.random.default_rng(tohum).standard_normal(len(q)), 70), 260) * np.exp(-6.9 * q / rt) * np.clip(q / .004, 0, 1); y = fftconvolve(patlama(), k)[:len(k)]; return y / np.abs(y).max()
def acik(ad, a, uz, c): x, j = atis_basi(ad); x = ust(x[j + int(a * H):j + int((a + uz) * H)], 90, 3); x = uzun(x, c); return bas_son(x, 4, 200) / np.abs(x).max()
def kuyruk():
    # açık alan: gerçek atışların, patlamadan ayrılmış kendi yankısı
    for i, (ad, a, uz, k) in enumerate((("W_24P", .098, 1.75, 1.), ("E_18P", .088, 1.65, 1.04), ("D_24P", .118, 1.7, .97))):
        x, j = atis_basi(ad); x = ust(x[j + int(a * H):j + int((a + uz * k + .3) * H)], 60, 3); x = perde(uzun(x, .28), k)[:int(uz * H)]; x = egri(x, [(60, 0), (150, 2), (600, 1), (1500, -1), (3500, -5), (7000, -9), (14000, -17)]); q = np.arange(len(x)) / H
        yaz1(f"kuyruk_acik_{i + 1}", x * np.clip((uz - q) / (uz * .75), 0, 1) ** 1.3, [ad], -19, bas=4, son=250, cevre=0, c=0, sur=1.5, tp=-3)
    # sokak: iki cephe arasında dağılarak gidip gelen yankı, üstünde gerçek açık hava sönmesi
    for i, (w, ad, a, g) in enumerate((((5.5, 9., .31), "W_24P", .098, 1.1), ((8., 11., .27), "E_18P", .088, 1.), ((4., 13., .36), "D_24P", .118, 1.1))): yaz1(f"kuyruk_sokak_{i + 1}", egri(karis(1.3, (sok(*w, 40 + i), 0, 1), (acik(ad, a, 1.28, .12), 0, .4 * g)) * np.exp(-np.arange(int(1.3 * H)) / H * 1.2), [(60, -8), (200, -3), (600, 0), (3000, 3), (9000, 2)]), ["D_32P", ad, "sentez"], -14, son=400, bas=.6, cevre=0, c=0, sur=1.6, tp=-2.5)
    # oda: hesaplanan erken yansımalar ile gerçek bir odanın sönmesi birlikte
    for i, (o, k, m, rt, ad, uz) in enumerate((((6.2, 4.4, 2.8), (2.4, 1.9, 1.6), .72, (.55, .62, .55, .4, .22), "fsd_180780", .72), ((9.5, 7., 3.2), (3.1, 2.6, 1.6), .76, (.7, .8, .7, .48, .26), "fsd_180760", .85), ((14., 2.6, 2.9), (4.6, 1.1, 1.6), .74, (.6, .72, .65, .46, .25), "fsd_180754", .78))): yaz1(f"kuyruk_ic_{i + 1}", egri(uzun(karis(uz, (oda(o, k, m, rt, 60 + i), 0, 1), (gercek_oda(ad, uz, rt[0], i), 0, .7)), .12, .05), [(60, 2), (250, 3), (700, 0), (1800, 0), (3500, 1), (9000, 2)]), ["D_32P", ad, "sentez"], -11.5, son=240, bas=.5, cevre=0, c=0, sur=1.6, tp=-2.5)
def tin(uz, L, kay=0., ks=.004):
    """Kısa tınılar: [(Hz, sönme sn, güç)]; kay: başta ne kadar tizden iner."""
    q = np.arange(int(uz * H)) / H; y = sum(g * np.sin(2 * np.pi * np.cumsum(f * (1 + kay * np.exp(-q / ks))) / H) * np.exp(-q / d) for f, d, g in L); return y * np.clip(q / .0004, 0, 1)
def his(uz, a, b, d, tohum):
    q = np.arange(int(uz * H)) / H; x = suz(np.random.default_rng(tohum).standard_normal(len(q)), "bandpass", (a, b)); x = x * np.exp(-q / d); return x / np.abs(x).max()
def isabet():
    """İsabet bildirimi, tümüyle bize özgü: gerçek tetik tıkı + kuru tok gövde + kısacık çıtlama. Kafa: gerçek kırılma sesi ve kısa parlak tını. Öldürme: sıkı iki vuruş ve göğüs."""
    cat = lambda k, uz=.05: vurus("542556", .73, uz, [(60, -30), (500, -4), (1500, 1), (3500, 2), (7000, 0), (13000, -6)], 350, 30)   # kırılan havuç
    for i, k in enumerate((1., 1.05, .955)):
        t = par("D_21", 1.187, 1.225, .2, 25, [(60, -30), (900, -4), (2500, 3), (6000, 1), (12000, -5)], 500, k); g = tin(.075, [(620 * k, .011, 1.), (1490 * k, .009, .8), (2730 * k, .007, .5)], .35)
        yaz1(f"isabet_{i + 1}", karis(.085, (g / np.abs(g).max(), 0, .9), (t, 0, .9), (his(.03, 2200, 5200, .006, i), .0005, .5)), ["D_21", "sentez"], -12.5, son=30, bas=.15, cevre=0, c=0, sur=1.8)
    for i, k in enumerate((1., 1.06)):
        g = tin(.08, [(560 * k, .014, 1.), (1320 * k, .011, .8)], .35); p = tin(.16, [(2090 * k, .026, 1.), (3330 * k, .021, .7), (4710 * k, .013, .35)])
        yaz1(f"kafa_{i + 1}", karis(.19, (cat(k), 0, 1), (g / np.abs(g).max(), 0, .8), (p / np.abs(p).max(), .004, .42)), [542556, "sentez"], -12, son=80, bas=.15, cevre=0, c=0, sur=1.7)
    for i, k in enumerate((1., .94)):
        t = par("D_12", .3275, .40, .2, 45, [(60, -20), (500, -2), (2000, 1), (6000, -1), (12000, -5)], 200, .9 * k); a = tin(.12, [(196 * k, .024, 1.), (392 * k, .018, .6), (784 * k, .012, .5)], .5, .008); b = tin(.18, [(131 * k, .038, 1.), (262 * k, .026, .7), (524 * k, .016, .5), (1310 * k, .01, .35)], .45, .01)
        yaz1(f"oldurme_{i + 1}", karis(.3, (a / np.abs(a).max(), 0, .7), (t, 0, .6), (b / np.abs(b).max(), .05, 1), (cat(k, .07), .05, .55), (par("D_16", .3745, .42, .2, 30, None, 300, .85 * k), .05, .45)), ["D_12", "D_16", 542556, "sentez"], -10.5, son=110, bas=.15, cevre=.05, c=0, sur=1.9)
def esle(tur, tilt):
    """Bütün adımlar tek silah, tek mikrofon gibi duyulsun: aynı işin çeşitleri ortak renge, her iş de setin ortak rengine doğru çekilir (bant başına en çok 7 dB). tilt: setin geneline verilen son renk. Düzeyler korunur."""
    import re; G = {}
    for f in sorted(os.listdir(TAS)):
        if f.startswith(tur) and f.endswith(".wav") and "mekanizma" not in f: G.setdefault(re.sub(r"_\d+\.wav$", "", f), []).append(f)
    kn = np.geomspace(60, 14000, 15); m = np.sqrt(kn[1:] * kn[:-1]); B = {a: [bantlar(oku(TAS + f), 14) for f in L] for a, L in G.items()}; ort = np.mean([np.mean(b, 0) for b in B.values()], 0); t = np.interp(np.log(m), np.log([p[0] for p in tilt]), [p[1] for p in tilt])
    for a, L in G.items():
        o = np.mean(B[a], 0)
        for f, b in zip(L, B[a]):
            d = np.clip((o - b) * .85 + (ort - o) * .45, -7, 7); d = np.convolve(np.pad(d, 1, "edge"), (.2, .6, .2), "valid") + t; x = oku(TAS + f); y = bas_son(egri(x, list(zip(m, d))), .3, 40); y = y * gen(gurluk(x) - gurluk(y)); yaz(TAS + f, sinirla(y, -1.6) if tepe(y) > -1.6 else y)
def denetle():
    import wave
    for f in sorted(os.listdir(TAS)):
        if not f.endswith(".wav"): continue
        w = wave.open(TAS + f); x = oku(TAS + f); m = np.abs(x); i = int(np.argmax(m > m.max() * .03)); z = zarf(x, 1.5); v = np.argmax(z); s = []
        if tepe(x) > -1.3: s.append("TEPE")
        if i / H > .005: s.append("GECİKME")
        if (w.getnchannels(), w.getframerate(), w.getsampwidth()) != (1, 44100, 2): s.append("BİÇİM")
        if m[0] > .004 or m[-1] > .002: s.append("UÇ")
        if abs(x.mean()) > .002: s.append("DC")
        print(f"{f[:-4]:22s} {len(x)/H*1000:5.0f} ms  tepe {tepe(x):5.1f}  gür {gurluk(x):5.1f}  baş {1000*i/H:3.1f} ms  ana vuruş {1000*v/H:4.0f} ms  merkez {merkez(x):5.0f} Hz", *s)
def serit(ad, L, ara=.7):
    """Dinleme şeridi: L içindeki her öğe (dosya adı, ses düzeyi) ara saniye arayla."""
    r = []
    for q in L: a, v = q if isinstance(q, tuple) else (q, 1.); p = oku(f"{TAS}{a}.wav") * v; r.append(np.concatenate([p, np.zeros(max(0, int(ara * H) - len(p)))]))
    os.makedirs(f"{K}/ham/silah_dinle", exist_ok=True); yaz(f"{K}/ham/silah_dinle/{ad}.wav", np.concatenate(r))
def yerlestir():
    h = f"{KOK}/{YOL}"; os.makedirs(h, exist_ok=True); n = 0
    for f in os.listdir(TAS):
        if f.endswith(".wav"): shutil.copyfile(TAS + f, h + f); n += 1
    print(n, "dosya yerinde")
ACIK = {l.split(" | ")[0]: (l.split(" | ")[1], l.strip().split(",")[-1].strip()) for l in open(SH + "liste.txt", encoding="utf8") if " | " in l}
def kunye(k):
    """Kaynağın KAYNAK.txt'de görünecek hâli; lisansı burada da denetler."""
    if k.isdigit():
        v = json.load(open(f"{K}/ham/kayit/{k}.json", encoding="utf8")); assert v["cc0"], k; return f'"{v["ad"]}", {v["yazar"]}, {v["adres"]}, CC0 1.0'
    if k.startswith("fsd_"):
        for s in ("dev", "eval"):
            v = json.load(open(f"{K}/ham/dizin/FSD50K.metadata/{s}_clips_info_FSD50K.json", encoding="utf8")).get(k[4:])
            if v: assert "publicdomain/zero" in v["license"], k; return f'"{v["title"]}", {v["uploader"]}, freesound {k[4:]} (FSD50K), CC0 1.0'
    s, a = ACIK[k.rstrip("P")]; return f"{s}: {'tek atış' if k[-1] == 'P' else a} ({k}.wav), CC0 1.0"
def kaynak():
    p = f"{KOK}/Features/Silahlar/KAYNAK.txt"; t = open(p, encoding="utf8").read(); bas, sonu = "--- Silah mekanik sesleri (Resources/KaosSilah, ArtSource/ses/silah.py, hepsi CC0 1.0) ---", "--- silah mekanik sesleri sonu ---"; import re
    d = json.load(open(KUN, encoding="utf8")); g = [bas, "Silah adıyla yazılan parçalar The Free Firearm Sound Library'nin ham kayıtlarıdır (Ben Jaszczak, Brian Nelson, Kevin Heras, Matthew Nanney; Still North Media).", "CC0 1.0, sayfasında yazıyor: https://archive.org/details/the-free-firearm-sound-effects-library-by-still-north-media", "FSD50K parçaları https://huggingface.co/datasets/Fhrozen/FSD50k adresinden; lisansları veri kümesinin kendi künyesinden (https://zenodo.org/records/4060432).", "'sentez' yazanlar kendi üretimimiz.", ""]
    for a in sorted(d):
        if os.path.exists(f"{KOK}/{YOL}{a}.wav"): g.append(f"Resources/KaosSilah/{a}.wav: " + "; ".join("sentez" if k == "sentez" else kunye(k) for k in d[a]))
    t = re.sub(re.escape(bas) + ".*?" + re.escape(sonu) + r"\n?", "", t, flags=re.S).rstrip() + "\n\n" + "\n".join(g + [sonu]) + "\n"; open(p, "w", encoding="utf8", newline="\n").write(t); print(len(g) - 6, "satır")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    for f in sys.argv[1:] or ("tufek", "tabanca", "ortak", "yere", "kuyruk", "isabet"): globals()[f]()
