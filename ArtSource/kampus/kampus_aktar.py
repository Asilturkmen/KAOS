"""kampus_zemin.py'nin yeni yol ve kaldırım alanlarını onu okuyan yerlere işler: kampus_peyzaj_ilk.npz (yol/kaldırım/toprak maskeleri) ve Salamis Yolu'nun kampüsle birleştiği yerler.
  python kampus_aktar.py <kampus_zemin.py'nin çıktı klasörü>/sekil.pkl"""
import json, os, pickle, sys
import numpy as np, shapely
from PIL import Image, ImageDraw
from shapely import wkt
from shapely.ops import unary_union
D = os.path.dirname(os.path.abspath(__file__)); d = pickle.load(open(sys.argv[1], "rb")); n = 2048
def parca(g): return [g] if g.geom_type == "Polygon" else [q for x in getattr(g, "geoms", []) for q in parca(x)]
def maske(g):
    im = Image.new("1", (n, n)); px = lambda c: [((x + 720) / 1360 * n, (820 - y) / 1680 * n) for x, y in c]
    for q in sorted(parca(g), key=lambda q: -q.area):
        m = Image.new("1", (n, n)); r = ImageDraw.Draw(m); r.polygon(px(q.exterior.coords), fill=1); [r.polygon(px(h.coords), fill=0) for h in q.interiors]; im.paste(1, (0, 0), m) if q.interiors else ImageDraw.Draw(im).polygon(px(q.exterior.coords), fill=1)
    return np.asarray(im)
yol = D + "/kampus_peyzaj_ilk.npz"; ilk = dict(np.load(yol)); yeni = dict(asfalt=maske(d["asfalt"]), parke=maske(unary_union([d["parke"], d["kald"], d["bordo"], d["tas"]])), zemin=maske(d["zemin"]))
for a, m in yeni.items(): e = np.unpackbits(ilk[a]).reshape(n, n).astype(bool); print(a, "eski", e.sum(), "yeni", m.sum(), "ortak", (e & m).sum())
if "--bak" not in sys.argv:
    for a, m in yeni.items(): ilk[a] = np.packbits(m)
    np.savez_compressed(yol, **ilk)
    y = D + "/../salamis/salamis_osm.json"; o = json.load(open(y, encoding="utf8")); k = shapely.box(*wkt.loads(o["asfalt"]).bounds); o["asfalt"] = wkt.dumps(d["asfalt"].intersection(k), rounding_precision=3); json.dump(o, open(y, "w", encoding="utf8"), ensure_ascii=False)
    y = D + "/../salamis/salamis_kampus.json"; o = json.load(open(y)); es = unary_union([wkt.loads(q).buffer(0) for q in o.values()]); k = shapely.box(*es.bounds); y_ = {a: d["parke" if a == "Parke" else "tas"].intersection(k) if a in ("Parke", "TasDoseme") else None for a in o}
    if "serit" in d: y_.update({a: d["serit"][a].intersection(k) for a in ("ParkeSari", "ParkeKirmizi")})
    y_["Parke"] = unary_union([y_["Parke"], d["kald"].intersection(k)]); json.dump({a: wkt.dumps(g.buffer(0), rounding_precision=2) if g is not None else o[a] for a, g in y_.items()}, open(y, "w"))
