"""kampus_zemin.py'nin ağaç, eşya ve örtü dokusu bölümü. Tek başına çalışmaz; --zemin verilmediğinde onun içinden, aynı değişkenlerle çalıştırılır."""
# ------------------------------------------------ ağaçlar
agac = Z["agac"].copy(); cimM = Z["cim"].copy(); V = Z["V"].astype(float); ort = N.uniform_filter(V, 9); sap = np.sqrt(np.maximum(N.uniform_filter(V * V, 9) - ort * ort, 0)); duz = agac & (sap < 5.5) & (ort > 52); duz = N.binary_opening(duz, iterations=3); agac &= ~N.binary_dilation(duz, iterations=2); cimM |= duz
engelA = raster(unary_union([*[Point(x, y).buffer(5) for x, y in ((263.6, -289.8), (198, -303), (253, -271), (281, -300))], Point(-46.42, 151.99).buffer(5.5), Point(142.9, -31).buffer(8.5), affinity.scale(elips, 1.12, 1.12), asfalt.buffer(.3), BINA_DOLU.buffer(1.6), SAHA_T.buffer(.5), kafe.buffer(3), elips.buffer(.5), CL.buffer(13)])); dt = N.distance_transform_edt(agac) / OL; agaclar = []; H, W_ = agac.shape; ic_m = raster(CEVRE); dt[~ic_m] = 0; dtm = np.where(engelA, 0, dt); sira = np.argsort(-dtm, axis=None)
kapla = np.zeros(agac.shape, bool); yy, xx = np.mgrid[-24:25, -24:25]; rr = np.hypot(xx, yy)
for i in sira:
    y, x = divmod(int(i), W_); r = dtm[y, x]
    if r < .75: break
    if kapla[y, x]: continue
    R = min(r, rnd.uniform(3.0, 4.3)); k = R * OL * rnd.uniform(1.25, 1.55); a, b = max(0, y - 24), max(0, x - 24); s = rr[a - y + 24:a - y + 24 + min(H, y + 25) - a, b - x + 24:b - x + 24 + min(W_, x + 25) - b] < k; kapla[a:y + 25, b:x + 25] |= s; agaclar.append([X0 + x / OL, Y1 - y / OL, R])
avlu = Polygon([(-122, 78), (-62, 70), (-40, 0), (-52, -32), (-88, -14), (-108, 20)]); fark = N.gaussian_filter(V, 5) - N.gaussian_filter(V, .8); lab, n = N.label((fark > 9) & raster(avlu) & ~engelA); kucuk = []
for (cy, cx), a in zip(N.center_of_mass(lab > 0, lab, range(1, n + 1)), N.sum(lab > 0, lab, range(1, n + 1))):
    if a >= 4 and all(math.dist((X0 + cx / OL, Y1 - cy / OL), t[:2]) > 2.4 for t in agaclar): agaclar.append([X0 + cx / OL, Y1 - cy / OL, 1.7]); kucuk.append(1)
print("avlu küçük ağaç", len(kucuk))
orman = unary_union([g for _, g in alan("bitki", lambda t: t.get("natural") == "wood")] + [g for _, g in alan("zemin", lambda t: t.get("landuse") == "forest")]).buffer(0)
palmyol = unary_union([g for q, g, w in ana if any(k in et(q).get("name", "") for k in ("Mimar Sinan", "Albert Einstein"))]); biberyol = unary_union([g for q, g, w in ana if any(k in et(q).get("name", "") for k in ("Leonardo", "Darwin", "Socrates", "Picasso"))]); muh = Polygon([(-215, 130), (0, 200), (60, -80), (-20, -110), (-170, -110)]); bahce = Polygon([(-140, 85), (-62, 60), (-40, -10), (-60, -30), (-95, -10)])
say = {}; AG = []
ormP, bahP, muhP = prep(orman), prep(bahce), prep(muh)
for x, y, R in agaclar:
    p = Point(x, y); dp, db = palmyol.distance(p), biberyol.distance(p); z = rnd.random()
    if dp < 11 and R < 3.2: t = "palmiye"
    elif bahP.contains(p): t = "zeytin"
    elif ormP.contains(p): t = "cam" if z < .72 else "servi" if z < .8 else "biber"
    elif db < 12: t = "biber" if z < .8 else "cam"
    elif muhP.contains(p) and R < 1.9: t = "palmiye" if z < .55 else "zeytin"
    elif R < 1.5: t = "zeytin" if z < .45 else "servi" if z < .7 else "palmiye" if z < .85 else "cali"
    else: t = "biber" if z < .36 else "cam" if z < .68 else "ficus" if z < .86 else "servi" if z < .93 else "palmiye"
    AG.append([t, round(x, 2), round(y, 2), round({"palmiye": rnd.uniform(.8, 1.25), "servi": rnd.uniform(.8, 1.25)}.get(t, max(.55, min(1.35, R / 3.1 * rnd.uniform(.9, 1.1)))), 2), rnd.randrange(360)]); say[t] = say.get(t, 0) + 1
