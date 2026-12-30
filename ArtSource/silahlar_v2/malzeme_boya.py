"""Malzeme boyaları: eloksal, serakot, polimer, çelik, pirinç. Aşınma, yağ, parmak izi, toz ve ince doku hep burada."""
import numpy as np

# renk doğrusal, metal, pürüz
TEMEL = {
    "Eloksal": dict(r=(.080, .082, .088), m=.88, p=.46, ov=(.140, .143, .150), ovp=.37, cip=(.56, .565, .575), cipm=1, cipp=.33, tane=(.36, .0060), toz=.38),
    "Serakot": dict(r=(.222, .163, .101), m=0, p=.55, ov=(.285, .215, .140), ovp=.43, cip=(.085, .085, .088), cipm=.8, cipp=.40, cip2=(.52, .52, .53), tane=(.46, .0085), toz=.30),
    "PolSiyah": dict(r=(.0190, .0190, .0205), m=0, p=.60, ov=(.034, .034, .036), ovp=.40, cip=(.055, .055, .056), cipm=0, cipp=.46, tane=(.50, .0130), toz=.40),
    "PolKum": dict(r=(.200, .147, .092), m=0, p=.64, ov=(.245, .185, .120), ovp=.45, cip=(.285, .220, .150), cipm=0, cipp=.50, tane=(.52, .0140), toz=.18),
    "Celik": dict(r=(.135, .135, .139), m=1, p=.41, ov=(.235, .235, .240), ovp=.31, cip=(.50, .49, .475), cipm=1, cipp=.27, tane=(.30, .0030), toz=.30),
    "Parlak": dict(r=(.46, .445, .42), m=1, p=.31, ov=(.60, .585, .56), ovp=.22, cip=(.66, .65, .63), cipm=1, cipp=.2, tane=(.30, .0012), toz=.10),
    "Lastik": dict(r=(.0185, .0185, .0190), m=0, p=.80, ov=(.030, .030, .030), ovp=.62, cip=(.045, .045, .045), cipm=0, cipp=.7, tane=(.45, .016), toz=.55),
    "Pirinc": dict(r=(.68, .44, .155), m=1, p=.27, ov=(.78, .54, .23), ovp=.20, cip=(.80, .58, .28), cipm=1, cipp=.2, tane=(.4, .0008), toz=.05),
    "Bakir": dict(r=(.64, .30, .165), m=1, p=.28, ov=(.74, .38, .23), ovp=.22, cip=(.78, .44, .28), cipm=1, cipp=.22, tane=(.4, .0008), toz=.05),
    "Optik": dict(r=(.042, .0425, .045), m=.55, p=.50, ov=(.082, .083, .086), ovp=.40, cip=(.50, .505, .515), cipm=1, cipp=.35, tane=(.34, .0062), toz=.42),
    "Aksan": dict(r=(.46, .105, .018), m=0, p=.52, ov=(.52, .15, .04), ovp=.4, cip=(.55, .2, .08), cipm=0, cipp=.5, tane=(.45, .010), toz=.1),
    "Karanlik": dict(r=(.0035, .0035, .0035), m=0, p=.9, ov=(.004,) * 3, ovp=.9, cip=(.004,) * 3, cipm=0, cipp=.9, tane=(.5, 0), toz=0),
    "Grafit": dict(r=(.165, .166, .172), m=.95, p=.43, ov=(.27, .27, .275), ovp=.32, cip=(.52, .515, .50), cipm=1, cipp=.27, tane=(.26, .0032), toz=.26),
    "Fosfor": dict(r=(.42, .62, .30), m=0, p=.35, ov=(.42, .62, .30), ovp=.35, cip=(.42, .62, .30), cipm=0, cipp=.35, tane=(.5, 0), toz=0),
}


def kr(a, b, m): return a * (1 - m[:, None]) + np.asarray(b, "f4") * m[:, None]
def ks(a, b, m): return a * (1 - m) + b * m


