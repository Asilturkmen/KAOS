"""Bilgisayar / Yazılım Mühendisliği binasının iç planı. Saf Python: hem kampüs betiği (Blender) hem iç mekân betiği okur.

Eksen: binanın kendi ekseni (bolge_muhendislik.cmpe içindeki yerel), x doğuya, y kuzeye yakın, metre. Dünyaya: YER = (x, y, açı).
Dış duvarlar, pencereler, kuleler gerçeğe göre; oda bölünmesi bilinmiyor, pencere aralıklarına ve orta koridorlara göre kuruldu.
Laboratuvar adları bölüm kataloğundan (2 genel, 3 multimedya, 2 mantık tasarımı, 1 iMac, 1 devre).
"""
YER = (-69.1, 61.5, 21.4)
KOT = [(.32, 3.08), (3.62, 6.72), (7.37, 10.62)]   # kat: (döşeme, tavan)


def dik(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


_kule_gd, _kule_kb = dik(37.35, -1.35, 43.95, 4.75), dik(-1.35, 38.55, 4.65, 43.95)
_ortak = [_kule_gd, dik(37.35, 4.7, 39.7, 12.45), _kule_kb, dik(4.6, 38.6, 10.35, 41.0), dik(30.3, 12.3, 32.75, 19.9), dik(30.3, 12.4, 60.4, 15.5), dik(10.3, 30.7, 24.0, 33.0), dik(11.8, 32.9, 15.0, 61.0)]
_ust = _ortak + [dik(10.3, 9.8, 12.7, 41.0), dik(10.3, 9.8, 39.7, 12.45 - .25), [(12.6, 12.1), (16.1, 12.1), (12.6, 17.95)], dik(30.3, 9.8, 39.7, 12.5),
                 [(23.9, 33.0), (23.9, 25.7), (25.85, 22.1), (30.3, 19.8), (32.7, 19.8), (32.7, 28.25), (43.95, 28.25), (43.95, 35.75), (35.4, 44.3), (27.15, 44.3), (27.15, 33.0)]]
KORIDOR = [
    _ortak + [dik(10.3, 24.3, 12.7, 41.0), [(23.9, 33.0), (23.9, 25.7), (25.85, 22.1), (30.3, 19.8), (32.7, 19.8), (32.7, 28.3), (42.8, 28.3), (42.8, 33.0), (41.2, 33.0), (32.6, 41.6), (32.6, 43.1), (26.8, 43.1), (26.8, 33.0)]],
    _ust, _ust]

# merdiven: başlangıç kenarının sol köşesi, çıkış yönü (birim), sağ yönü (birim), boy; en 3.4 (iki kol 1.6 + ara .2)
MERDIVEN = [((27.6, 35.4), (0, 1), (1, 0), 5.2), ((41.0, 3.6), (0, -1), (-1, 0), 4.8), ((3.5, 38.75), (-1, 0), (0, 1), 4.75)]
MER_EN = 3.4


def bosluk(m):
    (x, y), d, r, L = m; a = [(x, y), (x + r[0] * MER_EN, y + r[1] * MER_EN), (x + r[0] * MER_EN + d[0] * L, y + r[1] * MER_EN + d[1] * L), (x + d[0] * L, y + d[1] * L)]
    s = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(a, a[1:] + a[:1])); return a if s > 0 else a[::-1]


