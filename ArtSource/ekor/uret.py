"""Ekor'un gezilen parçalarını üretir: ışık Cycles'ta köşelere pişer, hepsi tek FBX olur (yöntem: ../icler/uret.py).
  blender -b --factory-startup -P uret.py -- --ara <geçici klasör> [--parca TERAS,SALON] [--say 128] [--fbx <mutlak>.fbx --json <mutlak>.json] [--bak x.png --goz x,y,z,hx,hy,hz[,fov]]
--bak: Unity'yi beklemeden, yerel eksende göz hizasından kaba önizleme (desenler düz renk görünür)."""
import bpy, sys, os, math, json, pickle, traceback
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]; A = [p for a in sys.argv[sys.argv.index("--") + 1:] for p in (a.split("=", 1) if a.startswith("--") else [a])]; al = lambda k, y=None: A[A.index(k) + 1] if k in A else y
bpy.ops.wm.read_factory_settings(use_empty=True)
import ekor, ekor_kit as E
I = E.I; ARA = al("--ara"); os.makedirs(ARA, exist_ok=True); I._ORNEK["say"] = int(al("--say", "128"))
for kod in (al("--parca").split(",") if al("--parca") else []):
    try:
        yap, kw = ekor.PARCA[kod]; o = E.P(kod, **kw); yap(o); q = I.hesapla(o); q["cv"], q["cf"] = o.cv, o.cf; q["otur"] = []
        for K in o.kyuz: k = len(q["kv"]); q["kv"] += K; q["kf"].append(tuple(range(k, k + len(K))))
        for M, c, b, yon in o.otur: a = math.degrees(math.atan2(M[1][0], M[0][0])) + yon; q["otur"].append([*(round(v, 3) for v in M @ E.Vector(c)), round(a, 1)])
        pickle.dump(q, open(f"{ARA}/{kod}.pkl", "wb")); print("PARCA", kod, "cam", len(o.cf), "oturak", len(o.otur), flush=True)
    except Exception: print("HATA", kod); traceback.print_exc(file=sys.stdout)
var = [k for k in ekor.PARCA if os.path.exists(f"{ARA}/{k}.pkl")]
if al("--fbx"):
    print("eksik", [k for k in ekor.PARCA if k not in var]); otur = []
    for k in var:
        q = pickle.load(open(f"{ARA}/{k}.pkl", "rb")); q["v"] = q["v"] * (-1, -1, 1); q["n"] = q["n"] * (-1, -1, 1); q["kv"] = [(-x, -y, z) for x, y, z in q["kv"]]; I.kur(q); otur.append(dict(parca=k, n=[v for p in q["otur"] for v in p]))
        if q["cf"]: me = bpy.data.meshes.new(f"IC_{k}_G"); me.from_pydata([(-x, -y, z) for x, y, z in q["cv"]], [], q["cf"]); me.materials.append(bpy.data.materials.get("IcCam") or bpy.data.materials.new("IcCam")); bpy.context.collection.objects.link(bpy.data.objects.new(me.name, me))
    for o in bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=al("--fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, colors_type="SRGB")
    from ekor_plan import YER, KOT, MER, IC; from kumar_masa import yerler; json.dump(dict(kumar=yerler(), yer=YER, kot=KOT, delik=[MER["x0"] - .1, MER["y0"] - .1, MER["x1"] + .1, 1.45], otur=otur), open(al("--json"), "w"), separators=(",", ":")); print("AKTARILDI", var)
if al("--bak"):
    for k in var:
        if al("--yalniz") and k not in al("--yalniz").split(","): continue
        q = pickle.load(open(f"{ARA}/{k}.pkl", "rb")); me = bpy.data.meshes.new(k); me.from_pydata(q["v"].tolist(), [], q["f"]); c = q["c"][:, :3]; c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92); L = np.concatenate([q["uv1"], q["uv2"][:, :1]], 1); e = q["uv2"][:, 1:]; r = np.where((np.round(q["c"][:, 3:] * 255 / 8) == 4), c * e, c * (L + .05)); at = me.color_attributes.new("R", "FLOAT_COLOR", "CORNER"); at.data.foreach_set("color", np.concatenate([r, np.ones((len(r), 1))], 1).astype(np.float32).ravel()); bpy.context.collection.objects.link(bpy.data.objects.new(k, me)); m = bpy.data.materials.new(k); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); v = nt.nodes.new("ShaderNodeVertexColor"); v.layer_name = "R"; em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(v.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], ou.inputs[0]); m.use_backface_culling = True; me.materials.append(m)
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 8; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.45, .62, .85, 1); sc.render.resolution_x, sc.render.resolution_y = 1024, 640; c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; c.clip_start = .05; c.clip_end = 400
    for i, g in enumerate([A[i + 1] for i, a in enumerate(A) if a == "--goz"]): g = [float(x) for x in g.split(",")]; co.location = g[:3]; co.rotation_euler = (E.Vector(g[3:6]) - E.Vector(g[:3])).to_track_quat("-Z", "Y").to_euler(); c.angle = math.radians(g[6] if len(g) > 6 else 80); sc.render.filepath = f"{al('--bak')[:-4]}{i}.png"; bpy.ops.render.render(write_still=True)
