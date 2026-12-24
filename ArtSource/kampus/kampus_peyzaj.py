"""Kampüsün peyzajı: zemin karışımını (çim, kuru ot, kızıl toprak, açık toprak) ve bitki türlerini bölge bölge yeniden kurar.
  python kampus_peyzaj.py <Assets/KAOS/Features>      Sonra salamis_yama.py çalışmalı (o, caddenin altında kalan bitkileri siler).
Başlangıç verisi kampus_peyzaj_ilk.npz içinde (kampus_zemin.py'nin ilk çıktısı), bu yüzden kaç kez çalıştırılsa aynı sonucu verir.
Bölgeler sokaktan ve havadan bakılarak elle yazıldı. Koordinat: kampüs metresi, x doğu, y kuzey."""
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as N
from scipy.spatial import cKDTree
import contourpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kampus_zemin_ek as EK
F = sys.argv[1]; D = os.path.dirname(os.path.abspath(__file__)); V = F + "/Kampus/"; n = 2048; X0, Y1, GX, GY = -720, 820, 1360, 1680; ilk = np.load(D + "/kampus_peyzaj_ilk.npz"); R = np.random.default_rng(4)
mask = lambda ad: np.unpackbits(ilk[ad]).reshape(n, n).astype(bool); ASF, PAR, BINA = mask("asfalt"), mask("parke"), mask("bina"); ZEMIN = mask("zemin"); px = lambda x, y: ((x - X0) / GX * n, (Y1 - y) / GY * n); OL = n / GX, n / GY   # piksel / metre
YY, XX = np.mgrid[0:n, 0:n]; WX, WY = X0 + (XX + .5) / OL[0], Y1 - (YY + .5) / OL[1]
yum = lambda a, m: N.gaussian_filter(a.astype(np.float32), (m * OL[1], m * OL[0])); uz = lambda m: N.distance_transform_edt(~m, sampling=(1 / OL[1], 1 / OL[0])).astype(np.float32)
def bulut(m, okt=3):
    """m metrelik lekeler, 0 ortalamalı, 1 sapmalı."""
    a = np.zeros((n, n), np.float32)
    for o in range(okt): h = yum(R.standard_normal((n, n)), m / 2 ** o / 2); a += h / h.std() * .6 ** o
    return a / a.std()
def alan(poli, yumus=2.5):
    im = Image.new("L", (n, n)); d = ImageDraw.Draw(im); [d.polygon([px(*p) for p in q], fill=255) if len(q) > 1 else d.ellipse([*px(q[0][0] - q[0][2], q[0][1] + q[0][2]), *px(q[0][0] + q[0][2], q[0][1] - q[0][2])], fill=255) for q in poli]; return yum(np.asarray(im) / 255., yumus)
def ciz(g):
    """shapely alanı -> piksel maskesi"""
    im = Image.new("1", (n, n)); d = ImageDraw.Draw(im)
    for q in EK.parca(g): d.polygon([px(*p) for p in q.exterior.coords], fill=1); [d.polygon([px(*p) for p in h.coords], fill=0) for h in q.interiors]
    return np.asarray(im)
_y, _p = ciz(EK.HEPSI), ciz(EK.unary_union(EK.PATIKA + EK.ASFALT)); PAR = PAR & ~_y | _p; ZEMIN = (ZEMIN | _y) & ~_p   # kampus_zemin_ek.py'nin çim yatakları ve patikaları
# ---- bölgeler
CIMLIK = [[(178, -262), (232, -256), (300, -262), (318, -318), (322, -370), (306, -430), (300, -470), (240, -482), (200, -440), (186, -395), (150, -350)],   # CL Meydanı ve kütüphane
          [(56, -128), (60, -60), (52, 0), (84, 20), (150, -20), (206, -92), (112, -128)], [(226, -62), (300, -108), (290, -172), (246, -160)], [(-60, 100), (-64, 176), (-6, 176), (0, 100)],   # Mimarlık, Merkez Kafeterya, CMPE önü
          [(-50, -338), (-46, -425), (44, -425), (44, -338)], [(-190, -345), (-190, -440), (-40, -440), (-40, -345)], [(18, -20), (30, -110), (56, -110), (56, 40), (30, 40)], [(362, -300), (396, -352), (380, -352), (330, -262), (344, -256)],   # Rektörlük, spor salonu, CIVIL ile yol arası, MECH yolunun batısı
          [(380, -392), (440, -392), (440, -452), (384, -452)], [(-262, 20), (-206, -8), (-250, -78), (-300, -40)], [(-146, 26), (-122, 26), (-116, -8), (-146, -4)], [(-196, 12), (-140, 26), (-136, -4), (-186, -8)], [(-130, -66), (-70, -100), (-64, -118), (-150, -90)],
          [(-420, 392), (-330, 392), (-318, 330), (-390, 322)], [(-362, 292), (-300, 292), (-296, 170), (-340, 170)], [(-203, 4), (-186, 6), (-155, -8), (-168, -38), (-176, -50), (-192, -46), (-206, -18)], [(-165, -10), (-118, -10), (-118, -28), (-166, -42)], [(-114, 228), (-58, 192), (-60, 185), (-116, 222)], [(74.4, -140, 14)], [(38, -447, 14)]]
