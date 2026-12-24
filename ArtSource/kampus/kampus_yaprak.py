"""Yaprak.png atlasını çeker: her türün dalı gerçek 3B yaprak ve iğnelerle kurulur, düz ışıkta tepeden (sarkan ve ot türlerinde önden) resmi alınır.
  blender -b --factory-startup -P kampus_yaprak.py -- <önizleme.png ya da -> [göz,göz ...]      (göz adları: kampus_agac.KUTU)
Atlas 4 x 4 göz, her göz 512 px. Göz içi ölçü 1 birim. x sağa, y yukarı, kamera +z'den bakar."""
import bpy, sys, os, math, random
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(D, "../../Assets/KAOS/Features/Kampus/Textures/Yaprak.png"); A = sys.argv[sys.argv.index("--") + 1:]
KUTU = dict(ficus=0, zeytin=1, biber=2, biber2=3, cam=4, servi=5, palmiye=6, etek=7, cali=8, begonvil=9, cicek=10, ot=11, hurma=12, okal=13, kazu=14, cayir=15); B, SS = 512, 2
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; v3 = lambda *a: np.array(a, float); bir = lambda a: a / max(1e-9, np.linalg.norm(a)); kar = lambda a, b, t: tuple(x + (y - x) * min(1, max(0, t)) for x, y in zip(a, b))
class M:
    def __init__(s, r): s.v, s.f, s.c, s.r = [], [], [], r
    def ekle(s, P, F, C): k = len(s.v); s.v += [tuple(p) for p in P]; s.f += [tuple(k + i for i in f) for f in F]; s.c += [C] * len(P) if not isinstance(C, list) else C
    def yaprak(s, p, d, n, L, w, c, kivrik=.25, kat=.35, sap=0., uc=.5):
        """p'den d yönünde uzanan, orta damarından hafif katlı, ucu n'nin tersine kıvrılan yaprak. uc: en geniş yerin konumu."""
        d, n = bir(d), bir(n - d * np.dot(n, d)); y = np.cross(d, n); P, C, q = [], [], p + d * sap * L; ko = kar(c, (0, 0, 0), .16); ac = kar(c, (1, 1, .8), .10)
        for i in range(6):
            t = i / 5; g = w / 2 * (math.sin(math.pi * t ** (math.log(.5) / math.log(uc))) ** .85 if 0 < t < 1 else .02); m = q + d * L * t - n * kivrik * L * t * t; P += [m + y * g + n * g * kat, m, m - y * g + n * g * kat]; C += [c, ac, ko]
        s.ekle(P, [f for i in range(5) for f in ((3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4))], C)
    def igne(s, p, d, L, w, c, c2=None, sark=0.):
        d = bir(d); y = bir(np.cross(d, v3(0, 0, 1)) + v3(1e-6, 0, 0)); a, b = p + d * L * .5 - v3(0, sark * L * .25, 0), p + d * L - v3(0, sark * L, 0); s.ekle([p - y * w / 2, p + y * w / 2, a + y * w / 2, a - y * w / 2, b], [(0, 1, 2, 3), (3, 2, 4)], [c, c, c, c, c2 or c])
    def dal(s, P, r0, r1, c, n=5):
        P = [np.array(p, float) for p in P]; V, F = [], []
        for i, p in enumerate(P):
            d = bir(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); a = bir(np.cross(d, v3(.31, .17, .93))); b = np.cross(d, a); r = r0 + (r1 - r0) * i / (len(P) - 1); V += [p + (a * math.cos(t) + b * math.sin(t)) * r for t in [j / n * math.tau for j in range(n)]]
        for i in range(len(P) - 1): F += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
        s.ekle(V, F, c)
    def renk(s, renkler, oyn=.12): a, b = s.r.sample(renkler, 2) if len(renkler) > 1 else (renkler[0],) * 2; k = 1 + s.r.uniform(-oyn, oyn); return tuple(min(1, x / 255 * k) for x in kar(a, b, s.r.random()))
