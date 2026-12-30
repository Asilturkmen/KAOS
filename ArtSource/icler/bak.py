"""Pişmiş parçaya Unity açmadan bakmak için: uret.py'nin geçici klasöründeki .pkl'i Kaos/SalamisIc'e yakın görünümle çizer.
  blender -b --factory-startup -P bak.py -- <geçici klasör>/prime cikti.png CIFT_A "x,y,z,hx,hy,hz,fov" [...]
Parça adı yerine KAT:6 yazılırsa o katın tamamı (odalar, kapılar, asansörler; ışıkları pişmiş hâliyle) BinaIci/Data/Prime.json'daki yerleşimle kurulur, nokta bina ekseninde ve kat döşemesinden ölçülür.
Nokta parça ekseninde, metre. Desenler yaklaşıktır (karo, mermer, ahşap, metro); ışık parçaya pişmiş ışığın kendisidir."""
import bpy, sys, os, math, pickle
import numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); W, H = int(os.environ.get("EN", 960)), int(os.environ.get("BOY", 640)); KUL = float(os.environ.get("POZ", "0"))


def malzeme(d):
    m = bpy.data.materials.new(f"d{d}"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; b = nt.links.new
    def mat(op, x, y=None, z=None):
        n = N("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((x, y, z)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: b(v, n.inputs[i])
        return n.outputs[0]
    uv = N("ShaderNodeUVMap"); uv.uv_map = "u"; s = N("ShaderNodeSeparateXYZ"); b(uv.outputs[0], s.inputs[0]); x, y = s.outputs[0], s.outputs[1]; c = N("ShaderNodeVertexColor"); c.layer_name = "c"; l = N("ShaderNodeVertexColor"); l.layer_name = "l"
    def gur(ox, oy, det=2): cb = N("ShaderNodeCombineXYZ"); b(mat("MULTIPLY", x, ox), cb.inputs[0]); b(mat("MULTIPLY", y, oy), cb.inputs[1]); t = N("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 1; t.inputs["Detail"].default_value = det; b(cb.outputs[0], t.inputs["Vector"]); return t.outputs[0]
    derz = lambda p, ara, k: mat("LESS_THAN", mat("MULTIPLY", mat("SUBTRACT", .5, mat("ABSOLUTE", mat("SUBTRACT", mat("FRACT", mat("DIVIDE", p, ara)), .5))), ara), k)
    k = None
    if d == 6: k = mat("SUBTRACT", mat("ADD", .9, mat("MULTIPLY", gur(5, 5), .2)), mat("MULTIPLY", mat("MAXIMUM", derz(x, .6, .003), derz(y, .6, .003)), .4))
    elif d == 16: k = mat("SUBTRACT", mat("ADD", .78, mat("MULTIPLY", gur(2.5, 2.5, 6), .4)), mat("MULTIPLY", mat("MAXIMUM", derz(x, .8, .002), derz(y, .8, .002)), .3))
    elif d == 5: k = mat("ADD", .7, mat("MULTIPLY", gur(3, 3, 6), .7))
    elif d == 24: k = mat("MULTIPLY", mat("ADD", .84, mat("MULTIPLY", gur(5, 70), .32)), mat("ADD", .94, mat("MULTIPLY", gur(1.3, 14), .12)))
    elif d == 19: k = mat("ADD", .85, mat("MULTIPLY", gur(140, 140), .3))
    elif d == 21: k = mat("SUBTRACT", 1, mat("MULTIPLY", mat("MAXIMUM", derz(y, .1, .003), derz(x, .2, .003)), .35))
    elif d == 17: k = mat("ADD", .82, mat("MULTIPLY", gur(4, 190), .3))
    L = N("ShaderNodeMix"); L.data_type = "RGBA"; L.blend_type = "MULTIPLY"; L.inputs[0].default_value = 1; b(c.outputs[0], L.inputs[6]); b(l.outputs[0], L.inputs[7]); r = L.outputs[2]
    if k is not None: q = N("ShaderNodeVectorMath"); q.operation = "SCALE"; b(r, q.inputs[0]); b(k, q.inputs[3]); r = q.outputs[0]
    e = N("ShaderNodeEmission"); b(r, e.inputs[0]); o = N("ShaderNodeOutputMaterial"); par = {5: .38, 16: .38, 6: .24, 17: .5, 23: .6, 21: .28}.get(d, .03)
    if par > .1: g = N("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .12; f = N("ShaderNodeFresnel"); f.inputs[0].default_value = 1.25; mx = N("ShaderNodeMixShader"); b(mat("MULTIPLY", f.outputs[0], par * 1.6), mx.inputs[0]); b(e.outputs[0], mx.inputs[1]); b(g.outputs[0], mx.inputs[2]); b(mx.outputs[0], o.inputs[0])
    else: b(e.outputs[0], o.inputs[0])
    if d in (20, 10): pass
    m.use_backface_culling = True; return m


def oku(ad): return pickle.load(open(f"{A[0]}/{ad}.pkl", "rb"))
def kur_kat(k):
    """Unity'deki BinaIciKur'un yaptığı yerleşimin aynısı: dönüş saat yönünün tersine derece."""
    import json; j = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/KAOS/Features/BinaIci/Data/Prime.json"), encoding="utf8")); z0 = j["f0"] + j["kh"] * k; P = []
    for p in j["parca"]:
        if p["grup"] == "rakam": p["alan"][0] == k and P.append((p["parca"], 0, 0, 0, 0))
        elif p["grup"] == "sabit": abs(p["z"] - z0) < .1 and P.append((p["parca"], p["x"], p["y"], 0, p["don"]))
        elif p["grup"] == "kat" or k and (p["grup"] == "ust" or k not in j["kopru"]): P.append((p["parca"], p["x"], p["y"], 0, p["don"]))
    for p in j["kapi"]: (abs(p["z"] - z0) < .1 if p["grup"] == "sabit" else p["grup"] == "kat" or k) and P.append((p["model"], p["x"], p["y"], 0, p["don"]))
    for a in j["asansor"]:
        t = math.radians(a["don"]); x, y = a["x"] + .15 * math.sin(t), a["y"] - .15 * math.cos(t); P.append(("KABIN", x, y, 0, a["don"]))
        for dx in (-.56, 0): P.append(("AS_KANAT", x + dx * math.cos(t) - .08 * math.sin(t), y + dx * math.sin(t) + .08 * math.cos(t), 0, a["don"]))
    k or [P.append(("DONER", d["x"], d["y"], 0, 20)) for d in j["doner"]]; T = dict(v=[], f=[], uv0=[], uv1=[], uv2=[], c=[]); n = 0
    for ad, x, y, z, don in P:
        q = oku(ad); t = math.radians(don); R = np.array([[math.cos(t), math.sin(t), 0], [-math.sin(t), math.cos(t), 0], [0, 0, 1]]); T["v"].append(q["v"] @ R + (x, y, z)); T["f"] += [tuple(i + n for i in f) for f in q["f"]]; n += len(q["v"]); [T[a].append(q[a]) for a in ("uv0", "uv1", "uv2", "c")]
    print("KAT", k, len(P), "nesne"); return {a: v if a == "f" else np.concatenate(v) for a, v in T.items()}
q = kur_kat(int(A[2][4:])) if A[2].startswith("KAT:") else oku(A[2])
me = bpy.data.meshes.new("p"); me.from_pydata(q["v"].tolist(), [], q["f"]); me.uv_layers.new(name="u").data.foreach_set("uv", q["uv0"].ravel()); C = q["c"].copy(); dn = np.round(C[:, 3] * 255 / 8).astype(int); C[:, 3] = 1
me.color_attributes.new("c", "BYTE_COLOR", "CORNER").data.foreach_set("color_srgb", C.ravel()); I = np.concatenate([q["uv1"], q["uv2"][:, :1]], 1) + .05; isik = (dn == 4) | (dn == 14); I[isik] = q["uv2"][isik, 1:2]; me.color_attributes.new("l", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate([I, np.ones((len(I), 1))], 1).astype(np.float32).ravel())
ilk = np.cumsum([0] + [len(f) for f in q["f"]])[:-1]; ds = dn[ilk]; ad = sorted(set(ds)); [me.materials.append(malzeme(int(d))) for d in ad]; me.polygons.foreach_set("material_index", [ad.index(d) for d in ds]); ob = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(ob)
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.eevee.use_raytracing = True; sc.view_settings.view_transform = "Khronos PBR Neutral"; sc.view_settings.exposure = KUL; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.55, .72, .95, 1); bg.inputs[1].default_value = 1.1
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); c.clip_start = .03; sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = W, H; kare = []
for i, a in enumerate(A[3:]):
    p = [float(v) for v in a.split(",")]; co.location = p[:3]; co.rotation_euler = (Vector(p[3:6]) - Vector(p[:3])).to_track_quat("-Z", "Y").to_euler(); c.angle = math.radians(p[6]); f = f"{A[1]}.{i}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); kare.append(f)
n = 2 if len(kare) > 1 else 1; sr = -(-len(kare) // n); R = np.ones((sr * H, n * W, 4), np.float32)
for i, f in enumerate(kare): im = bpy.data.images.load(f); b = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(b); y, x = sr - 1 - i // n, i % n; R[y * H:(y + 1) * H, x * W:(x + 1) * W] = b.reshape(H, W, 4); os.remove(f)
o = bpy.data.images.new("s", n * W, sr * H); o.pixels.foreach_set(R.ravel()); o.filepath_raw = A[1]; o.file_format = "PNG"; o.save(); print("RESIM", A[1])
