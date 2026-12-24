"""KAMPÜS KİTİ: gerçek bir binayı fotoğrafına bakarak hızlıca modellemek için.

Koordinat: x doğu, y kuzey, z yukarı, metre. Köken 35.14518 K, 33.90908 D (osm/binalar_yerel.json ile aynı).

    from kampus_kit import *

    @bina("CMPE")
    def cmpe():
        with yerel(-55, 100, 22):                       # yerel eksen: köken ve dönüş (derece, doğudan saat yönünün tersine)
            kutle(dik(-40, -20, 40, 20), kat=3, kat_h=3.6, cephe=cephe("ikili", ara=3), kenar={0: None})
            sacak(dik(-3, 20, 3, 24), z=3, kal=.3)
            yazi("DEPARTMENT OF COMPUTER ENGINEERING", 0, 20.05, 5, .5, "Siyah", yon=90)

kutle          : cepheli gövde. Kenar numarası i, plandaki i. noktadan (i+1). noktaya giden duvardır (noktalar saat yönünün TERSİNE).
Başka bir kütlenin içinde kalan pencereler kendiliğinden atlanır, o yüzden kütleleri üst üste bindirmekten çekinme.
yon / don      : derece, yerel eksende doğudan (x) saat yönünün tersine. Bir pencerenin veya yazının yon'u baktığı yöndür (kuzey = 90).
renk           : kampus_renk.RENK içindeki ad veya DOSEME içindeki malzeme adı.
"""
import bpy, math, os, sys, json, random
import numpy as np
from contextlib import contextmanager
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kampus_renk import RENK, SUTUN, PENCERE, DOSEME, CERCEVE

BINALAR = {}
_ren = list(RENK)


def bina(ad):
    def sar(f): BINALAR[ad] = f; return f
    return sar


# ---------------------------------------------------------------- yerel eksen
_eks = [(0.0, 0.0, 0.0, 0.0)]  # x, y, açı, z


@contextmanager
def yerel(x=0, y=0, don=0, z=0):
    """İçindeki her şey bu noktaya taşınır ve don derece döner. İç içe kullanılabilir."""
    X, Y = _g((x, y)); _eks.append((X, Y, _eks[-1][2] + don, _eks[-1][3] + z))
    try: yield
    finally: _eks.pop()


def _g(p):
    x, y, a, _ = _eks[-1]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return (x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c)


def _z(z): return z + _eks[-1][3]
def _yon(a): a = math.radians(a + _eks[-1][2]); return (math.cos(a), math.sin(a))


def yerele(noktalar):
    """Kampüs koordinatındaki noktaları (örneğin osm()) o anki yerel eksene çevirir."""
    x, y, a, _ = _eks[-1]; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [((p[0] - x) * c + (p[1] - y) * s, -(p[0] - x) * s + (p[1] - y) * c) for p in noktalar]


# ---------------------------------------------------------------- plan yardımcıları
def dik(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]  # kenarlar: 0 güney, 1 doğu, 2 kuzey, 3 batı
def yay(cx, cy, r, a0, a1, n=12): return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def cokgen(cx, cy, r, n, don=0): return [(cx + r * math.cos(math.radians(don + 360 * i / n)), cy + r * math.sin(math.radians(don + 360 * i / n))) for i in range(n)]
def _alan(p): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2
def _ccw(p): p = [tuple(q) for q in p]; p = p[:-1] if p[0] == p[-1] else p; return p if _alan(p) > 0 else p[::-1]


def _icinde(x, y, p):
    r = False
    for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: r = not r
    return r


def genislet(p, d):
    """Planı d metre dışa (eksi: içe) öteler."""
    p = _ccw(p); out = []
    for a, b, c in zip(p[-1:] + p[:-1], p, p[1:] + p[:1]):
        u = np.subtract(b, a); v = np.subtract(c, b); u = u / (np.linalg.norm(u) or 1); v = v / (np.linalg.norm(v) or 1); n1 = np.array([u[1], -u[0]]); n2 = np.array([v[1], -v[0]]); m = n1 + n2; k = m @ n1
        out.append(tuple(np.array(b) + m * (d / k if k > .25 else d / .25)))
    return out


# ---------------------------------------------------------------- mesh toplama
class _M:
    def __init__(s): s.v, s.f, s.m, s.uv, s.k = [], [], [], [], []
    def yuz(s, pts, mat, uv, k=None):
        """k: yüzün köşe rengi. Camda (en / 16, boy / 16, oda numarası, 0 düz / 0.5 perdesiz camekan / 1 aynalı): KampusCam.shader arkadaki odayı bundan kurar."""
        n = len(s.v); s.v += [tuple(map(float, p)) for p in pts]; s.f.append(tuple(range(n, n + len(pts)))); s.m.append(mat); s.uv.append(uv); s.k.append(k)


_S = {}
SONRA = {}
SAKSI = {}  # bina -> [(plan, toprak kotu)]: kampus_zemin.py içlerine bitki diker


def _yeni():
    _S.clear(); _S.update(L0=_M(), L1=_M(), C=_M(), kutle=[], plan=[], kapi=[], saksi=[])


def _renk_uv(renk, s, t):
    i = _ren.index(renk); c, r = i % SUTUN, i // SUTUN; k = .1; s = k + (1 - 2 * k) * min(max(s, 0), 1); t = k + (1 - 2 * k) * min(max(t, 0), 1); return ((c + s) / SUTUN, 1 - (r + 1 - t) / SUTUN)


def _dortgen(M, renk, P, st=None, m=None):
    """P: dışarıdan bakınca saat yönünün tersine 4 (veya 3) nokta. st: 0..1 palet koordinatı, m: metre koordinatı."""
    if renk in DOSEME: M.yuz(P, renk, m or [(0, 0)] * len(P))
    else: M.yuz(P, "Duvar", [_renk_uv(renk, *q) for q in (st or [(.5, .5)] * len(P))])


def _kapak(M, renk, plan, z, ic=(), ters=False):
    ph = [[Vector((*p, 0)) for p in plan]] + [[Vector((*p, 0)) for p in h] for h in ic]; duz = [q for h in ph for q in h]
    for t in tessellate_polygon(ph):
        P = [duz[i] for i in t]; a = (P[1] - P[0]).cross(P[2] - P[0]).z
        if abs(a) < 1e-9: continue
        if (a < 0) != ters: P = P[::-1]
        _dortgen(M, renk, [(p.x, p.y, z) for p in P], [(.5, .95 if not ters else .5)] * 3, [(p.x, p.y) for p in P])


def _pencere(M, tip, P, ayna=False, ku=(0, 1), kv=(0, 1)):
    """ku, kv: dokunun yalnızca bir parçası kullanılacaksa (soldan ve alttan 0..1)."""
    aynali = tip == "petrol"; tip = "koyu" if aynali else tip   # petrol: içi görünmeyen, göğü yansıtan renkli cam giydirme
    i = PENCERE.index(tip); c, r = i % 4, i // 4; k = .004; u, v = (lambda t: c / 4 + k + (.25 - 2 * k) * t), (lambda t: 1 - (r + 1) / 4 + k + (.25 - 2 * k) * t); u0, u1, v0, v1 = u(ku[0]), u(ku[1]), v(kv[0]), v(kv[1])
    if ayna: u0, u1 = u1, u0
    en, boy = math.dist(P[0][:2], P[1][:2]), P[3][2] - P[0][2]; butun = tip in ("camduvar", "koyu", "vitrin", "serit", "camkapi")   # yan yana dizilen camekan: perdesiz, hepsi aynı oda
    t = (round(math.degrees(math.atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]))) * 3.7, 0, 0) if butun else P[0]; oda = abs(math.sin(t[0] * 12.9 + t[1] * 78.2 + t[2] * 37.7) * 437.5) % 1
    M.yuz(P, "Pencere", [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], (min(en / 16 / (ku[1] - ku[0]), 1), min(boy / 16 / (kv[1] - kv[0]), 1), oda, .25 if aynali else .5 if butun else float(ayna)))
    if M is _S["L0"]:
        if P[0][2] < .5: _S["kapi"].append((np.array(P[0][:2]), np.array(P[1][:2])))
        if tip in CERCEVE: _cerceve3b(M, tip, P, en, boy, ku, kv)


