"""E93'ün ortak araçları: çok malzemeli toplayıcı, resim yapıştırma, ızgara yüzey."""
import os, sys, math, json
YERI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(YERI), "arac"))
import numpy as np, bpy, bmesh
import kaporta
from kaporta import *
from sokum import yuzey, tup, oval

AT = json.load(open(os.path.join(YERI, "atlas.json"))); PALET, YAZI = AT["palet"], AT["yazi"]
# model malzemesi: paletten renk alanlar tek malzemeye iner, ötekiler burada
OZEL = dict(Boya="Boya", CamOn="Cam", CamYan="Cam", CamArka="CamKoyu", FarCam="E93_FarCam", StopCam="E93_StopCam", Deri="E93_Deri", DeriSiyah="E93_DeriSiyah", Petek="E93_Petek", Yazi="E93_Yazi", Kadran="E93_Kadran", AynaCam="E93_Ayna", Ibre="E93_Ibre", FarIsik="FarIsik", StopIsik="StopIsik")
DOSE = dict(E93_Deri=.15, E93_DeriSiyah=.10, E93_Petek=.034)   # döşenen dokuların bir karesi kaç metre
ES = dict(IcKaplama='Siyah', Plastik='PlastikSiyah', DosemeKoyu='Hali', Metal='MotorMetal')   # kitin kendi malzeme adları
kaporta.RENK.clear()   # palet uv'sini biz veriyoruz


class Top(Toplayici):
    def bitir(s, ad, opak=False, sade=.9, uzak=False):
        s.parcalar()
        if not s.v: return None
        V, N, UV, M = np.concatenate(s.v), np.concatenate(s.n), np.concatenate(s.uv), np.concatenate(s.m); L = np.linalg.norm(N, axis=1); N = N / np.maximum(L, 1e-9)[:, None]
        if s.isik: M = np.full(len(M), s.isik, object)
        if opak: M = np.array(["CamOpak" if a in ("CamOn", "CamYan", "CamArka") else {"FarCam": "Reflektor", "StopCam": "StopIc", "Petek": "Izgara", "AynaCam": "Ayna", "Deri": "Dikis", "DeriSiyah": "Siyah"}.get(a, a) for a in M], object)
        M = np.array([ES.get(a, a) for a in M], object); G = np.empty(len(M), object); q = np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]); eks = np.abs(q).argmax(1)
        for a in set(M):
            k = np.nonzero(M == a)[0]; kk = np.repeat(M == a, 3)
            if a in PALET: G[k] = "E93_Parca"; UV[kk] = PALET[a]; continue
            if a not in OZEL: raise SystemExit(f"malzeme yok: {a} ({ad})")
            G[k] = OZEL[a]
            if a == "AynaCam": q_ = V[kk][:, :2]; lo, hi = q_.min(0), q_.max(0); UV[kk] = np.column_stack([1 - (q_[:, 0] - lo[0]) / (hi[0] - lo[0]), (q_[:, 1] - lo[1]) / (hi[1] - lo[1])])   # arkaya bakan kameranın görüntüsü sağ sol ters düşer
            if OZEL[a] in DOSE:
                for e, (i, j) in ((0, (2, 1)), (1, (0, 2)), (2, (0, 1))): t = np.repeat((M == a) & (eks == e), 3); UV[t] = V[t][:, [i, j]] / DOSE[OZEL[a]]
        key = np.column_stack([np.round(V / 2e-5), np.round(N * 50), np.round(UV * 4096)]).astype(np.int64); _, ilk, ters = np.unique(key, axis=0, return_index=True, return_inverse=True); f = ters.ravel().reshape(-1, 3); iyi = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, G = f[iyi], G[iyi]; v, n, u = V[ilk], N[ilk], UV[ilk]
        me = bpy.data.meshes.new(ad); me.from_pydata(np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], f[:, ::-1].tolist()); adlar = sorted(set(G), key=lambda a: (a != "Boya", a)); [me.materials.append(bpy.data.materials.get(a) or bpy.data.materials.new(a)) for a in adlar]
        me.polygons.foreach_set("material_index", [adlar.index(a) for a in G]); me.polygons.foreach_set("use_smooth", [True] * len(f)); lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); me.uv_layers.new(name="UV").data.foreach_set("uv", u[lv].ravel()); me.attributes.new("nrm", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.stack([-n[:, 0], -n[:, 2], n[:, 1]], 1).ravel())
        if sade:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(sade), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"}); bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY"); bm.to_mesh(me); bm.free()
        nb = np.empty(len(me.vertices) * 3); me.attributes["nrm"].data.foreach_get("vector", nb); nb = nb.reshape(-1, 3); lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); me.attributes.remove(me.attributes["nrm"]); me.normals_split_custom_set(nb[lv].tolist())
        o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); P.nesneler.append(o); print("MODEL", ad, len(f), "->", len(me.polygons), len(me.vertices)); return o


