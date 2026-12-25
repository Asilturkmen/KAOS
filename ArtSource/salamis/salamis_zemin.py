"""Salamis Yolu'nun doğu yakası: eksik asfalt, kaldırım, bordür, arsalar ve sokak eşyası.
  python salamis_zemin.py <geçici klasör> <SalamisYolu/Data klasörü>      (shapely, numpy, pillow ister)
Çıktı: zemin.npz (kampus_zemin_fbx.py ile FBX olur), sekil.pkl (harita ve ayıklama okur), Yerlesim.bytes. Kot ve malzeme adları kampus_zemin.py ile aynıdır."""
import sys, math, os, random, pickle, json
import numpy as np, shapely, contourpy
from scipy import ndimage
from shapely import wkt
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, substring
from shapely.prepared import prep
from PIL import Image, ImageDraw
from salamis_plan import O, PLAN, ON, ARKA, CRASH, NOVEL
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../kampus")); from cevre_yol import asfalt as _dis_yol; DISYOL = _dis_yol()   # kampüsün dışına süren yollar (kampus_cevre.py çizer): burada boş bırakılır
CIK, VERI = sys.argv[1:3]; rnd = random.Random(11)
CEVRE, SINIR, ESKI = (wkt.loads(O[k]) for k in ("cevre", "sinir", "asfalt")); parca = lambda g: [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for x in getattr(g, "geoms", []) for q in parca(x)]
temiz = lambda g, r=.12: unary_union(parca(g)).buffer(-r, join_style=2).buffer(r, join_style=2)
GEN = dict(primary=9, trunk=8.5, tertiary=8, residential=7, service=5.8); ALIN = {"Bahriyeli Sokak", "Abajur Sokak", "Avlu Sokak", "Saklanbaç Sokak"}
yol = [(s["ad"], s["tur"], LineString(s["cizgi"])) for s in O["sokak"]]; KUZEY, GUNEY = -62, -594
ana = [g for a, t, g in yol if t == "primary"]; yan = [(a, g) for a, t, g in yol if a in ALIN]
ANA = unary_union([g.buffer(4.5, cap_style=2) for g in ana] + [Point(p).buffer(4.5) for g in ana for p in (g.coords[0], g.coords[-1])]); YAN = unary_union([g.buffer(3.5, cap_style=2) for _, g in yan] + [Point(p).buffer(3.5) for _, g in yan for p in (g.coords[0], g.coords[-1])])
YAN = unary_union([YAN, Point(566, -216).buffer(8.5)])   # Abajur Sokak'ın sonunda dönüş cebi
ALAN = box(200, GUNEY - 18, 704, 40)   # x = 704: dağların eteği
tum = unary_union([ANA, YAN]).buffer(2.2).buffer(-2.2)   # kavşak köşeleri yuvarlansın
BINA = unary_union([Polygon(PLAN[n]).buffer(0) for n in ON + ARKA])
yeni = temiz(tum.intersection(ALAN).difference(ESKI).difference(BINA.buffer(1.2, join_style=2))); ASF = unary_union([ESKI, yeni]).buffer(.02)
# doğu yakası: yol ekseninin en doğudaki noktalarından geçen çizginin doğusu
ek = {}
for g in ana:
    for s in np.arange(0, g.length, 3):
        p = g.interpolate(s); k = round(p.y / 4)
        if GUNEY - 60 < p.y < 60: ek[k] = max(ek.get(k, (-1e9, 0)), (p.x, p.y))
eks = [ek[k] for k in sorted(ek)]; DOGU = Polygon([*eks, (760, eks[-1][1]), (760, eks[0][1])]).buffer(0)
bah = [g for a, g in yan if a == "Bahriyeli Sokak"][0]; av = [g for a, g in yan if a == "Avlu Sokak"][0]
ada = Polygon([*[p for p in eks if GUNEY + 10 < p[1] < KUZEY], *sorted(bah.coords, key=lambda p: -p[1])]).buffer(0)
serit_ = box(200, GUNEY, 760, KUZEY); on = temiz(ANA.buffer(16, join_style=2).intersection(DOGU).intersection(serit_).intersection(ada.buffer(6, join_style=2)).difference(ASF), .5)
yank = unary_union([g.buffer(5.4, cap_style=2) for _, g in yan]).intersection(ALAN).intersection(DOGU).difference(ASF)
KALD = temiz(unary_union([on, yank]).buffer(.5, join_style=2).buffer(-.5, join_style=2).difference(ASF).difference(BINA), .25)
arka = unary_union([Polygon(PLAN[n]).buffer(5.5) for n in ARKA] + [bah.buffer(9), ada]).buffer(6).buffer(-6)
gobek = Polygon(max((h for q in parca(ASF) for h in q.interiors if Polygon(h).contains(Point(474.5, -314.5))), key=lambda h: Polygon(h).area)).difference(CEVRE)   # çember göbeğinin kampüs zemini dışında kalan dilimi
ARSA = temiz(unary_union([arka.intersection(DOGU).intersection(ALAN), gobek]).difference(unary_union([ASF, KALD, BINA])), .3)
serbest = lambda p, r: BINA.distance(p) > r and ASF.distance(p) > .35
SARI = ANA.buffer(1.75).difference(ANA.buffer(1.35)).intersection(KALD).difference(ASF.buffer(.7))   # görme engelli şeridi
beyaz = []
for a, g in yan + [(None, g) for g in ana]:
    kav = unary_union([o.buffer(9) for b, o in yan + [(None, q) for q in ana] if o is not g and o.distance(g) < 1]); q = g.intersection(yeni.buffer(-1.5)).difference(kav)
    for p in getattr(q, "geoms", [q]):
        s = 1
        while p.geom_type == "LineString" and s < p.length: beyaz.append(substring(p, s, min(s + 3, p.length)).buffer(.065, cap_style=2)); s += 8
