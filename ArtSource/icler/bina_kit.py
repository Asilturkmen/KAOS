"""Büyük binaların içi için kit: ArtSource/salamis/ic_kit.py üstüne delikli duvar, kapı, pencere, basamaklı tavan ve yurt / fakülte eşyaları.
Parça ekseni serbesttir: z = 0 döşeme. Duvarlar p'den q'ya giderken SAĞDA kalan odaya bakar (oda çevresi saat yönünde dolaşılır).
Parça = bir oda, bir koridor ya da bir merdiven katı; aynı parça binada birçok yere konur (bkz. uret.py)."""
import math, os, sys
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, "..", "salamis"))
import ic_kit as I
from ic_kit import Matrix, Vector

def kapi(s, en=.94, h=2.12): return dict(s0=s - en / 2, s1=s + en / 2, z0=0, z1=h, tip="kapi")
def pencere(s, en, z0, z1): return dict(s0=s - en / 2, s1=s + en / 2, z0=z0, z1=z1, tip="pencere")


class Parca(I.Oda):
    def __init__(s, kod, h=2.72, sabit=None):
        super().__init__(kod, 1, 1, h, sum(map(ord, kod))); s.cv, s.cf = [], []; s.otur = []; s.sabit = sabit; s.kyuz = []
    # ------------------------------------------------ saydam cam (ayrı malzeme)
    def cam(s, P, kati=None):
        """P: dörtgen köşeleri; çift yüzlü çizilir. kati: kalınlık verilirse çarpışması da olur (dik camlar)."""
        M = s.y[-1]; k = len(s.cv); s.cv += [tuple(M @ Vector(p)) for p in P]; s.cf.append(tuple(range(k, k + len(P))))
        if kati: a, b, z0, z1 = P[0], P[1], P[0][2], P[2][2]; s.engel(a[:2], b[:2], z0, z1, kati)
    def engel(s, p, q, z0, z1, kal=.1, kay=0.0):
        """p-q hattında görünmez çarpışma kutusu; kay: hattın soluna kaydırma."""
        L = math.dist(p, q); a = math.atan2(q[1] - p[1], q[0] - p[0]); s.kati.append((s.y[-1] @ Matrix.Translation(((p[0] + q[0]) / 2 - math.sin(a) * kay, (p[1] + q[1]) / 2 + math.cos(a) * kay, (z0 + z1) / 2)) @ Matrix.Rotation(a, 4, "Z"), (0, 0, 0), (L, kal, z1 - z0)))
    def bitki(s, x, y, z=0, h=1.1, *a, yay=.5, **k):
        """yay: yaprakların saksıdan en çok ne kadar açılacağı (duvardan dışarı çıkmasın). Saksının çarpışması yüksek tutulur: alçak kutuya oyuncu basamak gibi çıkıyor."""
        n, nv = len(s.kati), len(s.v); super().bitki(x, y, z, h, *a, **k); m = s.y[-1] @ Vector((x, y, z)); R = max((math.hypot(p[0] - m.x, p[1] - m.y) for p in s.v[nv:]), default=1)
        if R > yay: s.v[nv:] = [(m.x + (p[0] - m.x) * yay / R, m.y + (p[1] - m.y) * yay / R, p[2]) if p[2] > m.z + k.get("kap", .38) else p for p in s.v[nv:]]
        if len(s.kati) > n: M, c, b = s.kati[-1]; s.kati[-1] = (M, (c[0], c[1], z + .5), (b[0], b[1], 1.0))
    def dose(s, hucre, z, renk, desen, tavan=False):
        """Dışbükey hücrelerden döşeme ya da tavan (çokgen odalar için, bkz. cmpe_plan.py); aynı yüzler çarpışmaya da girer."""
        for q in hucre:
            P = [(x, y, z) for x, y in (q[::-1] if tavan else q)]; k = len(P)
            for i in range(0, k - 2, 2): F = [P[0], P[i + 1], P[i + 2]] + ([P[i + 3]] if i + 3 < k else []); s.yuz(F, renk, desen, [(a[0], a[1]) for a in F])
            s.kyuz.append([tuple(s.y[-1] @ Vector(p)) for p in P])
    def kutukati(s, c, b): s.kati.append((s.y[-1].copy(), c, b))
    # ------------------------------------------------ kabuk
    def dv(s, p, q, katman, delik=(), der=.15, kal=.12, gen=.5, pervaz="d9c3a0", kati=True, supurge=None, h=None):
        """Delikli duvar. katman: [(z0, z1, renk, desen)] alttan üste. delik: kapi() / pencere(). der: delik yanağının derinliği."""
        h = h or katman[-1][1]; L = math.dist(p, q); dx, dy = (q[0] - p[0]) / L, (q[1] - p[1]) / L; nx, ny = dy, -dx; f = lambda t, z, o=0.0: (p[0] + dx * t + nx * o, p[1] + dy * t + ny * o, z)
        xs = sorted({0, L} | {min(max(k[a], 0), L) for k in delik for a in ("s0", "s1")} | {v for k in delik if k["tip"] == "kapi" for v in (k["s0"] - .1, k["s1"] + .1) if .02 < v < L - .02 and not any(q["s0"] <= v <= q["s1"] for q in delik)}); ic = lambda x, z: any(k["s0"] < x < k["s1"] and k["z0"] < z < k["z1"] for k in delik)
        ara = [.11] * bool(supurge) + [h - .15, h - .32] + [k["z1"] + .09 for k in delik] + [k["z0"] - .06 for k in delik]   # süpürgelik, pervaz ve tavan çerçevesinin örttüğü şeritler ayrı: gölgeleri duvara yayılmasın
        for x0, x1 in zip(xs, xs[1:]):
            if x1 - x0 < 1e-4: continue
            for z0, z1, renk, desen in katman:
                zs = sorted({z0, z1} | {z for z in ara if z0 + .02 < z < z1 - .02} | {k[a] for k in delik for a in ("z0", "z1") if z0 < k[a] < z1 and k["s0"] < (x0 + x1) / 2 < k["s1"]})
                for a, b in zip(zs, zs[1:]):
                    if not ic((x0 + x1) / 2, (a + b) / 2): s.duzlem(f(x0, a), (dx * (x1 - x0), dy * (x1 - x0), 0), (0, 0, b - a), renk, desen, gen, uv0=(x0, a))
            if kati:
                bos = [k for k in delik if k["tip"] == "kapi" and k["s0"] < (x0 + x1) / 2 < k["s1"]]; z0 = max([k["z1"] for k in bos], default=0)
                if z0 < h: s.engel(f(x0, 0)[:2], f(x1, 0)[:2], z0, h, kal, kal / 2)
            if supurge and not any(k["z0"] < .05 and k["s0"] < (x0 + x1) / 2 < k["s1"] for k in delik): a, b = f(x0, 0, .012), f(x1, 0, .012); s.duzlem((*a[:2], 0), (b[0] - a[0], b[1] - a[1], 0), (0, 0, .09), supurge, gen=2); s.duzlem((*a[:2], .09), (b[0] - a[0], b[1] - a[1], 0), (-nx * .012, -ny * .012, 0), supurge, gen=2)
        for k in delik:
            a, b, z0, z1 = k["s0"], k["s1"], k["z0"], k["z1"]; r = k.get("yanak", katman[-1][2]); dr = k.get("der", der); pv = k.get("pervaz", pervaz)
            if dr:
                s.yuz([f(a, z0), f(a, z0, -dr), f(a, z1, -dr), f(a, z1)][::1], r); s.yuz([f(b, z0, -dr), f(b, z0), f(b, z1), f(b, z1, -dr)], r); s.yuz([f(a, z1), f(a, z1, -dr), f(b, z1, -dr), f(b, z1)], r)
                if z0 > .02: s.yuz([f(a, z0, -dr), f(a, z0), f(b, z0), f(b, z0, -dr)], r)
                else: s.yuz([f(a, .001, -dr), f(a, .001), f(b, .001), f(b, .001, -dr)], k.get("esik", "8f8f90"))
            if k["tip"] == "kapi" and pv:   # düz pervaz
                with s.yer(*f(0, 0)[:2], 0, math.degrees(math.atan2(dy, dx))):
                    for x0, x1, y0, y1 in ((a - .07, a, 0, z1 + .07), (b, b + .07, 0, z1 + .07), (a, b, z1, z1 + .07)): s.kutu(((x0 + x1) / 2, -.01, (y0 + y1) / 2), (x1 - x0, .02, y1 - y0), pv, k.get("pdesen", "ahsap"), yuz="xXyZz", gen=3)
    def cevre(s, P, katman, delik=None, acik=(), **k):
        """P: saat yönünde oda köşeleri. delik: {kenar no: [...]}; acik: duvarsız kenarlar."""
        [s.dv(p, q, katman, (delik or {}).get(i, ()), **k) for i, (p, q) in enumerate(zip(P, P[1:] + P[:1])) if i not in acik]
    def zemin(s, x0, y0, x1, y1, renk="d8d8d5", desen="karo", z=0, kati=True, gen=.5): s.duzlem((x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), renk, desen, gen, uv0=(x0, y0)); kati and s.kati.append((s.y[-1].copy(), ((x0 + x1) / 2, (y0 + y1) / 2, z - .09), (x1 - x0, y1 - y0, .18)))
    def tavan(s, x0, y0, x1, y1, z, renk="f4f3ef", desen="duz", kati=True, gen=.7): s.duzlem((x0, y1, z), (x1 - x0, 0, 0), (0, y0 - y1, 0), renk, desen, gen, uv0=(x0, -y1)); kati and s.kati.append((s.y[-1].copy(), ((x0 + x1) / 2, (y0 + y1) / 2, z + .07), (x1 - x0, y1 - y0, .14)))
    def kademe(s, x0, y0, x1, y1, z, pay=.35, dus=.12, led=(1, .93, .8), renk="f4f3ef", guc=10, kati=True):
        """Basamaklı alçıpan tavan: kenarda alçak çerçeve, içte ışık bandı."""
        a, b, c, e = x0 + pay, y0 + pay, x1 - pay, y1 - pay; s.tavan(a, b, c, e, z, renk, kati=False); [s.tavan(*q, z - dus, renk, kati=False) for q in ((x0, y0, x1, b), (x0, e, x1, y1), (x0, b, a, e), (c, b, x1, e))]
        for p, q in (((a, b), (a, e)), ((a, e), (c, e)), ((c, e), (c, b)), ((c, b), (a, b))): s.duzlem((*p, z - dus), (q[0] - p[0], q[1] - p[1], 0), (0, 0, dus), renk, gen=.8)
        if led:
            for p, q in (((a, b), (a, e)), ((a, e), (c, e)), ((c, e), (c, b)), ((c, b), (a, b))): L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); n = (d[1], -d[0]); s.duzlem((p[0] + n[0] * .012, p[1] + n[1] * .012, z - .055), (q[0] - p[0], q[1] - p[1], 0), (0, 0, .035), led, "isik", 3, 1.6); s.lamba((p[0] + q[0]) / 2 + n[0] * .1, (p[1] + q[1]) / 2 + n[1] * .1, z - .06, guc * L, led, .08, "AREA", (n[0], n[1], .5), L)
        if kati: s.kati.append((s.y[-1].copy(), ((x0 + x1) / 2, (y0 + y1) / 2, z + .07), (x1 - x0, y1 - y0, .14)))
    def spot2(s, x, y, z, guc=14, renk=(1, .93, .82), r=.06): s.spot(x, y, z, guc, renk, "e9e9e7", r)
    # ------------------------------------------------ pencere: beyaz PVC doğrama, mermer denizlik, tül ve fon perde
    def dograma(s, x, y, z0, en, boy, don=0, bol=2, alt=0.0, renk="f3f3f0", der=.06):
        """Cam boşluğundaki doğrama; (x, y) alt orta, yüzü odaya (yerel -y) bakar. alt: alt sabit bölmenin oranı."""
        with s.yer(x, y, z0, don):
            k = .055; [s.kutu(c, b, renk, gen=3, yuz="xXyYzZ") for c, b in (((0, 0, k / 2), (en, der, k)), ((0, 0, boy - k / 2), (en, der, k)), ((-en / 2 + k / 2, 0, boy / 2), (k, der, boy)), ((en / 2 - k / 2, 0, boy / 2), (k, der, boy)))]
            [s.kutu((-en / 2 + en * i / bol, 0, boy / 2), (.07, der + .02, boy), renk, gen=3) for i in range(1, bol)]
            if alt: s.kutu((0, 0, boy * alt), (en, der, .06), renk, gen=3); s.boru((.06, -.05, boy * (alt + .28)), (.06, -.05, boy * (alt + .4)), .012, "c9c9c6", n=5)
    def tul(s, x, y, z0, en, h, don=0, renk="f6f5f1", fon=None, fon_en=.5):
        """Pencere önünde rayda tül ve iki yana toplanmış fon perde; yüzü yerel -y."""
        with s.yer(x, y, 0, don):
            s.boru((-en / 2, 0, h - .03), (en / 2, 0, h - .03), .014, "d8d8d5", n=6)
            for a, b, g, dal in ([(-en / 2, -en / 2 + .22, renk, .04), (en / 2 - .22, en / 2, renk, .04)] if renk else []) + ([(-en / 2 - .02, -en / 2 + fon_en, fon, .06), (en / 2 - fon_en, en / 2 + .02, fon, .06)] if fon else []):
                n = max(4, int((b - a) / .055)); P = [(a + (b - a) * i / n, (-.05 if g == fon else .0) + dal * .5 * math.sin(i * 1.9)) for i in range(n + 1)]
                for p, q in zip(P, P[1:]): F = [(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], h - .04), (p[0], p[1], h - .04)]; s.yuz(F, g, "duz"); s.yuz(F[::-1], g, "duz")
    # ------------------------------------------------ yurt odası eşyaları (sırtı yerel +y duvarına dayalı, yüzü -y)
    def yatak(s, x, y, don=0, en=.95, boy=1.92, ortu="8d9096", baza="efece4", baslik="5a3b28", yastik="f4f2ec"):
        """Başı yerel +y'de."""
        with s.yer(x, y, 0, don):
            s.kutu((0, -boy / 2, .17), (en, boy, .3), baza, "ahsap", True); s.kutu((0, -boy / 2, .4), (en - .02, boy - .02, .18), "f0eee8"); s.kutu((0, -boy / 2 - .22, .455), (en + .02, boy - .4, .12), ortu, "hali"); s.kutu((0, -.62, .52), (en + .03, .2, .025), "c9cbce")
            s.kutu((0, -.27, .54), (en * .72, .38, .11), yastik); s.kutu((0, -.01, .55), (en + .04, .06, 1.0), baslik, "kapitone", yuz="xXyZ")
            s.otur.append((s.y[-1].copy(), (0, -boy * .62, .52), (en, boy * .5, .3), -90))
    def gardirop(s, x, y, en=1.4, h=2.25, der=.52, don=0, govde="d9bd92", kapak="f1efe9", ayna=True, cekmece="232326"):
        with s.yer(x, y, 0, don):
            s.kutu((0, -der / 2, h / 2), (en, der, h), govde, "ahsap", True, yuz="xXyZ"); n = max(2, round(en / .5)); w = (en - .06) / n
            for i in range(n):
                cx = -en / 2 + .03 + w * (i + .5); s.kutu((cx, -der - .01, 1.32), (w - .012, .02, h - .92), "9fb0b8" if ayna and i == n - 1 else kapak, "bmermer" if False else "duz", yuz="xXyzZ"); s.kutu((cx + w * .36, -der - .035, 1.2), (.014, .02, .3), "b9bcc0", "metal")
                [s.kutu((cx, -der - .01, .18 + .24 * j), (w - .012, .02, .225), cekmece, yuz="xXyzZ") or s.kutu((cx, -der - .03, .18 + .24 * j), (.16, .016, .016), "b9bcc0", "metal") for j in range(3)]
    def tvmasa(s, x, y, L=2.6, don=0, pano="35b3b8", ust="f3f2ee", govde="d9bd92", sandalye=1, tohum=0, dolu=True):
        """Turkuaz panoda televizyon, altında beyaz çalışma masası, açık meşe çekmeceler ve raflar."""
        with s.yer(x, y, 0, don):
            s.kutu((0, -.27, .74), (L, .54, .035), ust); [s.kutu((a * (L / 2 - .02), -.27, .36), (.035, .54, .725), ust) for a in (-1, 1)]; s.kutu((L / 2 - .28, -.27, .4), (.46, .5, .64), govde, "ahsap"); [s.kutu((L / 2 - .28, -.525, .17 + .2 * i), (.44, .015, .185), ust, yuz="xXyzZ") or s.kutu((L / 2 - .28, -.54, .17 + .2 * i), (.12, .014, .014), "b9bcc0", "metal") for i in range(3)]
            s.kutukati((0, -.27, .38), (L, .54, .76)); s.kutu((-L * .16, -.012, 1.42), (L * .62, .024, 1.1), pano, yuz="xXyzZ"); s.ekran(-L * .16, -.05, 1.5, .86, -90, "20303c", .35)
            [s.kutu((L * .33, -.12, 1.3 + .34 * i), (L * .3, .22, .025), govde, "ahsap") for i in range(3)]
            if dolu:
                r = s.r; [s.kutu((L * .33 - L * .13 + .045 * i, -.11, 1.31 + .34 * j + h_ / 2), (.035, .16, h_), r.choice(("b5352c", "26424f", "e0a83c", "6d3f98", "f1efe9", "2f5d50"))) for j in range(2) for i in range(r.randint(3, 7)) for h_ in (r.uniform(.18, .26),)]
                s.kutu((-L * .3, -.3, .77), (.34, .24, .02), "3a3c42"); s.duzlem((-L * .3 - .165, -.2, .78), (.33, 0, 0), (0, .03, .21), "1b2a52", "ekran", 1, .6); s.silindir(-L * .05, -.2, .757, .85, .035, "f1efe9", n=9); s.kutu((L * .02 + .1, -.3, .765), (.21, .29, .018), "e8e4da")
            for i in range(sandalye): s.doner(-L * .28 + i * .95, -.66, 90 + (i * 47 + tohum * 31) % 40 - 20, "1b1b1e")
    def doner(s, x, y, don=0, renk="1b1b1e", kumas=None):
        """Yıldız ayaklı döner sandalye; yüzü yerel +x. Çarpışması yok: dar odada oyuncu takılmasın, üstüne çıkmasın."""
        with s.yer(x, y, 0, don):
            for i in range(5): a = math.tau * i / 5; s.boru((0, 0, .09), (.27 * math.cos(a), .27 * math.sin(a), .06), .018, "b5b8bc", "metal", 4); s.silindir(.27 * math.cos(a), .27 * math.sin(a), 0, .06, .025, "1b1b1e", n=6)
            s.boru((0, 0, .08), (0, 0, .42), .025, "b5b8bc", "metal", 6); s.kutu((.0, 0, .46), (.46, .46, .07), kumas or renk); s.kutu((-.22, 0, .78), (.05, .42, .44), kumas or renk); s.kutu((-.2, 0, .52), (.05, .2, .1), renk); s.otur.append((s.y[-1].copy(), (0, 0, .5), (.5, .5, .5), 0))
    def komodin(s, x, y, don=0, govde="d9bd92"):
        with s.yer(x, y, 0, don): s.kutu((0, -.2, .25), (.42, .4, .5), govde, "ahsap", True); [s.kutu((0, -.41, .14 + .21 * i), (.38, .015, .19), "f3f2ee", yuz="xXyzZ") for i in range(2)]; s.silindir(0, -.2, .5, .52, .06, "c9c9c6", n=10); s.boru((0, -.2, .52), (0, -.2, .7), .01, "c9c9c6", n=5); s.silindir(0, -.2, .68, .84, .1, (1, .9, .72), "isik", 12, .07, isik=1.0)
    def banyo(s, x0, y0, x1, y1, h=2.42, dus="sag", kapi_y=None):
        """Gri karo banyo: klozet, lavabo, ayna, köşede camlı duş. Kapısı -x duvarında kapi_y'de; odanın köşeleri iç yüzlerdir."""
        k = [(0, h, "b9bcbd", "karo")]; P = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]; s.cevre(P, k, {0: [kapi(kapi_y - y0, .92, 2.05)]}, der=.1, kal=.08); s.zemin(x0, y0, x1, y1, "8f9396", "karo", z=.001, kati=False); s.tavan(x0, y0, x1, y1, h, kati=False); s.spot2((x0 + x1) / 2, (y0 + y1) / 2, h, 34, (1, .96, .9))
        c = .85; a, b = x1 - c, y1 - c   # duş: kuzeydoğu köşesi, eğik cam
        s.kutu((x1 - c / 2, y1 - c / 2, .05), (c, c, .1), "f1f1ef", kati=True); Q = [(a, y1), (a, b + .3), (a + .3, b), (x1, b)]
        for p, q in zip(Q, Q[1:]): s.cam([(*p, .1), (*q, .1), (*q, 1.95), (*p, 1.95)], .04); s.boru((*p, 1.95), (*q, 1.95), .014, "c3c7cb", "metal", 4); s.boru((*p, .1), (*q, .1), .014, "c3c7cb", "metal", 4)
        [s.boru((*p, .1), (*p, 1.95), .012, "c3c7cb", "metal", 4) for p in Q]; s.boru((x1 - .05, y1 - .4, .9), (x1 - .05, y1 - .4, 1.95), .012, "c3c7cb", "metal", 5); s.boru((x1 - .05, y1 - .4, 1.95), (x1 - .25, y1 - .4, 2.0), .01, "c3c7cb", "metal", 5); s.silindir(x1 - .27, y1 - .4, 1.96, 1.985, .09, "c3c7cb", "metal", 12, alt=True)
        # klozet (doğu duvarında), lavabo ve ayna (kapının karşısında güneydoğu)
        with s.yer(x1, min(y0 + .95, b - .35), 0, 90): s.kutu((0, .1, .6), (.38, .17, .36), "f4f4f2", kati=False); s.silindir(0, .42, 0, .36, .15, "f4f4f2", n=12, r2=.19); s.silindir(0, .42, .36, .41, .2, "f4f4f2", n=14); s.kutu((0, .24, .3), (.34, .22, .22), "f4f4f2"); s.kutukati((0, .3, .25), (.4, .6, .5))
        with s.yer(x1 - .5, y0, 0, 0): s.kutu((0, .22, .62), (.7, .42, .3), "d9bd92", "ahsap", True); s.kutu((0, .23, .8), (.74, .46, .06), "f4f4f2"); s.silindir(0, .24, .831, .833, .15, "dfe3e4", n=14); s.boru((0, .07, .83), (0, .07, .98), .012, "c3c7cb", "metal", 5); s.boru((0, .07, .98), (0, .2, .95), .011, "c3c7cb", "metal", 5); s.duzlem((.33, .006, 1.1), (-.66, 0, 0), (0, 0, .8), "aebfc6", "duz", 1); s.kutu((0, .03, 1.96), (.5, .05, .05), (1, .97, .9), "isik", isik=1.8); s.lamba(0, .15, 1.95, 16, (1, .95, .88), .3)
        s.kutu((x0 + .3, y1 - .02, 1.35), (.5, .02, .03), "c3c7cb", "metal"); s.kutu((x0 + .3, y1 - .035, 1.12), (.42, .03, .46), "7fb7c9", "hali")
        # açık duran banyo kapısı
        with s.yer(x0 - .1, kapi_y - .46, 0, -90): s.kutu((.44, -.03, 1.02), (.88, .035, 2.03), "e9d9bb", "ahsap", gen=1); s.kutu((.8, -.07, 1.0), (.1, .03, .02), "c3c7cb", "metal")
    def klima2(s, x, y, z, don=0):
        with s.yer(x, y, z, don): s.klima(0, 0, 0, 0)
    def cop(s, x, y): s.silindir(x, y, 0, .3, .11, "3a3c42", n=12, r2=.14, ust=False); s.silindir(x, y, .02, .03, .11, "1b1b1e", n=12)
    def panooglan(s, x, y, z, en, b, don=0, cer="acikahsap", n=9):
        """Mantar ilan panosu; yüzü yerel +x."""
        with s.yer(x, y, z, don):
            s.kutu((.012, 0, 0), (.024, en, b), cer, "ahsap", yuz="XyYzZ"); s.duzlem((.026, -en / 2 + .03, -b / 2 + .03), (0, en - .06, 0), (0, 0, b - .06), "b98a5a", "hali", 2)
            for i in range(n): u, v = s.r.uniform(-en / 2 + .15, en / 2 - .15), s.r.uniform(-b / 2 + .18, b / 2 - .18); s.kutu((.029 + .0015 * i, u, v), (.002, .21, .297), s.r.choice(("f6f4ee", "f6f4ee", "dfe9f2", "f4e3a8", "e9c9c4")), "duz", yuz="X", gen=1); s.kutu((.031 + .0015 * i, u, v + .1), (.001, .15, .03), s.r.choice(("b5352c", "1f3a6b", "2b2b2b", "2f5d50")), yuz="X", gen=1)
    def cikis(s, x, y, z, don=0, metin="ÇIKIŞ"):
        """Yeşil acil çıkış levhası; iki yüzlü, tavandan sarkar."""
        with s.yer(x, y, z, don): s.kutu((0, 0, 0), (.04, .42, .16), "0f8a4a"); [s.yazi(metin, a * .024, 0, 0, .085, (1, 1, 1), 1.2, .002, 0 if a > 0 else 180) for a in (-1, 1)]; [s.boru((0, b, .08), (0, b, .3), .005, "8e9299", n=3) for b in (-.15, .15)]
    def yangintupu(s, x, y): s.silindir(x, y, .3, .78, .075, "c4201c", n=12); s.silindir(x, y, .78, .84, .03, "1b1b1e", n=8); s.boru((x, y, .8), (x + .1, y, .55), .01, "1b1b1e", n=5)


