"""Fakültenin eşyaları.  blender -b --factory-startup -P mobilya.py -- <Models klasörü>   -> Mobilya.fbx, esya.json
Masa ve sandalyede kullanan kişi -z'de durur, +z'ye bakar. Duvar eşyasının sırtı z = 0'da, yüzü +z'ye bakar."""
import json, math, os, random, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.join(D, "..")]
import bpy, numpy as np, parca as P, palet
from parca import yer, torna, silindir, boru, top, levha, tabela
DILIM = json.load(open(os.path.join(D, "dilim.json"))); ESYA = {}; rnd = random.Random(3)


def k(c, s, m, r=.008, rot=(0, 0, 0), kati=False): P.kutu(c, s, m, r=r, seg=1, rot=rot, kati=kati)
def d(c, en, boy, dilim, don=0, rx=0, isik=False): tabela(c, en, boy, ("#" if isik else "@") + dilim, don=don, rx=rx)
def kati(c, s): P.engeller.append(P._yigin[-1] @ P._mat4(c) @ np.diag([*s, 1.0]))
def otur(x=0, y=0, z=0, don=0, tip="s"): P.nokta(tip, x, y, z, don)


def bitir(ad):
    """parca nesnesini tek malzemeli, köşe renkli hâle getirir."""
    o = P.bitir(ad); boya(o); ESYA[ad] = dict(kati=[[round(float(v), 3) for v in (*M[:3, 3], *np.linalg.norm(M[:3, :3], axis=0))] for M in P.engeller], otur=[[a, *(round(float(v), 3) for v in p)] for a, *p in P.noktalar]); P.engeller.clear(); P.noktalar.clear()


def boya(o):
    me = o.data; ad = [m.name for m in me.materials]; n = len(me.loops); mi = np.empty(len(me.polygons), int); me.polygons.foreach_get("material_index", mi); lt = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_total", lt); ml = np.repeat(mi, lt)
    uv = np.empty(n * 2); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); C = np.ones((n, 4)); b = DILIM["Beyaz"]; cam = np.array([a == "IcCam" for a in ad])
    for i, a in enumerate(ad):
        q = ml == i
        if a[0] in "@#": u0, v0, u1, v1 = DILIM[a[1:]]; uv[q] = uv[q] * (u1 - u0, v1 - v0) + (u0, v0); C[q] = (1, 1, 1, 4 * 16 / 255 if a[0] == "#" else 0)
        elif a != "IcCam": uv[q] = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); C[q] = palet.renk(a)
    me.uv_layers[0].data.foreach_set("uv", uv.ravel()); at = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); at.data.foreach_set("color_srgb", C.ravel().astype(np.float32)); me.color_attributes.active_color = at
    me.materials.clear()
    for m in (["IcMekan", "IcCam"] if cam.any() else ["IcMekan"]): me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set("material_index", cam[mi].astype(int))


def yumusak(n2, ara=3):
    """2B noktalardan geçen yumuşak eğri."""
    P_ = np.array(n2, float); m = len(P_); g = lambda i: P_[min(max(i, 0), m - 1)]; r = []
    for i in range(m - 1):
        for q in range(ara): t = q / ara; a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2); r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(r + [P_[-1]])
def kabuk(yan, en, kalin, renk, bombe=.03, dar=(.82, .8), n=6, ara=2):
    """Kalıplanmış oturak / sırt: yandan görünüş (y, z) noktaları önden arkaya / yukarı; kenarları oturana doğru kıvrılır, uçları daralıp yuvarlanır."""
    import bmesh
    q = yumusak(yan, ara); m = len(q); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); N = N if N[0][0] > 0 else -N   # N: oturana bakan yön
    bm = bmesh.new(); R = [[], []]
    for i in range(m):
        w = en / 2 * min(1, dar[0] + (1 - dar[0]) * math.sin(min(i / 1.6, 1) * math.pi / 2), dar[1] + (1 - dar[1]) * math.sin(min((m - 1 - i) / 1.6, 1) * math.pi / 2))
        for y, isr in ((0, 1), (1, -1)):
            sat = []
            for j in range(n + 1):
                t = j / n * 2 - 1; ince = 1 - .55 * abs(t) ** 6; o = N[i] * (bombe * t * t + isr * kalin / 2 * ince); sat.append(bm.verts.new((t * w, q[i][0] + o[0], q[i][1] + o[1])))
            R[y].append(sat)
    for y in (0, 1):
        for i in range(m - 1):
            for j in range(n): bm.faces.new([R[y][i][j], R[y][i][j + 1], R[y][i + 1][j + 1], R[y][i + 1][j]])
    for i in range(m - 1): [bm.faces.new([R[0][i][j], R[0][i + 1][j], R[1][i + 1][j], R[1][i][j]]) for j in (0, n)]
    for i in (0, m - 1): [bm.faces.new([R[0][i][j], R[0][i][j + 1], R[1][i][j + 1], R[1][i][j]]) for j in range(n)]
    P._ekle(bm, renk)


def monitor(x, y, z, ekran, en=.56, boy=.34, renk="Siyah"):
    cy = y + .135 + boy / 2; k((x, cy, z), (en, boy, .022), renk, .007); k((x, cy - .01, z + .02), (en * .62, boy * .62, .03), "Koyu", .014); d((x, cy + .004, z - .0125), en - .024, boy - .034, ekran, 180, isik=True); k((x, cy - boy / 2 + .008, z - .0118), (.03, .004, .002), "Gri", 0)
    k((x, y + .13, z + .042), (.055, .24, .016), "Koyu", .005, rot=(6, 0, 0)); torna([(0, 0), (.118, 0), (.122, .005), (.11, .012), (0, .015)], "Koyu", (x, y, z + .03), n=14, s=(1, 1, .74)); kati((x, cy, z), (en, boy, .06)); P.nokta("ekran", x, cy + .004, z - .0125)
