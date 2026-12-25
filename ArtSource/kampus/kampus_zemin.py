"""Kampüsün zemini, yolları, sahaları ve ağaç/lamba/bank yerleşimi. Çıktı: zemin.npz (meshler), yerlesim.json, Zemin_Kontrol.png.
  python kampus_zemin.py <örtü.npz> <çıktı klasörü> <doku klasörü>      (shapely, numpy, scipy, pillow ister)
Sona --zemin eklenirse yalnızca zemin meshleri ve sekil.pkl yazılır (ağaç ve eşya yerleri kampus_peyzaj_ilk.npz'de durur, yol ya da kaldırım değişince onlara dokunmak gerekmez).
örtü.npz: uydudan sayısallaştırılan ağaç / çim / toprak / parke maskeleri (0.5 m). Repoda durmaz, yerlesim.json ve Zemin_Kontrol.png sonuçlarıdır."""
import sys, json, math, os, random
import numpy as np, shapely
from shapely.prepared import prep
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity
from scipy import ndimage as N
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); O = json.load(open(D + "/kampus_osm.json", encoding="utf8")); B = json.load(open(D + "/kampus_binalar.json", encoding="utf8")); K = O["katman"]; Z = np.load(sys.argv[1]); CIK, DOK = sys.argv[2], sys.argv[3]; rnd = random.Random(3)
X0, X1, Y0, Y1, OL = -720, 640, -860, 820, 2
KAFE = (-303, -120)  # oyunun (0,0,0) noktası; kafe buradaki boş arsada
poly = lambda p: Polygon(p).buffer(0)
et = lambda q: q["etiket"]
def hat(k, f): return [(q, LineString(c)) for q in K[k] if "cizgi" in q and f(et(q)) for c in q["cizgi"] if len(c) > 1]
def alan(k, f): return [(q, poly(c)) for q in K[k] if "cizgi" in q and f(et(q)) for c in q["cizgi"] if len(c) > 3]
BINA = unary_union([Polygon(b["dis"], b["ic"]).buffer(0) for b in B]); BINA_DOLU = unary_union([poly(b["dis"]) for b in B])
IZ_ = json.load(open(D + "/kampus_iz.json")) if os.path.exists(D + "/kampus_iz.json") else {}  # modellenen binaların gerçek izi (basamak, rampa, kolon dahil)
KUTLE = unary_union([Polygon(p, [h for h in ic if len(h) > 2]).buffer(0) for q in IZ_.values() for p, ic in q["kutle"] if len(p) > 2]); BINA_DOLU = BINA_DOLU.union(KUTLE)
IZ = unary_union([KUTLE] + [(Polygon(a) if Polygon(a).area > .02 else LineString(a + a[:1])).buffer(.05) for q in IZ_.values() for a in q["alcak"]])
SINIR = unary_union([poly(O["sinir_osm"]), poly(O["sinir_plan"])]).buffer(12).buffer(-12); SINIR = max(getattr(SINIR, "geoms", [SINIR]), key=lambda g: g.area); CEVRE = SINIR.buffer(26, join_style=2).intersection(box(X0 + 2, Y0 + 2, X1 - 2, Y1 - 2)); kafe = Point(KAFE).buffer(21, 48); kafeB = box(KAFE[0] - 9, KAFE[1] - 9.4, KAFE[0] + 9, KAFE[1] + 9.4)

import time; _t = [time.time()]
def sure(a): print(f"  {a}: {time.time() - _t[0]:.1f} s", flush=True); _t[0] = time.time()
# ------------------------------------------------ yollar
GEN = {"trunk": 8.5, "primary": 9, "secondary": 8, "tertiary": 8, "secondary_link": 6, "unclassified": 6.5, "residential": 7}
AD = {"Leonardo da Vinci": 8.4, "Mimar Sinan": 8.4, "Charles Darwin": 7.4, "Albert Einstein": 6.6, "Socrates": 8.0, "Wolfgang": 7.2, "Pablo": 7, "Vincent": 6.6, "Galileo": 6.4}
def gen(t):
    for k, v in AD.items():
        if k in t.get("name", ""): return 5.6 if t.get("lanes") == "1" else v
    if t.get("highway") == "service": return 5.6 if t.get("service") == "parking_aisle" else 5.8
    return GEN.get(t.get("highway"), 6)
