"""İnce işçilik: meydan ve mühendislik binalarının ortak ayrıntı parçaları (30 Aralık 2026).

kampus_kit'ten SONRA yıldızla alınır; cephe, pencere, klima ve yazi adları buradakilerle değişir:

    from kampus_kit import *
    import kampus_kit as K
    from kampus_ince import *

ICLI = True iken (içi gezilen CMPE üretilirken) pencere, cephe ve çarpışma kitin eski hâliyle çalışır: iç mekân o ölçülere göre delinir.
"""
import math, os, random
import numpy as np
from contextlib import contextmanager
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
import kampus_kit as K
from kampus_kit import yerel, kutu, silindir, genislet

ICLI = False


# Duvara yapışan parçalar arka yüzü olmayan ucuz kutulardır (10 üçgen) ve yalnızca yakın modelde çizilir.
ham_pencere = K.pencere


def cephe(*a, gir=None, **k): return K.cephe(*a, gir=gir if gir is not None else .16 if ICLI else .26, **k)   # cam duvarın 26 cm içinde: gölge 40 metreden okunur


@contextmanager
def cep(a, b):
    """a'dan b'ye duvar (binanın saat yönünün tersine sırasıyla). İçinde x duvar boyunca gider, dışarısı -y. Verdiği değer duvarın boyu."""
    with yerel(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))): yield math.dist(a, b)


def cita(x0, x1, z0, z1, d, renk="BeyazKirli", y=0., uzak=False, yuz="oyud"):
    """Duvardan d kadar çıkan parça. yuz: çizilecek yüzler (o ön, y yanlar, u üst, d alt)."""
    p = lambda x, o, z: (*K._g((x, -y - o)), K._z(z)); L = x1 - x0; H = z1 - z0
    for M in K._hedef(uzak):
        if "o" in yuz: K._dortgen(M, renk, [p(x0, d, z0), p(x1, d, z0), p(x1, d, z1), p(x0, d, z1)], [(.3, .55), (.5, .55), (.5, .75), (.3, .75)], [(0, z0), (L, z0), (L, z1), (0, z1)])
        if "y" in yuz:
            for a, b in (((x0, 0), (x0, d)), ((x1, d), (x1, 0))): K._dortgen(M, renk, [p(*a, z0), p(*b, z0), p(*b, z1), p(*a, z1)], [(.3, .5), (.4, .5), (.4, .7), (.3, .7)], [(0, z0), (d, z0), (d, z1), (0, z1)])
        if "u" in yuz: K._dortgen(M, renk, [p(x0, d, z1), p(x1, d, z1), p(x1, 0, z1), p(x0, 0, z1)], [(.4, .95)] * 4, [(0, 0), (L, 0), (L, d), (0, d)])
        if "d" in yuz: K._dortgen(M, renk, [p(x0, 0, z0), p(x1, 0, z0), p(x1, d, z0), p(x0, d, z0)], [(.4, .3)] * 4, [(0, 0), (L, 0), (L, d), (0, d)])


def cevre(plan, z0, z1, d, renk="BeyazKirli", atla=(), uzak=False):
    """Kütleyi dolaşan silme. Köşelerde açık kalmaz."""
    p = K._ccw(plan)
    for i, (a, b) in enumerate(zip(p, p[1:] + p[:1])):
        if i in atla: continue
        with cep(a, b) as L: cita(-d, L + d, z0, z1, d, renk, uzak=uzak)


def pencere(x, y, z, en, boy, tip="ikili", yon=270, cerceve="Beyaz", cik=None):
    """Kitin penceresi, kalın söve ve damlalıklı denizlikle: cam sövenin 12 cm gerisinde kalır."""
    kapi = tip in ("kapi", "camkapi")
    if ICLI: return ham_pencere(x, y, z, en, boy, tip, yon, cerceve, cik if cik is not None else .06)
    ham_pencere(x, y, z, en, boy, tip, yon, None)
    if not cerceve: return
    c = (cik if cik is not None else .06 if kapi else .13) + .03; e, k = en / 2, .08
    with yerel(x, y, yon + 90):
        for x0, x1 in ((-e - k, -e), (e, e + k)): cita(x0, x1, z, z + boy + k, c, cerceve, yuz="oy")
        cita(-e, e, z + boy, z + boy + k, c, cerceve, yuz="oud")
        if cik is None and not kapi and z > .3 and en > .6: cita(-e - .13, e + .13, z - .1, z - .005, .25, yuz="oyd" if z > 2.5 else "oyu")


