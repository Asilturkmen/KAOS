"""Yeni silahların el pozları: ortak karakterin kollarından (Karakter.fbx) birinci şahıs eli ve kavrama verisi üretir.
Çalıştır: blender -b --factory-startup -P eller.py -- <Karakter.fbx> <Eller.fbx> <Kavramalar.json>
Yönler Unity ekseninde (x sağ, y yukarı, z ileri); sıfır noktası tutulan yerin ortasıdır. Alanların açıklaması: ../kaos_karakter.py.
"""
import bpy, bmesh, sys, math, json, numpy as np
from mathutils import Matrix
kaynak, cikti, veri = sys.argv[sys.argv.index("--") + 1:]
FIST = {"index": (62, 78, 48), "middle": (66, 80, 50), "ring": (68, 80, 50), "pinky": (70, 80, 48)}
BP = [((0, .2, 1), -20), ((.3, 0, 1), -24), ((0, 0, 1), -26)]
GRIPS = {
    # Ekseni z olan sap (katana, balyoz, el bombası): ucu ileride, kamera +y tarafında
    "Kabza_SagEl": dict(el="sag", avuc=(.0185, .008, 0), yuz=(-.93, -.36, 0), bas=(0, 0, 1), dirsek=(.24, .20, -.95), kivrim=FIST, basparmak=BP),
    "Kabza_SolEl": dict(el="sol", avuc=(-.0185, .008, 0), yuz=(.93, -.36, 0), bas=(0, 0, 1), dirsek=(-.24, .20, -.95), kivrim=FIST, basparmak=BP),
    # Tüfek dipçiğinin bileği: ekseni öne ve yukarı eğik, işaret parmağı tetikte
    "Dipcik_SagEl": dict(el="sag", avuc=(.0225, -.004, 0), yuz=(-.97, .22, -.05), bas=(0, .30, .95), dirsek=(.34, -.36, -.87), kivrim={**FIST, "index": (24, 52, 30)}, acik={"index": 7}, basparmak=BP),
    # Kundağın önü: alttan ve soldan sarar
    "Kundak_SolEl": dict(el="sol", avuc=(-.016, -.025, 0), yuz=(.55, .83, -.02), bas=(-.40, .35, .85), dirsek=(-.46, -.54, -.70), kivrim={"index": (40, 62, 42), "middle": (44, 64, 42), "ring": (48, 64, 42), "pinky": (52, 62, 42)}, basparmak=[((0, .4, 1), -6), ((0, .4, 1), -6), ((0, 0, 1), -12)]),
}
FINGERS = ("index", "middle", "ring", "pinky"); EL, WR = np.array([.385, -.012, 1.330]), np.array([.612, -.005, 1.330])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=kaynak)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); DON = np.diag([-1., -1., 1.]); aw = np.array(arm.matrix_world)
KEM = {b.name: (aw @ np.array([*b.head_local, 1]))[:3] @ DON for b in arm.data.bones}; V = np.zeros((0, 3)); agirlik = []; PF = []; MATS = []
for src in (bpy.data.objects["Kollar"], bpy.data.objects["Govde"]):   # mont kolu gövde parçasında
    mw = np.array(src.matrix_world); bas0 = len(V); P = (np.array([v.co for v in src.data.vertices]) @ mw[:3, :3].T + mw[:3, 3]) @ DON; V = np.concatenate([V, P]); m0 = len(MATS); MATS += list(src.data.materials)
    for v in src.data.vertices:
        for g in v.groups:
            n = src.vertex_groups[g.group].name
            if n.endswith("_r"): agirlik.append((n[:-2], bas0 + v.index, g.weight))
    PF += [([bas0 + i for i in p.vertices], m0 + p.material_index) for p in src.data.polygons if all(P[i][0] > .215 for i in p.vertices)]
W = {}
for n, i, w in agirlik: W.setdefault(n, np.zeros(len(V)))[i] = w
U = lambda p: np.array([p[0], p[2], p[1]], float); unit = lambda v: v / np.linalg.norm(v)
def about(p, R): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ p; return M
def spin(axis, deg):
    k = unit(np.array(axis, float)); a = math.radians(deg); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
