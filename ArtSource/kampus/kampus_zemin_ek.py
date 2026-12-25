"""Kampüs zeminine sonradan eklenen elle çizilmiş ayrıntılar: kaldırım ortasındaki çim yatakları ve çim üstündeki patikalar. Ana zemin (Zemin.fbx) değişmez, bunlar 1 cm üstüne serilir.
  python kampus_zemin_ek.py <zemin_ek.npz>     sonra: blender -b --factory-startup -P kampus_zemin_fbx.py -- <zemin_ek.npz> <.../Kampus/Models/Zemin_Ek.fbx>
kampus_peyzaj.py aynı listeleri okur (çimi, otu ve ağaçları bunlara göre koyar), o yüzden burası değişince o da çalışmalı. Koordinat: kampüs metresi."""
import json, math, os, sys
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
_B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kampus_binalar.json"), encoding="utf8")); _B = _B if isinstance(_B, list) else _B.get("binalar", list(_B.values()))
def yer(kod, P, sira=0):
    """Binanın yerel eksenindeki noktaları (bolge_*.py'deki eksen ile aynı) kampüs metresine çevirir."""
    D = [b for b in _B if kod in (b["kod"], b["osm"])][sira]["dis"]; x, y = np.mean(D, 0); a = math.radians(max((round(math.dist(a, b), 2), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) for a, b in zip(D, D[1:]))[1] % 90); c, s = math.cos(a), math.sin(a)
    return [(x + u * c - v * s, y + u * s + v * c) for u, v in P]
serit_ = lambda a, b, en: LineString([a, b]).buffer(en, cap_style=1)
LB = (-304, 198.3)   # Longson güney avlusundaki yuvarlağın ortası
# çim yatağı (kaldırımı örter)
AVLU = Polygon([(-320.6, 212.4), (-302.6, 219.6), (-289.2, 183), (-305.5, 176), (-312.6, 192)]); PATIKA_B = unary_union([LineString([(-319.6, 211), (-290.4, 181.6)]).buffer(1.35, cap_style=2), Point(LB).buffer(7.3, 32)]).intersection(AVLU)
YATAK = [Polygon([(-163, -37.5), (-151.8, -11.5), (-148.4, -10.4), (-121.5, -21.8), (-123.5, -25.6), (-160.5, -40.5)]),   # EENG'nin kuzeyi
         serit_((-112, 224.6), (-95.5, 213.6), 1.6), serit_((-81.5, 203.2), (-67, 193.8), 1.6),   # Alfam Vista'nın önündeki palmiyeli şerit
         AVLU.difference(PATIKA_B), Point(LB).buffer(1.9, 16), Point(-332.6, 267.4).buffer(1.8, 16)]   # Longson avluları
GOBEK = [Point(-146.5, -4).buffer(2.6, 20)]   # mühendislik meydanındaki çiçekli göbek
PATIKA = [PATIKA_B.difference(Point(LB).buffer(1.9, 16))]
# Prime Living: kuzeyde duvar dibindeki çitle yol arası kaldırım, güneyde asfalt otopark
PATIKA += [Polygon(yer("PRIMELIVINGDORM", [(-60, 20.7), (-16.4, 20.7), (-16.4, 22.3), (-11, 22.3), (-11, 20.1), (19.3, 20.1), (19.3, 22.3), (24.6, 22.3), (24.6, 20.7), (69.8, 20.7), (69.8, 24.4), (64, 24.6), (56, 25.9), (48, 26.5), (40, 27.6), (32, 28.1), (24, 28.4), (16, 28.1), (8, 27.6), (0, 27.2), (-8, 27.6), (-16, 27.8), (-24, 27.6), (-32, 27.8), (-40, 28.4), (-48, 28.8), (-56, 28.4), (-60, 27.4)]))]
ASFALT = [Polygon(yer("PRIMELIVINGDORM", [(-19.4, -1.6), (-16.4, -1.6), (-16.4, -18.7), (2.2, -18.7), (2.2, .6), (7.5, .6), (7.5, -18.4), (24.8, -18.4), (24.8, -1), (28.4, -1), (28.4, -24.4), (60, -24.4), (60, -41.6), (56, -41.5), (48, -39.5), (40, -38.2), (32, -36), (24, -34.7), (16, -32.8), (8, -31.5), (0, -29.2), (-8, -27.3), (-16, -27.6), (-19.4, -30)]))]
# yatakların içinde kalan eski kaldırım kenarları: 9 cm'lik bordür çimden çıkmasın diye üstüne alçak bir toprak kabartı gelir
ESKI = [[(-319.42, 212.77), (-318.8, 211.8), (-314.28, 207.24), (-313.4, 206.79), (-311.0, 206.43), (-304.96, 206.52), (-303.34, 206.38), (-301.3, 205.78), (-299.72, 204.57), (-298.34, 202.72), (-297.88, 201.35), (-297.65, 199.62), (-297.76, 194.33), (-297.6, 192.95), (-296.89, 190.93), (-295.75, 189.11), (-291.54, 185.14), (-289.69, 184.05)],
        [(-318.39, 207.03), (-314.14, 202.72), (-311.27, 198.97), (-308.68, 195.95), (-303.8, 190.9), (-297.62, 184.67), (-296.24, 182.85), (-295.76, 181.58), (-296.0, 180.94), (-296.88, 180.1), (-298.7, 179.03)],
        [(-122.52, -21.47), (-161.33, -39.35)], [(-111.84, 222.69), (-110.25, 225.24)], [(-82.86, 203.83), (-81.39, 202.7), (-80.8, 202.01), (-80.58, 200.81)], [(-74.35, 196.78), (-73.69, 198.27), (-72.85, 199.38)]]
