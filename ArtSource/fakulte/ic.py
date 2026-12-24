"""Fakültenin iç kabuğu (duvar, zemin, tavan, merdiven, pencere), ışık haritası ve eşya yerleşimi.
  blender -b --factory-startup -P ic.py -- <Fakulte özellik klasörü>
Sıra: koridor.py, doku.py, mobilya.py, kampüs betiği (pencere.json), sonra bu. Eksen: plan (x, y), yukarı z; Unity'de (x, z, y)."""
import json, math, os, random, sys, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import bpy, numpy as np, plan as F, palet
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
CIK = sys.argv[sys.argv.index("--") + 1]; J = lambda a: json.load(open(os.path.join(D, a), encoding="utf8"))
DILIM, ESYA, KOR, PEN = J("dilim.json"), J("esya.json"), J("koridor.json"), J("pencere.json"); rnd = random.Random(11); bpy.ops.wm.read_factory_settings(use_empty=True)
PEN = [p for p in PEN if p["tip"] not in ("kapi", "camkapi", "parmaklik") and math.dist(p["a"], p["b"]) > .3 and p["z"][1] - p["z"][0] > .4 and p["z"][1] < 11]
V = lambda *a: np.array(a, float)


class Ag:
    """Yüz toplayıcı: her yüz (köşeler, ad); çarpışma ayrı tutulur."""
    def __init__(s): s.v, s.f, s.r, s.uv, s.cv, s.cf = [], [], [], [], [], []
    def yuz(s, P, m, uv=None, kati=False):
        n = len(s.v); s.v += [tuple(map(float, p)) for p in P]; s.f.append(list(range(n, n + len(P)))); s.r.append(m); s.uv.append(uv)
        if kati: s.kat(P)
    def kat(s, P): n = len(s.cv); s.cv += [tuple(map(float, p)) for p in P]; s.cf.append(list(range(n, n + len(P))))
    def kutu(s, a, b, m, kati=False, eks=None, bos=()):
        """a..b köşeli kutu; eks: (nokta, u yönü, v yönü) verilirse yerel eksende."""
        (x0, y0, z0), (x1, y1, z1) = a, b; o, u, w = eks or (V(0, 0), V(1, 0), V(0, 1)); q = lambda x, y, z: (*(o + u * x + w * y), z); t = u[0] * w[1] - u[1] * w[0] < 0
        for ad, P in dict(alt=[(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)], ust=[(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], on=[(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], arka=[(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], sol=[(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], sag=[(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]).items():
            if ad not in bos: R = [q(*p) for p in P]; s.yuz(R[::-1] if t else R, m, kati=kati)
    def levha(s, P, m, dilim, isik=False): b = DILIM[dilim]; s.yuz(P, ("#" if isik else "@") + dilim, [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])])
    def nesne(s, ad):
        o = _nesne(ad, s.v, s.f); me = o.data; n = len(me.loops); C = np.ones((n, 4), np.float32); U = np.empty((n, 2)); b = DILIM["Beyaz"]; U[:] = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2); i = 0
        for f, r, uv in zip(s.f, s.r, s.uv):
            k = len(f); C[i:i + k] = (1, 1, 1, 64 / 255 if r[0] == "#" else 0) if r[0] in "@#" else palet.renk(r)
            if uv: U[i:i + k] = uv
            i += k
        me.uv_layers.new(name="UV").data.foreach_set("uv", U.ravel()); a = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER"); a.data.foreach_set("color_srgb", C.ravel()); me.color_attributes.active_color = a; me.materials.append(bpy.data.materials.get("IcMekan") or bpy.data.materials.new("IcMekan"))
        if s.cf: _nesne(ad + "_C", s.cv, s.cf)
        return sum(len(f) - 2 for f in s.f)


def _nesne(ad, v, f):
    v = np.array(v); me = bpy.data.meshes.new(ad); me.from_pydata(np.stack([-v[:, 0], -v[:, 1], v[:, 2]], 1).tolist(), [], f); o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); return o


def ucgenle(C):
    H = [[Vector((x, y, 0)) for x, y in c] for c in C]; d = [v for h in H for v in h]; r = []
    for t in tessellate_polygon(H):
        a, b, c = (d[i] for i in t); s = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)
        if abs(s) > 1e-7: r.append([(p.x, p.y) for p in ((a, b, c) if s > 0 else (a, c, b))])
    return r


def alan(c): return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(c, c[1:] + c[:1])) / 2
def icinde(p, C):
    r = False
    for c in C:
        for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
            if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: r = not r
    return r


DUVAR = dict(koridor=("DuvarKor", "KarmaZemin"), pclab=("DuvarLab", "KarmaZemin"), maclab=("DuvarMor", "Hali"), mantik=("DuvarLab", "KarmaZemin"), devre=("DuvarLab", "KarmaZemin"), derslik=("DuvarOda", "KarmaZemin"), amfi=("DuvarSicak", "HaliKoyu"), etut=("DuvarYesil", "Hali"), kulup=("DuvarMor", "HaliKoyu"), fotokopi=("DuvarOda", "KarmaZemin"), wc=("Fayans", "FayansMavi"),
             sunucu=("DuvarLab", "KarmaZemin"), ofis=("DuvarSicak", "AhsapZemin"), acikofis=("DuvarOda", "Hali"), baskan=("DuvarSicak", "AhsapZemin"), toplanti=("DuvarOda", "HaliYesil"), seminer=("DuvarOda", "Hali"), kitaplik=("DuvarSicak", "HaliYesil"), yapayzeka=("DuvarMor", "KarmaZemin"), proje=("DuvarLab", "KarmaZemin"), depo=("DuvarOda", "KarmaZemin"), kantin=("DuvarSicak", "KarmaZemin"))
KAPIBOY = 2.1; KAPI = []   # oyundaki kapı kanatları


def kapi_delik(o):   # odanın kapıları: (x, y, yön, genişlik)
    return [((x, y), V(1, 0) if y_ == "x" else V(0, 1), en) for x, y, y_, en in o["kapi"]]


