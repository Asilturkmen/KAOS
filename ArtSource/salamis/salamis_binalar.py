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
    _OY.clear(); _SON.clear(); K.klima = _KLIMA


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


# ================================================================ cadde cephe takımı
# Caddeye bakan 27 yapının ortak parçaları. Hepsi +x'e bakan duvarda, metreyle çalışır. Yalnızca görünen yüzler çizilir,
# uzak modele (L1) yalnızca `uzak` ile istenen yüzler girer. Çarpışması olanlar: balkon (döşeme altı aşağı bakar) ve yerdeki çiçeklik.
_KLIMA = K.klima


def lv(x0, x1, y0, y1, z0, z1, renk, yuz="fsdua", uzak="", kati=""):
    """Kutunun yalnızca istenen yüzleri. f ön (+x), b arka, s sol (-y), d sağ (+y), u üst, a alt. uzak: uzak modele giren yüzler (True: hepsi). kati: çarpışmaya giren yüzler (hepsi dışa bakar, alt yüz aşağı)."""
    A, B, C, D_ = (K._g(p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))); a, b = K._z(z0), K._z(z1); en, der, h = y1 - y0, x1 - x0, z1 - z0
    for M, hangi in ((K._S["L0"], yuz), (K._S["L1"], yuz if uzak is True else uzak), (K._S["C"], kati)):
        for q in hangi or "":
            if q in "ua":
                z = b if q == "u" else a; P = [(*p, z) for p in ((A, B, C, D_) if q == "u" else (D_, C, B, A))]; st = [(.35, .94 if q == "u" else .28)] * 4; m = [(0, 0), (der, 0), (der, en), (0, en)]
            else:
                p, r, l = dict(f=(B, C, en), d=(C, D_, der), b=(D_, A, en), s=(A, B, der))[q]; k = .2 + min(l / 24, .7); P = [(*p, a), (*r, a), (*r, b), (*p, b)]; st = [(.2, .45), (k, .45), (k, .7), (.2, .7)]; m = [(0, 0), (l, 0), (l, h), (0, h)]
            M.yuz(P, "c", None) if M is K._S["C"] else K._dortgen(M, renk, P, st, m)


def yz(P, renk, uzak=False, cift=False):
    """Eğik düz yüz: noktalar dışarıdan bakınca saat yönünün tersine. cift: iki yüzü de görünür."""
    W = [(*K._g(p[:2]), K._z(p[2])) for p in P]; t = .93 if abs(P[0][2] - P[2][2]) < .6 * math.dist(P[0][:2], P[2][:2]) else .6
    for M in [K._S["L0"]] * bool(uzak != "yalniz") + [K._S["L1"]] * bool(uzak):
        K._dortgen(M, renk, W, [(.3, t), (.6, t), (.6, t), (.3, t)][:len(W)]); cift and K._dortgen(M, renk, W[::-1], [(.3, .4)] * len(W))


def _camuv(): c, r = 2, 3; u = lambda t: c / 4 + .25 * t; v = lambda t: 1 - (r + 1) / 4 + .25 * t; return [(u(.09), v(.09)), (u(.42), v(.09)), (u(.42), v(.42)), (u(.09), v(.42))]
_CAMUV = _camuv()


def camlev(P, cift=True, uzak=False):
    """Göğü yansıtan, içi görünmeyen cam levha (balkon korkuluğu, bölme). Çerçevesiz."""
    W = [(*K._g(p[:2]), K._z(p[2])) for p in P]
    for M in (K._S["L0"], K._S["L1"]) if uzak else (K._S["L0"],):
        M.yuz(W, "Pencere", _CAMUV, (.12, .06, .3, .25)); cift and M is K._S["L0"] and M.yuz([W[1], W[0], W[3], W[2]], "Pencere", _CAMUV, (.12, .06, .3, .25))


def duz_pencere(P, tip, uzak=True):
    """3B çerçevesiz pencere yüzü (dokusundaki çerçeve yeter): camlı balkon, çıkma, merdiven kulesi."""
    T = K._M(); K._pencere(T, tip, [(*K._g(p[:2]), K._z(p[2])) for p in P])
    for M in (K._S["L0"], K._S["L1"]) if uzak else (K._S["L0"],): M.yuz(T.v, "Pencere", T.uv[0], T.k[0])


@contextmanager
def duvarda(k, i):
    """k kütlesinin i. duvarının ortasına geçer: +x dışarı, z mutlak kot. Duvarın boyunu verir."""
    P = k["P"]; a, b = P[i % len(P)], P[(i + 1) % len(P)]; K._eks.append((*ara_nokta(a, b, .5), yonu(a, b), 0.))
    try: yield math.dist(a, b)
    finally: K._eks.pop()


def delikler(k, i):
    """Duvardaki gerçek pencereler: [(kat, y, alt kot, en, boy)]. Kit ile aynı hesap, başka kütlenin içinde kalanlar atlanır."""
    P = k["P"]; A, B = (np.array(P[j % len(P)], float) for j in (i, i + 1)); L = float(np.linalg.norm(B - A)); d = (B - A) / L; n = np.array([d[1], -d[0]]); ozel = k["kenar"].get(i, "yok"); z = k["z0"]; r = []; oteki = [o for o in K._S["kutle"] if o is not k]
    gizli = lambda p, z: any(o["z0"] - .01 <= z <= o["z1"] + .01 and K._icinde(p[0], p[1], o["P"]) for o in oteki)
    for kt in range(k["kat"]):
        h = k["zh"] if kt == 0 else k["kat_h"]; c = k["zemin"] if kt == 0 else k["cephe"]
        if ozel != "yok": c = ozel[min(kt, len(ozel) - 1)] if isinstance(ozel, list) else ozel
        if isinstance(c, dict) and "ara" in c:
            kn = L - 2 * c["bos"]; say = c["say"] or int((kn - c["en"]) / c["ara"] + 1.001 if kn >= c["en"] else 0); bas = L / 2 - (say - 1) * c["ara"] / 2
            for j in range(say):
                s = bas + j * c["ara"]; m = A + d * s + n * .25; zz = z + c["den"] + c["boy"] / 2; e = c["en"] / 2
                if s - e < .04 or s + e > L - .04 or any(gizli(m + d * t, zz) for t in (0, -e, e)): continue
                r.append((kt, s - L / 2, z + c["den"], c["en"], c["boy"]))
        z += h
    return r


def klima2(x, y, z, yon=270, boru=0.):
    """Hafif klima dış ünitesi: yakından pervane kafesi, askı ve boru (kitinkinin beşte biri kadar üçgen)."""
    with yerel(x, y, yon):
        lv(.07, .37, -.42, .42, z - .28, z + .28, "BeyazKirli", "fsdua"); lv(.06, .39, -.44, .44, z + .28, z + .31, "GriAcik", "fsdu"); X = lambda *p: (*K._g(p[:2]), K._z(p[2])); M = K._S["L0"]
        for r, o, c in ((.24, .374, "GriAcik"), (.2, .38, "Antrasit"), (.055, .386, "GriAcik")): K._dortgen(M, c, [X(o, -.12 + r * math.cos(math.tau * i / 10), z + r * math.sin(math.tau * i / 10)) for i in range(10)], [(.5, .6)] * 10)
        for i in range(3): a = math.tau * i / 3 + .4; K._dortgen(M, "Gri", [X(.383, -.12 + .05 * math.cos(a - .8), z + .05 * math.sin(a - .8)), X(.383, -.12 + .19 * math.cos(a), z + .19 * math.sin(a)), X(.383, -.12 + .19 * math.cos(a + .6), z + .19 * math.sin(a + .6))], [(.5, .8)] * 3)
        for i in range(3): lv(.37, .376, .2, .37, z - .16 + .11 * i, z - .12 + .11 * i, "Gri", "f")
        for s in (-.3, .3): lv(0, .4, s - .02, s + .02, z - .33, z - .28, "GriKoyu", "fsda")
        lv(0, .05, .47, .53, z - .1 - boru, z + .16, "BeyazKirli", "fsd")


def hafif():
    """Kitin duvara serpiştirdiği klimaları hafif olanla değiştirir; _ac() eskisini geri koyar (arka sıradaki evler aynı kalsın)."""
    K.klima = klima2


def kusak(P, z0, z1, cik, renk, uzak=True, ic=0., alt=True, atla=()):
    """Planı köşeleri gönyeli dolaşan çıkma: silme, korniş basamağı, saçak."""
    d, e = genislet(P, cik), genislet(P, ic); n = len(P); Q = K._ccw([tuple(p) for p in P])
    for i in range(n):
        if i in atla: continue
        a, b, c, f = d[i], d[(i + 1) % n], e[(i + 1) % n], e[i]; g = lambda p, z: (*K._g(p), K._z(z)); l = min(math.dist(a, b) / 24, 1)
        for M in [K._S["L0"]] * (uzak != "yalniz") + [K._S["L1"]] * bool(uzak):
            K._dortgen(M, renk, [g(a, z0), g(b, z0), g(b, z1), g(a, z1)], [(0, .5), (l, .5), (l, .7), (0, .7)]); M is K._S["L1"] and z1 - z0 < .5 or K._dortgen(M, renk, [g(a, z1), g(b, z1), g(c, z1), g(f, z1)], [(.5, .95)] * 4)
            if alt and M is K._S["L0"]: K._dortgen(M, renk, [g(f, z0), g(c, z0), g(b, z0), g(a, z0)], [(.5, .25)] * 4)


def cerceve(y0, y1, z0, z1, der, renk, kal=.2, x=0., alt=False, uzak=True):
    """Balkonları tek bir gövdede toplayan çıkma çerçeve: iki yanak, üst tabla. uzak=1: uzak modelde yanakların iç yüzü yok."""
    for a, b in ((y0, y0 + kal), (y1 - kal, y1)): lv(x, x + der, a, b, z0, z1 - kal, renk, "fsda", "fsd" if uzak is True else ("fs" if a == y0 else "fd") if uzak else "")
    lv(x, x + der, y0, y1, z1 - kal, z1, renk, "fsdua", "fua" if uzak else ""); alt and lv(x, x + der, y0 + kal, y1 - kal, z0, z0 + kal, renk, "fua", "fa" if uzak else "")


def bal(y0, y1, z, der=1.25, tur="dolu", renk="Beyaz", metal="Antrasit", x=0., yan="sd", dos="Beyaz", panel=None, uzak=True, kalin_=.18):
    """Balkon: damlalıklı döşeme ve gerçek korkuluk. tur: dolu | cam | demir (dikey çubuk) | kafes (çapraz) | yatay | lata. yan: korkuluğu olan yanlar."""
    X = x + der; M1 = "fa" if uzak else ""; ys = "fsd" if yan else "f"; lv(x, X, y0, y1, z - kalin_, z + .01, dos, "", "", "ua"); lv(x, X, y0, y1, z - kalin_, z + .95, dos, "", "", "f" + yan); lv(X - .1, X - .06, y0, y1, z, z + .95, dos, "", "", "b"); lv(x, X, y0, y1, z - kalin_, z + .01, dos, "fsdua", M1); lv(X - .1, X - .05, y0 + .05, y1 - .05, z - kalin_ - .03, z - kalin_, "GriAcik", "fba"); en = y1 - y0
    yanlar_ = [(s, y0 if s == "s" else y1) for s in yan]; ray = lambda zz, h=.045, r=metal, e=.05: (lv(X - .04 - e, X - .04, y0, y1, zz, zz + h, r, "fbua"), [lv(x, X - .04, *((y, y + e) if s == "s" else (y - e, y)), zz, zz + h, r, "sdu") for s, y in yanlar_])
    n = max(1, round(en / 1.25)); dikme = lambda h=1.0, r=metal, z_=z, e=.05: [lv(X - .04 - e, X - .04, y, y + e, z_, z_ + h, r, "fbsd") for y in [y0 + (en - e) * i / n for i in range(n + 1)]]
    if tur == "dolu":
        lv(X - .1, X, y0, y1, z, z + .84, renk, "fbsd"); uzak and lv(x, X + .01, y0, y1, z, z + .88, renk, "", ys); [lv(x, X - .1, *((y, y + .1) if s == "s" else (y - .1, y)), z, z + .84, renk, "sd") for s, y in yanlar_]
        lv(X - .15, X + .04, y0 - .03, y1 + .03, z + .84, z + .9, dos, "fbsdua"); [lv(x, X - .15, *((y - .03, y + .13) if s == "s" else (y - .13, y + .03)), z + .84, z + .9, dos, "sdu") for s, y in yanlar_]; ray(z + 1.05); dikme(.16, metal, z + .89)
        if panel: lv(X, X + .03, y0 + .22, y1 - .22, z + .14, z + .7, panel, "fsdua", "f" if uzak and panel != renk else "")
        lv(X, X + .16, y0 + .3, y0 + .35, z - .03, z + .02, "GriKoyu", "fsda")
    elif tur == "cam":
        lv(X - .12, X, y0, y1, z, z + .1, metal, "fbu"); [camlev([(X - .06, y0 + en * i / n + .04, z + .1), (X - .06, y0 + en * (i + 1) / n - .04, z + .1), (X - .06, y0 + en * (i + 1) / n - .04, z + .98), (X - .06, y0 + en * i / n + .04, z + .98)]) for i in range(n)]; ray(z + 1.0); dikme()
        for s, y in yanlar_: q = [(x + .05, y, z + .06), (X - .1, y, z + .06), (X - .1, y, z + .98), (x + .05, y, z + .98)]; camlev(q if s == "s" else [q[1], q[0], q[3], q[2]])
        if uzak: lv(x, X, y0, y1, z + .01, z + 1.0, "GriMavi", "", ys)
    elif tur == "lata":
        for i in range(5):
            a = z + .1 + .185 * i; lv(X - .05, X - .015, y0, y1, a, a + .14, renk, "fbu"); [lv(x, X - .05, *((y, y + .03) if s == "s" else (y - .03, y)), a, a + .14, renk, "sd") for s, y in yanlar_]
        dikme(1.02); ray(z + 1.02, .04)
        if uzak: lv(x, X, y0, y1, z + .1, z + .98, renk, "", ys)
    else:
        ray(z + 1.0); dikme(1.0) if tur != "demir" else dikme(1.0) if en > 5 else [lv(X - .1, X - .04, y, y + .06, z, z + 1.0, metal, "fbsd") for y in (y0, y1 - .06)]
        if tur == "demir":
            ray(z + .1, .035); m = max(3, round(en / .24)); [lv(X - .08, X - .06, y0 + en * i / m - .013, y0 + en * i / m + .013, z + .13, z + 1.0, metal, "fb") for i in range(1, m)]; q = max(2, round(der / .28)); [lv(x + der * i / q - .013, x + der * i / q + .013, *((y, y + .02) if s == "s" else (y - .02, y)), z + .13, z + 1.0, metal, "sd") for s, y in yanlar_ for i in range(1, q)]
        elif tur == "kafes":
            ray(z + .1, .035)
            for i in range(n):
                a, b = y0 + en * i / n + .05, y0 + en * (i + 1) / n
                for u, w in ((a, b), (b, a)): t = .035; yz([(X - .06, min(u, w), z + (.14 if u < w else 1.0) - (t if u > w else 0)), (X - .06, max(u, w), z + (1.0 if u < w else .14) - (t if u < w else 0)), (X - .06, max(u, w), z + (1.0 if u < w else .14) + (0 if u < w else t)), (X - .06, min(u, w), z + (.14 if u < w else 1.0) + (t if u < w else 0))], metal, cift=True)
                m = (a + b) / 2; lv(X - .075, X - .045, m - .09, m + .09, z + .48, z + .66, metal, "fb")
            for s, y in yanlar_:
                for u, w in ((z + .14, z + 1.0), (z + 1.0, z + .14)): q = [(x, y, u - .02), (X - .06, y, w - .02), (X - .06, y, w + .02), (x, y, u + .02)]; yz(q, metal, cift=True)
        else: [ray(z + .16 + .21 * i, .035, metal, .035) for i in range(4)]
        if uzak: lv(X - .06, X - .02, y0, y1, z + .92, z + 1.04, metal, "", "f")


def camli(y0, y1, z, der, h=3.05, renk="BeyazKirli", alt="BeyazKirli", x=0., tip="serit"):
    """Sonradan camla kapatılmış balkon: dolu etek, sürme cam, alüminyum köşeler."""
    X = x + der; t = z + h - .2; lv(x, X, y0, y1, z - .18, z + .95, alt, "fsda"); lv(x, X - .05, y0, y1, z - .18, t, alt, "", "fsd"); lv(x, X + .03, y0 - .03, y1 + .03, z + .93, z + 1.0, renk, "fsdu"); lv(x, X, y0, y1, t - .14, t + .02, renk, "fsdu"); n = max(1, round((y1 - y0) / 2.1)); w = (y1 - y0) / n
    [duz_pencere([(X - .04, y0 + w * i, z + 1.0), (X - .04, y0 + w * (i + 1), z + 1.0), (X - .04, y0 + w * (i + 1), t - .14), (X - .04, y0 + w * i, t - .14)], tip) for i in range(n)]
    duz_pencere([(x, y0 + .03, z + 1.0), (X - .04, y0 + .03, z + 1.0), (X - .04, y0 + .03, t - .14), (x, y0 + .03, t - .14)], "ikili", False); duz_pencere([(X - .04, y1 - .03, z + 1.0), (x, y1 - .03, z + 1.0), (x, y1 - .03, t - .14), (X - .04, y1 - .03, t - .14)], "ikili", False)
    for y in [y0 + w * i for i in range(n + 1)]: lv(X - .06, X + .02, y - .04, y + .04, z + 1.0, t - .14, renk, "fsd")


def lata_perde(y0, y1, z0, z1, x, renk="AhsapAcik", ara=.17, en=.07, der=.06, ray=True, uzak=True):
    """Düşey ahşap çıtalı gölgelik."""
    n = max(2, round((y1 - y0) / ara)); [lv(x, x + der, y0 + (y1 - y0) * (i + .5) / n - en / 2, y0 + (y1 - y0) * (i + .5) / n + en / 2, z0, z1, renk, "fsd") for i in range(n)]
    if ray: [lv(x - .03, x + .02, y0, y1, z, z + .06, "Antrasit", "fua") for z in (z0 + .12, z1 - .2)]
    if uzak: lv(x, x + der, y0, y1, z0, z1, renk, "", "f")


def markiz(y, en, z, der, renk, cizgi=None, x=0., dus=.42, etek=.24, uzak=True, kol=True):
    """Kumaş tente: eğik örtü, sarkan etek, istenirse çizgili, altında metal kollar."""
    a, b = y - en / 2, y + en / 2; X = x + der; n = max(4, round(en / .5)) if cizgi else 1; w = en / n; lv(x, x + .12, a - .03, b + .03, z - .02, z + .1, "GriAcik", "fsdu")
    for i in range(n):
        c = cizgi if cizgi and i % 2 else renk; u, v = a + w * i, a + w * (i + 1); yz([(x + .05, u, z + .04), (X, u, z - dus), (X, v, z - dus), (x + .05, v, z + .04)], c, cift=True); lv(X, X + .02, u, v, z - dus - etek, z - dus, c, "fb")
    for s, t in ((a, 1), (b, 0)): q = [(x + .05, s, z - dus), (X, s, z - dus), (x + .05, s, z + .04)]; yz(q if t else q[::-1], renk, cift=True)
    if kol: [(lv(x + .05, X, s - .015, s + .015, z - dus - .03, z - dus, "Metal", "sdua")) for s in (a + .1, b - .1)]
    if uzak: yz([(x, a, z + .04), (X, a, z - dus), (X, b, z - dus), (x, b, z + .04)], renk, uzak="yalniz"); lv(x, X, a, b, z - dus - etek, z - dus, renk, "", "f")


def panjur(y, z, en, boy, renk="Kahve", yari=1., uzak=False, x=0.):
    """Pencerenin iki yanında açık duran tahta panjur kanatları."""
    w = en / 2 * yari
    for s in (-1, 1):
        a, b = sorted((y + s * (en / 2 + .03), y + s * (en / 2 + .03 + w))); lv(x, x + .055, a, b, z, z + boy, renk, "fsdua", "f" if uzak else ""); n = 4
        for i in range(n): c = z + .08 + (boy - .12) * i / n; lv(x + .055, x + .062, a + .06, b - .06, c, c + .045, "KahveKoyu" if renk not in ("Siyah", "Antrasit") else "GriKoyu", "f")


def pervaz(y, z, en, boy, renk="Beyaz", kal=.12, cik=.07, taban=True, yanlar_=True):
    """Pencere çevresinde sıva pervaz ve damlalıklı lento."""
    lv(0, cik + .05, y - en / 2 - kal - .05, y + en / 2 + kal + .05, z + boy, z + boy + kal, renk, "fsdua"); taban and lv(0, cik + .07, y - en / 2 - kal, y + en / 2 + kal, z - .1, z, renk, "fsdua")
    if yanlar_: [lv(0, cik, a, a + kal, z, z + boy, renk, "fsd") for a in (y - en / 2 - kal, y + en / 2)]


def kepenk(y, z, en, boy, oran=.4, renk="GriAcik", kutu_=True, x=0.):
    """Stor kepenk: üstte kutusu, istenen oranda inmiş yatay dilimli perde."""
    kutu_ and lv(x, x + .15, y - en / 2 - .06, y + en / 2 + .06, z + boy - .02, z + boy + .2, renk, "fsdua")
    if oran > .02:
        h = boy * oran; lv(x - .06, x - .02, y - en / 2, y + en / 2, z + boy - h, z + boy, renk, "fa"); n = max(1, int(h / .16)); [lv(x - .02, x - .015, y - en / 2, y + en / 2, z + boy - h + h * i / n + .01, z + boy - h + h * i / n + .03, "Gri", "f") for i in range(n)]; lv(x - .06, x + .0, y - en / 2, y + en / 2, z + boy - h - .05, z + boy - h, "Gri", "fua")


def kutu_soge(y, z, en, boy, renk="Antrasit", der=.32, kal=.07, uzak=False):
    """Pencereyi saran derin metal kasa (güneş kırıcı)."""
    a, b, c, d = y - en / 2 - kal, y + en / 2 + kal, z - kal, z + boy + kal; lv(0, der, a, a + kal, c, d, renk, "fsd"); lv(0, der, b - kal, b, c, d, renk, "fsd"); lv(0, der, a, b, d - kal, d, renk, "fua"); lv(0, der, a, b, c, c + kal, renk, "fua"); uzak and lv(0, der, a, b, c, d, renk, "", "sdu")


def cali(x, y, z, r=.3, h=.5, renk="Yesil", n=6):
    """Saksı bitkisi: yuvarlak, düzensiz öbek."""
    X, Y = K._g((x, y)); z = K._z(z); f = x * 7 + y * 3; M = K._S["L0"]; hal = [[(X + math.cos(math.tau * i / n + f) * r * q * (1 + .16 * math.sin(i * 2.4 + f + q)), Y + math.sin(math.tau * i / n + f) * r * q * (1 + .16 * math.sin(i * 2.4 + f + q)), z + h * t) for i in range(n)] for q, t in ((.6, 0), (1, .42), (.68, .82))]
    for i in range(n):
        j = (i + 1) % n; [K._dortgen(M, renk, [a[i], a[j], b[j], b[i]], [(.5, t)] * 4) for a, b, t in ((hal[0], hal[1], .35), (hal[1], hal[2], .7))]; K._dortgen(M, renk, [hal[2][i], hal[2][j], (X, Y, z + h)], [(.5, .95)] * 3)


