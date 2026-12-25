"""Kampüsün ve Salamis Yolu'nun dışında kalan dünya: dağlara kadar toprak, dışarı süren yollar, tarla, zeytinlik ve makilik.
  python kampus_cevre.py <kampüs sekil.pkl> <salamis sekil.pkl> <çıktı npz> <Assets/KAOS/Features> [--bitki]
Çıktı: cevre.npz (kampus_zemin_fbx.py ile Zemin_Cevre.fbx olur), Textures/Cevre_Kontrol.png, Data/OtCevre.bytes.
--bitki: Data/Yerlesim.bytes'a dışarının bitkilerini ekler. kampus_peyzaj.py ve salamis_yama.py'den SONRA, her seferinde bir kez çalıştır."""
import sys, os, math, pickle, random
import numpy as np, shapely
from PIL import Image, ImageDraw
from scipy import ndimage as N
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, substring
from shapely.prepared import prep
from shapely import affinity
from cevre_yol import DUNYA, DX, DY, EKSEN, asfalt as yol_alani, tuneller
kam, sal = (pickle.load(open(f, "rb")) for f in sys.argv[1:3]); CIK, F = sys.argv[3:5]; K = F + "/Kampus/"
def parca(g): return [] if g.is_empty else [g] if g.geom_type == "Polygon" else [q for x in getattr(g, "geoms", []) for q in parca(x)]
delik = lambda g, a: unary_union([Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > a]) for q in parca(g)])
KAMPUS = kam["cevre"]; SAL = delik(unary_union([sal[k] for k in ("asfalt", "kald", "arsa", "bina", "bkald", "yatak", "cimen", "dis") if k in sal]).buffer(.6, join_style=2).buffer(-.6, join_style=2), 60); ORT = unary_union([KAMPUS, SAL])
YOL = yol_alani(); ASF = YOL.difference(ORT.buffer(-.25)); ASF = unary_union([q for q in parca(ASF.buffer(-.4).buffer(.4)) if q.area > 40])
TOP = DUNYA.buffer(12).difference(unary_union([ORT.buffer(-.3), ASF.buffer(-.2)])); TOP = unary_union([q for q in parca(TOP) if q.area > .5]); tP, yP, oP = prep(TOP), prep(YOL.buffer(4.5)), prep(ORT.buffer(3))
# ------------------------------------------------ tarlalar: dönük ızgara, kenarları oynak, her parselin kendi örtüsü
rnd = random.Random(41); TARLA = []
def tarlalar(ad, sinir, aci, en, boy):
    S = Polygon(sinir); m = S.centroid; x0, y0, x1, y1 = affinity.rotate(S, -aci, origin=m).bounds; y = y0
    while y < y1:
        h = boy * rnd.uniform(.75, 1.3); x = x0 + rnd.uniform(-30, 0)
        while x < x1:
            w = en * rnd.uniform(.7, 1.4); q = affinity.rotate(box(x + 1.6, y + 1.6, x + w - 1.6, y + h - 1.6), aci, origin=m).intersection(S).difference(unary_union([ORT.buffer(14), YOL.buffer(9)])); x += w
            for p in parca(q):
                if p.area > 900: TARLA.append((p, aci, rnd.choices(("nadas", "anız", "çim", "zeytin", "ekin"), (3, 4, 4, 1, 3))[0]))
        y += h
gx = lambda *p: [(x + DX, z + DY) for x, z in p]   # oyun metresiyle yazılan köşeler
tarlalar("batı", gx((-960, 900), (-480, 900), (-420, 620), (-280, 200), (-160, -140), (-960, 120)), 72, 95, 130); tarlalar("güney", gx((-960, 20), (-130, -270), (240, -480), (520, -760), (420, -950), (-740, -950), (-960, -740)), -19, 105, 120); tarlalar("kuzey", gx((110, 940), (740, 940), (950, 740), (950, 330), (600, 330), (330, 520)), 26, 110, 90)
# ------------------------------------------------ zemin karışımı (R çim, G kuru ot, B kızıl toprak, A açık toprak), 1 piksel ~ 1 m
n = 2048; k = n / 2000.; R = np.random.default_rng(17); px = lambda c: [((x - DX + 1000) * k, (1000 - (y - DY)) * k) for x, y in c]
def mas(g, kalin=0):
    im = Image.new("L", (n, n)); d = ImageDraw.Draw(im)
    for q in sorted(parca(g), key=lambda q: -q.area): d.polygon(px(q.exterior.coords), fill=255); [d.polygon(px(h.coords), fill=0) for h in q.interiors if Polygon(h).area > 4]
    return np.asarray(im) > 127