YESIL = [[(-137, 385), (-33, 400), (-14, 300), (-36, 250), (-92, 262), (-137, 300)], [(-480, 300), (-384, 300), (-372, 192), (-480, 192)], [(-280, 246), (-195, 246), (-180, 160), (-270, 160)], [(-264, -54), (-171, -54), (-150, -170), (-264, -190)]]   # biçilmeyen ama yeşil boş arsalar
KIZIL = [EK.yer("DAU1", [(-25, 13), (-11, 13), (-7, 0), (-10, -26), (-23, -26), (-27, 0)]), [(-131, 72), (-112, 78), (-82, 60), (-74, 20), (-60, -14), (-74, -38), (-92, -36), (-116, 0), (-126, 30)], [(-171, 385), (-138, 385), (-134, 300), (-160, 290)], [(-352, -290), (-330, -300), (-334, -326), (-358, -322)]]   # IENG arkasındaki fidanlık, DAÜ 2'nin doğusu
KORU = [[(378, -266), (440, -250), (452, -330), (410, -348), (392, -330)], [(118, -432), (200, -424), (234, -480), (180, -512), (140, -470)], [(-272, -250), (-208, -250), (-206, -342), (-268, -338)]]   # sık, düzenli dikilmiş çam koruları
ACIK = [[(-352, -76), (-268, -76), (-262, -150), (-350, -150)], [(-262, 232), (-236, 236), (-204, 190), (-226, 176)]]   # çiğnenmiş boş alan
PL = lambda kod, *P, s=0: EK.yer(kod, P, s)
AGACSIZ = [PL("PRIMELIVINGDORM", (-62, 18), (72, 18), (72, 31), (-62, 31)), PL("PRIMELIVINGDORM", (-19, 2), (29, 2), (29, -24), (62, -24), (62, -42), (-19, -31)), PL("AKDENIZDORM", (-60, 43), (30, 43), (30, 63), (-60, 63)), PL("HOMEDORM", (16, -36), (46, -36), (50, -12), (20, -12)), PL("NOVELDORM", (-6, 24.5), (22, 24.5), (22, 39), (-6, 39)), [(-480, 380), (-466, 386), (-463, 392), (-478, 389)], [(236, -640), (226, -628), (214, -626), (212, -636), (222, -640)]]   # ilk veride ağaç var, gerçekte yok
CAMYOL = [PL("MARMARADORM", (22, -60), (60, -60), (60, 60), (22, 60)), PL("LONGSONDORM", (-60, -52), (-30, -52), (-30, 34), (-60, 34))]   # yol boyu karabiber değil çam ve kazuarina
PALMYOL = [[(-8, -414), (-26, -394), (-45, -366), (-61, -331), (-81, -288), (-114, -213), (-139, -154), (-157, -111), (-177, -67), (-196, -40), (-244, 11), (-279, 51)], [(-232, 91), (-213, 98), (-158, 117), (-134, 126), (-115, 134), (-103, 138)]]   # iki yanı baştan sona palmiye olan yollar (Leonardo da Vinci, Charles Darwin)
# ---- bitki verisi
ad = [q for q in str(ilk["tur"]).split("\n") if q]; b = ilk["yer"].tobytes(); y = 4; BIT = {}
for a in ad: k = int(np.frombuffer(b, np.int32, 1, y)[0]); BIT[a] = np.frombuffer(b, np.float32, k * 6, y + 4).reshape(k, 6).copy(); y += 4 + k * 24
oku = lambda A, x, y: A[min(n - 1, max(0, int((Y1 - y) * OL[1]))), min(n - 1, max(0, int((x - X0) * OL[0])))]
dASF, dPAR, dBINA = uz(ASF), uz(PAR), uz(BINA); cimlik, yesil, kizil, koru, acik = (alan(q) for q in (CIMLIK, YESIL, KIZIL, KORU, ACIK)); agacsiz, camyol = alan(AGACSIZ, .3), alan(CAMYOL, .3); camY = np.zeros((n, n), np.float32)
for a in ("cam_0", "cam_1", "cam_2"): np.add.at(camY, (np.clip(((Y1 - BIT[a][:, 2]) * OL[1]).astype(int), 0, n - 1), np.clip(((BIT[a][:, 0] - X0) * OL[0]).astype(int), 0, n - 1)), 1)
camY = yum(camY, 4.0) * OL[0] * OL[1]   # m2'ye düşen çam
# ---- zemin
k = np.kron(ilk["kontrol"], np.ones((2, 2, 1))).astype(np.float32) / 15; k = np.stack([yum(k[..., i], 2.2) for i in range(4)], -1); k /= np.maximum(k.sum(-1, keepdims=True), 1e-3); b1, b2, b3 = bulut(26), bulut(7), bulut(2.5)
ic = np.clip((WX * .8 + WY * .62 - 160) / -60, 0, 1)   # 1: kampüs, 0: caddenin doğusu
yol = np.exp(-(dASF / 7.0) ** 2) * ic
yes = .34 + .22 * ic + .40 * k[..., 0] - .22 * k[..., 3] + .22 * yol + .13 * b1 + .10 * b2; yes = np.clip(np.maximum(np.maximum(yes, yesil * (.74 + .16 * b1 + .10 * b2)), cimlik * (.97 + .05 * b1)), 0, 1)
golge = np.clip(camY * 26 - .35, 0, 1) * (1 - .85 * cimlik); top = np.maximum(golge * (.62 + .16 * b2 + .10 * b3), .75 * k[..., 2] * (1 - cimlik) * (1 - .6 * yesil)); top = np.maximum(top, koru * (.66 + .14 * b2 + .10 * b3)); top = np.maximum(top, kizil * (1.0 + .06 * b2)); top = np.clip(top * (1 - .75 * yol * (1 - kizil)), 0, 1)
kenar = np.exp(-(dPAR / .9) ** 2) * (1 - cimlik) * .42 + np.exp(-(dASF / .8) ** 2) * (1 - ic) * .5; aci = np.clip(.62 * k[..., 3] ** 1.3 * (1 - cimlik) * (1 - .55 * yesil) * (1.05 - .55 * yol) + kenar + .07 * b3, 0, 1); aci = np.maximum(aci * (1 - top), acik * (.85 + .12 * b2)); aci = np.clip(aci, 0, 1)
# ağaç dipleri çıplak toprak
dip = np.zeros((n, n), np.float32)
for a, q in BIT.items():
    if a.split("_")[0] in ("cam", "biber", "ficus", "servi", "palmiye", "zeytin"): dip[np.clip(((Y1 - q[:, 2]) * OL[1]).astype(int), 0, n - 1), np.clip(((q[:, 0] - X0) * OL[0]).astype(int), 0, n - 1)] = 1
