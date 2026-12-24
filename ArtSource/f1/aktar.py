"""F1 arabasını KuzgunK01.blend'den Unity'ye verir. .blend dosyasını değiştirmez.
blender -b KuzgunK01.blend -P ArtSource/f1/aktar.py -- <Models klasörü> <Textures klasörü> [pisirme]
"pisirme" yazılırsa kaplama dokuları da yeniden üretilir (arkasından doku.py çalıştır)."""
import os, sys, math
import bpy, numpy as np
from mathutils import Matrix, Vector

arg = sys.argv[sys.argv.index("--") + 1:]
MODEL, DOKU, PISIR = arg[0], arg[1], "pisirme" in arg[2:]
os.makedirs(MODEL, exist_ok=True); os.makedirs(DOKU, exist_ok=True)
sahne = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()
O = bpy.data.objects
YARICAP = 0.3535
TEKER = {"FL": (0.81, -1.70), "FR": (-0.81, -1.70), "RL": (0.762, 1.70), "RR": (-0.762, 1.70)}

# ---------------------------------------------------------------- malzemeler
HEDEF = ["F1Kaplama", "F1Karbon", "F1Parca", "F1Cam", "F1Isik"]
KAPLAMA, KARBON, PARCA, CAM, ISIK = range(5)
yeni = [bpy.data.materials.new(n) for n in HEDEF]
for m, n in zip(yeni, HEDEF): m.name = n


def rgb(ad):
    b = next(x for x in bpy.data.materials[ad].node_tree.nodes if x.type == "RGB")
    return tuple(b.outputs[0].default_value)[:3]


