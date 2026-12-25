"""BMW'lerin gezdiği yol ağı: kampus_osm.json'daki araç yollarından, bina, çit, direk ve park hâlindeki araçlara değmeyen
şeritlerle. KKTC'de trafik soldan akar. Yalnız numpy ve pillow ister.
    python -X utf8 ArtSource/bmw/yollar.py [önizleme.png]     Assets/KAOS/Features/Bmw/Data/Yollar.txt yazar
Satır: tekYon solSerit1 solSerit2 x z x z ...   (solSerit1: satırdaki sırayla giderken eksenden sola kaç metre, 2: ters yönde)"""
import json, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); K_ = os.path.join(D, "../kampus"); F = os.path.join(D, "../../Assets/KAOS/Features")
oku = lambda ad: json.load(open(os.path.join(K_, ad), encoding="utf8"))
O, B, IZ, ES = oku("kampus_osm.json"), oku("kampus_binalar.json"), oku("kampus_iz.json"), oku("kampus_yerlesim.json")
KAY = np.array([303.0, 120.0])   # plan -> oyun: kafenin arsası (0, 0)
g = lambda p: np.array(p, float)[..., :2] + KAY

def icinde(poli, P):
    a = poli; b = np.roll(poli, -1, 0); x, y = P[:, 0, None], P[:, 1, None]
    k = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"): kes = (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / (b[:, 1] - a[:, 1]) + a[:, 0]
    return (np.sum(k & (x < kes), 1) % 2) == 1

def uzaklik(A, C, P):
    """P noktalarının [A, C] doğru parçalarına en kısa uzaklığı ve en yakın nokta."""
    v = C - A; t = np.clip(((P[:, None] - A) * v).sum(2) / np.maximum((v * v).sum(1), 1e-9), 0, 1); q = A + t[..., None] * v; d = np.linalg.norm(P[:, None] - q, axis=2); i = d.argmin(1)
    return d[np.arange(len(P)), i], q[np.arange(len(P)), i]

# ---------------------------------------------------------------- engeller
binalar = [g(b["dis"]) for b in B] + [g(p) for q in IZ.values() for p, ic in q["kutle"] if len(p) > 2]
BA = np.concatenate(binalar); BC = np.concatenate([np.roll(p, -1, 0) for p in binalar])
ince_a, ince_c = [], []   # çit ve parmaklık: 3 m'lik parçalar
direkler = []
for e in ES["esya"]:
    p = g(e[1:3]); a = math.radians(e[4])
    if e[0] in ("cit3", "parmaklik3"): v = np.array([math.cos(a), math.sin(a)]) * 1.5; ince_a.append(p - v); ince_c.append(p + v)
    elif e[0] in ("lamba", "direk", "bank", "bankmavi", "cop", "konteyner", "durak", "bisiklet", "piknik", "pota") or e[0].startswith("bayrak"): direkler.append(p)
for q in O["katman"]["bariyer"]:
    if q["etiket"].get("barrier") in ("lift_gate", "gate", "bollard", "spikes", "block") and "nokta" in q: direkler.append(g(q["nokta"]))
ince_a, ince_c, direkler = np.array(ince_a), np.array(ince_c), np.array(direkler)
araclar = []   # park listesi: (merkez, ileri, yarı boy, yarı en)
BOY = dict(Otobus=(12.05, 2.6), Sedan=(4.55, 1.84), Taksi=(4.55, 1.84), Hatch=(3.96, 1.78), Suv=(4.4, 1.88), Guvenlik=(4.4, 1.88), Spor=(4.42, 1.92), Pikap=(5.15, 1.9), Panelvan=(4.3, 1.82), DaVinci=(2.7, 1.45))
for s in open(os.path.join(F, "Araclar/Data/Park.txt"), encoding="utf8").read().split("\n"):
    a = s.split()
    if len(a) < 5: continue
    y = math.radians(float(a[4])); b, w = BOY[a[0]]; araclar.append((np.array([float(a[2]), float(a[3])]), np.array([math.sin(y), math.cos(y)]), b / 2, w / 2))

