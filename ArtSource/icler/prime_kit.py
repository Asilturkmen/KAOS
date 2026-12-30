"""Prime Living'in mobilya kiti: yuvarlatılmış kenar, dolgun minder, dökümlü perde ve nevresim. bina_kit.py'nin üstüne kuruludur, onu değiştirmez.
Mobilya ekseni: sırtı Y = 0 duvarında, yüzü +Y; X duvar boyunca. duvar(o, "sag", y) bu ekseni odanın sağ duvarına koyar.
Renkler ve parçalar yurdun kendi oda fotoğraflarından ve resmî oda planından."""
import math
from contextlib import contextmanager
from bina_kit import Matrix, Vector
BEYAZ, MESE, CAM_GOBEGI, MURDUM, MURDUM_A, GRIYASTIK = "f1f0ec", "c9b49c", "86cbd7", "4a2a3c", "593347", "a39c94"
KETEN, ANTRASIT, KAPUCINO, SUET, FON, TUL, KROM, SIYAH = "bdb6a6", "34332f", "a8977f", "927a62", "9a9182", "f3f2ee", "c9cdd0", "17171a"
TAS, KARO, DUVAR, DUVAR_S, KAPI_M, DOGRAMA = "5f5a56", "9c9891", "ded7d1", "cfcac1", "c3a673", "8e877b"


def duz(o, P0, u, v, renk, desen="duz", gen=.6, uv0=(0, 0), dik=False, olcek=1.0, isik=0.0):
    """duzlem gibi; dik=True deseni 90 derece çevirir (dikey ahşap damarı), olcek desen ölçeği (tek sayı ya da (u, v))."""
    P0, u, v = Vector(P0), Vector(u), Vector(v); L, H = u.length, v.length; a, b = max(1, round(L / gen)), max(1, round(H / gen)); su, sv = olcek if isinstance(olcek, tuple) else (olcek, olcek)
    for i in range(a):
        for j in range(b):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; w = [(uv0[0] + L * p / a * su, uv0[1] + H * r / b * sv) for p, r in q]; o.yuz([tuple(P0 + u * p / a + v * r / b) for p, r in q], renk, desen, [(y, x) for x, y in w] if dik else w, isik)


def yk(o, c, b, renk, desen="duz", r=.012, yuz="xXyYzZ", gen=.6, dik=False, kati=False, isik=0.0):
    """Pahlı kutu: kenarlarda ışığı yakalayan yumuşak pah (köşe normalleri yüzlere yaslı). Çizilmeyen yüzün kenarında pah olmaz. c merkez, b boyut."""
    h = [t / 2 for t in b]; r = min(r, min(h) * .9); var = {k: k in yuz for k in "xXyYzZ"}; ad = "xyz"; ks = lambda a, s: r if var[ad[a].upper() if s > 0 else ad[a]] else 0.0
    def nk(a, s, *q):   # q: {eksen: değer}
        p = [0, 0, 0]; p[a] = c[a] + s * h[a]
        for e, t in q: p[e] = t
        return tuple(p)
    uc = lambda a, s: c[a] + s * (h[a] - ks(a, s))
    for a in range(3):
        e, f = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            if not var[ad[a].upper() if s > 0 else ad[a]]: continue
            e0, e1, f0, f1 = uc(e, -1), uc(e, 1), uc(f, -1), uc(f, 1); P0 = nk(a, s, (e, e0), (f, f0)); u = [0, 0, 0]; v = [0, 0, 0]; u[e] = e1 - e0; v[f] = f1 - f0
            if s < 0: P0 = nk(a, s, (e, e1), (f, f0)); u[e] = -u[e]
            if e == 2: P0, u, v = (tuple(Vector(P0) + Vector(v)), [-t for t in v], u) if s > 0 else (tuple(Vector(P0) + Vector(u)), v, [-t for t in u])   # u yatay, v dikey: desen yönü her yüzde aynı
            duz(o, P0, u, v, renk, desen, gen, (P0[0] * .37 + P0[1] * .61, P0[2]), dik and a != 2, isik=isik)
    if r <= 0: return
    N = lambda a, s: tuple(s if i == a else 0 for i in range(3))
    for a, b_, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        for s in (-1, 1):
            for t in (-1, 1):
                if not (ks(a, s) and ks(b_, t)): continue
                k0, k1 = uc(k, -1), uc(k, 1); A = lambda z: nk(a, s, (b_, uc(b_, t)), (k, z)); B = lambda z: nk(b_, t, (a, uc(a, s)), (k, z)); P = [A(k0), B(k0), B(k1), A(k1)]; n = [N(a, s), N(b_, t), N(b_, t), N(a, s)]
                if s * t < 0: P, n = P[::-1], n[::-1]
                L = k1 - k0; o.yuz(P, renk, desen, [(0, 0), (r, 0), (r, L), (0, L)] if s * t > 0 else [(0, L), (r, L), (r, 0), (0, 0)], isik, n)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                if not (ks(0, sx) and ks(1, sy) and ks(2, sz)): continue
                x, y, z = uc(0, sx), uc(1, sy), uc(2, sz); P = [(c[0] + sx * h[0], y, z), (x, c[1] + sy * h[1], z), (x, y, c[2] + sz * h[2])]; n = [N(0, sx), N(1, sy), N(2, sz)]
                if sx * sy * sz < 0: P, n = P[::-1], n[::-1]
                o.yuz(P, renk, desen, [(0, 0), (r, 0), (0, r)], isik, n)
    if kati: o.kati.append((o.y[-1].copy(), c, b))