def saksili(x0, x1, y0, y1, z, h=.34, renk="Kiremit", yes="Yesil", n=None):
    """Uzun çiçeklik ve içindeki çalılar. Yerdekilerin çarpışması olur, balkondakilerin olmaz."""
    lv(x0, x1, y0, y1, z, z + h, renk, "fbsdu", "", "fbsdu" if z < .3 else ""); lv(x0 + .03, x1 - .03, y0 + .03, y1 - .03, z + h, z + h + .004, "KahveKoyu", "u"); n = n or max(1, round((y1 - y0) / .42)); [cali((x0 + x1) / 2, y0 + (y1 - y0) * (i + .5) / n, z + h - .02, min(.27, (y1 - y0) / n * .62), .34 + .1 * math.sin(i * 2.1 + y0), yes if i % 3 else "YesilAcik") for i in range(n)]


def saksili_y(x0, x1, y0, y1, z, h=.34, renk="Kiremit", yes="Yesil"):
    """Boyu x ekseninde uzanan çiçeklik."""
    with yerel(0, 0, 90): saksili(y0, y1, -x1, -x0, z, h, renk, yes)


def balkon_esya(y0, y1, z, der, tur, r, x=0.):
    """Balkonda yaşayan şeyler. tur: masa | camasir | klima | canak | saksi | dolap"""
    m = r.uniform(y0 + .8, y1 - .8) if y1 - y0 > 1.8 else (y0 + y1) / 2
    if tur == "masa":
        X = x + der * .55; lv(X - .28, X + .28, m - .28, m + .28, z + .7, z + .74, "Beyaz", "fsdua"); lv(X - .03, X + .03, m - .03, m + .03, z, z + .7, "GriKoyu", "fbsd")
        for s in (-1, 1): a = m + s * .62; lv(X - .2, X + .2, a - .2, a + .2, z + .4, z + .45, "Beyaz", "fsdua"); lv(X - .2, X + .2, *sorted((a + s * .2, a + s * .24)), z + .02, z + .88, "Beyaz", "fsd")
    elif tur == "camasir":
        X = x + der * .6; lv(X - .02, X + .02, m - .75, m + .75, z + 1.5, z + 1.53, "Metal", "fbua"); [lv(X - .02, X + .02, m + s * .75 - .02, m + s * .75 + .02, z, z + 1.5, "Metal", "fsd") for s in (-1, 1)]; [lv(X - .01, X + .01, m - .66 + .34 * i, m - .66 + .34 * i + r.uniform(.22, .3), z + 1.5 - r.uniform(.4, .75), z + 1.5, r.choice(("Beyaz", "MaviAcik", "Kirmizi", "SariAcik", "Lacivert", "Pembe")), "fb") for i in range(4)]
    elif tur == "klima": klima2(x, m, z + 2.35, 0, 0)
    elif tur == "canak": canak(x + der - .02, y1 - .25, z + 1.15, .32)
    elif tur == "saksi": [(lv(x + der - .45, x + der - .15, a - .15, a + .15, z, z + .3, "Kiremit", "fbsdu"), cali(x + der - .3, a, z + .28, .26, .5)) for a in (y0 + .35, y0 + .85)]
    else: lv(x + .02, x + .42, y1 - .95, y1 - .12, z, z + 1.7, "BeyazKirli", "fsu"); lv(x + .42, x + .425, y1 - .545, y1 - .525, z + .08, z + 1.62, "Gri", "f")


def canak(x, y, z, r=.4, don=0):
    """Çanak anten, güneydoğu göğüne bakar."""
    with yerel(x, y, don):
        n = 10; g = lambda *p: (*K._g(p[:2]), K._z(p[2])); M = K._S["L0"]; C = [(.30 * r + .30 * r * math.sin(math.tau * i / n), r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)]; C = [(-(p[2] - z) * .45 + .3 * r, p[1], p[2]) for p in C]
        for a, b in zip(C, C[1:] + C[:1]): o = (.05, 0, z); K._dortgen(M, "GriAcik", [g(*o), g(*a), g(*b)], [(.5, .6)] * 3); K._dortgen(M, "Gri", [g(*o), g(*b), g(*a)], [(.5, .4)] * 3)
        cubuk((.05, 0, z - .3 * r), (.05 + r * .9, 0, z + .1), .012, "GriKoyu"); lv(-.03, .05, -.03, .03, z - .6, z, "GriKoyu", "fbsd")


# ---------------------------------------------------------------- dükkân katı
def lamba_kolu(y, z, x=0., renk="Siyah", der=.55):
    """Tabelayı aydınlatan ince kollu lamba."""
    lv(x, x + der, y - .012, y + .012, z, z + .025, renk, "sdua"); lv(x + der - .09, x + der + .09, y - .07, y + .07, z - .1, z + .03, renk, "fbsdu"); lv(x + der - .07, x + der + .07, y - .05, y + .05, z - .101, z - .1, "SariAcik", "a")


def levha(ad, y, en, z, zemin="Antrasit", renk="Beyaz", h=.8, x=0., boy=None, kenar=None, lamba=0):
    """Dükkân tabelası: kasa, çıkıntılı metal kenar, kabartma yazı, istenirse lambalar. Yazının yeri eski tabela() ile aynı."""
    a, b, t, u = y - en / 2, y + en / 2, z - h / 2, z + h / 2; lv(x, x + .18, a, b, t, u, zemin, "fsdua", "f")
    if kenar: lv(x, x + .23, a - .03, b + .03, u - .02, u + .05, kenar, "fsdua"); lv(x, x + .23, a - .03, b + .03, t - .05, t + .02, kenar, "fsdua"); [lv(x, x + .23, c, c + .06, t, u, kenar, "fsd") for c in (a - .03, b - .03)]
    if ad: yazi(ad, x + .185, y, z, boy or min(h * .56, (en - .5) / (max(len(ad), 4) * .72)), renk, yon=0)
    [lamba_kolu(a + en * (i + .5) / lamba, u + .1, x + .02) for i in range(lamba)]


def dukkan_kati(L, zh, liste, ayak="BeyazKirli", kaide="GriKoyu", kenar="Antrasit", lamba=2, x=0., kepenk_="GriAcik", spot=None, der=1.25):
    """Dükkân sırası: tabelalar, kepenk kutuları, tenteler, kaideli ayaklar, balkon altı spotları. liste: (ad, zemin, yazı, tente|None[, pay[, çizgi]])."""
    T = sum(q[4] if len(q) > 4 else 1 for q in liste); y = -L / 2; sinir = [y]
    for q in liste:
        w = L * (q[4] if len(q) > 4 else 1) / T; m = y + w / 2; c = q[5] if len(q) > 5 else None; levha(q[0], m, w - .3, zh - .5, q[1], q[2], x=x, kenar=kenar if kenar != q[1] else "GriAcik", lamba=lamba if not q[3] else 0)
        lv(x, x + .2, m - w / 2 + .19, m + w / 2 - .19, zh - 1.1, zh - .9, kepenk_, "fa", ""); lv(x + .2, x + .205, m - w / 2 + .19, m + w / 2 - .19, zh - 1.01, zh - .99, "Gri", "f")
        if q[3]: markiz(m, w - .5, zh - .95, 1.5, q[3], c, x)
        y += w; sinir.append(y)
    for i, y in enumerate(sinir):
        a, b = (y, y + .18) if i == 0 else (y - .18, y) if i == len(sinir) - 1 else (y - .17, y + .17); lv(x, x + .17, a, b, .55, zh - .9, ayak, "fsd", "f"); lv(x, x + .22, a, b, 0, .55, kaide, "fsdu", ""); lv(x, x + .22, a, b, zh - 1.02, zh - .9, ayak, "fsda")
    n = spot if spot is not None else max(2, round(L / 1.9))
    if der > .5: [lv(der * .45, der * .45 + .16, -L / 2 + L * (i + .5) / n - .08, -L / 2 + L * (i + .5) / n + .08, zh - .215, zh - .18, "SariAcik", "fsda") for i in range(n)]
    return sinir


def vitrin_dograma(y, en, z1, renk="Antrasit", kapi=0, z0=.12, x=-.1, afis=None):
    """İçine girilmeyen dükkânın camına gerçek doğrama: etek, ara kayıt, kapı kanadı (kapi -1 sol, 1 sağ, 0 yok) ve kulpu."""
    a, b = y - en / 2 + .05, y + en / 2 - .05; w = min(.98, (b - a) * .45); ka, kb = (a, a + w) if kapi < 0 else (b - w, b); g = (b, b) if not kapi else (ka, kb)
    ca, cb = (a, b) if not kapi else ((kb, b) if kapi < 0 else (a, ka)); lv(x, x + .07, ca, cb, z0, z0 + .38, renk, "fu"); m = max(1, round((cb - ca) / 1.25)); [lv(x, x + .06, ca + (cb - ca) * i / m - .025, ca + (cb - ca) * i / m + .025, z0 + .38, z1, renk, "fsd") for i in range(1, m)]
    if kapi:
        [lv(x, x + .09, c, c + .07, z0, z0 + 2.2, renk, "fsd") for c in (ka, kb - .07)]; lv(x, x + .09, ka, kb, z0 + 2.13, z0 + 2.2, renk, "fa"); lv(x, x + .08, ka + .07, kb - .07, z0, z0 + .2, renk, "fu"); k = kb - .16 if kapi < 0 else ka + .12; lv(x + .12, x + .15, k, k + .035, z0 + .8, z0 + 1.45, "Metal", "fsd")
    for i, r in enumerate(afis or ()): c = ca + .18 + .62 * i; c + .45 < cb and lv(x + .005, x + .01, c, c + .45, z0 + .75, z0 + 1.4, r, "f")


def inik_kepenk(y, en, z0, z1, renk="GriAcik", x=-.13, cizgi="Gri"):
    """Kapalı dükkân kepengi, yatay dilimli."""
    lv(x, x + .06, y - en / 2, y + en / 2, z0, z1, renk, "f", "f"); n = max(3, round((z1 - z0) / .24)); [lv(x + .06, x + .075, y - en / 2, y + en / 2, z0 + (z1 - z0) * i / n - .018, z0 + (z1 - z0) * i / n + .018, cizgi, "fu") for i in range(1, n)]; lv(x + .06, x + .1, y - en / 2, y + en / 2, z0, z0 + .1, "GriKoyu", "fu"); lv(x + .1, x + .12, y - .12, y + .12, z0 + .03, z0 + .07, "Metal", "fua")


def yan_giris(y, vurgu, ad, no=0, sac=1.0, z=.0):
    """Apartmanın yan cephedeki girişi: çerçeve, camlı demir kapı, saçak, lamba, zil, numara."""
    lv(0, .16, y - 1.0, y + 1.0, 0, 2.95, vurgu, "fsdu", "f"); duz_pencere([(.17, y - .78, .14), (.17, y + .78, .14), (.17, y + .78, 2.3), (.17, y - .78, 2.3)], "camkapi"); [lv(.16, .22, a, a + .07, .1, 2.37, "Antrasit", "fsd") for a in (y - .85, y + .78, y - .035)]; lv(.16, .22, y - .85, y + .85, 2.3, 2.37, "Antrasit", "fua")
    lv(0, sac, y - 1.25, y + 1.25, 2.62, 2.74, "Beyaz", "fsdua", "fa"); lv(sac, sac + .03, y - 1.25, y + 1.25, 2.58, 2.78, vurgu, "fsdua"); lv(sac * .4, sac * .4 + .2, y - .1, y + .1, 2.58, 2.62, "SariAcik", "fsda"); lv(0, .95, y - 1.1, y + 1.1, 0, .13, "Beton", "fsdu"); lv(.16, .2, y + .89, y + .98, 1.25, 1.6, "Metal", "fsdu"); ad and yazi(ad, .17, y, 2.48, .15, "Beyaz" if vurgu not in ("Beyaz", "BeyazKirli", "Krem", "Bej", "GriAcik") else "Antrasit", yon=0)


def yan_zemin(L, zh, etek="GriOrta", kapi=None, vent=(), kucuk=(), sayac=None, renk="BeyazKirli", lamba=()):
    """Dükkânların sağır yan duvarı: taş etek, servis kapıları, tel kafesli tepe pencereleri, havalandırma, sayaç dolabı."""
    n = max(2, round(L / 2.6)); bos = [(k - .62, k + .62) for k in kapi or ()] 
    for i in range(n): a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; any(a < d and b > c for c, d in bos) or lv(0, .045, a + .012, b - .012, 0, 1.05, etek, "fsdu")
    lv(0, .06, -L / 2, L / 2, 1.05, 1.13, renk, "fua"); lv(0, .05, -L / 2, L / 2, 0, 1.1, etek, "", "f")
    for y in kapi or (): lv(0, .07, y - .56, y + .56, 0, 2.2, "GriKoyu", "fsdu"); lv(.07, .085, y - .46, y + .46, .06, 2.1, "Gri", "fsdu"); [lv(.085, .1, y - .3, y + .3, z, z + .035, "GriKoyu", "f") for z in (.4, .5, .6)]; lv(.085, .13, y + .3, y + .42, 1.02, 1.06, "Metal", "fua"); lv(0, .5, y - .7, y + .7, 2.36, 2.42, "GriAcik", "fsdua")
    for y in vent: lv(0, .06, y - .5, y + .5, zh - 1.35, zh - .8, "GriAcik", "fsdua"); [lv(.06, .1, y - .44, y + .44, zh - 1.3 + .1 * i, zh - 1.255 + .1 * i, "Gri", "fu") for i in range(5)]
    for y in kucuk: duz_pencere([(.02, y - .55, 2.15), (.02, y + .55, 2.15), (.02, y + .55, 2.8), (.02, y - .55, 2.8)], "ikili", False); pervaz(y, 2.15, 1.1, .65, renk, .07, .05); [lv(.09, .1, y - .5 + .2 * i, y - .475 + .2 * i, 2.15, 2.8, "GriKoyu", "f") for i in range(6)]
    for y in sayac or (): lv(0, .22, y - .5, y + .5, .75, 1.75, "GriAcik", "fsdua"); [lv(.22, .225, y - .4 + .42 * i, y - .06 + .42 * i, 1.25, 1.55, "GriKoyu", "f") for i in (0, 1)]; lv(.04, .09, y - .05, y + .05, 1.75, zh, "Gri", "fsd")
    for y in lamba: lv(0, .16, y - .07, y + .07, 2.5, 2.72, "Siyah", "fsdu"); lv(.03, .13, y - .05, y + .05, 2.499, 2.5, "SariAcik", "a")


def baca(L_y, z0, z1, renk="Metal", r=.2, x=.28):
    """Mutfak bacası: duvardan çıkan, kelepçeli, şapkalı kanal."""
    lv(x - r, x + r, L_y - r, L_y + r, z0, z1, renk, "fsdb", "fd"); n = int((z1 - z0) / 2.4); [lv(0, x + r + .03, L_y - r - .03, L_y + r + .03, z0 + 1.0 + 2.4 * i, z0 + 1.06 + 2.4 * i, "GriKoyu", "fsdua") for i in range(n)]; lv(0, x - r, L_y - r, L_y + r, z0, z0 + .4, renk, "sdua"); lv(x - r - .1, x + r + .1, L_y - r - .1, L_y + r + .1, z1 + .18, z1 + .26, "GriKoyu", "fbsdua"); [lv(x + a - .02, x + a + .02, L_y + b - .02, L_y + b + .02, z1, z1 + .18, "GriKoyu", "fsd") for a in (-r, r) for b in (-r, r)]


def cati_(no, P, H, renk="Beyaz", parapet=.9, sacak=True):
    """tepe() ile aynı çatı; uzak modele yalnızca saçak ve merdiven kulesi girer."""
    L1 = K._S["L1"]; K._S["L1"] = K._M(); tepe(no, P, H, renk, parapet); K._S["L1"] = L1; ic = genislet(P, -1.3); cx, cy = _merkez(P); sacak and kusak(P, H - .12, H + .1, .3, "Beyaz", uzak="yalniz")
    if abs(K._alan(P)) > 95 and all(K._icinde(cx + a, cy + b, ic) for a in (-1.7, 1.7) for b in (-1.4, 1.4)): lv(cx - 1.7, cx + 1.7, cy - 1.4, cy + 1.4, H, H + 2.7, renk, "", "fbsdu"); lv(cx - 1.75, cx + 1.75, cy - 1.45, cy + 1.45, H + 2.3, H + 2.4, "GriAcik", "fbsd")


def arka_tesisat(k, i, r, en=2.9, renk="Beyaz"):
    """Arka duvarın balkonsuz yerleri: küçük banyo pencereleri ve pis su boruları."""
    with duvarda(k, i) as W:
        q = [t for t in delikler(k, i) if t[0]]; ys = sorted({round(t[1], 2) for t in q}); zs = sorted({t[2] for t in q})
        if not ys: return
        ucl = [(-W / 2, ys[0] - en / 2)] + [(a + en / 2, b - en / 2) for a, b in zip(ys, ys[1:])] + [(ys[-1] + en / 2, W / 2)]
        for a, b in ucl:
            if b - a < 1.15: continue
            c = (a + b) / 2 - .1; lv(0, .1, c + .52, c + .62, .4, zs[-1] + 2.4, "GriAcik", "fsd"); [(duz_pencere([(.02, c - .3, z + 1.25), (.02, c + .3, z + 1.25), (.02, c + .3, z + 1.95), (.02, c - .3, z + 1.95)], "kucuk", False), pervaz(c, z + 1.25, .6, .7, renk, .06, .04, yanlar_=False), lv(0, .13, c + .49, c + .65, z + .9, z + 1.02, "Gri", "fsdu"), lv(0, .09, c + .1, c + .52, z + .92, z + 1.0, "GriAcik", "fua")) for z in zs]


def arka_cephe(k, i, zh, r, renk="Beyaz", metal="GriAcik", cam_oran=.35, tur="demir", der=1.1, en=2.9):
    """Arka balkonlar: kimi camla kapatılmış, kimi çamaşırlı, kimi boş."""
    H = k["z1"]
    with duvarda(k, i):
        for kt, y, z, w, b in delikler(k, i):
            if kt == 0: continue
            z -= .1
            if r.random() < cam_oran: camli(y - en / 2, y + en / 2, z, der, renk="Beyaz", alt=renk, tip=r.choice(("serit", "uclu")))
            else: bal(y - en / 2, y + en / 2, z, der, tur, renk, metal); r.random() < .55 and balkon_esya(y - en / 2, y + en / 2, z, der, r.choice(("camasir", "dolap", "klima", "camasir", "saksi")), r)
    arka_tesisat(k, i, r, en, renk)


def yan_cephe(k, i, sus, r, klimali=.25, bas=1, uzak=False):
    """Bir duvarın pencerelerini süsler. sus: f(y, alt kot, en, boy, kat, sıra) ya da (tür, renk) ikilisi."""
    f = sus if callable(sus) else dict(panjur=lambda y, z, e, b, kt, j: (panjur(y, z, e, b, sus[1]), uzak and lv(0, .03, y - e, y + e, z, z + b, sus[1], "", "f"), lv(0, .13, y - e / 2 - .1, y + e / 2 + .1, z + b, z + b + .1, "BeyazKirli", "fsda")), pervaz=lambda y, z, e, b, kt, j: pervaz(y, z, e, b, sus[1]), kepenk=lambda y, z, e, b, kt, j: kepenk(y, z, e, b, r.choice((0, .25, .45, .7, 1)), sus[1]), kasa=lambda y, z, e, b, kt, j: (kutu_soge(y, z, e, b, sus[1]), uzak and lv(0, .03, y - e / 2 - .16, y + e / 2 + .16, z - .16, z + b + .16, sus[1], "", "f")))[sus[0]]
    with duvarda(k, i):
        q = delikler(k, i); ys = sorted({round(t[1], 2) for t in q})
        for kt, y, z, e, b in q:
            if kt < bas: continue
            f(y, z, e, b, kt, ys.index(round(y, 2))); r.random() < klimali and klima2(0, y + r.choice((-.35, .35)), z - .55, 0, r.choice((.5, 1.2)))
    return ys


def govde(no, kat, duvar, zh=3.9, h=3.05, ara=4., dukkan=True, zd=None, silme=None, parapet=.9, on=None, arka_=True, yan=None, P=None, L=None, cati=True, bos_zemin=False):
    """apt() ile aynı kütle, pencere aksları ve çarpışma; balkon ve dükkân parçaları ayrıca eklenir. Verir: (kütle, plan, boy, aks sayısı, aks arası, çatı kotu)."""
    if P is None: P, L = yerele(PLAN[no]), math.dist(*PLAN[no][:2])
    yan = yan or YAN; n = max(1, round(L / ara)); s = L / n; oda = on or cephe("balkon", ara=s, en=min(2.3, s - 1.1), boy=2.2, den=.1, say=n, denizlik=False, bos=.2); ar = cephe("balkon", ara=4.2, en=1.7, boy=2.2, den=.1, denizlik=False, bos=1.2) if arka_ else yan
    kutle(P, kat, h, zemin_h=zh, duvar=duvar, zemin_duvar=zd, cephe=yan, zemin=None if dukkan else yan, kenar={0: [VIT(s, n, zh), oda], **({2: [yan, ar]} if len(P) == 4 else {})}, silme=silme, parapet=parapet, esya=False); H = zh + (kat - 1) * h
    if cati: cati_(no, P, H, duvar, parapet)
    return K._S["kutle"][-1], P, L, n, s, H


def onluk(L, H, parapet, renk, y0=None, y1=None, yuk=.7, der=.3, bant=None):
    """Ön cephenin tepesinde yükselen alın: caddeden bakınca çatı çizgisini kırar."""
    y0, y1 = -L / 2 if y0 is None else y0, L / 2 if y1 is None else y1; z = H + parapet; lv(-der, .1, y0, y1, z - .1, z + yuk, renk, "fbsdu", "fbsdu"); lv(-der - .05, .16, y0 - .05, y1 + .05, z + yuk, z + yuk + .09, "BeyazKirli", "fbsdua"); bant and lv(.1, .13, y0 + .3, y1 - .3, z + yuk * .3, z + yuk * .7, bant, "fsdua", "f")


def pergola(x0, x1, y0, y1, z, h=2.3, renk="Ahsap", n=9, uzak=True):
    """Çatı terasında çıtalı gölgelik."""
    [lv(x - .05, x + .05, y - .05, y + .05, z, z + h, renk, "fbsd", "fs" if uzak else "") for x in (x0, x1) for y in (y0, y1)]; [lv(x - .04, x + .04, y0 - .25, y1 + .25, z + h, z + h + .14, renk, "fbsdua", "f" if uzak else "") for x in (x0, x1)]; [lv(x0 - .3, x1 + .3, y0 + (y1 - y0) * i / n - .03, y0 + (y1 - y0) * i / n + .03, z + h + .14, z + h + .24, renk, "fsda") for i in range(n + 1)]; uzak and lv(x0 - .3, x1 + .3, y0, y1, z + h + .2, z + h + .22, renk, "", "ua")


