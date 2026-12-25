"""Microsoft Rocketbox insanını (MIT) KAOS karakterine çevirir: T pozu, KAOS kemik adları, Bacaklar/Govde/Kollar/Kafa parçaları.
Çalıştır: blender -b --factory-startup -P insan.py -- <kaynak.fbx> <çıktı.fbx> [eller=<Eller.fbx>] [tek=1]
tek=1: NPC için tek parça gövde (Insan) ve oynayan çene kemiği.
"""
import bpy, sys, os, math, json, numpy as np
from mathutils import Matrix
D = os.path.dirname(os.path.abspath(__file__)); args = sys.argv[sys.argv.index("--") + 1:]
opt = dict(a.split("=", 1) for a in args[2:]); BEL = float(opt.get("bel", 1.04))
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=args[0])
arm0 = next(o for o in bpy.data.objects if o.type == "ARMATURE")
me0 = max((o for o in bpy.data.objects if o.type == "MESH" and "hipoly" in o.name.lower()), key=lambda o: len(o.data.vertices))

# ---------------------------------------------------------------- Oku (sağ = +x, ileri = +y, z yukarı)
DON = np.diag([-1., -1., 1.]); mw = np.array(me0.matrix_world); d = me0.data; d.calc_loop_triangles()
V = np.array([v.co for v in d.vertices]) @ mw[:3, :3].T + mw[:3, 3]; V = V @ DON
nm = np.linalg.inv(mw[:3, :3]).T; CN = np.array([n.vector for n in d.corner_normals]) @ nm.T @ DON; CN /= np.linalg.norm(CN, axis=1, keepdims=True)
UV = np.array([u.uv for u in d.uv_layers[0].data]); T = np.array([t.vertices for t in d.loop_triangles]); L = np.array([t.loops for t in d.loop_triangles]); MI = np.array([t.material_index for t in d.loop_triangles])
MAT = [m.name for m in d.materials]; aw = np.array(arm0.matrix_world)
J = {b.name.replace("Bip01 ", ""): (aw @ np.array([*b.head_local, 1]))[:3] @ DON for b in arm0.data.bones}; UST = {b.name.replace("Bip01 ", ""): b.parent and b.parent.name.replace("Bip01 ", "") for b in arm0.data.bones}
ADLAR = {"Pelvis": "pelvis", "Spine": "spine_01", "Spine1": "spine_02", "Spine2": "spine_03", "Neck": "neck_01", "Head": "Head"}
KAPAK = {"REyeBlinkTop": "lid_top_r", "LEyeBlinkTop": "lid_top_l", "REyeBlinkBottom": "lid_bot_r", "LEyeBlinkBottom": "lid_bot_l"}
for S, e in (("R", "_r"), ("L", "_l")):
    for a, b in (("Clavicle", "clavicle"), ("UpperArm", "upperarm"), ("Forearm", "lowerarm"), ("Hand", "hand"), ("Thigh", "thigh"), ("Calf", "calf"), ("Foot", "foot"), ("Toe0", "ball")): ADLAR[f"{S} {a}"] = b + e
    for i, n in enumerate(("thumb", "index", "middle", "ring", "pinky")):
        for k, s in enumerate(("", "1", "2")): ADLAR[f"{S} Finger{i}{s}"] = f"{n}_0{k + 1}{e}"
ADLAR.update(KAPAK)
if "tek" in opt: ADLAR["MJaw"] = "jaw"
def ad(b):
    while b not in ADLAR: b = UST[b] or "Pelvis"
    return ADLAR[b]
W = {}; gad = {g.index: ad(g.name.replace("Bip01 ", "")) if g.name.replace("Bip01 ", "") in UST else "pelvis" for g in me0.vertex_groups}
for v in d.vertices:
    for g in v.groups:
        if g.weight > .002: W.setdefault(gad[g.group], np.zeros(len(V)))[v.index] += g.weight
top = sum(W.values()); W = {k: w / np.maximum(top, 1e-6) for k, w in W.items()}
P = {ADLAR[b]: p for b, p in J.items() if b in ADLAR}