ARAC = {"trunk", "primary", "secondary", "tertiary", "secondary_link", "unclassified", "residential", "service"}
def it(g, w):
    """Binaya çok yakın geçen yol eksenini dışa kaydırır (haritada çizgi ve taban birkaç metre oynayabiliyor)."""
    m = 1.8 + min(w / 2, 3.1); k = BINA_DOLU.boundary
    if g.geom_type != "LineString" or g.distance(BINA_DOLU) >= m or g.intersects(BINA_DOLU): return g
    c = []
    for i in range(int(g.length / 1.5) + 2):
        a = g.interpolate(min(i * 1.5, g.length)); b = k.interpolate(k.project(a)); d = a.distance(b); c.append((a.x + (a.x - b.x) / d * (m - d), a.y + (a.y - b.y) / d * (m - d)) if d < m else (a.x, a.y))
    ham = np.array([g.interpolate(min(i * 1.5, g.length)).coords[0] for i in range(len(c))]); kay = np.array(c) - ham; yum = N.gaussian_filter1d(kay, 5, axis=0, mode="nearest") * 1.15; uc = np.clip(np.minimum(np.arange(len(c)), np.arange(len(c))[::-1]) / 5, 0, 1)[:, None]; c = [tuple(q) for q in ham + kay * (1 - uc) + yum * uc]  # kıvrım yumuşasın, uçlar kavşakta kalsın
    print("yol kaydı", round(max(math.dist(a, g.interpolate(min(i * 1.5, g.length)).coords[0]) for i, a in enumerate(c)), 1), "m", [round(v) for v in g.centroid.coords[0]]); return LineString([a for i, a in enumerate(c) if i == 0 or a != c[i - 1]]).simplify(.1)
# kampüsün dışında bir yere varmayan, sınırda 15-60 m sonra çimde biten ara sokaklar çizilmez (dışarı süren yollar: kampus_cevre.py)
AT = {"w91704941", "w91704955", "w91704986", "w91705008", "w192135979", "w335055769", "w335055788", "w335412742", "w335412754", "w336645407", "w336645409", "w336645411", "w336645412", "w336645414", "w338306523", "w977424036", "w1498240191", "w1518295832", "w1572407551"}
yollar = [(q, it(g, gen(et(q))), gen(et(q))) for q, g in hat("yol", lambda t: t.get("highway") in ARAC) if g.intersects(CEVRE) and q["id"] not in AT]
def dis_sokak(q, g): t = et(q); return t.get("highway") in ("unclassified", "residential") and not t.get("name", "").startswith(("Yelken", "Pablo")) and g.intersection(SINIR).length < 1 and g.intersection(CEVRE).length < 60
yollar = [r for r in yollar if not dis_sokak(r[0], r[1])]
from cevre_yol import BAGLANTI; yollar += [(dict(etiket={"highway": "residential"}, id="elle"), LineString(p), w) for p, w in BAGLANTI]
dis = [r for r in yollar if et(r[0]).get("highway") in ("trunk", "primary", "secondary_link") or r[1].intersection(SINIR).length < r[1].length * .35]
ic = [r for r in yollar if r not in dis]; ana = [r for r in ic if et(r[0]).get("name")]
yolsekil = unary_union([g.buffer(w / 2, cap_style=2, join_style=1) for _, g, w in yollar] + [Point(p).buffer(w / 2) for _, g, w in yollar for p in (g.coords[0], g.coords[-1])])
# döner kavşak göbekleri açık kalsın
park = unary_union([g for _, g in alan("otopark", lambda t: t.get("amenity") == "parking") if g.intersects(SINIR)])
asfalt = unary_union([yolsekil.buffer(1.5).buffer(-1.5), park]).intersection(CEVRE).difference(BINA_DOLU.buffer(1.7, join_style=2)); asfalt = asfalt.buffer(-.8).buffer(1.4).buffer(-.6)  # bina dibinde kaldırım payı
def bagla(a):
    """Yola değmeyen otoparkları en yakın yola bağlar; bağlanamayan küçük parçayı atar."""
    p = sorted(getattr(a, "geoms", [a]), key=lambda g: -g.area); ana_ = p[0]; ek = [ana_]
    for g in p[1:]:
        x, y = shapely.ops.nearest_points(g, ana_); l = LineString([x, y]); u = (l.length + 5) / max(l.length, .1); l = affinity.scale(l, u, u)
        if g.area > 100 and l.length < 48 and not l.buffer(2.6).intersects(BINA_DOLU): ek += [g, l.buffer(2.9, cap_style=2)]; print("bağlandı", round(g.area), [round(v) for v in x.coords[0]], round(l.length))
        elif g.area > 1000: ek.append(g); print("AYRI KALDI", round(g.area), [round(v) for v in x.coords[0]])
        else: print("atıldı", round(g.area), [round(v) for v in x.coords[0]])
    return unary_union(ek).buffer(1.5).buffer(-1.5).difference(BINA_DOLU.buffer(1.2, join_style=2))