def cati_unite(x, y, z, en=2.2, der=1.2, h=1.3, don=0):
    """Çatıdaki klima santrali: ızgaralı kasa, üstte iki pervane, kanal."""
    with yerel(x, y, don):
        lv(-der / 2, der / 2, -en / 2, en / 2, z + .12, z + h, "GriAcik", "fbsdu", "fsu"); [lv(s * der / 2 - .03, s * der / 2 + .03, -en / 2 + .1, en / 2 - .1, z + .3 + .2 * i, z + .4 + .2 * i, "Gri", "fbu") for i in range(4) for s in (-1, 1)]
        for t in (-en / 4, en / 4): silindir(0, t, z + h, z + h + .12, .36, "GriKoyu", n=10, uzak=False)
        lv(-der / 2 - 1.1, -der / 2, -.3, .3, z + .4, z + .95, "Metal", "bsdu")


# ================================================================ kuzey: Crown Hotel - çember
@bina("S06")
def s06():
    """Büro binası: şerit pencerelerin üstünde kanatlı güneş kırıcı, solda koyu dikme, sağda eğik bej kanat."""
    hafif(); r = random.Random(6)
    with onde(6):
        k, P, L, n, s, H = govde(6, 4, "Beyaz", ara=3.0, on=cephe("serit", ara=3.0, en=2.5, boy=1.5, den=.9, say=4, denizlik=False)); yl = lambda z: L / 2 - 4.6 + 1.4 * (z - 4.3) / (H - 3.8); sol = -L / 2 + 1.62
        for i in range(3):
            z = 3.9 + 3.05 * i; [lv(0, .13, -L / 2 + 3 * j - .21, -L / 2 + 3 * j + .21, z + .9, z + 2.4, "Kahve", "fsd", "f") for j in range(1, 4) if -L / 2 + 3 * j < yl(z + 1) + .3]
            lv(0, .06, sol, yl(z) + .1, z + .1, z + .78, "GriAcik", "fua", "f"); lv(0, .16, sol, yl(z + .9) + .1, z + .78, z + .87, "GriKoyu", "fua"); [lv(.06, .068, y - .012, y + .012, z + .1, z + .78, "GriKoyu", "f") for y in (-3.75, -3, -1.5, 0, .75)]
            for j in range(3): lv(.12 + .2 * j, .19 + .2 * j, sol, yl(z + 2.5) + .1, z + 2.5 - .05 * j, z + 2.62 - .05 * j, "Metal", "fbua", "f" if j == 2 else "")
            [lv(0, .62, y - .02, y + .02, z + 2.4, z + 2.52, "GriKoyu", "fsda") for y in (sol + .2, -1.5, 1.5) if y < yl(z + 2.5)]
        lv(0, .34, -L / 2 - .02, sol, 3.95, H + 1.7, "GriKoyu", "fbsdua", "fsdu"); [lv(.34, .35, -L / 2 - .02, sol, 3.95 + 1.525 * i, 3.98 + 1.525 * i, "Antrasit", "f") for i in range(1, 8)]; lv(.34, .36, -L / 2 + 1.1, -L / 2 + 1.2, 4.6, H + 1.1, "SariAcik", "f", "f"); lv(-.05, .4, -L / 2 - .08, sol + .06, H + 1.7, H + 1.78, "GriAcik", "fbsdua")
        kalin([(.5, L / 2 - 4.6, 4.3), (.5, L / 2 - .4, 4.3), (.9, L / 2 - .4, H + .5), (.9, L / 2 - 3.2, H + .5)], (-.35, 0, 0), "PanelKahve"); X = lambda z: .508 + .4 * (z - 4.3) / (H - 3.8)
        for i in range(1, 7): z = 4.3 + (H - 3.8) * i / 7; yz([(X(z), yl(z) + .02, z), (X(z), L / 2 - .4, z), (X(z + .03), L / 2 - .4, z + .03), (X(z + .03), yl(z) + .02, z + .03)], "Kahve")
        yz([(X(4.4) + .01, yl(4.4) + .12, 4.4), (X(4.4) + .01, yl(4.4) + .2, 4.4), (X(H + .4) + .01, yl(H + .4) + .2, H + .4), (X(H + .4) + .01, yl(H + .4) + .12, H + .4)], "SariAcik")
        dukkan_kati(L, 3.9, [("EVRİM KIRTASİYE", "Mavi", "Beyaz", None), ("SWEET HOLES", "Pembe", "Bordo", "Pembe", .8, "Beyaz"), ("ÇINAR PASTANESİ", "Bordo", "Krem", "Bordo", 1, "Krem")], der=.34)
        [vitrin_dograma(-L / 2 + s * (i + .5), s - .45, 2.72, c, kp, afis=a) for i, (c, kp, a) in enumerate((("MaviKoyu", 1, ("SariAcik", "Beyaz")), ("Bordo", 0, None), ("KahveKoyu", -1, None), ("KahveKoyu", 1, None)))]
        kusak(P, H + .5, H + .62, .1, "GriAcik", uzak=False)
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "GriOrta", kapi=(-5.2,), vent=(-2.4,), kucuk=(1.0, 3.2), sayac=(-6.9,)); yan_giris(W / 2 - 2.2, "GriKoyu", "DEFNE APT."); [lv(0, .28, y - .1, y + .1, 3.3, H + .75, "Kahve", "fsdua", "fsd") for y in (W / 2 - 1.0, W / 2 - 3.6)]
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "GriOrta", kapi=(4.8,), vent=(1.2, -1.4), kucuk=(-4.2, -6.4)); baca(W / 2 - .7, 2.6, H + 1.6)
    yan_cephe(k, 3, ("kasa", "GriKoyu"), r, .2, uzak=True); yan_cephe(k, 1, ("pervaz", "GriAcik"), r, .35); arka_cephe(k, 2, 3.9, r, "BeyazKirli", "GriKoyu", .4)


@bina("CROWN")
def crown():
    hafif()
    with onde(8) as (P, L):
        g, h, n = 3.9, 3.15, 9; e = L / 2; H = 2 * g + (n - 1) * h
        cam_ = cephe("camduvar", ara=L / 5, en=L / 5 - .7, boy=3.0, den=.25, say=5, denizlik=False, bos=.1); od = cephe("koyu", ara=3.1, en=2.5, boy=2.25, den=.12, say=4, denizlik=False, bos=.1); yn = cephe("dar", ara=3.6, en=1.0, boy=1.5, den=.9)
        kutle(dik(-2, -e, 1.5, e), 2, g, duvar="BejTas", cephe=None, kenar={1: [cam_, None]}, parapet=.8, esya=False); [pencere(1.5, y, g + .3, 2.5, 3.0, "camduvar", 0, "Antrasit") for y in (-6.7, -3.5, 7.0)]   # krem taş giriş, tabelanın arkası düz duvar
        kutle(P, n + 1, h, zemin_h=2 * g - h, duvar="Beyaz", cephe=yn, zemin=None, kenar={0: [None, None, *[od] * n]}, parapet=1.3, esya=False); kule = K._S["kutle"][-1]
        for k in range(1, n):   # cam korkuluklu odalar: ortada bölme, tavanda lamba, dış köşede ahşap çıta
            z = 2 * g + (k - 1) * h
            for s in (-1, 1):
                y0, y1 = sorted((s * 1.18, s * (e - .1))); bal(y0, y1, z, 1.35, "cam", metal="GriAcik", kalin_=.22); m = (y0 + y1) / 2; lv(0, 1.2, m - .035, m + .035, z, z + 2.3, "BeyazKirli", "fsd"); lv(.5, .7, m + 1.3, m + 1.5, z + h - .28, z + h - .24, "SariAcik", "fa")
                s < 0 and lata_perde(y0 + .06, y0 + .95, z, z + h - .22, 1.12, "AhsapAcik", .18, ray=False)
        lv(0, 1.35, -e + .1, e - .1, H - .2, H + .06, "Beyaz", "fsdua", "fsda"); lv(1.35, 1.43, -e + .06, e - .06, H - .24, H + .12, "GriAcik", "fsdua")
        lv(0, 1.1, -1.1, 1.1, 2 * g, H + 3, "Beyaz", "fbsdu", "fbsdu"); [pencere(1.1, 0, 2 * g + .7 + k * h, .7, 2.0, "koyu", 0, None) for k in range(n - 1)]   # ortadaki beyaz kule
        [lv(1.1, 1.3, *sorted((s * .52, s * .66)), 2 * g + .2, H + 2.6, "GriAcik", "fsdua", "f") for s in (-1, 1)]; [lv(1.1, 1.14, -.5, .5, 2 * g + 2.75 + k * h, 2 * g + 3.75 + k * h, "Bordo", "fua", "f") for k in range(n - 2)]; tac(0, H + 1.2, 1.25, x=1.14)
        for X, y0, y1, a, b in ((-3.0, e - .13, e + .37, -5.5, -.5), (.9, e - .075, e + .275, .2, 1.6)):   # bordo yan kanatlar, kat derzleri
            z1 = H + 1.6 if X < 0 else H + 1; lv(a, b, y0, y1, 2 * g, z1, "Bordo", "fbsdua", "fbsdu"); [lv(a - .02, b + .02, y1, y1 + .015, 2 * g + h * k, 2 * g + h * k + .05, "KahveKoyu", "d") or lv(b, b + .015, y0, y1, 2 * g + h * k, 2 * g + h * k + .05, "KahveKoyu", "f") for k in range(1, n)]
        lv(b + .001, b + .02, e + .06, e + .14, 2 * g + .5, H + .5, "SariAcik", "f")
        lv(-8.5, -3.5, -3, 3, H + .6, H + 3.2, "Antrasit", "fbsdu", "fbsdu"); [lv(-3.5, -3.44, -2.7, 2.7, H + 1.0 + .22 * i, H + 1.1 + .22 * i, "GriKoyu", "fua") for i in range(8)]; lv(-8.7, -3.3, -3.2, 3.2, H + 3.2, H + 3.3, "GriKoyu", "fbsdua")
        cati_unite(-10.2, -5.2, H, 2.6, 1.3); cati_unite(-10.2, 4.8, H, 2.6, 1.3); silindir(-6, 4.7, H + .3, H + 2.3, .85, "BeyazKirli", n=12, uzak=False); [canak(-3.2, y, H + 2.0, .55, -40) for y in (-5.2, -6.6)]; lv(-6.05, -5.95, -.05, .05, H + 3.3, H + 7.2, "Metal", "fbsd", "fs"); [lv(-6.02, -5.98, -.7 + .12 * i, .7 - .12 * i, H + 5.0 + .4 * i, H + 5.04 + .4 * i, "Metal", "fbu") for i in range(4)]
        korkuluk([(-11.6, -8.0), (-.4, -8.0), (-.4, 8.0), (-11.6, 8.0)], H + 1.3, .55, "GriAcik", 2.8, 1)
        # yan ve arka: pencereler düşey kasalı şeritlerde, arada kat silmeleri, arkada merdiven kulesi
        for i in (1, 2, 3):
            with duvarda(kule, i) as W:
                q = [t for t in delikler(kule, i) if i != 1 or t[1] > -.6]; ys = sorted({round(t[1], 2) for t in q}); [lv(0, .2, y + s * .62 - .06, y + s * .62 + .06, 2 * g + .1, H + .5, "GriAcik", "fsda", "fsd" if i != 2 else "f") for y in ys for s in (-1, 1)]
                for kt, y, z, w, b in q:
                    if kt < 2: continue
                    lv(0, .05, y - .56, y + .56, z + b + .02, z + h - .1, "GriKoyu", "f", "f" if i != 2 else ""); (kt * 7 + int(y * 3)) % 5 == 0 and klima2(.05, y, z - .55, 0)
        with duvarda(kule, 2) as W:
            lv(0, .62, -1.75, 1.75, 5.2, H + 2.4, "BeyazKirli", "fsdua", "fsdu"); [duz_pencere([(.63, -.35, 6 + h * k), (.63, .35, 6 + h * k), (.63, .35, 8 + h * k), (.63, -.35, 8 + h * k)], "koyu") for k in range(n)]; [lv(.62, .66, -1.75, 1.75, 5.2 + h * k, 5.28 + h * k, "Gri", "fua") for k in range(1, n + 1)]; lv(.62, .74, 1.0, 1.35, 5.6, H + 1.8, "Bordo", "fsdua", "f"); yan_zemin(W, 5.2, "GriOrta", (-5.2, 4.4), (-2.6, 2.4, 6.6), lamba=(-4.2, 5.4))
        for i in (1, 3):
            with duvarda(kule, i) as W: yan_zemin(W, 5.0, "BejTas", (-3.4,) if i == 3 else (3.2,), (.6,), lamba=(-1.8, 2.2))
        kusak(P, 2 * g + .02, 2 * g + .2, .14, "BejTas", atla=(0,)); [kusak(P, 2 * g + h * k - .05, 2 * g + h * k + .05, .06, "GriAcik", uzak=False, atla=(0,)) for k in (2, 4, 6)]; kusak(P, H + .52, H + .75, .22, "BeyazKirli", atla=(0,))
        # kaide: taş derzleri, korniş
        lv(1.5, 1.62, -e - .1, e + .1, 8.38, 8.62, "BeyazKirli", "fsdua", "f"); [lv(1.5, 1.51, -e, e, z, z + .025, "Kahve", "f") for z in (3.92, 7.3)]; [lv(1.5, 1.51, y - .012, y + .012, 3.95, 7.3, "Kahve", "f") for y in (-8.25, -5.1, -1.95, .2, 5.0, 8.35)]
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
    """Gloria Jean's: iki kat siyah yatay lata, beyaz el yazısı, siyah tenteler; üstünde koyu çerçeveli, ahşap çıtalı balkonlar. Solunda bakır rengi çelik çerçeveli Tek Yön."""
    hafif(); r = random.Random(11)
    with onde(11) as (P, L):
        kapi_ = cephe("balkon", ara=L / 2, en=2.2, boy=2.2, den=.1, say=2, denizlik=False, bos=.2); kan = cephe("balkon", ara=3.3, en=1.9, boy=2.2, den=.1, say=2, denizlik=False, bos=.2)
        kutle(P, 5, 3.05, zemin_h=3.9, duvar="Krem", cephe=YAN, zemin=None, kenar={0: [VIT(L / 2, 2, 3.9), cephe("camduvar", ara=L / 3, en=L / 3 - .2, boy=1.9, den=.5, say=3, denizlik=False), kapi_], 4: [None, kan]}, esya=False); k = K._S["kutle"][-1]; H = 3.9 + 4 * 3.05; cati_(11, P, H, "Krem", .7)
        for i in range(2, 5):   # koyu çerçevenin içinde ahşap latalı korkuluklar, solda düşey çıta
            z = 3.9 + (i - 1) * 3.05; bal(-L / 2 + .2, L / 2 - .2, z, 1.2, "lata", "AhsapAcik", "Antrasit", yan=""); lata_perde(-L / 2 + .24, -L / 2 + 1.5, z + .02, z + 2.86, 1.1, "Ahsap", .18, ray=False); lv(0, 1.1, -.04, .04, z, z + 2.86, "Bej", "fsd"); lv(.5, .7, 1.8, 2.0, z + 2.8, z + 2.86, "SariAcik", "fsda")
        balkon_esya(.2, L / 2, 3.9 + 2 * 3.05, 1.2, "masa", r); balkon_esya(.2, L / 2, 3.9 + 3 * 3.05, 1.2, "camasir", r); balkon_esya(-L / 2, 0, 3.9 + 3 * 3.05, 1.2, "klima", r)
        cerceve(-L / 2, L / 2, 6.98, H + .32, 1.32, "Antrasit", .18); lv(1.32, 1.36, -L / 2, L / 2, H + .02, H + .08, "Bakir", "fua")
        [lv(.1, .22, -L / 2, L / 2, z - .075, z + .075, "Siyah", "fua", "f") for z in [2.92 + .2 * i for i in range(8)] + [6.05 + .2 * i for i in range(5)]]; lv(.04, .12, -L / 2, L / 2, 2.85, 4.35, "Antrasit", "fa"); [lv(-.01, .25, *sorted((s * L / 2, s * (L / 2 - .24))), 0, 7.0, "Siyah", "fsd", "fsd") for s in (-1, 1)]
        [lamba_kolu(y, 4.42, .25) for y in (-1.6, .3, 2.2)]; [lv(.22, .3, y - .03, y + .03, 4.4, 6.0, "Siyah", "fsd") for y in (-L / 6, L / 6)]
        kutu((.25, .3, 3.72), (.1, 4.9, 1.0), "Siyah"); harf("Gloria Jean's", .31, .55, 3.82, .62, "Beyaz", yon=0, kalin=.05, font="segoescb.ttf"); yazi("COFFEES", .31, 1.4, 3.34, .16, "Beyaz", yon=0, kalin=.03, aralik=1.3)
        with yerel(.3, -2.35, 0, 3.62): kalin([(.05, .30 * math.cos(math.radians(a)), .30 * math.sin(math.radians(a))) for a in range(180, 361, 20)], (-.05, 0, 0), "Turuncu"); kutu((.03, 0, .03), (.06, .72, .06), "Turuncu", uzak=False); [cubuk((.04, .1 * i, .14), (.04, .1 * i + .06, .34), .018, "Beyaz") for i in (-1, 0, 1)]   # fincan
        markiz(0, L - .6, 2.92, 1.5, "Siyah", x=.2); ac_("GLORIA", [(1.0, 1.7, 2.3)], "Siyah")
        [kafe_masa(1.35 + 1.55 * (i % 2), -2.6 + 1.75 * (i // 2), .11, (0, 180) if i % 2 else (90, 270), "KahveKoyu", False) for i in range(4)]; silindir(2.9, 3.3, .1, .2, .25, "GriKoyu", n=10); silindir(2.9, 3.3, .2, 3.4, .025, "Metal", n=6); kalin([(2.9, 3.3, 1.0), (2.9, 3.85, 1.2), (2.9, 3.95, 2.6), (2.9, 3.6, 3.3), (2.9, 3.3, 3.4)], (.02, 0, 0), "Turuncu")   # yelken bayrak
        # Tek Yön
        y0, y1, X = -10.69, -4.09, 1.9; m = (y0 + y1) / 2; BK = "Bakir"; kis_bahcesi(-2.9, X, y0, y1, 3.12, 2.72, [(m + .3, 2.0, 2.5)], "Siyah", 1.1, (1.25,), yan=(True, False))
        [kutu((x, y, 1.55), (.16, .16, 3.1), BK) for x, y in ((X + .03, y0), (X + .03, m - .85), (X + .03, m + 1.45), (X + .03, y1), (-.4, y0), (-2.8, y0))]; kutu((X + .04, m, 2.86), (.18, y1 - y0 + .16, .16), BK); kutu(((X - 2.9) / 2, y0 - .02, 2.86), (X + 2.9, .16, .16), BK); kutu((X + .04, m, 3.06), (.2, y1 - y0 + .1, .1), "KahveKoyu")
        lata((X + .75, m + 1.55), (X + .75, y1), .11, .95, ("Ahsap", "Bakir", "Ahsap"), .16, .012, .04, uzak=True); kutu((X + .4, (m + 1.55 + y1) / 2, .5), (.68, y1 - m - 1.6, .84), "KahveKoyu", kati=True); [cali(X + .4, m + 1.9 + .42 * i, .9, .26, .55, "Yesil" if i % 2 else "ZeytinYesil") for i in range(4)]
        kutu((X + .1, m + .3, 3.86), (.16, 5.6, 1.35), "Antrasit"); harf("TEK YÖN", X + .18, m - .25, 3.95, .92, "Beyaz", yon=0, kalin=.12, font="georgiab.ttf"); kutu((X + .28, m - .2, 3.36), (.12, 4.4, .06), "Beyaz", uzak=False); kutu((X + .24, m + 2.35, 3.8), (.1, .5, .14), "Beyaz", uzak=False); kalin([(X + .24, m + 2.55, 3.62), (X + .24, m + 2.95, 3.8), (X + .24, m + 2.55, 3.98)], (.05, 0, 0), "Beyaz"); [cubuk((X, m + .3 + s * 2.6, 4.4), (X - 1.6, m + .3 + s * 2.6, 3.2), .04, BK) for s in (-1, 1)]
        cati_unite(-.6, y0 + 1.6, 3.14, 1.7, 1.0, 1.0); silindir(-1.4, y1 - 1.0, 3.14, 4.3, .2, "Metal", n=8, uzak=False); silindir(-1.4, y1 - 1.0, 4.4, 4.5, .3, "GriKoyu", n=8, uzak=False)
    with duvarda(k, 4) as W:   # geri çekilen kanat: Fransız balkonları, bordo tenteler
        for kt, y, z, w, b in delikler(k, 4):
            bal(y - 1.15, y + 1.15, z - .1, .75, "demir", metal="Antrasit"); markiz(y, 2.3, z + 2.42, .85, "Bakir", dus=.34, etek=.18, kol=False, uzak=kt < 4)
        lv(0, .1, -W / 2, -W / 2 + .5, 3.9, H + .6, "PanelKahve", "fsd", "f")
    yan_cephe(k, 1, ("panjur", "Kahve"), r, .15, uzak=False); yan_cephe(k, 3, ("panjur", "Kahve"), r, .2); yan_cephe(k, 2, ("pervaz", "BeyazKirli"), r, .4)
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "KahveKoyu", (-2.0, 7.5), (-5.0, 1.6), (4.0,), (9.6,), lamba=(-3.4,)); baca(5.6, 2.6, H + 1.3)
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "KahveKoyu", (-6.6,), (-3.6, 4.6), (.4, 2.2)); yan_giris(W / 2 - 1.7, "Kahve", "MİMOZA APT.")
    with duvarda(k, 2) as W: yan_zemin(W, 3.9, "KahveKoyu", (3.0,), (0, -3.2), (5.6,), lamba=(4.2,))
    with onde(11): [kusak(P, z - .09, z + .09, .06, "BejTas", uzak=False, atla=(0,)) for z in (3.9, 3.9 + 2 * 3.05)]; kusak(P, H + .3, H + .5, .2, "BeyazKirli", uzak=False, atla=(0,))


@bina("S13")
def s13():
    """Hardal apartman: beyaz kemerli çerçeve içinde çapraz demirli balkonlar, altta lokanta ve kepengi inik dükkân."""
    hafif(); r = random.Random(13)
    with onde(13):
        k, P, L, n, s, H = govde(13, 4, "Hardal", ara=3.7, zd="Hardal", dukkan=False)
        for i in range(1, 4):
            z = 3.9 + (i - 1) * 3.05
            for j in range(n): y = -L / 2 + s * (j + .5); bal(y - s / 2 + .3, y + s / 2 - .3, z, 1.25, "kafes", metal="Beyaz"); (i + j) % 3 == 0 and markiz(y, 2.5, z + 2.62, 1.1, "Beyaz", "Hardal", dus=.36, etek=.2, kol=False)
        balkon_esya(-L / 2 + .2, -.2, 3.9 + 3.05, 1.25, "masa", r); balkon_esya(.2, L / 2 - .2, 3.9 + 6.1, 1.25, "camasir", r); balkon_esya(.2, L / 2 - .3, 3.9, 1.25, "saksi", r)
        for y in (-L / 2, 0, L / 2):   # beyaz ayaklar ve üstte basamaklı alın
            a, b = (y - .02, y + .28) if y < 0 else (y - .28, y + .02) if y > 0 else (-.17, .17); lv(0, .32, a, b, 3.9, H + .92, "BeyazKirli", "fsda", "fsd"); lv(0, .4, a - .05, b + .05, H + .5, H + .92, "Beyaz", "fsda")
        onluk(L, H, .9, "Hardal", yuk=.35); onluk(L, H, 1.25, "Hardal", -L / 2 + 1.6, L / 2 - 1.6, .45, bant="BeyazKirli"); lv(0, .5, -L / 2 - .05, L / 2 + .05, H + .02, H + .16, "BeyazKirli", "fsdua", "f")
        lv(-5.05, -4.45, L / 2 + .02, L / 2 + .5, 1.5, 12.5, "Metal", "fbds", "fbd"); lv(-5.05, -4.45, L / 2, L / 2 + 1.0, 12.5, 12.95, "Metal", "fbdsua", "fbd"); [lv(-5.11, -4.39, L / 2, L / 2 + .56, z, z + .07, "GriKoyu", "fbdua") for z in (2.2, 4.7, 7.2, 9.7, 12.0)]   # dıştaki havalandırma borusu
        dukkan_kati(L, 3.9, [("LOKANTA", "Kahve", "SariAcik", "Kahve", 1, "Krem"), ("MANAV", "Kahve", "SariAcik", None)], "BeyazKirli", "GriKoyu", "BeyazKirli"); vitrin_dograma(-s / 2, s - .45, 2.72, "KahveKoyu", 1, afis=("Krem",)); inik_kepenk(s / 2, s - .45, .12, 2.72, "GriAcik")
        lv(.1, .5, .5, 1.1, .11, .35, "YesilAcik", "fbsdu"); [lv(.55, 1.05, a, a + .62, .11, .42, c, "fbsdu", "", "fbsdu") for a, c in ((.45, "Ahsap"), (1.2, "Ahsap"), (1.95, "Ahsap"))]; [lv(.58, 1.02, a + .03, a + .59, .42, .47, c, "fbsdu") for a, c in ((.45, "Turuncu"), (1.2, "Kirmizi"), (1.95, "YesilAcik"))]   # manavın kasaları
    yan_cephe(k, 1, ("panjur", "Beyaz"), r, .15, uzak=True); yan_cephe(k, 3, ("panjur", "Beyaz"), r, .2, uzak=True); arka_cephe(k, 2, 3.9, r, "Hardal", "Beyaz", .3)
    for i in (1, 3):
        with duvarda(k, i) as W: q = [y for kt, y, z, w, b in delikler(k, i) if kt == 0]; [pervaz(y, .0 + 1.0, 1.45, 1.35, "BeyazKirli", .1, .06) for y in q]; lv(0, .05, -W / 2, W / 2, .3, .85, "BejTas", "fsdu", "f"); i == 3 and yan_giris(W / 2 - 2.0 if len(q) and max(q) < W / 2 - 3.6 else W / 2 - 1.35, "KahveKoyu", "IHLAMUR APT.")
    with onde(13): kusak(P, 3.82, 4.0, .09, "BeyazKirli", atla=(0,)); kusak(P, H + .42, H + .6, .2, "BeyazKirli", uzak=False, atla=(0,))


@bina("S15")
def s15():
    """Kahverengi doğramalı krem apartman: dikey demirli balkonlar, tahta panjur, çatıda ahşap gölgelik. Yanında ocak başı lokantası."""
    hafif(); r = random.Random(15)
    with onde(15) as (P, L):
        k, P, L, n, s, H = govde(15, 4, "Krem", ara=3.53); y1 = -L / 2 + 2 * s - .4
        for i in range(1, 4):
            z = 3.9 + (i - 1) * 3.05; bal(-L / 2 + .4, y1, z, 1.25, "demir", metal="Kahve"); bal(L / 2 - s + .45, L / 2 - .45, z, 1.25, "demir", metal="Kahve")
            for kt, y, zz, w, b in delikler(k, 0):
                if kt == i: lv(0, .1, y - 1.32, y + 1.32, zz + 2.2, zz + 2.36, "Kahve", "fsdua", "f"); [lv(0, .05, *sorted((y + q * 1.17, y + q * 1.52)), zz + .02, zz + 2.2, "Kahve", "fsd", "f") for q in (-1, 1) if abs(y + q * 1.35) < L / 2 - .1]
            lv(0, .16, -L / 2, L / 2, z - .3, z - .18, "BejTas", "fua")
        balkon_esya(-L / 2 + .4, y1, 3.9 + 3.05, 1.25, "masa", r); saksili(1.02, 1.22, -L / 2 + .6, -L / 2 + 2.8, 3.95, .26, "Kiremit"); saksili(1.02, 1.22, L / 2 - 2.9, L / 2 - .7, 3.95 + 6.1, .26, "Kiremit"); balkon_esya(L / 2 - s, L / 2 - .4, 3.95 + 3.05, 1.25, "camasir", r); markiz(L / 2 - s / 2, 2.7, 3.9 + 5.7, 1.15, "Kahve", "Krem", dus=.38, etek=.2, kol=False); markiz(-L / 2 + s, 4.6, 3.9 + 8.75, 1.15, "Kahve", "Krem", dus=.38, etek=.2, kol=False)
        lv(0, .55, -L / 2 - .1, L / 2 + .1, H + .0, H + .18, "BejTas", "fsdua", "f"); [lv(.05, .42, y - .07, y + .07, H - .22, H, "Kahve", "fsda") for y in [-L / 2 + .3 + (L - .6) * i / 9 for i in range(10)]]; pergola(-3.6, -.5, -L / 2 + .6, 1.4, H, 2.5, "Kahve", 8)
        dukkan_kati(L, 3.9, [("WESTERN UNION", "Siyah", "Sari", None), ("CEP KOKOREÇ", "Kirmizi", "Beyaz", "Kirmizi", 1, "Beyaz"), ("NAR CAFE", "Beyaz", "Kirmizi", None)], "BejTas", "KahveKoyu", "GriKoyu")
        ek_dukkan(L / 2 + 5.2, 9.2, -9.5, 1.2, 3.7, "OKTAY USTA YEMEKLERİ", "GriKoyu", "Beyaz", "GriKoyu")
        # Oktay Usta: ahşap alın, lambalar, saksılar, çatıda ocak bacası ve havalandırma
        a, b = L / 2 + .6, L / 2 + 9.8; lv(1.2, 1.32, a - .05, b + .05, 4.1, 4.22, "AhsapAcik", "fsdua", "f"); lv(1.2, 1.3, a - .05, b + .05, 3.02, 3.12, "AhsapAcik", "fsdua", "f"); [lamba_kolu(a + 1.2 + 1.7 * i, 4.24, 1.22, der=.6) for i in range(5)]; [lv(1.2, 1.28, y - .07, y + .07, .1, 3.02, "AhsapAcik", "fsd") for y in (a + .07, b - .07)]
        [saksili(1.32, 1.72, y, y + 1.7, .11, .5, "KahveKoyu", "Yesil") for y in (a + .2, b - 1.9)]; baca(b - 1.6, 4.0, 7.4, "Metal", .28, -6.0); cati_unite(-4.6, a + 2.2, 3.72, 2.0, 1.1, 1.1); cati_unite(-7.6, a + 4.6, 3.72, 2.0, 1.1, 1.1, 90)
        with yerel(-4.15, b, 90): yan_zemin(10.6, 3.7, "GriOrta", (3.2,), (.6,), (), (-3.4,), "GriAcik")
        lv(-9.6, -9.5, a + .4, a + 1.5, 0, 2.2, "GriAcik", "b")
    yan_cephe(k, 1, ("panjur", "Kahve"), r, .15, uzak=True); yan_cephe(k, 3, ("panjur", "Kahve"), r, .2, uzak=True); arka_cephe(k, 2, 3.9, r, "Krem", "Kahve", .35)
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "BejTas", (-7.6,), (-4.4, 3.2), (-1.8, .4), (5.2,), lamba=(-6.2,)); yan_giris(W / 2 - 2.3, "Kahve", "ERGUVAN APT.")
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "BejTas", (8.6,), (), (6.0,))
    with onde(15): kusak(P, 3.8, 3.98, .1, "BejTas", atla=(0,)); kusak(P, H + .4, H + .58, .24, "BejTas", uzak=False, atla=(0,))


