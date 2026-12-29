"""Sedan ve Spor için pres izleri, dış donanım ve düşük maliyetli jantlar."""
from contextlib import nullcontext
import math
import numpy as np

from kaporta import P, kutu, torna, levha, yer, boru, cikartma
import sokum

STANDART = ("Hatch", "Suv", "Pikap", "Panelvan")
MODELLER = ("Sedan", "Spor", *STANDART)

# Prefablarda kayıtlı ve yeniden üretimde de sabit kalması gereken söküm merkezleri.
# Menteşeli parçalarda sokum.pivotlar'ın hesapladığı menteşe kullanılmaya devam eder.
MERKEZ = {
    "Sedan": dict(TamponOn=(0,.391,1.8928), TamponArka=(0,.3998,-1.9362),
                  CamOn=(0,1.1866,.698), CamArka=(0,1.2212,-1.2887),
                  CamSag=(.7035,1.1357,-1.0596), AynaSag=(.9346,1.0273,.9336)),
    "Spor": dict(TamponOn=(0,.318,1.9172), TamponArka=(0,.3579,-1.9031),
                 CamOn=(0,.9949,.583), CamArka=(0,1.0706,-1.2688),
                 CamSag=(.6818,1.0132,-.6902), AynaSag=(.9299,.8658,.8436)),
}
for merkez in MERKEZ.values():
    for ad in ("Cam", "Ayna"):
        x, y, z = merkez[ad+"Sag"]
        merkez[ad+"Sol"] = (-x, y, z)


def kesit(t, z, spor):
    """Alt marşpiyel, kapı içbükeyi, üst omuz ve kaput kırığı."""
    alt, esik, etek, orta, bel, ust, tavan = t.kesit(z)
    x, y = orta[:2]
    belti = bel[1] - (.074 if spor else .083)
    pay = min(1, max(0, (1.65-abs(z))/.94))
    kas = .017 if spor else .011
    # A sütununun önünden başlayan kaput sırtı, tavanda tekrar düzleşir.
    w = min(1, max(0, (z-t.on_cam[0])/.22))
    sx = ust[0]*(.46 + .29*w)
    sy = .5*(ust[1]+tavan[1]) + w*(.034 if spor else .022)
    return [alt, esik, (etek[0], etek[1], .032, 0),
            (x - pay*(.056 if spor else .031), y-.055, .055, .002),
            (x+kas*pay, belti, .014, .002),
            (bel[0], bel[1], .024, .006),
            (ust[0], ust[1], min(ust[2], .054), .004),
            (sx, sy, .033, .001), tavan]


def parca(noktalar, mat, bak):
    """Yüzü dışa çevir. Takıldığı parçanın paletinde kalır."""
    p = np.asarray(noktalar)
    n = np.cross(p[1]-p[0], p[-1]-p[0])
    if n @ bak < 0:
        p = p[::-1]
    ilk = len(P._P["v"])
    P._P["v"].extend(p.tolist())
    P._P["f"].append(list(range(ilk, ilk+len(p))))
    P._P["m"].append(mat)
    P._P["uv"].append(None)


def orta_teker(t, s, z, spor):
    """Park ve L1 için 16 kenarlı lastik, yalnız dış yüzden okunan jant."""
    r, o = t.r, t.lw/2
    x = s * (t.wk(z) - o - .005)
    R = r * (.767 if spor else .698)
    P.torna([(r-.022,-o),(r,-o+.022),(r,o-.023),(r-.019,o)],
            "Lastik", c=(x,r,z), n=16, rot=(0,0,-90))

    def disk(boy, d, renk, n):
        parca([(x+s*(o+d),r+boy*math.sin(a),z+boy*math.cos(a))
               for a in np.arange(n)*math.tau/n], renk, (s,0,0))

    disk(R, .002, "Metal", 16)
    disk(R*.90, .003, "JantKoyu" if spor else "Disk", 16)
    for a in np.arange(5)*math.tau/5:
        for j in (-1,1):
            parca([(x+s*(o+.005),r+y*math.cos(a)-w*math.sin(a),z+y*math.sin(a)+w*math.cos(a))
                   for y,w in ((.027,0),(R*.92,j*.028),(R*.89,j*.074),(.03,j*.019))],
                  "Metal" if spor else "Jant", (s,0,0))
    disk(R*.21,.007,"JantKoyu",8)


