"""Gerçekçi silahlar: Poly Haven taramalarını (CC0) oyun eksenine çevirir, çifteyi baştan modeller.
Çalıştır: blender -b --factory-startup -P silahlar.py -- <taramaların klasörü> <SilahModelleri.fbx> [önizleme.blend]
Unity ekseni: x sağ, y yukarı, z ileri (namlu/uç). Sıfır noktası sağ elin tuttuğu yerdir. Oynayan parçaların sıfırı kendi menteşesidir (MERKEZ).
"""
import bpy, bmesh, sys, math, os, json
from mathutils import Matrix, Vector
args = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); hepsi = []; MERKEZ = {}
UB = Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0)))          # Unity (x, y, z) -> dışa aktarma
B = lambda p: UB @ Vector(p)

def tarama(ad, M, kayma, parcalar):
    """M: Blender -> Unity 3x3, kayma: Unity uzayında. parcalar: yeni ad -> (kaynak adlar, menteşe)"""
    once = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{args[0]}/{ad}/{ad}.gltf"); yeni = {o.name: o for o in bpy.data.objects if o not in once}
    for isim, (kaynak, mente) in parcalar.items():
        os_ = [yeni.pop(k) for k in kaynak]
        for o in os_:
            T = Matrix.Translation(-Vector(mente)) @ Matrix.Translation(Vector(kayma)) @ M.to_4x4() @ o.matrix_world
            o.data.transform(UB.to_4x4() @ T); o.parent = None; o.matrix_world = Matrix.Identity(4)
        birlestir(os_, isim, mente)
    for o in yeni.values(): bpy.data.objects.remove(o, do_unlink=True)

def birlestir(os_, isim, mente=(0, 0, 0)):
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]
    if len(os_) > 1: bpy.ops.object.join()
    o = bpy.context.object; o.name = o.data.name = isim; hepsi.append(o); MERKEZ[isim] = [round(v, 4) for v in mente]; return o

# ---------------------------------------------------------------- Taramalar
yatay = Matrix(((0, -1, 0), (0, 0, 1), (1, 0, 0)))         # +x namlu -> z
dik = Matrix(((0, 1, 0), (1, 0, 0), (0, 0, 1)))            # +z uç -> z, +x sırt -> y
K = (0, .012, .352); b = "bolt_action_rifle_7_62"
tarama(b, yatay, K, {"Nisanci_Govde": ([b, b + "_scope", b + "_trigger", b + "_wrap"], (0, 0, 0)), "Nisanci_Kol": ([b + "_bolt_a"], (0, .063, .115)), "Nisanci_Mekanizma": ([b + "_bolt_b"], (0, .063, .115)), "Nisanci_Mermi": ([b + "_bullet_54mm"], (0, -.043, .151))})
# Fırlayan boş kovan: çekirdeği kesilir
o = hepsi[-1]; o.name = o.data.name = "Nisanci_Kovan"; MERKEZ["Nisanci_Kovan"] = MERKEZ.pop("Nisanci_Mermi"); bm = bmesh.new(); bm.from_mesh(o.data)
bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=B((0, 0, .015)), plane_no=B((0, 0, 1)), clear_outer=True); bm.to_mesh(o.data); bm.free()
tarama("antique_katana_01", dik, (0, 0, .075), {"Katana": (["antique_katana_01"], (0, 0, 0))})
tarama("sledgehammer_01", dik, (0, 0, .40), {"Balyoz": (["sledgehammer_01"], (0, 0, 0))})
tarama("stick_grenade", dik, (0, 0, .055), {"Bomba": (["stick_grenade"], (0, 0, 0))})

# ---------------------------------------------------------------- Çifte (kısa namlulu, kırma)
MAT = {n: bpy.data.materials.new(n) for n in ("CifteAhsap", "CifteCelik", "CifteKasa", "CifteSari")}; parca = []
def bitir(o, mat, yumusak=40, olcek=4.0, boyuna=False):
    """Malzeme, yumuşatma ve kutu izdüşümü UV (olcek: metrede kaç doku). boyuna: damar z boyunca akar."""
    me = o.data; me.materials.clear(); me.materials.append(MAT[mat]); bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(yumusak)); uv = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n = UB.transposed() @ p.normal; yan = abs(n.x) >= abs(n.y)
        for li in p.loop_indices:
            q = UB.transposed() @ me.vertices[me.loops[li].vertex_index].co; e = q.y if yan else q.x
            uv.data[li].uv = (e * olcek + .3, q.z * olcek) if boyuna else (q.z * olcek, e * olcek + .3)
    parca.append(o); return o