def yumusak(o, c, b, renk, desen="hali", r=.05, kabar=.02, n=2, yuz="xXyYZ", kati=False, dugme=0):
    """Dolgun minder: yuvarlak köşeli kutu, yüzleri dışa kabarık. n: yüzün orta bölmesi. dugme: üst yüzde kapitone çökük sayısı (n ile uyumlu)."""
    h = Vector((b[0] / 2, b[1] / 2, b[2] / 2)); r = min(r, min(h) * .98); C = Vector(c)
    for a in range(3):
        e, f = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            if (("XYZ" if s > 0 else "xyz")[a]) not in yuz: continue
            def eks(i): k = r / h[i]; return [-1] + [-1 + k + (2 - 2 * k) * j / n for j in range(n + 1)] + [1]
            U, V = eks(e), eks(f)
            def nok(u, v):
                p = [0, 0, 0]; p[a] = s * h[a]; p[e] = u * h[e]; p[f] = v * h[f]; p = Vector(p); g = Vector([max(-(h[i] - r), min(h[i] - r, p[i])) for i in range(3)]); d = p - g; d = d.normalized() if d.length > 1e-6 else Vector([s if i == a else 0 for i in range(3)])
                k = kabar * (1 - u * u) * (1 - v * v); q = g + d * r; q[a] += s * k; m = Vector(d); m[e] += 2 * kabar * u * (1 - v * v) / h[e]; m[f] += 2 * kabar * v * (1 - u * u) / h[f]; return tuple(C + q), tuple(m)
            G = [[nok(u, v) for v in V] for u in U]
            for i in range(len(U) - 1):
                for j in range(len(V) - 1):
                    q = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]; w = [((U[x] + 1) * h[e], (V[y] + 1) * h[f]) for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                    if s < 0: q, w = q[::-1], w[::-1]
                    P = [t[0] for t in q]
                    if (Vector(P[2]) - Vector(P[0])).cross(Vector(P[3]) - Vector(P[1])).length < 1e-9: continue
                    o.yuz(P, renk, desen, w, 0.0, [t[1] for t in q])
    if kati: o.kati.append((o.y[-1].copy(), c, b))


def yastik(o, x, y, z, en, boy, kal, renk, desen="hali", don=0, egim=0, n=5):
    """Köşeleri incelen dolgun yastık; egim derece X ekseni çevresinde (dik dayanan yastık için)."""
    with o.yer(x, y, z, don):
        o.y[-1] = o.y[-1] @ Matrix.Rotation(math.radians(egim), 4, "X"); T = [-1 + 2 * i / n for i in range(n + 1)]
        def nok(u, v, s): k = max((1 - u ** 4) * (1 - v ** 4), 0) ** .55; e = 1 - .07 * v * v, 1 - .07 * u * u; du = 4 * u ** 3 * kal / en * 1.6; dv = 4 * v ** 3 * kal / boy * 1.6; return (u * en / 2 * e[0], v * boy / 2 * e[1], s * k * kal / 2), (du, dv, s)
        for s in (1, -1):
            for i in range(n):
                for j in range(n):
                    q = [nok(T[a], T[b], s) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; q = q if s > 0 else q[::-1]; o.yuz([t[0] for t in q], renk, desen, [(t[0][0] + 3, t[0][1] + 3) for t in q], 0.0, [t[1] for t in q])


@contextmanager
def duvar(o, yan, s=0.0, w=None, L=None):
    """yan: sag (x = w), sol (x = -w), kapi (y = 0), pencere (y = L). İçinde X duvar boyunca, Y odaya doğru. sag: X pencereye doğru artar, sol: kapıya doğru."""
    a = dict(sag=(w, s, 0, 90), sol=(-(w or 0), s, 0, -90), kapi=(s, 0, 0, 0), pencere=(s, L, 0, 180))[yan]
    with o.yer(*a): yield


# ---------------------------------------------------------------- küçük parçalar
def kulp(o, x, z, y, L=.16, dik=False, renk=KROM):
    b = (.013, .013, L) if dik else (L, .013, .013); o.kutu((x, y + .028, z), b, renk, "metal", yuz="xXYzZ", gen=9); [o.kutu((x + (0 if dik else t * L * .38), y + .011, z + (t * L * .38 if dik else 0)), (.01, .022, .01), renk, "metal", yuz="xX" if dik else "zZ", gen=9) for t in (-1, 1)]


def kapak(o, x0, x1, z0, z1, y, renk, desen="duz", kal=.019, k=None, dik=False, ayna=False):
    """Dolap kapağı: çevresinde 3 mm boşluk. k: ("yatay"|"dik", konum) kulp."""
    yk(o, ((x0 + x1) / 2, y + kal / 2, (z0 + z1) / 2), (x1 - x0 - .005, kal, z1 - z0 - .005), renk, desen, .004, "xXYzZ", dik=dik)
    if ayna: aynacam(o, x0 + .012, x1 - .012, z0 + .012, z1 - .012, y + kal + .002)
    if k: kulp(o, *k[1:3], y + kal, k[3] if len(k) > 3 else .16, k[0] == "dik")


def aynacam(o, x0, x1, z0, z1, y):
    """Ayna: gerçek yansıma yok; koyu gümüş zemin ve çapraz parıltı bantları ayna gibi okunur."""
    w, h = x1 - x0, z1 - z0; duz(o, (x1, y, z0), (-w, 0, 0), (0, 0, h), "8d9ba0", "cam", 1.2)
    for a, k, c in ((.18, .16, "a5b2b6"), (.42, .05, "a0adb1"), (.72, .22, "9aa8ac")):
        s = h * a; e = w * .55; P = [(x1, z0 + s), (x0, z0 + s + e), (x0, z0 + s + e + h * k * .6), (x1, z0 + s + h * k * .6)]; P = [(x, y + .0006, min(z, z1)) for x, z in P]; o.yuz(P, c, "cam")


def priz(o, x, z, tip="u", y=0.0):
    """İngiliz tipi priz / anahtar levhası. u: üçlü priz, a: anahtar, t: termostat, k: ikili."""
    n = dict(u=3, a=1, k=2, t=1)[tip]; en = .086 * n; yk(o, (x, y + .005, z), (en, .01, .086), "f4f4f2", r=.004, yuz="xXYzZ"); f = lambda dx, dz, bx, bz, c: o.duzlem((x + dx + bx / 2, y + .0105, z + dz - bz / 2), (-bx, 0, 0), (0, 0, bz), c, gen=1)
    if tip in "uk": [(f(dx, .014, .009, .018, "3a3a3c"), f(dx - .014, -.014, .014, .007, "3a3a3c"), f(dx + .014, -.014, .014, .007, "3a3a3c")) for dx in ((i - (n - 1) / 2) * .086 for i in range(n))]
    elif tip == "a": f(0, 0, .03, .05, "dedede")
    else: f(0, .005, .05, .04, "6f7a70")


def supurge(o, P, renk=KARO, acik=(), h=.085):
    """P hattı boyunca gri karo süpürgelik; oda sağda. acik: [(kenar, s0, s1)] boşluklar."""
    for i, (p, q) in enumerate(zip(P, P[1:])):
        L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); n = (d[1], -d[0]); s = 0.0; f = lambda t, u: (p[0] + d[0] * t + n[0] * u, p[1] + d[1] * t + n[1] * u)
        for a, b in sorted((k[1], k[2]) for k in acik if k[0] == i) + [(L, L)]:
            if a - s > .02: A = f(s, .012); o.duzlem((*A, 0), (d[0] * (a - s), d[1] * (a - s), 0), (0, 0, h), renk, "bmermer", 2); o.duzlem((*A, h), (d[0] * (a - s), d[1] * (a - s), 0), (-n[0] * .012, -n[1] * .012, 0), renk, "duz", 2)
            s = b


def karoyer(o, x0, y0, x1, y1, renk=KARO, z=0.0, kati=True, ebat=(.6, .6)):
    """Parlak mermer damarlı porselen karo; ebat metre. Desenin derzi 0,8 m'de bir olduğu için ölçeklenir."""
    duz(o, (x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), renk, "bmermer", .55, (x0 * .8 / ebat[0], y0 * .8 / ebat[1]), olcek=(.8 / ebat[0], .8 / ebat[1]))
    if kati: o.kati.append((o.y[-1].copy(), ((x0 + x1) / 2, (y0 + y1) / 2, z - .09), (x1 - x0, y1 - y0, .18)))


def ledpanel(o, x, y, z, guc=60, en=.6, boy=.6):
    """Tavana oturan beyaz çerçeveli kare LED (tezdeki fotoğraf)."""
    yk(o, (x, y, z - .025), (en, boy, .05), "f6f6f4", r=.008, yuz="xXyYz"); o.duzlem((x - en / 2 + .035, y + boy / 2 - .035, z - .052), (en - .07, 0, 0), (0, -boy + .07, 0), (1, .985, .95), "isik", 1, 1.35); o.lamba(x, y, z - .09, guc, (1, .97, .92), en, "AREA")


def duman(o, x, y, z): o.silindir(x, y, z - .02, z, .055, "f4f4f2", n=12, alt=True, ust=False); o.silindir(x, y, z - .045, z - .02, .035, "e6e6e3", n=12, r2=.05, alt=True, ust=False)


def torna(o, x, y, P, renk, desen="duz", n=12, isik=0.0):
    """Profil [(yarıçap, z)] döndürülür; normaller yumuşak."""
    for (r0, z0), (r1, z1) in zip(P, P[1:]):
        L = math.hypot(r1 - r0, z1 - z0) or 1; nr, nz = (z1 - z0) / L, (r0 - r1) / L
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n; ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b); Q = [(x + ca * r0, y + sa * r0, z0), (x + cb * r0, y + sb * r0, z0), (x + cb * r1, y + sb * r1, z1), (x + ca * r1, y + sa * r1, z1)]; N = [(ca * nr, sa * nr, nz), (cb * nr, sb * nr, nz), (cb * nr, sb * nr, nz), (ca * nr, sa * nr, nz)]
            if r0 < 1e-4: Q, N = Q[1:], N[1:]
            elif r1 < 1e-4: Q, N = Q[:3], N[:3]
            o.yuz(Q, renk, desen, [(q[0] + 3, q[2]) for q in Q], isik, N)