def jant(t, spor):
    """Sırt, omuz ve yanak. Çift renkli kollar açıkta kalan fren diskine bakar."""
    r, o = t.r, t.lw/2
    R = r * (.767 if spor else .698)
    rot = (0, 0, -90)
    torna([(r-.024,-o), (r,-o+.032), (r,o-.031),
           (r-.016,o-.006), (R,o), (R,-o+.014), (r-.024,-o)], "Lastik", n=24, rot=rot)
    torna([(R+.003,o-.003), (R-.009,o+.002), (R-.019,o-.030),
           (R-.019,o-.077), (R+.003,o-.003)], "JantKoyu", n=20, rot=rot)
    parca([(-o, R*math.sin(a), R*math.cos(a)) for a in np.arange(24)*math.pi/12],
          "Lastik", (-1,0,0))
    for radius, depth, col in ((R, o-.082, "Siyah"), (.74*R, o-.066, "Disk"), (.053, o-.003, "JantKoyu"),
                               (.028, o+.001, "Krom")):
        parca([(depth, radius*math.sin(a), radius*math.cos(a))
               for a in np.arange(16)*math.pi/8], col, (1,0,0))
    kutu((o-.056, .012, R*.61), (.032, .146, .068), "Kirmizi" if spor else "Metal", r=0)
    for i in range(5):
        with yer(0, 0, 0, rx=i*72):
            for s in (-1, 1):
                p = [(.034, s*.003), (R*.97, s*(.037 if spor else .060)),
                     (R*.97, s*(.078 if spor else .088)), (.032, s*.032)]
                levha(p, .025, "JantKoyu" if spor else "Jant", c=(o-.020,0,0), rot=(0,90,90), r=0)
        if spor:
            a = math.radians(i*72)
            for s in (-1, 1):
                parca([(o-.006, y*math.cos(a)-z*math.sin(a), y*math.sin(a)+z*math.cos(a))
                       for y,z in ((.046,s*.019),(R*.90,s*.054),(R*.88,s*.068))], "Jant", (1,0,0))


def ayna(t, s, spor):
    z = t.on_cam[0]-.14
    x, y = t.wb(z), t.yk(z)+.055
    with yer(s*(x+.126), y+.038, z, don=s*12):
        kutu((-s*.080,-.041,-.013), (.120,.048,.058), "Siyah", r=.012, seg=1)
        kutu((0,-.021,0), (.211,.078,.115), "SiyahParlak", r=.030, seg=1)
        kutu((0,.018,.004), (.216,.082,.112), "Boya", r=.036, seg=2)
        kutu((0,.0,-.054), (.172,.087,.011), "Ayna", r=.005, seg=1)
        kutu((s*.021,-.009,.060), (.123,.012,.005), "FarCam" if spor else "Sinyal", r=0)


def direksiyon():
    n = 20
    boru([(.185*math.cos(i*math.tau/n),0,.185*math.sin(i*math.tau/n)) for i in range(n)],
         .0145, "Siyah", n=5, ara=1, kapali=True)
    torna([(0,-.04),(.058,-.03),(.055,.011),(0,.014)], "Plastik", n=10)
    for a in (0, 180, 270):
        with yer(0, 0, 0, don=a):
            kutu((.105,-.008,0), (.155,.018,.037), "Plastik", r=0)


