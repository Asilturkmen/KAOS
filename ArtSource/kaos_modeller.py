"""KAOS silah, el ve karakter modellerini üretir.
Çalıştır: blender -b -P ArtSource/kaos_modeller.py -- Assets/KAOS/Core/Models/KaosModeller.fbx [önizleme klasörü]
Ölçüler Unity ekseninde yazılır: x sağ, y yukarı, z ileri, birim metre.
"""
import bpy, math, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)

PALETTE = {
    "Krem": (0.90, 0.84, 0.72), "Koyu": (0.045, 0.045, 0.06), "Metal": (0.2, 0.21, 0.25),
    "Turuncu": (1.0, 0.28, 0.04), "Kirmizi": (0.72, 0.07, 0.05), "Isik": (0.05, 0.9, 0.75), "Vizor": (0.01, 0.012, 0.02),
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


# ------------------------------------------------------------------ Tüfek
def rifle():
    plate([(-.10, .02), (-.085, .066), (-.03, .08), (.20, .08), (.30, .068), (.335, .045), (.335, -.012), (.24, -.026), (.02, -.032), (-.08, -.026)], .056, "Krem", .01)
    plate([(-.095, -.018), (.235, -.018), (.225, -.05), (.17, -.058), (.0, -.055), (-.075, -.046)], .046, "Koyu", .006)
    plate([(-.05, -.045), (.012, -.045), (.0, -.1), (-.022, -.162), (-.072, -.155), (-.058, -.1)], .038, "Koyu", .011)
    # Tetik korkuluğu ve tetik
    tube([(.0, -.052, .012), (.0, -.092, .02), (.0, -.096, .058), (.0, -.055, .078)], .0045, "Koyu", 3)
    plate([(.038, -.05), (.05, -.05), (.046, -.07), (.052, -.084), (.043, -.082), (.036, -.066)], .009, "Turuncu", .002)
    # Dipçik
    plate([(-.09, .052), (-.09, -.014), (-.17, -.02), (-.275, -.082), (-.318, -.082), (-.318, .05), (-.21, .058)], .042, "Krem", .011)
    plate([(-.16, .026), (-.16, .004), (-.215, -.012), (-.27, -.045), (-.27, .026)], .047, "Koyu", .006)
    plate([(-.312, -.088), (-.336, -.084), (-.340, -.02), (-.336, .05), (-.312, .056)], .046, "Koyu", .009)
    # El kundağı, soğutma yarıkları ve namlu
    plate([(.325, .058), (.325, -.012), (.49, -.004), (.525, .012), (.525, .042), (.505, .056)], .05, "Koyu", .009)
    for i in range(4):
        box((0, .03, .365 + i * .036), (.056, .012, .018), "Metal", .003, 2)
    cyl((0, .027, .50), (0, .027, .66), .0125, "Metal")
    cyl((0, .027, .625), (0, .027, .715), .023, "Koyu", bevel=.005)
    cyl((0, .027, .640), (0, .027, .652), .0255, "Turuncu")
    cyl((0, .027, .712), (0, .027, .718), .014, "Vizor")
    # Işıklı şerit, vidalar, boş kovan kapağı
    plate([(.07, .045), (.085, .053), (.29, .050), (.30, .043), (.285, .038), (.08, .038)], .0605, "Isik", .002)
    for z, y in ((-.06, .012), (.05, .005), (.22, .004)):
        cyl((-.031, y, z), (.031, y, z), .0085, "Metal", verts=16)
    box((.027, .02, .135), (.008, .024, .07), "Koyu", .003)
    # Üst ray ve halka nişangâh
    box((0, .086, .13), (.026, .012, .34), "Koyu", .003)
    for i in range(9): box((0, .094, -.02 + i * .037), (.024, .006, .014), "Koyu", .002, 2)
    box((0, .101, .06), (.034, .014, .06), "Koyu", .004)
    ring((0, .138, .06), .031, .0052, "Koyu", scale=(1, 1, 1))
    ring((0, .138, .053), .029, .0018, "Turuncu")
    finish("Tufek_Govde")
    # Şarjör ayrı: şarjör değiştirirken hareket eder
    plate([(.095, -.035), (.165, -.035), (.175, -.10), (.20, -.175), (.193, -.185), (.135, -.200), (.126, -.195), (.103, -.11)], .032, "Turuncu", .007)
    plate([(.126, -.182), (.203, -.162), (.208, -.178), (.132, -.202)], .038, "Koyu", .004)
    for y in (-.085, -.115, -.145): box((0, y, .143 + (-.085 - y) * .32), (.0345, .007, .045), "Koyu", .002, 2)
    finish("Tufek_Sarjor")


# ------------------------------------------------------------------ Tabanca
def pistol():
    plate([(-.045, -.004), (.18, -.004), (.18, -.028), (.10, -.034), (.03, -.036), (-.05, -.03)], .034, "Koyu", .006)
    plate([(-.052, -.015), (.018, -.022), (.004, -.09), (-.008, -.142), (-.068, -.135), (-.058, -.08)], .036, "Koyu", .011)
    for y in (-.06, -.08, -.10): box((0, y, -.03 + (y + .06) * .22), (.039, .008, .034), "Metal", .003, 2)
    tube([(0, -.032, .022), (0, -.07, .026), (0, -.073, .06), (0, -.034, .078)], .004, "Koyu", 3)
    plate([(.038, -.032), (.048, -.032), (.044, -.05), (.05, -.063), (.041, -.06), (.035, -.046)], .008, "Turuncu", .002)
    finish("Tabanca_Govde")
    plate([(-.06, .002), (-.054, .034), (-.03, .042), (.17, .042), (.195, .03), (.195, .0), (-.055, -.004)], .040, "Krem", .008)
    for i in range(4): box((0, .02, -.038 + i * .011), (.0425, .026, .005), "Koyu", .0015, 2)
    plate([(.05, .024), (.06, .029), (.165, .029), (.165, .021), (.055, .021)], .0425, "Isik", .0015)
    cyl((0, .018, .185), (0, .018, .225), .0135, "Koyu"); cyl((0, .018, .222), (0, .018, .228), .008, "Vizor")
    for x in (-.0115, .0115):
        box((x, .048, -.038), (.0085, .016, .012), "Koyu", .002, 2); ball((x, .050, -.0445), .0026, "Isik", 12)
    box((0, .048, .172), (.006, .014, .012), "Koyu", .0015, 2); ball((0, .051, .1655), .003, "Turuncu", 12)
    finish("Tabanca_Surgu")
    plate([(-.060, -.125), (-.012, -.132), (-.004, -.150), (-.072, -.144)], .033, "Turuncu", .005)
    finish("Tabanca_Sarjor")


# ------------------------------------------------------------------ Eldivenli eller
def sleeve(wrist, elbow, r=.041):
    w, e = Vector(wrist), Vector(elbow); d = (e - w).normalized()
    cyl(w - d * .01, w + d * .035, r * .92, "Koyu", bevel=.006)
    cyl(w + d * .03, w + d * .062, r * 1.13, "Krem", bevel=.008)
    tube([w + d * .055, w + d * .16 + Vector((0, .004, 0)), e], [r, r * 1.2, r * 1.35], "Kirmizi")


def right_hand(name, grip_top, elbow):
    """Kabzayı saran sağ el. Kabza yaklaşık x=0 çevresinde, z -0.06..0.01."""
    t = grip_top
    ball((.021, t - .045, -.05), (.024, .052, .036), "Koyu")
    ball((.008, t - .035, -.078), (.026, .040, .020), "Koyu")
    for i in range(3):
        y = t - .034 - i * .0235; z = -.004 - i * .006
        tube([(.034, y, -.035 + z), (.033, y, .006 + z), (.010, y - .002, .026 + z), (-.018, y - .002, .018 + z), (-.029, y, -.006 + z)], [.0125, .0125, .012, .0115, .0105], "Koyu", 5)
        ball((.0415, y, -.012 + z), (.006, .009, .013), "Turuncu", 14)
    tube([(.033, t - .008, -.035), (.031, t - .006, .015), (.017, t - .014, .044), (.004, t - .018, .049)], [.0125, .012, .011, .010], "Koyu", 5)
    tube([(.0, t - .012, -.082), (-.024, t - .004, -.055), (-.030, t + .002, -.015)], [.014, .0125, .011], "Koyu", 5)
    sleeve((.022, t - .062, -.095), elbow)
    finish(name)


def left_hand_rifle():
    ball((-.004, -.026, .41), (.034, .022, .048), "Koyu")
    for i in range(4):
        z = .372 + i * .0245
        tube([(-.012, -.030, z), (.018, -.030, z + .002), (.037, -.008, z + .004), (.036, .022, z + .004)], [.0125, .0125, .012, .0105], "Koyu", 5)
        ball((.030, -.026, z + .003), (.010, .008, .009), "Turuncu", 14)
    tube([(-.026, -.028, .385), (-.040, -.004, .405), (-.037, .026, .43)], [.0145, .013, .011], "Koyu", 5)
    sleeve((-.026, -.052, .365), (-.19, -.21, .02))
    finish("Tufek_SolEl")


def left_hand_pistol():
    t = -.02
    ball((-.030, t - .058, -.022), (.020, .048, .036), "Koyu")
    for i in range(4):
        y = t - .040 - i * .0225; z = .004 - i * .005
        tube([(-.040, y, -.03 + z), (-.036, y, .020 + z), (-.008, y - .001, .044 + z), (.026, y - .001, .034 + z), (.045, y, .008 + z)], [.0125, .0125, .012, .0115, .0105], "Koyu", 5)
        ball((-.0455, y, -.004 + z), (.006, .009, .013), "Turuncu", 14)
    tube([(-.032, t - .022, -.045), (-.040, t - .002, -.010), (-.034, t + .006, .035)], [.014, .0125, .0105], "Koyu", 5)
    sleeve((-.045, t - .085, -.06), (-.19, -.24, -.33))
    finish("Tabanca_SolEl")


# ------------------------------------------------------------------ Karakter (1.8 m, ayak y=0)
def character():
    # Kalça
    ball((0, .93, 0), (.165, .115, .125), "Koyu")
    cyl((0, .985, 0), (0, 1.03, 0), .162, "Krem", bevel=.012)
    box((0, 1.008, .155), (.07, .05, .025), "Turuncu", .008)
    for s in (-1, 1): box((s * .165, .95, .02), (.05, .10, .10), "Krem", .015)
    finish("Karakter_Kalca", (0, .95, 0))
    # Gövde: mont, yaka, çapraz kayış, ışıklı sırt çantası
    tube([(0, 1.06, 0), (0, 1.20, .005), (0, 1.36, 0), (0, 1.42, -.005)], [.165, .185, .195, .105], "Kirmizi", 8)
    for s in (-1, 1): ball((s * .19, 1.40, 0), (.085, .075, .085), "Kirmizi")
    ring((0, 1.505, 0), .098, .034, "Krem", axis="y")
    tube([(0, 1.08, .168), (0, 1.20, .188), (0, 1.34, .194), (0, 1.44, .150)], .009, "Krem", 4)
    box((-.075, 1.31, .180), (.085, .06, .035), "Koyu", .01); box((-.075, 1.318, .199), (.05, .012, .008), "Isik", .003)
    box((0, 1.27, -.22), (.27, .32, .13), "Krem", .04, 4); box((0, 1.20, -.295), (.18, .13, .04), "Turuncu", .015)
    ring((0, 1.35, -.288), .038, .010, "Isik")
    for s in (-1, 1): tube([(s * .11, 1.42, -.17), (s * .125, 1.47, -.02), (s * .125, 1.38, .16), (s * .12, 1.18, .165), (s * .13, 1.10, .02)], .016, "Koyu", 4)
    finish("Karakter_Govde", (0, 1.03, 0))
    # Kafa: kask, vizör, ışıklı gözler ve iki küçük boynuz
    cyl((0, 1.45, 0), (0, 1.53, 0), .062, "Koyu")
    ball((0, 1.645, -.005), (.168, .165, .178), "Krem", 40)
    ball((0, 1.640, .048), (.142, .098, .145), "Vizor", 40)
    for s in (-1, 1):
        ball((s * .052, 1.648, .184), (.022, .030, .012), "Isik", 20)
        cyl((s * .150, 1.640, -.01), (s * .188, 1.640, -.01), .050, "Koyu", bevel=.010); cyl((s * .184, 1.640, -.01), (s * .194, 1.640, -.01), .028, "Turuncu", bevel=.004)
        tube([(s * .085, 1.775, .02), (s * .118, 1.825, .025), (s * .122, 1.868, .045)], [.030, .021, .006], "Turuncu", 6)
    tube([(0, 1.772, .118), (0, 1.812, .0), (0, 1.775, -.115), (0, 1.67, -.180)], .017, "Kirmizi", 5)
    finish("Karakter_Kafa", (0, 1.48, 0))
    for s, side in ((1, "Sag"), (-1, "Sol")):
        x = s * .235
        tube([(x, 1.40, 0), (x + s * .012, 1.28, 0), (x + s * .015, 1.155, 0)], [.068, .062, .056], "Kirmizi")
        ball((x + s * .045, 1.405, 0), (.055, .062, .075), "Krem")
        finish(f"Karakter_UstKol{side}", (x, 1.40, 0))
        cyl((x + s * .015, 1.175, 0), (x + s * .015, 1.135, 0), .062, "Koyu", bevel=.012)
        tube([(x + s * .015, 1.14, 0), (x + s * .015, 1.03, 0), (x + s * .015, .97, 0)], [.054, .054, .046], "Kirmizi")
        cyl((x + s * .015, .985, 0), (x + s * .015, .945, 0), .058, "Krem", bevel=.010)
        ball((x + s * .015, .895, .005), (.040, .055, .048), "Koyu")
        for i in range(4): tube([(x + s * .018, .875, -.030 + i * .021), (x + s * .012, .835, -.028 + i * .021), (x - s * .004, .815, -.026 + i * .021)], .0125, "Koyu", 4)
        tube([(x - s * .012, .91, .04), (x - s * .018, .875, .062)], .0135, "Koyu", 4)
        finish(f"Karakter_AltKol{side}", (x + s * .015, 1.155, 0))
        lx = s * .095
        tube([(lx, .90, 0), (lx + s * .008, .72, .008), (lx + s * .005, .52, 0)], [.092, .084, .066], "Koyu")
        box((lx + s * .083, .73, .0), (.035, .11, .09), "Krem", .012)
        finish(f"Karakter_Uyluk{side}", (lx, .92, 0))
        ball((lx + s * .005, .505, .045), (.056, .066, .042), "Krem")
        tube([(lx + s * .005, .50, 0), (lx + s * .005, .36, -.012), (lx + s * .005, .20, 0)], [.064, .068, .056], "Koyu")
        cyl((lx + s * .005, .275, 0), (lx + s * .005, .235, 0), .075, "Krem", bevel=.012)
        tube([(lx + s * .005, .22, 0), (lx + s * .005, .11, 0)], [.066, .064], "Kirmizi")
        plate([(-.085, .025), (-.08, .115), (.03, .125), (.12, .085), (.175, .055), (.18, .025)], .122, "Kirmizi", .028, lx + s * .005)
        plate([(-.095, .0), (-.095, .035), (.188, .035), (.188, .0)], .134, "Krem", .012, lx + s * .005)
        box((lx + s * .005, .09, .085), (.128, .02, .035), "Turuncu", .006)
        finish(f"Karakter_Baldir{side}", (lx + s * .005, .505, 0))


rifle(); pistol()
right_hand("Tufek_SagEl", -.045, (.11, -.30, -.40))
right_hand("Tabanca_SagEl", -.022, (.13, -.24, -.40))
left_hand_rifle(); left_hand_pistol(); character()

for o in bpy.data.objects: print("MODEL", o.name, len(o.data.polygons))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=args[0], use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                         apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False)

