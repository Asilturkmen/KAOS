"""Kasnak Takımı (KAOS'un kendi tasarımı): bel takımı, çift pala, kanca. Modeli kurar, malzemeleri tek atlasa pişirir.
blender -b --factory-startup -P kasnak.py -- <Models> <Textures> [önizleme öneki] [doku boyu]
Ölçüler Unity ekseninde (x sağ, y yukarı, z ileri). Pala: sap ortası sıfırda, uç +Z, keskin taraf -Y. Bel takımı: sıfır üst göğüs kemiği."""
import bpy, bmesh, sys, math
from mathutils import Vector, Euler, Matrix
arg = sys.argv[sys.argv.index("--") + 1:]; BOY = int(arg[3]) if len(arg) > 3 else 2048
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
# ad: renk, metal, pürüz, aşınınca görünen renk, metali, pürüzü, aşınma miktarı, tür
TUR = {
 "Petrol": ((.030, .175, .200), .0, .34, (.50, .47, .42), 1, .34, 1.0, "boya"), "Turuncu": ((.80, .175, .022), .0, .38, (.50, .47, .42), 1, .34, 1.0, "boya"),
 "Pirinc": ((.62, .39, .13), 1, .30, (.90, .68, .32), 1, .18, .8, "metal"), "Celik": ((.36, .37, .39), 1, .36, (.72, .74, .77), 1, .20, .8, "metal"),
 "Koyu": ((.050, .055, .065), .7, .42, (.42, .43, .45), 1, .3, .9, "metal"), "Deri": ((.135, .060, .028), 0, .56, (.34, .19, .10), 0, .62, .9, "deri"),
 "Dikis": ((.70, .58, .38), 0, .8, (.7, .58, .38), 0, .8, 0, "duz"), "Halat": ((.16, .165, .175), .85, .42, (.5, .5, .52), 1, .3, .5, "halat"),
 "Hortum": ((.030, .030, .034), .1, .55, (.12, .12, .12), 0, .5, .5, "orgu"), "Bicak": ((.46, .48, .50), 1, .24, (.85, .87, .90), 1, .12, .5, "desen"),
 "Agiz": ((.80, .82, .85), 1, .13, (.95, .96, .98), 1, .08, .3, "metal"), "Yanik": ((.20, .17, .24), 1, .32, (.55, .42, .30), 1, .3, .8, "metal"), "Kadran": ((.86, .82, .70), 0, .35, (.86, .82, .7), 0, .4, 0, "duz")}