beyaz = unary_union(beyaz)

# ------------------------------------------------ batı yakası: okulun çiti, kaldırımı ve çiçeklikleri
BU = os.path.dirname(os.path.abspath(__file__)); KAMPUS = unary_union([wkt.loads(q).buffer(0) for q in json.load(open(BU + "/salamis_kampus.json")).values()]).buffer(.02)   # kampüsün hazır kaldırımları
_duz = lambda v: v[0] if isinstance(v[0][0], list) else v
_osm = {b["id"]: _duz(next(v for v in b.values() if isinstance(v, list))) for b in json.load(open(BU + "/../kampus/kampus_osm.json", encoding="utf8"))["katman"]["bariyer"] if b["id"][0] == "w"}
KBINA = unary_union([Polygon(b["dis"]).buffer(0) for b in json.load(open(BU + "/../kampus/kampus_binalar.json", encoding="utf8")) if Polygon(b["dis"]).centroid.x > 230]); ASFT = unary_union([ESKI, yeni]).buffer(.02)
def cit_yolu(P, pay=.9, yon=1):
    """OSM çit çizgisi; asfaltın üstüne düşen yerlerde kampüs tarafına kayar, yolun içinden geçtiği yerde kapı boşluğu bırakır."""
    g = LineString(P); A = ASFT.buffer(pay); parcalar = [[]]
    for s in np.append(np.arange(0, g.length, 1.5), g.length):
        a, b = g.interpolate(max(0, s - .4)), g.interpolate(min(g.length, s + .4)); q = g.interpolate(s); u = (b.x - a.x, b.y - a.y); l = math.hypot(*u) or 1; n = (u[1] / l * yon, -u[0] / l * yon)
        r = next((Point(q.x + n[0] * t, q.y + n[1] * t) for t in np.arange(0, 7.5, .25) if not A.contains(Point(q.x + n[0] * t, q.y + n[1] * t))), None)
        if r is None: parcalar.append([])
        else: parcalar[-1].append((r.x, r.y))
    return [list(LineString(q).simplify(.35).coords) for q in parcalar if len(q) > 2]
_a = _osm["w977424021"]; CIT = cit_yolu(_a); CITB = [[tuple(p) for p in _osm["w977424051"][2:]]]; CITG = unary_union([LineString(q) for q in CIT + CITB])
ICERI = unary_union([Polygon([p for q in CIT for p in q] + [(200, -348), (200, -55)]).buffer(0), Polygon(CITB[0]).buffer(0)])
BATI = unary_union([g.buffer(26) for g in ana]).difference(DOGU).intersection(box(200, GUNEY, 760, -52)).difference(unary_union([ASFT, ICERI, KAMPUS, KBINA.buffer(.6)]))
bant = lambda y0, y1: BATI.intersection(box(200, y0, 760, y1)); kuzey, cember, koop, novel = bant(-256, -52), bant(-352, -256), bant(-393, -352), bant(GUNEY, -393)
ADA = max((Polygon(h) for q in parca(ASFT) for h in q.interiors if Polygon(h).contains(Point(417, -231))), key=lambda g: g.area)   # yan yol ile cadde arasındaki ağaçlı adacık
kuzey = kuzey.difference(ADA.buffer(.1)); by = kuzey.intersection(CITG.buffer(3.1)); yesil = novel.intersection(box(200, -413, 760, -393)).difference(ASFT.buffer(4.4))
BKALD = temiz(unary_union([by, cember.difference(CITG.buffer(1.35)), koop.difference(CITG.buffer(1.0)), novel.intersection(ASFT.buffer(15)).difference(yesil)]), .35); BKALD = unary_union([q for q in parca(BKALD) if q.area > 6])
YATAK = temiz(unary_union([cember, koop]).intersection(CITG.buffer(1.45)).difference(BKALD), .15); YATAK = unary_union([YATAK, temiz(yesil, .3)])   # çit dibi ve Novel köşesindeki çiçeklik
KENAR = temiz(kuzey.difference(BKALD), .3)   # kaldırımla cadde arasındaki otlu şerit
# ---- göbek ve refüjler: kenarı taş, içi çim / toprak (uydu 2026)
def delik(x, y): return max((Polygon(h) for q in parca(ASFT) for h in q.interiors if Polygon(h).contains(Point(x, y))), key=lambda g: g.area)
GOB, REF, REF2 = delik(474.5, -314.5), delik(462.1, -294.4), delik(490.5, -339.8); ORTA = unary_union([GOB, REF, REF2]).buffer(.05); BKALD, KALD, ARSA = (g.difference(ORTA) for g in (BKALD, KALD, ARSA))
_g = GOB.buffer(-1.6); CIMEN = _g.intersection(box(400, -400, GOB.centroid.x + 1.5, -200)).union(REF2.buffer(-.35)); KUMLU = _g.difference(CIMEN).union(REF.buffer(-.35)); HALKA = GOB.difference(_g)
# ---- Novel'in önü: bordürlü çiçeklikler, yuvarlak meydan
def seritten(a, b, y0, y1, ara, bosluk):
    """Yola a-b uzaklığındaki şeridi, aralarında geçit bırakarak çiçekliklere böler."""
    g = ASFT.buffer(b).difference(ASFT.buffer(a)).intersection(BKALD.buffer(-.6)).intersection(box(200, y0, 760, y1)); r = []; y = y1
    while y > y0: r.append(g.intersection(box(200, y - ara + bosluk, 760, y))); y -= ara
    return [q.buffer(-.7).buffer(.7) for w in r for q in parca(w) if q.buffer(-.7).area > 2]
