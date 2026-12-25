"""Salamis Yolu'nu kampüsün verisine işler: yeni bina, yol ve kaldırımın altında kalan kampüs bitkilerini siler, haritayı boyar.
  python salamis_yama.py <salamis_zemin.py'nin geçici klasörü> <Assets/KAOS/Features> [--harita]
Kampüs zemini (kampus_zemin.py) ya da harita (minimap/harita.py) yeniden üretilirse bu betik de yeniden çalıştırılmalı. İki kez çalıştırmak zarar vermez."""
import sys, pickle, math, os
import numpy as np
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep
from salamis_plan import CRASH
CIK, F = sys.argv[1:3]; d = pickle.load(open(CIK + "/sekil.pkl", "rb")); V = F + "/Kampus/Data/"
(cx, cy), a = CRASH; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); T = lambda x, y: (cx + x * c - y * s, cy + x * s + y * c)
kutu_ = lambda x0, y0, x1, y1: Polygon([T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)]); kiosk = kutu_(-3.4, -3.8, 3.4, 3.8); bufe = unary_union([kiosk, kutu_(-4.5, 3.6, 4.2, 13.6), kutu_(2, -3.6, 4.8, 4)])   # Crash ve terası; terastaki çamlar kalır
yapi = prep(unary_union([d["bina"].buffer(1.2), kiosk.buffer(.3), d["asfalt"].buffer(.3)])); ot = prep(unary_union([d["bina"].buffer(.4), d["asfalt"].buffer(.2), d["kald"].buffer(.2), bufe]))
bati = unary_union([d["bkald"].buffer(.25), d["yatak"], d["cit"].buffer(.7)]); yapi = prep(unary_union([yapi.context, bati])); ot = prep(unary_union([ot.context, bati])); eskicit = prep(d["cit"].buffer(2.2))   # okulun yeni çiti eski parmaklığın yerine geçer
agac = prep(unary_union([yapi.context, d["kald"], d["teras"].buffer(1.5)])); AGAC = ("cam", "biber", "servi", "palmiye", "ficus", "zeytin", "hurma")
adlar = [q for q in open(V + "Yerlesim_turler.txt").read().split("\n") if q]; b = open(V + "Yerlesim.bytes", "rb").read(); n = int(np.frombuffer(b, np.int32, 1)[0]); assert n == len(adlar); y = 4; silinen = {}
cikti = [np.int32(n).tobytes()]
for ad in adlar:
    k = int(np.frombuffer(b, np.int32, 1, y)[0]); q = np.frombuffer(b, np.float32, k * 6, y + 4).reshape(k, 6); y += 4 + k * 24
    alan = ot if ad.split("_")[0] in ("ot", "cayir", "cicek", "cali", "cit", "begonvil", "topiari", "bank", "direk", "parmaklik3") else yapi
    alan = eskicit if ad == "parmaklik3" else agac if ad.split("_")[0] in AGAC else alan; kal = np.array([not alan.contains(Point(p[0], p[2])) for p in q], bool); k and not kal.all() and silinen.setdefault(ad, int((~kal).sum())); q = q[kal]; cikti += [np.int32(len(q)).tobytes(), q.tobytes()]
open(V + "Yerlesim.bytes", "wb").write(b"".join(cikti)); print("kampüsten silinen", silinen)
# kameranın yakınına çizilen ot haritası (CimCizer): kaldırım, asfalt ve binanın olduğu piksellerde ot bitmez
from PIL import Image as _I, ImageDraw as _D
_n = 2048; _px = lambda c: [((x + 720) / 1360 * _n, (820 - y) / 1680 * _n) for x, y in c]; _m = _I.new("1", (_n, _n))
def _par(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for w in getattr(g, "geoms", []) for q in _par(w)]
for q in _par(unary_union([d[k] for k in ("asfalt", "kald", "bkald", "bina")]).buffer(.3)):
    t = _I.new("1", (_n, _n)); r = _D.Draw(t); r.polygon(_px(q.exterior.coords), fill=1); [r.polygon(_px(h.coords), fill=0) for h in q.interiors]; _m.paste(1, (0, 0), t)
_o = np.frombuffer(open(V + "Ot.bytes", "rb").read(), np.uint8); _h = np.stack([_o >> k & 3 for k in (0, 2, 4, 6)], 1).ravel(); _h = np.where(np.asarray(_m).ravel(), 0, _h).reshape(-1, 4).astype(np.uint8); open(V + "Ot.bytes", "wb").write((_h[:, 0] | _h[:, 1] << 2 | _h[:, 2] << 4 | _h[:, 3] << 6).astype(np.uint8).tobytes()); print("ot haritasından silinen piksel", int((_o != (_h[:, 0] | _h[:, 1] << 2 | _h[:, 2] << 4 | _h[:, 3] << 6)).sum()) * 1)
# park listesine caddenin kenarındaki arabalar: işaret satırından sonrası her seferinde yeniden yazılır (5 alandan kısa satırı oyun atlar)
Y = F + "/Araclar/Data/Park.txt"; m = "#SalamisYolu"; eski = open(Y, newline="").read().split(m)[0]; eski = eski if eski.endswith("\n") else eski + "\r\n"
open(Y, "w", newline="").write(eski + m + "\r\n" + "\r\n".join(f"{t} {r} {x + 303:.2f} {y + 120:.2f} {a % 360:.1f}" for t, r, x, y, a in d["park"])); print("park etmiş araba", len(d["park"]))
if "--harita" in sys.argv:
    from PIL import Image, ImageDraw
    y = F + "/Minimap/Textures/Harita.png"; im = Image.open(y).convert("RGB"); N = im.width; KAT = 2; O = N * KAT / 2000   # minimap/harita.py'nin renkleri ve ölçüsü
    x0, z0, x1, z1 = 560, -520, 1000, 140; k = tuple(int(v * N / 2000) for v in (x0 + 1000, 1000 - z1, x1 + 1000, 1000 - z0)); p = im.crop(k).resize(((k[2] - k[0]) * KAT, (k[3] - k[1]) * KAT), Image.NEAREST); pk = lambda q: ((q[0] + 303 + 1000) * O - k[0] * KAT, (1000 - q[1] - 120) * O - k[1] * KAT)
    def par(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for w in getattr(g, "geoms", []) for q in par(w)]
    def boya(g, renk):
        m = Image.new("1", p.size); r = ImageDraw.Draw(m)
        for q in sorted(par(g.simplify(.12)), key=lambda q: -q.area):
            r.polygon([pk(c) for c in q.exterior.coords], fill=1)
            for h in q.interiors: r.polygon([pk(c) for c in h.coords], fill=0)
        p.paste(renk, (0, 0), m)
    boya(d["dis"].intersection(Polygon([(430, -700), (697, -700), (697, 40), (430, 40)])), (118, 156, 98)); boya(d["arsa"], (130, 164, 106)); boya(d["kald"].union(d["bkald"]), (190, 184, 170)); boya(d["asfalt"].buffer(.7).difference(d["eski"]), (54, 59, 70)); boya(d["asfalt"].buffer(.05), (74, 80, 92)); boya(d["cimen"], (112, 160, 88)); boya(d["bina"].buffer(.9), (120, 104, 86)); boya(d["bina"], (240, 231, 212))
    im.paste(p.resize((k[2] - k[0], k[3] - k[1]), Image.LANCZOS), k[:2]); im.save(y, optimize=True); print("harita boyandı", im.size)