def klavye(x, y, z, ad="Klavye"): r = "Koyu" if ad == "Klavye" else "AcikGri"; k((x, y + .009, z), (.4, .018, .135), r, .006); d((x, y + .0185, z), .385, .12, ad, 180, -90); top((x + .29, y + .01, z), (.031, .021, .052), "Koyu" if ad == "Klavye" else "Porselen", 10); k((x + .29, y + .029, z + .022), (.006, .006, .016), "Gri", 0)
def masa(en, der, ust, ayak="Koyu", h=.74, on=True):
    """Yuvarlak kenarlı tabla, T ayaklı metal gövde, ön perde, kablo deliği."""
    k((0, h - .016, 0), (en, .032, der), ust, .011); k((0, h - .05, 0), (en - .16, .035, der * .5), "Koyu", 0)
    for s in (-1, 1):
        x = s * (en / 2 - .09); k((x, .022, 0), (.055, .036, der - .05), "AcikGri", .012); k((x, h / 2 - .01, .04), (.042, h - .08, .1), "AcikGri", .01); k((x, h - .045, 0), (.05, .03, der - .1), "AcikGri", .008); [silindir((x, 0, z), (x, .008, z), .02, "Siyah", n=8) for z in (-der / 2 + .06, der / 2 - .06)]
    if on: k((0, h - .24, der / 2 - .07), (en - .24, .32, .016), ayak, .006); k((0, h - .24, der / 2 - .0605), (en - .3, .008, .002), "Gri", 0)
    torna([(.026, 0), (.03, .003), (.018, .003), (.016, 0)], "Siyah", (en / 2 - .16, h, der / 2 - .08), n=10); kati((0, h / 2, 0), (en, h, der))
def sandalye(kumas, tekerli=False):
    if tekerli:
        kabuk([(.455, .235), (.488, .16), (.476, 0), (.482, -.17), (.50, -.215)], .49, .062, kumas, .018); kabuk([(.60, -.2), (.70, -.222), (.86, -.222), (1.02, -.25), (1.07, -.272)], .45, .046, kumas, .05)
        boru([(0, .43, -.02), (0, .425, -.2), (0, .5, -.285), (0, .72, -.27), (0, .84, -.262)], .019, "Koyu", n=6, ara=2); k((0, .43, 0), (.2, .03, .26), "Koyu", .008); silindir((0, .1, 0), (0, .3, 0), .034, "Koyu", n=9); silindir((0, .3, 0), (0, .42, 0), .02, "Krom", n=8); torna([(0, .13), (.045, .125), (.05, .09), (0, .08)], "Koyu", n=10)
        for a in np.arange(5) * 2 * math.pi / 5: sn, cs = math.sin(a), math.cos(a); boru([(.03 * sn, .11, .03 * cs), (.16 * sn, .098, .16 * cs), (.285 * sn, .07, .285 * cs)], [.022, .019, .014], "Koyu", n=5, ara=1); silindir((.285 * sn - .02 * cs, .03, .285 * cs + .02 * sn), (.285 * sn + .02 * cs, .03, .285 * cs - .02 * sn), .03, "Siyah", n=8)
        for s in (-1, 1): boru([(s * .1, .425, .02), (s * .27, .45, .02), (s * .295, .56, .01), (s * .29, .655, -.02)], .014, "Koyu", n=5, ara=2); k((s * .287, .672, -.03), (.065, .026, .25), "Koyu", .011)
    else:
        kabuk([(.418, .222), (.448, .185), (.45, .08), (.438, -.06), (.452, -.165), (.52, -.212), (.66, -.232), (.80, -.258), (.875, -.285)], .45, .013, kumas, .03)
        for s in (-1, 1): boru([(s * .215, .0, .215), (s * .19, .39, .165), (s * .185, .425, .1), (s * .185, .425, -.1), (s * .19, .39, -.17), (s * .22, .0, -.255)], .0115, "Metal", n=6, ara=2); [silindir((s * x, 0, z), (s * x, .022, z), .016, "Siyah", n=6) for x, z in ((.215, .213), (.22, -.253))]
        [silindir((-.185, .423, z), (.185, .423, z), .01, "Metal", n=6) for z in (.09, -.1)]
    kati((0, .31, 0), (.42, .62, .42))   # adım boyundan yüksek: yürürken sandalyeye çıkılmasın
KITAP = ("Kirmizi", "Mavi", "Lacivert", "Yesil", "Turuncu", "Sari", "Mor", "Petrol", "Krem", "AhsapKoyu", "Beyaz", "Koyu", "Pas")
def kitapsira(x0, x1, y, z, der=.2, hm=.29):
    """Rafa dizilmiş gerçek kitaplar: boy, kalınlık ve renk değişken, arada yatan ve eğik duran var."""
    x = x0
    while x < x1 - .03:
        t = rnd.random()
        if t < .07 and x < x1 - .26:
            yy = y
            for _ in range(rnd.randrange(2, 5)): h = rnd.uniform(.022, .04); k((x + .11, yy + h / 2, z), (.21 + rnd.uniform(-.03, .02), h, der * .85), rnd.choice(KITAP), 0, rot=(0, rnd.uniform(-7, 7), 0)); yy += h
            x += .24; continue
        if t < .11: x += rnd.uniform(.04, .1); continue
        w, h = rnd.uniform(.02, .048), rnd.uniform(.62, .95) * hm; dz = rnd.uniform(-.012, .012); r = rnd.choice(KITAP); eg = -rnd.uniform(8, 14) if t > .95 else 0; k((x + w / 2 + (.02 if eg else 0), y + h / 2, z + dz), (w, h, der * rnd.uniform(.8, 1)), r, 0, rot=(0, 0, eg))
        if w > .03: k((x + w / 2 + (.02 if eg else 0), y + h * .74, z + dz + der * .5), (w * .7, h * .14, .004), "Krem" if r not in ("Krem", "Beyaz") else "Kirmizi", 0, rot=(0, 0, eg))
        x += w + .003 + (.045 if eg else 0)
def koli(x, y, z, w, h, t, don=0):
    with yer(x, y, z, don=don): k((0, h / 2, 0), (w, h, t), "Karton", .006); k((0, h + .0005, 0), (.05, .002, t * 1.002), "Krem", 0); [k((0, h * .88, s * (t / 2 + .0005)), (.05, h * .24, .002), "Krem", 0) for s in (-1, 1)]; k((w * .22, h * .45, t / 2 + .001), (w * .34, h * .3, .002), "Beyaz", 0); k((w * .22, h * .5, t / 2 + .002), (w * .26, .008, .002), "Koyu", 0)