MAL = {}
def malzeme(ad):
    renk, met, pur, arenk, amet, apur, am, tur = TUR[ad]; m = bpy.data.materials.new(ad); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear()
    def d(tip, **k):
        n = N.new("ShaderNode" + tip)
        for a, v in k.items():
            if a.startswith("_"): setattr(n, a[1:], v)
            else: n.inputs[a.replace("0", " ")].default_value = v
        return n
    def mat(op, a, b):
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = op in ("ADD", "MULTIPLY", "SUBTRACT")
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    def rampa(x, a, b):
        n = N.new("ShaderNodeMapRange"); L.new(x, n.inputs[0]); n.inputs[1].default_value, n.inputs[2].default_value = a, b; return n.outputs[0]
    def kar(f, a, b):
        n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; L.new(f, n.inputs[0]) if not isinstance(f, (int, float)) else setattr(n.inputs[0], "default_value", f)
        for i, v in ((6, a), (7, b)):
            if isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
            else: L.new(v, n.inputs[i])
        return n.outputs[2]
    yer = d("TexCoord").outputs["Object"]
    def gur(olcek, ay=5, boz=0.):
        n = d("TexNoise", Scale=olcek, Detail=ay, Distortion=boz); L.new(yer, n.inputs["Vector"]); return n.outputs[0]
    # kenar aşınması: yuvarlatılmış normal ile gerçek normalin farkı, gürültüyle kırılır
    bv = d("Bevel", _samples=6, Radius=.0042); g = d("NewGeometry"); vm = N.new("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"; L.new(bv.outputs[0], vm.inputs[0]); L.new(g.outputs["Normal"], vm.inputs[1])
    kenar = rampa(mat("SUBTRACT", 1., vm.outputs["Value"]), .008, .10); leke = rampa(gur(70, 8), .42, .62)
    asin = mat("MULTIPLY", mat("ADD", mat("MULTIPLY", kenar, rampa(gur(120, 6), .36, .56)), mat("MULTIPLY", rampa(gur(34, 9), .66, .70), .55)), am)
    ao = d("AmbientOcclusion", _samples=8, Distance=.045); kir = mat("SUBTRACT", 1., rampa(ao.outputs["AO"], .25, .95))
    c = kar(mat("MULTIPLY", rampa(gur(9, 4), .3, .7), .45), renk, tuple(q * .62 for q in renk)); yuk = mat("MULTIPLY", gur(160, 3), .10); kab = .0002
    if tur == "deri":
        v = d("TexVoronoi", _feature="DISTANCE_TO_EDGE", Scale=330.); L.new(yer, v.inputs["Vector"]); yuk = mat("ADD", mat("MULTIPLY", rampa(v.outputs[0], 0, .25), .7), mat("MULTIPLY", gur(40, 6), .5)); kab = .0008; c = kar(rampa(gur(26, 7), .42, .72), c, tuple(q * 1.8 for q in renk))
    if tur == "desen":   # kat kat dövülmüş çelik
        w = d("TexWave", _wave_type="BANDS", _bands_direction="Y", Scale=78., Distortion=11., Detail=4.); w.inputs["Detail Scale"].default_value = 1.6; L.new(yer, w.inputs["Vector"]); c = kar(rampa(w.outputs[1], .30, .62), (.33, .345, .365), (.55, .57, .59)); yuk = mat("MULTIPLY", w.outputs[1], .25); kab = .00015
    if tur in ("orgu", "halat"):
        mp = d("Mapping"); L.new(yer, mp.inputs[0]); mp.inputs["Rotation"].default_value = (.6, .7, .5); w = d("TexWave", _wave_type="BANDS", Scale=95., Distortion=.6); L.new(mp.outputs[0], w.inputs["Vector"]); yuk = w.outputs[1]; kab = .0012; c = kar(w.outputs[1], tuple(q * .45 for q in renk), tuple(q * 1.7 for q in renk))
    if tur == "metal":
        mp = d("Mapping"); L.new(yer, mp.inputs[0]); mp.inputs["Scale"].default_value = (1, 14, 1); n = d("TexNoise", Scale=130., Detail=4.); L.new(mp.outputs[0], n.inputs[0]); yuk = mat("MULTIPLY", n.outputs[0], .35); c = kar(mat("MULTIPLY", leke, .5), c, tuple(q * 1.25 for q in renk))
    c = kar(asin, c, arenk); c = kar(mat("MULTIPLY", kir, .82 if tur != "duz" else .5), c, (.018, .013, .009))
    def sayi(a, b): return mat("ADD", mat("MULTIPLY", asin, b), mat("MULTIPLY", mat("SUBTRACT", 1., asin), a))
    metal = mat("MULTIPLY", sayi(met, amet), mat("SUBTRACT", 1., mat("MULTIPLY", kir, .7))); puruz = mat("ADD", mat("ADD", sayi(pur, apur), mat("MULTIPLY", kir, .35)), mat("MULTIPLY", leke, .10))
    bump = d("Bump", Strength=1., Distance=kab); L.new(yuk, bump.inputs["Height"]); L.new(d("Bevel", _samples=6, Radius=.0016).outputs[0], bump.inputs["Normal"])
    p = d("BsdfPrincipled"); L.new(c, p.inputs["Base Color"]); L.new(metal, p.inputs["Metallic"]); L.new(puruz, p.inputs["Roughness"]); L.new(bump.outputs[0], p.inputs["Normal"])
    cik = d("OutputMaterial"); L.new(p.outputs[0], cik.inputs[0]); e = d("Emission"); im = N.new("ShaderNodeTexImage"); im.name = "HEDEF"
    MAL[ad] = (m, dict(renk=c, metal=metal, puruz=puruz), p, e, cik, im); return m
for a in TUR: malzeme(a)

B = lambda p: Vector((-p[0], -p[2], p[1]))
parcalar = []
def ag(v, f, mal, pah=0., aci=35):
    me = bpy.data.meshes.new("p"); me.from_pydata([B(p) for p in v], [], f); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); me.materials.append(MAL[mal][0])
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if pah: m = o.modifiers.new("b", "BEVEL"); m.width = pah; m.segments = 2 if pah > .0045 else 1; m.limit_method = "ANGLE"; m.angle_limit = math.radians(30); m.harden_normals = False
    for q in me.polygons: q.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(aci)); parcalar.append(o); return o
