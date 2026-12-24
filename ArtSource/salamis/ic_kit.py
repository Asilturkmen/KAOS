"""Dükkân içi kiti. Oda ekseni: +x yola bakar, x = 0 cam hizası, içerisi x < 0; y yoldan bakınca soldan sağa, y = 0 ortası; z = 0 döşeme.
Her yüz köşesinde: renk (RGB) + desen numarası (A), uv0 = metre, uv1.xy + uv2.x = Cycles'ta hesaplanmış ışık, uv2.y = kendi ışığı.
Desenleri SalamisIc.shader çizer, doku dosyası yoktur."""
import bpy, math, random
import numpy as np
from contextlib import contextmanager
from mathutils import Vector, Matrix
DESEN = dict(duz=0, lambri=1, parke=2, tugla=3, isik=4, smermer=5, karo=6, desenli=7, kapitone=8, tahta=9, tel=10, afis=11, urun=12, sise=13, ekran=14, perde=15, bmermer=16, metal=17, bitki=18, hali=19, yaprak=20, metro=21, kitap=22, cam=23, ahsap=24, mozaik=25, ekose=26)
RENK = dict(beyaz="f1efe9", krem="ece0c8", gri="9a9da1", grikoyu="4c4f55", antrasit="2b2d32", siyah="141417", kahve="6b452c", koyukahve="3a2418", ahsap="a8743f", acikahsap="cfa36c", ceviz="5e3a22", kirmizi="b3221f", bordo="5e1620", turuncu="d9702a", taba="9c5a2b", sari="e8b62c", hardal="c9952f", yesil="2f6e45", koyuyesil="1d4632",
    acikyesil="7ea65e", mavi="2563b8", lacivert="1b2a52", turkuaz="2f9aa0", pembe="e58fb1", acikpembe="f0c4cf", mor="6d3f98", bej="cdb998", tugla="8a4b34", koyutugla="6a3626", krom="c3c7cb", metal="8e9299", altin="c79a45", yaprak="3f7a35", yaprak2="69a043", kum="d6c3a0", fume="55585e")
def font(ad):
    """Windows yazı tipi; yoksa Blender'ın kendi yazısı kullanılır."""
    import os
    y = "C:/Windows/Fonts/" + ad; return (next((f for f in bpy.data.fonts if f.filepath == y), None) or bpy.data.fonts.load(y)) if os.path.exists(y) else None
def rgb(r):
    if isinstance(r, (tuple, list)): return tuple(r)
    h = RENK.get(r, r); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