dip = np.clip(yum(dip, .62) * 5.2, 0, .82); top = np.maximum(top, dip * (.9 + .1 * b3))
W = np.stack([(1 - top) * (1 - aci) * yes, (1 - top) * (1 - aci) * (1 - yes), top, (1 - top) * aci], -1); W = np.clip(W, 0, 1) ** 1.35; W /= W.sum(-1, keepdims=True); print("zemin payı (kampüs içi) çim %.2f kuru %.2f kızıl %.2f açık %.2f" % tuple(W[(ic > .9) & ~ASF & ~PAR & ~BINA].mean(0)))
Image.fromarray((W * 255).round().astype(np.uint8), "RGBA").save(V + "Textures/Zemin_Kontrol.png", optimize=True)
# yakına çizilen ot kümeleri (CimCizer): piksel başına 2 bit; 0 yok, 1 çim, 2 kuru ot, 3 seyrek
ot = np.where(top > .34, 3, np.where(aci > .5, 3, np.where(yes > .56, 1, 2))); ot[~N.binary_erosion(ZEMIN, iterations=1) | (dASF < .5) | (dPAR < .45) | (dBINA < .5) | (dip > .5) & (cimlik < .5)] = 0; o = ot.astype(np.uint8).reshape(-1, 4); open(V + "Data/Ot.bytes", "wb").write((o[:, 0] | o[:, 1] << 2 | o[:, 2] << 4 | o[:, 3] << 6).astype(np.uint8).tobytes())
# ---- bitkiler
YENI = ["okaliptus_0", "okaliptus_1", "kazuarina_0", "hurma_0", "dut_0", "cayir_0"]; CIK = {a: [] for a in sorted(set(ad) | set(YENI))}; rnd = random.Random(12); AGAC = ("cam", "biber", "ficus", "servi", "palmiye", "zeytin")
def koy(tur, x, y, s=1., a=None, sx=1.): v = {"cam": 3, "biber": 3, "ficus": 2, "zeytin": 2, "servi": 2, "palmiye": 3, "okaliptus": 2, "cali": 2, "ot": 2}.get(tur, 1); CIK[tur if "_" in tur else f"{tur}_{rnd.randrange(v)}"].append((x, 0., y, rnd.uniform(-180, 180) if a is None else a, s, sx))
sec = lambda *q: rnd.choices([a for a, _ in q], [w for _, w in q])[0]; MUH = alan([[(-203, 4), (-186, 6), (-155, -8), (-150, 4), (-138, 26), (-184, 14), (-203, 12)], [(-203, 6), (-155, -7), (-118, -18), (-122, -28), (-166, -42), (-178, -50), (-192, -46), (-206, -18)], [(-139, 26), (-126, 26), (-114, -6), (-120, -10), (-138, 2)]], .3); ADA = [(74.4, -140, 12.5), (-134, 106, 7), (-137.5, 116, 6), (-64.5, 216.5, 3)]; TRIA = alan([[(-223, 150), (-192, 160), (-197, 174), (-228, 164)]], .3)
for a, q in BIT.items():
    for x, _, y, aci_, s, sx in q.tolist():
        t = a.split("_")[0]
        if t in AGAC + ("ot", "cali", "cicek", "bank", "cop") and oku(_p, x, y): continue   # sonradan kaplanan yer
        if t in AGAC + ("ot", "cali", "cicek", "begonvil") and any(math.hypot(x - cx, y - cy) < r for cx, cy, r in ADA): continue
        if t in AGAC + ("ot", "cali") and oku(TRIA, x, y) > .5 or t in AGAC + ("cali", "cicek") and oku(agacsiz, x, y) > .5: continue
        if t == "biber" and oku(camyol, x, y) > .5 and rnd.random() < .8: koy(sec(("cam", 5), ("kazuarina", 5)), x, y, s * .95); continue
        if t in AGAC + ("cali",) and oku(MUH, x, y) > .5 and not (t == "cam" and x < -178 and y < -22): continue   # mühendislik meydanı aşağıda elle dikilir
        if t not in AGAC + ("ot",): CIK[a].append((x, _, y, aci_, s, sx)); continue
        c, dy, db, kr, kz, cy_ = (float(oku(A, x, y)) for A in (cimlik, dASF, dBINA, koru, kizil, camY)); ici = float(oku(ic, x, y)) > .5
        if t == "ot":
            yg = float(oku(W[..., 0], x, y))
            if yg > .62: rnd.random() < .55 and koy("cayir", x, y, s * rnd.uniform(.55, .9))
            elif rnd.random() < .8: koy(a, x, y, s * rnd.uniform(.7, 1.05), aci_)
            continue
        if kz > .5: koy("zeytin" if t == "zeytin" else "cam", x, y, s if t == "zeytin" else s * .8, aci_); continue   # sıra sıra genç ağaç
        if t == "servi":
            if db < 7 and rnd.random() < .30 or rnd.random() < .12: CIK[a].append((x, 0, y, aci_, s, sx)); continue
            t = "cam" if cy_ > .025 or kr > .4 else sec(("biber", 46), ("cam", 26), ("ficus", 12), ("okaliptus", 8), ("kazuarina", 8)); koy(t, x, y, s * (.80 if t in ("okaliptus", "kazuarina") else .95)); continue
        if t == "palmiye":
            if (dy < 8.5 and (y > 95 or not ici)) or (db < 8 and rnd.random() < .35):
                v = 2 if -330 < x < -120 and 40 < y < 150 else rnd.choices((0, 1, 2), (4, 4, 2))[0]
                if x > -110 and x < -40 and 120 < y < 190 and dy < 9: koy("hurma", x, y, s * .9)
                else: CIK[f"palmiye_{v}"].append((x, 0, y, aci_, min(1.25, max(.8, s)), sx))
                continue
            t = "cam" if cy_ > .025 or kr > .4 else sec(("biber", 55), ("cam", 25), ("ficus", 12), ("dut", 8)); koy(t, x, y, s * .92); continue
        if t == "zeytin":
            if s < .8 and rnd.random() < .55: koy("cali", x, y, rnd.uniform(.8, 1.5)); continue
            CIK[a].append((x, 0, y, aci_, s, sx)); continue
        if t == "cam" and ici and dy < 9 and kr < .4 and oku(camyol, x, y) < .5 and rnd.random() < .6: koy("biber", x, y, min(1.1, s)); continue   # yol boyunca sıra sıra karabiber
        if t == "biber" and kr > .5: koy("cam", x, y, s); continue
        if t == "cam" and c > .6 and rnd.random() < .25: koy(sec(("biber", 7), ("okaliptus", 1.5), ("kazuarina", 1.5)), x, y, s * .85); continue
        CIK[a].append((x, 0, y, aci_, s, sx))
