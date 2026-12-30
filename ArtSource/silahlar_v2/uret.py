"""Modeli kurar, UV açar, haritaları pişirir, FBX yazar.
blender -b --factory-startup -P uret.py -- tufek|tabanca <ara klasör> <fbx> <doku boyu> [pisirme=0]
Ara klasördeki .npy haritalarını doku.py renge, normale ve metal+pürüzsüzlüğe çevirir."""
import bpy, bmesh, sys, os, math, time, json, importlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[sys.argv.index("--") + 1:]
AD, ARA, FBX, BOY = A[0], A[1], A[2], int(A[3]); PISIR = "pisirme=0" not in A
os.makedirs(ARA, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
import ortak as o, sahne
mod = importlib.import_module(AD); t0 = time.time()


def de(*a): print("==", round(time.time() - t0, 1), *a, flush=True)


S = mod.kur(); G = []
for p, ad, n in S.gruplar: o.temizle(n); o.cevir(n); o.yumusat(n, getattr(mod, "SERT", {}).get(ad, 32)); n.name = n.data.name = ad; G.append((p, ad, n))
de("geometri", sum(len(n.data.polygons) for *_, n in G))

# ------------------------------------------------------------------ UV: düz izdüşüm parçaları
YOG = getattr(mod, "YOGUNLUK", {}); HAREKETLI = {p for p, *_ in G} - {AD.capitalize() + "_Govde"} - set(getattr(mod, "SABIT", ()))


def bvh(ns):
    V = []; F = []
    for n in ns:
        b = len(V); V += [v.co[:] for v in n.data.vertices]; F += [[b + i for i in f.vertices] for f in n.data.polygons]
    return BVHTree.FromPolygons(V, F)


duran = bvh([n for p, _, n in G if p not in HAREKETLI]); kendi = {p: bvh([n for q, _, n in G if q == p]) for p in HAREKETLI}
rs = np.random.RandomState(4); YON = rs.normal(size=(28, 3)); YON /= np.linalg.norm(YON, axis=1)[:, None]; YON = [Vector(v) for v in YON]


def aciklik(agac, f):
    c = f.calc_center_median() + f.normal * 2e-4; a = b = 0
    for y in YON:
        d = y if y.dot(f.normal) > 0 else -y; b += 1; a += agac.ray_cast(c, d, .09)[0] is None
    return a / b


COS = math.cos(math.radians(42)); sayi = 0; alan = 0
for p, ad, n in G:
    bm = bmesh.new(); bm.from_mesh(n.data); bm.faces.ensure_lookup_table(); uv = bm.loops.layers.uv.new("UVMap"); nr = [f.normal.copy() for f in bm.faces]; ar = [f.calc_area() for f in bm.faces]
    kim = [-1] * len(bm.faces); par = []
    for s in sorted(range(len(ar)), key=lambda i: -ar[i]):
        if kim[s] >= 0: continue
        k = len(par); kim[s] = k; L = [s]; ort = nr[s] * max(ar[s], 1e-10); i = 0
        while i < len(L):
            f = bm.faces[L[i]]; i += 1
            for e in f.edges:
                if not e.smooth: continue
                for g in e.link_faces:
                    j = g.index
                    if kim[j] < 0 and g.material_index == f.material_index and nr[j].dot(ort.normalized()) > COS and nr[j].dot(nr[s]) > COS: kim[j] = k; L.append(j); ort += nr[j] * ar[j]
        par.append((L, ort.normalized()))
    agac = kendi.get(p, duran)
    for L, N in par:
        ek = Vector((0, 1, 0)) if abs(N.y) < .8 else Vector((1, 0, 0)); u = (ek - N * ek.dot(N)).normalized(); v = N.cross(u)
        buyuk = sorted(L, key=lambda i: -ar[i])[:5]; ac = max(aciklik(agac, bm.faces[i]) for i in buyuk); al = sum(ar[i] for i in L)
        k = YOG.get(ad, YOG.get(p, 1.0)) * (.22 if ac < .03 else .5 if ac < .10 else 1.0)
        if bm.faces[L[0]].material_index == o.NO["Karanlik"]: k *= .3
        alan += al * k * k
        for i in L:
            for l in bm.faces[i].loops: l[uv].uv = (l.vert.co.dot(u) * k * 2 + sayi * .001, l.vert.co.dot(v) * k * 2)
        sayi += 1
    bm.to_mesh(n.data); bm.free()
de("uv parçası", sayi, "alan", round(alan, 4))
bpy.ops.object.select_all(action="DESELECT")
for *_, n in G: n.select_set(True)
bpy.context.view_layer.objects.active = G[0][2]; sc = bpy.context.scene; sc.tool_settings.use_uv_select_sync = True
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION", margin=3.0 / BOY, shape_method="CONCAVE" if sayi < 9000 else "AABB")
bpy.ops.object.mode_set(mode="OBJECT")
ua = 0
for *_, n in G:
    q = np.zeros(len(n.data.loops) * 2, "f"); n.data.uv_layers["UVMap"].data.foreach_get("uv", q); q = q.reshape(-1, 3, 2); d1 = q[:, 1] - q[:, 0]; d2 = q[:, 2] - q[:, 0]; ua += np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum() / 2
YOGUN = math.sqrt(ua / alan) * BOY / 1000; de("paketlendi, doluluk", round(float(ua), 3), "yoğunluk piksel/mm", round(YOGUN, 2))

# Yüzlere kimlik: malzeme ve grup numarası
for gi, (p, ad, n) in enumerate(G):
    at = n.data.attributes.new("kimlik", "FLOAT_COLOR", "CORNER"); m = np.zeros(len(n.data.polygons), "i"); n.data.polygons.foreach_get("material_index", m)
    c = np.repeat(np.stack([(m + 1) / 32.0, np.full(len(m), (gi + 1) / 256.0), np.zeros(len(m)), np.ones(len(m))], 1), 3, 0).astype("f"); at.data.foreach_set("color", c.ravel())
json.dump({"gruplar": [[p, ad] for p, ad, _ in G], "yogunluk": YOGUN, "malzeme": o.MALZEME, "boy": BOY, "pivot": S.pivot}, open(f"{ARA}/bilgi.json", "w"))


def birlestir(ad, kay):
    ks = []
    for gi, (p, a, n) in enumerate(G):
        k = n.copy(); k.data = n.data.copy(); sc.collection.objects.link(k); v = kay(gi, p); k.data.transform(__import__("mathutils").Matrix.Translation(v)); ks.append(k)
    bpy.ops.object.select_all(action="DESELECT")
    for k in ks: k.select_set(True)
    bpy.context.view_layer.objects.active = ks[0]; bpy.ops.object.join(); r = bpy.context.object; r.name = ad; return r


if PISIR:
    # Patlatılmış kopya: her grup tek başına, pah komşu parçaya bulaşmaz
    cap = 1.0; k3 = math.ceil(len(G) ** (1 / 3))
    X = birlestir("patlak", lambda i, p: Vector(((i % k3 - k3 / 2) * cap, (i // k3 % k3 - k3 / 2) * cap, (i // k3 // k3 - k3 / 2) * cap)))
    hs = sorted(HAREKETLI); Y = birlestir("toplu", lambda i, p: Vector((0, 0, 0))); Z = birlestir("ao", lambda i, p: Vector((0, 0, 0)) if p not in HAREKETLI else Vector((1.5 * (hs.index(p) + 1), 0, 0)))
    for *_, n in G: n.hide_render = True
    sahne.cycles(sc, 32); sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.render.bake.margin = 0
    img = bpy.data.images.new("pis", BOY, BOY, alpha=True, float_buffer=True); img.colorspace_settings.name = "Non-Color"
    PAH = getattr(mod, "PAH", {}); R0 = {"Eloksal": .55, "Serakot": .6, "PolSiyah": .7, "PolKum": .8, "Celik": .32, "Parlak": .4, "Lastik": .7, "Pirinc": .15, "Bakir": .1, "Optik": .5, "Aksan": .6, "Karanlik": .2, "Fosfor": .1, "Grafit": .36}; R0.update(PAH)

    def nodlar(kur_):
        for m in o.malzemeler():
            m.use_nodes = True; n = m.node_tree.nodes; n.clear(); l = m.node_tree.links; out = n.new("ShaderNodeOutputMaterial"); im = n.new("ShaderNodeTexImage"); im.image = img; n.active = im; im.select = True
            s = kur_(m, n, l); l.new(s, out.inputs[0])

    def isima(n, l, soket): e = n.new("ShaderNodeEmission"); l.new(soket, e.inputs[0]); return e.outputs[0]

    def pisir(ad, ob, kur_, ornek, tur="EMIT"):
        nodlar(kur_); bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        for q in (X, Y, Z): q.hide_render = q is not ob
        img.pixels.foreach_set(np.zeros(BOY * BOY * 4, "f")); sc.cycles.samples = ornek
        kw = {"normal_space": "TANGENT"} if tur == "NORMAL" else {}
        bpy.ops.object.bake(type=tur, margin=0, use_clear=True, **kw); a = np.zeros(BOY * BOY * 4, "f"); img.pixels.foreach_get(a); a = a.reshape(BOY, BOY, 4)[::-1, :, :3]
        np.save(f"{ARA}/{ad}.npy", a.astype("f4" if ad == "konum" else "f2")); de("pişti", ad)

    def geo(cik):
        def k(m, n, l):
            g = n.new("ShaderNodeNewGeometry"); a = n.new("ShaderNodeVectorMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = (.5,) * 3; a.inputs[2].default_value = (.5,) * 3; l.new(g.outputs[cik], a.inputs[0]); return isima(n, l, a.outputs[0])
        return k

    def kimlik(m, n, l): a = n.new("ShaderNodeAttribute"); a.attribute_name = "kimlik"; return isima(n, l, a.outputs["Color"])

    def pahli(m, n, l):
        b = n.new("ShaderNodeBevel"); b.samples = 16; b.inputs["Radius"].default_value = R0[m.name] * .001; q = n.new("ShaderNodeBsdfDiffuse"); l.new(b.outputs[0], q.inputs["Normal"]); return q.outputs[0]

    def aon(n, uz, ic=False): a = n.new("ShaderNodeAmbientOcclusion"); a.samples = 16; a.inside = ic; a.only_local = True; a.inputs["Distance"].default_value = uz * .001; return a.outputs["AO"]

    def kenar(m, n, l):
        c = n.new("ShaderNodeCombineColor"); l.new(aon(n, 3.0), c.inputs[0]); l.new(aon(n, .9, True), c.inputs[1]); l.new(aon(n, 3.5, True), c.inputs[2]); return isima(n, l, c.outputs[0])

    def ao(m, n, l): c = n.new("ShaderNodeCombineColor"); l.new(aon(n, 45), c.inputs[0]); l.new(aon(n, 12), c.inputs[1]); return isima(n, l, c.outputs[0])

    pisir("kimlik", Y, kimlik, 1); pisir("konum", Y, geo("Position"), 8); pisir("yon", Y, geo("True Normal"), 1)
    pisir("normal", X, pahli, 96, "NORMAL"); pisir("kenar", X, kenar, 32); pisir("ao", Z, ao, 48)
    for q in (X, Y, Z): bpy.data.objects.remove(q)

# ------------------------------------------------------------------ parçalar, eksen noktaları, FBX
for m in o.malzemeler(): m.node_tree.nodes.clear()
ortak_m = bpy.data.materials.new(AD.capitalize() + "V2"); cam_m = bpy.data.materials.new("Silah_Cam"); son = []
for p in dict.fromkeys(q for q, *_ in G):
    ns = [n for q, _, n in G if q == p]; bpy.ops.object.select_all(action="DESELECT")
    for n in ns: n.hide_render = False; n.select_set(True)
    bpy.context.view_layer.objects.active = ns[0]
    if len(ns) > 1: bpy.ops.object.join()
    r = bpy.context.object; r.name = r.data.name = p; r.data.attributes.remove(r.data.attributes["kimlik"]); r.data.materials.clear(); r.data.materials.append(ortak_m); r.data.polygons.foreach_set("material_index", [0] * len(r.data.polygons)); son.append(r)
if S.cam:
    for c in S.cam: o.temizle(c); o.cevir(c); o.yumusat(c); c.data.materials.clear(); c.data.materials.append(cam_m)
    bpy.ops.object.select_all(action="DESELECT")
    for c in S.cam: c.select_set(True)
    bpy.context.view_layer.objects.active = S.cam[0]; bpy.ops.object.join(); r = bpy.context.object; r.name = r.data.name = AD.capitalize() + "_Cam"; r.data.polygons.foreach_set("material_index", [0] * len(r.data.polygons))
    r.data.uv_layers.new(name="UVMap"); son.append(r)
tablo = {}
for r in son:
    q = sahne.B([k / 1000 for k in S.pivot[r.name]]); r.data.transform(__import__("mathutils").Matrix.Translation(-q)); r.location = q; tablo[r.name] = len(r.data.polygons)
de("ÜÇGEN", tablo, "toplam", sum(v for k, v in tablo.items() if not k.startswith("Kovan")))
bpy.ops.object.select_all(action="DESELECT")
for r in son: r.select_set(True)
if FBX != "-": bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_tspace=False, bake_anim=False, use_triangles=False)
bpy.ops.wm.save_as_mainfile(filepath=f"{ARA}/model.blend"); de("BİTTİ")
