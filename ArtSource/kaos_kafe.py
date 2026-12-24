"""KAOS Kahve: bina, mobilya, makineler, fincanlar. Tüm yerler ve çarpışma da buradan çıkar.
Çalıştır: blender -b --factory-startup -P ArtSource/kaos_kafe.py -- Assets/KAOS/Features/Kafe/Models/Kafe.fbx ArtSource/kafe_noktalar.txt
"""
import os, sys, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parca import *
args = sys.argv[sys.argv.index("--") + 1:]; random.seed(4); F = .16; T = 4.0  # zemin ve tavan yüksekliği
W, D = 8.0, 6.0


def duvar(eksen, k, a0, a1, delikler, kalin=.22):
    """eksen 'x': x boyunca, z=k. Delikler (a, b, alt, ust). Dış alt şerit petrol lambri, üst sıva."""
    def p(a, b, y0, y1, mat, ek=0, ofs=0, kati=False, r=.01):
        c = ((a + b) / 2, (y0 + y1) / 2, k + ofs) if eksen == "x" else (k + ofs, (y0 + y1) / 2, (a + b) / 2); s = (b - a, y1 - y0, kalin + ek) if eksen == "x" else (kalin + ek, y1 - y0, b - a); kutu(c, s, mat, r=r, seg=1, kati=kati)
    x = a0
    for a, b, lo, hi in sorted(delikler) + [(a1, a1, 0, 0)]:
        if a > x: p(x, a, F, F + T, "Siva", kati=True, r=0); p(x, a, F, F + .8, "Petrol", .05); p(x, a, F + .8, F + .86, "Ahsap", .09); p(x, a, F, F + .14, "AhsapKoyu", .08)
        if b > a:
            if lo > 0: p(a, b, F, F + lo, "Siva", kati=True, r=0); p(a, b, F, F + lo - .06, "Petrol", .05); p(a - .06, b + .06, F + lo - .06, F + lo, "Ahsap", .16); p(a, b, F, F + .14, "AhsapKoyu", .08)
            p(a, b, F + hi, F + T, "Siva", kati=True, r=0)
            for q in (a + .035, b - .035): p(q - .035, q + .035, F + lo, F + hi, "Koyu", -.08)
            p(a, b, F + hi - .07, F + hi, "Koyu", -.08)
            if lo > 0:
                p(a, b, F + lo, F + lo + .05, "Koyu", -.08); n = max(1, round((b - a) / 1.35))
                for i in range(1, n): q = a + (b - a) * i / n; p(q - .02, q + .02, F + lo, F + hi, "Koyu", -.11)
                p(a, b, F + hi - .55, F + hi - .515, "Koyu", -.11); camlar.append((eksen, k, a, b, F + lo, F + hi))
                engel(((a + b) / 2, F + (lo + hi) / 2, k) if eksen == "x" else (k, F + (lo + hi) / 2, (a + b) / 2), (b - a, hi - lo, .08) if eksen == "x" else (.08, hi - lo, b - a))
        x = b
camlar = []


def yaprak(uz, en, mat, egim, don, kiv=.5):
    """Saksı bitkisi yaprağı: yukarı kalkıp dışa kıvrılan şerit."""
    bm = bmesh.new(); L = []; n = 7
    for i in range(n + 1):
        t = i / n; a = math.radians(egim) + kiv * t * 1.6; y = uz * (t * math.cos(math.radians(egim)) - .5 * kiv * t * t); z = uz * (t * math.sin(a) * .9); w = en * math.sin(math.pi * min(1, .12 + t * .88)) ** .8 / 2; L.append([bm.verts.new((s * w, y + abs(s) * w * .35, z)) for s in (-1, 0, 1)])
    for a, b in zip(L, L[1:]):
        for i in (0, 1): bm.faces.new([a[i], a[i + 1], b[i + 1], b[i]])
    import parca; g = bmesh.ops.duplicate(bm, geom=list(bm.faces)); bmesh.ops.reverse_faces(bm, faces=[f for f in g["geom"] if isinstance(f, bmesh.types.BMFace)]); parca._ekle(bm, mat, parca._mat4(rot=(0, don, 0)), kapali=False)
def bitki(x, y, z, s=1, tur=0):
    with yer(x, y, z, don=random.uniform(0, 360), s=s):
        torna([(0, 0), (.13, 0), (.15, .02), (.19, .30), (.20, .31), (.20, .35), (.17, .35), (.165, .30), (0, .30)], ["Kiremit", "Porselen", "Petrol"][tur % 3], n=28); torna([(0, .31), (.165, .31), (.165, .29), (0, .29)], "Toprak", n=20)
        for i in range(17): yaprak(random.uniform(.55, .95), random.uniform(.13, .19), random.choice(["Yaprak", "YaprakAcik"]), random.uniform(8, 48), i * 137.5, random.uniform(.25, .7)) if tur != 1 else yaprak(random.uniform(.5, 1.1), .07, random.choice(["Yaprak", "YaprakAcik"]), random.uniform(2, 20), i * 137.5, .1)
def cali(x, y, z, en):
    for i in range(int(en * 7)): r = random.uniform(.13, .2); top((x - en / 2 + en * (i + .5) / int(en * 7), y + random.uniform(.02, .12), z + random.uniform(-.07, .07)), (r, r * .85, r), random.choice(["Yaprak", "YaprakAcik", "Yaprak"]), n=10)
    for i in range(int(en * 6)): top((x + random.uniform(-.48, .48) * en, y + random.uniform(.16, .26), z + random.uniform(-.13, .13)), .028, random.choice(["Turuncu", "Krem", "Kirmizi"]), n=8)


# ================================================================ Bina
kutu((0, F / 2, 0), (2 * W + .5, F, 2 * D + .5), "Beton", r=.03, kati=True); kutu((0, F + .002, 0), (2 * W - .1, .01, 2 * D - .1), "Zemin", r=0)
duvar("x", D, -W, W, [(-7.2, -1.9, .8, 3.05), (-1.15, 1.15, 0, 2.7), (1.9, 7.2, .8, 3.05)]); duvar("x", -D, -W, W, [])
duvar("z", -W, -D, D, [(-1.2, 5.0, .8, 3.05)]); duvar("z", W, -D, D, [(-1.2, 5.0, .8, 3.05)])
for sx in (-1, 1):
    for sz in (-1, 1): kutu((sx * W, F + T / 2, sz * D), (.42, T, .42), "Ahsap", r=.02, kati=True)