def _cerceve3b(M, tip, P, w, h, ku=(0, 1), kv=(0, 1), der=.05):
    """Camın önüne gerçek çerçeve: dokudaki çizgilerin tam üstüne oturan çıtalar."""
    if w < .25 or h < .25: return
    xs, ys, kal, renk = CERCEVE[tip]; xs = [0] + [t for t in ((x - ku[0]) / (ku[1] - ku[0]) for x in xs) if .02 < t < .98] + [1]; ys = [0] + [t for t in (1 - (1 - y - kv[0]) / (kv[1] - kv[0]) for y in ys) if .02 < t < .98] + [1]; A = np.array(P[0][:2]); z0 = P[0][2]; d = (np.array(P[1][:2]) - A) / w; n = np.array([d[1], -d[0]]); kx, kz = kal / 1024 * w / (ku[1] - ku[0]), kal / 1024 * h / (kv[1] - kv[0]); kx, kz = min(kx, .11), min(kz, .11)
    q = lambda x, y, o: (*(A + d * x + n * o), z0 + y); on, yan, alt = [(.4, .93)] * 4, [(.4, .5)] * 4, [(.4, .2)] * 4
    def cita(x0, x1, y0, y1, o, sol, sag, ust, dip):
        _dortgen(M, renk, [q(x0, y0, o), q(x1, y0, o), q(x1, y1, o), q(x0, y1, o)], on)
        if sol: _dortgen(M, renk, [q(x0, y0, 0), q(x0, y0, o), q(x0, y1, o), q(x0, y1, 0)], yan)
        if sag: _dortgen(M, renk, [q(x1, y0, o), q(x1, y0, 0), q(x1, y1, 0), q(x1, y1, o)], yan)
        if ust: _dortgen(M, renk, [q(x0, y1, o), q(x1, y1, o), q(x1, y1, 0), q(x0, y1, 0)], on)
        if dip: _dortgen(M, renk, [q(x0, y0, 0), q(x1, y0, 0), q(x1, y0, o), q(x0, y0, o)], alt)
    for i, x in enumerate(xs):
        if i == 0: cita(0, kx, 0, h, der, 0, 1, 0, 0)
        elif i == len(xs) - 1: cita(w - kx, w, 0, h, der, 1, 0, 0, 0)
        else: cita(x * w - kx / 2, x * w + kx / 2, kz, h - kz, der * .8, 1, 1, 0, 0)
    for i, y in enumerate(ys):
        if i == 0: cita(kx, w - kx, h - kz, h, der, 0, 0, 0, 1)
        elif i == len(ys) - 1: cita(kx, w - kx, 0, kz, der, 0, 0, 1, 0)
        else: cita(kx, w - kx, h * (1 - y) - kz / 2, h * (1 - y) + kz / 2, der * .8, 0, 0, 1, 1)
    if tip == "parmaklik":
        for i in range(max(2, round(w / .16))): x = (i + .5) * w / max(2, round(w / .16)); cita(x - .009, x + .009, 0, h, .13, 1, 1, 0, 0)
        for y in (.12, .5, .88): cita(0, w, y * h - .01, y * h + .01, .135, 0, 0, 1, 1)
    if tip == "camkapi":
        for x in (.5 - .055, .5 + .055): cita(x * w - .015, x * w + .015, h * .3, h * .52, .1, 1, 1, 1, 1)


# ---------------------------------------------------------------- cephe
def cephe(p="ikili", ara=3.2, en=1.7, boy=1.6, den=.95, bos=.5, gir=.16, nervur=None, sove=None, balkon=None, denizlik=True, perde=.35, say=None):
    """Pencere düzeni.
    p: pencere tipi (kampus_renk.PENCERE) veya sırayla dönen liste. ara: pencere eksenleri arası, en/boy: pencere ölçüsü, den: denizlik yüksekliği (kat tabanından).
    bos: duvar uçlarında boş bırakılan pay. gir: pencerenin duvara gömülmesi. perde: ikili pencerelerin perdeli olma oranı. say: pencere sayısını elle ver.
    nervur=(en, çıkıntı, renk): pencere aralarında tüm boyda dikey çıkıntı. sove=(en, çıkıntı, renk): pencere çevresinde pervaz.
    balkon=(derinlik, en, renk): her pencerenin önünde balkon (döşeme + korkuluk).
    """
    return dict(p=p, ara=ara, en=en, boy=boy, den=den, bos=bos, gir=gir, nervur=nervur, sove=sove, balkon=balkon, denizlik=denizlik, perde=perde, say=say)


STANDART = cephe()


def kutle(plan, kat=1, kat_h=3.5, taban=0.0, duvar="Beyaz", cephe=STANDART, zemin="ayni", kenar=None, ic=(), parapet=.7, bant=None, cati="DuzCati", tavan=False, zemin_h=None, zemin_duvar=None, silme=None, kati=True, esya=True):
    """Cepheli gövde. Döndürdüğü değer: en üst kotu (parapet hariç).
    plan: noktalar (yerel eksende). ic: avlu delikleri. kat, kat_h, zemin_h: kat sayısı ve yükseklikleri (zemin_h farklıysa).
    cephe: tüm duvarların pencere düzeni, None = penceresiz. zemin: zemin kat farklıysa onun düzeni (None = penceresiz).
    kenar={i: düzen | None | [kat kat düzen] | "acik" | dict(delik={kat: (s0, s1, yükseklik)})}: tek tek duvar ayarı ("acik": içi gezilen yapıda duvarsız kenar). Avlu duvarları plan kenarlarından sonra numaralanır.
    bant=(renk, yükseklik, çıkıntı): çatı hizasında renkli şerit. silme=(renk, yükseklik, çıkıntı): kat aralarında yatay şerit.
    cati: üst yüzey malzemesi veya None (üstüne besik/kirma koyacaksan). esya: düz çatıya klima, su deposu, güneş enerjisi serpiştir.
    tavan=True: alt yüz de kapanır (havada duran kütle, kolonlu zemin için)."""
    P = _ccw([_g(p) for p in plan]); IC = [_ccw([_g(p) for p in h])[::-1] for h in ic]; z0 = _z(taban); zh = zemin_h or kat_h; H = zh + (kat - 1) * kat_h; ust = z0 + H
    if _alan([_g(p) for p in plan]) < 0 and kenar: raise ValueError("kenar numarası kullanıyorsan plan noktalarını saat yönünün tersine ver")
    _S["kutle"].append(dict(P=P, IC=IC, z0=z0, z1=ust, H=H, kat=kat, kat_h=kat_h, zh=zh, duvar=duvar, zd=zemin_duvar or duvar, cephe=cephe, zemin=cephe if zemin == "ayni" else zemin, kenar=kenar or {}, par=parapet, bant=bant, cati=cati, tavan=tavan, silme=silme, esya=esya, kati=kati))
    _S["plan"].append((P, IC, z0, ust + parapet)); return taban + H


