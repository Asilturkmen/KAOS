"""Salamis Yolu'nun binaları (Crown Hotel - çember - Okka). Kampüs kitiyle yapılır, dükkân adları günceldir (Aralık 2026).
  blender -b --factory-startup -P ../kampus/kampus_uret.py -- salamis_binalar.py --fbx <mutlak yol>/Assets/KAOS/Features/SalamisYolu/Models/Binalar.fbx
Yerel eksen: +x yola bakar, y yoldan bakınca soldan sağa gider, x = 0 binanın ön yüzüdür. Logo yok, tabelalar düz yazı."""
import os, sys, json, random, math
import bpy, numpy as np
from contextlib import contextmanager
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D, os.path.join(D, "../kampus")]
from kampus_kit import *
import kampus_kit as K
from bolge_guney import yuzey, kalin, yonu, ara_nokta, cubuk, parmak
from salamis_plan import PLAN, ARKA, CRASH, ICLER
BINALAR.clear(); K.SONRA.clear()   # bolge_guney'den yalnızca yardımcılar alındı


# ================================================================ yardımcılar
@contextmanager
def onde(no):
    """Binanın ön yüzünün ortasına geçer: (yerel plan, ön yüzün boyu)."""
    a, b = PLAN[no][:2]
    with yerel(*ara_nokta(a, b, .5), yonu(a, b)): yield yerele(PLAN[no]), math.dist(a, b)


def tabela(metin, y, en, z, zemin="Antrasit", renk="Beyaz", h=.8, x=0., boy=None):
    kutu((x + .09, y, z), (.18, en, h), zemin)
    if metin: yazi(metin, x + .18, y, z, boy or min(h * .56, (en - .5) / (max(len(metin), 4) * .72)), renk, yon=0)


def tente(y, en, z, der, renk, x=0.):
    """Eğimli dükkân tentesi, önünde kısa sarkan etek."""
    kalin([(x, y - en / 2, z), (x + der, y - en / 2, z - .42), (x + der, y + en / 2, z - .42), (x, y + en / 2, z)], (0, 0, -.05), renk); kutu((x + der, y, z - .54), (.04, en, .24), renk)


def dukkanlar(L, zh, liste, y0=None, x=0.):
    """liste: (ad, tabela zemini, yazı rengi, tente rengi veya None[, pay]). Yoldan bakınca soldan sağa."""
    T = sum(q[4] if len(q) > 4 else 1 for q in liste); y = -L / 2 if y0 is None else y0
    for i, q in enumerate(liste):
        w = L * (q[4] if len(q) > 4 else 1) / T; m = y + w / 2; tabela(q[0], m, w - .25, zh - .5, q[1], q[2], x=x)
        if q[3]: tente(m, w - .5, zh - .95, 1.5, q[3], x)
        if i: kutu((x + .08, y, (zh - .9) / 2), (.18, .3, zh - .9), "BeyazKirli")
        y += w


def balkon(y, en, z, der=1.25, tur="dolu", renk="Beyaz", x=0.):
    """Döşeme ve korkuluk. tur: dolu | demir | cam."""
    kutu((x + der / 2, y, z - .08), (der, en, .18), "Beyaz"); yan = [(x + der / 2, s * (en / 2 - .05) + y, .1, der) for s in (-1, 1)]
    if tur == "dolu": kutu((x + der - .05, y, z + .46), (.1, en, .9), renk); [kutu((a, b, z + .46), (d - .1, c, .9), renk) for a, b, c, d in yan]
    elif tur == "cam": kutu((x + der - .04, y, z + .5), (.04, en, .95), "MaviGri"); kutu((x + der - .04, y, z + 1.0), (.07, en, .05), "Metal"); [kutu((a, b, z + .5), (d - .1, .04, .95), "MaviGri") for a, b, c, d in yan]
    else: korkuluk([(x + .05, y - en / 2 + .05), (x + der - .05, y - en / 2 + .05), (x + der - .05, y + en / 2 - .05), (x + .05, y + en / 2 - .05)], z, 1.0, renk, ara=1.2, cubuk=4)


def dolan(P, i, j, z, der, renk="Beyaz", h=.95):
    """P planının i..j köşeleri boyunca kesintisiz dönen balkon."""
    d, e = genislet(P, der), genislet(P, der - .12); s = range(i, j + 1); plaka([P[k] for k in s] + [d[k] for k in s][::-1], z - .17, z + .01, "Beyaz"); plaka([e[k] for k in s] + [d[k] for k in s][::-1], z + .01, z + h, renk)


VIT = lambda s, n, zh: cephe("vitrin", ara=s, en=s - .45, boy=zh - 1.3, den=.12, say=n, denizlik=False, bos=.1)
YAN = cephe("ikili", ara=3.9, en=1.45, boy=1.35, den=1.0, bos=1.3)


def apt(no, kat, duvar, dukkan=(), zh=3.9, h=3.05, balk="tam", tur="dolu", renk="Beyaz", der=1.25, P=None, L=None, y=0., x=0., arka_b=True, silme=None, zd=None, parapet=.9, bant=None, ara=4.0, yan=YAN, on=None, esya=True):
    """Zemini dükkân, üstü daire olan Mağusa apartmanı. balk: tam (boydan boya) | tek (her odaya) | cift (iki odaya bir) | yok."""
    ctx = onde(no) if P is None else yerel(x, y)
    with ctx as c:
        if P is None: P, L = c
        n = max(1, round(L / ara)); s = L / n; vit = VIT(s, n, zh) if dukkan or zd else yan
        oda = on or cephe("balkon" if balk != "yok" else "ikili", ara=s, en=min(2.3, s - 1.1) if balk != "yok" else 1.7, boy=2.2 if balk != "yok" else 1.4, den=.1 if balk != "yok" else .95, say=n, denizlik=balk == "yok", bos=.2)
        ar = cephe("balkon", ara=4.2, en=1.7, boy=2.2, den=.1, denizlik=False, bos=1.2, balkon=(1.1, 2.9, "Beyaz")) if arka_b else yan
        kutle(P, kat, h, zemin_h=zh, duvar=duvar, zemin_duvar=zd, cephe=yan, zemin=None if dukkan else yan, kenar={0: [vit, oda], **({2: [yan, ar]} if len(P) == 4 else {})}, silme=silme, parapet=parapet, bant=bant, esya=esya)
        for k in range(1, kat):
            z = zh + (k - 1) * h
            if balk == "tam": balkon(0, L - .3, z, der, tur, renk); [kutu((der / 2, -L / 2 + s * i, z + 1.1), (der - .1, .1, 2.2), duvar, uzak=False) for i in range(2, n, 2)]
            elif balk == "tek": [balkon(-L / 2 + s * (i + .5), s - .9, z, der, tur, renk) for i in range(n)]
            elif balk == "cift": [balkon(-L / 2 + s * (i + 1), 2 * s - .8, z, der, tur, renk) for i in range(0, n - 1, 2)] or balkon(0, s - .9, z, der, tur, renk); n % 2 and n > 1 and balkon(L / 2 - s / 2, s - .9, z, der, tur, renk)
        if dukkan: dukkanlar(L, zh, dukkan)
        if esya: tepe(no or 1, P, zh + (kat - 1) * h, duvar, parapet)
    return zh + (kat - 1) * h


def ek_dukkan(y, en, der0, der1, h, metin, renk="Antrasit", yazi_r="Beyaz", dog="Antrasit", n=None):
    """Binanın önüne eklenmiş tek katlı cam dükkân: x = der0..der1."""
    n = n or max(2, round(en / 2.4)); s = en / n; c = cephe("camduvar", ara=s, en=s - .16, boy=h - 1.15, den=.2, say=n, denizlik=False, bos=.05); y0, y1 = y - en / 2, y + en / 2; q = max(1, round((der1 - der0) / 2.6))
    kutle(dik(der0, y0, der1, y1), 1, h, duvar=dog, cephe=None, kenar={1: c, 0: cephe("camduvar", ara=(der1 - der0) / q, en=(der1 - der0) / q - .3, boy=h - 1.15, den=.2, say=q, denizlik=False, bos=.05), 2: cephe("camduvar", ara=(der1 - der0) / q, en=(der1 - der0) / q - .3, boy=h - 1.15, den=.2, say=q, denizlik=False, bos=.05)}, parapet=.3, esya=False)
    tabela(metin, y, en, h - .1, renk, yazi_r, h=.95, x=der1)


def tac(y, z, en, renk="Altin", x=0.):
    """Beş uçlu sade taç."""
    h = en * .62; P = [(-.5, 0), (.5, 0), (.62, 1), (.27, .45), (0, 1.12), (-.27, .45), (-.62, 1)]; kalin([(x + .1, y + u * en, z + w * h) for u, w in P], (-.08, 0, 0), renk); kutu((x + .06, y, z - .1 * en), (.1, en, .1 * en), renk, uzak=False)


