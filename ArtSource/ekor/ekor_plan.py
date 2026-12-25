"""Ekor Vista ve altındaki kumarhanenin ortak ölçüleri. Metre; yerel eksen: x yol boyunca kuzeydoğu, y yoldan içeri kuzeybatı, z = 0 oyunun zemini.
Gövde, çatı, tente ve çadırın yeri Google uydu görüntüsünden, pencere aralıkları sokak görüntüsünden, kafenin içi işletmenin fotoğraflarından ölçüldü."""
import math
YER = (-41.297, 215.769, 52.22)   # kampüs metresinde köken ve dönüş (SIMITSARAYI tabanıyla aynı eksen)
KOT = .45                          # kafe ve teras döşemesi
G = dict(x0=-.5, x1=22.9, y0=-6.4, y1=10.7, ofis=3.2)
TERAS = dict(x0=-13.8, x1=23.2, y0=-14.8, y1=3.2, cx=-6.2, cy=-12.1, tente=-15.3, cadir=-14.1, basamak=11.9, rampa=-3.3)
CATI = dict(ic=3.72, dis=3.18)     # çatının alt yüzü: duvarda ve dış kirişte (z)
TENTE = 2.72
KOY = [(.5, 5.3), (6.6, 10.9), (12.1, 16.9)]   # yola bakan camlar (x)
KOY_B = [(-5.1, -.9), (.85, 2.85)]             # çadıra bakan camlar (y)
DIREK = [-6.2 + (23.0 + 6.2) * i / 8 for i in range(9)]
DIREK_B = [-7.6, -3.1, 1.4]
# kafenin içi: yüzler
IC = dict(x0=-.2, x1=17.3, y0=-6.1, y1=3.0, h=3.0)
MUT = dict(x0=17.5, x1=22.6, kapi=-5.0)        # mutfak; servis yolu y0..kor
KOR = -4.2
# yer altı (z, KOT'a göre)
MER = dict(x0=20.85, x1=22.6, y0=-4.2, y1=5.1, z=-5.4)          # merdiven +y yönüne iner
TUN = dict(x=21.725, y0=5.1, y1=33.0, z1=-8.4, en=3.0)           # hafif eğimli tünel
FUA = dict(y0=33.0, y1=45.0, en=13.0, h=4.6)                     # fuaye
SAL = dict(x=21.725, y=65.2, r=20.0, ust=-8.4, alt=-12.4)        # yuvarlak salon


def cadir(x, y):
    """Çadırın yüksekliği: iki tepe, kenarlarda gergin iniş."""
    T = TERAS; u = (x - T["cadir"]) / (T["cx"] - T["cadir"]); v = (y - T["tente"]) / (T["y1"] + .3 - T["tente"]); u, v = min(max(u, 0), 1), min(max(v, 0), 1)
    k = 2.75 + .45 * u ** 2; h = k + .5 * math.sin(math.pi * u) ** .8 * (.5 + .5 * math.sin(math.pi * v)) + .12 * math.sin(math.pi * v)
    for py in (-10.4, -1.7): h += 1.75 * math.exp(-math.hypot(x + 10.1, (y - py) * .95) / 1.15)
    return h - .16 * (1 - u) * abs(math.sin(math.pi * v * 4)) if u < .999 else 3.2
# kumarhanenin oyun masaları: salonda (tür, açı); yarıçap 8.7. VIP odası gizli kapının arkasında, salon duvarından dışarı uzanır
MASA_R = 8.7
MASALAR = [("21", 218), ("21", 322), ("21", 180), ("RULET", 38), ("RULET", 142)]
VIP = dict(aci=56.25, kapi=.62, kor=2.4, x1=11.6, w=4.6, h=3.3, masa=7.1)