def resim(T, ad, c, sag, ust, en, boy=None, mat="Yazi"):
    """Atlastan düz resim. sag ve ust: bakana göre yönler."""
    a = YAZI[ad]; c, sag, ust = (np.array(q, float) for q in (c, sag, ust)); sag /= np.linalg.norm(sag); ust -= sag * (ust @ sag); ust /= np.linalg.norm(ust); boy = boy or en * (a[3] - a[1]) / (a[2] - a[0]); n = -np.cross(sag, ust)
    q = np.array([c - sag * en / 2 - ust * boy / 2, c + sag * en / 2 - ust * boy / 2, c + sag * en / 2 + ust * boy / 2, c - sag * en / 2 + ust * boy / 2]); u = np.array([(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])]); V, U = q[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 3), u[[0, 1, 2, 0, 2, 3]].reshape(2, 3, 2)
    if np.cross(V[0, 1] - V[0, 0], V[0, 2] - V[0, 0]) @ n < 0: V, U = V[:, ::-1], U[:, ::-1]
    T.ucgen(V, np.tile(n, (2, 3, 1)), [mat] * 2, U)


def yapistir(T, g, ad, c, sag, ust, d, en, boy=None, nx=6, ny=3, pay=.002, mat="Yazi"):
    """Atlastan resmi gövdeye d yönünde izdüşürür."""
    a = YAZI[ad]; c, sag, ust = (np.array(q, float) for q in (c, sag, ust)); boy = boy or en * (a[3] - a[1]) / (a[2] - a[0]); X = np.empty((ny + 1, nx + 1, 3)); N, U = X.copy(), np.empty((ny + 1, nx + 1, 2))
    for j in range(ny + 1):
        for i in range(nx + 1): p, n = g.isin(c + sag * en * (i / nx - .5) + ust * boy * (j / ny - .5) - np.array(d, float) * .5, d); n = n if n @ np.array(d) < 0 else -n; X[j, i], N[j, i], U[j, i] = p + n * pay, n, (a[0] + (a[2] - a[0]) * i / nx, a[1] + (a[3] - a[1]) * j / ny)
    F = [t for j in range(ny) for i in range(nx) for t in (((j, i), (j, i + 1), (j + 1, i + 1)), ((j, i), (j + 1, i + 1), (j + 1, i)))]; V, n_, u_ = (np.array([[Q[k] for k in t] for t in F]) for Q in (X, N, U)); t = (np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]) * n_.mean(1)).sum(1) < 0; V[t], n_[t], u_[t] = V[t][:, ::-1], n_[t][:, ::-1], u_[t][:, ::-1]; T.ucgen(V, n_, [mat] * len(V), u_)


def izgara(G, mat, bak, kapali=False):
    """Nokta ızgarası [satır][sütun] -> yumuşak yüzey, bak noktasına (ya da vektör listesine) döner. mat: tek ad ya da satır aralığı başına ad. kapali: sütunlar halka."""
    G = np.array(G, float); ns, nk = G.shape[:2]; mm = [mat] * (ns - 1) if isinstance(mat, str) else list(mat); K = nk if kapali else nk - 1; yon = 0
    for s in range(ns - 1):
        for k in range(K):
            a, b, c = G[s, k], G[s + 1, k], G[s + 1, (k + 1) % nk]; n = np.cross(b - a, c - a); yon += n @ ((a - np.array(bak)) if kapali else (np.array(bak) - a))
    s = 0
    while s < ns - 1:
        e = s
        while e + 1 < ns - 1 and mm[e + 1] == mm[s]: e += 1
        bm = bmesh.new(); H = [[bm.verts.new(p) for p in r] for r in G[s:e + 2]]
        for i in range(e - s + 1):
            for k in range(K):
                q = [H[i][k], H[i + 1][k], H[i + 1][(k + 1) % nk], H[i][(k + 1) % nk]]; q = [w for j, w in enumerate(q) if (w.co - q[j - 1].co).length > 1e-6]
                if len(q) > 2: bm.faces.new(q if yon > 0 else q[::-1])
        P._ekle(bm, mm[s], kapali=False); s = e + 1


def kapak(halka_, mat, bak):
    """Halkayı düz kapatır."""
    bm = bmesh.new(); h = np.array(halka_, float); c = h.mean(0); V = [bm.verts.new(p) for p in h]; o = bm.verts.new(c); n = sum(np.cross(h[i] - c, h[(i + 1) % len(h)] - c) for i in range(len(h))); y = n @ (np.array(bak) - c) > 0
    for i in range(len(V)): bm.faces.new([o, V[i], V[(i + 1) % len(V)]] if y else [o, V[(i + 1) % len(V)], V[i]])
    P._ekle(bm, mat, kapali=False)


yum = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
kar = lambda a, b, t: a + (b - a) * t