kutu((0, F + T + .1, 0), (2 * W + 1.0, .2, 2 * D + 1.0), "Krem", r=.03, kati=True); kutu((0, F + T + .23, 0), (2 * W + .7, .1, 2 * D + .7), "Koyu", r=.01)
for a, b, s in ((0, D + .38, (2 * W + 1.0, .5, .16)), (0, -D - .38, (2 * W + 1.0, .5, .16)), (W + .42, 0, (.16, .5, 2 * D + .9)), (-W - .42, 0, (.16, .5, 2 * D + .9))): kutu((a, F + T + .4, b), s, "Petrol", r=.02); kutu((a, F + T + .67, b), (s[0] + .06, .05, s[2] + .06), "Ahsap", r=.015)
for z in np.arange(-4.8, 5, 1.9): kutu((0, F + T - .1, z), (2 * W - .2, .2, .16), "Ahsap", r=.015)  # tavan kirişleri
kutu((0, F + T - .005, 0), (2 * W - .2, .01, 2 * D - .2), "Siva", r=0)
kutu((0, F + 2.0, -D + .13), (2 * W - .3, 3.95, .05), "Tugla", r=0); kutu((0, F + .07, -D + .18), (2 * W - .4, .14, .06), "AhsapKoyu")
# Açık duran çift kapı
for s in (-1, 1):
    with yer(s * 1.12, F, D + .06, don=s * 78):
        for x, y, w, h in ((-s * .53, 1.31, .05, 2.6), (-s * .03, 1.31, .05, 2.6)): kutu((x - (0 if abs(x) > .1 else 0), y, 0), (.09, h, .05), "Ahsap")
        kutu((-s * .28, 2.56, 0), (.55, .1, .05), "Ahsap"); kutu((-s * .28, .28, 0), (.55, .5, .05), "Ahsap"); boru([(-s * .48, .95, .05), (-s * .48, 1.0, .09), (-s * .48, 1.35, .09), (-s * .48, 1.4, .05)], .014, "Pirinc"); engel((-s * .28, 1.3, 0), (.6, 2.6, .06))
# Ön cephe: tabela, tente, lambalar
kutu((0, F + 3.55, D + .2), (6.4, .8, .12), "Petrol", r=.03); kutu((0, F + 3.55, D + .235), (6.2, .64, .08), "AhsapKoyu", r=.02); yazi("KAOS KAHVE", (.34, F + 3.545, D + .31), .56, "Ampul", 0, .07)
with yer(-2.62, F + 3.52, D + .31, s=2.2): silindir((0, 0, -.02), (0, 0, .02), .1, "Turuncu", n=32); levha([(-.045, .03), (.045, .03), (.032, -.045), (-.032, -.045)], .02, "Krem", (0, 0, .025)); boru([(-.04, .015, .025), (-.07, .01, .025), (-.065, -.02, .025), (-.034, -.02, .025)], .007, "Krem")
for sx in (-1, 1):
    a, b = (1.75, 7.35); n = 14; w = (b - a) / n
    for i in range(n):
        x = sx * (a + w * (i + .5)); m = "Turuncu" if i % 2 else "Krem"; kutu((x, F + 3.0, D + .78), (w, .025, 1.42), m, r=0, rot=(22, 0, 0)); levha([(-w / 2, .1)] + [(math.cos(q) * w / 2, -.06 + math.sin(q) * w / 2) for q in np.linspace(math.pi, 2 * math.pi, 9)] + [(w / 2, .1)], .02, m, (x, F + 2.66, D + 1.44), r=0)
    for x in (a, (a + b) / 2, b): boru([(sx * x, F + 2.5, D + .1), (sx * x, F + 2.7, D + 1.42)], .016, "Koyu")
    with yer(sx * 1.5, F + 2.2, D + .13): silindir((0, 0, 0), (0, 0, .05), .06, "Pirinc"); boru([(0, 0, .04), (0, .02, .16), (0, .1, .2)], .012, "Pirinc"); torna([(0, .16), (.05, .16), (.11, .06), (.115, .06), (.05, .175), (0, .175)], "Pirinc", (0, 0, .2)); top((0, .08, .2), .045, "Ampul", 12); nokta("Isik_Kapi", 0, 0, .4)
# Çatıda dev fincan
kutu((0, F + T + .55, 2.6), (2.6, .6, 2.6), "Petrol", r=.04); kutu((0, F + T + .87, 2.6), (2.8, .06, 2.8), "Ahsap", r=.02)
with yer(0, F + T + .9, 2.6, s=1.25):
    torna([(0, 0), (.9, 0), (1.55, .16), (1.62, .22), (1.58, .26), (.9, .1), (0, .1)], "Porselen", n=48); torna([(0, .1), (.55, .1), (.58, .2), (.95, .62), (1.12, 1.15), (1.16, 1.62), (1.13, 1.66), (1.08, 1.62), (1.02, 1.1), (0, 1.1)], "Turuncu", n=56); torna([(1.0, .74), (1.05, .74), (1.155, 1.08), (1.1, 1.08), (1.0, .74)], "Krem", n=56); torna([(0, 1.5), (1.075, 1.5), (1.075, 1.45), (0, 1.45)], "Kahve", n=40)
    boru([(-1.05, 1.35, 0), (-1.55, 1.42, 0), (-1.72, 1.05, 0), (-1.45, .66, 0), (-.98, .66, 0)], [.13, .12, .12, .12, .13], "Turuncu", n=14); nokta("Buhar_Cati", 0, 1.5, 0)
    levha([(0, -.3), (.34, .05), (.36, .2), (.26, .3), (.12, .28), (0, .14), (-.12, .28), (-.26, .3), (-.36, .2), (-.34, .05)], .04, "Porselen", (0, 1.52, 0), (90, 180, 0), r=.012)
# Teras
kutu((0, F / 2 - .01, 8.6), (16.6, F, 5.0), "Guverte", r=.02, kati=True); kutu((0, F / 4, 11.35), (4.4, F / 2, .6), "Beton", r=.02, kati=True)
for sx in (-1, 1):
    for x, z, w, d in ((sx * 5.1, 10.8, 5.6, .42), (sx * 8.05, 8.6, .42, 4.0)):
        kutu((x, F + .24, z), (w, .46, d), "AhsapKoyu", r=.02, kati=True); kutu((x, F + .47, z), (w - .08, .02, d - .08), "Toprak", r=0)
        if w > d: cali(x, F + .52, z, w - .2)
        else:
            with yer(x, F + .52, z, don=90): cali(0, 0, 0, d - .2)
    silindir((sx * 7.95, F, 10.8), (sx * 7.95, F + 3.3, 10.8), .05, "Koyu"); top((sx * 7.95, F + 3.34, 10.8), .08, "Pirinc")