print("agac", len(AG), say, "park yeri", len(yerler))

sure("agaclar")
# ------------------------------------------------ eşyalar: lamba, çöp, bank, tabela, araba
ESYA = []; bos = unary_union([BINA_DOLU.buffer(.8), asfalt])
lamN = []; kaldP, kald4P, bosP = prep(KALD), prep(KALD.buffer(.4)), prep(bos)
for q, g, w in ana:
    s = 9; yon = 1
    while s < g.length:
        a, b = g.interpolate(s), g.interpolate(min(g.length, s + .5)); d = math.hypot(b.x - a.x, b.y - a.y) or 1; u = ((b.x - a.x) / d, (b.y - a.y) / d); p = Point(a.x - u[1] * (w / 2 + .75) * yon, a.y + u[0] * (w / 2 + .75) * yon)
        if kaldP.contains(p) and all(math.dist((p.x, p.y), l) > 20 for l in lamN): lamN.append((p.x, p.y)); ESYA.append(["lamba", round(p.x, 2), round(p.y, 2), 1, round(math.degrees(math.atan2(u[0] * yon, -u[1] * yon)) + 180, 1)])
        c = g.interpolate(min(g.length, s + 9)); p2 = Point(c.x - u[1] * (w / 2 + 3.1) * -yon, c.y + u[0] * (w / 2 + 3.1) * -yon)
        if kald4P.contains(p2) and not bosP.contains(p2) and rnd.random() < .75: ESYA.append(["cop", round(p2.x, 2), round(p2.y, 2), 1, round(math.degrees(math.atan2(-u[0] * yon, u[1] * yon)) + 180, 1)])
        s += 26; yon = -yon
ps = unary_union([paving, Bordo]); say_b = 0
for g in getattr(ps, "geoms", [ps]):
    if g.geom_type != "Polygon" or g.area < 90: continue
    e = g.exterior; s = rnd.uniform(3, 12)
    while s < e.length:
        a, b = e.interpolate(s), e.interpolate(min(e.length, s + 1.6)); d = math.hypot(b.x - a.x, b.y - a.y); s += rnd.uniform(22, 36)
        if d < 1.4: continue
        u = ((b.x - a.x) / d, (b.y - a.y) / d); m = ((a.x + b.x) / 2, (a.y + b.y) / 2); n = (-u[1], u[0]); p = Point(m[0] + n[0] * .8, m[1] + n[1] * .8)
        if not g.contains(p): n = (u[1], -u[0]); p = Point(m[0] + n[0] * .8, m[1] + n[1] * .8)
        if g.contains(p.buffer(.7)) and not bosP.intersects(p.buffer(1.5)) and p.within(SINIR) and p.distance(CL) > 40: ESYA.append(["direk" if rnd.random() < .28 else "bankmavi" if muhP.contains(p) else "bank", round(p.x, 2), round(p.y, 2), 1, round(math.degrees(math.atan2(n[1], n[0])), 1)]); say_b += 1
for o in O["durak"]:
    p = Point(o["x"], o["y"]); r = min(ana, key=lambda r: r[1].distance(p)); s = r[1].project(p); a, b = r[1].interpolate(max(0, s - .5)), r[1].interpolate(min(r[1].length, s + .5)); d = math.hypot(b.x - a.x, b.y - a.y); u = ((b.x - a.x) / d, (b.y - a.y) / d); c = r[1].interpolate(s); yn = 1 if (-u[1] * (p.x - c.x) + u[0] * (p.y - c.y)) > 0 else -1
    for y_ in (yn, -yn):
        k = (c.x - u[1] * (r[2] / 2 + 2.4) * y_, c.y + u[0] * (r[2] / 2 + 2.4) * y_)
        if not BINA_DOLU.buffer(1.2).contains(Point(k)) and not asfalt.contains(Point(k)): ESYA.append(["durak", round(k[0], 2), round(k[1], 2), 1, round(math.degrees(math.atan2(-u[0] * y_, u[1] * y_)), 1)]); break