# ---------------------------------------------------------------- pencere: şampanya alüminyum doğrama, mermer denizlik, tül ve kuşaklı fon perde
def pencere_ic(o, x, L, en, z0, z1, alt=.31, der=.1, guc=70):
    """Sürme iki kanat + altta sabit bölme; oda yüzü -y, duvar hattı y = L."""
    with o.yer(x, L + der, z0):
        B, k = z1 - z0, .07; yk(o, (0, 0, k / 2), (en, .07, k), DOGRAMA, r=.006, yuz="yzZ"); yk(o, (0, 0, B - k / 2), (en, .07, k), DOGRAMA, r=.006, yuz="yzZ"); [yk(o, (s * (en / 2 - k / 2), 0, B / 2), (k, .07, B), DOGRAMA, r=.006, yuz="xXy") for s in (-1, 1)]
        zk = B * alt; yk(o, (0, 0, zk), (en, .075, .065), DOGRAMA, r=.006, yuz="yzZ"); yk(o, (0, -.012, (zk + B) / 2), (.075, .085, B - zk), DOGRAMA, r=.006, yuz="xXy"); yk(o, (.02, -.004, zk / 2), (.06, .07, zk), DOGRAMA, r=.006, yuz="xXy") if en > 1.7 else None
        yk(o, (.055, -.068, zk + (B - zk) * .42), (.016, .03, .15), "6f6a60", r=.005)
    yk(o, (x, L + der / 2 - .02, z0 - .012), (en + .1, der + .1, .028), "eae7e0", "bmermer", .006); o.lamba(x, L - .03, (z0 + z1) / 2 + .1, guc, (.88, .94, 1), z1 - z0, "AREA", (0, -1, -.12), en)