def isik_teli(a, b, n, sark=.5):
    a, b = np.array(a), np.array(b); f = lambda t: a * (1 - t) + b * t - np.array([0, sark * 4 * t * (1 - t), 0]); boru([f(t) for t in np.linspace(0, 1, 9)], .008, "Koyu", n=5, ara=3)
    for t in (np.arange(n) + .5) / n: p = f(t); silindir(p - [0, .07, 0], p, .016, "Koyu", n=8); top(p - [0, .105, 0], .042, "Ampul", 10)
isik_teli((-7.95, F + 3.3, 10.8), (7.95, F + 3.3, 10.8), 15, .8); isik_teli((-7.95, F + 3.3, 10.8), (-2.2, F + 3.9, 6.3), 8); isik_teli((7.95, F + 3.3, 10.8), (2.2, F + 3.9, 6.3), 8)
with yer(2.75, F, 10.05, don=12):  # ayaklı menü tahtası
    for s in (-1, 1):
        with yer(0, 0, s * .16, rx=-s * 11): kutu((0, .5, 0), (.62, 1.0, .035), "Ahsap", r=.01)
        with yer(0, 0, .16, rx=-11): tabela((0, .53, .021), .52, .8, "TahtaDis")
    engel((0, .5, 0), (.6, 1, .4))
bitir("Bina")

# ================================================================ Mobilya
def sandalye(x, z, don, kumas="KumasPetrol", ad="Koltuk", y=F):
    with yer(x, y, z, don=don):
        torna([(0, .43), (.19, .43), (.215, .445), (.215, .46), (.19, .47), (0, .47)], "Ahsap", n=28); torna([(0, .465), (.18, .465), (.2, .485), (.185, .51), (0, .52)], kumas, n=28)
        for sx in (-1, 1):
            silindir((sx * .15, .44, .14), (sx * .19, 0, .19), .019, "Ahsap", .014, n=10); boru([(sx * .19, 0, -.2), (sx * .16, .44, -.16), (sx * .175, .68, -.2), (sx * .13, .88, -.24)], [.014, .019, .018, .017], "Ahsap", n=10)
        boru([(-.175, .68, -.2), (-.1, .69, -.25), (.1, .69, -.25), (.175, .68, -.2)], .016, "Ahsap", n=8); boru([(-.135, .87, -.238), (-.08, .89, -.275), (.08, .89, -.275), (.135, .87, -.238)], .026, "Ahsap", n=10); boru([(-.17, .2, .165), (.17, .2, .165)], .01, "Ahsap", n=8)
        engel((0, .24, 0), (.4, .48, .4)); engel((0, .68, -.22), (.36, .46, .06)); nokta(ad, 0, .5, 0)
def masa(x, z, r=.42, koltuk=(0, 180), y=F, ust="Ahsap", dis=False, vazo=True):
    with yer(x, y, z):
        torna([(0, .72), (r - .02, .72), (r, .735), (r, .75), (r - .015, .76), (0, .76)], ust, n=40); silindir((0, .03, 0), (0, .72, 0), .035, "Koyu"); torna([(0, 0), (.25, 0), (.26, .015), (.24, .03), (.05, .055), (0, .055)], "Koyu", n=32); engel((0, .74, 0), (r * 1.6, .05, r * 1.6)); engel((0, .37, 0), (.12, .74, .12))
        if vazo: torna([(0, .76), (.03, .76), (.042, .79), (.03, .85), (.022, .88), (.026, .89), (.018, .89), (0, .87)], "Porselen", (.0, 0, .0), n=16); [boru([(0, .86, 0), (.02 * c, .95, .02 * s), (.05 * c, 1.0 + .02 * i, .05 * s)], .0035, "Yaprak", n=5, ara=3) or top((.05 * c, 1.01 + .02 * i, .05 * s), (.024, .017, .024), ["Turuncu", "Krem", "Kirmizi"][i], 10) for i, (c, s) in enumerate(((1, 0), (-.5, .86), (-.5, -.86)))]
        for i in range(2): a = math.radians(koltuk[0] + 180 * i); nokta("Yer_Masa", math.sin(a) * r * .55, .76, math.cos(a) * r * .55, 0)
    for k in koltuk: a = math.radians(k); sandalye(x + math.sin(a) * (r + .28), z + math.cos(a) * (r + .28), k + 180, y=y, kumas=random.choice(["KumasPetrol", "KumasTuruncu"]), ad="KoltukDis" if dis else "Koltuk")
masa(-3.3, 1.2, koltuk=(90, 270)); masa(3.4, 1.4, koltuk=(90, 270)); masa(6.2, 3.7, koltuk=(0, 180)); masa(3.6, 4.2, koltuk=(75, 255)); masa(6.3, .2, koltuk=(0, 180))
for sx in (-1, 1):  # teras masaları ve şemsiyeler
    masa(sx * 4.9, 8.5, .46, (90, 270), dis=True, vazo=False)
    with yer(sx * 4.9, F, 8.5):
        silindir((0, .7, 0), (0, 2.62, 0), .025, "Ahsap"); bm_n = 8
        for i in range(bm_n):
            a, b = (math.radians(360 / bm_n * (i + k)) for k in (0, 1)); R = 1.45; A = np.array([math.sin(a) * R, 2.12, math.cos(a) * R]); B_ = np.array([math.sin(b) * R, 2.12, math.cos(b) * R]); C = np.array([0, 2.6, 0]); import parca; bm = bmesh.new(); vs = [bm.verts.new(q + o) for o in ((0, 0, 0), (0, -.02, 0)) for q in (A, B_, C)]; vs += [bm.verts.new(q - np.array([0, .16, 0])) for q in (A, B_)]
            for f in ((0, 1, 2), (3, 4, 5), (0, 1, 7, 6), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)):
                try: bm.faces.new([vs[j] for j in f])
                except ValueError: pass
            g = bmesh.ops.duplicate(bm, geom=list(bm.faces)); bmesh.ops.reverse_faces(bm, faces=[f for f in g["geom"] if isinstance(f, bmesh.types.BMFace)]); parca._ekle(bm, "Turuncu" if i % 2 else "Krem", kapali=False); boru([C - [0, .03, 0], A - [0, .03, 0]], .009, "Ahsap", n=6, ara=1)
        top((0, 2.65, 0), .04, "Pirinc", 12)
