"""Açık alanların tekil yapıları: CL Meydanı ve anıt, yuvarlak basamaklı bahçe, mimarlık amfisi, EMU harfleri, sokak ve yön tabelaları."""
from kampus_kit import *
import kampus_kit as K, json, os
from kampus_kit import _dortgen, _kapak, _cubuk, _S, _g, _z
YER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kampus_yerlesim.json")))
def sektor(cx, cy, r0, r1, a0, a1, n=12): return yay(cx, cy, r1, a0, a1, n) + yay(cx, cy, r0, a0, a1, n)[::-1]
def harf3d(metin, x, y, z, boy, renk, yon=270, der=.25, yan=None):
    """Kalın, iki yüzü okunur harfler. (x, y) alt ortası."""
    K.yazi("i", 0, 0, -50, .01) if K._font is None else None
    cu = bpy.data.curves.new("h", "FONT"); cu.body = metin; cu.font = K._font; cu.size = boy * 1.37; cu.extrude = der / 2; cu.resolution_u = 3; cu.offset = 0; cu.align_x = "CENTER"; o = bpy.data.objects.new("h", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n = np.array(K._yon(yon)); d = np.array([-n[1], n[0]]); c = np.array(_g((x, y))); z = _z(z)
    for M in (_S["L0"], _S["L1"]):
        for p in me.polygons: _dortgen(M, renk if abs(p.normal.z) > .5 else yan or renk, [(*(c + d * me.vertices[i].co.x + n * me.vertices[i].co.z), z + me.vertices[i].co.y) for i in p.vertices], [(.5, .75 if abs(p.normal.z) > .5 else .4)] * len(p.vertices))
    w = max(abs(v.co.x) for v in me.vertices); bpy.data.objects.remove(o)
    with yerel(x, y, yon - 270): carpisma_kutu((0, 0, z + boy / 2), (2 * w, der, boy))

@bina("MEYDANCL")
def _():
    CX, CY, H = 236.67, -310.63, .45
    # orta daire
    plaka(cokgen(CX, CY, 12.2, 56), 0, H, "BejTas", ust="Parke", kati=True); plaka(cokgen(CX, CY, 12.35, 56), H - .09, H + .005, "TasKaplama" if False else "BejTas", ic=[cokgen(CX, CY, 11.7, 56)]); plaka(cokgen(CX, CY, 3.0, 28), H, H + .008, "Kiremit", ic=[cokgen(CX, CY, 2.6, 28)], uzak=False); plaka(cokgen(CX, CY, 7.6, 40), H, H + .008, "Kiremit", ic=[cokgen(CX, CY, 7.2, 40)], uzak=False)
    # kollar: daireye çıkan rampalar
    for a, en in ((127.6, 3.4), (168.9, 3.4), (262.4, 3.4), (297.0, 4.2), (355.7, 3.4), (86.0, 5.0)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); rampa(CX + c * 12.0, CY + s * 12.0, CX + c * 17.2, CY + s * 17.2, en, H, .015, "Parke")
        for k in (-1, 1): n = (-s * k * (en / 2 + .1), c * k * (en / 2 + .1)); _cubuk((CX + c * 12.1 + n[0], CY + s * 12.1 + n[1]), (CX + c * 17.4 + n[0], CY + s * 17.4 + n[1]), H - .02, .1, "BejTas", .08)
    # anıt tarafına inen geniş basamaklar
    for i in range(3): plaka(sektor(CX, CY, 12.1, 12.55 + i * .42, 4, 76, 18), 0, H - .15 * (i + .0) - .0 if i else H, "BejTas", ust="TasDoseme"); 
    for k in range(18): a, b = [math.radians(4 + 72 * (k + j) / 18) for j in (0, 1)]; _S["C"].yuz([(CX + 12.4 * math.cos(a), CY + 12.4 * math.sin(a), H), (CX + 13.6 * math.cos(a), CY + 13.6 * math.sin(a), 0), (CX + 13.6 * math.cos(b), CY + 13.6 * math.sin(b), 0), (CX + 12.4 * math.cos(b), CY + 12.4 * math.sin(b), H)], "c", None)
    # elips alan ve kenarı
    u, v, E = np.array((.616, -.788)), np.array((.788, .616)), np.array((260.3, -291.2)); el = lambda t, k=0.0: tuple(E + (23 + k) * math.cos(math.radians(t)) * u + (15 + k) * math.sin(math.radians(t)) * v)
    plaka([el(t) for t in range(0, 360, 6)], 0, .07, "BejTas", ic=[[el(t, -.35) for t in range(0, 360, 6)]])
    # saksılar
    for x, y, a in ((244.5, -277.5, 65), (245.7, -293.2, -60), (255.9, -305.2, -43), (270.5, -309.7, 0)):
        with yerel(x, y, a): plaka(dik(-2.7, -1.1, 2.7, 1.1), 0, .62, "BejTas", ic=[dik(-2.4, -.8, 2.4, .8)]); plaka(dik(-2.4, -.8, 2.4, .8), .3, .52, "Kahve"); carpisma_kutu((0, 0, .31), (5.4, 2.2, .62))
    # anıt kaidesi: üç basamak, havuz, çubuk demeti
    X, Y = 263.6, -289.8
    for i in range(3): plaka(cokgen(X, Y, 10.9 - i * .45, 56), 0, .15 * (i + 1), "BejTas", ust="TasDoseme"); 
    for k in range(40): a, b = [math.tau * (k + j) / 40 for j in (0, 1)]; _S["C"].yuz([(X + 11.05 * math.cos(a), Y + 11.05 * math.sin(a), 0), (X + 11.05 * math.cos(b), Y + 11.05 * math.sin(b), 0), (X + 9.9 * math.cos(b), Y + 9.9 * math.sin(b), .45), (X + 9.9 * math.cos(a), Y + 9.9 * math.sin(a), .45)], "c", None); _S["C"].yuz([(X, Y, .45), (X + 9.9 * math.cos(a), Y + 9.9 * math.sin(a), .45), (X + 9.9 * math.cos(b), Y + 9.9 * math.sin(b), .45)], "c", None)
    plaka(cokgen(X, Y, 6.6, 48), .45, .52, "BejTas", ic=[cokgen(X, Y, 6.3, 48)]); plaka(cokgen(X, Y, 6.3, 48), .45, .462, "MaviKoyu", ic=[cokgen(X, Y, 5.5, 48)]); n = 48
    for M in (_S["L0"], _S["L1"]):  # havuz duvarı: mavi mozaik
        for i in range(n):
            a, b = [math.tau * (i + j) / n for j in (0, 1)]; f = lambda r, t, z: (X + r * math.cos(t), Y + r * math.sin(t), z)
            for j, (z0, z1) in enumerate(((.45, .72), (.72, .95), (.95, 1.12))): _dortgen(M, ("Mavi", "MaviKoyu", "Mavi")[(j + i) % 3], [f(5.5, a, z0), f(5.5, b, z0), f(5.5, b, z1), f(5.5, a, z1)], [(.4, .6)] * 4)
            _dortgen(M, "Mavi", [f(5.5, a, 1.12), f(5.5, b, 1.12), f(5.15, b, 1.12), f(5.15, a, 1.12)]); _dortgen(M, "Mavi", [f(5.15, b, .8), f(5.15, a, .8), f(5.15, a, 1.12), f(5.15, b, 1.12)])
        _kapak(M, "Su", cokgen(X, Y, 5.16, 48), 1.0)
    silindir(X, Y, .9, 1.16, 2.7, "Antrasit", 28); carpisma_kutu((X, Y, .8), (7.4, 7.4, .7)); carpisma_kutu((X, Y, .8), (10.0, 4.4, .7)); carpisma_kutu((X, Y, .8), (4.4, 10.0, .7)); carpisma_kutu((X, Y, 4), (4, 2.4, 6))
    with yerel(X, Y, 240 + 90):  # yerel -y meydana (güneybatıya) bakar
        for i in range(10): a = math.radians(200 + i * 16); kutu((2.45 * math.cos(a), 2.45 * math.sin(a), 1.2), (.16, .16, .10), "SariAcik", uzak=False)
        # kavisli çubuk perdeleri: (merkez, yarıçap, açı aralığı, yükseklik işlevi)
        P = [((-.2, 1.2), 2.6, 208, 262, lambda t: 8.6 - 2.6 * t ** 1.6), ((.5, 1.1), 2.3, 262, 322, lambda t: 5.8 + 1.8 * t ** 2), ((-.3, .4), 2.2, 176, 236, lambda t: 3.2 + 4.0 * t ** 1.5), ((.3, .5), 2.4, 300, 368, lambda t: 7.2 - 3.8 * t), ((0, .1), 1.6, 20, 160, lambda t: 6.4 + 1.2 * math.sin(t * 3.1)), ((0, 1.6), 3.6, 232, 306, lambda t: 2.4 + 1.6 * abs(t - .5))]
        for (cx, cy), r, a0, a1, h in P:
            m = int(math.radians(a1 - a0) * r / .105)
            for i in range(m + 1):
                t = i / m; a = math.radians(a0 + (a1 - a0) * t); x, y = cx + r * math.cos(a), cy + r * math.sin(a); silindir(x, y, 1.1, 1.1 + h(t), .034, "Metal" if i % 3 else "Altin", 5, uzak=i % 2 == 0, ust=False)
            # _cubuk kampüs ekseninde çalışır. Yatay kayıtları da dikmelerle birlikte döndür.
            yay_noktalar = [_g(p) for p in yay(cx, cy, r, a0, a1, 8)]
            for z in (1.5, 2.6):
                for a, b in zip(yay_noktalar, yay_noktalar[1:]): _cubuk(a, b, z, .02, "Metal")
        for i in range(8): _cubuk(_g((-2.2 + i * .08, -1.62)), _g((1.9, -1.62 + i * .02)), 1.4 + i * .16, .016, "GriAcik", 2.3 + i * .22)
        with yerel(0, -1.72, 0, 3.9): plaka(cokgen(0, 0, .40, 16), 0, 0, "Antrasit") if False else None; kutu((0, 0, .1), (.66, .10, .86), "Antrasit"); silindir(0, -.02, -.28, .42, .29, "GriKoyu", 12, .24); silindir(0, -.02, .42, .56, .24, "GriKoyu", 12, .10); silindir(0, -.02, -.42, -.28, .20, "GriKoyu", 12, .29)
    # arkadaki iki kavisli yazıt duvarı
    for a0, a1, h0, h1 in ((60, 88, 2.7, 1.55), (128, 93, 2.7, 1.55)):
        m = 12
        for i in range(m):
            q = [a0 + (a1 - a0) * (i + j) / m for j in (0, 1)]; hh = [h0 + (h1 - h0) * (i + j) / m for j in (0, 1)]; ic, di = [el(t, -.55) for t in q], [el(t, -.15) for t in q]
            for M in (_S["L0"], _S["L1"], _S["C"]):
                Y4 = [[(*ic[0], 0), (*ic[1], 0), (*ic[1], hh[1]), (*ic[0], hh[0])], [(*di[1], 0), (*di[0], 0), (*di[0], hh[0]), (*di[1], hh[1])], [(*ic[0], hh[0]), (*ic[1], hh[1]), (*di[1], hh[1]), (*di[0], hh[0])]]
                if a0 < a1: Y4 = [Y4[0], Y4[1], Y4[2]]
                for f in Y4:
                    ort = np.mean(f, 0); nn = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); dis = (np.append(E, 0) - ort) if f is Y4[0] else (ort - np.append(E, 0)) if f is Y4[1] else np.array((0, 0, 1.)); f = f if nn @ dis > 0 else f[::-1]
                    M.yuz(f, "c", None) if M is _S["C"] else _dortgen(M, "Beton", f, [(.4, .5), (.6, .5), (.6, .7), (.4, .7)])
                for j in (0, m - 1):
                    if i == j: k = 0 if j == 0 else 1; f = [(*ic[k], 0), (*di[k], 0), (*di[k], hh[k]), (*ic[k], hh[k])]; [M.yuz(g, "c", None) if M is _S["C"] else _dortgen(M, "Beton", g) for g in (f, f[::-1])]
            if 1 <= i <= 9:
                for r in range(2 + i % 2): p, q_ = el(q[0] + (q[1] - q[0]) * .1, -.565), el(q[0] + (q[1] - q[0]) * (.55 + .4 * (i * 7 % 3) / 2), -.565); _cubuk(p, q_, .95 + r * .30 + (i % 3) * .06, .045, "BeyazKirli")
    # kampüs haritası panosu (batıda, direğin yanında)
    with yerel(203, -300.5, 80):
        [kutu((x, 0, 1.15), (.1, .1, 2.3), "MaviKoyu", kati=True) for x in (-1.2, 1.2)]; kutu((0, 0, 1.65), (2.4, .08, 1.5), "MaviKoyu", kati=True)
        for s in (-1, 1): P = [(*_g((x * s * -1 * (-1 if s < 0 else -1) * -1, s * .045)), z) for x, z in ((-1.12, .98), (1.12, .98), (1.12, 2.2), (-1.12, 2.2))]; P = P if s < 0 else [(*_g((-x, s * .045)), z) for x, z in ((-1.12, .98), (1.12, .98), (1.12, 2.2), (-1.12, 2.2))]; [M.yuz([(*_g((x if s < 0 else -x, s * .045)), z) for x, z in ((-1.12, .98), (1.12, .98), (1.12, 2.2), (-1.12, 2.2))], "Harita", [(0, 0), (1, 0), (1, 1), (0, 1)]) for M in (_S["L0"], _S["L1"])]
        yazi("KAMPÜS HARİTASI", 0, -.05, 2.3, .11, "Beyaz", 270, .01); yazi("CAMPUS MAP", 0, .05, 2.3, .11, "Beyaz", 90, .01)
    # çimde "love EMU"
    with yerel(222.5, -331.5, 35): harf3d("love", -2.4, 0, .1, .95, "Bordo", 270, .28); harf3d("EMU", 1.35, 0, .1, 1.35, "Beyaz", 270, .32, "GriAcik"); plaka(dik(-4.4, -.45, 3.9, .45), 0, .12, "Beton", kati=True)