# Mimarlık göbeği: ortada servi, çevresinde budanmış çalı halkası ve çiçek yatağı
cx, cy = 74.4, -140; koy("servi", cx, cy, 1.35)
for i in range(26): t = i / 26 * math.tau; koy("cali", cx + 3.2 * math.cos(t), cy + 3.2 * math.sin(t), .95)
for i in range(44): t = i / 44 * math.tau; CIK["cit_0"].append((cx + 5.0 * math.cos(t), 0, cy + 5.0 * math.sin(t), math.degrees(t) * -1 + 90, .72, 1.0))
for r, m in ((6.2, 40), (7.0, 44)):
    for i in range(m): t = (i + (r > 6.5) / 2) / m * math.tau; koy("cicek", cx + r * math.cos(t), cy + r * math.sin(t), rnd.uniform(.6, .85))
# palmiyeli yollar: kaldırım dibindeki öbür ağaçlar kalkar, iki yana 8 m arayla palmiye dizilir
from shapely.geometry import LineString, Point; from shapely.prepared import prep
_yol = EK.unary_union([LineString(q) for q in PALMYOL]); _pal = prep(_yol.buffer(14, cap_style=2))
for a in CIK:
    if a.split("_")[0] in AGAC + ("okaliptus", "kazuarina", "hurma", "dut", "palmiye"): CIK[a] = [q for q in CIK[a] if not (oku(dASF, q[0], q[2]) < 7.2 and _pal.contains(Point(q[0], q[2])))]
