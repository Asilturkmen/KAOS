"""Minimap dokusunu ve bina adlarını üretir (tüm dünya, 2000 x 2000 m). Sonra salamis_yama.py --harita çalıştırılır.
Çalıştır: python ArtSource/minimap/harita.py sekil.pkl cikti_klasoru cevre.pkl
cevre.pkl: kampus_cevre.py'nin çizdiği dış yollar.
sekil.pkl: kampus_zemin.py'nin kaydettiği yol, kaldırım, bina çokgenleri (kampüs koordinatı, oyunda +303 / +120)."""
import sys, json, os, pickle
from PIL import Image, ImageDraw
from shapely.geometry import Polygon, box
from shapely import affinity
D = os.path.dirname(os.path.abspath(__file__)); sek, cik = sys.argv[1:3]; dis = pickle.load(open(sys.argv[3], "rb"))["asfalt"]; d = pickle.load(open(sek, "rb")); N, KAT = 4096, 2; W = N * KAT; O = W / 2000
CIM, KUR, YOL, YOLK, KALD, BINA, BINAK, DAG, DAG2 = (118, 156, 98), (130, 164, 106), (74, 80, 92), (54, 59, 70), (190, 184, 170), (240, 231, 212), (120, 104, 86), (112, 104, 88), (134, 126, 108)
im = Image.new("RGB", (W, W), CIM); dr = ImageDraw.Draw(im); pk = lambda p: ((p[0] + 303 + 1000) * O, (1000 - p[1] - 120) * O)
def parca(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for x in getattr(g, "geoms", []) for q in parca(x)]
def ciz(g, renk, kenar=None, kal=0):
    for p in parca(g.simplify(.12)):
        dr.polygon([pk(c) for c in p.exterior.coords], fill=renk)
        if kenar: dr.line([pk(c) for c in p.exterior.coords], fill=kenar, width=kal, joint="curve")
    return g
def delikli(g, renk):
    """Delikleri koruyan dolgu: maske üstünden boyar."""
    m = Image.new("1", (W, W)); q = ImageDraw.Draw(m)
    for p in sorted(parca(g.simplify(.12)), key=lambda p: -p.area):
        q.polygon([pk(c) for c in p.exterior.coords], fill=1)
        for h in p.interiors: q.polygon([pk(c) for c in h.coords], fill=0)
    im.paste(renk, (0, 0), m)
kut = d["sinir"]; delikli(kut, KUR); delikli(d["parke"], KALD); delikli(d["kald"], KALD); delikli(d["bordo"], (176, 112, 100)); delikli(d["tas"], (206, 198, 180)); d["asfalt"] = d["asfalt"].union(dis); delikli(d["asfalt"].buffer(.7), YOLK); delikli(d["asfalt"], YOL)
renk = {"kort": (96, 150, 176)}
def saha(v, ad=""):
    if hasattr(v, "geom_type"): delikli(v, (92, 172, 108) if "cim" in ad.lower() or "futbol" in ad.lower() or "saha" in ad.lower() else (206, 122, 92) if "toprak" in ad.lower() or "pist" in ad.lower() else (96, 150, 176))
    elif isinstance(v, dict): [saha(x, f"{ad} {k}") for k, x in v.items()]
    elif isinstance(v, (list, tuple)): [saha(x, ad) for x in v]
saha(d["saha"]); ciz(d["bina"].buffer(.9), BINAK); delikli(d["bina"], BINA)
import math   # kafe ve sınır dağları
dr.ellipse([W / 2 - 17 * O, W / 2 - 17 * O, W / 2 + 17 * O, W / 2 + 17 * O], fill=KALD); dr.rectangle([W / 2 - 9 * O, W / 2 - 8 * O, W / 2 + 9 * O, W / 2 + 8 * O], fill=(214, 150, 96), outline=BINAK, width=4)
dis = [(0, 0), (W, 0), (W, W), (0, W)]
for ic, r in ((62, DAG), (34, DAG2)):
    n = 220; pts = []
    for k in range(4 * n):
        t = k / n; s, u = int(t), t - int(t); dv = (ic + 11 * math.sin(k * .31) + 7 * math.sin(k * .73 + 1)) * O; a = u * W; pts.append([(a, dv), (W - dv, a), (W - a, W - dv), (dv, W - a)][s])
    m = Image.new("1", (W, W), 1); ImageDraw.Draw(m).polygon(pts, fill=0); im.paste(r, (0, 0), m)
im = im.resize((N, N), Image.LANCZOS); os.makedirs(cik, exist_ok=True); im.save(cik + "/Harita.png", optimize=True)
import re   # haritada yazacak adlar: araştırma notları atılır, büyük haritada önce gidilecek yerler yazılır
ONCE = ("Mühendisliği", "Fakültesi", "Rektörlük", "Kütüphane", "Kafeterya", "Stadyum", "Spor Sarayı", "Aktiviteler", "Derslik", "Mimarlık", "Sağlık", "Öğrenci", "Camii")
def temiz(ad):
    if re.search(r"yanı |yan bölüm|ucundaki", ad): return None
    if "bilinmiyor" in ad: return "Yurt" if ad.startswith("yurt") else None
    return re.sub(r"\s*\([^)]*\)", "", ad).replace("Koleji kapalı spor", "Koleji Spor").replace("salonu", "Salonu").replace(", tribün", "").replace(" yeni bina", "").replace(" ana bina", "").strip()
b = json.load(open(os.path.join(D, "../kampus/kampus_binalar.json"), encoding="utf8")); sat = []
for x in b:
    if not x.get("ad") or len(x["dis"]) < 4: continue
    ad = temiz(x["ad"])
    if not ad: continue
    p = Polygon(x["dis"]); c = p.representative_point(); sat.append((any(k in ad for k in ONCE), p.area, f'{ad}|{c.x + 303:.1f}|{c.y + 120:.1f}|{p.area:.0f}'))
open(cik + "/Yerler.txt", "w", encoding="utf8").write("\n".join(s for _, _, s in sorted(sat, reverse=True))); print(im.size, len(sat), os.path.getsize(cik + "/Harita.png") // 1024, "KB")