# ---------------------------------------------------------------- A pozundan T pozuna
unit = lambda v: v / np.linalg.norm(v); X, Y, Z = np.eye(3)
def cerceve(a, b): a = unit(a); b = unit(b - a * (a @ b)); return np.stack([a, b, np.cross(a, b)], 1)
def mat(R, eski, yeni): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = yeni - R @ eski; return M
def eksen(k, a): k = unit(k); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def cevir(a, b): a, b = unit(a), unit(b); c = np.cross(a, b); n = np.linalg.norm(c); return np.eye(3) if n < 1e-7 else eksen(c, math.atan2(n, a @ b))
TR = {}; YP = dict(P); burma = {}
for e, s in (("_r", 1), ("_l", -1)):
    sh, el, wr = P["upperarm" + e], P["lowerarm" + e], P["hand" + e]; n = np.cross(el - sh, wr - el); x = X * s
    Ru = cerceve(x, Z * s) @ cerceve(el - sh, n).T; Rf = cerceve(x, Z * s) @ cerceve(wr - el, n).T
    el2 = sh + x * np.linalg.norm(el - sh); wr2 = el2 + x * np.linalg.norm(wr - el); kok = {f: P[f"{f}_01{e}"] for f in ("index", "middle", "ring", "pinky")}
    Rh = cerceve(x, Y) @ cerceve(np.mean(list(kok.values()), 0) - wr, kok["index"] - kok["pinky"]).T
    TR["upperarm" + e], TR["lowerarm" + e], H = mat(Ru, sh, sh), mat(Rf, el, el2), mat(Rh, wr, wr2); TR["hand" + e] = H; YP["lowerarm" + e], YP["hand" + e] = el2, wr2
    fark = Rh @ Rf.T; burma[e] = (math.atan2(fark[2, 1] - fark[1, 2], fark[1, 1] + fark[2, 2]), el2, wr2)
    h = lambda p: (H @ np.array([*p, 1]))[:3]
    for f in ("index", "middle", "ring", "pinky"):
        q = [h(P[f"{f}_0{i}{e}"]) for i in (1, 2, 3)]; y0 = unit(q[1] - q[0]); yd = unit(np.array([s, np.clip(y0[1] / abs(y0[0]), -.16, .16), 0])); yer = q[0]
        for i in range(3):
            dd = q[i + 1] - q[i] if i < 2 else q[2] - q[1]; TR[f"{f}_0{i + 1}{e}"] = mat(cevir(dd, yd), q[i], yer) @ H; YP[f"{f}_0{i + 1}{e}"] = yer
            if i < 2: yer = yer + yd * np.linalg.norm(dd)
    for i in (1, 2, 3): TR[f"thumb_0{i}{e}"] = H; YP[f"thumb_0{i}{e}"] = h(P[f"thumb_0{i}{e}"])
    YP["ball" + e] = np.array([*YP["ball" + e][:2], .025])
V2 = np.zeros_like(V); RN = np.zeros((len(V), 3, 3))
for b, w in W.items():
    M = TR.get(b, np.eye(4)); i = np.nonzero(w)[0]; p = V[i] @ M[:3, :3].T + M[:3, 3]; R = np.broadcast_to(M[:3, :3], (len(i), 3, 3)).copy()
    if b.startswith("lowerarm"):   # bileğin dönüşü ön kola yayılır, bilek şeker kâğıdı gibi burulmaz
        a, el2, wr2 = burma[b[-2:]]; t = np.clip((p[:, 0] - el2[0]) / (wr2[0] - el2[0]), 0, 1) * a; c, s_ = np.cos(t), np.sin(t); q = p - el2; p = np.stack([q[:, 0], q[:, 1] * c - q[:, 2] * s_, q[:, 1] * s_ + q[:, 2] * c], 1) + el2
        B = np.zeros((len(i), 3, 3)); B[:, 0, 0] = 1; B[:, 1, 1] = B[:, 2, 2] = c; B[:, 1, 2] = -s_; B[:, 2, 1] = s_; R = B @ R
    V2[i] += w[i, None] * p; RN[i] += w[i, None, None] * R
LV = np.empty(len(CN), int)
for t, l in zip(T, L): LV[l] = t
CN = np.einsum("nij,nj->ni", RN[LV], CN); CN /= np.maximum(np.linalg.norm(CN, axis=1, keepdims=True), 1e-6); V = V2; P = YP