OTOBUS = [(-227, -337), (-211, -340), (-236, -361), (-185, -347), (-205, -377), (-187, -390), (-193, -405), (-215, -367), (-199, -352), (-222, -386)]
for i, (x, y) in enumerate(OTOBUS): ESYA.append(["otobus0" if i % 3 else "otobus1", x, y, 1, 72 if i % 4 else 252])
for k, c, a in yerler:
    if any(math.dist(c, o) < 9 for o in OTOBUS): continue
    if rnd.random() < .42 and not any(math.dist(c, t[1:3]) < 1.6 for t in AG if abs(t[1] - c[0]) < 2): ESYA.append(["araba" + str(rnd.randrange(8)), round(c[0], 2), round(c[1], 2), 1, round(a + (180 if rnd.random() < .3 else 0) + rnd.uniform(-2, 2), 1)])
def koy(t, x, y, a=0, o=1, sx=None): ESYA.append([t, round(x, 2), round(y, 2), o, round(a, 1)] + ([round(sx, 3)] if sx else []))
for t, c, a, l, w in sahalar:
    u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    if t in ("tenis", "voleybol"): koy(t, *c, a); continue
    ad, pay = ("pota", .35) if t == "basket" else ("kale", 0) if l > 60 else ("kalekucuk", 0)
    for s in (-1, 1): koy(ad, c[0] + u[0] * s * (l / 2 + pay), c[1] + u[1] * s * (l / 2 + pay), a + (0 if s < 0 else 180))
def cit(g, ad, kapi=0, pay=.6):
    """Alanın çevresine 3 m'lik çit parçaları; kapi: boş bırakılacak parça sırası."""
    for p in getattr(g, "geoms", [g]):
        c = list(p.buffer(pay, join_style=2).simplify(.8).exterior.coords); no = 0
        for a, b in zip(c, c[1:]):
            L = math.dist(a, b); n = max(1, round(L / 3)); aci = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            for i in range(n):
                no += 1; q = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
                if no == kapi + 2: continue
                koy(ad, *q, aci, 1, L / n / 3)