def ag(v, f, mat, pah=0, **k):
    me = bpy.data.meshes.new("p"); me.from_pydata([B(p) for p in v], [], f); me.update(); o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    if pah: m = o.modifiers.new("b", "BEVEL"); m.width = pah; m.segments = 3; m.limit_method = "ANGLE"; m.angle_limit = math.radians(35); bpy.ops.object.modifier_apply(modifier="b")
    return bitir(o, mat, **k)
def loft(kesit, mat, n=28, kapali=True, us=2.4, **k):
    """kesit: (z, y merkez, yarı en, üst yarı boy, alt yarı boy, eğim) listesi; süper elips kesitler."""
    v, f = [], []
    for z, y, a, bu, bd, eg in kesit:
        for i in range(n):
            t = math.tau * i / n; c, s = math.cos(t), math.sin(t); h = bu if s > 0 else bd; yy = math.copysign(abs(s) ** (2 / us), s) * h
            v.append((math.copysign(abs(c) ** (2 / us), c) * a, y + yy, z - yy * eg))
    for j in range(len(kesit) - 1): f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    f += [tuple(range(n)), tuple(range((len(kesit) - 1) * n, len(kesit) * n))[::-1]]
    return ag(v, f, mat, **k)
def ara(k, adim):
    """Kontrol kesitlerinin arasını Catmull-Rom ile doldurur."""
    c = []; P = [k[0], *k, k[-1]]
    for i in range(1, len(P) - 2):
        for j in range(adim):
            t = j / adim; c.append(tuple(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3) for a, b, c_, d in zip(*P[i - 1:i + 3])))
    return [*c, k[-1]]
def torna(x, y, pr, mat, n=32, **k):
    """pr: (z, yarıçap) profili, z ekseni çevresinde döner."""
    v = [(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n), z) for z, r in pr for i in range(n)]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(pr) - 1) for i in range(n)]
    return ag(v, f, mat, **k)
def levha(pts, en, mat, pah, x=0., **k):
    n = len(pts); v = [(x - en / 2, y, z) for z, y in pts] + [(x + en / 2, y, z) for z, y in pts]
    return ag(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat, pah, **k)
def boru(pts, r, mat, yassi=1.0):
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.resolution_u = 10; cu.use_fill_caps = True; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for q, p in zip(sp.bezier_points, pts): q.co = B(p); q.handle_left_type = q.handle_right_type = "AUTO"
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.ops.object.convert(target="MESH"); return bitir(bpy.context.object, mat, 60)
def disk(x, y, z, r, kalin, mat, eksen="x"):
    n = 20; v = []
    for s in (-.5, .5):
        for i in range(n): c, q = r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n); v.append((x + s * kalin, y + c, z + q) if eksen == "x" else (x + c, y + s * kalin, z + q) if eksen == "y" else (x + c, y + q, z + s * kalin))
    return ag(v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat, .0006)

EKS = .052; X = .0118; MEN = (0, .022, .160)                # namlu ekseninin yüksekliği, iki namlunun yarı aralığı, menteşe
# Dipçik: tabanca kabzasına inen kısa kesim, ceviz
loft(ara([(.062, .034, .0215, .021, .021, 0), (.030, .030, .0205, .0195, .0205, .10), (-.004, .016, .0178, .0180, .0200, .32), (-.040, -.006, .0165, .0190, .0205, .52), (-.078, -.033, .0170, .0205, .0225, .62), (-.112, -.060, .0185, .0215, .0250, .66), (-.128, -.073, .0170, .0195, .0225, .66), (-.132, -.076, .0120, .0140, .0165, .66)], 5), "CifteAhsap", yumusak=70, olcek=3.2, boyuna=True)
disk(0, -.0765, -.1335, .0065, .003, "CifteSari", "z")
# Kasa: yan plakalar, üst dil, emniyet, vidalar
levha([(.058, .012), (.150, .010), (.168, .014), (.168, .031), (.128, .034), (.126, .066), (.112, .071), (.082, .066), (.058, .054)], .0445, "CifteKasa", .0035, olcek=6)
levha([(.066, .018), (.148, .016), (.120, .046), (.076, .050)], .0466, "CifteKasa", .0012, olcek=9)
levha([(-.012, .037), (.082, .0660), (.082, .0610), (-.012, .032)], .0125, "CifteCelik", .0016)
boru([(0, .0690, .086), (.004, .0715, .070), (.010, .0705, .052)], .0042, "CifteCelik"); levha([(.030, .0530), (.046, .0585), (.046, .0545), (.030, .0490)], .0085, "CifteSari", .0012)
for s in (-1, 1):
    disk(s * .0238, .0215, .160, .0068, .0022, "CifteCelik"); disk(s * .0238, .030, .088, .0036, .0020, "CifteCelik"); disk(s * .0238, .040, .106, .0028, .0020, "CifteCelik")