asfalt = bagla(asfalt)
anaA = unary_union([g.buffer(w / 2) for _, g, w in ana])

sure("yollar")
# ------------------------------------------------ sahalar
S = {}; cizgi = []; sahalar = []
def dortgen(g):
    r = list(g.minimum_rotated_rectangle.exterior.coords)[:4]; a = [math.dist(r[i], r[(i + 1) % 4]) for i in range(4)]
    if a[0] < a[1]: r = r[1:] + r[:1]
    (ax, ay), (bx, by), _, (dx, dy) = r; L, W = math.dist(r[0], r[1]), math.dist(r[0], r[3]); u = ((bx - ax) / L, (by - ay) / L); v = ((dx - ax) / W, (dy - ay) / W); c = ((r[0][0] + r[2][0]) / 2, (r[0][1] + r[2][1]) / 2); return c, u, v, L, W
def F(c, u, v): return lambda x, y: (c[0] + u[0] * x + v[0] * y, c[1] + u[1] * x + v[1] * y)
def ciz(T, p, w=.08, kapali=False): cizgi.append(LineString([T(*q) for q in (p + p[:1] if kapali else p)]).buffer(w / 2, cap_style=3, join_style=2))
def kutu_(T, l, w): return Polygon([T(-l / 2, -w / 2), T(l / 2, -w / 2), T(l / 2, w / 2), T(-l / 2, w / 2)])
def halka(T, x, y, r, a0=0, a1=360, w=.08): ciz(T, [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 32)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 32))) for i in range(33)], w)
def ekle(ad, g): S.setdefault(ad, []).append(g)
def tenis(g, ic_, dis_):
    c, u, v, L, W = dortgen(g); T = F(c, u, v); ekle(dis_, g); ekle(ic_, kutu_(T, 23.8 + 2.4, 11 + 2)); sahalar.append(("tenis", c, math.degrees(math.atan2(u[1], u[0])), L, W))
    for w in (10.97, 8.23): ciz(T, [(-11.9, -w / 2), (11.9, -w / 2), (11.9, w / 2), (-11.9, w / 2)], kapali=True)
    ciz(T, [(-6.4, -4.1), (-6.4, 4.1)]); ciz(T, [(6.4, -4.1), (6.4, 4.1)]); ciz(T, [(-6.4, 0), (6.4, 0)])
def basket(g, ic_, dis_):
    c, u, v, L, W = dortgen(g); T = F(c, u, v); l, w = min(28, L - 2), min(15, W - 2); ekle(dis_, g); ekle(ic_, kutu_(T, l, w)); sahalar.append(("basket", c, math.degrees(math.atan2(u[1], u[0])), l, w)); ciz(T, [(-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2)], kapali=True); ciz(T, [(0, -w / 2), (0, w / 2)]); halka(T, 0, 0, 1.8)
    for s in (-1, 1): e = s * l / 2; ciz(T, [(e, -2.45), (e - s * 5.8, -2.45), (e - s * 5.8, 2.45), (e, 2.45)]); halka(T, e - s * 5.8, 0, 1.8); halka(T, e - s * 1.6, 0, min(6.75, w / 2 - .6), 90 if s > 0 else -90, 270 if s > 0 else 90)
def futbol(g, ad, l, w, k=1.0):
    c, u, v, L, W = dortgen(g); T = F(c, u, v); ekle(ad, g); sahalar.append(("futbol", c, math.degrees(math.atan2(u[1], u[0])), l, w)); q = .12; ciz(T, [(-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2)], q, True); ciz(T, [(0, -w / 2), (0, w / 2)], q); halka(T, 0, 0, 9.15 * k, w=q)
    for s in (-1, 1):
        e = s * l / 2
        for d_, h in ((16.5, 20.15), (5.5, 9.16)): ciz(T, [(e, -h * k), (e - s * d_ * k, -h * k), (e - s * d_ * k, h * k), (e, h * k)], q)
