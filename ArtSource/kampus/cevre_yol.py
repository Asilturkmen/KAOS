"""Kampüsün dışına süren yollar: hangi sokak dünyanın kenarına kadar gider, nerede tünele girer. kampus_cevre.py, bolge_cevre.py ve salamis_zemin.py okur.
Koordinat: kampüs metresi (oyunda +303 / +120). Yol verisi kampus_osm.json, © OpenStreetMap contributors, ODbL 1.0."""
import json, math, os
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
D = os.path.dirname(os.path.abspath(__file__)); OSM = json.load(open(D + "/kampus_osm.json", encoding="utf8"))["katman"]["yol"]
DX, DY, YARI, KOSE = -303., -120., 1000., 260.   # oyunun merkezi, dünyanın yarı kenarı ve köşe yuvarlağı (kaos_daglar.py ile aynı)
DUNYA = box(DX - YARI + KOSE, DY - YARI + KOSE, DX + YARI - KOSE, DY + YARI - KOSE).buffer(KOSE, 32)
# yol numarası: genişlik
YOL = {"w203012035": 8.5, "w334372291": 8.5, "w1561930470": 8.5, "w1561930471": 8.5, "w1304126491": 9, "w1304126492": 9, "w91634133": 9,   # Salamis Yolu ve İsmet İnönü Bulvarı
       "w27816370": 8, "w1389472625": 8, "w335055785": 7, "w335412713": 7, "w335055779": 7, "w335055783": 7, "w751984188": 7, "w335055774": 7, "w100681879": 7}   # Nehir Caddesi, çevre yolu, Sincan, Hürdoğanlar, doğudaki ara sokaklar
BAGLANTI = [([(-456.3, -246), (-446.0, -255.7), (-432.7, -261.4)], 6.5), ([(-666.8, 757.5), (-690, 772), (-715, 779), (-742.8, 784.5)], 7)]   # açıkta kalan iki uç Nehir Caddesi'ne bağlanır (kampus_zemin.py de çizer)
def _uzat(g):
    """Dünyanın içinde biten ucu, verisi eksik olan yollarda aynı yönde kenara kadar uzatır."""
    c = list(g.coords)
    for uc in (0, -1):
        p, q = c[uc], c[1 if uc == 0 else -2]; l = math.dist(p, q)
        if DUNYA.contains(Point(p)): c.insert(0, (p[0] + (p[0] - q[0]) / l * 600, p[1] + (p[1] - q[1]) / l * 600)) if uc == 0 else c.append((p[0] + (p[0] - q[0]) / l * 600, p[1] + (p[1] - q[1]) / l * 600))
    return LineString(c)
def eksenler():
    r = []
    for q in OSM:
        if q["id"] in YOL and "cizgi" in q:
            for c in q["cizgi"]:
                g = LineString(c); r.append((q["id"], _uzat(g) if q["id"] in ("w1389472625", "w335055783") else g, YOL[q["id"]]))
    r += [("elle", LineString(p), w) for p, w in BAGLANTI]
    r.append(("elle", LineString([(-231, 743.2), (-215, 738.5), (-207, 734)]), 7)); return r   # Hürdoğanlar'ın Salamis Yolu'na çıkışı
EKSEN = eksenler()
def asfalt(pay=26.):
    """Dış yolların alanı; dağın altına 'pay' kadar girer (tünelin içi)."""
    g = unary_union([g.buffer(w / 2, cap_style=2, join_style=1) for _, g, w in EKSEN] + [Point(p).buffer(w / 2) for _, g, w in EKSEN for p in (g.coords[0], g.coords[-1])]); return g.buffer(3).buffer(-3).intersection(DUNYA.buffer(pay))
def tuneller():
    """Yolların dünya kenarını kestiği yerler: (x, y, dışa bakan açı, yol genişliği)"""
    r = []
    for _, g, w in EKSEN:
        k = g.intersection(DUNYA.exterior); s_ = DUNYA
        for p in getattr(k, "geoms", [k]):
            if p.is_empty or p.geom_type != "Point": continue
            s = g.project(p); a, b = g.interpolate(max(0, s - 3)), g.interpolate(min(g.length, s + 3)); a, b = (b, a) if DUNYA.contains(b) else (a, b); r.append((p.x, p.y, math.degrees(math.atan2(b.y - a.y, b.x - a.x)), w))
    return r
if __name__ == "__main__":
    json.dump([[round(v, 3) for v in t] for t in tuneller()], open(D + "/cevre_tunel.json", "w"))   # bolge_cevre.py okur (Blender'da shapely yok)
    for t in tuneller(): print([round(v, 1) for v in t], "oyunda", round(t[0] - DX), round(t[1] - DY))