def aralik(g):
    """Ek çizgi kesimleri yerine asıl söküm sınırından ince ve koyu bir şerit çıkar."""
    k = np.flatnonzero(g.mat != "Bosluk")
    kenar = {tuple(e): p for f, p in zip(g.f[k], g.parca[k])
             for e in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}
    # Teker kemerinin siyah kenarını deliğin kendi çevresine oturt.
    # Kemerin tamponla kesiştiği yerde iki bölüm ayrı düşebilir.
    for b, a in g._sinir(np.flatnonzero(g.mat == "Bosluk")):
        if (a, b) not in kenar or abs(g.v[a, 0]) < .52:
            continue
        v, w = g.v[a], g.v[b]
        n = g.n[a] + g.n[b]
        r = np.cross(n, w - v)
        r *= .014 / max(np.linalg.norm(r), 1e-8)
        q = np.array([v, w, w+r, v+r]) + .0018*n
        g.duvar.append((q, g.n[a], "Plastik", kenar[a, b]))
    for ad in sokum.adlar(g):
        if ad.startswith("Cam"):
            continue
        yonler, cizgi = {}, []
        for a, b in g._sinir(np.flatnonzero((g.parca == ad) & (g.mat != "Bosluk"))):
            diger = kenar.get((b,a))
            if not diger or diger.startswith("Cam") or (diger != "Govde" and ad > diger):
                continue
            v = np.cross(g.n[a]+g.n[b], g.v[b]-g.v[a])
            v /= max(np.linalg.norm(v), 1e-8)
            for i in (a, b):
                yonler[i] = yonler.get(i, 0) + v
            cizgi.append((a,b))
        for a, b in cizgi:
            v, w = (g.v[i]+.0028*g.n[i] for i in (a,b))
            r, s = (yonler[i]*.0055/max(np.linalg.norm(yonler[i]), 1e-8) for i in (a,b))
            g.duvar.append((np.array([v-r,w-s,w+s,v+r]), g.n[a], "Derz", ad))


def kapi(g, t, s, i, spor):
    """Cam alt çıtası ve gömme kapı kolu. Açılan kapının pivotuyla taşınır."""
    a, b = t.kapilar[i]
    h = g.isin((s*3, t.yk(a+.1)-.109, a+.14), (-s,0,0))[0]
    kutu(h + [s*.003,0,0], (.017,.041,.169), "Derz", r=.007, seg=1)
    kutu(h + [s*.014,.006,0], (.014,.021,.151), "Jant" if not spor else "Boya", r=.006, seg=1)
    a = max(a+.018, min(k[0] for k in t.camlar))
    b = min(b-.018, max(k[1] for k in t.camlar))
    if a < b:
        once = None
        for z in np.linspace(a,b,13):
            dis = [g.isin((s*3,t.yk(z)+y,z), (-s,0,0))[0]+[s*.007,0,0] for y in (0,.017)]
            if once:
                parca(once+dis[::-1], "SiyahParlak" if spor else "Jant", (s,0,0))
            once = dis