sid = {q["id"]: poly(q["cizgi"][0]) if len(q["cizgi"][0]) > 3 else None for q in K["saha"] if "cizgi" in q}
stad = sid["w276803958"]; cim = sid["w977424037"]; c, u, v, L, W = dortgen(cim); T = F(c, u, v); r = 36.5; dh = 84.4 / 2
pist = unary_union([kutu_(T, 84.4, 2 * (r + 8.6)), Point(T(-dh, 0)).buffer(r + 8.6, 48), Point(T(dh, 0)).buffer(r + 8.6, 48)]); icp = unary_union([kutu_(T, 84.4, 2 * r), Point(T(-dh, 0)).buffer(r, 48), Point(T(dh, 0)).buffer(r, 48)]); ekle("Pist", pist.difference(icp)); ekle("KortMavi", icp); futbol(kutu_(T, 100, 64), "SahaCim", 96, 60)
for i in range(1, 8): rr = r + i * 1.07; cizgi.append(unary_union([kutu_(T, 84.4, 2 * rr), Point(T(-dh, 0)).buffer(rr, 48), Point(T(dh, 0)).buffer(rr, 48)]).exterior.buffer(.04))
PIST = pist
futbol(Polygon([(-245, -3), (-212, -37), (-263, -105), (-297, -73)]), "SahaCim", 78, 42, .7)
futbol(sid["w697631319"], "SentetikCim", 45, 27, .45); futbol(sid["w697631320"], "SentetikCim", 45, 27, .45)
for i in ("w697631284", "w697631285", "w697631292", "w697631293"): tenis(sid[i], "KortYesil", "KortKirmizi")
for i in ("w697631289", "w697631290", "w697631291"): tenis(sid[i], "KortToprak", "KortToprak")
for i in ("w786584248", "w786584249", "w786584250"): basket(sid[i], "KortYesil", "KortGri")
for i in ("w335333116", "w335333117"): basket(sid[i], "KortKirmizi", "KortGri")
futbol(sid["w335333115"], "KortGri", 30, 15, .4)
basket(Polygon([(-290, -186), (-261, -186), (-261, -218), (-290, -218)]), "KortKirmizi", "KortGri")
for x, y in ((-227.5, -198.5), (-224.5, -209.5), (-218, -221), (-215, -236)):
    a = math.radians(18); T = F((x, y), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))); ekle("Kum", kutu_(T, 24, 11)); ekle("SentetikCim", kutu_(T, 28, 15)); sahalar.append(("voleybol", (x, y), 18, 16, 8)); ciz(T, [(-8, -4), (8, -4), (8, 4), (-8, 4)], .06, True)
once = ["Kum", "KortYesil", "KortToprak", "Pist", "SahaCim", "SentetikCim", "KortKirmizi", "KortMavi", "KortGri"]; SAHA = {}; dolu = Polygon()
for ad in once: g = unary_union(S.get(ad, [])).difference(dolu).difference(BINA_DOLU); SAHA[ad] = g; dolu = dolu.union(g)
SAHA_T = dolu; asfalt = asfalt.difference(SAHA_T)

sure("sahalar")
# ------------------------------------------------ örtü maskesinden parke meydanlar
def mask_poly(m, enaz):
    lab, n = N.label(m); sil = N.sum(m, lab, range(1, n + 1)); m = np.isin(lab, 1 + np.where(sil > enaz * OL * OL)[0]); g = []
    for y in range(m.shape[0]):
        r = m[y]; d = np.diff(np.concatenate([[0], r.view(np.int8), [0]])); g += [box(X0 + a / OL, Y1 - (y + 1) / OL, X0 + b / OL, Y1 - y / OL) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0])]
    return shapely.union_all(np.array(g)).buffer(.9, 2).buffer(-1.5, 2).buffer(.8, 2).simplify(.35)
pm = Z["parke"].copy(); pm = N.binary_closing(pm, iterations=2)
# asfalta ve binaya denk gelenleri at
def raster(g):
    from PIL import ImageDraw
    im = Image.new("L", ((X1 - X0) * OL, (Y1 - Y0) * OL)); d = ImageDraw.Draw(im); T = lambda c, ox=0, oy=0: [((x - X0) * OL - ox, (Y1 - y) * OL - oy) for x, y in c]
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty: continue
        if not p.interiors: d.polygon(T(p.exterior.coords), fill=1); continue
        x0, y0, x1, y1 = p.bounds; ox, oy = int((x0 - X0) * OL) - 1, int((Y1 - y1) * OL) - 1; m = Image.new("L", (int((x1 - x0) * OL) + 4, int((y1 - y0) * OL) + 4)); k = ImageDraw.Draw(m); k.polygon(T(p.exterior.coords, ox, oy), fill=255)
        for h in p.interiors: k.polygon(T(h.coords, ox, oy), fill=0)
        im.paste(1, (ox, oy), m)
    return np.asarray(im).astype(bool)