kort = unary_union([sid[i] for i in ("w697631284", "w697631285", "w697631289", "w697631290", "w697631291", "w697631292", "w697631293", "w786584248", "w786584249", "w786584250")]).buffer(.6, join_style=2).buffer(-.6, join_style=2); cit(kort, "cit3", 9); cit(unary_union([sid["w697631319"]]), "cit3", 4); cit(sid["w697631320"], "cit3", 4); cit(unary_union([sid[i] for i in ("w335333115", "w335333116", "w335333117")]).buffer(.6, join_style=2).buffer(-.6, join_style=2), "cit3", 6)
for q in K["bariyer"]:
    if et(q).get("barrier") == "fence" and q["id"] != "w191959688":
        for h in q["cizgi"]:
            for a, b in zip(h, h[1:]):
                L = math.dist(a, b); n = max(1, round(L / 3)); aci = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
                for i in range(n):
                    p0, p1 = [Point(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in (i, i + 1)]
                    if LineString([p0, p1]).buffer(.3).intersects(asfalt) or LineString([p0, p1]).intersects(BINA_DOLU.buffer(.6)): continue
                    koy("parmaklik3", p0.x, p0.y, aci, 1, L / n / 3)
# elle: CL meydanı ve mühendislik
for x, y, a in ((198, -303, 0),): koy("projektor", x, y, a)
u_, v_ = (.616, -.788), (.788, .616); el = lambda t, k=1.0: (260.3 + 23 * k * math.cos(math.radians(t)) * u_[0] + 15 * k * math.sin(math.radians(t)) * v_[0], -291.2 + 23 * k * math.cos(math.radians(t)) * u_[1] + 15 * k * math.sin(math.radians(t)) * v_[1])
for i, t in enumerate(("tc", "dau", "kktc")): koy("bayrak_" + t, *el(50 - i * 7, 1.10), 200); koy("bayrak_" + t, *el(138 + i * 7, 1.10), 200)
for a in (110, 148, 200, 230, 280, 325): r_ = math.radians(a); koy("bank", CL.x + 32.6 * math.cos(r_), CL.y + 32.6 * math.sin(r_), a); koy("cop", CL.x + 32.6 * math.cos(r_ + .05), CL.y + 32.6 * math.sin(r_ + .05), a)
for a in (100, 145, 190, 246, 280, 318): r_ = math.radians(a); koy("direk", CL.x + 38 * math.cos(r_), CL.y + 38 * math.sin(r_), 0)
for x, y, a in ((206, -270, 20), (201, -276, 75), (211, -264, 130), (196, -283, 40), (218, -258, 0), (203, -264, 100), (262, -352, 30), (268, -356, 80), (255, -357, 10)): koy("piknik", x, y, a)
for i in range(6): a = i * 60 + 20; r_ = math.radians(a); koy("bankmavi", -75 + 8.2 * math.cos(r_), 0 + 8.2 * math.sin(r_), a + 180) if False else None
for x, y, a in ((-118, 71, 115), (-60, -36, 200), (24, 108, 250), (170, -255, 145), (300, -385, 55), (120, -55, 60), (-140, -250, 20), (55, 300, 250)): koy("bisiklet", x, y, a)
for x, y, a in ((-150, 215, 70), (-250, 330, 70), (-330, 420, 80), (60, 250, 330), (330, -330, 60), (150, -470, 60)): koy("konteyner", x, y, a)
BITKI = []
for x, y, a in ((244.5, -277.5, 65), (245.7, -293.2, -60), (255.9, -305.2, -43), (270.5, -309.7, 0)):
    for i in (-1.8, -.6, .6, 1.8): BITKI.append(["begonvil" if i in (-1.8, 1.8) else "cali", round(x + i * math.cos(math.radians(a)), 2), round(y + i * math.sin(math.radians(a)), 2), .62, rnd.randrange(360), .55])
for i in range(14): r_ = i / 14 * math.tau; BITKI.append(["cicek", round(-46.42 + 1.0 * math.cos(r_), 2), round(151.99 + 1.0 * math.sin(r_), 2), .8, rnd.randrange(360), .3])
for x, y in ((150, -12), (155, -16), (158, -22), (126, -18), (130, -13)): BITKI.append(["topiari", x, y, 1, rnd.randrange(360)])
# sokak tabelaları: adı olan yolların kesişim köşeleri
TABELA = []
for i, (q, g, w) in enumerate(ana):
    for q2, g2, w2 in ana:
        n1, n2 = et(q)["name"], et(q2)["name"]
        if n1.replace("Street", "Sokak") == n2.replace("Street", "Sokak") or g.distance(g2) > .5: continue
        p = g.intersection(g2.buffer(.6)).centroid
        if p.is_empty or not p.within(SINIR): continue
        s0 = g.project(p); b = g.interpolate(s0 + 12) if s0 + 12 < g.length else g.interpolate(s0 - 12); d = math.hypot(b.x - p.x, b.y - p.y)
        if d < 6: continue
        u = ((b.x - p.x) / d, (b.y - p.y) / d); k = (p.x + u[0] * (w2 / 2 + 2.6) - u[1] * (w / 2 + 1.2), p.y + u[1] * (w2 / 2 + 2.6) + u[0] * (w / 2 + 1.2)); ad = n1.replace(" Street", "").replace(" Sokak", "").replace("Aristotales", "Aristoteles")
        if Point(k).within(asfalt) or Point(k).within(BINA_DOLU) or any(math.dist(k, t[1:3]) < 30 or (t[0] == ad and math.dist(k, t[1:3]) < 160) for t in TABELA): continue
        TABELA.append([ad, round(k[0], 2), round(k[1], 2), round(math.degrees(math.atan2(u[1], u[0])), 1)])
print("tabela", len(TABELA), sorted({t[0] for t in TABELA}))
# ağaçları eşyalardan uzak tut
E_ = np.array([[e[1], e[2]] for e in ESYA if e[0] in ("lamba", "bank", "durak", "cop") or e[0][:4] in ("arab", "otob")]); AG = [a for a in AG if np.min(np.hypot(E_[:, 0] - a[1], E_[:, 1] - a[2])) > 1.1]
# kaldırımın bahçe tarafında yer yer budanmış çit (1 m'lik parçalar)
kc = shapely.line_merge(KALD.boundary.difference(unary_union([asfalt.buffer(.6), paving.buffer(1.2), Bordo.buffer(1), BINA_DOLU.buffer(1.5), SAHA_T.buffer(1)])))
for g in getattr(kc, "geoms", [kc]):
    s0 = rnd.uniform(0, 25)
    while s0 + 8 < g.length:
        L = min(rnd.uniform(9, 26), g.length - s0)
        if rnd.random() < .5:
            for k in range(int(L)):
                a, b = g.interpolate(s0 + k), g.interpolate(s0 + k + 1); d = math.hypot(b.x - a.x, b.y - a.y) or 1; u = ((b.x - a.x) / d, (b.y - a.y) / d); m = ((a.x + b.x) / 2, (a.y + b.y) / 2); yn = -1 if kaldP.contains(Point(m[0] - u[1] * .3, m[1] + u[0] * .3)) else 1; q = (m[0] - u[1] * .5 * yn, m[1] + u[0] * .5 * yn)
                if not kald4P.contains(Point(m[0] - u[1] * 1.2 * yn, m[1] + u[0] * 1.2 * yn)): BITKI.append(["cit", round(q[0], 2), round(q[1], 2), 1, round(math.degrees(math.atan2(u[1], u[0])), 1)])
        s0 += L + rnd.uniform(6, 30)
# yakın çevre dokusu: ot ve kır çiçeği öbekleri (yalnız yakından çizilir)
sm = np.where(raster(zemin.buffer(-.75).difference(BINA_DOLU.buffer(.6)).difference(unary_union([Polygon([(x - 1, y - 1), (x + 1, y - 1), (x + 1, y + 1), (x - 1, y + 1)]) for x, y in OTOBUS]))), 1, 0); sm &= ~Z["kirmizi"] | (np.random.default_rng(4).random(sm.shape) < .10); sm &= ~raster(TOPRAK) | (np.random.default_rng(5).random(sm.shape) < .25); yy_, xx_ = np.nonzero(sm); sec = np.random.default_rng(6).choice(len(yy_), 26000, replace=False); cimli = Z["cim"]
for i in sec: BITKI.append(["cicek" if cimli[yy_[i], xx_[i]] and rnd.random() < .10 else "ot", round(X0 + (xx_[i] + rnd.random()) / OL, 2), round(Y1 - (yy_[i] + rnd.random()) / OL, 2), round(rnd.uniform(.4, .95), 2), rnd.randrange(360)])
for L_, kr_ in ((AG, lambda a: 1.0), (ESYA, lambda a: 1.25 if a[0].startswith("araba") else .15 if a[0].startswith(("parmaklik", "cit", "direk")) else .75), (BITKI, lambda a: .35)):
    ad_ = [IZ.boundary, prep(IZ)]; n0 = len(L_); L_[:] = [a for a in L_ if not (ad_[1].contains(Point(a[1], a[2])) or (len(a) < 6 or a[0] not in ("begonvil", "cali", "topiari")) and ad_[1].intersects(Point(a[1], a[2]).buffer(kr_(a), 4)))]; print("binaya giren atıldı", n0 - len(L_))
ESYA[:] = [e for e in ESYA if math.dist(e[1:3], (-303, -138)) > 15]  # oyuncular burada doğar
# çiçeklikler: binaların saksi() kayıtları kampus_iz.json'da durur; ortası çalı, kenarı çiçek
br = random.Random(69)
for q in IZ_.values():
    for pl, z in q.get("saksi", []):
        P_ = Polygon(pl); x0, y0, x1, y1 = P_.bounds; ici = P_.buffer(-.28); kenar = P_.buffer(-.1); ad = 0.5
        for i in range(int((x1 - x0) / ad) + 1):
            for j in range(int((y1 - y0) / ad) + 1):
                p = Point(x0 + (i + .5 + br.uniform(-.3, .3)) * ad, y0 + (j + .5 + br.uniform(-.3, .3)) * ad)
                if ici.contains(p) and br.random() < .8: BITKI.append(["cali" if br.random() < .8 else "begonvil", round(p.x, 2), round(p.y, 2), round(br.uniform(.42, .62), 2), br.randrange(360), z - .04])
                elif kenar.contains(p): BITKI.append(["cicek", round(p.x, 2), round(p.y, 2), round(br.uniform(.6, .85), 2), br.randrange(360), z - .03])
# Bilgisayar / Yazılım Mühendisliği'nin önü ve avlusu (CMPE_01, CMPE_02 fotoğrafları): kemerle bağlı budanmış toplar, alçak çitler
_c, _s = math.cos(math.radians(21.4)), math.sin(math.radians(21.4)); cm = lambda x, y: (round(-69.1 + x * _c - y * _s, 2), round(61.5 + x * _s + y * _c, 2))
def dik_(t, x, y, o=1, a=0, z=0): BITKI.append([t, *cm(x, y), round(o, 2), round(a + 21.4, 1), round(z, 2)])
CM_BOS = [Polygon([cm(*p) for p in P_]) for P_ in ([(50.6, 44), (65, 44), (65, 52), (50.6, 52)], [(13, 12.5), (30, 12.5), (30, 19.5), (25.6, 21.8), (23.6, 25.6), (23.6, 30.4), (13, 30.4)])]; BITKI = [b for b in BITKI if len(b) > 5 or not any(p.contains(Point(b[1], b[2])) for p in CM_BOS)]
AG = [a for a in AG if not CM_BOS[1].contains(Point(a[1], a[2])) and Point(a[1], a[2]).distance(Point(cm(58, 47.4))) > 4.6 and Point(a[1], a[2]).distance(Point(cm(45.2, 52.2))) > 2.6]
CM_ = unary_union([Polygon(b["dis"], b["ic"]).buffer(.8) for b in B if b["kod"] == "CMPE"]); TAC_ = dict(palmiye=2.7, biber=3.6, ficus=2.9, cam=2.6, servi=.9, zeytin=1.8, hurma=3.2)   # içi gezilen bina: yaprak camdan içeri girmesin
AG = [a for a in AG if Point(a[1], a[2]).distance(CM_) > TAC_.get(a[0], 2) * a[3] or Point(a[1], a[2]).within(CM_)]
top_ = [(54.6, 46.9), (58.0, 48.0), (61.3, 46.9)]
for x, y in top_: dik_("topiari", x, y, 1.45, br.randrange(360), .1); [dik_("cicek", x + .5 * math.cos(t), y + .5 * math.sin(t), .7, br.randrange(360), .2) for t in (.4, 1.5, 2.5, 3.6, 4.7, 5.7)]
for (x0, y0), (x1, y1) in zip(top_, top_[1:]):   # iki topu bağlayan yeşil kemer
    for i in range(13): t = i / 12; h = 2.5 + 1.25 * math.sin(math.pi * t); dik_("cali", x0 + (x1 - x0) * (.5 - .5 * math.cos(math.pi * t)), y0 + (y1 - y0) * (.5 - .5 * math.cos(math.pi * t)), .5, br.randrange(360), h - .22)
def cit_(*p):
    for a, b in zip(p, p[1:]):
        L_ = math.dist(a, b); n_ = max(1, round(L_ / .92)); y_ = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); [dik_("cit", a[0] + (b[0] - a[0]) * (i + .5) / n_, a[1] + (b[1] - a[1]) * (i + .5) / n_, .82, y_) for i in range(n_)]