# ---------------------------------------------------------------- İskelet
UCLAR = {"pelvis": "spine_01", "spine_01": "spine_02", "spine_02": "spine_03", "spine_03": "neck_01", "neck_01": "Head"}
BAG = {"spine_01": "pelvis", "spine_02": "spine_01", "spine_03": "spine_02", "neck_01": "spine_03", "Head": "neck_01"}
for e in ("_r", "_l"):
    for a, b, u in (("clavicle", "spine_03", "upperarm"), ("upperarm", "clavicle", "lowerarm"), ("lowerarm", "upperarm", "hand"), ("hand", "lowerarm", "middle_01"), ("thigh", "pelvis", "calf"), ("calf", "thigh", "foot"), ("foot", "calf", "ball"), ("ball", "foot", None)): BAG[a + e] = b if b in ADLAR.values() else b + e; UCLAR[a + e] = u and u + e
    for f in ("index", "middle", "ring", "pinky", "thumb"):
        for i in (1, 2, 3): BAG[f"{f}_0{i}{e}"] = "hand" + e if i == 1 else f"{f}_0{i - 1}{e}"; UCLAR[f"{f}_0{i}{e}"] = f"{f}_0{i + 1}{e}" if i < 3 else None
    for k in ("lid_top", "lid_bot"): BAG[k + e] = "Head"
if "tek" in opt: BAG["jaw"] = "Head"
arm = bpy.data.armatures.new("Iskelet"); rig = bpy.data.objects.new("Iskelet", arm); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
def uc(b):
    u = UCLAR.get(b)
    if u: return P[u]
    if b == "Head": return P[b] + Z * .2
    if b.startswith("ball"): return P[b] + Y * .07
    if b.startswith("lid") or b == "jaw": return P[b] + Y * .02
    o = BAG[b]; return P[b] + unit(P[b] - P[o]) * .024