def _duvar(M, renk, A, B, z0, z1, s0, s1, K, n=None, off=0.0):
    """A-B hattında s0..s1 (metre) arası duvar parçası."""
    if s1 - s0 < 1e-3 or z1 - z0 < 1e-3: return
    d = (B - A) / K["L"]; o = (n if n is not None else 0) * off if off else 0; a = A + d * s0 + o; b = A + d * s1 + o; k = min(1, K["L"] / 24); t = lambda z: (z - K["z0"]) / max(K["H"], .1) * min(1, K["H"] / 12)
    _dortgen(M, renk, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(s0 / K["L"] * k, t(z0)), (s1 / K["L"] * k, t(z0)), (s1 / K["L"] * k, t(z1)), (s0 / K["L"] * k, t(z1))], [(s0, z0), (s1, z0), (s1, z1), (s0, z1)])


def _prizma(M, a, b, z0, z1, der, renk, n):
    """a-b hattından n yönüne der kadar çıkan kutu (arka yüz yok)."""
    a, b = np.array(a), np.array(b); c, d = b + n * der, a + n * der; L = np.linalg.norm(b - a); q = lambda p, r, l: _dortgen(M, renk, [(*p, z0), (*r, z0), (*r, z1), (*p, z1)], [(.3, .55), (.5, .55), (.5, .75), (.3, .75)], [(0, z0), (l, z0), (l, z1), (0, z1)])
    q(d, c, L); q(a, d, der); q(c, b, der); up = [(.4, .95)] * 4; _dortgen(M, renk, [(*d, z1), (*c, z1), (*b, z1), (*a, z1)], up, [(0, 0), (L, 0), (L, der), (0, der)]); _dortgen(M, renk, [(*a, z0), (*b, z0), (*c, z0), (*d, z0)], [(.4, .3)] * 4, [(0, 0), (L, 0), (L, der), (0, der)])