R = lambda *c: c
def yon(r, z0=-1.): z = r.uniform(z0, 1); a = r.random() * math.tau; q = math.sqrt(max(0, 1 - z * z)); return v3(math.cos(a) * q, math.sin(a) * q, z)
def egri(p, d, L, r, n=5, sap=.18, yer=0.):
    """p'den d yönünde, ufak sapmalarla ilerleyen dal çizgisi. yer: aşağı (−y) çekilme."""
    P = [np.array(p, float)]; d = bir(np.array(d, float))
    for _ in range(n): d = bir(d + v3(r.gauss(0, sap), r.gauss(0, sap), r.gauss(0, sap)) - v3(0, yer, 0)); P.append(P[-1] + d * L / n)
    return P
def ara(P, t): i = min(len(P) - 2, int(t * (len(P) - 1))); f = t * (len(P) - 1) - i; return P[i] + (P[i + 1] - P[i]) * f, bir(P[i + 1] - P[i])
KAHVE = (.30, .23, .17)

def yaprakli(m, renkler, say, L, w, dalSay=11, kat=.35, uc=.45, yari=.445, kivrik=.25, dik=.5):
    """Merkezden her yana açılan, ucuna doğru sıklaşan yapraklı sürgünler (tepeden görünüş)."""
    r = m.r; dallar = []
    for i in range(dalSay):
        a = i * 2.39996 + r.uniform(-.25, .25); b = yari * math.sqrt((i + .7) / dalSay) * r.uniform(.88, 1.02) if i else .10; P = egri((0, 0, 0), (math.cos(a), math.sin(a), r.uniform(.1, .7)), b, r); m.dal(P, .007, .002, KAHVE); dallar.append(P)
        for _ in range(3): t = r.uniform(.35, .9); p, d = ara(P, t); q = bir(d + yon(r) * 1.1); Q = egri(p, (q[0], q[1], abs(q[2]) * .6), .13, r, 4); m.dal(Q, .004, .0015, KAHVE); dallar.append(Q)
    for k in range(say):
        P = r.choice(dallar); t = r.random() ** .55; p, d = ara(P, min(.999, t)); y = bir(yon(r) * .9 + d * .55 + v3(0, 0, dik * .5)); q = L * r.uniform(.7, 1.15); u = p + y * q
        if math.hypot(u[0], u[1]) > .485: continue
        z = min(1, max(0, (p[2] + .02) / .22)); c = m.renk(renkler); m.yaprak(p, y, bir(v3(0, 0, 1) + yon(r) * .55), q, w * r.uniform(.8, 1.15), kar(c, (0, 0, 0), .30 * (1 - z)), kivrik, kat, .08, uc)
def ficus(m): yaprakli(m, [R(58, 92, 40), R(74, 112, 48), R(92, 130, 58), R(112, 146, 68)], 1150, .082, .043, 20)
def zeytin(m): yaprakli(m, [R(94, 106, 78), R(116, 126, 94), R(142, 150, 118), R(78, 92, 62)], 1700, .080, .0165, 24, .2, .5)
def cali(m): yaprakli(m, [R(70, 98, 44), R(92, 122, 56), R(116, 144, 70), R(60, 86, 40)], 1900, .058, .032, 22)
def begonvil(m):
    yaprakli(m, [R(70, 100, 48), R(90, 120, 58)], 560, .066, .040, 17); r = m.r
    for _ in range(95):
        a, q = r.random() * math.tau, .43 * math.sqrt(r.random()); p = v3(math.cos(a) * q, math.sin(a) * q, .16 + .1 * r.random()); c = m.renk([R(196, 48, 122), R(214, 74, 146), R(176, 36, 104)])
        for j in range(3): b = j * 2.094 + a; m.yaprak(p, v3(math.cos(b), math.sin(b), .55), v3(0, 0, 1), .05, .042, c, .1, .3, 0, .5)
def cam(m):
    """Kızılçam sürgünü: dalların ucunda uzun, seyrek iğneli fırçalar."""
    r = m.r; uclar = []
    for i in range(17):
        a = i * 2.39996 + r.uniform(-.25, .25); P = egri((0, 0, -.05), (math.cos(a), math.sin(a), r.uniform(.05, .5)), .43 * math.sqrt((i + 1) / 17) * r.uniform(.9, 1.02), r, 5, .16); m.dal(P, .010, .004, KAHVE); uclar.append(P)
        for _ in range(2): t = r.uniform(.4, .9); p, d = ara(P, t); q = bir(d + yon(r) * 1.0); Q = egri(p, (q[0], q[1], abs(q[2]) * .7), .15 * r.uniform(.7, 1.2), r, 4, .14); m.dal(Q, .005, .003, KAHVE); uclar.append(Q)
    for P in uclar:
        ton = m.renk([R(86, 104, 48), R(104, 122, 58), R(122, 138, 66), R(74, 94, 46)], .06)
        for k in range(115):
            t = 1 - .62 * r.random() ** 1.5; p, d = ara(P, min(.999, t)); y = bir(d * r.uniform(.35, 1.15) + yon(r)); L = r.uniform(.075, .112); u = p + y * L
            if math.hypot(u[0], u[1]) > .488: continue
            c = kar(ton, (0, 0, 0), r.uniform(0, .32)) if r.random() < .6 else kar(ton, (.72, .72, .36), r.uniform(0, .28)); m.igne(p, y, L, .0052, c, kar(c, (.7, .66, .32), .22))