def klima(x, y, z, yon=270):
    """Duvar kliması, kitinkinin beşte biri üçgenle (bina başına onlarcası var)."""
    with yerel(x, y, yon):
        X = lambda o, s, t: (*K._g((o, s)), K._z(z + t)); q = lambda o, s0, s1, t0, t1, r, k=.6: K._dortgen(K._S["L0"], r, [X(o, s0, t0), X(o, s1, t0), X(o, s1, t1), X(o, s0, t1)], [(.5, k)] * 4)
        kutu((.24, 0, z), (.3, .84, .58), "BeyazKirli", uzak=False); K._dortgen(K._S["L0"], "Antrasit", [X(.395, -.12 + .23 * math.cos(math.tau * i / 10), .23 * math.sin(math.tau * i / 10)) for i in range(10)], [(.5, .5)] * 10)
        for t in (-.12, 0, .12): q(.4, -.33, .09, t - .009, t + .009, "GriAcik")
        q(.4, -.13, -.11, -.22, .22, "GriAcik"); q(.396, .2, .38, -.2, .2, "Gri", .4)
        with yerel(don=90):
            for s in (-.3, .3): cita(s - .02, s + .02, z - .33, z - .29, .4, "GriKoyu")
            cita(.44, .5, max(z - .75, .04), z + .1, .06)


K.klima = klima   # kutle() pencere altlarına kendiliğinden astıklarında da bunu kullansın


def _sade(h, e):
    """Kapalı hattı e payıyla sadeleştirir (Douglas-Peucker)."""
    def dp(p):
        if len(p) < 3: return p
        u = np.subtract(p[-1], p[0]); l = np.hypot(*u); m = [abs(u[0] * (q[1] - p[0][1]) - u[1] * (q[0] - p[0][0])) / l if l > 1e-9 else math.dist(q, p[0]) for q in p]; i = int(np.argmax(m))
        return [p[0], p[-1]] if m[i] < e else dp(p[:i + 1])[:-1] + dp(p[i:])
    k = max(range(len(h)), key=lambda i: math.dist(h[0], h[i])); return dp(h[:k + 1])[:-1] + dp(h[k:] + h[:1])[:-1]


