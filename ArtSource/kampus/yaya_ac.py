"""Kampüsün son peyzaj geçişi. Depo kökünde py -3 ArtSource/kampus/yaya_ac.py
önizler, --yaz sonucu Yerlesim.bytes ve iki ot maskesine işler. Peyzaj, Salamis ve çevre üretiminden
sonra çalıştırılır. Yalnızca NumPy gerekir, objbase.txt dökümü gerektirmez.
"""
import argparse
import json
import math
import struct
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent
VERI = D.parents[1] / "Assets/KAOS/Features/Kampus/Data"
HEDEF = VERI / "Yerlesim.bytes"
ADET, KAYIT = struct.Struct("<i"), struct.Struct("<6f")
ARAMA = 18  # yarım metrelik adımlarla en çok 9 m
# KampusCizer kapsül yarıçapı / örnek ölçeği (KampusKontrol/objbase.txt).
GOVDE = dict(biber=.34, cam=.26, dut=.20, ficus=.22, hurma=.40, kazuarina=.24,
             okaliptus=.40, palmiye=.31, servi=.55, topiari=.10, zeytin=.17)
YAYA = dict(steps=1.1, path=1.1, footway=1.5, pedestrian=1.5)
ARAC = dict(service=2.9, residential=3.5, tertiary=4, unclassified=3.25,
            secondary=4, secondary_link=3, primary=4.5, trunk=4.25)


def oku(veri):
    adlar = (VERI / "Yerlesim_turler.txt").read_text(encoding="utf-8-sig").splitlines()
    if ADET.unpack_from(veri)[0] != len(adlar):
        raise ValueError("Tür sayısı uyuşmadı")
    i = ADET.size
    for ad in adlar:
        adet = ADET.unpack_from(veri, i)[0]
        i += ADET.size
        if adet < 0 or i + adet * KAYIT.size > len(veri):
            raise ValueError(ad)
        yield ad, range(i, i + adet * KAYIT.size, KAYIT.size)
        i += adet * KAYIT.size
    if i != len(veri):
        raise ValueError("Dosya sonu uyuşmadı")