# açık renk ama parke değil: toprak arsalar (uydudan elle)
TOPRAK = unary_union([poly(p) for p in ([(-335, -70), (-240, -70), (-240, -185), (-335, -185)], [(-720, 820), (-462, 820), (-452, 705), (-480, 650), (-458, 560), (-470, 515), (-720, 515)], [(-458, 590), (-380, 590), (-380, 498), (-458, 498)], [(-335, 600), (-140, 600), (-140, 380), (-205, 480), (-225, 560)], [(-300, 435), (-185, 470), (-170, 395), (-270, 385)], [(-720, 515), (-575, 515), (-548, 330), (-720, 330)], [(300, -525), (425, -590), (640, -560), (640, -860), (300, -860)], [(-60, 300), (60, 300), (60, 170), (10, 175), (-30, 245)], [(-560, 330), (-500, 330), (-470, 190), (-520, 190)])])
def yumusat(g, n=2):
    """Pikselden gelen kenarı yumuşak kavise çevirir."""
    def ch(c):
        c = np.array(c[:-1])
        for _ in range(n): d = np.roll(c, -1, 0); c = np.stack([c * .75 + d * .25, c * .25 + d * .75], 1).reshape(-1, 2)
        return c
    o = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon" and len(p.exterior.coords) > 4: o.append(Polygon(ch(p.exterior.coords), [ch(h.coords) for h in p.interiors if Polygon(h).area > 6 and len(h.coords) > 4]).buffer(0))
    return unary_union(o)
yasak = raster(asfalt.buffer(1.2)) | raster(BINA_DOLU.buffer(3.2)) | raster(SAHA_T.buffer(1)) | raster(TOPRAK) | ~raster(SINIR.buffer(-1)); pm &= ~yasak; pm = N.binary_opening(pm, iterations=1); parkeH = yumusat(mask_poly(pm, 60).buffer(1.6).buffer(-3.2).buffer(1.6).simplify(.9))
# Uydudaki açık renkli leke her yerde kaldırım değil: çoğu toprak. Meydanlarda olduğu gibi kalır, geri kalan yerde yalnızca bina duvarına
# paralel, düz kenarlı önlük olur (lekenin duvar boyunca ne kadar sürdüğüne göre 3-13 m). Atılan yer zemin dokusunda açık toprak olarak durur.
MEYDAN = unary_union([Polygon(p) for p in ([(-215, 130), (-100, 128), (10, 205), (70, 70), (66, -80), (-20, -112), (-170, -112), (-215, 0)], [(150, -480), (345, -480), (345, -235), (150, -235)], [(-14, -408), (44, -408), (44, -330), (125, -330), (125, -90), (20, -90), (20, -330), (-14, -330)])])
def onluk():
    r = []; H = prep(parkeH); dolu_ = unary_union([asfalt.buffer(3.4), BINA_DOLU, SAHA_T]); dP = prep(dolu_)
    for b in B:
        g = max(getattr(b_ := poly(b["dis"]).simplify(.8), "geoms", [b_]), key=lambda q: q.area); c = list(shapely.geometry.polygon.orient(g).exterior.coords)
        for a, e in zip(c, c[1:]):
            L = math.dist(a, e)
            if L < 4: continue
            u = ((e[0] - a[0]) / L, (e[1] - a[1]) / L); T = F(a, u, (u[1], -u[0])); en = 0
            for w in (3, 5, 7, 9, 11, 13):
                s = Polygon([T(-.2, -.3), T(L + .2, -.3), T(L + .2, w), T(-.2, w)]); s = s.difference(dolu_) if dP.intersects(s) else s
                if s.area > 1 and H.intersects(s) and s.intersection(parkeH).area > .62 * s.area: en = w
            if en: r.append(Polygon([T(-min(en, 3), -.3), T(L + min(en, 3), -.3), T(L + min(en, 3), en), T(-min(en, 3), en)]))
    return unary_union(r).buffer(1.6, join_style=2).buffer(-3.0, join_style=2).buffer(1.4, join_style=2)