for b in ["pelvis", *sorted(BAG, key=lambda b: (0, b))]: k = arm.edit_bones.new(b); k.head, k.tail = P[b], uc(b); k.roll = 0
for b, u in BAG.items(): arm.edit_bones[b].parent = arm.edit_bones[u]
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- Parçalar
kolW = sum(w for b, w in W.items() if b.split("_")[0] in ("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")); basW = sum(w for b, w in W.items() if b == "Head" or b == "jaw" or b.startswith("lid"))
tk, tb, tz = kolW[T].mean(1), basW[T].mean(1), V[T][:, :, 2].mean(1); PARCA = np.where(tk > .5, 2, np.where(tb > .5, 3, np.where(tz > BEL, 1, 0)))
anahtar = lambda i: tuple(np.round(V[i] * 5000).astype(int))
def kapak(sec, yon):
    """Kesik kenarı kapatan yelpaze: (köşe sıraları, merkez) listesi."""
    kenar = {}
    for t in T[sec]:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): kenar[(anahtar(a), anahtar(b))] = (a, b)
    acik = {k[0]: (k[1], v) for k, v in kenar.items() if (k[1], k[0]) not in kenar}; cik = []
    while acik:
        bas = k = next(iter(acik)); hal = []
        while k in acik: k2, (a, _) = acik.pop(k); hal.append(a); k = k2
        if len(hal) > 7 and k == bas: cik.append(hal)
    return [h for h in cik if abs(unit(np.cross(V[h[0]] - V[h[len(h) // 3]], V[h[len(h) // 2]] - V[h[len(h) // 3]])) @ yon) > .5]
def kur(isim, sec, kapaklar=()):
    tri = T[sec]; kul = np.unique(tri); yeni = np.full(len(V), -1); yeni[kul] = np.arange(len(kul)); pts = V[kul].tolist(); F = yeni[tri].tolist(); uv = UV[L[sec]].reshape(-1, 2).tolist(); nr = CN[L[sec]].reshape(-1, 3).tolist(); mi = MI[sec].tolist(); ek = []
    for hal, yon in kapaklar:
        orta = len(pts) + len(hal); b0 = len(pts); c = V[hal].mean(0); pts += V[hal].tolist() + [(c + yon * .012).tolist()]; ek += [(b0 + i, h) for i, h in enumerate(hal)] + [(orta, hal[0])]; u = UV[L[(T == hal[0]).any(1)][0][0]].tolist()
        for i in range(len(hal)):
            a, b = b0 + i, b0 + (i + 1) % len(hal); f = [b, a, orta]; q = np.array(pts); 
            if np.cross(q[f[1]] - q[f[0]], q[f[2]] - q[f[0]]) @ yon < 0: f = [a, b, orta]
            F.append(f); uv += [u] * 3; nr += [yon.tolist()] * 3; mi.append(int(MI[(T == hal[0]).any(1)][0]))
    me = bpy.data.meshes.new(isim); me.from_pydata(pts, [], F); kullan = sorted(set(mi)); [me.materials.append(bpy.data.materials.get("K_" + MAT[m]) or bpy.data.materials.new("K_" + MAT[m])) for m in kullan]
    for p, m in zip(me.polygons, mi): p.material_index = kullan.index(m); p.use_smooth = True
    lay = me.uv_layers.new(name="UVMap"); lay.data.foreach_set("uv", np.array(uv).ravel()); me.normals_split_custom_set(nr)
    o = bpy.data.objects.new(isim, me); bpy.context.collection.objects.link(o); kaynak = [*kul.tolist(), *[h for _, h in ek]]
    for b, w in W.items():
        x = w[kaynak]; i = np.nonzero(x > .003)[0]
        if len(i): g = o.vertex_groups.new(name=b); [g.add([int(j)], float(x[j]), "REPLACE") for j in i]
    return o
parca = [kur("Insan", PARCA >= 0)] if "tek" in opt else [kur("Bacaklar", PARCA == 0, [(h, Z) for h in kapak(PARCA == 0, Z)]), kur("Govde", PARCA == 1), kur("Kollar", PARCA == 2, [(h, X * (-1 if V[h[0]][0] > 0 else 1)) for h in kapak(PARCA == 2, X)]), kur("Kafa", PARCA == 3)]
for o in parca: o.parent = rig; m = o.modifiers.new("Iskelet", "ARMATURE"); m.object = rig; print("PARCA", o.name, len(o.data.polygons), [x.name for x in o.data.materials])

# ---------------------------------------------------------------- Birinci şahıs elleri (kavramalar.py'deki pozlarla)
eller = []
if "eller" in opt:
    exec(open(os.path.join(D, "../kavramalar.py"), encoding="utf8").read()); PARMAK = ("index", "middle", "ring", "pinky"); U = lambda p: np.array([p[0], p[2], p[1]], float); WR = P["hand_r"]; EL = P["lowerarm_r"]
    ort = np.mean([P[f"{f}_01_r"] for f in PARMAK], 0); av = WR + (ort - WR) * .78; yk = W["hand_r"] > .4; yk &= np.hypot(V[:, 0] - av[0], V[:, 1] - av[1]) < .022; AVUC = np.array([av[0], av[1], V[yk][:, 2].min()]); print("AVUC", AVUC - WR)
    def about(p, R): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ p; return M
    spin = lambda k, a: eksen(np.array(k, float), math.radians(a)); liste = []; sec = (PARCA == 2) & (V[T][:, :, 0].min(1) > EL[0] - .16)
    for isim, g in GRIPS.items():
        m = np.array([1, 1, 1]) if g["el"] == "sag" else np.array([-1, 1, 1]); palm, bp, dr = (unit(U(g[k]) * m) for k in ("yuz", "bas", "dirsek")); bp = unit(bp - palm * (bp @ palm)); R = np.stack([np.cross(palm, bp), bp, -palm], 1); H = np.eye(4); H[:3, :3] = R; H[:3, 3] = U(g["avuc"]) * m - R @ AVUC
        wr = (H @ np.array([*WR, 1]))[:3]; ax = -dr; up = unit(bp - ax * (bp @ ax)); FR = np.stack([ax, up, np.cross(ax, up)], 1); F = np.eye(4); F[:3, :3] = FR; F[:3, 3] = wr - FR @ WR; TT = {"hand": H, "lowerarm": F, "upperarm": F, "clavicle": F, "spine": F}; yer = {}
        for n in PARMAK:
            M = H
            for i, a in enumerate(g["kivrim"][n]): r = spin((0, 1, 0), a) @ (spin((0, 0, 1), g.get("acik", {}).get(n, 0)) if i == 0 else np.eye(3)); M = M @ about(P[f"{n}_0{i + 1}_r"], r); TT[f"{n}_0{i + 1}"] = M; yer[f"{n}_0{i + 1}"] = r
        M = H
        for i, (k, a) in enumerate(g["basparmak"]): r = spin(k, a); M = M @ about(P[f"thumb_0{i + 1}_r"], r); TT[f"thumb_0{i + 1}"] = M; yer[f"thumb_0{i + 1}"] = r
        VV = V.copy(); k = VV[:, 0] < EL[0] - .02; VV[k, 0] = EL[0] - .02 + (VV[k, 0] - EL[0] + .02) * 2.6; k2 = np.clip((EL[0] + .05 - V[:, 0]) / .1, 0, 1)[:, None] * .22; VV[:, 1:] = VV[:, 1:] * (1 - k2) + EL[1:] * k2   # kameraya yakın kısım: ince, ucu ekran dışında
        O = np.zeros_like(V); NR = np.zeros((len(V), 3, 3)); kl = np.unique(T[sec]); tw = np.zeros(len(V))
        fark = R @ FR.T; loc = FR.T @ fark @ FR; bur = math.atan2(loc[2, 1] - loc[1, 2], loc[1, 1] + loc[2, 2])
        for b, w in W.items():
            i = kl[w[kl] > 0]
            if not len(i): continue
            q = VV[i]; ad_ = b[:-2] if b[-2:] in ("_r", "_l") else b; M = TT.get(ad_, F); RR = np.broadcast_to(M[:3, :3], (len(i), 3, 3)).copy()
            if ad_ == "lowerarm":
                t = np.clip((q[:, 0] - EL[0]) / (WR[0] - EL[0]), 0, 1) * bur; c, s_ = np.cos(t), np.sin(t); h = q - WR; q = np.stack([h[:, 0], h[:, 1] * c - h[:, 2] * s_, h[:, 1] * s_ + h[:, 2] * c], 1) + WR; B = np.zeros((len(i), 3, 3)); B[:, 0, 0] = 1; B[:, 1, 1] = B[:, 2, 2] = c; B[:, 1, 2] = -s_; B[:, 2, 1] = s_; RR = RR @ B
            O[i] += w[i, None] * (q @ M[:3, :3].T + M[:3, 3]); NR[i] += w[i, None, None] * RR; tw[i] += w[i]
        O[kl] /= tw[kl, None]; yeni = np.full(len(V), -1); yeni[kl] = np.arange(len(kl)); tri = yeni[T[sec]]; l = L[sec]
        if g["el"] == "sol": tri = tri[:, ::-1]; l = l[:, ::-1]
        me = bpy.data.meshes.new(isim); me.from_pydata((O[kl] * m).tolist(), [], tri.tolist()); me.materials.append(bpy.data.materials["K_" + MAT[int(MI[sec][0])]]); me.polygons.foreach_set("use_smooth", [True] * len(tri)); lay = me.uv_layers.new(name="UVMap"); lay.data.foreach_set("uv", UV[l].ravel())
        # Bitişik köşeleri kaynaştırıp bir kez yumuşatır: yakından parmaklar köşeli durmaz, doku dikişi korunur
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(isim, me); bpy.context.collection.objects.link(o); sb = o.modifiers.new("Y", "SUBSURF"); sb.levels = 1; sb.uv_smooth = "PRESERVE_BOUNDARIES"; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="Y"); eller.append(o); print("EL", isim, len(o.data.polygons))
        S = np.diag([*m, 1.]); toU = lambda v: [round(float(v[0]), 5), round(float(v[2]), 5), round(float(v[1]), 5)]; bilek = S @ H @ np.array([*WR, 1]); sira = [f"{f}_0{i}" for f in (*PARMAK, "thumb") for i in (1, 2, 3)]
        liste.append({"bilek": toU(bilek), "parmak": toU(S[:3, :3] @ H[:3, 0]), "yuz": toU(-(S[:3, :3] @ H[:3, 2])), "dirsek": toU(S[:3, :3] @ -F[:3, 0]), "ad": isim, "parmaklar": [round(float(q), 5) for n in sira for q in Matrix(yer[n]).to_quaternion()]})
    json.dump({"liste": liste}, open(os.path.join(D, "../Kavramalar.json"), "w"))

# ---------------------------------------------------------------- Unity'ye
for o in (arm0, me0): bpy.data.objects.remove(o, do_unlink=True)
if "blend" in opt: bpy.ops.wm.save_as_mainfile(filepath=opt["blend"])
tur = Matrix.Rotation(math.pi, 4, "Z")
for o in [rig, *parca, *eller]: o.data.transform(tur)
def aktar(yol, os_, **k):
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in os_: o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]; bpy.ops.export_scene.fbx(filepath=yol, use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, add_leaf_bones=False, **k)
aktar(args[1], [rig, *parca], bake_space_transform=False)
if eller: aktar(opt["eller"], eller, bake_space_transform=True)
print("KEMIK", {b: np.round(P[b], 3).tolist() for b in P if b.startswith("lid") or b in ("jaw", "Head")}, len(T))
print("BITTI", args[1], "boy", round(V[:, 2].max(), 3))