def kabuk(ag, C, kat, tip, delikler, oda=None):
    """Bir bölgenin içe bakan yüzleri. C: dış çizgi + iç çizgiler. delikler: [(merkez, yön, genişlik, alt, üst)]"""
    z0, z1 = F.KOT[kat]; dm, zm = DUVAR[tip]; bosA = [F.bosluk(m) for m in F.MERDIVEN] if tip == "koridor" else []; pencereler = []
    C = [c if (alan(c) > 0) == (i == 0) else c[::-1] for i, c in enumerate(C)]
    for t in ucgenle(C + ([b[::-1] for b in bosA] if kat > 0 else [])): ag.yuz([(*p, z0) for p in t], zm, kati=True)
    for t in ucgenle(C + ([b[::-1] for b in bosA] if kat < 2 else [])): ag.yuz([(*p, z1) for p in t[::-1]], "Tavan", kati=True)
    if bosA and kat < 2:   # döşeme kalınlığı
        zu = F.KOT[kat + 1][0]
        for b in bosA: [ag.yuz([(*q, z1), (*p, z1), (*p, zu), (*q, zu)][::-1], "Pervaz", kati=True) for p, q in zip(b, b[1:] + b[:1])]
    for c in C:
        for p, q in zip(c, c[1:] + c[:1]):
            p, q = V(*p), V(*q); L = np.linalg.norm(q - p)
            if L < .02: continue
            u = (q - p) / L; n = V(-u[1], u[0]); H = []   # n içeri bakar
            for m, d, en, a, b in delikler:
                m = V(*m)
                if abs(d @ u) > .98 and abs((m - p) @ n) < .26 and -.05 < (m - p) @ u < L + .05: H.append(((m - p) @ u - en / 2, (m - p) @ u + en / 2, a, b, None))
            for w in PEN:
                a, b, wn = V(*w["a"]), V(*w["b"]), V(*w["n"]); s = sorted(((a - p) @ u, (b - p) @ u)); der = -((a - p) @ n)
                if wn @ -n < .95 or not -.12 < der < 1.6 or w["z"][1] < z0 + .5 or w["z"][0] > z1 - .3: continue
                s0, s1, a0, a1 = max(s[0], .04), min(s[1], L - .04), max(w["z"][0], z0 + .03), min(w["z"][1], z1 - .06)
                if s1 - s0 > .25 and a1 - a0 > .3 and all(s1 <= h[0] or s0 >= h[1] or a1 <= h[2] or a0 >= h[3] for h in H): H.append((s0, s1, a0, a1, (max(der, .05), w["tip"])))
            S = sorted({0, L} | {v for h in H for v in h[:2] if 0 < v < L}); P = lambda s, z, o=0: (*(p + u * s - n * o), z)
            for s0, s1 in zip(S, S[1:]):   # sütun sütun duvar
                m = (s0 + s1) / 2; z = z0
                for h in sorted((h for h in H if h[0] < m < h[1]), key=lambda h: h[2]):
                    if h[2] - z > .01: ag.yuz([P(s1, z), P(s0, z), P(s0, h[2]), P(s1, h[2])], dm)
                    z = h[3]
                if z1 - z > .01: ag.yuz([P(s1, z), P(s0, z), P(s0, z1), P(s1, z1)], dm)
                if not any(h[4] is None and h[0] < m < h[1] for h in H):
                    ag.kat([P(s1, z0), P(s0, z0), P(s0, z1), P(s1, z1)])
                    if tip != "wc": ag.yuz([P(s1, z0, -.015), P(s0, z0, -.015), P(s0, z0 + .09, -.015), P(s1, z0 + .09, -.015)], "Supurgelik"); ag.yuz([P(s1, z0 + .09, -.015), P(s0, z0 + .09, -.015), P(s0, z0 + .09), P(s1, z0 + .09)], "Supurgelik")
                else:
                    ust = max(z0 + 2.62, *(h[3] for h in H if h[4] is None and h[0] < m < h[1])); ag.kat([P(s1, ust), P(s0, ust), P(s0, z1), P(s1, z1)])
            for s0, s1, a, b, w in H:
                if w is None: continue
                der, wt = w; pencereler.append((p + u * (s0 + s1) / 2, -n, s1 - s0, a, b)); r = "Pervaz"
                ag.yuz([P(s0, a), P(s0, a, der), P(s0, b, der), P(s0, b)][::-1], r); ag.yuz([P(s1, a), P(s1, a, der), P(s1, b, der), P(s1, b)], r); ag.yuz([P(s0, b), P(s1, b), P(s1, b, der), P(s0, b, der)], r)
                if a > z0 + .2: ag.kutu((s0 - .05, -.05, a - .035), (s1 + .05, der, a), "Denizlik", eks=(p, u, -n), bos=("arka",))
                else: ag.yuz([P(s0, a), P(s1, a), P(s1, a, der), P(s0, a, der)][::-1], r)
                nx = max(1, round((s1 - s0) / (.75 if wt != "izgara" else .55))); g = .045; F0, F1 = der - .05, der - .01; cr = "Kahve" if wt == "koyu" else "Pervaz"; cr = "AhsapKoyu" if wt == "koyu" else cr; e = (p, u, -n)
                for x in np.linspace(s0 + g / 2, s1 - g / 2, nx + 1): ag.kutu((x - g / 2, F0, a), (x + g / 2, F1, b), cr, eks=e, bos=("arka", "alt", "ust"))
                for y in ([a + g / 2, a + (b - a) * .68, b - g / 2] if wt != "izgara" else np.linspace(a + g / 2, b - g / 2, 5)): ag.kutu((s0, F0, y - g / 2), (s1, F1, y + g / 2), cr, eks=e, bos=("arka", "sol", "sag"))
                if tip not in ("koridor", "wc", "merdiven") and wt != "koyu" and s1 - s0 > .5:
                    in_ = (b - a) * JAL.choice((.18, .3, .3, .45, .62)); e = (p, u, n); ag.kutu((s0 - .05, .012, b - .015), (s1 + .05, .07, b + .055), "Porselen", eks=e, bos=("arka",)); k_ = int(in_ / .045)
                    for i in range(k_): z = b - .02 - i * .045; f = [(*(p + u * (s1 + .03) + n * .020), z - .052), (*(p + u * (s0 - .03) + n * .020), z - .052), (*(p + u * (s0 - .03) + n * .045), z), (*(p + u * (s1 + .03) + n * .045), z)]; ag.yuz(f, "Krem"); ag.yuz(f[::-1], "Krem"); f = [(*(p + u * (s1 + .03) + n * .046), z - .007), (*(p + u * (s0 - .03) + n * .046), z - .007), (*(p + u * (s0 - .03) + n * .046), z), (*(p + u * (s1 + .03) + n * .046), z)]; ag.yuz(f, "Supurgelik")
                    ag.kutu((s0 - .04, .02, b - .03 - k_ * .045), (s1 + .04, .05, b - .005 - k_ * .045), "Porselen", eks=e)
    return pencereler