def taban(e): e = Vector(e).normalized(); a = (Vector((0, 1, 0)) if abs(e.y) < .9 else Vector((0, 0, 1))); a = (a - e * a.dot(e)).normalized(); return e, a, e.cross(a)
def don(profil, eksen, orta, mal, n=24, kapali=False):
    e, a, b = taban(eksen); v = [Vector(orta) + e * t + (a * math.cos(2 * math.pi * i / n) + b * math.sin(2 * math.pi * i / n)) * r for t, r in profil for i in range(n)]; f = []; P = len(profil)
    for k in range(P if kapali else P - 1):
        for i in range(n): j = (i + 1) % n; q = (k + 1) % P; f.append((k * n + i, k * n + j, q * n + j, q * n + i))
    if not kapali: f += [tuple(range(n)), tuple(range((P - 1) * n, P * n))]
    return ag(v, f, mal)
def halka(eksen, orta, r0, r1, t0, t1, mal, n=32, p=.0018): return don([(t0 + p, r0), (t0, r0 + p), (t0, r1 - p), (t0 + p, r1), (t1 - p, r1), (t1, r1 - p), (t1, r0 + p), (t1 - p, r0)], eksen, orta, mal, n, True)
def simit(eksen, orta, R, r, mal, n=28, k=6): return don([(r * math.sin(2 * math.pi * i / k), R + r * math.cos(2 * math.pi * i / k)) for i in range(k)], eksen, orta, mal, n, True)
def kutu(o, b, mal, pah=.004, R=Matrix.Identity(3), incel=1.):
    x, y, z = (q / 2 for q in b); v = [Vector(o) + R @ Vector((sx * x * (incel if sy > 0 else 1), sy * y, sz * z)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    return ag(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mal, pah)
def yumusat(P, k=5):
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    return [((Q[i] * 2) + (Q[i + 1] - Q[i - 1]) * t + (Q[i - 1] * 2 - Q[i] * 5 + Q[i + 1] * 4 - Q[i + 2]) * t * t + (Q[i] * 3 - Q[i - 1] - Q[i + 1] * 3 + Q[i + 2]) * t ** 3) / 2 for i in range(1, len(Q) - 2) for t in [j / k for j in range(k)]] + [P[-1]]
def boru(yol, r, mal, n=9, k=5):
    P = yumusat(yol, k); v = []; f = []; a = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = taban(t)[1] if a is None else (a - t * a.dot(t)).normalized(); b = t.cross(a); R = r(i / (len(P) - 1)) if callable(r) else r
        v += [p + (a * math.cos(2 * math.pi * j / n) + b * math.sin(2 * math.pi * j / n)) * R for j in range(n)]
    for i in range(len(P) - 1):
        for j in range(n): q = (j + 1) % n; f.append((i * n + j, i * n + q, i * n + n + q, i * n + n + j))
    return ag(v, f + [tuple(range(n)), tuple(len(v) - n + j for j in range(n))], mal, 0, 50)
def civata(o, yon, r=.005, mal="Pirinc"): return don([(-.002, r), (.0012, r), (.0026, r * .72), (.0030, r * .30)], yon, o, mal, 8)
def altigen(o, yon, r=.007, h=.005, mal="Pirinc"): return ag([Vector(o) + taban(yon)[0] * t + (taban(yon)[1] * math.cos(math.pi * i / 3) + taban(yon)[2] * math.sin(math.pi * i / 3)) * r for t in (-.001, h) for i in range(6)], [tuple(range(6)), tuple(range(6, 12))] + [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)], mal, .001)
def disli(eksen, orta, r0, r1, h, dis, mal):
    e, a, b = taban(eksen); v, f = [], []; ha = []
    for i in range(dis):
        for u, r in ((0, r0), (.22, r1), (.5, r1), (.72, r0)): w = 2 * math.pi * (i + u) / dis; ha.append(a * math.cos(w) * r + b * math.sin(w) * r)
    n = len(ha); v = [Vector(orta) + e * t + q for t in (-h / 2, h / 2) for q in ha]; return ag(v, [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mal, .0008)
def bitir(ad):
    global parcalar
    bpy.ops.object.select_all(action="DESELECT")
    for o in parcalar: o.select_set(True)
    bpy.context.view_layer.objects.active = parcalar[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); o = bpy.context.object; o.name = o.data.name = ad; parcalar = []
    m = o.modifiers.new("t", "TRIANGULATE"); bpy.ops.object.convert(target="MESH"); print(ad, len(o.data.polygons), "ucgen"); return o

# ================================================================ PALA
v, f = [], []; M = 34; L = .60
for i in range(M + 1):
    t = i / M; z = .088 + L * t; orta = .058 * t ** 2.1; en = .031 + .003 * t + .021 * math.exp(-((t - .74) / .14) ** 2)
    if t > .84: en *= max(.015, 1 - ((t - .84) / .16) ** 1.7)
    k = .0038 * (1 - .5 * t); s = orta + .013; ol = max(0, min(1, (t - .02) / .05)) * max(0, min(1, (.66 - t) / .10)); y = lambda q: s - en * q      # ol: oluk derinliği
    v += [(x, h, z) for x, h in ((0, y(0)), (k * .8, y(.0) - .0008), (k, y(.10)), (k * (1 - .62 * ol), y(.18)), (k * (1 - .62 * ol), y(.30)), (k, y(.38)), (k * .92, y(.66)), (0, y(1)), (-k * .92, y(.66)), (-k, y(.38)), (-k * (1 - .62 * ol), y(.30)), (-k * (1 - .62 * ol), y(.18)), (-k, y(.10)), (-k * .8, y(0) - .0008))]
P = 14
for i in range(M):
    for k in range(P): j = (k + 1) % P; f.append((i * P + k, i * P + j, i * P + P + j, i * P + P + k))
b = ag(v, f + [tuple(range(P)), tuple(M * P + k for k in range(P))], "Bicak", 0, 14); b.data.materials.append(MAL["Agiz"][0])
for i, q in enumerate(b.data.polygons):
    if i < M * P and i % P in (6, 7): q.material_index = 1
for x in (-1, 1): don([(0, .0045), (.0012, .0045), (.002, .003)], (x, 0, 0), (x * .0032, .004, .118), "Pirinc", 12)
don([(-.070, .0120), (-.05, .0150), (-.015, .0136), (.02, .0140), (.05, .0156), (.062, .0145)], (0, 0, 1), (0, 0, 0), "Koyu", 18)
for i in range(9):   # çapraz deri sargı
    z = -.056 + i * .0135; simit((0, .32, 1), (0, 0, z), .0150, .0030, "Deri", 16, 5); 
    if i < 8: simit((0, -.32, 1), (0, 0, z + .0067), .0146, .0022, "Deri", 16, 5)
for x in (-1, 1):
    for z in (-.035, .0, .035): civata((x * .0172, 0, z), (x, 0, 0), .0032)
don([(-.030, .004), (-.028, .011), (-.020, .0165), (-.010, .0178), (-.002, .0150), (.004, .0165), (.009, .0140)], (0, 0, 1), (0, 0, -.074), "Pirinc", 20); simit((1, 0, 0), (0, 0, -.111), .009, .0022, "Celik", 16, 6)
halka((0, 0, 1), (0, 0, 0), .010, .0178, .058, .066, "Pirinc", 20)
boru([(0, .062, .098), (0, .056, .086), (0, .034, .077), (0, .008, .074), (0, -.022, .076), (0, -.046, .070), (0, -.056, .054), (0, -.052, .042)], lambda t: .0062 + .0030 * math.sin(math.pi * t), "Pirinc", 10); don([(-.007, .002), (-.004, .0075), (.004, .0075), (.007, .002)], (0, 0, 1), (0, .062, .100), "Pirinc", 12)
kutu((0, .004, .080), (.019, .042, .018), "Pirinc", .004); kutu((0, .004, .093), (.0125, .034, .012), "Turuncu", .003)
pala = bitir("Pala")

# ================================================================ KANCA
don([(-.085, .006), (-.075, .0095), (-.045, .0115), (-.04, .0145), (-.012, .0145), (-.006, .0115), (.024, .0105), (.055, .0070), (.085, .0008)], (0, 0, 1), (0, 0, 0), "Celik", 14); halka((0, 0, 1), (0, 0, 0), .010, .0172, -.034, -.020, "Turuncu", 16); simit((1, 0, 0), (0, 0, -.092), .009, .0028, "Pirinc", 14, 6)
for i in range(3):
    a = 2 * math.pi * i / 3; c, s = math.cos(a), math.sin(a); boru([(c * r, s * r, z) for r, z in ((.008, .030), (.026, .026), (.044, .008), (.053, -.018), (.050, -.040))], lambda t: .0050 * (1 - .82 * t ** 2), "Celik", 7, 4); altigen((c * .0135, s * .0135, .022), (c, s, 0), .0045, .004)
bitir("Kanca")

# ================================================================ BEL TAKIMI: çantanın altında, belin çevresinde
CX, CZ, RX, RZ, BY = 0, -.012, .196, .150, -.300
el = lambda w, k=0., y=0.: Vector((CX + math.sin(w) * (RX + k), BY + y - .012 * math.cos(w), CZ + math.cos(w) * (RZ + k)))   # w=0 ön
def kemer(y, en, kal, mal, k=0., n=56):
    v, f = [], []
    for i in range(n):
        w = 2 * math.pi * i / n
        for dy, dk in ((-.5, 0), (-.5, .8), (-.42, 1), (.42, 1), (.5, .8), (.5, 0)): v.append(el(w, k + dk * kal, y + dy * en))
    for i in range(n):
        for j in range(6): q = (j + 1) % 6; u = (i + 1) % n; f.append((i * 6 + j, i * 6 + q, u * 6 + q, u * 6 + j))
    return ag(v, f, mal)
kemer(0, .056, .008, "Deri"); kemer(0, .020, .003, "Koyu", .008)
for yy in (-.0225, .0225):
    for i in range(52):
        w = 2 * math.pi * (i + .5) / 52; p, q = el(w - .030, .0086, yy), el(w + .030, .0086, yy); boru([p, q], .0012, "Dikis", 3, 1)
onz = el(0, .012).z                                                              # toka
for x in (-1, 1): kutu((x * .030, BY - .012, onz), (.008, .060, .008), "Pirinc", .002)
for yy in (-1, 1): kutu((0, BY - .012 + yy * .026, onz), (.068, .008, .008), "Pirinc", .002)
kutu((0, BY - .012, onz + .003), (.007, .046, .007), "Celik", .002)
for w in (.42, .62, -.42, -.62): civata(el(w, .0112), (math.sin(w), 0, math.cos(w)), .0055)
ark = CZ - RZ
kutu((0, BY + .010, ark - .020), (.250, .098, .030), "Petrol", .010); kutu((0, BY + .010, ark - .037), (.206, .070, .008), "Koyu", .003)   # arka gövde
for x in (-.112, .112):
    for yy in (-.030, .050): altigen((x, BY + yy, ark - .035), (0, 0, -1), .0065, .004)
tz, ty = ark - .076, BY - .010                                                                                                              # basınç tüpü
don([(-.128, .010), (-.124, .026), (-.110, .037), (-.094, .0415), (.094, .0415), (.110, .037), (.124, .026), (.128, .010)], (1, 0, 0), (0, ty, tz), "Petrol", 32)
for x in (-.072, .072):
    halka((1, 0, 0), (x, ty, tz), .0405, .0455, -.010, .010, "Deri", 32); halka((1, 0, 0), (x, ty, tz), .0405, .0466, -.0035, .0035, "Pirinc", 32); kutu((x, ty + .045, tz + .004), (.024, .012, .016), "Pirinc", .003); altigen((x, ty + .051, tz + .004), (0, 1, 0), .005, .004, "Celik"); kutu((x, ty + .006, tz + .042), (.022, .060, .020), "Koyu", .004)
halka((1, 0, 0), (0, ty, tz), .0405, .0432, -.030, .030, "Turuncu", 32)
for s in (-1, 1): don([(.120, .016), (.136, .016), (.139, .013), (.139, .009), (.150, .009), (.152, .006)], (s, 0, 0), (0, ty, tz), "Pirinc", 16); altigen((s * .140, ty, tz), (s, 0, 0), .013, .007, "Pirinc")
gz = tz - .040                                                                                                                              # gösterge
don([(-.006, .021), (.006, .021), (.012, .0205), (.014, .0185), (.0125, .0170), (.009, .0168)], (0, 0, -1), (0, ty + .004, gz), "Pirinc", 28); don([(.008, .0166), (.0092, .0166)], (0, 0, -1), (0, ty + .004, gz), "Kadran", 24)
for i in range(9): w = math.radians(-130 + i * 32.5); kutu((math.sin(w) * .0132, ty + .004 + math.cos(w) * .0132, gz - .0095), (.0011, .0036, .0008), "Koyu", 0, Matrix.Rotation(-w, 3, "Z"))
kutu((.0032, ty + .0072, gz - .0100), (.0014, .0125, .0010), "Turuncu", 0, Matrix.Rotation(-.75, 3, "Z")); civata((0, ty + .004, gz - .0095), (0, 0, -1), .0026)
vy = ty + .058; boru([(-.038, ty + .036, tz), (-.038, vy + .012, tz)], .0065, "Pirinc", 12, 1); simit((0, 1, 0), (-.038, vy + .013, tz), .0165, .0030, "Turuncu", 22, 7)          # vana
for i in range(3): w = math.pi * i / 3; c, s = math.cos(w) * .0155, math.sin(w) * .0155; boru([(-.038 - c, vy + .013, tz - s), (-.038 + c, vy + .013, tz + s)], .0018, "Koyu", 6, 1)
altigen((-.038, vy + .012, tz), (0, 1, 0), .0052, .006)
for s in (-1, 1):
    R = .086; e = Vector((s, -.13, 0)).normalized(); m = Vector((s * (RX + .052), BY - .010, CZ - .060)); _, A, C = taban(e)
    kutu(m - e * .040 + Vector((0, .004, 0)), (.030, .074, .072), "Petrol", .010); don([(-.052, .034), (-.040, .034), (-.036, .030), (.030, .024), (.036, .022)], e, m, "Koyu", 24)
    for t in (-.026, .024):                                                                                                                  # kollu kasnak yanakları
        halka(e, m, R - .016, R, t, t + .0075, "Turuncu", 32); halka(e, m, R - .0195, R - .0155, t + .0012, t + .0063, "Pirinc", 32); halka(e, m, .012, .032, t, t + .0080, "Turuncu", 28)
        for i in range(6):
            w = 2 * math.pi * i / 6 + .2; u = A * math.cos(w) + C * math.sin(w); Rm = Matrix((e, u, e.cross(u))).transposed(); kutu(m + e * (t + .00375) + u * .050, (.0062, .044, .0125), "Turuncu", .0018, Rm); civata(m + e * (t + (.0075 if t > 0 else 0)) + u * (R - .008), e if t > 0 else -e, .0036)
    for i in range(6): simit(e, m + e * (-.0145 + i * .0068), .0575 + (.0012 if i % 2 else 0), .0042, "Halat", 28, 4)
    don([(-.018, .054), (.0235, .054)], e, m, "Koyu", 24); disli(e, m + e * .0365, .022, .027, .008, 18, "Pirinc"); altigen(m + e * .040, e, .0115, .007, "Celik"); civata(m + e * .0475, e, .005)
    pi = m + e * .0365 + A * .034 + C * (.026 * s); disli(e, pi, .0105, .0150, .008, 10, "Celik"); civata(pi + e * .004, e, .004); kutu(m + e * .037 + A * .030 + C * .012 * s, (.004, .020, .034), "Koyu", .0015, Matrix((e, A, e.cross(A))).transposed())
    boru([m - e * .044 + A * .030 + C * (s * -.020)] + [m + (A * math.cos(w) + C * s * math.sin(w)) * (R + .009) for w in [math.radians(q) for q in range(-35, 126, 32)]] + [m - e * .044 + A * -.014 + C * (s * .030)], .0042, "Celik", 7, 3)   # koruma demiri
    az = m + Vector((0, -.030, .082)); yn = Vector((s * .10, .10, 1)).normalized()                                                              # halat ağzı ve makaralar
    kutu(m + Vector((-s * .012, -.034, .050)), (.026, .030, .062), "Koyu", .005); don([(-.012, .0175), (.012, .0165), (.018, .0135), (.040, .0120), (.044, .0165), (.054, .0165), (.057, .0140), (.057, .0085), (.040, .0070)], yn, az, "Pirinc", 20)
    for yy in (-.013, .013): don([(-.012, .0055), (-.006, .0040), (.006, .0040), (.012, .0055)], (1, 0, 0), az + Vector((0, yy, -.004)), "Celik", 12)
    boru([(s * .140, ty, tz), (s * .172, ty + .006, tz - .006), (s * .200, ty + .034, tz + .004), m + Vector((-s * .034, .066, -.030)), m + Vector((-s * .040, .038, -.012))], .0085, "Hortum", 10, 6)   # örgü hortum
    for p, y in (((s * .148, ty, tz), (s, .1, 0)), (m + Vector((-s * .040, .042, -.013)), (0, 1, -.3))): halka(y, p, .0070, .0112, -.006, .006, "Pirinc", 16)
    boru([(s * .060, ty - .036, tz), (s * .062, ty - .060, tz - .004), (s * .070, ty - .082, tz - .018)], .0100, "Koyu", 12, 3); n = Vector((s * .22, -.80, -.55)).normalized(); o = Vector((s * .070, ty - .082, tz - .018))   # hava çıkışı
    don([(-.010, .0125), (.000, .0140), (.006, .0140), (.010, .0120), (.036, .0200), (.040, .0205), (.041, .0185), (.012, .0095)], n, o, "Yanik", 24); simit(n, o + n * .004, .0140, .0024, "Pirinc", 22, 6)
takim = bitir("SirtTakimi")

# ================================================================ TEK ATLAS
hepsi = [bpy.data.objects[a] for a in ("SirtTakimi", "Pala", "Kanca")]
bpy.ops.object.select_all(action="DESELECT")
for o in hepsi: o.select_set(True); o.data.uv_layers.new(name="UV")
bpy.context.view_layer.objects.active = hepsi[0]; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=.0012, area_weight=.2); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
for o in hepsi:                                                    # pala göze yakın: daha çok piksel
    k = 1.9 if o.name == "Pala" else 1.
    for q in o.data.uv_layers[0].data: q.uv *= k
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, margin=.0014, scale=True); bpy.ops.object.mode_set(mode="OBJECT")
hepsi[1].location.x = 2; hepsi[2].location.x = -2                     # pişerken birbirini karartmasın
sc.render.engine = "CYCLES"; sc.cycles.samples = 6; sc.cycles.use_denoising = False; sc.render.bake.margin = 6
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(q, "use", True) for q in pr.devices]; sc.cycles.device = "GPU"
except Exception as h: print("cpu", h)
def pisir(ad, tur):
    im = bpy.data.images.new(ad, BOY, BOY, alpha=False, float_buffer=False); im.colorspace_settings.name = "sRGB" if ad == "renk" else "Non-Color"
    for m, c, p, e, cik, hd in MAL.values():
        t = m.node_tree; hd.image = im; t.nodes.active = hd
        if tur == "EMIT": t.links.new(c[ad], e.inputs[0]); t.links.new(e.outputs[0], cik.inputs[0])
        else: t.links.new(p.outputs[0], cik.inputs[0])
    for i, o in enumerate(hepsi):
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.bake(type=tur, use_clear=i == 0)
    return im