MEY = Point(541.4, -451.5); meydan = MEY.buffer(9); TOPRAK = [q.difference(unary_union([meydan.buffer(1.5)])) for q in seritten(6.4, 11, -442, -384, 8.2, 1.9) + seritten(2.0, 4.7, GUNEY + 6, -470, 9.5, 2.2)]; TOPRAK = unary_union([q for w in TOPRAK for q in parca(w) if q.area > 4]).intersection(BKALD)
_pol = lambda r, a: (MEY.x + r * math.cos(a), MEY.y + r * math.sin(a)); _rr = [2.1, 3.1, 4.3, 5.7, 7.3, 9.0]   # koyu ve açık parkeden, dışa doğru büyüyen yaprak deseni
def _yaprak(i, j, n=18): a, w = math.tau * (j + (i % 2) / 2) / n, math.pi / n; r0, r1 = _rr[i], _rr[min(i + 2, len(_rr) - 1)]; o = [t / 6 for t in range(7)]; k = lambda t: math.sin(t * math.pi) ** .8 * .55; return Polygon([_pol(r0 + (r1 - r0) * t, a + w * k(t)) for t in o] + [_pol(r0 + (r1 - r0) * t, a - w * k(t)) for t in o[-2:0:-1]])
HALK = [unary_union([_yaprak(i, j) for i in range(len(_rr) - 1) for j in range(18)]).intersection(BKALD.union(meydan)), MEY.buffer(9.4, 24).difference(MEY.buffer(9.05, 24)).intersection(BKALD.union(meydan))]; MERKEZ = MEY.buffer(1.7); BKALD = BKALD.difference(unary_union([TOPRAK, MERKEZ, *HALK]))
# ---- arka bahçeler ve şehrin dışı
_r = random.Random(11); BETON = temiz(unary_union([Polygon(PLAN[n]).buffer(_r.uniform(1.8, 4.2), join_style=2) for n in ARKA if _r.random() < .75]).intersection(ARSA), .3)
DIS = temiz(ALAN.intersection(DOGU).intersection(box(430, GUNEY - 10, 697, 38)).difference(unary_union([ARSA, KALD, ASFT, BINA, ORTA]).buffer(.05)), .5)
# caddenin ve kampüsün doğusundaki boş arazi: gerçekte kuru, yer yer makilik. Kuzey kenarı düz kesilmesin diye dalgalı
_ust = lambda x: 430 + 22 * math.sin(x / 83 + .6) + 13 * math.sin(x / 31) + 7 * math.sin(x / 11.3 + 1) + 4 * math.sin(x / 4.7)
_m = np.load(BU + "/../kampus/kampus_peyzaj_ilk.npz"); _hat = lambda *ad: unary_union([Polygon([(-720 + (x - 3.5) / 2048 * 1360, 820 - (y - 3.5) / 2048 * 1680) for x, y in c]).buffer(0) for c in contourpy.contour_generator(z=ndimage.binary_closing(np.pad(np.any([np.unpackbits(_m[a]).reshape(2048, 2048) for a in ad], 0), 4), iterations=3).astype(float)).lines(.5) if len(c) > 80]).simplify(.3)
KZEMIN = _hat("zemin", "asfalt", "parke", "bina").buffer(-.8).union(_hat("asfalt").buffer(.4))   # kampüs zemininin gerçek sınırı (CEVRE yalnızca güneydoğuyu taşır); kenarda biraz üst üste biner, arada boşluk kalmaz
KIR = Polygon([(-60, 300), (0, 215), (240, -85), (431, -85), (431, 37.9), (697, 37.9), *[(x, _ust(x)) for x in range(697, -61, -6)]]).difference(unary_union([CEVRE.buffer(.02), KZEMIN, ESKI.buffer(.3), ARSA, KALD, ASFT, BINA, ORTA])); KIR = KIR.difference(DISYOL); KIR = unary_union([q for q in parca(KIR) if q.area > 300])
IZ = [[(262, 236), (286, 140), (325, 119), (352, 108), (384, 161), (398, 166), (447, 112), (567, 34), (690, -30)], [(398, 166), (428, 200), (476, 224), (560, 300)], [(352, 108), (360, 60), (423, 100), (447, 112)], [(447, 112), (567, 185), (690, 250)]]   # toprak yollar (uydu)
DIS = unary_union([DIS, KIR])
def kir_dokusu(yol):
    """Boş arazinin zemin karışımı (R çim, G kuru ot, B kahverengi toprak, A açık toprak). Alan: DALAN"""
    from scipy import ndimage as N
    x0, y0, w, h = DALAN; W, H = 512, 1024; r = np.random.default_rng(8); X, Y = np.meshgrid(x0 + (np.arange(W) + .5) / W * w, y0 + h - (np.arange(H) + .5) / H * h); f = lambda m: (lambda a: a / a.std())(N.gaussian_filter(r.standard_normal((H, W)), (m * H / h, m * W / w)))
    def cizim(gs, kalin=0):
        im = Image.new("L", (W, H)); c = ImageDraw.Draw(im); q = lambda p: ((p[0] - x0) / w * W, (y0 + h - p[1]) / h * H)
        for g in gs: c.polygon([q(p) for p in g], fill=255) if not kalin else c.line([q(p) for p in g], fill=255, width=kalin, joint="curve")
        return np.asarray(im) / 255.
    kampus = N.distance_transform_edt(cizim([q.exterior.coords for q in parca(CEVRE.union(KZEMIN))]) < .5, sampling=(h / H, w / W)); b1, b2, b3 = f(17), f(5), f(26); sinir = np.minimum(np.vectorize(_ust)(X) - Y, 697 - X); iz = N.gaussian_filter(cizim(IZ, 4), 1.4)
    ces = np.clip(.30 + .24 * b1 + .10 * b2 + .5 * np.exp(-(kampus / 42) ** 2) * (Y > -70), 0, 1); ces = np.maximum(ces, np.exp(-(np.maximum(sinir, 0) / 20) ** 2)); acik = np.clip(iz * 1.25 + .19 + .12 * b2, 0, .95) * (sinir > 6); kah = np.clip(.30 * b3 - .22, 0, .34)
    K = np.stack([(1 - acik) * (1 - kah) * ces, (1 - acik) * (1 - kah) * (1 - ces), (1 - acik) * kah, acik], -1); K /= K.sum(-1, keepdims=True); os.makedirs(os.path.dirname(yol), exist_ok=True); Image.fromarray((K * 255).round().astype(np.uint8), "RGBA").save(yol, optimize=True); return ces, X, Y