def perde(o, x, y, en, h, don=0, fon=FON, fon_en=.5, sol=True, sag=True, korunis=None, z0=.02):
    """Tavana kadar tül (aralıklı ince şerit: ışık ve görüntü geçer) ve iki yanda kuşakla toplanmış saten fon. Yüzü yerel -y."""
    with o.yer(x, y, 0, don):
        kn = korunis or en + .3; yk(o, (0, -.02, h - .06), (kn, .2, .12), "f5f4f1", r=.01, yuz="xXyz")
        n = round(en / .058); dx = en / n
        for i in range(n):
            a = -en / 2 + dx * i; y0, y1 = .03 + .022 * math.sin(i * 1.7), .03 + .022 * math.sin(i * 1.7 + 1.1); P = [(a, y0, z0), (a + dx * .62, y1, z0), (a + dx * .62, y1, h - .1), (a, y0, h - .1)]; o.yuz(P, TUL, "duz"); o.yuz(P[::-1], TUL, "duz")
        o.duzlem((-en / 2, .02, z0), (en, 0, 0), (0, 0, .05), TUL, gen=.5)
        for s in ([-1] if sol else []) + ([1] if sag else []):
            K = 11; Z = [(h - .1, 1.0), (h * .78, .97), (h * .58, .74), (h * .44, .36), (h * .40, .30), (h * .35, .38), (h * .2, .6), (z0, .66)]; X = s * (en / 2 + .06)
            sat = [[(X - s * fon_en * g * j / K, -.05 - .035 * (1.25 - g * .5) * math.sin(j * 2.05) - .012 * j / K, z) for j in range(K + 1)] for z, g in Z]
            for a, b in zip(sat, sat[1:]):
                for j in range(K):
                    P = [b[j], b[j + 1], a[j + 1], a[j]]; P = P if s < 0 else P[::-1]; m = Vector((math.cos(j * 2.05) * .75 * s, -1, .08)); m2 = Vector((math.cos((j + 1) * 2.05) * .75 * s, -1, .08)); N = [m, m2, m2, m]; N = N if s < 0 else N[::-1]; o.yuz(P, fon, "duz", [(p[0], p[2]) for p in P], 0.0, [tuple(q) for q in N])
            yk(o, (X - s * fon_en * .15, -.055, h * .40), (fon_en * .34, .11, .07), fon, r=.02, yuz="xXyzZ"); o.boru((X + s * .02, -.02, h * .41), (X + s * .07, .05, h * .44), .008, KROM, "metal", 5)


