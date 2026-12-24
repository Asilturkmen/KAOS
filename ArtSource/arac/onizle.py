"""Araç önizlemesi: onizle.resim(yol, [(yön, yükseklik, uzaklık, hedef xyz, mercek)], boya) sahnedeki görünür nesneleri çizer."""
import bpy, math, os
from mathutils import Vector
D = os.path.dirname(os.path.abspath(__file__)); DOKU = os.path.join(D, "../../Assets/KAOS/Features/Araclar/Textures/Arac.png"); _kurulu = False
def kur(boya):
    global _kurulu
    im = bpy.data.images.load(DOKU, check_existing=True)
    for m in bpy.data.materials:
        if m.name not in ("Boya", "Arac", "Cam"): continue
        m.use_nodes = True; nt = m.node_tree; b = nt.nodes.get("Principled BSDF")
        if m.name == "Boya": b.inputs["Base Color"].default_value = (*boya, 1); b.inputs["Roughness"].default_value = .28; b.inputs["Coat Weight"].default_value = .6
        elif m.name == "Arac":
            if any(n.type == "TEX_IMAGE" for n in nt.nodes): continue
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; im.alpha_mode = "CHANNEL_PACKED"; nt.links.new(t.outputs[0], b.inputs["Base Color"]); s = nt.nodes.new("ShaderNodeMath"); s.operation = "SUBTRACT"; s.inputs[0].default_value = 1; nt.links.new(t.outputs[1], s.inputs[1]); nt.links.new(s.outputs[0], b.inputs["Roughness"])
        else: b.inputs["Base Color"].default_value = (.01, .014, .018, 1); b.inputs["Roughness"].default_value = .05; b.inputs["Alpha"].default_value = .62; m.surface_render_method = "BLENDED" if hasattr(m, "surface_render_method") else None
    if _kurulu: return
    _kurulu = True; sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.view_settings.view_transform = "Standard"
    try: sc.eevee.use_raytracing = True
    except Exception: pass
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (.10, .11, .10, 1); e[1].position = 1; e[1].color = (.25, .45, .85, 1); k = e.new(.02); k.color = (.75, .82, .92, 1); bg.inputs[1].default_value = .8
    g = bpy.data.lights.new("g", "SUN"); g.energy = 3.2; g.angle = .03; g.color = (1, .95, .87); go = bpy.data.objects.new("g", g); go.rotation_euler = (math.radians(46), 0, math.radians(28)); sc.collection.objects.link(go)
    me = bpy.data.meshes.new("z"); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); zo = bpy.data.objects.new("z", me); sc.collection.objects.link(zo); zm = bpy.data.materials.new("z"); zm.use_nodes = True; zm.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.22, .22, .23, 1); zm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .95; me.materials.append(zm)
def resim(yol, bakis, boya=(.5, .02, .02), en=960, boy=540, sutun=2):
    kur(boya); sc = bpy.context.scene; c = bpy.data.objects.get("kam") or bpy.data.objects.new("kam", bpy.data.cameras.new("kam"))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    sc.camera = c; sc.render.resolution_x, sc.render.resolution_y = en, boy; kare = []
    for i, (az, yu, uz, h, mm) in enumerate(bakis):
        a, e = math.radians(az), math.radians(yu); t = Vector((-h[0], -h[2], h[1])); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))); c.location = t + Vector((-d.x, -d.y, d.z)) * uz; c.rotation_euler = (t - c.location).to_track_quat("-Z", "Y").to_euler(); c.data.lens = mm; sc.render.filepath = f"{yol}.{i}.png"; bpy.ops.render.render(write_still=True); kare.append(sc.render.filepath)
    import numpy as np; ims = [bpy.data.images.load(f) for f in kare]; sr = -(-len(ims) // sutun); T = np.ones((sr * boy, sutun * en, 4), np.float32)
    for i, m in enumerate(ims): a = np.empty(en * boy * 4, np.float32); m.pixels.foreach_get(a); r, k = sr - 1 - i // sutun, i % sutun; T[r * boy:(r + 1) * boy, k * en:(k + 1) * en] = a.reshape(boy, en, 4)
    o = bpy.data.images.new("s", sutun * en, sr * boy); o.pixels.foreach_set(T.ravel()); o.filepath_raw = yol; o.file_format = "PNG"; o.save(); [os.remove(f) for f in kare]; print("RESIM", yol)