JAL = random.Random(5)
def merdiven(ag, m, kat):
    (x, y), d, r, L = m; o, d, r = V(x, y), V(*d), V(*r); z0, z1 = F.KOT[kat][0], F.KOT[kat + 1][0]; N = 2 * round((z1 - z0) / .165 / 2); h = (z1 - z0) / N; k = N // 2; A = 1.6; run = L - A; t = run / (k - 1); W = F.MER_EN; e = (o, r, d); zm = z0 + h * k
    def kol(x0, x1, zb, geri):
        yn = lambda i: run - i * t if geri else i * t
        for i in range(k):   # basamaklar; sonuncusu sahanlığın / katın kenarı
            a, b = yn(i), yn(i + 1); z = zb + i * h; alt = [(x0, a), (x1, a)] if not geri else [(x1, a), (x0, a)]; q = lambda p, z: (*(o + r * p[0] + d * p[1]), z); ters = r[0] * d[1] - r[1] * d[0] < 0
            f = [q(alt[0], z), q(alt[1], z), q(alt[1], z + h), q(alt[0], z + h)]; ag.yuz(f[::-1] if ters else f, "Pervaz")
            if i < k - 1:
                y0, y1 = sorted((a, b)); f = [q((x0, y0), z + h), q((x1, y0), z + h), q((x1, y1), z + h), q((x0, y1), z + h)]; ag.yuz(f[::-1] if ters else f, "Mermer"); ag.kutu((x0, min(a, a + (.03 if not geri else -.03)), z + h), (x1, max(a, a + (.03 if not geri else -.03)), z + h + .004), "Supurgelik", eks=e, bos=("alt", "sol", "sag"))
                for xk, tr in ((x0, 0), (x1, 1)):   # yan yüzler
                    zd = z0 if kat == 0 and not geri else zb + max(i * h - .22, -.0); f = [q((xk, y0), zd), q((xk, y1), zd), q((xk, y1), z + h), q((xk, y0), z + h)]; ag.yuz(f if (tr == 1) != ters else f[::-1], "Pervaz")
        y0, y1 = (0, run); za, zb2 = (zb, zb + h * (k - 1)) if not geri else (zb + h * (k - 1), zb); q = lambda x, y, z: (*(o + r * x + d * y), z)
        rampa = [q(x0, -.0 if not geri else -t, za + (0 if not geri else h)), q(x1, -.0 if not geri else -t, za + (0 if not geri else h)), q(x1, run + (t if not geri else 0), zb2 + (h if not geri else 0)), q(x0, run + (t if not geri else 0), zb2 + (h if not geri else 0))]; ters = r[0] * d[1] - r[1] * d[0] < 0; ag.kat(rampa[::-1] if ters else rampa)
        if not (kat == 0 and not geri):   # alt yüz
            f = [q(x0, 0, za - .2), q(x1, 0, za - .2), q(x1, run, zb2 - .2), q(x0, run, zb2 - .2)]; ag.yuz(f if ters else f[::-1], "Tavan"); ag.kat(f if ters else f[::-1])
    kol(0, A, z0, False); kol(W - A, W, zm, True)
    ag.kutu((0, run, zm - .2 if kat else z0), (W, L, zm), "Mermer", kati=True, eks=e)
    if kat == 0:
        ag.kutu((0, 0, z0), (A, run, z0 + .3), "Pervaz", kati=True, eks=e, bos=("ust",))
        for xk in (0, A): P = lambda y, z: (*(o + r * xk + d * y), z); ag.kat([P(0, z0), P(run, z0), P(run, zm)]); ag.kat([P(run, zm), P(run, z0), P(0, z0)])
    def korkuluk(a, b, za, zb, kati=True):   # iki nokta (yerel), eğik olabilir
        a, b = V(*a), V(*b); L = np.linalg.norm(b - a); u = (b - a) / L; v = V(-u[1], u[0]); T = lambda p, z: (*(o + r * p[0] + d * p[1]), z); n = max(1, round(L / .13)); ters = r[0] * d[1] - r[1] * d[0] < 0
        def cub(p, q, zp, zq, g, y, m):
            K = [[T(c - v * g / 2, z), T(c + v * g / 2, z), T(c + v * g / 2, z + y), T(c - v * g / 2, z + y)] for c, z in ((p, zp), (q, zq))]
            for i in range(4): f = [K[0][i], K[1][i], K[1][(i + 1) % 4], K[0][(i + 1) % 4]]; ag.yuz(f[::-1] if not ters else f, m)
            f = K[0]; ag.yuz(f if not ters else f[::-1], m); f = K[1]; ag.yuz(f[::-1] if not ters else f, m)
        cub(a, b, za + .92, zb + .92, .055, .05, "AhsapKoyu"); cub(a, b, za + .1, zb + .1, .03, .03, "Koyu")
        for i in range(n + 1): c = a + u * L * i / n; z = za + (zb - za) * i / n; g = .035 if i % 8 == 0 or i == n else .014; eks = (o + r * c[0] + d * c[1], r, d); ag.kutu((-g / 2, -g / 2, z + (0 if i % 8 == 0 else .1)), (g / 2, g / 2, z + .93), "Koyu", eks=eks, bos=("alt", "ust"))
        if kati: f = [T(a, za), T(b, zb), T(b, zb + 1.02), T(a, za + 1.02)]; ag.kat(f); ag.kat(f[::-1])
    x = A + .04; korkuluk((x, .05), (x, run), z0 + h * .5, zm - h * .2); korkuluk((W - A - .04, run), (W - A - .04, .05), zm, z1 - h * .5)
    korkuluk((.03, .05), (.03, run), z0 + h * .5, zm - h * .2); korkuluk((.03, run), (.03, L - .04), zm, zm); korkuluk((.03, L - .04), (W - .03, L - .04), zm, zm); korkuluk((W - .03, L - .04), (W - .03, run), zm, zm); korkuluk((W - .03, run), (W - .03, .05), zm, z1 - h * .5)
    # üst katta boşluğun çevresi
    korkuluk((-.03, -.0), (-.03, L + .03), z1, z1); korkuluk((-.03, L + .03), (W + .03, L + .03), z1, z1); korkuluk((W + .03, L + .03), (W + .03, 0), z1, z1); korkuluk((A + .06, -.03), (W - A - .06, -.03), z1, z1)
    if kat == 1: korkuluk((-.03, -.03), (A + .06, -.03), z1, z1)


# ---------------------------------------------------------------- eşya yerleşimi
YER = []   # (bölge, eşya, x, y, z, açı)
YON = {"y-": (V(1, 0), V(0, 1), 0), "y+": (V(-1, 0), V(0, -1), 180), "x-": (V(0, -1), V(1, 0), 90), "x+": (V(0, 1), V(-1, 0), 270)}   # tahta duvarı: u sağa (tahtaya sırtı dönük bakana göre sola), v odanın içine