@bina("UZUN")
def uzun():
    """Beyaz petek kabuklu tabanın üstünde her katı biraz geri çekilen, döşemeleri bir sağa bir sola açılan kule."""
    hafif(); r = random.Random(19)
    with onde(19) as (P, L):
        g, h = 3.8, 3.2; e = L / 2; d = min(p[0] for p in P); B = g + 2 * h
        cam_ = cephe("camduvar", ara=L / 5, en=L / 5 - .1, boy=2.9, den=.15, say=5, denizlik=False, bos=.05); yn = cephe("camduvar", ara=2.6, en=2.45, boy=2.8, den=.15, denizlik=False, bos=.1); od = cephe("balkon", ara=L / 4, en=2.5, boy=2.4, den=.1, say=4, denizlik=False, perde=0)
        kutle(P, 3, h, zemin_h=g, duvar="GriKoyu", cephe=yn, kenar={0: cam_, 2: YAN}, parapet=0, cati=None, esya=False); taban_ = K._S["kutle"][-1]
        petek(-e - .6, e + .6, 0, B + .4, 1.0, 1.55, tohum=4)
        for s in (-1, 1):   # kafes yan duvarlara döner
            with yerel(d / 2, s * e, 90 * s): petek(d / 2 - .4, -d / 2 + (-1.0 if s > 0 else 0) + .4, 0, B + .4, .75, 1.55, tohum=6 + s)
        [lv(0, .22, -e, e, g + h * i - .22, g + h * i + .12, "Antrasit", "fua", "f") for i in (0, 1)]
        plaka(dik(d, -e - .7, 1.1, e + .7), B + .25, B + .6, "Beyaz"); katlar = []
        for k in range(7):   # her kat biraz geri çekilir, beyaz döşemeler bir sağa bir sola açılır
            z = B + .6 + k * h; g0 = -.35 * k; w = e - .22 * k; kutle(dik(d, -w, g0 - .9, w), 1, h, taban=z, duvar="GriAcik", cephe=YAN, kenar={1: od}, parapet=.02 if k < 6 else .9, cati="DuzCati", esya=k == 6); katlar.append(K._S["kutle"][-1])
            a, b = (1.5, .3) if k % 2 else (.3, 1.5); Q = [(g0 - .9, -w - .4), (g0 + a, -w - .4), (g0 + b, w + .4), (g0 - .9, w + .4)]; plaka(Q, z - .02, z + .3, "Beyaz"); Qd = genislet(Q, -.07); plaka(Qd, z - .08, z - .02, "GriOrta", uzak=False)
            # cam korkuluk: alt ray, levhalar, dikmeler, tutamak; yanları da döner
            p, q = (g0 + a - .1, -w - .3), (g0 + b - .1, w + .3); yz([(*p, z + .3), (*q, z + .3), (*q, z + 1.25), (*p, z + 1.25)], "GriMavi", uzak="yalniz")
            for u, v, m in ((p, q, 8), ((g0 - .85, -w - .3), p, 1), (q, (g0 - .85, w + .3), 1)):
                for i in range(m): s0, s1 = ara_nokta(u, v, (i + .03) / m), ara_nokta(u, v, (i + .97) / m); camlev([(*s0, z + .36), (*s1, z + .36), (*s1, z + 1.2), (*s0, z + 1.2)])
                K._cubuk(K._g(u), K._g(v), z + 1.24, .03, "Metal"); K._cubuk(K._g(u), K._g(v), z + .34, .035, "Metal"); [lv(c[0] - .025, c[0] + .025, c[1] - .025, c[1] + .025, z + .3, z + 1.24, "Metal", "fbsd") for c in [ara_nokta(u, v, i / m) for i in range(m + (m > 1))]]
            [lv(g0 - .9, g0 + (a + b) / 2 - .35, y - .05, y + .05, z + .3, z + h - .08, "Beyaz", "fsd") for y in (0,)]; [lv(g0 - .5, g0 - .3, y - .1, y + .1, z + h - .12, z + h - .08, "SariAcik", "fa") for y in (-w * .55, w * .55)]
            lv(g0 - .9, g0 - .72, -w, -w + .5, z + .3, z + h, "Antrasit", "fs", "fs"); lv(g0 - .9, g0 - .72, w - .5, w, z + .3, z + h, "Antrasit", "fd", "fd")
            r.random() < .7 and lata_perde(*((w * .5, w - .55) if k % 2 == 0 else (-w + .55, -w * .5)), z + .3, z + h - .1, g0 - .35, "AhsapAcik", .2, ray=False)
            if k in (1, 3, 4): t = g0 + .25; y = (-1 if k % 2 else 1) * w * .72; lv(t - .55, t + .1, y - .85, y + .85, z + .3, z + .62, "Gri", "fbsdu"); lv(t - .72, t - .55, y - .85, y + .85, z + .3, z + 1.0, "GriKoyu", "fbsdu"); cali(t - .3, y + 1.2, z + .3, .3, .9)
        T = B + .6 + 7 * h; g0 = -2.1; lv(d + 2, d + 6.5, -2.4, 2.4, T, T + 2.6, "GriKoyu", "fbsdu", "fbsdu"); lv(d + 1.8, d + 6.7, -2.6, 2.6, T + 2.6, T + 2.72, "Beyaz", "fbsdua", "f"); cati_unite(d + 9.2, 2.6, T, 2.4, 1.2); cati_unite(d + 9.2, -2.6, T, 2.4, 1.2); canak(d + 6.6, 1.6, T + 3.4, .5, -40); lv(d + 3.0, d + 3.1, -.05, .05, T + 2.7, T + 6.4, "Metal", "fbsd", "fs"); [lv(d + 3.02, d + 3.08, -.6 + .12 * i, .6 - .12 * i, T + 4.6 + .35 * i, T + 4.64 + .35 * i, "Metal", "fbu") for i in range(4)]
        kutu((3.4, -e + .6, 2.0), (.5, 3.0, 4.0), "GriAcik", kati=True); tac(-e + .6, 3.0, .7, x=3.65); yazi("CROWN SALAMIS", 3.65, -e + .6, 2.55, .26, "Altin", yon=0); yazi("SUITES", 3.65, -e + .6, 2.15, .24, "Altin", yon=0); yazi("UZUN GROUP", 1.05, 1.6, 4.35, .7, "Antrasit", yon=0, kalin=.12); kutu((.98, 1.6, 4.35), (.12, 6.0, 1.1), "Beyaz")
        lv(3.1, 3.7, -e - .95, -e + 2.15, 4.0, 4.08, "GriKoyu", "fbsdua"); lv(3.65, 3.66, -e - .7, -e + 1.9, .2, .5, "Altin", "f"); [lv(1.04, 1.1, 1.6 - 3.0, 1.6 + 3.0, z, z + .05, "Antrasit", "fua") for z in (3.8, 4.86)]
        levha("MONTRA DÖVİZ", e - 2.2, 3.6, 3.2, "Lacivert", "Beyaz", h=.6, x=1.0, kenar="GriAcik"); saksi(dik(2.4, 1, 3.6, e), .6, .18, "Beyaz")
        [lv(1.0, 1.9, *q, 2.92, 3.0, "Beyaz", "fsdua", "f") for q in ((-e + 2.6, e - 4.3),)]; [lv(1.4, 1.55, y, y + .15, 2.88, 2.92, "SariAcik", "fsda") for y in (-3.0, -1.6, -.2, 1.0)]
    for t in katlar:
        for i in (0, 2): yan_cephe(t, i, ("kasa", "Antrasit") if katlar.index(t) % 2 == 0 else ("pervaz", "Beyaz"), r, .22, bas=0)
        with duvarda(t, 3): [(pervaz(y, z, w, b, "Beyaz"), (katlar.index(t) + int(y)) % 3 == 0 and klima2(0, y, z - .55, 0)) for kt, y, z, w, b in delikler(t, 3)]
    with duvarda(taban_, 2) as W: [pervaz(y, z, w, b, "GriAcik") for kt, y, z, w, b in delikler(taban_, 2)]; yan_giris(W / 2 - 1.6, "GriAcik", ""); lv(0, .06, -W / 2, W / 2, .32, .9, "Antrasit", "fu"); baca(-W / 2 + .8, 2.8, B + .2)


@bina("S22")
def s22():
    """Beyaz modern blok: antrasit çerçeveler, camlı ve latalı korkuluklar, sağ kanatta dikey güneş kırıcı."""
    hafif(); r = random.Random(22)
    with onde(22) as (P, L):
        kutle(P, 4, 3.05, zemin_h=3.9, duvar="Beyaz", cephe=YAN, zemin=None, kenar={0: [VIT(L / 3, 3, 3.9), cephe("balkon", ara=L / 3, en=2.2, boy=2.2, den=.1, say=3, denizlik=False, bos=.2)]}, esya=False); k = K._S["kutle"][-1]; H = 3.9 + 9.15; cati_(22, P, H, "Beyaz", .7); w = L / 3
        for i in range(1, 4):
            z = 3.9 + (i - 1) * 3.05; a, b = (-L / 2 + .15, w / 2 - .1), (w / 2 + .1, L / 2 - .15)
            for j, (y0, y1) in enumerate((a, b)): bal(y0, y1, z, 1.3, "cam" if (i + j) % 2 else "lata", "AhsapAcik", "Antrasit", yan="")
            j = i % 2; y0, y1 = (a, b)[1 - j]; lata_perde(y0 + .05, y0 + 1.25, z, z + 2.85, 1.2, "AhsapAcik", .18); lv(0, 1.2, -w / 2 - .04, -w / 2 + .04, z, z + 2.87, "BeyazKirli", "fsd"); [lv(.55, .72, y - .08, y + .08, z + 2.82, z + 2.87, "SariAcik", "fsda") for y in (-w, 0, w)]
        cerceve(-L / 2, w / 2, 3.68, H + .3, 1.42, "Antrasit", .17, uzak=1); cerceve(w / 2, L / 2, 3.68, H + .75, 1.55, "Beyaz", .2, uzak=1); lv(1.55, 1.57, w / 2 + .3, L / 2 - .3, H + .62, H + .66, "Antrasit", "f")
        balkon_esya(-L / 2 + .2, -w / 2, 3.9 + 3.05, 1.3, "masa", r); balkon_esya(w / 2, L / 2, 3.9, 1.3, "saksi", r); balkon_esya(-w / 2, w / 2, 3.9 + 6.1, 1.3, "klima", r); saksili(.95, 1.17, w / 2 + .5, L / 2 - .6, 3.95 + 6.1, .28, "GriKoyu")
        dukkan_kati(L, 3.9, [("GÜNEŞ KIRTASİYE", "Sari", "Siyah", None), ("D&P PARFÜM", "Siyah", "Altin", "Kiremit")], "GriAcik", "Antrasit", "Antrasit", 3)
    with duvarda(k, 2) as W: [lv(0, .3, -W / 2 + .12 + .3 * i, -W / 2 + .2 + .3 * i, 3.9, H + .5, "AhsapAcik" if i % 3 else "Ahsap", "fsd", "" if i % 2 else "f") for i in range(9) if abs(-W / 2 + .16 + .3 * i) > .85]; yan_giris(0, "Antrasit", "YASEMİN APT.")
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "GriOrta", (3.6,), (-1.0,), (1.2, 6.2), (-4.4,)); lv(0, .05, W / 2 - .5, W / 2 - .1, 3.9, H + .5, "Antrasit", "fsd", "f")
    with duvarda(k, 5) as W: yan_zemin(W, 3.9, "GriOrta", (-8.6,), (-5.4, 2.0), (-2.6, -.4, 6.0), lamba=(-7.2, 9.6)); baca(-W / 2 + 1.0, 2.6, H + 1.5)
    with duvarda(k, 4) as W: yan_zemin(W, 3.9, "GriOrta", (-4.0, 5.4), (-1.6,), (1.2,), (3.4,), lamba=(-2.8,)); ys = [q for q in delikler(k, 4)]
    yan_cephe(k, 1, ("kasa", "Antrasit"), r, 0); yan_cephe(k, 3, ("kasa", "Antrasit"), r, .2); yan_cephe(k, 5, ("kasa", "Antrasit"), r, .25)
    with duvarda(k, 4) as W:
        for kt, y, z, w_, b in ys: camli(y - 1.5, y + 1.5, z - 1.0, .95, renk="Beyaz", alt="GriAcik") if (kt + int(y * 2)) % 2 and kt else kt and (kepenk(y, z, w_, b, (.3, .6, 0)[kt % 3], "GriAcik"), klima2(0, y + .3, z - .55, 0))
    with onde(22): kusak(P, H + .5, H + .62, .12, "Antrasit", uzak=False, atla=(0,)); [kusak(P, z - .1, z + .1, .06, "GriAcik", uzak=False, atla=(0,)) for z in (3.9, 6.95, 10.0)]