def bulut(m): a = sum((lambda h: h / h.std() * .6 ** o)(N.gaussian_filter(R.standard_normal((n, n)).astype(np.float32), m * k / 2 ** o / 2)) for o in range(3)); return a / a.std()
b1, b2, b3 = bulut(90), bulut(24), bulut(7); mK, mS = mas(KAMPUS), mas(SAL); mY = mas(YOL)
ces = np.clip(.60 + .20 * b1 + .10 * b2, .1, 1); aci = np.clip(.07 + .05 * b2 + .04 * b3, 0, .4); kiz = np.clip(.16 * b1 - .16, 0, .3); siz = np.zeros((n, n), np.float32)
YUZ = dict(nadas=(.25, .62, .10), anız=(.10, .06, .12), çim=(.95, .03, .02), zeytin=(.42, .42, .16), ekin=(.80, .16, .04))
for t, (a, c, z) in YUZ.items():
    g = N.gaussian_filter(mas(unary_union([p for p, _, u in TARLA if u == t])).astype(np.float32), 1.3) * .78; oy = 1 + .22 * b2; ces = ces * (1 - g) + a * g * oy; kiz = kiz * (1 - g) + c * g * oy; aci = aci * (1 - g) + z * g * oy
dy = N.distance_transform_edt(~mY) / k; aci = np.maximum(aci, np.exp(-(dy / 2.6) ** 2) * (.9 + .1 * b3)); ces = np.clip(ces + .12 * np.exp(-((dy - 9) / 6) ** 2), 0, 1); kiz = np.clip(kiz * (1 - np.exp(-(dy / 5) ** 2)), 0, 1)
W = np.stack([(1 - aci) * (1 - kiz) * ces, (1 - aci) * (1 - kiz) * (1 - ces), (1 - aci) * kiz, aci], -1); W = np.clip(W, 0, 1); W /= W.sum(-1, keepdims=True)
# sınırda kampüsün ve Salamis arazisinin kendi karışımına yumuşak geçiş: dikiş görünmez
def yerlestir(yol, x0, y0, w, h):
    im = Image.open(yol); a = np.zeros((n, n, 4), np.float32); (u0, v0), (u1, v1) = px([(x0, y0 + h), (x0 + w, y0)]); u0, v0, u1, v1 = (int(round(v)) for v in (u0, v0, u1, v1)); s = np.stack([np.asarray(c.resize((u1 - u0, v1 - v0), Image.BOX)) for c in im.split()], -1) / 255.; a0, b0 = max(u0, 0), max(v0, 0); a1, b1_ = min(u1, n), min(v1, n); a[b0:b1_, a0:a1] = s[b0 - v0:b1_ - v0, a0 - u0:a1 - u0]; return a
KK = yerlestir(K + "Textures/Zemin_Kontrol.png", -720, -860, 1360, 1680); SK = yerlestir(F + "/SalamisYolu/Textures/Dis_Kontrol.png", -64., -614., 768., 1114.); bil = np.where(mK[..., None], KK, SK); ic = N.binary_erosion(mK | mS, iterations=2) & (bil.sum(-1) > .5)
d, (iy, ix) = N.distance_transform_edt(~ic, return_indices=True); kom = np.stack([N.gaussian_filter(bil[iy, ix, i], 5) for i in range(4)], -1); g = np.exp(-(d / k / (20 + 6 * np.clip(b2, -1.5, 1.5))) ** 2)[..., None]; W = W * (1 - g) + kom * g
ken = np.minimum.reduce([np.linspace(0, 2000, n)[None].repeat(n, 0), np.linspace(2000, 0, n)[None].repeat(n, 0), np.linspace(0, 2000, n)[:, None].repeat(n, 1), np.linspace(2000, 0, n)[:, None].repeat(n, 1)]); e = np.exp(-(ken / 38) ** 2)[..., None] * (dy > 3)[..., None]; W = W * (1 - e) + np.array([.92, .08, 0, 0]) * e; W /= W.sum(-1, keepdims=True)
Image.fromarray((W * 255).round().astype(np.uint8), "RGBA").save(K + "Textures/Cevre_Kontrol.png", optimize=True)
ot = np.where(W[..., 2] > .4, 3, np.where(W[..., 3] > .5, 3, np.where(W[..., 0] > .56, 1, 2))); ot[~N.binary_erosion(mas(TOP), iterations=1)] = 0; o = ot.astype(np.uint8).reshape(-1, 4); open(K + "Data/OtCevre.bytes", "wb").write((o[:, 0] | o[:, 1] << 2 | o[:, 2] << 4 | o[:, 3] << 6).astype(np.uint8).tobytes())
# ------------------------------------------------ mesh
M = {}
def ucgen(ad, g, z):
    v, uv, f = M.setdefault(ad, ([], [], []))
    for p in parca(g):
        if p.area < .02: continue
        for q in parca(shapely.set_precision(p.simplify(.01), .001)):
            for t in shapely.constrained_delaunay_triangles(q).geoms:
                c = list(t.exterior.coords)[:3]
                if (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) < 0: c = c[::-1]
                m = len(v); v += [(x, y, z) for x, y in c]; uv += c; f.append((m, m + 1, m + 2))