class Oda:
    def __init__(s, o):
        s.o = o; s.kod = o["kod"]; P = np.array(o["poly"]); u, v, a = YON[o["on"]]; s.u, s.v, s.a = u, v, a; pu, pv = P @ u, P @ v; s.or_ = u * pu.min() + v * pv.min(); s.W, s.H = np.ptp(pu), np.ptp(pv); s.z = F.KOT[o["kat"]][0]; s.dolu = []; s.kapi = [V(x, y) for x, y, *_ in o["kapi"]]
        if o["kat"] == 0: s.kapi += [c - n * a for k, c, n, w in diskapi if DISODA[k["ad"]] == o["kod"] for a in (.5, 1.2)]
        s.kapi_u = (s.kapi[0] - s.or_) @ u if s.kapi else 0; s.kapi_v = (s.kapi[0] - s.or_) @ v if s.kapi else 0
    def nokta(s, x, y): return s.or_ + s.u * x + s.v * y
    def koy(s, ad, x, y, don=0, z=0, bosluk=.0, kontrol=True, kapi=.95):
        """(x, y): tahta duvarı boyunca ve ondan uzaklık. don = 0: tahtaya sırtını verir (yüzü odaya)."""
        p = s.nokta(x, y); aci = (s.a + don) % 360; e = ESYA[ad]; K = []
        if kontrol:
            rad = math.radians(aci); f, sg = V(math.sin(rad), math.cos(rad)), V(math.cos(rad), -math.sin(rad))
            for cx, cy, cz, sx, sy, sz in e["kati"] or [(0, 1, .1, .5, 1, .1)]: c = p + sg * cx + f * cz; r = abs(sg) * sx / 2 + abs(f) * sz / 2; K.append((*(c - r + .01), *(c + r - .01)))
            for a in K:
                if any(not icinde(q, [s.o["poly"]]) for q in ((a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3]))): return False
                if any(a[0] < b[2] + bosluk and b[0] < a[2] + bosluk and a[1] < b[3] + bosluk and b[1] < a[3] + bosluk for b in s.dolu): return False
                if any(max(a[0] - k[0], 0, k[0] - a[2]) < kapi and max(a[1] - k[1], 0, k[1] - a[3]) < kapi for k in s.kapi): return False
            if e["kati"]: s.dolu += K
        YER.append((s.kod, ad, *p, s.z + z, aci)); return True
    def duvar(s, ad, yan, t, z=0, kontrol=True, **k):
        """yan: sol / sag / arka duvar; t: 0..1 duvar boyunca."""
        o = {"Kanepe": .46, "KanepeLaci": .46, "Bitki": .3, "Cop": .2, "Koliler": .42, "Paspas": .25, "KantinMasa": 1.1}.get(ad, 0)   # ortasından tutulan eşya duvardan bu kadar açık durur
        if yan == "sol": return s.koy(ad, o, s.H * t, 90, z, kontrol=kontrol, **k)
        if yan == "sag": return s.koy(ad, s.W - o, s.H * t, 270, z, kontrol=kontrol, **k)
        if yan == "arka": return s.koy(ad, s.W * t, s.H - o, 180, z, kontrol=kontrol, **k)
        return s.koy(ad, s.W * t, o, 0, z, kontrol=kontrol, **k)
    def dene(s, ad, aday, n=1, **k):
        for y, t in aday:
            if n and s.duvar(ad, y, t, **k): n -= 1
        return n == 0
    def asili(s, ad, aday, n=1):
        """Duvara asılan ince eşya: pencereye, kapıya ve dolaba denk gelmez."""
        en = .5 if ad.startswith(("Afis", "Tablo", "Klima")) else 1.05 if ad == "Pano" else .2
        for y, t in aday:
            if not n: return
            p, d, dn = {"sol": ((0, s.H * t), s.v, 90), "sag": ((s.W, s.H * t), s.v, 270), "arka": ((s.W * t, s.H), s.u, 180), "on": ((s.W * t, 0), s.u, 0)}[y]; q = s.nokta(*p); f = V(math.sin(math.radians(s.a + dn)), math.cos(math.radians(s.a + dn)))
            if any(abs((c - q) @ d) < en + w / 2 + .1 and abs((c - q) @ f) < 1.2 for c, _, w, *_ in s.pencere): continue
            if any(abs((k - q) @ d) < en + .75 and abs((k - q) @ f) < .5 for k in s.kapi): continue
            if any(abs((k - q) @ d) < en + e2 and abs((k - q) @ f) < .5 for k, e2 in getattr(s, "as_", [])): continue
            m = q + f * .25; b = [q - d * en, q + d * en]
            if any(not icinde(x + f * .1, [s.o["poly"]]) for x in b) or any(a[0] < m[0] + abs(d[0]) * en and a[2] > m[0] - abs(d[0]) * en and a[1] < m[1] + abs(d[1]) * en and a[3] > m[1] - abs(d[1]) * en and ad != "Saat" for a in getattr(s, "yuksek", [])): continue
            s.koy(ad, *p, dn, kontrol=False); s.as_ = getattr(s, "as_", []) + [(q, en)]; n -= 1


HEP = [(y, t) for t in (.5, .3, .7, .15, .85, .4, .6) for y in ("arka", "sol", "sag")]
def lamba(o, C, kod, z1, ax=2.4, ay=2.4, don=0):
    P = np.array(C[0]); lo, hi = P.min(0), P.max(0); nx, ny = max(1, round((hi[0] - lo[0]) / ax)), max(1, round((hi[1] - lo[1]) / ay)); r = []
    for i in range(nx):
        for j in range(ny):
            p = V(lo[0] + (i + .5) * (hi[0] - lo[0]) / nx, lo[1] + (j + .5) * (hi[1] - lo[1]) / ny)
            if all(icinde(p + V(a, b), C) for a in (-.65, .65) for b in (-.65, .65)) or (hi - lo).min() < 1.4 and icinde(p, C): r.append(p); YER.append((kod, "Lamba", *p, z1, don))
    return r


