"""E93 335i: N54 çift turbolu sıralı altı motor bölmesi ve bagaj."""
from cekirdek import *
import govde as K
X, Y, Z = np.eye(3)


def ic_kaplama(g, T, parca, d, mat, kosul):
    """Kapağın iç yüzüne oturan ses yalıtımı ya da halı."""
    dis = getattr(g, "dis", len(g.f)); f = g.f[:dis]; m = g.v[f].mean(1); k = (g.parca[:dis] == parca) & kosul(m) & (g.mat[:dis] != "Bosluk"); f = f[k]; T.ucgen((g.v[f] - g.o[f] * d)[:, ::-1], -g.o[f][:, ::-1], [mat] * len(f))


def kelepce(p, r, d, mat="Aluminyum"): p, d = np.array(p), np.array(d, float); d /= np.linalg.norm(d); silindir(p - d * .005, p + d * .005, r, mat, n=16)
def hortum(nk, r, mat="Hortum", ke=True, n=12):
    boru(nk, r, mat, n=n, ara=5); a = [np.array(q, float) for q in nk]
    if ke: kelepce(kar(a[0], a[1], .12), r + .002, a[1] - a[0]); kelepce(kar(a[-1], a[-2], .12), r + .002, a[-1] - a[-2])


def motor(g, T, A):
    # blok, karter, silindir kapağı; ön yüzde kasnaklar ve kayış
    kutu((.03, .42, 1.26), (.30, .34, .66), "MotorMetal", r=.03); kutu((.03, .62, 1.26), (.33, .12, .68), "MotorKoyu", r=.02); [kutu((.03 + s * .155, .44, 1.0 + i * .10), (.018, .26, .022), "MotorKoyu", r=.004) for s in (-1, 1) for i in range(6)]
    kas = [((.03, .36, 1.620), .072), ((-.09, .50, 1.620), .046), ((.15, .52, 1.620), .052), ((.03, .60, 1.620), .060)]
    for c, r in kas: torna([(0, .012), (r * .35, .014), (r * .42, .004), (r * .82, .002), (r * .86, .014), (r, .014), (r * .95, 0), (r, -.014), (r * .8, -.014), (0, -.012)], "MotorMetal", c=c, n=26, rot=(90, 0, 0))
    tup([(np.array([x, y, 1.620]), n_, Z) for x, y, n_ in ((-.045, .36, -X), (-.137, .50, -X), (-.03, .645, Y), (.03, .662, Y), (.09, .645, Y), (.203, .52, X), (.103, .36, X), (.03, .287, -Y), (-.045, .36, -X))], [(-.002, -.011), (.002, -.011), (.002, .011), (-.002, .011)], "Hortum")
    # üst kapak: siyah, nervürlü; önde gümüş şerit, BMW rozeti
    y1 = .772; prof = [(-.185, .690), (-.180, .738), (-.150, .764), (-.09, .776), (0, .780), (.09, .776), (.150, .764), (.180, .738), (.185, .690)]; G = [[(.03 + x * k, .69 + (y - .69) * h, z) for x, y in prof] for z, k, h in ((.955, .90, .0), (.958, .93, .75), (.985, .98, .97), (1.02, 1, 1), (1.50, 1, 1), (1.545, .98, .96), (1.572, .93, .72), (1.576, .90, 0))]; izgara(G, "Motor", (.03, 3, 1.26))
    for i in range(6): z = 1.045 + i * .058; tup([(np.array([.03 + x, .7745 - abs(x) ** 2 * .9, z]), Y, Z) for x in np.linspace(-.125, .125, 7)], oval(.0045, .009, .003), "SiyahParlak")
    kutu((.03, .781, 1.455), (.230, .012, .060), "Aluminyum", r=.005, seg=3); resim(T, "motoryazi", (.03, .7876, 1.455), -X, -Z, .175); torna([(.034, 0), (.034, .006), (.031, .008), (0, .008)], "Krom", c=(.03, .779, 1.525), n=30); resim(T, "amblem", (.03, .7878, 1.525), -X, -Z, .060); resim(T, "motoryazi2", (.03, .7835, .998), -X, -Z, .11)
    torna([(.030, 0), (.030, .012), (.024, .018), (.024, .024), (0, .026)], "Siyah", c=(.125, .772, 1.555), n=20); [kutu((.125 + .027 * math.cos(a), .780, 1.555 + .027 * math.sin(a)), (.006, .012, .006), "Siyah", r=.002) for a in np.linspace(0, math.tau, 9)[:-1]]
    # emme manifoldu (sol): altı kol ve gövde
    boru([(-.265, .650, .99), (-.27, .655, 1.26), (-.265, .650, 1.55)], [.046, .054, .046], "Motor", n=16, ara=4); [boru([(-.262, .690, z), (-.215, .725, z), (-.160, .700, z), (-.13, .655, z)], [.022, .021, .020, .020], "Motor", n=10, ara=4) for z in np.linspace(1.02, 1.52, 6)]; hortum([(-.265, .650, 1.55), (-.275, .640, 1.66), (-.24, .56, 1.75)], .040); kutu((-.268, .650, 1.575), (.092, .092, .030), "MotorMetal", r=.01)
    # sağ: iki turbo, ısı kalkanı, emiş boruları
    for z in (1.12, 1.40): torna([(0, .035), (.030, .034), (.052, .022), (.060, 0), (.052, -.022), (.030, -.034), (0, -.035)], "MotorMetal", c=(.262, .520, z), n=24, rot=(0, 0, 90)); torna([(.034, 0), (.034, .05), (.026, .052), (.024, .01), (0, .01)], "MotorMetal", c=(.30, .520, z), n=20, rot=(0, 0, -90)); boru([(.215, .55, z - .04), (.262, .575, z - .02), (.262, .545, z)], .026, "Bakir", n=10, ara=4)
    G = [[(.215 + .105 * math.sin(a), .600 + .075 * math.cos(a) + .004 * math.sin(z * 90), z) for a in np.linspace(-.5, 1.75, 11)] for z in np.linspace(1.02, 1.52, 26)]; izgara(G, "Folyo", (.6, .9, 1.27)); resim(T, "uyari", (.272, .682, 1.27), -Z, np.array([-.7, .7, 0]), .07)
    [hortum([(.335, .52, z), (.385, .56, z + .05), (.39, .63, z + .13), (.33, .70, 1.70)], .027) for z in (1.12, 1.40)]
    # hava kutusu ve ön emiş ağzı
    kutu((.17, .715, 1.735), (.40, .115, .185), "Motor", r=.022, seg=3); kutu((.17, .777, 1.735), (.38, .014, .165), "Motor", r=.006); [kutu((.17, .786, 1.675 + i * .024), (.33, .006, .010), "SiyahParlak", r=.002) for i in range(6)]; [kutu((.17 + x, .765, 1.735 + z), (.016, .034, .012), "MotorMetal", r=.003) for x in (-.18, .18) for z in (-.090, .090)]; kutu((.17, .735, 1.875), (.26, .045, .11), "Motor", r=.012); kutu((.17, .735, 1.932), (.23, .032, .006), "Derz", r=0)
    # kabin filtresi kanalı: ön camın altında boydan boya
    kutu((0, .822, .880), (.92, .085, .155), "PlastikSiyah", r=.022, seg=3); kutu((0, .868, .885), (.62, .012, .120), "Motor", r=.005); [kutu((x, .872, .885), (.012, .014, .126), "Dugme", r=.003) for x in (-.24, 0, .24)]; resim(T, "etiket", (.14, .8752, .885), -X, -Z, .12)
    # amortisör kuleleri ve gergi çubukları
    for s in (-1, 1):
        c = (s * .560, 0, 1.36); torna([(0, .800), (.055, .800), (.064, .794), (.070, .782), (.098, .778), (.112, .764), (.132, .69), (.136, .55)], "SiyahParlak", c=c, n=28); torna([(0, .824), (.017, .824), (.020, .800)], "MotorMetal", c=c, n=12); [silindir((c[0] + .046 * math.cos(a), .796, c[2] + .046 * math.sin(a)), (c[0] + .046 * math.cos(a), .814, c[2] + .046 * math.sin(a)), .0085, "MotorMetal", n=6) for a in (.5, 2.6, 4.7)]
        boru([(s * .535, .822, 1.335), (s * .33, .842, 1.12), (s * .13, .848, .950)], .0135, "Aluminyum", n=12, ara=3); kutu((s * .54, .820, 1.34), (.075, .010, .055), "Aluminyum", r=.004, rot=(0, s * 42, 0)); kutu((s * .125, .850, .945), (.060, .010, .050), "Aluminyum", r=.004)
    # genleşme kabı, cam suyu, fren hidroliği, sigorta kutusu, yardımcı artı uç
    kutu((-.40, .690, 1.72), (.17, .15, .15), "Motor", r=.03, seg=4); torna([(.034, 0), (.034, .022), (.028, .030), (0, .031)], "Siyah", c=(-.40, .765, 1.72), n=20); torna([(.0345, .010), (.0345, .015)], "Mavi", c=(-.40, .765, 1.72), n=20); hortum([(-.33, .70, 1.72), (-.22, .74, 1.78), (-.10, .70, 1.86)], .014); kutu((.56, .690, 1.66), (.13, .13, .13), "Depo", r=.025, seg=3); torna([(.030, 0), (.030, .018), (0, .020)], "Mavi", c=(.56, .755, 1.66), n=18)
    kutu((-.47, .770, 1.10), (.15, .10, .13), "Depo", r=.020, seg=3); torna([(.030, 0), (.030, .016), (.026, .022), (0, .023)], "Sari", c=(-.47, .820, 1.10), n=20); torna([(0, .06), (.05, .058), (.115, .035), (.120, 0), (.115, -.03), (0, -.04)], "Siyah", c=(-.44, .64, .93), n=26, rot=(90, 0, 0)); kutu((.49, .770, 1.08), (.20, .10, .22), "Motor", r=.014, seg=3); kutu((.49, .824, 1.08), (.185, .012, .205), "SiyahParlak", r=.005); resim(T, "etiket", (.49, .8315, 1.08), -X, -Z, .10)
    kutu((.40, .800, 1.585), (.070, .040, .060), "Siyah", r=.008); kutu((.40, .823, 1.585), (.058, .014, .048), "Kirmizi", r=.005); boru([(.40, .80, 1.56), (.36, .76, 1.45), (.41, .74, 1.25), (.46, .76, 1.18)], .0075, "Kirmizi", n=8, ara=5); boru([(-.45, .74, 1.20), (-.36, .73, 1.35), (-.38, .70, 1.52), (-.42, .70, 1.62)], .0085, "Hortum", n=8, ara=5); [boru([(-.18, .735 - i * .004, 1.0 + i * .02), (-.33, .755, .985 + i * .025), (-.42, .74, 1.02 + i * .03)], .005, "Hortum", n=6, ara=5) for i in range(4)]
    # radyatör, fan, üst traves, kaput kilidi
    kutu((0, .47, 1.915), (.86, .42, .045), "MotorKoyu", r=.008); [kutu((0, .29 + i * .014, 1.888), (.80, .003, .004), "MotorMetal", r=0) for i in range(27)]; torna([(.205, .0), (.205, .030), (.190, .034), (.186, .004), (.04, .004), (.038, .018), (0, .020)], "Siyah", c=(0, .48, 1.880), n=32, rot=(-90, 0, 0))
    for i in range(7):
        a = i / 7 * math.tau; bm = bmesh.new(); V = [bm.verts.new((r * math.cos(a + d), .48 + r * math.sin(a + d), 1.858 + z)) for r, d, z in ((.036, -.25, .008), (.180, -.05, .010), (.180, .22, -.012), (.036, .35, -.010))]; bm.faces.new(V); bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.003); P._ekle(bm, "PlastikSiyah")
    kutu((0, .705, 1.945), (1.02, .030, .060), "SiyahParlak", r=.008); kutu((0, .724, 1.950), (.075, .016, .045), "MotorMetal", r=.004); resim(T, "etiket", (-.22, .7215, 1.945), -X, -Z, .070, .040); resim(T, "uyari", (.36, .7215, 1.945), -X, -Z, .065, .040); hortum([(-.10, .66, 1.63), (-.18, .68, 1.74), (-.30, .66, 1.87)], .022); hortum([(.17, .30, 1.60), (.28, .30, 1.72), (.33, .32, 1.87)], .024)
    for s in (-1, 1): silindir((s * .655, .775, 1.02), (s * .640, .800, 1.36), .0075, "Siyah", n=8); silindir((s * .640, .800, 1.36), (s * .636, .806, 1.50), .0040, "Krom", n=8)
    with ayri(A["Kaput"]): kutu((0, .737, 1.955), (.060, .030, .030), "MotorMetal", r=.004)
    ic_kaplama(g, A["Kaput"], "Kaput", .026, "Doseme", lambda m: (abs(m[:, 0]) < .60) & (m[:, 2] > .86) & (m[:, 2] < 1.88))