def gunluk(ad, g, t, yuz, serit, izgara, projektor, farlar):
    """Tek hareketli kapılı araçların ön yüzü, tamponları ve yan donanımı."""
    # Üst ızgara, alt hava ağzı, far alt şeridi, geri vites lambası.
    ust, alt, led, geri = {
        "Hatch": ((.28,.595,.69), (.47,.306,.48), (.408,.704,.64,.695), (.632,.747,.855)),
        "Suv": ((.37,.77,.964), (.6,.427,.592), (.46,.896,.728,.884), (.593,.77,1.025)),
        "Pikap": ((.44,.812,1.035), (.58,.502,.645), (.55,.928,.779,.914), (.751,.838,.886)),
        "Panelvan": ((.321,.70,.796), (.524,.377,.542), (.464,.757,.712,.771), (.798,.848,.856))
    }[ad]
    en, alt_y, ust_y = ust
    yy = (alt_y+ust_y)*.5
    # Üst ağızda panjur, kalın dış fitil, açıklığı izleyen metal üst kenar.
    for y in np.linspace(alt_y, ust_y, 4 if ad != "Pikap" else 5):
        serit([(-en,y),(0,y-.008),(en,y)], "Jant" if ad in ("Pikap","Suv") else "PlastikAcik",
              .017 if ad == "Pikap" else .012, .012)
    with yer(0,yy,yuz(0,yy)[2]+.021):
        levha([(-.052,.025),(.052,.025),(0,-.036)], .010, "Krom", r=0)
        levha([(-.034,.017),(.034,.017),(0,-.020)], .010, "Siyah", c=(0,0,.005),r=0)
    en, alt_y, ust_y = alt
    fx, fy, r, x2, y2 = farlar
    for s in (-1,1):
        if s < 0:
            ayna(t,s,False)
        for i in range(1 if s > 0 else 0, len(t.kapilar)):
            kapi(g,t,s,i,False)
        projektor(s*fx, fy, r*.83)
        projektor(s*x2, y2, r*.65)
        x0,y0,x1,y1 = led
        serit([(s*x0,y0),(s*x1,y1),(s*(x1+.028),y1+.028)],"FarCam",.013,.016,adim=.028)
        for y in np.linspace(alt_y+.02,ust_y-.02,3):
            bas = .265 if ad == "Pikap" or (ad == "Hatch" and y > .43) else 0
            serit([(s*bas,y),(s*(en-.045),y+.005)],"Plastik",.013,.013)
        # Panjur yanındaki kısa sis farı yuvası.
        a = en + .042
        b = min(.795, a+.148)
        y = (alt_y + ust_y)*.5
        izgara([(s*(a+.026),y-.075),(s*a,y+.079),(s*b,y+.091),(s*b,y-.057)],
               "Derz", .028)
        serit([(s*(a+.032),y+.029),(s*(b-.015),y+.035)],"FarCam",.018,.031)
        serit([(0,alt_y-.025),(s*.51,alt_y-.017),(s*.74,alt_y+.011)],
              "JantKoyu" if ad == "Hatch" else "Metal",.032,.014)
        y = t.yb(0)+.078
        z = t.dingil-t.ark-.078
        serit([(-z,y+.013),(0,y),(z,y)],"JantKoyu",.055,.015,yan=s)
        # Arka tampon, kedi gözü ve geri vites camı.
        a,b,y = geri
        serit([(s*a,y),(s*b,y)],"GeriVites",.035,.014,arka=True,adim=.02)
        y = {"Hatch":.498, "Suv":.573, "Pikap":.554, "Panelvan":.44}[ad]
        serit([(s*.562,y),(s*.734,y+.011)],"SiyahParlak",.059,.013,arka=True)
        serit([(s*.579,y),(s*.71,y+.010)],"Stop",.032,.017,arka=True)
        if ad == "Panelvan":
            # Dış kızak ve arka yük kapısı menteşeleri.
            serit([(-1.88,.962),(-1.04,.962)],"Plastik",.038,.012,yan=s)
            for yuk in (.62,1.55):
                h = yuz(s*.687,yuk,-1)
                kutu(h+[0,0,-.009],(.142,.049,.036),"JantKoyu",r=.008,seg=1)
        if ad == "Pikap":
            # Kasa üst fitili.
            kutu((s*.790,t.yr(-1.66),-1.79),(.102,.033,1.49),"Siyah",r=.007,seg=1)
        if ad == "Suv":
            for z, ust in ((.074,1.701),(-1.445,1.708)):
                taban = g.isin((s*.60,3,z), (0,-1,0))[0][1]-.012
                kutu((s*.60,(ust+taban)*.5,z),(.066,ust-taban,.134),"Siyah",r=.014,seg=1)
    y = {"Hatch":.554, "Suv":.714, "Pikap":.663, "Panelvan":.512}[ad]
    serit([(-.55,y),(0,y-.012),(.55,y)],"Derz",.015,.009,arka=True)
    if ad != "Panelvan":
        y = {"Hatch":.85, "Suv":1.01, "Pikap":.918}[ad]
        with yer(0,y,yuz(0,y,-1)[2]-.010,don=180):
            levha([(-.057,.028),(.057,.028),(0,-.043)],.013,"Jant",r=0)
            levha([(-.036,.018),(.036,.018),(0,-.025)],.010,"Siyah",c=(0,0,.006),r=0)
    with yer(-.48,t.yb(-2)+.035,t.z0-t.arka[0]):
        torna([(.036,-.12),(.041,.004),(.032,.007),(.029,-.02),(.036,-.12)],
              "Metal", n=10, rot=(-90,0,0))
        torna([(0,-.018),(.033,-.018),(.033,-.014),(0,-.014)],"Derz",n=10,rot=(-90,0,0))


