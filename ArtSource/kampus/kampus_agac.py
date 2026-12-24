"""Kampüs ağaçları. blender -b --factory-startup -P kampus_agac.py -- [--fbx yol.fbx] [--bak yol.png]
Her tür için birkaç varyant (biber_0, biber_1 ...), her varyant üç düzey: <ad>_L0 yakın, <ad>_L1 orta, <ad>_L2 uzak (çapraz iki kart; dokusu --kart ile L1'den çekilir).
Yaprak kartlarının normalleri tepe merkezinden dışa bakar, ışık yumuşak yayılır. Köşe rengi: R = rüzgarda salınım, G = gölge (iç / alt koyu)."""
import bpy, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(D, "../../Assets/KAOS/Features/Kampus/Textures"); A = sys.argv[sys.argv.index("--") + 1:]; al = lambda k: A[A.index(k) + 1] if k in A else None
bpy.ops.wm.read_factory_settings(use_empty=True); rr = random.Random(1); V = Vector
KUTU = dict(ficus=0, zeytin=1, biber=2, biber2=3, cam=4, servi=5, palmiye=6, etek=7, cali=8, begonvil=9, cicek=10, ot=11, hurma=12, okal=13, kazu=14, cayir=15)
def uvk(ad, u, v): i = KUTU[ad]; u = .13 + .87 * u if ad == "kazu" else u; return ((i % 4 + .008 + u * .984) / 4, 1 - (i // 4 + 1 - .008 - v * .984) / 4)
class M:
    def __init__(s): s.v, s.n, s.uv, s.c, s.f, s.m = [], [], [], [], [], []
    def yuz(s, P, N, U, C, m):
        k = len(s.v); s.v += [tuple(p) for p in P]; s.n += [tuple(n) for n in N]; s.uv += U; s.c += C; s.f.append(tuple(range(k, k + len(P)))); s.m.append(m)
    def tup(s, pts, rs, n, renk=.8, salla=0.0, tekrar=1.6, palmiye=False):
        """Noktalar boyunca boru (gövde, dal)."""
        hal, boy = [], 0; on = None
        for i, (p, r) in enumerate(zip(pts, rs)):
            y = (V(pts[min(i + 1, len(pts) - 1)]) - V(pts[max(i - 1, 0)])).normalized(); a = y.cross(V((0, 0, 1)) if abs(y.z) < .9 else V((1, 0, 0))).normalized(); a = (on - y * on.dot(y)).normalized() if on else a; on = a; b = y.cross(a); boy += (V(p) - V(pts[i - 1])).length if i else 0
            hal.append([(V(p) + (a * math.cos(t) + b * math.sin(t)) * r, a * math.cos(t) + b * math.sin(t), boy) for t in [j / n * math.tau for j in range(n)]])
        W = len(hal) - 1
        for i in range(W):
            for j in range(n):
                k = (j + 1) % n; q = [hal[i][j], hal[i][k], hal[i + 1][k], hal[i + 1][j]]; us = [j / n, (j + 1) / n, (j + 1) / n, j / n]; g0, g1 = renk * (.72 if i == 0 else 1), renk; s.yuz([x[0] for x in q], [x[1] for x in q], [(u if not palmiye else u * 1.0, x[2] / tekrar) for u, x in zip(us, q)], [(salla * i / W, g0, 0, 1)] * 2 + [(salla * (i + 1) / W, g1, 0, 1)] * 2, 2 if palmiye else 1)
    def kart(s, ad, c, sag, yuk, w, h, orta=(0, 0, 0), golge=1.0, salla=.5, alt=0.0, bol=1, kivrim=0.0, normal=None, dik=0.0):
        """c: alt kenarın (alt=0) ya da merkezin (alt=.5) yeri. bol: boyuna parça, kivrim: uca doğru normal yönünde bükülme (m)."""
        sag, yuk = V(sag).normalized(), V(yuk).normalized(); nn = sag.cross(yuk).normalized(); c = V(c); P = []
        for i in range(bol + 1):
            t = i / bol; q = c + yuk * h * (t - alt) + nn * kivrim * t * t - (V((0, 0, 1)) * dik * t * t); P.append((q - sag * w / 2, q + sag * w / 2, t))
        for i in range(bol):
            a, b = P[i], P[i + 1]; pts = [a[0], a[1], b[1], b[0]]; N = [(V(normal) if normal else (p - V(orta)).normalized()) for p in pts]; N = [(x + V((0, 0, .25))).normalized() for x in N]; s.yuz(pts, N, [uvk(ad, 0, a[2]), uvk(ad, 1, a[2]), uvk(ad, 1, b[2]), uvk(ad, 0, b[2])], [(salla * (.4 + .6 * t), golge, 0, 1) for t in (a[2], a[2], b[2], b[2])], 0)
    def nesne(s, ad):
        me = bpy.data.meshes.new(ad); me.from_pydata(s.v, [], s.f); uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.array(s.uv, np.float32).ravel()); ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); ca.data.foreach_set("color_srgb", np.array(s.c, np.float32).ravel())
        for q in MAT: me.materials.append(q)
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", [True] * len(s.f)); me.normals_split_custom_set(s.n); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); return o
MAT = []
for ad, dok in (("Yaprak", "Yaprak"), ("Kabuk", "Kabuk"), ("PalmiyeGovde", "PalmiyeGovde")):
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(T, dok + ".png")); vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"; se = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(vc.outputs[0], se.inputs[0]); mx = nt.nodes.new("ShaderNodeVectorMath"); mx.operation = "SCALE"; nt.links.new(t.outputs[0], mx.inputs[0]); nt.links.new(se.outputs[1], mx.inputs["Scale"]); nt.links.new(mx.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = .9; b.inputs["Specular IOR Level"].default_value = .1
    if ad == "Yaprak":
        k = nt.nodes.new("ShaderNodeMath"); k.operation = "GREATER_THAN"; k.inputs[1].default_value = .4; nt.links.new(t.outputs[1], k.inputs[0]); nt.links.new(k.outputs[0], b.inputs["Alpha"])
    MAT.append(m)