parkeM = unary_union([parkeH.intersection(MEYDAN), onluk()]).difference(unary_union([asfalt.buffer(1.2), SAHA_T.buffer(1)])).intersection(SINIR.buffer(-1)); parkeM = unary_union([g for g in getattr(parkeM, "geoms", [parkeM]) if g.area > 12]); print("parke", round(parkeH.area), "->", round(parkeM.area), "m2")
yaya = unary_union([g.buffer(1.5 if et(q).get("highway") == "footway" else 1.1) for q, g in hat("yol", lambda t: t.get("highway") in ("footway", "path", "steps")) if g.intersects(SINIR)] + [g for q, g in alan("yol", lambda t: t.get("highway") == "pedestrian")])
yaya = yaya.union(LineString([(-303, -127), (-303, -138), (-301, -143), (-296, -146.6), (-280, -148)]).buffer(1.5))  # kafeden kampüs yoluna
yaya = yaya.union(affinity.translate(affinity.rotate(box(-21, -38, 21, -32), 6.5, origin=(0, 0)), -10, -307))  # rektörlük terası ile havuz arası
CL = Point(236.67, -310.63); meydan = unary_union([CL.buffer(12.2, 48), CL.buffer(37, 64).difference(CL.buffer(33.6, 64))])
elips = affinity.rotate(affinity.scale(Point(260.3, -291.8).buffer(1, 64), 23, 15), -52)
etek = BINA_DOLU.buffer(1.5, join_style=2)

sure("parke")
# ------------------------------------------------ kaldırım ve bordür
kaldA = asfalt.intersection(anaA.buffer(.5)).buffer(3.4).difference(asfalt); halkaK = lambda a, b: asfalt.buffer(b).difference(asfalt.buffer(a)).intersection(anaA.buffer(5))
engel = unary_union([asfalt, SAHA_T, BINA_DOLU, kafeB]); kampus = SINIR.buffer(3)
kald = kaldA.intersection(kampus).difference(engel); ank = {}
ank["ParkeKirmizi"] = unary_union([halkaK(.95, 1.25), halkaK(1.75, 2.05)]).intersection(kald); ank["ParkeSari"] = halkaK(1.25, 1.75).intersection(kald); ank["Parke"] = kald.difference(unary_union([ank["ParkeKirmizi"], ank["ParkeSari"]]))
KALD = kald
bordo = parkeM.intersection(box(225, -425, 335, -355)).union(box(178, -510, 208, -455).intersection(parkeM)) # kütüphane çevresi bordo parke
paving = unary_union([parkeM, yaya, meydan, etek]).intersection(kampus).difference(unary_union([engel, KALD, elips, CL.buffer(12.2, 48)]))
Bordo = paving.intersection(bordo.buffer(.3)); paving = unary_union([paving, KALD]).buffer(.6, 3).buffer(-.6, 3).difference(unary_union([engel, KALD, elips, CL.buffer(12.2, 48), Bordo])).intersection(kampus).buffer(-.45, 3).buffer(.45, 3).simplify(.09); Tas = elips.difference(engel)
BORD = asfalt.boundary.intersection(kampus.buffer(-1)).difference(BINA_DOLU.buffer(1))
zemin = CEVRE.difference(unary_union([asfalt, KALD, paving, Bordo, Tas, SAHA_T, CL.buffer(12.2, 48)]))

sure("kaldirim")
# ------------------------------------------------ yol çizgileri
beyaz, sari = list(cizgi), []
def kesik(g, dolu_, bos, w, bas=0):
    s = bas; out = []
    while s < g.length: out.append(shapely.ops.substring(g, s, min(s + dolu_, g.length)).buffer(w / 2, cap_style=2)); s += dolu_ + bos
    return out
kavsak = [Point(p) for _, g, _ in yollar for p in (g.coords[0], g.coords[-1])]; tum = [(q, g, w) for q, g, w in yollar]
TB = [o.buffer(ow / 2 + 1.5) for _, o, ow in tum]
for q, g, w in tum:
    t = et(q)
    if t.get("name") or t.get("highway") in ("trunk", "primary"):
        k = g.difference(unary_union([tb for (oq, o, ow), tb in zip(tum, TB) if oq is not q and o.distance(g) < 1]))
        if t.get("highway") == "trunk" or t.get("oneway") == "yes" and t.get("lanes") == "2" or t.get("oneway") != "yes":
            for p in getattr(k, "geoms", [k]):
                if p.length > 6: beyaz += kesik(p, 3, 5, .13)