def yazi(metin, x, y, z, boy, renk="Siyah", yon=270, kalin=.04, ortala=True, aralik=1.0):
    """Kitin yazısı, harf hatları sadeleştirilmiş: yarı sayıda üçgen."""
    import bpy, bmesh, glob
    if K._font is None: K._font = bpy.data.fonts.load(glob.glob(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Inter.woff2"))[0])
    cu = bpy.data.curves.new("y", "FONT"); cu.body = metin; cu.font = K._font; cu.size = boy * 1.37; cu.resolution_u = 2; cu.space_character = aralik; cu.align_x = "CENTER" if ortala else "LEFT"; cu.align_y = "CENTER"; o = bpy.data.objects.new("y", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    n = np.array(K._yon(yon)); d = np.array([-n[1], n[0]]); c = np.array(K._g((x, y))); z = K._z(z); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.verts.index_update(); gor = set()
    for v0 in bm.verts:   # her harf parçası: dış hat ve delikleri
        if v0 in gor: continue
        ada, yig = set(), [v0]
        while yig:
            v = yig.pop()
            if v not in ada: ada.add(v); yig += [e.other_vert(v) for e in v.link_edges]
        gor |= ada; kalan = dict.fromkeys(sorted((v for v in ada if any(e.is_boundary for e in v.link_edges)), key=lambda v: v.index)); hat = []   # sıralı: her üretim aynı sonucu versin
        while kalan:
            v = next(iter(kalan)); del kalan[v]; h = [v]
            while (w := next((e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v) in kalan), None)): h.append(w); kalan.pop(w); v = w
            if len(h) > 2: h = _sade([(v.co.x, v.co.y) for v in h], boy * (.025 if boy > .22 else .05 if boy > .15 else .08)); len(h) > 2 and hat.append(h)
        if not hat: continue
        duz = [q for h in hat for q in h]
        for t in tessellate_polygon([[Vector((*q, 0)) for q in h] for h in hat]):
            P = [duz[i] for i in t]; s = (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[1][1] - P[0][1]) * (P[2][0] - P[0][0])
            if abs(s) > 1e-9: K._dortgen(K._S["L0"], renk, [(*(c + d * q[0] + n * kalin), z + q[1]) for q in (P if s > 0 else P[::-1])], [(.5, .7)] * 3)
    bm.free()


# cep() içinde: x duvar boyunca, z yerden
def derz(L, zler=(), xler=(), z0=0., z1=3., renk="GriAcik"):
    """Sağır duvarı bölen sıva fugaları."""
    for z in zler: cita(0, L, z - .025, z + .025, .02, renk, yuz="od")
    for x in xler: cita(x - .025, x + .025, z0, z1, .02, renk, yuz="oy")


def oluk(x, z1, z0=.12, kal=.1, hazne=True, renk="BeyazKirli"):
    """Yağmur borusu: hazne, kelepçeler, dipte dirsek."""
    cita(x - kal / 2, x + kal / 2, z0, z1, kal, renk, yuz="oy"); cita(x - .06, x + .06, z0 - .04, z0 + .1, .24, renk, yuz="oyu")
    if hazne: cita(x - .13, x + .13, z1 - .05, z1 + .2, .2, renk)
    n = max(1, int((z1 - z0) / 3.2))
    for i in range(n): z = z0 + (z1 - z0) * (i + .6) / n; cita(x - .08, x + .08, z, z + .06, kal + .02, "Gri", yuz="oyd")


def nervurler(a, b, say, ara, z0, z1, en=.24, der=.34, renk="Beyaz", denizlik=()):
    """Pencere aralarında zeminden çatıya tek parça dikey nervürler ve kat boyunca kesintisiz denizlikler: kutle'nin kat kat çizdiğinden ucuz. Uzak modelde de var."""
    with cep(a, b) as L:
        for i in range(say + 1): s = L / 2 + (i - say / 2) * ara; cita(s - en / 2, s + en / 2, z0, z1, der, renk, uzak=True, yuz="oyd")
        for z in denizlik: cita(.02, L - .02, z - .09, z, .1, yuz="ou")


def menfez(x, z, w=.9, h=.6, renk="GriAcik", n=5):
    """Panjurlu havalandırma."""
    cita(x - w / 2, x + w / 2, z - h / 2, z + h / 2, .07, renk); q = lambda s, o, t: (*K._g((s, -o)), K._z(t)); w2, h2 = w / 2 - .06, h - .12; b = z - h / 2 + .06
    K._dortgen(K._S["L0"], "GriKoyu", [q(x - w2, .075, b), q(x + w2, .075, b), q(x + w2, .075, b + h2), q(x - w2, .075, b + h2)], [(.5, .3)] * 4)
    for i in range(n): t = b + h2 * i / n; K._dortgen(K._S["L0"], renk, [q(x - w2, .115, t), q(x + w2, .115, t), q(x + w2, .08, t + h2 / n * .8), q(x - w2, .08, t + h2 / n * .8)], [(.5, .6)] * 4)


def pano(L, katlar, ust, n, en=.4, d=.12, panjur=True):
    """Sağır alın duvarı: kat silmeleri, aralarda ayaklar, üst gözlerde panjur."""
    for z in katlar: cita(0, L, z - .1, z + .1, d, "Beyaz", yuz="oud")
    for i in range(n + 1): s = en / 2 + (L - en) * i / n; cita(s - en / 2, s + en / 2, .32, ust, d + .03, "Beyaz", yuz="oy")
    for i in range(0, n, 2) if panjur else (): menfez(en / 2 + (L - en) * (i + .5) / n, ust - .75, 1.0, .55)


def lamba(x, z): cita(x - .11, x + .11, z - .16, z + .16, .1, "SariAcik"); cita(x - .15, x + .15, z + .16, z + .21, .16, "Antrasit"); cita(x - .13, x + .13, z - .2, z - .16, .13, "Antrasit")


def servis_kapi(x, en=1.2, boy=2.2, sacak_=True, z=0., renk="GriOrta"):
    """Sac servis ya da kaçış kapısı: kasa, iki kanat fitili, kol, eşik, üstünde betonarme saçak ve lamba."""
    a, b = x - en / 2, x + en / 2; cita(a, b, z + .04, z + boy, .05, renk); cita(a, b, z + .12, z + .5, .065, "GriKoyu")
    for s, e in ((a - .09, a), (b, b + .09)): cita(s, e, z, z + boy + .09, .11, "GriAcik")
    cita(a, b, z + boy, z + boy + .09, .11, "GriAcik"); cita(b - .22, b - .08, z + 1.0, z + 1.06, .12, "Metal"); en > 1.5 and cita(x - .015, x + .015, z + .04, z + boy, .07, "GriKoyu")
    if sacak_: cita(a - .35, b + .35, z + boy + .28, z + boy + .4, .85, "Beyaz"); lamba(b + .32, z + 1.95)


def sundurma_kapi(x, en=2.6, boy=2.7):
    """Atölyenin yatay nervürlü çelik kapısı."""
    a, b = x - en / 2, x + en / 2; cita(a, b, .05, boy, .05, "Gri")
    for i in range(8): z = .28 + (boy - .3) * i / 8; cita(a, b, z, z + .07, .075, "GriAcik")
    for s, e in ((a - .12, a), (b, b + .12)): cita(s, e, 0, boy + .3, .13, "GriAcik")
    cita(a - .12, b + .12, boy, boy + .32, .2, "GriAcik"); cita(a - .4, b + .4, boy + .5, boy + .62, 1.0, "Beyaz"); lamba(b + .55, 2.3)


def isik(x, y, z, L=1.25, don=0):
    """Tavana asılı floresan. z: tavan kotu."""
    kutu((x, y, z - .05), (L, .16, .08), "Beyaz", don=don, uzak=False)


def projektor(x, y, z, yon):
    """Parapet üstünde aşağı bakan projektör."""
    with yerel(x, y, yon - 90): kutu((0, -.1, z + .18), (.05, .05, .36), "GriKoyu", uzak=False); kutu((0, .16, z + .42), (.42, .16, .32), "Antrasit", egim=-28, uzak=False)


def cati_klima(x, y, z, don=0, en=1.5, der=.95, yuk=1.25):
    """Çatı dış ünitesi: ayaklar, koyu ızgaralı iki yüz, üstte pervane."""
    with yerel(x, y, don, z):
        kutu((0, 0, .08), (en * .8, der * .8, .16), "GriKoyu", uzak=False)
        kutu((0, 0, .16 + yuk / 2), (en, der, yuk), "BeyazKirli", uzak=False); silindir(0, 0, .16 + yuk, .22 + yuk, der * .4, "Antrasit", n=8, uzak=False)
        for a in (0, 180):
            with yerel(don=a): cita(-en / 2 + .1, en / 2 - .1, .3, yuk * .56, .02, "Gri", y=der / 2, yuz="o"); cita(-en / 2 + .1, en / 2 - .1, yuk * .62, yuk, .02, "Gri", y=der / 2, yuz="o")


def _cati_esya(k, rnd, gizli):
    """kutle() düz çatılara bunu çağırır: klima, ayaklı su deposu, ayaklı güneş enerjisi. Kitinkinde depo ve paneller çatıdan yüksekte, havada duruyordu."""
    P, z = k["P"], k["z1"]; r = random.Random(int(abs(P[0][0] * 5 + P[0][1] * 11))); alan = abs(K._alan(P)); xs, ys = zip(*P); ic = genislet(P, -1.7); a = math.degrees(math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]))
    for _ in range(int(min(max(alan / 110, 1), 8))):
        for _ in range(12):
            x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
            if K._icinde(x, y, ic) and not any(K._icinde(x, y, h) for h in k["IC"]) and not gizli((x, y), z + .4): break
        else: continue
        K._eks.append((x, y, a, 0.)); t = r.random()
        if t < .5: cati_klima(0, 0, z, 0, 1.2, .8, 1.0)
        elif t < .78: depo(0, 0, z, 1)
        else: gunes_isi(0, 0, z)
        K._eks.pop()


