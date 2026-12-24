"""Salamis Yolu'nun ortak planı: bina tabanları (kampüs metresi). Hem salamis_zemin.py (shapely) hem salamis_binalar.py (Blender) okur.
Her planın 0. kenarı yola bakan yüzdür. Numaralar kuzeyden güneye doğru artar."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
O = json.load(open(D + "/salamis_osm.json", encoding="utf8"))
PLAN = {b["no"]: [tuple(p) for p in b["plan"]] for b in O["bina"]}
YOLA = {b["no"]: b["yol"] for b in O["bina"]}
# Haritadaki taban yanlış: köşedeki bina 28 ile Abajur Sokak arasını dolduruyor
PLAN[31] = [(461.17, -252.71), (469.49, -264.30), (484.03, -253.86), (475.71, -242.27)]
ON = [6, 8, 11, 13, 15, 19, 22, 25, 28, 31, 33, 36, 39, 42, 45, 50, 52, 54, 57, 59, 60, 62, 64, 66]   # yola bakan sıra
YOK = {1, 2, 3, 67, 68, 69, 70, 71, 72, 73, 74, 75}   # şeridin dışında kalanlar
ARKA = [n for n in PLAN if n not in ON and n not in YOK]
CRASH = ((390.5, -302.9), 211.21)   # kampüsün içindeki eski "BURGER" büfesinin yeri: ortası ve baktığı yön (kampüs yolu)

# Gezilen dükkân içleri. no: bina (ya da yer: (x, y, yön)), y: odanın ortası (binanın ön yüz ekseninde, yoldan bakınca sağ +), x: cam hizası,
# w: genişlik, D: derinlik, h: tavan, z: döşeme kotu. Kabuğu salamis_binalar.py oyar, içini salamis_odalar.py döşer.
import math
ICLER = dict(
    QBAR=dict(no=31, x=0, y=0, w=9.6, D=12, h=5.55, z=.13),
    BARCODE=dict(no=25, x=-.06, y=3.3, w=9.1, D=13, h=3.6, z=.13),
    CRASH=dict(yer=(*CRASH[0], CRASH[1]), x=2.62, y=0, w=6.36, D=5.2, h=2.85, z=.16),
)
def _bolme(no, paylar, i, D=7, h=2.95, pay=.36, **k):
    """Ön yüzü paylara bölünmüş binanın i. dükkânı."""
    a, b = PLAN[no][:2]; L = math.dist(a, b); T = sum(paylar); w = L * paylar[i] / T; return dict(no=no, x=-.06, y=-L / 2 + L * sum(paylar[:i]) / T + w / 2, w=w - pay, D=D, h=h, z=.13, **k)
_UC, _IKI = (1, 1, 1), (1, 1); NOVEL = (561.1, -505, 28.82); KEYF = (.45, .235, .315); TOGO = (.45, .65, 1.0)
ICLER.update(
    CROWNL=dict(no=8, x=3.94, y=-4.7, w=7.2, D=8.4, h=2.85, z=.13), LOBI=dict(no=8, x=1.44, y=2.6, w=6.5, D=7, h=3.05, z=.41),
    TEKYON=dict(no=11, x=1.84, y=-7.39, w=6.4, D=8.6, h=2.95, z=.13), GLORIA=dict(no=11, x=-.06, y=0, w=7.2, D=9, h=2.95, z=.13),
    BANKA=_bolme(15, _UC, 0, 5), KOKOREC=_bolme(15, _UC, 1, 6), NAR=_bolme(15, _UC, 2, 7), OKTAY=dict(no=15, x=1.14, y=10.5, w=8.8, D=10, h=3.05, z=.13),
    SUITES=dict(no=19, x=-.06, y=-1.9, w=7.4, D=7, h=3.3, z=.13), MONTRA=dict(no=19, x=-.06, y=4.25, w=3.9, D=4.5, h=3.0, z=.13),
    GUNES=_bolme(22, _IKI, 0, 9), PARFUM=_bolme(22, _IKI, 1), YAPI=_bolme(25, (1, 1.4), 0, 9),
    EHLIKEYF={**_bolme(28, KEYF, 0, 13, 3.05), "x": 1.54}, ENTANTUNI=_bolme(28, KEYF, 1, 7.5), NOOK=_bolme(28, KEYF, 2, 12, 3.1),
    ECZANE=dict(no=31, x=-2.26, y=-4.84, w=4.25, D=8, h=2.8, z=.13),
    TATTOO=_bolme(33, _UC, 0, 6), TATIS=_bolme(33, _UC, 1, 4.5), ERTUR=_bolme(33, _UC, 2, 6),
    TELEFON=_bolme(36, TOGO, 0, 5), TOGO=_bolme(36, TOGO, 1, 8), MYSOS=_bolme(36, TOGO, 2, 8),
    HARMONY=dict(no=39, x=-.06, y=0, w=8.4, D=9, h=3.0, z=.13), INFOFM=_bolme(42, _IKI, 0, 9), HAPPY=_bolme(42, _IKI, 1, 11),
    EFGAR=_bolme(45, (1, 1.3, 1), 0, 9, 3.2), STOCKHOLM=_bolme(45, (1, 1.3, 1), 1, 10, 3.2), TURKCELL=_bolme(45, (1, 1.3, 1), 2, 7, 3.2),
    FOTO=_bolme(50, _IKI, 0, 6), ADACATI=_bolme(50, _IKI, 1, 8), TEETA=_bolme(52, (1,), 0, 6), SEZAI=_bolme(57, (1,), 0, 7), BESTNET=_bolme(60, (1.3, 1), 0, 10), TEKNO=_bolme(60, (1.3, 1), 1, 6),
    PHONEX=_bolme(64, (1.4, .8), 0, 7), ARCELIK=_bolme(66, (1,), 0, 9, 3.2),
    OKKA=dict(yer=NOVEL, x=16.1, y=-36, w=9.4, D=6.1, h=3.1, z=.13), HOOK=dict(yer=NOVEL, x=16.1, y=-15, w=10.4, D=6.1, h=3.1, z=.13),
)
def ic_yer(kod):
    """Odanın dünyadaki yeri: ((x, y, z), yön)."""
    q = ICLER[kod]
    if "no" in q: a, b = PLAN[q["no"]][:2]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); yon = math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))
    else: *m, yon = q["yer"]
    c, s = math.cos(math.radians(yon)), math.sin(math.radians(yon)); return (m[0] + q["x"] * c - q["y"] * s, m[1] + q["x"] * s + q["y"] * c, q["z"]), yon