# renk (doğrusal), metaliklik, pürüz, vernik
PALET = {
    "M_Accent": (rgb("M_Accent"), .6, .31, 1), "M_Plum": (rgb("M_Plum"), .85, .31, 1), "M_Kask": ((.01, .02, .095), .6, .3, 1), "M_Visor": ((.03, .022, .045), 1, .05, 1),
    "M_Bone": ((.72, .72, .71), 0, .42, 0), "M_Dark": ((.01, .01, .012), 0, .6, 0), "M_Foam": ((.022, .022, .025), 0, .85, 0), "M_Suit": ((.006, .01, .04), 0, .8, 0),
    "M_Metal": ((.52, .5, .47), 1, .28, 0), "M_Rim": ((.075, .076, .082), 1, .27, .3), "M_FrenDiski": ((.06, .058, .056), .55, .38, 0), "M_Kaliper": ((.3, .21, .1), 1, .34, 0),
    "M_Ayna": ((.85, .87, .9), 1, .03, 0), "M_Egzoz": ((.3, .26, .28), 1, .24, 0), "M_Screen": ((.01, .05, .06), 0, .12, 0), "M_RainLight": ((.25, .004, .004), 0, .2, 1),
    "Yanak": ((.011, .011, .012), 0, .5, 0), "Taban": ((.026, .025, .0245), 0, .84, 0),
}
SIRA = list(PALET)
HUCRE = lambda ad: ((SIRA.index(ad) % 8 + .5) / 8, (SIRA.index(ad) // 8 + .5) / 8)


def parca(ad, sec=None, oran=None, teker=None):
    """Bir nesneyi değiştiricileri uygulanmış, dünya konumunda, yeni malzeme ve UV ile kopyalar.
    sec(merkez, normal, malzeme) yanlış dönen yüzler atılır. oran: sadeleştirme."""
    k = O[ad]
    if ad.startswith("G_") and oran:
        g = k.copy(); g.data = k.data.copy(); sahne.collection.objects.link(g)
        d = g.modifiers.new("d", "DECIMATE"); d.ratio = oran
        bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(g.evaluated_get(dep), depsgraph=dep)
        mw = k.matrix_world.copy(); bpy.data.objects.remove(g)
    else:
        me = bpy.data.meshes.new_from_object(k.evaluated_get(dg), depsgraph=dg); mw = k.matrix_world.copy()
    me.transform(mw)
    adlar = [s.name if s else "M_Carbon" for s in me.materials] or ["M_Carbon"]
    if sec:
        import bmesh
        b = bmesh.new(); b.from_mesh(me)
        at = [f for f in b.faces if not sec(f.calc_center_median(), f.normal, adlar[f.material_index])]
        bmesh.ops.delete(b, geom=at, context="FACES"); b.to_mesh(me); b.free()
    if not len(me.polygons): return None
    eski = None
    if me.uv_layers:
        eski = np.empty(len(me.loops) * 2, "f"); me.uv_layers[0].data.foreach_get("uv", eski); eski = eski.reshape(-1, 2)
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    uv = np.zeros((len(me.loops), 2), "f")
    co = [v.co.copy() for v in me.vertices]
    indis = []
    for p in me.polygons:
        ma = adlar[p.material_index]
        if ma == "M_Livery":
            indis.append(KAPLAMA); uv[p.loop_start:p.loop_start + p.loop_total] = eski[p.loop_start:p.loop_start + p.loop_total]; continue
        if ma == "M_Carbon":
            indis.append(KARBON); n = p.normal; e = max(range(3), key=lambda i: abs(n[i])); a, c = [(1, 2), (0, 2), (0, 1)][e]
            for l in p.loop_indices: v = co[me.loops[l].vertex_index]; uv[l] = (v[a] * 15.6, v[c] * 15.6)
            continue
        if ma == "M_Cam": indis.append(CAM); continue
        if ma == "M_Rubber":
            m = TEKER[teker or ad[8:10]]; r = min(math.hypot(co[i].y - m[1], co[i].z - YARICAP) for i in p.vertices); ma = "Taban" if r > .335 else "Yanak"
        indis.append(PARCA); uv[p.loop_start:p.loop_start + p.loop_total] = HUCRE(ma)
    me.uv_layers.new(name="UV").data.foreach_set("uv", uv.ravel())
    me.materials.clear()
    for m in yeni: me.materials.append(m)
    me.polygons.foreach_set("material_index", indis)
    o = bpy.data.objects.new(ad, me); sahne.collection.objects.link(o)
    return o


def birlestir(ad, liste, merkez=None, cevir=None):
    liste = [o for o in liste if o]
    bpy.ops.object.select_all(action="DESELECT")
    for o in liste: o.select_set(True)
    bpy.context.view_layer.objects.active = liste[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = ad
    if merkez: o.data.transform(Matrix.Translation(-Vector(merkez)))
    if cevir: o.data.transform(cevir)
    # kullanılmayan malzeme yuvaları atılır, Unity'de boş alt parça olmasın
    kullanilan = sorted({p.material_index for p in o.data.polygons}); yeniyer = {e: i for i, e in enumerate(kullanilan)}
    ix = [yeniyer[p.material_index] for p in o.data.polygons]; o.data.materials.clear()
    for e in kullanilan: o.data.materials.append(yeni[e])
    o.data.polygons.foreach_set("material_index", ix); o.data.update()
    print("PARCA", ad, sum(len(p.vertices) - 2 for p in o.data.polygons), [yeni[e].name for e in kullanilan])
    return o


def teker(t, oran=None):
    x, y = TEKER[t]; d = math.copysign(1, x)
    burada = lambda c, n, m: c.x * d > 0 and c.y * y > 0
    l = [parca("G_Wheel_" + t, oran=oran)]
    if not oran:
        l += [parca(a, burada) for a in ("D_Bijon", "D_FrenDiski", "D_FrenGobek")]
        l += [parca("D_FrenDelik", lambda c, n, m: burada(c, n, m) and n.x * d > .9)]   # deliklerin yalnızca görünen yüzü
    return l


if PISIR:
    # kaplama: renk (pano çizgileri ve karbon örgüsüyle), metaliklik, pürüz
    k = O["G_Paint"].copy(); k.data = O["G_Paint"].data.copy(); sahne.collection.objects.link(k)
    import bmesh
    b = bmesh.new(); b.from_mesh(k.data); bmesh.ops.delete(b, geom=[f for f in b.faces if k.material_slots[f.material_index].name != "M_Livery"], context="FACES"); b.to_mesh(k.data); b.free()
    mt = bpy.data.materials["M_Livery"]; k.data.materials.clear(); k.data.materials.append(mt)
    nt = mt.node_tree; pr = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); cik = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output)
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(em.outputs[0], cik.inputs["Surface"]); hedef = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = hedef
    sahne.render.engine = "CYCLES"; sahne.cycles.samples = 4; sahne.cycles.use_denoising = False
    tercih = bpy.context.preferences.addons["cycles"].preferences; tercih.compute_device_type = "OPTIX"; tercih.get_devices()
    for d in tercih.devices: d.use = d.type == "OPTIX"
    sahne.cycles.device = "GPU"
    for o in list(sahne.objects): o.hide_render = o != k
    bpy.ops.object.select_all(action="DESELECT"); k.hide_set(False); k.select_set(True); bpy.context.view_layer.objects.active = k
    for giris, ad, boy, uzay in (("Base Color", "renk", 4096, "sRGB"), ("Metallic", "metal", 2048, "Non-Color"), ("Roughness", "puruz", 2048, "Non-Color")):
        g = bpy.data.images.new(ad, boy, boy, alpha=False); g.colorspace_settings.name = uzay; hedef.image = g
        nt.links.new(pr.inputs[giris].links[0].from_socket, em.inputs["Color"])
        bpy.ops.object.bake(type="EMIT", margin=16, use_clear=True)
        g.filepath_raw = os.path.join(DOKU, "_" + ad + ".png"); g.file_format = "PNG"; g.save(); print("PISTI", ad)
    # ortam gölgesi: arabanın altı ve kuytuları gökyüzünü yansıtmasın
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); zemin = bpy.context.object
    for c in ("GAME_LOD0", "GAME_DETAY"):
        for o in bpy.data.collections[c].all_objects: o.hide_render = o.name == "G_Paint"
    bpy.ops.object.select_all(action="DESELECT"); k.select_set(True); bpy.context.view_layer.objects.active = k
    sahne.world.light_settings.distance = 1.2; sahne.cycles.samples = 96
    g = bpy.data.images.new("ao", 2048, 2048, alpha=False); g.colorspace_settings.name = "Non-Color"; hedef.image = g
    bpy.ops.object.bake(type="AO", margin=16, use_clear=True)
    g.filepath_raw = os.path.join(DOKU, "_ao.png"); g.file_format = "PNG"; g.save(); print("PISTI ao")
    bpy.data.objects.remove(zemin); bpy.data.objects.remove(k)