# ---------------------------------------------------------------- yatak, oturma
def yatak(o, x, y, en=1.28, boy=1.91, ortu="8b8781", tohum=0, havlu="d9cfb8", baza="eceae5", don=0, daginik=False):
    """Başı Y = 0'da: beyaz ayaklı karyola, şilte, kenarlardan sarkan nevresim, yastık, ayak ucunda katlı havlu."""
    with o.yer(x, y, 0, don):
        yk(o, (0, boy / 2, .27), (en, boy, .13), baza, r=.012); [yk(o, (a * (en / 2 - .05), boy / 2 + b * (boy / 2 - .06), .105), (.07, .07, .21), baza, r=.008, yuz="xXyY") for a in (-1, 1) for b in (-1, 1)]; o.kati.append((o.y[-1].copy(), (0, boy / 2, .27), (en, boy, .54)))
        yumusak(o, (0, boy / 2, .43), (en - .02, boy - .02, .2), "e9e7e2", r=.06, kabar=.008, n=2)
        # nevresim: üstü hafif dalgalı, yanlardan ve ayak ucundan sarkar
        y0, w, d = .52, en / 2 + .022, .3; nx, ny = 6, 7; f = lambda i, j: .558 + .008 * math.sin(i * 1.9 + j * 1.3 + tohum) + .006 * math.sin(j * 2.7 - i + tohum * 2); X = [-w + 2 * w * i / nx for i in range(nx + 1)]; Y = [y0 + (boy + .022 - y0) * j / ny for j in range(ny + 1)]; G = [[Vector((X[i], Y[j], f(i, j))) for j in range(ny + 1)] for i in range(nx + 1)]
        def nor(i, j): a = G[min(i + 1, nx)][j] - G[max(i - 1, 0)][j]; b = G[i][min(j + 1, ny)] - G[i][max(j - 1, 0)]; m = a.cross(b).normalized(); return tuple(m + Vector((-.8 if i == 0 else .8 if i == nx else 0, .8 if j == ny else 0, 0)))
        for i in range(nx):
            for j in range(ny): q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); o.yuz([tuple(G[a][b]) for a, b in q], ortu, "hali", [(X[a] + 2, Y[b]) for a, b in q], 0.0, [nor(a, b) for a, b in q])
        for kn in (0, nx):   # yan etekler
            s = -1 if kn == 0 else 1
            for j in range(ny):
                a, b = G[kn][j], G[kn][j + 1]; za, zb = (d + .03 * math.sin(t * 1.9 + tohum + s) for t in (j, j + 1)); oa, ob = (.018 * math.sin(t * 2.3 + s) for t in (j, j + 1)); P = [(a.x + s * oa, a.y, a.z - za), (b.x + s * ob, b.y, b.z - zb), tuple(b), tuple(a)]; P = P if s > 0 else P[::-1]; n = (s, 0, .12); u = (s, 0, .8); N = [n, n, u, u] if s > 0 else [u, u, n, n]; o.yuz(P, ortu, "hali", [(p[1], p[2]) for p in P], 0.0, N)
        for i in range(nx): a, b = G[i][ny], G[i + 1][ny]; P = [(b.x, b.y + .012 * math.sin(i * 2.1), b.z - d), (a.x, a.y + .012 * math.sin(i * 2.1 - 2), a.z - d), tuple(a), tuple(b)]; o.yuz(P, ortu, "hali", [(p[0], p[2]) for p in P], 0.0, [(0, 1, .12)] * 2 + [(0, 1, .8)] * 2)
        yk(o, (0, y0 + .1, .566), (en + .05, .24, .024), "d2cfca", "hali", .01); yastik(o, .02 if tohum % 2 else -.03, .27, .585, .62, .42, .15, "f6f5f2", "hali", 3 if tohum % 2 else -4)
        if havlu: yk(o, (en * .12, boy - .42, .588), (.3, .52, .03), havlu, "hali", .012); yk(o, (en * .12, boy - .42, .614), (.29, .5, .024), havlu, "hali", .011)
        if daginik: yastik(o, -.25, boy - .75, .61, .36, .36, .13, CAM_GOBEGI, "hali", 25)
        o.otur.append((o.y[-1].copy(), (0, boy * .62, .55), (en, boy * .5, .3), 90))


def komodin(o, x, en=.45, der=.42, h=.5, lamba=True):
    yk(o, (x, der / 2, h / 2 + .03), (en, der, h - .06), MESE, "ahsap", .008, kati=True); [kapak(o, x - en / 2 + .02, x + en / 2 - .02, .08 + .2 * i, .27 + .2 * i, der, BEYAZ, k=("yatay", x, .23 + .2 * i, .12)) for i in range(2)]; yk(o, (x, der / 2, .03), (en - .06, der - .06, .06), "8d7c66", r=0, yuz="xXyY")
    if lamba: torna(o, x, der * .45, [(.0, h + .012), (.06, h + .01), (.055, h + .02), (.012, h + .03), (.01, h + .2)], "d5d2cb", "duz", 10); torna(o, x, der * .45, [(.1, h + .17), (.07, h + .34)], (1, .9, .74), "isik", 12, .9); o.lamba(x, der * .45, h + .25, 3, (1, .85, .6), .08)


def berjer(o, x, y, don=0, renk="584e42", ayak="5a3a26"):
    """Kolsuz tekli koltuk; yüzü yerel +x."""
    with o.yer(x, y, 0, don):
        yumusak(o, (.02, 0, .34), (.62, .6, .2), renk, r=.06, kabar=.025, n=2, yuz="xXyYZz"); o.y.append(o.y[-1] @ Matrix.Translation((-.27, 0, .62)) @ Matrix.Rotation(math.radians(-12), 4, "Y")); yumusak(o, (0, 0, 0), (.16, .6, .56), renk, r=.06, kabar=.02, n=2, yuz="xXyYZz"); o.y.pop()
        [o.silindir(a * .24, b * .22, 0, .25, .014, ayak, "ahsap", 6, .022) for a in (-1, 1) for b in (-1, 1)]; o.otur.append((o.y[-1].copy(), (.02, 0, .46), (.55, .55, .3), 0)); o.kati.append((o.y[-1].copy(), (0, 0, .4), (.62, .58, .8)))