@bina("BARCODE")
def barcode():
    """Önü tamamen açık bar: çıtalı ahşap çatılı teras, açıklığın üstünde kara tahta menüler, siyah kafes, yüksek masalar. Üstü taşıyıcı yanakları balkon boyunca inen, kimi balkonu camla kapatılmış blok."""
    hafif(); r = random.Random(25)
    with onde(25):
        k, P, L, n, s, H = govde(25, 5, "BeyazKirli", ara=3.95)
        for i in range(1, 5):
            z = 3.9 + (i - 1) * 3.05
            for j, (y0, y1) in enumerate(((-L / 2 + .3, -.14), (.14, L / 2 - .3))):
                m = (y0 + y1) / 2; cam_ = (i, j) in ((2, 0), (3, 1), (4, 1), (1, 1)); a, b = (m, y1) if j else (y0, m)   # kapatılmış yarı
                if cam_: camli(a, b, z, 1.25, alt="Beyaz", renk="Beyaz", tip="serit"); y0, y1 = (y0, m) if j else (m, y1)
                bal(y0, y1, z, 1.25, "dolu", "Beyaz", "GriKoyu", yan="", panel="MaviGri" if (i + j) % 2 else "GriAcik"); cam_ or lv(0, 1.15, m - .05, m + .05, z, z + 2.87, "BeyazKirli", "fsd")
                not cam_ and (i + j) % 2 and markiz((a + b) / 2, abs(b - a) - .5, z + 2.68, 1.2, "MaviOkul", "Beyaz", dus=.36, etek=.2, kol=False, uzak=False)
            [lv(.5, .68, y - .09, y + .09, z + 2.82, z + 2.87, "SariAcik", "fsda") for y in (-6, -2, 2, 6)]
        balkon_esya(0, L / 4, 3.9 + 3.05, 1.25, "camasir", r); balkon_esya(-L / 4, 0, 3.9 + 3.05, 1.25, "masa", r); balkon_esya(-L / 2 + .3, -L / 4, 3.9 + 6.1, 1.25, "saksi", r); balkon_esya(-L / 2 + .3, -L / 4, 3.9 + 9.15, 1.25, "klima", r)
        for y in (-L / 2, 0, L / 2): a, b = (y, y + .3) if y < 0 else (y - .3, y) if y > 0 else (-.14, .14); lv(0, 1.36, a, b, 3.72, H + .3, "GriAcik", "fsda", "fsd"); lv(1.36, 1.39, a + .08, b - .08, 3.9, H + .1, "Hardal", "f", "f")
        lv(0, 1.55, -L / 2 - .1, L / 2 + .1, H + .12, H + .34, "Beyaz", "fsdua", "fa"); lv(1.55, 1.6, -L / 2 - .1, L / 2 + .1, H + .1, H + .4, "GriKoyu", "fsdua"); [lv(.2, 1.35, y - .04, y + .04, H + .34, H + .85, "GriAcik", "fsdu") for y in (-6, -3, 0, 3, 6)]
        dukkan_kati(L, 3.9, [("YAPI KIRTASİYE", "Mavi", "Beyaz", None), ("", "Siyah", "Beyaz", None, 1.4)], "GriAcik", "GriKoyu", "Antrasit", 3, spot=4)
    yan_cephe(k, 1, ("panjur", "MaviGri"), r, .2, uzak=True); yan_cephe(k, 3, ("panjur", "MaviGri"), r, .2, uzak=True); arka_cephe(k, 2, 3.9, r, "Beyaz", "GriKoyu", .4)
    with onde(25): [kusak(P, 3.9 + 3.05 * i - .11, 3.9 + 3.05 * i + .11, .07, "Krem", uzak=False, atla=(0,)) for i in range(4)]; kusak(P, H + .45, H + .6, .2, "GriAcik", uzak=False, atla=(0,))
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "GriOrta", (-1.5, 5.0), (-5.4, 1.6), (2.8,), (7.4,), lamba=(-3.2,)); baca(7.9, 2.6, H + 1.4)
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "GriOrta", (-6.4,), (-3.6,), (-.8, 1.4, 3.6), (-8.4,), lamba=(-5.0,)); yan_giris(W / 2 - 2.1, "MaviOkul", "BEGONYA APT.")
    with duvarda(k, 2) as W: yan_zemin(W, 3.9, "GriOrta", (0,), (), (), (6.2,))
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
    """Solda Ehl-i Keyf (öne çıkan siyah ahşap cephe), ortada eNtantuni, sağda Nook. Üstte iki ayrı apartman: krem olanın panjurları kiremit, beyaz olanın balkonları koyu çerçeveli."""
    hafif(); r = random.Random(28); kutleler = []
    with onde(28) as (P, L):
        d = min(p[0] for p in P); q = [ICLER[k] for k in ("EHLIKEYF", "ENTANTUNI", "NOOK")]; m = q[0]["y"] + q[0]["w"] / 2 + .18
        for y0, y1, kat, c in ((-L / 2, m, 5, "Krem"), (m, L / 2, 4, "Beyaz")):
            w = y1 - y0; n = 3 if w > 9 else 2; s = w / n; H = 3.9 + (kat - 1) * 3.05; kutle(dik(d, y0, 0, y1), kat, 3.05, zemin_h=3.9, duvar=c, cephe=YAN, zemin=None, kenar={1: [VIT(w / n, n, 3.9), cephe("balkon", ara=w / n, en=2.3, boy=2.2, den=.1, say=n, denizlik=False, bos=.2)]}, esya=False); kutleler.append(K._S["kutle"][-1])
            for k in range(1, kat):
                z = 3.9 + (k - 1) * 3.05
                for i in range(n):
                    y = y0 + s * (i + .5); a, b = y - s / 2 + .35, y + s / 2 - .35
                    if kat == 5:   # krem apartman: kiremit panjur, çapraz demir, çiçeklik
                        bal(a, b, z, 1.2, "kafes", metal="Antrasit", dos="BejTas"); lv(0, .12, y - 1.3, y + 1.3, z + 2.3, z + 2.46, "BejTas", "fsdua"); [lv(0, .055, *sorted((y + t * 1.17, y + t * 1.56)), z + .1, z + 2.3, "Kiremit", "fsd", "f") or lv(.055, .062, *sorted((y + t * 1.22, y + t * 1.51)), z + 1.15, z + 1.2, "Kahve", "f") for t in (-1, 1)]
                        (i + k) % 2 and saksili(1.0, 1.18, a + .5, b - .5, z + .05, .26, "Kiremit")
                    elif (i + k) % 4 == 1: camli(a, b, z, 1.2, alt="Beyaz", renk="Antrasit", tip="uclu")
                    else: bal(a, b, z, 1.2, "yatay", metal="Antrasit", yan="sd"); (i * 2 + k) % 3 == 0 and lata_perde(a + .05, a + 1.0, z, z + 2.85, 1.05, "AhsapAcik", .17)
                    lv(.5, .68, y - .09, y + .09, z + 2.82, z + 2.87, "SariAcik", "fsda")
            if kat == 5: lv(0, .75, y0 - .12, y1, H + .1, H + .26, "BejTas", "fsdua", "f"); [lv(.05, .62, y0 + .3 + (w - .6) * i / 7 - .07, y0 + .3 + (w - .6) * i / 7 + .07, H - .14, H + .1, "Kiremit", "fsda") for i in range(8)]; [lv(0, .14, a, b, 4.2, H + .1, "BejTas", "fsd", "f") for a, b in ((y0, y0 + .3), (y1 - .3, y1))]; pergola(-4.2, -.6, y0 + .8, y1 - .8, H, 2.4, "Ahsap", 8)
            else: [cerceve(y0 + s * i + .06, y0 + s * (i + 1) - .06, 3.7, H + (.35 if i % 2 else .75), 1.34, "Antrasit" if i % 2 else "GriAcik", .14, uzak=i % 2 == 0) for i in range(n)]; cati_unite(-3, y1 - 2.6, H, 2.2, 1.1); cati_unite(-3, y0 + 2.6, H, 2.2, 1.1)
            yer = dik(d, y0, 0, y1); kusak(yer, H + .42, H + .58, .16, "BejTas" if kat == 5 else "GriAcik", uzak=False, atla=(1,)); kusak(yer, 3.8, 3.98, .07, "BejTas" if kat == 5 else "GriAcik", uzak=False, atla=(1,))
            with yerel((d - 6) / 2, (y0 + y1) / 2): lv(-1.7, 1.7, -1.4, 1.4, H, H + 2.6, c, "fbsdu", "fbsdu"); lv(-1.9, 1.9, -1.6, 1.6, H + 2.6, H + 2.72, "BeyazKirli", "fbsdua"); pencere(1.7, 0, H + .06, .9, 2.0, "kapi", 0); silindir(-3.4, .6, H + .5, H + 1.9, .6, "BeyazKirli", n=12, uzak=False); lv(-4, -2.8, 0, 1.2, H + .36, H + .5, "GriKoyu", "fbsd"); canak(1.6, 1.1, H + 3.2, .42, -40)
        balkon_esya(m + .3, m + s, 3.9 + 3.05, 1.2, "masa", r); balkon_esya(-L / 2 + .3, -L / 2 + 4, 3.9 + 6.1, 1.2, "camasir", r); balkon_esya(L / 2 - s, L / 2 - .4, 3.9 + 6.1, 1.2, "camasir", r); balkon_esya(-L / 2 + .3, -L / 2 + 4, 3.9, 1.2, "klima", r)
    a, b = kutleler; yan_cephe(a, 0, ("panjur", "Kiremit"), r, .15, uzak=True); yan_cephe(b, 2, ("kasa", "Antrasit"), r, .2); yan_cephe(a, 2, ("panjur", "Kiremit"), r, .1)
    for t, e in ((a, "Krem"), (b, "Beyaz")):   # arka: küçük kepenkli pencereler, klimalar, borular
        with duvarda(t, 3) as W:
            for kt, y, z, w_, b_ in delikler(t, 3): kt and (kepenk(y, z, w_, b_, r.choice((0, .3, .6, 1)), "BeyazKirli"), r.random() < .55 and klima2(0, y + .3, z - .55, 0, .8))
            yan_zemin(W, 3.9, "KahveKoyu" if e == "Krem" else "GriOrta", (-1.4,), (1.4,), (), (2.8,)); [lv(0, .1, y, y + .1, .4, t["z1"] + .3, "GriAcik", "fsd") for y in (-W / 2 + .5, .3)]
    with duvarda(a, 0) as W: yan_zemin(W, 3.9, "KahveKoyu", (-7.4, 1.8), (-4.8, 4.2), (-2.2, -.2), (6.2,), lamba=(-6.0, 3.0)); baca(-W / 2 + 1.2, 2.6, a["z1"] + 1.5)
    with duvarda(b, 2) as W: yan_zemin(W, 3.9, "GriOrta", (6.6,), (3.4, -1.4), (.6,), lamba=(5.4,)); yan_giris(-W / 2 + 2.4, "Antrasit", "ORKİDE APT.")
    with onde(28) as (P, L):
        d = min(p[0] for p in P); q = [ICLER[k] for k in ("EHLIKEYF", "ENTANTUNI", "NOOK")]; m = q[0]["y"] + q[0]["w"] / 2 + .18
        t = q[1]; [lamba_kolu(t["y"] + s * 1.3, 3.86, .1) for s in (-1, 1)]; t = q[2]; [lamba_kolu(t["y"] + s, 3.98, .14) for s in (-1.8, 0, 1.8)]; [lv(0, .2, y - .15, y + .15, .5, 3.9, "BeyazKirli", "fsd") or lv(0, .25, y - .17, y + .17, 0, .5, "GriKoyu", "fsdu") for y in (q[1]["y"] + q[1]["w"] / 2 + .18,)]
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
    _qbar_sus(Q)


def _qbar_sus(Q):
    """Q Bar'ın üstü: bordo panjurlar, lento başlıkları, dişli korniş, köşedeki yuvarlak kule."""
    hafif(); rr = random.Random(31); k = K._S["kutle"][-1]; T = k["z1"]; k["esya"] = False
    with onde(31) as (P, L):
        d, xg, yy, r = min(p[0] for p in P), -2.2, 5.05, 2.7; kusak(Q, T - .12, T + .12, .42, "Hardal", uzak=True); kusak(Q, T + .72, T + .95, .22, "BeyazKirli", uzak=False)
        for i in range(12): y = -7.0 + 8.6 * i / 11; lv(xg, xg + .32, y - .06, y + .06, T - .34, T - .12, "BeyazKirli", "fsda")
        for i in range(15): x = d + .3 + 12.6 * i / 14; lv(x - .06, x + .06, yy, yy + .32, T - .34, T - .12, "BeyazKirli", "fbda")
        with yerel(xg - 1.75, yy - 1.75):   # köşedeki yuvarlak kule
            silindir(0, 0, T, T + 2.5, 1.62, "Krem", n=12, ust=False); silindir(0, 0, T + 2.5, T + 2.72, 1.95, "Hardal", n=16, uzak=False); silindir(0, 0, T + 2.72, T + 4.5, 1.82, "Bordo", n=12, r2=.12); silindir(0, 0, T + 4.45, T + 5.3, .04, "Altin", n=6, uzak=False); silindir(0, 0, T + 4.55, T + 4.75, .16, "Altin", n=8, uzak=False)
            for a in range(-22, 338, 45):
                with yerel(0, 0, a): duz_pencere([(1.56, -.36, T + .85), (1.56, .36, T + .85), (1.56, .36, T + 2.15), (1.56, -.36, T + 2.15)], "dar", False); lv(1.5, 1.66, -.46, .46, T + 2.15, T + 2.28, "BeyazKirli", "fsda"); lv(1.5, 1.7, -.46, .46, T + .74, T + .85, "BeyazKirli", "fsdu")
        cati_unite(-9, -3.5, T, 2.4, 1.2); cati_unite(-12.5, -3.5, T, 2.4, 1.2); lv(-13, -9.6, .8, 3.6, T, T + 2.5, "Krem", "fbsdu", "fbsdu"); lv(-13.2, -9.4, .6, 3.8, T + 2.5, T + 2.62, "BeyazKirli", "fbsdua"); [silindir(-15.8, y, T + .4, T + 1.9, .6, "BeyazKirli", n=12, uzak=False) for y in (-5, -3.2)]
        for y in (-7.0, yy - r - .15): lv(xg, xg + .07, y - .14, y + .14, 5.95, T - .1, "BeyazKirli", "fsd", "f")
    for i in range(len(k["P"])):
        with duvarda(k, i) as W:
            for kt, y, z, w, b in delikler(k, i):
                if i == 0 or (W > 5 and b > 2 and i < 9): lv(0, .16, y - w / 2 - .16, y + w / 2 + .16, z + b + .02, z + b + .16, "BeyazKirli", "fsda"); lv(0, .22, y - w / 2 - .22, y + w / 2 + .22, z + b + .16, z + b + .22, "Hardal", "fsdua")
                elif b < 2: panjur(y, z, w, b, "Bordo"); lv(0, .12, y - w / 2 - .12, y + w / 2 + .12, z + b, z + b + .1, "BeyazKirli", "fsda"); lv(0, .03, y - w, y + w, z, z + b, "Bordo", "", "f"); rr.random() < .25 and klima2(0, y + .3, z - .55, 0)
    alt = [t for t in K._S["kutle"] if t["z0"] < .5 and t["duvar"] == "Krem"]
    for t, i, a in ((alt[0], 0, dict(kapi=(-5.2, 3.8), vent=(-2.0,), kucuk=(.8,), lamba=(-3.9,))), (alt[0], 3, dict(vent=(-1.2,), sayac=(1.4,))), (alt[1], 3, dict(kapi=(-2.4,), vent=(.6,), lamba=(-1.2,))), (alt[-1], 3, dict(kucuk=(0,)))):
        with duvarda(t, i) as W: yan_zemin(W, 3.3 if t is alt[-1] else 4.4, "KahveKoyu", renk="BejTas", **a)
    with duvarda(alt[0], 0) as W: baca(-W / 2 + .8, 2.6, T + 1.3)


# ================================================================ güney: çember - Okka
@bina("S33")
def s33():
    """Pembe apartman: yuvarlak hatlı beyaz yatay bantlar, ortada çatıyı aşan düşey kanatlar, beyaz panjurlar."""
    hafif(); r = random.Random(33)
    with onde(33):
        k, P, L, n, s, H = govde(33, 5, "Pembe", ara=3.8)
        for i in range(1, 5):
            z = 3.9 + (i - 1) * 3.05
            for j, (y0, y1) in enumerate(((-L / 2 + .3, -.55), (.55, L / 2 - .3))):
                m = (y0 + y1) / 2; bal(y0, y1, z, 1.25, "dolu", "Beyaz", "GriAcik"); [lv(1.25, 1.275, y0, y1, z + t, z + t + .07, "Bordo", "fu", "f" if t == .5 else "") for t in (.26, .5)]
                lv(0, 1.12, m - .05, m + .05, z, z + 2.87, "Pembe", "fsd"); [lv(.5, .68, y - .09, y + .09, z + 2.82, z + 2.87, "SariAcik", "fsda") for y in (m - 1.7, m + 1.7)]
                (i + j) % 3 == 0 and markiz(m + (1.75 if j else -1.75), 3.0, z + 2.66, 1.15, "Bordo", "Beyaz", dus=.36, etek=.2, kol=False)
        [balkon_esya(*q, 3.9 + 3.05 * t, 1.25, c, r) for q, t, c in (((-L / 2 + .3, -L / 4), 1, "camasir"), ((.6, L / 4), 0, "masa"), ((L / 4, L / 2 - .3), 2, "camasir"), ((-L / 4, -.6), 3, "klima"), ((L / 4, L / 2 - .3), 1, "saksi"), ((-L / 4, -.6), 2, "dolap"))]
        [lv(0, 1.5 - .22 * abs(j), .3 * j - .07, .3 * j + .07, 3.72, H + 2.3 - .35 * abs(j), "Beyaz", "fbsdua", "fsd" if j == 0 else "f") for j in (-1, 0, 1)]; [lv(0, .3, *sorted((t * L / 2, t * (L / 2 - .3))), 3.9, H, "Beyaz", "fsd", "f") for t in (-1, 1)]
        lv(0, 1.42, -L / 2 - .08, L / 2 + .08, H + .1, H + .3, "Beyaz", "fsdua", "fa"); onluk(L, H, .9, "Pembe", -2.6, 2.6, .55, bant="Beyaz"); onluk(L, H, .9, "Pembe", -4.6, 4.6, .25)
        dukkan_kati(L, 3.9, [("M-INK TATTOO", "Siyah", "Beyaz", None), ("TATİS DÖVİZ", "Mavi", "Beyaz", None), ("ERTÜR MOBILE", "Beyaz", "Kirmizi", "Kirmizi", 1, "Beyaz")], "BeyazKirli", "Bordo", "GriAcik")
    yan_cephe(k, 1, ("panjur", "Beyaz"), r, .15, uzak=True); yan_cephe(k, 3, ("panjur", "Beyaz"), r, .2, uzak=True); arka_cephe(k, 2, 3.9, r, "Beyaz", "GriAcik", .3)
    with onde(33): [kusak(P, 3.9 + 3.05 * i - .1, 3.9 + 3.05 * i + .1, .06, "Beyaz", uzak=False, atla=(0,)) for i in range(4)]; kusak(P, H + .45, H + .62, .2, "Beyaz", uzak=False, atla=(0,))
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "BejTas", (-1.8, 6.8), (-5.6, 2.0), (4.4,), lamba=(-3.4,)); yan_giris(-W / 2 + 2.2, "Bordo", "MENEKŞE APT.")
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "BejTas", (-7.0,), (-4.2, 5.6), (-1.6, .4, 2.4), (8.4,), lamba=(-5.6,)); baca(-W / 2 + 1.0, 2.6, H + 1.4)
    with duvarda(k, 2) as W: yan_zemin(W, 3.9, "BejTas", (0,), (), (), (-6.4,))


@bina("TOGO")
def togo():
    """To Go Coffee Time: siyah pergola, korkuluktaki dev sarı fincan, altında telefoncu ve kahveci; yanında Mysos Döner. Üstte her dairenin balkonu ayrı renkte metal kasada."""
    hafif(); r = random.Random(36)
    with onde(36):
        k, P, L, n, s, H = govde(36, 3, "BeyazKirli", ara=3.9)
        for i in range(1, 3):
            z = 3.9 + (i - 1) * 3.05
            for j in range(n): y = -L / 2 + s * (j + .5); a, b = y - s / 2 + .32, y + s / 2 - .32; c = ("Antrasit", "Beyaz", "Antrasit", "Turuncu")[j] if i == 1 else ("Beyaz", "Antrasit", "Turuncu", "Antrasit")[j]; bal(a, b, z, 1.25, "yatay" if (i + j) % 2 else "lata", "AhsapAcik", "Antrasit", yan=""); cerceve(a - .14, b + .14, z - .2, z + 2.78, 1.36, c, .12, alt=False); lv(.5, .68, y - .09, y + .09, z + 2.6, z + 2.66, "SariAcik", "fsda"); (i + j) % 2 or lata_perde(a, a + .8, z, z + 2.6, 1.12, "AhsapAcik", .17, ray=False)
        balkon_esya(-L / 2 + .4, -L / 2 + s - .4, 3.9 + 3.05, 1.25, "masa", r); balkon_esya(.4, s - .4, 3.9, 1.25, "camasir", r); balkon_esya(s + .4, 2 * s - .4, 3.9 + 3.05, 1.25, "saksi", r)
        lv(0, .12, -L / 2, L / 2, H + .55, H + .95, "GriKoyu", "fsda", "f"); pergola(-4.4, -.7, -L / 2 + .8, -.6, H, 2.5, "Ahsap", 9); cati_unite(-3.0, 4.6, H, 2.2, 1.1)
        dukkan_kati(L, 3.9, [("", "GriKoyu", "Beyaz", None, 1.1), ("MYSOS DÖNER", "Turuncu", "Beyaz", "Turuncu", 1, "Beyaz")], "GriAcik", "Antrasit", "Antrasit", 0, spot=0)
    yan_cephe(k, 1, ("kasa", "GriKoyu"), r, .2, uzak=True); yan_cephe(k, len(P) - 1, ("kasa", "GriKoyu"), r, .25, uzak=True)
    for i in range(2, len(P) - 1):
        with duvarda(k, i) as W: [(kepenk(y, z, w, b, r.choice((0, .3, .5, 1)), "GriAcik"), r.random() < .5 and klima2(0, y + .3, z - .55, 0)) for kt, y, z, w, b in delikler(k, i) if kt]; W > 5 and yan_zemin(W, 3.9, "GriOrta", (-1.2,), (1.4,), (), (), lamba=(0,)); arka_tesisat(k, i, r, 1.6, "GriAcik")
    with onde(36): kusak(P, 3.82, 3.98, .08, "GriAcik", uzak=False, atla=(0,)); kusak(P, H + .5, H + .64, .14, "GriKoyu", uzak=False, atla=(0,))
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "GriOrta", (-2.4, 6.4), (-5.6, 1.4), (3.6,), (.2,), lamba=(-3.8,)); baca(W / 2 - .8, 2.6, H + 1.4)
    with duvarda(k, len(P) - 1) as W: yan_zemin(W, 3.9, "GriOrta", (-5.4,), (-2.6,), (-.4, 1.6)); yan_giris(W / 2 - 2.1, "Turuncu", "KARANFİL APT.")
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
    """Tek katlı kırtasiye: yükseltilmiş mor alın, tente, yanda geri çekilen küçük terzi dükkânı, çatıda klima santrali."""
    hafif(); r = random.Random(39)
    with onde(39) as (P, L):
        kutle(P, 1, 4.2, duvar="BeyazKirli", cephe=YAN, kenar={0: VIT(L / 3, 3, 4.2), 6: cephe("vitrin", ara=3.2, en=2.7, boy=2.5, den=.12, say=2, denizlik=False, bos=.1)}, parapet=.6, esya=False); k = K._S["kutle"][-1]
        lv(-.3, .12, -L / 2 - .02, L / 2 + .02, 4.3, 5.35, "Mor", "fbsdu", "fs"); lv(-.35, .18, -L / 2 - .06, L / 2 + .06, 5.35, 5.45, "BeyazKirli", "fbsdua"); [lv(.12, .16, -L / 2 + .3 + (L - .6) * i / 15 - .03, -L / 2 + .3 + (L - .6) * i / 15 + .03, 4.5, 5.25, "LeylakGri", "fsd") for i in range(16)]
        levha("HARMONY KIRTASİYE", 0, L - .2, 3.9, "Mor", "Beyaz", h=1.0, kenar="GriAcik", lamba=4); markiz(0, L - .6, 3.35, 1.4, "Mor", "Beyaz"); [lv(0, .2, *sorted((t * L / 2, t * (L / 2 - .2))), 0, 3.4, "GriAcik", "fsd", "f") for t in (-1, 1)]; [lv(0, .26, *sorted((t * L / 2, t * (L / 2 - .24))), 0, .5, "GriKoyu", "fsdu") for t in (-1, 1)]
        cati_unite(-9, -.2, 4.22, 2.4, 1.2, 1.1); cati_unite(-14, .6, 4.22, 2.2, 1.1, 1.1, 90); lv(-6.4, -4.6, -1, 1, 4.2, 4.75, "GriAcik", "fbsd"); yz([(-6.4, -1, 4.75), (-4.6, -1, 4.75), (-4.6, 1, 4.75), (-6.4, 1, 4.75)], "BuzMavi"); silindir(-12, -9, 4.4, 5.7, .55, "BeyazKirli", n=12, uzak=False)
        kusak(P, 4.62, 4.8, .14, "Mor", atla=(0,)); kusak(P, 3.6, 3.72, .06, "GriAcik", uzak=False, atla=(0, 6))
    with duvarda(k, 6) as W:   # yandaki terzi
        levha("TERZİ", 0, W - 1.0, 3.35, "YesilKoyu", "SariAcik", h=.7, kenar="GriAcik"); markiz(0, W - .9, 2.92, 1.1, "YesilKoyu", "Krem", dus=.36, uzak=False); vitrin_dograma(-1.6, 2.7, 2.62, "YesilKoyu", 1, afis=("SariAcik",)); inik_kepenk(1.6, 2.7, .12, 2.62)
    for i, W_ in ((1, 1), (7, 0), (2, 0), (4, 0), (5, 1)):
        yan_cephe(k, i, ("pervaz", "GriAcik"), r, .35 if W_ else .1, bas=0)
        with duvarda(k, i) as W:
            q = [t[1] for t in delikler(k, i)]; lv(0, .05, -W / 2, W / 2, .3, .92, "GriOrta", "fu", "f"); [lv(0, .14, y - .16, y + .16, 0, 4.2, "GriAcik", "fsd") for y in ([-W / 2 + .16] + [(a + b) / 2 for a, b in zip(q, q[1:])] + [W / 2 - .16] if W > 8 else ())]
            for y in q: [lv(.09, .1, y - .62 + .25 * j, y - .6 + .25 * j, 1.0, 2.35, "GriKoyu", "f") for j in range(6)]


