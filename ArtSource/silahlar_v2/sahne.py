"""Önizleme sahnesi: oyundaki kamera (kalça ve nişan), ışık ve kareler. Unity ekseninde metre verilir."""
import bpy, math, os
from mathutils import Vector


def B(p): return Vector((-p[0], -p[2], p[1]))


def cycles(sc, ornek=64):
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"; sc.cycles.samples = ornek; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
    sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 8


def dunya(sc, ad="courtyard.exr", guc=1.0, aci=0.0, gunes=3.0, yon=(-.5, -.8, .45), arka=None):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
    e = n.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", ad))
    m = n.new("ShaderNodeMapping"); c = n.new("ShaderNodeTexCoord"); m.inputs["Rotation"].default_value[2] = math.radians(aci)
    l.new(c.outputs["Generated"], m.inputs[0]); l.new(m.outputs[0], e.inputs[0]); l.new(e.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = guc
    if arka:   # kamera düz renk görür, ışık yine gökyüzünden gelir
        y = n.new("ShaderNodeLightPath"); b2 = n.new("ShaderNodeBackground"); b2.inputs[0].default_value = (*arka, 1); k = n.new("ShaderNodeMixShader")
        l.new(y.outputs["Is Camera Ray"], k.inputs[0]); l.new(n["Background"].outputs[0], k.inputs[1]); l.new(b2.outputs[0], k.inputs[2]); l.new(k.outputs[0], n["World Output"].inputs[0])
    if gunes:
        s = bpy.data.objects.new("gunes", bpy.data.lights.new("gunes", "SUN")); s.data.energy = gunes; s.data.angle = .02; sc.collection.objects.link(s); s.rotation_mode = "QUATERNION"; s.rotation_quaternion = B(yon).to_track_quat("-Z", "Y")


KARELER = {   # ad: (göz, hedef, dikey görüş açısı)
    "kalca": ((-.145, .185, -.30), (-.145, .185, 1), 80), "nisan": ((0, .101, -.215), (0, .101, 1), 52),
    "sol": ((-.95, .10, .13), (0, -.03, .13), 32), "sag": ((.95, .10, .13), (0, -.03, .13), 32),
    "yakin_sol": ((-.27, .13, -.02), (0, .015, .055), 48), "yakin_sag": ((.24, .10, .12), (0, .015, .045), 48), "yakin_on": ((-.20, .13, .60), (0, .035, .43), 45),
    "yakin_arka": ((-.16, .16, -.26), (0, .03, -.06), 50), "ust": ((-.04, .38, .06), (0, 0, .10), 50), "alt": ((-.22, -.28, .24), (0, -.02, .09), 55),
}


def kare(sc, ad, dosya, en=1920, boy=1080, kareler=KARELER):
    g, h, f = kareler[ad]; cam = sc.camera
    if not cam: cam = bpy.data.objects.new("kam", bpy.data.cameras.new("kam")); sc.collection.objects.link(cam); sc.camera = cam
    e, t = B(g), B(h); cam.location = e; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (t - e).to_track_quat("-Z", "Y")
    cam.data.sensor_fit = "VERTICAL"; cam.data.angle_y = math.radians(f); cam.data.clip_start = .03 if ad in ("kalca", "nisan") else .01
    sc.render.resolution_x = en; sc.render.resolution_y = boy; sc.render.filepath = dosya; bpy.ops.render.render(write_still=True)


def pah_malzeme(mats, r=.0007):
    """Dokusuz (kil) önizleme: köşeler gölgelendiricide yuvarlanır."""
    for m in mats:
        n = m.node_tree.nodes; b = n.new("ShaderNodeBevel"); b.samples = 8; b.inputs["Radius"].default_value = r; m.node_tree.links.new(b.outputs[0], n["Principled BSDF"].inputs["Normal"])


KARELER_TABANCA = {
    "kalca": ((-.125, .15, -.44), (-.125, .15, 1), 80), "nisan": ((0, .0378, -.42), (0, .0378, 1), 58), "sol": ((-.33, .03, .035), (0, -.035, .035), 34), "sag": ((.33, .03, .035), (0, -.035, .035), 34),
    "yakin_sol": ((-.17, .09, -.06), (0, 0, .03), 48), "yakin_sag": ((.17, .09, -.04), (0, 0, .03), 48), "yakin_arka": ((-.07, .09, -.19), (0, .01, .0), 48), "yakin_on": ((-.12, .06, .25), (0, 0, .06), 48), "ust": ((-.03, .22, .03), (0, 0, .035), 48), "alt": ((-.12, -.18, .06), (0, -.03, .02), 55),
}