def kabuk_sandalye(o, x, y, don=0, renk="2a2b2f"):
    """Siyah kabuk oturaklı, krom beş ayaklı, tekerlekli çalışma sandalyesi. Yüzü yerel +x. Çarpışması yok."""
    with o.yer(x, y, 0, don):
        prof = [(.23, .455), (.16, .475), (.02, .462), (-.13, .455), (-.2, .50), (-.235, .60), (-.265, .74), (-.29, .88)]; gen = [.19, .215, .225, .225, .215, .215, .2, .15]; m = 5
        def nok(i, j): (px, pz), g = prof[i], gen[i]; u = -1 + 2 * j / m; k = .035 * u * u; return Vector((px + (k if i > 3 else 0), u * g, pz + (k if i <= 3 else k * .3)))
        G = [[nok(i, j) for j in range(m + 1)] for i in range(len(prof))]
        def nor(i, j, s): a = G[min(i + 1, len(prof) - 1)][j] - G[max(i - 1, 0)][j]; b = G[i][min(j + 1, m)] - G[i][max(j - 1, 0)]; return tuple(b.cross(a).normalized() * s)
        for s in (1, -1):
            for i in range(len(prof) - 1):
                for j in range(m): q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)); q = q[::-1] if s > 0 else q; o.yuz([tuple(G[a][b] - Vector(nor(a, b, 1)) * (.012 if s < 0 else 0)) for a, b in q], renk, "duz", [(b * .1, a * .1) for a, b in q], 0.0, [nor(a, b, s) for a, b in q])
        o.boru((0, 0, .09), (0, 0, .45), .022, KROM, "metal", 8); o.boru((0, 0, .09), (0, 0, .24), .032, KROM, "metal", 8)
        for i in range(5): a = math.tau * i / 5 + .3; c, t = math.cos(a), math.sin(a); o.boru((0, 0, .13), (.28 * c, .28 * t, .075), .017, KROM, "metal", 5); o.boru((.28 * c - .018 * t, .28 * t + .018 * c, .028), (.28 * c + .018 * t, .28 * t - .018 * c, .028), .028, SIYAH, n=7)
        o.otur.append((o.y[-1].copy(), (0, 0, .5), (.5, .5, .5), 0))


def sandalye(o, x, y, don=0, renk=ANTRASIT, ayak=KROM, minder=None):
    """Mutfak ve etüt sandalyesi: bükük oturak ve sırt, ince metal ayak. Yüzü yerel +x."""
    with o.yer(x, y, 0, don):
        yk(o, (0, 0, .455), (.42, .42, .03), renk, r=.014); [o.boru((a * .18, b * .18, .44), (a * .21, b * .2, 0), .011, ayak, "metal", 5) for a in (-1, 1) for b in (-1, 1)]; [o.boru((-.18, b * .18, .44), (-.24, b * .17, .82), .011, ayak, "metal", 5) for b in (-1, 1)]
        for i in range(4): b0, b1 = -.2 + .1 * i, -.1 + .1 * i; f = lambda b: -.235 - .03 * (1 - (b / .2) ** 2); P = [(f(b0) + .012, b0, .62), (f(b1) + .012, b1, .62), (f(b1) - .008, b1, .88), (f(b0) - .008, b0, .88)]; N = [(1, -b * 1.4, .1) for b in (b0, b1, b1, b0)]; o.yuz(P, renk, "duz", None, 0.0, N); o.yuz([(p[0] - .016, p[1], p[2]) for p in P][::-1], renk, "duz", None, 0.0, [(-1, 0, 0)] * 4)
        if minder: yumusak(o, (.01, 0, .49), (.38, .38, .05), minder, r=.02, kabar=.012, n=1)
        o.otur.append((o.y[-1].copy(), (0, 0, .5), (.45, .45, .3), 0))


def koltuk(o, x, y, en, don=0, renk="3a2a22", desen="duz", kisi=2, ayak="4a3222", h=.78, der=.82, kol=.12, kati=True):
    """Deri kanepe: ayrı minderler, dolgun sırt, ince ahşap ayak. Yüzü yerel +x."""
    with o.yer(x, y, 0, don):
        yk(o, (0, 0, .24), (der, en, .14), renk, desen, .02, "xXyYZ"); w = (en - 2 * kol) / kisi
        for i in range(kisi): c = -en / 2 + kol + w * (i + .5); yumusak(o, (.06, c, .38), (der - .16, w - .012, .17), renk, desen, .045, .02, yuz="XyYZ"); o.y.append(o.y[-1] @ Matrix.Translation((-der / 2 + .17, c, .60)) @ Matrix.Rotation(math.radians(-10), 4, "Y")); yumusak(o, (0, 0, 0), (.17, w - .012, .40), renk, desen, .05, .018, yuz="XyYZ"); o.y.pop()
        yk(o, (-der / 2 + .05, 0, h / 2 + .1), (.1, en, h - .2), renk, desen, .025, "xXyYZ")
        if kol: [yk(o, (0, s * (en / 2 - kol / 2), .43), (der, kol, .32), renk, desen, .03) for s in (-1, 1)]
        [o.silindir(a * (der / 2 - .07), s * (en / 2 - .08), 0, .18, .013, ayak, "ahsap", 6, .022) for a in (-1, 1) for s in (-1, 1)]
        if kati: o.kati.append((o.y[-1].copy(), (0, 0, .3), (der, en, .6))); o.kati.append((o.y[-1].copy(), (-der / 2 + .1, 0, .4), (.2, en, .8)))
        [o.otur.append((o.y[-1].copy(), (.06, -en / 2 + kol + w * (i + .5), .47), (.6, w, .3), 0)) for i in range(kisi)]