if len(args) > 1:  # Önizleme
    PIV = {"Karakter_Kalca": (0, .95, 0), "Karakter_Govde": (0, 1.03, 0), "Karakter_Kafa": (0, 1.48, 0)}
    for s, d in ((1, "Sag"), (-1, "Sol")):
        PIV |= {f"Karakter_UstKol{d}": (s * .235, 1.40, 0), f"Karakter_AltKol{d}": (s * .25, 1.155, 0), f"Karakter_Uyluk{d}": (s * .095, .92, 0), f"Karakter_Baldir{d}": (s * .1, .505, 0)}
    for o in bpy.data.objects:
        if o.name in PIV: o.location = B(PIV[o.name])
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x = 1000; sc.render.resolution_y = 700
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (.5, .55, .6)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
    def shot(file, prefix, eye, target, size):
        for o in bpy.data.objects: o.hide_render = o.type == "MESH" and not o.name.startswith(prefix)
        e, t = B(eye), B(target); cam.location = e; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (t - e).to_track_quat("-Z", "Y"); cam.data.ortho_scale = size
        sc.render.filepath = f"{args[1]}/{file}.png"; bpy.ops.render.render(write_still=True)
    shot("m_tufek", "Tufek", (-2, .6, 1), (0, -.06, .15), 1.25); shot("m_tabanca", "Tabanca", (-2, .7, 1), (0, -.07, -.03), .75)
    shot("m_on", "Karakter", (1.2, 1.6, 3), (0, .93, 0), 2.7); shot("m_arka", "Karakter", (-1.6, 1.7, -3), (0, .93, 0), 2.7)