def yon(r, dikey=0.0): a = r.random() * math.tau; z = r.uniform(-1, 1) if not dikey else r.uniform(dikey, 1); q = math.sqrt(max(0, 1 - z * z)); return V((math.cos(a) * q, math.sin(a) * q, z))
def egri(p0, p1, sar, n=4):
    p0, p1 = V(p0), V(p1); return [p0.lerp(p1, i / n) + V((0, 0, sar * math.sin(math.pi * i / n))) for i in range(n + 1)]
def yatik(r, d, w): # dışa bakan, biraz rastgele kart eksenleri
    s = d.cross(V((0, 0, 1))) if abs(d.z) < .95 else V((1, 0, 0)); s.normalize(); u = s.cross(d).normalized(); a = r.uniform(-w, w); return s * math.cos(a) + u * math.sin(a), u * math.cos(a) - s * math.sin(a)

def yaprakli(r, m, L, kutu, H, gov, tac, R, bas, say, boy, dal=5, egik=.12, renk=.85):
    """Yuvarlak tepeli ağaç: gövde, dallar, öbek öbek yaprak. tac: tepe merkezi yüksekliği, R: (yatay, düşey) yarıçap."""
    eg = V((r.uniform(-egik, egik), r.uniform(-egik, egik), 0)) * H; tepe = V((eg.x, eg.y, bas)); g = [V((0, 0, -.1)), V((eg.x * .25 + r.uniform(-.05, .05), eg.y * .3, bas * .5)), tepe]; c = V((eg.x * 1.2, eg.y * 1.2, tac)); obek = []
    m.tup(g, [gov * 1.35, gov, gov * .82], (7, 5, 3)[L], renk)
    for i in range(dal):
        a = (i + r.uniform(-.25, .25)) / dal * math.tau; e = r.uniform(.1, .75); q = c + V((math.cos(a) * R[0] * .62, math.sin(a) * R[0] * .62, (e - .45) * R[1] * 1.0)); obek.append((q, R[0] * r.uniform(.46, .62)))
        if L < 2: m.tup(egri(tepe, q, -.12 * R[0], 3 - L), [gov * .5, gov * .36, gov * .24, gov * .12][:4 - L], (5, 3)[L], renk, .15)
    obek.append((c + V((0, 0, R[1] * .52)), R[0] * .62)); obek.append((c, R[0] * .55)); n = say // len(obek); lo = c.z - R[1]
    for q, rad in obek:
        for i in range(n):
            d = yon(r); d.z = d.z * .8 + .1; p = q + d * rad * r.uniform(.55, 1.0); dd = (p - c).normalized(); s, u = yatik(r, (dd * .7 + yon(r) * .75).normalized(), 3.1); ic = min(1, (p - c).length / R[0]); m.kart(kutu if not isinstance(kutu, tuple) else r.choice(kutu), p, s, u, boy * r.uniform(.8, 1.2), boy * r.uniform(.8, 1.2), c - V((0, 0, R[1] * .35)), .5 + .32 * ic + .24 * (p.z - lo) / (2 * R[1]), .35 + .3 * ic, .5)