# ---------------------------------------------------------------- kapı kanatları: menteşe z ekseninde, kanat +x'e uzanır, sabit ışıklı
def kanat(o, en=.9, h=2.09, renk="d9bd92", desen="ahsap", kal=.045, tip="mese", kol="c3c7cb"):
    o.kutu((en / 2, 0, h / 2 + .005), (en - .006, kal, h - .01), renk, desen, gen=4)
    for t in (-1, 1):
        y = t * kal / 2
        if tip == "mese": [o.kutu((en / 2, y + t * .002, z), (en - .16, .004, .008), "a98a60", yuz="yYzZ", gen=4) for z in (.5, 1.0, 1.5)]; o.silindir(0, 0, 0, 0, 0, renk) if False else None
        if tip == "yangin": o.kutu((en / 2 + .1, y + t * .003, 1.55), (.22, .006, .55), "2a333a", yuz="xXyYzZ", gen=4); o.kutu((en / 2, y + t * .03, 1.0), (en * .7, .03, .04), "c4201c", gen=4)
        if tip == "cam": pass
        o.boru((en - .08, y, 1.02), (en - .08, y + t * .05, 1.02), .011, kol, "metal", 6); o.boru((en - .08, y + t * .05, 1.02), (en - .2, y + t * .05, 1.02), .01, kol, "metal", 6); o.kutu((en - .08, y + t * .004, 1.0), (.05, .008, .2), kol, "metal", gen=4)
def camkanat(o, en=.95, h=2.3, renk="4a2e1c", desen="ahsap", kal=.05, k=.08):
    [o.kutu(c, b, renk, desen, gen=4) for c, b in (((k / 2, 0, h / 2), (k, kal, h)), ((en - k / 2, 0, h / 2), (k, kal, h)), ((en / 2, 0, k), (en - 2 * k, kal, 2 * k)), ((en / 2, 0, h - k / 2), (en - 2 * k, kal, k)))]
    o.cam([(k, 0, 2 * k), (en - k, 0, 2 * k), (en - k, 0, h - k), (k, 0, h - k)]); [o.boru((en - .13, t * .06, .85), (en - .13, t * .06, 1.35), .014, "c3c7cb", "metal", 6) for t in (-1, 1)]