def petek(y0, y1, z0, z1, x, R=1.5, kal=.3, der=.35, tohum=1, renk="Beyaz"):
    """Düzensiz beyaz petek kafes: köşeleri oynatılmış altıgenler."""
    rn = random.Random(tohum); ko = {}; kn = set(); w = math.sqrt(3) * R
    def kose(a, b):
        k = (round(a, 1), round(b, 1))
        if k not in ko: ko[k] = (min(max(a + rn.uniform(-.42, .42) * R, y0), y1), min(max(b + rn.uniform(-.42, .42) * R, z0), z1))
        return k
    for j in range(-1, int((z1 - z0) / (1.5 * R)) + 2):
        for i in range(-1, int((y1 - y0) / w) + 2):
            cy, cz = y0 + (i + (j % 2) / 2) * w, z0 + 1.5 * R * j; V = [kose(cy + R * math.cos(math.radians(30 + 60 * k)), cz + R * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
            kn |= {tuple(sorted(e)) for e in zip(V, V[1:] + V[:1])}
    for a, b in sorted(kn):
        (p, q), (r, t) = ko[a], ko[b]; l = math.hypot(r - p, t - q)
        if l < .25 or (p == r and p in (y0, y1)) or (q == t and q in (z0, z1)): continue
        u = ((r - p) / l * kal * .35, (t - q) / l * kal * .35); m = (-(t - q) / l * kal / 2, (r - p) / l * kal / 2); p, q, r, t = p - u[0], q - u[1], r + u[0], t + u[1]
        kalin([(x, p - m[0], q - m[1]), (x, r - m[0], t - m[1]), (x, r + m[0], t + m[1]), (x, p + m[0], q + m[1])], (-der, 0, 0), renk)


def semsiye(x, y, renk, r=1.5, z=0.):
    silindir(x, y, z, z + 2.3, .04, "Metal", n=6, uzak=False); silindir(x, y, z + 2.15, z + 2.75, r, renk, n=8, r2=.05); silindir(x, y, z + .7, z + .75, .42, "Ahsap", n=10, uzak=False); silindir(x, y, z, z + .7, .05, "Antrasit", n=6, uzak=False)
    for a in (40, 160, 280): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); kutu((x + .85 * c, y + .85 * s, z + .43), (.42, .42, .06), "Yesil", don=a, uzak=False); kutu((x + 1.04 * c, y + 1.04 * s, z + .68), (.05, .42, .45), "Yesil", don=a, uzak=False); [kutu((x + .85 * c + i * .17, y + .85 * s + j * .17, z + .2), (.04, .04, .4), "Antrasit", uzak=False) for i in (-1, 1) for j in (-1, 1)]


# ================================================================ içi gezilen dükkânlar (oda ölçüleri salamis_plan.ICLER, içleri salamis_odalar.py)
_OY, _SON = [], []
def oyuk(x0, y0, x1, y1, z0, z1): _OY.append((K._eks[-1], (x0, y0, x1, y1, z0, z1)))   # bu kutunun içinde kalan duvar parçaları yakın modelden ve çarpışmadan silinir
def sonra(f): _SON.append((K._eks[-1], f))   # oyma bittikten sonra, aynı eksende çalışır


def _kes(M, e, b):
    X, Y, don, z = e; c, s = math.cos(math.radians(don)), math.sin(math.radians(don)); yer = lambda p: ((p[0] - X) * c + (p[1] - Y) * s, -(p[0] - X) * s + (p[1] - Y) * c, p[2] - z); duz = ((0, 1, b[0]), (0, -1, b[2]), (1, 1, b[1]), (1, -1, b[3]), (2, 1, b[4]), (2, -1, b[5])); N = K._M()
    for f, m, uv, k in zip(M.f, M.m, M.uv, M.k):
        P = [(yer(M.v[i]), M.v[i], uv[j] if uv else None) for j, i in enumerate(f)]; koy = lambda Q: len(Q) > 2 and N.yuz([q[1] for q in Q], m, [q[2] for q in Q] if uv else None, k)
        if any(all(i * (q[0][a] - d) <= 1e-6 for q in P) for a, i, d in duz): koy(P); continue
        for a, i, d in duz:
            ic, dis = [], []
            for p, q in zip(P, P[1:] + P[:1]):
                u, w = i * (p[0][a] - d), i * (q[0][a] - d); (ic if u >= 0 else dis).append(p)
                if u * w < 0: t = u / (u - w); r = tuple(tuple(g + (h - g) * t for g, h in zip(x, y)) if x is not None else None for x, y in zip(p, q)); ic.append(r); dis.append(r)
            koy(dis); P = ic
            if len(P) < 3: break
    M.__dict__.update(N.__dict__)


def _ac():
    for e, b in _OY: _kes(K._S["L0"], e, b); _kes(K._S["C"], e, b)
    for e, f in _SON: K._eks.append(e); f(); K._eks.pop()
    _OY.clear(); _SON.clear()


def cam(P): K._S["L0"].yuz([(*K._g(p[:2]), K._z(p[2])) for p in P], "IcCam", [(0, 0)] * len(P))   # yakından saydam, uzaktan koyu cam


def on_cam(y0, y1, z0, z1, kapi=(), renk="Siyah", modul=1.5, kayit=(), x=0., en=.07, der=.1, etek=.0, kati=True):
    """Gerçek saydam camekan. kapi: [(orta, genişlik, yükseklik)] boş bırakılan açıklıklar; kayit: ara yatay çıtaların kotları; etek: camın altındaki dolu pano."""
    ks = sorted([(max(y0, m - w / 2), min(y1, m + w / 2), h) for m, w, h in kapi]); ar = []; y = y0
    for a, b, _ in ks: ar.append((y, a)); y = b
    ar.append((y, y1)); dik_ = lambda y_, a=z0, b=z1: kutu((x, y_, (a + b) / 2), (der, en, b - a), renk, uzak=False); yat = lambda a, b, z, q=en: kutu((x, (a + b) / 2, z), (der, b - a, q), renk, uzak=False)
    for a, b in ar:
        if b - a < .15: continue
        n = max(1, round((b - a) / modul)); [dik_(a + (b - a) * i / n) for i in range(n + 1)]; yat(a, b, z0 + en / 2); yat(a, b, z1 - en / 2); [yat(a, b, z, en * .7) for z in kayit]
        if etek: kutu((x, (a + b) / 2, z0 + etek / 2), (der * .7, b - a, etek), renk, uzak=False)
        cam([(x, a, z0 + etek), (x, b, z0 + etek), (x, b, z1), (x, a, z1)]); kati and carpisma_kutu((x, (a + b) / 2, (z0 + z1) / 2), (.1, b - a, z1 - z0))
    for a, b, h in ks:
        if z1 - h > .12: yat(a, b, h + en / 2); cam([(x, a, h), (x, b, h), (x, b, z1), (x, a, z1)]); kati and carpisma_kutu((x, (a + b) / 2, (h + z1) / 2), (.1, b - a, z1 - h))
        # içeri açık duran cam kanat
        for z, q in ((z0 + .05, .08), (h - .05, .08)): kutu((x - (b - a) * .46, a + .03, z), ((b - a) * .9, .045, q), renk, uzak=False)
        for t in (.03, .9): kutu((x - (b - a) * t, a + .03, (z0 + h) / 2), (.07, .045, h - z0), renk, uzak=False)
        cam([(x - .05, a + .03, z0), (x - (b - a) * .9, a + .03, z0), (x - (b - a) * .9, a + .03, h), (x - .05, a + .03, h)])


def lata(a, b, z0, z1, renkler, ara=.15, pay=.02, kal=.035, yatay=False, uzak=False):
    """a-b duvarına yan yana ahşap lata. Dış taraf a'dan b'ye giderken sağda."""
    L = math.dist(a, b); y = yonu(a, b); r = random.Random(int(L * 100 + z0 * 7 + a[0] * 13))
    with yerel(*ara_nokta(a, b, .5), y):
        if yatay: n = max(1, round((z1 - z0) / ara)); [kutu((kal / 2, 0, z0 + (z1 - z0) * (i + .5) / n), (kal, L, (z1 - z0) / n - pay), r.choice(renkler), uzak=uzak) for i in range(n)]
        else: n = max(1, round(L / ara)); [kutu((kal / 2, -L / 2 + L * (i + .5) / n, (z0 + z1) / 2), (kal, L / n - pay, z1 - z0), r.choice(renkler), uzak=uzak) for i in range(n)]


def d_sandalye(x, y, don=0, renk="Yesil", z=0., tip="plastik", ayak=None):
    """Dış mekân sandalyesi, yüzü +x'e bakar. tip: plastik (çıtalı, kollu) | ahsap (arkası kemerli) | hasir."""
    with yerel(x, y, don, z):
        ayak = ayak or renk; [kutu((a * .19, b * .2, .21), (.035, .035, .42), ayak, uzak=False) for a in (-1, 1) for b in (-1, 1)]; kutu((0, 0, .44), (.44, .44, .04), renk, uzak=False)
        if tip == "plastik": [kutu((-.215, -.17 + .085 * i, .68), (.025, .05, .46), renk, uzak=False) for i in range(5)]; kutu((-.215, 0, .9), (.035, .44, .05), renk, uzak=False); [(kutu((0, b * .235, .65), (.42, .05, .035), renk, uzak=False), kutu((.18, b * .235, .54), (.035, .035, .22), renk, uzak=False)) for b in (-1, 1)]
        elif tip == "ahsap": [kutu((-.21, b * .19, .68), (.03, .03, .48), renk, uzak=False) for b in (-1, 1)]; kutu((-.21, 0, .92), (.03, .4, .05), renk, uzak=False); [kutu((-.21, b * .07, .68), (.02, .025, .46), renk, uzak=False) for b in (-1, 1)]
        else: kutu((-.215, 0, .69), (.04, .42, .44), renk, uzak=False); [(kutu((0, b * .23, .66), (.42, .045, .04), "Ahsap", uzak=False), kutu((.18, b * .23, .55), (.035, .035, .22), "Ahsap", uzak=False)) for b in (-1, 1)]


def d_masa(x, y, r=.36, h=.74, renk="Beyaz", z=0., sandalye=(), srenk="Yesil", tip="plastik", kare=False):
    """Bahçe masası ve çevresindeki sandalyeler (açılar)."""
    kutu((x, y, z + h - .02), (2 * r, 2 * r, .04), renk, uzak=False) if kare else silindir(x, y, z + h - .035, z + h, r, renk, n=16, uzak=False)
    silindir(x, y, z + .02, z + h - .03, .035, "Antrasit", n=6, uzak=False); silindir(x, y, z, z + .03, .22, "Antrasit", n=10, uzak=False); carpisma_kutu((x, y, z + h / 2), (r * 1.4, r * 1.4, h))
    for i, a in enumerate(sandalye): q = math.radians(a); d_sandalye(x + (r + .3) * math.cos(q), y + (r + .3) * math.sin(q), a + 180 + (7, -11, 4)[i % 3], srenk if isinstance(srenk, str) else srenk[i % len(srenk)], z, tip)


def kapali_semsiye(x, y, z=0., renk="Yesil"): silindir(x, y, z, z + 2.75, .03, "Metal", n=6, uzak=False); silindir(x, y, z + 1.15, z + 1.7, .11, renk, n=8, r2=.17); silindir(x, y, z + 1.7, z + 2.65, .17, renk, n=8, r2=.04); silindir(x, y, z, z + .12, .27, "GriKoyu", n=10, uzak=False)


def ip_lamba(P, sar=.35, ara=.55, renk="SariAcik"):
    """Noktalar arasında sarkan ip lamba. P: [(x, y, z)]."""
    for a, b in zip(P, P[1:]):
        n = 6; t = [tuple(p + (q - p) * i / n for p, q in zip(a, b)) for i in range(n + 1)]; t = [(x, y, z - sar * 4 * (i / n) * (1 - i / n)) for i, (x, y, z) in enumerate(t)]; [cubuk(u, v, .009, "Siyah") for u, v in zip(t, t[1:])]; k = max(2, int(math.dist(a, b) / ara))
        for i in range(k): f = (i + .5) / k; x, y, z = (p + (q - p) * f for p, q in zip(a, b)); z -= sar * 4 * f * (1 - f); kutu((x, y, z - .07), (.06, .06, .09), renk, uzak=False)


def harf(metin, *a, font="georgiab.ttf", **k):
    """Tabela yazısı, seçilen yazı tipiyle (yoksa kitin kendi yazısı)."""
    y = "C:/Windows/Fonts/" + font; e = K._font
    if os.path.exists(y): K._font = next((f for f in bpy.data.fonts if f.filepath == y), None) or bpy.data.fonts.load(y)
    yazi(metin, *a, **k); K._font = e


def d_tabure(x, y, z=0., h=.74, renk="Kirmizi", ayak="Siyah"):
    """Yüksek demir tabure, minderli."""
    kutu((x, y, z + h), (.36, .36, .08), renk, uzak=False); kutu((x, y, z + h - .055), (.34, .34, .03), ayak, uzak=False); [kutu((x + a * .15, y + b * .15, z + h / 2 - .04), (.03, .03, h - .07), ayak, uzak=False) for a in (-1, 1) for b in (-1, 1)]; [kutu((x + a * .15, y, z + .24), (.025, .3, .025), ayak, uzak=False) for a in (-1, 1)]


def y_masa(x, y, en=1.2, der=.7, z=0., h=1.04, renk="Ahsap", tabure=()):
    """Yüksek ahşap masa; tabure: [(dx, dy)]."""
    kutu((x, y, z + h - .03), (der, en, .06), renk, uzak=False); [kutu((x + a * (der / 2 - .06), y + b * (en / 2 - .06), z + h / 2 - .03), (.05, .05, h - .06), "Siyah", uzak=False) for a in (-1, 1) for b in (-1, 1)]; carpisma_kutu((x, y, z + h / 2), (der, en, h)); [d_tabure(x + a, y + b, z) for a, b in tabure]


def kafes_(a, b, z0, z1, ara=.22, renk="Siyah"):
    """a-b arasında kare gözlü ince kafes (iki yüzü de görünür)."""
    L = math.dist(a, b); n, m = max(1, round(L / ara)), max(1, round((z1 - z0) / ara))
    with yerel(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))): [kutu((L * i / n, 0, (z0 + z1) / 2), (.03 if i % n else .07, .03 if i % n else .07, z1 - z0), renk, uzak=False) for i in range(n + 1)]; [kutu((L / 2, 0, z0 + (z1 - z0) * j / m), (L, .03, .03), renk, uzak=False) for j in range(m + 1)]; carpisma_kutu((L / 2, 0, (z0 + z1) / 2), (L, .08, z1 - z0))


def ac_(kod, kapi=None, renk="Antrasit", ust=2.78, modul=1.4, kayit=(2.3,), etek=0., ic="BeyazKirli"):
    """Dükkânın sahte vitrinini söküp yerine gerçek cam, açık kapı ve içi gezilen oda için boşluk açar (ölçü ICLER'den)."""
    q = ICLER[kod]; x, y, w, z, h = (q[k] for k in "xywzh"); y0, y1 = y - w / 2, y + w / 2; ust += z - .13; oyuk(x - .5, y0 + .03, x + .36, y1 - .03, z, ust); kapi = kapi or [(y + dict(KOKOREC=.78, NAR=-.72).get(kod, 0), 1.2, z + 2.12)]
    def on(): on_cam(y0 + .05, y1 - .05, z, ust, [(a if abs(a) < 90 else y, b, c) for a, b, c in kapi], renk, modul, kayit, x=x, etek=etek); kutu((x - .13, y, (ust + z + h) / 2), (.08, w, z + h - ust), ic, uzak=False); kutu((x + .02, y, z - .02), (.16, w, .03), "Metal", uzak=False)
    sonra(on)


def kis_bahcesi(x0, x1, y0, y1, H, ust, kapi=(), renk="Siyah", modul=1.25, kayit=(2.35,), etek=0., yan=(True, True), z=.13, ic=.35):
    """Binanın önüne çıkan üç yanı cam oda kabuğu. Uzaktan koyu cam, yakından saydam; arkası odaya açık."""
    n, m = max(2, round((y1 - y0) / 2.2)), max(1, round((x1 - x0) / 2.2)); on = cephe("camduvar", ara=(y1 - y0) / n, en=(y1 - y0) / n - .12, boy=ust - .4, den=.2, say=n, denizlik=False, bos=.02); yn = cephe("camduvar", ara=(x1 - x0) / m, en=(x1 - x0) / m - .12, boy=ust - .4, den=.2, say=m, denizlik=False, bos=.02)
    kutle(dik(x0, y0, x1, y1), 1, H, duvar=renk, cephe=None, kenar={1: on, **({0: yn} if yan[0] else {}), **({2: yn} if yan[1] else {})}, parapet=.02, esya=False); oyuk(x0 - ic, y0 + .08, x1 + .3, y1 - .08, z, ust)
    if yan[0]: oyuk(x0 + .06, y0 - .3, x1 - .08, y0 + .3, z, ust)
    if yan[1]: oyuk(x0 + .06, y1 - .3, x1 - .08, y1 + .3, z, ust)
    def f():
        on_cam(y0 + .08, y1 - .08, z, ust, kapi, renk, modul, kayit, x=x1 - .05, etek=etek, der=.12); m_ = (x0 + x1) / 2; b = (x1 - x0) / 2
        for s, v in ((-1, yan[0]), (1, yan[1])):
            if v:
                with yerel(m_, y0 if s < 0 else y1, 90 * s): on_cam(-b + .08, b - .08, z, ust, (), renk, modul, kayit, x=-.05, etek=etek, der=.12)
    sonra(f); plaka(dik(x0, y0, x1 + .02, y1), 0, z - .01, "Antrasit"); [kutu((x1 - .06, y, H / 2), (.16, .16, H), renk) for y in (y0 + .06, y1 - .06)]


def halka_(cx, cy, r0, r1, a0, a1, n=6): return yay(cx, cy, r1, a0, a1, n) + yay(cx, cy, r0, a1, a0, n)


def capraz_sandalye(x, y, don=0, z=0., renk="Ahsap"):
    """Arkalığı çapraz ahşap kafe sandalyesi."""
    with yerel(x, y, don, z): [kutu((a * .19, b * .19, .22), (.035, .035, .44), "Kahve", uzak=False) for a in (-1, 1) for b in (-1, 1)]; kutu((0, 0, .455), (.43, .43, .035), renk, uzak=False); [kutu((-.2, b * .19, .68), (.035, .035, .46), "Kahve", uzak=False) for b in (-1, 1)]; kutu((-.2, 0, .89), (.035, .42, .06), renk, uzak=False); cubuk((-.2, -.17, .5), (-.2, .17, .86), .014, renk); cubuk((-.2, .17, .5), (-.2, -.17, .86), .014, renk)


def kafe_masa(x, y, z=0., sandalye=(0, 180), renk="Ahsap", kare=True, h=.75): d_masa(x, y, .36, h, renk, z, kare=kare); [capraz_sandalye(x + .66 * math.cos(math.radians(a)), y + .66 * math.sin(math.radians(a)), a + 180, z) for a in sandalye]


# ================================================================ kuzey: Crown Hotel - çember
@bina("S06")
def s06():
    H = apt(6, 4, "Beyaz", [("EVRİM KIRTASİYE", "Mavi", "Beyaz", None), ("SWEET HOLES", "Pembe", "Bordo", None, .8), ("ÇINAR PASTANESİ", "Bordo", "Krem", "Bordo")], balk="yok", ara=3.0, on=cephe("serit", ara=3.0, en=2.5, boy=1.5, den=.9, say=4, denizlik=False))
    with onde(6) as (P, L):
        for k in range(3): [kutu((.05, -L / 2 + 3 * i, 3.9 + 3.05 * k + 1.65), (.1, .42, 1.5), "Kahve") for i in range(1, 4)]
        kalin([(.5, L / 2 - 4.6, 4.3), (.5, L / 2 - .4, 4.3), (.9, L / 2 - .4, H + .5), (.9, L / 2 - 3.2, H + .5)], (-.35, 0, 0), "PanelKahve"); kutu((.08, -L / 2 + .8, 8.6), (.16, 1.6, 9.2), "GriKoyu")


