"""zemin.npz -> Zemin.fbx. Görünmeyen yerler çizilmesin diye 300 m'lik (ince bordür ve çizgiler 150 m'lik) karelere bölünür. blender -b --factory-startup -P kampus_zemin_fbx.py -- <zemin.npz> <Zemin.fbx>"""
import bpy, sys, numpy as np, math
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); z = np.load(A[0]); adlar = sorted({k.split("|")[0] for k in z.files}); t = 0
parca = []
for ad in adlar:
    v, uv, f = z[ad + "|v"], z[ad + "|u"], z[ad + "|f"]
    if ad == "CARPISMA": parca.append((ad, ad, v, uv, f)); continue
    kare = 150 if ad in ("Bordur", "BordurBeton", "Cizgi", "CizgiSari") else 300; c = np.floor(v[f].mean(1)[:, :2] / kare).astype(int)
    for i, j in np.unique(c, axis=0): parca.append((ad, f"{ad}_{i}_{j}", v, uv, f[(c[:, 0] == i) & (c[:, 1] == j)]))
for mal, ad, v, uv, f in parca:
    if not len(f): continue
    kul, ye = np.unique(f, return_inverse=True); v, uv, f = v[kul], uv[kul], ye.reshape(f.shape)
    _, ilk, ters = np.unique(np.round(v, 3), axis=0, return_index=True, return_inverse=True); ters = ters.ravel(); g = ters[f]; ok = (g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2]); g, fo = g[ok], f[ok]; v2 = v[ilk]; v2 = np.stack([-v2[:, 0], -v2[:, 1], v2[:, 2]], 1)
    me = bpy.data.meshes.new(ad); me.vertices.add(len(v2)); me.vertices.foreach_set("co", v2.ravel()); me.loops.add(len(g) * 3); me.loops.foreach_set("vertex_index", g.ravel().astype(np.int32)); me.polygons.add(len(g)); me.polygons.foreach_set("loop_start", np.arange(0, len(g) * 3, 3, dtype=np.int32)); me.update(calc_edges=True); me.validate()
    if len(me.polygons) != len(g): print("UYARI", ad, len(g), len(me.polygons))
    else: u = me.uv_layers.new(name="UV"); u.data.foreach_set("uv", uv[fo.ravel()].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(40)); m = bpy.data.materials.get(mal) or bpy.data.materials.new(mal); me.materials.append(m); o = bpy.data.objects.new("Zemin_" + ad, me); bpy.context.scene.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active = o; t += len(me.polygons)
bpy.ops.export_scene.fbx(filepath=A[1], use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False); print("ZEMIN", len(parca), "parça", t, "üçgen")