DALAN = (-64., float(GUNEY - 20), 768., 500. - (GUNEY - 20))   # SalamisKur.cs'deki DisAlan ile aynı olmalı
BSARI = ASFT.buffer(1.95).difference(ASFT.buffer(1.5)).intersection(BKALD.buffer(-.25)).intersection(box(200, GUNEY, 760, -256))
json.dump([[[round(x, 2), round(y, 2)] for x, y in q] for q in CIT + CITB], open(BU + "/salamis_cit.json", "w"))

# ------------------------------------------------ mesh (kampus_zemin.py'deki ucgen ve serit ile aynı düzen)
M = {}
def ucgen(ad, g, z):
    v, uv, f = M.setdefault(ad, ([], [], []))
    for p in parca(g):
        if p.area < .02: continue
        for q in parca(shapely.set_precision(p.simplify(.01), .001)):
            for t in shapely.constrained_delaunay_triangles(q).geoms:
                c = list(t.exterior.coords)[:3]
                if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) < 0: c = c[::-1]
                n = len(v); v += [(x, y, z) for x, y in c]; uv += c; f.append((n, n + 1, n + 2))
def serit(ad, cizgiler, gen, z1, boy, ic, on=0.):
    """Çizgi boyunca kutu kesitli bordür; ic: şeridin içinde kalmayacağı taraf. on: çizginin önüne (asfaltın üstüne) taşan pay, arada toprak görünmesin."""
    v, uv, f = M.setdefault(ad, ([], [], []))
    for g in cizgiler:
        g = g.simplify(.1); c = np.array(g.coords)
        if len(c) < 2 or g.length < .3: continue
        d = np.diff(c, axis=0); l = np.linalg.norm(d, axis=1); d /= l[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); m = np.zeros_like(c); m[:-1] += n; m[1:] += n
        if np.allclose(c[0], c[-1]): m[0] = m[-1] = n[0] + n[-1]
        q = np.linalg.norm(m, axis=1); m = m / np.maximum(q, 1e-3)[:, None] / np.maximum(q / 2, .5)[:, None]; s = np.concatenate([[0], np.cumsum(l)]) / boy; yon = -1 if ic.contains(Point(c[0] + d[0] * min(.2, l[0] / 2) + n[0] * .3)) else 1; b = c + m * gen * yon; c = c - m * on * yon
        for i in range(len(c) - 1):
            P = [(c[i], 0, 0), (c[i], z1, .4), (b[i], z1, .8), (b[i], 0, 1)]; Q = [(c[i + 1], 0, 0), (c[i + 1], z1, .4), (b[i + 1], z1, .8), (b[i + 1], 0, 1)]
            for j in range(3): k = len(v); w = [(P[j], s[i]), (Q[j], s[i + 1]), (Q[j + 1], s[i + 1]), (P[j + 1], s[i])][::yon]; v += [(*p[0], p[1]) for p, _ in w]; uv += [(u, p[2]) for p, u in w]; f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
