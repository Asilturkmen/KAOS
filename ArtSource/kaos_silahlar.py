"""KAOS silah modellerini üretir (karakter ve eller: kaos_karakter.py).
Çalıştır: blender -b -P ArtSource/kaos_silahlar.py -- Assets/KAOS/Core/Models/Silahlar.fbx [önizleme klasörü]
Ölçüler Unity ekseninde yazılır: x sağ, y yukarı, z ileri, birim metre.
"""
import bpy, math, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)

PALETTE = {
    "SilahMetal": (.075, .080, .090), "SilahPolimer": (.028, .029, .033), "SilahKum": (.36, .27, .17), "SilahAcik": (.45, .46, .48),
    "SilahAksan": (1.0, .28, .04), "SilahCam": (.10, .30, .32), "Isik": (.05, .9, .75), "Vizor": (.01, .012, .02),
}
mats = {}
for name, c in PALETTE.items():
    m = bpy.data.materials.new(name); m.diffuse_color = (*c, 1); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.45
    if name == "Isik": b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 3
    if name == "Vizor": b.inputs["Roughness"].default_value = 0.08
    mats[name] = m


def B(p):
    return Vector((-p[0], -p[2], p[1]))


parts = []


def add(obj, mat, bevel=0.0, seg=3, angle=40):
    obj.data.materials.clear(); obj.data.materials.append(mats[mat])
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    if obj.type != "MESH": bpy.ops.object.convert(target="MESH"); obj = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if bevel:
        mod = obj.modifiers.new("b", "BEVEL"); mod.width = bevel; mod.segments = seg; mod.limit_method = "ANGLE"; mod.angle_limit = math.radians(35)
        bpy.ops.object.modifier_apply(modifier="b")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    parts.append(obj)
    return obj


def plate(points, width, mat, bevel=0.006, x=0.0):
    """Yandan görünüşü (z, y) noktalarıyla verilen, x yönünde kalınlığı olan parça."""
    n = len(points)
    verts = [B((x - width / 2, y, z)) for z, y in points] + [B((x + width / 2, y, z)) for z, y in points]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new("p"); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    return add(o, mat, bevel)


def box(c, s, mat, bevel=0.01, seg=3):
    x, y, z = c; w, h, d = (v / 2 for v in s)
    return plate([(z - d, y - h), (z + d, y - h), (z + d, y + h), (z - d, y + h)], s[0], mat, bevel, x)


def tube(points, radii, mat, res=6):
    """Noktalardan geçen, ucu yuvarlak, kalınlığı değişen boru (parmak, kol, bacak)."""
    if not isinstance(radii, (list, tuple)): radii = [radii] * len(points)
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = res; cu.resolution_u = 6
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(points) - 1)
    for bp, p, r in zip(sp.bezier_points, points, radii):
        bp.co = B(p); bp.radius = r; bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
    add(o, mat, angle=60)
    ball(points[0], radii[0], mat); ball(points[-1], radii[-1], mat)


def ball(c, r, mat, seg=24):
    r = (r, r, r) if not isinstance(r, (tuple, list)) else r
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=B(c))
    o = bpy.context.object; o.scale = (r[0], r[2], r[1])
    return add(o, mat, angle=80)