def servi(m):
    """Servi: birbirine binen, yukarı açılan pullu ince sürgün yelpazeleri."""
    r = m.r
    for k in range(120):
        a, q = r.random() * math.tau, .40 * math.sqrt(r.random()); p = v3(math.cos(a) * q, math.sin(a) * q - .05, r.uniform(-.12, .12)); c = m.renk([R(48, 68, 40), R(60, 82, 46), R(76, 98, 56), R(40, 58, 36)]); d0 = bir(v3(r.gauss(0, .35), 1, r.gauss(.1, .3)))
        P = egri(p, d0, .15, r, 4, .1); m.dal(P, .0045, .003, kar(c, (0, 0, 0), .2), 4)
        for j in range(13):
            t = .08 + .9 * j / 12; b, d = ara(P, min(.999, t)); s = 1 if j % 2 else -1; e = bir(d + bir(np.cross(d, v3(0, 0, 1))) * s * .8 + v3(0, 0, r.gauss(0, .25))); L = .062 * (1.15 - .7 * t)
            if math.hypot(*(b + e * L)[:2]) > .487: continue
            m.igne(b, e, L, .0082, c, kar(c, (.6, .66, .36), .25))
            for h in (.4, .7): m.igne(b + e * L * h, bir(e + bir(np.cross(e, v3(0, 0, 1))) * .8), L * .42, .0065, c); m.igne(b + e * L * h, bir(e - bir(np.cross(e, v3(0, 0, 1))) * .8), L * .42, .0065, c)
def sarkan(m, say, renkler, L, w, cift, yapL, tohum=False):
    """Yalancı karabiber: yukarıdan inen ince sürgünler, sürgünlerde sarkan tüysü yapraklar."""
    r = m.r
    for k in range(say):
        x = -.44 + .88 * (k + r.uniform(.1, .9)) / say; H = r.uniform(.55, .93); P = egri((x, .5, r.uniform(-.12, .12)), (r.gauss(0, .12), -1, 0), H, r, 9, .05, .25); m.dal(P, .0035, .0012, kar(KAHVE, (.4, .42, .2), .5), 4); n = int(H / .046)
        for j in range(n):
            t = (j + .4) / n; p, d = ara(P, min(.999, t)); s = 1 if j % 2 else -1; a = r.uniform(.45, .95); Q = egri(p, v3(s * a, -1, r.gauss(0, .5)), yapL * r.uniform(.75, 1.15) * (1 - .25 * t), r, 5, .05, .28); c = m.renk(renkler); m.dal(Q, .0016, .0009, c, 3)
            for i in range(cift):
                q, e = ara(Q, min(.999, (i + .8) / cift)); yan = bir(np.cross(e, v3(0, 0, 1)))
                for z in (-1, 1): m.yaprak(q, bir(e * .75 + yan * z + v3(0, 0, r.gauss(0, .2))), v3(0, 0, 1), L * r.uniform(.8, 1.15) * (1 - .45 * abs(i / cift - .45)), w, c if r.random() > .06 else kar(c, (.75, .66, .3), .5), .2, .2, 0, .4)
        if tohum and k % 3 == 0:
            for _ in range(26): q, e = ara(P, r.uniform(.45, .7)); q = q + v3(r.gauss(0, .018), r.gauss(-.02, .03), .03); m.yaprak(q, yon(r), v3(0, 0, 1), .010, .010, m.renk([R(176, 88, 82), R(196, 118, 100)]), 0, 0, 0, .5)