# Koltuk köşesi
with yer(-6.75, F, 3.3, don=90):
    kutu((0, .2, 0), (2.3, .22, .85), "KumasTuruncu", r=.05, seg=3); kutu((0, .55, -.38), (2.3, .72, .22), "KumasTuruncu", r=.09, seg=4, rot=(-8, 0, 0))
    for s in (-1, 1): kutu((s * 1.1, .4, 0), (.24, .5, .85), "KumasTuruncu", r=.09, seg=4); kutu((s * .5, .38, .04), (.97, .18, .72), "KumasTuruncu", r=.06, seg=4); kutu((s * .72, .62, -.2), (.42, .4, .14), ["Krem", "KumasPetrol"][s > 0], r=.065, seg=4, rot=(-18, s * 14, s * 8)); [silindir((s * 1.0, 0, z), (s * 1.0, .1, z), .025, "Ahsap") for z in (-.3, .3)]; nokta("Koltuk", s * .5, .46, .06)
    engel((0, .23, 0), (2.4, .46, .85)); engel((0, .5, -.38), (2.3, 1.0, .25)); [engel((s * 1.1, .33, 0), (.24, .66, .85)) for s in (-1, 1)]
    kutu((0, .006, 1.05), (3.0, .012, 2.2), "Kilim", r=0); kutu((0, .35, 1.15), (1.1, .05, .6), "Ahsap", r=.02); kutu((0, .15, 1.15), (1.0, .03, .5), "Ahsap", r=.01); engel((0, .19, 1.15), (1.1, .38, .6)); [silindir((x, 0, z), (x, .33, z), .02, "Koyu") for x in (-.48, .48) for z in (.93, 1.37)]; nokta("Yer_Masa", -.3, .375, 1.15); nokta("Yer_Masa", .3, .375, 1.15)
    for i, m in enumerate(("Kirmizi", "Krem", "Petrol")): kutu((.02, .185 + i * .035, 1.15), (.26 - i * .02, .032, .19), m, r=.004, rot=(0, i * 9, 0))
with yer(-7.35, F, 5.25): silindir((0, 0, 0), (0, .03, 0), .15, "Koyu"); boru([(0, .02, 0), (0, 1.45, 0), (.12, 1.75, -.1), (.4, 1.72, -.3)], .014, "Koyu"); torna([(.03, .14), (.17, -.08), (.175, -.08), (.04, .15), (.03, .14)], "Pirinc", (.42, 1.6, -.32)); top((.42, 1.58, -.32), .05, "Ampul", 12); nokta("Isik_Kose", .42, 1.4, -.32)
def kitaplik(x, z, don):
    with yer(x, F, z, don=don):
        for s in (-1, 1): kutu((s * .62, 1.05, 0), (.045, 2.1, .32), "Ahsap")
        for y in (.06, .5, .94, 1.38, 1.8, 2.09): kutu((0, y, 0), (1.24, .04, .32), "Ahsap")
        kutu((0, 1.05, -.15), (1.24, 2.1, .02), "AhsapKoyu"); engel((0, 1.05, 0), (1.3, 2.1, .32))
        for y in (.08, .52, .96, 1.4):
            q = -.58
            while q < .5:
                if random.random() < .14: q += .16; top((q - .08, y + .07, 0), .06, random.choice(["Pirinc", "Porselen", "Turuncu"]), 14); continue
                w = random.uniform(.025, .055); h = random.uniform(.22, .33); kutu((q + w / 2, y + h / 2, .02), (w, h, .2), random.choice(["Kirmizi", "Krem", "Petrol", "Turuncu", "Kahve", "Kiremit", "Yaprak"]), r=.004, seg=1, rot=(0, 0, random.choice([0, 0, 0, -7]))); q += w + .004
kitaplik(-7.7, -.2 - 1.65, 90)
bitki(-7.3, F, .2, 1.25, 0); bitki(7.35, F, 5.3, 1.3, 1); bitki(1.75, F, 5.4, .95, 2); bitki(-1.75, F, 5.4, .95, 0); bitki(7.4, F, 2.0, 1.1, 0)
for sx in (-1, 1): bitki(sx * 1.95, F, 6.75, 1.1, 1 + sx)
def sarkit(x, z, y, r=.17, mat="Petrol"):
    with yer(x, F + y, z): silindir((0, .2, 0), (0, T - y, 0), .006, "Koyu", n=6); torna([(.03, .22), (.05, .2), (r, .02), (r, 0), (r - .012, 0), (.04, .185), (.03, .22)], mat, n=32); silindir((0, .2, 0), (0, .25, 0), .03, "Pirinc"); top((0, .05, 0), .05, "Ampul", 14); nokta("Isik", 0, -.1, 0)