@bina("S42")
def s42():
    """Bitişik iki apartman: solda mavi panjurlu beyaz, sağda ahşap güneş kırıcılı altı katlı krem."""
    hafif(); r = random.Random(42); kutleler = []
    with onde(42) as (P, L):
        d = min(p[0] for p in P); m = -.4
        for y0, y1, kat, c in ((-L / 2, m, 4, "Beyaz"), (m, L / 2, 6, "Krem")):
            w = y1 - y0; n = 2; s = w / n; H = 3.9 + (kat - 1) * 3.05; kutle(dik(d, y0, 0, y1), kat, 3.05, zemin_h=3.9, duvar=c, cephe=YAN, zemin=None, kenar={1: [VIT(w / n, n, 3.9), cephe("balkon", ara=w / n, en=2.3, boy=2.2, den=.1, say=n, denizlik=False, bos=.2)]}, esya=False); kutleler.append(K._S["kutle"][-1])
            for k in range(1, kat):
                z = 3.9 + (k - 1) * 3.05
                for i in range(n):
                    y = y0 + s * (i + .5); a, b = y - s / 2 + .35, y + s / 2 - .35; lv(.5, .68, y - .09, y + .09, z + 2.82, z + 2.87, "SariAcik", "fsda")
                    if kat == 4: bal(a, b, z, 1.2, "demir", metal="MaviOkul"); lv(0, .12, y - 1.3, y + 1.3, z + 2.3, z + 2.44, "BeyazKirli", "fsda"); [(lv(0, .055, *sorted((y + t * 1.17, y + t * 1.6)), z + .1, z + 2.3, "MaviOkul", "fsd", "f"), [lv(.055, .062, *sorted((y + t * 1.22, y + t * 1.55)), z + q, z + q + .05, "Lacivert", "f") for q in (.5, 1.0, 1.5, 2.0)]) for t in (-1, 1)]; (i + k) % 2 and markiz(y, 3.1, z + 2.7, 1.1, "MaviOkul", "Beyaz", dus=.36, etek=.2, kol=False, uzak=False)
                    elif (i + k) % 4 == 2: camli(a, b, z, 1.2, alt="Krem", renk="Beyaz")
                    else: bal(a, b, z, 1.2, "dolu", "Krem", "KahveKoyu", panel="AhsapAcik"); (i + k) % 4 == 0 and lata_perde(b - 1.15, b - .1, z + .02, z + 2.86, 1.08, "AhsapAcik", .17, ray=False)
            if kat == 6: lv(0, .42, m + s - .22 - .13, m + s + .22 - .13, 3.9, H + 1.9, "Kahve", "fbsdua", "fsdu"); lv(.42, .44, m + s - .18, m + s - .08, 4.4, H + 1.5, "SariAcik", "f"); lv(0, 1.35, y0, y1 + .08, H + .1, H + .28, "BeyazKirli", "fsdua", "fa"); lv(0, .2, y1 - .3, y1 + .02, 3.9, H + .5, "Kahve", "fsd", "f")
            else: lv(0, 1.3, y0 - .08, y1, H + .1, H + .26, "Beyaz", "fsdua", "fa"); [lv(0, .16, a, b, 3.9, H, "BeyazKirli", "fsd", "") for a, b in ((y0, y0 + .28), (y1 - .28, y1))]; onluk(w, H, .7, "Beyaz", y0 + 2.2, y1 - 2.2, .5, bant="MaviOkul")
            yer = dik(d, y0, 0, y1); kusak(yer, H + .4, H + .56, .18, "BeyazKirli", uzak=False, atla=(1,)); [kusak(yer, 3.9 + 3.05 * q - .09, 3.9 + 3.05 * q + .09, .06, "BeyazKirli" if kat == 6 else "GriAcik", uzak=False, atla=(1,)) for q in range(0, kat - 1, 2)]
            with yerel((d - 5) / 2, (y0 + y1) / 2): lv(-1.7, 1.7, -1.4, 1.4, H, H + 2.6, c, "fbsdu", "fbsdu"); lv(-1.9, 1.9, -1.6, 1.6, H + 2.6, H + 2.72, "BeyazKirli", "fbsdua"); pencere(1.7, 0, H + .06, .9, 2.0, "kapi", 0); [silindir(3.6, t, H + .5, H + 1.9, .55, "BeyazKirli", n=12, uzak=False) or lv(3.1, 4.1, t - .5, t + .5, H + .36, H + .5, "GriKoyu", "fbsd") for t in (-1.6, 1.6)]; canak(1.6, 1.1, H + 3.2, .42, -40)
        [balkon_esya(*q, 3.9 + 3.05 * t, 1.2, c, r) for q, t, c in (((-L / 2 + .4, -L / 2 + 4), 0, "masa"), ((-4, -.8), 1, "camasir"), ((.2, 4.2), 1, "camasir"), ((5.2, 9), 2, "klima"), ((.2, 4.2), 3, "saksi"), ((5.2, 9), 0, "saksi"))]
        dukkan_kati(L, 3.9, [("İNFO FM KIRTASİYE", "Turuncu", "Beyaz", None), ("HAPPY BUY MARKET", "Yesil", "Beyaz", "Yesil", 1, "Beyaz")], "BeyazKirli", "GriKoyu", "Antrasit", 3)
    a, b = kutleler; yan_cephe(a, 0, ("panjur", "MaviOkul"), r, .15, uzak=True); yan_cephe(b, 2, ("kepenk", "BeyazKirli"), r, .25); yan_cephe(b, 0, ("kepenk", "BeyazKirli"), r, .1)
    with duvarda(b, 2) as W: yan_zemin(W, 3.9, "GriOrta", (-1.0, 7.0), (-4.4, 2.2), (4.6,), lamba=(-2.4,)); yan_giris(-W / 2 + 2.2, "Kahve", "PAPATYA APT."); [lv(0, .1, y - .28, y + .28, 3.9, b["z1"] + .4, "Kahve", "fsd", "f") for y in (0,) if not any(abs(y - t[1]) < 1.1 for t in delikler(b, 2))]
    with duvarda(a, 0) as W: yan_zemin(W, 3.9, "GriOrta", (-5.6,), (-3.0, 2.0), (-.8,), (4.4,), lamba=(-4.4,)); yan_giris(W / 2 - 2.0, "MaviOkul", "SARDUNYA APT."); baca(-W / 2 + .9, 2.6, a["z1"] + 1.4)
    for t in (a, b):
        with duvarda(t, 3) as W:
            for kt, y, z, w_, b_ in delikler(t, 3): kt and ((kt + int(y)) % 3 == 0 and camli(y - 1.45, y + 1.45, z - 1.0, .95, renk="Beyaz", alt=t["duvar"], tip="uclu") or (kepenk(y, z, w_, b_, r.choice((0, .3, .6, 1)), "BeyazKirli"), r.random() < .5 and klima2(0, y + .3, z - .55, 0, .8)))
            yan_zemin(W, 3.9, "GriOrta", (-1.8,), (1.4,), (), (3.2,)); lv(0, .1, .2, .3, .4, t["z1"] + .3, "GriAcik", "fsd")


@bina("TIARA")
def tiara():
    """Park Tiara: sekiz katlı uzun blok. İkişer katı saran beyaz çerçeveler, cam korkuluklar, aralarda yeşil düşey kanatlar, altında yeşil direkli saçak."""
    hafif(); r = random.Random(45)
    with onde(45):
        k, P, L, n, s, H = govde(45, 8, "Krem", zh=4.2, ara=3.83, zd="BejTas")
        for j in range(4):
            y = -L / 2 + s * (2 * j + 1); a, b = y - s + .4, y + s - .4
            for i in range(1, 8):
                z = 4.2 + (i - 1) * 3.05; bal(a, b, z, 1.25, "cam", metal="GriAcik" if j % 3 else "Antrasit", yan="", kalin_=.2); lv(0, 1.1, y - .04, y + .04, z, z + 2.85, "BeyazKirli", "fsd")
                if (i + 2 * j) % 4 == 0: lata_perde(a + .05, a + 1.15, z, z + 2.85, 1.02, "AhsapAcik", .2, ray=False)
                if (i * 3 + j) % 5 == 0: markiz(b - 1.7, 2.9, z + 2.68, 1.15, "Yesil", "Beyaz", dus=.36, etek=.2, kol=False, uzak=False)
                if (i + j) % 7 == 3: balkon_esya(a, y, z, 1.25, r.choice(("masa", "camasir", "saksi")), r)
                (i + j) % 6 == 1 and klima2(0, b - 1.75, z + 2.45, 0)
            for q in range((j % 2), 7, 2): cerceve(a - .16, b + .16, 4.2 + 3.05 * q - .22, min(4.2 + 3.05 * (q + (1 if q == 0 and j % 2 else 2)) - .22, H + .12), 1.42, "Beyaz", .17, alt=True, uzak=True)
            if j % 2: cerceve(a - .16, b + .16, 4.2 - .22, 4.2 + 3.05 - .22, 1.42, "Beyaz", .17, alt=True, uzak=True)
        [lv(0, 1.0, y - .11, y + .11, 4.0, H + (1.5 if y else 0), "Yesil", "fbsdu", "fsd") for y in (-L / 4, 0, L / 4)]; [lv(0, .5, *sorted((t * L / 2, t * (L / 2 - .22))), 4.0, H + .5, "Yesil", "fsdu", "f") for t in (-1, 1)]
        kusak(P, H + .42, H + .62, .2, "BeyazKirli", uzak=False, atla=(0,)); [kusak(P, 4.2 + 3.05 * i - .11, 4.2 + 3.05 * i + .11, .06, "Bej", uzak=i in (1, 4), atla=(0,)) for i in range(7)]
        pergola(-5.6, -1.2, -13.6, -8.6, H, 2.4, "Ahsap", 8); pergola(-5.6, -1.2, 8.6, 13.6, H, 2.4, "Ahsap", 8); [cati_unite(-8.5, y, H, 2.4, 1.2) for y in (-6, 6)]; [canak(-1.0, y, H + 1.5, .45, -40) for y in (-5.2, 5.4)]
        dukkan_kati(L, 4.2, [("EFGAR", "Kahve", "Altin", None), ("STOCKHOLM CAFE", "MaviKoyu", "Sari", None, 1.3), ("TURKCELL", "Sari", "Lacivert", None)], "BejTas", "GriKoyu", "Antrasit", 4, spot=10)
        # yeşil saçak: çelik kirişler, altında spotlar, direk başlıkları
        kutu((1.3, 0, 3.05), (2.6, L - .4, .16), "Yesil"); kutu((2.58, 0, 2.95), (.08, L - .4, .5), "Yesil"); kolonlar([(2.4, -L / 2 + .6 + (L - 1.2) * i / 6) for i in range(7)], 0, 2.98, .16, "Yesil"); lv(1.18, 1.4, -3.4, 3.4, H + .12, H + 1.36, "Beyaz", "fbsdu", "fbsd"); lv(1.14, 1.44, -3.45, 3.45, H + 1.36, H + 1.44, "Yesil", "fbsdua"); [lv(.1, 1.2, y - .04, y + .04, H + .85, H + .93, "GriKoyu", "sdu") for y in (-3, 0, 3)]; yazi("PARK TIARA", 1.4, 0, H + .72, .75, "Yesil", yon=0, kalin=.05)   # tabela çerçevelerin üstünde, caddeden okunur; carpisma_kutu((1.3, 0, 3.02), (2.6, L - .4, .24))
        for i in range(7): y = -L / 2 + .6 + (L - 1.2) * i / 6; lv(.1, 2.5, y - .05, y + .05, 2.83, 2.97, "YesilKoyu", "sda"); lv(2.26, 2.54, y - .14, y + .14, 2.72, 2.84, "YesilKoyu", "fbsda"); lv(2.28, 2.52, y - .12, y + .12, .11, .2, "YesilKoyu", "fbsdu")
        [lv(1.2, 1.38, -L / 2 + 1.7 + (L - 3.4) * i / 11 - .09, -L / 2 + 1.7 + (L - 3.4) * i / 11 + .09, 2.93, 2.97, "SariAcik", "fsda") for i in range(12)]
        for y in [-L / 2 + .6 + (L - 1.2) * (i + .5) / 6 for i in (0, 2, 5)]: saksili(2.2, 2.6, y - .85, y + .85, .11, .5, "KahveKoyu")
    for i, t in ((1, ("panjur", "Yesil")), (7, ("panjur", "Yesil")), (2, ("kepenk", "BeyazKirli")), (6, ("kepenk", "BeyazKirli")), (4, ("pervaz", "BeyazKirli")), (3, ("pervaz", "BeyazKirli")), (5, ("pervaz", "BeyazKirli"))): yan_cephe(k, i, t, r, .22, uzak=t[0] == "panjur")
    for i in (1, 7):
        with duvarda(k, i) as W: yan_zemin(W, 4.2, "GriOrta", (2.2 if i == 1 else -2.4,), (-1.2, 5.4), (.4,), (6.6,), lamba=(3.2,)); yan_giris(-W / 2 + 2.4 if i == 1 else W / 2 - 2.4, "Yesil", "PARK TIARA"); lv(0, .22, *((W / 2 - .7, W / 2 + .02) if i == 1 else (-W / 2 - .02, -W / 2 + .7)), 4.2, H + .5, "Yesil", "fsdu", "f")
    with duvarda(k, 4) as W: yan_zemin(W, 4.2, "GriOrta", (-6, 0, 6), (-3, 3), (), (8,), lamba=(-4.8, 1.4)); [baca(y, 2.8, H + 1.4) for y in (-W / 2 + .8, W / 2 - .8)]; [lv(0, .1, y, y + .1, .4, H, "GriAcik", "fsd") for y in (-4.4, 4.4)]
    for i in (2, 6):
        with duvarda(k, i) as W: yan_zemin(W, 4.2, "GriOrta", (), (0,), ())


@bina("S50")
def s50():
    """Mavi gri apartman: boydan boya beyaz balkonlar, üst yarısı cam; hardal tenteler, çatıda beton gölgelik."""
    hafif(); r = random.Random(50)
    with onde(50):
        k, P, L, n, s, H = govde(50, 4, "MaviGri", ara=3.7)
        for i in range(1, 4):
            z = 3.9 + (i - 1) * 3.05; X = 1.25; a, b = -L / 2 + .15, L / 2 - .15; bal(a, b, z, X, "dolu", "Beyaz", "Antrasit", panel=None); lv(X, X + .02, a, b, z + .12, z + .2, "MaviGri", "f"); lv(X, X + .02, a, b, z + .62, z + .7, "MaviGri", "f")
            [lv(0, 1.12, -L / 2 + s * q - .05, -L / 2 + s * q + .05, z, z + 2.87, "Beyaz" if q == 2 else "MaviGri", "fsd") for q in range(1, n)]; [lv(.5, .68, -L / 2 + s * (q + .5) - .09, -L / 2 + s * (q + .5) + .09, z + 2.82, z + 2.87, "SariAcik", "fsda") for q in range(n)]
            for q in range(n):
                y = -L / 2 + s * (q + .5); t = (q * 2 + i) % 4
                if t == 0: markiz(y, s - .5, z + 2.68, 1.2, "Hardal", "Beyaz", dus=.38, etek=.2, kol=False, uzak=i == 2)
                elif t == 2: lata_perde(y - s / 2 + .15, y - s / 2 + 1.35, z + .02, z + 2.86, 1.1, "AhsapAcik", .18, ray=False)
                elif t == 1: saksili(X - .42, X - .14, y - 1.2, y + 1.2, z + .56, .3, "Beyaz")
                (q + 2 * i) % 5 == 0 and balkon_esya(y - s / 2, y + s / 2, z, X, r.choice(("masa", "camasir", "klima")), r)
        for y in (-L / 2, L / 2): lv(0, 1.3, *((y, y + .16) if y < 0 else (y - .16, y)), 3.72, H + .3, "Beyaz", "fsda", "fsd")
        lv(0, 1.5, -L / 2 - .1, L / 2 + .1, H + .12, H + .34, "Beyaz", "fsdua", "fa"); onluk(L, H, .9, "MaviGri", -L / 2 + .3, -1.2, .8, bant="Beyaz"); [lv(-3.4, .1, 1.2 + 1.05 * i, 1.32 + 1.05 * i, H + 2.35, H + 2.6, "Beyaz", "fsda", "f" if i in (0, 5) else "") for i in range(6)]; lv(-3.4, -3.2, 1.1, 6.6, H + 2.15, H + 2.35, "Beyaz", "fbsda"); lv(-.35, -.15, 1.1, 6.6, H + 2.15, H + 2.35, "Beyaz", "fbsda", "f"); [lv(x, x + .2, y, y + .2, H, H + 2.15, "Beyaz", "fbsd") for x in (-3.4, -.35) for y in (1.1, 6.4)]
        dukkan_kati(L, 3.9, [("FOTO ÖZAY", "Kirmizi", "Beyaz", None), ("ADAÇATI", "Yesil", "Beyaz", "ZeytinYesil", 1, "Krem")], "BeyazKirli", "GriKoyu", "GriAcik", 3)
    m = len(P) - 1; yan_cephe(k, 1, ("panjur", "Beyaz"), r, .15, uzak=True); yan_cephe(k, m, ("panjur", "Beyaz"), r, .2, uzak=True)
    for i in range(2, m):
        with duvarda(k, i) as W: [(kepenk(y, z, w, b, r.choice((0, .3, .5, 1)), "Beyaz"), r.random() < .5 and klima2(0, y + .3, z - .55, 0, .8)) for kt, y, z, w, b in delikler(k, i) if kt]; W > 4 and (yan_zemin(W, 3.9, "GriOrta", (.8,), (-.9,), ()), arka_tesisat(k, i, r, 1.6, "Beyaz"))
    with onde(50): [kusak(P, 3.9 + 3.05 * i - .1, 3.9 + 3.05 * i + .1, .06, "Beyaz", uzak=False, atla=(0,)) for i in range(3)]; kusak(P, H + .45, H + .6, .18, "Beyaz", uzak=False, atla=(0,))
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "GriOrta", (4.6,), (-1.6, 1.8), (.2,), (6.4,), lamba=(3.4,)); yan_giris(-W / 2 + 2.3, "Beyaz", "SÜMBÜL APT.")
    with duvarda(k, m) as W: yan_zemin(W, 3.9, "GriOrta", (-6.2, 3.8), (-3.4,), (-.8, 1.2), (7.0,), lamba=(-5.0,)); baca(-W / 2 + .9, 2.6, H + 1.4)
@bina("S52")
def s52():
    """İki dükkân genişliğinde dar apartman: pembe çerçeveli cam balkonlar, çatı terası."""
    hafif(); r = random.Random(52)
    with onde(52):
        k, P, L, n, s, H = govde(52, 3, "Beyaz", ara=3.05)
        for i in (1, 2): z = 3.9 + (i - 1) * 3.05; bal(-L / 2 + .22, L / 2 - .22, z, 1.25, "cam", metal="Antrasit", yan=""); lv(0, 1.1, -.04, .04, z, z + 2.86, "BeyazKirli", "fsd"); lata_perde(*((-L / 2 + .24, -L / 2 + 1.3) if i == 1 else (L / 2 - 1.3, L / 2 - .24)), z, z + 2.86, 1.05, "AhsapAcik", .17, ray=False); [lv(.5, .68, y - .09, y + .09, z + 2.8, z + 2.86, "SariAcik", "fsda") for y in (-1.5, 1.5)]
        cerceve(-L / 2 - .02, L / 2 + .02, 3.7, H + .3, 1.42, "Pembe", .2); balkon_esya(.2, L / 2 - .3, 3.9, 1.25, "masa", r); balkon_esya(-L / 2 + .3, -.2, 6.95, 1.25, "saksi", r); pergola(-3.6, -.5, -L / 2 + .5, L / 2 - .5, H, 2.4, "Beyaz", 6)
        dukkan_kati(L, 3.9, [("TEETA", "Pembe", "Beyaz", None)], "BeyazKirli", "GriKoyu", "Bordo", 3)
    yan_cephe(k, 1, ("panjur", "Pembe"), r, .2, uzak=True); yan_cephe(k, 3, ("panjur", "Pembe"), r, .25, uzak=True); arka_cephe(k, 2, 3.9, r, "Beyaz", "GriAcik", .5)
    with onde(52): kusak(P, 3.8, 3.98, .07, "Pembe", uzak=False, atla=(0,)); kusak(P, H + .45, H + .6, .18, "Pembe", uzak=False, atla=(0,))
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "GriOrta", (-5.6,), (-2.6,), (-.4, 1.6), lamba=(-4.4,)); yan_giris(W / 2 - 2.3, "Bordo", "LEYLAK APT.")
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "GriOrta", (3.0,), (-1.4, 6.0), (), (4.8,))
@bina("S54")
def s54():
    """Kahverengi apartman: bej çerçeveli balkonlar, düşey ahşap çıta, altta berber, kuru temizleme ve bina girişi."""
    hafif(); r = random.Random(54)
    with onde(54):
        k, P, L, n, s, H = govde(54, 5, "PanelKahve", ara=3.5, zd="Bej", dukkan=False); G = ((-L / 2 + .2, -L / 2 + 2 * s - .2), (L / 2 - s + .2, L / 2 - .2))
        for i in range(1, 5):
            z = 3.9 + (i - 1) * 3.05
            for j, (a, b) in enumerate(G):
                m = (a + b) / 2
                if j and i in (2, 3): camli(a, b, z, 1.25, alt="Bej", renk="KahveKoyu", tip="uclu"); continue
                bal(a, b, z, 1.25, "dolu" if (i + j) % 2 else "lata", "Bej" if (i + j) % 2 else "AhsapAcik", "KahveKoyu", panel="Kahve" if (i + j) % 2 else None, yan=""); j or lv(0, 1.12, m - .05, m + .05, z, z + 2.87, "Bej", "fsd"); j == 0 and (i % 2 and lata_perde(a + .1, a + 1.1, z + .02, z + 2.86, 1.06, "Ahsap", .17, ray=False) or i == 2 and markiz(b - 1.7, 3.0, z + 2.68, 1.15, "Kiremit", "Krem", dus=.36, etek=.2, kol=False)); lv(.5, .68, m - .7, m - .52, z + 2.82, z + 2.87, "SariAcik", "fsda")
        for a, b in G: cerceve(a - .16, b + .16, 3.7, H + .3, 1.4, "Bej", .18)
        balkon_esya(G[0][0] + 1.2, 0, 3.9 + 3.05, 1.25, "camasir", r); balkon_esya(0, G[0][1], 3.9, 1.25, "masa", r); balkon_esya(*G[1], 3.9, 1.25, "saksi", r); balkon_esya(*G[1], 3.9 + 9.15, 1.25, "klima", r)
        onluk(L, H, .9, "PanelKahve", -2.4, 2.4, .5, bant="Bej")
        # altta: iki dükkân ve ortada bina girişi
        dukkan_kati(L, 3.9, [("BERBER", "KahveKoyu", "Krem", "Kiremit", 1, "Krem"), ("ZAKKUM APT.", "Bej", "KahveKoyu", None), ("KURU TEMİZLEME", "KahveKoyu", "Krem", None)], "PanelKahve", "KahveKoyu", "Kahve", 2); vitrin_dograma(-s, s - .45, 2.72, "KahveKoyu", 1, afis=("Krem",)); vitrin_dograma(s, s - .45, 2.72, "KahveKoyu", -1); vitrin_dograma(0, s - .45, 2.72, "Antrasit", 1); silindir(.24, -s - s / 2 + .28, 1.5, 2.2, .07, "Beyaz", n=8, uzak=False); [silindir(.24, -s - s / 2 + .28, 1.55 + .2 * i, 1.62 + .2 * i, .075, c, n=8, uzak=False, ust=False) for i, c in enumerate(("Kirmizi", "Mavi", "Kirmizi"))]
        lv(0, .9, -1.0, 1.0, .1, .2, "Beton", "fsdu"); lv(.02, .08, 1.36, 1.5, 1.3, 1.65, "Metal", "fsdu")
    m = len(P) - 1; yan_cephe(k, 1, ("panjur", "KahveKoyu"), r, .15, uzak=True); yan_cephe(k, m, ("panjur", "KahveKoyu"), r, .2, uzak=True)
    for i in range(2, m):
        with duvarda(k, i) as W: [(kepenk(y, z, w, b, r.choice((0, .3, .5, 1)), "Bej"), r.random() < .5 and klima2(0, y + .3, z - .55, 0, .8)) for kt, y, z, w, b in delikler(k, i) if kt]; W > 4 and arka_tesisat(k, i, r, 1.6, "Bej"); W > 4 and lv(0, .5, .6, 2.0, 2.4, 2.48, "GriAcik", "fsdua")
    with onde(54): kusak(P, 3.8, 4.0, .1, "Bej", uzak=False, atla=(0,)); kusak(P, H + .42, H + .6, .2, "Bej", uzak=False, atla=(0,))
    for i in (1, m):
        with duvarda(k, i) as W: lv(0, .05, -W / 2, W / 2, .32, .9, "Kahve", "fu", "f"); [pervaz(y, z, w, b, "BeyazKirli", .09, .05) for kt, y, z, w, b in delikler(k, i) if kt == 0]; i == m and baca(-W / 2 + .8, 2.6, H + 1.4)