def bagaj(g, T, A):
    y = .432; kutu((0, y - .008, -1.92), (.94, .016, .70), "Hali", r=.006); [boru([(-.44, y, z), (.44, y, z)], .0028, "PlastikGri", n=5, ara=1) for z in (-1.60, -2.24)]; kutu((0, y + .004, -2.20), (.12, .008, .035), "Aluminyum", r=.003)
    # yan duvar cepleri: solda ilk yardım, sağda akü kapağı ve amplifikatör
    for s in (-1, 1): kutu((s * .555, .56, -2.03), (.10, .26, .34), "Hali", r=.03, seg=3); torna([(.012, 0), (.012, .008), (0, .012)], "Krom", c=(s * .43, y, -2.18), n=12); boru([(s * .43 - .02, y + .004, -2.18), (s * .43, y + .028, -2.18), (s * .43 + .02, y + .004, -2.18)], .0032, "Krom", n=6, ara=4)
    kutu((-.500, .60, -2.03), (.012, .13, .20), "Kirmizi", r=.006); [kutu((-.4925, .60, -2.03), q, "Beyaz", r=0) for q in ((.004, .070, .022), (.004, .022, .070))]; kutu((.500, .56, -2.03), (.010, .17, .24), "Siyah", r=.008); resim(T, "uyari", (.4945, .58, -2.03), -Z, Y, .08); torna([(.016, 0), (.016, .008), (0, .010)], "Dugme", c=(.496, .505, -2.03), n=14, rot=(0, 0, 90))
    # sert tavanın katlandığı üst göz: körüklü ayırma perdesi, menteşe kolları, piston
    G = [[(x, .800 - .012 * math.cos(z * 60) * .5 - .02 * (abs(x) / .5) ** 2, z) for x in np.linspace(-.50, .50, 9)] for z in np.linspace(-1.55, -1.83, 15)]; izgara(G, "Doseme", (0, 0, -1.7)); izgara(G, "Doseme", (0, 3, -1.7)); silindir((-.52, .795, -1.84), (.52, .795, -1.84), .011, "Aluminyum", n=12); kutu((0, .795, -1.853), (.12, .020, .018), "Siyah", r=.006)
    for s in (-1, 1): boru([(s * .585, .62, -1.62), (s * .600, .80, -1.70), (s * .605, .905, -1.80), (s * .595, .930, -1.88)], .012, "SiyahParlak", n=8, ara=5); silindir((s * .572, .60, -1.75), (s * .585, .74, -1.80), .012, "Siyah", n=10); silindir((s * .585, .74, -1.80), (s * .597, .87, -1.85), .006, "Krom", n=8); kutu((s * .44, .775, -1.60), (.05, .012, .030), "Beyaz", r=.004)
    # stepne yerine şişirme kiti çantası, üçgen reflektör kapakta
    kutu((.22, y + .055, -1.72), (.26, .11, .18), "Siyah", r=.025, seg=3); boru([(.14, y + .110, -1.72), (.17, y + .135, -1.72), (.27, y + .135, -1.72), (.30, y + .110, -1.72)], .006, "Kemer", n=6, ara=4)
    ic_kaplama(g, A["Bagaj"], "Bagaj", .030, "Hali", lambda m: (abs(m[:, 0]) < .56) & (m[:, 1] > .60) & (m[:, 2] < -1.90))
    with ayri(A["Bagaj"]): kutu((0, .665, -2.335), (.09, .045, .03), "Siyah", r=.006); kutu((-.30, .72, -2.335), (.13, .022, .020), "Siyah", r=.008)
