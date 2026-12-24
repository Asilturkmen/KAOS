"""Meydandaki panonun ve oyun içi haritanın resmi: python kampus_harita_resmi.py <sekil.pkl> <çıktı.png>"""
import pickle, sys, json, os
from PIL import Image, ImageDraw, ImageFont
d = pickle.load(open(sys.argv[1], "rb")); B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kampus_binalar.json"), encoding="utf8")); W, H = 2048, 1116; s = 1.16
# kampüs kuzeybatı-güneydoğu uzanır; levhaya sığsın diye döndürülür
import math; a = math.radians(38); cx, cy = 10, 20; T = lambda c: [(W / 2 + ((x - cx) * math.cos(a) - (y - cy) * math.sin(a)) * s * -1 * -1, H / 2 - 95 - ((x - cx) * math.sin(a) + (y - cy) * math.cos(a)) * s) for x, y in c]
a = math.radians(56); im = Image.new("RGB", (W, H), (232, 238, 226))
def P(g, c):
    m = Image.new("L", im.size)
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.is_empty: continue
        if not p.interiors: ImageDraw.Draw(m).polygon(T(p.exterior.coords), fill=255); continue
        k = Image.new("L", im.size); q = ImageDraw.Draw(k); q.polygon(T(p.exterior.coords), fill=255); [q.polygon(T(h.coords), fill=0) for h in p.interiors]; m.paste(255, (0, 0), k)
    im.paste(c, (0, 0), m)
P(d["sinir"], (188, 214, 160)); P(d["parke"], (226, 216, 194)); P(d["kald"], (236, 230, 214)); P(d["asfalt"], (142, 148, 156)); [P(g, dict(Kum=(236, 214, 160), KortYesil=(84, 180, 160), KortToprak=(206, 122, 84), Pist=(200, 96, 84), SahaCim=(120, 184, 90), SentetikCim=(70, 150, 84)).get(k, (190, 180, 180))) for k, g in d["saha"].items()]; P(d["tas"], (244, 232, 200)); P(d["bina"], (40, 74, 140))
q = ImageDraw.Draw(im)
def f(n): return ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
AD = dict(CMPE="Bilgisayar Müh.", IENG="Endüstri Müh.", EENG="Elektrik-Elektronik", CIVIL="İnşaat Müh.", LAW="Hukuk", FARCH="Mimarlık", TOURISM="Turizm", CL="Merkezi Derslikler", LIBRARY="Kütüphane", MECH="Makine Müh.", RECTORS="Rektörlük", LMP="Spor Sarayı", FEDU="Eğitim", ACTIVITY="Aktivite Merkezi", COMM="İletişim", MOSQUE="Cami", FAS="Fen-Edebiyat", HEALTHCENTER="Sağlık Merkezi")
gor = set()
for b in B:
    if b["kod"] in AD and b["kod"] not in gor: gor.add(b["kod"]); x = sum(p[0] for p in b["dis"]) / len(b["dis"]); y = sum(p[1] for p in b["dis"]) / len(b["dis"]); q.text(T([(x, y)])[0], AD[b["kod"]], fill="white", font=f(17), anchor="mm", stroke_width=3, stroke_fill=(20, 40, 90))
x, y = T([(236.67, -310.63)])[0]; q.ellipse([x - 11, y - 11, x + 11, y + 11], fill=(214, 40, 40), outline="white", width=3); q.text((x, y + 24), "BURADASINIZ · CL Meydanı", fill=(190, 20, 20), font=f(20), anchor="mm", stroke_width=3, stroke_fill="white"); x, y = T([(-376, -46)])[0]; q.text((x, y), "Stadyum", fill="white", font=f(17), anchor="mm", stroke_width=3, stroke_fill=(20, 40, 90))
q.rectangle([0, 0, W, 64], fill=(24, 50, 110)); q.text((24, 32), "DOĞU AKDENİZ ÜNİVERSİTESİ · Kuzey Kampüs", fill="white", font=f(34), anchor="lm"); q.text((W - 16, H - 14), "Harita verisi © OpenStreetMap contributors", fill=(70, 80, 90), font=f(15), anchor="rb"); im.save(sys.argv[2]); print(im.size)