import numpy as np
def dizi(im): a = np.empty(BOY * BOY * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(-1, 4)
D = arg[1]; kay = lambda im, ad: (setattr(im, "filepath_raw", f"{D}/{ad}.png"), setattr(im, "file_format", "PNG"), im.save())
renk = pisir("renk", "EMIT"); kay(renk, "Kasnak_Renk"); nor = pisir("normal", "NORMAL"); kay(nor, "Kasnak_Normal"); me, pu = dizi(pisir("metal", "EMIT")), dizi(pisir("puruz", "EMIT"))
s = bpy.data.images.new("ms", BOY, BOY, alpha=True); s.colorspace_settings.name = "Non-Color"; s.alpha_mode = "CHANNEL_PACKED"; q = np.ones((BOY * BOY, 4), np.float32); q[:, :3] = me[:, :1]; q[:, 3] = 1 - pu[:, 0]; s.pixels.foreach_set(q.ravel()); kay(s, "Kasnak_Metal"); print("doku tamam")
for m, c, p, e, cik, hd in MAL.values(): m.node_tree.links.new(p.outputs[0], cik.inputs[0])
for o in hepsi: o.location = (0, 0, 0)
# Unity'de tek malzeme
if len(arg) > 2 and arg[2] != "-":
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.50, .56, .64, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
    for r, g in (((.8, .3, .6), 3.5), ((.9, -.4, 3.4), 1.6)): l = bpy.data.lights.new("g", "SUN"); l.energy = g; l.angle = .2; lo = bpy.data.objects.new("g", l); lo.rotation_euler = r; sc.collection.objects.link(lo)
    k = bpy.data.cameras.new("k"); ko = bpy.data.objects.new("k", k); sc.collection.objects.link(ko); sc.camera = ko; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 1000, 640
    for o in hepsi: o.hide_render = True
    for i, (o, y, h, mm) in enumerate(((takim, (.25, .75, -.05), (0, .05, -.31), 50), (takim, (-.80, .28, -.12), (-.1, .06, -.31), 55), (pala, (-.55, -.34, .30), (0, -.30, .02), 38), (pala, (-.20, -.10, .10), (0, -.02, .0), 45))):
        o.hide_render = False; ko.location = y; ko.rotation_euler = (Vector(h) - Vector(y)).to_track_quat("-Z", "Y").to_euler(); k.lens = mm; k.clip_start = .01; sc.render.filepath = arg[2] + f"{i}.png"; bpy.ops.render.render(write_still=True); o.hide_render = True
    for o in hepsi: o.hide_render = False
tek = bpy.data.materials.new("Kasnak")
for o in hepsi:
    for q in o.data.polygons: q.material_index = 0
    o.data.materials.clear(); o.data.materials.append(tek)
bpy.ops.object.select_all(action="DESELECT")
for o in hepsi: o.select_set(True)
bpy.ops.export_scene.fbx(filepath=arg[0] + "/Kasnak.fbx", use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE", use_tspace=False, add_leaf_bones=False)