def hatlar(g): g = shapely.line_merge(g) if g.geom_type != "LineString" else g; return [x for x in getattr(g, "geoms", [g]) if x.geom_type == "LineString"]
ucgen("Asfalt", yeni, .016); ucgen("Toprak", ARSA.difference(BETON), .02); ucgen("DuzCati", BETON, .03); ucgen("KuruOt", DIS, .02); ucgen("Cimen", CIMEN, .125); ucgen("Toprak", KUMLU, .125); ucgen("Parke", HALKA, .125); ucgen("KirmiziToprak", TOPRAK.union(MERKEZ), .1); [ucgen("ParkeKoyu", q, .11) for q in HALK]
serit("BordurBeton", hatlar(TOPRAK.union(MERKEZ).boundary), .14, .2, 1.2, TOPRAK.union(MERKEZ)); serit("BordurBeton", hatlar(_g.boundary), .14, .22, 1.2, _g); serit("Bordur", hatlar(GOB.boundary.union(REF.boundary).union(REF2.boundary)), .2, .155, 1.4, ASFT, .07); ucgen("CARPISMA", unary_union([CIMEN, KUMLU, HALKA, TOPRAK, MERKEZ, *HALK]), .1); ucgen("Parke", KALD.difference(SARI), .11); ucgen("ParkeSari", SARI, .11); ucgen("Cizgi", beyaz, .028)
yolk = KALD.boundary.intersection(ASF.buffer(.12)); dis = KALD.boundary.difference(unary_union([ASF, BINA]).buffer(.15)); serit("Bordur", hatlar(yolk), .2, .14, 1.4, ASF, .07); serit("BordurBeton", hatlar(dis), .12, .125, 1.2, KALD)
ucgen("Parke", BKALD.difference(BSARI), .11); ucgen("ParkeSari", BSARI, .11); ucgen("KirmiziToprak", YATAK, .02); bk = BKALD.boundary.intersection(ASFT.buffer(.14)); serit("Bordur", hatlar(bk), .2, .14, 1.4, ASFT, .07); serit("Bordur", hatlar(unary_union([KENAR.boundary, ADA.boundary]).intersection(ASFT.buffer(.14))), .2, .13, 1.4, ASFT, .07)
serit("BordurBeton", hatlar(BKALD.boundary.difference(unary_union([ASFT, KAMPUS]).buffer(.2))), .12, .125, 1.2, BKALD); ucgen("CARPISMA", BKALD, .11); serit("CARPISMA", hatlar(bk), .2, .13, 1, ASFT)
ucgen("CARPISMA", KALD, .11); serit("CARPISMA", hatlar(yolk), .2, .13, 1, ASF)
# arka bahçe duvarları: beton bahçelerin sokağa bakmayan kenarı, yer yer açık
_acik = unary_union([KALD, ASF]).buffer(1.2); DUVAR = [q for g in parca(BETON) for w in hatlar(shapely.line_merge(g.exterior.difference(unary_union([_acik, BINA.buffer(.4), *[Point(g.exterior.interpolate(_r.random() * g.exterior.length)).buffer(1.6) for _ in range(2)]])))) for q in [w.simplify(.05)] if q.length > 2.5]
for ad in ("BordurBeton", "CARPISMA"): serit(ad, DUVAR, .16, 1.15, 1.2, BETON)
os.makedirs(CIK, exist_ok=True); np.savez_compressed(CIK + "/zemin.npz", **{f"{a}|{b}": np.array(M[a][i], np.float32 if i < 2 else np.int32) for a in M for i, b in enumerate("vuf")}); print({a: len(M[a][2]) for a in M})

# ------------------------------------------------ sokak eşyası ve ağaçlar
ESYA = []; DIREK = []; koy = lambda t, x, y, a=0, o=1, h=.11: ESYA.append((t, x, y, h, a, o)); K_ = prep(KALD); dolu = []
def nT(no):
    if isinstance(no, tuple): (ax, ay), a = no[:2], math.radians(no[2])
    else: (_a, _b) = PLAN[no][:2]; ax, ay = (_a[0] + _b[0]) / 2, (_a[1] + _b[1]) / 2; a = math.atan2(-(_b[0] - _a[0]), _b[1] - _a[1])
    c, k = math.cos(a), math.sin(a); return lambda x, y: (ax + x * c - y * k, ay + x * k + y * c)
