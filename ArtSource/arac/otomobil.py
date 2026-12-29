"""Otomobiller: tek kalıp, farklı ölçüler. Her araç TIPLER içinde eğrilerle tarif edilir (z: arkadan öne, metre; orijin iki dingilin ortası, yerde)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaporta import *
import kaporta, sokum, panel
from contextlib import nullcontext
P = kaporta.P; cikartma = kaporta.cikartma


class Tip:
    """yc tavan/kaput orta çizgisi, yr omuz-tavan kenarı, yk cam altı (bel), wk en geniş yer, wb bel genişliği, wr tavan kenarı genişliği."""
    def __init__(s, **k):
        s.dingil = 1.33; s.r = .325; s.lw = .21; s.ym = Egri((-3, .68), (3, .62)); s.yb = Egri((-2.3, .27), (-1.6, .20), (1.6, .19), (2.2, .22)); s.jant = "yildiz"; s.siyah = False; s.on = (.21, .50, 3.5, Egri((.18, .74), (.32, .98), (.52, 1), (.66, .94), (.80, .74), (1.1, .5))); s.arka = (.13, .62, 4.2, Egri((.2, .7), (.42, 1), (.62, .95), (.95, .7), (1.5, .5))); s.sis = .020; s.ark = .372; s.kasa = None; s.kap = None; s.arkacam = True; s.adk = None
        s.__dict__.update(k); s.z0, s.z1 = s.yc.x[0], s.yc.x[-1]
    def kesit(s, z):
        yb, yk, yr, yc = s.yb(z), s.yk(z), s.yr(z), s.yc(z); wk, wb, wr = s.wk(z), s.wb(z), s.wr(z); ym = min(s.ym(z), yk - .10); k = min(1, max(0, (yr - yk) / .18))
        return [(0, yb, 0, 0), (wk - .13, yb, .06, 0), (wk - .005, yb + .15, .11, .0), (wk, ym, .035, .006), (wb, yk, .09 - .06 * k, .012), (wr, yr, .16 - .09 * k, .010), (0, yc, 0, .004)]


def hizli(*n): return Egri(*n)


TIPLER = {}
TIPLER["Sedan"] = Tip(boy=4.55,
    yc=Egri((-2.16, 1.045), (-2.0, 1.085), (-1.66, 1.115), (-1.56, 1.14), (-1.05, 1.335), (-.6, 1.43), (-.12, 1.455), (.22, 1.425), (.40, 1.365), (1.02, 1.035), (1.12, 1.0), (1.4, .975), (1.75, .925), (1.98, .855)),
    yr=Egri((-2.16, 1.02), (-2.0, 1.06), (-1.66, 1.09), (-1.56, 1.11), (-1.05, 1.295), (-.6, 1.385), (-.12, 1.405), (.22, 1.375), (.40, 1.32), (1.02, 1.01), (1.12, .98), (1.4, .955), (1.75, .905), (1.98, .835)),
    yk=Egri((-2.16, .965), (-1.7, 1.005), (-1.0, .975), (0, .945), (1.0, .925), (1.4, .905), (1.75, .855), (1.98, .775)),
    wr=Egri((-2.16, .64), (-1.6, .665), (-1.05, .575), (-.2, .585), (.4, .575), (1.05, .69), (1.5, .70), (1.98, .60)), wb=Egri((-2.16, .75), (-1.6, .815), (0, .835), (1.0, .825), (1.5, .80), (1.98, .69)), wk=Egri((-2.16, .82), (-1.7, .885), (-1.0, .90), (0, .892), (1.0, .90), (1.6, .885), (1.98, .80)),
    on_cam=(1.07, .33), ar_cam=(-1.60, -.98), camlar=[(-.02, .90), (-.86, -.12), (-1.20, -.92)], kapilar=[(-.07, 1.00), (-1.02, -.07)], koltuk=(.36, .30, -.08), arkasira=-.95, plaka=1)
TIPLER["Hatch"] = Tip(boy=3.95, dingil=1.24, r=.31, ark=.355,
    yc=Egri((-1.72, 1.02), (-1.64, 1.12), (-1.50, 1.30), (-1.36, 1.44), (-1.24, 1.485), (-.8, 1.515), (-.2, 1.525), (.16, 1.50), (.36, 1.435), (.95, 1.06), (1.05, 1.02), (1.3, .985), (1.56, .91), (1.72, .82)),
    yr=Egri((-1.72, .99), (-1.64, 1.09), (-1.50, 1.26), (-1.36, 1.395), (-1.24, 1.44), (-.8, 1.465), (-.2, 1.475), (.16, 1.45), (.36, 1.385), (.95, 1.035), (1.05, .995), (1.3, .96), (1.56, .885), (1.72, .80)),
    yk=Egri((-1.72, .94), (-1.4, 1.03), (-.8, 1.00), (0, .965), (.95, .94), (1.3, .905), (1.56, .82), (1.72, .74)),
    wr=Egri((-1.72, .62), (-1.4, .60), (-1.2, .585), (-.2, .60), (.36, .585), (.98, .68), (1.4, .68), (1.72, .58)), wb=Egri((-1.72, .74), (-1.3, .80), (0, .815), (.95, .805), (1.4, .77), (1.72, .66)), wk=Egri((-1.72, .80), (-1.3, .86), (-.8, .872), (0, .86), (.95, .872), (1.45, .85), (1.72, .77)),
    on_cam=(1.00, .27), ar_cam=(-1.70, -1.36), camlar=[(-.05, .82), (-.88, -.15), (-1.16, -.96)], kapilar=[(-.10, .92), (-.98, -.10)], koltuk=(.35, .33, -.10), arkasira=-.86, plaka=2)
TIPLER["Suv"] = Tip(boy=4.45, dingil=1.33, r=.365, ark=.415, lw=.23, siyah=True, sis=.026, yb=Egri((-2.2, .36), (-1.5, .29), (1.6, .28), (2.1, .32)), ym=Egri((-3, .82), (3, .76)), on=(.20, .62, 3.4, Egri((.28, .72), (.45, .98), (.62, 1), (.85, .93), (1.02, .62), (1.2, .4))), arka=(.14, .78, 4, Egri((.3, .7), (.55, 1), (.8, .95), (1.2, .8), (1.7, .6))),
    yc=Egri((-2.02, 1.18), (-1.94, 1.32), (-1.80, 1.50), (-1.66, 1.63), (-1.5, 1.67), (-1.0, 1.70), (-.3, 1.71), (.12, 1.685), (.34, 1.615), (.98, 1.215), (1.08, 1.175), (1.4, 1.145), (1.8, 1.08), (2.0, .98)),
    yr=Egri((-2.02, 1.15), (-1.94, 1.29), (-1.80, 1.46), (-1.66, 1.585), (-1.5, 1.625), (-1.0, 1.65), (-.3, 1.66), (.12, 1.635), (.34, 1.565), (.98, 1.19), (1.08, 1.15), (1.4, 1.12), (1.8, 1.055), (2.0, .96)),
    yk=Egri((-2.02, 1.09), (-1.7, 1.15), (-1.0, 1.12), (0, 1.09), (1.0, 1.07), (1.4, 1.05), (1.8, .97), (2.0, .88)),
    wr=Egri((-2.02, .66), (-1.7, .625), (-1.5, .615), (-.2, .63), (.34, .615), (1.0, .72), (1.5, .74), (2.0, .66)), wb=Egri((-2.02, .80), (-1.6, .85), (0, .865), (1.0, .86), (1.5, .84), (2.0, .75)), wk=Egri((-2.02, .87), (-1.6, .92), (-1.0, .925), (0, .915), (1.0, .925), (1.6, .915), (2.0, .84)),
    on_cam=(1.03, .25), ar_cam=(-1.98, -1.66), camlar=[(-.02, .84), (-.92, -.13), (-1.50, -1.00)], kapilar=[(-.07, .95), (-1.02, -.07)], koltuk=(.38, .47, -.10), arkasira=-.95, plaka=3)
TIPLER["Spor"] = Tip(boy=4.45, dingil=1.29, r=.335, ark=.375, lw=.26, jant="kol5", sis=.034, ym=Egri((-3, .66), (3, .56)), yb=Egri((-2.2, .22), (-1.5, .14), (1.6, .13), (2.2, .15)), on=(.30, .42, 2.8, Egri((.12, .78), (.24, 1), (.40, .98), (.55, .84), (.72, .5), (1, .4))), arka=(.16, .60, 3.6, Egri((.15, .72), (.36, .98), (.6, 1), (.85, .82), (1.2, .6))),
    yc=Egri((-2.02, .93), (-1.9, .965), (-1.72, .97), (-1.62, .985), (-1.0, 1.175), (-.5, 1.265), (-.2, 1.275), (.10, 1.235), (.28, 1.165), (.92, .84), (1.03, .80), (1.4, .765), (1.75, .69), (1.92, .60)),
    yr=Egri((-2.02, .91), (-1.9, .945), (-1.72, .95), (-1.62, .96), (-1.0, 1.135), (-.5, 1.22), (-.2, 1.23), (.10, 1.19), (.28, 1.125), (.92, .82), (1.03, .785), (1.4, .755), (1.75, .68), (1.92, .59)),
    yk=Egri((-2.02, .87), (-1.6, .925), (-1.1, .905), (-.4, .82), (.4, .775), (.95, .765), (1.3, .765), (1.7, .67), (1.92, .555)),
    wr=Egri((-2.02, .68), (-1.62, .66), (-1.0, .54), (-.3, .53), (.28, .53), (.95, .68), (1.4, .70), (1.92, .56)), wb=Egri((-2.02, .80), (-1.4, .86), (-.5, .82), (.4, .81), (1.2, .83), (1.6, .79), (1.92, .66)), wk=Egri((-2.02, .86), (-1.4, .945), (-.9, .925), (0, .88), (.9, .90), (1.35, .92), (1.92, .80)),
    on_cam=(.98, .19), ar_cam=(-1.62, -.92), camlar=[(-.42, .72), (-.86, -.52)], kapilar=[(-.50, .86)], koltuk=(.36, .17, -.28), arkasira=None, plaka=6)
TIPLER["Pikap"] = Tip(boy=5.25, dingil=1.56, r=.385, ark=.44, lw=.25, siyah=True, sis=.034, yb=Egri((-2.7, .46), (-1.6, .36), (1.8, .34), (2.4, .38)), ym=Egri((-3, .88), (3, .84)), on=(.16, .70, 3.8, Egri((.34, .75), (.52, .98), (.7, 1), (.95, .94), (1.10, .70), (1.3, .5))), arka=(.07, .80, 6, None), arkacam=True,
    yc=Egri((-2.62, 1.12), (-1.0, 1.12), (-.90, 1.14), (-.80, 1.62), (-.68, 1.70), (-.2, 1.745), (.18, 1.735), (.42, 1.665), (1.02, 1.265), (1.12, 1.225), (1.5, 1.20), (2.0, 1.14), (2.24, 1.05)),
    yr=Egri((-2.62, 1.10), (-1.0, 1.10), (-.90, 1.12), (-.80, 1.58), (-.68, 1.655), (-.2, 1.695), (.18, 1.685), (.42, 1.615), (1.02, 1.24), (1.12, 1.20), (1.5, 1.175), (2.0, 1.115), (2.24, 1.03)),
    yk=Egri((-2.62, 1.06), (-.92, 1.06), (-.8, 1.13), (0, 1.125), (1.0, 1.11), (1.5, 1.09), (2.0, 1.03), (2.24, .94)),
    wr=Egri((-2.62, .80), (-.92, .81), (-.8, .665), (-.2, .66), (.42, .64), (1.05, .76), (1.6, .79), (2.24, .72)), wb=Egri((-2.62, .87), (-.92, .885), (0, .885), (1.0, .88), (1.6, .87), (2.24, .80)), wk=Egri((-2.62, .905), (-1.6, .925), (0, .92), (1.2, .925), (1.8, .92), (2.24, .87)),
    on_cam=(1.07, .33), ar_cam=(-.88, -.79), camlar=[(.06, .92), (-.66, -.05)], kapilar=[(0, 1.02), (-.80, 0)], koltuk=(.40, .56, .02), arkasira=-.62, plaka=4, kasa=(-2.60, -1.02))
TIPLER["Panelvan"] = Tip(boy=4.40, dingil=1.38, r=.32, ark=.365, siyah=True, sis=.020, yb=Egri((-2.2, .26), (-1.5, .22), (1.6, .21), (2.1, .25)), ym=Egri((-3, .80), (3, .72)), on=(.20, .55, 3.2, Egri((.2, .72), (.36, .98), (.55, 1), (.75, .93), (.98, .6), (1.2, .45))), arka=(.06, .9, 7, None),
    yc=Egri((-2.10, 1.70), (-2.02, 1.79), (-1.9, 1.82), (-1.0, 1.845), (-.2, 1.84), (.16, 1.80), (.38, 1.70), (1.12, 1.16), (1.22, 1.12), (1.45, 1.075), (1.72, .99), (1.86, .90)),
    yr=Egri((-2.10, 1.66), (-2.02, 1.745), (-1.9, 1.775), (-1.0, 1.795), (-.2, 1.79), (.16, 1.75), (.38, 1.65), (1.12, 1.135), (1.22, 1.095), (1.45, 1.05), (1.72, .965), (1.86, .88)),
    yk=Egri((-2.10, 1.04), (-1.0, 1.05), (0, 1.045), (.9, 1.02), (1.3, .98), (1.6, .90), (1.86, .80)),
    wr=Egri((-2.10, .70), (-1.8, .72), (-.2, .70), (.38, .665), (1.15, .70), (1.5, .69), (1.86, .60)), wb=Egri((-2.10, .85), (-1.5, .865), (0, .865), (1.0, .85), (1.5, .81), (1.86, .70)), wk=Egri((-2.10, .875), (-1.5, .895), (0, .895), (1.0, .895), (1.5, .875), (1.86, .79)),
    on_cam=(1.18, .28), ar_cam=None, camlar=[(.16, 1.00)], kapilar=[(.10, 1.12), (-1.0, .08)], koltuk=(.40, .42, .20), arkasira=None, plaka=5)

# BMW: alçak spor sedan. Uzun kaput, kısa arka, geniş iz, koyu çift kollu jant.
TIPLER["Bmw"] = Tip(boy=4.62, dingil=1.36, r=.345, ark=.392, lw=.27, jant="m", sis=.034, yb=Egri((-2.3, .23), (-1.6, .16), (1.6, .15), (2.2, .165)), ym=Egri((-3, .66), (3, .58)),
    yc=Egri((-2.20, 1.015), (-2.04, 1.055), (-1.70, 1.08), (-1.60, 1.10), (-1.10, 1.29), (-.65, 1.385), (-.20, 1.405), (.14, 1.38), (.34, 1.318), (.98, 1.0), (1.09, .962), (1.45, .925), (1.80, .865), (2.02, .79)),
    yr=Egri((-2.20, .99), (-2.04, 1.03), (-1.70, 1.055), (-1.60, 1.07), (-1.10, 1.25), (-.65, 1.34), (-.20, 1.36), (.14, 1.335), (.34, 1.27), (.98, .975), (1.09, .94), (1.45, .902), (1.80, .842), (2.02, .77)),
    yk=Egri((-2.20, .93), (-1.7, .968), (-1.0, .942), (0, .91), (1.0, .882), (1.45, .855), (1.80, .805), (2.02, .72)),
    wr=Egri((-2.20, .65), (-1.6, .665), (-1.10, .575), (-.2, .585), (.34, .575), (1.0, .70), (1.5, .71), (2.02, .60)), wb=Egri((-2.20, .76), (-1.6, .825), (0, .845), (1.0, .835), (1.5, .815), (2.02, .70)), wk=Egri((-2.20, .83), (-1.7, .905), (-1.0, .915), (0, .898), (1.0, .915), (1.6, .90), (2.02, .81)),
    on_cam=(1.03, .30), ar_cam=(-1.64, -1.05), camlar=[(-.06, .86), (-.90, -.16), (-1.24, -.96)], kapilar=[(-.11, .96), (-1.04, -.11)], koltuk=(.36, .27, -.10), arkasira=-.95, plaka=1)


# ------------------------------------------------------------------ gövde
def govde(ad, q=0):
    t = TIPLER[ad]; ince = q == 0; zl = [t.z0]
    pres = ad in panel.MODELLER
    while zl[-1] < t.z1 - 1e-6: zl.append(min(t.z1, zl[-1] + (.155 if pres else .085, .22, .5)[q]))
    ek = [z for e in (t.yc, t.yk) for z in e.x] if q < 2 else [t.on_cam[0], t.on_cam[1], (t.ar_cam or (t.z0, 0))[0], (t.ar_cam or (0, t.z0 + .1))[1]]; zl = sorted(set(zl) | set(ek)); zl = [z for i, z in enumerate(zl) if i == 0 or z - zl[i - 1] > .03 or z in ek]
    def sekil(v):
        for zc in (t.dingil, -t.dingil): d = np.hypot(v[:, 2] - zc, v[:, 1] - t.r); k = np.exp(-((d - t.ark - .015) / .075) ** 2) * (np.abs(v[:, 0]) > .55) * np.clip((t.r + t.ark + .22 - v[:, 1]) / .1, 0, 1); v[:, 0] += t.sis * k * np.sign(v[:, 0])
        return v
    on, ar = t.on, t.arka
    if pres:
        kesit = lambda z: panel.kesit(t, z, ad == "Spor")
        g = Govde.kesitten(zl, kesit, on=(*on[:3], (6, 4, 2)[q], on[3]),
                           arka=(*ar[:3], (5, 3, 2)[q], ar[3]), sekil=sekil,
                           yay=(2, 1, 1)[q], ara=([1,1,1,1,1,2,1,1] if ince else [1]*8))
    else:
        g = Govde.kesitten(zl, t.kesit, on=(on[0], on[1], on[2], (9, 4, 2)[q], on[3]), arka=(ar[0], ar[1], ar[2], (7, 3, 2)[q], ar[3]), sekil=sekil, yay=(4, 2, 1)[q], ara=[(3, 1, 1)[q], 1, (4, 2, 1)[q], (4, 2, 1)[q], (4, 1, 1)[q], (6, 3, 1)[q]])
    if ince and ad in sokum.PLAN: g.temizle()
    Z1, Z0 = t.z1 + on[0], t.z0 - ar[0]; dg = t.dingil; n = (24 if pres else 36) if ince else 14
    # tekerlek boşlukları ve alt plastik
    alt = [(Z0 - .1, -.1), (Z1 + .1, -.1), (Z1 + .1, t.yb(2) + .085), (Z0 - .1, t.yb(-2) + .085)]; g.kes(alt, "yan", mat="Plastik", esik=.0); g.boya("Siyah", lambda m, nn: nn[:, 1] < -.6)
    for zc in (dg, -dg):
        if t.siyah: g.kes(daire(zc, t.r, t.ark + .05, n), "yan", mat="Plastik", alan=(0, .5, 9), esik=.05)
        elif ince and ad not in panel.MERKEZ: g.kes(daire(zc, t.r, t.ark + .008, n), "yan", mat="Derz", alan=(0, .5, 9), esik=.05)
        g.kes(daire(zc, t.r, t.ark, n), "yan", mat="Bosluk", alan=(0, .45, 9), esik=.02)
    # ---- camlar
    altc, ustc = (lambda z: t.yk(z) + .022), (lambda z: t.yr(z) - .040)
    def yancam(z0, z1, pay=0., r=.05):
        zz = [z for z in np.linspace(z0 + pay, z1 - pay, (8 if pres else 14) if ince else 5) if ustc(z) - altc(z) > 2 * pay + .015]
        if len(zz) < 2: return None
        return yuvarla([(z, altc(z) + pay) for z in zz] + [(z, ustc(z) - pay) for z in zz[::-1]], [r if i in (0, len(zz) - 1, len(zz), 2 * len(zz) - 1) else 0 for i in range(2 * len(zz))], 3)
    zs = [z for c in t.camlar for z in c]; dis = yancam(min(zs) - .03, max(zs) + .035, -.012); g.kes(dis, "yan", mat="SiyahParlak", yalniz="Boya", esik=.15)
    for c in t.camlar:
        k = yancam(*c, .010)
        if k: g.kes(k, "yan", mat="Cam", yalniz=("SiyahParlak", "Boya"), esik=.15)
    def ustcam(z0, z1, pay):
        zz = np.linspace(z0 + pay, z1 - pay, (5 if pres else 8) if ince else 3); w = [t.wr(z) - .025 - pay for z in zz]; return [(0, zz[0])] + list(zip(w, zz)) + [(0, zz[-1])]
    cm = lambda z0, z1: dict(esik=.12)
    a, b = t.on_cam[1], t.on_cam[0]; g.kes(ustcam(a, b, 0), "ust", mat="SiyahParlak", yalniz="Boya", **cm(a, b)); g.kes(ustcam(a, b, .035), "ust", mat="Cam", **cm(a, b))
    if t.ar_cam:
        a, b = t.ar_cam
        if ad == "Pikap": g.kes(yuvarla([(0, 1.24), (.56, 1.24), (.53, 1.55), (0, 1.55)], [0, .05, .05, 0], 3), "arka", mat="Cam", esik=.2, alan=(2, -1.05, -.6))
        else: g.kes(ustcam(a, b, 0), "ust", mat="SiyahParlak", yalniz="Boya", **cm(a, b)); g.kes(ustcam(a, b, .035), "ust", mat="Cam", **cm(a, b))
    AYDIN[ad](g, t, q, Z0, Z1)
    if ince and ad in panel.MERKEZ:
        g.dik()
        g.ada(["FarIc", "FarKoyu", "Stop"])
    elif ince:   # panel aralıkları
        for z0, z1 in t.kapilar:
            y0 = t.yb(0) + .11; us = [(z, ustc(z) + .018) for z in np.linspace(z0, z1, 12)]; us = [(z, max(y, t.yk(z) + .03)) for z, y in us]; d = [(z0, y0 + .02), (z0 + .03, y0), (z1 - .04, y0), (z1, y0 + .06)] + us[::-1]
            if z0 < -dg + t.ark + .1: ye = [(-dg + (t.ark + .035) * math.cos(math.radians(a)), t.r + (t.ark + .035) * math.sin(math.radians(a))) for a in range(0, 91, 15)]; ye = [p for p in ye if p[0] > z0 and p[1] > y0]; d = [(z0, ye[-1][1])] + ye[::-1] + [(ye[0][0] if ye else z0, y0), (z1 - .04, y0), (z1, y0 + .06)] + us[::-1]
            g.derz(d, "yan", .009, yalniz=("Boya", "Plastik", "SiyahParlak"))
        kz = t.on_cam[0] + .02; g.cizgi([(0, kz), (t.wr(kz) * .8, kz - .01), (t.wb(kz) - .045, kz - .06), (t.wb(kz + .4) - .05, kz + .4), (t.wb(t.z1 - .1) - .06, t.z1 - .08)], "ust", .010, yalniz="Boya", esik=.3, alan=(2, kz - .2, 9))
        if ad in sokum.PLAN: g.dik(); g.ada(["FarIc", "FarKoyu", "Stop"])
    return g


# ------------------------------------------------------------------ ışıklar, ızgara, bagaj: araca özel çizgiler
AYDIN = {}
def on_yuz(g, t, q, Z1, far, izgara, alt, aci=38, faryuk=.03):
    detay = t in (TIPLER["Sedan"], TIPLER["Spor"])
    A = dict(alan=(2, .8, 9)); f = yuvarla(iz(aci, far), faryuk, 2 if detay else 3); g.kes(f, aci, mat="FarKoyu", esik=.05)
    if q == 0:
        if not detay:
            g.derz(f, aci, .010, "Derz", esik=.05)
        g.kes(genislet(f, -.014 if detay else -.022), aci, mat="FarIc", esik=.05)
    if izgara: g.kes(yuvarla(izgara, [0] + [.03] * (len(izgara) - 2) + [0], 3), "on", mat="Siyah", esik=.05, **A)
    if alt: g.kes(yuvarla(alt, [0] + [.03] * (len(alt) - 2) + [0], 3), "on", mat="Siyah", esik=.05, **A)
def arka_yuz(g, t, q, stop, aci=142, bagaj=None, yuk=.03):
    detay = t in (TIPLER["Sedan"], TIPLER["Spor"])
    f = yuvarla(iz(aci, stop), yuk, 2 if detay else 3); g.kes(f, aci, mat="Stop", esik=.03)
    if q == 0:
        g.derz(f, aci, .009, "Derz", esik=.03)
        if bagaj and not detay: g.cizgi(bagaj, "arka", .009, yalniz="Boya", esik=.03, alan=(2, -9, -.6))
def sedan(g, t, q, Z0, Z1):
    on_yuz(g, t, q, Z1, [(.37, .70, 2.16), (.38, .765, 2.12), (.80, .835, 1.66), (.83, .765, 1.68), (.74, .675, 2.02)], [(0, .765), (.35, .76), (.31, .62), (0, .605)], [(0, .42), (.56, .42), (.64, .27), (0, .25)])
    arka_yuz(g, t, q, [(.32, .90, -2.28), (.80, .96, -1.86), (.86, .86, -1.88), (.78, .76, -2.14), (.34, .80, -2.31)], bagaj=[(.0, .62), (.52, .62), (.60, .78), (.66, 1.02)])
def hatch(g, t, q, Z0, Z1):
    on_yuz(g, t, q, Z1, [(.36, .68, 1.93), (.42, .79, 1.82), (.74, .90, 1.36), (.80, .80, 1.42), (.70, .66, 1.74)], [(0, .70), (.30, .69), (.28, .60), (0, .59)], [(0, .50), (.46, .49), (.60, .30), (0, .27)])
    arka_yuz(g, t, q, [(.60, 1.00, -1.80), (.80, 1.06, -1.42), (.86, .92, -1.46), (.80, .74, -1.74), (.62, .78, -1.86)], bagaj=[(0, .58), (.52, .58), (.585, .76), (.60, 1.05)])
def suv(g, t, q, Z0, Z1):
    on_yuz(g, t, q, Z1, [(.42, .88, 2.15), (.44, .975, 2.09), (.84, 1.03, 1.68), (.87, .93, 1.72), (.78, .85, 2.02)], [(0, .98), (.40, .97), (.36, .76), (0, .74)], [(0, .62), (.60, .60), (.70, .42), (0, .38)], faryuk=.02)
    arka_yuz(g, t, q, [(.56, 1.16, -2.10), (.86, 1.20, -1.70), (.90, 1.06, -1.74), (.86, .92, -2.02), (.58, .98, -2.15)], bagaj=[(0, .72), (.56, .72), (.64, .90), (.66, 1.18)]); g.kes([(0, .52), (.66, .52), (.72, .62), (0, .64)], "arka", mat="Plastik", esik=.05, alan=(2, -9, -1.7))
def spor(g, t, q, Z0, Z1):
    on_yuz(g, t, q, Z1, [(.42, .555, 2.08), (.56, .625, 1.92), (.80, .69, 1.56), (.81, .625, 1.62), (.70, .53, 1.94)], None, [(0, .40), (.30, .42), (.62, .46), (.70, .24), (0, .18)], faryuk=.02)
    g.kes([(0, .80), (.80, .86), (.82, .78), (.70, .72), (0, .70)], "arka", mat="SiyahParlak", esik=.05, alan=(2, -9, -1.6)); arka_yuz(g, t, q, [(.10, .775, -2.17), (.80, .835, -1.92), (.84, .80, -1.92), (.74, .755, -2.08), (.10, .735, -2.17)], aci=165, bagaj=[(0, .60), (.60, .62), (.70, .74)], yuk=.01); g.kes([(0, .36), (.66, .38), (.74, .20), (0, .16)], "arka", mat="Siyah", esik=.02, alan=(2, -9, -1.8))
def pikap(g, t, q, Z0, Z1):
    on_yuz(g, t, q, Z1, [(.50, .90, 2.38), (.50, 1.06, 2.32), (.86, 1.08, 1.98), (.90, .96, 2.02), (.84, .88, 2.26)], [(0, 1.06), (.48, 1.05), (.44, .80), (0, .78)], [(0, .66), (.62, .66), (.70, .50), (0, .46)], faryuk=.02)
    z0, z1 = t.kasa; g.kes(dik(-.01, z0 + .03, .73, z1), "ust", mat="Kasa", esik=.5); g.gom("Kasa", .44, "Plastik", yon=(0, -1, 0)); g.mat[g.mat == "Kasa"] = "Plastik"; arka_yuz(g, t, q, [(.72, 1.06, -2.68), (.90, 1.06, -2.55), (.91, .78, -2.55), (.74, .78, -2.68)], aci=150, bagaj=[(0, .66), (.69, .66), (.69, 1.10)], yuk=.02)
    g.kes([(0, .46), (.80, .46), (.86, .62), (0, .62)], "arka", mat="Krom", esik=.05, alan=(2, -9, -2.4)); g.boya("Boya", lambda m, n: (n[:, 1] > .5) & (np.abs(m[:, 0]) < .56) & (m[:, 2] > -.75) & (m[:, 2] < .3) & (m[:, 1] > 1.6))
def panelvan(g, t, q, Z0, Z1):
    on_yuz(g, t, q, Z1, [(.40, .74, 2.03), (.44, .90, 1.92), (.78, 1.00, 1.50), (.83, .88, 1.56), (.74, .72, 1.88)], [(0, .82), (.36, .81), (.33, .68), (0, .67)], [(0, .56), (.52, .55), (.64, .36), (0, .32)])
    arka_yuz(g, t, q, [(.78, 1.10, -2.16), (.885, 1.10, -1.99), (.90, .70, -1.99), (.80, .70, -2.17)], aci=140, bagaj=[(.005, .42), (.005, 1.72)], yuk=.02); g.kes([(0, .30), (.80, .30), (.86, .50), (0, .50)], "arka", mat="Plastik", esik=.05, alan=(2, -9, -1.9))
    for x0, x1 in ((.06, .66),): g.kes(yuvarla(dik(x0, 1.18, x1, 1.60), .05, 3), "arka", mat="Cam", esik=.2)
    if q == 0: g.cizgi([(-1.98, 1.28), (-.98, 1.29)], "yan", .012, "Plastik", yalniz="Boya")
# BMW'nin önü: iki böbrek ızgara, onlardan ayrı ince farlar, geniş alt ağız; yanında eğik üç M şeridi
BOBREK = [(.022, .708), (.21, .722), (.262, .655), (.215, .562), (.04, .57)]
def bmw(g, t, q, Z0, Z1):
    on_yuz(g, t, q, Z1, [(.31, .655, 2.22), (.33, .728, 2.16), (.79, .792, 1.72), (.82, .722, 1.74), (.73, .632, 2.06)], None, [(0, .405), (.56, .40), (.70, .21), (0, .19)], faryuk=.02)
    g.kes(yuvarla(BOBREK, .03, 3), "on", mat="Siyah", esik=.05, alan=(2, .8, 9))
    arka_yuz(g, t, q, [(.34, .885, -2.30), (.81, .945, -1.90), (.86, .85, -1.92), (.78, .775, -2.16), (.36, .80, -2.33)], bagaj=[(.0, .60), (.52, .60), (.60, .76), (.66, 1.0)])
    g.kes([(0, .38), (.66, .39), (.74, .20), (0, .17)], "arka", mat="Siyah", esik=.02, alan=(2, -9, -1.8))
    for i, mat in enumerate(("Mavi", "Lacivert", "Kirmizi")):
        z = t.dingil - .66 + i * .062; g.kes([(z, t.yb(0) + .05), (z + .052, t.yb(0) + .05), (z + .235, t.yk(z + .2) - .03), (z + .183, t.yk(z + .2) - .03)], "yan", mat=mat, yalniz="Boya", esik=.02, alan=(0, .5, 9))
AYDIN.update(Sedan=sedan, Hatch=hatch, Suv=suv, Spor=spor, Pikap=pikap, Panelvan=panelvan, Bmw=bmw)


def amblem(c, r, rx=0, don=0):
    """Yuvarlak amblem: koyu halka içinde mavi beyaz dört çeyrek. Disk xy düzleminde durur, rx/don ile yüzeye yatırılır."""
    with yer(*c, don=don, rx=rx):
        silindir((0, 0, -.006), (0, 0, .004), r, "SiyahParlak", n=24)
        silindir((0, 0, .002), (0, 0, .006), r * .80, "Krom", n=24)
        for i, mat in enumerate(("Beyaz", "Mavi", "Beyaz", "Mavi")):
            a = [i * 90 + 90 * j / 6 for j in range(7)]
            levha([(0, 0)] + [(r * .72 * math.cos(math.radians(x)), r * .72 * math.sin(math.radians(x))) for x in a], .004, mat, c=(0, 0, .0075), r=0)


# ------------------------------------------------------------------ küçük parçalar
def tekerlek(t, q=0):
    """Dış yüzü +x. Jant: yildiz (çift kollu 5) ya da kol5 (kalın kollu spor)."""
    r, w = t.r, t.lw; R = r * .70; n = (30, 14, 8)[q]; rot = (0, 0, -90); o = w / 2
    if q: torna([(R, -o), (r, -o + .02), (r, o - .02), (R, o)], "Lastik", n=n, rot=rot); torna([(R * .96, o - .02), (R * .96, o + .008), (R * .84, o + .003), (0, o + .012)], "Jant", n=n, rot=rot); torna([(R * .34, o), (R * .34, o + .014), (0, o + .018)], "JantKoyu", n=6, rot=rot); return   # torna uçları kapatır, jant kapağın önünde durmalı
    torna([(R - .01, -o), (r - .028, -o), (r - .008, -o + .014), (r, -o + .035), (r, o - .035), (r - .008, o - .014), (r - .028, o), (R + .012, o), (R, o - .008), (R - .01, -o)], "Lastik", n=n, rot=rot); torna([(R + .002, o - .006), (R - .004, o + .001), (R - .014, o - .004), (R - .022, o - .03), (R - .03, -o + .03), (R, -o + .01), (R + .002, o - .006)], "Jant", n=n, rot=rot)
    torna([(0, o - .085), (R * .80, o - .085), (R * .80, o - .10), (0, o - .10)], "Disk", n=20, rot=rot); torna([(0, -o + .03), (R - .02, -o + .03), (R - .02, -o + .02)], "Siyah", n=16, rot=rot); kutu((o - .085, 0, R * .62), (.05, .20, .09), "Mavi" if t.jant == "m" else "Kirmizi" if t.jant == "kol5" else "Metal", r=.01)
    torna([(R * .27, o - .06), (R * .27, o - .012), (R * .20, o - .004), (R * .17, o - .010), (0, o - .008)], "Jant", n=18, rot=rot); torna([(R * .16, o - .010), (R * .15, o - .003), (0, o - .002)], "JantKoyu", n=14, rot=rot)
    if t.jant == "m": amblem((o + .002, 0, 0), R * .17, don=90)
    for i in range(5):
        a = i / 5 * 360
        with yer(0, 0, 0, rx=a):
            if t.jant == "m": [levha([(R * .18, -.014 + s * .026), (R * .975, -.012 + s * .066), (R * .975, .012 + s * .066), (R * .18, .014 + s * .026)], .028, "JantKoyu", c=(o - .026, 0, 0), rot=(0, 90, 90), r=.004) for s in (-1, 1)]
            elif t.jant == "kol5": levha([(R * .16, -.045), (R * .97, -.062), (R * .97, .062), (R * .16, .045)], .034, "JantKoyu", c=(o - .032, 0, 0), rot=(0, 90, 90), r=.007)
            else: [levha([(R * .18, -.018 + s * .024), (R * .975, -.017 + s * .058), (R * .975, .017 + s * .058), (R * .18, .018 + s * .024)], .026, "Jant", c=(o - .026, 0, 0), rot=(0, 90, 90), r=.005) for s in (-1, 1)]
        b = math.radians(a + 36); silindir((o - .02, math.cos(b) * R * .215, math.sin(b) * R * .215), (o - .004, math.cos(b) * R * .215, math.sin(b) * R * .215), .009, "Metal", n=6)


def direksiyon(R=.185):
    n = 24; boru([(R * math.cos(i / n * math.tau), 0, R * math.sin(i / n * math.tau)) for i in range(n)], .0145, "Siyah", n=7, ara=1, kapali=True); torna([(0, -.04), (.05, -.035), (.062, -.005), (.05, .010), (0, .014)], "Plastik", n=14)
    for a in (0, 180, 270): a = math.radians(a); kx = abs(math.cos(a)) > .5; kutu((math.cos(a) * R * .55, -.008, math.sin(a) * R * .55), (R * .95 if kx else .035, .014, .035 if kx else R * .95), "Plastik", r=.005)


def ekler(ad, g, t, q, ayir=None):
    """ayir(parça adı): içinde eklenenler sökülen parçaya gider (sokum.py), verilmezse gövdede kalır."""
    if q and ad == "Spor":
        kutu((0,1.119,-2.02), (1.46,.025,.21), "SiyahParlak", r=0)
        for s in (-1,1):
            kutu((s*.52,1.05,-2),(.03,.14,.1),"Siyah",r=0)
    if q > 1: return
    if ad in panel.MODELLER and q == 1:
        panel.ekler(ad, g, t, None, FARX[ad], orta=True)
    if ad in panel.MODELLER and q == 0:
        panel.ekler(ad, g, t, ayir, FARX[ad])
        if ad in panel.MERKEZ:
            return
    sokuk = ayir is not None; ayir = ayir or (lambda a: nullcontext())
    Z1, Z0 = t.z1 + t.on[0], t.z0 - t.arka[0]; yuz = lambda x, y, s=1: g.isin((x, y, 9 * s), (0, 0, -s))
    # tekerlek yuvası
    for zc in () if sokuk else (t.dingil, -t.dingil):
        for s in (-1, 1): kutu((s * .50, t.r + .10, zc), (.10, t.r * 1.7, t.r * 2.3), "Siyah", r=0)
    kutu((0, t.yb(0) + .06, 0), (1.3, .08, t.dingil * 2 - .2), "Siyah", r=0)
    az = t.on_cam[0] - .14
    for s in () if ad in panel.MODELLER else (-1, 1):   # aynalar
        y = t.yk(az) + .055; x = t.wb(az)
        with ayir("AynaSag" if s > 0 else "AynaSol"): kutu((s * (x + .03), y - .012, az), (.09, .03, .05), "Siyah", r=.008); kutu((s * (x + .130), y + .05, az + .01), (.205, .135, .105), "Boya", r=.045, seg=3, rot=(0, s * 12, 0)); kutu((s * (x + .118), y + .05, az - .044), (.165, .098, .012), "Ayna", r=.004, rot=(0, s * 12, 0))
        for i, (z0, z1) in enumerate(t.kapilar):
            h, n_ = g.isin((s * 3, t.yk(z0 + .1) - .105, z0 + .13), (-s, 0, 0))
            with ayir(sokum.KAPILAR[i][s < 0]): kutu(h + np.array([s * .010, 0, 0]), (.022, .026, .17), "Boya", r=.010) if ad not in ("Pikap",) else kutu(h + np.array([s * .010, 0, 0]), (.022, .03, .17), "Siyah", r=.010)
    pl = t.plaka; yp = dict(Spor=.33, Suv=.70, Pikap=.60, Panelvan=.60, Bmw=.475).get(ad, .50); h, _ = yuz(0, yp)
    with ayir("TamponOn"): cikartma(f"plaka{pl}", (0, yp, h[2] + .008), .48, 0, boy=.11)
    ya = dict(Sedan=.74, Hatch=.68, Suv=.84, Spor=.50, Pikap=.54, Panelvan=.62, Bmw=.66)[ad]; h, _ = yuz(0, ya, -1)
    with ayir("Bagaj" if ad == "Sedan" else "TamponArka"): cikartma(f"plaka{pl}a", (0, ya, h[2] - .008), .48, 180, boy=.11)
    if q: return
    if ad == "Bmw": bmw_yuzu(g, t, yuz, ayir)
    # silecek, egzoz, anten
    zb = t.on_cam[0] - .02
    for x in (-.52, .10): h, n_ = g.isin((x, 3, zb - .02), (0, -1, 0)); h2, n2 = g.isin((x + .46, 3, zb - .14), (0, -1, 0)); boru([h + n_ * .012, (h + h2) / 2 + n_ * .03, h2 + n2 * .014], .007, "Siyah", n=5, ara=2)
    if ad == "Bmw":
        ez = .45 if sokuk else .12
        for x in (-.52, -.405, .405, .52):   # dört egzoz ağzı
            silindir((x, t.yb(-2) + .055, Z0 + ez), (x, t.yb(-2) + .055, Z0 - .012), .048, "Krom", n=14); silindir((x, t.yb(-2) + .055, Z0 - .006), (x, t.yb(-2) + .055, Z0 - .016), .033, "Derz", n=14)
        with ayir("Bagaj"):   # bagaj dudağındaki küçük rüzgârlık
            nk = [g.isin((x, 3, t.z0 + .10), (0, -1, 0))[0] + np.array([0, .022, -.01]) for x in np.linspace(-.66, .66, 9)]; boru(nk, .020, "SiyahParlak", n=7, ara=2)
    if ad == "Suv":
        for s in (-1, 1): boru([(s * .60, 1.67, .10), (s * .60, 1.735, -.05), (s * .60, 1.75, -.7), (s * .59, 1.72, -1.4), (s * .585, 1.65, -1.52)], .017, "Krom", n=7, ara=3)
    if ad == "Pikap":
        boru([(-.70, 1.10, -1.16), (-.66, 1.55, -1.18), (-.50, 1.70, -1.18), (.50, 1.70, -1.18), (.66, 1.55, -1.18), (.70, 1.10, -1.16)], .032, "Siyah", n=9, ara=3); [boru([(s * .60, 1.64, -1.18), (s * .72, 1.12, -1.75)], .025, "Siyah", n=8, ara=1) for s in (-1, 1)]; [kutu((s * .90, .42, 0), (.12, .045, 1.75), "Siyah", r=.015) for s in (-1, 1)]
    if ad == "Hatch": top((0, t.yc(-1.0) + .012, -1.12), (.022, .035, .075), "Boya", n=10)


FARX = dict(Bmw=(.655, .710, .046, .50, .692), Sedan=(.64, .745, .036, .52, .728), Hatch=(.59, .765, .048, .47, .72), Suv=(.68, .945, .050, .54, .915), Spor=(.64, .605, .036, .53, .575), Pikap=(.74, .985, .056, .60, .975), Panelvan=(.61, .845, .054, .49, .80))


def bmw_yuzu(g, t, yuz, ayir):
    """Böbrek ızgaranın krom çerçevesi ve dikmeleri, dört halka far, kaputta ve bagajda amblem."""
    for s in (-1, 1):
        cok = yuvarla(BOBREK, .03, 3); nk = [yuz(s * x, y)[0] + np.array([0, 0, .006]) for x, y in cok]
        with ayir("TamponOn"):
            boru(nk, .011, "Krom", n=7, ara=1, kapali=True)
            for x in (.066, .112, .158, .204): boru([yuz(s * x, y)[0] + np.array([0, 0, .004]) for y in (.585, .64, .695)], .0065, "Metal", n=5, ara=3)
        for x, y in (FARX["Bmw"][:2], FARX["Bmw"][3:]):   # melek gözleri
            h, n_ = yuz(s * x, y); d = math.degrees(math.atan2(n_[0], n_[2])); r = FARX["Bmw"][2]; ex = np.array(n_); yan_ = np.cross((0, 1, 0), ex); yan_ /= np.linalg.norm(yan_); ust_ = np.cross(ex, yan_)
            with ayir("TamponOn"):
                top(h + ex * .001, (r * .74, r * .74, .014), "FarMercek", n=14, rot=(0, d, 0))
                boru([h + ex * .012 + (yan_ * math.cos(i / 14 * math.tau) + ust_ * math.sin(i / 14 * math.tau)) * r for i in range(14)], .0085, "FarCam", n=6, ara=1, kapali=True)
    h, n_ = g.isin((0, 3, t.z1 - .10), (0, -1, 0))
    with ayir("Kaput"): amblem(h + n_ * .006, .068, rx=math.degrees(math.atan2(n_[2], n_[1])) - 90)
    h, n_ = yuz(0, .80, -1)
    with ayir("Bagaj"): amblem(h + n_ * .008, .062, don=180)


def ic(ad, t, sokuk=False):
    """Sade kabin: camdan bakınca dolu dursun yeter."""
    def kutu(*args, **kw):
        kaporta.kutu(*args, seg=1 if ad in panel.MODELLER else 2, **kw)
    sx, sy, sz = t.koltuk; tb = t.yb(0) + .10; w = t.wk(0) - .10; z1 = t.on_cam[0] - .02; z0 = (t.ar_cam or (-2.0, 0))[0] + .12 if ad != "Pikap" else -.80; kutu((0, tb, (z1 + z0) / 2), (w * 2, .04, z1 - z0), "IcKaplama", r=0)
    if sokuk: a, b = z0 + .13, min(z for k in t.kapilar for z in k); [kutu((s * (w - .012), (tb + t.yk(0)) / 2, (a + b) / 2), (.03, t.yk(0) - tb - .05, b - a), "IcKaplama", r=0) for s in (-1, 1)]   # kapı yeri açık
    else: [kutu((s * (w - .012), (tb + t.yk(0)) / 2, (z1 + z0) / 2 - .02), (.03, t.yk(0) - tb - .05, z1 - z0 - .30), "IcKaplama", r=0) for s in (-1, 1)]
    yk = t.yk(z1 - .3); kutu((0, yk - .11, z1 - .30), (w * 2 - .02, .24, .46), "Plastik", r=.06); kutu((sx, yk + .015, z1 - .42), (.36, .10, .16), "Plastik", r=.035); kutu((0, yk - .09, z1 - .535), (.24, .15, .012), "Ekran", r=.005); kutu((0, tb + .16, sz + .28), (.20, .28, .9), "Plastik", r=.04)
    def koltuk(x, z, g=.48):
        with yer(x, sy, z): kutu((0, .12, .02), (g, .17, .50), "Doseme", r=.06); kutu((0, .43, -.25), (g, .60, .13), "Doseme", r=.055, rot=(-14, 0, 0)); kutu((0, .79, -.345), (.25, .17, .09), "Doseme", r=.04, rot=(-10, 0, 0)); kutu((0, .43, -.18), (g * .55, .5, .02), "DosemeKoyu", r=.008, rot=(-14, 0, 0))
    koltuk(sx, sz); koltuk(-sx, sz)
    if t.arkasira: kutu((0, sy + .10, t.arkasira + .02), (w * 2 - .12, .18, .46), "Doseme", r=.05); kutu((0, sy + .40, t.arkasira - .22), (w * 2 - .12, .56, .12), "Doseme", r=.05, rot=(-16, 0, 0))
    if ad == "Panelvan": kutu((0, .98, -.14), (1.32, 1.45, .03), "PlastikAcik", r=0)
    if ad in ("Sedan", "Spor", "Bmw"): z = t.ar_cam[0] + .22; kutu((0, t.yk(z) - .03, z), (w * 2 - .1, .03, .5), "IcKaplama", r=0)


def astar(ad, t, T):
    """Kabinin iç yüzü: tavan, direkler ve kapı içleri. Sade gövdenin içe alınmış, ters çevrilmiş kopyası."""
    KAL[0] = 1; g = govde(ad, 1); g.aynala(); KAL[0] = 0; m = g.v[g.f].mean(1); k = ~np.isin(g.mat, ["Cam", "Bosluk"]) & (m[:, 2] < t.on_cam[0] + .02) & (m[:, 2] > (t.ar_cam[0] if t.ar_cam and ad != "Pikap" else -.86 if ad == "Pikap" else t.z0)) & (m[:, 1] > t.yb(0) + .12) & (np.abs(m[:, 0]) < 3); f = g.f[k]; V = g.v[f] - g.n[f] * .028; N = -g.n[f]; T.ucgen(V[:, ::-1], N[:, ::-1], ["IcKaplama"] * len(V))


BOL = .14   # ezilen sacda en uzun kenar


def uret(ad):
    t = TIPLER[ad]
    pres = ad in panel.MODELLER
    bol = .22 if pres else BOL
    for q in (0, 1, 2):
        KAL[0] = q; g = govde(ad, q); T = Toplayici()
        if q == 0:   # ışık kopyaları
            if pres:
                # Önden ışınla yerleşen mercekler için XY izdüşümü kapalı kalsın.
                g.gom("FarIc", .017, "SiyahParlak", yon=(0, 0, -1))
            for i, (mt, o_) in enumerate((("StopIsik", "Stop"),)): V, N = g.parilti(["Stop"]); k = Toplayici(mt); k.ucgen(V, N, ["Stop"] * len(V)); V[:, :, 0] *= 1; e = np.array([-1, 1, 1]); k.ucgen((V * e)[:, ::-1], (N * e)[:, ::-1], ["Stop"] * len(V)); k.bitir(f"{ad}_{o_}")
        g.gom("Cam", .006) if q == 0 else None; sok = q == 0 and ad in sokum.PLAN
        if sok: sokum.isaretle(ad, g, t)
        g.aynala(); ayir = {}
        if sok:   # kopabilen parçalar ayrı nesne
            sokum.yanlar(g)
            if pres:
                g.mat[g.mat == "FarKoyu"] = "SiyahParlak"
                g.mat[g.mat == "FarIc"] = "FarKoyu"
                panel.aralik(g)
            sokum.kalinlik(g, t, pres)
            A = sokum.adlar(g); K = {a: Toplayici().govde(g, a) for a in A} | dict(AynaSag=Toplayici(), AynaSol=Toplayici()); ayir = dict(ayir=lambda a: ayri(K[a]))
            for i, (z0, z1) in enumerate(t.kapilar):
                for a, s in zip(sokum.KAPILAR[i], (1, -1)):
                    with ayri(K[a]): kutu((s * (t.wk(z1) - .11), t.yk(0) - .10, (z0 + z1) / 2 - .02), (.06, .05, min(.55, z1 - z0 - .3)), "Plastik", r=0 if pres else .015)
        elif q == 0:   # şoför kapısı (sağda) ayrı parça
            z0, z1 = t.kapilar[0]; y0 = t.yb(0) + .11; us = [(z, max(t.yr(z) - .022, t.yk(z) + .03)) for z in np.linspace(z0, z1, 12)]; d = [(z0, y0 + .02), (z0 + .03, y0), (z1 - .04, y0), (z1, y0 + .06)] + us[::-1]
            g.kes(d, "sag", parca="Kapi", esik=.02, alan=(0, .3, 9))   # alan: öbür yandaki ters üçgenleri alma
            for i, w_ in enumerate(g.duvar):
                m = w_[0].mean(0)
                if m[0] > .3 and kaporta._icinde(np.array(d), np.array([[m[2], m[1]]]))[0]: g.duvar[i] = (w_[0], w_[1], w_[2], "Kapi")
            g.dudak("Kapi", .06)
            g.kalinlastir("Kapi", .05)
            piv = (t.wk(z1) - .04, 0, z1 - .02)
            k = Toplayici().govde(g, "Kapi")
            if ad in panel.STANDART:
                with ayri(k):
                    panel.kapi(g, t, 1, 0, False)
                    panel.ayna(t, 1, False)
            k.tasi(piv)
            kutu((-.07, t.yk(0) - .10, (z0 - z1) / 2), (.06, .05, .55), "Plastik", r=.015)
            k.parcalar().bitir(f"{ad}_Kapi")
            nokta("Kapi", *piv)
        if (ad in panel.STANDART and q == 0) or (pres and q == 1):
            g.mat[g.mat == "FarKoyu"] = "SiyahParlak"
            g.mat[g.mat == "FarIc"] = "FarKoyu"
        T.govde(g); ekler(ad, g, t, q, **ayir)
        if sok:
            piv = sokum.pivotlar(ad, t, g, {a: k.orta() for a, k in K.items()})
            if pres:
                piv.update(panel.MERKEZ[ad])
            for a, k in K.items():
                k.tasi(piv[a]).bitir(f"{ad}_{a}", bol=bol, sade=2.1 if pres else .9)
            nokta("Kapi", *piv["Kapi"])
        if q == 0:
            sokum.dolgu(ad, g, t, T, govde) if sok else astar(ad, t, T)
            ic(ad, t, sok)
            T.parcalar()
            fi = Toplayici("FarIsik")
            for s in (-1, 1):
                for x, y in (FARX[ad][:2], FARX[ad][3:]): h, n_ = g.isin((s * x, y, 9), (0, 0, -1)); r = FARX[ad][2] * .82; top(h + n_ * .010, (r, r, .020), "FarCam", n=7 if pres else 12, rot=(0, math.degrees(math.atan2(n_[0], n_[2])), 0))
            fi.parcalar().bitir(f"{ad}_Far")
        else:
            for s in (-1, 1):
                for z in (t.dingil, -t.dingil):
                    if pres and q == 1:
                        panel.orta_teker(t, s, z, ad == "Spor")
                    else:
                        with yer(s * (t.wk(z) - t.lw / 2 - .005), t.r, z, don=0 if s > 0 else 180): tekerlek(t, q)
            T.parcalar()
        T.bitir(ad + ("", "_L1", "_L2")[q], opak=q > 0, sade=(2.1 if pres else .9, 3, 8)[q], bol=bol if sok else None)
    KAL[0] = 0
    if ad == "Sedan":   # taksi eki
        g = govde(ad, 1); g.aynala(); T = Toplayici(); y = t.yc(-.25); kutu((0, y + .02, -.25), (.52, .03, .15), "Siyah", r=.008); kutu((0, y + .095, -.25), (.46, .125, .12), "Sari", r=.03); cikartma("taksi", (0, y + .095, -.187), .38, 0, boy=.10); cikartma("taksi", (0, y + .095, -.313), .38, 180, boy=.10); T.parcalar(); [sar(T, g, "taksi", (-.05, .60), .62, k) for k in ("sag", "sol")]; T.bitir("Sedan_Taksi")
    if ad == "Suv":   # DAÜ Güvenlik eki
        g = govde(ad, 1); g.aynala(); T = Toplayici(); y = t.yc(-.2); kutu((0, y + .035, -.2), (1.08, .03, .20), "Siyah", r=.01); [kutu((s_ * .35, y + .095, -.2), (.38, .095, .22), "Mavi" if s_ < 0 else "Kirmizi", r=.03) for s_ in (-1, 1)]; kutu((0, y + .085, -.2), (.30, .08, .18), "Metal", r=.015); T.parcalar(); [sar(T, g, "guvenlik", (-.05, .72), 1.55, k, nx=14) for k in ("sag", "sol")]; sar(T, g, "guvenlikb", (0, 1.085), .70, "arka", nx=18, ny=8, pay=.012); [sar(T, g, "logo", (-1.62, .98), .26, k, nx=4) for k in ("sag", "sol")]; T.bitir("Suv_Guvenlik")
    if pres:
        panel.jant(t, ad == "Spor")
    else:
        tekerlek(t)
    Toplayici().parcalar().bitir(ad + "_Teker")
    panel.direksiyon() if pres else direksiyon()
    Toplayici().parcalar().bitir(ad + "_Direksiyon")
    for i, (sx, z) in enumerate(((-1, t.dingil), (1, t.dingil), (-1, -t.dingil), (1, -t.dingil))): nokta(f"Teker{i}", sx * (t.wk(z) - t.lw / 2 - .005), t.r, z)
    x, y, z = t.koltuk; dz = z + .44; nokta("Direksiyon", x, y + .53, dz); nokta("Surucu", x, y, z); nokta("Goz", x, y + .80, z - .02); w = t.wk(0); nokta("Inis", w + .55, .1, z + .1); nokta("InisSag", -w - .55, .1, z + .1); nokta("Egzoz", -.48, t.yb(-2) + .035, t.z0 - t.arka[0]); fx, fy = FARX[ad][:2]; nokta("FarSol", -fx, fy, t.z1 + .15); nokta("FarSag", fx, fy, t.z1 + .15)
    if ad in sokum.PLAN: [nokta("Parca_" + a, *p) for a, p in piv.items() if a != "Kapi"]
    return t, (x, y + .53, dz)


if __name__ == "__main__":
    import onizle
    A = sys.argv[sys.argv.index("--") + 1:]; ad = A[1]; t, dr = uret(ad); gizli = ("_L1", "_L2", "_Teker", "_Direksiyon", "_Far", "_Stop")
    for o in P.nesneler: o.hide_render = o.name.endswith(gizli)
    def kopya(n, p, don=(0, 0, 0)): o = bpy.data.objects[n].copy(); o.hide_render = False; o.location = (-p[0], -p[2], p[1]); o.rotation_euler = don; bpy.context.collection.objects.link(o)
    for a, x, y, z, r in P.noktalar:
        if a.startswith("Teker"): kopya(ad + "_Teker", (x, y, z), (0, 0, 0 if x > 0 else math.pi))
        if a == "Kapi" or a.startswith("Parca_"): bpy.data.objects[ad + "_" + a.replace("Parca_", "")].location = (-x, -z, y)
    if len(A) < 3: [setattr(o, "hide_render", True) for o in P.nesneler if o.name.endswith(("_Taksi", "_Guvenlik"))]
    kopya(ad + "_Direksiyon", dr, (math.radians(-62), 0, 0)); b = dict(Bmw=(.012, .09, .36), Sedan=(.42, .44, .47), Hatch=(.02, .13, .42), Suv=(.35, .02, .02), Spor=(.85, .22, .01), Pikap=(.75, .76, .78), Panelvan=(.80, .81, .82))[ad]; b = (.95, .55, .02) if len(A) > 2 and ad == "Sedan" else (.85, .86, .87) if len(A) > 2 else b
    onizle.resim(A[0], [(-35, 12, 6.6, (0, .65, .1), 42), (90, 3, 7.4, (0, .72, 0), 42), (140, 14, 6.6, (0, .65, 0), 42), (0, 8, 6.2, (0, .65, .5), 42)], boya=b, en=800, boy=450)