@bina("YUVARLAKBAHCE")
def _():
    """CMPE önündeki dairesel bahçe: ortada çiçeklik, kuzey ve doğusunda iç içe kavisli oturma basamakları."""
    X, Y = -46.42, 151.99; plaka(cokgen(X, Y, 1.9, 24), 0, .42, "BejTas", ic=[cokgen(X, Y, 1.55, 24)]); plaka(cokgen(X, Y, 1.55, 24), .1, .34, "Kahve"); silindir(X, Y, 0, .42, 1.9, "BejTas", 16, kati=True, uzak=False, ust=False)
    for i, r in enumerate((3.8, 5.1, 6.4, 7.7)): plaka(sektor(X, Y, r, r + .5, -20 + i * 3, 150 - i * 4, 22), 0, .42 + i * .0, "BejTas", ust="BeyazKirli", kati=True)
    for i, r in enumerate((3.8, 5.1)): plaka(sektor(X, Y, r, r + .5, 165, 210 - i * 6, 8), 0, .42, "BejTas", ust="BeyazKirli", kati=True)

@bina("MIMARLIKAMFI")
def _():
    """Mimarlığın önündeki açık hava amfisi: ortası pembe taş daire, güneyinde ve batısında yükselen basamaklar."""
    X, Y = 142.91, -31.06; plaka(cokgen(X, Y, 7.6, 40), 0, .05, "Beton", ust="TasDoseme"); plaka(cokgen(X, Y, 2.2, 28), .05, .06, "Pembe"); plaka(cokgen(X, Y, 4.6, 36), .05, .056, "Somon", ic=[cokgen(X, Y, 4.35, 36)], uzak=False)
    # Oturma sıralarını orta geçidin önünde bitir. Önceki tek parça
    # basamaklarda görünmeyen koltuk yüzü yürüyüş yolunu kapatıyordu.
    yari = 5
    for i in range(4):
        r, h = 7.4 + i*.85, .38*(i+1)
        for a, b in ((196, 257-yari), (257+yari, 318)):
            plaka(sektor(X, Y, r, r+.85, a, b, 12), -.12, h, "BejTas", "BeyazKirli", kati=True)
            plaka(sektor(X, Y, r-.025, r+.055, a, b, 12), h-.072, h+.004, "Krem", uzak=False)
    for i in range(3): plaka(sektor(X, Y, 7.4 + i * .85, 9.95, 150, 186, 8), 0, .38 * (i + 1), "BejTas", ust="BeyazKirli", kati=True)
    with yerel(X, Y, 257):
        for i in range(8):
            r, h = 7.4 + i*.425, .19*(i+1)
            plaka(sektor(0, 0, r, r+.425, -yari, yari, 1), -.10, h,
                  "Beton", "TasDoseme", kati=i==7)
            plaka(sektor(0, 0, r+.035, r+.067, -yari, yari, 1), h, h+.004, "GriKoyu", uzak=False)
        def kenar(r, yon, h):
            a = math.radians(yari)
            return (*_g((r*math.cos(a), yon*r*math.sin(a))), h)
        _S["C"].yuz([kenar(7.34, -1, .05), kenar(10.375, -1, 1.52),
                     kenar(10.375, 1, 1.52), kenar(7.34, 1, .05)], "c", None)
    plaka(sektor(X, Y, 9.2, 9.5, 20, 95, 12), 0, .5, "TasKaplama", kati=True)