kenar = asfalt.buffer(-.42).boundary.intersection(anaA.buffer(-.1)).difference(park.buffer(1)); sari.append(kenar.buffer(.06, cap_style=2))
gecit = []
for q in K["yol"]:
    if "nokta" in q and et(q).get("highway") == "crossing" and Point(q["nokta"]).within(kampus):
        p = Point(q["nokta"]); y = min(yollar, key=lambda r: r[1].distance(p))
        if y[1].distance(p) > 3: continue
        s = y[1].project(p); a, b = y[1].interpolate(max(0, s - 1)), y[1].interpolate(min(y[1].length, s + 1)); d = math.hypot(b.x - a.x, b.y - a.y); u = ((b.x - a.x) / d, (b.y - a.y) / d); T = F((p.x, p.y), u, (-u[1], u[0])); w = y[2]; gecit.append(kutu_(T, 4.5, w))
        for i in range(int(w / 1)): yy = -w / 2 + .5 + i * (w - 1) / max(1, int(w / 1) - 1); beyaz.append(Polygon([T(-1.6, yy - .24), T(1.6, yy - .24), T(1.6, yy + .24), T(-1.6, yy + .24)]))
G = unary_union(gecit)
# park yerleri: koridor boyunca iki yana 2.5 x 5 m
yerler = []; parkP = prep(park.buffer(.4)); aisl = [(g, w) for q, g, w in yollar if et(q).get("highway") == "service" and g.intersection(park).length > 8]; yolmerkez = unary_union([g.buffer(2.6, cap_style=2) for _, g, _ in yollar]); yolmP = prep(yolmerkez)
for g, w in aisl:
    for p in getattr(g.simplify(.6), "geoms", [g.simplify(.6)]):
        co = list(p.coords)
        for a, b in zip(co, co[1:]):
            L = math.dist(a, b)
            if L < 6: continue
            u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            for s in (-1, 1):
                T = F(a, u, (-u[1] * s, u[0] * s)); n = int((L - 1) / 2.55); bas = (L - n * 2.55) / 2
                for i in range(n):
                    x = bas + i * 2.55; k = Polygon([T(x, 2.9), T(x + 2.55, 2.9), T(x + 2.55, 7.9), T(x, 7.9)])
                    if parkP.contains(k) and not yolmP.intersects(k) and not any(k.intersection(o[0]).area > .5 for o in yerler if o[0].distance(k) < .1): yerler.append((k, T(x + 1.275, 5.4), math.degrees(math.atan2(u[0] * s, -u[1] * s)))); beyaz += [LineString([T(x, 2.9), T(x, 7.9)]).buffer(.05, cap_style=2), LineString([T(x + 2.55, 2.9), T(x + 2.55, 7.9)]).buffer(.05, cap_style=2)]
beyaz = unary_union(beyaz).difference(BINA_DOLU); sari = unary_union(sari).difference(G)

sure("cizgiler")
TAM = "--zemin" not in sys.argv
if TAM: exec(compile(open(D + "/kampus_zemin_bitki.py", encoding="utf8").read(), "kampus_zemin_bitki.py", "exec"))
# ------------------------------------------------ mesh
M = {}
def ucgen(ad, g, z, uv="dunya"):
    v, uvs, f = M.setdefault(ad, ([], [], []))
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < .02: continue
        p = shapely.set_precision(p.simplify(.01), .001)
        for q in getattr(p, "geoms", [p]):
            if q.geom_type != "Polygon" or q.is_empty: continue
            for t in shapely.constrained_delaunay_triangles(q).geoms:
                c = list(t.exterior.coords)[:3]
                if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) < 0: c = c[::-1]
                n = len(v); v += [(x, y, z) for x, y in c]; uvs += c; f.append((n, n + 1, n + 2))
