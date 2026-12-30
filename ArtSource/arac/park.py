"""Park hâlindeki araçların listesi: tip renk x z yön. Çalıştır: python ArtSource/arac/park.py sekil.pkl Park.txt
Yerler kampus_yerlesim.json'daki araba/otobus kayıtlarından gelir, üstüne duraklara ve başlangıca birkaç araç eklenir."""
import sys, json, os, math, random, pickle
from shapely.geometry import Point, Polygon, LineString
from shapely.ops import nearest_points
D = os.path.dirname(os.path.abspath(__file__)); d = pickle.load(open(sys.argv[1], "rb")); es = json.load(open(os.path.join(D, "../kampus/kampus_yerlesim.json"), encoding="utf8")); rnd = random.Random(7)
BOY = dict(Otobus=(12.05, 2.6), Sedan=(4.55, 1.84), Taksi=(4.55, 1.84), Hatch=(3.96, 1.78), Suv=(4.4, 1.88), Guvenlik=(4.4, 1.88), Spor=(4.42, 1.92), Pikap=(5.15, 1.9), Panelvan=(4.3, 1.82), DaVinci=(2.7, 1.45))
RENK = dict(Sedan="01234567", Hatch="0124568", Suv="012357", Spor="3489", Pikap="01245", Panelvan="0012", Taksi="9", Guvenlik="0", DaVinci="0", Otobus="0")   # 0 beyaz 1 gümüş 2 füme 3 siyah 4 kırmızı 5 mavi 6 lacivert 7 bordo 8 turuncu 9 sarı
AG = [("Sedan", 30), ("Hatch", 30), ("Suv", 17), ("Pikap", 7), ("Panelvan", 6), ("Spor", 6), ("Taksi", 3)]; L = []; KUTU = []
def kutu(t, x, z, y, pay=0.):
    b, w = BOY[t]; b, w = b / 2 + pay, w / 2 + pay; f = (math.sin(math.radians(y)), math.cos(math.radians(y))); r = (f[1], -f[0]); return Polygon([(x + f[0] * a * b + r[0] * c * w, z + f[1] * a * b + r[1] * c * w) for a, c in ((1, 1), (1, -1), (-1, -1), (-1, 1))])
def ekle(t, x, z, y, renk=None, sart=True):
    k = kutu(t, x, z, y, .06)
    if sart and any(k.intersects(q) for q in KUTU if q.distance(Point(x, z)) < 1.5): return False
    KUTU.append(k); L.append(f"{t} {renk if renk is not None else rnd.choice(RENK[t])} {x:.2f} {z:.2f} {y % 360:.1f}"); return True
asf = d["asfalt"]; asfk = asf.boundary
def kenar(t, x, z, y, pay=.35):
    """Yolda y yönüne giden aracı sol kaldırıma yanaştırır (KKTC'de trafik soldan)."""
    f = (math.sin(math.radians(y)), math.cos(math.radians(y))); so = (-f[1], f[0]); p = Point(x - 303, z - 120); h = LineString([p, (p.x + so[0] * 25, p.y + so[1] * 25)]).intersection(asfk); u = p.distance(h) if not h.is_empty else 0; m = u - pay - BOY[t][1] / 2; return x + so[0] * m, z + so[1] * m
# CMPE önünde yaya geçidini boş tut. DaVinci, Sağlık Merkezi otoparkında.
ekle("Otobus", 289.64, 249.10, -20.4, 0); ekle("DaVinci", 291.65, 316.96, 139.2, 0); [ekle("DaVinci", *k, 140.7, 0) for k in ((290.65, 302.15), (292.63, 303.77), (294.6, 305.39))]; x, z = kenar("Spor", 295.5, 243, 159.6); ekle("Spor", x, z, 159.6, 8)
for e in es["esya"]:   # otobüs parkı
    if e[0].startswith("otobus"): ekle("Otobus", e[1] + 303, e[2] + 120, 90 - e[4])
du = [e for e in es["esya"] if e[0] == "durak"]; ek = 0; print("durak", len(du))
for e in sorted(du, key=lambda e: rnd.random()):   # duraklarda bekleyen otobüsler
    p = Point(e[1], e[2]); q = nearest_points(asfk, p)[0]; n = (q.x - p.x, q.y - p.y); u = math.hypot(*n)
    if u < .3 or u > 8 or ek >= 4: continue
    n = (n[0] / u, n[1] / u); y = math.degrees(math.atan2(-n[1], n[0])); y = math.degrees(math.atan2(n[1], -n[0])) if False else y; f = (math.sin(math.radians(y)), math.cos(math.radians(y))); x, z = q.x + n[0] * (.35 + 1.3), q.y + n[1] * (.35 + 1.3); k = kutu("Otobus", x, z, y)
    so = (-f[1], f[0]); assert so[0] * -n[0] + so[1] * -n[1] > .99, (so, n)
    if asf.contains(k) and asf.contains(k.buffer(1.5).intersection(LineString([(x, z), (x + n[0] * 5.5, z + n[1] * 5.5)]).buffer(1.2))) and ekle("Otobus", x + 303, z + 120, y): ek += 1
gv = 0; at = 0
for e in sorted((e for e in es["esya"] if e[0].startswith("araba")), key=lambda e: rnd.random()):
    t = rnd.choices([a for a, _ in AG], [w for _, w in AG])[0]; t, gv = ("Guvenlik", gv + 1) if gv < 4 and rnd.random() < .05 else (t, gv); y = 90 - e[4]
    if not (ekle(t, e[1] + 303, e[2] + 120, y) or ekle("Hatch", e[1] + 303, e[2] + 120, y)): at += 1
import collections; L.append("Ambulans 0 306.12 269.49 324.0 3.30"); open(sys.argv[2], "w").write("\n".join(L)); print(len(L), "araç, atılan", at, "duraktaki otobüs", ek, collections.Counter(l.split()[0] for l in L)); print(L[:3], [l for l in L if l.startswith("Otobus")][11:])