K._cati_esya = _cati_esya


def depo(x, y, z, n=3):
    """Beton ayak üstünde silindir su deposu."""
    for i in range(n): kutu((x + i * 1.25, y, z + .25), (.8, .8, .5), "Beton", uzak=False); silindir(x + i * 1.25, y, z + .5, z + 1.8, .58, "BeyazKirli", n=10, uzak=False); silindir(x + i * 1.25, y, z + 1.8, z + 2.0, .58, "GriAcik", n=10, r2=.16, uzak=False)


def gunes_isi(x, y, z, don=0):
    """Kıbrıs çatılarının güneş enerjisi: eğik panel, ayaklar, yatık depo."""
    with yerel(x, y, don, z):
        kutu((0, 0, .62), (1.9, 1.15, .06), "Lacivert", egim=35, uzak=False); kutu((0, .72, 1.3), (1.75, .5, .5), "GriAcik", uzak=False)
        for s in (-.8, .8): kutu((s, .55, .55), (.06, .06, 1.1), "GriKoyu", uzak=False); kutu((s, -.42, .16), (.06, .06, .34), "GriKoyu", uzak=False)


def _cap_c(plan, z, ic=()):
    """Yatay çarpışma yüzü, iki yöne de. Kitinki tek yönlü: revak ve saçak tavanından yukarı zıplayan oyuncu kata giriyordu."""
    ph = [[Vector((*p, 0)) for p in plan]] + [[Vector((*p, 0)) for p in h] for h in ic]; duz = [q for h in ph for q in h]
    for t in tessellate_polygon(ph):
        P = [(duz[i].x, duz[i].y) for i in t]; s = (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[1][1] - P[0][1]) * (P[2][0] - P[0][0])
        if abs(s) < 1e-9: continue
        P = P if s > 0 else P[::-1]; K._S["C"].yuz([(*q, z) for q in P], "c", None); K._S["C"].yuz([(*q, z - .012) for q in P[::-1]], "c", None)