class Oda:
    def __init__(s, kod, w, D, h, tohum=1):
        s.kod, s.w, s.D, s.h = kod, w, D, h; s.v, s.f, s.n, s.uv, s.c, s.e = [], [], [], [], [], []; s.kati, s.isiklar, s.y = [], [], [Matrix.Identity(4)]; s.r = random.Random(tohum)
    @contextmanager
    def yer(s, x=0, y=0, z=0, don=0, egim=0):
        s.y.append(s.y[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(don), 4, "Z") @ Matrix.Rotation(math.radians(egim), 4, "Y")); yield; s.y.pop()
    # ------------------------------------------------ temel parçalar
    def yuz(s, P, renk, desen="duz", uv=None, isik=0.0, N=None):
        """P: dışarıdan bakınca saat yönünün tersine 3-4 nokta. isik: kendi ışığı (desen 'isik', 'ekran', 'sise' için)."""
        M = s.y[-1]; q = [M @ Vector(p) for p in P]; n = (q[1] - q[0]).cross(q[2] - q[0]); n = n.normalized() if n.length > 1e-9 else Vector((0, 0, 1)); k = len(s.v); s.v += [tuple(p) for p in q]; s.f.append(tuple(range(k, k + len(q)))); R = M.to_3x3()
        s.n.append([tuple((R @ Vector(m)).normalized()) for m in N] if N else [tuple(n)] * len(q))
        if uv is None: a = (Vector(P[1]) - Vector(P[0])).length; b = (Vector(P[-1]) - Vector(P[0])).length; uv = [(0, 0), (a, 0), (a, b), (0, b)][:len(P)]
        s.uv.append(uv); s.c.append((*rgb(renk), DESEN[desen] * 8 / 255)); s.e.append(isik)
    def duzlem(s, o, u, v, renk, desen="duz", gen=.55, isik=0.0, uv0=(0, 0)):
        """o köşesinden u ve v yönünde dikdörtgen; ışık için küçük karelere bölünür. Ön yüz u x v yönündedir."""
        o, u, v = Vector(o), Vector(u), Vector(v); L, H = u.length, v.length; a, b = max(1, round(L / gen)), max(1, round(H / gen))
        for i in range(a):
            for j in range(b): t = lambda p, q: tuple(o + u * p / a + v * q / b); w = lambda p, q: (uv0[0] + L * p / a, uv0[1] + H * q / b); s.yuz([t(i, j), t(i + 1, j), t(i + 1, j + 1), t(i, j + 1)], renk, desen, [w(i, j), w(i + 1, j), w(i + 1, j + 1), w(i, j + 1)], isik)
    def kutu(s, c, b, renk, desen="duz", kati=False, isik=0.0, gen=.7, yuz="xXyYzZ"):
        """c: merkez, b: boyutlar. yuz: çizilecek yüzler (küçük harf eksi yön)."""
        x, y, z = c; a, d, e = b[0] / 2, b[1] / 2, b[2] / 2; q = {"X": ((x + a, y - d, z - e), (0, 2 * d, 0), (0, 0, 2 * e)), "x": ((x - a, y + d, z - e), (0, -2 * d, 0), (0, 0, 2 * e)), "Y": ((x + a, y + d, z - e), (-2 * a, 0, 0), (0, 0, 2 * e)), "y": ((x - a, y - d, z - e), (2 * a, 0, 0), (0, 0, 2 * e)), "Z": ((x - a, y - d, z + e), (2 * a, 0, 0), (0, 2 * d, 0)), "z": ((x - a, y + d, z - e), (2 * a, 0, 0), (0, -2 * d, 0))}
        for k in yuz:
            if k == "z" and z - e < .012 and len(s.y) == 1: continue   # yere oturan alt yüz görünmez
            s.duzlem(*q[k], renk, desen, gen, isik)
        if kati: s.kati.append((s.y[-1].copy(), c, b))
    def silindir(s, x, y, z0, z1, r, renk, desen="duz", n=12, r2=None, ust=True, alt=False, isik=0.0, kati=False):
        r2 = r if r2 is None else r2; q = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n + 1)]; eg = (r - r2) / max(z1 - z0, 1e-4)
        for i in range(n): a, b = q[i], q[i + 1]; u0, u1 = math.tau * r * i / n, math.tau * r * (i + 1) / n; s.yuz([(x + a[0] * r, y + a[1] * r, z0), (x + b[0] * r, y + b[1] * r, z0), (x + b[0] * r2, y + b[1] * r2, z1), (x + a[0] * r2, y + a[1] * r2, z1)], renk, desen, [(u0, 0), (u1, 0), (u1, z1 - z0), (u0, z1 - z0)], isik, [(*a, eg), (*b, eg), (*b, eg), (*a, eg)])
        for var, z, rr, ters in ((ust, z1, r2, False), (alt, z0, r, True)):
            if var and rr > .004:
                for i in range(n): a, b = q[i], q[i + 1]; P = [(x, y, z), (x + a[0] * rr, y + a[1] * rr, z), (x + b[0] * rr, y + b[1] * rr, z)]; P = P[::-1] if ters else P; s.yuz(P, renk, desen, [(p[0] - x + 3, p[1] - y + 3) for p in P], isik)
        if kati: s.kati.append((s.y[-1].copy(), (x, y, (z0 + z1) / 2), (2 * r * .9, 2 * r * .9, z1 - z0)))
    def boru(s, a, b, r, renk, desen="duz", n=6, isik=0.0):
        a, b = Vector(a), Vector(b); d = (b - a); L = d.length
        if L < 1e-4: return
        d /= L; u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u); q = [u * math.cos(math.tau * i / n) + w * math.sin(math.tau * i / n) for i in range(n + 1)]
        for i in range(n): p, t = q[i], q[i + 1]; s.yuz([tuple(a + t * r), tuple(a + p * r), tuple(b + p * r), tuple(b + t * r)], renk, desen, None, isik, [tuple(t), tuple(p), tuple(p), tuple(t)])
    def yol(s, P, r, renk, desen="duz", n=6, isik=0.0): [s.boru(a, b, r, renk, desen, n, isik) for a, b in zip(P, P[1:])]
    def yazi(s, metin, x, y, z, boy, renk, isik=0.0, kalin=.02, don=0, aralik=1.0, orta=True, desen=None, font=None, coz=None):
        """+x yönüne bakan düz yazı (don ile döner)."""
        c = bpy.data.curves.new("y", "FONT"); c.body = metin; c.size = boy / .72; c.space_character = aralik; c.align_x = "CENTER" if orta else "LEFT"; c.align_y = "CENTER"; c.extrude = kalin / 2; c.resolution_u = coz or (2 if boy < .5 else 4)
        if font: c.font = font
        o = bpy.data.objects.new("y", c); bpy.context.collection.objects.link(o); me = o.to_mesh(); vs = [v.co.copy() for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]; o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
        with s.yer(x, y, z, don):
            for f in fs:
                if len(f) in (3, 4): s.yuz([(vs[i].z, vs[i].x, vs[i].y) for i in f], renk, desen or ("isik" if isik else "duz"), [(vs[i].x + 9, vs[i].y + 9) for i in f], isik)
    def lamba(s, x, y, z, guc, renk=(1, .86, .68), boy=.25, tip="POINT", yon=(0, 0, -1), en=None, aci=70): s.isiklar.append(dict(yer=tuple(s.y[-1] @ Vector((x, y, z))), guc=guc, renk=renk, boy=boy, tip=tip, yon=tuple(s.y[-1].to_3x3() @ Vector(yon)), en=en or boy, aci=aci))
    # ------------------------------------------------ oda kabuğu
    def kabuk(s, duvar="krem", desen="duz", zemin="gri", zdesen="karo", tavan="beyaz", arka=None, sol=None, sag=None, supurge="antrasit", h=None, gun=1.0):
        """Döşeme, tavan, üç duvar. arka / sol / sag: (renk, desen). gun: camdan giren gün ışığı çarpanı."""
        w, D, h = s.w, s.D, h or s.h; s.duzlem((-D, -w / 2, 0), (D, 0, 0), (0, w, 0), zemin, zdesen, .5); s.duzlem((-D, w / 2, h), (D, 0, 0), (0, -w, 0), tavan, "duz", .8)
        A, B, C = arka or (duvar, desen), sol or (duvar, desen), sag or (duvar, desen); s.duzlem((-D, -w / 2, 0), (0, w, 0), (0, 0, h), *A, .5); s.duzlem((0, -w / 2, 0), (-D, 0, 0), (0, 0, h), *B, .5); s.duzlem((-D, w / 2, 0), (D, 0, 0), (0, 0, h), *C, .5)
        if supurge: s.kutu((-D + .01, 0, .05), (.02, w, .1), supurge, yuz="XZ"); s.kutu((-D / 2, -w / 2 + .01, .05), (D, .02, .1), supurge, yuz="YZ"); s.kutu((-D / 2, w / 2 - .01, .05), (D, .02, .1), supurge, yuz="yZ")
        s.kati += [(Matrix.Identity(4), c, b) for c, b in (((-D / 2, 0, -.06), (D, w, .12)), ((-D / 2, 0, h + .06), (D, w, .12)), ((-D - .06, 0, h / 2), (.12, w, h)), ((-D / 2, -w / 2 - .05, h / 2), (D, .1, h)), ((-D / 2, w / 2 + .05, h / 2), (D, .1, h)))]
        if gun: s.lamba(-.12, 0, min(h, 2.9) / 2 + .1, 13 * w * gun, (.92, .97, 1), min(h, 2.9) * .95, "AREA", (-1, 0, -.12), w * .95)
        s.duzlem((0, w / 2, h - .001), (0, -w, 0), (0, 0, -.45), tavan, "duz", .8)   # cam üstü iç alın
    # ------------------------------------------------ aydınlatma
    def spot(s, x, y, z=None, guc=16, renk=(1, .88, .72), cerceve="beyaz", r=.07):
        z = z or s.h; s.silindir(x, y, z - .025, z - .002, r + .02, cerceve, n=12, alt=True, ust=False); s.silindir(x, y, z - .03, z - .024, r, renk, "isik", 12, alt=True, ust=False, isik=2.2); s.lamba(x, y, z - .06, guc, renk, .1, "SPOT", aci=105)
    def spotlar(s, nx, ny, **k): [s.spot(-s.D * (i + .5) / nx, -s.w / 2 + s.w * (j + .5) / ny, **k) for i in range(nx) for j in range(ny)]
    def panel(s, x, y, guc=45, en=.6, boy=.6, renk=(1, .98, .95), z=None): z = z or s.h; s.kutu((x, y, z - .015), (en, boy, .03), "beyaz", yuz="xXyY"); s.duzlem((x - en / 2 + .02, y + boy / 2 - .02, z - .031), (en - .04, 0, 0), (0, -boy + .04, 0), renk, "isik", 1, 1.7); s.lamba(x, y, z - .05, guc, renk, en, "AREA")
    def sarkit(s, x, y, z, guc=14, renk=(1, .72, .4), tel="siyah", tip="ampul", govde="siyah"):
        s.boru((x, y, s.h), (x, y, z + .12), .006, tel, n=4)
        if tip == "ampul": s.silindir(x, y, z + .06, z + .13, .022, govde, n=8); s.silindir(x, y, z - .05, z + .06, .045, renk, "isik", 10, .02, isik=2.6); s.silindir(x, y, z - .08, z - .05, .02, renk, "isik", 10, .045, isik=2.6)
        elif tip == "konik": s.silindir(x, y, z, z + .16, .17, govde, n=14, r2=.04); s.silindir(x, y, z + .004, z + .012, .13, renk, "isik", 14, alt=True, ust=False, isik=2.4)
        elif tip == "kova": s.silindir(x, y, z - .1, z + .1, .075, "ahsap", "lambri", 10, .09); [s.silindir(x, y, z + k, z + k + .015, .092, "siyah", n=10) for k in (-.07, .05)]; s.silindir(x, y, z - .099, z - .09, .06, renk, "isik", 10, alt=True, ust=False, isik=2.0)
        s.lamba(x, y, z - .14, guc, renk, .06)
    def halka(s, x, y, z, r=.6, renk=(1, .95, .85), guc=40, isik=2.4):
        n = 28; P = [(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), z) for i in range(n + 1)]; s.yol(P, .022, renk, "isik", 5, isik); s.yol([(p[0], p[1], z + .03) for p in P], .024, "siyah", n=4); [s.boru((x + r * math.cos(a), y + r * math.sin(a), z + .03), (x, y, s.h), .004, "siyah", n=3) for a in (0, 2.1, 4.2)]; s.lamba(x, y, z - .05, guc, renk, r)
    def ipisik(s, a, b, sar=.25, n=10, renk=(1, .74, .4), guc=1.6, isikli=True):
        a, b = Vector(a), Vector(b); q = [a.lerp(b, i / n) - Vector((0, 0, sar * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]; s.yol([tuple(p) for p in q], .005, "siyah", n=3); [s.silindir(p.x, p.y, p.z - .075, p.z - .01, .024, renk, "isik", 7, .014, isik=2.8) for p in q[1:-1]]
        if isikli: m = q[n // 2]; s.lamba(m.x, m.y, m.z - .1, guc * n, renk, .3)
    def neon(s, metin, x, y, z, boy, renk=(1, .12, .1), don=0, isik=3.2, zemin=None, guc=10, cerceve=False, aralik=1.05, font=None):
        """Duvara asılı neon yazı, arkasında ince pano."""
        en = len(metin) * boy * .78 * aralik + boy * .5
        with s.yer(x, y, z, don):
            if zemin: s.kutu((.012, 0, 0), (.024, en, boy * 1.7), zemin, yuz="XyYzZ")
            if cerceve: e, b = en / 2, boy * .82; s.yol([(.05, -e, -b), (.05, e, -b), (.05, e, b), (.05, -e, b), (.05, -e, -b)], .012, renk, "isik", 5, isik)
            s.yazi(metin, .05, 0, 0, boy, renk, isik, .03, aralik=aralik, font=font); s.lamba(.3, 0, 0, guc, renk, min(en, 1.2) * .5)
    # ------------------------------------------------ mobilya
    def masa(s, x, y, en=.7, der=.7, h=.75, ust="ceviz", ayak="siyah", desen="ahsap", don=0, tip="orta", kati=True):
        with s.yer(x, y, 0, don):
            s.kutu((0, 0, h - .02), (en, der, .04), ust, desen, gen=.5)
            if tip == "orta": s.kutu((0, 0, h / 2), (.07, .07, h - .06), ayak, yuz="xXyY"); s.kutu((0, 0, .015), (min(en, .5), min(der, .5), .03), ayak)
            elif tip == "x": [s.boru((a * en * .34, -.3 * der, .02), (-a * en * .34, -.3 * der, h - .04), .03, ayak, n=4) or s.boru((a * en * .34, .3 * der, .02), (-a * en * .34, .3 * der, h - .04), .03, ayak, n=4) for a in (-1, 1)]
            else: [s.kutu((a * (en / 2 - .04), b * (der / 2 - .04), h / 2 - .02), (.045, .045, h - .04), ayak, yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]
            if kati: s.kati.append((s.y[-1].copy(), (0, 0, h / 2), (en * .92, der * .92, h)))
    def yuvarlak(s, x, y, r=.36, h=.74, ust="beyaz", ayak="siyah", desen="duz"): s.silindir(x, y, h - .03, h, r, ust, desen, 18); s.silindir(x, y, h - .035, h - .03, r, ust, desen, 18, alt=True, ust=False); s.silindir(x, y, .02, h - .03, .035, ayak, n=8); s.silindir(x, y, 0, .025, .22, ayak, n=12); s.kati.append((s.y[-1].copy(), (x, y, h / 2), (r * 1.5, r * 1.5, h)))
    def tabure(s, x, y, minder="kirmizi", ayak="siyah", h=.74, don=0, arka=False):
        """İnce demir ayaklı yüksek tabure, kare minder."""
        with s.yer(x, y, 0, don):
            [s.boru((a * .19, b * .19, 0), (a * .15, b * .15, h - .07), .013, ayak, n=4) for a in (-1, 1) for b in (-1, 1)]; [s.boru((a * .178, -.178, .24), (a * .178, .178, .24), .01, ayak, n=4) or s.boru((-.178, a * .178, .3), (.178, a * .178, .3), .01, ayak, n=4) for a in (-1, 1)]; s.kutu((0, 0, h - .035), (.36, .36, .075), minder, "duz")
            if arka: s.kutu((-.17, 0, h + .2), (.03, .34, .24), minder); [s.boru((-.17, b * .15, h - .05), (-.18, b * .15, h + .3), .012, ayak, n=4) for b in (-1, 1)]
    def sandalye(s, x, y, don=0, renk="siyah", ayak="siyah", minder=None, tip="duz"):
        """don = 0: yüzü +x'e bakar."""
        with s.yer(x, y, 0, don):
            [s.boru((a * .2, b * .19, 0), (a * .18, b * .18, .44), .014, ayak, n=4) for a in (-1, 1) for b in (-1, 1)]; s.kutu((0, 0, .455), (.42, .42, .035), renk)
            if minder: s.kutu((.01, 0, .495), (.38, .38, .05), minder)
            if tip == "duz": s.kutu((-.2, 0, .72), (.03, .4, .34), minder or renk); [s.boru((-.19, b * .18, .44), (-.21, b * .18, .88), .013, ayak, n=4) for b in (-1, 1)]
            elif tip == "cita": [s.kutu((-.2, 0, .56 + .075 * i), (.022, .4, .045), renk) for i in range(5)]; [s.boru((-.19, b * .19, .44), (-.21, b * .19, .9), .014, renk, n=4) for b in (-1, 1)]; [s.boru((-.2, b * .22, .66), (.16, b * .22, .66), .014, renk, n=4) or s.boru((.16, b * .22, .66), (.17, b * .2, .44), .014, renk, n=4) for b in (-1, 1)]
            elif tip == "kol": s.kutu((-.21, 0, .68), (.05, .46, .2), minder or renk); [s.kutu((-.02, b * .235, .66), (.36, .04, .04), renk, "ahsap") or s.boru((.15, b * .235, .44), (.15, b * .235, .65), .014, ayak, n=4) or s.boru((-.2, b * .235, .44), (-.2, b * .235, .66), .014, ayak, n=4) for b in (-1, 1)]
    def berjer(s, x, y, don=0, renk="turuncu", ayak="siyah"):
        with s.yer(x, y, 0, don):
            s.silindir(0, 0, .3, .46, .3, renk, "kumas" if False else "duz", 14); [s.boru((a * .2, b * .2, 0), (a * .16, b * .16, .31), .014, ayak, n=4) for a in (-1, 1) for b in (-1, 1)]; n = 9
            for i in range(n):
                a0, a1 = [math.radians(75 + 210 * k / n) for k in (i, i + 1)]; h0, h1 = [.62 + .16 * math.sin(math.pi * k / n) for k in (i, i + 1)]
                for r, t in ((.34, 1), (.28, -1)): P = [(r * math.cos(a0), r * math.sin(a0), .32), (r * math.cos(a1), r * math.sin(a1), .32), (r * math.cos(a1), r * math.sin(a1), h1), (r * math.cos(a0), r * math.sin(a0), h0)]; s.yuz(P if t > 0 else P[::-1], renk)
                s.yuz([(.34 * math.cos(a0), .34 * math.sin(a0), h0), (.34 * math.cos(a1), .34 * math.sin(a1), h1), (.28 * math.cos(a1), .28 * math.sin(a1), h1), (.28 * math.cos(a0), .28 * math.sin(a0), h0)], renk)
    def koltuk(s, x, y, en=1.6, don=0, renk="taba", desen="kapitone", h=.82, kol=True):
        """Yüzü +x'e bakar. Kapitone deri kanepe / loca."""
        with s.yer(x, y, 0, don):
            s.kutu((0, 0, .23), (.72, en, .3), renk, desen, True); s.kutu((.04, 0, .42), (.66, en - (.3 if kol else 0), .1), renk); s.kutu((-.32, 0, h / 2 + .06), (.16, en, h - .1), renk, desen); s.silindir(0, 0, 0, 0, 0, renk) if False else None; [s.boru((-.33, -en / 2, h), (-.33, en / 2, h), .09, renk, n=8)]
            if kol: [s.kutu((.0, b * (en / 2 - .08), .4), (.72, .16, .4), renk, desen) or s.boru((-.33, b * (en / 2 - .08), .62), (.36, b * (en / 2 - .08), .6), .085, renk, n=8) for b in (-1, 1)]
    def loca(s, x, y, en=2.0, don=0, renk="bordo", h=1.05): s.koltuk(x, y, en, don, renk, "kapitone", h, False)
    def bar(s, x, y, L, don=0, der=.6, h=1.08, govde="ceviz", gdesen="lambri", ust="siyah", udesen="smermer", led=None):
        """y boyunca uzanan bar tezgâhı; müşteri yüzü +x."""
        with s.yer(x, y, 0, don):
            s.kutu((0, 0, h / 2 - .02), (der, L, h - .04), govde, gdesen, True); s.kutu((.06, 0, h + .01), (der + .22, L + .06, .05), ust, udesen); s.kutu((der / 2 + .05, 0, .12), (.1, L, .03), "krom", "metal")
            if led: s.kutu((der / 2 + .012, 0, h - .06), (.02, L - .1, .025), led, "isik", isik=3.0, yuz="Xz"); s.lamba(der / 2 + .2, 0, h - .1, 9 * L, led, .1, "AREA", (.4, 0, -1), L)
    def siserafi(s, x, y, L, z0=1.0, z1=2.5, don=0, kat=4, isik=(1, .75, .4), arka="ceviz", desen="lambri", guc=20):
        """Arkadan aydınlatmalı şişe rafı, yüzü +x."""
        with s.yer(x, y, 0, don):
            s.kutu((.02, 0, (z0 + z1) / 2), (.04, L, z1 - z0 + .1), arka, desen, yuz="XyYzZ"); d = (z1 - z0) / kat
            for i in range(kat):
                z = z0 + d * i; s.kutu((.15, 0, z), (.26, L, .03), "siyah"); s.duzlem((.05, -L / 2 + .02, z + .02), (0, L - .04, 0), (0, 0, d - .08), isik, "isik", .8, .55); n = int(L / .1)
                for k in range(n):
                    if s.r.random() < .1: continue
                    yb = -L / 2 + .06 + (L - .12) * k / max(1, n - 1); hh = s.r.uniform(.2, min(.33, d - .09)); c = s.r.choice((("3a2010"), ("1f3a22"), ("c98a3a"), ("d9d3c4"), ("7a1f1c"), ("274a6e"), ("e3b04a"))); r = s.r.uniform(.026, .036); s.silindir(.16, yb, z + .015, z + .015 + hh * .62, r, c, "cam", 6, ust=False); s.silindir(.16, yb, z + .015 + hh * .62, z + .015 + hh * .76, r, c, "cam", 6, .012, ust=False); s.silindir(.16, yb, z + .015 + hh * .76, z + .015 + hh, .013, c, "cam", 4, ust=False)
            s.lamba(.35, 0, (z0 + z1) / 2, guc, isik, z1 - z0, "AREA", (1, 0, 0), L * .9)
    def raf(s, x, y, L, h=2.1, der=.35, don=0, kat=5, renk="beyaz", tip="urun", tohum=0, yan=True):
        """Ürün rafı, yüzü +x. tip: urun | kitap | bos. Ürünler gerçek kutucuk + desen karışımı."""
        with s.yer(x, y, 0, don):
            s.kutu((-der / 2 + .01, 0, h / 2), (.02, L, h), renk, yuz="X"); [s.kutu((0, b * (L / 2 - .012), h / 2), (der, .025, h), renk) for b in (-1, 1)] if yan else None; d = (h - .12) / kat; s.kati.append((s.y[-1].copy(), (0, 0, h / 2), (der, L, h)))
            for i in range(kat + 1): s.kutu((0, 0, .1 + d * i if i < kat else h - .012), (der, L, .025), renk, gen=.8)
            if tip == "bos": return
            for i in range(kat):
                z = .114 + d * i; yb = -L / 2 + .04
                while yb < L / 2 - .08:
                    if tip == "kitap": en = s.r.uniform(.25, .6)
                    else: en = s.r.uniform(.12, .42)
                    en = min(en, L / 2 - .04 - yb); hh = d * s.r.uniform(.55, .85); de = der * s.r.uniform(.6, .85); c = s.r.choice(("kirmizi", "mavi", "sari", "beyaz", "yesil", "turuncu", "lacivert", "pembe", "turkuaz", "krem", "mor", "siyah")); s.kutu((der / 2 - de / 2 - .02, yb + en / 2, z + hh / 2), (de, en - .012, hh), c, "kitap" if tip == "kitap" else "urun", yuz="XyYZ"); yb += en
    def dolap(s, x, y, en=.65, h=2.0, don=0, renk="mavi", der=.6, isikli=True):
        """Cam kapaklı içecek buzdolabı."""
        with s.yer(x, y, 0, don):
            s.kutu((0, 0, h / 2), (der, en, h), renk, kati=True, yuz="xyYZ"); s.kutu((der / 2, 0, h - .14), (.03, en, .28), renk, yuz="X"); s.duzlem((der / 2 + .016, -en / 2 + .03, h - .26), (0, en - .06, 0), (0, 0, .2), (1, 1, 1), "isik", 1, .9); s.kutu((der / 2, 0, .08), (.03, en, .16), "siyah", yuz="X"); s.duzlem((der / 2 - .02, -en / 2 + .04, .16), (0, en - .08, 0), (0, 0, h - .46), "beyaz", "urun", 1, 1.1)
            [s.kutu((der / 2 + .01, b * (en / 2 - .02), h / 2 - .06), (.03, .04, h - .4), "antrasit") for b in (-1, 1)]; s.lamba(der / 2 + .15, 0, h * .55, 5, (.85, .95, 1), .5, "AREA", (1, 0, 0), .5)
    def vitrin(s, x, y, L, don=0, h=1.3, der=.75, govde="ceviz", gdesen="lambri", tip="pasta"):
        """Pasta / tatlı vitrini: altı kaplama, üstü camlı ve ışıklı raflar; müşteri yüzü +x."""
        with s.yer(x, y, 0, don):
            s.kutu((0, 0, .3), (der, L, .6), govde, gdesen, True); s.kutu((-der / 2 + .02, 0, .6 + (h - .6) / 2), (.04, L, h - .6), "beyaz", yuz="X"); s.kutu((-.05, 0, h), (der - .1, L, .03), "krom", "metal"); s.kutu((der / 2 - .14, 0, h - .03), (.05, L - .1, .02), (1, .95, .82), "isik", isik=2.6, yuz="z"); s.lamba(.15, 0, h - .08, 9 * L, (1, .92, .78), .2, "AREA", (0, 0, -1), L)
            [s.kutu((0, b * (L / 2 - .01), .6 + (h - .6) / 2), (der, .02, h - .6), "krom", "metal", yuz="yY") for b in (-1, 1)]
            for i, z in enumerate((.62, .95)):
                s.kutu((-.03, 0, z), (der - .14, L - .06, .015), "krom" if i else "beyaz", "metal" if i else "duz"); n = int(L / .3)
                for k in range(n):
                    yb = -L / 2 + .2 + (L - .4) * k / max(1, n - 1); c = s.r.choice(("4a2414", "f3e3c0", "e9a9b8", "c98a3a", "7a1f1c", "8fae4a", "f5f0e6"))
                    if s.r.random() < .55: s.silindir(.0, yb, z + .02, z + .11, .11, c, n=14); s.silindir(.0, yb, z + .11, z + .118, .1, s.r.choice(("f5f0e6", "c98a3a", "e9a9b8")), n=14)
                    else: [s.kutu((dx, yb + dy, z + .045), (.09, .07, .055), c) for dx in (-.12, 0, .12) for dy in (-.05, .05)]
            [s.boru((der / 2, y0, .6), (der / 2 - .1, y0, h), .012, "krom", "metal", 4) for y0 in (-L / 2 + .01, 0, L / 2 - .01)]; s.boru((der / 2, -L / 2, .6), (der / 2, L / 2, .6), .014, "krom", "metal", 4)   # camın yalnız çıtaları
    def kasa(s, x, y, z=1.1, don=0): 
        with s.yer(x, y, z, don): s.kutu((0, 0, .02), (.3, .34, .04), "siyah"); s.kutu((-.02, 0, .22), (.04, .36, .26), "siyah", yuz="xyYzZ"); s.duzlem((.001, -.16, .11), (0, .32, 0), (0, 0, .22), "mavi", "ekran", 1, 1.0); s.kutu((-.03, 0, .06), (.05, .05, .1), "siyah")
    def ekran(s, x, y, z, en=1.0, don=0, renk="mavi", isik=1.2, egim=0):
        with s.yer(x, y, z, don, egim): b = en * .57; s.kutu((0, 0, 0), (.05, en, b), "siyah"); s.duzlem((.027, -en / 2 + .025, -b / 2 + .025), (0, en - .05, 0), (0, 0, b - .05), renk, "ekran", 2, isik); s.lamba(.2, 0, 0, 5 * en, (.6, .75, 1), en * .5, "AREA", (1, 0, 0), en)
    def cerceve(s, x, y, z, en, b, don=0, renk="siyah", ic="beyaz", tip=None):
        """Duvar resmi: manzara, yazılı afiş, portre ya da soyut desen; hepsi düz renkli birkaç parça."""
        with s.yer(x, y, z, don):
            s.kutu((.012, 0, 0), (.024, en, b), renk, yuz="XyYzZ"); k = min(en, b) * .07; W, H = en - 2 * k, b - 2 * k; kat = [0]; r = s.r; tip = tip or r.choice(("manzara", "manzara", "afis", "afis", "portre", "soyut"))
            def cok(P, c): kat[0] += 1; X = .026 + .0025 * kat[0]; P = [(X, (u - .5) * W, (v - .5) * H) for u, v in P]; [s.yuz([P[0], P[t], P[t + 1]], c) for t in range(1, len(P) - 1)] if len(P) != 4 else s.yuz(P, c)
            dik = lambda a, c, e, f, q: cok([(a, c), (e, c), (e, f), (a, f)], q)
            def yuvar(u, v, rr, c, a0=0, a1=360, n=14): m = min(W, H); cok(([(u, v)] if a1 - a0 < 360 else []) + [(u + rr * m / W * math.cos(math.radians(a0 + (a1 - a0) * t / n)), v + rr * m / H * math.sin(math.radians(a0 + (a1 - a0) * t / n))) for t in range(n + (a1 - a0 < 360))], c)
            if tip == "manzara":
                g, gu, da, db, su = r.choice((("e9b27a", "fff0c8", "8a5a58", "4a3444", "c97b5a"), ("a9cbdc", "fbf6e6", "7e97a6", "4c6a5c", "3f7f98"), ("d9dcdb", "f4f4f2", "8d9191", "4a4d4f", "b4b8b8"), ("f0d3a8", "fffbe8", "b98a5e", "6b4a34", "d8a868"))); dik(0, 0, 1, 1, g); yuvar(r.uniform(.3, .7), r.uniform(.6, .75), .13, gu); a = r.uniform(.45, .6); cok([(0, .3), (1, .3), (1, a - .1), (.72, a), (.5, a - .12), (.25, a + .05), (0, a - .1)][::1], da); cok([(0, .22), (1, .22), (1, .3), (.6, .42), (.35, .3), (0, .4)], db); dik(0, 0, 1, .27, su); [dik(t, v, t + w_, v + .012, gu) for t, v, w_ in ((.2, .18, .3), (.45, .11, .35), (.1, .06, .25))]
            elif tip == "afis":
                z0, c1, c2 = r.choice((("b5352c", "f3e6cf", "1f1e1d"), ("1f2a3a", "e6b34a", "f1ead9"), ("efe6d2", "b5352c", "26231f"), ("2f5d50", "f0d9a8", "e8763a"), ("e2a23b", "26231f", "f6efe0"))); dik(0, 0, 1, 1, z0); yuvar(.5, .6, .34, c1); yuvar(.5, .6, .24, z0); yuvar(.5, .6, .15, c2); [dik(.5 - w_ / 2, v, .5 + w_ / 2, v + t, c) for v, w_, t, c in ((.17, .74, .07, c1), (.1, .5, .035, c2), (.045, .6, .025, c2), (.91, .4, .03, c1))]
            elif tip == "portre":
                z0, om, te, sa = r.choice((("c9bfae", "2c2a2a", "c99a78", "2a1c16"), ("8d9aa0", "e8e4da", "d6a888", "4a3020"), ("d9d6d0", "55585a", "a9a5a0", "2c2c2c"), ("7a3b35", "1f1e1d", "d0a080", "181312"))); dik(0, 0, 1, 1, z0); cok([(.14, 0), (.86, 0), (.8, .22), (.62, .34), (.38, .34), (.2, .22)], om); dik(.43, .3, .57, .45, te); yuvar(.5, .58, .19, sa); yuvar(.5, .55, .155, te); yuvar(.5, .6, .165, sa, 10, 170, 8)
            else:
                P = r.choice((("ece2cf", "c4552d", "26424f", "e0a83c"), ("26282b", "d8cdb8", "b5352c", "6f8f86"), ("f2ede2", "2b2b2b", "9a9a94", "c9a35a"))); dik(0, 0, 1, 1, P[0]); dik(.08, .1, .46, .52, P[1]); yuvar(.66, .68, .27, P[2]); dik(.54, .1, .9, .34, P[3]); yuvar(.27, .74, .15, P[3]); dik(.08, .56, .94, .575, P[1])
    def cerceveler(s, x, y0, y1, z0, z1, don=0, say=12, renk="siyah"):
        """Duvarda düzensiz fotoğraf çerçevesi kümesi (yüzü +x)."""
        with s.yer(x, 0, 0, don):
            kolon = y0 + .05
            while kolon < y1 - .2:
                en = s.r.choice((.24, .3, .36, .5)); z = z0 + s.r.uniform(0, .2)
                while z < z1 - .25: b = s.r.choice((.2, .26, .34, .46)); s.cerceve(0, kolon + en / 2, z + b / 2, en, b, 0, s.r.choice((renk, renk, "kahve", "grikoyu"))) if z + b <= z1 and kolon + en <= y1 else None; z += b + .04
                kolon += en + .045
    def tahta(s, x, y, z, en, b, don=0, cer="acikahsap"):
        with s.yer(x, y, z, don): s.kutu((.015, 0, 0), (.03, en, b), cer, "ahsap", yuz="XyYzZ"); s.duzlem((.032, -en / 2 + .025, -b / 2 + .025), (0, en - .05, 0), (0, 0, b - .05), "26292b", "tahta", 4, uv0=(round(s.r.uniform(0, 50), 1), 0))
    def hoparlor(s, x, y, z=0, don=0, en=.55, h=.8, der=.5):
        with s.yer(x, y, z, don): s.kutu((0, 0, h / 2), (der, en, h), "siyah", kati=z < .5); s.silindir(0, 0, 0, 0, 0, "siyah") if False else None
        with s.yer(x, y, z + h * .42, don, 90): s.silindir(0, 0, der / 2, der / 2 + .012, en * .4, "grikoyu", "tel" if False else "duz", 18); s.silindir(0, 0, der / 2 + .012, der / 2 + .02, en * .14, "siyah", n=12)
    def davul(s, x, y, z=0, don=0, renk="bordo"):
        with s.yer(x, y, z, don):
            with s.yer(.0, 0, .3, 0, 90): s.silindir(0, 0, -.2, .2, .28, renk, "metal", 18, alt=True); s.silindir(0, 0, .2, .205, .26, "beyaz", n=18)
            for a, b, h, r, d in ((-.28, -.42, .52, .18, .16), (-.12, .2, .66, .15, .18), (-.12, -.2, .66, .15, .18), (-.35, .46, .4, .2, .36)): s.silindir(a, b, h - d, h, r, renk, "metal", 14); s.silindir(a, b, h, h + .006, r * .96, "beyaz", n=14); s.boru((a, b, 0), (a, b, h - d), .012, "krom", "metal", 4)
            for a, b, h, r in ((.05, -.62, 1.0, .2), (.05, .62, 1.05, .22), (-.35, -.72, .85, .17)): s.silindir(a, b, h, h + .012, r, "altin", "metal", 16, .02, alt=True); s.boru((a, b, 0), (a, b, h), .01, "krom", "metal", 4)
            s.silindir(-.62, 0, .42, .5, .16, "siyah", n=12); s.boru((-.62, 0, 0), (-.62, 0, .42), .02, "krom", "metal", 5)
    def mikrofon(s, x, y, z=0, h=1.5): s.silindir(x, y, z, z + .02, .15, "siyah", n=12); s.boru((x, y, z), (x, y, z + h), .01, "krom", "metal", 5); s.boru((x, y, z + h), (x + .14, y, z + h + .06), .017, "siyah", n=6); s.silindir(x + .15, y, z + h + .045, z + h + .095, .028, "grikoyu", n=8)
    def gitar(s, x, y, z=0, don=0, renk="ahsap"):
        with s.yer(x, y, z + .08, don, -12): s.kutu((0, 0, .17), (.09, .34, .3), renk, "ahsap"); s.kutu((0, 0, .39), (.09, .25, .2), renk, "ahsap"); s.kutu((.05, 0, .72), (.02, .05, .6), "koyukahve"); s.kutu((.05, 0, 1.06), (.02, .08, .14), "koyukahve"); s.boru((-.2, 0, -.08), (0, 0, .4), .012, "siyah", n=4)
    def truss(s, a, b, spotlar=(), k=.2):
        """Sahne makası ve üstündeki renkli spotlar: (oran, renk)."""
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); n = max(3, int((b - a).length / .35)); y = Vector((-d.y, d.x, 0)) * k / 2; u = Vector((0, 0, k / 2)); kos = [y + u, -y + u, -y - u, y - u]; [s.boru(tuple(a + q), tuple(b + q), .016, "siyah", n=5) for q in kos]
        for i in range(n): p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); [s.boru(tuple(p + kos[j]), tuple(q + kos[(j + 1) % 4]), .008, "siyah", n=3) for j in range(4)]
        for t, renk, hed in spotlar:
            p = a.lerp(b, t) - Vector((0, 0, k / 2 + .14)); yn = (Vector(hed) - p).normalized(); s.boru(tuple(p + Vector((0, 0, .16))), tuple(p), .012, "siyah", n=4); g = p + yn * .16; s.boru(tuple(p - yn * .06), tuple(g), .085, "siyah", n=10); e1 = yn.cross(Vector((0, 0, 1))).normalized(); e2 = e1.cross(yn); m = 10
            for i in range(m): a0, a1 = math.tau * i / m, math.tau * (i + 1) / m; s.yuz([tuple(g), tuple(g + (e1 * math.cos(a1) + e2 * math.sin(a1)) * .08), tuple(g + (e1 * math.cos(a0) + e2 * math.sin(a0)) * .08)], renk, "isik", None, 4.0); s.yuz([tuple(g), tuple(g + (e1 * math.cos(a0) + e2 * math.sin(a0)) * .08), tuple(g + (e1 * math.cos(a1) + e2 * math.sin(a1)) * .08)], renk, "isik", None, 4.0)
            s.lamba(*g, 90, renk, .08, "SPOT", tuple(yn), aci=48)
    def perde(s, x, y, en, h, don=0, renk="bordo", z=0): 
        with s.yer(x, y, z, don): n = max(3, int(en / .09)); P = [(.05 * math.sin(i * 2.4), -en / 2 + en * i / n) for i in range(n + 1)]; [s.yuz([(a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h)], renk, "perde") for a, b in zip(P, P[1:])]
    def bitki(s, x, y, z=0, h=1.1, saksi="antrasit", tur="palmiye", r=.17, kap=.38):
        s.silindir(x, y, z, z + kap, r * .8, saksi, n=12, r2=r, kati=z < .3); s.silindir(x, y, z + kap - .03, z + kap - .02, r * .95, "3b2a1c", n=12); n = 14 if tur == "palmiye" else 26
        for i in range(n):
            a = i * 2.4 + s.r.uniform(-.2, .2); e = s.r.uniform(.45, 1.35); L = (h - kap) * s.r.uniform(.75, 1.1); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); p = Vector((x, y, z + kap - .02)); w = L * (.16 if tur == "palmiye" else .3)
            if tur != "palmiye": p = p + d * L * s.r.uniform(.2, .9); L = w = .16 * s.r.uniform(.8, 1.4)
            s.yapraklar(p, d, L, w, s.r.choice(("yaprak", "yaprak2", "2f6a34")))
    def yapraklar(s, p, d, L, w, renk, egil=.35):
        yan = d.cross(Vector((0, 0, 1))); yan = yan.normalized() if yan.length > .01 else Vector((1, 0, 0)); q = p + d * L * .55; t = q + (d + Vector((0, 0, -egil * 1.6))).normalized() * L * .45
        for a, b, v0, v1 in ((p, q, 0, .55), (q, t, .55, 1)):
            P = [tuple(a - yan * w / 2), tuple(a + yan * w / 2), tuple(b + yan * w / 2), tuple(b - yan * w / 2)]; s.yuz(P, renk, "yaprak", [(0, v0), (1, v0), (1, v1), (0, v1)]); s.yuz(P[::-1], renk, "yaprak", [(0, v1), (1, v1), (1, v0), (0, v0)])
    def bitkiduvar(s, x, y, z, en, h, don=0, cicek=None, say=None):
        with s.yer(x, y, z, don):
            s.kutu((.03, 0, h / 2), (.06, en, h), "2c5a2c", "bitki", yuz="XyYZ")
            for i in range(say or int(en * h * 70)): p = Vector((.06, s.r.uniform(-en / 2, en / 2), s.r.uniform(0, h))); d = Vector((s.r.uniform(.4, 1), s.r.uniform(-.7, .7), s.r.uniform(-.9, .5))).normalized(); L = s.r.uniform(.09, .2); s.yapraklar(p, d, L, L * .6, cicek if cicek and s.r.random() < .3 else s.r.choice(("yaprak", "yaprak2", "2f6a34", "4d8a3a")))
    def sarkan(s, a, b, say=30, boy=(.15, .6), renk="pembe", yap=("yaprak",), oran=.85):
        """a-b hattından aşağı sarkan çiçek / sarmaşık telleri."""
        a, b = Vector(a), Vector(b)
        for i in range(say):
            p = a.lerp(b, s.r.random()) + Vector((s.r.uniform(-.12, .12), s.r.uniform(-.12, .12), s.r.uniform(-.05, .08))); L = s.r.uniform(*boy); n = max(2, int(L / .07))
            for k in range(n): q = p - Vector((0, 0, L * k / n)); d = Vector((s.r.uniform(-1, 1), s.r.uniform(-1, 1), s.r.uniform(-1, .1))).normalized(); w = s.r.uniform(.06, .1); s.yapraklar(q, d, w, w * .9, renk if s.r.random() < oran else s.r.choice(yap))
    def bardak(s, x, y, z, renk="e3b04a", h=.14, r=.034): s.silindir(x, y, z, z + h, r * .85, renk, "cam", 9, r)
    def fincan(s, x, y, z): s.silindir(x, y, z, z + .008, .065, "beyaz", n=12); s.silindir(x, y, z + .008, z + .06, .028, "beyaz", n=10, r2=.038, ust=False); s.silindir(x, y, z + .045, z + .05, .034, "4a2a18", n=10)
    def kutucuk(s, x, y, z, b, renk, desen="duz", don=0): 
        with s.yer(x, y, z, don): s.kutu((0, 0, b[2] / 2), b, renk, desen)
    def kahvemak(s, x, y, z, don=0, renk="krom"):
        with s.yer(x, y, z, don): s.kutu((0, 0, .24), (.5, .75, .34), renk, "metal"); s.kutu((0, 0, .03), (.56, .75, .06), "siyah"); s.kutu((-.02, 0, .44), (.42, .7, .06), "siyah"); [s.boru((.28, b, .22), (.42, b, .2), .02, "siyah", n=5) for b in (-.2, .2)]; [s.silindir(.3, b, .06, .13, .035, "beyaz", n=8) for b in (-.2, .2)]
    def klima(s, x, y, z, don=0):
        with s.yer(x, y, z, don): s.kutu((.11, 0, 0), (.22, .95, .3), "beyaz"); s.kutu((.222, 0, -.1), (.005, .85, .04), "grikoyu", yuz="X")
    def arkakapi(s, y=0, renk="ceviz", metin=None):
        with s.yer(-s.D, y, 0): s.kutu((.03, 0, 1.05), (.06, .98, 2.12), "siyah", yuz="XyYZ"); s.kutu((.05, 0, 1.03), (.05, .86, 2.02), renk, "ahsap", yuz="X"); s.kutu((.09, .34, 1.02), (.04, .12, .025), "krom", "metal")
        if metin: s.yazi(metin, -s.D + .06, y, 2.28, .1, "beyaz")
    # ------------------------------------------------ serbest kabuk parçaları
    def duvar(s, p, q, z0, z1, renk="krem", desen="duz", kal=.12, kati=True, gen=.5):
        """p'den q'ya giderken sağdan görünen duvar yüzü; arkasına çarpışma kutusu koyar."""
        L = math.dist(p, q); s.duzlem((*p, z0), (q[0] - p[0], q[1] - p[1], 0), (0, 0, z1 - z0), renk, desen, gen)
        if kati: a = math.atan2(q[1] - p[1], q[0] - p[0]); s.kati.append((s.y[-1] @ Matrix.Translation(((p[0] + q[0]) / 2 - math.sin(a) * kal / 2, (p[1] + q[1]) / 2 + math.cos(a) * kal / 2, (z0 + z1) / 2)) @ Matrix.Rotation(a, 4, "Z"), (0, 0, 0), (L, kal, z1 - z0)))
    def yerde(s, x0, y0, x1, y1, z, renk, desen, kati=True, gen=.5): s.duzlem((x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), renk, desen, gen); kati and s.kati.append((s.y[-1].copy(), ((x0 + x1) / 2, (y0 + y1) / 2, z - .06), (x1 - x0, y1 - y0, .12)))
    def tavanda(s, x0, y0, x1, y1, z, renk, desen="duz", gen=.7): s.duzlem((x0, y1, z), (x1 - x0, 0, 0), (0, y0 - y1, 0), renk, desen, gen)
    def merdiven(s, x0, x1, y0, y1, z0, z1, renk="koyukahve", desen="ahsap", basamak=None):
        """x0'dan x1'e yükselen düz kol; çarpışması eğik düzlem."""
        n = basamak or round((z1 - z0) / .18); [s.kutu((x0 + (x1 - x0) * (i + .5) / n, (y0 + y1) / 2, z0 + (z1 - z0) * (i + 1) / n - .03), (abs(x1 - x0) / n + .03, y1 - y0, .06), renk, desen) for i in range(n)]; L = math.hypot(x1 - x0, z1 - z0); a = math.atan2(z1 - z0, x1 - x0)
        [s.boru((x0, y, z0 + .02), (x1, y, z1 - .1), .05, "siyah", n=4) for y in (y0 + .03, y1 - .03)]; s.kati.append((s.y[-1] @ Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - .05)) @ Matrix.Rotation(-a, 4, "Y"), (0, 0, 0), (L, y1 - y0, .1)))
    def telkorkuluk(s, a, b, z, h=1.0, renk="siyah", kati=True, ara=1.2):
        """a-b (x, y) arasında siyah tel örgü dolgulu demir korkuluk."""
        L = math.dist(a, b); n = max(1, round(L / ara)); u = (b[0] - a[0], b[1] - a[1], 0); s.duzlem((*a, z + .06), u, (0, 0, h - .14), renk, "tel", .6); s.duzlem((*b, z + .06), (-u[0], -u[1], 0), (0, 0, h - .14), renk, "tel", .6)
        [s.boru((a[0] + u[0] * i / n, a[1] + u[1] * i / n, z), (a[0] + u[0] * i / n, a[1] + u[1] * i / n, z + h), .02, renk, n=4) for i in range(n + 1)]; [s.boru((*a, z + k), (*b, z + k), .02, renk, n=4) for k in (.06, h)]
        if kati: s.kati.append((s.y[-1] @ Matrix.Translation(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z + h / 2)) @ Matrix.Rotation(math.atan2(u[1], u[0]), 4, "Z"), (0, 0, 0), (L, .06, h)))
    def peri(s, x, y0, y1, z0, z1, don=0, ara=.2, dik=.21, renk=(1, .74, .42), guc=6):
        """Perde gibi sarkan peri ışıkları (yüzü +x)."""
        with s.yer(x, 0, 0, don):
            n = int((y1 - y0) / ara)
            for i in range(n + 1):
                y = y0 + (y1 - y0) * i / max(n, 1); alt = z0 + s.r.uniform(0, (z1 - z0) * .35); z = z1 - s.r.uniform(0, dik)
                while z > alt: s.kutu((0, y + s.r.uniform(-.015, .015), z), (.012, .022, .022), renk, "isik", isik=3.0, yuz="xX", gen=9); z -= dik
            s.lamba(-.25, (y0 + y1) / 2, (z0 + z1) / 2, guc * (y1 - y0), renk, z1 - z0, "AREA", (-1, 0, 0), y1 - y0)
    def disli(s, x, y, z, r, don=0, renk="krem", dis=12, donus=0.0):
        """Duvara asılı büyük dişli çark (yüzü +x)."""
        with s.yer(x, y, z, don):
            n = 24; f = lambda q, i, a=.05: (a, q * math.cos(math.tau * i / n + donus), q * math.sin(math.tau * i / n + donus))
            for i in range(n):
                s.yuz([f(r * .34, i), f(r * .82, i), f(r * .82, i + 1), f(r * .34, i + 1)], renk); s.yuz([f(r * .82, i, .0), f(r * .82, i + 1, .0), f(r * .82, i + 1), f(r * .82, i)], renk); s.yuz([f(r * .34, i + 1, .0), f(r * .34, i, .0), f(r * .34, i), f(r * .34, i + 1)], renk)
            for i in range(dis):
                a = math.tau * i / dis + donus
                with s.yer(0, math.cos(a) * r * .9, math.sin(a) * r * .9): s.y[-1] = s.y[-1] @ Matrix.Rotation(a, 4, "X"); s.kutu((.027, 0, 0), (.054, r * .24, r * .26), renk, yuz="XyYzZ")
    def kafes(s, x, y0, y1, z0, z1, don=0, ara=.2, renk="kahve", arka="1c1613"):
        """Kare gözlü ahşap kafes, arkası koyu."""
        with s.yer(x, 0, 0, don):
            s.duzlem((.005, y0, z0), (0, y1 - y0, 0), (0, 0, z1 - z0), arka, "duz", .6); n, m = round((y1 - y0) / ara), round((z1 - z0) / ara); [s.kutu((.05, y0 + (y1 - y0) * i / n, (z0 + z1) / 2), (.05, .03, z1 - z0), renk, "ahsap", yuz="XyY") for i in range(n + 1)]; [s.kutu((.055, (y0 + y1) / 2, z0 + (z1 - z0) * j / m), (.05, y1 - y0, .03), renk, "ahsap", yuz="XzZ") for j in range(m + 1)]
    def yuruyen(s, x, y, z, h, renk=(1, 1, 1), isik=3.4, don=0, guc=10):
        """Beyaz neon yürüyen insan figürü."""
        with s.yer(x, y, z, don):
            q = lambda P: [(.06, a * h, b * h) for a, b in P]; bas = [(.10 + .055 * math.cos(t * math.tau / 10), .92 + .065 * math.sin(t * math.tau / 10)) for t in range(11)]
            for P in (bas, [(-.02, .985), (.21, .985)], [(.02, .985), (.03, 1.05), (.17, 1.05), (.18, .985)], [(.08, .85), (.05, .55)], [(.12, .84), (.12, .56), (.05, .55)], [(.09, .8), (.2, .66), (.32, .72)], [(.07, .8), (-.08, .66), (-.02, .52)], [(.05, .55), (.2, .32), (.17, .03), (.27, .02)], [(.09, .55), (-.02, .3), (-.2, .1), (-.16, .02)], [(.32, .76), (.38, .05)]): s.yol(q(P), .013 * h, renk, "isik", 5, isik)
            s.lamba(.35, .08 * h, .5 * h, guc, renk, h * .4)
    def bardaklar(s, x, y, z, n=3, r=.22): [s.bardak(x + r * math.cos(q), y + r * math.sin(q), z, s.r.choice(("e3b04a", "e3b04a", "7a3b16", "c9d6d8"))) for q in [s.r.uniform(0, math.tau) for _ in range(n)]]


