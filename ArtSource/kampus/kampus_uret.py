"""Bina üretici ve önizleyici. Blender ile çalışır:

  blender -b --factory-startup -P kampus_uret.py -- <bölge.py> [seçenekler]

  --bina CMPE,LAW        yalnızca bunlar (yoksa dosyadaki hepsi)
  --fbx  yol.fbx         Unity için aktarır
  --bak  yol.png         her binanın dört yandan ve üstten görüntüsü (tek resimde 2x3)
  --goz  x,y,hx,hy[,fov[,z]]   insan gözünden bakış: (x,y) noktasında dur, (hx,hy) noktasına bak. Birden çok kez verilebilir; --bak ile aynı resme eklenir
  --iz yol.json          binaların yerdeki izi: ağaç, bank, araba oraya konmaz (kampus_iz.json, bölgeler birleştirilir)
  --plan yol.json        kütlelerin planı (kampus_plan.py uydu görüntüsünün üstüne çizer)
Dokular ../../Assets/KAOS/Features/Kampus/Textures içinden okunur.
"""
import bpy, sys, os, json, math, importlib.util
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True)
import kampus_kit as K
al = lambda ad: [A[i + 1] for i, a in enumerate(A) if a == ad]
s = importlib.util.spec_from_file_location("bolge", os.path.abspath(A[0])); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
sec = al("--bina")[0].split(",") if al("--bina") else list(K.BINALAR); N, planlar = {}, {}
for ad in sec: N[ad], planlar[ad] = K.uret(ad)
if al("--plan"): json.dump(planlar, open(al("--plan")[0], "w"))
if al("--iz"):
    yol = al("--iz")[0]; iz = json.load(open(yol)) if os.path.exists(yol) else {}; yv = lambda c: [[round(float(x), 2), round(float(y), 2)] for x, y in c]
    for ad in sec:
        o = N[ad][2]; alcak = []
        if o:
            for p in o.data.polygons:
                c = [o.data.vertices[i].co for i in p.vertices]
                if min(v.z for v in c) < 2.4 and max(v.z for v in c) > .12: alcak.append(yv([(v.x, v.y) for v in c]))
        iz[ad] = dict(kutle=[[yv(q["P"]), [yv(h) for h in (q["IC"] or [])]] for q in planlar[ad] if q["z0"] < 2.4], alcak=alcak, saksi=[[yv(p), round(float(z), 2)] for p, z in K.SAKSI.get(ad, [])])
    json.dump(iz, open(yol, "w"), separators=(",", ":"))

if al("--fbx"):
    for o in bpy.data.objects: o.select_set(True)
    bpy.context.view_layer.objects.active = N[sec[0]][0]
    for o in bpy.data.objects:  # Unity eksenleri: x doğu, y yukarı, z kuzey
        me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); me.vertices.foreach_set("co", np.stack([-v[:, 0], -v[:, 1], v[:, 2]], 1).ravel()); me.update()
    bpy.ops.export_scene.fbx(filepath=al("--fbx")[0], use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False); print("AKTARILDI", len(sec), "bina")

if al("--bak"):
    T = os.path.join(D, "../../Assets/KAOS/Features/Kampus/Textures"); DO = dict(Parke=("Parke", .5, .9), TasDoseme=("TasDoseme", .4166, .8), Su=("Su", .25, .05), Harita=("Harita", 1, .5), Duvar=("Duvar", 1, .85), Pencere=("Pencere", 1, .15), Kiremit_Cati=("KiremitCati", .5, .8), KoyuKiremit_Cati=("KoyuKiremitCati", .5, .8), DuzCati=("DuzCati", .125, .95), TasKaplama=("TasKaplama", .3, .8), Tugla=("Tugla", .5, .9), Trapez=("Trapez", .5, .5))
    for mt in bpy.data.materials:
        ad, ol, pu = DO[mt.name]; mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes["Principled BSDF"]; t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(next(y for y in (os.path.join(T, ad + u) for u in (".jpg", ".png")) if os.path.exists(y)), check_existing=True); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (ol, ol, 1); u = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(u.outputs["UV"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = pu; mt.use_backface_culling = True
    for q in N.values():
        for o in q[1:]:
            if o: o.hide_render = True
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.42, .62, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .75
    g = bpy.data.lights.new("g", "SUN"); g.energy = 3.4; g.angle = .02; g.color = (1, .95, .86); go = bpy.data.objects.new("g", g); go.rotation_euler = (math.radians(48), 0, math.radians(35)); sc.collection.objects.link(go)
    bpy.ops.mesh.primitive_plane_add(size=4000); ze = bpy.context.object; zm = bpy.data.materials.new("z"); zm.use_nodes = True; zm.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.16, .22, .09, 1); zm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1; ze.data.materials.append(zm)
    c = bpy.data.cameras.new("c"); c.clip_end = 5000; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 960, 540; from mathutils import Vector; kare = []
    v = np.concatenate([np.array([x.co for x in q[0].data.vertices]) for q in N.values()]); lo, hi = v.min(0), v.max(0); mer = (lo + hi) / 2; R = np.linalg.norm(hi - lo) / 2
    def cek(p, h, fov, ad):
        co.location = p; co.rotation_euler = (Vector(h) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); c.angle = math.radians(fov); f = al("--bak")[0] + f".{ad}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); kare.append(f)
    if "--yalniz-goz" not in A:
        for i, a in enumerate((225, 315, 45, 135)): a = math.radians(a); cek((mer[0] + math.cos(a) * R * 2.6, mer[1] + math.sin(a) * R * 2.6, mer[2] + R * 1.15), (*mer[:2], mer[2] * .8), 38, i)
        cek((mer[0], mer[1] - .01, R * 4), (*mer[:2], 0), 32, "ust")
    for i, q in enumerate(al("--goz")):
        q = [float(x) for x in q.split(",")]; mo = [K.osm] ; cek((q[0], q[1], q[5] if len(q) > 5 else 1.7), (q[2], q[3], (q[5] if len(q) > 5 else 1.7) + math.dist(q[:2], q[2:4]) * .09), q[4] if len(q) > 4 else 80, f"goz{i}")
    ims = [bpy.data.images.load(f) for f in kare]; W, H = 960, 540; sat = 2 if len(ims) > 1 else 1; sr = -(-len(ims) // sat); T = np.ones((sr * H, sat * W, 4), np.float32)
    for i, im in enumerate(ims): a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); r, k = sr - 1 - i // sat, i % sat; T[r * H:(r + 1) * H, k * W:(k + 1) * W] = a.reshape(H, W, 4)
    o = bpy.data.images.new("s", sat * W, sr * H); o.pixels.foreach_set(T.ravel()); o.filepath_raw = al("--bak")[0]; o.file_format = "PNG"; o.save(); [os.remove(f) for f in kare]; print("RESIM", al("--bak")[0])