def biber(m): sarkan(m, 12, [R(112, 134, 62), R(132, 152, 74), R(150, 166, 88), R(96, 120, 56)], .031, .0056, 13, .112)
def biber2(m): sarkan(m, 9, [R(104, 128, 60), R(124, 146, 72), R(144, 160, 86)], .034, .0058, 13, .118, True)
def okal(m):
    r = m.r
    for k in range(11):
        x = -.40 + .80 * (k + r.uniform(.1, .9)) / 11; H = r.uniform(.55, .88); P = egri((x, .5, r.uniform(-.1, .1)), (r.gauss(0, .2), -1, 0), H, r, 8, .08, .2); m.dal(P, .004, .0015, (.42, .30, .22), 4); n = int(H / .030)
        for j in range(n): p, d = ara(P, min(.999, (j + .5) / n)); a = r.uniform(-1, 1); c = m.renk([R(104, 120, 86), R(126, 140, 104), R(146, 156, 120), R(88, 104, 72)]); m.yaprak(p, v3(a * .75, -1, r.gauss(0, .3)), bir(v3(r.gauss(0, .5), 0, 1)), r.uniform(.10, .155), .0175, c if r.random() > .05 else (.60, .42, .28), a * .3, .15, .06, .35)
def kazu(m):
    r = m.r
    for k in range(150):
        x = -.34 + .82 * r.random(); y = .5 - .28 * r.random() ** 1.5; c = m.renk([R(82, 98, 66), R(102, 116, 78), R(120, 132, 92), R(66, 82, 54)]); P = egri((x, y, r.uniform(-.15, .15)), (r.gauss(0, .28), -1, 0), r.uniform(.24, .48), r, 7, .06, .18); m.dal(P, .0026, .0016, c, 3)
        for j in range(5): p, d = ara(P, r.uniform(.1, .7)); Q = egri(p, d + v3(r.gauss(0, .5), 0, r.gauss(0, .4)), r.uniform(.10, .2), r, 4, .05, .2); m.dal(Q, .0021, .0013, c, 3)
def palmiye(m):
    """Vaşington palmiyesi yelpazesi: sap alttan, dilimler tepeden dağılır, uçları sarkar."""
    r = m.r; o = v3(0, -.06, 0); m.dal([(0, -.5, 0), (0, -.28, .01), o], .011, .008, (.44, .46, .24)); n = 46
    for i in range(n):
        a = math.radians(-32 + 244 * i / (n - 1)); L = .50 * (.80 + .20 * math.sin(math.pi * i / (n - 1))); d = v3(math.cos(a), math.sin(a), .10); L = min(L, .485 / max(abs(d[0]), 1e-3), (.49 + .06) / d[1] if d[1] > 0 else .43 / max(1e-3, -d[1])); c = m.renk([R(98, 122, 62), R(116, 138, 74), R(134, 152, 86)], .08); P, C = [], []; n_ = v3(0, 0, 1); y = np.cross(d, n_)
        for j in range(9):
            t = j / 8; g = .0195 * L / .5 * (math.sin(math.pi * min(.5, .06 + t * 1.05)) if t < .42 else max(0, 1 - ((t - .42) / .58) ** 1.15) * .98) * (1 - .42 * max(0, min(1, (t - .40) / .10)))+ .0008; q = o + d * L * t - v3(0, .035 * max(0, t - .6) ** 1.3, .12 * t * t); cc = kar(c, (.80, .72, .42), max(0, t - .74) * 1.7); P += [q + y * g - n_ * g * .8, q, q - y * g - n_ * g * .8]; C += [cc, kar(cc, (1, 1, .7), .18), kar(cc, (0, 0, 0), .26)]
        m.ekle(P, [f for j in range(8) for f in ((3 * j, 3 * j + 1, 3 * j + 4, 3 * j + 3), (3 * j + 1, 3 * j + 2, 3 * j + 5, 3 * j + 4))], C)
def etek(m):
    r = m.r
    for k in range(16):
        x = -.40 + .80 * r.random(); y = .52 - .10 * r.random(); z = r.uniform(-.2, .1); c0 = m.renk([R(150, 122, 86), R(172, 146, 106), R(126, 100, 70), R(140, 118, 92)])
        for i in range(17): a = math.radians(-90 + r.gauss(0, 15)); L = r.uniform(.42, .82); m.yaprak(v3(x + r.gauss(0, .025), y, z + r.uniform(0, .06)), v3(math.cos(a), math.sin(a), r.gauss(0, .1)), v3(r.gauss(0, .4), 0, 1), L, .026, kar(c0, (0, 0, 0), r.uniform(0, .3)), .05, .6, 0, .35)