cit_((51.4, 41.9), (55.6, 37.2), (59.6, 31.4)); cit_((47.6, 28.7), (59.0, 28.7)); cit_((28.0, 49.4), (28.0, 60.0)); cit_((40.2, 47.0), (43.6, 50.6))
for x, y in ((48.8, 40.6), (49.6, 39.6), (52.6, 34.4), (30.0, 50.2), (31.2, 51.6), (41.2, 49.4)): dik_("begonvil" if x > 45 else "cali", x, y, .75, br.randrange(360))
# avlu: ortada zeytin, duvar dipleri çit ve çalı
AG.append(["zeytin", *cm(18.8, 20.6), .85, 40, .35]); AG.append(["ficus", *cm(16.0, 27.4), .62, 10]); AG.append(["zeytin", *cm(27.4, 15.4), .9, 200])
cit_((13.9, 19.4), (13.9, 23.0)); cit_((18.4, 13.4), (28.6, 13.4)); cit_((14.4, 29.6), (22.4, 29.6))
for x, y in ((28.9, 18.2), (24.8, 19.9), (14.4, 25.0), (16.4, 14.2), (22.6, 27.8)): dik_("begonvil" if x > 24 else "cali", x, y, .8, br.randrange(360))
for x, y, a in ((21.8, 15.6, 90), (25.4, 17.4, 60)): koy("bank", *cm(x, y), a + 21.4)
koy("cop", *cm(22.6, 19.2)); koy("cop", *cm(48.4, 44.2))
BITKI = [b for b in BITKI if not kafeB.buffer(.4).contains(Point(b[1], b[2]))]  # kafenin döşemesinden çim çıkmasın
json.dump(dict(agac=AG, esya=ESYA, bitki=BITKI, tabela=TABELA, kafe=KAFE), open(CIK + "/yerlesim.json", "w"), separators=(",", ":")); import collections; print("esya", collections.Counter(e[0] for e in ESYA))