def saklama(x, y, z, w, h, t, r, kapak):   # kapaklı plastik kutu
    with yer(x, y, z): k((0, h * .45, 0), (w * .93, h * .9, t * .93), r, .02); k((0, h * .86, 0), (w, h * .06, t), r, .008); k((0, h * .94, 0), (w * 1.02, h * .1, t * 1.02), kapak, .012); [k((s * w * .5, h * .9, 0), (.02, .05, .1), "Koyu", .004) for s in (-1, 1)]; k((0, h * .45, t * .467), (w * .4, h * .28, .003), "Beyaz", 0)
def klasorler(x0, x1, y, z, der=.28):
    x = x0
    while x < x1 - .07: r = rnd.choice(("Lacivert", "Kirmizi", "Yesil", "Koyu", "Turuncu", "Petrol")); k((x + .034, y + .155, z), (.064, .31, der), r, .003); k((x + .034, y + .2, z + der / 2 + .001), (.046, .12, .002), "Beyaz", 0); torna([(.008, 0), (.012, .002)], "Krom", (x + .034, y + .07, z + der / 2 + .001), n=8, rot=(90, 0, 0)); x += .068


SCR = ["E_KodPy", "E_KodC", "E_KodCs", "E_Masa", "E_Term"]
for i, e in enumerate(SCR):   # laboratuvar masası, sandalyesiyle
    masa(1.08, .62, "AhsapAcik", "Lacivert"); monitor(-.08, .74, .13, e); klavye(-.1, .74, -.14); k((.43, .26, .02), (.18, .4, .42), "Siyah", .012); [k((.43, .13 + j * .03, -.192), (.12, .012, .004), "Koyu", 0) for j in range(5)]; k((.43, .4, -.192), (.13, .035, .004), "Koyu", 0); k((.43, .32, -.192), (.1, .008, .004), "IsikMavi", 0)
    with yer(0, 0, -.62, don=rnd.choice((-14, 0, 9))): sandalye("Petrol", True)
    otur(0, 0, -.6, tip="pc"); bitir(f"PcMasa{i}")
masa(1.2, .66, "Beyaz", "AcikGri"); k((0, 1.04, .12), (.62, .4, .03), "Porselen", .012); d((0, 1.07, .1035), .59, .33, "E_Mac", 180, isik=True); kati((0, 1.05, .12), (.62, .42, .06)); P.nokta("ekran", 0, 1.07, .1035); k((0, .82, .15), (.16, .2, .015), "Metal", 0, rot=(14, 0, 0)); k((0, .745, .14), (.2, .012, .18), "Metal", 0); klavye(0, .74, -.14, "KlavyeMac")
with yer(0, 0, -.62): sandalye("Turuncu", True)
otur(0, 0, -.6, tip="pc"); bitir("MacMasa")
masa(1.4, .7, "Ahsap", "Koyu"); monitor(-.25, .74, .14, "E_Masa"); monitor(.36, .74, .16, "E_KodCs"); klavye(-.2, .74, -.12); k((.55, .765, -.16), (.2, .05, .28), "Krem", 0); torna([(0, .74), (.036, .74), (.04, .83), (.034, .83), (.03, .76), (0, .76)], "Turuncu", (-.6, 0, -.1), n=12); k((-.5, .32, .02), (.34, .54, .5), "AcikGri", .01); [k((-.5, .145 + i * .172, -.236), (.32, .16, .014), "Beyaz", .005) or k((-.5, .185 + i * .172, -.25), (.12, .014, .018), "Koyu", .004) for i in range(3)]; [silindir((-.5 + x, 0, .02 + z), (-.5 + x, .05, .02 + z), .022, "Siyah", n=7) for x in (-.12, .12) for z in (-.18, .18)]
with yer(0, 0, -.68): sandalye("Siyah", True)
otur(0, 0, -.66, tip="pc"); bitir("OfisMasa")
masa(1.5, .72, "AhsapKoyu", "AhsapKoyu"); k((0, .4, .33), (1.42, .66, .02), "AhsapKoyu", 0); monitor(-.35, .74, .14, "E_Masa"); klavye(-.35, .74, -.14); k((.3, .75, -.08), (.21, .01, .3), "Beyaz", 0); silindir((.52, .74, .1), (.52, .84, .1), .035, "Koyu", n=10); [silindir((.52, .78, .1), (.52 + dx, .9, .1 + dz), .004, c, n=5) for dx, dz, c in ((.02, .01, "Kirmizi"), (-.02, 0, "Mavi"), (0, -.02, "Sari"))]
with yer(0, 0, -.7): sandalye("Siyah", True)
otur(0, 0, -.68, tip="pc"); bitir("OgretmenMasa")
masa(1.9, .85, "AhsapKoyu", "AhsapKoyu"); k((0, .38, .4), (1.8, .7, .03), "AhsapKoyu", .01); monitor(-.5, .74, .16, "E_Masa"); klavye(-.5, .74, -.14); k((.35, .775, .1), (.3, .07, .22), "Karton", 0); k((.1, .79, .3), (.34, .09, .03), "Metal", .01); d((.1, .79, .316), .3, .06, "T_209", 0)
with yer(0, 0, -.8): k((0, .5, 0), (.6, .13, .56), "Siyah", .04); k((0, .88, -.26), (.58, .78, .13), "Siyah", .05, rot=(-9, 0, 0)); [k((s * .31, .68, 0), (.07, .06, .4), "AhsapKoyu", .02) for s in (-1, 1)]; silindir((0, .08, 0), (0, .45, 0), .035, "Krom", n=8); [k((.15 * math.sin(a), .06, .15 * math.cos(a)), (.05, .035, .32), "Krom", 0, rot=(0, math.degrees(a), 0)) for a in np.arange(5) * 2 * math.pi / 5]; kati((0, .4, 0), (.6, .8, .6))
otur(0, 0, -.78, tip="pc"); bitir("BaskanMasa")
for i, r in enumerate(("Mavi", "Turuncu")):   # ikili sıra
    masa(1.2, .45, "AhsapAcik", "Koyu"); k((0, .56, .02), (1.1, .015, .3), "Koyu", 0)
    if i: k((-.3, .748, .02), (.2, .012, .28), "Beyaz", 0, rot=(0, 7, 0)); k((.3, .752, 0), (.16, .02, .22), "Kirmizi", 0, rot=(0, -9, 0))
    else: k((.28, .75, .0), (.3, .016, .21), "Gri", .004); k((.28, .85, .115), (.3, .2, .012), "Gri", 0, rot=(-14, 180, 0)); d((.28, .853, .106), .27, .17, "E_KodC", 180, 14, isik=True)
    for s in (-1, 1):
        with yer(s * .3, 0, -.46): sandalye(r); otur(0, 0, .02)
    bitir(f"Sira{i}")