_n = 0
for q in PALMYOL:
    q = LineString(q)
    for s in np.arange(3, q.length, 8.2):
        a, b = q.interpolate(s - .5), q.interpolate(s + .5); dx, dy = b.x - a.x, b.y - a.y
        for y_ in (-1, 1):
            for o_ in np.arange(3, 15, .4):
                x, y = a.x - dy * o_ * y_, a.y + dx * o_ * y_
                if oku(dASF, x, y) >= 3.7:
                    if oku(dASF, x, y) < 5.2 and oku(dBINA, x, y) > 2 and (oku(ZEMIN, x, y) or oku(dPAR, x, y) == 0): CIK[f"palmiye_{rnd.choices((0, 1, 2), (4, 4, 1))[0]}"].append((x + rnd.gauss(0, .15), 0, y + rnd.gauss(0, .15), rnd.uniform(-180, 180), rnd.uniform(.95, 1.25), 1.1)); _n += 1
                    break
print("palmiyeli yola dizilen", _n)

# kampüs yollarının iki yanı: kaldırımın arkasında, ağaçsız kalan yerlere karabiber sırası
AG = lambda: np.array([(q[0], q[2]) for a, L in CIK.items() if a.split("_")[0] in AGAC + ("okaliptus", "kazuarina", "hurma", "dut") for q in L]); ZEM = ZEMIN
aday = np.argwhere((dASF > 4.3) & (dASF < 5.9) & (ic > .9) & (dPAR > .7) & (dBINA > 3.2) & (kizil < .3) & (agacsiz < .3) & ZEM); R.shuffle(aday); yeni = []; ag = cKDTree(AG()); esya = cKDTree(np.array([(q[0], q[2]) for a in ("direk", "lamba", "durak", "bank", "cop", "konteyner") for q in CIK.get(a, [])])); XY = np.stack([WX[aday[:, 0], aday[:, 1]], WY[aday[:, 0], aday[:, 1]]], 1); uy = (ag.query(XY)[0] > 6.2) & (esya.query(XY)[0] > 1.6)
for x, y in XY[uy].tolist():
    if any(math.hypot(x - cx, y - cy) < r for cx, cy, r in ADA) or any(abs(x - a) < 7 and math.hypot(x - a, y - b) < 7 for a, b in yeni): continue
    yeni.append((x, y)); koy(sec(("cam", 5), ("kazuarina", 5)) if oku(camyol, x, y) > .5 else sec(("biber", 82), ("cam", 12), ("ficus", 6)), x, y, rnd.uniform(.78, 1.05))