sure("esyalar")
# Unity'nin okuduğu ikili dosya: tür başına (adet, sonra x y z yön ölçek xölçek)
VAR = dict(biber=3, cam=3, ficus=2, zeytin=2, servi=2, palmiye=3, hurma=1, topiari=1, cali=2, begonvil=1, ot=2, cicek=1, cit=1); grup = {}
for k, a in enumerate(AG + BITKI): grup.setdefault(f"{a[0]}_{(k * 7 + int(a[1])) % VAR[a[0]]}", []).append((a[1], a[5] if len(a) > 5 else 0, a[2], -a[4], a[3], 1))
for e in ESYA: grup.setdefault(e[0], []).append((e[1], .11 if e[0] in ("lamba", "cop", "durak") and KALD.contains(Point(e[1], e[2])) else 0, e[2], -e[4], e[3], e[5] if len(e) > 5 else 1))
grup = {a: v for a, v in grup.items() if not a.startswith(("araba", "otobus"))}  # araçlar sürülebilir, Features/Araclar yerleştirir (ArtSource/arac/park.py)
V_ = os.path.join(DOK, "../Data"); os.makedirs(V_, exist_ok=True)
with open(V_ + "/Yerlesim.bytes", "wb") as o:
    o.write(np.int32(len(grup)).tobytes())
    for ad in sorted(grup): a = np.array(grup[ad], np.float32); o.write(np.int32(len(a)).tobytes() + a.tobytes())