_kose = [(.25, .25), (7.55, .25), (7.55, 1.2), (10.65, 1.2), (10.65, 9.6), (10.1, 9.6), (10.1, 12.2), (1.2, 12.2), (1.2, 7.55), (.25, 7.55)]
_O = lambda kod, ad, tip, kat, poly, on, *kapi, **ek: dict(kod=kod, ad=ad, tip=tip, kat=kat, poly=poly, on=on, kapi=list(kapi), **ek)
# on: tahtanın / masanın baktığı duvar (x-, x+, y-, y+). kapi: (x, y, duvar yönü, genişlik)
ODA = [
    # ------------------------------------------------ zemin kat
    _O("Z01", "Genel Bilgisayar Lab. 1", "pclab", 0, dik(.75, 44.55, 11.6, 52.75), "y-", (11.7, 46.2, "y", 1.0)),
    _O("Z02", "Genel Bilgisayar Lab. 2", "pclab", 0, dik(.75, 52.95, 11.6, 61.0), "y+", (11.7, 59.2, "y", 1.0)),
    _O("Z03", "Amfi", "amfi", 0, dik(15.2, 44.55, 26.05, 61.0), "y-", (15.1, 46.0, "y", 1.6)),
    _O("Z04", "Mantık Tasarım Lab. 1", "mantik", 0, dik(44.55, .75, 52.45, 12.2), "x-", (45.7, 12.3, "x", 1.0)),
    _O("Z05", "Mantık Tasarım Lab. 2", "mantik", 0, dik(52.65, .75, 60.4, 12.2), "x-", (53.8, 12.3, "x", 1.0)),
    _O("Z06", "Devre ve Elektronik Lab.", "devre", 0, dik(44.55, 15.7, 52.45, 27.15), "x-", (45.7, 15.6, "x", 1.0)),
    _O("Z07", "Derslik Z07", "derslik", 0, dik(52.65, 15.7, 60.4, 27.15), "x-", (53.8, 15.6, "x", 1.0)),
    _O("Z08", "Öğrenci Çalışma Alanı", "etut", 0, dik(19.8, 4.8, 31.9, 12.2), "x-", (31.1, 12.3, "x", 1.0)),
    _O("Z09", "Yazılım Kulübü", "kulup", 0, dik(32.1, 4.8, 37.15, 12.2), "y-", (34.6, 12.3, "x", 1.0)),
    _O("Z10", "Fotokopi", "fotokopi", 0, dik(39.9, 4.95, 43.95, 12.2), "y-", (41.9, 12.3, "x", 1.0)),
    _O("Z11", "WC", "wc", 0, dik(32.9, 15.7, 38.3, 28.1), "y+", (35.6, 15.6, "x", 1.0)),
    _O("Z12", "Sunucu Odası", "sunucu", 0, dik(38.5, 15.7, 43.95, 28.1), "y+", (41.2, 15.6, "x", 1.0)),
    _O("Z13", "Etüt Odası", "etut", 0, dik(4.8, 24.3, 10.1, 33.0), "y-", (10.2, 27.0, "y", 1.0)),
    _O("Z14", "Öğrenci Danışmanlığı", "ofis", 0, dik(4.8, 33.2, 10.1, 38.4), "y+", (10.2, 35.8, "y", 1.0)),
    _O("Z15", "WC", "wc", 0, dik(15.2, 33.2, 20.8, 44.0), "y+", (18.0, 33.1, "x", 1.0)),
    _O("Z16", "Toplantı Odası", "toplanti", 0, dik(21.0, 33.2, 26.6, 44.0), "y+", (22.6, 33.1, "x", 1.0)),
    _O("Z17", "Kantin", "kantin", 0, [(4.8, 7.5), (7.5, 7.5), (7.5, 4.8), (12.7, 4.8), (12.7, 18.0), (4.8, 18.0)], "y+"),
    _O("Z18", "Temizlik", "depo", 0, dik(5.0, 41.2, 10.1, 44.0), "x-", (7.6, 41.1, "x", .95)),
    # ------------------------------------------------ birinci kat
    _O("101", "Multimedya Lab. 1", "pclab", 1, dik(.5, 44.55, 11.6, 52.75), "y-", (11.7, 46.2, "y", 1.0)),
    _O("102", "Multimedya Lab. 2", "pclab", 1, dik(.5, 52.95, 11.6, 61.0), "y+", (11.7, 59.2, "y", 1.0)),
    _O("103", "Multimedya Lab. 3", "pclab", 1, dik(15.2, 44.55, 26.3, 52.75), "y-", (15.1, 46.2, "y", 1.0)),
    _O("104", "iMac Lab.", "maclab", 1, dik(15.2, 52.95, 26.3, 61.0), "y+", (15.1, 59.2, "y", 1.0)),
    _O("105", "Derslik 105", "derslik", 1, dik(44.55, .5, 52.45, 12.2), "x-", (45.7, 12.3, "x", 1.0)),
    _O("106", "Derslik 106", "derslik", 1, dik(52.65, .5, 60.4, 12.2), "x-", (53.8, 12.3, "x", 1.0)),
    _O("107", "Derslik 107", "derslik", 1, dik(44.55, 15.7, 52.45, 27.4), "x-", (45.7, 15.6, "x", 1.0)),
    _O("108", "Derslik 108", "derslik", 1, dik(52.65, 15.7, 60.4, 27.4), "x-", (53.8, 15.6, "x", 1.0)),
    _O("109", "Seminer Odası", "seminer", 1, _kose, "x-", (10.2, 11.2, "y", 1.0)),
    _O("110", "Derslik 110", "derslik", 1, dik(10.85, 1.2, 18.0, 9.6), "x+", (16.8, 9.7, "x", 1.0)),
    _O("111", "Kitaplık ve Etüt Salonu", "kitaplik", 1, dik(18.2, 1.2, 29.5, 9.6), "x-", (23.8, 9.7, "x", 1.6)),
    _O("112", "Araştırma Görevlileri", "acikofis", 1, dik(29.7, 1.2, 37.15, 9.6), "x-", (34.0, 9.7, "x", 1.0)),
    _O("113", "Derslik 113", "derslik", 1, dik(1.2, 12.4, 10.1, 18.0), "y+", (10.2, 16.8, "y", 1.0)),
    _O("114", "Yapay Zekâ Lab.", "yapayzeka", 1, dik(1.2, 18.2, 10.1, 29.5), "y-", (10.2, 20.0, "y", 1.0)),
    _O("115", "Araştırma Görevlileri", "acikofis", 1, dik(1.2, 29.7, 10.1, 38.4), "y+", (10.2, 34.0, "y", 1.0)),
    _O("116", "WC", "wc", 1, dik(32.9, 15.7, 38.3, 28.05), "y+", (35.6, 15.6, "x", 1.0)),
    _O("117", "Depo", "depo", 1, dik(38.5, 15.7, 43.95, 28.05), "y+", (41.2, 15.6, "x", 1.0)),
    _O("118", "WC", "wc", 1, dik(15.2, 33.2, 20.8, 44.0), "y+", (18.0, 33.1, "x", 1.0)),
    _O("119", "Proje Odası", "toplanti", 1, dik(21.0, 33.2, 26.6, 44.0), "y+", (22.6, 33.1, "x", 1.0)),
    _O("120", "Arşiv", "depo", 1, dik(39.9, 4.95, 43.95, 12.2), "y-", (41.9, 12.3, "x", 1.0)),
    _O("121", "Temizlik", "depo", 1, dik(5.0, 41.2, 10.1, 44.0), "x-", (7.6, 41.1, "x", .95)),
    # ------------------------------------------------ ikinci kat
    _O("201", "Bitirme Projesi Lab.", "proje", 2, dik(.5, 44.55, 11.6, 52.75), "y-", (11.7, 46.2, "y", 1.0)),
    _O("202", "Lisansüstü Ar-Ge Lab.", "yapayzeka", 2, dik(.5, 52.95, 11.6, 61.0), "y+", (11.7, 59.2, "y", 1.0)),
    _O("203", "Derslik 203", "derslik", 2, dik(15.2, 44.55, 26.3, 52.75), "y-", (15.1, 46.2, "y", 1.0)),
    _O("204", "Derslik 204", "derslik", 2, dik(15.2, 52.95, 26.3, 61.0), "y+", (15.1, 59.2, "y", 1.0)),
    _O("205", "Öğretim Üyeleri", "acikofis", 2, dik(44.55, .5, 52.45, 12.2), "x-", (45.7, 12.3, "x", 1.0)),
    _O("206", "Öğretim Üyeleri", "acikofis", 2, dik(52.65, .5, 60.4, 12.2), "x-", (53.8, 12.3, "x", 1.0)),
    _O("207", "Öğretim Üyeleri", "acikofis", 2, dik(44.55, 15.7, 52.45, 27.4), "x-", (45.7, 15.6, "x", 1.0)),
    _O("208", "Öğretim Üyeleri", "acikofis", 2, dik(52.65, 15.7, 60.4, 27.4), "x-", (53.8, 15.6, "x", 1.0)),
    _O("209", "Bölüm Başkanlığı", "baskan", 2, _kose, "x-", (10.2, 11.2, "y", 1.0)),
    _O("210", "Bölüm Sekreterliği", "ofis", 2, dik(10.85, 1.2, 18.0, 9.6), "y-", (14.4, 9.7, "x", 1.0)),
    _O("211", "Toplantı Salonu", "toplanti", 2, dik(18.2, 1.2, 29.5, 9.6), "x-", (23.8, 9.7, "x", 1.6)),
    _O("212", "Öğretim Üyesi", "ofis", 2, dik(29.7, 1.2, 37.15, 9.6), "y-", (34.0, 9.7, "x", 1.0)),
    _O("213", "Öğretim Üyesi", "ofis", 2, dik(1.2, 12.4, 10.1, 18.0), "x-", (10.2, 15.2, "y", 1.0)),
    _O("214", "Jüri Odası", "seminer", 2, dik(1.2, 18.2, 10.1, 29.5), "y-", (10.2, 20.0, "y", 1.0)),
    _O("215", "Öğretim Üyesi", "ofis", 2, dik(1.2, 29.7, 10.1, 38.4), "x-", (10.2, 34.0, "y", 1.0)),
    _O("216", "WC", "wc", 2, dik(32.9, 15.7, 38.3, 28.05), "y+", (35.6, 15.6, "x", 1.0)),
    _O("217", "Depo", "depo", 2, dik(38.5, 15.7, 43.95, 28.05), "y+", (41.2, 15.6, "x", 1.0)),
    _O("218", "WC", "wc", 2, dik(15.2, 33.2, 20.8, 44.0), "y+", (18.0, 33.1, "x", 1.0)),
    _O("219", "Akreditasyon Odası", "toplanti", 2, dik(21.0, 33.2, 26.6, 44.0), "y+", (22.6, 33.1, "x", 1.0)),
    _O("220", "Arşiv", "depo", 2, dik(39.9, 4.95, 43.95, 12.2), "y-", (41.9, 12.3, "x", 1.0)),
    _O("221", "Temizlik", "depo", 2, dik(5.0, 41.2, 10.1, 44.0), "x-", (7.6, 41.1, "x", .95)),
]
# dış kapılar: orta nokta (dış duvar yüzünde), dışarının yönü (derece), genişlik, yükseklik, tür, açıldığı yer
import math as _m
_k = _m.sqrt(.5)
DIS_KAPI = [
    dict(ad="Ana", c=(37.1 + 1.1 * _k, 37.5 + 1.1 * _k), yon=45, en=2.1, boy=2.3, tip="ahsapcam", kot=.32, bosluk=4.2, bosluk_boy=2.75),   # öne çıkan ahşap camlı rüzgârlık, delik arkadaki duvarda
    dict(ad="Avlu", c=(24.6, 23.7), yon=208, en=1.8, boy=2.4, tip="cam", kot=.32),
    dict(ad="Yan", c=(60.96, 14.9), yon=0, en=1.0, boy=2.3, tip="ahsapcam", kot=.32),
    dict(ad="Guney", c=(27.5, 4.5), yon=270, en=2.6, boy=2.43, tip="cam", kot=.32),
    dict(ad="Bati", c=(4.5, 31.0), yon=180, en=2.6, boy=2.43, tip="cam", kot=.32),
    dict(ad="Kantin", c=(5.85, 7.2), yon=270, en=1.9, boy=2.33, tip="cam", kot=.32),
    dict(ad="KantinArka", c=(13.0, 9.0), yon=0, en=1.6, boy=2.13, tip="ahsapcam", kot=.32),
]