@bina("EMUHARF")
def _():
    """Güney göbeğin çimindeki EMU çiçek harfleri."""
    with yerel(35.4, -440.5, 150):
        for ad, x in (("E", -5.2), ("M", 0), ("U", 5.2)):
            Kk = dict(E=[(0, 0, .8, 4.4), (.8, 0, 2.6, .8), (.8, 1.8, 2.6, .8), (.8, 3.6, 2.6, .8)], U=[(0, 0, .8, 4.4), (2.6, 0, .8, 4.4), (.8, 0, 1.8, .8)], M=[(0, 0, .8, 4.4), (2.8, 0, .8, 4.4)])[ad]
            for a, b, w, h in Kk: plaka(dik(x - 1.7 + a - .1, b - 2.2 - .1, x - 1.7 + a + w + .1, b - 2.2 + h + .1), 0, .2, "SariAcik"); plaka(dik(x - 1.7 + a + .05, b - 2.2 + .05, x - 1.7 + a + w - .05, b - 2.2 + h - .05), .2, .34, "Turuncu", uzak=True)
            if ad == "M":
                for s in (-1, 1): q = [(x + .1 + s * 1.05, 2.2), (x + .1 + s * 1.05 - s * .0 + s * .35, 2.2), (x + .1 + s * .2, .3), (x + .1 - s * .2, .0)]; plaka(q, 0, .2, "SariAcik"); plaka([(x + .1 + (px - x - .1) * .9, py * .94 + .03) for px, py in q], .2, .34, "Turuncu")