def yollar():
    # Kampüs metreleri. Dünya konumu için x + 303 ve z + 120.
    katman = json.loads((D / "kampus_osm.json").read_text(encoding="utf-8"))["katman"]
    hucreler = defaultdict(list)
    for q in katman["yol"]:
        t = q["etiket"]
        tur = t.get("highway")
        genislik = YAYA.get(tur, ARAC.get(tur))
        if not genislik or not q.get("kampus_ici") or t.get("area") == "yes":
            continue  # Meydan çokgenleri çim adaları da içerir.
        if any(t.get(k) == "yes" for k in ("bridge", "tunnel", "indoor")):
            continue
        for hat in q.get("cizgi", []):
            for (x, z), (u, v) in zip(hat, hat[1:]):
                dx, dz = u - x, v - z
                uzunluk2 = dx * dx + dz * dz
                if not uzunluk2:
                    continue
                for i in range(int((min(x, u)-6)//12), int((max(x, u)+6)//12)+1):
                    for j in range(int((min(z, v)-6)//12), int((max(z, v)+6)//12)+1):
                        hucreler[i, j].append((x, z, dx, dz, uzunluk2, tur, genislik))
    return hucreler


def temizle(veri, ayrinti=False):
    gruplar = list(oku(veri))
    hatlar = yollar()
    with np.load(D / "kampus_peyzaj_ilk.npz") as ilk:
        asfalt, parke, bina = (np.unpackbits(ilk[k]).reshape(2048, 2048)
                               for k in ("asfalt", "parke", "bina"))
    # Son üretimin çim maskesi. 0, çim olmayan yüzey.
    bitki = (VERI / "Ot.bytes").read_bytes()

    def piksel(x, z):
        return math.floor((820-z)*2048/1680), math.floor((x+720)*2048/1360)

    def cakis(x, z, r, hedef=False):
        j, i = piksel(x, z)
        if not (0 <= i < 2048 and 0 <= j < 2048):
            return
        # Üst geçidin kuzey kolunda gövdenin yanı sıra taçlar da
        # sahanlık ve merdivene girebilir. Yüksek dallara yer bırak.
        if -270 < x < -240 and -436 < z < -407:
            u = .92885*(x+263.82) - .37046*(z+436.72)
            v = .37046*(x+263.82) + .92885*(z+436.72)
            if -2.7 < u < 14.4 and 13.45 < v < 19.5:
                return "ustgecit"
        for a, b, dx, dz, uzunluk2, tur, en in hatlar.get((x//12, z//12), ()):
            t = min(1., max(0., ((x-a)*dx + (z-b)*dz)/uzunluk2))
            mesafe = math.hypot(x-a-t*dx, z-b-t*dz)
            if hedef:
                if mesafe < en + r + .35:
                    return tur
            elif tur in YAYA:
                # Kenar dikimlerini koru. Gövdenin geçiş şeridine girmesi gerekir.
                if mesafe < r + (en-.25 if parke[j, i] or tur == "steps" else .80):
                    return tur
            elif asfalt[j, i] and mesafe < min(en-.4, 2.5) + r:
                return tur

    dolu = defaultdict(list)
    for ad, konumlar in gruplar:
        tur = ad.split("_")[0]
        if tur in ("ot", "cayir", "cicek"):
            continue
        for konum in konumlar:
            x, _, z, _, s, _ = KAYIT.unpack_from(veri, konum)
            dolu[x//4, z//4].append((x, z, 2.4 if tur in GOVDE else 1.5))

    # En yakından başla. Aynı girdi her zaman aynı sonucu üretir.
    adaylar = sorted((i*i+j*j, i/2, j/2) for i in range(-ARAMA, ARAMA+1) for j in range(-ARAMA, ARAMA+1)
                     if 0 < i*i+j*j <= ARAMA**2)

    def cim_bul(x, z, r):
        for _, dx, dz in adaylar:
            u, v = x + dx, z + dz
            j, i = piksel(u, v)
            if not (1 <= i < 2047 and 1 <= j < 2047):
                continue
            if not ((bitki[j*512+i//4] >> (2*(i%4))) & 3):
                continue
            if parke[j, i] or asfalt[j, i] or bina[j-1:j+2, i-1:i+2].any() or cakis(u, v, r, True):
                continue
            if any((u-a)**2+(v-b)**2 < pay**2
                   for h in (-1, 0, 1) for k in (-1, 0, 1)
                   for a, b, pay in dolu.get((u//4+h, v//4+k), ()) if (a, b) != (x, z)):
                continue
            dolu[u//4, v//4].append((u, v, 2.4))
            return u, v

    say = Counter()
    cikti = bytearray(veri)
    for ad, konumlar in gruplar:
        oran = GOVDE.get(ad.split("_")[0])
        if oran is None:
            continue
        for no, konum in enumerate(konumlar):
            x, _, z, _, s, _ = KAYIT.unpack_from(veri, konum)
            r = oran * s
            tur = cakis(x, z, r)
            if not tur:
                continue
            yer = cim_bul(x, z, r)
            if yer is None:
                raise ValueError(f"{ad} {no} için 9 m içinde güvenli çim yok")
            say[tur] += 1
            if ayrinti or tur == "steps":
                print(ad, no, tur, f"({x+303:.2f}, {z+120:.2f})", "->",
                      f"({yer[0]+303:.2f}, {yer[1]+120:.2f})")
            # Başlıkları ve örnek sırasını koru. Y, yön ve ölçeklere dokunma.
            struct.pack_into("<f", cikti, konum, yer[0])
            struct.pack_into("<f", cikti, konum+8, yer[1])
    # Unity'de yerden denetlenen, noktasal geçişler. Konum anahtarı
    # sayesinde ikinci çalıştırma aynı nesneyi tekrar taşımaz.
    duzelt = {
        "cali_0": [(380, 111.5, 382, 109)],
        "cali_1": [(-19.79, -332.46, -20.4, -330.4), (-16.07, -334.25, -16.5, -337.4)],
        "cit_0": [(380.62, 111.20, 380.95, 109.45), (381.35,111.22,381.68,109.47),
                  (254.36,240.39,252.57,241.17), (254.73,241.31,252.97,242.08),
                  (255.11,242.22,253.37,243), (255.48,243.14,253.77,243.92),
                  (255.85,244.06,254.17,244.83), (275.75,253.64,277.8,253.21),
                  (276.21,254.01,278.42,253.68)],
        "cop": [(262.84,240.31,265.69,240.58)],
        "begonvil_0": [(264.52,237.11,266.13,235.84)],
        "cayir_0": [(255.58,238.88,252.61,241.66)],
        "bank": [(533.83, -305.90, 531.7, -305.35)],
        "ficus_1": [(59.46, -300.72, 61.4, -301.1)],
    }
    for ad, konumlar in gruplar:
        if ad not in duzelt:
            continue
        for konum in konumlar:
            x, _, z, *_ = KAYIT.unpack_from(cikti, konum)
            for a, b, u, v in duzelt[ad]:
                if math.hypot(x+303-a, z+120-b) < .06:
                    struct.pack_into("<f", cikti, konum, u-303)
                    struct.pack_into("<f", cikti, konum+8, v-120)
                    if ad == "bank":
                        struct.pack_into("<f", cikti, konum+12, -31.9)
                    say[ad] += 1
    # Çevre çiti kuzeyde yaya geçidinden de geçiyor. Kuzey sahanlığının
    # çıkışındaki iki parçayı ayır, kayıt sırası veya numarasına bağımlı olma.
    for ad, konumlar in gruplar:
        if ad != "parmaklik3" or not konumlar:
            continue
        bas = konumlar.start
        kalan = bytearray()
        for konum in konumlar:
            x, _, z, *_ = KAYIT.unpack_from(cikti, konum)
            if any(math.hypot(x+303-a, z+120-b) < .08
                   for a, b in ((55.27, -303.73), (58.45, -304.83))):
                say["cit"] += 1
            else:
                kalan.extend(cikti[konum:konum+KAYIT.size])
        ADET.pack_into(cikti, bas-ADET.size, len(kalan)//KAYIT.size)
        cikti[bas:konumlar.stop] = kalan
        break
    print("Toplam", sum(say.values()), dict(say))
    return bytes(cikti)


def cmpe_bahcesi(veri):
    """CMPE ana cephesinin iki yanındaki çamlar, 20:55 ve 20:58'deki görünüş."""
    gruplar = list(oku(veri))
    cikti = bytearray(ADET.pack(len(gruplar)))
    for ad, aralik in gruplar:
        kayit = bytearray(veri[aralik.start:aralik.stop])
        if ad == "cam_0":
            # Koordinatla denetle. Sonraki peyzaj üretiminde sıra değişebilir.
            for a, b, yon, boy in [(264.04,234.41,122.,.76),(251.53,239.70,-34.,.79)]:
                if not any(math.hypot(x+303-a, z+120-b) < .1
                           for x, _, z, *_ in KAYIT.iter_unpack(kayit)):
                    kayit.extend(KAYIT.pack(a-303, 0., b-120, yon, boy, 1.))
        cikti.extend(ADET.pack(len(kayit)//KAYIT.size))
        cikti.extend(kayit)
    return bytes(cikti)


def otlari_ac(yol):
    """İki maske farklı dünya sınırlarına sahip. Yolu ikisinde de temizle."""
    # (sol sınırın eksisi, kuzey sınırı, genişlik, yükseklik) kampüs uzayında.
    sol, kuz, en, boy = (720, 820, 1360, 1680) if yol.name == "Ot.bytes" else (1303, 880, 2000, 2000)
    ham = bytearray(yol.read_bytes())
    once = bytes(ham)
    yollar = {q["id"]: q["cizgi"][0] for q in
              json.loads((D / "kampus_osm.json").read_text(encoding="utf-8"))["katman"]["yol"]
              if q.get("cizgi")}

    def temiz_serit(a, b, r):
        x, z = a
        dx, dz = b[0]-x, b[1]-z
        # Piksel merkezleri. Kümenin dış yaprakları için de pay bırak.
        for j in range(math.floor((kuz-max(z,b[1])-r)*2048/boy),
                       math.ceil((kuz-min(z,b[1])+r)*2048/boy)):
            for i in range(math.floor((sol+min(x,b[0])-r)*2048/en),
                           math.ceil((sol+max(x,b[0])+r)*2048/en)):
                u, v = (i+.5)*en/2048-sol-x, kuz-(j+.5)*boy/2048-z
                t = max(0., min(1., (u*dx+v*dz)/(dx*dx+dz*dz)))
                if math.hypot(u-dx*t, v-dz*t) < r:
                    k = j*2048+i
                    ham[k//4] &= ~(3 << (2*(k%4)))

    for no in ["192135986", "192135981", "192135991", "1375775115", "1009652952",
               "192135995", "282397956", "282397958", "282401517"]:
        hat = yollar["w"+no]
        for a, b in zip(hat, hat[1:]):
            temiz_serit(a, b, 2.23 if no.startswith("282") else 2.33)
    # CMPE alt avlu, sahanlık ve üst geçidin iki ucu.
    temiz_serit((-45.25,117.01), (-42.55,123.18), 6.6)
    temiz_serit((-31.60,134.4), (-23.2,141.8), 4.37)
    temiz_serit((-287.5,-453.7), (-283.5,-454.7), 2.45)
    temiz_serit((-246.5,-427.0), (-245.1,-424.5), 2.22)
    if once != ham:
        print("Ot maskesi", sum(a != b for a, b in zip(once, ham)), "bayt")
    return ham


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yaz", action="store_true")
    p.add_argument("--ayrinti", action="store_true")
    ayar = p.parse_args()
    veri = HEDEF.read_bytes()
    sonuc = cmpe_bahcesi(temizle(veri, ayar.ayrinti))
    if ayar.yaz and sonuc != veri:
        if cmpe_bahcesi(temizle(sonuc)) != sonuc:
            raise ValueError("İkinci geçişte sonuç değişti")
        HEDEF.write_bytes(sonuc)
    for yol in (VERI / "Ot.bytes", VERI / "OtCevre.bytes"):
        ot = otlari_ac(yol)
        if ayar.yaz and ot != yol.read_bytes():
            yol.write_bytes(ot)