def bolgeler(kat):
    """Katta insanın durabildiği bütün çokgenler."""
    return KORIDOR[kat] + [o["poly"] for o in ODA if o["kat"] == kat]


if __name__ == "__main__":
    import sys
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from PIL import Image, ImageDraw
    O = 14; ims = []
    for k in range(3):
        im = Image.new("RGB", (int(66 * O), int(66 * O)), "white"); d = ImageDraw.Draw(im); T = lambda p: [((x + 3) * O, (63.5 - y) * O) for x, y in p]
        ko = unary_union([Polygon(p).buffer(.01) for p in KORIDOR[k]]); hep = [("koridor", ko)] + [(o["kod"], Polygon(o["poly"])) for o in ODA if o["kat"] == k]
        for i, (a, p) in enumerate(hep):
            if not p.is_valid: print("BOZUK", k, a)
            for b, q in hep[i + 1:]:
                if p.intersection(q).area > .02: print("CAKISMA", k, a, b, round(p.intersection(q).area, 2))
        for q in (ko.geoms if hasattr(ko, "geoms") else [ko]): d.polygon(T(q.exterior.coords), fill=(214, 226, 240)); [d.polygon(T(h.coords), fill="white") for h in q.interiors]
        print(k, "koridor parcasi", len(getattr(ko, "geoms", [ko])), "alan", round(ko.area), "oda", round(sum(q.area for _, q in hep[1:])))
        for m in MERDIVEN: d.polygon(T(bosluk(m)), fill=(240, 190, 120)); assert ko.buffer(.02).contains(Polygon(bosluk(m))), m
        for o in ODA:
            if o["kat"] != k: continue
            d.polygon(T(o["poly"]), fill=(250, 240, 214), outline=(90, 90, 90)); c = Polygon(o["poly"]).representative_point(); d.text(T([(c.x - 2, c.y)])[0], o["kod"] + " " + o["ad"][:18], fill=(40, 40, 40))
            for x, y, y_, en in o["kapi"]:
                p = [(x - en / 2, y), (x + en / 2, y)] if y_ == "x" else [(x, y - en / 2), (x, y + en / 2)]; d.line(T(p), fill=(210, 60, 40), width=5)
                if ko.distance(Polygon([(x - .1, y - .1), (x + .1, y - .1), (x + .1, y + .1), (x - .1, y + .1)])) > .06 or Polygon(o["poly"]).distance(Polygon([(x - .1, y - .1), (x + .1, y - .1), (x + .1, y + .1), (x - .1, y + .1)])) > .06: print("KAPI BOSTA", o["kod"])
        if k == 0:
            for q in DIS_KAPI: x, y = q["c"]; d.ellipse([(x + 3) * O - 5, (63.5 - y) * O - 5, (x + 3) * O + 5, (63.5 - y) * O + 5], fill=(30, 140, 60))
        ims.append(im)
    W = Image.new("RGB", (sum(i.width for i in ims[:2]), ims[0].height)); W.paste(ims[0], (0, 0)); W.paste(ims[1], (ims[0].width, 0)); W.save(sys.argv[1])