def boya(O, c, ozel):
    p, ss = c.p, O.ss; n = len(p); R = np.zeros((n, 3), "f4"); Me = np.zeros(n, "f4"); Pz = np.zeros(n, "f4"); H = np.zeros(n, "f4")
    c.g1 = O.fbm(p, 30, 3, 1); c.g2 = O.fbm(p, 7, 3, 2); c.g3 = O.fbm(p, 1.5, 3, 3); g1, g2, g3 = c.g1, c.g2, c.g3
    u, v = O.yuzey_uv(p, c.n); c.u, c.v = u, v; iz1 = O.ornek(O.LV["c1"], u, v, 90); iz2 = O.ornek(O.LV["c2"], v + 11, u, 150); par = O.ornek(O.LV["pi"], u, v, 118) * ss(-.05, .55, g1 + .25 * g2)
    e1 = ss(.10, .40, c.kenar); e2 = ss(.08, .45, c.kenar2); cu = ss(.12, .62, c.cukur); c.e1, c.e2, c.cu = e1, e2, cu; a = c.as_
    ov = np.clip(ss(.30, 1.0, e1 * .78 + e2 * .38 + .26 * g2 + .16 * g3) * np.minimum(a, 1.6), 0, 1)
    # sığ basamak kenarı değil, dışarı bakan gerçek köşe aşınır
    dis = ss(.27, .47, c.kenar2) * (1 - .8 * ss(.05, .35, c.cukur)); cip = ss(.80, 1.0, e1 * .70 + e2 * .20 + .42 * g2 + .28 * g3 + (a - 1) * .30) * (a > .05) * dis; ov = ov * (.45 + .55 * dis)
    ciz = np.clip(iz1 * (.35 + .65 * ss(-.2, .7, g1)) * .8 + iz2 * ss(.0, .6, g2), 0, 1) * np.clip(a, 0, 1.3)
    for i, ad in enumerate(O.M):
        k = np.flatnonzero(c.m == i)
        if not len(k): continue
        T = TEMEL[ad]; g = lambda x: x[k]; r = np.tile(np.array(T["r"], "f4"), (len(k), 1)); s = (1 + .06 * g(g1) + .03 * g(g2) + .04 * g(g3)); r *= s[:, None]; m = np.full(len(k), T["m"], "f4"); z = T["p"] + .022 * g(g1) + .014 * g(g2) + .012 * g(g3) + .030 * O.gur(p[k], .55, 8)
        # el yağı ve parmak izi: daha parlak, biraz koyu
        ya = np.clip(g(par) * (1.0 if ad not in ("Lastik",) else .3), 0, 1); z = z - .10 * ya; r = r * (1 - .07 * ya)[:, None]
        w = g(ov); r = kr(r, T["ov"], w * .75); z = ks(z, T["ovp"], w * .8)
        q = g(ciz); koyu = ad in ("Serakot", "PolKum"); r = kr(r, np.array(T["ov"], "f4") * (1.25 if not koyu else 1.12), q * .55); z = z - .06 * q
        w = g(cip); r = kr(r, T["cip"], w); m = ks(m, T["cipm"], w); z = ks(z, T["cipp"], w)
        if "cip2" in T: w2 = ss(.72, 1.10, w + .35 * g(g3)) * w; r = kr(r, T["cip2"], w2); m = ks(m, 1.0, w2); z = ks(z, .33, w2)
        # çukurda toz ve kir
        t = np.clip(g(cu) * (.55 + .6 * g(g2)) , 0, 1) * T["toz"]; up = np.clip(c.n[k][:, 1], 0, 1) * ss(.15, .75, g(g1) * .6 + g(g3) * .4 + .1) * T["toz"] * .16; kir = koyu or ad in ("Parlak", "Pirinc")
        r = kr(r, (.055, .045, .034) if kir else (.115, .098, .074), np.clip(t + up, 0, 1)); m = m * (1 - np.clip(t + up, 0, 1) * .8); z = ks(z, .80, np.clip(t + up, 0, 1))
        r = r * (1 - .30 * g(cu))[:, None]
        dl, am = T["tane"]; h = O.gur(p[k], dl, 5) * am + (O.gur(p[k], dl * 2.3, 6) * am * .9 if am > .006 else 0) - .010 * g(iz2) * ss(0, .6, g(g2)) - (.020 * w if ad in ("Serakot", "Eloksal", "Optik") else 0)
        R[k], Me[k], Pz[k], H[k] = r, m, z, h
    R, Me, Pz, H = ozel(O, c, R, Me, Pz, H)
    ak = np.clip(c.ao * .5 + c.ao2 * .5, 0, 1); R = R * (1 - .60 * (1 - ak))[:, None]
    b = np.clip(c.yboya * (.86 + .25 * g3) * (1 - .7 * cip), 0, 1); R = kr(R, c.yrenk, b); Me = Me * (1 - b); Pz = ks(Pz, .55, b); kaz = np.clip(c.yazi * 6, 0, 1) * (1 - b); R = R * (1 - .45 * kaz)[:, None]
    return np.clip(R, .002, .95), np.clip(Me, 0, 1), 1 - np.clip(Pz, .12, .95), H


# ---------------------------------------------------------------- hazır kabartmalar (mm)
def piramit(s, t, adim, yuk):
    """Baklava dizilmiş küçük piramitler (kabza dokusu)."""
    a = (s + t) / adim; b = (s - t) / adim; fa = np.abs(a - np.floor(a) - .5) * 2; fb = np.abs(b - np.floor(b) - .5) * 2; h = 1 - np.maximum(fa, fb); return np.clip(h * 1.45, 0, 1) * yuk


def nokta(s, t, adim, yuk):
    """Altıgen dizili yuvarlak tanecikler."""
    y = t / (adim * .866); j = np.floor(y); f = 1e9
    for d in (0, 1): jj = j + d; x = s / adim - .5 * (jj % 2); i = np.round(x); f = np.minimum(f, np.hypot((x - i), (y - jj) * .866))
    return np.clip(1.25 - (f / .40) ** 2, 0, 1) * yuk


def halka_izi(O, z, t=0, dalga=.32): q = np.stack([z * 0, z * 0, z], 1); return O.gur(q, dalga, 40 + t) * .6 + O.gur(q, dalga * 4, 41 + t) * .4
