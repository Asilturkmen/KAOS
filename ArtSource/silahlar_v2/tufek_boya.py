"""KAOS-41: yazılar, aşınma dağılımı ve parçaya özel boya."""
import numpy as np
from malzeme_boya import *

BEYAZ = (.60, .60, .57); SOLUK = (.30, .30, .295); KIRMIZI = (.50, .035, .02); KOYU = (.035, .030, .024)


YAZILAR = [
    # (metin, grup, yüz, (z, y) veya (x, z), boy mm, ayar)
    ("KAOS-41", "alt", "sol", (84, -12.0), 6.6, dict(derin=.22, boya=.92, renk=BEYAZ, kalin=700, dar=88)),
    ("KAL. 5,56x45 MM", "alt", "sol", (83, -21.0), 2.55, dict(derin=.12, boya=.75, renk=SOLUK)),
    ("SERİ NO  K41-00417", "alt", "sol", (81.5, -26.2), 2.55, dict(derin=.12, boya=.75, renk=SOLUK)),
    ("KAOS SİLAHHANESİ  2026", "alt", "sol", (80, -40.0), 2.0, dict(derin=.10, boya=.55, renk=SOLUK, kalin=500)),
    ("K41", "alt", "sag", (84, -14.0), 8.5, dict(derin=.22, boya=.85, renk=BEYAZ, kalin=700)),
    ("YALNIZ YETKİLİ PERSONEL", "alt", "sag", (82, -26.0), 1.9, dict(derin=.10, boya=.55, renk=SOLUK, kalin=500)),
    ("E", "alt", "sol", (-60.6, -3.8), 2.7, dict(derin=.14, boya=.95, renk=BEYAZ, kalin=700, dar=100)),
    ("T", "alt", "sol", (-50.0, 4.6), 2.7, dict(derin=.14, boya=.95, renk=KIRMIZI, kalin=700, dar=100)),
    ("S", "alt", "sol", (-24.0, -3.8), 2.9, dict(derin=.14, boya=.95, renk=KIRMIZI, kalin=700, dar=100)),
    ("E", "alt", "sag", (-60.2, -3.8), 2.7, dict(derin=.14, boya=.95, renk=BEYAZ, kalin=700, dar=100)), ("S", "alt", "sag", (-31.0, -3.8), 2.9, dict(derin=.14, boya=.95, renk=KIRMIZI, kalin=700, dar=100)),
    ("KAOS-41  /  GÖVDE GRUBU B", "ust", "sol", (12, 23.0), 2.3, dict(derin=.10, boya=.62, renk=SOLUK, kalin=500)),
    ("5,56x45", "ust", "sol", (-38, 29.0), 2.6, dict(derin=.10, boya=.62, renk=SOLUK, kalin=600)),
    ("K41-R", "cerceve", "sol", (35, 104.6), 4.6, dict(derin=.10, boya=.88, renk=BEYAZ, kalin=700)),
    ("KAPALI REFLEKS  2 MOA", "cerceve", "sol", (35, 98.6), 1.75, dict(derin=.06, boya=.75, renk=BEYAZ, kalin=500)),
    ("K41-R", "cerceve", "sag", (35, 104.6), 4.6, dict(derin=.10, boya=.88, renk=BEYAZ, kalin=700)),
    ("CR2032", "cerceve", "sag", (35, 98.6), 1.9, dict(derin=.06, boya=.75, renk=BEYAZ, kalin=500)),
    ("+", "dugme1", "sol", (36, 80.4), 2.4, dict(derin=.25, boya=.8, renk=BEYAZ, kalin=700)), ("–", "dugme0", "sol", (19, 80.4), 2.6, dict(derin=.25, boya=.8, renk=BEYAZ, kalin=700)),
    ("5,56  1:7", "namlu", "ust", (0, 418), 2.2, dict(derin=.08, boya=.5, renk=SOLUK, aci=90)),
]
# Ray diş numaraları: bir atlayarak, üstten okunur
YAZILAR += [(f"T{i}", "ust" if z < 132 else "kundak", "ust", (0, z), 2.7, dict(derin=.05, boya=.80 if z < 132 else .72, renk=BEYAZ if z < 132 else KOYU, kalin=600)) for i, z in ((k + 1, 2.0 - 70 + k * 10) for k in range(0, 47, 2)) if not (-80 < z < -44 or -16 < z < 70 or 366 < z < 404)]

ASINMA = {"ust": .95, "alt": 1.0, "kundak": .92, "kurma": 1.45, "kurmamandal": 1.6, "mandal": 1.4, "Tufek_Mandal": 1.5, "Tufek_Emniyet": 1.45, "Tufek_Tetik": 1.3, "cerceve": .85, "kaide": .9, "namlu": .8, "alev": 1.2, "itme": 1.4, "Tufek_PortKapagi": 1.25,
          "Tufek_Sarjor": 1.05, "kabza": .8, "dipcik": .9, "Tufek_Mermi": .3, "Kovan_Tufek": .6, "levha": 1.1, "somun": 1.2, "dugme": 1.4, "dugme0": .2, "dugme1": .2}


