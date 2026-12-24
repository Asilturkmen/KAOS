"""Bilgisayar Mühendisliği binasının iç planı (saf Python; kampüs kabuğu, iç mekân betiği ve denetim aynı dosyayı okur).

Eksen: binanın kendi ekseni (bolge_muhendislik.cmpe içindeki yerel): x doğu, y kuzey, metre. YER = (x, y, açı) kampüs ekseninde.
Kaynaklar: pencereler ve gövde kabuktan (uydu, Street View); oda numaraları cmpe.emu.edu.tr personel, laboratuvar ve ders sayfalarından;
hol, rüzgârlık, ana merdiven, kantin ve derslik dokusu aynı gövdenin eşi olan Elektrik-Elektronik binasının kendi sayfasındaki fotoğraflardan.
Oda bölünmesi pencere aralıklarına göre: dar pencere çiftlerinin arası ofis duvarı. Halka güneydoğudan saat yönünde numaralanınca personelin
oda numaraları (102-125, 205-228) ofislere, derslik ve laboratuvarlar (126, 128, 137, 230, 236, 238, 239) kanatlara düşüyor.

  python cmpe_plan.py cikti.png   -> çakışma denetimi, plan resmi ve cmpe_koridor.json (koridorların dış çizgisi)
"""
import json, math, os
D = os.path.dirname(os.path.abspath(__file__))
YER = (-69.1, 61.5, 21.4)
KOT = (.32, 3.62, 7.37); TAVAN = (2.76, 3.1, 3.25)          # döşeme kotları ve net yükseklikler
def dik(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

# ---------------------------------------------------------------- ana merdiven: avlunun 7 m'lik pahlı köşesinde. Dayanak: uyduda çatıdaki merdiven evi tam üstünde;
# eş binanın fotoğraflarında sahanlık yaklaşık 7 m genişliğinde, arkasında ızgara pencere, yanında kantin
M0 = (14.8, 15.5); U = (-.8575, -.5145); S_ = (.5145, -.8575)   # M0'dan içeri doğru u; s: güneydoğuya
MU0, MU1, MU2, MS, MO = .33, 1.9, 4.8, 3.05, 1.12            # sahanlık başı, sonu, basamakların bittiği yer, yarı en, orta kolun yarı eni
def mer(u, s): return (M0[0] + U[0] * u + S_[0] * s, M0[1] + U[1] * u + S_[1] * s)

FUAYE = [(23.9, 37.4), (23.9, 25.7), (25.85, 22.1), (30.3, 19.8), (37.4, 19.8), (37.4, 28.3), (27.2, 37.4)]
SEKIZ = [(27.3, 37.51), (27.3, 44.3), (35.4, 44.3), (43.95, 35.75), (43.95, 28.4), (37.51, 28.4)]   # girişin üstündeki sekizgen salon
HOL = [(23.9, 33.2), (23.9, 25.7), (25.85, 22.1), (30.3, 19.8), (32.9, 19.8), (32.9, 28.25), (42.8, 28.25), (42.8, 33.0), (41.2, 33.0), (32.6, 41.6), (32.6, 43.1), (26.9, 43.1), (26.9, 33.2)]
SAHIN = [(7.55, 7.55), (18.9, 7.55), (18.9, 12.2), (16.42, 12.2), (12.72, 18.35), (7.55, 18.35)]     # üst katlarda merdiven önü, koridora açık
_ust = [dik(5.8, 5.8, 7.6, 43.9), dik(4.55, 40.1, 5.9, 42.4), dik(5.8, 5.8, 43.9, 7.6), dik(39.5, 4.65, 41.8, 5.9), dik(5.8, 35.4, 27.2, 37.4), dik(35.4, 5.8, 37.4, 28.3), dik(11.8, 35.4, 15.0, 61.0), dik(35.4, 12.35, 60.4, 15.55), FUAYE, SAHIN]
KORIDOR = [[dik(12.9, 30.75, 24.0, 33.2), dik(4.8, 29.95, 13.1, 33.2), dik(11.8, 33.1, 15.0, 61.0), dik(4.55, 40.1, 11.9, 42.4), dik(30.3, 12.4, 60.4, 15.5), dik(30.3, 12.3, 32.9, 19.9), dik(19.8, 4.8, 33.0, 12.2), dik(30.3, 12.0, 33.0, 12.6), dik(39.5, 4.65, 41.8, 12.5), HOL], _ust, _ust]
KANTIN = [(4.8, 7.5), (7.5, 7.5), (7.5, 4.8), (12.7, 4.8), (12.7, 10.5), (16.184, 12.59), (12.82, 18.2), (4.8, 18.2)]   # zeminde ayrı kütle: kantin ve ana merdivenin ayağı
KULE = dict(GD=dict(yer=(40.65, 4.75), don=180), KB=dict(yer=(4.65, 41.25), don=90))   # kutu merdivenler: 4,1 m en, 6,0 m boy

ODA = []
def oda(kod, ad, en, tip, kat, poly, kapi, **ek):
    """kapi: (x, y, duvarın yönü 'x' ya da 'y', genişlik) duvar kalınlığının ortasında."""
    ODA.append(dict(kod=kod, ad=ad, en=en, tip=tip, kat=kat, poly=poly, kapi=kapi, **ek))

# ---------------------------------------------------------------- üst katlar: halka ofisleri
GX = [35.3, 32.42, 29.55, 26.67, 23.8, 20.92, 18.05, 15.17, 12.3]; BY = [12.35, 15.25, 18.15, 21.05, 23.95, 26.85, 29.75, 32.65, 35.55]
OGR = ("Öğretim Üyesi", "Faculty Member"); ARS = ("Araştırma Görevlileri", "Research Assistants")
for k in (1, 2):
    n = k * 100
    for i in range(8):
        a, b = GX[i + 1] + .06, GX[i] - .06; ad = ARS if (k, i) in ((1, 1), (1, 3), (1, 6)) else OGR
        oda(str(n + 1 + i), *ad, "ofis", k, dik(a, 1.2, b, 5.6), ((a + b) / 2 + (.75 if i % 2 else -.75), 5.7, "x", .94), modul=("OFIS_A", "OFIS_B")[i % 2], c=((a + b) / 2, 5.6, 180))
    oda(str(n + 9), *OGR, "ofis9", k, dik(7.8, 1.2, 12.2, 5.6), (11.3, 5.7, "x", .94))
    oda(str(n + 10), *(("Kurul Odası", "Board Room") if k == 2 else OGR), "kurul" if k == 2 else "kose", k, [(.25, .25), (7.6, .25), (7.6, 5.6), (5.6, 5.6), (5.6, 7.6), (.25, 7.6)], (5.7, 6.7, "y", .94))
    oda(str(n + 11), *(("Bölüm Başkan Yardımcısı", "Vice Chair") if k == 1 else OGR), "ofis11", k, dik(1.2, 7.8, 5.6, 12.2), (5.7, 11.3, "y", .94))
    oda(str(n + 12), "Toplantı Odası", "Meeting Room", "toplanti", k, dik(19.1, 7.8, 27.3, 12.2), (26.4, 7.7, "x", .94))
    for i in range(8):
        a, b = BY[i] + .06, BY[i + 1] - .06; oda(str(n + 13 + i), *(("Bölüm Başkanlığı", "Department Chair") if (k, i) == (1, 0) else ("Bölüm Sekreterliği", "Department Secretary") if (k, i) == (2, 1) else ARS if (k, i) in ((1, 4), (1, 6), (2, 2)) else OGR), "ofis", k, dik(1.2, a, 5.6, b), (5.7, (a + b) / 2 + (.75 if i % 2 == 0 else -.75), "y", .94), modul=("OFIS_A", "OFIS_B")[i % 2], c=(5.6, (a + b) / 2, 90))
    for i in range(4):
        y = 19.95 + 3 * i; oda(str(n + 21 + i), *(ARS if (k, i) in ((1, 1), (1, 2), (2, 3)) else OGR), "ofis", k, dik(7.8, y - 1.43, 12.5, y + 1.43), (7.7, y + .8, "y", .94), modul="OFIS_C", c=(7.8, y, -90))
    oda(str(n + 25), *ARS, "acikofis", k, dik(14.2, 30.75, 23.6, 35.2), (15.2, 35.3, "x", .94))
    oda("WCE" + str(k), "WC Erkek", "Men", "wc", k, dik(15.2, 37.6, 18.1, 44.1), (16.65, 37.5, "x", .94)); oda("WCK" + str(k), "WC Kadın", "Women", "wc", k, dik(18.3, 37.6, 21.2, 44.1), (19.75, 37.5, "x", .94))
    oda("138" if k == 1 else "S1", *(("Bilgisayar Laboratuvarı", "Computer Laboratory") if k == 1 else ("Seminer Salonu", "Seminar Hall")), "buyuklab" if k == 1 else "seminer", k, SEKIZ, (32.36, 32.92, 138.26, 1.6))
    oda("K1" if k == 1 else "226", *(("Okuma Salonu", "Reading Room") if k == 1 else ARS), "okuma" if k == 1 else "acikofis2", k, dik(21.4, 37.6, 26.95, 44.1), (22.4, 37.5, "x", .94))
    oda("130" if k == 1 else "228", *ARS, "acikofis3", k, dik(30.5, 12.6, 35.2, 19.6), (35.3, 17.6, "y", .94))
    oda("134" if k == 1 else "234", "Teknik Ofis", "Technical Office", "teknik", k, dik(37.6, 21.4, 44.05, 28.1), (37.5, 22.6, "y", .94))
# ---------------------------------------------------------------- kanatlar: 4 pencereli büyük odalar. KB, KD: kuzey kanadının batı ve doğu yanı; DG, DK: doğu kanadının güney ve kuzey yanı
def kanat_odasi(yer, i, k):
    e = (.75, 26.05) if k == 0 else (.45, 26.35); f = (.75, 27.15) if k == 0 else (.45, 27.45); y = (44.7, 52.75) if i == 0 else (52.95, 61.0); x = (44.69, 52.47) if i == 0 else (52.63, 60.41)
    if yer == "KB": return dik(e[0], y[0], 11.6, y[1]), (11.7, (46.0, 59.7)[i], "y", 1.6)
    if yer == "KD": return dik(15.2, y[0], e[1], y[1]), (15.1, (46.0, 59.7)[i], "y", 1.6)
    if yer == "DG": return dik(x[0], f[0], x[1], 12.2), ((46.05, 59.05)[i], 12.3, "x", 1.6)
    return dik(x[0], 15.75, x[1], f[1]), ((46.05, 59.05)[i], 15.65, "x", 1.6)
for kod, ad, en, tip, k, yer, i in (
        ("LAB 1", "Bilgisayar Laboratuvarı 1", "Computer Laboratory 1", "pclab", 0, "KB", 0), ("LAB 2", "Bilgisayar Laboratuvarı 2", "Computer Laboratory 2", "pclab", 0, "KB", 1),
        ("E LAB", "Elektrik ve Elektronik Lab.", "Electric & Electronics Lab.", "elektronik", 0, "DG", 0), ("LAB 3", "Bilgisayar Laboratuvarı 3", "Computer Laboratory 3", "pclab", 0, "DG", 1),
        ("LAB 4", "Bilgisayar Laboratuvarı 4", "Computer Laboratory 4", "pclab", 0, "DK", 0), ("PROJE", "Lisans Proje Laboratuvarı", "Undergraduate Project Lab.", "proje", 0, "DK", 1),
        ("126", "Derslik", "Classroom", "derslik", 1, "KB", 0), ("127", "Derslik", "Classroom", "derslik", 1, "KB", 1), ("128", "Derslik", "Classroom", "derslik", 1, "KD", 0), ("129", "Derslik", "Classroom", "derslik", 1, "KD", 1),
        ("131", "Mobil Uygulama Lab. (Android)", "Mobile Application Lab.", "pclab", 1, "DG", 0), ("132", "Mobil Uygulama Lab. (iOS)", "Mobile Application Lab.", "imac", 1, "DG", 1), ("136", "Derslik", "Classroom", "derslik", 1, "DK", 0), ("137", "Bilgisayar Laboratuvarı 5", "Computer Laboratory 5", "pclab", 1, "DK", 1),
        ("229", "Lisansüstü Araştırma Lab.", "M.Sc./Ph.D. Research Lab.", "proje", 2, "KB", 0), ("230", "Mantık Tasarım Laboratuvarı", "Logic Design Laboratory", "mantik", 2, "KB", 1), ("231", "Mantık ve Elektronik Lab.", "Logic & Electronics Lab.", "mantik", 2, "KD", 0), ("232", "Derslik", "Classroom", "derslik", 2, "KD", 1),
        ("236", "Yapay Zeka ArGe Laboratuvarı", "Artificial Intelligence R&D Laboratory", "yapayzeka", 2, "DG", 0), ("237", "Derslik", "Classroom", "derslik", 2, "DG", 1), ("238", "Bilgisayar Laboratuvarı", "Computer Laboratory", "pclab", 2, "DK", 0), ("239", "Bilgisayar Laboratuvarı", "Computer Laboratory", "pclab", 2, "DK", 1)):
    P, kp = kanat_odasi(yer, i, k); oda(kod, ad, en, tip, k, P, kp, kanat=yer, sira=i)
# ---------------------------------------------------------------- zemin kat
oda("AMFİ", "Amfi", "Amphitheatre", "amfi", 0, dik(15.2, 44.7, 26.05, 61.0), (15.1, 46.4, "y", 1.6))
oda("KULÜP", "Öğrenci Kulüpleri", "Student Clubs", "kulup", 0, dik(4.8, 24.3, 12.7, 29.75), (11.6, 29.85, "x", .94))
oda("ÖĞRENCİ", "Öğrenci İşleri", "Student Affairs", "ogrenciisleri", 0, dik(4.8, 33.4, 11.6, 39.9), (10.6, 33.3, "x", .94))
oda("WCE0", "WC Erkek", "Men", "wc", 0, dik(15.2, 33.4, 18.1, 39.9), (16.65, 33.3, "x", .94)); oda("WCK0", "WC Kadın", "Women", "wc", 0, dik(18.3, 33.4, 21.2, 39.9), (19.75, 33.3, "x", .94))
oda("FOTOKOPİ", "Fotokopi ve Kırtasiye", "Copy Centre", "fotokopi", 0, dik(21.4, 33.4, 26.7, 39.9), (22.6, 33.3, "x", .94))
oda("OFİS", "Teknik Destek", "Technical Support", "teknik0", 0, dik(33.2, 4.8, 39.3, 12.2), (33.1, 11.0, "y", .94))
# kilitli kapılar: (x, y, duvar yönü, koridora bakan yön, yazı, kat)
KILITLI = [(x, y, d, yn, ad, k) for k in (1, 2) for x, y, d, yn, ad in ((31.4, 7.7, "x", -90, "ARŞİV"), (9.2, 35.3, "x", 90, "DEPO"), (10.2, 37.5, "x", -90, "TEMİZLİK"), (37.5, 18.6, "y", 180, "SUNUCU ODASI" if k == 2 else "DEPO"), (38.4, 7.7, "x", -90, "ELEKTRİK"))] + \
          [(33.0, 24.0, "y", 180, "TEKNİK ODA", 0), (37.5, 15.6, "x", -90, "SUNUCU ODASI", 0), (43.0, 12.3, "x", 90, "DEPO", 0), (41.9, 9.0, "y", 180, "DEPO", 0), (9.4, 42.5, "x", -90, "TEMİZLİK", 0)]
# dış kapılar: orta nokta (dış duvar yüzünde), dışarının yönü (derece), boşluk eni ve boyu; hepsi zemin katta
DIS = [dict(ad="Avlu", c=(24.6, 23.7), yon=208, en=1.9, boy=2.3), dict(ad="Yan", c=(60.96, 14.9), yon=0, en=1.0, boy=2.3), dict(ad="Guney", c=(27.5, 4.5), yon=270, en=1.9, boy=2.3), dict(ad="Bati", c=(4.5, 31.0), yon=180, en=1.9, boy=2.3),
       dict(ad="Kantin", c=(5.85, 7.2), yon=270, en=1.9, boy=2.3), dict(ad="GecitBati", c=(13.0, 9.0), yon=0, en=1.6, boy=2.3), dict(ad="GecitDogu", c=(19.5, 8.3), yon=180, en=1.6, boy=2.3)]
_k = math.sqrt(.5); _h = lambda s, o: (37.1 + _k * (o - s), 37.5 + _k * (o + s))
RUZGAR = dict(a=(41.3, 33.3), b=(32.9, 41.7), en=6.2, boy=2.75, poly=[_h(-2.85, -.45), _h(-2.85, 0), _h(-2.0, 1.0), _h(2.0, 1.0), _h(2.85, 0), _h(2.85, -.45)])   # girişteki ahşap rüzgârlık: bu hattın ortasında, dışarı 1,1 m çıkar


def bolgeler(kat, ruzgar=True):
    """Katta insanın durabildiği bütün çokgenler (kabuğun içeride kalan yüzleri bunlara göre atılır)."""
    kul = [dik(38.6, -1.35, 42.7, 4.75), dik(-1.35, 39.2, 4.65, 43.3)]; return KORIDOR[kat] + ([KANTIN] + [RUZGAR["poly"]] * ruzgar if kat == 0 else []) + kul + [o["poly"] for o in ODA if o["kat"] == kat]


if __name__ == "__main__":
    import sys
    from shapely.geometry import Polygon, Point
    from shapely.ops import unary_union, triangulate
    from shapely.geometry.polygon import orient
    constrained = lambda h: [q for t_ in triangulate(h) for g in [t_.intersection(h)] for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 1e-4]
    from PIL import Image, ImageDraw, ImageFont
    O = 15; ims = []; CIK = []; PARCA = []; hata = 0; yz = ImageFont.truetype("arial.ttf", 11); pen = json.load(open(os.path.join(D, "cmpe_pencere.json"))) if os.path.exists(os.path.join(D, "cmpe_pencere.json")) else []
    for k in range(3):
        im = Image.new("RGB", (int(65 * O), int(65 * O)), "white"); d = ImageDraw.Draw(im); T = lambda p: [((x + 2) * O, (62.5 - y) * O) for x, y in p]
        ko = unary_union([Polygon(p) for p in KORIDOR[k]]).buffer(0); assert ko.geom_type == "Polygon", (k, [g.area for g in ko.geoms]); R = lambda c: [list(map(lambda v: round(v, 4), p)) for p in c.simplify(.001).coords[:-1]]
        cw = lambda c: c if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:] + c[:1])) < 0 else c[::-1]; dis, ic = cw(R(ko.exterior)), [cw(R(h))[::-1] for h in ko.interiors]; CIK.append([dis] + ic)
        hep = [("koridor", ko)] + ([("kantin", Polygon(KANTIN))] if k == 0 else []) + [("kule", Polygon(dik(38.6, -1.35, 42.7, 4.65))), ("kule", Polygon(dik(-1.35, 39.2, 4.55, 43.3)))] + [(o["kod"], Polygon(o["poly"])) for o in ODA if o["kat"] == k]
        for i, (a, p) in enumerate(hep):
            for b, q in hep[i + 1:]:
                if p.intersection(q).area > .02: hata += 1; print("CAKISMA", k, a, b, round(p.intersection(q).area, 2))
        d.polygon(T(ko.exterior.coords), fill=(214, 226, 240)); [d.polygon(T(h.coords), fill="white") for h in ko.interiors]; [d.polygon(T(list(q.exterior.coords)), fill=(240, 190, 120)) for a, q in hep if a == "kule"]
        for o in ODA:
            if o["kat"] != k: continue
            q = Polygon(o["poly"]); d.polygon(T(o["poly"]), fill=(250, 244, 220), outline=(90, 90, 90)); c = q.representative_point(); d.text(T([(c.x - 1.2, c.y + .4)])[0], o["kod"], fill=(40, 40, 40), font=yz)
            if not o["kapi"]: continue
            x, y, y_, en = o["kapi"]; a = math.radians({"x": 0, "y": 90}.get(y_, y_)); p = [(x + b * math.cos(a) * en / 2, y + b * math.sin(a) * en / 2) for b in (-1, 1)]; d.line(T(p), fill=(210, 60, 40), width=4)
            kr = ko
            for t in p:
                if kr.distance(Point(t)) > .16 or q.distance(Point(t)) > .16: hata += 1; print("KAPI ACIKTA", k, o["kod"], round(kr.distance(Point(t)), 2), round(q.distance(Point(t)), 2))
        for w in pen:
            z = w["z"][0]; kk = 0 if z < 3.3 else 1 if z < 7.3 else 2
            if kk == k: d.line(T([w["a"], w["b"]]), fill=(30, 110, 220), width=4)
        for x, y, *_ , kk in KILITLI:
            if kk == k: q = T([(x, y)])[0]; d.ellipse([q[0] - 4, q[1] - 4, q[0] + 4, q[1] + 4], fill=(120, 120, 120)); hata += ko.distance(Point(x, y)) > .16
        s = [mer(u, v) for u, v in ((MU0, -MS), (MU0, MS), (MU2, MS), (MU2, -MS))]; d.line(T(s + s[:1]), fill=(150, 90, 30), width=2); ims.append(im); mk = Polygon(s); print("merdiven disari tasan", k, round(mk.difference(Polygon(KANTIN) if k == 0 else ko).area, 3))
        # döşeme ve tavan için dışbükey parçalar: 0,9 m'lik ızgara ile kesilmiş; üst katlarda ve tavanda merdiven boşluğu çıkarılır
        def kes(b, a=.9):
            r = []; x0, y0, x1, y1 = b.bounds
            for i in range(int((x1 - x0) / a) + 1):
                for j in range(int((y1 - y0) / a) + 1):
                    g = b.intersection(Polygon(dik(x0 + a * i, y0 + a * j, x0 + a * i + a, y0 + a * j + a)))
                    for h in getattr(g, "geoms", [g]):
                        if h.geom_type != "Polygon" or h.area < 1e-3: continue
                        p = [q for q in orient(h.simplify(.0005)).exterior.coords[:-1]]
                        if h.convex_hull.area - h.area < 1e-4: r.append([[round(v, 4) for v in q] for q in p]); continue
                        r += [[[round(v, 4) for v in q] for q in orient(t_).exterior.coords[:-1]] for t_ in constrained(h)]
            return r
        PARCA.append(dict(doseme=kes(ko if k == 0 else ko.difference(mk)), tavan=kes(ko if k != 1 else ko.difference(mk))))
        if k == 0: d.polygon(T(KANTIN), fill=(240, 220, 190)); d.line(T(s + s[:1]), fill=(150, 90, 30), width=2); PARCA.append(dict(doseme=kes(Polygon(KANTIN)), tavan=kes(Polygon(KANTIN).difference(mk))))
    PARCA.append(dict(doseme=kes(Polygon(SEKIZ)), tavan=kes(Polygon(SEKIZ))))
    json.dump(dict(cevre=CIK, parca=PARCA), open(os.path.join(D, "cmpe_koridor.json"), "w"), separators=(",", ":")); W = Image.new("RGB", (sum(i.width for i in ims), ims[0].height)); [W.paste(i, (n * i.width, 0)) for n, i in enumerate(ims)]; W.save(sys.argv[1]); print("hata", hata, "oda", len(ODA), [len(c) for c in CIK], [(len(q["doseme"]), len(q["tavan"])) for q in PARCA])