# patikaların kenarındaki budanmış çitler: parke kenarı boyunca, aralıklı
cit = 0
for c in contourpy.contour_generator(z=dPAR).lines(.62):
    c = np.stack([X0 + (c[:, 0] + .5) / OL[0], Y1 - (c[:, 1] + .5) / OL[1]], 1); d_ = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    if d_[-1] < 12: continue
    s_ = np.arange(0, d_[-1], .92); P = np.stack([np.interp(s_, d_, N.gaussian_filter1d(c[:, k], 2.2, mode="nearest")) for k in (0, 1)], 1); g_ = N.gaussian_filter1d(R.standard_normal(len(s_)), 9); esik = np.quantile(g_, .88) if len(g_) > 20 else 9
    for k in range(1, len(P) - 1):
        x, y = P[k]
        if g_[k] < esik or oku(ic, x, y) < .9 or oku(dASF, x, y) < 4.2 or oku(dBINA, x, y) < 1.3 or not oku(ZEM, x, y) or oku(koru, x, y) > .3 or oku(kizil, x, y) > .3 or abs(x - 235) < 75 and abs(y + 310) < 60: continue
        dx, dy = P[k + 1] - P[k - 1]; CIK["cit_0"].append((x, 0, y, -math.degrees(math.atan2(dy, dx)), rnd.uniform(.62, .72), 1.45)); cit += 1
print("yol boyuna eklenen ağaç", len(yeni), "yeni çit", cit)
# yol kenarındaki boşluklara çalı kümesi: CL yolunun doğusu, koruların önü
def sira(P, ara, f, oyna=.5):
    for (xa, ya), (xb, yb) in zip(P, P[1:]):
        m = max(1, int(math.dist((xa, ya), (xb, yb)) / ara))
        for i in range(m): x, y = xa + (xb - xa) * i / m + rnd.gauss(0, oyna), ya + (yb - ya) * i / m + rnd.gauss(0, oyna); (oku(dASF, x, y) > .7 and oku(dPAR, x, y) > .5 and oku(dBINA, x, y) > .8) and f(x, y)