def ozel(O, c, R, Me, Pz, H):
    p, ss = c.p, O.ss; x, y, z = p.T; G = lambda *a: np.isin(c.g, [O.GR.index(q) for q in a if q in O.GR])
    # Kabza: yan panelde piramit dokusu, önde ve arkada yatay tırtık, çevresinde ince oluk
    k = np.flatnonzero(G("kabza"))
    if len(k):
        X, Y_, Z = p[k].T; t = np.clip((-Y_ - 20) / 99, 0, 1); on = np.interp(-Y_, [21, 29, 38, 50, 62, 76, 90, 104, 119], [-4.5, -8.5, -11.2, -11.4, -13.6, -17, -20.4, -23.4, -26.6]); ar = np.interp(-Y_, [21, 29, 38, 50, 62, 76, 90, 104, 119], [-67.5, -60.5, -57.2, -57.8, -60, -63.4, -66.8, -69.8, -72.6]); uu = (Z - ar) / (on - ar)
        s = np.arctan2(np.abs(X), (Z - (on + ar) / 2) * .62) * 21; ust = -34 - 9 * uu; alt = -113 + 5 * uu
        d = np.minimum(np.minimum(ust - Y_, Y_ - alt), np.minimum((uu - .09) * 46, (.90 - uu) * 46)); m = ss(.0, .9, d); H[k] = H[k] * (1 - m * .7) + m * piramit(Z, Y_, 2.1, .30) - .22 * np.exp(-((d + .55) / .32) ** 2)
        d2 = np.minimum(np.minimum(-37 - Y_, Y_ + 112), np.minimum((uu - .93) * 60, 9)); m2 = ss(0, .8, d2); H[k] += m2 * .22 * (np.abs(((Y_ / 2.6) % 1) - .5) * 2)
        d3 = np.minimum(np.minimum(-40 - Y_, Y_ + 112), (.06 - uu) * 60); m3 = ss(0, .8, d3); H[k] += m3 * .22 * (np.abs(((Y_ / 2.6) % 1) - .5) * 2)
        kir = np.clip(m * (.45 + .5 * c.g1[k]) + m2 * .3, 0, 1); R[k] = kr(R[k], (.085, .062, .040), kir * .50); Pz[k] = Pz[k] - .07 * m * ss(-.2, .6, c.g1[k])
    # Şarjör: ceplerin içi tanecikli
    k = np.flatnonzero(G("sarjor") & (np.abs(c.n[:, 0]) > .9) & (np.abs(x) > 10.3) & (np.abs(x) < 10.75) & (y < -72)); H[k] += nokta(z[k], y[k], 1.25, .16)
    # Dipçik alt panel ve yanak: ince tanecik
    k = np.flatnonzero(G("dipcik") & (np.abs(c.n[:, 0]) > .95) & (y < 4) & (np.abs(x) > 13.5)); H[k] += nokta(z[k], y[k], 1.5, .10) * ss(0, 1, c.cukur[k] * -4 + 1)
    # Döner parçalarda torna izi
    k = np.flatnonzero(G("namlu", "alev", "boru", "somun")); iz = halka_izi(O, z[k]); H[k] += iz * .0045; Pz[k] += iz * .035
    k = np.flatnonzero(G("surgu")); iz = halka_izi(O, z[k], 3); H[k] += iz * .003; Pz[k] += iz * .04; is_ = np.clip(ss(.1, .9, .55 * c.cu[k] + .45 * c.g1[k] + .35 * c.g2[k] + ss(60, 97, z[k]) * .5), 0, 1) * .75
    R[k] = kr(R[k], (.045, .040, .035), is_); Pz[k] = ks(Pz[k], .5, is_); sur = np.exp(-((np.abs(np.arctan2(y[k] - 30, x[k])) - .12) / .10) ** 2) * (1 - is_ * .6) * ss(-.5, .5, c.g2[k]); R[k] = kr(R[k], (.66, .65, .63), sur * .7); Pz[k] = ks(Pz[k], .18, sur * .8)
    # Alev gizleyen: is ve ısı rengi
    k = np.flatnonzero(G("alev", "namlu") & (z > 400)); zz = z[k]; isi = np.exp(-((zz - 497) / 9) ** 2) * (.6 + .4 * c.g2[k]); R[k] = kr(R[k], (.115, .085, .065), isi * .55); mv = np.exp(-((zz - 482) / 6) ** 2); R[k] = kr(R[k], (.060, .068, .105), mv * .5)
    is2 = np.clip(ss(505, 550, zz) * .55 + c.cu[k] * .5 + .35 * c.g2[k], 0, 1) * ss(500, 512, zz); R[k] = kr(R[k], (.020, .019, .018), is2 * .85); Pz[k] = ks(Pz[k], .72, is2 * .8); Me[k] *= 1 - is2 * .5
    # Kovan sektiricide pirinç izi, pencerenin arkasında is
    k = np.flatnonzero(G("ust") & (x > 14.5) & (z > -6) & (z < 26)); w = np.clip(ss(.1, .8, c.g2[k] * .8 + c.g3[k] * .5 + (x[k] - 17) * .06) * ss(-4, 12, z[k]), 0, 1); R[k] = kr(R[k], (.42, .28, .11), w * .42); Me[k] = ks(Me[k], 1, w * .42); Pz[k] = ks(Pz[k], .34, w * .42)
    # Ray üstleri: frezeleme izi ve takılıp çıkarılan aksesuardan parlama
    k = np.flatnonzero((y > 64.9) & G("ust", "kundak")); f = O.gur(np.stack([x[k] * .05, x[k] * 0, z[k]], 1), .35, 9); H[k] += f * .004; w = ss(.1, .9, c.g2[k] * .7 + c.g1[k] * .5) * .35; Pz[k] -= .06 * w
    return R, Me, Pz, H


def boya(O, c): return globals()["_b"](O, c, ozel)


from malzeme_boya import boya as _b  # noqa