@bina("CROWN")
def crown():
    with onde(8) as (P, L):
        g, h, n = 3.9, 3.15, 9; e = L / 2; H = 2 * g + (n - 1) * h
        cam = cephe("camduvar", ara=L / 5, en=L / 5 - .7, boy=3.0, den=.25, say=5, denizlik=False, bos=.1); od = cephe("koyu", ara=3.1, en=2.5, boy=2.25, den=.12, say=4, denizlik=False, bos=.1); yn = cephe("dar", ara=3.6, en=1.0, boy=1.5, den=.9)
        kutle(dik(-2, -e, 1.5, e), 2, g, duvar="BejTas", cephe=None, kenar={1: [cam, None]}, parapet=.8, esya=False); [pencere(1.5, y, g + .3, 2.5, 3.0, "camduvar", 0, "Antrasit") for y in (-6.7, -3.5, 7.0)]   # krem taş giriş, tabelanın arkası düz duvar
        kutle(P, n + 1, h, zemin_h=2 * g - h, duvar="Beyaz", cephe=yn, zemin=None, kenar={0: [None, None, *[od] * n]}, parapet=1.3)
        for k in range(1, n):
            z = 2 * g + (k - 1) * h
            if k > 0:
                for s in (-1, 1): balkon(s * (e / 2 + .55), e - 1.5, z, 1.35, "cam")
        kutu((.55, 0, (2 * g + H + 3) / 2), (1.1, 2.2, H + 3 - 2 * g), "Beyaz"); [pencere(1.1, 0, 2 * g + .7 + k * h, .7, 2.0, "koyu", 0, None) for k in range(n - 1)]   # ortadaki beyaz kule
        kutu((-3.0, e + .12, (2 * g + H + 1.6) / 2), (5.0, .5, H + 1.6 - 2 * g), "Bordo"); kutu((.9, e + .1, (2 * g + H + 1) / 2), (1.4, .35, H + 1 - 2 * g), "Bordo"); kutu((-6, 0, H + 1.9), (5, 6, 2.6), "Antrasit")   # bordo yan kanat, çatı katı
        tac(2.6, 6.2, 1.5, x=1.52); yazi("CROWN SALAMIS", 1.52, 2.6, 5.55, .66, "KahveKoyu", yon=0, kalin=.1); yazi("HOTEL", 1.52, 2.6, 4.75, .5, "KahveKoyu", yon=0, kalin=.1, aralik=1.4)
        kalin([(1.5, -1.2, 7.75), (3.2, -1.2, 8.05), (3.2, 8.4, 8.05), (1.5, 8.4, 7.75)], (0, 0, .28), "Beyaz"); [kutu((1.6, 2.6 + s_ * 1.62, 1.75), (.36, .34, 2.75), "KahveKoyu") for s_ in (-1, 1)]; kutu((1.6, 2.6, 3.1), (.36, 3.58, .4), "KahveKoyu"); [kutu((x_, 2.6, z_), (.03, y_, .03), "SariAcik", uzak=False) for x_, y_, z_ in ((3.72, 6.2, .13), (3.22, 6.2, .27))]   # taş portal, kalkık saçak, ışıklı basamak
        plaka(dik(1.4, -.6, 2.7, 5.8), 0, .4, "BejTas", kati=True); merdiven(2.7, 2.6, 6.2, 2, 0, yuk=.15, der=.5, renk="BejTas", z=.11)
        kis_bahcesi(1.5, 4.0, -e, -1.0, 3.12, 2.75, [(-2.0, 1.3, 2.35)], "KahveKoyu", 1.2); oyuk(-5.2, -e + .1, 1.35, -1.1, .13, 3.2); oyuk(1.3, -e + .1, 1.9, -1.1, .13, 2.75); q = ICLER["LOBI"]; ya, yb = q["y"] - q["w"] / 2 + .03, q["y"] + q["w"] / 2 - .03; oyuk(-5.8, ya, 1.9, yb, .41, 3.25)   # soldaki kış bahçesi ve lobi girişi
        def on():
            [kutu((1.42, y, 1.83), (.3, .42, 2.86), "BejTas", uzak=False, kati=True) for y in (1.0, 4.2)]; kutu((1.42, 2.6, 3.0), (.3, 3.0, .5), "BejTas", uzak=False); on_cam(1.2, 4.0, .41, 2.76, [(2.6, 1.7, 2.6)], "Metal", 1.4, x=1.42); on_cam(ya, .8, .41, 3.25, (), "Antrasit", 1.4, x=1.42); on_cam(4.4, yb, .41, 3.25, (), "Antrasit", 1.5, x=1.42); kutu((1.3, q["y"], 3.36), (.08, q["w"], .24), "Beyaz", uzak=False)
        sonra(on); [cubuk((3.7, y, .5), (3.7, y, 1.35), .025, "Metal") for y in (.05, 5.15)]; [cubuk((1.7, y, 1.35), (3.7, y, 1.2), .03, "Metal") for y in (.05, 5.15)]
        for y0_, y1_ in ((-8.3, -6.4), (-6.2, -4.3), (-4.1, -2.9)): w_ = y1_ - y0_; saksi(dik(4.15, y0_, 4.8, y1_), .62, .08, "KahveKoyu"); lata((4.82, y0_), (4.82, y1_), .12, .6, ("Ahsap", "Bakir", "Ahsap"), .14, .012, .03, uzak=True); kutu((4.86, (y0_ + y1_) / 2, .13), (.03, w_, .03), "SariAcik", uzak=False)
        kalin([(4.9, -2.6, .1), (4.9, -1.5, .1), (4.9, -1.5, 2.3), (4.9, -2.6, 1.7)], (-.16, 0, 0), "KahveKoyu"); [kalin([(4.92 + k * .015, -2.05 + r * math.cos(math.tau * i / 20), 1.35 + r * math.sin(math.tau * i / 20)) for i in range(20)], (-.02, 0, 0), c) for k, (r, c) in enumerate(((.46, "Beyaz"), (.43, "Siyah")))]; tac(-2.05, 1.28, .3, x=4.92); yazi("CROWN", 4.95, -2.05, 1.6, .11, "Beyaz", yon=0, kalin=.02); yazi("LOUNGE", 4.95, -2.05, 1.08, .09, "Beyaz", yon=0, kalin=.02)
        kutu((4.1, -4.7, 3.0), (.14, 7.3, .3), "KahveKoyu"); [ip_lamba([(4.2, -8.3 + 1.8 * i, 2.95), (4.2, -6.5 + 1.8 * i, 2.95)], .14, .3) for i in range(4)]; [ip_lamba([(3.05, y, 7.95), (3.05, y, 7.95 - b)], 0, .26) for y, b in ((-1.0, 3.4), (-.6, 2.6), (-.2, 3.1), (.2, 2.2), (6.2, 2.4), (6.7, 3.2), (7.2, 2.6), (7.7, 3.5), (8.2, 2.9))]