def biber(r, m, L):
    """Yalancı karabiber: kısa kalın gövde, çatallanan dallar, öbek öbek tepe, uçları aşağı dökülen ince teller."""
    H = r.uniform(7.3, 8.8); bas = r.uniform(1.9, 2.5); eg = r.uniform(-.45, .45); tepe = V((eg, 0, bas)); m.tup([V((0, 0, -.1)), V((0, 0, .25)), V((eg * .35, .08, bas * .55)), tepe], [.34, .25, .21, .20], (8, 6, 3)[L], .95); c = V((eg * 1.1, 0, H * .62)); ana = 4; obek = []
    for i in range(ana):
        a = (i + r.uniform(-.25, .25)) / ana * math.tau; d = V((math.cos(a), math.sin(a), 0)); orta_ = tepe + d * r.uniform(.8, 1.15) + V((0, 0, (H - bas) * r.uniform(.34, .46)))
        if L < 2: m.tup([tepe - V((0, 0, .12)), tepe.lerp(orta_, .5) + d * .12, orta_], [.17, .13, .10], (6, 4)[L], .75, .05)
        for j in range(3):
            b = a + (j - 1) * .62 + r.uniform(-.2, .2); rad = r.uniform(1.35, 2.7) if j != 1 else r.uniform(.5, 1.4); u = V((c.x + math.cos(b) * rad, c.y + math.sin(b) * rad, H * (.97 - .050 * rad * rad) - r.uniform(0, 1.1) + (.35 if j == 1 else -.25)))
            if L < 2: m.tup(egri(orta_, u, .16, 3 if L == 0 else 2), [.085, .06, .04, .015] if L == 0 else [.08, .05, .02], (4, 3)[L], .7, .2)
            obek.append((u, r.uniform(.62, 1.15)))
    obek.append((c + V((0, 0, H * .25)), 1.15)); n = (13, 6, 0)[L]
    for q, rad in obek:
        for i in range(n):
            d = yon(r); d.z = abs(d.z) ** .8 * (1 if r.random() < .8 else -.4); d.normalize(); p = q + V((d.x * rad * 1.15, d.y * rad * 1.15, d.z * rad * .75)); dis = min(1, math.hypot(p.x - c.x, p.y - c.y) / 3); t = V((d.x, d.y, 0)); t = t.normalized() if t.length > .05 else V((1, 0, 0)); e = d.z * .9; as_ = (t * e + V((0, 0, -1)) * (1.15 - e * .8)).normalized(); b = r.uniform(-1.1, 1.1); s = V((-t.y, t.x, 0)); s = (s * math.cos(b) + t * math.sin(b) * (1 - e * .6)).normalized(); s = (s - as_ * s.dot(as_)).normalized(); h = r.uniform(.95, 1.55) * (1.15 if L else 1) + .30 * dis; w = r.uniform(1.0, 1.45) * (1.55 if L else 1)
            # doku üstü (v=1) p'de; kart aşağı doğru as_ yönünde iner
            k0 = len(m.v); on = p; P = [(p - s * w / 2, p + s * w / 2)]; B_ = 3 if L == 0 else 1
            for k in range(B_): y_ = (as_ + V((0, 0, -1)) * .55 * k).normalized(); on = on + y_ * h / B_; P.append((on - s * w * .5, on + s * w * .5))
            ic = V((c.x, c.y, c.z - 1.6)); g0 = .60 + .32 * dis + .16 * (p.z - bas) / (H - bas) + r.uniform(-.08, .08)
            for k in range(B_):
                a_, b_ = P[k + 1], P[k]; pts = [a_[0], a_[1], b_[1], b_[0]]; N = [((x - ic).normalized() + V((0, 0, .25))).normalized() for x in pts]; v0, v1 = 1 - (k + 1) / B_, 1 - k / B_; ku = "biber" if i % 2 else "biber2"; m.yuz(pts, N, [uvk(ku, 0, v0), uvk(ku, 1, v0), uvk(ku, 1, v1), uvk(ku, 0, v1)], [(.25 + .6 * (1 - v0), g0 * .92, 0, 1)] * 2 + [(.25 + .6 * (1 - v1), g0, 0, 1)] * 2, 0)