open(V_ + "/Yerlesim_turler.txt", "w").write("\n".join(sorted(grup))); print("ikili", sum(map(len, grup.values())), "örnek", len(grup), "tür")
sure("ikili")
# ------------------------------------------------ örtü dokusu (R çim, G kuru ot, B kırmızı toprak, A açık toprak)
kir, pr = Z["kirmizi"], Z["parke"]; sinif = np.full(agac.shape, 255, np.uint8); koyu = V < 88
sinif[(~agac) & (~koyu)] = 1; sinif[cimM] = 0; sinif[kir] = 2; sinif[pr] = 3; sinif[agac | (koyu & ~cimM & ~kir)] = 255; sinif[raster(BINA_DOLU.buffer(3)) | raster(asfalt.buffer(.5))] = 255
idx = N.distance_transform_edt(sinif == 255, return_distances=False, return_indices=True); s2 = sinif[tuple(idx)]; om = raster(orman) & (sinif == 255); s2[om & (np.random.default_rng(1).random(s2.shape) < .55)] = 2; ch = np.stack([N.gaussian_filter((s2 == i).astype(np.float32), 2.0) for i in range(4)], -1); ch /= ch.sum(-1, keepdims=True)
ky, kx = np.mgrid[0:ch.shape[0], 0:ch.shape[1]]; kr = np.hypot(X0 + kx / OL - KAFE[0], Y1 - ky / OL - KAFE[1]); ka = np.arctan2(Y1 - ky / OL - KAFE[1], X0 + kx / OL - KAFE[0]); kw = np.clip((19 + 2.2 * np.sin(ka * 3 + 1) + 1.3 * np.sin(ka * 7) - kr) / 5, 0, 1)[..., None]; ch = ch * (1 - kw) + np.array([1, 0, 0, 0]) * kw; ch = ch.astype(np.float32)  # kafenin bahçesi
Image.merge("RGBA", [Image.fromarray((ch[..., i] * 255).astype(np.uint8)).resize((2048, 2048), Image.BILINEAR) for i in range(4)]).save(DOK + "/Zemin_Kontrol.png")

sure("ortu dokusu")