for i, x in enumerate((-4.4, -2.2, 0, 2.2, 4.4)): sarkit(x, -2.6, 2.25, .19, ["Petrol", "Turuncu"][i % 2])
for x, z in ((-3.3, 1.2), (3.4, 1.4), (6.2, 3.7), (6.3, .2), (3.6, 4.2)): sarkit(x, z, 2.0, .24, "Pirinc")
# Bar tabureleri
for x in (1.3, 2.2, 3.1):
    with yer(x, F, -1.75): torna([(0, .7), (.17, .7), (.19, .72), (.18, .765), (0, .775)], "KumasPetrol", n=28); torna([(.17, .69), (.195, .69), (.195, .715), (.17, .715), (.17, .69)], "Pirinc", n=28); silindir((0, .02, 0), (0, .7, 0), .028, "Koyu"); torna([(0, 0), (.19, 0), (.2, .012), (.04, .04), (0, .04)], "Koyu", n=28); boru([(.15 * math.cos(a), .27, .15 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .011, "Pirinc", n=8, ara=2, kapali=True); engel((0, .38, 0), (.3, .76, .3)); nokta("Koltuk", 0, .76, 0, 180)

# ================================================================ Tezgâh. Barista z=-4 civarında durur, +z yönüne bakar
C = F + 1.0; TZ = -2.75; X0, X1 = -5.6, 4.6; mid = (X0 + X1) / 2; L = X1 - X0
kutu((mid, F + .5, TZ + .02), (L - .1, .92, .66), "Petrol", r=.01, kati=True); kutu((mid, C - .025, TZ), (L, .05, .92), "Ahsap", r=.012); engel((mid, C - .025, TZ), (L, .05, .92)); kutu((mid, F + .05, TZ), (L - .06, .1, .6), "Koyu"); kutu((mid, F + .16, TZ + .4), (L, .03, .03), "Pirinc", r=.012)
for i in range(int(L / .17)): kutu((X0 + .13 + i * .17, F + .55, TZ + .36), (.115, .76, .03), "Ahsap", r=.012, seg=1)
for i in range(5): kutu((X0 + 1.1 + i * 2.02, F + .5, TZ - .32), (1.9, .78, .02), "Ahsap", r=.006); boru([(X0 + .95 + i * 2.02, F + .8, TZ - .33), (X0 + .97 + i * 2.02, F + .8, TZ - .36), (X0 + 1.23 + i * 2.02, F + .8, TZ - .36), (X0 + 1.25 + i * 2.02, F + .8, TZ - .33)], .007, "Pirinc", n=6)
# Pasta vitrini (müşteriye bakar)
with yer(-4.75, C, TZ + .02):
    kutu((0, .03, 0), (1.4, .06, .66), "Koyu"); kutu((0, .56, -.05), (1.4, .03, .5), "Koyu"); [kutu((s * .69, .3, z), (.02, .52, .02), "Koyu") for s in (-1, 1) for z in (-.3, .2)]; kutu((0, .3, -.02), (1.36, .012, .5), "Celik", r=.002); engel((0, .28, 0), (1.4, .56, .66)); nokta("Isik_Vitrin", 0, .5, 0); kutu((0, .54, .1), (1.3, .012, .03), "Ampul", r=.003)
    kruva = []
    for i in range(5): kruva.append((-.55 + i * .15, .075, .1))
    for x in (.3, .53): torna([(0, .06), (.09, .06), (.1, .07), (.1, .075), (0, .075)], "Porselen", (x, 0, .05), n=24); torna([(0, .075), (.08, .075), (.082, .14), (.07, .15), (0, .15)], ["Kahve", "Kiremit"][x > .4], (x, 0, .05), n=24); torna([(0, .15), (.06, .15), (.04, .17), (0, .172)], "Krem", (x, 0, .05), n=20); [top((x + .055 * math.cos(a), .165, .05 + .055 * math.sin(a)), .012, "Kirmizi", 8) for a in np.arange(6) * 1.047]
    for i in range(7): torna([(0, .31), (.045, .31), (.052, .325), (.045, .345), (0, .352)], "Kurabiye", (-.55 + i * .13, 0, .05 + (i % 2) * .1), n=16); [top((-.55 + i * .13 + random.uniform(-.03, .03), .35, .05 + (i % 2) * .1 + random.uniform(-.03, .03)), .007, "Kahve", 6) for _ in range(5)]
    for i in range(3): kutu((.42 + i * .1, .345, .06), (.075, .07, .11), ["Kiremit", "Krem", "Kahve"][i], r=.01); kutu((.42 + i * .1, .388, .06), (.075, .016, .11), ["Krem", "Kirmizi", "Krem"][i], r=.006)
    nokta("Raf_Kruvasan", -.25, .14, -.2, 180); nokta("Raf_Kek", .42, .14, -.2, 180); camlar.append(("v", -4.75, C, TZ + .02, 0, 0))
with yer(-3.55, C, TZ + .05):  # kasa ve bahşiş kavanozu
    kutu((0, .05, 0), (.34, .1, .3), "Koyu", r=.02); kutu((0, .27, -.02), (.36, .26, .03), "Koyu", r=.012, rot=(18, 0, 0)); kutu((0, .27, -.042), (.32, .22, .006), "Isik", r=.002, rot=(18, 0, 0)); silindir((0, .08, .02), (0, .2, .01), .025, "Metal"); nokta("Kasa", .0, .3, 0, 180); engel((0, .2, 0), (.36, .4, .3))
    torna([(0, 0), (.06, 0), (.066, .01), (.066, .13), (.055, .15), (.055, .165), (.05, .165), (.05, .15), (.06, .13), (.06, .012), (0, .012)], "Cam", (.34, 0, .1), n=24); [silindir((.34 + random.uniform(-.03, .03), .015 + i * .005, .1 + random.uniform(-.03, .03)), (.34 + random.uniform(-.03, .03), .02 + i * .005, .1 + random.uniform(-.03, .03)), .017, "Pirinc", n=12) for i in range(13)]; nokta("Bahsis", .34, .2, .1)
# Kahve değirmeni
with yer(-2.55, C, TZ - .02, don=180):
    kutu((0, .03, 0), (.2, .06, .3), "Koyu", r=.02); kutu((0, .22, -.05), (.17, .34, .17), "Turuncu", r=.035, seg=3); silindir((0, .39, -.05), (0, .43, -.05), .07, "Koyu"); torna([(.055, .43), (.062, .43), (.1, .64), (.1, .66), (.092, .66), (.055, .44), (.055, .43)], "Cam", (0, 0, -.05), n=28); torna([(0, .66), (.105, .66), (.105, .675), (.03, .69), (0, .69)], "Koyu", (0, 0, -.05), n=28); torna([(0, .44), (.055, .44), (.078, .56), (0, .575)], "Kahve", (0, 0, -.05), n=24)
    for _ in range(38): a = random.uniform(0, 6.28); r = random.uniform(0, .068); top((r * math.cos(a), .572, -.05 + r * math.sin(a)), (.009, .006, .006), "Kahve", 6, rot=(0, random.uniform(0, 180), 0))
    kutu((0, .27, .06), (.05, .05, .08), "Koyu", r=.012); silindir((0, .24, .09), (0, .27, .09), .03, "Koyu", .02); [kutu((s * .045, .15, .06), (.012, .012, .1), "Celik", r=.004) for s in (-1, 1)]; silindir((0, .31, .036), (0, .31, .042), .02, "Isik"); nokta("Degirmen", 0, .175, .1); engel((0, .3, 0), (.2, .62, .3))
# Espresso makinesi, iki gruplu
with yer(-1.35, C, TZ + .0, don=180):
    kutu((0, .04, 0), (1.06, .08, .6), "Celik", r=.02, seg=3); kutu((0, .083, .16), (.98, .01, .26), "Koyu", r=.003); [kutu((-.46 + i * .046, .089, .16), (.012, .006, .25), "Celik", r=.002, seg=1) for i in range(21)]
    kutu((0, .26, -.13), (1.0, .4, .32), "Celik", r=.03, seg=3); levha([(-.3, .34), (.2, .34), (.25, .38), (.25, .5), (.18, .56), (-.3, .56)], 1.08, "Turuncu", (0, 0, 0), (0, -90, 0), r=.02); kutu((0, .45, .247), (1.0, .1, .02), "Celik", r=.006); kutu((0, .45, .257), (.26, .05, .012), "Koyu", r=.004)
    for s in (-1, 1): levha([(-.3, .0), (.3, .0), (.3, .09), (-.02, .16), (-.02, .33), (.27, .37), (.27, .5), (.19, .575), (-.3, .575)], .025, "Ahsap", (s * .545, 0, 0), (0, -90, 0), r=.008)
    yazi("KAOS", (0, .3, -.293), .13, "Pirinc", 180, .012); [silindir((s * .4, .45, .25), (s * .4, .45, .27), .04, "Pirinc") or silindir((s * .4, .45, .262), (s * .4, .45, .273), .033, "Porselen") or kutu((s * .4 + .008, .456, .275), (.03, .004, .003), "Kirmizi", r=0, rot=(0, 0, 40)) for s in (-1, 1)]
    for i, x in enumerate((-.24, .24)): silindir((x, .345, .14), (x, .285, .14), .048, "Celik", .055); silindir((x, .29, .14), (x, .275, .14), .06, "Metal"); [silindir((x - .045 + k * .03, .45, .255), (x - .045 + k * .03, .45, .268), .009, "Isik", n=10) for k in range(4)]; nokta(f"Grup{i}", x, .255, .14); nokta(f"Tepsi{i}", x, .092, .14); nokta(f"Dugme{i}", x, .45, .26)
    boru([(-.475, .37, .22), (-.485, .34, .27), (-.485, .2, .29), (-.47, .13, .3)], [.009, .008, .007, .006], "Celik", n=10); top((-.47, .125, .3), .009, "Celik", 8); boru([(-.485, .3, .28), (-.485, .24, .286)], .012, "Koyu"); silindir((-.475, .47, .25), (-.475, .47, .29), .028, "Koyu"); nokta("Buhar", -.47, .12, .3)
    boru([(.475, .37, .22), (.48, .33, .27), (.47, .25, .28)], .009, "Celik", n=10); silindir((.475, .47, .25), (.475, .47, .29), .028, "Koyu"); nokta("SicakSu", .47, .24, .28)
    boru([(-.5, .575, .15), (-.5, .64, .16), (.5, .64, .16), (.5, .575, .15)], .007, "Celik", n=8); boru([(-.5, .575, -.27), (-.5, .64, -.28), (.5, .64, -.28), (.5, .575, -.27)], .007, "Celik", n=8); nokta("Bardaklar_Ust", 0, .578, -.06); engel((0, .3, -.1), (1.1, .6, .4)); engel((0, .45, .1), (1.1, .24, .32)); engel((0, .04, 0), (1.1, .08, .6)); nokta("Kol_Ev", 0, 0, 0)
# Süt köşesi
with yer(-.42, C, TZ - .05):
    kutu((.12, .008, 0), (.46, .016, .32), "AhsapKoyu", r=.006); nokta("Yer_Surahi", .02, .016, -.05)
    torna([(0, 0), (.045, 0), (.05, .01), (.05, .15), (.03, .2), (.026, .23), (.03, .235), (.03, .25), (0, .25)], "Porselen", (.24, .016, .03), n=24); silindir((.24, .262, .03), (.24, .285, .03), .032, "Petrol"); yazi("SÜT", (.24, .1, -.0225), .036, "Petrol", 180, .004); nokta("Sut", .24, .14, .03); engel((.24, .14, .03), (.1, .28, .1))
for i in range(4): nokta("Yer_Tezgah", .45 + i * .42, C, TZ - .22); kutu((.45 + i * .42, C + .004, TZ - .22), (.26, .008, .26), "Kahve", r=.003); torna([(.095, 0), (.105, 0), (.105, .003), (.095, .003), (.095, 0)], "Ahsap", (.45 + i * .42, C + .007, TZ - .22), n=48)
with yer(2.35, C, TZ - .1): kutu((.2, .012, 0), (.66, .024, .38), "AhsapKoyu", r=.008); nokta("Raf_Fincan", .02, .024, 0); nokta("Raf_TurkFincan", .39, .024, 0); engel((.2, .12, 0), (.6, .22, .3))
for i in range(4): nokta("Yer_Servis", 3.35 + i * .36, C, TZ + .22)
bitki(4.25, C, TZ - .1, .42, 0)

# ================================================================ Arka tezgâh: Türk kahvesi
BZ = -5.5; BC = F + .94; x0, x1 = -5.6, 4.1; m = (x0 + x1) / 2; L = x1 - x0
kutu((m, F + .47, BZ), (L, .9, .6), "Petrol", r=.01, kati=True); kutu((m, BC - .02, BZ + .01), (L + .04, .05, .68), "Beton", r=.012); engel((m, BC - .02, BZ), (L, .05, .68))
for i in range(int(L / .8)): kutu((x0 + .45 + i * .8, F + .5, BZ + .31), (.74, .74, .02), "Ahsap", r=.008); top((x0 + .72 + i * .8, F + .78, BZ + .33), .016, "Pirinc", 10)
with yer(-2.05, BC, BZ + .06):  # kumda kahve ocağı
    kutu((0, .07, 0), (.95, .14, .5), "Bakir", r=.025, seg=3); kutu((0, .14, 0), (.86, .012, .41), "Kum", r=.004); boru([(-.44, .15, -.215), (.44, .15, -.215), (.44, .15, .215), (-.44, .15, .215)], .011, "Pirinc", n=8, ara=1, kapali=True)
    for _ in range(60): top((random.uniform(-.41, .41), .143, random.uniform(-.19, .19)), (.03, .006, .025), "Kum", 8)
    for i in range(3): silindir((-.25 + i * .25, .07, .25), (-.25 + i * .25, .07, .275), .022, "Pirinc")
    nokta("Kum0", -.2, .143, .02); nokta("Kum1", .2, .143, .02); engel((0, .07, 0), (.95, .14, .5)); nokta("Isik_Kum", 0, .35, .1)
def kavanoz(x, ad, icerik, etiket, r=.062):
    with yer(x, BC, BZ + .1): torna([(0, 0), (r - .006, 0), (r, .008), (r, .15), (r - .012, .17), (r - .012, .165), (r - .006, .15), (r - .006, .012), (0, .012)], "Cam", n=28); torna([(0, .012), (r - .008, .012), (r - .008, .115), (0, .125)], icerik, n=24); silindir((0, .17, 0), (0, .2, 0), r - .004, "Ahsap"); top((0, .212, 0), .016, "Ahsap", 10); kutu((0, .07, r - .001), (.085, .04, .004), "Krem", r=.002); yazi(etiket, (0, .07, r + .002), .021, "Koyu", 0, .003); nokta(ad, 0, .1, 0); engel((0, .1, 0), (.12, .2, .12))
kavanoz(-1.2, "Kahve", "Kahve", "KAHVE"); kavanoz(-.95, "Seker", "Porselen", "ŞEKER")
with yer(-.62, BC, BZ + .1): torna([(0, 0), (.05, 0), (.06, .02), (.062, .12), (.045, .19), (.055, .23), (.05, .23), (.04, .19), (.056, .12), (.054, .02), (0, .012)], "Cam", n=28); torna([(0, .013), (.053, .02), (.055, .12), (0, .121)], "Su", n=24); boru([(.05, .2, 0), (.1, .19, 0), (.1, .09, 0), (.06, .07, 0)], .008, "Cam", n=8); nokta("Su", 0, .12, 0); engel((0, .12, 0), (.14, .24, .12))
with yer(-.2, BC, BZ + .08): kutu((0, .01, 0), (.34, .02, .3), "AhsapKoyu", r=.006); nokta("Raf_Cezve", 0, .02, 0); engel((0, .08, 0), (.3, .14, .26))
with yer(.75, BC, BZ + .03):  # evye
    kutu((0, .008, 0), (.72, .018, .46), "Celik", r=.006); kutu((0, .012, .02), (.58, .02, .34), "Koyu", r=.01); boru([(0, 0, -.18), (0, .3, -.18), (0, .36, -.1), (0, .33, -.02), (0, .28, -.02)], .013, "Celik"); [silindir((s * .09, 0, -.18), (s * .09, .05, -.18), .016, "Celik") for s in (-1, 1)]; nokta("Evye", 0, .1, .02); engel((0, .02, 0), (.7, .04, .46))
with yer(1.75, BC, BZ + .02):  # radyo
    kutu((0, .13, 0), (.46, .24, .18), "Ahsap", r=.04, seg=4); kutu((0, .13, .088), (.41, .19, .01), "Krem", r=.02); silindir((-.1, .125, .09), (-.1, .125, .1), .075, "Koyu", n=28); [torna([(q, 0), (q + .004, 0), (q + .004, .004), (q, .004), (q, 0)], "Pirinc", (-.1, .125, .1), rot=(90, 0, 0), n=24) for q in (.02, .04, .06)]
    kutu((.1, .165, .093), (.14, .05, .008), "Ampul", r=.004); [silindir((x, .075, .09), (x, .075, .115), .022, "Pirinc") for x in (.065, .14)]; boru([(-.17, .25, 0), (-.16, .31, 0), (.16, .31, 0), (.17, .25, 0)], .009, "Pirinc"); nokta("Radyo", 0, .15, .05); engel((0, .13, 0), (.46, .26, .2))
bitki(3.1, BC, BZ, .5, 1); [torna([(0, 0), (.08, 0), (.12, .04), (.13, .09), (.12, .09), (.08, .02), (0, .015)], c_, (2.5, BC + i * .025, BZ), n=24) for i, c_ in enumerate(("Porselen", "Turuncu", "Porselen"))]
with yer(5.1, F, -5.5):  # buzdolabı
    kutu((0, 1.0, 0), (.85, 2.0, .7), "Krem", r=.06, seg=4, kati=True); kutu((0, .55, .352), (.8, .94, .03), "Krem", r=.03, seg=3); kutu((0, 1.52, .352), (.8, .86, .03), "Krem", r=.03, seg=3); [boru([(-.3, y, .37), (-.3, y + .02, .41), (-.3, y + .28, .41), (-.3, y + .3, .37)], .013, "Pirinc") for y in (1.15, .65)]; yazi("KAOS", (.18, 1.8, .37), .09, "Turuncu", 0, .012); [kutu((.05 + i * .11, 1.45 - i * .1, .37), (.09, .11, .004), k, r=.001, rot=(0, 0, 8 - i * 9)) for i, k in enumerate(("Turuncu", "Porselen", "Kirmizi"))]
# Raflar ve menü
for y, n in ((1.5, 13), (2.0, 13)):
    kutu((-3.75, F + y, -5.72), (3.5, .04, .26), "Ahsap", r=.008); [boru([(x, F + y - .02, -5.62), (x, F + y - .16, -5.84)], .01, "Pirinc", n=6, ara=1) for x in (-5.3, -3.75, -2.2)]
    for i in range(n):
        x = -5.35 + i * .265
        with yer(x, F + y + .02, -5.7):
            k = (i * 7 + int(y * 10)) % 5
            if k == 0: torna([(0, 0), (.05, 0), (.055, .13), (.05, .16), (0, .16)], "Cam", n=18); torna([(0, .005), (.046, .005), (.05, .1), (0, .1)], "Kahve", n=16); silindir((0, .16, 0), (0, .185, 0), .05, "Ahsap")
            elif k == 1: levha([(-.06, 0), (.06, 0), (.065, .17), (.05, .23), (-.05, .23), (-.065, .17)], .08, ["Petrol", "Kiremit", "Koyu"][i % 3], r=.012); kutu((0, .1, .042), (.075, .07, .004), "Krem", r=.002)
            elif k == 2: [torna([(0, 0), (.03, 0), (.045, .05), (.05, .07), (.045, .07), (.03, .01), (0, .01)], ["Porselen", "Turuncu"][(i + q) % 2], (0, q * .045, 0), n=18) for q in range(3)]
            elif k == 3: bitki(0, 0, 0, .3, i)
            else: torna([(0, 0), (.04, 0), (.055, .06), (.03, .14), (.02, .2), (.028, .21), (0, .21)], ["Bakir", "Pirinc", "Petrol"][i % 3], n=20)
kutu((1.2, F + 2.35, -5.78), (4.3, 1.6, .06), "Ahsap", r=.015); tabela((1.2, F + 2.35, -5.745), 4.1, 1.42, "TahtaMenu"); [boru([(1.2 + s * 1.2, F + 3.35, -5.8), (1.2 + s * 1.2, F + 3.42, -5.6), (1.2 + s * 1.2, F + 3.36, -5.5)], .011, "Pirinc") or torna([(.02, .06), (.09, -.03), (.095, -.03), (.025, .07), (.02, .06)], "Pirinc", (1.2 + s * 1.2, F + 3.3, -5.48)) or top((1.2 + s * 1.2, F + 3.28, -5.48), .03, "Ampul", 10) for s in (-1, 1)]; nokta("Isik_Menu", 1.2, F + 3.0, -5.0)
yazi("kaos güzeldir", (-7.86, F + 2.55, -4.1), .36, "Neon", 90, .025); yazi("kahve daha güzel", (-7.86, F + 2.17, -4.1), .23, "NeonPetrol", 90, .025); nokta("Isik_Neon", -7.3, F + 2.3, -4.1)
with yer(7.87, F + 1.9, -3.6, don=-90):
    for i, k in enumerate(("Turuncu", "Petrol", "Kiremit")):
        with yer(-.75 + i * .75, (i % 2) * .15, 0): kutu((0, 0, 0), (.58, .76, .035), "AhsapKoyu", r=.008); kutu((0, 0, .015), (.5, .68, .02), "Krem", r=.002); silindir((0, .02, .025), (0, .02, .03), .17, k, n=32); levha([(-.09, .05), (.09, .05), (.065, -.09), (-.065, -.09)], .008, "Porselen", (0, .02, .035), r=0)
nokta("Kapi", 0, F, 5.2, 180); nokta("Sira", -3.5, F, -1.5, 180)
bitir("Ic")
# Camlar ayrı: saydam çizilir
for e, k, a, b, lo, hi in camlar:
    if e == "x": kutu(((a + b) / 2, (lo + hi) / 2, k), (b - a, hi - lo, .012), "Cam", r=0)
    elif e == "z": kutu((k, (lo + hi) / 2, (a + b) / 2), (.012, hi - lo, b - a), "Cam", r=0)
    else: kutu((k, a + .3, b + .3), (1.36, .5, .008), "Cam", r=0, rot=(-8, 0, 0)); [kutu((k + s * .685, a + .3, b), (.006, .5, .56), "Cam", r=0) for s in (-1, 1)]
bitir("Camlar"); carpisma()

# ================================================================ Eşyalar (taban ortası sıfır noktası)
torna([(0, 0), (.026, 0), (.03, .004), (.036, .02), (.047, .045), (.051, .066), (.051, .070), (.048, .070), (.0435, .045), (.031, .016), (0, .012)], "Turuncu", n=40); boru([(-.046, .055, 0), (-.072, .056, 0), (-.077, .036, 0), (-.058, .02, 0), (-.036, .021, 0)], .0062, "Turuncu", n=10); torna([(.0365, .0215), (.0385, .0215), (.0445, .0375), (.0425, .0375), (.0365, .0215)], "Krem", n=40); bitir("Fincan")
torna([(0, 0), (.04, 0), (.072, .009), (.078, .013), (.076, .015), (.04, .006), (0, .006)], "Porselen", n=40); bitir("Tabak")
torna([(0, 0), (.019, 0), (.023, .004), (.03, .018), (.0325, .04), (.035, .052), (.0335, .054), (.0305, .04), (.027, .018), (0, .009)], "Porselen", n=36); boru([(-.031, .042, 0), (-.05, .044, 0), (-.051, .027, 0), (-.03, .02, 0)], .0042, "Pirinc", n=8); torna([(.0333, .05), (.0355, .05), (.0357, .0545), (.033, .0545), (.0333, .05)], "Pirinc", n=36); [levha([(0, .008), (.006, 0), (0, -.008), (-.006, 0)], .003, ["Kirmizi", "Petrol"][i % 2], (.0322 * math.sin(a), .03, .0322 * math.cos(a)), (8, math.degrees(a), 0), r=0) for i, a in enumerate(np.arange(10) * .6283)]; bitir("TurkFincan")
torna([(0, 0), (.028, 0), (.05, .007), (.053, .01), (.03, .005), (0, .005)], "Porselen", n=36); torna([(.049, .0085), (.053, .0095), (.053, .011), (.049, .0095), (.049, .0085)], "Pirinc", n=36); bitir("TurkTabak")
torna([(0, 0), (.036, 0), (.0365, .004), (.036, .022), (.034, .022), (.034, .006), (0, .006)], "Celik", n=32); torna([(.034, .012), (.04, .012), (.041, .017), (.034, .017), (.034, .012)], "Celik", n=32); boru([(0, .012, -.036), (0, .01, -.06)], .009, "Celik"); boru([(0, .01, -.055), (0, .008, -.09), (0, .004, -.14), (0, .0, -.185)], [.012, .0145, .0135, .016], "AhsapKoyu", n=14); silindir((0, 0, 0), (0, -.016, 0), .012, "Celik"); [boru([(0, -.012, 0), (s * .012, -.018, 0), (s * .014, -.03, 0)], .005, "Celik", n=8) for s in (-1, 1)]; bitir("Kol")
torna([(0, 0), (.03, 0), (.033, .004), (.033, .012), (0, .014)], "Kahve", n=24); bitir("KolKahve")
torna([(0, 0), (.040, 0), (.045, .005), (.046, .03), (.040, .075), (.040, .105), (.043, .112), (.041, .112), (.0375, .105), (.0375, .075), (.043, .03), (.041, .008), (0, .006)], "Celik", n=40); levha([(-.012, 0), (.012, 0), (.004, .014), (-.004, .014)], .012, "Celik", (-.047, .100, 0), (0, 90, 28), r=.003); boru([(.040, .095, 0), (.066, .098, 0), (.071, .07, 0), (.066, .035, 0), (.044, .03, 0)], .0062, "Celik", n=10); bitir("Surahi")
torna([(0, 0), (.036, 0), (.041, .006), (.042, .02), (.034, .05), (.031, .06), (.037, .074), (.0355, .074), (.029, .06), (.032, .05), (.0395, .02), (.038, .008), (0, .006)], "Bakir", n=36); boru([(0, .066, -.034), (0, .076, -.06), (0, .088, -.12), (0, .094, -.2)], [.006, .0075, .0085, .011], "AhsapKoyu", n=12); torna([(.031, .058), (.0335, .058), (.0335, .063), (.031, .063), (.031, .058)], "Pirinc", n=36); bitir("Cezve")
for i in range(5):  # kruvasan, ısırdıkça parçaları gider
    a = math.radians((i - 2) * 33); k = 1 - abs(i - 2) * .22; top((.062 * math.sin(a), .024 * k, .062 * math.cos(a) - .05), (.026 * k + .004, .026 * k, .030 * k + .004), "Kruvasan", 16, rot=(0, math.degrees(a), 0)); [torna([(.0245 * k, -.004), (.0275 * k, 0), (.0245 * k, .004), (.0245 * k, -.004)], "Kurabiye", (.062 * math.sin(a + q), .024 * k, .062 * math.cos(a + q) - .05), rot=(0, math.degrees(a) + 90, 90), n=16) for q in (-.12, .12)]; bitir(f"Kruvasan{i}")
for i in range(3):  # çikolatalı pasta dilimi
    z = (i - 1) * .032; w0, w1 = .012 + i * .014, .026 + i * .014
    for y0, y1, m in ((.0, .02, "Kahve"), (.02, .026, "Krem"), (.026, .046, "Kahve"), (.046, .056, "Kiremit")): levha([(-w0, z - .016), (w0, z - .016), (w1, z + .016), (-w1, z + .016)], y1 - y0, m, (0, (y0 + y1) / 2, 0), (90, 0, 0), r=.001)
    if i == 2: top((0, .064, z), .011, "Kirmizi", 12)
    bitir(f"Kek{i}")
torna([(0, 0), (.999, 0), (1, 0), (1, -.02), (0, -.02)], "Sivi", n=40); o = bitir("Sivi")
print("NOKTA", len(noktalar), "ENGEL", len(engeller)); os.makedirs(os.path.dirname(args[0]), exist_ok=True); aktar(*args[:2])