_ham_cap = K._cap_c
K._cap_c = lambda *a: (_ham_cap if ICLI else _cap_c)(*a)


def kanal(yol, z, en=.55, renk="Metal"):
    """Çatıda havalandırma kanalı: ayaklar üstünde, köşelerde kesintisiz."""
    for (x0, y0), (x1, y1) in zip(yol, yol[1:]):
        L = math.dist((x0, y0), (x1, y1))
        with yerel(x0, y0, math.degrees(math.atan2(y1 - y0, x1 - x0)), z):
            kutu((L / 2, 0, .2 + en / 2), (L + en, en, en), renk, uzak=False)
            for i in range(1, max(2, int(L / 2.4))): t = L * i / max(2, int(L / 2.4)); kutu((t, 0, .2 + en / 2), (.06, en + .08, en + .08), "GriAcik", uzak=False); kutu((t, 0, .1), (.1, en * .8, .2), "GriKoyu", uzak=False)


def cati_oluk(plan4, z, yuk, mahya, sacak, inis=(-1, 1), renk="Kiremit"):
    """Beşik çatının mahya kiremidi, iki saçak boyunca yağmur oluğu ve köşelerde duvara dönen iniş borusu."""
    (x0, y0), (x1, y1) = plan4[0], plan4[2]; L, W = (x1 - x0, y1 - y0)[::1 if not mahya else -1]; za = z - yuk / (W / 2) * sacak
    with yerel((x0 + x1) / 2, (y0 + y1) / 2, 90 * mahya):
        kutu((0, 0, z + yuk + .03), (L + 2 * sacak + .06, .34, .12), renk, uzak=False)
        for a in (0, 180):
            with yerel(don=a):
                kutu((0, -W / 2 - sacak - .07, za - .07), (L + 2 * sacak, .14, .13), "BeyazKirli", uzak=False)
                for s in inis if a == 0 else [-t for t in inis]:
                    x = s * (L / 2 - .25); kutu((x, -W / 2 - sacak / 2 - .02, za - .2), (.09, sacak + .16, .09), "BeyazKirli", uzak=False)
                    with yerel(0, -W / 2): oluk(x, za - .2, hazne=False)