def esyala(o, pencere):
    s = Oda(o); s.pencere = pencere; t = o["tip"]; W, H = s.W, s.H; tah = f"Tahta{rnd.randrange(4)}"; per = f"Perde{rnd.randrange(4)}"; kapi_sol = s.kapi_u < W / 2; ic = 1 if kapi_sol else -1; q = lambda x: x if kapi_sol else W - x   # q: kapı tarafından uzaklık
    if t not in ("koridor", "wc", "depo", "merdiven", "sunucu"): s.asili("Klima", [("sag", .5), ("sol", .5), ("sag", .3), ("sol", .3), ("arka", .5), ("sag", .7), ("sol", .7)], 1)
    def tahtali(perde=True, kursu=True):
        c = W / 2
        if perde and W > 6.4: s.koy(tah, c - ic * -1.35 if W > 7 else c, 0, kontrol=False); s.koy(per, c - ic * 1.65, 0, kontrol=False)
        elif perde and rnd.random() < .5: s.koy(per, c, 0, kontrol=False)
        else: s.koy(tah, c, 0, kontrol=False)
        if kursu: s.koy("OgretmenMasa", q(W - 1.25) if W > 4 else W / 2, 1.55, 180 + 0, kapi=.7) if False else s.koy("OgretmenMasa", q(W - 1.2), 1.05, 0, kapi=.7)
        YER.append((s.kod, "Projektor", *s.nokta(W / 2, 2.7), F.KOT[o["kat"]][1], s.a)) if perde else None
    def sirala(adlar, en, adim, v0, ara=1.1, son=.75, kenar=.35):
        n = int((W - 2 * kenar - ara) // en); sol = n // 2; bos = (W - n * en - ara) / 2; v = v0; r = 0
        while v < H - son:
            for i in range(n): s.koy(rnd.choice(adlar), bos + en * (i + .5) + (ara if i >= sol else 0), v, 180)
            v += adim; r += 1
    if t in ("pclab", "maclab"): tahtali(); sirala(["MacMasa"] if t == "maclab" else [f"PcMasa{i}" for i in range(5)], 1.3 if t == "maclab" else 1.14, 1.5, 2.75); s.dene("Dolap", HEP, 1)
    elif t == "derslik": tahtali(); sirala(["Sira0", "Sira1"], 1.35, 1.25, 2.6, son=.7)
    elif t == "seminer":
        s.koy(per, W / 2, 0, kontrol=False); s.koy("Kursu", W / 2 + 1.9, .9)
        for v in np.arange(2.8, H - .4, 1.0): [s.koy(f"Sandalye{int(v * 3) % 3}", x, v, 180) for x in np.arange(.8, W - .5, .72) if abs(x - W / 2) > .6]
    elif t == "amfi":
        s.koy(per, W / 2, 0, kontrol=False); s.koy(tah, W / 2 - 3.0, 0, kontrol=False); s.koy("Kursu", W / 2 + 2.6, 1.1); YER.append((s.kod, "Projektor", *s.nokta(W / 2, 3.4), F.KOT[0][1], s.a))
        for i in range(9):
            for x in (W / 2 - 2.45, W / 2 + 2.45): s.koy("AmfiSira", x, 3.9 + i * 1.32, 180, z=basamak(i) if i < 9 else 0)
    elif t in ("mantik", "devre"): tahtali(perde=False); [s.koy("MantikMasa" if t == "mantik" else "DevreMasa", x, v, 180) for v in np.arange(2.9, H - .9, 1.75) for x in (W / 2 - (1.75 if W > 7 else 1.6), W / 2 + (1.75 if W > 7 else 1.6))]; s.dene("Dolap", HEP, 2)
    elif t == "yapayzeka":
        s.koy(f"Perde1", W / 2, 0, kontrol=False); [s.koy("Sunucu", q(W - .45 - i * .68), .02) for i in range(3)]; s.koy("RobotKol", q(W - 3.0), 1.0); s.koy("Robot", W / 2, 1.8, 30); s.koy("Robot", W / 2 + ic * -1.3, 2.3, -40)
        for v in np.arange(3.7, H - .9, 1.6): [s.koy(f"PcMasa{rnd.randrange(5)}", x, v, 180) for x in np.arange(.9, W - .6, 1.25) if abs(x - W / 2) > .75]
        s.dene("Kitaplik", HEP, 1)
    elif t == "proje": tahtali(perde=False, kursu=False); [s.koy("ProjeMasa", x, v, 180) for v in np.arange(2.5, H - .9, 1.9) for x in (W / 2 - 2.8, W / 2, W / 2 + 2.8)]; s.dene("Raf", HEP, 2); s.dene("Dolap", HEP, 1)
    elif t in ("etut", "kitaplik"):
        if t == "kitaplik": [s.koy("Kitaplik", x, v, d) for v in (.0,) for x in np.arange(.6, W - .4, 1.02) for d in (0,)]; [s.koy("Kitaplik", x, v, d) for v in (2.6,) for x in np.arange(1.6, W - 1.4, 1.02) for d in (0, 180)]
        for v in np.arange(1.5 if t == "etut" else 4.6, H - 1.2, 2.5): [s.koy("EtutMasa", x, v, 0) for x in np.arange(1.5, W - 1.0, 2.5)]
        s.dene("KanepeLaci", HEP, 1); s.dene("Bitki", [("arka", .05), ("arka", .95), ("on", .05), ("on", .95)], 2)
    elif t == "kulup":
        s.duvar("KanepeLaci", "sol", .5); s.koy("Sehpa", 1.75, H * .5, 90); s.koy("Robot", W - .8, H - 2.2, 215); [s.koy(f"PcMasa{i}", x, 1.4, 0) for i, x in ((0, .75), (2, 1.95), (4, 3.15))]; s.koy("ProjeMasa", W - .5, H * .52, 270); s.dene("Kitaplik", HEP, 1); s.dene("Bitki", HEP, 2)
    elif t == "fotokopi": [s.koy("Fotokopi", x, .02) for x in (.7, 1.7)]; s.koy("Raf", 3.1, .02); s.dene("Raf", HEP, 2); s.koy("Tezgah", W / 2, 3.6, 180, kapi=1.1); s.dene("Koliler", HEP, 1)
    elif t == "sunucu": [s.koy("Sunucu", x, v, d) for v, d in ((.6, 0), (3.6, 0), (6.6, 0)) for x in np.arange(.9, W - .5, .64)]; s.dene("OfisMasa", HEP, 0); s.dene("Koliler", HEP, 1)
    elif t == "ofis":
        s.koy("OfisMasa", W / 2 + ic * .3, 1.35, 0); [s.koy("Sandalye1", W / 2 + ic * .3 + x, 2.35, 180) for x in (-.4, .4)]
        if W * H > 45: s.duvar("Kanepe", "sol", .52); s.koy("Sehpa", 1.55, H * .52, 90); s.koy("KantinMasa", W - 1.5, H * .62, 45); s.dene("Kitaplik", [("sag", .3), ("sag", .16), ("arka", .8), ("arka", .2)], 3)
        s.dene("Kitaplik", HEP, 2); s.dene("Dolap", HEP, 1); s.dene("Bitki", [("on", .06), ("on", .94), ("arka", .06), ("arka", .94)], 2)
    elif t == "acikofis":
        for v in np.arange(1.35, H - .9, 2.1): [s.koy("OfisMasa", x, v, 0) for x in np.arange(1.0, W - .7, 1.75)]
        s.dene("Kitaplik", HEP, 2); s.dene("Dolap", HEP, 2); s.dene("Bitki", HEP[3:], 1)
    elif t == "baskan": s.koy("BaskanMasa", W * .5, 1.5, 0); [s.koy("Sandalye1", W * .5 + x, 2.7, 180) for x in (-.5, .5)]; s.koy("ToplantiMasa", W * .5, 5.6, 90); s.duvar("KanepeLaci", "sol", .5); s.koy("Sehpa", 1.6, H * .5, 90); s.duvar("Kanepe", "arka", .75); s.koy("KantinMasa", W - 1.7, 2.2, 45); [s.dene("Kitaplik", HEP, 1) for _ in range(5)]; s.dene("Bitki", [(y, t) for y in ("on", "arka", "sol", "sag") for t in (.05, .95, .2, .8)], 3)
    elif t == "toplanti":
        s.koy(per, W / 2, 0, kontrol=False); [s.koy("ToplantiMasa", W / 2, v, 90) for v in np.arange(2.7, H - 1.4, 1.62)]; s.dene("Dolap", HEP, 1); s.dene("Bitki", [("arka", .06), ("arka", .94), ("on", .06), ("on", .94)], 2)
    elif t == "wc":
        n = int((W - .1) // 1.03); [s.koy("WcKabin", .57 + i * 1.03, .02, 0) for i in range(n)]; [s.koy("WcKabin", .02, 3.4 + i * 1.03, 90) for i in range(int((H - 6.2) // 1.03))]
        yer_ = [("sag", (3.4 + i * 1.6) / H) for i in range(3)]; s.dene("Lavabo", yer_, 3); s.dene("Cop", HEP, 1)
    elif t == "depo": [s.dene("Raf", [(y, x)], 1) for y in ("on", "arka", "sol", "sag") for x in np.arange(.12, .95, 1.25 / max(W, H))]; s.dene("Koliler", HEP, 1); s.dene("Paspas", HEP, 2)
    elif t == "kantin":
        s.koy("Tezgah", 3.4, 2.0, 0); s.koy("Buzdolabi", 1.0, .02); YER.append((s.kod, "Menu", *s.nokta(3.6, 0), s.z + 1.95, s.a)); s.koy("Raf", 1.98, .02); s.koy("Raf", 5.3, .02); s.duvar("Otomat", "sag", .32)
        [s.koy("KantinMasa", x, v, (x * 40) % 30) for v in np.arange(4.3, H - .8, 2.15) for x in (1.5, 3.9, 6.3)]; s.dene("Geridonusum", HEP, 1); s.dene("Bitki", HEP, 2)
    if t not in ("wc", "sunucu", "depo", "kantin"): s.dene("Cop", [("sag", .06), ("sol", .06), ("arka", .1), ("arka", .9)], 1)
    s.yuksek = [a for a in s.dolu if max(a[2] - a[0], a[3] - a[1]) > .8 and min(a[2] - a[0], a[3] - a[1]) < .55]
    if t not in ("wc", "sunucu", "depo"):
        s.asili("Saat", [("arka", .5), ("sag", .1), ("sol", .1), ("arka", .3)])
        aday = [(y, x) for x in (.5, .25, .75, .38, .62, .12, .88) for y in ("sol", "sag", "arka")]; rnd.shuffle(aday)
        for _ in range(3): s.asili(rnd.choice(["Tablo"] if t in ("ofis", "baskan", "toplanti") else [f"Afis{i}" for i in range(6)]), aday)
        if t in ("derslik", "pclab", "etut"): s.asili("Pano", aday)
    return s


BAS = lambda i: min(4, max(0, (i + 1) // 2)) * .13
def basamak(i): return BAS(i)


# ---------------------------------------------------------------- üretim
t0 = time.time(); bilgi = []; PENC = {}; LAMBA = {0: [], 1: [], 2: []}; bolgeler = {k: [] for k in range(3)}
diskapi = []
for k in F.DIS_KAPI: a = math.radians(k["yon"]); n = V(math.cos(a), math.sin(a)); diskapi.append((k, V(*k["c"]), n, V(-n[1], n[0])))
DISODA = {k["ad"]: next((o["kod"] for o in F.ODA if o["kat"] == 0 and icinde(c - n * .9, [o["poly"]])), "") for k, c, n, u in diskapi}   # kapının açıldığı oda, koridorsa boş
def dis_delik(kod): return [((37.1, 37.5) if k["ad"] == "Ana" else c - n * a, u, k.get("bosluk", k["en"]), F.KOT[0][0], F.KOT[0][0] + k.get("bosluk_boy", k["boy"])) for k, c, n, u in diskapi if DISODA[k["ad"]] == kod for a in ((0,) if k["ad"] == "Ana" else (.15, .6))]
for kat in range(3):
    odalar = [o for o in F.ODA if o["kat"] == kat]; z0, z1 = F.KOT[kat]; ag = Ag(); D_ = [(c, d, en, z0, z0 + KAPIBOY) for o in odalar for c, d, en in kapi_delik(o)]
    if kat == 0:
        D_ += dis_delik("")
    C = KOR[kat]; w = kabuk(ag, C, kat, "koridor", D_ if kat else [d for d in D_]); bolgeler[kat].append((C, w)); lam = [p for p in lamba(None, C, f"K{kat}", z1, 2.6, 2.6) if not any(icinde(p, [F.bosluk(m)]) for m in F.MERDIVEN if kat < 2)]
    YER[:] = [y for y in YER if not (y[0] == f"K{kat}" and y[1] == "Lamba" and not any(np.allclose(p, y[2:4]) for p in lam))]; LAMBA[kat] += lam
    # kapı kasaları ve kanatları
    for o in odalar:
        P0 = V(*np.mean(o["poly"], 0))
        for c, d, en in kapi_delik(o):
            c = V(*c); n = V(-d[1], d[0]); n = n if n @ (P0 - c) > 0 or icinde(c + n * .4, [o["poly"]]) else -n; n = n if icinde(c + n * .4, [o["poly"]]) else -n; e = (c, d, n); b = .135; kr = "AhsapKoyu"
            for s in (-1, 1): ag.kutu((min(s * en / 2, s * (en / 2 + .07)), -b, z0), (max(s * en / 2, s * (en / 2 + .07)), b, z0 + KAPIBOY + .07), kr, eks=e, bos=("alt",))
            ag.kutu((-en / 2, -b, z0 + KAPIBOY), (en / 2, b, z0 + KAPIBOY + .07), kr, eks=e); ag.yuz([(*(c + d * x + n * y), z0 + .002) for x, y in ((-en / 2, -b), (en / 2, -b), (en / 2, b), (-en / 2, b))][::1 if d[0] * n[1] - d[1] * n[0] > 0 else -1], "Supurgelik", kati=True)
            for s in (-1, 1): f = [(*(c + d * s * en / 2 + n * y), z) for y, z in ((-b, z0), (b, z0), (b, z0 + KAPIBOY), (-b, z0 + KAPIBOY))]; ag.kat(f); ag.kat(f[::-1])
            # tabela: kapının tutamak tarafında, koridor yüzünde
            sag = d if (d[0] * -n[1] - d[1] * -n[0]) < 0 else -d   # koridordan kapıya bakanın sağı
            q = c - n * (b + .012) + sag * (en / 2 + .42); z = z0 + 1.62; h = .075; g = .32
            sol = q - sag * g; sg = q + sag * g; ag.kutu((-g - .01, 0, z - h - .01), (g + .01, .012, z + h + .01), "Koyu", eks=(q, sag, n), bos=("arka",)); ag.levha([(*(sol - n * .002), z - h), (*(sg - n * .002), z - h), (*(sg - n * .002), z + h), (*(sol - n * .002), z + h)], None, "T_" + o["kod"])
            kanat = [(-1, en)] if en < 1.3 else [(-1, en / 2), (1, en / 2)]
            for s, w_ in kanat: KAPI.append(dict(oda=o["kod"], kat=kat, tur="KapiOda", p=[*(c + d * s * en / 2), z0], don=math.degrees(math.atan2(-s * d[0], -s * d[1])) - 90, en=w_, boy=KAPIBOY, ac=[float(v) for v in n], cift=len(kanat) > 1))
    if kat == 0:
        for k, c, n, u in diskapi:   # dış kapı: eşik, kasa, kanat
            en, b, zb = k["en"], k["boy"], z0; tur = "KapiCam" if k["tip"] == "cam" else "KapiAhsapCam"; kr = "Metal" if tur == "KapiCam" else "AhsapKoyu"; e = (c, u, -n)
            if k["ad"] != "Ana":
                ag.kutu((-en / 2, -.06, -.1), (en / 2, .5, z0), "Mermer", kati=True, eks=e, bos=("alt",)); [ag.kutu((min(s * en / 2, s * (en / 2 - .06)), -.02, z0), (max(s * en / 2, s * (en / 2 - .06)), .45, z0 + b), kr, kati=True, eks=e, bos=("alt",)) for s in (-1, 1)]; ag.kutu((-en / 2, -.02, z0 + b - .06), (en / 2, .45, z0 + b + .06), kr, eks=e)
                en -= .12; b -= .06
            else:   # rüzgârlığın tavanı ve zemini
                ag.yuz([(*(c + u * x - n * y), z0 + 2.74) for x, y in ((-2.1, 0), (2.1, 0), (3.1, 1.2), (-3.1, 1.2))], "Tavan"); ag.kutu((-2.1, 0, z0 - .2), (2.1, 1.3, z0 + .003), "KarmaZemin", kati=True, eks=e, bos=("alt",))
            for s in ((-1, 1) if en > 1.2 else (-1,)): w_ = en / 2 if en > 1.2 else en; h = c + u * s * en / 2 - n * .05; KAPI.append(dict(oda=DISODA[k["ad"]], kat=0, tur=tur, p=[*h, z0], don=math.degrees(math.atan2(-s * u[0], -s * u[1])) - 90, en=w_ - .01, boy=b, ac=[float(v) for v in -n], cift=en > 1.2, dis=k["ad"]))
    if kat < 2: [merdiven(ag, m, kat) for m in F.MERDIVEN]
    bilgi.append((f"K{kat}", ag.nesne(f"K{kat}")))
    for o in odalar:
        ag = Ag(); C = [list(map(list, o["poly"]))]; D_ = [(c, d, en, z0, z0 + KAPIBOY) for c, d, en in kapi_delik(o)]
        if kat == 0: D_ += dis_delik(o["kod"])
        w = kabuk(ag, C, kat, o["tip"], D_); bolgeler[kat].append((C, w)); LAMBA[kat] += lamba(o, C, o["kod"], z1)
        if o["tip"] == "amfi":   # basamaklar
            s = Oda(o); e = (s.or_, s.u, s.v)
            for i in range(1, 5): v0 = 3.9 + (2 * i - 1) * 1.32 - .55; ag.kutu((0, v0, z0), (s.W, s.H if i == 4 else v0 + 2.64, z0 + .13 * i), "HaliKoyu", kati=True, eks=e, bos=("alt",)); ag.kutu((0, v0 - .006, z0 + .13 * i - .02), (s.W, v0 + .03, z0 + .13 * i + .003), "Sari", eks=e, bos=("alt",))
        esyala(o, w); bilgi.append((o["kod"], ag.nesne(o["kod"])))

# koridor eşyaları: duvar boyunca boş yer arar
for kat in range(3):
    C, w = bolgeler[kat][0]; z0 = F.KOT[kat][0]; kod = f"K{kat}"; kap = [(V(x, y), en) for o in F.ODA if o["kat"] == kat for x, y, _, en in o["kapi"]] + [((V(37.1, 37.5) if k["ad"] == "Ana" else c), k.get("bosluk", k["en"])) for k, c, n, u in diskapi if kat == 0]; mb = [F.bosluk(m) for m in F.MERDIVEN]; kon = []; duv = []
    for c in C:
        c = c if (alan(c) > 0) == (c is C[0]) else c[::-1]
        for p, q in zip(c, c[1:] + c[:1]):
            p, q = V(*p), V(*q); L = np.linalg.norm(q - p)
            if L > 1.2: u = (q - p) / L; duv += [(p + u * s, u, V(-u[1], u[0]), min(s, L - s)) for s in np.arange(.6, L - .5, .3)]
    def ara(ad, en, der, sart=None, n=1, kon_ara=.25, asili=False, sec=None, z=0):
        D2 = duv[:]; rnd.shuffle(D2); D2.sort(key=sec) if sec else None; say = 0
        for p, u, nn, kenar in D2:
            if say >= n: break
            if kenar < en / 2 + .05 or any(np.linalg.norm(p - k) < en / 2 + e / 2 + (.95 if asili else .55) for k, e in kap) or any(np.linalg.norm(p - q) < (en + e) / 2 + kon_ara for q, e in kon): continue
            if any(abs((m - p) @ u) < en / 2 + g / 2 + .05 and abs((m - p) @ nn) < .8 and (asili or a < z0 + (.95 if ad == "Bank" else 1.95 if ad in ("Dolaplar", "Otomat") else .8)) for m, _, g, a, b in w): continue
            O = [p + u * x + nn * y for x in (-en / 2, 0, en / 2) for y in (.05, der + .1)]
            if any(not icinde(o, C) for o in O) or any(icinde(p + nn * y + u * x, [b]) for b in mb for y in (.1, der + .7) for x in (-en / 2, en / 2)): continue
            if not asili and not icinde(p + nn * (der + 1.35), C): continue
            YER.append((kod, ad, *(p + nn * (.32 if ad == "Bank" else .28 if ad == "Bitki" else .45 if ad.startswith("Kanepe") else .005)), z0 + z, math.degrees(math.atan2(nn[0], nn[1])) % 360)); kon.append((p, en)); say += 1
    # lobinin ortası: oturma adaları
    orta = [("Kanepe", 38.6, 30.6, 0), ("KanepeLaci", 38.6, 32.9, 180), ("Sehpa", 38.6, 31.75, 0), ("Bitki", 40.3, 31.7, 0)] if kat == 0 else [("EtutMasa", 36.0, 31.2, 0), ("EtutMasa", 39.4, 31.2, 0), ("EtutMasa", 36.0, 34.6, 0), ("EtutMasa", 39.4, 34.6, 0), ("KanepeLaci", 34.6, 41.6, 180), ("Sehpa", 34.6, 40.4, 0), ("Bitki", 32.8, 41.8, 0), ("Bitki", 41.9, 33.0, 0)]
    for ad, x, y, a in orta: YER.append((kod, ad, x, y, z0, a)); kon.append((V(x, y), 1.5))
    lobi = V(33.5, 34); ana = lambda t: np.linalg.norm(t[0] - lobi)
    if kat == 0: YER.append((kod, "Baslik", 32.72, 24.2, z0 + 2.3, 270)) if False else None; ara("Rehber", 1.7, .1, asili=True, sec=ana); ara("Baslik", 5.0, .1, asili=True, sec=ana, z=2.3); ara("Otomat", .95, .8, n=2, sec=ana)
    ara(f"KatNo{kat}", 1.2, .1, asili=True, sec=ana, n=1); ara("Kanepe", 1.95, .85, n=2 if kat else 3, sec=ana); ara("Bitki", .55, .55, n=9, kon_ara=1.6); ara("Bank", 1.6, .6, n=8, kon_ara=.8); ara("Dolaplar", 1.85, .5, n=4); ara("Geridonusum", 1.1, .4, n=2, kon_ara=2); ara("Yangin", .25, .2, n=5, asili=True, kon_ara=2.5)
    ara("Pano", 2.1, .1, n=4, asili=True, kon_ara=.6); [ara(f"Afis{i}", .65, .1, n=2, asili=True, kon_ara=.3) for i in range(6)]; ara("Tablo", 1.0, .1, n=3, asili=True, kon_ara=.4)
for k, c, n, u in diskapi:
    if not k["ad"].startswith("Kantin"): p = c - n * (1.9 if k["ad"] == "Ana" else .9); YER.append(("K0", "Cikis", *p, F.KOT[0][1] - .3, math.degrees(math.atan2(-n[0], -n[1])) % 360))

# ---------------------------------------------------------------- ışık haritası: üç kat yan yana; R genel ışık, G yere vuran güneş
PX = 6; X0, Y0, GEN, BOY = -4.0, -4.0, 68, 68; w, h = GEN * PX, BOY * PX; IMG = np.zeros((h, 3 * w, 4), np.float32); IMG[..., 3] = 1
q = (.34178162, -.28073305, .10776333, .8903715); f = V(2 * (q[0] * q[2] + q[3] * q[1]), 2 * (q[1] * q[2] - q[3] * q[0]), 1 - 2 * (q[0] ** 2 + q[1] ** 2)); a = math.radians(F.YER[2]); g = V(f[0] * math.cos(a) + f[2] * math.sin(a), -f[0] * math.sin(a) + f[2] * math.cos(a), f[1])   # güneşin gidişi, bina ekseninde
gx, gy = np.meshgrid(X0 + (np.arange(w) + .5) / PX, Y0 + (np.arange(h) + .5) / PX); N = np.stack([gx.ravel(), gy.ravel()], 1)
def maske(C):
    r = np.zeros(len(N), bool)
    for c in C:
        for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
            if y0 != y1: r ^= ((y0 > N[:, 1]) != (y1 > N[:, 1])) & (N[:, 0] < (x1 - x0) * (N[:, 1] - y0) / (y1 - y0) + x0)
    return r
for kat in range(3):
    R = np.zeros(len(N), np.float32); G = np.zeros(len(N), np.float32); dolu = np.zeros(len(N), bool); z0, z1 = F.KOT[kat]; LL = np.array(LAMBA[kat])
    for C, W in bolgeler[kat]:
        m = maske(C); i = np.flatnonzero(m); P = N[i]; r = np.full(len(i), .43, np.float32); gs = np.zeros(len(i), np.float32); L2 = np.array([p for p in LL if icinde(p, C)])
        if len(L2):
            for p in L2: r += .30 / (1 + ((P - p) ** 2).sum(1) / 2.2) ** 1.5
        for c, n, en, a, b in W:
            d = P - c; dn = -(d @ n); ds = d @ V(-n[1], n[0]); r += .62 * en * (b - a) * np.clip(dn + .3, 0, None) / (dn ** 2 + ds ** 2 + 1.1) ** 1.5 * (dn > -.05)
            if g[:2] @ n < -.02 and g[2] < 0:   # güneş pencereden giriyor: yerdeki nokta geriye izlenir
                t = dn / -(g[:2] @ n); za = z0 - g[2] * t; yan = ds - (g[:2] @ V(-n[1], n[0])) * t; ic_ = np.minimum(np.minimum(za - a, b - za), en / 2 - abs(yan)); cita = np.minimum(abs(yan), abs(za - (a + (b - a) * .68))); gs = np.maximum(gs, np.clip(ic_ * PX + .5, 0, 1) * np.clip(cita * 9, .25, 1) * (dn > 0))
        R[i], G[i], dolu[i] = np.minimum(r, 1.25), gs, True
    A = R.reshape(h, w); B = G.reshape(h, w); K = dolu.reshape(h, w)
    for _ in range(5):   # duvar içine taşır, kenarda koyu çizgi olmasın
        s = np.zeros_like(A); n = np.zeros_like(A)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): s += np.roll(A * K, (dy, dx), (0, 1)); n += np.roll(K.astype(np.float32), (dy, dx), (0, 1))
        y = ~K & (n > 0); A[y] = s[y] / n[y]; K = K | y
    A[~K] = .8   # bina dışı: dış kapıların yüzü
    for _ in range(2): A = (A * 2 + np.roll(A, 1, 0) + np.roll(A, -1, 0) + np.roll(A, 1, 1) + np.roll(A, -1, 1)) / 6
    IMG[:, kat * w:(kat + 1) * w, 0] = A / 1.25; IMG[:, kat * w:(kat + 1) * w, 1] = B
im = bpy.data.images.new("Isik", 3 * w, h, alpha=False); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(IMG.ravel()); im.filepath_raw = os.path.join(CIK, "Textures/Isik.png"); im.file_format = "PNG"; im.save()

for o in bpy.data.objects: o.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(CIK, "Models/Ic.fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False)
say = {}; [say.__setitem__(y[1], say.get(y[1], 0) + 1) for y in YER]
veri = dict(kat=[dict(alt=a, ust=b) for a, b in F.KOT], alan=[X0, Y0, GEN, BOY], bolge=[dict(kod=f"K{k}", ad="", tip="koridor", kat=k, cizgi=[dict(n=[v for p in c for v in p]) for c in KOR[k]]) for k in range(3)] + [dict(kod=o["kod"], ad=o["ad"], tip=o["tip"], kat=o["kat"], cizgi=[dict(n=[float(v) for p in o["poly"] for v in p])]) for o in F.ODA],
            yer=[dict(b=b, e=e, p=[round(float(v), 3) for v in p], a=round(float(p_a), 1)) for b, e, *p, p_a in YER], kapi=[{**k, "p": [round(float(v), 3) for v in k["p"]], "don": round(float(k["don"]) % 360, 2)} for k in KAPI],
            esya=[dict(ad=a, kati=[v for k in e["kati"] for v in k], otur=[dict(tip=x[0], p=x[1:]) for x in e["otur"]]) for a, e in ESYA.items()])
json.dump(veri, open(os.path.join(CIK, "Data/Fakulte.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print("IC kabuk ucgen", sum(n for _, n in bilgi), "esya", len(YER), "kapi", len(KAPI), "sure", round(time.time() - t0, 1)); print(say)
T = {b: 0 for b, _ in bilgi}
for b, e, *_ in YER: T[b] += 1
print("BOS ODALAR", [b for b, n in T.items() if n < 6]); print("PENCERESIZ", [b["kod"] for b, (c, w) in zip([x for k in range(3) for x in [dict(kod=f"K{k}")] + [o for o in F.ODA if o["kat"] == k]], [x for k in range(3) for x in bolgeler[k]]) if not w])