def _uret_kutle(k, hepsi, rnd):
    L0, L1, C = _S["L0"], _S["L1"], _S["C"]; oteki = [o for o in hepsi if o is not k]; no = 0; kr = random.Random(int(abs(k["P"][0][0] * 7 + k["P"][0][1] * 13)))
    gizli = lambda p, z: any(o["z0"] - .01 <= z <= o["z1"] + .01 and _icinde(p[0], p[1], o["P"]) and not any(_icinde(p[0], p[1], h) for h in o["IC"]) for o in oteki)
    for halka in [k["P"]] + k["IC"]:
        for i, (a, b) in enumerate(zip(halka, halka[1:] + halka[:1])):
            A, B = np.array(a, float), np.array(b, float); L = float(np.linalg.norm(B - A)); e = no; no += 1
            if L < .05: continue
            d = (B - A) / L; n = np.array([d[1], -d[0]]); K = dict(L=L, z0=k["z0"], H=k["H"]); ozel = k["kenar"].get(e, "yok"); ust = k["z1"] + k["par"]
            if ozel == "acik":   # içi gezilen yapıda iki kütlenin birleştiği ya da kapı olan kenar: yakında duvar da çarpışma da yok
                _duvar(L1, k["zd"], A, B, k["z0"], k["z1"], 0, L, K); continue
            delik = ozel.get("delik") if isinstance(ozel, dict) else None
            if delik:   # {kat: (s0, s1, yükseklik)}: o katta kapı boşluğu, gerisi sağır duvar
                for kt in range(k["kat"]):
                    a0 = k["z0"] + (k["zh"] + (kt - 1) * k["kat_h"] if kt else 0); a1 = a0 + (k["kat_h"] if kt else k["zh"]) + (k["par"] if kt == k["kat"] - 1 else 0); s0, s1, yk = delik.get(kt, (L, L, 0))
                    for x0, x1, y0, y1 in ((0, s0, a0, a1), (s1, L, a0, a1), (s0, s1, a0 + yk, a1)):
                        _duvar(L0, k["duvar"], A, B, y0, y1, x0, x1, K)
                        if x1 - x0 > .01: C.yuz([(*(A + d * x0), y0), (*(A + d * x1), y0), (*(A + d * x1), y1), (*(A + d * x0), y1)], "c", None)
                _duvar(L1, k["duvar"], A, B, k["z0"], ust, 0, L, K); continue
            if k["kati"]: C.yuz([(*A, k["z0"]), (*B, k["z0"]), (*B, ust), (*A, ust)], "c", None)
            # tümü başka kütlenin içindeyse duvarı hiç çizme
            if all(gizli(A + d * L * t + n * .05, z) for t in (.02, .25, .5, .75, .98) for z in (k["z0"] + .1, k["z1"] - .1)) and not k["par"]: continue
            z = k["z0"]
            for kt in range(k["kat"]):
                h = k["zh"] if kt == 0 else k["kat_h"]; c = k["zemin"] if kt == 0 else k["cephe"]; renk = k["zd"] if kt == 0 else k["duvar"]
                if ozel != "yok": c = ozel[min(kt, len(ozel) - 1)] if isinstance(ozel, list) else ozel
                w = []
                if c:
                    kn = L - 2 * c["bos"]; say = c["say"] or int((kn - c["en"]) / c["ara"] + 1.001 if kn >= c["en"] else 0); bas = L / 2 - (say - 1) * c["ara"] / 2
                    for j in range(say):
                        s = bas + j * c["ara"]; m = A + d * s + n * .25; zz = z + c["den"] + c["boy"] / 2
                        if s - c["en"] / 2 < .04 or s + c["en"] / 2 > L - .04: continue
                        if gizli(m, zz) or gizli(m - d * c["en"] * .5, zz) or gizli(m + d * c["en"] * .5, zz): continue
                        w.append((s, j))
                if not w: _duvar(L0, renk, A, B, z, z + h, 0, L, K)
                else:
                    za, zb = z + c["den"], min(z + c["den"] + c["boy"], z + h - .05); en = c["en"]; g = c["gir"]; _duvar(L0, renk, A, B, z, za, 0, L, K); _duvar(L0, renk, A, B, zb, z + h, 0, L, K); s0 = 0
                    for s, j in w:
                        _duvar(L0, renk, A, B, za, zb, s0, s - en / 2, K); s0 = s + en / 2; p, q = A + d * (s - en / 2), A + d * (s + en / 2); pi, qi = p - n * g, q - n * g; tip = c["p"] if isinstance(c["p"], str) else c["p"][j % len(c["p"])]
                        if tip == "ikili" and rnd.random() < c["perde"]: tip = "ikili_perde"
                        ay = rnd.random() < .5 and tip in ("ikili", "ikili_perde", "dortlu"); _pencere(L0, tip, [(*pi, za), (*qi, za), (*qi, zb), (*pi, zb)], ay); _pencere(L1, tip, [(*(p + n * .05), za), (*(q + n * .05), za), (*(q + n * .05), zb), (*(p + n * .05), zb)], ay)
                        r = [(.2, .4)] * 4; mm = [(0, 0), (g, 0), (g, 1), (0, 1)]; ic = renk if renk not in DOSEME else "BeyazKirli"
                        _dortgen(L0, ic, [(*p, za), (*pi, za), (*pi, zb), (*p, zb)], r, mm); _dortgen(L0, ic, [(*qi, za), (*q, za), (*q, zb), (*qi, zb)], r, mm); _dortgen(L0, ic, [(*p, za), (*q, za), (*qi, za), (*pi, za)], [(.2, .8)] * 4, mm); _dortgen(L0, ic, [(*pi, zb), (*qi, zb), (*q, zb), (*p, zb)], [(.2, .2)] * 4, mm)
                        if c["denizlik"] and c["den"] > .3: _prizma(L0, p - d * .06, q + d * .06, za - .07, za, .07, "BeyazKirli", n)
                        if kt and .75 < c["den"] < 1.4 and not c["balkon"] and c["boy"] < 2.4 and kr.random() < .13 and abs(z + c["den"] - .5) > .3 and not gizli(A + d * s + n * .5, za - .5):
                            _eks.append((0., 0., 0., 0.)); klima(*(A + d * (s + kr.choice((-.3, .3)) * min(1, en / 1.6))), za - .47, math.degrees(math.atan2(n[1], n[0]))); _eks.pop()
                        if c["sove"]:
                            se, sc, sr = c["sove"]
                            for x0, x1, y0, y1 in ((s - en / 2 - se, s + en / 2 + se, zb, zb + se), (s - en / 2 - se, s + en / 2 + se, za - se, za), (s - en / 2 - se, s - en / 2, za, zb), (s + en / 2, s + en / 2 + se, za, zb)): _prizma(L0, A + d * x0, A + d * x1, y0, y1, sc, sr, n); _duvar(L1, sr, A, B, y0, y1, x0, x1, K, n, .03)
                        if c["balkon"]:
                            bd, be, br = c["balkon"]; x0, x1 = A + d * (s - be / 2), A + d * (s + be / 2); _prizma(L0, x0, x1, z - .12, z + .06, bd, br, n); _prizma(L1, x0, x1, z - .12, z + 1.0, bd, br, n); o = n * (bd - .05)
                            for y in (.35, .7, 1.02): _cubuk(x0 + o, x1 + o, z + y, .02, "GriAcik"); _cubuk(x0, x0 + o, z + y, .02, "GriAcik"); _cubuk(x1 + o, x1, z + y, .02, "GriAcik")
                    _duvar(L0, renk, A, B, za, zb, s0, L, K)
                    if c["nervur"]:
                        ne, nc, nr = c["nervur"]
                        for s in sorted({round(x + t * c["ara"] / 2, 3) for x, _ in w for t in (-1, 1)}):
                            if ne / 2 < s < L - ne / 2 and not gizli(A + d * s + n * .25, z + h / 2): _prizma(L0, A + d * (s - ne / 2), A + d * (s + ne / 2), z, z + h, nc, nr, n); _prizma(L1, A + d * (s - ne / 2), A + d * (s + ne / 2), z, z + h, nc, nr, n)
                z += h
                if k["silme"] and kt < k["kat"] - 1: _prizma(L0, A, B, z - k["silme"][1] / 2, z + k["silme"][1] / 2, k["silme"][2], k["silme"][0], n); _duvar(L1, k["silme"][0], A, B, z - k["silme"][1] / 2, z + k["silme"][1] / 2, 0, L, K, n, .04)
            # uzak görünüm duvarı
            if k["zd"] != k["duvar"]: _duvar(L1, k["zd"], A, B, k["z0"], k["z0"] + k["zh"], 0, L, K); _duvar(L1, k["duvar"], A, B, k["z0"] + k["zh"], ust, 0, L, K)
            else: _duvar(L1, k["duvar"], A, B, k["z0"], ust, 0, L, K)
            if k["par"]: _duvar(L0, k["duvar"], A, B, k["z1"], ust, 0, L, K)
            _duvar_esya(k, A, B, d, n, L, ust, gizli)
    if k["bant"]:
        br, bh, bc = k["bant"]
        for halka in [k["P"]]:
            dis = genislet(halka, bc); zb = k["z1"] + k["par"] + .04
            for a, b, c, d in zip(halka, halka[1:] + halka[:1], dis, dis[1:] + dis[:1]):
                for M in (L0, L1):
                    l = math.dist(a, b); _dortgen(M, br, [(*c, zb - bh), (*d, zb - bh), (*d, zb), (*c, zb)], [(0, .4), (min(l / 24, 1), .4), (min(l / 24, 1), .8), (0, .8)], [(0, 0), (l, 0), (l, bh), (0, bh)]); _dortgen(M, br, [(*c, zb), (*d, zb), (*b, zb), (*a, zb)], [(.5, .95)] * 4)
                    _dortgen(M, br, [(*a, zb - bh), (*b, zb - bh), (*d, zb - bh), (*c, zb - bh)], [(.5, .2)] * 4)
    if k["cati"]:
        for M in (L0, L1): _kapak(M, k["cati"], k["P"], k["z1"], k["IC"])
        if k["kati"]: _kapak(C, "c", k["P"], k["z1"], k["IC"]) if False else _cap_c(k["P"], k["z1"], k["IC"])
        if k["par"]:
            zt = k["z1"] + k["par"]
            for halka, w in [(k["P"], -.22)] + [(h, None) for h in k["IC"]]:
                ich = genislet(halka, w) if w else [tuple(q) for q in genislet(halka[::-1], .22)][::-1]
                for a, b, c, d in zip(halka, halka[1:] + halka[:1], ich, ich[1:] + ich[:1]):
                    for M in (L0, L1): _dortgen(M, k["duvar"] if k["duvar"] not in DOSEME else "BeyazKirli", [(*a, zt), (*b, zt), (*d, zt), (*c, zt)], [(.5, .95)] * 4)
                    _dortgen(L0, k["duvar"] if k["duvar"] not in DOSEME else "BeyazKirli", [(*d, k["z1"]), (*c, k["z1"]), (*c, zt), (*d, zt)], [(.4, .5)] * 4)
        if k["esya"] and k["cati"] == "DuzCati": _cati_esya(k, rnd, gizli)
    if k["tavan"]:
        for M in (L0, L1): _kapak(M, "BeyazKirli", k["P"], k["z0"], k["IC"], True)
        if k["kati"]: _cap_c(k["P"], k["z0"], k["IC"])


def _acik(A, d, n, L, z, gizli, dolu=()):
    """Duvarın z kotunda başka kütleyle ve kapıyla kesilmeyen aralıkları: [(s0, s1)]."""
    f = lambda s: not gizli(A + d * s + n * .12, z) and not any(a < s < b for a, b in dolu); m = max(2, int(L / .5) + 1); t = [L * i / m for i in range(m + 1)]; t[0], t[-1] = .02, L - .02; v = [f(s) for s in t]; r = []; bas = 0.0 if v[0] else None
    for s0, s1, a, b in zip(t, t[1:], v, v[1:]):
        if a == b: continue
        for _ in range(6): o = (s0 + s1) / 2; s0, s1 = (o, s1) if f(o) == a else (s0, o)
        if b: bas = s1
        else: r.append((bas, s0)); bas = None
    if bas is not None: r.append((bas, L))
    return [q for q in r if q[1] - q[0] > .15]