@bina("S11")
def s11():
    """Gloria Jean's: iki kat siyah yatay lata, beyaz el yazısı, siyah tenteler. Solunda bakır rengi çelik çerçeveli Tek Yön."""
    with onde(11) as (P, L):
        kutle(P, 5, 3.05, zemin_h=3.9, duvar="Krem", cephe=YAN, zemin=None, kenar={0: [VIT(L / 2, 2, 3.9), cephe("camduvar", ara=L / 3, en=L / 3 - .2, boy=1.9, den=.5, say=3, denizlik=False), YAN]})
        for k in range(2, 5): balkon(0, L - .4, 3.9 + (k - 1) * 3.05, 1.1, "dolu", "Krem")
        [kutu((.16, 0, z), (.12, L, .15), "Siyah") for z in [2.92 + .2 * i for i in range(8)] + [6.05 + .2 * i for i in range(5)]]; kutu((.08, 0, 3.6), (.08, L, 1.5), "Antrasit", uzak=False); [kutu((.12, s * (L / 2 - .12), 3.5), (.26, .24, 7.0), "Siyah") for s in (-1, 1)]
        kutu((.25, .3, 3.72), (.1, 4.9, 1.0), "Siyah"); harf("Gloria Jean's", .31, .55, 3.82, .62, "Beyaz", yon=0, kalin=.05, font="segoescb.ttf"); yazi("COFFEES", .31, 1.4, 3.34, .16, "Beyaz", yon=0, kalin=.03, aralik=1.3)
        with yerel(.3, -2.35, 0, 3.62): kalin([(.05, .30 * math.cos(math.radians(a)), .30 * math.sin(math.radians(a))) for a in range(180, 361, 20)], (-.05, 0, 0), "Turuncu"); kutu((.03, 0, .03), (.06, .72, .06), "Turuncu", uzak=False); [cubuk((.04, .1 * i, .14), (.04, .1 * i + .06, .34), .018, "Beyaz") for i in (-1, 0, 1)]   # fincan
        tente(0, L - .6, 2.92, 1.5, "Siyah", .2); ac_("GLORIA", [(1.0, 1.7, 2.3)], "Siyah")
        [kafe_masa(1.35 + 1.55 * (i % 2), -2.6 + 1.75 * (i // 2), .11, (0, 180) if i % 2 else (90, 270), "KahveKoyu", False) for i in range(4)]; silindir(2.9, 3.3, .1, .2, .25, "GriKoyu", n=10); silindir(2.9, 3.3, .2, 3.4, .025, "Metal", n=6); kalin([(2.9, 3.3, 1.0), (2.9, 3.85, 1.2), (2.9, 3.95, 2.6), (2.9, 3.6, 3.3), (2.9, 3.3, 3.4)], (.02, 0, 0), "Turuncu")   # yelken bayrak
        # Tek Yön
        y0, y1, X = -10.69, -4.09, 1.9; m = (y0 + y1) / 2; BK = "Bakir"; kis_bahcesi(-2.9, X, y0, y1, 3.12, 2.72, [(m + .3, 2.0, 2.5)], "Siyah", 1.1, (1.25,), yan=(True, False))
        [kutu((x, y, 1.55), (.16, .16, 3.1), BK) for x, y in ((X + .03, y0), (X + .03, m - .85), (X + .03, m + 1.45), (X + .03, y1), (-.4, y0), (-2.8, y0))]; kutu((X + .04, m, 2.86), (.18, y1 - y0 + .16, .16), BK); kutu(((X - 2.9) / 2, y0 - .02, 2.86), (X + 2.9, .16, .16), BK); kutu((X + .04, m, 3.06), (.2, y1 - y0 + .1, .1), "KahveKoyu")
        lata((X + .75, m + 1.55), (X + .75, y1), .11, .95, ("Ahsap", "Bakir", "Ahsap"), .16, .012, .04, uzak=True); kutu((X + .4, (m + 1.55 + y1) / 2, .5), (.68, y1 - m - 1.6, .84), "KahveKoyu", kati=True)
        kutu((X + .1, m + .3, 3.86), (.16, 5.6, 1.35), "Antrasit"); harf("TEK YÖN", X + .18, m - .25, 3.95, .92, "Beyaz", yon=0, kalin=.12, font="georgiab.ttf"); kutu((X + .28, m - .2, 3.36), (.12, 4.4, .06), "Beyaz", uzak=False); kutu((X + .24, m + 2.35, 3.8), (.1, .5, .14), "Beyaz", uzak=False); kalin([(X + .24, m + 2.55, 3.62), (X + .24, m + 2.95, 3.8), (X + .24, m + 2.55, 3.98)], (.05, 0, 0), "Beyaz"); [cubuk((X, m + .3 + s * 2.6, 4.4), (X - 1.6, m + .3 + s * 2.6, 3.2), .04, BK) for s in (-1, 1)]


@bina("S13")
def s13():
    apt(13, 4, "Hardal", balk="tek", tur="demir", renk="BeyazKirli", ara=3.7, zd="Hardal")
    with onde(13) as (P, L): kutu((-6, L / 2 + .25, 7), (.6, .5, 11), "Metal"); kutu((-6, L / 2 + .5, 12.6), (.6, 1.0, .5), "Metal"); tabela("", 0, L - .3, 3.4, "Kahve")   # dıştaki havalandırma borusu


@bina("S15")
def s15():
    apt(15, 4, "Krem", [("WESTERN UNION", "Siyah", "Sari", None), ("CEP KOKOREÇ", "Kirmizi", "Beyaz", "Kirmizi"), ("NAR CAFE", "Beyaz", "Kirmizi", None)], balk="cift", tur="demir", renk="Kahve", ara=3.53)
    with onde(15) as (P, L): ek_dukkan(L / 2 + 5.2, 9.2, -9.5, 1.2, 3.7, "OKTAY USTA YEMEKLERİ", "GriKoyu", "Beyaz", "GriKoyu")


@bina("UZUN")
def uzun():
    with onde(19) as (P, L):
        g, h = 3.8, 3.2; e = L / 2; d = min(p[0] for p in P); B = g + 2 * h
        cam = cephe("camduvar", ara=L / 5, en=L / 5 - .1, boy=2.9, den=.15, say=5, denizlik=False, bos=.05); yn = cephe("camduvar", ara=2.6, en=2.45, boy=2.8, den=.15, denizlik=False, bos=.1); od = cephe("balkon", ara=L / 4, en=2.5, boy=2.4, den=.1, say=4, denizlik=False, perde=0)
        kutle(P, 3, h, zemin_h=g, duvar="GriKoyu", cephe=yn, kenar={0: cam, 2: YAN}, parapet=0, cati=None, esya=False)
        petek(-e - .6, e + .6, 0, B + .4, 1.0, 1.55, tohum=4)
        for s in (-1, 1):   # kafes yan duvarlara döner
            with yerel(d / 2, s * e, 90 * s): petek(d / 2 - .4, -d / 2 + (-1.0 if s > 0 else 0) + .4, 0, B + .4, .75, 1.55, tohum=6 + s)
        plaka(dik(d, -e - .7, 1.1, e + .7), B + .25, B + .6, "Beyaz")
        for k in range(7):   # her kat biraz geri çekilir, beyaz döşemeler bir sağa bir sola açılır
            z = B + .6 + k * h; g0 = -.35 * k; w = e - .22 * k; kutle(dik(d, -w, g0 - .9, w), 1, h, taban=z, duvar="GriAcik", cephe=YAN, kenar={1: od}, parapet=.02 if k < 6 else .9, cati="DuzCati", esya=k == 6)
            a, b = (1.5, .3) if k % 2 else (.3, 1.5); Q = [(g0 - .9, -w - .4), (g0 + a, -w - .4), (g0 + b, w + .4), (g0 - .9, w + .4)]; plaka(Q, z - .02, z + .3, "Beyaz")
            kalin([(g0 + a - .1, -w - .3, z + .3), (g0 + b - .1, w + .3, z + .3), (g0 + b - .1, w + .3, z + 1.2), (g0 + a - .1, -w - .3, z + 1.2)], (-.05, 0, 0), "MaviGri")
        kutu((3.4, -e + .6, 2.0), (.5, 3.0, 4.0), "GriAcik", kati=True); tac(-e + .6, 3.0, .7, x=3.65); yazi("CROWN SALAMIS", 3.65, -e + .6, 2.55, .26, "Altin", yon=0); yazi("SUITES", 3.65, -e + .6, 2.15, .24, "Altin", yon=0); yazi("UZUN GROUP", 1.05, 1.6, 4.35, .7, "Antrasit", yon=0, kalin=.12); kutu((.98, 1.6, 4.35), (.12, 6.0, 1.1), "Beyaz")
        tabela("MONTRA DÖVİZ", e - 2.2, 3.6, 3.2, "Lacivert", "Beyaz", h=.6, x=1.0); saksi(dik(2.4, 1, 3.6, e), .6, .18, "Beyaz")


@bina("S22")
def s22():
    with onde(22) as (P, L):
        kutle(P, 4, 3.05, zemin_h=3.9, duvar="Beyaz", cephe=YAN, zemin=None, kenar={0: [VIT(L / 3, 3, 3.9), cephe("balkon", ara=L / 3, en=2.2, boy=2.2, den=.1, say=3, denizlik=False, bos=.2)]}, silme=("GriAcik", .2, .06))
        for k in range(1, 4): balkon(0, L - .3, 3.9 + (k - 1) * 3.05, 1.3, "demir", "Antrasit")
        dukkanlar(L, 3.9, [("GÜNEŞ KIRTASİYE", "Sari", "Siyah", None), ("D&P PARFÜM", "Siyah", "Altin", "Kiremit")])


@bina("BARCODE")
def barcode():
    """Önü tamamen açık bar: çıtalı ahşap çatılı teras, açıklığın üstünde kara tahta menüler, siyah kafes, yüksek masalar."""
    apt(25, 5, "BeyazKirli", [("YAPI KIRTASİYE", "Mavi", "Beyaz", None), ("", "Siyah", "Beyaz", None, 1.4)], balk="cift", tur="dolu", renk="Beyaz", ara=3.95, silme=("Krem", .22, .07))
    with onde(25) as (P, L):
        y0, y1, z, X = 3.3 - 4.55, 3.3 + 4.55, .13, 3.45; m = (y0 + y1) / 2; w = y1 - y0; oyuk(-.45, y0 + .04, .3, y1 - .04, z, 2.72)
        plaka(dik(0, y0, X, y1), 0, z - .015, "KahveKoyu", kati=True); [kutu((X / 2, y0 + w * (i + .5) / 46, z - .012), (X, w / 46 - .02, .024), ("KahveKoyu", "Kahve", "KahveKoyu")[(i * 5 + i // 4) % 3], uzak=False) for i in range(46)]
        def on():
            kutu((-.1, m, 3.2), (.16, w, .98), "KahveKoyu", kati=True); [kutu((-.06, y, 1.7), (.26, .2, 3.14), "KahveKoyu", kati=True) for y in (y0 + .1, y1 - .1)]; kutu((.12, m, 2.66), (.12, w, .1), "Ahsap", uzak=False); kutu((.12, m, 3.34), (.12, w, .08), "Ahsap", uzak=False)
            rn = random.Random(5); n = 10; g = (w - .5) / n
            for i in range(n):   # kara tahta menüler
                y = y0 + .25 + g * (i + .5); kutu((.12, y, 3.0), (.05, g - .06, .6), "Antrasit", uzak=False); [kutu((.13, y + b * (g / 2 - .03), 3.0), (.08, .05, .64), "Ahsap", uzak=False) for b in (-1, 1)]; kutu((.147, y, 3.23), (.006, g * .5, .035), "Beyaz", uzak=False)
                for j in range(8): q = rn.uniform(.25, .5) * g; kutu((.147, y - g * .36 + q / 2, 3.16 - .052 * j), (.006, q, .012), "BeyazKirli", uzak=False); kutu((.147, y + g * .3, 3.16 - .052 * j), (.006, g * .1, .012), "BeyazKirli", uzak=False)
        sonra(on)
        # çatı: direkler, kirişler, sık çıtalar, üstünde koyu örtü
        [kutu((x, y, 1.72), (.13, .13, 3.44), "KahveKoyu", kati=True) for x in (X - .08,) for y in (y0 + .08, y0 + w / 3, y0 + 2 * w / 3, y1 - .08)]; [kutu((x, m, 3.44), (.12, w, .16), "KahveKoyu", uzak=False) for x in (1.2, 2.3)]; kutu((X - .05, m, 3.5), (.16, w + .1, .3), "KahveKoyu")
        [kutu((X / 2, y0 + .1 + (w - .2) * i / 36, 3.55), (X, .07, .06), ("Ahsap", "Kahve")[i % 2], uzak=False) for i in range(37)]; plaka(dik(.02, y0, X + .12, y1), 3.6, 3.68, "Antrasit")
        [kutu((X / 2, y0 + .3 + (w - .6) * i / 9, 3.3), (X, .012, .012), "Siyah", uzak=False) for i in range(10)]; [kutu((.4 + .55 * i, m, 3.3), (.012, w, .012), "Siyah", uzak=False) for i in range(6)]   # sarmaşığın teli
        kutu((X + .1, m, 3.98), (.14, 4.6, .74), "Siyah"); yazi("BARCODE", X + .17, m + .55, 3.98, .42, "Beyaz", yon=0, kalin=.04, aralik=1.12); q = m - 2.05
        for i, t in enumerate((.05, .02, .08, .03, .03, .06, .02, .09, .03, .05)): kutu((X + .18, q + t / 2, 3.98), (.03, t, .5), "Beyaz", uzak=False); q += t + .035
        # kenarlar: siyah kafes; önde giriş boşluğu
        kafes_((.25, y0 + .06), (X - .1, y0 + .06), z, 2.3); kafes_((.25, y1 - .06), (X - .1, y1 - .06), z, 1.25); kafes_((X - .06, y0 + .1), (X - .06, y0 + w / 3), z, 1.15); kafes_((X - .06, y0 + 2 * w / 3), (X - .06, y1 - .1), z, 1.15)
        for y, r in ((y0 + 1.35, "Ahsap"), (y0 + 3.6, "Hardal"), (y1 - 1.25, "Ahsap")): y_masa(2.35, y, 1.25, .7, z, renk=r, tabure=((-.62, -.32), (-.62, .32), (.6, -.32), (.6, .32)))
        [d_tabure(.62, y0 + .8 + .8 * i, z) for i in range(4)]
        for y, r in ((y0 + 1.4, "Ahsap"), (y1 - 1.5, "Hardal")): y_masa(X + 1.25, y, 1.2, .7, .11, renk=r, tabure=((-.6, -.3), (-.6, .3), (.6, -.3), (.6, .3)))   # kaldırıma taşan masalar
        for x in (1.0, 2.6): [silindir(x, y0 + 1.1 + 1.72 * i, 2.62, 2.86, .1, "Ahsap", n=10, r2=.075, uzak=False) or kutu((x, y0 + 1.1 + 1.72 * i, 2.6), (.08, .08, .05), "SariAcik", uzak=False) or kutu((x, y0 + 1.1 + 1.72 * i, 3.2), (.012, .012, .7), "Siyah", uzak=False) for i in range(5)]   # ahşap kova lambalar


@bina("KEYFI")
def keyfi():
    """Solda Ehl-i Keyf (öne çıkan siyah ahşap cephe), ortada eNtantuni, sağda Nook."""
    with onde(28) as (P, L):
        d = min(p[0] for p in P); q = [ICLER[k] for k in ("EHLIKEYF", "ENTANTUNI", "NOOK")]; m = q[0]["y"] + q[0]["w"] / 2 + .18
        for y0, y1, kat, c, r in ((-L / 2, m, 5, "Krem", "Krem"), (m, L / 2, 4, "Beyaz", "Beyaz")):
            w = y1 - y0; n = 3 if w > 9 else 2; kutle(dik(d, y0, 0, y1), kat, 3.05, zemin_h=3.9, duvar=c, cephe=YAN, zemin=None, kenar={1: [VIT(w / n, n, 3.9), cephe("balkon", ara=w / n, en=2.3, boy=2.2, den=.1, say=n, denizlik=False, bos=.2)]})
            for k in range(1, kat): [balkon(y0 + w / n * (i + .5), w / n - .7, 3.9 + (k - 1) * 3.05, 1.2, "demir", "Antrasit") for i in range(n)]
        # Ehl-i Keyf: kaldırıma çıkan siyah lata kabuk, 1.4 m alın, aralarında bronz cam, fenerler
        y0, y1 = -L / 2 + .06, m - .04; w = y1 - y0; X = 1.6; yo = (y0 + y1) / 2; kutle(dik(0, y0, X, y1), 1, 4.2, duvar="KahveKoyu", cephe=None, kenar={1: cephe("camduvar", ara=w / 4, en=w / 4 - .5, boy=2.2, den=.25, say=4, denizlik=False, bos=.1)}, parapet=.02, esya=False); oyuk(-.5, y0 + .1, X + .3, y1 - .1, .13, 2.68)
        lata((X, y0 - .05), (X, y1 + .05), 2.72, 4.22, ("Siyah", "KahveKoyu", "Siyah"), .15, .012, .06, yatay=True, uzak=True); [lata(a, b, 2.72, 4.22, ("Siyah", "KahveKoyu"), .15, .012, .04, yatay=True) for a, b in (((0, y0), (X, y0)), ((X, y1), (0, y1)))]
        def on():
            G = (y1 - y0 - .3) / 4; on_cam(y0 + .15, y1 - .15, .13, 2.7, [(y0 + .15 + G * 2.5, 1.5, 2.3)], "Siyah", G / 2, (2.32,), x=X - .06, der=.14, etek=.18)
            for i in range(5): y = y0 + .16 + (w - .32) * i / 4; kutu((X - .02, y, 1.4), (.2, .34, 2.6), "Siyah", uzak=False); [kutu((X + .1, y, 1.4), (.03, .3 - .1 * j, 2.6), ("KahveKoyu", "Siyah")[j], uzak=False) for j in (0, 1)]; kutu((X + .2, y, 2.12), (.14, .14, .24), "Siyah", uzak=False); kutu((X + .2, y, 2.1), (.1, .15, .16), "SariAcik", uzak=False); kutu((X + .2, y, 2.27), (.18, .18, .04), "Siyah", uzak=False)
        sonra(on); harf("ehl-i keyf", X + .07, yo + .9, 3.46, .82, "Beyaz", yon=0, kalin=.07, font="FORTE.TTF"); yazi("LIVE MUSIC", X + .07, yo - 2.9, 3.5, .26, "Beyaz", yon=0, kalin=.03); yazi("BAR", X + .07, yo - 2.9, 3.14, .22, "Beyaz", yon=0, kalin=.03)
        kutu((X + .85, y0 + .1, 3.7), (1.1, .16, .95), "Siyah"); [harf("ehl-i keyf", X + .85, y0 + .1 + s * .09, 3.68, .26, "Beyaz", yon=90 * s, kalin=.02, font="FORTE.TTF") for s in (-1, 1)]; silindir(X + .85, y0 + .1, 0, 3.25, .05, "GriKoyu", n=8, kati=True)
        kutu((X + .55, y1 - .25, 2.4), (.16, .16, 4.8), "Metal", kati=True); kutu((X + .75, y1 - .25, 4.95), (2.3, .22, .72), "Metal"); [kutu((X + .75, y1 - .25 + s * .12, 4.95), (2.1, .02, .54), "Siyah") for s in (-1, 1)]; [yazi("LIVE MUSIC TONIGHT", X + .75, y1 - .25 + s * .14, 4.95, .17, "Kirmizi", yon=90 * s, kalin=.01) for s in (-1, 1)]   # ışıklı konsol tabela
        # eNtantuni ve Nook
        t = q[1]; tabela("eNtantuni", t["y"], t["w"] + .1, 3.4, "Kirmizi", "Beyaz", h=.85); tente(t["y"], t["w"] - .1, 2.95, 1.4, "Kirmizi"); ac_("ENTANTUNI", [(t["y"] + 1.1, 1.1, 2.25)], "Kirmizi"); [d_masa(1.5 + 1.5 * (i % 2), t["y"] - .9 + 1.8 * (i // 2), .34, .74, "Beyaz", .11, (0, 180), "Kirmizi") for i in range(3)]
        t = q[2]; y = t["y"]; kutu((.12, y, 3.42), (.24, t["w"] + .2, 1.0), "Siyah"); harf("NOOK", .24, y - .7, 3.45, .62, "Turuncu", yon=0, kalin=.08, font="impact.ttf"); yazi("PUB & BAR", .24, y + 1.35, 3.4, .26, "Beyaz", yon=0, kalin=.04); ac_("NOOK", [(y - 1.6, 1.3, 2.3)], "Siyah", ic="Siyah"); [kutu((.12, y + s * (t["w"] / 2 + .02), 1.5), (.26, .26, 2.9), "KahveKoyu") for s in (-1, 1)]; [silindir(1.6, y + b, .11, 1.12, .3, "KahveKoyu", n=12) or silindir(1.6, y + b, 1.12, 1.17, .38, "Siyah", n=14) for b in (.4, 2.0)]; [d_tabure(1.6 + a, y + b, .11, .72, "Siyah") for b in (.4, 2.0) for a in (-.62, .62)]


@bina("QBAR")
def qbar():
    """Köşedeki Q Bar: önde ve yan sokakta siyah çerçeveli cam kış bahçesi, üstünde asma katın camı ve dev kırmızı Q, onun üstünde köşesi yuvarlak krem daireler."""
    with onde(31) as (P, L):
        d, a, b, yb, yy, xg, xk = min(p[0] for p in P), -L / 2, L / 2 - .08, -2.55, 5.05, -2.2, -6.45; z, Z1, Z2 = .13, 3.08, 5.68
        SI = lambda n, w: cephe("camduvar", ara=w / n, en=w / n - .12, boy=2.6, den=.2, say=n, denizlik=False, bos=.02); CO = "Krem"
        plaka(dik(xg, a, 0, yb), 0, .11, "Parke", kati=True); plaka(dik(xg, yb, 0, b), 0, z - .01, "Antrasit"); plaka(dik(xk, yy, xg, b), 0, z - .01, "Antrasit")
        # gövde: solda eczane, sağda barın iki kat yüksek camı
        kutle(dik(d, a, xg, yb), 1, 5.95, duvar=CO, cephe=None, kenar={1: cephe("vitrin", ara=2.1, en=1.95, boy=2.5, den=.12, say=2, denizlik=False, bos=.05), 0: YAN, 3: YAN}, parapet=.02, esya=False)
        kutle(dik(d, yb, xg, yy), 1, 5.95, duvar=CO, cephe=None, kenar={1: cephe("camduvar", ara=2.5, en=2.4, boy=2.2, den=3.3, say=3, denizlik=False, bos=.02), 3: YAN}, parapet=.02, esya=False)
        kutle([(xg, yb), (0, yb), (0, b), (xk, b), (xk, yy), (xg, yy)], 1, 3.3, duvar="Siyah", cephe=None, kenar={1: SI(5, b - yb), 2: SI(4, -xk)}, parapet=.02, cati="DuzCati", esya=False)
        oyuk(xk + .1, yb + .1, .4, b + .4, z, Z1); oyuk(xg - .3, yb + .1, xg + .3, yy + .3, 3.4, 5.66); oyuk(-5.35, yy - .3, xg + .3, yy + .3, 3.4, 5.66)
        def on():
            on_cam(yb + .06, b - .02, z, 3.04, kapi=[(1.3, 1.9, 2.35)], modul=1.2, kayit=(2.38,), der=.12, etek=.0)
            with yerel(xk / 2, b, 90): on_cam(xk / 2 + .04, -xk / 2 - .02, .86, 3.04, modul=1.05, kayit=(2.38,), der=.12)
            on_cam(yb + .1, yy, 3.42, 5.66, x=xg, modul=1.5, kati=False)
            with yerel((xg - 5.4) / 2, yy, 90): on_cam(-1.6, 1.6, 3.42, 5.66, modul=1.6, kati=False)
        sonra(on); [kutu((x, y, 1.6), (.2, .2, 3.1), "Siyah") for x, y in ((0, b), (0, yb + .05), (xk, b))]
        with yerel(xk / 2, b, 90):   # yan sokak: beton çiçeklik, kenarında beyaz ışık şeridi
            w = -xk; kutu((.0, 0, .45), (.14, w, .82), "BetonKoyu", kati=True); saksi(dik(.06, -w / 2 + .1, .56, w / 2 - .1), .78, .08, "BetonKoyu"); kutu((.57, 0, .8), (.03, w - .2, .05), "Beyaz")
        kutu((.1, (yb + b) / 2, 3.2), (.26, b - yb + .2, .3), "Siyah"); kutu((xk / 2, b + .1, 3.2), (-xk + .1, .26, .3), "Siyah")   # kış bahçesinin alnı ve dibindeki sıcak lambalar
        [kutu((.26, yb + .5 + (b - yb - 1) * i / 7, 3.0), (.12, .1, .14), "SariAcik", uzak=False) for i in range(8)]; [kutu((xk + .5 + (-xk - 1) * i / 6, b + .26, 3.0), (.1, .12, .14), "SariAcik", uzak=False) for i in range(7)]
        tente((yb + b) / 2, b - yb - .3, 3.36, 1.35, "Bordo", .2)
        # siyah alın, asma katın bordo tenteleri
        F = [(xg, yb), (xg, yy), (d + 6.5, yy), (d + 6.5, yb)]; plaka(genislet(F, .22), 5.72, 6.32, "KahveKoyu")
        for i in range(3): tente(yb + (yy - yb) * (i + .5) / 3, (yy - yb) / 3 - .14, 5.86, .85, "Bordo", xg + .2)
        with yerel((xg - 5.6) / 2, yy, 90): tente(0, 3.3, 5.86, .85, "Bordo", .2)
        # dev Q, üstünde durduğu kış bahçesinin çatısında
        with yerel(xg + 1.35, yy + .55, 38): harf("Q", .05, -.35, 4.72, 2.15, "Kirmizi", yon=0, kalin=.16); harf("Q", 0, -.35, 4.72, 2.15, "Bordo", yon=180, kalin=.02); harf("BAR", .05, 1.35, 4.15, .72, "Kirmizi", yon=0, kalin=.12); [kutu((-.06, y, 3.75), (.05, .05, .9), "Siyah", uzak=False) for y in (-.9, .1, 1.0, 1.7)]; kutu((-.06, .4, 3.72), (.05, 2.4, .05), "Siyah", uzak=False)
        klima(xg, yb + .55, 3.75, 0)
        # yan sokaktaki komşu ve arka taraf
        kutle(dik(-12.4, yy, xk - .06, b), 1, 3.3, duvar="Antrasit", cephe=None, kenar={2: cephe("vitrin", ara=1.95, en=1.8, boy=2.1, den=.12, say=3, denizlik=False, bos=.05)}, parapet=.35, esya=False); kutle(dik(d, yy, -12.46, b), 1, 3.3, duvar=CO, cephe=YAN, parapet=.6, esya=False)
        with yerel((-12.4 + xk) / 2, b, 90): tabela("", 0, 5.7, 3.12, "Siyah", h=.7); harf("ADALYA STORE", .18, 0, 3.1, .36, "Altin", yon=0, font="times.ttf")
        tabela("SÜMER ECZANESİ", (a + yb) / 2, yb - a - .2, 3.35, "Beyaz", "Kirmizi", h=.75, x=xg); kutu((xg + .75, a + .35, 4.5), (1.0, .12, .32), "Kirmizi", uzak=False); kutu((xg + .75, a + .35, 4.5), (.32, .12, 1.0), "Kirmizi", uzak=False)
        # üst katlar: köşesi yuvarlak, demir Fransız balkonlu
        r = 2.7; n = 6; B = np.array((xg, yy)); q0, q1 = B - (0, r), B - (r, 0); kose = [tuple((1 - t) ** 2 * q0 + 2 * t * (1 - t) * B + t * t * q1) for t in [i / n for i in range(n + 1)]]; Q = [(xg, a), *kose, (d, yy), (d, a)]; w0, w1 = r and yy - r - a, xg - r - d
        od = lambda w, n_: cephe("balkon", ara=w / n_, en=1.5, boy=2.15, den=.1, say=n_, denizlik=False, bos=.2, perde=.3); du = cephe("balkon", ara=.7, en=.52, boy=2.15, den=.1, say=1, denizlik=False, bos=.02, perde=0)
        kutle(Q, 4, 3.05, taban=5.95, duvar=CO, cephe=YAN, kenar={0: od(w0, 3), n + 1: od(w1, 5), **{i: du for i in range(1, n + 1)}}, silme=("Hardal", .2, .06), parapet=.95)
        for k in range(4):
            t = 5.95 + 3.05 * k; dis = genislet(Q, .5); plaka([dis[i] for i in range(1, n + 2)] + [Q[i] for i in range(1, n + 2)][::-1], t - .14, t + .04, "Hardal"); korkuluk([dis[i] for i in range(1, n + 2)], t, 1.0, "Antrasit", ara=.5, cubuk=2)
            for i in range(3): y = a + w0 * (i + .5) / 3; kutu((xg + .16, y, t - .03), (.36, 1.8, .1), CO, uzak=False); korkuluk([(xg, y - .86), (xg + .32, y - .86), (xg + .32, y + .86), (xg, y + .86)], t, 1.0, "Antrasit", ara=.3, cubuk=2); i and klima(xg, y - w0 / 6, t + .62, 0)
            for i in range(5): x = xg - r - w1 * (i + .5) / 5; kutu((x, yy + .16, t - .03), (1.8, .36, .1), CO, uzak=False); korkuluk([(x + .86, yy), (x + .86, yy + .32), (x - .86, yy + .32), (x - .86, yy)], t, 1.0, "Antrasit", ara=.3, cubuk=2); i % 2 and klima(x + w1 / 10, yy, t + .62, 90)


# ================================================================ güney: çember - Okka
@bina("S33")
def s33(): apt(33, 5, "Pembe", [("M-INK TATTOO", "Siyah", "Beyaz", None), ("TATİS DÖVİZ", "Mavi", "Beyaz", None), ("ERTÜR MOBILE", "Beyaz", "Kirmizi", "Kirmizi")], balk="cift", tur="dolu", renk="Beyaz", ara=3.8)


@bina("TOGO")
def togo():
    """To Go Coffee Time: siyah pergola, korkuluktaki dev sarı fincan, altında telefoncu ve kahveci; yanında Mysos Döner."""
    apt(36, 3, "BeyazKirli", [("", "GriKoyu", "Beyaz", None, 1.1), ("MYSOS DÖNER", "Turuncu", "Beyaz", "Turuncu")], balk="tek", tur="demir", renk="Beyaz", ara=3.9)
    with onde(36) as (P, L):
        t, k, n = ICLER["TELEFON"], ICLER["TOGO"], ICLER["MYSOS"]; y0, y1 = t["y"] - t["w"] / 2 - .1, k["y"] + k["w"] / 2 + .12; w, y, X = y1 - y0, (y0 + y1) / 2, 3.1
        ac_("TELEFON", renk="Lacivert"); ac_("TOGO", [(k["y"] + .1, 1.5, 2.3)], "Siyah", ic="Siyah"); ac_("MYSOS", [(n["y"] + 1.6, 1.4, 2.3)], "Antrasit")
        kutu((.12, t["y"], 2.98), (.2, t["w"], .3), "Lacivert"); kutu((.12, k["y"], 2.92), (.18, k["w"], .42), "BeyazKirli")   # kahve dalı resimli pano
        for dy in (-.25, .1, .4): [kalin([(.23, k["y"] + dy + .1 * math.cos(q + 1.57) * .5, 2.92 + .1 * math.sin(q + 1.57) * .5), (.23, k["y"] + dy + .17 * math.cos(q), 2.92 + .17 * math.sin(q)), (.23, k["y"] + dy - .1 * math.cos(q + 1.57) * .5, 2.92 - .1 * math.sin(q + 1.57) * .5)], (.004, 0, 0), "Yesil") for q in (.4, 1.6, 2.8)]; [kutu((.235, k["y"] + dy + a, 2.9 + b), (.01, .05, .05), "Kirmizi", uzak=False) for a, b in ((-.05, .03), (.04, -.02))]
        kutu((X / 2, y, 3.16), (X, w, .12), "Siyah"); [kutu((X / 2, y0 + w * i / 12, 3.07), (X, .06, .08), "Antrasit", uzak=False) for i in range(13)]; [kutu((x, y0 + .8 + (w - 1.6) * i / 4, 3.095), (.08, .5, .02), "SariAcik", uzak=False) for i in range(5) for x in (1.0, 2.2)]; [kutu((X - .06, y + s * (w / 2 - .06), 1.6), (.14, .14, 3.1), "Siyah", kati=True) for s in (-1, 1)]; kutu((X, y, 3.2), (.1, w + .1, .34), "Siyah")
        for z in (3.5, 3.7, 3.9, 4.1, 4.3, 4.5): kutu((X - .02, y, z), (.05, w, .06), "Antrasit")
        [kutu((X - .05, y0 + .05 + (w - .1) * i / 5, 3.95), (.05, .06, 1.25), "Antrasit") for i in range(6)]
        # dev fincan: sarı çerçeveli mezura kadranı
        c = y - .9; yy = lambda r, a: (c + r * math.cos(math.radians(a)), 4.72 + r * math.sin(math.radians(a))); A = list(range(180, 361, 15))
        for r0, r1, x, renk in ((.0, .98, X + .06, "Antrasit"), (.98, 1.12, X + .1, "Sari"), (.5, .56, X + .1, "Beyaz")): [kalin([(x, *yy(r0, a)), (x, *yy(r1, a)), (x, *yy(r1, b)), (x, *yy(r0, b))], (-.05, 0, 0), renk) for a, b in zip(A, A[1:])]
        [kalin([(X + .09, *yy(.72, a - 1.6)), (X + .09, *yy(.93, a - 1.6)), (X + .09, *yy(.93, a + 1.6)), (X + .09, *yy(.72, a + 1.6))], (-.02, 0, 0), "Beyaz") for a in range(190, 352, 10)]; kutu((X + .08, c, 4.74), (.1, 2.5, .09), "Sari"); [cubuk((X + .06, *yy(1.1, a)), (X + .06, *yy(1.42, a + 7)), .04, "Sari") for a in (330, 350)]; cubuk((X + .06, *yy(1.42, 337)), (X + .06, *yy(1.42, 357)), .04, "Sari")
        yazi("TO", X + .1, y0 + .45, 4.3, .3, "Beyaz", yon=0); yazi("GO", X + .1, y0 + .95, 4.3, .3, "Beyaz", yon=0); silindir(X + .06, y0 + .7, 3.95, 4.1, .09, "Sari", n=10, uzak=False); yazi("COFFEE", X + .1, c + 2.35, 4.1, .56, "Sari", yon=0, kalin=.08); yazi("TIME", X + .1, c + 4.2, 4.1, .56, "Beyaz", yon=0, kalin=.08)
        plaka(dik(.02, y0, X - .15, y1), 0, .125, "Kahve"); [kutu((X / 2, y0 + w * (i + .5) / 40, .128), (X - .2, w / 40 - .02, .02), ("Kahve", "KahveKoyu", "Kahve")[i % 3], uzak=False) for i in range(40)]
        kafe_masa(1.5, k["y"] - 1.5, .135, (0, 180)); kafe_masa(1.6, k["y"] + 1.75, .135, (90, 270), kare=False); kafe_masa(1.7, t["y"] - .7, .135, (0, 180)); kafe_masa(1.7, t["y"] + .9, .135, (0, 180), kare=False)
        for s in (-1, 1): kafes_((X - .35, y + s * w * .32 - .55), (X - .35, y + s * w * .32 + .55), .13, .95, .16); saksi(dik(X - .62, y + s * w * .32 - .6, X - .1, y + s * w * .32 + .6), .95, .05, "Siyah")


@bina("S39")
def s39():
    with onde(39) as (P, L):
        kutle(P, 1, 4.2, duvar="BeyazKirli", cephe=YAN, kenar={0: VIT(L / 3, 3, 4.2)}, parapet=.6); tabela("HARMONY KIRTASİYE", 0, L - .2, 3.9, "Mor", "Beyaz", h=1.0); tente(0, L - .6, 3.35, 1.4, "Mor")


@bina("S42")
def s42():
    with onde(42) as (P, L):
        d = min(p[0] for p in P); m = -.4
        for y0, y1, kat, c in ((-L / 2, m, 4, "Beyaz"), (m, L / 2, 6, "Krem")):
            w = y1 - y0; n = 2; kutle(dik(d, y0, 0, y1), kat, 3.05, zemin_h=3.9, duvar=c, cephe=YAN, zemin=None, kenar={1: [VIT(w / n, n, 3.9), cephe("balkon", ara=w / n, en=2.3, boy=2.2, den=.1, say=n, denizlik=False, bos=.2)]})
            for k in range(1, kat): [balkon(y0 + w / n * (i + .5), w / n - .7, 3.9 + (k - 1) * 3.05, 1.2, "demir" if kat == 4 else "dolu", "Antrasit" if kat == 4 else "Krem") for i in range(n)]
        dukkanlar(L, 3.9, [("İNFO FM KIRTASİYE", "Turuncu", "Beyaz", None), ("HAPPY BUY MARKET", "Yesil", "Beyaz", "Yesil")])


@bina("TIARA")
def tiara():
    H = apt(45, 8, "Krem", [("EFGAR", "Kahve", "Altin", None), ("STOCKHOLM CAFE", "MaviKoyu", "Sari", None, 1.3), ("TURKCELL", "Sari", "Lacivert", None)], balk="cift", tur="cam", ara=3.83, zh=4.2, silme=("Bej", .22, .06), zd="BejTas")
    with onde(45) as (P, L):
        kutu((1.3, 0, 3.05), (2.6, L - .4, .16), "Yesil"); kutu((2.58, 0, 2.95), (.08, L - .4, .5), "Yesil"); kolonlar([(2.4, -L / 2 + .6 + (L - 1.2) * i / 6) for i in range(7)], 0, 2.98, .16, "Yesil"); yazi("PARK TIARA", 0, 0, H + .45, .75, "Yesil", yon=0, kalin=.1)


@bina("S50")
def s50(): apt(50, 4, "MaviGri", [("FOTO ÖZAY", "Kirmizi", "Beyaz", None), ("ADAÇATI", "Yesil", "Beyaz", "ZeytinYesil")], balk="tam", tur="dolu", renk="GriAcik", ara=3.7)
@bina("S52")
def s52(): apt(52, 3, "Beyaz", [("TEETA", "Pembe", "Beyaz", None)], balk="tam", tur="cam", ara=3.05)
@bina("S54")
def s54(): apt(54, 5, "PanelKahve", balk="cift", tur="dolu", renk="Bej", ara=3.5, zd="Bej")
@bina("S57")
def s57():
    with onde(57) as (P, L): kutle(P, 1, 4.0, duvar="Beyaz", cephe=None, kenar={0: VIT(L / 2, 2, 4.0)}, parapet=.7); tabela("SEZAI QUALITY PHONES", 0, L - .2, 3.75, "Lacivert", "Beyaz", h=.95)
@bina("S59")
def s59(): apt(59, 5, "Beyaz", balk="tam", tur="demir", renk="Gri", ara=3.85, zd="GriAcik")


@bina("BESTNET")
def bestnet():
    apt(60, 5, "Bej", [("", "Siyah", "Beyaz", None, 1.3), ("TEKNO ASYA", "Mavi", "Beyaz", None)], balk="tek", tur="dolu", renk="Bej", ara=3.95)
    with onde(60) as (P, L): w = L * 1.3 / 2.3; y = -L / 2 + w / 2; kutu((.14, y, 3.4), (.24, w - .2, 1.0), "Kirmizi"); kutu((.17, y, 3.4), (.24, w - .36, .84), "Siyah"); yazi("BEST", .29, y - w * .17, 3.52, .42, "Sari", yon=0); yazi("NET", .29, y + w * .2, 3.52, .42, "Beyaz", yon=0); yazi("ELITE GAMING CENTER", .29, y, 3.14, .2, "Mavi", yon=0)


@bina("S62")
def s62():
    with onde(62) as (P, L):
        d = min(p[0] for p in P); kutle(dik(d, -L / 2, -5.5, L / 2), 5, 3.05, zemin_h=3.9, duvar="Krem", cephe=YAN, kenar={1: [None, cephe("balkon", ara=L / 5, en=2.2, boy=2.2, den=.1, say=5, denizlik=False, bos=.2)]})
        kutle(dik(-5.5, -L / 2, 0, L / 2), 1, 3.9, duvar="BeyazKirli", cephe=None, kenar={1: VIT(L / 5, 5, 3.9)}, parapet=.5)
        for k in range(1, 5): [balkon(-L / 2 + L / 5 * (i + .5), L / 5 - .8, 3.9 + (k - 1) * 3.05, 1.2, "dolu", "Beyaz", x=-5.5) for i in range(5)]
        for i, c in enumerate(("Kiremit", "Turkuaz", "Hardal", "GriKoyu")): tabela("", -L / 2 + L / 4 * (i + .5), L / 4 - .3, 3.45, c)


@bina("S64")
def s64(): apt(64, 5, "Beyaz", [("PHONEX COMPUTER", "Mavi", "Beyaz", None, 1.4), ("BİLGEHAN APT", "BeyazKirli", "Antrasit", None, .8)], balk="cift", tur="dolu", renk="Beyaz", ara=3.6)


@bina("ARCELIK")
def arcelik():
    with onde(66) as (P, L):
        d = min(p[0] for p in P); n = 4; c = cephe("camduvar", ara=L / n, en=L / n - .1, boy=3.35, den=.12, say=n, denizlik=False, bos=.02); kutle(dik(d, -L / 2, 0, L / 2), 2, 3.7, duvar="GriAcik", cephe=None, kenar={1: c, 0: [cephe("camduvar", ara=3.4, en=3.2, boy=3.35, den=.12, say=2, denizlik=False)], 2: None}, parapet=.2, esya=False)
        kutle(dik(d, -L / 2, -2.2, L / 2), 5, 3.05, taban=7.4, duvar="Beyaz", cephe=YAN, kenar={1: cephe("balkon", ara=L / n, en=2.2, boy=2.2, den=.1, say=n, denizlik=False, bos=.2)})
        for k in range(5): balkon(0, L - .4, 7.4 + k * 3.05, 1.3, "dolu", "Beyaz", x=-2.2)
        kutu((.1, 0, 7.35), (.3, L, .9), "Beyaz"); yazi("ARÇELİK", .26, -L / 4, 7.35, .6, "Kirmizi", yon=0, kalin=.06); yazi("ASİL TİCARET", .26, L / 4, 7.35, .42, "Antrasit", yon=0, kalin=.06); kutu((.08, 0, 3.72), (.2, L, .35), "Kirmizi")


# ================================================================ kampüs tarafı
@bina("CRASH")
def crash():
    """Kampüsün girişindeki "Burger" büfesinin yerine gelen Crash: dikey ahşap lata, geniş koyu saçak, çamların altında teras."""
    AH = ("Ahsap", "Ahsap", "Bakir", "Ahsap")
    with yerel(*CRASH[0], CRASH[1]):   # +x kampüs yoluna, +y ana kapıya doğru
        x0, x1, e, z, H = -3.0, 2.6, 3.3, .16, 3.1; plaka(dik(x0 - .2, -e - .2, x1 + .2, e + .2), 0, z, "BetonKoyu", kati=True)
        kutle(dik(x0, -e, x1, e), 1, H - z, taban=z, duvar="Ahsap", cephe=None, kenar={1: cephe("vitrin", ara=2.1, en=1.95, boy=1.4, den=.86, say=3, denizlik=False, bos=.05)}, parapet=.05, esya=False)
        oyuk(x1 - .3, -3.12, x1 + .2, 3.12, 1.02, 2.42); P = dik(x0, -e, x1, e)
        lata(P[0], P[1], z, H, AH); lata(P[2], P[3], z, H, AH); lata(P[3], P[0], z, H, AH); lata(P[1], P[2], z, .98, AH); lata(P[1], P[2], 2.46, H, AH)
        [kutu((x, y, (z + H) / 2), (.17, .17, H - z), "Siyah") for x in (x0, x1) for y in (-e, e)]
        def on():
            for a, b in ((-3.12, -1.12), (1.12, 3.12)): on_cam(a, b, 1.0, 2.44, x=x1 + .02, modul=1.0, kayit=(2.05,))
            [kutu((x1 + .02, s * 1.09, 1.72), (.12, .1, 1.5), "Siyah", uzak=False) for s in (-1, 1)]; kutu((x1 + .1, 0, 2.38), (.3, 2.2, .26), "Siyah"); [kutu((x1 + .1, 0, 2.22 - .045 * i), (.03, 2.08, .035), "Antrasit", uzak=False) for i in range(3)]   # yarı açık kepenk
            kutu((x1 + .2, 0, 1.0), (.5, 6.3, .06), "KahveKoyu"); carpisma_kutu((x1, 0, 1.3), (.2, 6.4, 2.5))
        sonra(on)
        # geniş saçak: koyu ahşap alın, altında spotlar
        S0, S1, SE = x0 - .3, x1 + .85, e + .4; S = dik(S0, -SE, S1, SE); plaka(S, H, H + .68, "KahveKoyu", ust="Antrasit"); [lata(S[i], S[(i + 1) % 4], H + .01, H + .67, ("KahveKoyu", "Kahve", "KahveKoyu"), .17, .015, .02, yatay=True) for i in range(4)]
        [silindir(x1 + .45, -2.75 + 1.1 * i, H - .025, H + .01, .085, "SariAcik", n=12, uzak=False) for i in range(6)]; [silindir(-1.6 + 1.5 * i, e + .2, H - .025, H + .01, .07, "SariAcik", n=12, uzak=False) for i in range(3)]
        def agac(x, y, z_, b, yon):   # sade ağaç işareti: gövde ve yuvarlak tepeler
            with yerel(x, y, yon, z_):
                kutu((.03, 0, b * .28), (.05, b * .1, b * .56), "Beyaz")
                for u, w, r, c in ((0, .72, .27, "YesilAcik"), (-.24, .6, .19, "Yesil"), (.24, .6, .19, "Yesil"), (-.12, .88, .17, "Yesil"), (.13, .9, .16, "YesilAcik")): kalin([(.05 + r * .05, b * (u + r * math.cos(math.tau * i / 14)), b * (w + r * math.sin(math.tau * i / 14))) for i in range(14)], (-.05, 0, 0), c)
        agac(S1 + .02, -1.72, H + .05, .92, 0); yazi("CRASH", S1 + .05, .42, H + .36, .46, "Beyaz", yon=0, kalin=.06, aralik=1.12); agac(-.6, -e - .05, 1.0, 1.55, 270); yazi("CRASH", -.6, -e - .07, .72, .3, "Beyaz", yon=270, kalin=.04, aralik=1.1)
        kutu((x0 - .03, 1.6, 1.2), (.08, 1.0, 2.1), "Siyah"); klima(x0, -1.5, 2.3, 180)
        # öndeki ahşap rampa
        kutu((x1 + 1.15, .4, .09), (1.9, 6.6, .1), "KahveKoyu"); [kutu((x1 + .3 + .24 * i, .4, .15), (.17, 6.6, .03), ("Ahsap", "Kahve")[i % 2], uzak=False) for i in range(8)]; carpisma_kutu((x1 + 1.15, .4, .085), (1.9, 6.6, .17))
        # çamların altındaki teras
        a, b, c, d = -4.4, 3.65, e + .45, e + 10.2; plaka(dik(a, c, b, d), 0, .13, "KahveKoyu"); n = 27; [kutu(((a + b) / 2, c + (d - c) * (i + .5) / n, .145), (b - a, (d - c) / n - .025, .04), ("Ahsap", "Kahve", "Ahsap", "Ahsap")[(i * 5 + i // 3) % 4], uzak=False) for i in range(n)]; carpisma_kutu(((a + b) / 2, (c + d) / 2, .08), (b - a, d - c, .16))
        YE = ("Yesil", "Yesil", "Bej"); z = .165
        for x, y, s, r in ((-2.7, 5.15, (30, 150, 270), "Beyaz"), (-.6, 6.55, (0, 120, 240), "Antrasit"), (2.55, 7.0, (80, 200, 320), "Beyaz"), (-2.2, 9.6, (45, 165, 285), "Beyaz"), (2.5, 9.7, (10, 130, 250), "Antrasit"), (-.5, 9.0, (60, 300), "Beyaz")): d_masa(x, y, .37, .74, r, z, s, YE)
        kutu((-1.4, 12.35, z + 1.02), (3.0, .62, .06), "Kahve"); [kutu((-1.4 + s * 1.3, 12.35, z + .5), (.08, .5, 1.0), "Siyah", uzak=False) for s in (-1, 1)]; carpisma_kutu((-1.4, 12.35, z + .5), (3.0, .6, 1.0))
        for i in range(4):   # yüksek masanın bükme ahşap iskemleleri
            for s in (-1, 1): x, y = -2.5 + .75 * i, 12.35 + s * .62; silindir(x, y, z + .68, z + .72, .18, "KahveKoyu", n=12, uzak=False); [kutu((x + .12 * math.cos(q), y + .12 * math.sin(q), z + .34), (.03, .03, .68), "KahveKoyu", uzak=False) for q in (.8, 2.4, 3.9, 5.5)]; kutu((x, y + s * .16, z + .9), (.32, .03, .1), "KahveKoyu", uzak=False)
        for y0 in (5.0, 8.3): kutu((-4.05, y0 + 1.1, z + .22), (.5, 2.2, .44), "Yesil"); kutu((-4.28, y0 + 1.1, z + .62), (.12, 2.2, .75), "Yesil"); carpisma_kutu((-4.1, y0 + 1.1, z + .4), (.6, 2.2, .8)); d_masa(-3.2, y0 + 1.1, .33, .74, "Kahve", z, kare=True)   # yeşil sedirler
        [kapali_semsiye(x, y, z) for x, y in ((1.1, 7.9), (-1.5, 11.0), (2.9, 5.3), (-1.7, 7.7))]
        DI = [(a + .1, c + .1), (b - .1, c + .1), (b - .1, d - .1), (a + .1, d - .1)]; [silindir(x, y, 0, 3.25, .045, "KahveKoyu", n=6, kati=True) for x, y in DI]; q = [(*p, 3.15) for p in DI]; ip_lamba([q[0], q[1], q[2], q[3], q[0], q[2]]); ip_lamba([q[1], q[3]])
        for i in range(4):   # kaldırım kenarındaki ayaklı yeşil saksılar
            y = c + 1.35 + 2.35 * i; kutu((b + .32, y, .6), (.42, 1.75, .42), "Yesil"); kutu((b + .32, y, .8), (.34, 1.66, .03), "Kahve", uzak=False); [kutu((b + .32 + s * .15, y + t * .78, .2), (.05, .05, .4), "Siyah", uzak=False) for s in (-1, 1) for t in (-1, 1)]; carpisma_kutu((b + .32, y, .45), (.42, 1.75, .9))
        silindir(b + .4, e + .5, 0, .95, .24, "Yesil", n=12, kati=True); silindir(b + .4, e + .5, .95, 1.05, .26, "Yesil", n=12, r2=.12)


@bina("OKKA")
def okka():
    """Novel'in caddeye bakan yüzünün önündeki iki kış bahçesi: Okka Coffee ve Hook Lounge (bolge_guney.noveldorm ile aynı eksen)."""
    with yerel(561.1, -505, 28.82):
        for kod, ad, H, zem, r in (("OKKA", "OKKA COFFEE", 3.4, "Yesil", "Beyaz"), ("HOOK", "HOOK LOUNGE", 3.4, "Siyah", "Altin")):
            q = ICLER[kod]; y0, y1, X = q["y"] - q["w"] / 2 - .06, q["y"] + q["w"] / 2 + .06, q["x"] + .06; y = q["y"]; kis_bahcesi(X - q["D"] - .1, X, y0, y1, H, 3.05, [(y + .4, 2.0, 2.4)], "Siyah" if kod == "HOOK" else "KahveKoyu", 1.3, (2.42,), ic=-.12); [kutu((X - .05, y0 + (y1 - y0) * i / 4, 3.24), (.1, .08, .34), "Siyah", uzak=False) for i in range(5)]
            kutu((X + .06, y, H + .28), (.2, y1 - y0 + .2, .78), zem); [kutu(((X * 2 - q["D"]) / 2, b, H + .28), (q["D"], .2, .78), zem) for b in (y0, y1)]
        q = ICLER["OKKA"]; X, y = q["x"] + .06, q["y"]; harf("OKKA", X + .17, y - 1.6, 3.7, .56, "Beyaz", yon=0, kalin=.06, font="georgiab.ttf"); yazi("COFFEE", X + .17, y + 1.0, 3.7, .42, "Beyaz", yon=0, kalin=.06, aralik=1.1); kutu((X + .18, y, 3.31), (.03, q["w"], .05), "YesilAcik", uzak=False)
        for x0 in (.7,):   # önde siyah pergola ve açık masalar
            [kutu((X + 2.9, y + s * 4.6, 1.45), (.12, .12, 2.9), "Siyah", kati=True) for s in (-1, 0, 1)]; kutu((X + 2.9, y, 2.88), (.12, 9.4, .14), "Siyah"); [kutu((X + 1.45, y - 4.6 + 9.2 * i / 12, 2.98), (3.0, .07, .1), "Siyah") for i in range(13)]; [kafe_masa(X + 1.5, y + b, .11, (0, 180), "Ahsap", b > 0) for b in (-3.6, -1.7, 2.3, 3.9)]; ip_lamba([(X + .3, y - 4.4, 2.8), (X + 2.8, y - 1.5, 2.8), (X + .3, y + 1.5, 2.8), (X + 2.8, y + 4.4, 2.8)])
        q = ICLER["HOOK"]; X, y = q["x"] + .06, q["y"]; harf("HOOK", X + .17, y - 1.7, 3.7, .58, "Altin", yon=0, kalin=.06, font="georgiab.ttf"); yazi("LOUNGE", X + .17, y + 1.2, 3.7, .4, "Altin", yon=0, kalin=.06, aralik=1.25); [saksi(dik(X + .25, y + b - .9, X + .8, y + b + .9), .6, .07, "Siyah") for b in (-3.9, 3.9)]


# ---------------------------------------------------------------- okulun çiti
def okul_citi(P, ara=5.6):
    """Alçak gri duvar, beyaz parmaklık, bordo başlıklı babalar ve aralarında kısa babalar."""
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        if L < .4: continue
        n = max(1, round(L / ara)); w = L / n
        with yerel(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
            kutu((L / 2, 0, .37), (L, .24, .76), "GriAcik", kati=True); kutu((L / 2, 0, .775), (L, .3, .05), "Beton"); carpisma_kutu((L / 2, 0, 1.2), (L, .12, .9))
            for i in range(n + 1): baba_(w * i)
            for i in range(n): kutu((w * (i + .5), 0, .82), (.3, .32, 1.62), "GriAcik"); [parmak((w * (i + t) + (.23 if t == 0 else .15), 0), (w * (i + t + .5) - (.15 if t == 0 else .23), 0), .8, 1.64, .17, kati=False) for t in (0, .5)]


def baba_(x, y=0., h=1.9, en=.44):
    kutu((x, y, h / 2), (en, en, h), "GriAcik", kati=True); kutu((x, y, h + .04), (en + .14, en + .14, .09), "Bordo"); kutu((x, y, h + .13), (en - .06, en - .06, .1), "Bordo", uzak=False)


def surgulu_kapi(a, b, acik=0.):
    """İki baba arasında raylı beyaz demir kapı. acik: 0 kapalı, 1 tamamen kenara çekilmiş."""
    L = math.dist(a, b)
    with yerel(*a, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        for x in (0, L): baba_(x, h=2.3, en=.6)
        x0 = .4 - acik * (L - 1.2); parmak((x0, .35), (x0 + L - .8, .35), .12, 1.9, .17, kati=acik < .5); kutu((x0 + (L - .8) / 2, .35, .5), (L - .8, .04, .62), "Beyaz"); kutu((L / 2, .35, .03), (L, .06, .03), "GriKoyu", uzak=False)


CITLER = [[tuple(p) for p in q] for q in json.load(open(D + "/salamis_cit.json"))]
def _bol(P, en=42):   # uzun çit 40 m'lik parçalara ayrılır ki görünmeyen kısmı çizilmesin
    r, k = [[P[0]]], 0.
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); s = 0.
        while k + L - s > en: s += en - k; q = ara_nokta(a, b, s / L); r[-1].append(q); r.append([q]); k = 0.
        r[-1].append(b); k += L - s
    return [q for q in r if len(q) > 1]
for _i, _p in enumerate(q for c in CITLER for q in _bol(c)): bina(f"CIT{_i:02d}")(lambda _p=_p: okul_citi(_p))


@bina("CITKAPI")
def cit_kapi(): surgulu_kapi(CITLER[0][-1], CITLER[1][0]); surgulu_kapi(CITLER[1][-1], CITLER[2][0], .92)


@bina("NOVELONU")
def novelonu():
    """Novel Centre Point'in önü: Mackbear terası, bayrak direklerinin yanındaki mavi bilgi kulesi, taş oturaklar."""
    with yerel(495.9, -446.2, 28.12):
        z = .45; [korkuluk([(a, -35.45), (b, -35.45)], z, .95, "Siyah", 1.6, 3) for a, b in ((-24.2, -15.8), (-12.2, 2.2), (5.8, 12.8))]; korkuluk([(12.85, -35.4), (12.85, -31.4)], z, .95, "Siyah", 1.6, 3)
        for i in range(7):
            for j in range(2): kafe_masa(-1.6 + 2.15 * i, -34.2 + 2.0 * j, z, ((0, 180), (90, 270), (0, 120, 240))[(i + j) % 3])
        for i in range(5): kafe_masa(-22.6 + 2.2 * i, -33.6 + .9 * (i % 2), z, (0, 180), "Siyah")
        for x in (.4, 4.8, 9.2): kapali_semsiye(x, -33.1, z, "Siyah")
        kapali_semsiye(-9.4, -33.2, z, "Turuncu"); [ip_lamba([(x, -30.7, 4.0), (x, -35.4, 3.3)], .25, .45) for x in (-2.4, -.2, 2.0, 4.2, 6.4, 8.6, 10.8, 12.6)]; [kutu((x, -35.45, 1.9), (.07, .07, 2.9), "Siyah", uzak=False) for x in (-2.4, 5.8, 12.6)]; ip_lamba([(-2.4, -35.45, 3.3), (5.8, -35.45, 3.3), (12.6, -35.45, 3.3)], .2, .5)
        with yerel(43.6, -13.5, 0, .11): kutu((0, 0, 1.25), (.34, 1.1, 2.5), "Mavi", kati=True); kutu((0, 0, 2.62), (.4, 1.2, .24), "Beyaz"); [(yazi("i", s * .175, 0, 1.75, .7, "Beyaz", yon=0 if s > 0 else 180, kalin=.02), yazi("NOVEL", s * .175, 0, 1.0, .24, "Beyaz", yon=0 if s > 0 else 180, kalin=.02)) for s in (-1, 1)]
    with yerel(541.4, -451.5, 0, .11): [plaka(halka_(0, 0, 9.5, 9.95, a, a + 26), 0, .45, "TasKaplama", kati=True) for a in (-20, 20, 60, 100)]
    with yerel(468.8, -369.5, 30.11, .11): kutu((22.6, 7.6, .9), (.14, 1.5, 1.8), "Yesil", kati=True); yazi("KOOPBANK", 22.68, 7.6, 1.35, .22, "Beyaz", yon=0); yazi("ATM  7/24", 22.68, 7.6, .85, .18, "SariAcik", yon=0)


@bina("LEDPANO")
def led_pano():
    with yerel(438.2, -290, 12):   # çiti yola bakan yüksek ışıklı pano, çitin içinde
        [kutu((0, s * 1.5, 1.5), (.3, .3, 3.0), "GriKoyu", kati=True) for s in (-1, 1)]; kutu((0, 0, 4.4), (.5, 4.4, 3.2), "Antrasit"); kutu((.27, 0, 4.4), (.05, 4.1, 2.9), "MaviKoyu"); kutu((.3, 0, 3.5), (.03, 4.1, .5), "Mavi", uzak=False)
        yazi("DOĞU AKDENİZ", .32, 0, 5.1, .42, "Beyaz", yon=0); yazi("ÜNİVERSİTESİ", .32, 0, 4.45, .42, "Beyaz", yon=0); yazi("KAMPÜSE HOŞ GELDİNİZ", .34, 0, 3.5, .2, "Beyaz", yon=0)


# ================================================================ arka sıra: görünüşü bilinmeyen evler, sade ve çeşitli
def _merkez(P): a = K._alan(P); q = list(zip(P, P[1:] + P[:1])); return tuple(sum((u[i] + v[i]) * (u[0] * v[1] - v[0] * u[1]) for u, v in q) / 6 / a for i in (0, 1))
def tepe(no, P, H, renk="Beyaz", parapet=.9):
    """Düz çatının üstü: merdiven kulesi, güneş enerjili su ısıtıcıları, depolar, anten, çamaşır ipi; duvarın üstünde harpuşta ve saçak."""
    r = random.Random(no * 7 + 3); ic = genislet(P, -1.3); cx, cy = _merkez(P); dolu = []; kuzey = -K._eks[-1][2]
    plaka(genislet(P, .14), H + parapet, H + parapet + .1, "BeyazKirli", ic=[genislet(P, -.34)]); plaka(genislet(P, .32), H - .12, H + .1, "Beyaz", ic=[genislet(P, -.05)])
    if abs(K._alan(P)) > 95 and all(K._icinde(cx + a, cy + b, ic) for a in (-1.7, 1.7) for b in (-1.4, 1.4)):
        kutu((cx, cy, H + 1.3), (3.4, 2.8, 2.6), renk); kutu((cx, cy, H + 2.66), (3.8, 3.2, .14), "BeyazKirli"); pencere(cx + 1.7, cy, H + .06, .9, 2.0, "kapi", 0); dolu.append((cx, cy, 2.9))
    xs, ys = zip(*P); say = max(2, min(7, int(abs(K._alan(P)) / 55)))
    def yer_(pay):
        for _ in range(40):
            x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
            if K._icinde(x, y, ic) and all(math.hypot(x - a, y - b) > c + pay for a, b, c in dolu): dolu.append((x, y, pay)); return x, y
    depo = False
    for i in range(say):
        q = yer_(1.25)
        if not q: break
        with yerel(*q, kuzey):   # panel güneye bakar
            if i % 3 < 2:
                kutu((0, -.35, .62 + H), (1.9, 1.75, .07), "Lacivert", egim=38, uzak=False); [kutu((a, -.35, .6 + H), (.05, 1.8, .1), "Metal", egim=38, uzak=False) for a in (-.96, 0, .96)]
                kutu((0, .5, H + 1.42), (1.7, .5, .5), "GriAcik", uzak=False); [kutu((a, b, H + .58), (.05, .05, 1.16), "Metal", uzak=False) for a in (-.8, .8) for b in (.35, .65)]
                if no in ARKA:
                    for ax in (-.85, .85):
                        _parca(ax, .5, H + 1.42, .07, .54, .54, "Metal")
                    for v in (-.57, .57):
                        kutu((0, -.35 + .788 * v, H + .66 + .616 * v),
                             (1.93, .046, .055), "GriAcik", egim=38, uzak=False)
            else:
                depo = True
                [kutu((a, b, H + .45), (.07, .07, .9), "GriKoyu", uzak=False) for a in (-.4, .4) for b in (-.4, .4)]; silindir(0, 0, H + .9, H + 2.15, .58, "Beyaz", n=14); silindir(0, 0, H + 2.15, H + 2.3, .58, "GriAcik", n=14, r2=.2, uzak=False)
    if no in ARKA and not depo and (q := yer_(.89)):
        with yerel(*q, kuzey):
            silindir(0, 0, H, H + .32, .69, "BetonKoyu", n=10, uzak=False)
            silindir(0, 0, H + .32, H + 1.76, .615, "BeyazKirli", n=12, uzak=False)
            silindir(0, 0, H + 1.76, H + 1.97, .62, "GriAcik", n=12, r2=.22, uzak=False)
            _parca(.64, 0, H + .78, .064, .064, 1.56, "GriKoyu")
    if q := yer_(.6):
        kutu((*q, H + 1.5), (.05, .05, 3.0), "Metal", uzak=False); [kutu((q[0], q[1], H + 2.2 + .2 * i), (.03, 1.1 - .2 * i, .03), "Metal", uzak=False) for i in range(4)]
    if r.random() < .6 and (q := yer_(1.7)):
        [kutu((q[0], q[1] + a, H + .95), (.05, .05, 1.9), "Metal", uzak=False) for a in (-1.6, 1.6)]; kutu((*q, H + 1.85), (.015, 3.2, .015), "Beyaz", uzak=False)
        [kutu((q[0], q[1] - 1.1 + .75 * i, H + 1.45), (.03, r.uniform(.45, .65), r.uniform(.6, .8)), r.choice(("Beyaz", "MaviAcik", "Pembe", "SariAcik", "Kirmizi")), uzak=False) for i in range(4)]
APT_AD = ("GÜNEŞ", "YILDIZ", "SAHİL", "ÇAMLIK", "AKASYA", "DENİZ", "LALE", "PALMİYE", "ZEYTİN", "MANOLYA", "MERT", "UĞUR", "BAHAR", "SELVİ", "NERGİS", "KUMSAL")
def giris(no, y, vurgu, ad=True):
    """Apartman kapısı: taşan çerçeve, camlı kapı, saçak, basamak, zil paneli ve bina adı."""
    kutu((.2, y, 1.35), (.4, 2.5, 2.7), vurgu, kati=True); pencere(.42, y, .16, 1.55, 2.05, "camkapi", 0, "Antrasit"); kutu((.95, y, 2.76), (1.9, 3.0, .14), "Beyaz"); kutu((1.88, y, 2.76), (.06, 3.0, .2), vurgu)
    kutu((.95, y, .08), (1.5, 2.4, .16), "Beton", kati=True); kutu((.42, y + 1.03, 1.4), (.05, .2, .32), "Metal", uzak=False); [silindir(1.75, y + a, .0, 2.69, .05, "Metal", n=8, uzak=False) for a in (-1.35, 1.35)]
    if ad: yazi(APT_AD[no % len(APT_AD)] + " APT.", .41, y, 2.45, .17, "Beyaz" if vurgu not in ("Beyaz", "BeyazKirli", "Krem") else "Antrasit", yon=0)
DUKKAN = (("MARKET", "Kirmizi", "Beyaz", "Kirmizi"), ("KUAFÖR", "Siyah", "Altin", None), ("FIRIN", "Kahve", "SariAcik", "Bordo"), ("KIRTASİYE", "Mavi", "Beyaz", "Mavi"), ("EMLAK", "Lacivert", "Beyaz", None), ("TERZİ", "Yesil", "Beyaz", "Yesil"), ("ECZANE", "Beyaz", "Kirmizi", None), ("ÇİÇEKÇİ", "Mor", "Beyaz", "Pembe"), ("BÜFE", "Sari", "Siyah", "Sari"), ("BERBER", "Antrasit", "Beyaz", "Kirmizi"))
# Arka sokakların modülleri. Her cephede +x dışarı bakar. Uzak kabuk, balkon
# tabanı ve korkuluğun çarpışma yüzeyleri apt() tarafından aynı yerde üretilir.
_TIPLER = (
    # yan pencere, doğrama, söve, panjur
    ("uclu",        "Antrasit", "Beyaz",      "GriMavi"),      # geniş tablalı modern
    ("ikili",       "Beyaz",    "Krem",       "YesilKoyu"),    # Akdeniz panjurlu
    ("dortlu",      "GriKoyu",  "BeyazKirli", "Kahve"),        # taş söveli kır evleri
    ("ikili_perde", "Antrasit", "BejTas",     "AhsapAcik"),    # düşey ahşap güneş kırıcı
    ("uclu",        "Antrasit", "GriAcik",    "MaviGri"),      # koyu köşe cumbası
    ("dortlu",      "KahveKoyu","Beyaz",      "Kiremit"),      # kiremit renkli gölgelik
    ("ikili",       "GriKoyu",  "Beyaz",      "MaviOkul"),     # çizgili tente
)


def _dagilim():
    # Parsel numarası tek başına komşuluğu vermiyor. İki en yakın komşu ve
    # aynı sokaktaki bir sonraki bina farklı tip alsın. Sıralama tekrarlanabilir.
    merkez = {n: _merkez(PLAN[n]) for n in ARKA}
    komsu = {n: set() for n in ARKA}
    for i, n in enumerate(ARKA):
        yakin = sorted((a for a in ARKA if a != n), key=lambda a: math.dist(merkez[a], merkez[n]))
        for a in yakin[:2] + ARKA[i + 1:i + 2]:
            komsu[n].add(a)
            komsu[a].add(n)
    sonuc = {}
    for n in sorted(ARKA, key=lambda n: -len(komsu[n])):
        bos = set(range(len(_TIPLER))) - {sonuc.get(a) for a in komsu[n]}
        sonuc[n] = min(sorted(bos or range(len(_TIPLER))),
                       key=lambda i: (list(sonuc.values()).count(i), (n * 3 + i) % len(_TIPLER)))
    return sonuc


_SOKAK = _dagilim()


def _parca(x, y, z, der, en, h, renk):
    kutu((x, y, z), (der, en, h), renk, uzak=False)


def _lamel(y, z, en, h, renk, x=.12):
    # Panjurun arka perdesi ve çıkıntılı yatay kasetleri.
    _parca(x, y, z + h / 2, .06, en, h, renk)
    # Kısa yatay lameller sadece önden görülür. Her biri için üst ve ön yüz yeter.
    a, b = y - en / 2, y + en / 2
    for i in range(1, 5):
        alt = z + h * i / 5
        A, B = K._g((x + .063, a)), K._g((x + .063, b))
        t, u = K._z(alt), K._z(alt + .038)
        K._dortgen(K._S["L0"], renk, [(*A, t), (*B, t), (*B, u), (*A, u)], [(.3, .22)] * 4)
        K._dortgen(K._S["L0"], renk, [(*A, u), (*B, u), (*K._g((x + .03, b)), u),
                                      (*K._g((x + .03, a)), u)], [(.3, .95)] * 4)


def _guneslik(y, z, en, der, renk, cizgili):
    # Tente yukarıdaki balkonun alnına değmeden aşağı iner.
    w = en / 2
    P = [(0, y - w, z), (der, y - w, z - .36), (der, y + w, z - .36), (0, y + w, z)]
    for p in (P, P[::-1]):
        K._dortgen(K._S["L0"], renk, [(*K._g(q[:2]), K._z(q[2])) for q in p])
    _parca(der, y, z - .46, .045, en, .20, renk)
    if cizgili:
        for i in range(1, 10, 2):
            a, b = y - w + i * en / 11, y - w + (i + 1) * en / 11
            K._dortgen(K._S["L0"], "Krem", [(*K._g(q), K._z(h)) for q, h in (
                ((0, a), z + .008), ((der, a), z - .352), ((der, b), z - .352), ((0, b), z + .008))])
            _parca(der + .027, (a + b) / 2, z - .46, .012, b - a, .198, "Krem")


def _balkon_dizisi(y, en, der, kat, zh, tip, vurgu, demir, yon, arka=False):
    """Taşıyıcı yanaklar ve parapet arası boşluklar balkon boyunca aynı aksta."""
    _, metal, cer, panjur = _TIPLER[tip]
    tavan = zh + (kat - 1) * 3.05
    # Gerçek döşeme kalınlığı ve derin gölgeli son kat saçağı.
    _parca(der * .52, y, tavan - .025, der * 1.04, en + .13, .215, cer)
    _parca(der + .057, y, tavan + .078, .105, en + .17, .16, vurgu if tip in (2, 4) else metal)
    yan = (yon,) if tip in (1, 3, 6) else (-1, 1)
    for k in yan:
        w = .16 if tip != 4 else .30
        _parca(der * .47, y + k * (en / 2 - .07), (tavan + zh) / 2,
               der * .94, w, tavan - zh, cer if tip in (0, 1, 5) else vurgu)
        if tip in (2, 4):
            _parca(der + .02, y + k * (en / 2 - .05), (tavan + zh) / 2, .18, w + .055, tavan - zh + .22, cer)
    if tip == 3:
        for i in range(4):
            _parca(der + .116, y + yon * (en / 2 - .11 - .155 * i), (tavan + zh) / 2,
                   .155, .074, tavan - zh + .23, panjur)
    for k in range(kat - 1):
        z = zh + k * 3.05
        _parca(der + .028, y, z - .075, .084, en + .065, .21, cer)
        # Küpeşte ve altındaki renkli dolgu, mevcut korkuluğun önünde.
        _parca(der - .025, y, z + 1.045, .115, en + .005, .07, metal)
        if demir:
            if tip in (0, 4, 6) or arka:
                cam = "MaviGri" if tip in (0, 6) else "GriMavi" if tip == 4 else cer
                _parca(der - .097, y, z + .462, .048, en - .19, .717, cam)
                aralik = max(2, math.ceil(en / 1.55))
                for j in range(aralik + 1):
                    a = j / aralik
                    _parca(der + .007, y + (a - .5) * (en - .205), z + .52, .045, .045, 1, metal)
        else:
            _parca(der + .014, y, z + .50, .043, en - .12, .64,
                   vurgu if tip in (0, 2, 5) else "GriMavi" if tip == 4 else cer)
        if tip == 5:
            for i in range(3):
                _parca(der * (.28 + .30 * i), y, z + 2.79, .098, en - .13, .115, "Kahve")


def _cumba(y, en, zh, kat, tip, renk):
    """Tek pencere aksını saran iki yan duvarlı cam çıkma. Yalnız mevcut pencere atlası."""
    _, metal, cer, _ = _TIPLER[tip]
    d = .79 if tip in (0, 4) else .53
    H = (kat - 1) * 3.05
    _parca(d / 2, y, zh + H + .02, d + .22, en + .17, .20, cer)
    for k in range(kat - 1):
        z = zh + 3.05 * k
        _parca(d / 2, y, z + .29, d, en, .74, renk)
        _parca(d / 2, y, z + 2.705, d, en, .53, cer)
        _parca(d + .035, y, z + .635, .13, en + .08, .09, metal)
        p = [(*K._g((d - .10, y + j * (en / 2 - .14))), K._z(z + h))
             for j, h in [(-1, .66), (1, .66), (1, 2.44), (-1, 2.44)]]
        K._pencere(K._S["L0"], "uclu" if tip != 4 else "camduvar", p)
        for s in (-1, 1):
            _parca(d / 2, y + s * (en / 2 - .075), z + 1.55, d, .15, 1.78, renk)
            _parca(d - .03, y + s * (en / 2 - .117), z + 1.55, .08, .082, 1.79, metal)

def _sokak_yanlari(no, Q, kat, zh, tip, vurgu, ev=False):
    """Her kenardaki pencere aksını kitteki cephe ölçülerinden bul."""
    penc, metal, cer, panjur = _TIPLER[tip]
    r = random.Random(213 * no)
    bina = K._S["kutle"][-1]
    H = bina["H"]
    for j, (a, b) in enumerate(zip(Q, Q[1:] + Q[:1])):
        if not ev and j == 0:
            continue
        boy = math.dist(a, b)
        c = bina["kenar"].get(j, bina["cephe"])
        if isinstance(c, list):
            c = c[-1]
        arka = bool(c["balkon"])
        say = int((boy - 2 * c["bos"] - c["en"]) / c["ara"] + 1.001)
        if say < 1:
            if not ev and boy > 1.4:
                with yerel(*ara_nokta(a, b, .5), yonu(a, b)):
                    _parca(.083, 0, (zh + H) / 2, .196, min(.82, boy * .28), H - zh + .22, vurgu)
                    for k in range(kat - 1):
                        _lamel(0, zh + 3.05 * k + 1.46, .61, .55, metal, .22)
            continue
        # Ön sırayı, zemindeki pencereleri ve balkon kapılarını değiştirme.
        if not arka and not ev:
            bina["kenar"][j] = [bina["zemin"], dict(c, p=penc, gir=.215 if tip in (2, 3, 4) else .16)]
        with yerel(*ara_nokta(a, b, .5), yonu(a, b)):
            aks = [(i - .5 * (say - 1)) * c["ara"] for i in range(say)]
            sec = (0 if (no + j) % 2 else say - 1) if tip in (0, 4, 5) else say // 2
            for i, y in enumerate(aks):
                if ev:
                    if j == 0:
                        continue
                    for yon in (-1, 1):
                        _lamel(y + yon * .925, .95, .395, 1.35, panjur)
                    _parca(.12, y, 2.41, .36, 2.35, .15, cer)
                    continue
                if arka:
                    if i == sec or (tip in (2, 4, 6) and i % 2):
                        _balkon_dizisi(y, 2.9, 1.1, kat, zh, tip, vurgu, True, 1 if i % 2 else -1, True)
                    else:
                        # Açık servis balkonu, ilk korkuluğun köşe dikmeleri.
                        for k in range(kat - 1):
                            z = zh + 3.05 * k
                            for yon in (-1, 1):
                                _parca(1.055, y + yon * 1.42, z + .53, .065, .065, 1, metal)
                            _parca(1.04, y, z + .21, .084, 2.89, .36, cer)
                    continue
                if i == sec and boy >= 6.1:
                    # Girintili parsellerde cam çıkma bir sonraki duvara girmesin.
                    dis = [K._g((.96, y + of)) for of in (-1.38, 0, 1.38)]
                    if tip in (0, 2, 4, 6) and not any(K._icinde(*p, plan) for p in dis for plan in PLAN.values()):
                        _cumba(y, 2.67, zh, kat, tip, vurgu if tip != 0 else cer)
                        continue
                    for yon in (-1, 1):
                        _parca(.138, y + yon * 1.04, (zh + H) / 2, .32, .34, H - zh + .26, vurgu)
                    _parca(.165, y, H + .10, .43, 2.43, .24, vurgu)
                for k in range(kat - 1):
                    z = zh + k * 3.05
                    # Pencerenin üstündeki çıkıntı ve kapalı, yarı açık veya açık panjurlar.
                    _parca(.126, y, z + 2.44, .295, 1.86, .14, cer)
                    if tip == 1 or (tip == 5 and i != sec):
                        for yon in (-1, 1):
                            _lamel(y + yon * .986, z + 1.0, .41, 1.35, panjur)
                    elif tip == 3 and i == sec:
                        for q in range(5):
                            _parca(.25, y - .69 + q * .18, z + 1.70, .23, .059, 1.51, panjur)
                    elif tip == 6 and (i + k + j) % 3 == 0:
                        _guneslik(y, z + 2.53, 1.85, .81, panjur, True)
                    elif r.random() < .38:
                        h = r.choice((.35, .65, .89))
                        _lamel(y, z + 2.35 - h, 1.49, h, cer, .05)
                    elif tip in (0, 2, 4):
                        _parca(.08, y, z + .846, .205, 1.85, .19, vurgu)


def _sokak_onu(no, Q, L, kat, zh, ara, balk, tur, vurgu, tip, duk):
    n = max(1, round(L / ara))
    s = L / n
    _, metal, cer, panjur = _TIPLER[tip]
    if balk == "tam":
        gruplar = [(0., L - .30)]
    else:
        adim = 1 if balk == "tek" else 2
        gruplar = []
        for i in range(0, n, adim):
            m = min(adim, n - i)
            gruplar.append((-L / 2 + s * (i + m / 2), s * m - (.90 if m == 1 else .80)))
    for i, (y, en) in enumerate(gruplar):
        _balkon_dizisi(y, en, 1.25, kat, zh, tip, vurgu, tur == "demir", 1 if (i + no) % 2 else -1)
    if tip in (3, 5, 6):
        for k in range(1, kat):
            for i in range(n):
                if (no + k + 2 * i) % 3 == 0:
                    _guneslik(-L / 2 + s * (i + .5), zh + (k - 1) * 3.05 + 2.61,
                              s - 1.28, 1.16, panjur, tip == 6)
    elif n > 1 and kat > 2:
        klima(0, -L / 2 + s, zh + 2.38, 0)
    # Alın ve gölge derzi mevcut dükkân tabelalarını kapatmadan balkonun altında kalır.
    if not duk:
        _parca(.17, 0, zh - .18, .38, L + .09, .24, metal)
    _sokak_yanlari(no, Q, kat, zh, tip, vurgu)


def _sokak_catisi(no, Q, H, tip, vurgu):
    # Merdiven kulesi ve depolar tepe() ile aynı merkezde. Burada eklenen
    # havalandırma, renkli kuşak ve pergola yalnızca yakın modelde görülür.
    x, y = _merkez(Q)
    ic = genislet(Q, -1.3)
    if abs(K._alan(Q)) > 95 and all(K._icinde(x + a, y + b, ic) for a in (-1.7, 1.7) for b in (-1.4, 1.4)):
        _parca(x, y, H + 2.48, 3.48, 2.89, .18, vurgu)
        for sign in (-1, 1):
            _parca(x, y + sign * 1.414, H + 1.78, 1.16, .05, .53, "Antrasit")
            for i in range(3):
                _parca(x, y + sign * 1.453, H + 1.57 + i * .17, 1.23, .08, .058, "Metal")
        if tip in (0, 3, 5):
            for i in range(6):
                _parca(x - 1.5 + .60 * i, y, H + 2.814, .145, 3.55, .18, "Ahsap" if tip == 3 else "BeyazKirli")


def arka(no):
    def f():
        tip = _SOKAK[no]
        r = random.Random(no * 13 + 5); P = PLAN[no]; al = abs(K._alan(P)); renk = r.choice(("Beyaz", "BeyazKirli", "Krem", "Bej", "Krem", "SariAcik", "Pembe", "GriAcik"))
        d = random.Random(no * 31 + 9); vurgu = d.choice({"Beyaz": ("MaviGri", "Turuncu", "GriKoyu", "Bordo"), "BeyazKirli": ("Bordo", "ZeytinYesil", "GriKoyu"), "Krem": ("Kahve", "Kiremit", "ZeytinYesil"), "Bej": ("KahveKoyu", "Beyaz", "TuruncuKoyu"), "SariAcik": ("Beyaz", "TuruncuKoyu", "Kahve"), "Pembe": ("Beyaz", "Bordo"), "GriAcik": ("Antrasit", "MaviKoyu", "TuruncuKoyu")}[renk]); taban = d.choice(("GriOrta", "BejTas", "BetonKoyu", "TasKaplama"))
        if al < 135 and len(P) == 4:   # küçük parsel: kiremit çatılı ev
            with onde(no) as (Q, L):
                H = kutle(Q, r.choice((1, 2)), 3.1, duvar=renk, cephe=cephe("ikili", ara=3.4, en=1.4, boy=1.35, den=.95, bos=.9), cati=None, parapet=0); kirma(Q, H, 1.9); plaka(genislet(Q, .07), 0, .6, taban); giris(no, L * d.choice((-.18, .18)), vurgu, False)
                x, y = _merkez(Q); kutu((x - 1.6, y + 1.5, H + 1.3), (.7, .7, 2.2), renk); kutu((x - 1.6, y + 1.5, H + 2.45), (.95, .95, .12), "BeyazKirli")
                _sokak_yanlari(no, Q, 1, 3.1, tip, vurgu, ev=True)
        else:
            kat = 2 if al > 400 or al < 110 else r.choice((3, 4, 4, 5)); balk, tur, br, ara = r.choice(("tam", "tek", "cift")), r.choice(("dolu", "demir")), r.choice(("Beyaz", renk)), r.choice((3.6, 4.2)); L = math.dist(*P[:2]); duk = len(P) == 4 and L > 11 and d.random() < .34
            zh = 3.9 if duk else 3.1; bas = d.randrange(len(DUKKAN)); H = apt(no, kat, renk, [(*DUKKAN[(bas + i) % len(DUKKAN)], 1) for i in range(1 if L < 14 else 2)] if duk else (), balk=balk, tur=tur, renk=br, zh=zh, ara=ara, silme=("Beyaz" if renk != "Beyaz" else "GriAcik", .2, .07) if d.random() < .7 else None)
            with onde(no) as (Q, L):
                if not duk: plaka(genislet(Q, .07), 0, .6, taban); giris(no, d.choice((-1, 1)) * max(0, L / 2 - 2.4) if L > 9 else 0, vurgu)
                [kutu((.07, s * (L / 2 - .3), H / 2 + (zh if duk else 0) / 2), (.14, .6, H - (zh if duk else 0)), vurgu) for s in (-1, 1)]
                # tepe() zaten su depolarını ve kolektörleri yerleştirdi. Kitin
                # ikinci rastgele çatı takımını aynı alana ekleme.
                K._S["kutle"][-1]["esya"] = False
                _sokak_onu(no, Q, L, kat, zh, ara, balk, tur, vurgu, tip, duk)
                _sokak_catisi(no, Q, H, tip, vurgu)
    return f
for _n in ARKA: bina(f"A{_n:02d}")(arka(_n))


# ================================================================ elektrik direkleri
def direk(i, a, b):
    def f():
        with yerel(*a): silindir(0, 0, 0, 8.6, .14, "Kahve", n=7, r2=.1, kati=True)
        y = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for p in (a, b):
            with yerel(*p, y): kutu((0, 0, 8.1), (.1, 1.7, .12), "KahveKoyu")
        n = [-(b[1] - a[1]) / math.dist(a, b), (b[0] - a[0]) / math.dist(a, b)]
        if math.dist(a, b) < 75:
            for s in (-.75, 0, .75):
                p, q = [(c[0] + n[0] * s, c[1] + n[1] * s) for c in (a, b)]; t = [(*ara_nokta(p, q, k / 6), 8.2 - 1.1 * (1 - (k / 3 - 1) ** 2)) for k in range(7)]; [cubuk(u, v, .018, "Siyah") for u, v in zip(t, t[1:])]
    return f
_d = [tuple(p) for p in json.load(open(D + "/salamis_direk.json"))]
for _i, (_a, _b) in enumerate(zip(_d, _d[1:])): bina(f"DIREK{_i:02d}")(direk(_i, _a, _b))

# ---------------------------------------------------------------- sıradan dükkânlar: içi açılır (vitrin rengi, kapının yeri)
def _icli(ad, no, kodlar):
    f = BINALAR[ad]
    def g():
        f()
        with onde(no): [ac_(k, renk=r, ic=i) for k, r, i in kodlar]
    BINALAR[ad] = g
for _ad, _no, _l in (("S15", 15, [("BANKA", "Siyah", "Krem"), ("KOKOREC", "Kirmizi", "Beyaz"), ("NAR", "Bordo", "Beyaz")]), ("UZUN", 19, [("SUITES", "Antrasit", "Beyaz"), ("MONTRA", "Lacivert", "Krem")]), ("S22", 22, [("GUNES", "Antrasit", "Beyaz"), ("PARFUM", "Siyah", "Siyah")]), ("BARCODE", 25, [("YAPI", "Antrasit", "Beyaz")]),
                     ("QBAR", 31, [("ECZANE", "Beyaz", "Beyaz")]), ("S33", 33, [("TATTOO", "Siyah", "Siyah"), ("TATIS", "Lacivert", "Krem"), ("ERTUR", "Kirmizi", "Beyaz")]), ("S39", 39, [("HARMONY", "Mor", "Beyaz")]), ("S42", 42, [("INFOFM", "Antrasit", "Beyaz"), ("HAPPY", "Yesil", "Beyaz")]),
                     ("TIARA", 45, [("EFGAR", "KahveKoyu", "KahveKoyu"), ("STOCKHOLM", "MaviKoyu", "Beyaz"), ("TURKCELL", "Lacivert", "Beyaz")]), ("S50", 50, [("FOTO", "Kirmizi", "Beyaz"), ("ADACATI", "Yesil", "Beyaz")]), ("S52", 52, [("TEETA", "Pembe", "Beyaz")]), ("S57", 57, [("SEZAI", "Lacivert", "Beyaz")]),
                     ("BESTNET", 60, [("BESTNET", "Siyah", "Siyah"), ("TEKNO", "Mavi", "Beyaz")]), ("S64", 64, [("PHONEX", "Mavi", "Beyaz")]), ("ARCELIK", 66, [("ARCELIK", "Metal", "Beyaz")])): _icli(_ad, _no, _l)
def _oktay():
    with onde(15): ac_("OKTAY", [(99, 1.6, 2.4)], "GriKoyu")
_f15 = BINALAR["S15"]; BINALAR["S15"] = lambda: (_f15(), _oktay())
for _k in BINALAR: K.SONRA[_k] = _ac   # oyma isteyen binalarda kabuğu açar, ötekilerde boş geçer