# Tetik korkuluğu ve iki tetik
boru([(0, .013, .120), (0, -.012, .117), (0, -.0215, .098), (0, -.0225, .074), (0, -.012, .052), (0, .010, .040)], .0030, "CifteCelik")
for z, x in ((.094, .003), (.076, -.003)): boru([(x, .014, z + .004), (x, .001, z + .003), (x, -.0125, z - .004)], .0023, "CifteSari")
g1 = birlestir(parca, "Cifte_Govde"); parca = []
# Namlular: gerçekten delik, arkada fişek yatağı, ağızda pah
son = .520; bas = .1285
for s in (-1, 1): torna(s * X, EKS, [(bas, .0106), (bas, .0137), (.150, .0137), (.215, .0128), (.330, .0116), (son - .002, .0110), (son, .0106), (son, .0094), (son - .002, .0091), (.200, .0091), (.196, .0104), (bas, .0106)], "CifteCelik", olcek=6)
levha([(bas, EKS + .0105), (son - .004, EKS + .0085), (son - .004, EKS + .0118), (bas, EKS + .0150)], .0085, "CifteCelik", .0012, olcek=6); levha([(bas, EKS - .0115), (son - .006, EKS - .0085), (son - .006, EKS - .003), (bas, EKS - .003)], .0090, "CifteCelik", .001, olcek=6)
for i in range(38): levha([(.150 + i * .0092, EKS + .0140 - i * .00008), (.1535 + i * .0092, EKS + .0140 - i * .00008), (.1535 + i * .0092, EKS + .0154 - i * .00008), (.150 + i * .0092, EKS + .0154 - i * .00008)], .0080, "CifteCelik", 0)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=.0026); me = bpy.data.meshes.new("a"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("a", me); bpy.context.collection.objects.link(o); o.location = B((0, EKS + .0140, son - .010)); bitir(o, "CifteSari", 80)
levha([(.134, .030), (.158, .030), (.158, .043), (.134, .043)], .0120, "CifteCelik", .001)
# El kundağı: namluların altını saran ceviz
loft(ara([(.172, .036, .0235, .010, .016, 0), (.200, .034, .0250, .012, .0185, 0), (.250, .034, .0245, .012, .0185, 0), (.300, .036, .0232, .011, .0165, 0), (.330, .039, .0205, .009, .0130, 0), (.341, .042, .0140, .006, .0085, 0)], 5), "CifteAhsap", yumusak=70, olcek=3.2, boyuna=True)
disk(0, .0160, .250, .0050, .003, "CifteSari", "y")
o = birlestir(parca, "Cifte_Namlu", MEN); o.data.transform(Matrix.Translation(-B(MEN))); parca = []
torna(0, 0, [(0, .0001), (0, .0098), (.0016, .0118), (.0030, .0118), (.0034, .0101), (.0150, .0101)], "CifteSari"); pr = [(.0150, .0099), (.062, .0099), (.066, .0085), (.066, .0001)]
MAT["CifteFisek"] = bpy.data.materials.new("CifteFisek"); torna(0, 0, pr, "CifteFisek"); birlestir(parca, "Cifte_Fisek"); parca = []

for o in hepsi:
    v = [UB.transposed() @ x.co for x in o.data.vertices]; print("MODEL", o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), [m.name for m in o.data.materials], [tuple(round(f(q[i] for q in v), 3) for i in range(3)) for f in (min, max)], "merkez", MERKEZ[o.name])
if len(args) > 2: bpy.ops.wm.save_as_mainfile(filepath=args[2])
for x in bpy.context.selected_objects: x.select_set(False)
for o in hepsi: o.select_set(True)
bpy.ops.export_scene.fbx(filepath=args[1], use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False); print("BITTI")
