"""Dokulu önizleme: oyundaki kameralarla kare alır.
blender -b --factory-startup -P onizleme.py -- tufek|tabanca <ara klasör> <doku klasörü> <çıktı klasörü> kare,kare [el] [ornek=64] [isik=gunduz|avlu|aksam|studyo] [oynat=...]
Kare sonuna * konursa mekanizma açık, el yazılırsa eski el modelleri de konur (tutuş denetimi)."""
import bpy, sys, os, math, importlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sahne
A = sys.argv[sys.argv.index("--") + 1:]; AD, ARA, DOKU, CIK, KR = A[:5]; BAS = AD.capitalize(); os.makedirs(CIK, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f"{ARA}/model.blend"); sc = bpy.context.scene
import ortak  # noqa
sahne.cycles(sc, int(next((a[6:] for a in A if a.startswith("ornek=")), 64)))
ISIK = next((a[5:] for a in A if a.startswith("isik=")), "gunduz")
if ISIK == "gunduz": sahne.dunya(sc, "city.exr", 1.0, 60, 3.2, (.55, -.85, .45), arka=(.30, .36, .42))
elif ISIK == "avlu": sahne.dunya(sc, "courtyard.exr", 1.0, 0, 3.0, (.55, -.8, .35), arka=(.16, .18, .21))
elif ISIK == "aksam": sahne.dunya(sc, "sunset.exr", 1.2, 140, 0, arka=(.12, .12, .15))
else: sahne.dunya(sc, "studio.exr", 2.6, 200, 1.5, (.6, -.7, .5), arka=(.10, .105, .11))
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"


def malzeme(m, bas):
    m.use_nodes = True; n = m.node_tree.nodes; n.clear(); l = m.node_tree.links; o = n.new("ShaderNodeOutputMaterial"); b = n.new("ShaderNodeBsdfPrincipled"); l.new(b.outputs[0], o.inputs[0])
    def t(ad, veri): i = n.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f"{DOKU}/{bas}_{ad}.png"); i.image.colorspace_settings.name = "Non-Color" if veri else "sRGB"; i.image.alpha_mode = "CHANNEL_PACKED"; return i
    r = t("Renk", 0); q = t("Normal", 1); k = t("MetalPuruzsuz", 1); l.new(r.outputs[0], b.inputs["Base Color"]); nm = n.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; l.new(q.outputs[0], nm.inputs["Color"]); l.new(nm.outputs[0], b.inputs["Normal"])
    s = n.new("ShaderNodeSeparateColor"); l.new(k.outputs[0], s.inputs[0]); l.new(s.outputs[0], b.inputs["Metallic"]); e = n.new("ShaderNodeMath"); e.operation = "SUBTRACT"; e.inputs[0].default_value = 1; l.new(k.outputs["Alpha"], e.inputs[1]); l.new(e.outputs[0], b.inputs["Roughness"])


malzeme(bpy.data.materials[BAS + "V2"], BAS)
if "Silah_Cam" in bpy.data.materials:
    m = bpy.data.materials["Silah_Cam"]; m.use_nodes = True; n = m.node_tree.nodes; n.clear(); l = m.node_tree.links; o = n.new("ShaderNodeOutputMaterial"); x = n.new("ShaderNodeMixShader"); t = n.new("ShaderNodeBsdfTransparent"); g = n.new("ShaderNodeBsdfGlossy"); f = n.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.45
    t.inputs[0].default_value = (.975, .99, .985, 1); g.inputs[0].default_value = (.55, .85, 1.0, 1); g.inputs[1].default_value = .02; l.new(f.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
if AD == "tufek":
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.00045, location=sahne.B((0, .101, .0295))); nk = bpy.context.object; m = bpy.data.materials.new("nk"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .03, .01, 1); b.inputs["Emission Strength"].default_value = 30; nk.data.materials.append(m)
if "el" in A:
    once = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/KAOS/Core/Models/Eller.fbx"))
    for ob in set(bpy.data.objects) - once:
        if ob.type == "MESH" and not ob.name.startswith(BAS + "_S"): ob.hide_render = True
        for m in ob.data.materials if ob.type == "MESH" else ():
            if m: m.diffuse_color = (.3, .3, .3, 1)
for ob in bpy.data.objects:
    if ob.name.startswith("Kovan"): ob.hide_render = True
AC = {"tufek": {"Tufek_Surgu": (0, 0, -.070), "Tufek_KurmaKolu": (0, 0, 0)}, "tabanca": {"Tabanca_Surgu": (0, 0, -.045)}}[AD]; DN = {"tufek": {"Tufek_PortKapagi": (0, 0, -165)}, "tabanca": {"Tabanca_Horoz": (-48, 0, 0)}}[AD]; yer = {o.name: o.location.copy() for o in bpy.data.objects}


def ac(on):
    for k, v in AC.items(): bpy.data.objects[k].location = yer[k] + (sahne.B(v) if on else sahne.B((0, 0, 0)))
    # Unity Euler -> Blender: yansımada x ve z dönmeleri kendi eksenlerinde işaret değiştirir
    for k, (a, b, c) in DN.items(): ob = bpy.data.objects[k]; ob.rotation_mode = "XYZ"; ob.rotation_euler = (math.radians(a) if on else 0, math.radians(c) if on else 0, 0)


for a in A:   # oynat=Parca:x/y/z[:derece/derece/derece]  Unity ekseninde kaydırıp döndürür
    if a.startswith("oynat="):
        s = a[6:].split(":"); v = [float(k) for k in s[1].split("/")]; AC[s[0]] = (0, 0, 0); bpy.data.objects[s[0]].location += sahne.B(v); yer[s[0]] = bpy.data.objects[s[0]].location.copy()
        if len(s) > 2: d = [float(k) for k in s[2].split("/")]; ob = bpy.data.objects[s[0]]; ob.rotation_mode = "XYZ"; ob.rotation_euler = (math.radians(d[0]), 0, math.radians(0)) if d[0] else (0, math.radians(d[2]), 0)
K = dict(sahne.KARELER_TABANCA if AD == "tabanca" else sahne.KARELER)
for k in KR.split(","):
    t = time.time(); on = k.endswith("*"); k = k.rstrip("*"); ac(on)
    if ":" in k: a = [tuple(float(v) for v in q.split("/")) for q in k.split(":")]; k = "ozel" + str(len(K)); K[k] = (a[0], a[1], a[2][0])
    sahne.kare(sc, k, f"{CIK}/{AD}_{k}{'_acik' if on else ''}.png", kareler=K); print("KARE", k, round(time.time() - t, 1), flush=True)