# Kameraya yakın kısım ince, ucu ekran dışında kalacak kadar uzun
VV = V.copy(); k = np.interp(V[:, 0], [.36, .50, .58, .63], [.60, .66, .74, .84])[:, None]; kol = V[:, 0] < .625; VV[kol, 1:] = ((V[:, 1:] - [-.008, 1.330]) * k + [-.008, 1.330])[kol]; VV[:, 0] = np.where(V[:, 0] < .36, .36 + (V[:, 0] - .36) * 1.7, V[:, 0])
liste = []; eller = []
for isim, g in GRIPS.items():
    m = np.array([1, 1, 1]) if g["el"] == "sag" else np.array([-1, 1, 1]); palm, bas, dirsek = (unit(U(g[a]) * m) for a in ("yuz", "bas", "dirsek")); bas = unit(bas - palm * (bas @ palm))
    R = np.stack([np.cross(palm, bas), bas, -palm], 1); H = np.eye(4); H[:3, :3] = R; H[:3, 3] = U(g["avuc"]) * m - R @ np.array([.672, 0, 1.3105])
    wr = (H @ np.array([*WR, 1]))[:3]; ax = -dirsek; up = unit(bas - ax * (bas @ ax)); FR = np.stack([ax, up, np.cross(ax, up)], 1); F = np.eye(4); F[:3, :3] = FR; F[:3, 3] = wr - FR @ WR
    T = {"hand": H}; yer = {}
    for n in FINGERS:
        M = H
        for i, a in enumerate(g["kivrim"][n]): r = spin((0, 1, 0), a) @ (spin((0, 0, 1), g.get("acik", {}).get(n, 0)) if i == 0 else np.eye(3)); M = M @ about(KEM[f"{n}_0{i + 1}_r"], r); T[f"{n}_0{i + 1}"] = M; yer[f"{n}_0{i + 1}"] = r
    M = H
    for i, (eks, a) in enumerate(g["basparmak"]): r = spin(eks, a); M = M @ about(KEM[f"thumb_0{i + 1}_r"], r); T[f"thumb_0{i + 1}"] = M; yer[f"thumb_0{i + 1}"] = r
    O = np.zeros_like(V); tw = np.zeros(len(V))
    for b, w in W.items(): M = T.get(b, F); O += w[:, None] * (VV @ M[:3, :3].T + M[:3, 3]); tw += w
    O = O / np.maximum(tw, 1e-6)[:, None] * m; kul = sorted({i for f, _ in PF for i in f}); yeni = {i: j for j, i in enumerate(kul)}
    me = bpy.data.meshes.new(isim); me.from_pydata((O[kul] @ DON).tolist(), [], [[yeni[i] for i in (f if g["el"] == "sag" else f[::-1])] for f, _ in PF])
    for x in MATS: me.materials.append(x)
    for p, (_, mi) in zip(me.polygons, PF): p.material_index = mi; p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=60); bm.to_mesh(me); bm.free()
    # kullanılmayan malzeme yuvaları kalmasın
    kullan = sorted({p.material_index for p in me.polygons}); ms = [me.materials[i] for i in kullan]; ix = [kullan.index(p.material_index) for p in me.polygons]; me.materials.clear(); [me.materials.append(x) for x in ms]; me.polygons.foreach_set("material_index", ix)
    o = bpy.data.objects.new(isim, me); bpy.context.collection.objects.link(o); eller.append(o); print("EL", isim, len(me.polygons), [x.name for x in ms])
    S = np.diag([*m, 1.]); toU = lambda v: [round(float(v[0]), 5), round(float(v[2]), 5), round(float(v[1]), 5)]
    liste.append({"ad": isim, "sol": g["el"] == "sol", "bilek": toU(S @ H @ np.array([*WR, 1])), "parmak": toU(S[:3, :3] @ H[:3, 0]), "yuz": toU(-(S[:3, :3] @ H[:3, 2])), "dirsek": toU(S[:3, :3] @ -F[:3, 0]),
                  "parmaklar": [round(float(q), 5) for f in (*FINGERS, "thumb") for i in (1, 2, 3) for q in Matrix(yer[f"{f}_0{i}"]).to_quaternion()]})
json.dump({"liste": liste}, open(veri, "w"))
for x in bpy.context.selected_objects: x.select_set(False)
for o in eller: o.select_set(True)
bpy.context.view_layer.objects.active = eller[0]
bpy.ops.export_scene.fbx(filepath=cikti, use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, add_leaf_bones=False, bake_space_transform=True); print("BITTI")
