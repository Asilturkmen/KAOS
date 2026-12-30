"""Üçüncü şahıs modeli: ayrıntılı silahı düşük üçgenli kabuğa pişirir (1024 veya 512 doku).
blender -b --factory-startup -P uzak.py -- tufek|tabanca <ara klasör> <doku klasörü> <fbx> <boy>"""
import bpy, sys, os, math, importlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[sys.argv.index("--") + 1:]; AD, ARA, DOKU, FBX = A[:4]; BOY = int(A[4]); BAS = AD.capitalize()
bpy.ops.wm.open_mainfile(filepath=f"{ARA}/model.blend"); sc = bpy.context.scene
import ortak as o, sahne
mod = importlib.import_module(AD); yuk = [ob for ob in bpy.data.objects if ob.type == "MESH"]; o._mats.clear()
for ob in yuk:
    if ob.name.startswith("Kovan") or ob.name.endswith("_Cam"): ob.hide_render = True
yuk = [ob for ob in yuk if not ob.hide_render]; L = mod.uzak()
for n in L: o.temizle(n, .5); o.cevir(n)
bpy.ops.object.select_all(action="DESELECT")
for n in L: n.select_set(True)
bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); u = bpy.context.object; u.name = u.data.name = BAS + "_Uzak"; o.yumusat(u, 40)
u.data.materials.clear(); um = bpy.data.materials.new(BAS + "UzakV2"); u.data.materials.append(um); u.data.polygons.foreach_set("material_index", [0] * len(u.data.polygons))
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=.002, rotate_method="AXIS_ALIGNED"); bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", margin_method="FRACTION", margin=2.5 / BOY, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
u.data.uv_layers[0].name = "UVMap"; print("== UZAK üçgen", len(u.data.polygons), flush=True)
sahne.cycles(sc, 16); sc.cycles.use_denoising = False; rb = sc.render.bake; rb.use_selected_to_active = True; rb.cage_extrusion = .0035; rb.max_ray_distance = .03; rb.margin = 6
ym = bpy.data.materials[BAS + "V2"]; im = {k: bpy.data.images.load(f"{DOKU}/{BAS}_{k}.png") for k in ("Renk", "Normal", "MetalPuruzsuz")}
for k in ("Normal", "MetalPuruzsuz"): im[k].colorspace_settings.name = "Non-Color"
im["MetalPuruzsuz"].alpha_mode = "CHANNEL_PACKED"; hd = bpy.data.images.new("uz", BOY, BOY, alpha=True, float_buffer=True); hd.colorspace_settings.name = "Non-Color"
um.use_nodes = True; hn = um.node_tree.nodes.new("ShaderNodeTexImage"); hn.image = hd; um.node_tree.nodes.active = hn


def pisir(tur):
    ym.use_nodes = True; n = ym.node_tree.nodes; n.clear(); l = ym.node_tree.links; out = n.new("ShaderNodeOutputMaterial")
    def t(k): i = n.new("ShaderNodeTexImage"); i.image = im[k]; return i
    if tur == "Normal": b = n.new("ShaderNodeBsdfDiffuse"); m = n.new("ShaderNodeNormalMap"); m.uv_map = "UVMap"; l.new(t("Normal").outputs[0], m.inputs["Color"]); l.new(m.outputs[0], b.inputs["Normal"])
    else:
        b = n.new("ShaderNodeEmission"); i = t("Renk" if tur == "Renk" else "MetalPuruzsuz")
        if tur == "Metal": s = n.new("ShaderNodeSeparateColor"); c = n.new("ShaderNodeCombineColor"); l.new(i.outputs[0], s.inputs[0]); l.new(s.outputs[0], c.inputs[0]); l.new(s.outputs[1], c.inputs[1]); l.new(i.outputs["Alpha"], c.inputs[2]); l.new(c.outputs[0], b.inputs[0])
        else: l.new(i.outputs[0], b.inputs[0])
    l.new(b.outputs[0], out.inputs[0]); bpy.ops.object.select_all(action="DESELECT")
    for ob in yuk: ob.select_set(True)
    u.select_set(True); bpy.context.view_layer.objects.active = u
    bpy.ops.object.bake(type="NORMAL" if tur == "Normal" else "EMIT", use_selected_to_active=True, cage_extrusion=.0035, max_ray_distance=.03, margin=6, use_clear=True, **({"normal_space": "TANGENT"} if tur == "Normal" else {}))
    a = np.zeros(BOY * BOY * 4, "f"); hd.pixels.foreach_get(a); return a.reshape(BOY, BOY, 4)


def yaz(ad, a):   # 8 bit PNG; satırlar Blender düzeninde
    g = bpy.data.images.new(ad, BOY, BOY, alpha=True); g.colorspace_settings.name = "Non-Color"; g.alpha_mode = "CHANNEL_PACKED"; g.pixels.foreach_set(np.clip(a, 0, 1).astype("f").ravel()); g.file_format = "PNG"; g.filepath_raw = f"{DOKU}/{BAS}_Uzak_{ad}.png"; g.save()


sr = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, 1) ** (1 / 2.4) - .055)
r = pisir("Renk"); r[..., :3] = sr(r[..., :3]); r[..., 3] = 1; yaz("Renk", r); q = pisir("Normal"); q[..., 3] = 1; yaz("Normal", q); m = pisir("Metal"); m[..., 3] = m[..., 2]; m[..., 2] = 0; yaz("MetalPuruzsuz", m)
bpy.ops.object.select_all(action="DESELECT"); u.select_set(True); bpy.context.view_layer.objects.active = u
bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False)
# Önizleme
um.node_tree.nodes.clear(); import types  # noqa
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "onizleme.py"), encoding="utf8").read(); s = src.index("def malzeme("); e = src.index("malzeme(bpy.data"); ns = {"bpy": bpy, "DOKU": DOKU}; exec(src[s:e], ns); ns["malzeme"](um, BAS + "_Uzak")
for ob in bpy.data.objects: ob.hide_render = ob.type == "MESH" and ob is not u
sahne.dunya(sc, "courtyard.exr", 1.0, 0, 3.0, (.55, -.8, .35), arka=(.16, .18, .21)); sc.view_settings.view_transform = "AgX"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
K = sahne.KARELER_TABANCA if AD == "tabanca" else sahne.KARELER
for k in ("sol", "yakin_sag"): sahne.kare(sc, k, f"{ARA}/uzak_{k}.png", 1280, 720, K)
print("== UZAK bitti", flush=True)