ESKI = ESKI[:3]   # ötekilerin altındaki kaldırım kalktı (kampus_zemin.py, onluk)
KES = PATIKA[1:] + ASFALT   # bu alanların içinde kalan eski kaldırım kenarları Zemin.fbx'ten kesilir (kampus_zemin_kes.py)
HEPSI = unary_union(YATAK + GOBEK)
parca_cizgi = lambda g: [q for q in getattr(g, "geoms", [g]) if q.geom_type == "LineString" and q.length > .3]
parca = lambda g: [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon"]

if __name__ == "__main__":
    M = {}
    def ucgen(ad, g, z):
        v, uv, f = M.setdefault(ad, ([], [], []))
        for p in parca(g):
            for t in shapely.constrained_delaunay_triangles(p.simplify(.02)).geoms:
                c = list(t.exterior.coords)[:3]
                if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) < 0: c = c[::-1]
                n = len(v); v += [(x, y, z) for x, y in c]; uv += c; f.append((n, n + 1, n + 2))
    def bordur(p, gen=.13, z=.12, boy=1.2):
        """Yatağın kenarı boyunca, içeri doğru duran beton bordür."""
        v, uv, f = M.setdefault("BordurBeton", ([], [], []))
        for h in [p.exterior, *p.interiors]:
            c = np.array(shapely.geometry.polygon.orient(Polygon(h), 1).exterior.coords); d = np.diff(c, axis=0); l = np.linalg.norm(d, axis=1); k = l > 1e-6; c = np.vstack([c[:-1][k], c[:1]]); d = np.diff(c, axis=0); l = np.linalg.norm(d, axis=1); d /= l[:, None]
            n = np.stack([-d[:, 1], d[:, 0]], 1); m = n + np.roll(n, 1, 0); m /= np.maximum((m * m).sum(1) / 2, .4)[:, None]; m = np.vstack([m, m[:1]]); ic = 1 if h is p.exterior else -1; b = c + m * gen * ic; s = np.r_[0, np.cumsum(l)] / boy
            for i in range(len(c) - 1):
                P = [(c[i], 0, 0), (c[i], z, .4), (b[i], z, .8), (b[i], 0, 1)]; Q = [(c[i + 1], 0, 0), (c[i + 1], z, .4), (b[i + 1], z, .8), (b[i + 1], 0, 1)]
                for j in range(3): w = [(P[j], s[i]), (Q[j], s[i + 1]), (Q[j + 1], s[i + 1]), (P[j + 1], s[i])][::ic]; k = len(v); v += [(*p_[0], p_[1]) for p_, _ in w]; uv += [(u, p_[2]) for p_, u in w]; f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    for p in YATAK + GOBEK: ucgen("Zemin", p, .03); [bordur(q) for q in parca(p)]
    for p in PATIKA: ucgen("Parke", p, .034)
    for p in ASFALT: ucgen("Asfalt", p, .034)
    yol_ = unary_union(PATIKA)
    for c in ESKI:
        for g in parca_cizgi(LineString(c).intersection(HEPSI).difference(yol_.buffer(.15))):
            c = np.array(g.segmentize(1.0).coords); d = np.diff(c, axis=0); d = np.vstack([d, d[-1:]]); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1); v, uv, f = M["Zemin"]
            for i in range(len(c) - 1):
                for a, za, b, zb in ((-.75, .02, -.16, .125), (-.16, .125, .16, .125), (.16, .125, .75, .02)):
                    k = len(v); q = [(*(c[i] + m[i] * b), zb), (*(c[i] + m[i] * a), za), (*(c[i + 1] + m[i + 1] * a), za), (*(c[i + 1] + m[i + 1] * b), zb)]; v += q; uv += [w[:2] for w in q]; f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    json.dump([[list(map(list, q.exterior.coords)) for q in parca(p.buffer(-.02))] for p in KES], open(os.path.splitext(sys.argv[1])[0] + "_kes.json", "w"))
    np.savez_compressed(sys.argv[1], **{f"{a}|{b}": np.array(M[a][i], np.float32 if i < 2 else np.int32) for a in M for i, b in enumerate("vuf")}); print({a: len(M[a][2]) for a in M})
