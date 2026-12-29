"""Halka ve dünya uzayında döşenen ayrıntılar. Renkler sRGB, diğer veriler doğrusal."""
import cv2
import numpy as np


def karistir(a, b, t):
    return a + (b - a) * t


def yumusat(a, b, x):
    t = np.clip((x-a) / (b-a), 0, 1)
    return t*t*(3-2*t)


def gurultu(seed, x, y, w, h, boy, en):
    """İki yönde periyodik. Örnek adımını tam periyot sayısına uydur."""
    nx, ny = max(2, round(w/boy)), max(2, round(h/en))
    a = np.random.default_rng(seed).random((ny, nx), np.float32)*2 - 1
    return cv2.remap(a, (x*(nx/w)).astype(np.float32), (y*(ny/h)).astype(np.float32),
                     cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP)


def bulanik(a, r):
    """Halka uçlarında sar. Geniş filtreleri küçültülmüş alanda uygula."""
    if r > 5:
        k = 2 if r < 13 else 4
        small = cv2.resize(a, (a.shape[1]//k, a.shape[0]//k), interpolation=cv2.INTER_AREA)
        b = np.pad(bulanik(small, r/k), ((0, 0), (1, 1)), mode="wrap")
        return cv2.resize(b, (a.shape[1]+2*k, a.shape[0]), interpolation=cv2.INTER_LINEAR)[:, k:-k]
    pay = int(4*r) + 1
    src = np.pad(a, ((0, 0), (pay, pay)), mode="wrap")
    return cv2.GaussianBlur(src, (0, 0), r)[:, pay:-pay]


def kaydet(yol, rgb):
    pixels = np.uint8(np.clip(rgb*255 + .5, 0, 255))
    # UV'nin sol alt köşesi (0,0), PNG'nin ilk satırı üstte.
    channels = [2, 1, 0, 3][:rgb.shape[2]]
    if not cv2.imwrite(str(yol), pixels[::-1, :, channels], [cv2.IMWRITE_PNG_COMPRESSION, 3]):
        raise OSError(str(yol))


def renk(a, b, t):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    return karistir(a, b, t[..., None])


def normal(x, y, z):
    v = np.stack((x, y, z), -1)
    return .5 + .5*v / np.linalg.norm(v, axis=2, keepdims=True)


def boya(yol, z, yatak, cevre, derinlik, kose, duz, ornek):
    w, n = 4096, 512
    d, s = np.indices((n, w), np.float32)
    s = (s+.5)/w
    d = (d+.5)*(derinlik/n)
    h = ornek(z, s, d)
    su = ornek(yatak, s, d)
    x = s*cevre

    def g(seed, boy, en=None, u=x, v=d):
        return gurultu(seed, u, v, cevre, 1800, boy, en or boy)

    # Dış köşelerin yayları t arttıkça uzar. O bölgede metre başına
    # gerçek eğimi hesapla. Halka U yönü teğet, V yönü dağın dışı.
    ds = cevre/w * (1 + d/kose * yumusat(duz-6, duz+6, x % (cevre/4)))
    dt = derinlik/n

    def turev(kot):
        return ((np.roll(kot, -1, 1)-np.roll(kot, 1, 1))/(2*ds),
                np.gradient(kot, axis=0)/dt)

    a, b = turev(bulanik(h, 3.3))
    egim = np.hypot(a, b)
    oyuk = (bulanik(h, 8)-h)/10
    vadi = (bulanik(h, 24)-h)/29
    kirik = g(9, 28, 43) + .5*g(10, 13) + .24*g(11, 6)
    damar = g(1, 72, 90) + .57*g(2, 32) + .31*g(3, 13) + .17*g(4, 5)
    u = x + 13*g(5, 59) + 5*g(6, 26) + 1.6*g(7, 8)
    # Dikey yarıklar ve eğik tabakalanma, tüm dağı saran eş yükselti çizgisi yok.
    catlak = np.abs(g(12, 13, 55, u)) + .39*np.abs(g(13, 5, 32, u))
    kat = h + 21*g(14, 119) + 7*kirik
    serit = g(15, 64, 9, x, kat) + .45*g(16, 34, 4.8, x, kat)
    tane = g(17, 3.4, 2.9)
    fundalik = g(18, 10, 8) + .59*g(19, 4, 3) + .37*tane
    yayilim = .52*damar - .23*fundalik - .33*kirik + .15*serit + .13*tane
    bitki = yumusat(1.42, .82, egim*.70 + .0041*h + yayilim - .12*oyuk)
    bitki = np.maximum(bitki, yumusat(24, 6, h))
    kar = yumusat(345, 382, h + 24*kirik + 14*serit + 26*oyuk) * yumusat(1.55, .52, egim)
    bitki *= 1-kar
    moloz = ((1-bitki)*(1-kar)*yumusat(1.36, .56, egim + .24*kirik) *
             yumusat(-.15, .51, .61*oyuk + .4*vadi + .31*su + .17*damar + .1*tane))
    kaya = (1-bitki)*(1-kar)-moloz
    # Kireçtaşı çıkıntıları açık, erozyonla açılmış çatlak ve oluklar koyu.
    kabuk = (2.7*kirik + 2.1*catlak + 1.12*serit + .52*tane - 1.47*su)
    ince = h + kabuk*(.28+.78*kaya) + bitki*.84*fundalik
    p, q = turev(ince)
    # Ayrıntı normalini kaba yüzeyin yerel teğet sistemine döndür.
    # Böylece örgünün kendi eğimi shader'da ikinci kez eklenmez.
    l = np.sqrt(1 + a*a + b*b)
    t = np.sqrt(1 + a*a)
    nx = (a-p)/t
    ny = (b*(1+a*p)-(1+a*a)*q)/(t*l)
    nz = np.maximum((1+a*p+b*q)/l, .67)
    kaydet(yol/"DagNormal.png", normal(nx, ny, nz))
    ao = np.clip(.99 - .23*np.maximum(oyuk, 0) - .24*np.maximum(vadi, 0) -
                 .10*np.maximum(bulanik(ince, 1.2) - ince, 0) - .07*su, .41, 1)
    kaydet(yol/"DagMaske.png", np.stack((kar, bitki, moloz, ao), -1))

    ton = (.56+.19*damar+.23*serit+.14*kirik+.13*tane+.41*(catlak-.5)
           -.19*oyuk-.16*su)
    c = renk((96, 93, 91), (206, 190, 163), ton)
    c = renk(c, renk((112, 98, 78), (191, 166, 131), .52+.25*kirik+.17*tane), moloz)
    maki = (.55 + .37*g(70, 77) + .26*damar + .15*fundalik + .24*kirik -
            .12*su - .21*yumusat(15, 100, h))
    yesil = renk((43, 63, 42), (136, 141, 69), maki)
    yesil += (12*fundalik + 9*tane)[..., None]
    c = renk(c, yesil, bitki)
    c = renk(c, (226, 232, 235), kar)
    kaydet(yol/"Daglar.png", c/255)
    print("Kar, bitki, moloz, AO", *(round(float(a.mean()), 4) for a in (kar, bitki, moloz, ao)))


def dose(yol):
    """Dünya koordinatında iki yönde de kesintisiz döşenen 24 ve 9 m desenler."""
    n = 1024
    y, x = np.indices((n, n), np.float32)

    def g(seed, boy, en=None, u=x, v=y):
        return gurultu(seed, u, v, n, n, boy, en or boy)

    a = g(1, 135) + .52*g(2, 60) + .27*g(3, 30) + .14*g(4, 14)
    u = x + 27*a + 3*g(5, 8)
    v = y + 21*g(6, 180) + 8*g(7, 56) + 3*g(8, 18)
    k = g(9, 136, 51, u, v) + .45*g(10, 61, 19, u, v)
    c = np.abs(g(11, 68, 170, u, v))
    kirik = yumusat(.025, .15, c) + .55*yumusat(.016, .09, np.abs(k))
    bant = np.tanh(3*g(12, 80, 13, u, v)) + .58*g(13, 23, 7, u, v)
    ince = g(14, 9) + .65*g(15, 4) + .42*g(16, 1.7)
    kot = 2.9*k + 1.7*a + 1.8*kirik + .69*bant + .39*ince
    p, q = [(np.roll(kot, 1, j) - np.roll(kot, -1, j))*.5 for j in (1, 0)]
    kaydet(yol/"DagKayaNormal.png", normal(p, q, np.ones_like(p)))
    ton = .51 + .16*a + .09*k + .14*bant + .14*ince + .28*(kirik - 1.26)
    tas = renk((108, 104, 102), (199, 186, 164), ton)/255
    kaydet(yol/"DagKaya.png", tas)
    # Kırma taşlar: komşu dokuz hücre içinde en yakın iki merkez arası fark.
    u, v = (x + 2*ince)/16, (y + 2*g(21, 6))/16
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    xx, yy, renkler = np.random.default_rng(90).random((3, 64, 64), np.float32)
    bir, iki, deger = 10, 10, 0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            q = ((j+dy) % 64, (i+dx) % 64)
            d = (i+dx+xx[q]-u)**2 + (j+dy+yy[q]-v)**2
            deger = np.where(d < bir, renkler[q], deger)
            iki = np.minimum(iki, np.maximum(bir, d))
            bir = np.minimum(bir, d)
    moloz = .41 + .29*yumusat(0, .22, iki-bir) - .21*bir + .31*(deger-.5) + .12*ince
    kar = .50 + .10*g(22, 65, 13, u=x, v=v*16) + .08*ince + .12*g(23, 2)
    maki = .52 + .25*g(24, 31) + .18*g(25, 14) + .17*ince
    detay = np.stack((kar, moloz, maki), -1).astype(np.float32)
    detay += .5 - detay.mean((0, 1), dtype=np.float64)
    kaydet(yol/"DagDetay.png", detay)
    print("Kaya sRGB ortalama", tas.mean((0, 1), dtype=np.float64))
