"""KAOS karakteri: yontulmuş gövde ve giysiler, parmaklı iskelet, deri ağırlıkları, doku.
Çalıştır: blender -b -P ArtSource/kaos_karakter.py -- <çıktı klasörü> [onizle]
"""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yontu import *

args = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- Renkler
COLORS = {  # renk, pürüz, metal, ışıma
    "Kask": ((.86, .80, .68), .32, 0, 0), "Vizor": ((.012, .016, .030), .06, 0, 0), "Goz": ((.10, 1.0, .85), .4, 0, 1),
    "Koyu": ((.030, .033, .045), .62, 0, 0), "Mont": ((.90, .205, .045), .52, 0, 0), "Triko": ((.040, .046, .070), .85, 0, 0),
    "Pantolon": ((.065, .095, .165), .82, 0, 0), "Cep": ((.050, .075, .135), .82, 0, 0), "Krem": ((.84, .77, .64), .55, 0, 0),
    "Eldiven": ((.050, .055, .075), .62, 0, 0), "Turuncu": ((1.0, .42, .03), .42, 0, 0), "Ayakkabi": ((.80, .10, .055), .48, 0, 0),
    "Canta": ((.13, .30, .32), .68, 0, 0), "Metal": ((.36, .38, .42), .3, .8, 0), "Taban": ((.88, .84, .76), .6, 0, 0),
}
mats = {}
for n, (c, r, me, em) in COLORS.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; m.diffuse_color = (*c, 1); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
    if em: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 1.6
    mats[n] = m

# ---------------------------------------------------------------- İskelet (sağ taraf, sol aynası)
SH, EL, WR = (.158, -.005, 1.330), (.385, -.012, 1.330), (.612, -.005, 1.330)
HIP, KNEE, ANK, BALL, TOE = (.088, 0, .860), (.092, .004, .480), (.092, -.020, .105), (.093, .095, .025), (.093, .175, .025)
CENTER = {"pelvis": ((0, 0, .890), (0, 0, .985)), "spine_01": ((0, 0, .985), (0, .004, 1.090)), "spine_02": ((0, .004, 1.090), (0, 0, 1.205)),
          "spine_03": ((0, 0, 1.205), (0, -.008, 1.385)), "neck_01": ((0, -.008, 1.385), (0, 0, 1.455)), "Head": ((0, 0, 1.455), (0, 0, 1.78))}
FINGERS = {"index": (.0335, .038, .029, .026), "middle": (.0115, .041, .032, .027), "ring": (-.0110, .038, .030, .026), "pinky": (-.0330, .031, .024, .023)}
SIDE = {"clavicle": ((.025, .01, 1.345), SH), "upperarm": (SH, EL), "lowerarm": (EL, WR), "hand": (WR, (.705, 0, 1.330)),
        "thigh": (HIP, KNEE), "calf": (KNEE, ANK), "foot": (ANK, BALL), "ball": (BALL, TOE)}
for f, (y, a, b, c) in FINGERS.items():
    x = {"index": .712, "middle": .716, "ring": .712, "pinky": .702}[f]
    for i, l in enumerate((a, b, c)):
        SIDE[f"{f}_0{i + 1}"] = ((x, y, 1.331), (x + l, y * 1.03, 1.331)); x += l
THUMB = [(.640, .026, 1.322), (.668, .055, 1.312), (.696, .076, 1.306), (.722, .091, 1.302)]
for i in range(3): SIDE[f"thumb_0{i + 1}"] = (THUMB[i], THUMB[i + 1])

# ---------------------------------------------------------------- Yüzeyler
def torso(P):
    """Montun düz gövdesi. Kayış, fermuar ve ceplerin oturduğu yüzey de budur."""
    return column(P, [(.86, .150, .118, 0), (.93, .163, .130, 0), (1.02, .172, .140, .004), (1.12, .178, .146, .006), (1.22, .186, .144, .002),
                      (1.30, .184, .130, -.004), (1.36, .148, .110, -.008), (1.41, .100, .090, -.008), (1.46, .086, .082, -.006)])


def sleeve(P, bands=True):
    x = P[..., 0]; d = tube(P, [(.120, 0, 1.322, .080), (.200, -.002, 1.330, .076), (.300, -.008, 1.331, .070), (.385, -.012, 1.330, .067), (.480, -.009, 1.330, .064), (.575, -.005, 1.330, .058)], 4)
    if bands: d = d - .0165 * (quilt((x - .108) / .0765, .42) - .55) * smooth(.60, .56, x)
    # Dirsek içi ve koltuk altı kırışıkları
    return d - .0022 * wrinkle(P, 3, 60) * smooth(.13, .09, np.abs(x - .385))


def jacket(P):
    Q = mirror(P); z = P[..., 2]; body = torso(P)
    body = body - .0185 * (quilt((z - .948) / .0805, .42) - .55) * smooth(1.40, 1.35, z) - .0016 * wrinkle(P, 7, 48)
    d = smin(body, sleeve(Q), .055)
    d = smax(d, .948 - z, .018); d = smax(d, z - 1.392, .02)
    return smax(d, Q[..., 0] - .578, .016)


def collar(P):
    z = P[..., 2]; y = P[..., 1]; k = column(P, [(1.34, .104, .100, -.006), (1.40, .100, .096, -.004), (1.44, .106, .102, .000), (1.50, .114, .110, .004)])
    top = 1.462 - .10 * (y + .01) * smooth(-.02, .12, y); d = np.abs(k + .004) - .0135 - .004 * quilt((z - 1.372) / .046)
    d = smax(smax(d, z - top, .016), 1.365 - z, .012); gap = .010 + .16 * np.maximum(z - 1.40, 0)
    return smax(d, np.where(y > 0, gap - np.abs(P[..., 0]), -9), .008)