def _duvar_esya(k, A, B, d, n, L, ust, gizli):
    """Çıplak kutu görünümünü kıran parçalar: yerde subasman, tepede harpuşta, köşede yağmur borusu."""
    M = _S["L0"]; H = k["z1"] - k["z0"]; koyu = "BetonKoyu" if k["zd"] in ("Beyaz", "BeyazKirli", "Krem", "Bej", "BejTas", "GriAcik") else "GriKoyu"
    if k["par"] and not k["bant"] and k["duvar"] not in DOSEME and L > .3:
        for a, b in _acik(A, d, n, L, ust - .05, gizli): _prizma(M, A + d * (a - (.06 if a < .05 else 0)), A + d * (b + (.06 if b > L - .05 else 0)), ust - .05, ust + .07, .06, "BeyazKirli" if k["duvar"] == "Beyaz" else k["duvar"], n)
    if abs(k["z0"]) < .05 and H > 2.4 and L > .3:
        dolu = []
        for p, q in _S["kapi"]:
            a, b = sorted(((p - A) @ d, (q - A) @ d))
            if abs((p - A) @ n) < .6 and abs((q - A) @ n) < .6: dolu.append((a - .06, b + .06))
        for a, b in _acik(A, d, n, L, .2, gizli, dolu): _prizma(M, A + d * (a - (.035 if a < .05 else 0)), A + d * (b + (.035 if b > L - .05 else 0)), -.05, .32, .035, koyu, n)
        if H > 5.5 and L > 9 and k["duvar"] not in DOSEME:
            s = .2; c = A + d * s
            if not any(gizli(c + n * .2, z) for z in (.5, H * .35, H * .7, H - .4)) and not any(a < s + .1 and b > s - .1 for a, b in dolu):
                _prizma(M, c - d * .05, c + d * .05, .12, ust - .25, .1, "BeyazKirli", n); _prizma(M, c - d * .11, c + d * .11, ust - .42, ust - .2, .17, "BeyazKirli", n)
                for z in np.arange(1.2, H, 2.4): _prizma(M, c - d * .075, c + d * .075, z, z + .05, .115, "Gri", n)


def _cap_c(plan, z, ic=()):
    ph = [[Vector((*p, 0)) for p in plan]] + [[Vector((*p, 0)) for p in h] for h in ic]; duz = [q for h in ph for q in h]
    for t in tessellate_polygon(ph): _S["C"].yuz([(duz[i].x, duz[i].y, z) for i in t], "c", None)


def _cati_esya(k, rnd, gizli):
    xs, ys = zip(*k["P"]); al = abs(_alan(k["P"])); ic = genislet(k["P"], -1.6); z = k["z1"]; a = math.degrees(math.atan2(k["P"][1][1] - k["P"][0][1], k["P"][1][0] - k["P"][0][0]))
    for _ in range(min(9, int(al / 110))):
        for _d in range(12):
            x, y = rnd.uniform(min(xs), max(xs)), rnd.uniform(min(ys), max(ys))
            if _icinde(x, y, ic) and not any(_icinde(x, y, h) for h in k["IC"]) and not gizli((x, y), z + .4): break
        else: continue
        _eks.append((x, y, a, 0)); t = rnd.random()
        if t < .62: kutu((0, 0, z + .5), (1.0, .42, .8), "BeyazKirli", uzak=False); kutu((0, -.22, z + .5), (.62, .02, .62), "Gri", uzak=False)
        elif t < .85: silindir(0, 0, z + .3, z + 1.7, .55, "BeyazKirli", n=12, uzak=False)
        else: kutu((0, 0, z + .55), (1.9, 1.1, .06), "Lacivert", egim=35, uzak=False); silindir(-.8, .75, z + 1.15, z + 1.151, .01, "Beyaz", uzak=False); kutu((0, .62, z + 1.15), (1.7, .5, .5), "GriAcik", uzak=False)
        _eks.pop()


# ---------------------------------------------------------------- parçalar
def _cubuk(a, b, z, r, renk, z2=None, uzak=False):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); z2 = z if z2 is None else z2
    if L < 1e-4: return
    n = np.array([d[1], -d[0]]) / L * r; u = [(.5, .6)] * 4
    for M in _hedef(uzak): _dortgen(M, renk, [(*(a + n), z - r), (*(b + n), z2 - r), (*(b + n), z2 + r), (*(a + n), z + r)], u); _dortgen(M, renk, [(*(b - n), z2 - r), (*(a - n), z - r), (*(a - n), z + r), (*(b - n), z2 + r)], u); _dortgen(M, renk, [(*(a + n), z + r), (*(b + n), z2 + r), (*(b - n), z2 + r), (*(a - n), z + r)], u)


def _hedef(uzak): return (_S["L0"], _S["L1"]) if uzak else (_S["L0"],)