YZ, YA, YP, YK = .008, .012, .018, .11
ucgen("Zemin", zemin, YZ); ucgen("Asfalt", asfalt, YA); ucgen("Parke", paving, YP)
for ad, g in ank.items(): ucgen(ad, g, YK)
ucgen("ParkeBordo", Bordo, YP); ucgen("TasDoseme", Tas, YP)
for ad, g in SAHA.items(): ucgen(ad, g, .02)
ucgen("Cizgi", beyaz.intersection(CEVRE).difference(kafe), .026); ucgen("CizgiSari", sari, .02)
def serit(ad, hatlar, off0, off1, z0, z1, boy, yer):
    """Çizgi boyunca kutu kesitli şerit (bordür). Dokuda u: metre / boy."""
    v, uvs, f = M.setdefault(ad, ([], [], []))
    for g in hatlar:
        c = np.array(g.simplify(.1).coords)
        if len(c) < 2 or g.length < .3: continue
        d = np.diff(c, axis=0); l = np.linalg.norm(d, axis=1); d /= l[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); kap = np.allclose(c[0], c[-1]); m = np.zeros_like(c); m[:-1] += n; m[1:] += n
        if kap: m[0] = m[-1] = n[0] + n[-1]
        q = (m ** 2).sum(1); m = m * (2 / np.maximum(q, .7))[:, None] if False else m / np.sqrt(np.maximum(q, 1e-6))[:, None] / np.maximum(np.sqrt(q) / 2, .5)[:, None]; s = np.concatenate([[0], np.cumsum(l)]) / boy; yon = 1
        orta = g.interpolate(min(.5, g.length / 2)); i0 = 0; t = c[0] + d[0] * min(.2, l[0] / 2) + n[0] * .3
        if yer.contains(Point(t)): yon = -1   # şerit asfaltın dışına baksın
        a, b = c + m * off0 * yon, c + m * off1 * yon
        for i in range(len(c) - 1):
            P = [(a[i], z0, .0), (a[i], z1, .4), (b[i], z1, .8), (b[i], z0, 1.0)]; Q = [(a[i + 1], z0, .0), (a[i + 1], z1, .4), (b[i + 1], z1, .8), (b[i + 1], z0, 1.0)]
            for j in range(3):
                k = len(v); p4 = [(P[j], s[i]), (Q[j], s[i + 1]), (Q[j + 1], s[i + 1]), (P[j + 1], s[i])]; p4 = p4 if yon > 0 else p4[::-1]; v += [(*p[0], p[1]) for p, _ in p4]; uvs += [(u_, p[2]) for p, u_ in p4]; f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
def hatlar(g): g = shapely.line_merge(g) if g.geom_type.startswith("Multi") or g.geom_type == "GeometryCollection" else g; return [x for x in getattr(g, "geoms", [g]) if x.geom_type == "LineString"]
anaB = BORD.intersection(KALD.buffer(.3)).difference(G.buffer(.3)); araB = BORD.difference(KALD.buffer(.3)).difference(unary_union([paving.buffer(.3), G]).buffer(.2)); serit("Bordur", hatlar(anaB), 0, .2, 0, .14, 1.4, asfalt); serit("BordurBeton", hatlar(araB), 0, .16, 0, .12, 1.2, asfalt)
ps2 = unary_union([paving, Bordo]); kn = ps2.boundary.difference(unary_union([asfalt, KALD, BINA_DOLU, SAHA_T, elips]).buffer(.35)); serit("BordurBeton", hatlar(kn), 0, .12, 0, .09, 1.2, ps2)
kk = KALD.boundary.difference(unary_union([asfalt, paving, Bordo, BINA_DOLU]).buffer(.35)); serit("BordurBeton", hatlar(kk), 0, .1, 0, .13, 1.2, KALD)
serit("BordurBeton", hatlar(KALD.boundary.intersection(unary_union([paving, Bordo]).buffer(.2)).difference(asfalt.buffer(.3))), 0, .1, 0, .115, 1.2, KALD)
ucgen("CARPISMA", KALD, YK); serit("CARPISMA", hatlar(BORD.intersection(KALD.buffer(.3)).difference(G.buffer(.3))), 0, .2, 0, .13, 1, asfalt)
np.savez_compressed(CIK + "/zemin.npz", **{f"{a}|{b}": np.array(M[a][i], np.float32 if i < 2 else np.int32) for a in M for i, b in enumerate("vuf")}); print({a: len(M[a][2]) for a in M})
import pickle; pickle.dump(dict(cevre=CEVRE, serit=ank, asfalt=asfalt, kald=KALD, parke=paving, bordo=Bordo, saha=SAHA, zemin=zemin, bina=BINA_DOLU, cizgi=beyaz, sinir=SINIR, tas=Tas), open(CIK + "/sekil.pkl", "wb"))

sure("mesh")