def ribs(P, u, amp=.0022): return amp * np.cos(u)


def hem(P):
    ang = np.arctan2(P[..., 1], P[..., 0]); d = torso(P) - .006 - ribs(P, ang * 58)
    return smax(np.abs(P[..., 2] - .932) - .024, d, .012)


def cuff(P):
    q = P - V(.592, -.005, 1.330); ang = np.arctan2(q[..., 1], q[..., 2]); r = np.sqrt(q[..., 1] ** 2 + q[..., 2] ** 2)
    return smax(np.abs(q[..., 0]) - .022, r - .0475 - ribs(P, ang * 26, .0018), .010)


def zipper(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = torso(P) - .0125 - .0012 * np.cos(z * 780)
    return smax(smax(d, np.abs(x) - .0062, .003), np.where(y > 0, np.abs(z - 1.155) - .225, 9), .004)


def placket(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    return smax(smax(torso(P) - .0095, np.abs(x) - .0175, .006), np.where(y > 0, np.abs(z - 1.160) - .222, 9), .006)


LEG = [(.082, -.004, .87, .088), (.094, .002, .74, .092), (.099, .008, .60, .082), (.097, .012, .485, .072), (.099, -.004, .36, .077), (.098, -.012, .25, .077), (.094, -.016, .175, .057)]


def pants(P):
    Q = mirror(P); z = P[..., 2]
    hips = smax(column(P, [(.70, .150, .120, -.004), (.80, .160, .128, -.008), (.88, .158, .126, -.004), (.96, .150, .118, 0)]), .795 - z, .05)
    leg = tube(Q, LEG, 5)
    bunch = quilt((z - .170 + .014 * np.sin(Q[..., 1] * 34 + Q[..., 0] * 20)) / .046, .7) * smooth(.34, .20, z) * .0120
    knee = quilt((z - .455 + .05 * Q[..., 1]) / .034, .8) * smooth(.085, .03, np.abs(z - .488)) * smooth(.02, -.04, Q[..., 1]) * .010
    leg = leg - bunch - knee - .0050 * wrinkle(Q, 11, 34)
    d = smin(hips - .002 * wrinkle(Q, 5, 30), leg, .035); seam = np.exp(-((Q[..., 1] - .002) / .0035) ** 2) * smooth(.10, .13, Q[..., 0]) * .0018
    return smax(smax(d + seam, z - .955, .01), .163 - z, .010)


def leg_plain(Q): return tube(Q, LEG, 5)


def pocket(Q):
    z, y = Q[..., 2], Q[..., 1]; out = np.where(Q[..., 0] > .10, -9, 9)
    d = smax(leg_plain(Q) - .019, box(Q, (.17, -.004, .645), (.09, .054, .070), .014), .012); return np.maximum(d, out)
def flap(Q):
    out = np.where(Q[..., 0] > .10, -9, 9); return np.maximum(smax(leg_plain(Q) - .0255, box(Q, (.17, -.004, .702), (.09, .059, .021), .010), .008), out)
def kneepad(Q):
    d = smax(leg_plain(Q) - .0125 - .0035 * smooth(.03, .02, np.abs(Q[..., 2] - .492)), box(Q, (.095, .09, .492), (.050, .055, .064), .026), .012); return d
def ankle_cuff(Q):
    q = Q - V(.094, -.017, .160); ang = np.arctan2(q[..., 1], q[..., 0]); return smax(np.abs(q[..., 2]) - .024, np.sqrt(q[..., 0] ** 2 + q[..., 1] ** 2) - .0535 - ribs(Q, ang * 30, .0016), .010)


# Ayakkabı
def outline(Q, grow=0):
    F = Q.copy(); F[..., 2] = 0
    return tube(F, [(.090, -.062, 0, .040 + grow), (.089, -.010, 0, .0405 + grow), (.092, .055, 0, .046 + grow), (.095, .115, 0, .050 + grow), (.092, .150, 0, .043 + grow)], 5)
def sole(Q):
    y, z = Q[..., 1], Q[..., 2]; spring = .020 * smooth(.10, .21, y) ** 1.5; top = .046 + .012 * smooth(.02, -.09, y) + .010 * smooth(.12, .20, y)
    d = outline(Q, .0065) + .0030 * np.exp(-((z - spring - .021) / .0035) ** 2);
    return smax(smax(d, z - top, .010), spring - z, .008)
def upper_base(Q):
    vamp = tube(Q, [(.093, -.045, .085, .049), (.092, .005, .092, .050), (.092, .060, .072, .049), (.094, .110, .056, .046), (.093, .140, .050, .038)], 5)
    ank = tube(Q, [(.093, -.030, .07, .050), (.094, -.024, .148, .0555)], 1); return smin(vamp, ank, .045)
def upper(Q):
    z = Q[..., 2]; y = Q[..., 1]; lip = .145 - .020 * smooth(-.045, .03, y); d = upper_base(Q)
    d = smax(d, outline(Q, .000), .010); return smax(smax(d, z - lip, .012), .030 - z, .004)
def toecap(Q):
    return smax(smax(smax(upper_base(Q) - .0035, outline(Q, .0035), .010), .118 - Q[..., 1] + .5 * np.maximum(Q[..., 2] - .06, 0), .004), .03 - Q[..., 2], .004)
def heelcap(Q):
    return smax(smax(smax(upper_base(Q) - .0035, outline(Q, .0035), .010), Q[..., 1] + .052 - .35 * (Q[..., 2] - .08), .004), np.maximum(.03 - Q[..., 2], Q[..., 2] - .118), .006)
def stripe(Q):
    y, z = Q[..., 1], Q[..., 2]; u = np.abs((y - .012) - .55 * (z - .075)); two = np.minimum(np.abs(u - .013) - .0062, 9)
    return smax(smax(smax(upper_base(Q) - .0030, outline(Q, .0030), .010), two, .003), np.maximum(.03 - z, z - .098), .003)
def tongue(Q):
    d = box(Q, (.093, .022, .130), (.024, .009, .034), .009, rot=[[1, 0, 0], [0, math.cos(.62), math.sin(.62)], [0, -math.sin(.62), math.cos(.62)]]); return d
def laces(Q):
    """Üst yüzeyi izleyen çapraz bantlar."""
    y, x = Q[..., 1], Q[..., 0] - .093; along = y - 1.1 * (Q[..., 2] - .1); bars = np.abs(np.mod(along - .30 * np.abs(x) + .009, .0185) - .00925) - .0034
    d = smax(smax(upper_base(Q) - .0052, bars, .004), np.abs(x) - .0235 + .10 * np.maximum(y - .02, 0), .004); return smax(smax(d, np.abs(y - .048) - .040, .004), .070 - Q[..., 2], .004)


# Eldiven
def glove(P):
    palm = box(P, (.672, .000, 1.329), (.050, .0425, .0185), .0180); palm = smin(palm, tube(P, [(.590, -.004, 1.330, .034), (.640, -.001, 1.330, .033)], 1, (1, 1.1, .85)), .03)
    d = palm
    for f, (y, a, b, c) in FINGERS.items():
        x0 = SIDE[f"{f}_01"][0][0]; r = {"index": .0132, "middle": .0136, "ring": .0131, "pinky": .0118}[f]; j1, j2, tip = x0 + a, x0 + a + b, x0 + a + b + c
        g = tube(P, [(x0 - .020, y * .97, 1.330, r * 1.02), (x0 + a * .5, y, 1.331, r * 1.04), (j1, y * 1.03, 1.331, r * 1.03), (j1 + b * .5, y * 1.03, 1.331, r), (j2, y * 1.03, 1.331, r * .99), (tip - r * .6, y * 1.03, 1.330, r * .92)], 3)
        for j in (j1, j2): g = g + .0011 * np.exp(-((P[..., 0] - j) / .0022) ** 2) * (P[..., 2] < 1.331)
        d = smin(d, g, .0065 if f != "index" else .0075)
    th = tube(P, [(.632, .012, 1.324, .020), (.668, .055, 1.312, .0168), (.696, .076, 1.306, .0146), (.714, .087, 1.303, .0130)], 4); d = smin(d, th, .022)
    return smax(d, .600 - P[..., 0], .006) - .0006 * wrinkle(P, 21, 190)
def knuckles(P):
    d = None
    for f, (y, a, b, c) in FINGERS.items():
        x = SIDE[f"{f}_01"][0][0]; e = ellipsoid(P, (x + .002, y, 1.3455), (.0165, .0098, .0085)); g = ellipsoid(P, (x + a * .62, y * 1.02, 1.3435), (.0105, .0080, .0050)); e = np.minimum(e, g); d = e if d is None else np.minimum(d, e)
    return d
def backplate(P): return smax(box(P, (.662, -.001, 1.3485), (.0290, .0290, .0055), .0050), -(np.abs(P[..., 0] - .662) - .0022 + 20 * np.maximum(1.351 - P[..., 2], 0)), .002)
def strap(P):
    q = P - V(.624, -.003, 1.330); r = np.sqrt((q[..., 1] / 1.12) ** 2 + (q[..., 2] / .92) ** 2); return smax(np.abs(q[..., 0]) - .0095, r - .0375, .005)


# Kask
HC = (0, .000, 1.612)
def skull(P):
    d = ellipsoid(P, HC, (.166, .184, .176)); jaw = ellipsoid(P, (0, .035, 1.535), (.118, .135, .088)); return smin(d, jaw, .07)
def visor_region(P, grow=0.):
    x, z = np.abs(P[..., 0]), P[..., 2]; u = x / (.134 + grow); zc = 1.612 + .010 * u; h = (.066 + grow) * (1 - .10 * np.minimum(u, 1) ** 2); v = np.abs(z - zc) / h
    k = (u ** 3.2 + v ** 3.2) ** (1 / 3.2); return np.where(P[..., 1] > .015, (k - 1) * .062, 9)
def helmet(P):
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; ax = np.abs(x); d = skull(P)
    ridge = smooth(.034, .022, ax) * smooth(1.66, 1.71, z + .55 * np.maximum(-y, 0)) * .0075; d = d - ridge
    groove = np.exp(-((ax - .062 - .10 * np.maximum(1.70 - z, 0)) / .0022) ** 2) * smooth(1.655, 1.675, z) * .0030
    back = np.exp(-((z - 1.565) / .0024) ** 2) * smooth(-.02, -.05, y) * .0030; d = d + groove + back
    d = smax(d, -visor_region(P, .004), .010); vents = np.minimum(box(mirror(P), (.030, .158, 1.512), (.013, .05, .0036), .003), box(mirror(P), (.030, .158, 1.499), (.011, .05, .0036), .003)); d = smax(d, -vents, .003)
    d = smax(d, 1.462 - z, .014); inner = ellipsoid(P, (0, 0, 1.47), (.098, .105, .070)); return smax(d, -inner, .012)
def rim(P): return smax(np.abs(skull(P) - .0005) - .0070, np.abs(visor_region(P, .004)) - .0075, .006)
def visor(P): return smax(skull(P) + .006, visor_region(P, .006), .006)
def eyes(P):
    x, z = np.abs(P[..., 0]), P[..., 2]; q = np.sqrt(((x - .050) / 1.0) ** 2 + (np.maximum(np.abs(z - 1.616) - .0165, 0)) ** 2) - .0165
    return smax(np.where(P[..., 1] > 0, skull(P) + .0035, 9), q, .003)
def earpod(P):
    Q = mirror(P); q = Q - V(.170, -.012, 1.600); r = np.sqrt(q[..., 1] ** 2 + q[..., 2] ** 2); d = smax(np.abs(q[..., 0] + .004) - .017, r - .043, .010); return smax(d, -smax(.010 - q[..., 0], np.abs(r - .029) - .0028, .002), .003)
def eardot(P):
    Q = mirror(P); q = Q - V(.181, -.012, 1.600); r = np.sqrt(q[..., 1] ** 2 + q[..., 2] ** 2); return smax(np.abs(q[..., 0]) - .0060, r - .0185, .005)
def fin(P):
    a = np.arctan2(P[..., 2] - 1.612, P[..., 1]); return smax(smax(skull(P) - .0135, np.abs(P[..., 0]) - .0125, .006), .17 * np.maximum(1.10 - a, a - 2.75), .008)
def neck(P): return smax(tube(P, [(0, -.008, 1.36, .070), (0, -.002, 1.50, .070)], 1), np.maximum(1.36 - P[..., 2], P[..., 2] - 1.51), .01)
def antenna(P): return np.minimum(tube(P, [(-.172, -.030, 1.630, .0055), (-.180, -.052, 1.700, .0042), (-.182, -.072, 1.770, .0034)], 4), 9)
def antenna_tip(P): return ellipsoid(P, (-.182, -.0745, 1.779), (.0095, .0095, .0115))


# Sırt çantası ve kayışlar
def pack(P):
    y, z = P[..., 1], P[..., 2]; d = box(P, (0, -.205, 1.185), (.118, .068, .150), .050); d = d - .0014 * wrinkle(P, 31, 40); seam = np.exp(-((y + .205) / .0030) ** 2) * .0035; return d + seam
def pack_pocket(P): return box(P, (0, -.262, 1.115), (.088, .034, .066), .026)
def pack_flap(P):
    d = np.abs(box(P, (0, -.205, 1.185), (.118, .068, .150), .050) - .003) - .0055; return smax(smax(d, 1.258 - P[..., 2], .008), P[..., 1] + .152, .008)
def pack_light(P): return box(P, (0, -.300, 1.128), (.040, .006, .0065), .0055)
def pack_buckle(P): Q = mirror(P); return box(Q, (.050, -.279, 1.232), (.0105, .008, .034), .004)
def roll(P):
    q = P - V(0, -.200, 1.365); ax = np.abs(q[..., 0]); r = np.sqrt(q[..., 1] ** 2 + q[..., 2] ** 2); ang = np.arctan2(q[..., 2], q[..., 1])
    spiral = np.sin(ang + r * 420) * .0022 * smooth(.118, .125, ax); return smax(r - .041 - .0012 * wrinkle(P, 41, 60), ax - .128 + spiral, .010)
def roll_strap(P):
    Q = mirror(P); q = Q - V(.072, -.200, 1.365); r = np.sqrt(q[..., 1] ** 2 + q[..., 2] ** 2); return smax(np.abs(q[..., 0]) - .0095, r - .0455, .004)
def shoulder_strap(P):
    Q = mirror(P); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]; xc = .098 + .030 * smooth(1.20, 1.02, z); d = smax(torso(P) - .0205, np.abs(x - xc) - .0190, .008)
    d = smax(d, .985 - z, .01); return smax(d, -(y + .150), .01)
def strap_pad(P):
    Q = mirror(P); x, z = Q[..., 0], Q[..., 2]; return smax(smax(torso(P) - .0245, np.abs(x - .098) - .0125, .005), np.where(P[..., 1] > 0, np.abs(z - 1.285) - .045, 9), .008)
def strap_clip(P): Q = mirror(P); return smax(smax(torso(P) - .0265, np.abs(Q[..., 0] - .100) - .0225, .004), np.where(P[..., 1] > 0, np.abs(P[..., 2] - 1.200) - .0085, 9), .004)
def chest_strap(P): return smax(smax(torso(P) - .0215, np.abs(P[..., 2] - 1.236) - .0065, .003), np.where(P[..., 1] > 0, np.abs(P[..., 0]) - .092, 9), .004)
def chest_clip(P): return smax(smax(torso(P) - .0275, np.abs(P[..., 2] - 1.236) - .0125, .004), np.where(P[..., 1] > 0, np.abs(P[..., 0]) - .0165, 9), .004)
def arm_band(P):
    q = P - V(0, -.010, 1.3305); return smax(sleeve(P, False) - .0125, np.abs(P[..., 0] - .452) - .0125, .006)


HB = ((-.21, -.21, 1.44), (.21, .22, 1.81)); BODY = ((-.22, -.2, .88), (.22, .2, 1.52))
PARTS = [  # ad, malzeme, sdf, alt, üst, voksel, üçgen, bağlanma, iki yan mı
    ("Kask", "Kask", helmet, *HB, .0040, 4200, "kafa", 0), ("Cerceve", "Koyu", rim, *HB, .0030, 2200, "kafa", 0), ("Vizor", "Vizor", visor, *HB, .0040, 1100, "kafa", 0),
    ("Gozler", "Goz", eyes, (-.09, .10, 1.56), (.09, .21, 1.67), .0022, 500, "kafa", 0), ("Kulaklik", "Koyu", earpod, *HB, .0030, 1500, "kafa", 0), ("KulakNokta", "Turuncu", eardot, *HB, .0028, 400, "kafa", 0),
    ("Serit", "Turuncu", fin, *HB, .0034, 900, "kafa", 0), ("Anten", "Koyu", antenna, (-.21, -.10, 1.60), (-.14, 0, 1.80), .0022, 240, "kafa", 0), ("AntenUc", "Goz", antenna_tip, (-.21, -.10, 1.75), (-.16, -.05, 1.80), .0022, 160, "kafa", 0),
    ("Boyun", "Triko", neck, *BODY, .0060, 300, "govde", 0), ("Mont", "Mont", jacket, (-.60, -.18, .92), (.60, .18, 1.44), .0050, 9000, "mont", 0), ("Yaka", "Mont", collar, *BODY, .0040, 2200, "govde", 0),
    ("Etek", "Triko", hem, *BODY, .0036, 1900, "govde", 0), ("Fermuar", "Metal", zipper, (-.03, .0, .9), (.03, .2, 1.42), .0026, 700, "govde", 0), ("Pat", "Mont", placket, (-.04, .0, .9), (.04, .2, 1.42), .0030, 700, "govde", 0),
    ("Pantolon", "Pantolon", pants, (-.22, -.17, .14), (.22, .17, .98), .0050, 6500, "bacak", 0),
    ("Cep", "Cep", pocket, (.09, -.09, .54), (.24, .09, .75), .0040, 700, "bacak", 1), ("CepKapak", "Pantolon", flap, (.09, -.09, .66), (.24, .09, .75), .0034, 500, "bacak", 1), ("Dizlik", "Koyu", kneepad, (.02, .0, .40), (.17, .14, .59), .0040, 700, "bacak", 1),
    ("Bilek", "Triko", ankle_cuff, (.02, -.09, .12), (.17, .06, .20), .0030, 900, "bacak", 1),
    ("Taban", "Taban", sole, (.02, -.13, -.01), (.17, .22, .08), .0032, 1700, "ayak", 1), ("Ayakkabi", "Ayakkabi", upper, (.02, -.12, .02), (.17, .20, .17), .0034, 1500, "ayak", 1), ("Burun", "Krem", toecap, (.02, .05, .02), (.17, .21, .13), .0030, 500, "ayak", 1),
    ("Topuk", "Koyu", heelcap, (.02, -.12, .02), (.17, .0, .14), .0030, 450, "ayak", 1), ("AyakSerit", "Krem", stripe, (.02, -.06, .02), (.17, .10, .12), .0026, 500, "ayak", 1), ("Dil", "Koyu", tongue, (.05, -.03, .07), (.14, .09, .19), .0032, 300, "ayak", 1), ("Bagcik", "Krem", laces, (.05, -.03, .06), (.14, .10, .15), .0022, 900, "ayak", 1),
    ("Manset", "Triko", cuff, (.56, -.07, 1.26), (.63, .07, 1.40), .0028, 1100, "kol", 1), ("Eldiven", "Eldiven", glove, (.58, -.065, 1.27), (.84, .115, 1.375), .0022, 4200, "el", 1), ("Bogum", "Turuncu", knuckles, (.68, -.06, 1.32), (.80, .06, 1.37), .0020, 900, "el", 1),
    ("ElSirti", "Turuncu", backplate, (.62, -.04, 1.33), (.71, .04, 1.36), .0020, 400, "el", 1), ("BilekKayis", "Koyu", strap, (.60, -.06, 1.28), (.65, .06, 1.38), .0024, 500, "el", 1),
    ("Canta", "Canta", pack, (-.15, -.30, 1.0), (.15, -.11, 1.37), .0050, 2200, "canta", 0), ("CantaCep", "Canta", pack_pocket, (-.12, -.32, 1.02), (.12, -.20, 1.21), .0042, 900, "canta", 0), ("CantaKapak", "Koyu", pack_flap, (-.16, -.31, 1.22), (.16, -.11, 1.37), .0036, 1400, "canta", 0),
    ("CantaIsik", "Goz", pack_light, (-.06, -.32, 1.11), (.06, -.28, 1.15), .0022, 200, "canta", 0), ("Toka", "Turuncu", pack_buckle, (-.08, -.30, 1.18), (.08, -.26, 1.28), .0026, 300, "canta", 0), ("Rulo", "Krem", roll, (-.15, -.26, 1.30), (.15, -.14, 1.43), .0036, 1700, "canta", 0), ("RuloKayis", "Koyu", roll_strap, (-.10, -.26, 1.30), (.10, -.14, 1.43), .0028, 700, "canta", 0),
    ("Kayis", "Koyu", shoulder_strap, (-.18, -.18, .97), (.18, .19, 1.45), .0036, 1900, "govde", 0), ("KayisPed", "Canta", strap_pad, (-.13, .05, 1.20), (.13, .2, 1.36), .0030, 500, "govde", 0), ("KayisToka", "Turuncu", strap_clip, (-.14, .05, 1.17), (.14, .2, 1.23), .0026, 500, "govde", 0),
    ("GogusKayis", "Koyu", chest_strap, (-.11, .05, 1.21), (.11, .2, 1.26), .0026, 500, "govde", 0), ("GogusToka", "Metal", chest_clip, (-.03, .1, 1.21), (.03, .2, 1.26), .0022, 300, "govde", 0),
    ("KolBant", "Krem", arm_band, (.42, -.1, 1.23), (.48, .1, 1.43), .0030, 700, "kol", 1),
]
job = next((a[6:] for a in args if a.startswith("parca=")), None); only = next((a[5:].split(",") for a in args if a.startswith("only=")), None)
objs = sculpt(PARTS, mats, os.path.join(args[0], "onbellek"), globals(), job, only)
if job: sys.exit()

# ---------------------------------------------------------------- İskelet
arm = bpy.data.armatures.new("Iskelet"); rig = bpy.data.objects.new("Iskelet", arm); bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
def bone(name, a, b, parent):
    e = arm.edit_bones.new(name); e.head, e.tail = a, b; e.parent = arm.edit_bones.get(parent) if parent else None; e.roll = 0
bone("root", (0, 0, 0), (0, .15, 0), None); last = "root"
for n, (a, b) in CENTER.items(): bone(n, a, b, last); last = n
PARENT = {"clavicle": "spine_03", "upperarm": "clavicle", "lowerarm": "upperarm", "hand": "lowerarm", "thigh": "pelvis", "calf": "thigh", "foot": "calf", "ball": "foot"}
BONES = {n: (np.array(a), np.array(b)) for n, (a, b) in CENTER.items()}
for s, e in ((1, "_r"), (-1, "_l")):
    for n, (a, b) in SIDE.items():
        a, b = (a[0] * s, *a[1:]), (b[0] * s, *b[1:]); par = PARENT.get(n) or ("hand" if n.endswith("01") else n[:-1] + str(int(n[-1]) - 1))
        bone(n + e, a, b, par if par in CENTER else par + e); BONES[n + e] = (np.array(a), np.array(b))
bpy.ops.object.mode_set(mode="OBJECT")


# ---------------------------------------------------------------- Deri ağırlıkları: eklem düzleminin iki yanında yumuşak geçiş
def chain(P, names, widths):
    """Art arda kemikler: her eklemde açıortay düzlemine uzaklığa göre pay geçer. widths eklem başına geçiş yarıçapı."""
    W = {}; left = np.ones(len(P))
    for i, n in enumerate(names[:-1]):
        a, b = BONES[n]; c, d = BONES[names[i + 1]]; axis = (b - a) / np.linalg.norm(b - a) + (d - c) / np.linalg.norm(d - c); axis /= np.linalg.norm(axis)
        t = smooth(-widths[i], widths[i], (P - c) @ axis); W[n] = left * (1 - t); left = left * t
    W[names[-1]] = left; return W
def scale(W, k): return {n: w * k for n, w in W.items()}
def add(*Ws):
    out = {}
    for W in Ws:
        for n, w in W.items(): out[n] = out.get(n, 0) + w
    return out


SPINE = ["pelvis", "spine_01", "spine_02", "spine_03"]
def spine(P): return chain(P, SPINE, (.05, .06, .06))
def arm_w(P, e): return chain(P, ["upperarm" + e, "lowerarm" + e, "hand" + e], (.055, .024))
def w_jacket(P):
    out = spine(P); x, z = np.abs(P[:, 0]), P[:, 2]
    clav = smooth(.05, .15, x) * smooth(1.22, 1.33, z) * .75
    # Omuz: koltuk altında geçiş daha içeride başlar
    sh = smooth(.115, .205, x) * np.maximum(smooth(.200, .235, x), smooth(1.215, 1.300, z))
    for e, s in (("_r", 1), ("_l", -1)):
        on = P[:, 0] * s > 0; k = sh * on; c = clav * on * (1 - k); out = add(scale(out, 1 - k - c), {"clavicle" + e: c}, scale(arm_w(P, e), k))
    return out
def w_leg(P):
    x, z = np.abs(P[:, 0]), P[:, 2]; up = chain(P, ["pelvis", "spine_01"], (.05,)); k = smooth(.90, .77, z + .25 * np.clip(.06 - x, 0, .06)); out = scale(up, 1 - k)
    side = smooth(-.012, .012, P[:, 0])
    for e, s in (("_r", side), ("_l", 1 - side)): out = add(out, scale(chain(P, ["thigh" + e, "calf" + e, "foot" + e], (.060, .030)), k * s))
    return out
def w_foot(P):
    e = "_r" if P[:, 0].mean() > 0 else "_l"; f = chain(P, ["foot" + e, "ball" + e], (.030,)); k = smooth(.125, .165, P[:, 2]); return add(scale(f, 1 - k), {"calf" + e: k})
def w_hand(P):
    e = "_r" if P[:, 0].mean() > 0 else "_l"; s = 1 if e == "_r" else -1; Q = P * [s, 1, 1]
    dist = lambda a, b: np.linalg.norm(Q - a - np.clip(((Q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a), axis=1)
    names = list(FINGERS) + ["thumb"]; B0 = {n: [BONES[f"{n}_0{i}_r"] for i in (1, 2, 3)] for n in names}
    D = np.stack([np.min([dist(a, b) for a, b in B0[n]], axis=0) for n in names], 1); near = np.exp(-(D / .0065) ** 2 * .5) + 1e-9; near /= near.sum(1, keepdims=True)
    out = {}; base = chain(P, ["lowerarm" + e, "hand" + e], (.022,)); total = np.zeros(len(P)); parts = []
    for i, n in enumerate(names):
        c = chain(P, [f"{n}_0{j}{e}" for j in (1, 2, 3)], (.0085, .0075)); a, b = B0[n][0]; ax = (b - a) / np.linalg.norm(b - a); on = smooth(-.012, .010, (Q - a) @ ax)
        if n == "thumb": on = on * smooth(.030, .017, D[:, i]) * smooth(.0, .02, Q[:, 1])
        k = near[:, i] * on; parts.append(scale(c, k)); total += k
    return add(scale(base, 1 - total), *parts)
def rigid(n): return lambda P: {n: np.ones(len(P))}
def side_rigid(n): return lambda P: {n + ("_r" if P[:, 0].mean() > 0 else "_l"): np.ones(len(P))}
WEIGHTS = {"kafa": rigid("Head"), "govde": w_jacket, "mont": w_jacket, "bacak": w_leg, "ayak": w_foot, "kol": w_jacket, "el": w_hand, "canta": lambda P: chain(P, ["spine_02", "spine_03"], (.12,))}
RIGID = {"Yaka": lambda P: chain(P, ["spine_03", "neck_01"], (.05,)), "Boyun": lambda P: chain(P, ["spine_03", "neck_01", "Head"], (.03, .03)), "Bogum": w_hand, "ElSirti": side_rigid("hand"),
         "BilekKayis": side_rigid("hand"), "Manset": side_rigid("lowerarm")}
def bind(o):
    P = np.array([v.co for v in o.data.vertices]); W = RIGID.get(o.name.replace("_Sol", ""), WEIGHTS[o["bag"]])(P); names = list(W); M = np.stack([np.broadcast_to(W[n], len(P)) for n in names], 1).copy()
    order = np.argsort(-M, 1)[:, 4:]; np.put_along_axis(M, order, 0, 1); M[M < .004] = 0; M /= M.sum(1, keepdims=True)
    for i, n in enumerate(names):
        g = o.vertex_groups.new(name=n)
        for v in np.nonzero(M[:, i])[0]: g.add([int(v)], float(M[v, i]), "REPLACE")


for o in objs: bind(o)
print("TOPLAM ucgen", sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs))


# ---------------------------------------------------------------- Kavrama pozları: silah/fincan tutan eller
# Yönler nesne uzayında ve Unity ekseninde (x sağ, y yukarı, z ileri). avuc: avuç yüzeyinin değdiği nokta, yuz: avucun baktığı yön,
# bas: baş parmak tarafı, dirsek: bilekten dirseğe yön, kivrim: parmak başına üç eklem açısı, basparmak: (eksen, açı) x 3
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kavramalar.py"), encoding="utf8").read())
U = lambda p: np.array([p[0], p[2], p[1]], dtype=np.float64)  # Unity -> Blender
unit = lambda v: v / np.linalg.norm(v)
def about(p, R): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ p; return M
def spin(axis, deg):
    k = unit(np.array(axis, float)); a = math.radians(deg); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K


def hand_pose(g):
    """Kemik adından dönüşüme: dinlenme pozundan nesne uzayına (sağ el hesaplanır, sol el aynadan geçer)."""
    m = np.array([1, 1, 1]) if g["el"] == "sag" else np.array([-1, 1, 1]); palm, thumb, elbow = (unit(U(g[k]) * m) for k in ("yuz", "bas", "dirsek"))
    thumb = unit(thumb - palm * (thumb @ palm)); f = np.cross(palm, thumb); R = np.stack([f, thumb, -palm], 1); H = np.eye(4); H[:3, :3] = R; H[:3, 3] = U(g["avuc"]) * m - R @ np.array([.672, 0, 1.3105])
    wrist = (H @ np.array([*WR, 1]))[:3]; ax = -elbow; up = unit(thumb - ax * (thumb @ ax)); FR = np.stack([ax, up, np.cross(ax, up)], 1); F = np.eye(4); F[:3, :3] = FR; F[:3, 3] = wrist - FR @ np.array(WR)
    T = {"hand": H, "lowerarm": F, "upperarm": F}; local = {}
    for n in FINGERS:
        M = H
        for i, d in enumerate(g["kivrim"][n]):
            b = BONES[f"{n}_0{i + 1}_r"][0]; r = spin((0, 1, 0), d) @ (spin((0, 0, 1), g.get("acik", {}).get(n, 0)) if i == 0 else np.eye(3)); M = M @ about(b, r); T[f"{n}_0{i + 1}"] = M; local[f"{n}_0{i + 1}"] = r
    M = H
    for i, (axis, d) in enumerate(g["basparmak"]): r = spin(axis, d); M = M @ about(BONES[f"thumb_0{i + 1}_r"][0], r); T[f"thumb_0{i + 1}"] = M; local[f"thumb_0{i + 1}"] = r
    return T, local, m


HAND = ("Eldiven", "Bogum", "ElSirti", "BilekKayis", "Manset", "KolBant"); src = {o.name: o for o in objs}; grips = {}
for name, g in GRIPS.items():
    T, local, m = hand_pose(g); made = []
    for part in HAND + ("Mont",):
        o = src[part]; co = np.array([v.co for v in o.data.vertices]); faces = [list(p.vertices) for p in o.data.polygons]
        if part == "Mont":
            keep = co[:, 0] > .215; faces = [f for f in faces if keep[f].all()]; used = np.unique(np.concatenate(faces)); back = np.zeros(len(co), int); back[used] = np.arange(len(used)); W0 = [(o.vertex_groups[x.group].name, x.weight, v.index) for v in o.data.vertices if keep[v.index] for x in v.groups]
            faces = [[int(back[i]) for i in f] for f in faces]; ids = used
        else: W0 = [(o.vertex_groups[x.group].name, x.weight, v.index) for v in o.data.vertices for x in v.groups]; ids = np.arange(len(co))
        if part in ("Mont", "KolBant", "Manset"): co = co.copy(); k = np.interp(co[:, 0], [.36, .50, .58, .63], [.60, .66, .74, .84])[:, None]; co[:, 1:] = (co[:, 1:] - [-.008, 1.330]) * k + [-.008, 1.330]; co[:, 0] = np.where(co[:, 0] < .36, .36 + (co[:, 0] - .36) * 1.7, co[:, 0])  # Kameraya yakın: ince ve ucu ekran dışında kalacak kadar uzun
        out = np.zeros((len(co), 3)); tot = np.zeros(len(co)); by = {}
        for n, w, i in W0: by.setdefault(n[:-2], []).append((i, w))
        for n, l in by.items():
            i = np.array([q[0] for q in l]); w = np.array([q[1] for q in l])[:, None]; M = T.get(n, T["lowerarm"]); out[i] += w * (co[i] @ M[:3, :3].T + M[:3, 3]); tot[i] += w[:, 0]
        out = (out / np.maximum(tot, 1e-6)[:, None])[ids] * m
        me = bpy.data.meshes.new(name); me.from_pydata(out.tolist(), [], faces); me.materials.append(o.data.materials[0]); me.update()
        if g["el"] == "sol": me.flip_normals()
        for p in me.polygons: p.use_smooth = True
        x = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(x); made.append(x)
        if part == "Mont":
            import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(me); bm.free()
    for x in bpy.context.selected_objects: x.select_set(False)
    for x in made: x.select_set(True)
    bpy.context.view_layer.objects.active = made[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = name; o["kavrama"] = 1
    H = T["hand"]; S = np.diag([*m, 1.0]); wrist = S @ H @ np.array([*WR, 1]); toU = lambda v: [round(float(v[0]), 5), round(float(v[2]), 5), round(float(v[1]), 5)]
    grips[name] = {"bilek": toU(wrist), "parmak": toU(S[:3, :3] @ H[:3, 0]), "yuz": toU(-(S[:3, :3] @ H[:3, 2])), "dirsek": toU(S[:3, :3] @ -T["lowerarm"][:3, 0])}
    turn = lambda r, n: [round(float(q), 5) for q in __import__("mathutils").Matrix(r).to_quaternion()]
    grips[name]["parmaklar"] = {n: turn(r, n) for n, r in local.items()}
    print("EL", name, len(o.data.polygons))

# Üç parça: kafa ve gövde birinci şahısta gizlenir, bacaklar görünür. Gözler kırpmak için ayrı durur.
GROUP = {"kafa": "Kafa", "govde": "Govde", "mont": "Govde", "kol": "Kollar", "el": "Kollar", "canta": "Govde", "bacak": "Bacaklar", "ayak": "Bacaklar"}; sets = {}
for o in objs: sets.setdefault("Gozler" if o.name == "Gozler" else GROUP[o["bag"]], []).append(o)
for n, os_ in sets.items():
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
    if len(os_) > 1: bpy.ops.object.join()
    o = bpy.context.object; o.name = o.data.name = n; o.parent = rig; m = o.modifiers.new("Iskelet", "ARMATURE"); m.object = rig
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args[0], "karakter.blend"))
if not any(a.startswith("fbx=") for a in args): sys.exit()

# ---------------------------------------------------------------- Unity'ye aktarım (Unity'de ileri = Blender'da -y)
import json
from mathutils import Matrix
folder = next(a[4:] for a in args if a.startswith("fbx=")); turn180 = Matrix.Rotation(math.pi, 4, "Z")
for o in bpy.data.objects:
    if o.type in ("MESH", "ARMATURE"): o.data.transform(turn180)
def export(path, objects, **kw):
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, add_leaf_bones=False, **kw)
eyes_o = bpy.data.objects["Gozler"]; eyes_o.parent = None; eyes_o.modifiers.clear(); eyes_o.vertex_groups.clear(); eyes_o.data.transform(Matrix.Translation((0, 0, -1.616)))  # Merkezi göz hizası, kırpınca oraya kapanır
export(os.path.join(folder, "Karakter.fbx"), [rig] + [o for o in rig.children], bake_space_transform=False)
export(os.path.join(folder, "Eller.fbx"), [eyes_o] + [o for o in bpy.data.objects if "kavrama" in o], bake_space_transform=True)
order = [f"{f}_0{i}" for f in ("index", "middle", "ring", "pinky", "thumb") for i in (1, 2, 3)]
json.dump({"liste": [{**{k: v for k, v in g.items() if k != "parmaklar"}, "ad": n, "parmaklar": [q for b in order for q in g["parmaklar"][b]]} for n, g in grips.items()]}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "Kavramalar.json"), "w"))
print("AKTARILDI")
