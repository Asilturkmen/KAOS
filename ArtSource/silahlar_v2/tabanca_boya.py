"""KAOS-9: yazılar, aşınma dağılımı ve parçaya özel boya."""
import numpy as np
from malzeme_boya import *

BEYAZ = (.60, .60, .57); SOLUK = (.30, .30, .295); KIRMIZI = (.50, .035, .02)
YAZILAR = [
    ("KAOS-9", "surgu", "sol", (36, 16.8), 5.2, dict(derin=.22, boya=.90, renk=BEYAZ, kalin=700, dar=88)),
    ("9x19 MM", "surgu", "sol", (24, 10.4), 1.9, dict(derin=.12, boya=.7, renk=SOLUK, kalin=600)),
    ("KAOS SİLAHHANESİ", "surgu", "sol", (0.5, 17.0), 1.7, dict(derin=.10, boya=.6, renk=SOLUK, kalin=500)),
    ("K9-00417", "surgu", "sag", (30, 13.0), 2.4, dict(derin=.12, boya=.7, renk=SOLUK, kalin=600)),
    ("K9-00417", "govde", "sag", (40, -12.7), 1.9, dict(derin=.12, boya=.6, renk=SOLUK, kalin=600)),
    ("KAL. 9x19", "govde", "sol", (44, -12.9), 1.9, dict(derin=.12, boya=.6, renk=SOLUK, kalin=600)),
    ("9x19", "namlu", "ust", (0.6, 38), 2.4, dict(derin=.12, boya=.35, renk=(.05, .05, .05), kalin=700, aci=90)),
]
ASINMA = {"surgu": 1.05, "govde": .95, "gez": .7, "arpacik": .7, "panelsol": .8, "panelsag": .8, "Tabanca_Mandal": 1.4, "Tabanca_Horoz": 1.35, "Tabanca_Tetik": 1.2, "sokme": 1.2, "indirme": 1.4, "dugme": 1.3, "Tabanca_NamluIc": .8, "Tabanca_Mermi": .3, "Kovan_Tabanca": .6, "gn-5.6": 0, "gn5.6": 0, "an": 0}


def ozel(O, c, R, Me, Pz, H):
    p, ss = c.p, O.ss; x, y, z = p.T; G = lambda *a: np.isin(c.g, [O.GR.index(q) for q in a if q in O.GR])
    # Panel: baklava piramit, kenarında düz şerit ve ince oluk; ortada yatık iki bant düz kalır
    k = np.flatnonzero(G("panelsol", "panelsag"))
    if len(k):
        X, Y_, Z = p[k].T; on = np.interp(-Y_, [24, 64, 105], [3.5, -2.6, -10.5]); ar = np.interp(-Y_, [21, 38, 66, 97, 106], [-43, -40, -49.5, -56, -56.5]); d = np.minimum(np.minimum(on - Z, Z - ar) - 2.6, np.minimum(-26.5 - Y_, Y_ + 100 + (Z + 30) * .17))
        for zz, yy in ((-9.5, -34), (-30.5, -96.0)): d = np.minimum(d, np.hypot(Z - zz, Y_ - yy) - 5.0)
        m = ss(0, .8, d) * (np.abs(X) > 12.4); H[k] = H[k] * (1 - .7 * m) + m * piramit(Z + Y_ * .17, Y_, 1.9, .30) - .20 * np.exp(-((d + .5) / .28) ** 2)
        kir = np.clip(m * (.45 + .5 * c.g1[k]), 0, 1); R[k] = kr(R[k], (.085, .062, .040), kir * .5); Pz[k] -= .07 * m * ss(-.2, .6, c.g1[k])
    # Ön ve arka kayış: ince kare tırtık
    k = np.flatnonzero(G("govde") & (np.abs(c.n[:, 2]) > .45) & (y < -26) & (y > -104) & (np.abs(x) < 11.5) & (z < 12)); X, Y_, Z = p[k].T; m = ss(0, 1.2, np.minimum(np.minimum(-28 - Y_, Y_ + 102), 9.0 - np.abs(X))); H[k] += m * piramit(X * 1.4, Y_ * 1.4, 1.9, .24)
    k = np.flatnonzero(G("govde")); R[k] *= .74
    # Sürgü: hafif sıcak siyah kaplama; altta yıpranma çizgisi, yanlarda kılıf parlaması
    k = np.flatnonzero(G("surgu") & (np.abs(c.n[:, 0]) > .8)); kl = ss(.15, .85, .6 * c.g1[k] + .5 * c.g2[k] + ss(85, 132, z[k]) * .75 - .15); R[k] = kr(R[k], (.235, .235, .238), kl * .35); Pz[k] = Pz[k] - .07 * kl
    fr = O.gur(np.stack([x[k] * 0, y[k], z[k] * .03], 1), .30, 21); H[k] += fr * .0035; Pz[k] += fr * .025
    # Namlu: torna izi, pencerede is ve sürtünme halkası
    k = np.flatnonzero(G("namlu", "mil")); iz = halka_izi(O, z[k], 5); H[k] += iz * .003; Pz[k] += iz * .035; is_ = np.clip(.45 * c.g1[k] + .4 * c.g2[k] + .7 * c.cu[k] + ss(10, 16, 17 - (z[k] - 6)) * .5 - .15, 0, 1) * .6; R[k] = kr(R[k], (.06, .052, .045), is_); Pz[k] = ks(Pz[k], .48, is_)
    s = np.exp(-((z[k] - 121) / 5) ** 2) * (.5 + .5 * c.g2[k]); R[k] = kr(R[k], (.68, .66, .63), np.clip(s, 0, 1) * .6); Pz[k] = ks(Pz[k], .17, np.clip(s, 0, 1) * .7)
    ag = ss(136, 139.5, z[k]) * .55; R[k] = kr(R[k], (.05, .045, .04), ag); Pz[k] = ks(Pz[k], .6, ag)
    # Şarjör: çelik kutuda boyuna sürtünme
    k = np.flatnonzero(G("kutu") & (np.abs(c.n[:, 0]) > .7)); f = O.gur(np.stack([x[k] * 0, y[k] * .03, z[k] - y[k] * .17], 1), .5, 22); R[k] = kr(R[k], (.30, .30, .30), ss(.1, .9, f + .4 * c.g1[k]) * .45); Pz[k] -= .06 * ss(.1, .9, f)
    return R, Me, Pz, H


from malzeme_boya import boya as _b  # noqa


def boya(O, c): return _b(O, c, ozel)