sira([(376, -270), (398, -306), (412, -330)], 1.5, lambda x, y: koy("cali", x, y, rnd.uniform(1.2, 2.1)), .9); sira([(128, -430), (170, -424)], 2.4, lambda x, y: koy("cali", x, y, rnd.uniform(.9, 1.4)), .8)
sira([(-150, 133.5), (-118, 144), (-92, 156), (-72, 169)], 9.0, lambda x, y: koy("hurma", x, y, rnd.uniform(.8, 1.0)), .3)   # Alfam Vista'nın güneyindeki hurmalar
# mühendislik meydanı: çimlerin kenarında ve batıdaki çimin içinde sıra sıra genç palmiye
def palm(x, y): CIK[f"palmiye_{rnd.choices((0, 1), (6, 4))[0]}"].append((x, 0, y, rnd.uniform(-180, 180), rnd.uniform(.72, .95), 1.)) if oku(dPAR, x, y) > .4 and oku(dBINA, x, y) > 2.5 and all(math.hypot(x - q[0], y - q[2]) > 2.6 for i in (0, 1, 2) for q in CIK[f"palmiye_{i}"]) else None
def boyunca(P, ara):
    for (xa, ya), (xb, yb) in zip(P, P[1:]):
        for i in range(max(1, round(math.dist((xa, ya), (xb, yb)) / ara))): u = i * ara / math.dist((xa, ya), (xb, yb)); palm(xa + (xb - xa) * u + rnd.gauss(0, .12), ya + (yb - ya) * u + rnd.gauss(0, .12))
boyunca([(-179, 9.5), (-156, 1.8), (-150.6, 4.2), (-141.6, 26)], 3.9); boyunca([(-134.4, 21), (-135, 3.4), (-128, -.6), (-116, -6.4)], 3.9); boyunca([(-196, 6.6), (-178, 1.4), (-160.2, -5), (-171, -38)], 3.9); boyunca([(-150.6, -13), (-161.4, -36)], 3.9); boyunca([(-148.4, -12.4), (-124, -23)], 3.9); boyunca([(-158, -37.4), (-126, -25.6)], 4.2)
for i in range(8):
    for j in range(7):
        x, y = -192 + i * 4.0 + j * 1.3, -2 - j * 4.0 - i * 1.25
        if y > -34 and oku(MUH, x, y) > .5 and rnd.random() < .8: palm(x, y)
koy("palmiye_1", -146.5, -4, 1.0); [koy("cicek", -146.5 + r * math.cos(i / m * math.tau), -4 + r * math.sin(i / m * math.tau), rnd.uniform(.6, .85)) for r, m in ((1.1, 7), (1.9, 13)) for i in range(m)]
# Longson avluları: yuvarlağın ortasında ağaç, doğusunda budanmış yay; ön meydanda bayraklar
for (x, y), r, a0, a1 in (((-332.6, 267.4), 7.9, -85, 85), (EK.LB, 7.8, -20, 120), (EK.LB, 7.8, 165, 300)):
    m = int(math.radians(a1 - a0) * r / .92); [CIK["cit_0"].append((x + r * math.cos(t), 0, y + r * math.sin(t), 90 - math.degrees(t), .62, 1.4)) for t in (math.radians(a0 + (a1 - a0) * i / m) for i in range(m + 1))]
koy("zeytin", -332.6, 267.4, 1.0); koy("ficus", *EK.LB, .7); [CIK[f"bayrak_{t}"].append((-346 + i * .8, 0, 229.4 + i * 2, 20, 1., 1.)) for i, t in enumerate(("kktc", "dau", "tc"))]
# Alfam Vista'nın önündeki şerit: küçük palmiyeler ve çalılar
for a, b in (((-112, 224.6), (-95.5, 213.6)), ((-81.5, 203.2), (-67, 193.8))):
    for i in range(5): x, y = a[0] + (b[0] - a[0]) * (i + .3) / 5, a[1] + (b[1] - a[1]) * (i + .3) / 5; CIK["palmiye_0"].append((x, 0, y, rnd.uniform(-180, 180), rnd.uniform(.55, .7), 1.)); koy("cali", x + (b[0] - a[0]) * .1, y + (b[1] - a[1]) * .1, rnd.uniform(.6, .9))