def plaka(plan, z0, z1, renk="Beyaz", ust=None, kati=False, uzak=True, ic=()):
    """Düz çokgen levha veya blok (saçak, teras, duvar, bahçe duvarı)."""
    P = _ccw([_g(p) for p in plan]); IC = [_ccw([_g(p) for p in h])[::-1] for h in ic]; z0, z1 = _z(z0), _z(z1)
    for M in _hedef(uzak):
        for halka in [P] + IC:
            for a, b in zip(halka, halka[1:] + halka[:1]): L = math.dist(a, b); s = min(L / 24, 1); _dortgen(M, renk, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [(0, .45), (s, .45), (s, .6), (0, .6)], [(0, z0), (L, z0), (L, z1), (0, z1)])
        _kapak(M, ust or renk, P, z1, IC); _kapak(M, renk, P, z0, IC, True)
    if kati:
        for a, b in zip(P, P[1:] + P[:1]): _S["C"].yuz([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "c", None)
        _cap_c(P, z1, IC); _cap_c(P, z0, IC)


def saksi(plan, h=.75, kal=.22, renk="Beyaz", toprak="Kahve"):
    """Alçak duvarlı çiçeklik. İçine bitkiyi kampus_zemin.py diker (kampus_iz.json üzerinden)."""
    P = _ccw(plan); ic = genislet(P, -kal); plaka(P, 0, h - .07, renk, kati=True, ic=[ic]); plaka(genislet(P, .035), h - .07, h, "BeyazKirli" if renk == "Beyaz" else "BejTas", ic=[genislet(ic, -.02)], uzak=False)
    plaka(ic, 0, h - .13, toprak, uzak=False); _S["saksi"].append(([_g(p) for p in ic], _z(h - .13)))


def tas_oturak(cx, cy, r, a0, a1, h=.42, en=.5, ara=.15, bas=True):
    """Kavisli taş duvar, üstü ahşap latalı oturak."""
    n = max(4, round(abs(a1 - a0) / 9)); plaka(yay(cx, cy, r, a0, a1, n) + yay(cx, cy, r - en, a1, a0, n), 0, h, "TasKaplama", ust="Beton", kati=True)
    if bas:
        for i in range(int(math.radians(abs(a1 - a0)) * r / ara)): a = a0 + (a1 - a0) * (i + .5) / int(math.radians(abs(a1 - a0)) * r / ara); t = math.radians(a); kutu((cx + (r - en / 2) * math.cos(t), cy + (r - en / 2) * math.sin(t), h + .035), (en + .1, ara * .72, .05), "KahveKoyu" if i % 4 else "Kahve", don=a, uzak=False)


def tas_saksi(x, y, r, h=.4, n=14):
    """Yuvarlak taş çiçeklik."""
    P = cokgen(x, y, r, n); ic = cokgen(x, y, r - .2, n); plaka(P, 0, h, "TasKaplama", ust="Beton", kati=True, ic=[ic]); plaka(ic, 0, h - .08, "Kahve", uzak=False); _S["saksi"].append(([_g(p) for p in ic], _z(h - .08)))


def sacak(plan, z, kal=.25, renk="Beyaz", uzak=True): plaka(plan, z, z + kal, renk, uzak=uzak)


def kutu(c, s, renk="Beyaz", don=0, egim=0, kati=False, uzak=True):
    """Merkezi c, ölçüsü s (x, y, z) olan kutu. egim: x ekseni etrafında yatırma."""
    X, Y = _g(c[:2]); a = math.radians(_eks[-1][2] + don); ca, sa = math.cos(a), math.sin(a); e = math.radians(egim); ce, se = math.cos(e), math.sin(e); z = _z(c[2])
    def p(i, j, k): x, y, w = i * s[0] / 2, j * s[1] / 2, k * s[2] / 2; y, w = y * ce - w * se, y * se + w * ce; return (X + x * ca - y * sa, Y + x * sa + y * ca, z + w)
    Y6 = (((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)))
    for i, f in enumerate(Y6):
        P = [p(*q) for q in f]; l = math.dist(P[0], P[1]); h = math.dist(P[1], P[2]); t = (.45, .7) if i < 4 else (.93, .95) if i == 4 else (.25, .3)
        for M in _hedef(uzak): _dortgen(M, renk, P, [(.2, t[0]), (.2 + min(l / 24, .7), t[0]), (.2 + min(l / 24, .7), t[1]), (.2, t[1])], [(0, 0), (l, 0), (l, h), (0, h)])
        if kati: _S["C"].yuz(P, "c", None)


def silindir(x, y, z0, z1, r, renk="Beyaz", n=14, r2=None, kati=False, uzak=True, ust=True):
    """Dik silindir veya koni."""
    r2 = r if r2 is None else r2; X, Y = _g((x, y)); z0, z1 = _z(z0), _z(z1); c = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    for M in _hedef(uzak):
        for i in range(n):
            a, b = c[i], c[(i + 1) % n]; P = [(X + a[0] * r, Y + a[1] * r, z0), (X + b[0] * r, Y + b[1] * r, z0), (X + b[0] * r2, Y + b[1] * r2, z1), (X + a[0] * r2, Y + a[1] * r2, z1)]; P = P if r2 > 1e-4 else P[:3]
            u = 2 * math.pi * r / n; _dortgen(M, renk, P, [(i / n, .45), ((i + 1) / n, .45), ((i + 1) / n, .7), (i / n, .7)][:len(P)], [(i * u, z0), (i * u + u, z0), (i * u + u, z1), (i * u, z1)][:len(P)])
        if ust and r2 > 1e-4: _dortgen(M, renk, [(X + a * r2, Y + b * r2, z1) for a, b in c], [(.5, .95)] * n, [(X + a * r2, Y + b * r2) for a, b in c])
    if kati:
        for i in range(n): a, b = c[i], c[(i + 1) % n]; _S["C"].yuz([(X + a[0] * r, Y + a[1] * r, z0), (X + b[0] * r, Y + b[1] * r, z0), (X + b[0] * r2, Y + b[1] * r2, z1), (X + a[0] * r2, Y + a[1] * r2, z1)], "c", None)


def kolonlar(noktalar, z0, z1, en=.4, renk="Beyaz", yuvarlak=False, don=0):
    for x, y in noktalar:
        if yuvarlak: silindir(x, y, z0, z1, en / 2, renk, kati=True)
        else: kutu((x, y, (z0 + z1) / 2), (en, en, z1 - z0), renk, don=don, kati=True)


def besik(plan4, z, yuk, renk="Kiremit_Cati", sacak=.5, alin="Beyaz", kenar_renk="BeyazKirli", kal=.18, mahya=None):
    """Beşik çatı. plan4: dikdörtgenin 4 köşesi. Mahya uzun kenar boyunca gider (mahya=0: 0-1 kenarına paralel, 1: 1-2 kenarına paralel)."""
    p = [np.array(_g(q), float) for q in _sirala(plan4)]; z = _z(z); m = mahya if mahya is not None else int(np.linalg.norm(p[2] - p[1]) > np.linalg.norm(p[1] - p[0]))
    if m: p = p[1:] + p[:1]
    u = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0]); v = (p[3] - p[0]) / np.linalg.norm(p[3] - p[0]); W = np.linalg.norm(p[3] - p[0]); eg = yuk / (W / 2); a, b, c, d = p[0] - u * sacak - v * sacak, p[1] + u * sacak - v * sacak, p[2] + u * sacak + v * sacak, p[3] - u * sacak + v * sacak; za = z - eg * sacak; r0, r1 = (a + d) / 2, (b + c) / 2; zr = z + yuk; L = np.linalg.norm(b - a); e = math.hypot(W / 2 + sacak, yuk + eg * sacak)
    for M in (_S["L0"], _S["L1"]):
        _dortgen(M, renk, [(*a, za), (*b, za), (*r1, zr), (*r0, zr)], None, [(0, 0), (L, 0), (L, e), (0, e)]); _dortgen(M, renk, [(*c, za), (*d, za), (*r0, zr), (*r1, zr)], None, [(0, 0), (L, 0), (L, e), (0, e)])
        for q0, q1, rr, s in ((p[0], p[3], (p[0] + p[3]) / 2, -1), (p[1], p[2], (p[1] + p[2]) / 2, 1)):
            T = [(*q1, z), (*q0, z), (*rr, zr - .02)] if s < 0 else [(*q0, z), (*q1, z), (*rr, zr - .02)]; _dortgen(M, alin, T, [(.2, .6), (.6, .6), (.4, .8)], [(0, 0), (W, 0), (W / 2, yuk)])
    M = _S["L0"]; k = kal; kr = kenar_renk
    for A, B, zA, zB in ((a, b, za, za), (c, d, za, za), (b, r1, za, zr), (r1, c, zr, za), (d, r0, za, zr), (r0, a, zr, za)): _dortgen(M, kr, [(*A, zA - k), (*B, zB - k), (*B, zB), (*A, zA)], [(.3, .5), (.7, .5), (.7, .6), (.3, .6)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    _dortgen(M, kr, [(*b, za - k), (*a, za - k), (*r0, zr - k), (*r1, zr - k)], [(.5, .3)] * 4); _dortgen(M, kr, [(*d, za - k), (*c, za - k), (*r1, zr - k), (*r0, zr - k)], [(.5, .3)] * 4)
    for T in ([(*a, za), (*b, za), (*r1, zr), (*r0, zr)], [(*c, za), (*d, za), (*r0, zr), (*r1, zr)]): _S["C"].yuz(T, "c", None)


def kirma(plan4, z, yuk, renk="Kiremit_Cati", sacak=.5, kenar_renk="BeyazKirli", kal=.18):
    """Kırma çatı (dört yana eğimli). Kare planda piramit olur."""
    p = [np.array(_g(q), float) for q in _sirala(plan4)]; z = _z(z)
    if np.linalg.norm(p[2] - p[1]) > np.linalg.norm(p[1] - p[0]): p = p[1:] + p[:1]
    u = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0]); v = (p[3] - p[0]) / np.linalg.norm(p[3] - p[0]); W = np.linalg.norm(p[3] - p[0]); eg = yuk / (W / 2); a, b, c, d = p[0] - u * sacak - v * sacak, p[1] + u * sacak - v * sacak, p[2] + u * sacak + v * sacak, p[3] - u * sacak + v * sacak; za = z - eg * sacak; h = W / 2 + sacak; r0, r1 = (a + d) / 2 + u * h, (b + c) / 2 - u * h; zr = z + yuk; L = np.linalg.norm(b - a); e = math.hypot(h, yuk + eg * sacak)
    Y = [([(*a, za), (*b, za), (*r1, zr), (*r0, zr)], [(0, 0), (L, 0), (L - h, e), (h, e)]), ([(*c, za), (*d, za), (*r0, zr), (*r1, zr)], [(0, 0), (L, 0), (L - h, e), (h, e)]), ([(*b, za), (*c, za), (*r1, zr)], [(0, 0), (2 * h, 0), (h, e)]), ([(*d, za), (*a, za), (*r0, zr)], [(0, 0), (2 * h, 0), (h, e)])]
    for P, m in Y:
        for M in (_S["L0"], _S["L1"]): _dortgen(M, renk, P, None, m)
        _S["C"].yuz(P, "c", None)
    for A, B in ((a, b), (b, c), (c, d), (d, a)): _dortgen(_S["L0"], kenar_renk, [(*A, za - kal), (*B, za - kal), (*B, za), (*A, za)], [(.3, .5), (.7, .5), (.7, .6), (.3, .6)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    _kapak(_S["L0"], kenar_renk, [tuple(q) for q in (a, b, c, d)], za - kal, (), True)


def tonoz(plan4, z, yuk, renk="Metal", n=8, mahya=None, alin="Beyaz"):
    """Yarım silindire benzeyen kavisli çatı."""
    p = [np.array(_g(q), float) for q in _sirala(plan4)]; z = _z(z); m = mahya if mahya is not None else int(np.linalg.norm(p[2] - p[1]) > np.linalg.norm(p[1] - p[0]))
    if m: p = p[1:] + p[:1]
    v = p[3] - p[0]; L = np.linalg.norm(p[1] - p[0]); hat = [(0.5 - .5 * math.cos(math.pi * i / n), yuk * math.sin(math.pi * i / n)) for i in range(n + 1)]; s = 0
    for (t0, h0), (t1, h1) in zip(hat, hat[1:]):
        e = math.hypot((t1 - t0) * np.linalg.norm(v), h1 - h0); P = [(*(p[0] + v * t0), z + h0), (*(p[1] + v * t0), z + h0), (*(p[1] + v * t1), z + h1), (*(p[0] + v * t1), z + h1)]; k = .5 + .45 * math.sin(math.pi * (t0 + t1) / 2)
        for M in (_S["L0"], _S["L1"]): _dortgen(M, renk, P, [(.1, k), (.9, k), (.9, k), (.1, k)], [(0, s), (L, s), (L, s + e), (0, s + e)])
        _S["C"].yuz(P, "c", None); s += e
    for M in (_S["L0"], _S["L1"]):
        _dortgen(M, alin, [(*(p[0] + v * t), z + h) for t, h in hat][::-1][::-1], [(.5, .7)] * (n + 1), [(t, h) for t, h in hat]); _dortgen(M, alin, [(*(p[1] + v * t), z + h) for t, h in hat][::-1], [(.5, .7)] * (n + 1), [(t, h) for t, h in hat])


def _sirala(p): p = [tuple(q) for q in p]; return p if _alan(p) > 0 else p[::-1]


def merdiven(x, y, en, basamak=3, yon=270, yuk=.16, der=.32, renk="Beton", z=0.0, kati=True):
    """(x, y) üst basamağın iç kenarının ortası, yon: aşağı inilen yön."""
    with yerel(x, y, yon):
        for i in range(basamak): h = z + yuk * (basamak - i); kutu((der * (i + .5), 0, h / 2 if z == 0 else z + (h - z) / 2), (der, en, h - z), renk, kati=False)
        if kati:
            a, b = _g((0, -en / 2)), _g((0, en / 2)); c, d = _g((der * basamak + .1, -en / 2)), _g((der * basamak + .1, en / 2)); t, k = _z(z + yuk * basamak), _z(z); _S["C"].yuz([(*a, t), (*c, k), (*d, k), (*b, t)], "c", None)


def rampa(x0, y0, x1, y1, en, z0, z1, renk="Beton"):
    a, b = np.array(_g((x0, y0))), np.array(_g((x1, y1))); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * en / 2; k0, k1 = _z(z0), _z(z1); P = [(*(a - n), k0), (*(b - n), k1), (*(b + n), k1), (*(a + n), k0)]; dip = _z(0) - .05
    for M in _hedef(True):
        _dortgen(M, renk, P, [(.4, .95)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)])
        for p, q in ((P[0], P[1]), (P[1], P[2]), (P[2], P[3]), (P[3], P[0])): _dortgen(M, renk, [(*p[:2], dip), (*q[:2], dip), q, p], [(.4, .5)] * 4)
    _S["C"].yuz(P, "c", None)


def korkuluk(noktalar, z=0.0, h=1.0, renk="Metal", ara=2.0, cubuk=2, kapali=False, cam=False):
    """Direkli korkuluk veya çit. cubuk: yatay çubuk sayısı."""
    g = [np.array(_g(p), float) for p in noktalar]; z = _z(z); C = _S["C"]
    for a, b in zip(g, g[1:] + (g[:1] if kapali else [])):
        L = np.linalg.norm(b - a); k = max(1, round(L / ara)); C.yuz([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], "c", None)
        for i in range(k + 1): p = a + (b - a) * i / k; _eks.append((p[0], p[1], math.degrees(math.atan2(*(b - a)[::-1])), 0)); kutu((0, 0, z + h / 2), (.05, .05, h), renk, uzak=False); _eks.pop()
        for j in range(cubuk): _cubuk(a, b, z + h * (1 - j / cubuk) - .02, .025, renk)


def pencere(x, y, z, en, boy, tip="ikili", yon=270, cerceve="Beyaz", cik=.06):
    """Tek pencere veya kapı. (x, y) duvar üzerindeki orta nokta, z alt kotu, yon baktığı yön."""
    n = np.array(_yon(yon)); d = np.array([-n[1], n[0]]); c = np.array(_g((x, y))); z = _z(z); a, b = c - d * en / 2, c + d * en / 2
    if cerceve: k = .07; [_prizma(_S["L0"], c + d * x0, c + d * x1, z + z0, z + z1, cik + .03, cerceve, n) for x0, x1, z0, z1 in ((-en / 2 - k, en / 2 + k, boy, boy + k), (-en / 2 - k, -en / 2, 0, boy), (en / 2, en / 2 + k, 0, boy))]
    o = n * .03
    for M in _hedef(True): _pencere(M, tip, [(*(a + o), z), (*(b + o), z), (*(b + o), z + boy), (*(a + o), z + boy)])


def camcephe(plan, z0, z1, tip="camduvar", modul=3.0, kat_h=3.5, acik=True, renk="Beyaz"):
    """Noktalar boyunca kesintisiz cam (kavisli giriş, cumba, vitrin). Noktalar binaya dışarıdan bakınca soldan sağa."""
    g = [np.array(_g(p), float) for p in plan]; z0, z1 = _z(z0), _z(z1); kn = max(1, round((z1 - z0) / kat_h))
    for a, b in zip(g, g[1:] + ([] if acik else g[:1])):
        L = np.linalg.norm(b - a); k = max(1, round(L / modul))
        for i in range(k):
            for j in range(kn):
                p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; h0, h1 = z0 + (z1 - z0) * j / kn, z0 + (z1 - z0) * (j + 1) / kn
                for M in _hedef(True): _pencere(M, tip, [(*p, h0), (*q, h0), (*q, h1), (*p, h1)])
        _S["C"].yuz([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], "c", None)


def lamel(x0, y0, x1, y1, z0, z1, say=8, der=.35, renk="Metal", dikey=False, kal=.05):
    """Güneş kırıcı: (x0,y0)-(x1,y1) duvarı önünde yatay (veya dikey) kanatlar. Duvara dışarıdan bakınca soldan sağa ver."""
    a, b = np.array(_g((x0, y0)), float), np.array(_g((x1, y1)), float); L = np.linalg.norm(b - a); d = (b - a) / L; n = np.array([d[1], -d[0]]); z0, z1 = _z(z0), _z(z1)
    for i in range(say):
        t = (i + .5) / say
        for M in _hedef(True):
            if dikey: _prizma(M, a + d * (L * t - kal / 2), a + d * (L * t + kal / 2), z0, z1, der, renk, n)
            else: zz = z0 + (z1 - z0) * t; _prizma(M, a, b, zz - kal / 2, zz + kal / 2, der, renk, n)


_font = None


def yazi(metin, x, y, z, boy, renk="Siyah", yon=270, kalin=.04, ortala=True, aralik=1.0):
    """Kabartma tabela yazısı. (x, y, z) yazının ortası, boy harf yüksekliği (m), yon baktığı yön. Türkçe harfler çalışır."""
    global _font
    import glob
    if _font is None: _font = bpy.data.fonts.load(glob.glob(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Inter.woff2"))[0])
    cu = bpy.data.curves.new("y", "FONT"); cu.body = metin; cu.font = _font; cu.size = boy * 1.37; cu.offset = 0; cu.resolution_u = 2; cu.space_character = aralik; cu.align_x = "CENTER" if ortala else "LEFT"; cu.align_y = "CENTER"; o = bpy.data.objects.new("y", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n = np.array(_yon(yon)); d = np.array([-n[1], n[0]]); c = np.array(_g((x, y))); z = _z(z); T = lambda v: (*(c + d * v.co.x + n * kalin), z + v.co.y)
    for p in me.polygons:
        P = [T(me.vertices[i]) for i in p.vertices]; P = P if p.normal.z > 0 else P[::-1]; _dortgen(_S["L0"], renk, P, [(.5, .7)] * len(P))
    bpy.data.objects.remove(o)


def klima(x, y, z, yon=270):
    """Duvara asılı klima dış ünitesi."""
    with yerel(x, y, yon):
        X = lambda *p: (*_g(p[:2]), _z(p[2])); M = _S["L0"]; kutu((.24, 0, z), (.3, .84, .58), "BeyazKirli", uzak=False); kutu((.24, 0, z + .3), (.33, .87, .03), "GriAcik", uzak=False)
        for r0, r1, o0, o1, renk, t in ((.255, .225, .391, .405, "GriAcik", .9), (.225, .2, .405, .394, "Gri", .5)):
            for i in range(14):
                a, b = (math.tau * (i + j) / 14 for j in (0, 1)); _dortgen(M, renk, [X(o0, -.12 + r0 * math.cos(a), z + r0 * math.sin(a)), X(o0, -.12 + r0 * math.cos(b), z + r0 * math.sin(b)), X(o1, -.12 + r1 * math.cos(b), z + r1 * math.sin(b)), X(o1, -.12 + r1 * math.cos(a), z + r1 * math.sin(a))], [(.5, t)] * 4)
        _dortgen(M, "Antrasit", [X(.394, -.12 + .2 * math.cos(math.tau * i / 14), z + .2 * math.sin(math.tau * i / 14)) for i in range(14)], [(.5, .5)] * 14)
        for i in range(5): a = math.tau * i / 5; b = a + .75; _dortgen(M, "GriKoyu", [X(.397, -.12, z), X(.397, -.12 + .18 * math.cos(a), z + .18 * math.sin(a)), X(.402, -.12 + .18 * math.cos(b), z + .18 * math.sin(b))], [(.5, .8)] * 3)
        kutu((.408, -.12, z), (.01, .4, .012), "GriAcik", uzak=False); kutu((.408, -.12, z), (.01, .012, .4), "GriAcik", uzak=False); [kutu((.394, .29, z - .18 + i * .06), (.008, .16, .02), "Gri", uzak=False) for i in range(7)]
        [kutu((.2, s * .3, z - .31), (.4, .04, .04), "GriKoyu", uzak=False) for s in (-1, 1)]; kutu((.05, .46, z - .1), (.05, .05, .5), "BeyazKirli", uzak=False)


def carpisma_kutu(c, s, don=0):
    """Görünmeyen çarpışma kutusu."""
    a, b = _S["L0"], _S["L1"]; _S["L0"], _S["L1"] = _M(), _M(); kutu(c, s, "Gri", don=don, kati=True); _S["L0"], _S["L1"] = a, b


_osm = None


def osm(kod, sira=0, ham=False):
    """OSM'deki gerçek taban planı (o anki yerel eksende). Aynı kodda birden çok parça varsa sira ile seç. ham=True: (plan, [avlular])."""
    global _osm
    if _osm is None: _osm = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kampus_binalar.json"), encoding="utf8"))
    q = [b for b in _osm if b["kod"] == kod or b["osm"] == kod][sira]; d = _ccw(yerele(q["dis"])); return (d, [_ccw(yerele(h)) for h in q["ic"]]) if ham else d


# ---------------------------------------------------------------- üretim
def _mesh(ad, M, renkli=True):
    if not M.v: return None
    me = bpy.data.meshes.new(ad); me.from_pydata(M.v, [], M.f)
    if renkli:
        ads = list(dict.fromkeys(M.m)); uv = me.uv_layers.new(name="UV")
        for a in ads: me.materials.append(bpy.data.materials.get(a) or bpy.data.materials.new(a))
        me.polygons.foreach_set("material_index", [ads.index(m) for m in M.m]); uv.data.foreach_set("uv", [c for u in M.uv for q in u for c in q])
        if "Pencere" in ads: me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data.foreach_set("color_srgb", [c for f, k in zip(M.f, M.k) for _ in f for c in (k or (1, 1, 1, 1))])
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(me); bm.free()
    if renkli: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(32))
    o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); return o


def uret(ad):
    _yeni(); rnd = random.Random(ad); _eks[:] = [(0., 0., 0., 0.)]; BINALAR[ad]()
    for k in list(_S["kutle"]): _uret_kutle(k, _S["kutle"], rnd)
    SAKSI[ad] = list(_S["saksi"])
    if ad in SONRA: SONRA[ad]()   # içi gezilen binada kabuğu açar
    r = [_mesh(ad, _S["L0"]), _mesh(ad + "_L1", _S["L1"]), _mesh(ad + "_C", _S["C"], False)]; u = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons) if o else 0
    print(f"BINA {ad}: yakin {u(r[0])} uzak {u(r[1])} carpisma {u(r[2])} ucgen, yukseklik {max(v[2] for v in _S['L0'].v):.1f} m"); return r, [dict(P=p, IC=i, z0=a, z1=b) for p, i, a, b in _S["plan"]]
