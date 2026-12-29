"""Sınır kuşağı. Blender dışında NumPy ve OpenCV ile yüksekliği ve dokuları üretir."""
from pathlib import Path
import sys

import cv2
import numpy as np

from doku import boya, dose, gurultu, karistir, yumusat, bulanik

cv2.setNumThreads(3)

YARI, KOSE, DERINLIK = 1000.0, 260.0, 620.0
DUZ = (YARI - KOSE) * 2
CEVRE = (DUZ + KOSE * np.pi / 2) * 4
IC, DIS = 900, 1200


def halka(s, d):
    """Yuvarlak karenin iç çevresinde s=0..1, dışarıya doğru d metre."""
    kenar = np.floor((s % 1) * 4)
    u = (4 * (s % 1) - kenar) * CEVRE / 4
    a = np.maximum(0, u - DUZ) / KOSE
    x = DUZ / 2 + (KOSE + d) * np.cos(a)
    y = np.minimum(u, DUZ) - DUZ / 2 + (KOSE + d) * np.sin(a)
    c, b = np.cos(kenar * np.pi / 2), np.sin(kenar * np.pi / 2)
    return x * c - y * b, x * b + y * c


# İlk 8 dilimi önceki üreticiyle birebir aynı örnekle. cevre_yol.py ve
# bolge_cevre.py bu alana asfalt, tünel ağzı ve 30 m beton galeri oturtuyor.
def eski_gurultu(p, seed):
    i = np.floor(p).astype(np.int64)
    f = yumusat(0, 1, p - i)
    r = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1])
        q = i + o
        h = (q[..., 0] * 374761393 + q[..., 1] * 668265263 +
             q[..., 2] * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        v = ((h ^ (h >> 16)) & 0xFFFF) / 65535.0
        r += v * np.prod(np.where(o, f, 1 - f), -1)
    return r


def etek():
    def fbm(p, seed):
        return sum(eski_gurultu(p * 2.03**k + 9.1*k, seed + k) * .5**(k+1) for k in range(4))

    s, d = np.meshgrid(np.arange(IC) / IC, DERINLIK * (np.arange(9) / 45)**1.25, indexing="ij")
    x, y = halka(s, d)
    p = np.stack([x, y, np.zeros_like(x)], -1) / 330
    q = p * 1.05
    dag, agirlik = 0, 1
    for k in range(5):
        v = (1 - np.abs(2 * eski_gurultu(q, 11 + k) - 1))**2 * agirlik
        dag += .5**(k + 1) * v
        agirlik = np.clip(v * 1.6, 0, 1)
        q = q * 2.07 + 17.3
    dag *= .45 + .9 * fbm(p * .55, 3)
    h = yumusat(0, 70, d) * (10 + 26 * fbm(p * 3.2, 40))
    h += yumusat(0, 330, d)**1.25 * (135 + 500*dag + 16*(fbm(p * 11, 60) - .5))
    h -= 3 * (1 - yumusat(0, 14, d))
    return s, d, h


def ornek(h, s, d):
    """Yatayda periyodik, düşeyde uç satırları tekrarlayan piksel merkezi örneklemesi."""
    x = (s * h.shape[1] - .5).astype(np.float32)
    y = (d / DERINLIK * h.shape[0] + 1.5).astype(np.float32)
    return cv2.remap(np.pad(h, ((2, 2), (0, 0)), mode="edge"),
                     x, y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


def erozyon(h, dx, dy):
    """Her hücrede yağışı eğime göre aşağıdaki komşulara dağıt.
    Havza büyüdükçe yarıntı derinleşir. Geniş tabanlı aşınımı önce yap,
    son geçişlerde küçük derelerin izini ve çökeltiyi koru.
    """
    yonler = [(i, j, 1 / np.hypot(i * dy, j * dx)) for i in (-1, 0, 1)
              for j in (-1, 0, 1) if i or j]
    for genislik, kuvvet in [(3.8, 16), (2.0, 12), (1.15, 8), (.65, 4)]:
        akim = []
        for i, j, oran in yonler:
            fark = np.maximum(0, h - np.roll(h, (-i, -j), (0, 1))) * oran
            if i:
                fark[-1 if i > 0 else 0] = 0
            akim.append(fark**3)
        toplam = np.maximum(sum(akim), 1e-6)
        pay = [f / toplam for f in akim]
        su = np.ones_like(h)
        for _ in range(23):
            su = 1 + sum(np.roll(su * p, (i, j), (0, 1)) for p, (i, j, _) in zip(pay, yonler))
        yatak = np.log1p(su) * .36
        egim = np.hypot(np.gradient(h, axis=0) / dy, np.gradient(h, axis=1) / dx)
        asinma = bulanik(yatak * yumusat(.13, .79, egim), genislik)
        h -= kuvvet * (asinma - .73 * bulanik(asinma, genislik * 3 + 2))
        h = bulanik(h, .53)
    return h, yatak


def arazi(ic):
    # Yaklaşık 4 m aralıklı örnekler, s dikişi dahil çevrimli.
    w, n = 2048, 160
    d, s = np.indices((n, w), np.float32)
    s = (s + .5) / w
    d = (d + .5) * (DERINLIK / n)
    x = s * float(CEVRE)
    # Biri uzun ana sırt, diğeri alçak ve kesintili iki kıvrım.
    # Yatayda ve derinlikte farklı ölçekli kırıklar simetriyi bozar.
    def g(seed, boy, en=None, u=x, v=d):
        return gurultu(seed, u, v, float(CEVRE), 2400, boy, en or boy)

    u = x + 39*g(15, 146) + 15*g(16, 70) + 5*g(17, 26)
    v = d + 47*g(18, 198) + 18*g(19, 95) + 5*g(20, 38)

    def kat(seed, boy, en):
        return g(seed, boy, en, u, v)

    ana = 445 + 71*g(41, 410, 1480) + 30*g(42, 163, 1000)
    yuk = 222 + 87*kat(26, 560, 1520) + 61*kat(28, 202, 680)
    yaricap = 296 + 50*kat(32, 305, 365)
    fark = (v - ana) / yaricap
    sirt = np.maximum(0, 1 - (fark*fark + .024)**.56 + .11)
    omuz = 240 + 49*g(50, 310, 1130)
    on = np.maximum(0, 1 - np.abs((v - omuz) / 160)**1.44)
    tepe = 55 + 77*kat(48, 294, 810) + 42*kat(49, 130, 342)
    z = np.maximum(sirt * yuk, on * tepe)
    z += 28*kat(52, 125, 185) + 13*kat(54, 62, 88)
    z += 23*(.4 - np.abs(kat(60, 82, 240))) + 9*(.4 - np.abs(kat(61, 39, 84)))
    z += 5*kat(62, 29, 48) + 2.3*kat(63, 17, 24) + 1.1*g(64, 9)
    # Dirençli kireçtaşı tabakaları ve aralarındaki daha yumuşak bantlar.
    tabaka = z + 22*g(79, 185, 298) + 5*g(81, 40)
    z += 3.1 * np.tanh(2*np.sin(tabaka * .146)) + 1.7 * np.sin(tabaka * .28)
    z = 42 + 21*yumusat(55, 260, d) + z * yumusat(39, 263, d)
    z -= 70 * yumusat(515, DERINLIK, d)
    z = np.maximum(z, 35 + 23*yumusat(60, 280, d) + 27*kat(30, 195, 160))
    # Kaya duvarlarından kopan malzemenin oluşturduğu yelpazeler.
    # Üst kesimlerin altına, yamaç aşağı süzülen bir moloz konisi oturt.
    z = bulanik(z, 1.25)
    koni = z.copy()
    for i in range(n-2, 0, -1):
        ust = koni[i+1]
        koni[i] = np.maximum(koni[i], np.maximum(.54*ust + .23*(np.roll(ust, 1) +
                             np.roll(ust, -1)) - 3.64, ust - 4.3))
    z = karistir(z, koni, .76)
    z, yatak = erozyon(z, float(CEVRE) / w, DERINLIK / n)
    # İlk sıraların eğiminden gelen küçük tepeleri geçişte sürdür.
    _, mesafe, kot = ic
    bitis = float(mesafe[0, -1])
    col = (s * IC).astype(np.float32)
    row = np.maximum(0, d / DERINLIK)**.8 * 45
    taban = cv2.remap(kot.T.astype(np.float32), col, np.minimum(row, 8),
                      cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    taban += np.maximum(0, d - bitis) * (.41 + .29*g(68, 120))
    z = karistir(taban, z, yumusat(bitis, 176 + 40*g(69, 123), d))
    z += (15*kat(75, 85, 140) + 8*kat(76, 38, 67)) * yumusat(bitis, 139, d) * yumusat(256, 155, d)
    # Basamakların kenarını ve akış yönündeki yarıkları son çökelmeden sonra aç.
    sert = yumusat(46, 186, z) * yumusat(82, 207, d)
    kirik = .65*kat(74, 39, 83) + .35*kat(75, 18, 36)
    z += sert * (6*kirik + 7*np.abs(kat(73, 20, 53)) +
                 2.7*np.tanh(3*np.sin((z + 34*g(87, 156) + 9*kirik)*.164)))
    return z, yatak


def ag(ic, z, out):
    # 900x9 orijinal etek. Dışta daha uzun köşe yaylarına daha fazla örnek ver.
    s0, d0, h0 = ic
    x0, y0 = halka(s0, d0)
    ilk = np.stack([x0, y0, h0, s0, d0 / DERINLIK], -1).reshape(-1, 5)
    i = np.arange(IC*9).reshape(IC, 9)
    j = np.roll(i, -1, axis=0)
    dort = np.stack([i[:, :-1], i[:, 1:], j[:, 1:], j[:, :-1]], -1).reshape(-1, 4)

    uzunluk = 2*np.pi*350
    a = np.arange(DIS) / DIS * (CEVRE + uzunluk)
    k = np.floor(a / ((CEVRE + uzunluk) / 4))
    u = a - k * ((CEVRE + uzunluk) / 4)
    s1 = k/4 + (np.minimum(u, DUZ) + np.maximum(0, u - DUZ) * KOSE / (KOSE + 350)) / CEVRE
    s, d = np.meshgrid(s1, np.linspace(d0[0, -1], DERINLIK, 48)[1:])
    h = ornek(bulanik(z, .74), s, d)
    x, y = halka(s, d)
    dis = np.stack([x, y, h, s, d / DERINLIK], -1).reshape(-1, 5)
    # İki çözünürlük arasını tek tek birleştir. Dikişte ortak tepe kullan.
    gecis = []
    i = j = 0
    while i < IC or j < DIS:
        a = (i % IC) * 9 + 8
        b = len(ilk) + j % DIS
        if j == DIS or (i < IC and (i + .5) / IC < .5*(s1[j] + (s1[j+1] if j+1 < DIS else 1))):
            gecis.append((a, b, (i+1) % IC * 9 + 8))
            i += 1
        else:
            gecis.append((a, b, len(ilk) + (j+1) % DIS))
            j += 1

    # En kısa köşegeni kullan. FBX'te uzak sırtlar açıkça üçgenlenir.
    pts = np.vstack((ilk, dis))
    i = np.arange(h.size).reshape(h.shape) + len(ilk)
    j = np.roll(i, -1, axis=1)
    q = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)
    kot = pts[:, 2][q]
    cevir = np.abs(kot[:, 1] - kot[:, 3]) < np.abs(kot[:, 0] - kot[:, 2])
    q[cevir] = np.roll(q[cevir], -1, axis=1)
    tri = np.vstack((gecis, q[:, [0, 1, 2]], q[:, [0, 2, 3]]))
    np.savez(out, points=pts, quads=dort, triangles=tri)
    print("Sirtlar (m) min/medyan/maks", np.percentile(h.max(0), [0, 50, 100]))
    print("Dugum", len(pts), "ucgen", 2*len(dort) + len(tri))


if __name__ == "__main__":
    yol = Path(sys.argv[1])
    ic = etek()
    z, yatak = arazi(ic)
    ag(ic, z, yol)
    boya(yol.parent, z, yatak, float(CEVRE), DERINLIK, KOSE, DUZ, ornek)
    dose(yol.parent)