def acik_govde(m, pts, rs, n, beyaz=False, golge=.9):
    """Okaliptüsün soluk kabuğu ya da kireçlenmiş gövde: yaprak dokusundaki kabuk şeridini kullanır."""
    k0 = len(m.f); m.tup(pts, rs, n, golge); g = KUTU["kazu"]
    for q in range(k0, len(m.f)):
        j = (q - k0) % n; a, b = .012 + .09 * j / n, .012 + .09 * (j + 1) / n; v0, v1 = ((.03, .46) if beyaz else (.54, .97))[::1 if (q - k0) // n % 2 else -1]; m.m[q] = 0; m.uv[4 * q:4 * q + 4] = [((g % 4 + u) / 4, 1 - (g // 4 + 1 - v) / 4) for u, v in ((a, v0), (b, v0), (b, v1), (a, v1))]
_V = 0
def cam(r, m, L):
    """Kızılçam: ince, hafif eğri gövde; yukarı kalkık dalların ucunda seyrek iğne öbekleri, aralarından gökyüzü görünür. 2. varyant fıstık çamı: tepesi yayvan şemsiye."""
    sem = _V == 2; H = r.uniform(8.4, 9.4) if sem else (9.2, 11.4)[_V] * r.uniform(.96, 1.04); eg = V((r.uniform(-.6, .6), r.uniform(-.6, .6), 0)); bk = V((r.uniform(-.28, .28), r.uniform(-.28, .28), 0)); G = [V((0, 0, -.1)), V((0, 0, .2)), eg * .25 + bk * .7 + V((0, 0, H * .28)), eg * .55 + bk + V((0, 0, H * .52)), eg * .85 + bk * .4 + V((0, 0, H * .76)), eg + V((0, 0, H * .97))]; m.tup(G, [.25, .19, .16, .125, .08, .03], (8, 5, 3)[L], .95)
    def govde(z): t = min(.999, max(0, z / (H * .97))) * 4 + 1; t = max(1, t * 1.0); i = min(4, int(t)); f = t - i; return V(G[i]).lerp(V(G[min(i + 1, 5)]), f)
    dal = (26, 15, 0)[L] if not sem else (22, 13, 0)[L]; q0 = 1.0 if L == 0 else 1.55
    for i in range(dal):
        t = i / (dal - 1); a = i * 2.39996 + r.uniform(-.45, .45); d = V((math.cos(a), math.sin(a), 0))
        if sem: b = govde(H * r.uniform(.55, .80)); R = 3.4 * math.sqrt((i + .6) / dal) * r.uniform(.88, 1.08); u = V((eg.x + d.x * R, eg.y + d.y * R, H * .96 - .11 * R * R + r.uniform(-.2, .2)))
        else: z = H * (.30 + .64 * t ** .92); b = govde(z); R = (2.75 * (1 - t) ** .70 * min(1, .62 + t * 2.2) + .35) * r.uniform(.68, 1.12); u = b + d * R + V((0, 0, R * r.uniform(.22, .62) + .15))
        o = b.lerp(u, .5) + d * R * .06 - V((0, 0, .10 * R)); m.tup([b, o, u], [.030 + .016 * R, .022 + .008 * R, .010], (5, 3)[L], .85, .06)
        for k in range((8, 3, 0)[L] if R > .9 else (5, 1, 0)[L]):
            s_ = r.uniform(.45, 1.05) if k else 1.0; p = (o.lerp(u, (s_ - .5) * 2) if s_ > .5 else b.lerp(o, s_ * 2)) + V((r.gauss(0, .22), r.gauss(0, .22), r.uniform(-.05, .30))) * (1 + .25 * R * (k > 0)); n = (V((d.x * .55, d.y * .55, .75)) + yon(r) * .85).normalized(); sg, yk = yatik(r, n, 3.1); w = q0 * r.uniform(.92, 1.32); dis = min(1, math.hypot(p.x - b.x, p.y - b.y) / 2.4); m.kart("cam", p, sg, yk, w, w, u - V((d.x * R * .7, d.y * R * .7, .9)), min(1, .62 + .22 * dis + .20 * t + r.uniform(-.06, .06)), .30, .5)
    for k in range((5, 2, 0)[L]): sg, yk = yatik(r, (V((0, 0, .6)) + yon(r)).normalized(), 3.1); w = q0 * r.uniform(.8, 1.05); m.kart("cam", G[-1] + V((r.gauss(0, .18), r.gauss(0, .18), r.uniform(-.35, .12))), sg, yk, w, w, G[-1] - V((0, 0, 1)), 1.0, .3, .5)
def okaliptus(r, m, L, kutu="okal"):
    """Okaliptüs: soluk, yüksek gövde; yukarıda açılan dallardan sarkan gri-yeşil yapraklar."""
    H = r.uniform(12.5, 15.5); eg = V((r.uniform(-.9, .9), r.uniform(-.9, .9), 0)); cat = eg * .5 + V((0, 0, H * .42)); acik_govde(m, [V((0, 0, -.1)), eg * .15 + V((0, 0, H * .14)), eg * .3 + V((0, 0, H * .28)), cat], [.46, .34, .29, .26], (9, 6, 4)[L]); ana = 4
    for i in range(ana + 1):
        a = (i + r.uniform(-.3, .3)) / ana * math.tau; R = r.uniform(1.3, 2.3) if i < ana else .3; u = V((eg.x + math.cos(a) * R, eg.y + math.sin(a) * R, H * (r.uniform(.70, .88) if i < ana else .97)))
        if L < 2: acik_govde(m, [cat - V((0, 0, .15)), cat.lerp(u, .5) + V((math.cos(a), math.sin(a), 0)) * .25, u], [.2, .13, .06], (6, 4)[L])
        for j in range(4):
            t = (.55, .75, .92, 1.08)[j]; b = a + r.uniform(-1, 1) * 1.2; q = cat.lerp(u, t) + V((math.cos(b), math.sin(b), 0)) * r.uniform(.5, 1.35) + V((0, 0, r.uniform(.2, .9)))
            if L < 2: m.tup([cat.lerp(u, min(t, 1) - .1), q], [.05, .015], 3, .75, .1)
            for k in range((9, 4, 0)[L]):
                d = yon(r); d.z = abs(d.z); p = q + V((d.x * 1.0, d.y * 1.0, d.z * .7)); yan = V((d.x, d.y, 0)); yan = yan.normalized() if yan.length > .05 else V((1, 0, 0)); w, h = r.uniform(1.15, 1.6) * (1.5 if L else 1), r.uniform(1.5, 2.3) * (1.15 if L else 1); s_ = V((-yan.y, yan.x, 0)) + yan * r.uniform(-.6, .6); m.kart(kutu, p, s_, V((-yan.x * .22, -yan.y * .22, 1)), w, h, q - V((0, 0, 1.6)), .6 + .3 * d.z + .12 * r.random(), .5, 1.0)
def kazuarina(r, m, L):
    """Kazuarina: dik, tüylü, gri-yeşil; uzaktan çama benzer."""
    H = r.uniform(10.5, 12); m.tup([V((0, 0, -.1)), V((0, 0, H * .4)), V((.1, 0, H * .95))], [.24, .17, .04], (7, 5, 3)[L], .75); say = (54, 24, 0)[L]
    for i in range(say):
        t = (i + .5) / say; z = H * (.26 + .76 * t); a = i * 2.39996; R = (2.0 * (1 - t) ** .75 + .3) * r.uniform(.6, 1.05); d = V((math.cos(a), math.sin(a), 0)); u = V((0, 0, z)) + d * R
        if L == 0 and i % 2 == 0: m.tup([V((0, 0, z - R * .5)), u], [.04, .012], 3, .7, .1)
        for k in range(2): s_ = V((-d.y, d.x, 0)) * math.cos(k * 1.3) + d * math.sin(k * 1.3); m.kart("kazu", u + V((0, 0, .5)), s_, V((-d.x * .35, -d.y * .35, 1)), 1.35 * (1.4 if L else 1), r.uniform(1.6, 2.2), V((0, 0, z - 1)), .58 + .36 * t + .1 * r.random(), .45, 1.0)
def topficus(r, m, L):
    """Kaldırımdaki budanmış ficus: ince gövde, sık yuvarlak top."""
    m.tup([V((0, 0, -.1)), V((.03, .02, 1.0)), V((0, 0, 2.2))], [.11, .085, .08], (7, 5, 3)[L], .8); c, R = V((0, 0, 3.15)), V((1.45, 1.45, 1.22)); say = (150, 52, 0)[L]
    for i in range(say):
        z = 1 - 2 * (i + .5) / say; a = i * 2.39996; q = math.sqrt(max(0, 1 - z * z)); d = V((math.cos(a) * q, math.sin(a) * q, z)); p = c + V((d.x * R.x, d.y * R.y, d.z * R.z)) * r.uniform(.84, .97); s_, u = yatik(r, (d + yon(r) * .32).normalized(), 3.1); b = r.uniform(.72, .95) * (1.55 if L else 1); m.kart("ficus", p, s_, u, b, b, c, .52 + .42 * (z + 1) / 2 + .06 * r.random(), .12, .5)
def dut(r, m, L):
    """Yaprağını döken geniş taçlı dut; gövdesinin altı kireçli."""
    yaprakli(r, m, L, "cali", 4.8, .15, 3.5, (2.25, 1.25), 1.9, (130, 50, 0)[L], 1.15 * (1.5 if L else 1), 6, .03, .95); acik_govde(m, [V((0, 0, -.05)), V((0, 0, .6)), V((0, 0, 1.25))], [.225, .18, .172], (8, 6, 4)[L], True, 1.0)
def servi(r, m, L):
    """Sütun servi."""
    H = r.uniform(7.5, 10); R = r.uniform(.72, .95); m.tup([V((0, 0, -.1)), V((0, 0, H * .5))], [.17, .08], (6, 4, 3)[L], .7); say = (120, 46, 0)[L]
    for i in range(say):
        t = (i + r.random()) / say; z = .45 + (H - .9) * t; q = R * math.sin(min(1, .22 + t * 1.6) * math.pi / 2) * (1 - t ** 3.2 * .92); a = i * 2.4 + r.uniform(-.3, .3); d = V((math.cos(a), math.sin(a), 0)); p = d * q * r.uniform(.6, .9) + V((0, 0, z)); w = (1.15 - .35 * t) * (1.5 if L else 1); s = V((-d.y, d.x, 0)); b = r.uniform(-.5, .5); m.kart("servi", p, s * math.cos(b) + d * math.sin(b), V((0, 0, 1)) + d * r.uniform(-.05, .28), w, w * 1.25, (0, 0, z - .6), .66 + .34 * t + r.uniform(-.07, .05), .18, .5)
def palmiye(r, m, L, H=None):
    """Washingtonia: ince uzun gövde, kuru yaprak eteği, yelpaze yapraklar."""
    H = H or (4.4, 6.8, 9.4)[_V] * r.uniform(.95, 1.05); eg = V((r.uniform(-.25, .25), r.uniform(-.25, .25), 0)); G = [V((0, 0, -.1)), V((0, 0, .35)), eg * .35 + V((0, 0, H * .5)), eg + V((0, 0, H))]; kalin = r.uniform(.17, .20); m.tup(G, [kalin * 1.8, kalin * 1.25, kalin, kalin * .95], (10, 7, 4)[L], 1, 0, 1.2, True); t = eg + V((0, 0, H))
    for i in range((12, 7, 0)[L]):
        a = i / (12, 7, 1)[L] * math.tau + r.uniform(-.15, .15); d = V((math.cos(a), math.sin(a), 0)); h = r.uniform(1.0, 1.6); m.kart("etek", t + d * kalin * 1.2 - V((0, 0, h)), V((-d.y, d.x, 0)), V((0, 0, 1)) - d * .34, .75 * (1.5 if L else 1), h + .15, (t.x, t.y, H - 1), .72, .12, 0)
    say = (30, 17, 0)[L]
    for i in range(say):
        k = i / say; a = i * 2.39996 + r.uniform(-.2, .2); e = 1.35 - 1.75 * k + r.uniform(-.1, .1); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s = V((-math.sin(a), math.cos(a), 0)); tw = r.uniform(-.5, .5); n = d.cross(s); s = s * math.cos(tw) + n * math.sin(tw); b = r.uniform(1.75, 2.15); m.kart("palmiye", t + V((0, 0, .1)) + d * .08, s, d, b, b, (t.x, t.y, H - 1.1), .78 + .3 * (1 - k), .55, 0, 3 if L == 0 else 1, 0, None, .30 + .42 * k)
def hurma(r, m, L):
    """Hurma (feniks): kalın gövde, uzun tüylü, kavisli yapraklar."""
    H = r.uniform(3.4, 5.2); m.tup([V((0, 0, -.1)), V((0, 0, .5)), V((.05, 0, H))], [.42, .32, .34], (10, 7, 4)[L], .95, 0, 1.2, True); t = V((.05, 0, H)); say = (34, 18, 0)[L]
    for i in range(say):
        k = i / say; a = i * 2.39996; e = 1.4 - 1.35 * k; d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s = V((-math.sin(a), math.cos(a), 0)); L_ = r.uniform(2.9, 3.5)
        for tw in ((-.55, .55) if L == 0 else (0,)): n = d.cross(s); m.kart("hurma", t + d * .1, s * math.cos(tw) + n * math.sin(tw), d, 1.25 * (1.2 if L else 1), L_, (t.x, t.y, H - 1.6), .74 + .32 * (1 - k), .6, 0, 5 if L == 0 else 2, 0, None, .7 + 1.3 * k)
def ficus(r, m, L): yaprakli(r, m, L, "ficus", 6, .2, r.uniform(4.3, 4.9), (2.5, 2.0), r.uniform(1.9, 2.3), (150, 56, 0)[L], 1.35 * (1.5 if L else 1), 6)
def zeytin(r, m, L): yaprakli(r, m, L, "zeytin", 3.6, .15, r.uniform(2.3, 2.7), (1.5, 1.15), r.uniform(.9, 1.2), (100, 40, 0)[L], 1.0 * (1.45 if L else 1), 5, .2, 1.0)
def topiari(r, m, L):
    """Budanmış top ağaç (mimarlık bahçesi)."""
    m.tup([V((0, 0, -.1)), V((0, 0, 1.2))], [.09, .07], (6, 4, 3)[L], .8); c = V((0, 0, 1.75))
    for i in range((70, 30, 0)[L]): d = yon(r); s, u = yatik(r, (d + yon(r) * .35).normalized(), 3); m.kart("cali", c + d * .62, s, u, .62 * (1.5 if L else 1), .62 * (1.5 if L else 1), c, .72 + .3 * (d.z + 1) / 2, .1, .5)
def cali(r, m, L, kutu="cali", R=(.85, .6), say=(46, 20, 0)):
    c = V((0, 0, R[1] * .75))
    for i in range(say[L]): d = yon(r, -.2); p = c + V((d.x * R[0], d.y * R[0], d.z * R[1])) * r.uniform(.6, 1); s, u = yatik(r, (d + yon(r) * .5).normalized(), 3); q = .75 * (1.5 if L else 1); m.kart(kutu, p, s, u, q, q, c - V((0, 0, .4)), .62 + .4 * max(0, p.z / (R[1] * 1.8)), .25, .5)
def begonvil(r, m, L): cali(r, m, L, "begonvil", (1.1, .85), (64, 26, 0))
def cit(r, m, L):
    """1 m'lik budanmış çit parçası."""
    for i in range((34, 14, 0)[L]): f = r.randrange(5); x = r.uniform(-.5, .5); y = (-.3, .3, 0, r.uniform(-.3, .3), r.uniform(-.3, .3))[f]; z = r.uniform(.1, .8) if f < 2 else .85; n = V(((0, -1, .2), (0, 1, .2), (0, 0, 1), (0, 0, 1), (0, 0, 1))[f]); s, u = yatik(r, (n + yon(r) * .3).normalized(), 3); m.kart("cali", (x, y, z), s, u, .62 * (1.4 if L else 1), .62 * (1.4 if L else 1), (x, 0, .3), .55 + .5 * z, .08, .5)
def ottop(r, m, L, kutu="ot", b=.75):
    for i in range((5, 3, 0)[L]): a = i / 5 * math.pi + r.uniform(-.2, .2); m.kart(kutu, (r.uniform(-.22, .22), r.uniform(-.22, .22), -.03), (math.cos(a), math.sin(a), 0), (r.uniform(-.15, .15), r.uniform(-.15, .15), 1), b * r.uniform(.8, 1.2), b * r.uniform(.6, 1), None or (0, 0, -.6), .95, .8, 0)
def cicek(r, m, L): ottop(r, m, L, "cicek", .7)
def cayir(r, m, L):
    """Bakımlı çim kümesi: çiçeklik ve sulanan yeşil alan için."""
    for i in range((5, 3, 0)[L]): a = i / 5 * math.pi + r.uniform(-.2, .2); m.kart("cayir", (r.uniform(-.25, .25), r.uniform(-.25, .25), -.03), (math.cos(a), math.sin(a), 0), (r.uniform(-.2, .2), r.uniform(-.2, .2), 1), .95 * r.uniform(.85, 1.2), .52 * r.uniform(.7, 1.1), (0, 0, -.6), .95, .5, 0)
TUR = dict(biber=(biber, 3), cam=(cam, 3), ficus=(ficus, 2), zeytin=(zeytin, 2), servi=(servi, 2), palmiye=(palmiye, 3), hurma=(hurma, 1), topiari=(topiari, 1), cali=(cali, 2), begonvil=(begonvil, 1), cit=(cit, 1), ot=(ottop, 2), cicek=(cicek, 1), okaliptus=(okaliptus, 2), kazuarina=(kazuarina, 1), topficus=(topficus, 1), dut=(dut, 1), cayir=(cayir, 1)); HEP = {}; RUZGAR = {}
for ad, (f, say) in TUR.items():
    for i in range(say):
        for L in (0, 1): m = M(); _V = i; f(random.Random(100 * i + sum(map(ord, ad))), m, L); HEP[f"{ad}_{i}_L{L}"] = m.nesne(f"{ad}_{i}_L{L}")
print("UCGEN", {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in HEP.items()})
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.55, .72, .95, 1); bg.inputs[1].default_value = .85
g = bpy.data.lights.new("g", "SUN"); g.energy = 3.2; g.angle = .03; go = bpy.data.objects.new("g", g); go.rotation_euler = (math.radians(48), 0, math.radians(35)); sc.collection.objects.link(go); c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co
if al("--kart"):
    # uzak kart atlası: her varyantın yandan ortografik görüntüsü; ışıksız renk (Unity'de ışık alır)
    adlar = [f"{ad}_{i}" for ad, (f, say) in TUR.items() for i in range(say) if ad not in ("ot", "cicek", "cit", "cayir")]; N_ = 5; B = 400; atl = np.zeros((N_ * B, N_ * B, 4), np.float32); bilgi = {}; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B; c.type = "ORTHO"; go.hide_render = True; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.0
    for q in MAT:
        nt = q.node_tree; b = nt.nodes["Principled BSDF"]; e = nt.nodes.new("ShaderNodeEmission"); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mxs = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(b.inputs["Base Color"].links[0].from_socket, e.inputs[0]); al_ = b.inputs["Alpha"].links; mxs.inputs[0].default_value = 1
        if al_: nt.links.new(al_[0].from_socket, mxs.inputs[0])
        nt.links.new(tr.outputs[0], mxs.inputs[1]); nt.links.new(e.outputs[0], mxs.inputs[2]); nt.links.new(mxs.outputs[0], nt.nodes["Material Output"].inputs[0])
    for i, ad in enumerate(adlar):
        o = HEP[ad + "_L0"]
        for k in HEP.values(): k.hide_render = k is not o
        v = np.array([x.co for x in o.data.vertices]); yr = np.hypot(v[:, 0], v[:, 1]).max(); h = max(v[:, 2].max() + .1, 2 * yr); co.location = (0, -40, h / 2); co.rotation_euler = (math.pi / 2, 0, 0); c.ortho_scale = h; f = al("--kart") + ".tmp.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); a = np.empty(B * B * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = a.reshape(B, B, 4); x, y = i % N_, i // N_; atl[(N_ - 1 - y) * B:(N_ - y) * B, x * B:(x + 1) * B] = a; bilgi[ad] = (h, x, y)
    os.remove(f); im = bpy.data.images.new("k", N_ * B, N_ * B, alpha=True); im.pixels.foreach_set(atl.ravel()); im.filepath_raw = al("--kart"); im.file_format = "PNG"; im.save(); print("KART", im.filepath_raw)
    for ad, (h, x, y) in bilgi.items():
        m = M()
        for k in (0, 1):
            s = V((1, 0, 0)) if k == 0 else V((0, 1, 0)); p = [s * -h / 2, s * h / 2, s * h / 2 + V((0, 0, h)), s * -h / 2 + V((0, 0, h))]; N = [(q - V((0, 0, h * .35))).normalized() for q in p]; m.yuz(p, N, [((x + u) / N_, (N_ - 1 - y + vv) / N_) for u, vv in ((0, 0), (1, 0), (1, 1), (0, 1))], [(0, 1, 0, 1)] * 4, 3)
        if len(MAT) < 4: MAT.append(bpy.data.materials.new("AgacUzak"))
        HEP[ad + "_L2"] = m.nesne(ad + "_L2")