@bina("S57")
def s57():
    """Tek katlı telefoncu: yüksek lacivert alın, yanlarda ayaklar ve tepe pencereleri."""
    hafif()
    with onde(57) as (P, L):
        kutle(P, 1, 4.0, duvar="Beyaz", cephe=None, kenar={0: VIT(L / 2, 2, 4.0)}, parapet=.7, esya=False); k = K._S["kutle"][-1]
        lv(-.3, .1, -L / 2, L / 2, 4.25, 5.2, "GriAcik", "fbsdu", "f"); lv(.1, .14, -L / 2 + .3, L / 2 - .3, 4.86, 5.0, "Lacivert", "f"); levha("SEZAI QUALITY PHONES", 0, L - .2, 3.75, "Lacivert", "Beyaz", h=.95, kenar="Metal", lamba=3); lv(0, .2, -L / 2 + .2, L / 2 - .2, 2.95, 3.15, "GriAcik", "fa")
        [lv(0, .2, *sorted((t * L / 2, t * (L / 2 - .2))), 0, 3.2, "GriAcik", "fsd") for t in (-1, 1)]; [lv(0, .26, *sorted((t * L / 2, t * (L / 2 - .24))), 0, .5, "GriKoyu", "fsdu") for t in (-1, 1)]; lv(.18, 1.25, -L / 2 + .1, L / 2 - .1, 3.16, 3.24, "Lacivert", "fsdua"); [cubuk((.2, y, 4.2), (1.15, y, 3.25), .018, "Metal") for y in (-L / 2 + .16, L / 2 - .16)]; [lv(.65, .8, y - .08, y + .08, 3.12, 3.16, "SariAcik", "fsda") for y in (-2.6, 0, 2.6)]; kusak(P, 3.86, 4.0, .08, "GriAcik", uzak=False, atla=(0,)); cati_unite(-7.0, 0, 4.0, 2.2, 1.1, 1.1); cati_unite(-11.6, 0, 4.0, 2.0, 1.0, 1.0, 90); canak(-2.6, 2.6, 4.9, .4, -40)
    for i in (1, 3):
        with duvarda(k, i) as W: lv(0, .05, -W / 2, W / 2, .32, .95, "GriOrta", "fu"); [lv(0, .15, y - .16, y + .16, 0, 3.86, "GriAcik", "fsd") for y in (-W / 2 + .16, -W / 4, 0, W / 4, W / 2 - .16)]; [(duz_pencere([(.02, y - .8, 2.3), (.02, y + .8, 2.3), (.02, y + .8, 3.0), (.02, y - .8, 3.0)], "ikili", False), lv(0, .1, y - .9, y + .9, 2.2, 2.3, "BeyazKirli", "fsdu")) for y in ((-W * 3 / 8, -W / 8, W / 8, W * 3 / 8) if i == 1 else (-W * 3 / 8, W / 8))]; klima2(0, W / 8 + (1.4 if i == 1 else 1.3), 1.7, 0)
    with duvarda(k, 2) as W: lv(0, .08, -.6, .6, 0, 2.25, "GriKoyu", "fsdu"); lv(0, .5, -.75, .75, 2.4, 2.47, "GriAcik", "fsdua"); [lv(0, .07, y - .5, y + .5, 2.4, 2.95, "Gri", "fsdu") for y in (-2.4, 2.4)]
@bina("S59")
def s59():
    """Dar beyaz apartman: yatay demirli balkonlar, ortada ahşap çıtalı düşey bant, altta fırın ve garaj."""
    hafif(); r = random.Random(59)
    with onde(59):
        k, P, L, n, s, H = govde(59, 5, "Beyaz", ara=3.85, zd="GriAcik", dukkan=False)
        for i in range(1, 5):
            z = 3.9 + (i - 1) * 3.05; bal(-L / 2 + .15, L / 2 - .15, z, 1.25, "yatay", metal="GriKoyu"); lata_perde(-.62, .62, z, z + 2.88, 1.12, "AhsapAcik", .2, ray=False); [lv(.5, .68, y - .09, y + .09, z + 2.82, z + 2.87, "SariAcik", "fsda") for y in (-2, 2)]
            i % 2 and markiz(2.2 if i == 1 else -2.2, 2.8, z + 2.66, 1.15, "GriKoyu", "Beyaz", dus=.36, etek=.2, kol=False, uzak=False)
        lv(1.18, 1.28, -.72, .72, 3.72, 3.9, "GriKoyu", "fsda"); lv(0, 1.42, -L / 2 - .06, L / 2 + .06, H + .1, H + .32, "GriAcik", "fsdua", "fa"); lv(0, 1.32, -.8, .8, H + .32, H + 1.25, "GriKoyu", "fbsdu", "fsd"); balkon_esya(.7, L / 2 - .2, 6.95, 1.25, "camasir", r); balkon_esya(-L / 2 + .2, -.7, 3.9, 1.25, "masa", r); balkon_esya(-L / 2 + .2, -.7, 10.0, 1.25, "saksi", r); balkon_esya(.7, L / 2 - .2, 10.0, 1.25, "klima", r)
        [lv(0, .2, *sorted((t * L / 2, t * (L / 2 - .26))), 3.9, H, "GriKoyu", "fsd", "") for t in (-1, 1)]
        dukkan_kati(L, 3.9, [("FIRIN", "Ahsap", "Krem", "Kahve", 1, "Krem"), ("GARAJ", "GriAcik", "GriKoyu", None)], "GriAcik", "GriKoyu", "GriKoyu", 1); vitrin_dograma(-s / 2, s - .45, 2.72, "KahveKoyu", 1, afis=("SariAcik",)); inik_kepenk(s / 2, s - .45, .12, 2.72, "GriOrta", cizgi="GriKoyu")
    yan_cephe(k, 1, ("pervaz", "GriAcik"), r, .25); yan_cephe(k, 3, ("pervaz", "GriAcik"), r, .25); arka_cephe(k, 2, 3.9, r, "Beyaz", "GriKoyu", .35)
    with onde(59): [kusak(P, z - .1, z + .1, .06, "GriAcik", uzak=False, atla=(0,)) for z in (3.9, 10.0)]; kusak(P, H + .45, H + .6, .18, "GriAcik", uzak=False, atla=(0,))
    for i in (1, 3):
        with duvarda(k, i) as W: lv(0, .05, -W / 2, W / 2, .32, .9, "GriOrta", "fu", "f"); i == 3 and yan_giris(W / 2 - 1.5, "GriKoyu", "BADEM APT."); lv(0, .12, -.02, .3, 3.9, H + .3, "GriKoyu", "fsd", "f") if not any(abs(y - .14) < 1.0 for _, y, *_q in delikler(k, i)) else None


@bina("BESTNET")
def bestnet():
    """Bej apartman: her dairenin balkonu ayrı; bordo tenteler, taş görünümlü köşeler. Altta oyun salonu ve bilgisayarcı."""
    hafif(); r = random.Random(60)
    with onde(60):
        k, P, L, n, s, H = govde(60, 5, "Bej", ara=3.95)
        for i in range(1, 5):
            z = 3.9 + (i - 1) * 3.05
            for j in range(n):
                y = -L / 2 + s * (j + .5); a, b = y - s / 2 + .42, y + s / 2 - .42; t = (i * 2 + j) % 5
                if t == 1: camli(a, b, z, 1.25, alt="Krem", renk="Beyaz", tip="serit" if j else "uclu")
                else: bal(a, b, z, 1.25, "dolu" if (i + j) % 2 else "demir", "Krem", "KahveKoyu", panel="Bordo" if (i + j) % 2 else None); t in (0, 3) and markiz(y, s - 1.1, z + 2.66, 1.1, "Bordo", "Krem", dus=.36, etek=.2, kol=False, uzak=False); lv(0, .12, y - 1.35, y + 1.35, z + 2.3, z + 2.46, "Krem", "fsdua")
                t == 2 and balkon_esya(a, b, z, 1.25, r.choice(("camasir", "masa", "saksi")), r); lv(.5, .68, y - .09, y + .09, z + 2.8, z + 2.87, "SariAcik", "fsda")
        for y in (-L / 2, -s / 2, s / 2, L / 2):   # taş örgülü ayaklar
            a, b = (y, y + .34) if y == -L / 2 else (y - .34, y) if y == L / 2 else (y - .17, y + .17); lv(0, .16, a, b, 3.9, H + .85, "Krem", "fsd", "f"); [lv(.16, .2, a - .03, b + .03, 4.3 + 1.0 * q, 4.75 + 1.0 * q, "BejTas", "fsdua") for q in range(12)]
        lv(0, .7, -L / 2 - .1, L / 2 + .1, H + .02, H + .2, "Krem", "fsdua", "f"); [lv(.1, .55, y - .08, y + .08, H - .18, H + .02, "KahveKoyu", "fsda") for y in [-L / 2 + .4 + (L - .8) * q / 11 for q in range(12)]]
        dukkan_kati(L, 3.9, [("", "Siyah", "Beyaz", None, 1.3), ("TEKNO ASYA", "Mavi", "Beyaz", None)], "Krem", "KahveKoyu", "Antrasit", 2)
        w = L * 1.3 / 2.3; y = -L / 2 + w / 2; kutu((.14, y, 3.4), (.24, w - .2, 1.0), "Kirmizi"); kutu((.17, y, 3.4), (.24, w - .36, .84), "Siyah"); yazi("BEST", .29, y - w * .17, 3.52, .42, "Sari", yon=0); yazi("NET", .29, y + w * .2, 3.52, .42, "Beyaz", yon=0); yazi("ELITE GAMING CENTER", .29, y, 3.14, .2, "Mavi", yon=0)
    yan_cephe(k, 1, ("panjur", "Bordo"), r, .15, uzak=True); yan_cephe(k, 3, ("panjur", "Bordo"), r, .2, uzak=True); arka_cephe(k, 2, 3.9, r, "Krem", "KahveKoyu", .35)
    with onde(60): [kusak(P, 3.9 + 3.05 * i - .1, 3.9 + 3.05 * i + .1, .07, "Krem", uzak=False, atla=(0,)) for i in (0, 2)]; kusak(P, H + .45, H + .62, .2, "Krem", uzak=False, atla=(0,))
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "BejTas", (5.2,), (-2.0, 2.0), (0,), (7.2,), lamba=(4.0,)); yan_giris(-W / 2 + 2.2, "Bordo", "KEKİK APT.")
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "BejTas", (-6.4,), (-3.6, 4.6), (-1.2, 1.2), lamba=(-5.2,)); baca(-W / 2 + .8, 2.6, H + 1.4)


@bina("S62")
def s62():
    """Önde tek katlı dört dükkân, üstlerinde teras; geride beş katlı krem apartman."""
    hafif(); r = random.Random(62)
    with onde(62) as (P, L):
        d = min(p[0] for p in P); s = L / 5; kutle(dik(d, -L / 2, -5.5, L / 2), 5, 3.05, zemin_h=3.9, duvar="Krem", cephe=YAN, kenar={1: [None, cephe("balkon", ara=L / 5, en=2.2, boy=2.2, den=.1, say=5, denizlik=False, bos=.2)]}, esya=False); k = K._S["kutle"][-1]; H = 3.9 + 12.2
        kutle(dik(-5.5, -L / 2, 0, L / 2), 1, 3.9, duvar="BeyazKirli", cephe=None, kenar={1: VIT(L / 5, 5, 3.9)}, parapet=.5, esya=False); alt = K._S["kutle"][-1]
        for i in range(1, 5):
            z = 3.9 + (i - 1) * 3.05
            for j in range(5):
                y = -L / 2 + s * (j + .5); a, b = y - s / 2 + .4, y + s / 2 - .4; t = (i * 2 + j * 3) % 7
                with yerel(-5.5, 0):
                    if t == 2 and i > 1: camli(a, b, z, 1.2, alt="Beyaz", renk="Beyaz", tip=r.choice(("serit", "uclu")))
                    else: bal(a, b, z, 1.2, "dolu" if j in (0, 4) else "yatay", "Beyaz", "KahveKoyu", panel="Kiremit" if j in (0, 4) else None); t in (0, 4) and markiz(y, s - 1.2, z + 2.66, 1.1, "Kiremit", "Krem", dus=.36, etek=.2, kol=False, uzak=False); t == 5 and balkon_esya(a, b, z, 1.2, r.choice(("camasir", "masa", "saksi", "klima")), r)
                    lv(0, .1, y - 1.25, y + 1.25, z + 2.3, z + 2.42, "BejTas", "fsda")
        with yerel(-5.5, 0):
            [lv(0, 1.3, y - .09, y + .09, 3.9, H + .3, "Kiremit" if abs(y) < 5 else "Krem", "fsda", "fsd" if abs(y) < 5 else "f") for y in (-1.5 * s, -.5 * s, .5 * s, 1.5 * s)]; lv(0, 1.4, -L / 2 - .08, L / 2 + .08, H + .1, H + .3, "Beyaz", "fsdua", "fa"); onluk(L, H, .7, "Krem", -s * .5, s * .5, .9, bant="Kiremit")
        with yerel((d - 5.5) / 2, 0): lv(-1.7, 1.7, -1.4, 1.4, H, H + 2.6, "Krem", "fbsdu", "fbsdu"); lv(-1.9, 1.9, -1.6, 1.6, H + 2.6, H + 2.72, "BeyazKirli", "fbsdua"); pencere(1.7, 0, H + .06, .9, 2.0, "kapi", 0); [(silindir(-.6, t, H + .5, H + 1.9, .55, "BeyazKirli", n=12, uzak=False), lv(-1.1, -.1, t - .5, t + .5, H + .36, H + .5, "GriKoyu", "fbsd")) for t in (-4.4, 4.4, 5.9)]; canak(1.6, 1.1, H + 3.2, .45, -40); cati_unite(1.0, -7.4, H, 2.2, 1.1)
        # dört dükkânın tabelaları ve doğramaları
        for i, (c, ad, yr, tn, cz) in enumerate((("Kiremit", "KASAP", "Beyaz", "Kiremit", "Beyaz"), ("Turkuaz", "ELEKTRİKÇİ", "Beyaz", None, None), ("Hardal", "ÇİÇEKÇİ", "KahveKoyu", "Hardal", "Beyaz"), ("GriKoyu", "KIRTASİYE", "Beyaz", None, None))): y = -L / 2 + L / 4 * (i + .5); levha(ad, y, L / 4 - .3, 3.45, c, yr, kenar="GriAcik", lamba=0 if tn else 3); tn and markiz(y, L / 4 - .7, 2.96, 1.4, tn, cz)
        [vitrin_dograma(-L / 2 + s * (i + .5), s - .45, 2.72, c, q, afis=f) for i, (c, q, f) in enumerate((("Antrasit", 1, ("Beyaz",)), ("Antrasit", -1, None), ("Antrasit", 1, ("SariAcik",)), ("Antrasit", -1, None)))]; inik_kepenk(L / 2 - s / 2, s - .45, .12, 2.72)
        [(lv(0, .17, y - .16, y + .16, .5, 3.0, "GriAcik", "fsd", "f"), lv(0, .22, y - .18, y + .18, 0, .5, "GriKoyu", "fsdu")) for y in [-L / 2 + s * i + (.18 if i == 0 else -.18 if i == 5 else 0) for i in range(6)]]; lv(-.3, .2, -L / 2 - .08, L / 2 + .08, 4.34, 4.46, "GriAcik", "fbsdua", "f")
        [lv(.16, .7, a, a + .5, .11, .5, "Ahsap", "fbsdu", "", "fsdu") or cali(.43, a + .25, .48, .27, .5, c) for a, c in ((3.65, "Yesil"), (4.3, "YesilAcik"), (4.95, "Yesil"))]   # çiçekçinin kasaları
        # terastaki gölgelik, klimalar, saksılar
        pergola(-4.0, -.9, -4.6, 1.2, 3.9, 2.4, "Ahsap", 9); [cati_unite(-2.4, y, 3.9, 1.9, 1.0, 1.0) for y in (4.6, 7.4)]; [saksili(-.75, -.4, y, y + 2.2, 3.92, .45, "Kiremit") for y in (-9.6, -7.0)]; d_masa(-2.4, -2.8, .4, .74, "Beyaz", 3.92, (0, 120, 240), "Beyaz"); d_masa(-2.4, -.4, .4, .74, "Beyaz", 3.92, (40, 200), "Beyaz")
    yan_cephe(k, 0, ("panjur", "Kiremit"), r, .2, uzak=True); yan_cephe(k, 2, ("panjur", "Kiremit"), r, .2, uzak=True)
    with duvarda(k, 3) as W: [((kt + int(y)) % 3 == 0 and camli(y - 1.4, y + 1.4, z - 1.0, .95, renk="Beyaz", alt="Krem", tip="uclu") or (kepenk(y, z, w, b, r.choice((0, .3, .6, 1)), "BeyazKirli"), r.random() < .5 and klima2(0, y + .3, z - .55, 0, .8))) for kt, y, z, w, b in delikler(k, 3) if kt]; [lv(0, .1, y, y + .1, .4, H, "GriAcik", "fsd") for y in (-6.0, 1.8, 5.8)]
    for t, i in ((k, 0), (k, 2), (k, 3)):
        with duvarda(t, i) as W: lv(0, .05, -W / 2, W / 2, .32, .9, "BejTas", "fu", "f");
    with duvarda(alt, 2) as W: yan_zemin(W, 3.9, "GriOrta", (), (-1.6,), ()); yan_giris(1.0, "Kiremit", "İNCİR APT.")
    with duvarda(alt, 0) as W: yan_zemin(W, 3.9, "GriOrta", (1.4,), (-.8,), ()); klima2(0, -1.6, 1.7, 0)
    with duvarda(k, 3) as W: baca(-W / 2 + .8, 2.6, H + 1.3); lv(0, .08, -.6, .6, 0, 2.25, "GriKoyu", "fsdu"); lv(0, .5, -.75, .75, 2.4, 2.47, "GriAcik", "fsdua")
    with onde(62) as (P, L): q = dik(d, -L / 2, -5.5, L / 2); kusak(q, H + .4, H + .56, .18, "BeyazKirli", uzak=False, atla=(1,)); [kusak(q, z - .1, z + .1, .06, "BejTas", uzak=False, atla=(1,)) for z in (3.9, 10.0)]


@bina("S64")
def s64():
    """Beyaz apartman: birbirinin üstüne kayan mavi gri kutu balkonlar. Altta bilgisayarcı ve Bilgehan Apartmanı'nın girişi."""
    hafif(); r = random.Random(64)
    with onde(64):
        k, P, L, n, s, H = govde(64, 5, "Beyaz", ara=3.6)
        for i in range(1, 5):
            z = 3.9 + (i - 1) * 3.05
            for j in range(2):
                y = -L / 2 + s * (2 * j + 1); a, b = y - s + .4, y + s - .4; t = (i + j) % 2; bal(a, b, z, 1.25, "dolu" if t else "cam", "Beyaz", "Antrasit", panel="KoyuArduvaz" if t else None, yan="" if t == 0 else "sd"); lv(0, 1.12, y - .05, y + .05, z, z + 2.87, "BeyazKirli", "fsd"); [lv(.5, .68, y + q - .09, y + q + .09, z + 2.82, z + 2.87, "SariAcik", "fsda") for q in (-1.7, 1.7)]
                if t == 0: cerceve(a - .16, b + .16, z - .2, z + 2.86, 1.45, "KoyuArduvaz", .16); lata_perde(*((b - 1.2, b - .05) if j else (a + .05, a + 1.2)), z, z + 2.7, 1.08, "AhsapAcik", .18, ray=False)
                elif i in (2, 3): markiz(y + (1.7 if j else -1.7), 2.9, z + 2.66, 1.15, "KoyuArduvaz", "Beyaz", dus=.36, etek=.2, kol=False, uzak=False)
        [balkon_esya(*q, 3.9 + 3.05 * t, 1.25, c, r) for q, t, c in (((-L / 2 + .4, -s), 0, "masa"), ((s, L / 2 - .5), 0, "camasir"), ((-s, -.4), 1, "klima"), ((.4, s), 2, "saksi"), ((-s, -.4), 3, "camasir"), ((s, L / 2 - .5), 2, "camasir"), ((.4, s), 3, "masa"))]
        lv(0, .5, -L / 2 - .08, L / 2 + .08, H + .08, H + .28, "KoyuArduvaz", "fsdua", "f"); [lv(0, .14, *sorted((t * L / 2, t * (L / 2 - .24))), 3.9, H + .08, "KoyuArduvaz", "fsd", "f") for t in (-1, 1)]; onluk(L, H, .9, "Beyaz", 0.6, L / 2 - .4, .7, bant="KoyuArduvaz")
        dukkan_kati(L, 3.9, [("PHONEX COMPUTER", "Mavi", "Beyaz", None, 1.4), ("BİLGEHAN APT", "BeyazKirli", "Antrasit", None, .8)], "GriAcik", "GriKoyu", "Antrasit", 3)
        y = L / 2 - s / 2; vitrin_dograma(y, s - .45, 2.72, "Antrasit", 1); lv(0, 1.1, y - 1.7, y + 1.55, 2.86, 2.98, "KoyuArduvaz", "fsdua", "fa"); lv(0, .9, y - 1.4, y + 1.4, .1, .2, "Beton", "fsdu"); saksili(.35, .7, y - 1.55, y - .75, .2, .45, "KoyuArduvaz", n=2)
    yan_cephe(k, 1, ("kasa", "KoyuArduvaz"), r, .2, uzak=True); yan_cephe(k, 3, ("kasa", "KoyuArduvaz"), r, .2, uzak=True); arka_cephe(k, 2, 3.9, r, "Beyaz", "GriKoyu", .35)
    with onde(64): kusak(P, 3.8, 3.98, .08, "GriAcik", uzak=False, atla=(0,)); kusak(P, H + .48, H + .62, .14, "KoyuArduvaz", uzak=False, atla=(0,))
    with duvarda(k, 1) as W: yan_zemin(W, 3.9, "GriOrta", (-3.4, 4.8), (-6.0, 1.8), (-.6,), (6.4,), lamba=(-2.2,)); baca(W / 2 - .8, 2.6, H + 1.4)
    with duvarda(k, 3) as W: yan_zemin(W, 3.9, "GriOrta", (-4.6,), (-1.8, 5.4), (.6, 2.8), lamba=(-3.4,))