def ekler(ad, g, t, ayir, farlar, orta=False):
    spor = ad == "Spor"

    def yuz(x, y, yon=1):
        return g.isin((x, y, 6*yon), (0,0,-yon))[0]

    def serit(noktalar, mat, en, pay, arka=False, yan=0, adim=.063):
        """Kıvrılan kaporta üstünde eş genişlikte şerit. Yan yüzde (z,y)."""
        bak = np.array((yan, 0, 0) if yan else (0,0,-1 if arka else 1))
        for a, b in zip(noktalar, noktalar[1:]):
            v = np.subtract(b, a)
            uzunluk = np.linalg.norm(v)
            l = np.array((-v[1], v[0])) * (.5*en/uzunluk)
            once = None
            for p in np.linspace(a, b, math.ceil(uzunluk/adim)+1):
                dis = []
                for x, y in (p-l, p+l):
                    origin = (yan*3, y, x) if yan else (x, y, bak[2]*4)
                    hit, _ = g.isin(origin, -bak)
                    if np.allclose(origin, hit):
                        dis = []
                        break
                    dis.append(hit+bak*pay)
                if once and dis:
                    parca(once + dis[::-1], mat, bak)
                once = dis

    def izgara(kenar, ic, yuk, arka=False):
        """Çevresi yükseltilmiş trapez. Kaplamanın alt kenarını saca geri göm."""
        yon = -1 if arka else 1
        bak = (0,0,yon)
        kutup = np.asarray(kenar).mean(0)
        ic_sinir = kutup + (np.asarray(kenar)-kutup)*.84
        def cal(nk, r):
            return [yuz(x,y,yon) + [0,0,r*yon] for x,y in nk]
        ic_ = cal(ic_sinir, yuk)
        dis = cal(kenar, -.003)
        ara = cal(ic_sinir, max(.008, yuk-.013))
        for i in range(len(dis)):
            parca([dis[i-1], dis[i], ic_[i], ic_[i-1]], "Plastik", bak)
            parca([ic_[i-1], ic_[i], ara[i], ara[i-1]], "Derz", bak)
            parca([ara[i-1], ara[i], cal([kutup], .008)[0]], ic, bak)

    def projektor(x, y, r):
        h, n = g.isin((x,y,5), (0,0,-1))
        assert 1 < h[2] < 3, (ad, x, y, h)
        aci = math.degrees(math.atan2(n[0], n[2]))
        egim = -math.degrees(math.asin(np.clip(n[1], -1, 1)))
        with yer(*(h - n*.004), don=aci, rx=egim):
            torna([(0,-.015),(r,-.004),(r,.009),(r*.72,.010),(0,.011)],
                  "Jant", n=10, rot=(90,0,0))
            torna([(r*.70,.010),(r*.59,.015),(0,.018)], "FarMercek",
                  n=10, rot=(90,0,0))

    if orta:
        # 15–60 m: koyu far içi, ışık kılavuzu, ızgara ve alt çıta yeterli.
        fx, fy, _, x2, y2 = farlar
        for s in (-1,1):
            az = t.on_cam[0]-.14
            with yer(s*(t.wb(az)+.126),t.yk(az)+.092,az,don=s*12):
                kutu((-s*.055,-.036,0),(.152,.051,.083),"Siyah",r=0)
                P.kutu((0,.019,0),(.213,.087,.113),"Boya",r=.034,seg=1)
                kutu((0,.010,-.053),(.168,.064,.013),"Ayna",r=0)
            serit([(s*x2,y2-.011),(s*fx,fy-.017),(s*(fx+.03),fy+.004)],
                  "FarCam",.029,.018)
            z = t.dingil-t.ark-.045
            serit([(-z,t.yb(-z)+.075),(z,t.yb(z)+.075)],"Plastik",.061,.018,yan=s,adim=.24)
            if spor:
                serit([(s*.311,.241),(s*.392,.425)],"Boya",.048,.019)
                for y in (.30,.36):
                    serit([(s*.41,y),(s*.61,y+.016)], "PlastikAcik", .015,.013,adim=.11)
                for z in (-.74,-.655,-.57):
                    serit([(z,.47),(z+.036,.655)],"Siyah",.035,.016,yan=s,adim=.10)
            for z0,_ in t.kapilar:
                p = g.isin((s*3,t.yk(z0+.1)-.109,z0+.14),(-s,0,0))[0]
                kutu(p+[s*.007,0,0],(.025,.028,.154),"SiyahParlak" if spor else "Metal",r=0)
        if not spor:
            en,y = {"Sedan":(.30,.687),"Suv":(.345,.86),"Hatch":(.26,.642),
                    "Panelvan":(.31,.741),"Pikap":(.43,.928)}[ad]
            for dy in (-.038,0,.038):
                serit([(-en,y+dy),(0,y+dy-.004),(en,y+dy)], "Jant",.015,.017,adim=.16)
        return
    if ad in STANDART:
        gunluk(ad, g, t, yuz, serit, izgara, projektor, farlar)
        return
    # Ön yüz, çift mercek, farın ışık kılavuzu ve tamponun bağımsız ızgarası.
    for s in (-1, 1):
        fx, fy, r, x2, y2 = farlar
        projektor(s*fx, fy, r*.89)
        projektor(s*x2, y2, r*.68)
        far = [(.473,.562),(.661,.554),(.715,.590)] if spor else [(.412,.700),(.64,.690),(.719,.717)]
        serit([(s*x,y) for x,y in far], "FarCam", .012, .016, adim=.024)
        # Parlak alt eşik, arka teker önünde yukarı döner.
        serit([(-.87,t.yb(-.87)+.095),(-.63,t.yb(-.63)+.060),(.86,t.yb(.86)+.060)],
              "SiyahParlak", .052, .013, yan=s)
        serit([(-.73,t.yb(-.73)+.066),(.83,t.yb(.83)+.068)],
              "Boya" if spor else "Metal", .015, .017, yan=s)
        if spor:
            for z in (-.74,-.655,-.57):
                serit([(z,.47),(z+.036,.655)], "SiyahParlak", .039, .012, yan=s)
        else:
            serit([(s*.375,.875),(s*.619,.887)], "GeriVites", .022, .010, arka=True)
        # Çift tonlu stop yüzeyi, bagaj levhasının hemen üzerindeki küçük dudak.
        if spor:
            serit([(s*.126,.763),(s*.64,.795)], "Kirmizi", .015, .010, arka=True)
        else:
            serit([(s*.37,.824),(s*.636,.825)], "StopKoyu", .018, .012, arka=True)
        with ayir("TamponArka"):
            serit([(s*.565,.444),(s*.749,.466)], "Derz", .048, .012, arka=True)
            serit([(s*.587,.446),(s*.739,.465)], "Stop", .024, .016, arka=True)
            serit([(s*.03,.169 if spor else .255),(s*.68,.194 if spor else .277)],
                  "JantKoyu", .045, .019, arka=True)
            if spor:
                for x in (.095,.265):
                    kutu((s*x,.185,-2.14),(.015,.103,.139),"SiyahParlak",r=0,rot=(-12,0,0))
            for x in ((.40,.49) if spor else (.48,)):
                y = t.yb(-2)+(.052 if spor else .035)
                z = t.z0-t.arka[0]
                with yer(s*x,y,z):
                    torna([(.041,-.11),(.047,.005),(.038,.008),(.035,-.019),(.041,-.11)],
                          "Metal", n=10, rot=(-90,0,0))
                    torna([(0,-.017),(.036,-.017),(.036,-.013),(0,-.013)],"Derz",n=10,rot=(-90,0,0))
        with ayir("TamponOn"):
            if spor:
                # Hava girişini burundaki kavise oturt.
                kontur = [(.315,.25),(.393,.414),(.634,.44),(.685,.26)]
                izgara([(x*s,y) for x,y in kontur], "Derz", .033)
                for y in (.306,.354,.392):
                    serit([(s*.402,y),(s*.621,y+.01)],"JantKoyu",.010,.029)
                serit([(s*.32,.242),(s*.389,.427)],"Boya",.048,.023)
            else:
                kontur = [(.635,.335),(.623,.491),(.784,.509),(.776,.355)]
                izgara([(x*s,y) for x,y in kontur], "Derz", .030)
                serit([(s*.667,.458),(s*.759,.470)],"FarCam",.019,.033)
            for y in ([.227,.266,.392] if spor else [.294,.330,.366,.398]):
                serit([(0,y),(s*(.321 if spor else .532),y+.004)],"Plastik",.012,.015)
            y = .182 if spor else .257
            serit([(0,y),(s*.40,y+.008),(s*.67,y+.031)],
                  "SiyahParlak",.041,.028)
            serit([(0,y+.017),(s*.40,y+.025),(s*.67,y+.046)],
                  "Boya" if spor else "JantKoyu",.012,.031)
    if not spor:
        for i,y in enumerate([.628,.662,.693,.724,.752]):
            w = .297+i*.009
            serit([(-w,y),(0,y-.006),(w,y)], "Jant" if i in (0,4) else "Metal", .013, .014)
    with ayir("Bagaj"):
        if not spor:
            serit([(-.49,.791),(0,.781),(.49,.791)], "Jant", .019,.015, arka=True)
    for yon,y in ((1,.459 if spor else .686), (-1,.702 if spor else .915)):
        tasiyici = "Bagaj" if yon < 0 else "TamponOn" if spor else None
        with (ayir(tasiyici) if tasiyici else nullcontext()), yer(0,y,yuz(0,y,yon)[2]+yon*.019, don=0 if yon>0 else 180):
            levha([(-.050,.025),(.050,.025),(0,-.037)],.009,"Jant",r=0)
            levha([(-.033,.016),(.033,.016),(0,-.021)],.010,"Siyah",c=(0,0,.004),r=0)
    for s in (-1, 1):
        with ayir("AynaSag" if s > 0 else "AynaSol"):
            ayna(t, s, spor)
        for i in range(len(t.kapilar)):
            with ayir(sokum.KAPILAR[i][s < 0]):
                kapi(g, t, s, i, spor)
    if not spor:
        P.top((0,t.yc(-.91)+.013,-.91),(.021,.033,.079),"Boya",n=8)

    yy = .33 if spor else .50
    with ayir("TamponOn"):
        cikartma(f"plaka{t.plaka}", (0, yy, yuz(0,yy)[2]+.010), .48, 0, boy=.11)
    yy = .50 if spor else .74
    with ayir("TamponArka" if spor else "Bagaj"):
        cikartma(f"plaka{t.plaka}a", (0, yy, yuz(0,yy,-1)[2]-.010), .48, 180, boy=.11)
    if spor:
        with ayir("Bagaj"):
            levha([(-.74,0),(-.62,.035),(.62,.035),(.74,0),(.62,.012),(-.62,.012)],
                  .22,"SiyahParlak", c=(0,1.10,-2.02), rot=(8,0,0), r=0)
            for s in (-1, 1):
                kutu((s*.52,1.05,-2),(.03,.14,.1),"Siyah",r=0,rot=(-14,0,0))
    for x in (-.52,.10):
        z = t.on_cam[0]-.04
        h, n = g.isin((x,3,z), (0,-1,0))
        h2, n2 = g.isin((x+.46,3,z-.12), (0,-1,0))
        boru([h+n*.012, (h+h2)/2+n*.025, h2+n2*.014], .007, "Siyah", n=4, ara=1)