def kapitone(o, c, b, nx, ny, renk, desen="hali", kabar=.034, r=.02, yuz_ek=None):
    """Kare kare dikişli dolgun üst (koltuk oturağı, yatak başı). Üst yüz +z; nx x ny kare, her kare kabarık."""
    x0, y0, z = c[0] - b[0] / 2, c[1] - b[1] / 2, c[2] + b[2] / 2; dx, dy = b[0] / nx, b[1] / ny; yk(o, c, b, renk, desen, r, "xXyY"); m = 3
    for i in range(nx):
        for j in range(ny):
            g = lambda u, v: Vector((x0 + dx * (i + u / m), y0 + dy * (j + v / m), z + kabar * (min(1, 16 * (u / m) * (1 - u / m) * (v / m) * (1 - v / m)) ** .5) - .004))
            for u in range(m):
                for v in range(m):
                    q = ((u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)); o.yuz([tuple(g(*t)) for t in q], renk, desen, [((i + t[0] / m) * dx, (j + t[1] / m) * dy) for t in q], 0.0, [((2 * t[0] / m - 1) * .8, (2 * t[1] / m - 1) * .8, 1) for t in q])


# ---------------------------------------------------------------- masa üstü ve küçük eşya
def dizustu(o, x, y, z, don=0, acik=True):
    with o.yer(x, y, z, don): yk(o, (0, 0, .009), (.34, .24, .018), "2d2f34", r=.004); o.duzlem((-.15, -.09, .0185), (.3, 0, 0), (0, .11, 0), "17181b", gen=1); acik and (o.y.append(o.y[-1] @ Matrix.Translation((0, .12, .016)) @ Matrix.Rotation(math.radians(-14), 4, "X")), yk(o, (0, .004, .11), (.34, .008, .22), "2d2f34", r=.003), o.duzlem((-.158, -.001, .012), (.316, 0, 0), (0, 0, .196), "2b4a74", "ekran", 1, .55), o.y.pop())
def kitaplar(o, x, y, z, n, r, don=0, yat=False):
    """Sırtı -y'ye bakan kitap dizisi (yat: üst üste)."""
    C = ("b5352c", "26424f", "e0a83c", "6d3f58", "f1efe9", "2f5d50", "c98a5a", "38404c")
    with o.yer(x, y, z, don):
        t = 0.0
        for i in range(n):
            k = r.uniform(.018, .04); h = r.uniform(.19, .26); d = r.uniform(.13, .17); c = r.choice(C)
            if yat: yk(o, (r.uniform(-.01, .01), 0, t + k / 2), (h, d, k), c, r=.003, yuz="xXyYZ"); t += k
            else: yk(o, (t + k / 2, 0, h / 2), (k, d, h), c, r=.004, yuz="xXyYZ"); t += k + .002
def kupa(o, x, y, z, renk="f1efe9"): torna(o, x, y, [(.0, z + .002), (.034, z + .002), (.038, z + .02), (.038, z + .09), (.033, z + .09), (.031, z + .02), (0, z + .02)], renk, n=10); o.yol([(x + .036, y, z + .075), (x + .062, y, z + .065), (x + .062, y, z + .035), (x + .036, y, z + .025)], .006, renk, n=5)
def sise(o, x, y, z, renk="9fc6d8", h=.24): torna(o, x, y, [(0, z), (.032, z + .004), (.034, z + h * .62), (.013, z + h * .82), (.013, z + h * .92)], renk, "cam", 9); torna(o, x, y, [(.016, z + h * .9), (.016, z + h), (0, z + h)], "2f6fb0", n=8)
def masalamba(o, x, y, z, don=0, renk="2d2f34"):
    with o.yer(x, y, z, don): torna(o, 0, 0, [(0, .016), (.075, .014), (.075, 0)][::-1], renk, n=14); o.yol([(0, 0, .015), (-.05, 0, .24), (.12, 0, .4)], .008, renk, "metal", 6); torna(o, .15, 0, [(.05, .34), (.02, .41), (0, .415)], renk, n=12); o.silindir(.15, 0, .342, .346, .044, (1, .93, .78), "isik", 12, alt=True, ust=False, isik=.9)
def klavye(o, x, y, z, don=0):
    with o.yer(x, y, z, don): yk(o, (0, 0, .01), (.42, .14, .02), "232428", r=.006); [o.duzlem((-.2, -.055 + .028 * i, .0205), (.4, 0, 0), (0, .022, 0), "3a3c42", gen=1) for i in range(4)]
def monitor(o, x, y, z, en=.54, don=0, isik=.55, renk="2b4a74"):
    with o.yer(x, y, z, don): b = en * .58; yk(o, (0, 0, .14 + b / 2), (en, .028, b), "17181b", r=.008); o.duzlem((-en / 2 + .012, -.0148, .152), (en - .024, 0, 0), (0, 0, b - .024), renk, "ekran", 1, isik); o.boru((0, .01, .02), (0, .01, .16), .016, "2d2f34", n=6); yk(o, (0, .01, .008), (.2, .15, .016), "2d2f34", r=.006)