def cyl(a, b, r1, mat, r2=None, bevel=0.002, verts=24):
    a, b = B(a), B(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r1 if r2 is None else r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return add(o, mat, bevel, 2)


def ring(c, r, thick, mat, axis="z", scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=36, minor_segments=10, location=B(c))
    o = bpy.context.object
    if axis == "z": o.rotation_euler = (math.pi / 2, 0, 0)
    if axis == "x": o.rotation_euler = (0, math.pi / 2, 0)
    o.scale = scale
    return add(o, mat, angle=80)


def finish(name, pivot=(0, 0, 0)):
    """Eklenen parçaları tek mesh yapar, pivot noktasını sıfıra taşır."""
    global parts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = bpy.context.object; o.name = o.data.name = name
    o.data.transform(__import__("mathutils").Matrix.Translation(-B(pivot))); o.location = (0, 0, 0)
    parts = []
    return o


def oct_(z0, z1, r, y, mat, bevel=.002, n=8):
    """z boyunca uzanan, yüzleri yatay ve dikey duran çokgen gövde."""
    k = [(r * math.cos(math.tau * (i + .5) / n), y + r * math.sin(math.tau * (i + .5) / n)) for i in range(n)]
    verts = [B((x, b, z0)) for x, b in k] + [B((x, b, z1)) for x, b in k]
    me = bpy.data.meshes.new("o"); me.from_pydata(verts, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); me.update()
    o = bpy.data.objects.new("o", me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    return add(o, mat, bevel, 2)


def yazi(metin, x, y, z, boy, mat):
    """Silahın sol yanına kazınmış gibi duran küçük yazı (soldan okunur)."""
    cu = bpy.data.curves.new("y", "FONT"); cu.body = metin; cu.size = boy; cu.extrude = .0004; cu.resolution_u = 2; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new("y", cu); bpy.context.collection.objects.link(o)
    # soldan bakınca namlu ekranın solundadır: yazının sağı geri (-z), yüzü sola (-x) bakar
    from mathutils import Matrix
    sag, ust, on = B((0, 0, -1)), B((0, 1, 0)), B((-1, 0, 0)); o.matrix_world = Matrix.Translation(B((x, y, z))) @ Matrix((sag, ust, on)).transposed().to_4x4()
    return add(o, mat)


def ray(z0, z1, y, en=.0212):
    """Picatinny ray: 10 mm aralıklı dişler."""
    box((0, y + .002, (z0 + z1) / 2), (en * .78, .005, z1 - z0), "SilahPolimer", .0008, 1); n = int((z1 - z0) / .010)
    for i in range(n): box((0, y + .0068, z0 + .005 + i * .010), (en, .0050, .0054), "SilahPolimer", .0009, 1)


# ------------------------------------------------------------------ Tüfek: kısa namlulu karabina, 82 cm
# Namlu ekseni y = .030. Kabza ve tetik yeri eskisiyle aynı, sağ el değişmez.
def rifle():
    # Alt gövde ve şarjör yuvası
    plate([(-.092, .014), (-.092, -.010), (-.078, -.022), (.036, -.024), (.044, -.060), (.112, -.066), (.120, -.024), (.128, -.012), (.128, .014)], .0300, "SilahMetal", .0030)
    plate([(.041, -.052), (.040, -.067), (.114, -.073), (.115, -.058)], .0335, "SilahMetal", .0025)
    # Üst gövde: düz tepe, kovan yatağı, boş kovan kapağı
    plate([(-.092, .013), (-.092, .046), (-.080, .056), (.134, .056), (.134, .013)], .0345, "SilahMetal", .0035)
    box((.0172, .031, .066), (.0020, .021, .066), "SilahPolimer", .0008, 1); box((.0182, .0195, .066), (.0035, .0050, .070), "SilahMetal", .0012, 1)
    plate([(.020, .022), (.030, .022), (.026, .042), (.020, .042)], .012, "SilahMetal", .002, x=.0190); cyl((.0165, .038, -.040), (.0270, .038, -.052), .0068, "SilahMetal", bevel=.0015, verts=14)
    # Kurma kolu
    box((0, .0505, -.099), (.015, .009, .022), "SilahPolimer", .0015, 2); plate([(-.106, .046), (-.096, .046), (-.094, .055), (-.104, .055)], .046, "SilahPolimer", .002)
    # Sol yan: emniyet, sürgü tutucu, pimler, yazı
    cyl((-.0145, -.004, -.050), (-.0185, -.004, -.050), .0056, "SilahPolimer", bevel=.001, verts=14); box((-.0190, -.0015, -.042), (.0030, .0052, .021), "SilahPolimer", .001, 1)
    plate([(.028, -.012), (.040, -.012), (.043, .010), (.026, .010)], .0040, "SilahPolimer", .0012, x=-.0165); box((-.0165, -.032, .036), (.0040, .010, .008), "SilahPolimer", .001, 1)
    for z, y in ((-.078, -.004), (.004, -.012), (.022, -.012), (.117, -.004)): cyl((-.0160, y, z), (.0160, y, z), .0034, "SilahAcik", verts=12, bevel=.0006)
    yazi("KAOS-4", -.01560, -.0445, .078, .0125, "SilahAcik"); yazi("5.56  DAÜ", -.01760, .0245, .060, .0070, "SilahAcik")
    # Tetik ve korkuluk
    plate([(-.004, -.022), (-.004, -.026), (.004, -.050), (.032, -.052), (.040, -.046), (.040, -.052), (.034, -.0565), (.001, -.0545), (-.009, -.026)], .0110, "SilahPolimer", .0015)
    plate([(.0110, -.022), (.0190, -.022), (.0165, -.034), (.0205, -.0445), (.0160, -.0435), (.0100, -.032)], .0070, "SilahAcik", .0012)
    # Kabza
    plate([(-.066, -.018), (-.004, -.020), (-.0095, -.040), (-.0135, -.062), (-.0190, -.086), (-.0270, -.128), (-.0700, -.120), (-.0660, -.090), (-.0575, -.058), (-.0560, -.036)], .0310, "SilahKum", .0085)
    for i in range(5): box((0, -.062 - i * .0105, -.0375 - i * .0028), (.0325, .0040, .030), "SilahKum", .0015, 1)
    # Dipçik: tampon borusu ve kayar dipçik
    cyl((0, .030, -.090), (0, .030, -.232), .0142, "SilahMetal", bevel=.001); cyl((0, .030, -.090), (0, .030, -.099), .0185, "SilahMetal", bevel=.0015, verts=20)
    plate([(-.142, .0480), (-.142, .0080), (-.166, .0030), (-.206, -.0340), (-.240, -.0660), (-.266, -.0680), (-.268, .0520), (-.180, .0535)], .0360, "SilahKum", .0075)
    plate([(-.176, -.0030), (-.206, -.0270), (-.236, -.0540), (-.250, -.0540), (-.250, -.0030)], .0368, "SilahPolimer", .003); plate([(-.186, .0010), (-.250, .0010), (-.250, .0060), (-.186, .0060)], .0375, "SilahKum", .002)
    plate([(-.264, -.0730), (-.278, -.0700), (-.282, -.0200), (-.280, .0530), (-.264, .0560)], .0370, "SilahPolimer", .0045)
    # El kundağı: ince sekizgen, yarıklar
    oct_(.128, .142, .0275, .0315, "SilahMetal", .0015, 8); oct_(.141, .402, .0258, .0315, "SilahKum", .0022, 8)
    for i in range(5):
        z = .176 + i * .044
        for s in (-1, 1):
            box((s * .0236, .0315, z), (.0012, .0072, .030), "SilahPolimer", .0005, 1)
        box((0, .0079, z), (.0072, .0012, .030), "SilahPolimer", .0005, 1)
    ray(-.088, .400, .0560)
    # Namlu, gaz bloğu, alev gizleyen
    cyl((0, .030, .395), (0, .030, .505), .0088, "SilahMetal", bevel=.0008); cyl((0, .030, .492), (0, .030, .548), .0115, "SilahPolimer", bevel=.0015, verts=18)
    for i in range(6): a = math.tau * i / 6 + .26; box((math.cos(a) * .0112, .030 + math.sin(a) * .0112, .526), (.0026, .0026, .030), "SilahMetal", .0006, 1)
    cyl((0, .030, .5465), (0, .030, .5490), .0070, "Vizor", bevel=0, verts=16)
    # Katlanmış gez ve arpacık
    box((0, .0705, -.071), (.0200, .0080, .026), "SilahPolimer", .0015, 1); box((0, .0705, .380), (.0180, .0080, .026), "SilahPolimer", .0015, 1)
    # Kırmızı nokta dürbün: kaide, çerçeve, cam. Camın ortası y = .1010
    plate([(-.004, .0640), (.056, .0640), (.056, .0740), (.050, .0800), (.004, .0800), (-.004, .0740)], .0330, "SilahPolimer", .0025); cyl((-.0170, .0705, .012), (-.0215, .0705, .012), .0065, "SilahMetal", bevel=.001, verts=14)
    for s in (-1, 1): plate([(.006, .0760), (.050, .0760), (.047, .1190), (.013, .1190)], .0042, "SilahPolimer", .0016, x=s * .0212)
    plate([(.010, .1165), (.050, .1165), (.048, .1215), (.013, .1215)], .0460, "SilahPolimer", .0022); box((0, .1010, .0290), (.0385, .0325, .0008), "SilahCam", 0)
    box((-.0236, .0890, .030), (.0020, .0080, .016), "SilahKum", .0008, 1)
    finish("Tufek_Govde")
    # Şarjör ayrı: şarjör değiştirirken hareket eder
    plate([(.0490, -.030), (.1060, -.034), (.1075, -.075), (.1150, -.115), (.1290, -.158), (.1370, -.177), (.0800, -.196), (.0690, -.165), (.0560, -.118), (.0500, -.075)], .0225, "SilahPolimer", .0040)
    for i in range(5):
        t = i / 4; y = -.088 - t * .070; box((0, y, .0800 + t * t * .0215 + t * .004), (.0245, .0040, .0440), "SilahPolimer", .0012, 1)
    plate([(.0755, -.187), (.1370, -.166), (.1410, -.175), (.0790, -.200)], .0285, "SilahKum", .0025)
    finish("Tufek_Sarjor")


# ------------------------------------------------------------------ Tabanca: 9 mm, 19 cm
def pistol():
    # Gövde: kundak altı ray, tetik korkuluğu, kabza
    plate([(-.050, .003), (.128, .003), (.128, -.013), (.074, -.017), (.030, -.020), (-.040, -.020), (-.062, -.010), (-.058, -.002)], .0255, "SilahPolimer", .0030)
    for i in range(3): box((0, -.0165, .086 + i * .013), (.0225, .0050, .0055), "SilahPolimer", .0008, 1)
    plate([(-.050, -.012), (.013, -.016), (.0060, -.040), (-.0020, -.078), (-.0075, -.112), (-.0600, -.110), (-.0560, -.078), (-.0470, -.044)], .0300, "SilahKum", .0080)
    for i in range(6): box((0, -.044 - i * .0100, -.0225 - i * .0022), (.0315, .0040, .0340), "SilahKum", .0014, 1)
    plate([(.010, -.016), (.018, -.040), (.052, -.0425), (.066, -.030), (.067, -.014), (.072, -.014), (.0715, -.032), (.055, -.0475), (.014, -.0450), (.004, -.018)], .0110, "SilahPolimer", .0016)
    plate([(.0300, -.016), (.0385, -.016), (.0350, -.027), (.0375, -.0370), (.0330, -.0365), (.0280, -.026)], .0070, "SilahAcik", .0012)
    box((-.0140, -.006, .016), (.0030, .0045, .024), "SilahMetal", .001, 1); cyl((-.0132, -.007, .050), (.0132, -.007, .050), .0028, "SilahAcik", verts=12, bevel=.0005); cyl((-.0158, -.032, .006), (-.0125, -.032, .006), .0042, "SilahMetal", verts=14, bevel=.0008)
    finish("Tabanca_Govde")
    # Sürgü: pahlı üst, arka ve ön tırtıklar, kovan yatağı, gez, arpacık
    k = [(-.0132, .0025), (-.0132, .0245), (-.0098, .0318), (.0098, .0318), (.0132, .0245), (.0132, .0025)]; n = len(k); verts = [B((x, y, -.058)) for x, y in k] + [B((x, y, .132)) for x, y in k]
    me = bpy.data.meshes.new("s"); me.from_pydata(verts, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); me.update(); o = bpy.data.objects.new("s", me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); add(o, "SilahMetal", .0022, 2)
    for z0, c in ((-.050, 6), (.094, 5)):
        for i in range(c):
            for s in (-1, 1): box((s * .0132, .0135, z0 + i * .0058), (.0012, .0190, .0028), "SilahPolimer", .0004, 1)
    box((.0068, .0272, .040), (.0125, .0094, .034), "SilahAcik", .0012, 1); yazi("KAOS 9", -.01345, .0135, .052, .0095, "SilahAcik")
    cyl((0, .0165, .126), (0, .0165, .1365), .0070, "SilahAcik", bevel=.0008, verts=18); cyl((0, .0165, .1360), (0, .0165, .1372), .0046, "Vizor", bevel=0, verts=14)
    for s in (-1, 1): box((s * .0058, .0356, -.047), (.0062, .0088, .0085), "SilahPolimer", .0008, 1); ball((s * .0058, .0368, -.0516), .0014, "Isik", 10)
    box((0, .0310, -.047), (.0180, .0040, .0100), "SilahPolimer", .0008, 1); box((0, .0355, .122), (.0036, .0092, .0070), "SilahPolimer", .0007, 1); ball((0, .0374, .1182), .0015, "SilahAksan", 10)
    finish("Tabanca_Surgu")
    plate([(-.0400, -.030), (-.0080, -.030), (-.0150, -.111), (-.0530, -.109)], .0200, "SilahMetal", .002); plate([(-.0610, -.1090), (-.0070, -.1110), (-.0050, -.1180), (-.0625, -.1165)], .0290, "SilahPolimer", .0022)
    finish("Tabanca_Sarjor")


rifle(); pistol()

for o in bpy.data.objects: print("MODEL", o.name, len(o.data.polygons))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=args[0], use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                         apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False)

if len(args) > 1:  # Önizleme
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x = 1000; sc.render.resolution_y = 700
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (.5, .55, .6)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
    def shot(file, prefix, eye, target, size):
        for o in bpy.data.objects: o.hide_render = o.type == "MESH" and not o.name.startswith(prefix)
        e, t = B(eye), B(target); cam.location = e; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (t - e).to_track_quat("-Z", "Y"); cam.data.ortho_scale = size
        sc.render.filepath = f"{args[1]}/{file}.png"; bpy.ops.render.render(write_still=True)
    shot("m_tufek", "Tufek", (-2, .5, .7), (0, -.04, .13), .92); shot("m_tufek_sag", "Tufek", (2, .7, 1.2), (0, -.04, .13), .92)
    shot("m_tabanca", "Tabanca", (-2, .7, .8), (0, -.04, .035), .30); shot("m_tabanca_sag", "Tabanca", (2, .9, 1.4), (0, -.04, .035), .30)