def sokak(ad, x, y, a):
    with yerel(x, y, a):
        silindir(0, 0, 0, 2.9, .04, "Siyah", 8, kati=True); w = .9 + len(ad) * .105; z = 2.62
        for s in (-1, 1):
            P = [(.03, z - .13), (w, z - .13), (w + .16, z), (w, z + .13), (.03, z + .13)]; f = [(*_g((px, s * .015)), pz) for px, pz in P]; [_dortgen(M, "MaviKoyu", f if s < 0 else f[::-1], [(.5, .7)] * 5) for M in (_S["L0"], _S["L1"])]; yazi(ad, .06 + w / 2, s * .016, z + .03, .095, "Beyaz", 270 if s < 0 else 90, .004); yazi("SOKAK · STREET", .06 + w / 2, s * .016, z - .085, .04, "MaviAcik", 270 if s < 0 else 90, .004)
def yon_tabela(x, y, a, L):
    """Siyah ayaklı mavi yön levhası."""
    with yerel(x, y, a):
        h = .30 * len(L) + .42; [kutu((s * 1.15, 0, (h + .9) / 2), (.09, .09, h + .9), "Siyah", kati=True) for s in (-1, 1)]; kutu((0, 0, .85 + h / 2), (2.3, .06, h), "Mavi", kati=True); yazi("DAÜ · EMU", 0, -.031, .85 + h - .17, .13, "Beyaz", 270, .006); yazi("DAÜ · EMU", 0, .031, .85 + h / 2, .3, "Beyaz", 90, .006)
        for i, t in enumerate(L):
            sol = t.startswith("◂"); m = t.strip("◂▸ "); z = .85 + h - .46 - i * .30; yazi(m, 0, -.031, z, min(.12, 1.75 / max(len(m), 1) / .62), "Beyaz", 270, .006); q = -1 if sol else 1; [_dortgen(_S["L0"], "Sari", [(*_g((px, -.036)), pz) for px, pz in (((.94 * q, z - .06), (1.06 * q, z), (.94 * q, z + .06)) if q > 0 else ((.94 * q, z + .06), (1.06 * q, z), (.94 * q, z - .06)))], [(.5, .7)] * 3)]
YON = [(-62, 186, 200, ["Bilgisayar Müh. ▸", "Endüstri Müh. ▸", "Elektrik - Elektronik ▸", "◂ Stadyum"]), (52, -20, 160, ["◂ Hukuk Fakültesi", "◂ İnşaat Müh.", "Mimarlık Fakültesi ▸", "Turizm Fakültesi ▸"]), (44, -272, 175, ["CL Meydanı ▸", "Merkezi Derslikler ▸", "◂ Rektörlük", "Kütüphane ▸"]), (300, -425, 55, ["Kütüphane ▸", "◂ Eğitim Fakültesi", "Sosyal ve Kültürel Aktivite ▸", "◂ Yurtlar"]), (8, -420, 80, ["Lala Mustafa Paşa Spor Sarayı ▸", "◂ Kütüphane", "Rektörlük ▸"])]
for i, t in enumerate(YER["tabela"]): K.BINALAR[f"TABELA{i:02}"] = (lambda t=t: sokak(*t))
for i, t in enumerate(YON): K.BINALAR[f"YON{i}"] = (lambda t=t: yon_tabela(*t))