for i, r in enumerate(("Mavi", "Petrol", "Turuncu")): sandalye(r); otur(0, 0, .02); bitir(f"Sandalye{i}")
sandalye("Siyah", True); otur(0, 0, .02); bitir("SandalyeTeker")
# tahtalar, perde
for i, t in enumerate(("Hash", "Mimari", "Mantik", "Karma")): k((0, 1.5, .02), (3.06, 1.26, .035), "Metal", .008); d((0, 1.5, .039), 3.0, 1.2, "W_" + t); k((0, .85, .06), (2.2, .02, .08), "Metal", 0); [k((-.8 + j * .2, .87, .06), (.1, .018, .018), c, 0) for j, c in enumerate(("Mavi", "Kirmizi", "Siyah"))]; k((.7, .885, .06), (.13, .05, .05), "Koyu", 0); bitir(f"Tahta{i}")
for i, t in enumerate(("Agac", "Sinir", "Dongu", "Grafik")): k((0, 2.52, .1), (2.3, .09, .09), "Beyaz", .02); k((0, 1.72, .09), (2.2, 1.52, .01), "Siyah", 0); d((0, 1.75, .097), 2.1, 1.31, "S_" + t, isik=True); k((0, .95, .09), (2.24, .03, .03), "Gri", 0); bitir(f"Perde{i}")
k((0, -.12, 0), (.03, .24, .03), "Metal", 0); k((0, -.29, 0), (.34, .12, .28), "Beyaz", .02); k((0, -.29, -.142), (.07, .07, .01), "IsikMavi", 0); bitir("Projektor")
# lamba ve tavan
k((0, -.008, 0), (1.2, .016, .3), "Pervaz", 0); k((0, -.018, 0), (1.12, .006, .23), "Isik", 0); bitir("Lamba")
k((0, 2.62, .11), (.86, .29, .2), "Porselen", .035); k((0, 2.5, .185), (.76, .03, .05), "Koyu", .006, rot=(35, 0, 0)); k((0, 2.52, .213), (.78, .045, .008), "Porselen", .003, rot=(-28, 0, 0)); k((.33, 2.6, .211), (.05, .012, .003), "IsikYesil", 0); bitir("Klima")
# dolaplar
k((0, .97, .21), (.9, 1.86, .41), "Gri", .008); k((0, .02, .21), (.84, .04, .36), "Koyu", 0); [k((s * .2235, .97, .424), (.437, 1.82, .016), "AcikGri", .006) for s in (-1, 1)]; [k((s * .055, 1.0, .445), (.018, .2, .022), "Koyu", .006) for s in (-1, 1)]; [k((s * .2235, y - i * .03, .433), (.24, .01, .004), "Koyu", 0) for s in (-1, 1) for y in (1.76, .3) for i in range(4)]; k((-.2235, 1.5, .434), (.14, .07, .004), "Beyaz", 0); koli(.2, 1.9, .21, .4, .24, .3, 5); kati((0, .95, .22), (.9, 1.9, .44)); bitir("Dolap")
k((0, 1.0, .012), (.98, 1.98, .018), "AhsapKoyu", 0); [k((s * .487, 1.0, .16), (.028, 2.0, .31), "Ahsap", .005) for s in (-1, 1)]; [k((0, .06 + i * .383, .16), (.95, .024, .3), "Ahsap", .003) for i in range(6)]; k((0, .025, .28), (.95, .05, .02), "AhsapKoyu", 0)
for i in range(5): kitapsira(-.465, .465, .073 + i * .383, .165)
kati((0, 1.0, .16), (1.0, 2.0, .32)); bitir("Kitaplik")
k((0, .9, .25), (1.8, 1.8, .46), "Lacivert", .008)
for i in range(6):
    for j in range(2): x = -.75 + i * .3; y = .47 + j * .87; k((x, y, .484), (.285, .85, .012), ["Mavi", "Turuncu", "Petrol"][(i + j) % 3], .004); k((x + .1, y, .495), (.02, .06, .015), "Krom", 0); [k((x, y + .3 - q * .03, .491), (.14, .008, .003), "Koyu", 0) for q in range(3)]
kati((0, .9, .25), (1.8, 1.8, .5)); bitir("Dolaplar")
# oturma
[k((0, .43, -.14 + i * .108), (1.5, .036, .096), "Ahsap", .012) for i in range(4)]; [k((0, .62 + i * .13, -.2 - i * .022), (1.5, .11, .03), "Ahsap", .012, rot=(-9, 0, 0)) for i in range(2)]; [k((s * .6, .2, 0), (.05, .41, .4), "Koyu", 0) or k((s * .6, .55, -.19), (.05, .35, .03), "Koyu", 0, rot=(-9, 0, 0)) for s in (-1, 1)]; kati((0, .23, 0), (1.5, .46, .44)); [otur(x, -.02, .02) for x in (-.45, .15)]; bitir("Bank")
for ad, r, r2 in (("Kanepe", "Petrol", "Turuncu"), ("KanepeLaci", "Lacivert", "Sari")): k((0, .24, 0), (1.9, .28, .78), r, .04); [k((s * .45, .42, .04), (.88, .16, .66), r, .045) for s in (-1, 1)]; k((0, .62, -.32), (1.9, .55, .2), r, .06, rot=(-8, 0, 0)); [k((s * .93, .42, 0), (.18, .42, .78), r, .05) for s in (-1, 1)]; k((.6, .62, -.14), (.36, .34, .1), r2, .04, rot=(-20, -12, 0)); kati((0, .25, 0), (1.95, .5, .8)); kati((0, .62, -.32), (1.95, .6, .2)); [otur(x, .02, .06) for x in (-.45, .4)]; bitir(ad)
k((0, .38, 0), (1.0, .04, .55), "Ahsap", .012); [k((x, .18, z), (.04, .36, .04), "Koyu", 0) for x in (-.45, .45) for z in (-.22, .22)]; k((.2, .41, .05), (.21, .012, .29), "Mavi", 0, rot=(0, 20, 0)); k((-.2, .41, -.06), (.21, .02, .29), "Kirmizi", 0, rot=(0, -30, 0)); kati((0, .2, 0), (1.0, .4, .55)); bitir("Sehpa")
# saksı
torna([(0, 0), (.17, 0), (.22, .42), (.24, .42), (.24, .46), (.2, .46), (.2, .42), (0, .42)], "Saksi", n=14); torna([(0, .425), (.2, .425)], "Toprak", n=12)
for i in range(11):
    a = i * 2.4; e = .55 + .35 * math.sin(i * 1.7) ** 2; h = .75 + (i * 37 % 10) * .055; c, s = math.cos(a), math.sin(a); boru([(c * .03, .42, s * .03), (c * .1, h * .8, s * .1), (c * .24 * e, h + .12, s * .24 * e)], .008, "Yaprak", n=4, ara=2)
    with yer(c * .24 * e, h + .1, s * .24 * e, don=math.degrees(math.atan2(c, s))): levha([(0, -.03), (.085, .1), (.06, .25), (0, .36), (-.06, .25), (-.085, .1)], .006, "Yaprak" if i % 3 else "YaprakAcik", rot=(38 + i * 13 % 34, 0, 0), r=0)