x0, y0, x1, y1 = TOP.bounds
for i in range(int(x0 // 300), int(x1 // 300) + 1):
    for j in range(int(y0 // 300), int(y1 // 300) + 1): ucgen("ZeminDis", TOP.intersection(box(i * 300, j * 300, (i + 1) * 300, (j + 1) * 300)), .008)
ucgen("Asfalt", ASF, .012); beyaz, sari = [], []; ACIK = ASF.buffer(-.1)
for i, (_, g, w) in enumerate(EKSEN):
    kav = unary_union([o.buffer(p / 2 + 2) for j, (_, o, p) in enumerate(EKSEN) if j != i and o.distance(g) < 1 and min(Point(o.coords[0]).distance(Point(q)) for q in (g.coords[0], g.coords[-1])) > .5 and min(Point(o.coords[-1]).distance(Point(q)) for q in (g.coords[0], g.coords[-1])) > .5] + [Point(-1e6, 0).buffer(1)]); s = 1.
    while s < g.length: beyaz.append(substring(g, s, min(s + 3, g.length)).buffer(.065, cap_style=2).difference(kav)); s += 8
    if w >= 8: sari += [g.buffer(w / 2 - .3, cap_style=2).boundary.intersection(g.buffer(w / 2 - .1, cap_style=2)).difference(kav).buffer(.06, cap_style=2)]
ucgen("Cizgi", unary_union(beyaz).intersection(ACIK), .026); ucgen("CizgiSari", unary_union(sari).intersection(ACIK).difference(unary_union([g.buffer(.8) for _, g, _ in EKSEN])), .02)
np.savez_compressed(CIK, **{f"{a}|{b}": np.array(M[a][i], np.float32 if i < 2 else np.int32) for a in M for i, b in enumerate("vuf")}); pickle.dump(dict(asfalt=ASF.union(sal["asfalt"]), tarla=[(p, t) for p, _, t in TARLA]), open(os.path.splitext(CIK)[0] + ".pkl", "wb")); print({a: len(M[a][2]) for a in M}, "tarla", len(TARLA))
# ------------------------------------------------ bitki
if "--bitki" in sys.argv:
    V = K + "Data/"; ad = [q for q in open(V + "Yerlesim_turler.txt").read().split("\n") if q]; b = open(V + "Yerlesim.bytes", "rb").read(); y = 4; BIT = {}
    for a in ad: c = int(np.frombuffer(b, np.int32, 1, y)[0]); BIT[a] = np.frombuffer(b, np.float32, c * 6, y + 4).reshape(c, 6).tolist(); y += 4 + c * 24
    say = {}; VAR = dict(cam=3, biber=3, zeytin=2, servi=2, okaliptus=2, cali=2, ot=2, palmiye=3); IC = prep(DUNYA.buffer(-14)); dol = set()
    def koy(t, x, y, s, r=0):
        p = Point(x, y); h = (int(x // 3), int(y // 3))
        if not IC.contains(p) or yP.contains(p) or oP.contains(p) or r and any((h[0] + i, h[1] + j) in dol for i in (-1, 0, 1) for j in (-1, 0, 1)): return
        r and dol.add(h); BIT[f"{t}_{rnd.randrange(VAR[t])}"].append((x, 0., y, rnd.uniform(-180, 180), s, 1.)); say[t] = say.get(t, 0) + 1
    for p, a, t in TARLA:
        ck, sk = math.cos(math.radians(a)), math.sin(math.radians(a)); c = p.centroid
        if t == "zeytin":   # sıra sıra zeytinlik
            pp = prep(p.buffer(-3)); r = int(math.sqrt(p.area)) // 8 + 3
            for i in range(-r, r):
                for j in range(-r, r):
                    x, y = c.x + (i * ck - j * sk) * 8.5 + rnd.gauss(0, .3), c.y + (i * sk + j * ck) * 8.5 + rnd.gauss(0, .3)
                    if pp.contains(Point(x, y)) and rnd.random() < .9: koy("zeytin", x, y, rnd.uniform(.75, 1.15), 1)
        s = rnd.uniform(0, 9); e = p.exterior; sik = rnd.random()   # parsel kenarında çalı ve tek tük ağaç
        while s < e.length:
            q = e.interpolate(s); z = rnd.random(); s += rnd.uniform(3, 9) if sik < .45 else rnd.uniform(10, 30)
            koy("cali", q.x + rnd.gauss(0, .6), q.y + rnd.gauss(0, .6), rnd.uniform(.8, 1.9)) if z < .82 else koy(rnd.choice(("biber", "cam", "zeytin", "okaliptus", "servi")), q.x, q.y, rnd.uniform(.75, 1.1), 1)
    for _, g, w in EKSEN:   # yol boyunca seyrek ağaç
        for s in np.arange(6, g.length, 17):
            a, c = g.interpolate(s), g.interpolate(min(g.length, s + 1)); l = a.distance(c) or 1; u = ((c.x - a.x) / l, (c.y - a.y) / l)
            for y_ in (-1, 1):
                if rnd.random() < .5: o_ = (w / 2 + rnd.uniform(5.2, 7)) * y_; koy(rnd.choice(("biber", "biber", "cam", "okaliptus")), a.x - u[1] * o_, a.y + u[0] * o_, rnd.uniform(.8, 1.15), 1)
    x0, y0, x1, y1 = DUNYA.bounds
    for _ in range(5200):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1); i, j = int((x - DX + 1000) * k), int((1000 - y + DY) * k)
        if not (0 <= i < n and 0 <= j < n) or not tP.contains(Point(x, y)): continue
        z = rnd.random(); dag = ken[j, i] < 70
        if z < (.30 if dag else .06): koy(rnd.choice(("cam", "cam", "zeytin", "biber")), x, y, rnd.uniform(.7, 1.2), 1)
        elif z < .42 + .15 * b2[j, i]: koy("cali", x, y, rnd.uniform(.7, 1.8))
        elif z < .8: koy("ot", x, y, rnd.uniform(.8, 1.4))
    # yola denk gelen bitki kalmasın: yol sonradan bağlanınca eski peyzajın ağacı ortasında kalıyordu
    tum = unary_union([kam["asfalt"], sal["asfalt"], ASF]); agac = prep(tum.buffer(.5)); otP = prep(tum); sil = {}
    for a in BIT:
        t = a.split("_")[0]
        if t in ("cam", "biber", "zeytin", "servi", "okaliptus", "palmiye", "ficus", "topficus", "kazuarina", "hurma", "dut", "cali", "ot", "cayir", "cicek", "begonvil"):
            g_ = agac if t not in ("ot", "cayir", "cicek", "cali") else otP; k_ = [q for q in BIT[a] if not g_.contains(Point(q[0], q[2]))]
            if len(k_) < len(BIT[a]): sil[a] = len(BIT[a]) - len(k_); BIT[a] = k_
    esyaP = prep(tum.buffer(-.3)); ESYA = ("lamba", "cop", "topiari", "parmaklik3", "kobra1", "kobra2", "bank", "direk")
    for a in BIT:
        if a.split("_")[0] in ESYA: k_ = [q for q in BIT[a] if not esyaP.contains(Point(q[0], q[2]))]; sil.update({a: len(BIT[a]) - len(k_)} if len(k_) < len(BIT[a]) else {}); BIT[a] = k_
    VS = F + "/SalamisYolu/Data/"; bs = open(VS + "Yerlesim.bytes", "rb").read(); y = 4; os_ = [bs[:4]]
    for a in [q for q in open(VS + "Yerlesim_turler.txt").read().split("\n") if q]:
        c = int(np.frombuffer(bs, np.int32, 1, y)[0]); q = np.frombuffer(bs, np.float32, c * 6, y + 4).reshape(c, 6); y += 4 + c * 24
        if a.split("_")[0] in ESYA: q = q[[not esyaP.contains(Point(r[0], r[2])) for r in q]] if c else q; sil.update({"salamis " + a: c - len(q)} if len(q) < c else {})
        os_ += [np.int32(len(q)).tobytes(), q.tobytes()]
    open(VS + "Yerlesim.bytes", "wb").write(b"".join(os_) + bs[y:])
    print("yoldan sökülen", sil)
    o = [np.int32(len(BIT)).tobytes()]
    for a, q in BIT.items(): q = np.array(q, np.float32).reshape(-1, 6); o += [np.int32(len(q)).tobytes(), q.tobytes()]
    open(V + "Yerlesim.bytes", "wb").write(b"".join(o)); print("dışarıya dikilen", say)