def carpisir(P):
    """P noktalarında 1,9 m'lik bir araç bir şeye değer mi? Değen nokta sayısı."""
    d, _ = uzaklik(BA, BC, P); k = d < 1.25
    for p in binalar: k |= icinde(p, P)
    if len(ince_a): d, _ = uzaklik(ince_a, ince_c, P); k |= d < 1.15
    k |= (np.linalg.norm(P[:, None] - direkler, axis=2) < 1.2).any(1)
    for c, f, b, w in araclar:
        v = P - c; k |= (np.abs(v @ f) < b + .5) & (np.abs(v @ np.array([f[1], -f[0]])) < w + 1.05)
    return int(k.sum())

# ---------------------------------------------------------------- yollar
SINIR = [g(O["sinir_osm"]), g(O["sinir_plan"])]
def kampuste(P): return icinde(SINIR[0], P) | icinde(SINIR[1], P)
def kaydir(c):
    """kampus_zemin.py ile aynı: binaya çok yakın geçen eksen dışarı kayar."""
    n = max(2, int(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() / 2) + 1)
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); s = np.linspace(0, u[-1], n)
    p = np.stack([np.interp(s, u, c[:, 0]), np.interp(s, u, c[:, 1])], 1); m = 4.4
    d, q = uzaklik(BA, BC, p); it = (d < m) & (d > .05); kay = np.zeros_like(p); kay[it] = (p[it] - q[it]) / d[it, None] * (m - d[it, None])
    if not it.any(): return c
    cek = np.exp(-.5 * (np.arange(-4, 5) / 2.0) ** 2); cek /= cek.sum()
    yum = np.stack([np.convolve(np.pad(kay[:, i], 4, "edge"), cek, "valid") for i in range(2)], 1) * 1.15
    uc = np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / 4, 0, 1)[:, None]
    return p + yum * uc

TUR = {"residential", "unclassified", "tertiary", "service", "secondary"}
hatlar = []
for q in O["katman"]["yol"]:
    t = q["etiket"]
    if t.get("highway") not in TUR or t.get("service") == "parking_aisle" or "cizgi" not in q: continue
    for c in q["cizgi"]:
        if len(c) < 2: continue
        c = g(c); tek = t.get("oneway") == "yes" or t.get("junction") == "roundabout"
        ic = kampuste(c); bas = None
        for i in range(len(c) + 1):   # kampüs içinde kalan parçalar
            if i < len(c) and ic[i]: bas = i if bas is None else bas
            else:
                if bas is not None and i - bas > 1: hatlar.append((c[bas:i], tek))
                bas = None

anahtar = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))
kullanim = {}
for c, _ in hatlar:
    for p in c: kullanim[anahtar(p)] = kullanim.get(anahtar(p), 0) + 1
kenarlar = []
for c, tek in hatlar:
    son = 0
    for i in range(1, len(c)):
        if i == len(c) - 1 or kullanim[anahtar(c[i])] > 1: kenarlar.append((c[son:i + 1], tek)); son = i

def serit(p, sol):
    """p çizgisinin gidiş yönüne göre solunda sol metre ötesi, 1,5 m arayla."""
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); s = np.arange(0, u[-1] + 1e-6, 1.5)
    q = np.stack([np.interp(s, u, p[:, 0]), np.interp(s, u, p[:, 1])], 1)
    if len(q) < 2: return q
    t = np.gradient(q, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]
    return q + np.stack([-t[:, 1], t[:, 0]], 1) * sol