def hurma(m):
    r = m.r; P = [v3(0, -.5 + t, .05 * math.sin(t * 3)) for t in np.linspace(0, .97, 12)]; m.dal(P, .010, .002, (.50, .50, .26)); n = 62
    for i in range(n):
        t = .05 + .94 * i / (n - 1); p, d = ara(P, min(.999, t)); L = .235 * math.sin(math.pi * (.14 + .78 * t)) ** .7
        for s in (-1, 1): a = math.radians(38 - 14 * t + r.gauss(0, 3)); c = m.renk([R(88, 108, 66), R(106, 126, 78), R(124, 142, 92)], .08); q = L * r.uniform(.88, 1.08); y = v3(s * math.cos(a), math.sin(a), .35); m.yaprak(p, y, v3(0, 0, 1), min(q, .485 / abs(bir(y)[0])), .0115, c, .16, .5, 0, .3)
def cimen(m, say, boy, w, renkler, egik=.32, x0=.47):
    r = m.r
    for _ in range(say): x = r.uniform(-x0, x0); L = r.uniform(*boy) * (1 - .35 * abs(x) * 2); c = m.renk(renkler); y = v3(r.gauss(0, egik), 1, r.gauss(0, .2)); m.yaprak(v3(x, -.5, r.uniform(-.2, .2)), y, v3(r.gauss(0, 1), .2, 1), L, w, c, r.uniform(-.1, .55), .4, 0, .3)
def ot(m):
    cimen(m, 210, (.35, .92), .013, [R(186, 168, 122), R(168, 150, 104), R(150, 142, 92), R(122, 130, 72), R(204, 188, 146)], .3, .30); r = m.r
    for _ in range(9): x = r.uniform(-.22, .22); P = egri((x, -.5, .1), (r.gauss(0, .2), 1, 0), r.uniform(.75, .95), r, 6, .05); m.dal(P, .003, .002, (.70, .62, .44), 3); [m.yaprak(ara(P, r.uniform(.78, .99))[0], v3(r.gauss(0, .5), 1, 0), v3(0, 0, 1), .05, .012, (.76, .68, .50), 0, .2) for _ in range(14)]
def cayir(m): cimen(m, 300, (.22, .60), .0125, [R(84, 110, 48), R(102, 128, 56), R(122, 144, 70), R(142, 154, 88)], .30)
def cicek(m):
    cimen(m, 120, (.25, .6), .024, [R(74, 104, 48), R(96, 124, 60), R(112, 138, 70)], .4); r = m.r
    for _ in range(30):
        p = v3(r.uniform(-.42, .42), r.uniform(-.12, .36), .3); m.dal([(p[0], -.45, .2), p], .003, .002, (.34, .44, .2), 3); c = m.renk([R(206, 62, 48), R(226, 142, 60), R(232, 226, 208), R(214, 86, 90)], .05)
        for j in range(7): a = j / 7 * math.tau; m.yaprak(p, v3(math.cos(a), math.sin(a), .3), v3(0, 0, 1), .036, .024, c, .1, .1, 0, .6)
        m.yaprak(p + v3(-.008, 0, .02), v3(1, 0, 0), v3(0, 0, 1), .017, .017, (.78, .62, .2), 0, 0)