TERAS = unary_union([Polygon([nT(no)(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]) for no, x0, y0, x1, y1 in ((8, 0, -8.6, 6, 7), (11, -3, -11, 3.3, 3.9), (15, 0, 5.4, 2.4, 15.2), (25, 0, -1.4, 5.7, 8), (28, 0, -9.6, 3.6, 9.4), (31, -6.6, -2.7, 1.8, 7.7), (36, 0, -7.8, 3.5, 1), (NOVEL, 9.8, -41, 19.6, -31), (NOVEL, 9.8, -20.6, 17.6, -9.4))])
eskiAgac = [tuple(p) for p in pickle.load(open(CIK + "/kampus_agac.pkl", "rb"))] if os.path.exists(CIK + "/kampus_agac.pkl") else []; _sil = prep(unary_union([KALD, TERAS.buffer(1.5)])); eskiAgac = [q for q in eskiAgac if not _sil.contains(Point(q[:2]))]   # doğu kaldırımındaki eski ağaçlar sökülür, yerlerine budanmış ficuslar
kenar = [h for h in hatlar(ANA.boundary.intersection(DOGU).intersection(serit_)) if h.length > 12]
bos = lambda p, r: all(math.dist((p.x, p.y), q[:2]) > r for q in dolu)
for h in kenar:
    s = 5; i = 0
    while s < h.length - 2:
        a, b = h.interpolate(s), h.interpolate(s + 1); u = (b.x - a.x, b.y - a.y); n = (-u[1], u[0]); n = n if K_.contains(Point(a.x + n[0], a.y + n[1])) else (-n[0], -n[1]); don = math.degrees(math.atan2(n[1], n[0])); yer = lambda r: Point(a.x + n[0] * r, a.y + n[1] * r)
        if i % 4 == 3:
            p = yer(.6)
            if K_.contains(p): koy("kobra1", p.x, p.y, don + 180); dolu.append((p.x, p.y)); q = yer(2.6); (K_.contains(q) and serbest(q, 1.2)) and koy("cop" if i % 8 == 3 else "bank", q.x, q.y, don + 180)
        else:   # budanmış ağaçlar bordürün hemen arkasında, aralarına araba park edilir
            p = yer(.85)
            if K_.contains(p) and serbest(p, 1.9): koy("topficus", p.x, p.y, rnd.randrange(360), rnd.uniform(.72, .92)); dolu.append((p.x, p.y))
        s += 8.4; i += 1
# batı: çift kollu lamba, bordürde beton babalar, çit dibinde çalı, adacıkta okaliptüs
BK = prep(BKALD); batik = [g for g in hatlar(shapely.line_merge(bk)) if g.length > 8]
def dik_(g, s): a, b = g.interpolate(max(0, s - .5)), g.interpolate(min(g.length, s + .5)); l = a.distance(b); n = ((a.y - b.y) / l, (b.x - a.x) / l); m = g.interpolate(s); n = n if BK.contains(Point(m.x + n[0], m.y + n[1])) else (-n[0], -n[1]); return m, n, math.degrees(math.atan2(n[1], n[0]))
son = []
for g in batik:
    for s in np.arange(4, g.length - 2, 2.0):
        m, n, a = dik_(g, s); p = Point(m.x + n[0] * .9, m.y + n[1] * .9)
        if BK.contains(p) and all(math.dist((p.x, p.y), q) > 30 for q in son): koy("kobra2", p.x, p.y, a + 180); son.append((p.x, p.y)); dolu.append((p.x, p.y))
    for s in np.arange(1.2, g.length - .6, 1.8):
        m, n, a = dik_(g, s); p = Point(m.x + n[0] * .42, m.y + n[1] * .42)
        if -392 < p.y < -258 and BK.contains(p) and bos(p, .7): koy("baba", p.x, p.y, a)
kz = hatlar(shapely.line_merge(unary_union([LineString(q) for q in CIT]).intersection(box(200, -250, 760, -60))))
for g in kz:
    for s in np.arange(12, g.length, 32):   # kuzeyde lambalar kaldırımla cadde arasındaki otlu şeritte
        m = g.interpolate(s); q = shapely.ops.nearest_points(m, ASFT.intersection(ANA.buffer(6)))[1]; L = m.distance(q)
        if 3 < L < 16: koy("kobra2", q.x + (m.x - q.x) / L * .9, q.y + (m.y - q.y) / L * .9, math.degrees(math.atan2(q.y - m.y, q.x - m.x)), 1, 0); dolu.append((q.x, q.y))
def serp(g, say, turler, r=.6, h=0.):
    q = prep(g); a0, b0, a1, b1 = g.bounds; k = 0
    for _ in range(say * 12):
        p = Point(rnd.uniform(a0, a1), rnd.uniform(b0, b1))
        if q.contains(p) and bos(p, r):
            t, o0, o1 = rnd.choice(turler); koy(t, p.x, p.y, rnd.randrange(360), rnd.uniform(o0, o1), h); k += 1
            if t not in ("ot", "cayir", "cicek"): dolu.append((p.x, p.y))
        if k >= say: return
ax = ADA.buffer(-1.4); uz = sorted([p for p in shapely.get_parts(shapely.points(np.stack(np.meshgrid(np.arange(395, 440, 1.0), np.arange(-262, -196, 1.0)), -1).reshape(-1, 2))) if ax.contains(p)], key=lambda p: -p.y); al_ = []
for p in uz:
    if all(p.distance(q) > 6.8 for q in al_): al_.append(p)
for i, p in enumerate(al_): koy("okaliptus" if i % 3 else "ficus", p.x, p.y, rnd.randrange(360), rnd.uniform(.8, 1.0) if i % 3 else 1.45, 0); dolu.append((p.x, p.y))
serp(ADA.buffer(-.6), 26, [("ot", .6, 1), ("cali", .6, .9)], .8); serp(KENAR.buffer(-.5), 90, [("ot", .5, .9), ("cayir", .7, 1.1), ("ot", .4, .8)], .5); serp(temiz(yesil, .3).buffer(-.5), 130, [("cayir", .9, 1.4), ("cayir", .8, 1.2), ("cali", .4, .65)], .3)
serp(temiz(yesil, .3).buffer(-1.6), 5, [("kazuarina", .6, .85), ("cam", .6, .8)], 4.5); serp(YATAK.difference(yesil.buffer(.4)).buffer(-.35), 46, [("ot", .4, .7), ("cali", .35, .55), ("begonvil", .4, .6)], .9)
def dik_agac(t, x, y, o, h=.1): koy(t, x, y, rnd.randrange(360), o, h); dolu.append((x, y))
for x, y, o in ((492, -338.5, 1.5), (497.5, -331, 1.35), (501.5, -338, 1.45)):   # göbeğin doğusundaki büyük ağaçlar
    if not ASFT.buffer(.5).contains(Point(x, y)) and BINA.distance(Point(x, y)) > 2: dik_agac("ficus", x, y, o)
[koy("cali", MEY.x + r * math.cos(a), MEY.y + r * math.sin(a), rnd.randrange(360), rnd.uniform(.6, .85), .1) for r, a in [(0, 0)] + [(1.0, math.tau * i / 6) for i in range(6)]]; dolu.append((MEY.x, MEY.y))
nv = nT((495.9, -446.2, 28.12)); [koy(("bayrak_kktc", "bayrak_tc")[i % 2], *nv(46.2, -24 + 4.6 * i), 28) for i in range(8)]; dolu += [nv(46.2, -24 + 4.6 * i) for i in range(8)]; kb = nT((468.8, -369.5, 30.11)); [koy(t, *kb(21.4, -1.5 + 2.6 * i), 30, .9) for i, t in enumerate(("bayrak_kktc", "bayrak_tc", "bayrak_kktc"))]
for a0, a1, say in ((-94, -44, 26), (-17, -5, 6)):   # yuvarlak terasın altındaki toprak yataklar
    for _ in range(say): r, a = rnd.uniform(9.6, 13.9), math.radians(rnd.uniform(a0, a1)); koy(rnd.choice(("cali", "ot", "ot", "cayir")), *nv(17.7 + r * math.cos(a), -12.7 + r * math.sin(a)), rnd.randrange(360), rnd.uniform(.4, .7), .46)
for q in parca(TOPRAK):   # her çiçeklikte bir iki ağaç, dipte çalı ve yer örtücü
    c = q.representative_point(); a = q.centroid if q.contains(q.centroid) else c; uz = q.area > 14
    if bos(a, 5): dik_agac(rnd.choice(("okaliptus", "ficus", "ficus", "kazuarina", "zeytin")), a.x, a.y, rnd.uniform(.75, 1.05))
    serp(q.buffer(-.3), int(q.area * .55), [("cali", .45, .75), ("cayir", .7, 1.1), ("ot", .4, .7), ("cayir", .7, 1)], .45, .1)
serp(CIMEN.buffer(-1), 16, [("ot", .35, .6), ("cicek", .7, 1)], 1.2, .1); serp(KUMLU.buffer(-1), 14, [("ot", .5, .9), ("cali", .4, .6)], 1.4, .1)
# Novel'in önü: kaldırımda okaliptüs ve kazuarina, bank
nk = [g for g in batik if g.centroid.y < -400]
for g in nk:
    for i, s in enumerate(np.arange(9, g.length - 4, 10.5)):
        m, n, a = dik_(g, s); p = Point(m.x + n[0] * 2.9, m.y + n[1] * 2.9)
        if BK.contains(p) and bos(p, 6): koy(("okaliptus", "kazuarina", "ficus")[i % 3], p.x, p.y, rnd.randrange(360), rnd.uniform(.6, .8)); dolu.append((p.x, p.y)); q = Point(m.x + n[0] * 5.4, m.y + n[1] * 5.4); i % 2 == 0 and BK.contains(q) and koy("bank", q.x, q.y, a + 180)
# dükkânların önündeki saksı ve çiçeklikler (bina ekseninde: +x yola, +y sağa)
qT = nT(31); [koy(rnd.choice(("ot_0", "ot_1", "ot_0", "cali_0")), *qT(-.45 - .4 * i, 7.38), rnd.randrange(360), rnd.uniform(.38, .55), .66) for i in range(15)]; [koy("cali", *qT(x, y), rnd.randrange(360), .8) for x, y in ((.45, 7.5), (.45, -2.35))]
SAKSI = [(8, 4.48, -8.0 + .62 * i, "cali", .42, .56) for i in range(8)] + [(8, 2.4, y, "palmiye", .28, .42) for y in (-.15, 5.4)]
SAKSI += [(11, 1.1, y, "cali", 1.0, .1) for y in (-3.4, 3.45)] + [(11, 2.3, -4.9 - .5 * i, "ot", .4, .8) for i in range(4)]
SAKSI += [(36, 2.74, -3.45 + b * 2.62 + a, "cali", .42, .86) for b in (-1, 1) for a in (-.32, 0, .32)] + [(NOVEL, 16.7, -15 + b + a, "cali", .45, .5) for b in (-3.9, 3.9) for a in (-.6, 0, .6)]
SAKSI += [(NOVEL, 17.2, y, "palmiye", .3, .1) for y in (-41.2, -30.8)] + [(28, 2.35, -8.2, "cali", .6, .1)]
[koy(t, *nT(no)(x, y), rnd.randrange(360), o, h) for no, x, y, t, o, h in SAKSI]
# Crash: ayaklı saksıların bitkisi ve logolu duvarın önündeki çit
(cx, cy), ca = CRASH; cc, cs = math.cos(math.radians(ca)), math.sin(math.radians(ca)); cT = lambda x, y: (cx + x * cc - y * cs, cy + x * cs + y * cc)
for i in range(4): [koy("cali", *cT(3.92, 5.1 + 2.35 * i + .55 * t), rnd.randrange(360), .38, .72) for t in (-1, 0, 1)]
[koy("cit_0", *cT(-2.6 + .95 * i, -4.05), ca, .8, 0) for i in range(6)]
for h in kenar:   # ahşap elektrik direkleri, iki lambanın ortasında
    for s in np.arange(19.5, h.length - 3, 54):
        a, b = h.interpolate(s), h.interpolate(s + 1); u = (b.x - a.x, b.y - a.y); p = next((q for q in (Point(a.x - u[1] * .55, a.y + u[0] * .55), Point(a.x + u[1] * .55, a.y - u[0] * .55)) if K_.contains(q)), None)
        if p: DIREK.append((round(p.x, 2), round(p.y, 2)))
json.dump(sorted(DIREK, key=lambda p: -p[1]), open(os.path.dirname(os.path.abspath(__file__)) + "/salamis_direk.json", "w"))
def ek_(g, say, turler, uzak_, r):
    """Alanın içine 'say' kadar bitki; ağaçlar binadan uzak_ kadar ayrı durur."""
    q = prep(g); P_ = parca(g); W = [w.area for w in P_]; k = 0
    for _ in range(say * 6):
        w = rnd.choices(P_, W)[0]; a0, b0, a1, b1 = w.bounds; p = Point(rnd.uniform(a0, a1), rnd.uniform(b0, b1))
        if k >= say or not q.contains(p) or BINA.distance(p) < uzak_ or (r and (not bos(p, r) or any(math.dist((p.x, p.y), e[:2]) < r for e in eskiAgac))): continue
        t, o0, o1 = rnd.choice(turler); koy(t, p.x, p.y, rnd.randrange(360), rnd.uniform(o0, o1), .01); k += 1; r and dolu.append((p.x, p.y))
_ic = temiz(ARSA.difference(BETON.buffer(.3)).buffer(-.8)); ek_(_ic, int(_ic.area / 85), [("zeytin", .7, 1), ("dut", .7, 1), ("ficus", .8, 1.2), ("dut", .8, 1.1), ("palmiye", .7, 1), ("cam", .6, .9), ("biber", .7, 1), ("topficus", .7, .9)], 2.2, 4.4)
ek_(_ic, int(_ic.area / 26), [("cali", .6, 1.1), ("cali", .5, .9), ("begonvil", .6, .9)], .9, 1.1); ek_(_ic, int(_ic.area / 9), [("ot", .5, 1)], .3, 0)
_du = unary_union([w.buffer(1.1) for w in DUVAR]).intersection(ARSA).difference(BETON); ek_(_du, int(_du.area / 7), [("cali", .7, 1.2), ("begonvil", .8, 1.2), ("cali", .6, 1)], .6, .8)
# şehrin dışı: kuru ot, makilik, yer yer ağaç kümesi; kampüsün çitine yaklaştıkça sıklaşır
_ces, *_ = kir_dokusu(VERI + "/../Textures/Dis_Kontrol.png"); dz = prep(DIS.buffer(-1.5).difference(unary_union([LineString(q) for q in IZ]).buffer(4.2)).difference(DISYOL.buffer(4.5))); dr = random.Random(23); x0, y0, x1, y1 = DIS.bounds; kume = [(dr.uniform(x0, x1), dr.uniform(y0, y1), dr.uniform(8, 22)) for _ in range(90)]; agac_ = {}
def yesil_(x, y): return _ces[min(1023, max(0, int((DALAN[1] + DALAN[3] - y) / DALAN[3] * 1024))), min(511, max(0, int((x - DALAN[0]) / DALAN[2] * 512)))]
for _ in range(17000):
    p = Point(dr.uniform(x0, x1), dr.uniform(y0, y1))
    if not dz.contains(p): continue
    ic = any(math.dist((p.x, p.y), k[:2]) < k[2] for k in kume); z = dr.random(); y_ = yesil_(p.x, p.y); g = (int(p.x // 4), int(p.y // 4))
    if (ic and z < .3 or y_ > .55 and z < .07) and not any((g[0] + a, g[1] + b) in agac_ for a in (-1, 0, 1) for b in (-1, 0, 1)): koy(dr.choice(("okaliptus", "cam", "biber", "zeytin", "zeytin")), p.x, p.y, dr.randrange(360), dr.uniform(.6, 1.05), 0); agac_[g] = 1
    elif z < (.62 if ic else .10 + .55 * y_): koy("cali", p.x, p.y, dr.randrange(360), dr.uniform(.6, 1.3) * (1 + .7 * y_), 0)
    elif dr.random() < .6: koy("ot", p.x, p.y, dr.randrange(360), dr.uniform(.7, 1.4), .01)
# kaldırım kenarına park etmiş arabalar: (tip, renk, x, y, yön); salamis_yama.py park listesine ekler
PARK = []; TIP = ("Sedan", "Sedan", "Sedan", "Hatch", "Hatch", "Suv", "Spor", "Pikap", "Panelvan"); kavsak = unary_union([g for _, g in yan]).buffer(9)
for h in kenar:
    s = 6
    while s < h.length - 6:
        a, b = h.interpolate(s - 1), h.interpolate(s + 1); l = a.distance(b); u = ((b.x - a.x) / l, (b.y - a.y) / l); n = (-u[1], u[0]); p = h.interpolate(s); n = n if ANA.contains(Point(p.x + n[0], p.y + n[1])) else (-n[0], -n[1]); q = Point(p.x + n[0] * 1.15, p.y + n[1] * 1.15); u = u if u[1] < 0 else (-u[0], -u[1])
        if rnd.random() < .55 and not kavsak.contains(q) and not -345 < p.y < -262: PARK.append((rnd.choice(TIP), rnd.randrange(10), round(q.x, 2), round(q.y, 2), round(math.degrees(math.atan2(u[0], u[1])) + rnd.uniform(-2, 2), 1)))
        s += 6.4
_ag, _es = prep(TERAS.buffer(1.5)), prep(TERAS.buffer(.35))
ESYA = [q for q in ESYA if q[0].split("_")[0] in ("cali", "ot", "cit") or q[0] == "palmiye" and q[5] < .4 or not (_ag if q[0].split("_")[0] in ("topficus", "ficus", "okaliptus", "kazuarina", "palmiye", "zeytin", "servi", "cam", "biber") else _es).contains(Point(q[1], q[2]))]   # terasların içinde ağaç, bank, direk kalmaz
_kp = prep(unary_union([KALD, BKALD]).buffer(-.12)); ESYA = [q for q in ESYA if not (q[0].split("_")[0] in ("ot", "cayir") and q[3] < .05 and _kp.contains(Point(q[1], q[2])))]   # kaldırım taşının üstünde ot bitmez
VAR = dict(okaliptus=2, kazuarina=1, topficus=1, dut=1, cayir=1, cicek=1, biber=3, cam=3, ficus=2, zeytin=2, servi=2, palmiye=3, cali=2, begonvil=1, ot=2); grup = {}
for k, (t, x, y, h, a, o) in enumerate(ESYA): grup.setdefault(f"{t}_{(k * 7 + int(x)) % VAR[t]}" if t in VAR else t, []).append((x, h, y, -a, o, 1))
os.makedirs(VERI, exist_ok=True)
with open(VERI + "/Yerlesim.bytes", "wb") as d:
    d.write(np.int32(len(grup)).tobytes())
    for ad in sorted(grup): a = np.array(grup[ad], np.float32); d.write(np.int32(len(a)).tobytes() + a.tobytes())
open(VERI + "/Yerlesim_turler.txt", "w").write("\n".join(sorted(grup))); print("eşya", {a: len(v) for a, v in grup.items()})
pickle.dump(dict(asfalt=yeni, kald=KALD, arsa=ARSA, bina=BINA, eski=ESKI, bkald=BKALD, yatak=YATAK, cit=CITG, teras=TERAS, park=PARK, cimen=unary_union([CIMEN, TOPRAK]), dis=DIS), open(CIK + "/sekil.pkl", "wb"))
