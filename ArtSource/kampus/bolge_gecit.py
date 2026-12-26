"""DAÜ dış yaya bağlantıları. +303, +120 ötelemesini YayaGecitleri prefab'ı yapar.
CSV ve OSM'den gelen yatay eksenler dışında tüm kotlar Unity'deki stadyuma göredir.
Kaynaklar ve oyun için seçilen ölçüler KAYNAK.txt ile BENIOKU.md içinde.
"""
import csv
import json
import math
from pathlib import Path
import kampus_kit as K
from kampus_kit import bina, dik, kutu, plaka, silindir, yerel

D = Path(__file__).resolve().parent
KAMPUS = D.parents[1] / "Assets/KAOS/Features/Kampus"
with (KAMPUS / "Resources/YayaGecitleri.csv").open(encoding="utf-8-sig") as f:
    KOLLAR = {r[0]: list(map(float, r[1:])) for r in list(csv.reader(f))[1:]}
YOL = {g['id']: g['cizgi'][0] for g in json.loads((D / 'kampus_osm.json').read_text('utf-8'))['katman']['yol']
       if g.get('cizgi')}
CELIK = "MaviOkul"


def aci(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def profil(a, b, en, kal, renk, uzak=True):
    """Tam kesitli eğik dikdörtgen profil."""
    l = math.dist(a[:2], b[:2])
    c = tuple((i+j)*.5 for i, j in zip(a, b))
    kutu(c, (en, math.dist(a, b), kal), renk, don=aci(a, b)-90,
         egim=math.degrees(math.atan2(b[2]-a[2], l)), uzak=uzak)


def yuz(p, cift=False):
    pts = [(*K._g((x, y)), K._z(z)) for x, y, z in p]
    K._S['C'].yuz(pts, 'c', None)
    if cift:
        K._S['C'].yuz(pts[::-1], 'c', None)


def yurume(x0, x1, a, b, w, kal=0):
    """Tek parça eğimli fizik yüzeyi. Ayak her rıhtta takılmaz."""
    yuz([(x0, -w/2, a), (x1, -w/2, b), (x1, w/2, b), (x0, w/2, a)])
    if kal:
        yuz([(x0, w/2, a-kal), (x1, w/2, b-kal), (x1, -w/2, b-kal), (x0, -w/2, a-kal)])


def korkuluk(a, b, z0, z1, kopru=True):
    l = math.dist(a, b)
    with yerel(*a, aci(a, b)):
        n = max(1, round(l / (1.76 if kopru else 1.3)))
        h = 1.03 if kopru else .9
        renk = CELIK if kopru else "Antrasit"
        for i in range(n+1):
            x, z = l*i/n, z0+(z1-z0)*i/n
            kutu((x, 0, z+h/2-.03), (.075, .075, h+.06), renk)
            kutu((x, 0, z+.024), (.143, .153, .048), "GriKoyu", uzak=False)
            kutu((x, 0, z+h+.005), (.085, .085, .045), "MaviGri" if kopru else "Metal", uzak=False)
        for dh in ([.22, .6, h] if kopru else [.38, h]):
            kal = .068 if dh == h else (.125 if kopru else .036)
            profil((0, 0, z0+dh), (l, 0, z1+dh), .08 if kopru else .055, kal, renk,
                   uzak=dh == h or kopru)
        yuz([(0, 0, z0-.12), (l, 0, z1-.12), (l, 0, z1+h), (0, 0, z0+h)], True)


def dokulu_serit(x, z, en):
    kutu((x, 0, z+.004), (.30, en-.12, .008), "Hardal", uzak=False)
    for i in range(3):
        kutu((x-.10+.10*i, 0, z+.011), (.024, en-.15, .007), "SariAcik", uzak=False)


def dis_basamak(no):
    x0, y0, x1, y1, alt, ust, adet, der, en, *_ = KOLLAR[no]
    n = int(adet)
    l = math.dist((x0, y0), (x1, y1))
    s = (l - n * der) / 2
    assert s > .8 and n > 0 and alt < ust
    # İnce taş kaplamanın altında yoldaki parke devam eder.
    alt += .055
    ust += .055
    riht = (ust-alt)/n
    with yerel(x0-303, y0-120, aci((x0, y0), (x1, y1))):
        for x, t, h in [(0, s, alt), (l-s, l, ust)]:
            plaka(dik(x, -en/2, t, en/2), h-.22, h, "Beton", "Parke", kati=True)
            for k in (-1, 1):
                kutu(((x+t)/2, k*(en/2-.06), h+.004), (t-x, .12, .008), "BejTas")
        for i in range(n):
            x, h = s+der*i, alt+(i+1)*riht
            plaka(dik(x, -en/2, x+der, en/2), h-riht-.22, h, "BetonKoyu", "TasDoseme")
            kutu((x+.018, 0, h-.018), (.065, en+.01, .045), "Krem")
            kutu((x+.073, 0, h+.002), (.021, en-.10, .004), "GriKoyu", uzak=False)
            for t in (-.25, 0, .25):
                kutu((x+der*.62, en*t, h+.001), (der-.09, .008, .003), "BetonKoyu", uzak=False)
        yurume(s-.07, l-s, alt, ust, en)
        for k in (-1, 1):
            y = k*(en/2+.073)
            profil((s-.04, y, alt-.056), (l-s+.04, y, ust-.056), .16, .55, "BejTas")
            profil((s-.04, y, alt+.21), (l-s+.04, y, ust+.21), .185, .052, "BeyazKirli")
            korkuluk((s-.04, y), (l-s+.04, y), alt+.15, ust+.15, False)
            for a, b, z in [(.36, s-.04, alt), (l-s+.04, l-.36, ust)]:
                kutu(((a+b)/2, y, z-.04), (b-a, .16, .45), "BejTas")
                kutu(((a+b)/2, y, z+.2), (b-a, .185, .05), "BeyazKirli")
                korkuluk((a, y), (b, y), z+.15, z+.15, False)


@bina("MIMARLIK_INIS")
def mimarlik():
    dis_basamak("282397956")
    dis_basamak("282397958")


@bina("KUTUPHANE_INIS")
def kutuphane():
    dis_basamak("282401517")


@bina("BATI_INIS")
def bati():
    dis_basamak("192135991")


def kol(a, b, z0, z1, ahsap=False):
    # KENT-AG 11b/12. Açık rıhtlar, mavi omurgalar ve kaymaz basamak uçları.
    boy, n, w = math.dist(a, b), 17, 2.4
    d, dh = boy/n, (z1-z0)/n
    with yerel(*a, aci(a, b)):
        for i in range(n):
            x, z = (i+.5)*d, z0+dh*(i+.5)
            kutu((x, 0, z-.035), (d+.018, w, .07), "AhsapAcik" if ahsap else "GriAcik")
            kutu((x+d*.46, 0, z-.012), (.035, w, .031), "BeyazKirli", uzak=False)
            kutu((x+d*.27, 0, z+.002), (.023, w-.16, .006), "GriKoyu", uzak=False)
            if ahsap:
                kutu((x-d*.12, 0, z+.002), (.009, w-.08, .006), "Kahve", uzak=False)
            for y in (-.98, .98):
                kutu((x, y, z-.11), (d*.68, .08, .10), CELIK, uzak=False)
        for y in (-.98, 0, .98):
            profil((0, y, z0-.22), (boy, y, z1-.22), .11, .21, CELIK)
        for y in (-1.17, 1.17):
            korkuluk((0, y), (boy, y), z0, z1)
        yurume(0, boy, z0, z1, w, .19)


def sahanlik(x0, y0, x1, y1, z, zemin=False):
    plaka(dik(x0, y0, x1, y1), z-(.5 if zemin else .16), z,
          "Beton" if zemin else CELIK, "TasDoseme", kati=True)
    if not zemin:
        for y in (y0+.08, y1-.08):
            kutu(((x0+x1)/2, y, z-.21), (x1-x0, .16, .2), CELIK, kati=True)


def ayak(y, h, beton=True):
    for x in (-.89, .89):
        if beton:
            silindir(x, y, -.1, h-.4, .31, "BeyazKirli", 14, kati=True)
            silindir(x, y, .55, 1.67, .4, "Beton", 14, kati=True)
        else:
            kutu((x, y, (h-.54)/2), (.20, .21, h+.26), CELIK, kati=True)
            kutu((x, y, 1.15), (.51, .49, 1.01), "Beton", kati=True)
    if beton:
        kutu((0, y, h-.68), (2.73, .94, .64), "BeyazKirli", kati=True)
        kutu((0, y, h-2.74), (2.22, .56, .46), "BeyazKirli", kati=True)
    else:
        for i in (-1, 1):
            profil((i*.92, y, 1.47), (-i*.92, y, h-.38), .1, .105, CELIK)


@bina("KAMPUS_USTGECIT")
def ustgecit():
    # Mani Seyed Imani 2014, şekil 3.3. Eksen yönü w1009652951.
    # Orta ayak, oyunda asfaltın bittiği şeridin hemen dışında.
    p, q = YOL['w1009652951']
    z0 = KOLLAR["192135995"][4] + .055
    assert z0 == KOLLAR["1009652952"][4] + .055
    h, m = z0 + 6, z0 + 3
    with yerel(39.18-303, -316.72-120, aci(p, q)-90):
        plaka(dik(-1.2, -15, 1.2, 15), h-.15, h, "Beton", "TasDoseme", kati=True)
        for x in (-1.14, 1.14):
            kutu((x, 0, h-.28), (.18, 30, .3), CELIK, kati=True)
            kutu((x, 0, h-.421), (.24, 30, .05), "MaviKoyu", uzak=False)
            # Her 15 m'lik açıklığın ortasında üst başlık 90 cm'den 130 cm'ye çıkar.
            for bas in (-15, 0):
                for i in range(8):
                    y, y1 = bas+i*1.875, bas+(i+1)*1.875
                    r = lambda v: h+.9+.4*max(0,1-abs(v-bas-7.5)/5.625)
                    t, u = r(y), r(y1)
                    profil((x,y,t), (x,y1,u), .104, .096, CELIK)
                    profil((x,y,h+.35), (x,y1,h+.35), .08, .085, CELIK)
                    v = (h+.03, u) if i < 4 else (t, h+.03)
                    profil((x,y,v[0]), (x,y1,v[1]), .075, .076, CELIK)
                    kutu((x,y,(h+t)/2), (.084, .084, t-h+.06), CELIK)
                    kutu((x,y,h+.087), (.12, .21, .17), "MaviGri", uzak=False)
                    yuz([(x,y,h-.06),(x,y1,h-.06),(x,y1,u),(x,y,t)],True)
            kutu((x,15,h+.45), (.084,.084,.94), CELIK)
        for i in range(21):
            kutu((0, -15 + i*1.5, h-.23), (2.24, .10, .16), "MaviKoyu", uzak=False)
        for x in (-.7,-.23,.23,.7):
            kutu((x,0,h-.215), (.072,30,.13), CELIK, uzak=False)
        for y in (-15,0,15):
            ayak(y,h, beton=y!=15)
        # Kuzey. İki kol doğuya iner ve alt sahanlık yaya geçidine döner.
        sahanlik(-1.2,15,1.2,17.4,h)
        korkuluk((-1.17,15),(-1.17,17.37),h,h)
        korkuluk((-1.17,17.37),(1.17,17.37),h,h)
        kol((1.2,16.2),(5.6,16.2),h,m,True)
        sahanlik(5.6,15,7.05,17.4,m)
        for y in (15.03,17.37):
            korkuluk((5.6,y),(7.05,y),m,m)
        for y in (15.3,17.1):
            kutu((6.3,y,m/2),(.19,.19,m),CELIK,kati=True)
            kutu((6.3,y,1.45),(.47,.47,.55),"Beton",kati=True)
        kol((7.05,16.2),(11.45,16.2),m,z0,True)
        sahanlik(11.45,15,13.95,18.3,z0,True)
        korkuluk((11.45,15.03),(13.92,15.03),z0,z0)
        korkuluk((13.92,15.03),(13.92,18.27),z0,z0)
        with yerel(12.7,16.2):
            dokulu_serit(-.8,z0,2.4)

        # Güney. Batıya bakan üst koldan, dik dönüşlü çelik alt kola geçilir.
        sahanlik(-1.2,-17.4,1.2,-15,h)
        korkuluk((1.17,-15),(1.17,-17.37),h,h)
        korkuluk((1.17,-17.37),(-1.17,-17.37),h,h)
        kol((-1.2,-16.2),(-6.8,-16.2),h,m)
        sahanlik(-12.95,-17.4,-6.8,-15,m)
        korkuluk((-6.8,-15.03),(-12.92,-15.03),m,m)
        korkuluk((-12.92,-15.03),(-12.92,-17.37),m,m)
        korkuluk((-10.55,-17.37),(-6.8,-17.37),m,m)
        for x in (-7.5,-12.15):
            for y in (-15.31,-17.09):
                kutu((x,y,m/2),(.18,.18,m),CELIK,kati=True)
                kutu((x,y,.93),(.45,.45,.8),"Beton",kati=True)
        kol((-11.75,-17.4),(-11.75,-22.60),m,z0)
        sahanlik(-12.95,-25,-10.55,-22.60,z0,True)
        korkuluk((-10.58,-22.60),(-10.58,-24.97),z0,z0)
        korkuluk((-10.58,-24.97),(-12.92,-24.97),z0,z0)
        with yerel(-11.75,-23.8,90):
            dokulu_serit(.8,z0,2.4)



def serit(hat, kayma):
    """Köşede iki kenarı aynı kesitte buluştur, keskin ek yeri bırakma."""
    yonler = []
    for a, b in zip(hat, hat[1:]):
        boy = math.dist(a, b)
        yonler.append(((a[1]-b[1])/boy, (b[0]-a[0])/boy))
    for i, p in enumerate(hat):
        a, b = yonler[max(i-1, 0)], yonler[min(i, len(yonler)-1)]
        pay = kayma / (1 + a[0]*b[0] + a[1]*b[1])
        yield (p[0]+(a[0]+b[0])*pay, p[1]+(a[1]+b[1])*pay)


def kapla(hat, en=3, h=.055):
    for t, u, renk in [(-en/2, .14-en/2, "BeyazKirli"), (.14-en/2, en/2-.14, "Parke"),
                        (en/2-.14, en/2, "BeyazKirli")]:
        a, b = list(serit(hat, t)), list(serit(hat, u))
        for i in range(len(hat)-1):
            plaka([a[i], a[i+1], b[i+1], b[i]], -.12, h, "Beton", renk)
    # Tek tam enli yürüme yüzeyi. Aynı üçgenlere Unity'de arazi kesimi uygulanır.
    a, b = list(serit(hat, -en/2)), list(serit(hat, en/2))
    for i in range(len(hat)-1):
        yuz([(*p, h) for p in (a[i], a[i+1], b[i+1], b[i])])


@bina("BATI_YOLU")
def bati_yolu():
    alt = YOL["w192135986"] + YOL["w192135981"][1:]
    kapla(alt)
    for k in (-1, 1):
        a, b = list(serit(alt, k*1.41))[-2:]
        korkuluk(a, b, .055, .055, False)
    ust = YOL["w1375775115"]
    kapla(ust)
    # Alt sahanlığın açık kenarına kısa bağlantı. Karşı yolu kapatma.
    with yerel(39.18-303, -316.72-120, aci(*YOL["w1009652951"])-90):
        plaka(dik(-16.1, -25, -12.95, -22.6), -.12, .061, "Beton", "TasDoseme", kati=True)


# Geçiş w1371271041'in Sağlık Merkezi tarafında. 2022 yürüyüşü 20:28.
# Taş oturma duvarı, alçak bordür, düz üst sahanlık. Rıhtlar yaklaşık.
def cmpe_cadde():
    x, y, x1, y1, alt, ust, n, d, en, *_ = KOLLAR["CMPE"]
    l = math.hypot(x1-x, y1-y)
    n = int(n)
    a = (l - n*d)/2
    b, w, dh = l-a, en/2, (ust-alt)/n
    z0, z1 = alt+.071, ust+.071
    with yerel(x-303, y-120, aci((x,y),(x1,y1))):
        for bas, son, z in [(1.05,a,z0),(b,l-.25,z1)]:
            plaka(dik(bas,-w,son,w), z-.29, z, "Beton", "Parke", kati=True)
            for k in (-1,1):
                kutu(((bas+son)/2, (w-.09)*k,z+.004), (son-bas,.18,.009), "BejTas")
            for q in (bas+.14,son-.14):
                kutu((q,0,z+.003),(.09,en-.38,.006),"Beton",uzak=False)
        for i in range(n):
            t, z = a+i*d, z0+(i+1)*dh
            plaka(dik(t,-w,t+d,w), z-.39,z,"BejTas","TasDoseme")
            kutu((t+.018,0,z-.018),(.064,en+.01,.046),"Krem")
            kutu((t+.07,0,z+.003),(.015,en-.07,.006),"BetonKoyu",uzak=False)
            for j in range(-3,4):
                kutu((t+.27, j*en/8, z+.001), (d-.085,.008,.003), "BetonKoyu", uzak=False)
        yurume(a-.045,b,z0,z1,en)
        # İstinat duvarındaki üç yatay sıra alt meydan boyunca devam eder.
        for i in range(3):
            t, h = a+.20+i*1.16, z0+.39*(i+1)
            plaka(dik(t-2.7,w+i*.46,b+.24,w+(i+1)*.46),alt-.26,h,
                  "TasKaplama","BejTas",kati=True)
            kutu(((t-2.7+b+.24)/2,w+i*.46+.23,h+.023),(b+.24-t+2.72,.5,.052),"BeyazKirli")
        # Çim tarafında rıhtları çevreleyen alçak taş yanak.
        for i in range(n):
            t,z = a+d*i,z0+(i+1)*dh
            plaka(dik(t,-w-.22,t+d,-w),alt-.14,z+.055,"TasKaplama","Krem",kati=True)
        for k in (-1,1):
            plaka(dik(b+.24,w*k-.09,l-.25,w*k+.09), z1-.29,z1+.08,"BejTas","Krem",kati=True)


# Ön cephede üç kısa basamak, iki yanda kesintisiz bağlantı.
# Y=0 iç camın düzlemi, +Y bahçeye bakar. Kapı eşiği +0.32.
def cmpe_avlu(taban):
    z = taban + .058
    # Eski halde parke, kapı önünden birkaç metre önce bitiyordu.
    plan = [(-5.84,7.22),(5.84,7.22),(6,8.8),(5.92,11.04),(5.92,13.86),
            (5.48,14.77),(4.96,15.14),(-4.6,15.14),(-5.64,14.55),(-5.96,13.9),(-5.96,8.82)]
    plaka(plan, taban-.12, z, "Beton", "Parke", kati=True)
    # Eski yeşil adanın kıvrımlı bordürünü döşemenin altında bırak.
    plaka([(-5.86,10.47),(5.86,10.47),(5.86,13.86),(5.44,14.72),
           (4.96,15.12),(-4.56,15.12),(-5.62,14.51),(-5.86,13.87)],
          z-.09,taban+.105,"Beton","Parke",kati=True)
    for k in (-1,1):
        for i in range(3):
            # Üst plaka mevcut taş eşiğe sıfırlanır, alt uç parkeye gömülür.
            v = 7.32 + .385*i
            h = z+(.318-.058)*(3-i)/3
            with yerel(k*4.02, 0):
                plaka(dik(-1.805,v,1.805,v+.385),taban-.09,h,"BejTas","TasDoseme")
                kutu((0,v+.37,h-.013),(3.61,.057,.032),"Krem")
                kutu((0,v+.32,h+.002),(3.60,.011,.005),"BetonKoyu",uzak=False)
        with yerel(k*4.02, 8.475, -90):
            yurume(0, .92, z, taban+.318, 3.61)
            yurume(.92, 1.26, taban+.318, taban+.318, 3.61)
        # Alt meydanın yan bordürleri bitki adalarını döşemeden ayırır.
        kutu((k*5.95,11.34,z+.028),(.14,5.08,.15),"BejTas",kati=True)
        kutu((k*5.95,11.34,z+.11),(.16,5.08,.022),"Krem")
        for y in (8.91, 12.11):
            kutu((3.97*k,y,z+.003),(3.56,.067,.007),"BejTas",uzak=False)
    # Alçak bahçe duvarındaki kapaklar.
    for k in (-1,1):
        kutu((k*2.18,9.463,taban+.452),(.14,1.89,.043),"BeyazKirli",uzak=False)
    # Genişleyen sahanlığın iki ucunda dikim alanına kadar alçak kapak.
    for u in (-6.35,6.35):
        plaka(dik(u-.52,5.9,u+.52,8.24),taban-.16,taban+.36,"BejTas","BeyazKirli",kati=True)
        kutu((u,7.07,taban+.385),(1.075,2.39,.06),"Krem")
    # Basamak ayağındaki ince su kanalı.
    for u in (-4.0,4.0):
        kutu((u,8.61,z+.003),(3.5,.10,.01),"GriKoyu",uzak=False)
        for i in range(32):
            kutu((u-1.70+i*.11,8.61,z+.009),(.025,.09,.01),"Metal",uzak=False)


def cmpe_masa(x, y, don, z):
    # Karedeki bağlanmış kırmızı şemsiye ve ahşap piknik masası.
    with yerel(x, y, don, z):
        for i in range(6):
            kutu((0, (i-2.5)*.142, .785), (1.98,.132,.053), "Kahve" if i%2 else "KahveKoyu")
        kutu((0,0,.74),(1.97,.8,.093),"KahveKoyu",kati=True)
        for k in (-1,1):
            for t in (-1,1):
                profil((k*.65,t*.6,0),(k*.65,t*.17,.77),.084,.10,"KahveKoyu")
            kutu((k*.65,0,.365),(.094,1.8,.106),"KahveKoyu")
            kutu((0,k*.75,.456),(1.98,.32,.073),"Kahve",kati=True)
            kutu((0,k*.75,.495),(1.96,.007,.005),"KahveKoyu",uzak=False)
        silindir(0,0,.02,2.92,.03,"BeyazKirli",10)
        silindir(0,0,.82,2.59,.218,"Kirmizi",10,r2=.092)
        silindir(0,0,2.59,2.84,.092,"Kirmizi",10,r2=.045)
        silindir(0,0,2.56,2.63,.104,"Beyaz",10)
        silindir(0,0,.92,.958,.226,"Beyaz",10)
        silindir(0,0,2.84,2.95,.055,"Metal",10)
        for i in range(5):
            with yerel(don=i*72):
                profil((0,.212,.82),(0,.085,2.565),.019,.019,"Kirmizi",uzak=False)
        # Gövde ve ayaklar tek çarpışma hacmi.
        K.carpisma_kutu((0,0,.37),(1.73,1.30,.74))


@bina("CMPE_MERDIVEN")
def cmpe_bahce():
    cmpe_cadde()
    taban = KOLLAR["CMPE"][4]
    with yerel(-69.1,61.5,21.4):
        with yerel(37.1,37.5,-45):
            cmpe_avlu(taban)
            cmpe_masa(1.58,12.96,3,taban+.105)