# gözlerin güneşte görünen ortalama rengi (fotoğraflardaki ton); çekim bu ortalamaya getirilir
HEDEF = dict(ficus=(86, 112, 56), zeytin=(124, 131, 104), biber=(126, 144, 74), biber2=(122, 140, 74), cam=(100, 113, 62), servi=(64, 81, 48), palmiye=(120, 135, 80), etek=(138, 116, 86), cali=(92, 114, 58), ot=(170, 156, 112), hurma=(106, 123, 80), okal=(122, 133, 100), kazu=(94, 105, 72), cayir=(106, 127, 62))
# ---- çekim
mat = bpy.data.materials.new("y"); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"; di = nt.nodes.new("ShaderNodeBsdfDiffuse"); tr = nt.nodes.new("ShaderNodeBsdfTranslucent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .30; out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(vc.outputs[0], di.inputs[0]); nt.links.new(vc.outputs[0], tr.inputs[0]); nt.links.new(di.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 40; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 4; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = B * SS; sc.render.image_settings.color_mode = "RGBA"; sc.view_settings.view_transform = "Standard"; sc.render.use_persistent_data = False
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .78
g = bpy.data.lights.new("g", "SUN"); g.energy = 1.15; g.angle = .5; go = bpy.data.objects.new("g", g); go.rotation_euler = (math.radians(-28), math.radians(14), 0); sc.collection.objects.link(go); ca = bpy.data.cameras.new("c"); ca.type = "ORTHO"; ca.ortho_scale = 1; ca.clip_end = 20; co = bpy.data.objects.new("c", ca); co.location = (0, 0, 6); sc.collection.objects.link(co); sc.camera = co
def cek(ad):
    m = M(random.Random(sum(map(ord, ad)))); globals()[ad](m); me = bpy.data.meshes.new(ad); me.from_pydata(m.v, [], m.f); k = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); c = np.ones((len(m.v), 4), np.float32); c[:, :3] = np.array(m.c) ** 2.2; k.data.foreach_set("color", c.ravel()); me.materials.append(mat); me.shade_smooth(); o = bpy.data.objects.new(ad, me); sc.collection.objects.link(o)
    f = os.path.join(bpy.app.tempdir, ad + ".png"); sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); im.alpha_mode = "STRAIGHT"; a = np.empty((B * SS) ** 2 * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(B * SS, B * SS, 4)[::-1]; bpy.data.images.remove(im); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    al = a[..., 3:]; rgb = (a[..., :3] * al).reshape(B, SS, B, SS, 3).mean((1, 3)); al = al.reshape(B, SS, B, SS, 1).mean((1, 3)); kap = al[..., 0]; rgb = rgb / np.maximum(al, 1e-4)
    # saydam yerlere en yakın yaprağın rengi yayılır: küçültülmüş dokuda koyu ya da beyaz hale olmaz
    dolu = kap > .12; q = np.where(dolu[..., None], rgb, 0); s = dolu.astype(float)
    for _ in range(9):
        q2 = sum(np.roll(q, h, (0, 1)) for h in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 2), (-2, -2), (2, -2), (-2, 2))); s2 = sum(np.roll(s, h, (0, 1)) for h in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 2), (-2, -2), (2, -2), (-2, 2))); y = (s == 0) & (s2 > 0); q[y] = q2[y] / s2[y][:, None]; s[y] = 1
    q[s == 0] = rgb[dolu].mean(0); ad in HEDEF and np.multiply(q, np.clip(np.array(HEDEF[ad]) / 255 / rgb[dolu].mean(0), .7, 2.2), out=q); q = np.clip(q, 0, 1); print(ad, "üçgen", len(m.f), "doluluk %.2f" % kap.mean(), "renk", (rgb[dolu].mean(0) * 255).astype(int)); return np.concatenate([q, np.clip(al * 1.15, 0, 1)], -1)
im = bpy.data.images.load(T); im.alpha_mode = "STRAIGHT"; N = im.size[0]; at = np.empty(N * N * 4, np.float32); im.pixels.foreach_get(at); at = at.reshape(N, N, 4)[::-1].copy(); sec = A[1].split(",") if len(A) > 1 else list(KUTU)
for ad in sec:
    i = KUTU[ad]; y, x = i // 4 * B, i % 4 * B; a = cek(ad)
    if ad == "kazu": a[:, :60] = at[y:y + B, x:x + 60]   # sol kenardaki açık kabuk ve kireçli gövde şeridi yerinde kalır
    at[y:y + B, x:x + B] = a
def yaz(a, yol, alfa=True): h, g = a.shape[:2]; o = bpy.data.images.new("o", g, h, alpha=alfa); o.alpha_mode = "STRAIGHT"; o.pixels.foreach_set(np.ascontiguousarray(a[::-1]).astype(np.float32).ravel()); o.filepath_raw = yol; o.file_format = "PNG"; o.save()
yaz(at, T)
if A[0] != "-": z = np.array([.62, .70, .80]); b = at[::2, ::2].copy(); b[..., :3] = b[..., :3] * b[..., 3:] + z * (1 - b[..., 3:]); b[..., 3] = 1; yaz(b, A[0])