@bina("ARCELIK")
def arcelik():
    """İki kat cam mağaza: ince çelik kayıtlar, kırmızı bant; üstünde geri çekilen beş kat, uzun balkonlar ve ahşap çıtalar."""
    hafif(); r = random.Random(66)
    with onde(66) as (P, L):
        d = min(p[0] for p in P); n = 4; c = cephe("camduvar", ara=L / n, en=L / n - .1, boy=3.35, den=.12, say=n, denizlik=False, bos=.02); kutle(dik(d, -L / 2, 0, L / 2), 2, 3.7, duvar="GriAcik", cephe=None, kenar={1: c, 0: [cephe("camduvar", ara=3.4, en=3.2, boy=3.35, den=.12, say=2, denizlik=False)], 2: None}, parapet=.2, esya=False); alt = K._S["kutle"][-1]
        kutle(dik(d, -L / 2, -2.2, L / 2), 5, 3.05, taban=7.4, duvar="Beyaz", cephe=YAN, kenar={1: cephe("balkon", ara=L / n, en=2.2, boy=2.2, den=.1, say=n, denizlik=False, bos=.2)}, esya=False); k = K._S["kutle"][-1]; s = L / n; H = 7.4 + 5 * 3.05
        with yerel(-2.2, 0):
            for i in range(5):
                z = 7.4 + i * 3.05; bal(-L / 2 + .2, L / 2 - .2, z, 1.3, "dolu", "Beyaz", "Antrasit", panel=None); lv(1.3, 1.32, -L / 2 + .2, L / 2 - .2, z + .3, z + .42, "Kirmizi", "f", "f")
                for j in range(1, n): lv(0, 1.16, -L / 2 + s * j - .05, -L / 2 + s * j + .05, z, z + 2.87, "BeyazKirli", "fsd")
                for j in range(n):
                    y = -L / 2 + s * (j + .5); t = (i * 3 + j * 2) % 7; lv(.5, .68, y - .09, y + .09, z + 2.82, z + 2.87, "SariAcik", "fsda")
                    if t == 0: camli(y - s / 2 + .1, y + s / 2 - .1, z, 1.28, alt="Beyaz", renk="Beyaz")
                    elif t in (1, 4): lata_perde(y - s / 2 + .12, y - s / 2 + 1.3, z + .02, z + 2.86, 1.12, "AhsapAcik", .18, ray=False)
                    elif t == 2: markiz(y, s - .7, z + 2.66, 1.2, "Kirmizi", "Beyaz", dus=.36, etek=.2, kol=False, uzak=False)
                    elif t == 5: balkon_esya(y - s / 2, y + s / 2, z, 1.3, r.choice(("camasir", "masa", "saksi")), r)
            cerceve(-L / 2, L / 2, 7.5, H + .35, 1.42, "GriAcik", .2); onluk(L, H, .7, "Beyaz", -3.2, 3.2, .7, bant="Kirmizi")
        # mağaza cephesi: düşey çelik kayıtlar, saçak, tabela çerçevesi
        lv(-.05, .25, -L / 2, L / 2, 6.9, 7.8, "Beyaz", "fsdua", "fa"); [lv(.25, .29, -L / 2, L / 2, z, z + .05, "GriKoyu", "fua") for z in (6.9, 7.75)]; yazi("ARÇELİK", .26, -L / 4, 7.35, .6, "Kirmizi", yon=0, kalin=.06); yazi("ASİL TİCARET", .26, L / 4, 7.35, .42, "Antrasit", yon=0, kalin=.06); lv(0, .18, -L / 2, L / 2, 3.545, 3.895, "Kirmizi", "fsdua", "f"); lv(.18, .95, -L / 2, L / 2, 3.72, 3.8, "GriKoyu", "fsdua", "fa"); [cubuk((.02, y, 4.6), (.9, y, 3.82), .02, "Metal") for y in [-L / 2 + .3 + (L - .6) * i / 4 for i in range(5)]]; [lamba_kolu(y, 7.9, .2) for y in (-5.6, -1.6, 1.4, 5.8)]
        [lv(0, .14, y - .04, y + .04, 3.9, 6.9, "Metal", "fsd") for y in [-L / 2 + L * i / 8 for i in range(1, 8)]]; lv(0, .1, -L / 2, L / 2, 5.95, 6.02, "Metal", "fua"); [lv(-.02, .24, *sorted((t * L / 2, t * (L / 2 - .3))), 0, 6.9, "GriAcik", "fsd", "f") for t in (-1, 1)]; [lv(-.02, .28, *sorted((t * L / 2, t * (L / 2 - .33))), 0, .5, "GriKoyu", "fsdu") for t in (-1, 1)]; [lv(.55, .7, y - .08, y + .08, 3.68, 3.72, "SariAcik", "fsda") for y in (-5.4, -1.8, 1.8, 5.4)]
        with yerel((d - 2.2) / 2, 0): lv(-1.7, 1.7, -1.4, 1.4, H, H + 2.6, "Beyaz", "fbsdu", "fbsdu"); lv(-1.9, 1.9, -1.6, 1.6, H + 2.6, H + 2.72, "GriAcik", "fbsdua"); pencere(1.7, 0, H + .06, .9, 2.0, "kapi", 0); [(silindir(-.6, t, H + .5, H + 1.9, .55, "BeyazKirli", n=12, uzak=False), lv(-1.1, -.1, t - .5, t + .5, H + .36, H + .5, "GriKoyu", "fbsd")) for t in (-4.2, 4.2)]; cati_unite(3.2, -4.4, H, 2.2, 1.1); canak(1.6, 1.1, H + 3.2, .45, -40)
        q = dik(d, -L / 2, -2.2, L / 2); kusak(q, H + .4, H + .56, .16, "GriAcik", uzak=False, atla=(1,)); kusak(q, 7.3, 7.5, .1, "BeyazKirli", uzak=False, atla=(1,)); [kusak(q, z - .09, z + .09, .05, "GriAcik", uzak=False, atla=(1,)) for z in (13.5,)]
    yan_cephe(k, 0, ("panjur", "GriKoyu"), r, .2, bas=0); yan_cephe(k, 2, ("panjur", "GriKoyu"), r, .2, bas=0)
    with duvarda(k, 3) as W: [((kt + int(y)) % 3 == 0 and camli(y - 1.4, y + 1.4, z - 1.0, .95, renk="Beyaz", alt="Beyaz", tip="uclu") or (kepenk(y, z, w, b, r.choice((0, .3, .6, 1)), "BeyazKirli"), r.random() < .5 and klima2(0, y + .3, z - .55, 0, .8))) for kt, y, z, w, b in delikler(k, 3)]; [lv(0, .1, y, y + .1, .4, H, "GriAcik", "fsd") for y in (-2.0, 5.4)]
    for i, a in ((2, dict(kapi=(4.2,), vent=(-1.0, 1.6), sayac=(5.8,), lamba=(3.0,))), (3, dict(kapi=(-2.4,), vent=(.6, 3.4), lamba=(-1.2,))), (0, dict(kapi=(-6.6,), vent=(-4.8,)))):
        with duvarda(alt, i) as W:
            yan_zemin(W, 4.4, "GriOrta", **a); i == 2 and yan_giris(-W / 2 + 2.4, "Kirmizi", "ASMA APT.")
            i and [lv(0, .035, -W / 2 + W * q / 5 + .03, -W / 2 + W * (q + 1) / 5 - .03, a_, b_, "GriAcik" if (q + int(a_)) % 2 else "Gri", "fsdu") for q in range(5) for a_, b_ in ((3.75, 5.45), (5.5, 7.2))]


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
    _crash_sus()


def _crash_sus():
    """Büfenin eksikleri: çatı donanımı, oluk ve iniş borusu, menü panoları, duvar rafı, aplikler, terasta ısıtıcı ve saksılar."""
    with yerel(*CRASH[0], CRASH[1]):
        x0, x1, e, H = -3.0, 2.6, 3.3, 3.1; T = H + .68
        cati_unite(-1.4, -1.6, T, 1.8, .95, .95); lv(-.3, .7, .6, 1.8, T, T + .3, "GriKoyu", "fbsd"); yz([(-.3, .6, T + .3), (.7, .6, T + .3), (.7, 1.8, T + .3), (-.3, 1.8, T + .3)], "BuzMavi"); silindir(-2.2, 1.9, T, T + 1.0, .16, "Metal", n=10, uzak=False); silindir(-2.2, 1.9, T + 1.08, T + 1.18, .27, "GriKoyu", n=10, uzak=False); [lv(-2.2 + a - .015, -2.2 + a + .015, 1.9 - .015, 1.9 + .015, T + 1.0, T + 1.08, "GriKoyu", "fbsd") for a in (-.12, .12)]
        kusak(dik(x0 - .3, -e - .4, x1 + .85, e + .4), T - .04, T + .06, .07, "Siyah", uzak=False, ic=-.1); [lv(x, x + .08, *q, .16, H, "Siyah", "fbsd") for x, q in ((x0 - .1, (-e - .12, -e - .04)), (x0 - .1, (e + .04, e + .12)))]
        for s in (-1, 1):   # vitrinin iki yanında ışıklı menü panosu
            lv(x1 + .03, x1 + .1, *sorted((s * 3.2, s * 2.62)), .55, .93, "Siyah", "fsdu"); lv(x1 + .1, x1 + .105, *sorted((s * 3.14, s * 2.68)), .6, .88, "KahveKoyu", "f"); [lv(x1 + .105, x1 + .11, *sorted((s * 3.1, s * (2.8 + .06 * (i % 2)))), .82 - .07 * i, .845 - .07 * i, "Krem", "f") for i in range(4)]
        with yerel((x0 + x1) / 2, e, 90):   # terasa bakan duvar: raf, bitkiler, kara tahta menü, aplik (yerel +y = -x)
            lv(.05, .32, -1.9, -.2, 1.35, 1.4, "Ahsap", "fsdua"); [lv(.05, .28, y, y + .04, 1.15, 1.35, "Siyah", "fsd") for y in (-1.8, -.35)]; [(lv(.1, .28, y - .1, y + .1, 1.4, 1.58, "Kiremit", "fsdu"), cali(.19, y, 1.56, .15, .32, c)) for y, c in ((-1.65, "Yesil"), (-1.2, "ZeytinYesil"), (-.75, "Yesil"), (-.4, "YesilAcik"))]
            lv(.05, .1, .5, 1.7, .95, 2.35, "KahveKoyu", "fsdu"); lv(.1, .105, .58, 1.62, 1.03, 2.27, "Antrasit", "f"); [lv(.105, .108, .68, .68 + (.8, .62, .7, .5, .74, .6)[i], 2.08 - .16 * i, 2.12 - .16 * i, "Beyaz" if i else "SariAcik", "f") for i in range(6)]
            for y in (-2.3, .15, 2.3): lv(.05, .14, y - .05, y + .05, 1.95, 2.25, "Siyah", "fsdua"); lv(.06, .13, y - .04, y + .04, 1.945, 1.95, "SariAcik", "a"); lv(.06, .13, y - .04, y + .04, 2.25, 2.255, "SariAcik", "u")
        with yerel(x0, 0, 180): lv(0, .5, -2.3, -.9, 2.42, 2.48, "Antrasit", "fsdua"); lv(0, .55, 1.95, 2.95, .16, 1.25, "GriKoyu", "fsdu"); [lv(.55, .56, 2.0 + .3 * i, 2.22 + .3 * i, .3, 1.15, "Gri", "f") for i in range(3)]; lv(0, .1, .35, .75, 1.2, 1.75, "Gri", "fsdu")
        for x, y in ((-1.0, 12.9), (3.0, 11.2)):   # şemsiye ısıtıcı
            silindir(x, y, .165, .75, .2, "GriAcik", n=10, uzak=False); silindir(x, y, .75, 2.0, .03, "Metal", n=6, uzak=False); silindir(x, y, 1.95, 2.15, .1, "GriKoyu", n=8, uzak=False); silindir(x, y, 2.15, 2.3, .42, "GriAcik", n=12, r2=.05, uzak=False)
        for i in range(4): y = e + .45 + 1.35 + 2.35 * i; [cali(3.97, y + t, .8, .24, .42, c) for t, c in ((-.55, "Yesil"), (0, "ZeytinYesil"), (.55, "Yesil"))]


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
        _okka_sus()


def _okka_sus():
    """İki kış bahçesinin eksikleri: basamaklı alın, köşe dikmeleri, saçak, aydınlatma, çatı donanımı, saksılar, dış masalar."""
    for kod, r, a in (("OKKA", "KahveKoyu", "AhsapAcik"), ("HOOK", "Siyah", "Altin")):
        q = ICLER[kod]; y0, y1, X, D_ = q["y"] - q["w"] / 2 - .06, q["y"] + q["w"] / 2 + .06, q["x"] + .06, q["D"]; m = q["y"]; xa = X - D_
        for z, c in ((4.05, .1), (3.27, .06)): lv(xa, X + .16 + c, y0 - .1 - c, y1 + .1 + c, z, z + .07, a, "fsdua", "f" if z > 4 else "")
        lv(xa, X + .04, y0 - .02, y1 + .02, 4.12, 4.13, "Antrasit", "u"); [lv(X - .03, X + .06, y, y + .1, .13, 3.27, r, "fsd") for y in (y0 - .02, y1 - .08)]; [lv(xa + D_ * i / 3 - .04, xa + D_ * i / 3 + .04, *s, .13, 3.27, r, "fsdb") for i in range(3) for s in ((y0 - .05, y0), (y1, y1 + .05))]
        [lamba_kolu(m + (y1 - y0) * (i / 5 - .5) * .84, 4.2, X + .1, der=.6) for i in range(6)]; lv(X - .06, X + .35, y0, y1, .0, .13, "BetonKoyu", "fsdu"); lv(X + .2, X + .22, y0 + .2, y1 - .2, 3.18, 3.22, "SariAcik", "fa")
        T = 3.42; cati_unite(X - 2.6, m - 2.4, T, 2.2, 1.1, 1.15); cati_unite(X - 2.6, m + 2.4, T, 2.2, 1.1, 1.15); silindir(X - 4.2, m, T, T + 1.5, .2, "Metal", n=8, uzak=False); silindir(X - 4.2, m, T + 1.58, T + 1.68, .32, "GriKoyu", n=8, uzak=False)
        for s, y in ((-1, y0), (1, y1)):   # yan cephelerde uzun çiçeklik
            u, v = sorted((y + s * .08, y + s * .44)); lv(xa + .6, X - .3, u, v, .11, .6, r, "fbsdu", "sd", "fbsdu"); [cali(xa + 1.0 + .62 * i, (u + v) / 2, .56, .26, .46 + .1 * (i % 3), ("Yesil", "ZeytinYesil", "Yesil")[i % 3]) for i in range(int((D_ - 1.4) / .62) + 1)]
        with yerel(X + .7, y1 - .9 if kod == "OKKA" else y0 + 3.6, -12): [yz([(s * .24, -.3, .11), (s * .24, .3, .11), (s * .03, .3, 1.05), (s * .03, -.3, 1.05)] if s > 0 else [(s * .24, .3, .11), (s * .24, -.3, .11), (s * .03, -.3, 1.05), (s * .03, .3, 1.05)], "KahveKoyu") for s in (-1, 1)]; [yz([(.2 - .02 * i, -.2, .32 + .1 * i), (.2 - .02 * i, .2 - .05 * (i % 2), .32 + .1 * i), (.194 - .02 * i, .2 - .05 * (i % 2), .35 + .1 * i), (.194 - .02 * i, -.2, .35 + .1 * i)], "Krem") for i in range(6)]
    q = ICLER["OKKA"]; X, y = q["x"] + .06, q["y"]; [lv(X + .15, X + 2.85, y - 4.55 + 1.53 * i, y - 4.55 + 1.53 * i + 1.45, 3.05, 3.07, "Yesil" if i % 2 else "Krem", "ua", "ua") for i in (0, 1, 2, 3, 4, 5)]; [saksili(X + 2.6, X + 3.0, y + b - .7, y + b + .7, .11, .5, "KahveKoyu") for b in (-3.1, 3.1)]
    q = ICLER["HOOK"]; X, y = q["x"] + .06, q["y"]; lv(X, X + 1.25, y - 2.6, y + 3.4, 3.08, 3.17, "Siyah", "fsdua", "fa"); lv(X + 1.25, X + 1.28, y - 2.6, y + 3.4, 3.06, 3.19, "Altin", "fsdua", "f"); [lv(X + .6, X + .76, y - 2.0 + 1.2 * i, y - 1.84 + 1.2 * i, 3.04, 3.08, "SariAcik", "fsda") for i in range(5)]; [(lv(X + .32, X + .72, y + b - .8, y + b + .8, .5, .54, "Kahve", "u"), [cali(X + .52, y + b - .6 + .4 * i, .5, .22, .5 + .12 * (i % 2), "Yesil" if i % 2 else "ZeytinYesil") for i in range(4)]) for b in (-3.9, 3.9)]
    carpisma_kutu((X + .63, y + .4, 3.125), (1.26, 6.0, .1))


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
    _novel_sus()


def _kare_semsiye(x, y, z, renk, r=1.45):
    """Açık kare kafe şemsiyesi: dört dilim örtü, sarkan etek, ortada direk, ağır taban."""
    lv(x - .03, x + .03, y - .03, y + .03, z, z + 2.75, "GriKoyu", "fbsd"); lv(x - .3, x + .3, y - .3, y + .3, z, z + .1, "BetonKoyu", "fbsdu"); K_ = [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
    for a, b in zip(K_, K_[1:] + K_[:1]): yz([(*a, z + 2.25), (*b, z + 2.25), (x, y, z + 2.8)], renk, uzak=True, cift=True); yz([(*a, z + 2.05), (*b, z + 2.05), (*b, z + 2.25), (*a, z + 2.25)], "Krem", cift=True)


def _novel_sus():
    """Terasa açık şemsiyeler, çiçeklikler, ahşap küpeşte; bilgi kulesine ekran, taş oturaklara ahşap lata, bankamatiğe gerçek kasa."""
    with yerel(495.9, -446.2, 28.12):
        z = .45
        for a, b in ((-24.2, -15.8), (-12.2, 2.2), (5.8, 12.8)):   # korkuluğun önünde ahşap küpeşte ve çiçeklik
            lv(a, b, -35.52, -35.38, z + .95, z + 1.0, "Ahsap", "fbsdua"); n = max(2, round((b - a) / 3.4)); [saksili_y(a + (b - a) * (i + .5) / n - 1.1, a + (b - a) * (i + .5) / n + 1.1, -35.98, -35.62, .11, .55, "KahveKoyu") for i in range(n)]
        [_kare_semsiye(x, y, z, c) for x, y, c in ((-20.4, -32.6, "Turuncu"), (-14.6, -32.7, "Krem"), (-3.6, -32.4, "KahveKoyu"), (7.0, -31.9, "Krem"))]
        with yerel(-16.6, -36.4, -78): lv(0, .06, -.45, .45, .5, 1.75, "KahveKoyu", "fbsdu"); lv(.06, .065, -.38, .38, .58, 1.68, "Antrasit", "f"); [lv(.065, .068, -.3, -.3 + (.5, .42, .55, .36, .48)[i], 1.5 - .17 * i, 1.55 - .17 * i, "Beyaz" if i else "SariAcik", "f") for i in range(5)]; [lv(0, .05, s * .4 - .025, s * .4 + .025, .11, .5, "KahveKoyu", "fbsd") for s in (-1, 1)]
        with yerel(43.6, -13.5, 0, .11):   # bilgi kulesi: taş taban, metal kenar, ekran, ışıklı alt bant
            lv(-.35, .35, -.75, .75, 0, .14, "BetonKoyu", "fbsdu"); [lv(-.2, .2, *sorted((s * .55, s * .6)), .14, 2.5, "GriAcik", "fbsd") for s in (-1, 1)]; [(lv(*sorted((s * .17, s * .185)), -.42, .42, .3, .72, "Antrasit", "f" if s > 0 else "b"), lv(*sorted((s * .186, s * .19)), -.38, .38, .34, .68, "MaviAcik", "f" if s > 0 else "b"), lv(*sorted((s * .17, s * .19)), -.5, .5, 2.38, 2.44, "SariAcik", "f" if s > 0 else "b")) for s in (-1, 1)]
    with yerel(541.4, -451.5, 0, .11):   # taş oturakların üstü ahşap
        for a in (-20, 20, 60, 100):
            for i in range(9): t = a + 2 + 22 * (i + .5) / 9; kutu((9.72 * math.cos(math.radians(t)), 9.72 * math.sin(math.radians(t)), .48), (.5, .34, .05), ("Ahsap", "AhsapAcik", "Ahsap")[i % 3], don=t, uzak=False)
    with yerel(468.8, -369.5, 30.11, .11):   # bankamatik: gövde, ekran, tuş takımı, saçak
        lv(21.85, 22.52, 6.85, 8.35, 0, 1.95, "YesilKoyu", "fbsdu", "bs"); lv(21.75, 23.15, 6.75, 8.45, 2.05, 2.17, "Yesil", "fbsdua", "fu"); lv(22.0, 22.4, 7.0, 8.2, 1.95, 2.05, "GriKoyu", "fbsd"); lv(22.9, 23.05, 6.95, 8.25, 2.02, 2.05, "SariAcik", "a"); lv(22.67, 22.7, 6.98, 7.42, .98, 1.32, "Antrasit", "fsdua"); lv(22.7, 22.705, 7.02, 7.38, 1.02, 1.28, "MaviAcik", "f"); lv(22.67, 22.86, 7.0, 7.4, .86, .92, "Metal", "fsdua"); [lv(22.72 + .05 * i, 22.75 + .05 * i, 7.08 + .09 * j, 7.14 + .09 * j, .92, .93, "Beyaz", "u") for i in range(3) for j in range(3)]; lv(21.7, 23.4, 6.7, 8.5, 0, .06, "BetonKoyu", "fbsdu")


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