if al("--fbx"):
    for o in bpy.data.objects: o.select_set(o.type == "MESH")
    for o in HEP.values():
        me = o.data; n0 = [tuple(x.vector) for x in me.corner_normals]; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); me.vertices.foreach_set("co", np.stack([-v[:, 0], -v[:, 1], v[:, 2]], 1).ravel()); me.normals_split_custom_set([(-a, -b, c_) for a, b, c_ in n0]); me.update()
    bpy.ops.export_scene.fbx(filepath=al("--fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, colors_type="SRGB"); print("AKTARILDI")
if al("--bak"):
    bpy.ops.mesh.primitive_plane_add(size=400); z = bpy.context.object; zm = bpy.data.materials.new("z"); zm.use_nodes = True; zm.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.22, .17, .09, 1); z.data.materials.append(zm); x = 0; sira = [f"{ad}_{i}" for ad, (f, s) in TUR.items() for i in range(s)]
    for i, ad in enumerate(sira):
        buyuk = ad.split("_")[0] in ("biber", "cam", "ficus", "servi", "palmiye", "hurma", "zeytin"); x += 3.6 if buyuk else 1.7
        for L in (0, 1): HEP[f"{ad}_L{L}"].location = (x, 0 if L == 0 else 16, 0)
        x += 3.6 if buyuk else 1.7
    sc.render.resolution_x, sc.render.resolution_y = 1900, 620; c.angle = math.radians(52)
    for i, (a, b) in enumerate(((0, .5), (.5, 1))): co.location = (x * (a + b) / 2, -x * .50, 7.5); co.rotation_euler = (V((x * (a + b) / 2, 0, 4.2)) - co.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = al("--bak") + f"_{i}.png"; bpy.ops.render.render(write_still=True)
if al("--yakin"):  # --yakin yol.png,biber_0,cam_0 [--mesafe 25] : göz hizasından yakın bakış
    q = al("--yakin").split(","); [setattr(o, "hide_render", True) for o in HEP.values()]
    for i, ad in enumerate(q[1:]): o = HEP[ad + "_L0"]; o.hide_render = False; o.location = (i * 6.2 - (len(q) - 2) * 3.1, 0, 0)
    sc.render.resolution_x, sc.render.resolution_y = 1500, 760; c.angle = math.radians(72); uz = float(al("--mesafe") or 10.5); co.location = (0, -uz, 1.7); co.rotation_euler = (V((0, 0, 3.9 if uz < 15 else 6)) - co.location).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = q[0]; bpy.ops.render.render(write_still=True)
