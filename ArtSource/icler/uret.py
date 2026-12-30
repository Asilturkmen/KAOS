"""Bina içlerini üretir: her parçanın ışığı Cycles'ta köşelere pişirilir, hepsi tek FBX olur, yerleşim JSON'a yazılır.
  blender -b --factory-startup -P uret.py -- prime --ara <geçici klasör> [--parca CIFT_A,LOBI] [--say 128] [--fbx <mutlak yol>.fbx --json <mutlak yol>.json]
Parçalar bir kez pişirilip geçici klasörde saklanır; --fbx klasördekilerin tümünü birleştirir. Unity tarafı: KAOS > Bina İçlerini Kur."""
import bpy, sys, os, math, json, pickle, traceback, importlib
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]; A = sys.argv[sys.argv.index("--") + 1:]; al = lambda k, y=None: A[A.index(k) + 1] if k in A else y
bpy.ops.wm.read_factory_settings(use_empty=True)
import bina_kit as B
I = B.I; bina = importlib.import_module(A[0]); ARA = os.path.join(al("--ara"), A[0]); os.makedirs(ARA, exist_ok=True); I._ORNEK["say"] = int(al("--say", "128"))
def onar(o, q, yakin):
    """Duvara asılı resmin, dolabın, havlunun hemen arkasında kalan köşe simsiyah pişer ve gölgesi yüzün görünen yanına yayılır. Önü yakin metreden kısa mesafede kapalı köşelerin ışığını açıktaki komşularından tamamlar.
    Yalnız modülünde ISIK_ONAR olan binada (Prime) çalışır."""
    from mathutils.bvhtree import BVHTree
    V = np.array(o.v); F = o.f; ag = BVHTree.FromPolygons([tuple(p) for p in o.v], F); N = np.array([n for f in o.n for n in f]); idx = np.array([i for f in F for i in f]); say = np.array([len(f) for f in F]); ilk = np.cumsum(np.r_[0, say[:-1]]); yn = np.repeat(np.arange(len(F)), say)
    c = np.add.reduceat(V[idx], ilk) / say[:, None]; P = V[idx] + (c[yn] - V[idx]) * .06; P += N * .012; kapali = np.fromiter((ag.ray_cast(B.Vector(p), B.Vector(n), yakin)[0] is not None for p, n in zip(P, N)), bool, len(P))
    k = np.concatenate([np.round(V[idx] / .004), np.round(N * 4)], 1).astype(np.int64); _, t = np.unique(k, axis=0, return_inverse=True); t = t.ravel(); n = t.max() + 1; L = np.concatenate([q["uv1"], q["uv2"][:, :1]], 1).astype(float); kp = np.bincount(t, kapali) > 0; top = np.stack([np.bincount(t, L[:, j]) for j in range(3)], 1) / np.bincount(t)[:, None]
    e = [(t[a + i], t[a + (i + 1) % m]) for a, m in zip(ilk, say) for i in range(m)] + [(t[a], t[a + 2]) for a, m in zip(ilk, say) if m == 4]; e = np.array(e); e = np.r_[e, e[:, ::-1]]; dolu = ~kp
    for _ in range(12):
        g = dolu[e[:, 1]] & ~dolu[e[:, 0]]
        if not g.any(): break
        w = np.bincount(e[g, 0], minlength=n); y = w > 0; top[y] = np.stack([np.bincount(e[g, 0], top[e[g, 1], j], n) for j in range(3)], 1)[y] / w[y, None]; dolu |= y
    L = top[t].astype(np.float32); q["uv1"], q["uv2"][:, 0] = L[:, :2], L[:, 2]


for kod in (al("--parca").split(",") if al("--parca") else []):
    try:
        yap, kw = bina.PARCA[kod]; o = B.Parca(kod, **kw); yap(o)
        if o.sabit is not None: I.isik_hesapla, asil = (lambda q: np.full((sum(map(len, q.f)), 3), q.sabit, np.float32)), I.isik_hesapla
        q = I.hesapla(o)
        if o.sabit is not None: I.isik_hesapla = asil
        if o.sabit is None and getattr(bina, "ISIK_ONAR", 0): onar(o, q, bina.ISIK_ONAR)
        q["cv"], q["cf"] = o.cv, o.cf; q["otur"] = []
        for P in o.kyuz: k = len(q["kv"]); q["kv"] += P; q["kf"].append(tuple(range(k, k + len(P))))
        for M, c, b, yon in o.otur: a = math.degrees(math.atan2(M[1][0], M[0][0])) + yon; q["otur"].append([*(round(v, 3) for v in M @ B.Vector(c)), round(a, 1)])
        pickle.dump(q, open(f"{ARA}/{kod}.pkl", "wb"))
    except Exception: print("HATA", kod); traceback.print_exc(file=sys.stdout)
if al("--fbx"):
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    var = [k for k in bina.PARCA if os.path.exists(f"{ARA}/{k}.pkl")]; print("eksik", [k for k in bina.PARCA if k not in var]); otur = {}
    for k in var:
        q = pickle.load(open(f"{ARA}/{k}.pkl", "rb")); q["v"] = q["v"] * (-1, -1, 1); q["n"] = q["n"] * (-1, -1, 1); q["kv"] = [(-x, -y, z) for x, y, z in q["kv"]]; I.kur(q); otur[k] = q["otur"]
        if q["cf"]:
            me = bpy.data.meshes.new(f"IC_{k}_G"); me.from_pydata([(-x, -y, z) for x, y, z in q["cv"]], [], q["cf"]); me.materials.append(bpy.data.materials.get("IcCam") or bpy.data.materials.new("IcCam")); bpy.context.collection.objects.link(bpy.data.objects.new(me.name, me))
    for o in bpy.data.objects: o.select_set(True)
    os.makedirs(os.path.dirname(al("--fbx")), exist_ok=True); bpy.ops.export_scene.fbx(filepath=al("--fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, colors_type="SRGB")
    j = bina.yerlesim(); j["otur"] = [dict(parca=k, n=[v for p in L for v in p]) for k, L in otur.items() if L]; os.makedirs(os.path.dirname(al("--json")), exist_ok=True); json.dump(j, open(al("--json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":")); print("AKTARILDI", len(var), "parça")