acik = []; atilan = 0
for c, tek in kenarlar:
    c = kaydir(c); sonuc = []
    for p in (c, c[::-1]):
        en = None
        for sol in (1.5, 1.0, .4, -.3, -1.1):
            n = carpisir(serit(p, sol))
            if n == 0: en = sol; break
        sonuc.append(en)
    if tek: sonuc[1] = sonuc[0]
    if sonuc[0] is None or sonuc[1] is None: atilan += 1; continue
    acik.append((c, tek, sonuc[0], sonuc[1]))

# çıkmaz sokaklar budanır (araç geri dönmek zorunda kalmasın), sonra en büyük parça alınır
def budama(E):
    while True:
        gir, cik = {}, {}
        for c, tek, *_ in E:
            a, b = anahtar(c[0]), anahtar(c[-1])
            for u, v in ((a, b),) if tek else ((a, b), (b, a)): cik[u] = cik.get(u, 0) + 1; gir[v] = gir.get(v, 0) + 1
        derece = {}
        for c, *_ in E:
            for p in (c[0], c[-1]): derece[anahtar(p)] = derece.get(anahtar(p), 0) + 1
        kal = [e for e in E if all(derece[anahtar(p)] > 1 and gir.get(anahtar(p)) and cik.get(anahtar(p)) for p in (e[0][0], e[0][-1]))]
        if len(kal) == len(E): return E
        E = kal
E = budama(acik)
kok = {}
def bul(a):
    while kok.setdefault(a, a) != a: kok[a] = kok[kok[a]]; a = kok[a]
    return a
for c, *_ in E: kok[bul(anahtar(c[0]))] = bul(anahtar(c[-1]))
boy = {}
for c, *_ in E: r = bul(anahtar(c[0])); boy[r] = boy.get(r, 0) + np.linalg.norm(np.diff(c, axis=0), axis=1).sum()
en = max(boy, key=boy.get)
E = budama([e for e in E if bul(anahtar(e[0][0])) == en or boy[bul(anahtar(e[0][0]))] > 400])

os.makedirs(os.path.join(F, "Bmw/Data"), exist_ok=True)
with open(os.path.join(F, "Bmw/Data/Yollar.txt"), "w", encoding="utf8", newline="\n") as f:
    for c, tek, a, b in E:
        # uçlar kavşakta birebir aynı kalmalı
        f.write(f"{int(tek)} {a:.1f} {b:.1f} " + " ".join(f"{p[0]:.1f} {p[1]:.1f}" for i, p in enumerate(c) if i == 0 or i == len(c) - 1 or np.linalg.norm(p - c[i - 1]) > .5) + "\n")
top = sum(np.linalg.norm(np.diff(c, axis=0), axis=1).sum() for c, *_ in E)
print(f"kenar {len(kenarlar)} -> kapalı {atilan} -> ağda {len(E)}, {top:.0f} m; parça boyları", sorted((round(float(v)) for v in boy.values()), reverse=True)[:6])
if len(sys.argv) > 1:
    from PIL import Image, ImageDraw
    hepsi = np.concatenate([c for c, _ in kenarlar]); lo, hi = hepsi.min(0) - 20, hepsi.max(0) + 20; s = 1400 / max(hi - lo)
    pt = lambda p: (float((p[0] - lo[0]) * s), float((hi[1] - p[1]) * s))
    im = Image.new("RGB", (int((hi[0] - lo[0]) * s), int((hi[1] - lo[1]) * s)), (30, 32, 30)); q = ImageDraw.Draw(im)
    for b in binalar: q.polygon([pt(p) for p in b], fill=(90, 80, 70))
    for c, _ in kenarlar: q.line([pt(p) for p in c], fill=(110, 60, 60), width=2)
    for c, tek, *_ in E: q.line([pt(p) for p in c], fill=(90, 220, 120) if not tek else (240, 200, 60), width=3)
    for c, *_ in araclar: q.point(pt(c), fill=(120, 160, 255))
    q.ellipse([pt((-4, 4)), pt((4, -4))], fill=(255, 255, 255)); im.save(sys.argv[1])