# Alfam ofisinin arkasından DAÜ 2'ye uzanan boş arsa: sık çalılık, arada tek tük ağaç
CL_ = alan([[(-134, 385), (-100, 395), (-62, 385), (-28, 322), (-28, 285), (-58, 268), (-108, 268), (-132, 300)]], 3); _b = bulut(9, 2); say_ = 0
for x, y in R.uniform((-136, 266), (-26, 396), (2600, 2)).tolist():
    if oku(CL_, x, y) < .5 or oku(_b, x, y) < .05 or oku(dASF, x, y) < 2 or oku(dPAR, x, y) < 1.2 or oku(dBINA, x, y) < 3 or not oku(ZEM, x, y): continue
    if rnd.random() < .34: koy("cali", x, y, rnd.uniform(1.3, 2.7)); say_ += 1
    elif rnd.random() < .035: koy(sec(("zeytin", 5), ("biber", 3), ("cam", 2)), x, y, rnd.uniform(.7, 1.05))
print("çalılık", say_)
sira([(-290, 85), (-168, 128)], 9.0, lambda x, y: koy("palmiye_2", x, y, rnd.uniform(.95, 1.12)), .2)   # teknik işler otoparkının önündeki uzun palmiyeler
# yurt önleri: Prime Living'in duvar dibindeki alçak çit, Akdeniz'in girişindeki iki sıra palmiye
def dizi(kod, a, b, ara, f, s=0):
    (xa, ya), (xb, yb) = EK.yer(kod, (a, b), s); m = max(1, round(math.dist(a, b) / ara)); [f(xa + (xb - xa) * (i + .5) / m, ya + (yb - ya) * (i + .5) / m, -math.degrees(math.atan2(yb - ya, xb - xa))) for i in range(m)]
for a, b in (((-58, 19.7), (-17, 19.7)), ((25.4, 19.7), (69, 19.7))): dizi("PRIMELIVINGDORM", a, b, .92, lambda x, y, r: CIK["cit_0"].append((x, 0, y, r, rnd.uniform(.66, .78), 1.4)))
for u, v, s in ((3.5, 31, 1.15), (-3, 30.5, .95), (16.5, 30, 1.2)): (x, y), = EK.yer("NOVELDORM", [(u, v)]); koy("ficus", x, y, s)   # Novel'in yuvarlak ucunun önündeki kauçuklar
for v in (46.8, 59.4): dizi("AKDENIZDORM", (-50, v), (6, v), 6.4, lambda x, y, r: CIK[f"palmiye_{rnd.choice((0, 1))}"].append((x, 0, y, rnd.uniform(-180, 180), rnd.uniform(.95, 1.2), 1.15)))
# son süzgeç: gövdesi asfaltın 60 cm'den içinde kalan ve başka ağaca 1 m'den yakın duran ağaçlar atılır
icASF = uz(~ASF); _t = [(a, i) for a, L in CIK.items() if a.split("_")[0] in AGAC + ("okaliptus", "kazuarina", "hurma", "dut") for i in range(len(L))]; _p = np.array([(CIK[a][i][0], CIK[a][i][2]) for a, i in _t]); at = {k for k, (x, y) in enumerate(_p.tolist()) if oku(icASF, x, y) > .6}
for i, j in sorted(cKDTree(_p).query_pairs(1.0)): i in at or j in at or at.add(j)
for a in CIK: sil = {_t[k][1] for k in at if _t[k][0] == a}; CIK[a] = [q for i, q in enumerate(CIK[a]) if i not in sil]
print("yoldan ve üst üste duranlardan atılan ağaç", len(at))
o = [np.int32(len(CIK)).tobytes()]
for a, q in CIK.items(): q = np.array(q, np.float32).reshape(-1, 6); o += [np.int32(len(q)).tobytes(), q.tobytes()]
open(V + "Data/Yerlesim.bytes", "wb").write(b"".join(o)); open(V + "Data/Yerlesim_turler.txt", "w").write("\n".join(CIK)); say = {}
for a, q in CIK.items(): say[a.split("_")[0]] = say.get(a.split("_")[0], 0) + len(q)
print({a: say[a] for a in (*AGAC, "okaliptus", "kazuarina", "hurma", "dut", "cali", "cayir", "ot", "cit")})