kati((0, .3, 0), (.42, .6, .42)); bitir("Bitki")
torna([(0, 0), (.13, 0), (.15, .4), (.155, .4), (.155, .42), (.14, .42), (.12, .03), (0, .03)], "Koyu", n=12); bitir("Cop")
for i, r in enumerate((("Mavi", .0), ("Yesil", .36), ("Sari", .72))): k((r[1] - .36, .38, .17), (.33, .76, .32), r[0], .02); k((r[1] - .36, .62, .334), (.2, .06, .01), "Siyah", 0)
kati((0, .38, .17), (1.06, .76, .34)); bitir("Geridonusum")
# duvar eşyaları
k((0, 1.5, .02), (2.04, 1.04, .035), "AhsapKoyu", .006); d((0, 1.5, .0385), 1.96, .96, "Pano"); bitir("Pano")
for i, a in enumerate(("Hack", "Sergi", "Robot", "Git", "Sessiz", "Bug")): k((0, 1.55, .008), (.6, .84, .014), "Koyu", 0); d((0, 1.55, .016), .57, .81, "A_" + a); bitir(f"Afis{i}")
k((0, 1.55, .012), (.94, .66, .022), "AhsapKoyu", 0); d((0, 1.55, .024), .86, .58, "Tablo"); bitir("Tablo")
k((0, 1.55, .02), (1.66, 1.46, .035), "Metal", .006); d((0, 1.55, .039), 1.6, 1.4, "Rehber"); bitir("Rehber")
torna([(0, 0), (.17, 0), (.17, .03), (.155, .035)], "Siyah", (0, 2.3, 0), n=20, rot=(90, 0, 0)); d((0, 2.3, .036), .29, .29, "Saat"); bitir("Saat")
silindir((0, .55, .1), (0, .98, .1), .068, "Kirmizi", n=12, r=.02); silindir((0, .98, .1), (0, 1.05, .1), .025, "Siyah", n=8); boru([(0, 1.03, .1), (.09, 1.0, .1), (.09, .75, .12)], .01, "Siyah", n=5, ara=3); k((0, 1.45, .006), (.2, .2, .008), "Kirmizi", 0); k((0, .8, .02), (.12, .05, .04), "Koyu", 0); bitir("Yangin")
k((0, 0, 0), (.48, .17, .035), "Beyaz", 0); d((0, 0, .0185), .46, .153, "Cikis", isik=True); d((0, 0, -.0185), .46, .153, "Cikis", 180, isik=True); [silindir((s * .18, .08, 0), (s * .18, .3, 0), .005, "Metal", n=5) for s in (-1, 1)]; bitir("Cikis")
for i in range(3): k((0, 2.0, .012), (1.12, .36, .02), "Lacivert", 0); d((0, 2.0, .0235), 1.1, .353, f"Kat{i}"); bitir(f"KatNo{i}")
k((0, 0, .025), (4.9, .62, .04), "Lacivert", .008); d((0, 0, .046), 4.8, .56, "Baslik"); bitir("Baslik")
k((0, .92, .38), (.95, 1.84, .74), "Lacivert", .02); d((0, .95, .752), .88, 1.6, "Otomat", isik=True); kati((0, .92, .38), (.95, 1.84, .76)); bitir("Otomat")
# mantık ve devre masaları
for ad in ("Mantik", "Devre"):
    masa(1.7, .75, "AcikGri", "Koyu"); k((0, 1.12, .3), (1.7, .03, .22), "AcikGri", 0); [k((s * .83, .93, .3), (.03, .38, .2), "Koyu", 0) for s in (-1, 1)]
    for s in (-1, 1):
        if ad == "Mantik": k((s * .42, .775, -.08), (.42, .07, .3), "Krem", .01); d((s * .42, .8115, -.08), .38, .26, "Devre", 180, -90); [k((s * .42 - .15 + j * .05, .815, -.205), (.018, .02, .025), "Kirmizi" if j % 3 else "Siyah", 0) for j in range(7)]; k((s * .42, 1.2, .3), (.3, .13, .16), "Mavi", .008); [k((s * .42 - .1 + j * .05, 1.2, .218), (.02, .02, .005), "IsikKirmizi" if j % 2 else "IsikYesil", 0) for j in range(5)]
        else: k((s * .42, 1.22, .28), (.34, .18, .2), "Koyu", .01); d((s * .42 - .05, 1.225, .1785), .19, .14, "E_Osil", 180, isik=True); [silindir((s * .42 + .1 + j % 2 * .04, 1.18 + j // 2 * .05, .18), (s * .42 + .1 + j % 2 * .04, 1.18 + j // 2 * .05, .165), .012, "Metal", n=6) for j in range(4)]; d((s * .42, .746, -.12), .26, .16, "Devre", 180, -90); k((s * .1, .83, .1), (.16, .15, .22), "Turuncu", .008); k((s * .1, .86, -.012), (.1, .04, .004), "IsikYesil", 0)
        with yer(s * .42, 0, -.62): torna([(0, .56), (.17, .56), (.18, .58), (.17, .61), (0, .61)], "Siyah", n=12); silindir((0, .05, 0), (0, .56, 0), .022, "Metal", n=7); [k((0, .03, 0), (.42, .03, .04), "Koyu", 0, rot=(0, a, 0)) for a in (0, 90)]; otur(0, .12, .02); kati((0, .3, 0), (.32, .6, .32))
    bitir(ad + "Masa")
# sunucu
k((0, 1.0, .45), (.62, 2.0, .9), "Siyah", .01); d((0, 1.0, .9015), .54, 1.86, "Sunucu", isik=True); kati((0, 1.0, .45), (.62, 2.0, .9)); bitir("Sunucu")
k((0, .35, .4), (.7, .7, .78), "AcikGri", .01); k((0, .55, .38), (.75, .06, .8), "Koyu", 0); k((0, 1.05, .42), (.72, .62, .68), "Beyaz", .02); k((0, 1.4, .42), (.7, .08, .66), "Koyu", .015); k((.26, 1.33, .82), (.26, .03, .2), "Koyu", 0, rot=(28, 0, 0)); k((.24, 1.36, .82), (.16, .01, .1), "IsikMavi", 0, rot=(28, 0, 0)); kati((0, .7, .4), (.75, 1.4, .8)); bitir("Fotokopi")
# toplantı
for ad, r in (("ToplantiMasa", "AhsapKoyu"), ("EtutMasa", "AhsapAcik")): k((0, .725, 0), (1.6, .04, 1.1), r, .012); [k((s * .5, .35, 0), (.07, .7, .6), "Koyu", 0) for s in (-1, 1)]; k((-.3, .752, .2), (.21, .012, .3), "Beyaz", 0, rot=(0, 15, 0)); k((.4, .752, -.25), (.21, .02, .3), "Mavi", 0, rot=(0, -20, 0)); kati((0, .37, 0), (1.6, .74, 1.1)); [exec("with yer(x, 0, z, don=a): sandalye('Siyah' if ad[0] == 'T' else 'Petrol', ad[0] == 'T'); otur(0, 0, .02)") for x, z, a in ((-.4, -.78, 0), (.4, -.78, 0), (-.4, .78, 180), (.4, .78, 180))]; bitir(ad)
torna([(0, .72), (.42, .72), (.44, .735), (.43, .75), (0, .75)], "Krem", n=22); silindir((0, .03, 0), (0, .72, 0), .035, "Koyu", n=8); torna([(0, 0), (.24, 0), (.24, .02), (0, .04)], "Koyu", n=14); torna([(0, .75), (.03, .75), (.036, .82), (.03, .82), (.025, .76), (0, .76)], "Porselen", (.18, 0, .1), n=10); kati((0, .37, 0), (.7, .74, .7)); [exec("with yer(math.sin(a) * .72, 0, math.cos(a) * .72, don=math.degrees(a) + 180): sandalye(c); otur(0, 0, .02)") for a, c in ((0, "Turuncu"), (math.pi / 2, "Petrol"), (math.pi, "Turuncu"), (-math.pi / 2, "Petrol"))]; bitir("KantinMasa")
k((0, .5, 0), (3.56, .98, .56), "AhsapKoyu", .008); [k((-1.72 + i * .1721, .54, .29), (.12, .86, .025), "Ahsap", .006) for i in range(21)]; k((0, .05, .285), (3.6, .1, .03), "Koyu", 0); k((0, 1.02, 0), (3.72, .055, .72), "Mermer", .016)
# cam vitrin: içinde tepsiler, poğaça, kurabiye, dilim pasta
[k((-.9 + s * .67, 1.24, .05), (.02, .38, .44), "Metal", .004) for s in (-1, 1)]; k((-.9, 1.43, .02), (1.36, .02, .4), "Metal", .006); [k((-.9, y, .04), (1.3, .012, .36), "Krom", 0) for y in (1.06, 1.25)]; tabela((-.9, 1.235, .262), 1.32, .37, "IcCam")
for j in range(9): x = -1.47 + j * .142; top((x, 1.095, .1), (.052, .032, .042), "Karton", 8); top((x, 1.095, -.02), (.05, .03, .04), "Pas" if j % 2 else "Karton", 8); (levha([(-.05, 0), (.05, 0), (0, .1)], .05, "Krem", (x, 1.262, .08), (90, 0, 0), r=0) or k((x, 1.292, .05), (.03, .012, .03), "Kirmizi", 0)) if j % 2 else torna([(0, 0), (.045, 0), (.05, .02), (.02, .03), (0, .022)], "AhsapAcik", (x, 1.258, .08), n=9)
# kahve makinesi
k((1.2, 1.24, -.04), (.62, .36, .42), "Metal", .03); k((1.2, 1.44, -.04), (.56, .03, .36), "Koyu", .008); k((1.2, 1.09, .2), (.56, .05, .2), "Koyu", .008); [k((1.2, 1.117, .13 + i * .035), (.52, .004, .012), "Krom", 0) for i in range(5)]
for s in (-1, 1): silindir((1.2 + s * .14, 1.2, .2), (1.2 + s * .14, 1.27, .2), .04, "Krom", n=12); boru([(1.2 + s * .14, 1.2, .2), (1.2 + s * .14, 1.19, .3), (1.2 + s * .14, 1.185, .36)], .013, "Siyah", n=6, ara=2); torna([(0, 0), (.028, 0), (.036, .06), (.031, .06), (.024, .008), (0, .008)], "Porselen", (1.2 + s * .14, 1.12, .2), n=10)
[torna([(0, 0), (.026, 0), (.034, .055), (.029, .055), (0, .05)], "Porselen", (1.02 + (i % 4) * .115, 1.455 + (i // 4) * .05, -.04), n=9) for i in range(7)]; k((1.4, 1.35, .172), (.12, .06, .004), "IsikMavi", 0)
# yazarkasa, kaşık kabı, peçete
k((.3, 1.09, .06), (.34, .09, .3), "Koyu", .012); k((.3, 1.23, .1), (.3, .19, .02), "Siyah", .008, rot=(-16, 0, 0)); d((.3, 1.235, .087), .26, .15, "E_Masa", 180, 16, isik=True); silindir((.3, 1.13, .1), (.3, 1.18, .1), .02, "Koyu", n=7); torna([(0, 0), (.05, 0), (.055, .11), (.05, .11), (.045, .01), (0, .01)], "Krom", (.7, 1.048, .12), n=12); [silindir((.7, 1.06, .12), (.7 + dx, 1.2, .12 + dz), .004, "Krom", n=5) for dx, dz in ((.03, .01), (-.03, .02), (.0, -.03), (.02, -.02))]; k((.55, 1.09, .16), (.12, .09, .1), "Beyaz", .008)
kati((0, .52, 0), (3.6, 1.05, .65)); bitir("Tezgah")
k((0, 0, .02), (2.1, .95, .03), "AhsapKoyu", 0); d((0, 0, .037), 2.04, .9, "Menu", isik=False); bitir("Menu")
k((0, .95, .32), (.72, 1.9, .62), "Beyaz", .02); k((0, 1.0, .632), (.6, 1.5, .01), "CamKoyu", 0); [k((x, .45 + r * .34, .64), (.07, .18, .01), c, 0) for r in range(4) for x, c in zip((-.2, -.1, 0, .1, .2), rnd.sample(["Kirmizi", "Turuncu", "Yesil", "Mavi", "Sari", "Porselen"], 5))]; kati((0, .95, .32), (.72, 1.9, .64)); bitir("Buzdolabi")
# WC
k((-.5, 1.05, .75), (.03, 1.9, 1.5), "Mavi", 0); k((.5, 1.05, .75), (.03, 1.9, 1.5), "Mavi", 0); k((-.38, 1.05, 1.5), (.26, 1.9, .03), "Mavi", 0); k((.38, 1.05, 1.5), (.26, 1.9, .03), "Mavi", 0)
with yer(-.25, 0, 1.5, don=-62): k((.25, 1.05, 0), (.5, 1.86, .025), "Mavi", 0)
torna([(0, 0), (.13, 0), (.11, .2), (.19, .36), (.2, .4), (.15, .4), (.1, .3), (0, .28)], "Porselen", (0, 0, .45), n=16, s=(1, 1, 1.25)); k((0, .6, .1), (.4, .38, .18), "Porselen", .03); kati((0, .3, .35), (.42, .6, .7)); [kati((s * .5, 1.05, .75), (.04, 1.9, 1.5)) for s in (-1, 1)]; otur(0, -.04, .42); bitir("WcKabin")
k((0, .84, .26), (1.5, .06, .5), "Mermer", .01); [torna([(0, .8), (.1, .82), (.17, .875), (.185, .875), (.12, .8), (0, .78)], "Porselen", (x, 0, .27), n=16) or boru([(x, .87, .07), (x, 1.02, .08), (x, 1.02, .18)], .012, "Krom", n=6, ara=3) for x in (-.38, .38)]; k((0, 1.5, .012), (1.5, .8, .02), "Ayna", 0); [k((s * .7, .4, .24), (.04, .8, .4), "Koyu", 0) for s in (-1, 1)]; kati((0, .44, .26), (1.5, .88, .5)); bitir("Lavabo")
# depo
[k((s * .585, 1.0, z), (.035, 2.0, .035), "AcikGri", .004) for s in (-1, 1) for z in (.03, .43)]; [k((s * .604, .12 + j * .12, .43), (.002, .05, .012), "Koyu", 0) for s in (-1, 1) for j in range(15)]; [k((0, 1.0, .012), (2.18, .022, .006), "Gri", 0, rot=(0, 0, a)) for a in (58, -58)]
for i in range(4):
    y = .16 + i * .55; k((0, y, .23), (1.16, .02, .44), "AcikGri", .003); [k((0, y - .012, z), (1.16, .045, .016), "Gri", 0) for z in (.02, .44)]; y += .011
    if i == 0: koli(-.32, y, .23, .44, .34, .36, 3); koli(.24, y, .23, .5, .28, .36, -4); koli(.2, y + .28, .22, .34, .17, .3, 8)
    elif i == 1: klasorler(-.55, .06, y, .22); saklama(.32, y, .23, .42, .3, .34, "CamKoyu", "Mavi")
    elif i == 2: saklama(-.33, y, .23, .42, .3, .34, "Gri", "Turuncu"); koli(.12, y, .23, .32, .3, .32, 6); koli(.41, y, .24, .24, .22, .28, -3)
    else: koli(-.36, y, .22, .38, .26, .34, -5); klasorler(-.1, .3, y, .22); saklama(.44, y, .23, .24, .2, .3, "CamKoyu", "Mavi")
kati((0, 1.0, .23), (1.2, 2.0, .46)); bitir("Raf")
[k((x, y, z), (s, s * .8, s), "Karton", .006, rot=(0, a, 0)) or k((x, y + s * .401, z), (s * .16, .004, s * .98), "Krem", 0, rot=(0, a, 0)) for x, y, z, s, a in ((0, .24, 0, .6, 4), (.05, .66, .02, .45, -14), (.62, .2, .05, .5, 24))]; kati((.2, .4, 0), (1.1, .8, .6)); bitir("Koliler")
torna([(0, 0), (.14, 0), (.17, .28), (.18, .28), (.18, .3), (.16, .3), (.13, .03), (0, .03)], "Sari", n=12); silindir((.05, .05, 0), (.28, 1.35, .05), .013, "Ahsap", n=6); top((.04, .1, 0), (.12, .06, .1), "Beyaz", 8); kati((0, .15, 0), (.36, .3, .36)); bitir("Paspas")
# yapay zekâ lab: robotlar ve ekran kartı makinesi
k((0, .16, 0), (.5, .1, .62), "Turuncu", .03); [silindir((s * .25, .12, z), (s * .33, .12, z), .12, "Siyah", n=14) for s in (-1, 1) for z in (-.2, .2)]; k((0, .32, -.05), (.3, .22, .3), "Porselen", .03); silindir((0, .42, 0), (0, .62, 0), .03, "Metal", n=8); k((0, .72, 0), (.3, .2, .2), "Porselen", .05); [k((s * .07, .73, .1), (.06, .06, .01), "IsikMavi", 0) for s in (-1, 1)]; silindir((0, .82, 0), (0, .92, 0), .006, "Koyu", n=5); top((0, .93, 0), .022, "IsikKirmizi", 8); kati((0, .4, 0), (.6, .8, .62)); bitir("Robot")
silindir((0, 0, 0), (0, .12, 0), .2, "Sari", n=18); silindir((0, .12, 0), (0, .3, 0), .1, "Sari", n=14); boru([(0, .3, 0), (0, .75, -.1), (0, 1.15, -.25)], .075, "Sari", n=10, ara=3); top((0, 1.18, -.26), .11, "Koyu", 12); boru([(0, 1.18, -.26), (0, 1.3, .1), (0, 1.22, .5)], .055, "Sari", n=10, ara=3); top((0, 1.2, .52), .08, "Koyu", 10); [k((s * .05, 1.08, .55), (.02, .18, .05), "Metal", 0, rot=(0, 0, s * 9)) for s in (-1, 1)]; kati((0, .6, 0), (.45, 1.2, .5)); bitir("RobotKol")
# proje lab: üç boyutlu yazıcı, lehim
masa(1.6, .75, "Ahsap", "Koyu"); [k((-.4 + dx, .97, .05 + dz), (.03, .45, .03), "Koyu", 0) for dx in (-.2, .2) for dz in (-.2, .2)]; k((-.4, .76, .05), (.44, .04, .44), "Koyu", 0); k((-.4, 1.2, .05), (.44, .04, .44), "Koyu", 0); k((-.4, 1.0, .05), (.42, .02, .03), "Metal", 0); k((-.35, .97, .04), (.07, .08, .06), "Turuncu", 0); torna([(0, .78), (.07, .78), (.05, .86), (.08, .92), (0, .92)], "IsikMavi", (-.4, 0, .05), n=10); d((.3, .746, -.05), .3, .2, "Devre", 180, -90); k((.55, .8, .2), (.14, .12, .12), "Mavi", .01); boru([(.55, .86, .15), (.5, .95, .0), (.42, .8, -.1)], .007, "Siyah", n=5, ara=3); torna([(0, .74), (.06, .74), (.06, .78), (0, .78)], "Kirmizi", (.12, 0, .22), n=10); [exec("with yer(x, 0, -.64, don=a): sandalye('Turuncu', True); otur(0, 0, .02)") for x, a in ((-.4, 5), (.4, -8))]; bitir("ProjeMasa")
k((0, .55, 0), (.6, 1.1, .5), "Ahsap", .01); k((0, 1.12, -.02), (.66, .04, .52), "AhsapKoyu", 0, rot=(10, 0, 0)); d((0, .62, .252), .5, .117, "T_Z03", 0); silindir((.18, 1.12, .12), (.12, 1.4, .02), .008, "Koyu", n=5); top((.12, 1.41, .02), .022, "Koyu", 8); kati((0, .55, 0), (.6, 1.1, .5)); bitir("Kursu")
# amfi sırası: 3.2 m, dört kişi
k((0, .72, .1), (3.2, .035, .36), "AhsapAcik", .006); k((0, .42, .26), (3.2, .58, .025), "AhsapKoyu", 0); [k((x, .36, .1), (.04, .7, .3), "Koyu", 0) for x in (-1.58, 0, 1.58)]; kati((0, .37, .14), (3.2, .74, .3))
for i in range(4):
    x = -1.2 + i * .8
    with yer(x, 0, -.36): kabuk([(.42, .2), (.452, .15), (.448, 0), (.45, -.13), (.5, -.19), (.66, -.215), (.86, -.255), (.93, -.28)], .5, .035, "Mavi", .03, n=5)
    k((x, .22, -.42), (.05, .42, .09), "Koyu", .01); k((x, .02, -.42), (.12, .03, .24), "Koyu", .008); otur(x, 0, -.38)
kati((0, .23, -.4), (3.1, .46, .4)); bitir("AmfiSira")
# kapılar: menteşe x = 0'da, kanat +x yönünde, 1 m x 2.1 m (oyunda ölçeklenir)
k((.5, 1.05, 0), (.99, 2.09, .045), "Ahsap", .005); [k((.74, 1.45, s * .0235), (.16, .82, .004), "CamKoyu", 0) or k((.5, .16, s * .0235), (.92, .22, .003), "Metal", 0) or k((.92, 1.02, s * .03), (.05, .2, .015), "Metal", 0) or boru([(.92, 1.04, s * .03), (.92, 1.04, s * .07), (.8, 1.04, s * .07)], .01, "Krom", n=6, ara=2) for s in (-1, 1)]; bitir("KapiOda")
for ad, r in (("KapiAhsapCam", "AhsapKoyu"), ("KapiCam", "Metal")):
    [k((x, 1.05, 0), (.08, 2.1, .05), r, 0) for x in (.04, .96)]; [k((.5, y, 0), (.84, h, .05), r, 0) for y, h in ((2.06, .08), (.05, .1))]; alt = .1
    if ad == "KapiAhsapCam": k((.5, .5, 0), (.84, .8, .035), "Ahsap", 0); alt = .9
    [k((.88, 1.1, s * .06), (.03, .5, .03), "Krom", 0) or k((.88, y, s * .035), (.02, .02, .05), "Krom", 0) for s in (-1, 1) for y in ((.9), )]; tabela((.5, (alt + 2.02) / 2, 0), .84, 2.02 - alt, "IcCam"); bitir(ad)

M = sys.argv[sys.argv.index("--") + 1]; P.aktar(os.path.join(M, "Mobilya.fbx")); json.dump(ESYA, open(os.path.join(D, "esya.json"), "w"), separators=(",", ":"))
print("ESYA", len(ESYA), "toplam ucgen", sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in P.nesneler))
if "--bak" in sys.argv:   # görüntü: bütün eşyalar yan yana
    from mathutils import Vector
    T = bpy.data.images.load(sys.argv[sys.argv.index("--bak") + 2]); m = bpy.data.materials["IcMekan"]; m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = T; a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(a.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs[0]); m.use_backface_culling = True
    X = Y = 0; sat = 0
    for o in P.nesneler:
        w, h = max(o.dimensions.x, .6), max(o.dimensions.y, .5); lo = [min(v[i] for v in o.bound_box) for i in range(3)]
        if X + w > 19: X = 0; Y += sat + 1.5; sat = 0
        o.location = (X - lo[0], Y - lo[1], 0); X += w + .35; sat = max(sat, h)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.7, .78, .9, 1); g = bpy.data.lights.new("g", "SUN"); g.energy = 2.4; go = bpy.data.objects.new("g", g); go.rotation_euler = (.7, .1, 2.6); sc.collection.objects.link(go)
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 20; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 1900, 1500
    hd = Vector((9.5, Y / 2, .6)); co.location = hd + Vector((0, 26 * (1 if "--arka" not in sys.argv else -1), 24)); co.rotation_euler = (hd - co.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = sys.argv[sys.argv.index("--bak") + 1]; bpy.ops.render.render(write_still=True)