# ---------------------------------------------------------------- ışık hesabı ve mesh
def _obj(ad, o, bz=0.0, ic=0.0, normal=True):
    """o: Oda. bz: yüzü normalinde kaldır, ic: merkeze doğru küçült (ışık örnekleyicisi için)."""
    V = np.array(o.v, np.float64); N = np.array([n for q in o.n for n in q]); F = o.f
    if bz or ic:
        V = V.copy()
        for f, nn in zip(F, o.n): i = list(f); c = V[i].mean(0); V[i] = c + (V[i] - c) * (1 - ic) + np.array(nn).mean(0) * bz
    me = bpy.data.meshes.new(ad); me.from_pydata(V.tolist(), [], F); me.polygons.foreach_set("use_smooth", [True] * len(F))
    if normal: me.normals_split_custom_set(N.tolist())
    ob = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(ob); return ob


_ORNEK = dict(say=160)
def isik_hesapla(o):
    """Köşe başına gelen ışık (RGB, doğrusal). Sahne: odanın kendisi + lambalar, dünya kapkara; ölçüm ayrı, küçültülmüş bir kopyada yapılır ki dip köşeler kararmasın."""
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = _ORNEK["say"]; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 4; sc.cycles.use_adaptive_sampling = False; sc.cycles.sample_clamp_indirect = 6; sc.cycles.device = "CPU"
    if not sc.world: sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True; bg = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.5, .58, .7, 1); bg.inputs[1].default_value = .10
    A = _obj("sahne", o); at = A.data.color_attributes.new("c", "FLOAT_COLOR", "CORNER"); tel = {DESEN["tel"], DESEN["yaprak"], DESEN["cam"]}
    dg = lambda x: ((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92
    at.data.foreach_set("color", [q for f, c in zip(o.f, o.c) for _ in f for q in (*(dg(t) * .82 for t in c[:3]), 1)])
    m = bpy.data.materials.new("sahne"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "c"; nt.links.new(vc.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 1; A.data.materials.append(m)
    m2 = bpy.data.materials.new("seffaf"); m2.use_nodes = True; nt = m2.node_tree; t = nt.nodes.new("ShaderNodeBsdfTransparent"); nt.links.new(t.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0]); A.data.materials.append(m2)
    A.data.polygons.foreach_set("material_index", [1 if round(c[3] * 255 / 8) in tel else 0 for c in o.c])
    L = []
    for q in o.isiklar:
        l = bpy.data.lights.new("l", q["tip"]); l.energy = q["guc"]; l.color = q["renk"][:3]
        if q["tip"] == "AREA": l.shape = "RECTANGLE"; l.size = q["en"]; l.size_y = q["boy"]
        else: l.shadow_soft_size = q["boy"]
        if q["tip"] == "SPOT": l.spot_size = math.radians(q["aci"]); l.spot_blend = .7
        ob = bpy.data.objects.new("l", l); ob.location = q["yer"]; d = Vector(q["yon"])
        if q["tip"] != "POINT":   # alan ışığının geniş kenarı yatay kalsın
            z = -d.normalized(); x = Vector((0, 1, 0)) if abs(z.y) < .7 else Vector((1, 0, 0)); x = (x - z * x.dot(z)).normalized(); y = z.cross(x); ob.rotation_euler = Matrix((x, y, z)).transposed().to_euler()
        bpy.context.collection.objects.link(ob); L.append(ob)
    B = _obj("olcum", o, .012, .06); B.data.color_attributes.new("isik", "FLOAT_COLOR", "CORNER"); B.data.color_attributes.active_color = B.data.color_attributes["isik"]; m3 = bpy.data.materials.new("olcum"); m3.use_nodes = True; next(n for n in m3.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (1, 1, 1, 1); B.data.materials.append(m3)
    for a in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_camera"): setattr(B, a, False)
    bpy.ops.object.select_all(action="DESELECT"); B.select_set(True); bpy.context.view_layer.objects.active = B
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="VERTEX_COLORS", margin=0)
    I = np.empty(sum(map(len, o.f)) * 4, np.float32); B.data.color_attributes["isik"].data.foreach_get("color", I); I = I.reshape(-1, 4)[:, :3].copy()
    for ob in [A, B, *L]: d_ = ob.data; bpy.data.objects.remove(ob); (bpy.data.meshes if d_.__class__.__name__ == "Mesh" else bpy.data.lights).remove(d_)
    for q in (m, m2, m3): bpy.data.materials.remove(q)
    # aynı yerdeki aynı yöne bakan köşeleri ortala: gürültü ve kare izi kalmasın
    V = np.array(o.v); idx = np.array([i for f in o.f for i in f]); N = np.array([n for q in o.n for n in q]); an = np.concatenate([np.round(V[idx] / .004), np.round(N * 4)], 1).astype(np.int64); _, ters = np.unique(an, axis=0, return_inverse=True); ters = ters.ravel(); say = np.bincount(ters); I = np.stack([np.bincount(ters, I[:, k]) / say for k in range(3)], 1)[ters]; return I


def hesapla(o, kaydir=(0, 0, 0), don=0):
    """Işığı hesaplar, odayı dünya (kampüs) koordinatında sayı dizileri olarak döndürür (pickle ile saklanır, bkz. salamis_icler.py)."""
    I = isik_hesapla(o); M = Matrix.Translation(kaydir) @ Matrix.Rotation(math.radians(don), 4, "Z"); R = np.array(M.to_3x3()); say = np.array([len(f) for f in o.f]); e = np.repeat(np.array(o.e, np.float32), say)
    v, f = [], []
    for K, c, b in o.kati:
        k = len(v); v += [tuple(M @ K @ Vector((c[0] + a * b[0] / 2, c[1] + d * b[1] / 2, c[2] + e_ * b[2] / 2))) for a in (-1, 1) for d in (-1, 1) for e_ in (-1, 1)]; f += [tuple(k + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    print(f"ODA {o.kod}: {sum(len(q) - 2 for q in o.f)} üçgen, {len(o.isiklar)} lamba, ışık ort {I.mean():.2f} / %95 {np.percentile(I, 95):.2f}", flush=True)
    return dict(kod=o.kod, v=np.array(o.v) @ R.T + np.array(kaydir), f=[tuple(q) for q in o.f], n=np.array([n for q in o.n for n in q]) @ R.T, uv0=np.array([p[:2] for u in o.uv for p in u], np.float32), uv1=I[:, :2].astype(np.float32), uv2=np.stack([I[:, 2], e], 1).astype(np.float32), c=np.repeat(np.array(o.c, np.float32), say, 0), kv=v, kf=f)


def kur(q):
    """hesapla() çıktısından IC_<kod> ve IC_<kod>_C nesneleri."""
    me = bpy.data.meshes.new("IC_" + q["kod"]); me.from_pydata(q["v"].tolist(), [], q["f"])
    for i in range(3): me.uv_layers.new(name=f"UV{i}").data.foreach_set("uv", q[f"uv{i}"].ravel())
    me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data.foreach_set("color_srgb", q["c"].ravel()); me.polygons.foreach_set("use_smooth", [True] * len(q["f"])); me.normals_split_custom_set(q["n"].tolist())
    me.materials.append(bpy.data.materials.get("Ic") or bpy.data.materials.new("Ic")); r = [bpy.data.objects.new("IC_" + q["kod"], me)]
    if q["kv"]: mc = bpy.data.meshes.new("IC_" + q["kod"] + "_C"); mc.from_pydata(q["kv"], [], q["kf"]); r.append(bpy.data.objects.new("IC_" + q["kod"] + "_C", mc))
    [bpy.context.collection.objects.link(o) for o in r]; return r