def canta(o, x, y, don=0, renk="26424f"):
    with o.yer(x, y, 0, don): yumusak(o, (0, 0, .22), (.3, .18, .42), renk, r=.08, kabar=.02, yuz="xXyYZ"); yumusak(o, (0, -.1, .15), (.22, .07, .22), renk, r=.03, kabar=.015, yuz="xXyZ"); o.yol([(-.04, .02, .43), (-.03, .02, .48), (.03, .02, .48), (.04, .02, .43)], .008, SIYAH, n=5)
def terlik(o, x, y, don=0, renk="3a3c42"):
    with o.yer(x, y, 0, don): [(yk(o, (s * .06, 0, .012), (.09, .25, .024), "e9e4da", r=.01), yumusak(o, (s * .06, .06, .035), (.095, .11, .05), renk, r=.024, kabar=.008, n=1)) for s in (-1, 1)]
def cop(o, x, y, renk="3a3c42", r=.12, h=.3): torna(o, x, y, [(r * .8, 0), (r, h), (r * .93, h), (r * .78, .03), (0, .03)], renk, n=14)
def cerceve(o, x, z, en, boy, don=0, renk=SIYAH, tip=None):
    """Duvar resmi, Y = 0 duvarında."""
    with o.yer(x, 0, z, 90): o.cerceve(0, 0, 0, en, boy, 0, renk, tip=tip)


def televizyon(o, x, z, en=.96, acik=False, y=.06):
    """Duvar askılı televizyon: ince çerçeve, altta gümüş çıta. Kapalıyken koyu cam."""
    b = en * .57; o.kutu((x, y * .5, z), (.2, y, .2), "2d2f34", yuz="xXzZ"); yk(o, (x, y + .015, z), (en, .045, b), "121214", r=.008); yk(o, (x, y + .035, z - b / 2 + .012), (en, .014, .024), "b9bcc0", "metal", .004)
    duz(o, (x + en / 2 - .014, y + .039, z - b / 2 + .03), (-en + .028, 0, 0), (0, 0, b - .044), "24405e" if acik else "0d0f12", "ekran" if acik else "cam", 2, isik=.8 if acik else 0); acik and o.lamba(x, y + .25, z, 5, (.6, .75, 1), en * .5, "AREA", (0, 1, 0), en)


def buzdolabi(o, x, y=.02, h=1.62, en=.56, der=.56, renk="f4f4f2"):
    yk(o, (x, y + der / 2, h / 2 + .03), (en, der, h - .06), renk, r=.018); z = h * .70
    for a, b in ((.06, z - .004), (z + .004, h - .005)): yk(o, (x, y + der + .025, (a + b) / 2), (en, .05, b - a), renk, r=.014); yk(o, (x - en / 2 + .035, y + der + .054, (b - .09) if b < z + .01 else a + .09), (.02, .014, .13), "d3d5d6", r=.005)
    yk(o, (x + en / 2 - .08, y + der + .051, h - .07), (.07, .004, .02), "2563b8", r=.001, yuz="Y"); o.kati.append((o.y[-1].copy(), (x, y + der / 2, h / 2), (en, der + .05, h)))


def kapi_levha(o, x, z, metin, en=.24, h=.13, boy=.05):
    yk(o, (x, .008, z), (en, .016, h), "5a3a26", "ahsap", .004, "xXYzZ"); yazi(o, metin, x, .0165, z, boy, "f6f1e6", don=90)


# ---------------------------------------------------------------- tabela, spot, çıkış levhası (bina_kit'tekilerin az üçgenli hali)
def yazi(o, metin, x, y, z, boy, renk, isik=0.0, don=0, kalin=None):
    """Düz, tek yüzlü yazı (kalınlık verilmez: küçük levhada görünmüyor, üçgeni dörtte bire iniyor)."""
    o.yazi(metin, x, y, z, boy, renk, isik, 0.0, don, coz=2)
def spot(o, x, y, z, guc=14, renk=(1, .93, .82), r=.06):
    """Tavana gömme spot: beyaz halka ve ışıklı camı."""
    n = 10; C = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n + 1)]
    for a, b in zip(C, C[1:]): o.yuz([(x + a[0] * r, y + a[1] * r, z - .008), (x + b[0] * r, y + b[1] * r, z - .008), (x + b[0] * (r + .022), y + b[1] * (r + .022), z - .003), (x + a[0] * (r + .022), y + a[1] * (r + .022), z - .003)][::1], "ecebe8", "duz", None, 0.0, [(0, 0, -1)] * 4); o.yuz([(x, y, z - .007), (x + b[0] * r, y + b[1] * r, z - .007), (x + a[0] * r, y + a[1] * r, z - .007)], renk, "isik", None, 2.0)
    o.lamba(x, y, z - .06, guc, renk, .1, "SPOT", aci=105)
def cikis(o, x, y, z, don=0):
    """Yeşil acil çıkış levhası; iki yüzlü, tavandan sarkar."""
    with o.yer(x, y, z, don): yk(o, (0, 0, 0), (.035, .42, .16), "0f8a4a", r=.004); [yazi(o, "ÇIKIŞ", a * .0185, 0, 0, .08, (1, 1, 1), 1.1, 0 if a > 0 else 180) for a in (-1, 1)]; [o.kutu((0, b, .19), (.008, .008, .22), "8e9299", yuz="xXyY", gen=9) for b in (-.15, .15)]