# palet: her hücre bir malzeme
sr = lambda c: 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055
pal = np.zeros((3, 128, 128, 4), "f"); pal[..., 3] = 1
for i, (c, me, pu, ve) in enumerate(PALET.values()):
    s = np.s_[i // 8 * 16:(i // 8 + 1) * 16, i % 8 * 16:(i % 8 + 1) * 16]
    pal[0][s] = (*[sr(x) for x in c], 1); pal[1][s] = (me, me, me, 1 - pu); pal[2][s] = (ve, .93, 0, 1)
np.save(os.path.join(DOKU, "_palet.npy"), pal)

# ---------------------------------------------------------------- parçalar
isik = lambda c, n, m: m == "M_RainLight"
G = ["G_Paint", "G_Chassis", "G_FW_Flap_L", "G_FW_Flap_R", "G_RW_Flap"] + [f"G_{a}_{t}" for a in ("Hub", "Susp") for t in TEKER]
SURUCU = ["G_Driver_Body", "E_HANS", "E_Kemer", "E_Toka"]
D = [o.name for o in bpy.data.collections["GAME_DETAY"].all_objects if o.type == "MESH" and o.name not in SURUCU + ["D_Bijon", "D_FrenDiski", "D_FrenGobek", "D_FrenDelik", "D_Kaliper"]]
dn = O["G_SteeringWheel"].matrix_world.translation; mil = Vector((0, .957, .29)).normalized()
hepsi = [
    birlestir("F1", [parca(a) for a in G + ["D_Kaliper"]]),
    birlestir("F1_Detay", [parca(a) for a in D]),
    birlestir("F1_Surucu", [parca(a) for a in SURUCU]),
    birlestir("F1_Kask", [parca("G_Driver_Helmet")]),
    birlestir("F1_Direksiyon", [parca("G_SteeringWheel")], dn, mil.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()),
    birlestir("F1_TekerOn", teker("FR"), (*TEKER["FR"], YARICAP)),
    birlestir("F1_TekerArka", teker("RR"), (*TEKER["RR"], YARICAP)),
]
stop = birlestir("F1_Stop", [parca("G_Chassis", isik), parca("E_Kanat_Isik", isik)])
stop.data.materials.clear(); stop.data.materials.append(yeni[ISIK]); stop.data.polygons.foreach_set("material_index", [0] * len(stop.data.polygons))
nor = [v.normal.copy() for v in stop.data.vertices]
for v, n in zip(stop.data.vertices, nor): v.co += n * .0015
hepsi.append(stop)
for ad, o1, o2, o3, o4 in (("F1_L1", .36, .27, .20, .5), ("F1_L2", .11, .09, .055, .3)):
    l = [parca("G_Paint", oran=o1), parca("G_Chassis", oran=o2)] + [parca(a, oran=o4) for a in G[2:]]
    for t in TEKER: l += teker(t, o3)
    if ad == "F1_L1": l += [parca(a) for a in ("E_Karbon_Parca", "E_Taban_Kenar", "E_Kanat_Isik", "D_Solungac")]
    hepsi.append(birlestir(ad, l))

bpy.ops.object.select_all(action="DESELECT")
for o in hepsi: o.select_set(True)
bpy.context.view_layer.objects.active = hepsi[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(MODEL, "F1.fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=True, bake_anim=False)
# FBX içine yazılan bilgisayar yolu aynı uzunlukta boşlukla silinir, depo herkese açık
import re
y = os.path.join(MODEL, "F1.fbx"); v = open(y, "rb").read(); open(y, "wb").write(re.sub(rb"[A-Za-z]:[\\/][Uu]sers[\\/][^\x00-\x1f]*", lambda m: b" " * len(m[0]), v))
unity = lambda v: (-v[0], v[2], -v[1])
nokta = [("Teker%d" % i, unity((*TEKER[t], YARICAP))) for i, t in enumerate(("FR", "FL", "RR", "RL"))]
nokta = sorted(nokta[:2], key=lambda n: n[1][0]) + sorted(nokta[2:], key=lambda n: n[1][0]); nokta = [("Teker%d" % i, n[1]) for i, n in enumerate(nokta)]
nokta += [("Direksiyon", unity(dn)), ("Goz", unity((0, -.185, .765))), ("Inis", (1.5, .1, .1)), ("InisSag", (-1.5, .1, .1))]
open(os.path.join(MODEL, "F1.txt"), "w", encoding="utf8").write("".join(f"{a} {x:.4f} {y:.4f} {z:.4f}\n" for a, (x, y, z) in nokta))
print("EGIM", math.degrees(math.atan2(mil.y, mil.z)), "BITTI")
